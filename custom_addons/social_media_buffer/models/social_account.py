# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import hashlib
import hmac
import logging
from collections import defaultdict
from datetime import timedelta, timezone
from urllib.parse import urlparse

import requests

from odoo import Command, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import BinaryBytes, file_open

from odoo.addons.social_media_base.exceptions import SocialCredentialsError

from ..buffer_client import (
    BufferClient,
    BufferNotFoundError,
    BufferUploadScopeError,
    parse_buffer_datetime,
    parse_post_metrics,
)

_logger = logging.getLogger(__name__)

BUFFER_PARAM_DEFAULT_API_KEY = "social_media_buffer.default_api_key"
BUFFER_SERVICES = [
    ("instagram", "Instagram"),
    ("facebook", "Facebook"),
    ("linkedin", "LinkedIn"),
    ("twitter", "X (Twitter)"),
    ("tiktok", "TikTok"),
    ("threads", "Threads"),
    ("youtube", "YouTube"),
    ("pinterest", "Pinterest"),
    ("bluesky", "Bluesky"),
    ("mastodon", "Mastodon"),
    ("googlebusiness", "Google Business"),
    ("other", "Other"),
]
_KNOWN_SERVICES = {key for key, _label in BUFFER_SERVICES}
_MAX_CAPTION_LENGTH_INSTAGRAM = 2200
_MAX_IMAGES_INSTAGRAM_CAROUSEL = 10


def _normalize_buffer_service(service_raw):
    """Map Buffer's ``service`` string to a selection key."""
    key = (service_raw or "").strip().lower()
    if key in _KNOWN_SERVICES:
        return key
    if key == "x":
        return "twitter"
    return "other"


