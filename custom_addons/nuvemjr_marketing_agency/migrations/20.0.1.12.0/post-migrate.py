from odoo import SUPERUSER_ID, api

from odoo.addons.nuvemjr_marketing_agency.hooks import ensure_project_appraisal_setup


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    ensure_project_appraisal_setup(env)
