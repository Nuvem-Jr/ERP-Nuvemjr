# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import timedelta
from unittest.mock import patch

from odoo import Command, fields
from odoo.tests.common import HttpCase, tagged

from ..buffer_client import BufferUploadScopeError

_SAMPLE_PNG_RAW = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
)
_SAMPLE_MP4_RAW = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom"


@tagged("post_install", "-at_install")
class TestSocialPostBuffer(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buffer_media = cls.env.ref("social_media_buffer.social_media_buffer")
        cls.account = cls.env["social.account"].create(
            {
                "name": "Nuvem Jr.",
                "username": "nuvemjr.ufsm",
                "media_id": cls.buffer_media.id,
                "remote_ref": "ch-ig-1",
                "access_token": "test-buffer-key",
                "buffer_organization_id": "org-1",
                "buffer_service": "instagram",
                "buffer_scheduling_type": "automatic",
            }
        )

    def _make_image(self, name="test.png"):
        return self.env["ir.attachment"].create(
            {
                "name": name,
                "raw": _SAMPLE_PNG_RAW,
                "mimetype": "image/png",
            }
        )

    def _make_video(self, name="test.mp4"):
        return self.env["ir.attachment"].create(
            {
                "name": name,
                "raw": _SAMPLE_MP4_RAW,
                "mimetype": "video/mp4",
            }
        )

    def test_instagram_validation_rules(self):
        post = self.env["social.post"].create(
            {
                "account_ids": [Command.set(self.account.ids)],
                "message": "No media yet",
            }
        )
        self.assertTrue(post.has_buffer_instagram)
        errors = post._get_post_errors("buffer")
        self.assertTrue(any("image or video" in err for err in errors))

        # Caption > 2200 chars
        post.message = "a" * 2201
        errors = post._get_post_errors("buffer")
        self.assertTrue(any("2200" in err for err in errors))

        # Reel requires 1 video and no images
        img = self._make_image()
        post.write(
            {
                "message": "Valid caption",
                "buffer_instagram_post_type": "reel",
                "image_ids": [Command.set(img.ids)],
            }
        )
        errors = post._get_post_errors("buffer")
        self.assertTrue(any("Reels require" in err for err in errors))

        # Story accepts only 1 media item
        img2 = self._make_image("test2.png")
        post.write(
            {
                "buffer_instagram_post_type": "story",
                "image_ids": [Command.set([img.id, img2.id])],
            }
        )
        errors = post._get_post_errors("buffer")
        self.assertTrue(any("single image or a single video" in err for err in errors))

        # Carousel accepts up to 10 images (11 fails)
        eleven = self.env["ir.attachment"].concat(
            *[self._make_image(f"c{i}.png") for i in range(11)]
        )
        post.write(
            {
                "buffer_instagram_post_type": "post",
                "image_ids": [Command.set(eleven.ids)],
            }
        )
        errors = post._get_post_errors("buffer")
        self.assertTrue(any("at most 10" in err for err in errors))

    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.upload_asset")
    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.create_post")
    def test_publish_immediate_and_scheduled(self, mock_create, mock_upload):
        mock_upload.return_value = "asset-img-1"
        mock_create.return_value = {
            "id": "buf-post-1",
            "status": "scheduled",
            "externalLink": "",
        }
        img = self._make_image()
        future = fields.Datetime.now() + timedelta(days=3)
        post = self.env["social.post"].create(
            {
                "account_ids": [Command.set(self.account.ids)],
                "message": "Scheduled post via Buffer",
                "image_ids": [Command.set(img.ids)],
                "send_post": "schedule",
                "send_post_date": future,
                "buffer_instagram_post_type": "post",
            }
        )
        post.action_create_post_account()

        self.assertEqual(post.state, "published")
        self.assertEqual(len(post.post_account_ids), 1)
        pa = post.post_account_ids[0]
        self.assertEqual(pa.remote_ref, "buf-post-1")
        self.assertEqual(pa.buffer_post_status, "scheduled")
        self.assertEqual(pa.state, "posted")

        kwargs = mock_create.call_args.kwargs
        self.assertEqual(kwargs["mode"], "customScheduled")
        self.assertTrue(kwargs["due_at"].endswith("Z"))
        self.assertEqual(kwargs["assets"], [{"image": {"id": "asset-img-1"}}])
        self.assertEqual(
            kwargs["metadata"],
            {"instagram": {"type": "post", "shouldShareToFeed": True}},
        )

        # Immediate Reel post
        vid = self._make_video()
        mock_upload.return_value = "asset-vid-1"
        mock_create.return_value = {"id": "buf-reel-2", "status": "sending"}
        reel = self.env["social.post"].create(
            {
                "account_ids": [Command.set(self.account.ids)],
                "message": "Reel test",
                "video_ids": [Command.set(vid.ids)],
                "send_post": "now",
                "buffer_instagram_post_type": "reel",
                "buffer_instagram_share_to_feed": False,
            }
        )
        reel.action_create_post_account()
        kwargs = mock_create.call_args.kwargs
        self.assertEqual(kwargs["mode"], "shareNow")
        self.assertIsNone(kwargs["due_at"])
        self.assertEqual(kwargs["assets"], [{"video": {"id": "asset-vid-1"}}])
        self.assertEqual(
            kwargs["metadata"],
            {"instagram": {"type": "reel", "shouldShareToFeed": False}},
        )

    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.upload_asset")
    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.create_post")
    def test_upload_scope_fallback_to_public_url(self, mock_create, mock_upload):
        self.env["ir.config_parameter"].sudo().set_str(
            "web.base.url", "https://erp.nuvemjr.com.br"
        )
        mock_upload.side_effect = BufferUploadScopeError("Missing assets:write")
        mock_create.return_value = {"id": "buf-post-url", "status": "scheduled"}
        img = self._make_image()
        post = self.env["social.post"].create(
            {
                "account_ids": [Command.set(self.account.ids)],
                "message": "Fallback URL test",
                "image_ids": [Command.set(img.ids)],
            }
        )
        post.action_create_post_account()
        assets = mock_create.call_args.kwargs["assets"]
        self.assertIn("url", assets[0]["image"])
        self.assertIn("/social_buffer/get_image/", assets[0]["image"]["url"])

    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.get_post")
    @patch("odoo.addons.social_media_buffer.buffer_client.BufferClient.delete_post")
    def test_check_exists_sync_and_delete(self, mock_delete, mock_get):
        pa = self.env["social.post.account"].create(
            {
                "account_id": self.account.id,
                "message": "Synced post",
                "remote_ref": "buf-post-99",
                "state": "posted",
                "buffer_post_status": "scheduled",
            }
        )
        mock_get.return_value = {
            "id": "buf-post-99",
            "status": "sent",
            "externalLink": "https://www.instagram.com/p/ABC123/",
            "sentAt": "2026-12-20T15:00:00.000Z",
        }
        self.assertTrue(pa._check_remote_post_exists())
        self.assertEqual(pa.buffer_post_status, "sent")
        self.assertEqual(pa.post_account_url, "https://www.instagram.com/p/ABC123/")

        # Fail-open on transient error
        mock_get.side_effect = RuntimeError("Network timeout")
        self.assertTrue(pa._check_remote_post_exists())

        # Gone when Buffer returns None
        mock_get.side_effect = None
        mock_get.return_value = None
        self.assertFalse(pa._check_remote_post_exists())

        # Delete
        mock_delete.return_value = "buf-post-99"
        res = pa._delete_post_account()
        self.assertTrue(res["success"])

    def test_signed_media_controller(self):
        img = self._make_image("ctrl.png")
        post = self.env["social.post"].create(
            {
                "account_ids": [Command.set(self.account.ids)],
                "message": "Controller test",
                "image_ids": [Command.set(img.ids)],
            }
        )
        # Ensure attachment is anchored to social.post (create does this)
        self.assertEqual(img.res_model, "social.post")
        self.assertEqual(img.res_id, post.id)

        valid_token = self.env["social.account"]._buffer_media_token(img.id)
        resp_bad = self.url_open(f"/social_buffer/get_image/{img.id}?token=invalid")
        self.assertEqual(resp_bad.status_code, 404)

        resp_ok = self.url_open(
            f"/social_buffer/get_image/{img.id}?token={valid_token}"
        )
        self.assertEqual(resp_ok.status_code, 200)

    @patch(
        "odoo.addons.social_media_buffer.buffer_client.BufferClient.get_channel_posts"
    )
    @patch(
        "odoo.addons.social_media_buffer.models.social_account.SocialAccount._download_buffer_asset_image",
        return_value=_SAMPLE_PNG_RAW,
    )
    def test_sync_30_days_posts_daily_stats_and_manual_followers(
        self, _mock_dl, mock_posts
    ):
        now = fields.Datetime.now()
        d1 = (now - timedelta(days=2)).strftime("%Y-%m-%dT12:00:00.000Z")
        d2 = (now - timedelta(days=5)).strftime("%Y-%m-%dT15:00:00.000Z")
        mock_posts.return_value = [
            {
                "id": "sync-post-1",
                "text": "Imported post 1",
                "status": "sent",
                "sentAt": d1,
                "externalLink": "https://www.instagram.com/p/SYNC1/",
                "assets": [
                    {
                        "id": "img-a1",
                        "mimeType": "image/png",
                        "source": "https://cdn.buffer.com/sync1.png",
                    }
                ],
                "metrics": [
                    {"type": "reactions", "value": 30, "unit": "count"},
                    {"type": "comments", "value": 5, "unit": "count"},
                    {"type": "impressions", "value": 500, "unit": "count"},
                    {"type": "follows", "value": 4, "unit": "count"},
                ],
            },
            {
                "id": "sync-post-2",
                "text": "Imported post 2",
                "status": "sent",
                "sentAt": d2,
                "externalLink": "https://www.instagram.com/p/SYNC2/",
                "assets": [
                    {
                        "id": "vid-a1",
                        "mimeType": "video/mp4",
                        "source": "https://cdn.buffer.com/sync2.mp4",
                    }
                ],
                "metrics": [
                    {"type": "reactions", "value": 20, "unit": "count"},
                    {"type": "shares", "value": 2, "unit": "count"},
                    {"type": "impressions", "value": 300, "unit": "count"},
                    {"type": "follows", "value": 3, "unit": "count"},
                ],
            },
        ]

        # Manual follower count edit
        self.account.write({"follower_count": 1680})
        self.assertEqual(self.account.follower_count, 1680)

        # First sync
        self.account.action_sync_buffer_posts()
        lines = self.env["social.post.account"].search(
            [
                ("account_id", "=", self.account.id),
                ("remote_ref", "in", ["sync-post-1", "sync-post-2"]),
            ]
        )
        self.assertEqual(len(lines), 2)
        self.assertEqual(self.account.buffer_new_follows_30d, 7)

        # Second sync must be idempotent (no duplicate posts or attachments)
        self.account.action_refresh_statistics()
        lines_after = self.env["social.post.account"].search(
            [
                ("account_id", "=", self.account.id),
                ("remote_ref", "in", ["sync-post-1", "sync-post-2"]),
            ]
        )
        self.assertEqual(len(lines_after), 2)
        p1 = lines_after.filtered(lambda l: l.remote_ref == "sync-post-1")
        self.assertEqual(len(p1.image_ids), 1)
        self.assertEqual(p1.like_count, 30)
        self.assertEqual(p1.buffer_follows_count, 4)

        p2 = lines_after.filtered(lambda l: l.remote_ref == "sync-post-2")
        self.assertTrue(p2.has_video)

        # Daily stats rows populated and visible in dashboard
        stats_rows = self.env["social.account.statistics"].search(
            [("account_id", "=", self.account.id)]
        )
        self.assertEqual(len(stats_rows), 2)
        self.assertEqual(sum(stats_rows.mapped("impression_count")), 800)
        self.assertEqual(sum(stats_rows.mapped("like_count")), 50)

        dashboard = self.env["social.account.statistics"].get_dashboard_data(
            period=30, account_id=self.account.id
        )
        self.assertEqual(dashboard["kpis"]["followers"], 1680)
        self.assertEqual(dashboard["kpis"]["impressions"], 800)
        self.assertEqual(len(dashboard["top_posts"]), 2)
        non_zero_series = [
            pt for pt in dashboard["series"] if pt["impressions"] or pt["engagement"]
        ]
        self.assertEqual(len(non_zero_series), 2)
