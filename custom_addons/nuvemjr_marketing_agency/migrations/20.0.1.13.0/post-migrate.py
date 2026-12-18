from odoo import SUPERUSER_ID, api

from odoo.addons.nuvemjr_marketing_agency.hooks import ensure_google_oauth_setup


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    ensure_google_oauth_setup(env)
