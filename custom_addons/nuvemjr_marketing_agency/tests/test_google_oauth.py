import json

from odoo.exceptions import AccessDenied
from odoo.tests import TransactionCase, tagged

from odoo.addons.nuvemjr_marketing_agency.hooks import ensure_google_oauth_setup


@tagged("post_install", "-at_install")
class TestGoogleOAuth(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.google_provider = cls.env.ref("auth_oauth.provider_google")
        cls.openerp_provider = cls.env.ref("auth_oauth.provider_openerp")
        cls.Users = cls.env["res.users"].with_context(
            no_reset_password=True,
            skip_nuvemjr_role_sync=True,
            skip_nuvemjr_privilege_check=True,
        )

    def _signin(self, validation, access_token="tok-test-123"):
        params = {
            "access_token": access_token,
            "state": json.dumps({"d": self.env.cr.dbname, "p": self.google_provider.id, "r": "/web"}),
        }
        return self.env["res.users"].sudo()._auth_oauth_signin(
            self.google_provider.id,
            validation,
            params,
        )

    def test_ensure_google_oauth_setup_preserves_google_client_id(self):
        self.openerp_provider.write({"enabled": True})
        self.google_provider.write({"enabled": True, "client_id": "test-client-id.apps.googleusercontent.com"})
        icp = self.env["ir.config_parameter"].sudo()
        icp.set_bool("auth_oauth.authorization_header", False)
        icp.set_str("auth_signup.invitation_scope", "b2c")

        ensure_google_oauth_setup(self.env)

        self.assertFalse(self.openerp_provider.enabled)
        self.assertTrue(self.google_provider.enabled)
        self.assertEqual(self.google_provider.client_id, "test-client-id.apps.googleusercontent.com")
        self.assertTrue(icp.get_bool("auth_oauth.authorization_header"))
        self.assertEqual(icp.get_str("auth_signup.invitation_scope"), "b2b")

    def test_auto_links_existing_active_nuvemjr_user(self):
        user = self.Users.create(
            {
                "name": "Teste OAuth Nuvem",
                "login": "teste.oauth@nuvemjr.com.br",
                "email": "teste.oauth@nuvemjr.com.br",
            }
        )
        login = self._signin(
            {
                "user_id": "google-sub-001",
                "email": "Teste.OAuth@nuvemjr.com.br",
                "email_verified": True,
                "hd": "nuvemjr.com.br",
                "name": "Teste OAuth Nuvem",
            }
        )
        self.assertEqual(login, user.login)
        self.assertEqual(user.oauth_provider_id, self.google_provider)
        self.assertEqual(user.oauth_uid, "google-sub-001")

    def test_rejects_unverified_email(self):
        user = self.Users.create(
            {
                "name": "Unverified OAuth",
                "login": "unverified.oauth@nuvemjr.com.br",
                "email": "unverified.oauth@nuvemjr.com.br",
            }
        )
        with self.assertRaises(AccessDenied):
            self._signin(
                {
                    "user_id": "google-sub-002",
                    "email": "unverified.oauth@nuvemjr.com.br",
                    "email_verified": False,
                    "hd": "nuvemjr.com.br",
                }
            )
        self.assertFalse(user.oauth_uid)

    def test_rejects_wrong_hosted_domain(self):
        user = self.Users.create(
            {
                "name": "Wrong HD OAuth",
                "login": "wronghd.oauth@nuvemjr.com.br",
                "email": "wronghd.oauth@nuvemjr.com.br",
            }
        )
        with self.assertRaises(AccessDenied):
            self._signin(
                {
                    "user_id": "google-sub-003",
                    "email": "wronghd.oauth@nuvemjr.com.br",
                    "email_verified": True,
                    "hd": "evil.example",
                }
            )
        self.assertFalse(user.oauth_uid)

    def test_rejects_external_domain_without_invite(self):
        self.env["ir.config_parameter"].sudo().set_str("auth_signup.invitation_scope", "b2b")
        with self.assertRaises(AccessDenied):
            self._signin(
                {
                    "user_id": "google-sub-004",
                    "email": "stranger@gmail.com",
                    "email_verified": True,
                }
            )
        self.assertFalse(self.Users.search([("login", "=", "stranger@gmail.com")]))

    def test_does_not_link_archived_user(self):
        user = self.Users.create(
            {
                "name": "Archived OAuth",
                "login": "archived.oauth@nuvemjr.com.br",
                "email": "archived.oauth@nuvemjr.com.br",
                "active": False,
            }
        )
        self.env["ir.config_parameter"].sudo().set_str("auth_signup.invitation_scope", "b2b")
        with self.assertRaises(AccessDenied):
            self._signin(
                {
                    "user_id": "google-sub-005",
                    "email": "archived.oauth@nuvemjr.com.br",
                    "email_verified": True,
                    "hd": "nuvemjr.com.br",
                }
            )
        self.assertFalse(user.active)
        self.assertFalse(user.oauth_uid)

    def test_does_not_overwrite_existing_oauth_binding(self):
        user = self.Users.create(
            {
                "name": "Bound OAuth",
                "login": "bound.oauth@nuvemjr.com.br",
                "email": "bound.oauth@nuvemjr.com.br",
                "oauth_provider_id": self.google_provider.id,
                "oauth_uid": "google-sub-original",
            }
        )
        self.env["ir.config_parameter"].sudo().set_str("auth_signup.invitation_scope", "b2b")
        with self.assertRaises(AccessDenied):
            self._signin(
                {
                    "user_id": "google-sub-attacker",
                    "email": "bound.oauth@nuvemjr.com.br",
                    "email_verified": True,
                    "hd": "nuvemjr.com.br",
                }
            )
        self.assertEqual(user.oauth_uid, "google-sub-original")
