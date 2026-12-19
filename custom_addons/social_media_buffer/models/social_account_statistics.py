# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime, time, timedelta

from odoo import api, fields, models


class SocialAccountStatistics(models.Model):
    """Fixes Odoo 20 ``date:day`` tuple handling and imported Buffer post count."""

    _inherit = "social.account.statistics"

    @api.model
    def get_dashboard_data(self, period=30, account_id=False):
        data = super().get_dashboard_data(period=period, account_id=account_id)
        period = max(1, min(int(period or 30), 365))
        today = fields.Date.context_today(self)
        date_from = today - timedelta(days=period - 1)

        # Fix Odoo 20 formatted_read_group("date:day") returning tuples like
        # ('2026-12-04', '04 dez. 2026') instead of date objects or ISO strings,
        # which caused social_media_base's str(day)[:10] to miss every chart point.
        domain = [("date", ">=", date_from)]
        if account_id:
            domain.append(("account_id", "=", int(account_id)))
        groups = self.formatted_read_group(
            domain,
            ["date:day"],
            [
                "impression_count:sum",
                "engagement_percent:avg",
            ],
        )
        by_day = {}
        for group in groups:
            raw_day = group.get("date:day")
            if isinstance(raw_day, (list, tuple)) and raw_day:
                raw_day = raw_day[0]
            day_key = (
                raw_day.strftime("%Y-%m-%d")
                if hasattr(raw_day, "strftime")
                else str(raw_day)[:10]
            )
            by_day[day_key] = {
                "impressions": group.get("impression_count:sum") or 0,
                "engagement": group.get("engagement_percent:avg") or 0,
            }
        series = []
        for offset in range(period):
            day = date_from + timedelta(days=offset)
            key = fields.Date.to_string(day)
            values = by_day.get(key, {})
            series.append(
                {
                    "date": key,
                    "impressions": values.get("impressions", 0),
                    "engagement": values.get("engagement", 0),
                }
            )
        data["series"] = series

        # Include imported Buffer publications (post_id = False) in the Posts KPI.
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
