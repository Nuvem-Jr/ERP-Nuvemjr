# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged

from ..models.social_account import BUFFER_PARAM_DEFAULT_API_KEY


@tagged("post_install", "-at_install")
class TestWizardBuffer(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buffer_media = cls.env.ref("social_media_buffer.social_media_buffer")

    @patch(
        "odoo.addons.social_media_buffer.buffer_client.BufferClient.list_all_channels"
    )
    @patch(
        "odoo.addons.social_media_buffer.models.social_account.SocialAccount._fetch_buffer_avatar",
        return_value=False,
    )
    def test_fetch_and_associate_channels(self, _mock_avatar, mock_list):
        mock_list.return_value = (
            [{"id": "org-1", "name": "Nuvem Jr."}],
            [
                {
                    "id": "ch-ig-100",
                    "name": "nuvemjr.ufsm",
                    "displayName": "Nuvem Jr.",
                    "service": "instagram",
                    "avatar": "",
                    "organizationId": "org-1",
                    "organizationName": "Nuvem Jr.",
                },
                {
                    "id": "ch-li-200",
                    "name": "nuvemjr-linkedin",
                    "displayName": "Nuvem Jr. LinkedIn",
                    "service": "linkedin",
                    "avatar": "",
                    "organizationId": "org-1",
                    "organizationName": "Nuvem Jr.",
                },
            ],
        )
        wizard = self.env["wizard.social.account"].create(
            {
                "media_id": self.buffer_media.id,
                "buffer_api_key": "secret-buffer-key",
                "buffer_save_api_key": True,
            }
        )
        # Associating before fetching should raise a clear error
        with self.assertRaises(UserError):
            wizard.action_associate_social_account()

        action = wizard.action_buffer_fetch_channels()
        self.assertEqual(action["res_id"], wizard.id)
        self.assertEqual(len(wizard.buffer_channel_ids), 2)

        # Link only the Instagram channel
        wizard.buffer_channel_ids.filtered(
            lambda l: l.channel_id == "ch-li-200"
        ).selected = False
        result = wizard.action_associate_social_account()
        self.assertEqual(result["tag"], "reload")

        account = self.env["social.account"].search(
            [("media_type", "=", "buffer"), ("remote_ref", "=", "ch-ig-100")]
        )
        self.assertEqual(len(account), 1)
        self.assertEqual(account.buffer_service, "instagram")
        self.assertEqual(account.sudo().buffer_organization_id, "org-1")
        self.assertEqual(account.display_name, "[BUFFER - INSTAGRAM] Nuvem Jr.")
        self.assertEqual(
            account.web_url, "https://www.instagram.com/nuvemjr.ufsm"
        )
        self.assertEqual(
            self.env["ir.config_parameter"]
            .sudo()
            .get_str(BUFFER_PARAM_DEFAULT_API_KEY),
            "secret-buffer-key",
        )
