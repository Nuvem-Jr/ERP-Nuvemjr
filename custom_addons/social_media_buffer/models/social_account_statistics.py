# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime, time, timedelta

from odoo import api, fields, models


class SocialAccountStatistics(models.Model):
    """Include imported Buffer publications in the statistics dashboard KPI."""

    _inherit = "social.account.statistics"

    @api.model
    def get_dashboard_data(self, period=30, account_id=False):
        data = super().get_dashboard_data(period=period, account_id=account_id)
        period = max(1, min(int(period or 30), 365))
        today = fields.Date.context_today(self)
        date_from = today - timedelta(days=period - 1)
        imported_domain = [
            ("media_type", "=", "buffer"),
            ("post_id", "=", False),
            ("state", "=", "posted"),
            ("published_date", ">=", datetime.combine(date_from, time.min)),
        ]
        if account_id:
            imported_domain.append(("account_id", "=", int(account_id)))
        imported_count = self.env["social.post.account"].search_count(imported_domain)
        if imported_count and isinstance(data.get("kpis"), dict):
            data["kpis"]["posts"] = (data["kpis"].get("posts") or 0) + imported_count
        return data
