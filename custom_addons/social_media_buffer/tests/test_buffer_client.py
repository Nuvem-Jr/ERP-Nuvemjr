# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from odoo.exceptions import UserError
from odoo.tests.common import BaseCase, tagged

from odoo.addons.social_media_base.exceptions import SocialCredentialsError

from ..buffer_client import (
    BufferClient,
    BufferNotFoundError,
    BufferUploadScopeError,
    parse_post_metrics,
)


def _mock_response(status_code=200, json_data=None, text="", headers=None):
    response = MagicMock()
    response.status_code = status_code
    response.headers = headers or {}
    response.text = text
    if json_data is not None:
        response.json.return_value = json_data
    else:
        response.json.side_effect = ValueError("No JSON")
    return response


@tagged("post_install", "-at_install")
class TestBufferClient(BaseCase):
    def test_missing_api_key_raises_credentials_error(self):
        with self.assertRaises(SocialCredentialsError):
            BufferClient("")

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_http_401_raises_credentials_error(self, mock_post):
        mock_post.return_value = _mock_response(status_code=401, text="Unauthorized")
        client = BufferClient("bad-key")
        with self.assertRaises(SocialCredentialsError):
            client.get_organizations()

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_list_all_channels(self, mock_post):
        mock_post.side_effect = [
            _mock_response(
                json_data={
                    "data": {
                        "account": {
                            "organizations": [{"id": "org-1", "name": "Nuvem Jr."}]
                        }
                    }
                }
            ),
            _mock_response(
                json_data={
                    "data": {
                        "channels": [
                            {
                                "id": "ch-ig-1",
                                "name": "nuvemjr",
                                "displayName": "Nuvem Jr. IG",
                                "service": "instagram",
                                "avatar": "https://cdn.buffer.com/avatar.png",
                            }
                        ]
                    }
                }
            ),
        ]
        orgs, channels = BufferClient("valid-key").list_all_channels()
        self.assertEqual(len(orgs), 1)
        self.assertEqual(len(channels), 1)
        self.assertEqual(channels[0]["id"], "ch-ig-1")
        self.assertEqual(channels[0]["organizationId"], "org-1")
        self.assertEqual(channels[0]["organizationName"], "Nuvem Jr.")

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_create_post_mutation_error(self, mock_post):
        mock_post.return_value = _mock_response(
            json_data={
                "data": {
                    "createPost": {
                        "__typename": "InvalidInputError",
                        "message": "Image aspect ratio is not supported",
                    }
                }
            }
        )
        with self.assertRaisesRegex(UserError, "aspect ratio"):
            BufferClient("valid-key").create_post(
                channel_id="ch-1", text="Hello", mode="shareNow"
            )

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_delete_post_success_and_not_found(self, mock_post):
        mock_post.return_value = _mock_response(
            json_data={
                "data": {
                    "deletePost": {
                        "__typename": "DeletePostSuccess",
                        "id": "post-123",
                    }
                }
            }
        )
        deleted_id = BufferClient("valid-key").delete_post("post-123")
        self.assertEqual(deleted_id, "post-123")

        mock_post.return_value = _mock_response(
            json_data={
                "data": {
                    "deletePost": {
                        "__typename": "NotFoundError",
                        "message": "Post not found",
                    }
                }
            }
        )
        with self.assertRaises(BufferNotFoundError):
            BufferClient("valid-key").delete_post("post-missing")

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_upload_asset_json_and_location_and_scope_error(self, mock_post):
        mock_post.return_value = _mock_response(
            status_code=201,
            json_data={"id": "asset-json-1"},
        )
        client = BufferClient("valid-key")
        self.assertEqual(
            client.upload_asset("photo.jpg", "org-1", b"imgbytes", "image/jpeg"),
            "asset-json-1",
        )

        mock_post.return_value = _mock_response(
            status_code=201,
            headers={"Location": "https://uploads.buffer.com/uploads/asset-loc-2"},
        )
        self.assertEqual(
            client.upload_asset("photo.jpg", "org-1", b"imgbytes", "image/jpeg"),
            "asset-loc-2",
        )

        mock_post.return_value = _mock_response(
            status_code=403, text="Missing assets:write scope"
        )
        with self.assertRaises(BufferUploadScopeError):
            client.upload_asset("photo.jpg", "org-1", b"imgbytes", "image/jpeg")

    def test_parse_post_metrics(self):
        metrics = [
            {"type": "reactions", "value": 42, "unit": "count"},
            {"type": "comments", "value": 7, "unit": "count"},
            {"type": "shares", "value": 3, "unit": "count"},
            {"type": "clicks", "value": 10, "unit": "count"},
            {"type": "impressions", "value": 1000, "unit": "count"},
            {"type": "follows", "value": 5, "unit": "count"},
            {"type": "engagement_rate", "value": 6.2, "unit": "percentage"},
        ]
        parsed = parse_post_metrics(metrics)
        self.assertEqual(parsed["like_count"], 42)
        self.assertEqual(parsed["comment_count"], 7)
        self.assertEqual(parsed["share_count"], 3)
        self.assertEqual(parsed["click_count"], 10)
        self.assertEqual(parsed["impression_count"], 1000)
        self.assertEqual(parsed["buffer_follows_count"], 5)
        self.assertAlmostEqual(parsed["engagement"], 0.062, places=4)

    @patch("odoo.addons.social_media_buffer.buffer_client.requests.post")
    def test_get_channel_posts_cutoff_and_metrics_fallback(self, mock_post):
        now = datetime.now(timezone.utc)
        recent_iso = (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        old_iso = (now - timedelta(days=45)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        mock_post.side_effect = [
            # First call fails with insights scope error -> triggers fallback
            _mock_response(
                json_data={
                    "errors": [
                        {"message": "Cannot query field 'metrics' on type 'Post'."}
                    ]
                }
            ),
            _mock_response(
                json_data={
                    "data": {
                        "posts": {
                            "edges": [
                                {"node": {"id": "p-recent", "sentAt": recent_iso, "text": "Recent"}},
                                {"node": {"id": "p-old", "sentAt": old_iso, "text": "Old"}},
                            ],
                            "pageInfo": {"hasNextPage": True, "endCursor": "cur-1"},
                        }
                    }
                }
            ),
        ]
        posts = BufferClient("valid-key").get_channel_posts(
            organization_id="org-1",
            channel_id="ch-1",
            since_dt=now - timedelta(days=30),
        )
        self.assertEqual([p["id"] for p in posts], ["p-recent"])
        self.assertEqual(mock_post.call_count, 2)
