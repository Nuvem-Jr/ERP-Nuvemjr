from odoo import http
from odoo.http import request

from odoo.addons.website.controllers.main import Website


class NuvemJrWebsite(Website):
    """Redireciona usuários internos autenticados da raiz (/) para o backend."""

    @http.route("/", auth="public", website=True, sitemap=Website.sitemap_index)
    def index(self, **kw):
        user = request.env.user
        bypass_redirect = (
            kw.get("site") == "1"
            or "enable_editor" in kw
            or request.params.get("site") == "1"
            or "enable_editor" in request.params
        )
        if user and not user._is_public() and user._is_internal() and not bypass_redirect:
            home_action_id = request.env["ir.http"]._get_nuvemjr_home_action_id(user)
            target = "/odoo" if home_action_id else "/odoo?open_apps=1"
            return request.redirect(target)
        return super().index(**kw)
