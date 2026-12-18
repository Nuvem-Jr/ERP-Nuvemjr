from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def color_scheme(self):
        """Retorna o esquema de cores ativo ('dark' ou 'light') para o webclient."""
        cookie_scheme = request.cookies.get("color_scheme") if request else None
        if cookie_scheme in ("dark", "light"):
            return cookie_scheme
        if request and request.session.uid:
            if bool(getattr(self.env.user, "social_dark_mode", False)):
                request.future_response.set_cookie(
                    "color_scheme", "dark", max_age=31536000
                )
                return "dark"
        return "light"

    def _get_nuvemjr_home_action_id(self, user=None):
        """Resolve a ação inicial do usuário interno com base em prioridade.

        Ordem de resolução:
        1. ``action_id`` individual do usuário (se preenchido, prevalece).
        2. ``home_action_id`` dos grupos do usuário (``user.sudo().all_group_ids``),
           escolhendo o menor ``(home_action_priority, sequence, id)``.
        3. ``False`` (fallback padrão -> painel de apps do ``muk_web_theme``).
        """
        user = (user or self.env.user).sudo()
        if not user or not user._is_internal():
            return False
        if user.action_id:
            return user.action_id.id
        candidate_groups = user.all_group_ids.filtered(lambda g: g.home_action_id)
        if not candidate_groups:
            return False
        best_group = candidate_groups.sorted(
            key=lambda g: (g.home_action_priority, g.sequence, g.id)
        )[0]
        return best_group.home_action_id.id

    def session_info(self):
        """Expõe color_scheme e resolve home_action_id por grupo no webclient."""
        result = super().session_info()
        result["color_scheme"] = self.color_scheme()
        user = self.env.user
        if user and user._is_internal():
            home_action_id = self._get_nuvemjr_home_action_id(user)
            result["home_action_id"] = home_action_id
        return result

    def get_frontend_session_info(self):
        """Expõe o nome do usuário autenticado para o cartão de portal da página inicial."""
        session_info = super().get_frontend_session_info()
        user = self.env.user
        if session_info.get("uid") and user and not user._is_public():
            session_info["user_name"] = user.name
        return session_info
