# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import logging

from odoo import fields, models

from ..buffer_client import BufferNotFoundError

_logger = logging.getLogger(__name__)


class SocialPostAccount(models.Model):
    """Buffer implementation of ``social.post.account`` publishing lifecycle."""

    _inherit = "social.post.account"

    buffer_post_status = fields.Char(
        string="Buffer Status",
        readonly=True,
        copy=False,
        help="Latest status returned by Buffer (e.g., scheduled, sent, draft, error).",
    )
    buffer_follows_count = fields.Integer(
        string="New Follows",
        default=0,
        readonly=True,
        copy=False,
        help="New followers gained from this post as reported by Buffer (Instagram).",
    )

    def _action_post(self, post_id):
        res = super()._action_post(post_id)
        if any(account.media_type == "buffer" for account in post_id.account_ids):
            for post_account in post_id._filter_by_media_types(["buffer"]):
                with post_account._publish_guard():
                    post_account._check_publishable()
                    result = post_account._publish_attempt(
                        post_account.account_id._post_buffer_media,
                        post_account=post_account,
                    )
                    remote_post = (result or {}).get("post") or {}
                    remote_id = remote_post.get("id")
                    if remote_id:
                        remote_url = (
                            remote_post.get("externalLink")
                            or f"https://publish.buffer.com/channels/{post_account.account_id.remote_ref}"
                        )
                        post_account._register_publish_success(
                            remote_id,
                            remote_url,
                            (result or {}).get("media_refs") or {},
                            bool((result or {}).get("has_video")),
                        )
                        post_account.buffer_post_status = remote_post.get("status")
                    else:
                        post_account._register_publish_refused(
                            self.env._(
                                "Buffer did not return a post ID for the publication."
                            )
                        )
        return res

    def _delete_post_account(self):
        if self.media_type != "buffer":
            return super()._delete_post_account()
        return self.account_id._delete_buffer_post(self)

    def _check_remote_post_exists(self):
        """Query Buffer for the post status and URL (fail-open contract)."""
        if self.media_type != "buffer":
            return super()._check_remote_post_exists()
        if not self.remote_ref:
            return False
        try:
            client = self.account_id._get_buffer_client()
            remote_post = client.get_post(self.remote_ref)
        except BufferNotFoundError:
            return False
        except Exception:  # noqa: BLE001 - fail open on transient/API errors
            _logger.exception(
                "Could not verify Buffer post %s on account %s; leaving untouched",
                self.remote_ref,
                self.account_id.name,
            )
            return True
        if remote_post is None:
            return False
        self._update_buffer_status_from_remote(remote_post)
        return True

    def _update_buffer_status_from_remote(self, remote_post):
        """Sync Buffer status and final published URL onto the local record."""
        self.ensure_one()
        vals = {}
        status = remote_post.get("status")
        if status and status != self.buffer_post_status:
            vals["buffer_post_status"] = status
        external_link = remote_post.get("externalLink")
        if external_link and external_link != self.post_account_url:
            vals["post_account_url"] = external_link
        sent_at = remote_post.get("sentAt")
        if sent_at and status == "sent":
            try:
                vals["published_date"] = fields.Datetime.to_datetime(
                    sent_at.replace("T", " ").replace("Z", "").split(".")[0]
                )
            except (TypeError, ValueError):
                pass
        if vals:
            self.write(vals)
