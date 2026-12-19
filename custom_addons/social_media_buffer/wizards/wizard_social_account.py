# Copyright 2026 Nuvem Jr.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command, api, fields, models
from odoo.exceptions import UserError

from ..buffer_client import BufferClient
from ..models.social_account import (
    BUFFER_PARAM_DEFAULT_API_KEY,
    BUFFER_SERVICES,
    _normalize_buffer_service,
)


class WizardSocialAccountBufferChannel(models.TransientModel):
    """Selectable channel returned by Buffer's GraphQL API."""

    _name = "wizard.social.account.buffer.channel"
    _description = "Buffer Channel Selection Line"

    wizard_id = fields.Many2one(
        "wizard.social.account", required=True, ondelete="cascade"
    )
    selected = fields.Boolean(string="Link", default=True)
    channel_id = fields.Char(string="Channel ID", required=True, readonly=True)
    organization_id = fields.Char(string="Organization ID", readonly=True)
    organization_name = fields.Char(string="Organization", readonly=True)
    name = fields.Char(string="Channel Name", readonly=True)
    username = fields.Char(string="Handle / Username", readonly=True)
    service = fields.Selection(BUFFER_SERVICES, string="Network", readonly=True)
    avatar_url = fields.Char(readonly=True)
    scheduling_type = fields.Selection(
        [
            ("automatic", "Automatic"),
            ("notification", "Notification"),
        ],
        string="Scheduling",
        default="automatic",
    )
    already_linked = fields.Boolean(string="Already Linked", readonly=True)


