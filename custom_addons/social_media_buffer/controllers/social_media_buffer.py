# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import hmac

from odoo import http
from odoo.http import request, route

from odoo.addons.social_media_base.tools import is_media_attachment


def _is_valid_buffer_media_request(env, attachment, token):
    expected = env["social.account"].sudo()._buffer_media_token(attachment.id)
    return is_media_attachment(attachment) and hmac.compare_digest(
        token or "", expected
    )


class SocialMediaBufferController(http.Controller):
    """Serve signed media attachments for Buffer fallback URL publishing."""

    @route(
        ["/social_buffer/get_image/<int:image_id>"],
        type="http",
        auth="public",
    )
    def social_buffer_get_image(self, image_id, token=None):
        image = request.env["ir.attachment"].sudo().browse(image_id)
        if not _is_valid_buffer_media_request(request.env, image, token):
            raise request.not_found()
        return (
            request.env["ir.binary"]
            ._get_image_stream_from(image, default_mimetype="image/jpeg")
            .get_response()
        )

    @route(
        ["/social_buffer/get_video/<int:video_id>"],
        type="http",
        auth="public",
    )
    def social_buffer_get_video(self, video_id, token=None):
        video = request.env["ir.attachment"].sudo().browse(video_id)
        if not _is_valid_buffer_media_request(request.env, video, token):
            raise request.not_found()
        return (
            request.env["ir.binary"]
            ._get_stream_from(video, default_mimetype="video/mp4")
            .get_response()
        )
