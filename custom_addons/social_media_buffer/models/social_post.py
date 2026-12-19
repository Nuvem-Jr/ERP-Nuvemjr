# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models

from .social_account import (
    _MAX_CAPTION_LENGTH_INSTAGRAM,
    _MAX_IMAGES_INSTAGRAM_CAROUSEL,
    _is_local_base_url,
)


class SocialPost(models.Model):
    """Buffer-specific fields and validation rules on ``social.post``."""

    _inherit = "social.post"

    has_buffer_instagram = fields.Boolean(
        compute="_compute_has_buffer_instagram",
        help="True when at least one selected account is an Instagram channel via Buffer.",
    )
    buffer_instagram_post_type = fields.Selection(
        [
            ("post", "Feed (Post / Carousel)"),
            ("reel", "Reels"),
            ("story", "Story"),
        ],
        string="Instagram Format",
        default="post",
        help="Format used when publishing to Instagram channels connected via Buffer.",
    )
    buffer_instagram_share_to_feed = fields.Boolean(
        string="Share Reel to Feed",
        default=True,
        help="Whether an Instagram Reel should also appear on the main profile grid.",
    )

    @api.depends("account_ids.media_type", "account_ids.buffer_service")
    def _compute_has_buffer_instagram(self):
        for post in self:
            post.has_buffer_instagram = any(
                acc.media_type == "buffer" and acc.buffer_service == "instagram"
                for acc in post.account_ids
            )

    def _get_locked_content_fields(self):
        return super()._get_locked_content_fields() + (
            "buffer_instagram_post_type",
            "buffer_instagram_share_to_feed",
        )

    def _get_buffer_instagram_accounts(self, account=None):
        if account:
            return (
                account
                if account.media_type == "buffer"
                and account.buffer_service == "instagram"
                else self.env["social.account"]
            )
        return self.account_ids.filtered(
            lambda acc: acc.media_type == "buffer"
            and acc.buffer_service == "instagram"
        )

    def _get_post_errors(self, media_type, account=None):
        errors = super()._get_post_errors(media_type, account=account)
        if media_type != "buffer":
            return errors
        if not self._get_buffer_instagram_accounts(account=account):
            return errors

        message = self._get_checked_message()
        if len(message) > _MAX_CAPTION_LENGTH_INSTAGRAM:
            errors.append(
                self.env._(
                    "Instagram (via Buffer) accepts at most %(limit)s characters "
                    "per caption, and this post has %(length)s.",
                    limit=_MAX_CAPTION_LENGTH_INSTAGRAM,
                    length=len(message),
                )
            )

        image_count = len(self.image_ids)
        video_count = len(self.video_ids)
        total_media = image_count + video_count
        post_type = self.buffer_instagram_post_type or "post"

        if total_media == 0:
            errors.append(
                self.env._(
                    "At least one image or video is required when posting to "
                    "Instagram via Buffer."
                )
            )
            return errors

        if post_type == "reel":
            if video_count != 1 or image_count > 0:
                errors.append(
                    self.env._(
                        "Instagram Reels require exactly 1 video and no images."
                    )
                )
        elif post_type == "story":
            if total_media != 1:
                errors.append(
                    self.env._(
                        "Instagram Stories accept a single image or a single video."
                    )
                )
        else:
            if image_count > _MAX_IMAGES_INSTAGRAM_CAROUSEL:
                errors.append(
                    self.env._(
                        "Instagram carousels accept at most %(limit)s images, "
                        "and this post has %(count)s.",
                        limit=_MAX_IMAGES_INSTAGRAM_CAROUSEL,
                        count=image_count,
                    )
                )
            if video_count > 1:
                errors.append(
                    self.env._(
                        "Instagram Feed posts accept at most 1 video via Buffer."
                    )
                )
            if image_count > 0 and video_count > 0:
                errors.append(
                    self.env._(
                        "Instagram Feed posts via Buffer cannot mix images and "
                        "videos in the same post."
                    )
                )
        return errors

    def _get_post_warnings(self, media_type, account=None):
        warnings = super()._get_post_warnings(media_type, account=account)
        if media_type != "buffer":
            return warnings
        if self.send_post == "schedule" and self.state in ("draft", "planned"):
            warnings.append(
                self.env._(
                    "Click 'Post' to send this scheduled post directly to Buffer's "
                    "queue (it will be published automatically by Buffer even if "
                    "Odoo is offline)."
                )
            )
        if (self.image_ids or self.video_ids) and _is_local_base_url(
            self.get_base_url()
        ):
            warnings.append(
                self.env._(
                    "Odoo is using a local base URL (%(url)s). Buffer media upload "
                    "works directly if your API key has the 'assets:write' scope; "
                    "otherwise expose Odoo via HTTPS (e.g., Cloudflare Tunnel).",
                    url=self.get_base_url(),
                )
            )
        return warnings
