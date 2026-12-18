import logging

from odoo import Command, api, fields, models

_logger = logging.getLogger(__name__)

NUVEMJR_GOOGLE_OAUTH_DOMAIN = "nuvemjr.com.br"


class ResUsers(models.Model):
    _inherit = "res.users"

    sidebar_type = fields.Selection(
        selection=[
            ("invisible", "Oculta"),
            ("small", "Compacta"),
            ("large", "Grande"),
        ],
        string="Barra Lateral",
        default="invisible",
    )
    chatter_position = fields.Selection(
        selection=[
            ("side", "Lateral"),
            ("bottom", "Inferior"),
        ],
        string="Posição do Chatter",
    )
    dialog_size = fields.Selection(
        selection=[
            ("minimize", "Normal"),
            ("maximize", "Maximizado"),
        ],
        string="Tamanho das Janelas",
    )

    is_nuvemjr_conselheiro = fields.Boolean(
        string="Conselheiro Nuvem Jr.",
        compute="_compute_is_nuvemjr_conselheiro",
    )

    def _compute_is_nuvemjr_conselheiro(self):
        """Identifica usuários ativos na role Conselheiro sem privilégio de Admin do Sistema."""
        conselheiro_group = self.env.ref(
            "nuvemjr_marketing_agency.group_nuvemjr_conselheiro",
            raise_if_not_found=False,
        )
        system_group = self.env.ref("base.group_system", raise_if_not_found=False)
        for user in self:
            if not conselheiro_group or user._is_superuser():
                user.is_nuvemjr_conselheiro = False
                continue
            group_ids = set(user._get_group_ids())
            is_system = bool(system_group and system_group.id in group_ids)
            user.is_nuvemjr_conselheiro = (conselheiro_group.id in group_ids) and not is_system

    def action_apply_nuvemjr_alumni_role(self):
        """Limpa todas as roles anteriores e aplica exclusivamente a role Alumni (Portal)."""
        role_alumni = self.env.ref("nuvemjr_marketing_agency.role_nuvemjr_alumni")
        for user in self.sudo():
            user.with_context(skip_nuvemjr_privilege_check=True).write(
                {
                    "active": True,
                    "notification_type": "email",
                    "role_line_ids": [
                        Command.clear(),
                        Command.create({"role_id": role_alumni.id, "is_hr_managed": True}),
                    ],
                }
            )
            user.set_groups_from_roles(force=True)

    def action_apply_nuvemjr_conselheiro_role(self):
        """Limpa todas as roles anteriores e aplica exclusivamente a role Conselheiro."""
        role_conselheiro = self.env.ref("nuvemjr_marketing_agency.role_nuvemjr_conselheiro")
        for user in self.sudo():
            user.with_context(skip_nuvemjr_privilege_check=True).write(
                {
                    "active": True,
                    "role_line_ids": [
                        Command.clear(),
                        Command.create({"role_id": role_conselheiro.id, "is_hr_managed": True}),
                    ],
                }
            )
            user.set_groups_from_roles(force=True)

    @api.model
    def _try_link_existing_nuvemjr_google_user(self, provider, oauth_uid, validation):
        """Vincula com segurança um usuário ativo @nuvemjr.com.br já existente no 1º login Google."""
        if not oauth_uid:
            return False
        if validation.get("email_verified") is not True:
            return False

        email = (validation.get("email") or "").strip().lower()
        domain_suffix = f"@{NUVEMJR_GOOGLE_OAUTH_DOMAIN}"
        if not email.endswith(domain_suffix):
            return False

        hosted_domain = validation.get("hd")
        if hosted_domain and str(hosted_domain).strip().lower() != NUVEMJR_GOOGLE_OAUTH_DOMAIN:
            return False

        Users = self.sudo()
        existing_binding = Users.with_context(active_test=False).search(
            [("oauth_provider_id", "=", provider), ("oauth_uid", "=", oauth_uid)],
            limit=1,
        )
        if existing_binding:
            return False

        candidates = Users.with_context(active_test=True).search(
            [("login", "=ilike", email)],
            limit=2,
        )
        if len(candidates) != 1:
            return False

        candidate = candidates[0]
        if candidate.oauth_uid or candidate.oauth_provider_id:
            return False

        candidate.write(
            {
                "oauth_provider_id": provider,
                "oauth_uid": oauth_uid,
            }
        )
        _logger.info(
            "Vinculada conta Google OAuth ao usuário existente %s (id=%s).",
            candidate.login,
            candidate.id,
        )
        return True

    @api.model
    def _auth_oauth_signin(self, provider, validation, params):
        google_provider = self.env.ref("auth_oauth.provider_google", raise_if_not_found=False)
        if google_provider and provider == google_provider.id:
            oauth_uid = validation.get("user_id")
            if oauth_uid:
                self._try_link_existing_nuvemjr_google_user(provider, oauth_uid, validation)
        return super()._auth_oauth_signin(provider, validation, params)
