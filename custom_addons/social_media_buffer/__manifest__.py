# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Social Media Buffer",
    "summary": "Integration with Buffer's GraphQL API (Instagram Feed/Reels/Stories and other Buffer channels).",
    "version": "20.0.1.0.0",
    "category": "Social Network",
    "development_status": "Beta",
    "license": "AGPL-3",
    "author": "Nuvem Jr.",
    "depends": [
        "social_media_base",
    ],
    "data": [
        "security/ir.access.csv",
        "data/social_media_data.xml",
        "views/social_account_views.xml",
        "views/social_post_views.xml",
        "wizards/wizard_social_account.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "social_media_buffer/static/src/xml/statistics_dashboard_pt_br.xml",
        ],
    },
    "external_dependencies": {
        "python": [
            "requests",
        ],
    },
    "excludes": ["social"],
    "uninstall_hook": "uninstall_hook",
    "installable": True,
}