def _is_local_base_url(base_url):
    host = (urlparse(base_url or "").hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.endswith(
        ".local"
    )


class SocialAccount(models.Model):
    """Buffer channel implementation on ``social.account``."""

    _inherit = "social.account"

    buffer_organization_id = fields.Char(
        string="Buffer Organization ID",
        groups="base.group_system",
        copy=False,
    )
    buffer_service = fields.Selection(
        BUFFER_SERVICES,
        string="Buffer Service",
        default="other",
        help="Underlying social network connected inside Buffer.",
    )
    buffer_scheduling_type = fields.Selection(
        [
            ("automatic", "Automatic"),
            ("notification", "Notification (Mobile Reminder)"),
        ],
        string="Scheduling Type",
        default="automatic",
        help="Use 'Automatic' for Business/Creator accounts eligible for auto-publishing, "
        "or 'Notification' for personal profiles that require mobile confirmation.",
    )
    buffer_new_follows_30d = fields.Integer(
        string="New Follows (30 days)",
        compute="_compute_buffer_new_follows_30d",
        help="Total new followers gained from Buffer posts published in the last 30 days.",
    )

    @api.depends("post_ids", "post_account_ids.state", "media_type")
    def _compute_post_count(self):
        super()._compute_post_count()
        buffer_accounts = self.filtered(lambda acc: acc.media_type == "buffer")
        if not buffer_accounts:
            return
        imported_counts = dict(
            self.env["social.post.account"]._read_group(
                domain=[
                    ("account_id", "in", buffer_accounts.ids),
                    ("post_id", "=", False),
                    ("state", "=", "posted"),
                ],
                groupby=["account_id"],
                aggregates=["__count"],
            )
        )
        for account in buffer_accounts:
            account.post_count += imported_counts.get(account, 0)

    @api.depends("interactions_count", "impression_count", "media_type")
    def _compute_engagement(self):
        """Ensure Buffer engagement is computed even when ``social_media_x`` is installed.

        The installed OCA ``social_media_x`` module overrides
        ``_compute_engagement`` without calling ``super()`` for non-X accounts,
        leaving ``engagement`` at ``0.0`` on Buffer accounts.
        """
        super()._compute_engagement()
        for account in self.filtered(lambda acc: acc.media_type == "buffer"):
            account.engagement = (
                account.interactions_count / account.impression_count
                if account.impression_count
                else 0.0
            )

    @api.depends(
        "post_account_ids.buffer_follows_count",
        "post_account_ids.published_date",
        "post_account_ids.state",
    )
    def _compute_buffer_new_follows_30d(self):
        limit = fields.Datetime.now() - timedelta(days=30)
        for account in self:
            if account.media_type != "buffer":
                account.buffer_new_follows_30d = 0
                continue
            lines = account.post_account_ids.filtered(
                lambda pa: pa.state == "posted"
                and pa.published_date
                and pa.published_date >= limit
            )
            account.buffer_new_follows_30d = sum(lines.mapped("buffer_follows_count"))

    @api.depends("name", "media_type", "buffer_service")
    def _compute_display_name(self):
        super()._compute_display_name()
        for account in self.filtered(lambda acc: acc.media_type == "buffer"):
            service = (account.buffer_service or "").upper()
            prefix = (
                f"[BUFFER - {service}]"
                if service and service != "OTHER"
                else "[BUFFER]"
            )
            account.display_name = f"{prefix} {account.name}"

    def _get_buffer_account_url(self):
        self.ensure_one()
        username = (self.username or "").lstrip("@")
        if self.buffer_service == "instagram" and username:
            return f"https://www.instagram.com/{username}"
        if self.buffer_service == "twitter" and username:
            return f"https://x.com/{username}"
        if self.buffer_service == "tiktok" and username:
            return f"https://www.tiktok.com/@{username}"
        if self.buffer_service == "threads" and username:
            return f"https://www.threads.net/@{username}"
        if self.buffer_service == "linkedin" and username:
            return f"https://www.linkedin.com/in/{username}"
        if self.remote_ref:
            return f"https://publish.buffer.com/channels/{self.remote_ref}"
        return ""

    def _fields_account_url(self):
        urls = super()._fields_account_url()
        if self.media_type == "buffer" and isinstance(urls, dict):
            url = self._get_buffer_account_url()
            if url:
                urls["buffer"] = url
        return urls

    def _get_web_url(self):
        """Return the Buffer channel URL directly.

        Avoids triggering a pre-existing ``dict + list`` TypeError in the
        installed OCA ``social_media_linkedin`` / ``social_media_x`` overrides
        of ``_fields_account_url()``.
        """
        self.ensure_one()
        if self.media_type == "buffer":
            return self._get_buffer_account_url()
        return super()._get_web_url()

    def _get_removal_values(self):
        res = super()._get_removal_values()
        res.update(
            {
                "buffer_organization_id": False,
                "buffer_service": False,
                "buffer_scheduling_type": False,
            }
        )
        return res

    def _get_buffer_client(self, api_key=None):
        """Return a configured ``BufferClient`` for this account."""
        key = api_key
        if key is None:
            self.ensure_one()
            key = self.sudo().access_token
        return BufferClient(key)

    @api.model
    def _default_image(self):
        """Return a BinaryValue default avatar (Odoo 20 BinaryValue API fix).

        ``social_media_base`` still returns base64 ``bytes``, which raises
        ``TypeError: use BinaryValue instead of bytes`` in Odoo 20.
        """
        with file_open("base/static/img/avatar.png", "rb") as image_file:
            return BinaryBytes(image_file.read(), filename="avatar.png")

    def _fetch_buffer_avatar(self, avatar_url):
        """Download avatar bytes from Buffer CDN and return BinaryBytes or False."""
        if not avatar_url:
            return False
        try:
            response = requests.get(avatar_url, timeout=15)
            if response.status_code == 200 and response.content:
                return BinaryBytes(response.content)
        except requests.RequestException:
            _logger.warning("Could not download Buffer avatar from %s", avatar_url)
        return False

    def validate_access_token(self):
        buffer_accounts = self.filtered(lambda acc: acc.media_type == "buffer")
        other_accounts = self - buffer_accounts
        res = super(SocialAccount, other_accounts).validate_access_token() if other_accounts else None
        for account in buffer_accounts:
            token = account.sudo().access_token
            if not token:
                raise SocialCredentialsError(
                    self.env._(
                        "Buffer API key is missing on account %(account)s.",
                        account=account.name,
                    )
                )
            if self.env.context.get("check_remote_token"):
                account._get_buffer_client().get_organizations()
                if not self.env.context.get("not_notify"):
                    account._notify_user_client(
                        notif_type="social_form_success",
                        notif_message=self.env._("The Buffer API key is valid."),
                        media="buffer",
                        account_name=account.name,
                    )
        return res

    def _update_account_data(self):
        if self.media_type != "buffer":
            return super()._update_account_data()
        self.ensure_one()
        client = self._get_buffer_client()
        _orgs, channels = client.list_all_channels()
        match = next(
            (ch for ch in channels if str(ch.get("id")) == str(self.remote_ref)),
            None,
        )
        if not match:
            raise UserError(
                self.env._(
                    "Channel %(ref)s was not found in your Buffer account.",
                    ref=self.remote_ref,
                )
            )
        values = {
            "name": match.get("displayName") or match.get("name") or self.name,
            "username": match.get("name") or self.username,
            "buffer_organization_id": match.get("organizationId")
            or self.sudo().buffer_organization_id,
            "buffer_service": _normalize_buffer_service(match.get("service")),
            "last_update_account": fields.Datetime.now(),
        }
        avatar = self._fetch_buffer_avatar(match.get("avatar"))
        if avatar:
            values["image_1920"] = avatar
        self.sudo().write(values)

    @api.model
    def _buffer_media_token(self, attachment_id):
        """Return HMAC token for public Buffer media fallback (Odoo 20 safe).

        Matches ``social_media_base.tools.media_attachment_token`` while using
        Odoo 20's ``ir.config_parameter.get_str()`` instead of removed
        ``get_param()``.
        """
        secret = self.env["ir.config_parameter"].sudo().get_str("database.uuid", "")
        return hmac.new(
            secret.encode(), str(attachment_id).encode(), hashlib.sha256
        ).hexdigest()[:32]

    def _media_public_url(self, route, attachment):
        if route.startswith("/social_buffer/"):
            token = self._buffer_media_token(attachment.id)
            return (
                f"{self.get_base_url().rstrip('/')}{route}/{attachment.id}?token={token}"
            )
        return super()._media_public_url(route, attachment)

    def _buffer_prepare_attachment_asset(self, client, attachment, kind):
        """Prepare one image/video entry for Buffer's ``createPost`` ``assets`` list.

        Uploads via Buffer's recommended tus service first (works even from
        localhost without a public tunnel). If the API key lacks ``assets:write``
        scope and Odoo has a public base URL, falls back to the signed public
        media route.
        """
        self.ensure_one()
        org_id = self.sudo().buffer_organization_id
        raw_value = attachment.sudo().raw
        raw_bytes = raw_value.content if hasattr(raw_value, "content") else (raw_value or b"")
        filename = attachment.name or f"media_{attachment.id}"
        mimetype = attachment.mimetype or (
            "video/mp4" if kind == "video" else "image/jpeg"
        )
        try:
            asset_id = client.upload_asset(
                filename=filename,
                organization_id=org_id,
                raw_bytes=raw_bytes,
                mimetype=mimetype,
            )
            return {kind: {"id": asset_id}}, str(asset_id)
        except BufferUploadScopeError as error:
            base_url = self.get_base_url()
            if _is_local_base_url(base_url):
                raise UserError(
                    self.env._(
                        "Buffer's upload service rejected your API key (missing "
                        "'assets:write' scope?), and your Odoo base URL (%(url)s) "
                        "is local so Buffer cannot download the file directly. "
                        "Enable 'assets:write' on your Buffer API key or expose "
                        "Odoo via HTTPS (e.g., Cloudflare Tunnel).",
                        url=base_url,
                    )
                ) from error
            route = (
                "/social_buffer/get_video"
                if kind == "video"
                else "/social_buffer/get_image"
            )
            public_url = self._media_public_url(route, attachment)
            _logger.warning(
                "Falling back to signed public URL for Buffer %s attachment %s "
                "because upload service returned a scope error: %s",
                kind,
                attachment.id,
                error,
            )
            return {kind: {"url": public_url}}, public_url

    def _build_buffer_assets(self, client, post_account):
        """Return ``(assets_payload, media_refs_dict, has_video)``."""
        self.ensure_one()
        images = post_account._sorted_medias(post_account.image_ids)
        videos = post_account._sorted_medias(post_account.video_ids)
        assets = []
        media_refs = {}

        for image in images:
            asset_entry, ref = self._buffer_prepare_attachment_asset(
                client, image, "image"
            )
            assets.append(asset_entry)
            media_refs[str(image.id)] = ref

        for video in videos:
            asset_entry, ref = self._buffer_prepare_attachment_asset(
                client, video, "video"
            )
            assets.append(asset_entry)
            media_refs[str(video.id)] = ref

        return assets, media_refs, bool(videos)

    def _build_buffer_metadata(self, post):
        """Build network-specific metadata for Buffer's ``createPost`` mutation."""
        self.ensure_one()
        if self.buffer_service == "instagram":
            post_type = post.buffer_instagram_post_type or "post"
            if post_type == "reel":
                should_share = bool(post.buffer_instagram_share_to_feed)
            elif post_type == "post":
                should_share = True
            else:
                should_share = False
            return {
                "instagram": {
                    "type": post_type,
                    "shouldShareToFeed": should_share,
                }
            }
        return None

    def _post_buffer_media(self, post_account):
        """Create or schedule ``post_account`` in Buffer.

        Returns ``{"post": dict, "media_refs": dict, "has_video": bool}``.
        """
        self.ensure_one()
        if not self.remote_ref:
            raise UserError(
                self.env._(
                    "Account %(account)s has no Buffer channel ID configured.",
                    account=self.name,
                )
            )
        post = post_account.post_id
        client = self._get_buffer_client()
        assets, media_refs, has_video = self._build_buffer_assets(client, post_account)
        metadata = self._build_buffer_metadata(post)

        mode = "shareNow"
        due_at = None
        if (
            post
            and post.send_post == "schedule"
            and post.send_post_date
            and post.send_post_date > fields.Datetime.now()
        ):
            mode = "customScheduled"
            due_dt = post.send_post_date
            if due_dt.tzinfo is None:
                due_dt = due_dt.replace(tzinfo=timezone.utc)
            else:
                due_dt = due_dt.astimezone(timezone.utc)
            due_at = due_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")

        created = client.create_post(
            channel_id=self.remote_ref,
            text=post_account.message or "",
            scheduling_type=self.buffer_scheduling_type or "automatic",
            mode=mode,
            due_at=due_at,
            assets=assets or None,
            metadata=metadata,
        )
        return {
            "post": created,
            "media_refs": media_refs,
            "has_video": has_video,
        }

    def _delete_buffer_post(self, post_account):
        """Delete a scheduled/queued publication in Buffer."""
        self.ensure_one()
        if not post_account.remote_ref:
            return {"success": True, "message": self.env._("No remote Buffer ID.")}
        try:
            client = self._get_buffer_client()
            client.delete_post(post_account.remote_ref)
            return {
                "success": True,
                "message": self.env._("Post deleted from Buffer successfully."),
            }
        except BufferNotFoundError:
            return {
                "success": True,
                "message": self.env._("Post was already removed from Buffer."),
            }
        except Exception as error:  # noqa: BLE001 - reported back to caller
            _logger.exception(
                "Error deleting Buffer post %s on account %s",
                post_account.remote_ref,
                self.name,
            )
            return {
                "success": False,
                "message": self.env._(
                    "Could not delete the post from Buffer: %(error)s", error=error
                ),
            }

    # ------------------------------------------------------------------
    # 30-day posts & statistics synchronization
    # ------------------------------------------------------------------

    def _download_buffer_asset_image(self, url, name):
        """Download an image from Buffer CDN and return raw bytes or ``None``."""
        if not url:
            return None
        try:
            response = requests.get(url, timeout=20)
            if response.status_code == 200 and response.content:
                return response.content
        except requests.RequestException:
            _logger.warning("Could not download Buffer media %s from %s", name, url)
        return None

    def _attach_buffer_assets_to_publication(self, line, assets):
        """Store remote Buffer image assets on ``line`` without duplicating them."""
        self.ensure_one()
        media_refs = dict(line.media_refs or {})
        existing_remote_ids = set(media_refs.values())
        has_video = bool(line.has_video)
        new_image_ids = []
        changed = False

        for idx, asset in enumerate(assets or [], start=1):
            if not isinstance(asset, dict):
                continue
            mime = (asset.get("mimeType") or "").lower()
            asset_id = str(asset.get("id") or "")
            if mime.startswith("video/"):
                if not has_video:
                    has_video = True
                    changed = True
                continue
            img_url = asset.get("source") or asset.get("thumbnail")
            if not img_url:
                continue
            if asset_id and asset_id in existing_remote_ids:
                continue
            if not asset_id and img_url in existing_remote_ids:
                continue
            raw_bytes = self._download_buffer_asset_image(img_url, f"buffer_{line.id}_{idx}")
            if not raw_bytes:
                continue
            ext = "png" if "png" in mime else ("webp" if "webp" in mime else "jpg")
            attachment = (
                self.env["ir.attachment"]
                .sudo()
                .create(
                    {
                        "name": f"buffer_{asset_id or idx}.{ext}",
                        "raw": BinaryBytes(raw_bytes),
                        "mimetype": mime if mime.startswith("image/") else "image/jpeg",
                        "res_model": "social.post.account",
                        "res_id": line.id,
                    }
                )
            )
            media_refs[str(attachment.id)] = asset_id or img_url
            existing_remote_ids.add(asset_id or img_url)
            new_image_ids.append(attachment.id)
            changed = True

        if changed:
            vals = {"has_video": has_video}
            if new_image_ids:
                vals["image_ids"] = [Command.link(att_id) for att_id in new_image_ids]
                vals["media_refs"] = media_refs
            line.sudo().write(vals)

    def _sync_buffer_recent_posts(self, days=30):
        """Fetch Buffer posts from the last ``days`` days and upsert them locally.

        Returns the recordset of ``social.post.account`` records created or updated.
        """
        self.ensure_one()
        org_id = self.sudo().buffer_organization_id
        if not org_id or not self.remote_ref:
            return self.env["social.post.account"]

        since_dt = fields.Datetime.now() - timedelta(days=days)
        client = self._get_buffer_client()
        nodes = client.get_channel_posts(
            organization_id=org_id,
            channel_id=self.remote_ref,
            since_dt=since_dt,
            statuses=("sent", "scheduled"),
            include_metrics=True,
        )
        if not nodes:
            return self.env["social.post.account"]

        PostAccount = self.env["social.post.account"].sudo().with_context(
            active_test=False
        )
        remote_ids = [str(node["id"]) for node in nodes if node.get("id")]
        existing_lines = PostAccount.search(
            [("account_id", "=", self.id), ("remote_ref", "in", remote_ids)]
        )
        by_ref = {line.remote_ref: line for line in existing_lines}
        synced = PostAccount.browse()
        read_on = fields.Datetime.now()

        for node in nodes:
            remote_id = str(node.get("id") or "")
            if not remote_id:
                continue
            status = node.get("status") or ""
            published_dt = parse_buffer_datetime(
                node.get("sentAt") or node.get("dueAt")
            )
            external_link = (
                node.get("externalLink")
                or f"https://publish.buffer.com/channels/{self.remote_ref}"
            )
            message_text = (node.get("text") or "").strip() or self.env._(
                "(No caption)"
            )
            metrics = parse_post_metrics(node.get("metrics") or [])
            has_video = any(
                (asset.get("mimeType") or "").lower().startswith("video/")
                for asset in (node.get("assets") or [])
                if isinstance(asset, dict)
            )
            vals = {
                "buffer_post_status": status,
                "post_account_url": external_link,
                "like_count": metrics["like_count"],
                "comment_count": metrics["comment_count"],
                "share_count": metrics["share_count"],
                "click_count": metrics["click_count"],
                "impression_count": metrics["impression_count"],
                "buffer_follows_count": metrics["buffer_follows_count"],
                "engagement": metrics["engagement"],
                "statistics_date": read_on,
            }
            if published_dt:
                vals["published_date"] = published_dt
            if has_video:
                vals["has_video"] = True

            line = by_ref.get(remote_id)
            if line:
                line.write(vals)
            else:
                create_vals = dict(
                    vals,
                    account_id=self.id,
                    remote_ref=remote_id,
                    message=message_text,
                    state="posted",
                    active=True,
                )
                line = PostAccount.create(create_vals)
                by_ref[remote_id] = line

            if node.get("assets"):
                self._attach_buffer_assets_to_publication(line, node["assets"])
            synced |= line

        return synced

    def _refresh_account_statistics(self):
        """Ensure ``engagement`` is stored for Buffer accounts.

        ``social_media_x`` loads after ``social_media_buffer`` alphabetically and
        overrides ``_compute_engagement`` without calling ``super()``, leaving
        ``engagement`` at ``0.0`` on non-X accounts when computed by the ORM.
        """
        refreshed = super()._refresh_account_statistics()
        for account in self.filtered(lambda acc: acc.media_type == "buffer"):
            interactions = sum(
                account[fname] or 0 for fname in account._interaction_count_fields()
            )
            engagement = (
                round(interactions / account.impression_count, 4)
                if account.impression_count
                else 0.0
            )
            account.sudo().write(
                {
                    "interactions_count": interactions,
                    "engagement": engagement,
                }
            )
            refreshed = True
        return refreshed

    def _write_buffer_daily_statistics(self, days=30):
        """Aggregate metrics from recent Buffer publications into daily rows."""
        self.ensure_one()
        date_from = fields.Datetime.now() - timedelta(days=days)
        lines = (
            self.env["social.post.account"]
            .sudo()
            .search(
                [
                    ("account_id", "=", self.id),
                    ("state", "=", "posted"),
                    ("published_date", ">=", date_from),
                ]
            )
        )
        if not lines:
            return
        by_day = defaultdict(
            lambda: {
                "click_count": 0,
                "like_count": 0,
                "comment_count": 0,
                "share_count": 0,
                "impression_count": 0,
            }
        )
        for line in lines:
            day = fields.Date.to_date(line.published_date)
            bucket = by_day[day]
            bucket["click_count"] += line.click_count or 0
            bucket["like_count"] += line.like_count or 0
            bucket["comment_count"] += line.comment_count or 0
            bucket["share_count"] += line.share_count or 0
            bucket["impression_count"] += line.impression_count or 0

        stats_by_date = {}
        for day, bucket in by_day.items():
            interactions = (
                bucket["click_count"]
                + bucket["like_count"]
                + bucket["comment_count"]
                + bucket["share_count"]
            )
            engagement = (
                round(interactions / bucket["impression_count"], 4)
                if bucket["impression_count"]
                else 0.0
            )
            stats_by_date[day] = dict(bucket, engagement=engagement)
        self._write_statistics_rows(stats_by_date)

    def _refresh_post_statistics(self, post_accounts):
        buffer_lines = post_accounts.filtered(
            lambda line: line.account_id.media_type == "buffer"
        )
        refreshed = super()._refresh_post_statistics(post_accounts - buffer_lines)
        if not buffer_lines:
            return refreshed
        for account in buffer_lines.account_id:
            with account._account_guard(
                "Error refreshing Buffer post statistics for account %s"
            ):
                refreshed |= account._sync_buffer_recent_posts(days=30)
                account._write_buffer_daily_statistics(days=30)
        return refreshed

    def _refresh_statistics(self):
        buffer_accounts = self.filtered(lambda acc: acc.media_type == "buffer")
        other_accounts = self - buffer_accounts
        refreshed_other = (
            super(SocialAccount, other_accounts)._refresh_statistics()
            if other_accounts
            else False
        )
        refreshed_buffer = False
        for account in buffer_accounts:
            with account._account_guard(
                "Error refreshing Buffer daily statistics for account %s"
            ):
                account._sync_buffer_recent_posts(days=30)
                account._write_buffer_daily_statistics(days=30)
                refreshed_buffer = True
        return bool(refreshed_other or refreshed_buffer)

    def _backfill_statistics(self, force=False):
        buffer_accounts = self.filtered(lambda acc: acc.media_type == "buffer")
        other_accounts = self - buffer_accounts
        if other_accounts:
            super(SocialAccount, other_accounts)._backfill_statistics(force=force)
        for account in buffer_accounts:
            with account._account_guard(
                "Error backfilling Buffer statistics for account %s"
            ):
                account._sync_buffer_recent_posts(days=30)
                account._write_buffer_daily_statistics(days=30)

    def action_sync_buffer_posts(self):
        """Button action: import Buffer posts and daily stats from the last 30 days."""
        self.ensure_one()
        if self.media_type != "buffer":
            return False
        synced = self._sync_buffer_recent_posts(days=30)
        self._write_buffer_daily_statistics(days=30)
        self._refresh_account_statistics()
        self._notify_user_client(
            notif_type="social_form_success",
            notif_message=self.env._(
                "Synchronized %(count)s Buffer post(s) and statistics from the last 30 days.",
                count=len(synced),
            ),
            media="buffer",
            account_name=self.name,
        )
        return True