class WizardSocialAccount(models.TransientModel):
    """Extend the association wizard with Buffer API key discovery."""

    _inherit = "wizard.social.account"

    buffer_api_key = fields.Char(
        string="Buffer API Key",
        default=lambda self: self._default_buffer_api_key(),
        help="Personal API key generated at publish.buffer.com / developers.buffer.com.",
    )
    buffer_save_api_key = fields.Boolean(
        string="Save as default Buffer API Key",
        default=True,
        help="Store this API key in System Parameters so administrators can link "
        "additional Buffer channels without pasting it again.",
    )
    buffer_scheduling_type = fields.Selection(
        [
            ("automatic", "Automatic"),
            ("notification", "Notification (Mobile Reminder)"),
        ],
        string="Scheduling Type",
        default="automatic",
    )
    buffer_channel_ids = fields.One2many(
        "wizard.social.account.buffer.channel",
        "wizard_id",
        string="Buffer Channels",
    )
    buffer_channels_fetched = fields.Boolean(default=False)

    @api.model
    def _default_buffer_api_key(self):
        if self.env.user.has_group("base.group_system"):
            return (
                self.env["ir.config_parameter"]
                .sudo()
                .get_str(BUFFER_PARAM_DEFAULT_API_KEY, default="")
                or False
            )
        return False

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get("social_update_account") and self.env.context.get(
            "default_account_id"
        ):
            account = self.env["social.account"].browse(
                self.env.context["default_account_id"]
            )
            if account.media_type == "buffer":
                res["buffer_scheduling_type"] = (
                    account.buffer_scheduling_type or "automatic"
                )
        return res

    def _reopen_wizard_action(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Associate %(media)s account", media=self.media_id.name),
            "res_model": "wizard.social.account",
            "res_id": self.id,
            "views": [[False, "form"]],
            "target": "new",
            "context": dict(self.env.context),
        }

    def action_buffer_fetch_channels(self):
        """Fetch organizations and channels from Buffer using ``buffer_api_key``."""
        self.ensure_one()
        api_key = (self.buffer_api_key or "").strip()
        if not api_key:
            raise UserError(self.env._("Please enter your Buffer API Key first."))

        client = BufferClient(api_key)
        _orgs, channels = client.list_all_channels()
        if not channels:
            raise UserError(
                self.env._(
                    "No channels were found in the Buffer account associated with "
                    "this API key."
                )
            )

        existing_refs = set(
            self.env["social.account"]
            .sudo()
            .with_context(active_test=False)
            .search(
                [
                    ("media_type", "=", "buffer"),
                    ("remote_ref", "in", [str(ch.get("id")) for ch in channels]),
                ]
            )
            .mapped("remote_ref")
        )

        lines = [Command.clear()]
        for ch in channels:
            channel_id = str(ch.get("id"))
            is_linked = channel_id in existing_refs
            lines.append(
                Command.create(
                    {
                        "selected": not is_linked or len(channels) == 1,
                        "channel_id": channel_id,
                        "organization_id": ch.get("organizationId") or "",
                        "organization_name": ch.get("organizationName") or "",
                        "name": ch.get("displayName") or ch.get("name") or channel_id,
                        "username": ch.get("name") or "",
                        "service": _normalize_buffer_service(ch.get("service")),
                        "avatar_url": ch.get("avatar") or "",
                        "scheduling_type": self.buffer_scheduling_type or "automatic",
                        "already_linked": is_linked,
                    }
                )
            )
        self.write(
            {
                "buffer_channel_ids": lines,
                "buffer_channels_fetched": True,
            }
        )
        return self._reopen_wizard_action()

    def _action_valid_add_account(self):
        if self.media_type != "buffer":
            return super()._action_valid_add_account()
        if not (self.buffer_api_key or "").strip():
            raise UserError(self.env._("Please enter your Buffer API Key."))
        selected = self.buffer_channel_ids.filtered("selected")
        if not selected:
            raise UserError(
                self.env._(
                    "Fetch your Buffer channels and select at least one channel "
                    "to link."
                )
            )
        return True

    def _action_add_account(self):
        if self.media_type != "buffer":
            return super()._action_add_account()
        self.ensure_one()
        api_key = self.buffer_api_key.strip()
        selected = self.buffer_channel_ids.filtered("selected")
        SocialAccount = self.env["social.account"]
        linked = SocialAccount.browse()

        for line in selected:
            values = {
                "name": line.name or line.username or line.channel_id,
                "username": line.username or line.name,
                "media_id": self.media_id.id,
                "remote_ref": line.channel_id,
                "access_token": api_key,
                "buffer_organization_id": line.organization_id,
                "buffer_service": line.service or "other",
                "buffer_scheduling_type": line.scheduling_type or "automatic",
                "last_update_account": fields.Datetime.now(),
                "need_update": False,
            }
            avatar = SocialAccount._fetch_buffer_avatar(line.avatar_url)
            if avatar:
                values["image_1920"] = avatar
            linked |= SocialAccount._associate_account(
                "buffer",
                line.channel_id,
                values,
                username=line.username,
            )

        if self.buffer_save_api_key and self.env.user.has_group("base.group_system"):
            self.env["ir.config_parameter"].sudo().set_str(
                BUFFER_PARAM_DEFAULT_API_KEY, api_key
            )

        self._notify_user_client(
            notif_type="social_form_success",
            notif_message=self.env._(
                "Linked %(count)s Buffer channel(s): %(names)s",
                count=len(linked),
                names=", ".join(linked.mapped("name")),
            ),
            media="buffer",
            account_name="Buffer",
        )
        return {
            "type": "ir.actions.client",
            "tag": "reload",
        }

    def _update_account(self):
        if self.media_type != "buffer":
            return super()._update_account()
        self.ensure_one()
        account = self.account_id
        vals = {
            "buffer_scheduling_type": self.buffer_scheduling_type or "automatic",
            "last_update_account": fields.Datetime.now(),
        }
        if self.update_keys or self.update_token:
            new_key = (self.buffer_api_key or "").strip()
            if not new_key:
                raise UserError(self.env._("Please enter the new Buffer API Key."))
            # Validate new API key before saving
            BufferClient(new_key).get_organizations()
            vals["access_token"] = new_key
            if self.buffer_save_api_key and self.env.user.has_group(
                "base.group_system"
            ):
                self.env["ir.config_parameter"].sudo().set_str(
                    BUFFER_PARAM_DEFAULT_API_KEY, new_key
                )
        account.sudo().write(vals)
        account._update_account_data()
        return {"type": "ir.actions.act_window_close"}
