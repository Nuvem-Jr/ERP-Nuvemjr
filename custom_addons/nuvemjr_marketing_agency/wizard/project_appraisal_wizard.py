from dateutil.relativedelta import relativedelta
from markupsafe import Markup

from odoo import Command, api, fields, models
from odoo.exceptions import AccessError, UserError


class NuvemjrProjectAppraisalWizard(models.TransientModel):
    _name = "nuvemjr.project.appraisal.wizard"
    _inherit = ["hr.mixin"]
    _description = "Gerar Avaliações de Projeto"

    project_id = fields.Many2one(
        "project.project",
        string="Projeto",
        required=True,
        readonly=True,
    )
    date_close = fields.Date(
        string="Data Limite",
        required=True,
        default=lambda self: fields.Date.context_today(self) + relativedelta(days=14),
    )
    confirm_immediately = fields.Boolean(
        string="Confirmar e notificar imediatamente",
        default=False,
        help="Quando marcado, confirma as avaliações geradas e notifica avaliados e avaliadores por e-mail/atividade.",
    )
    line_ids = fields.One2many(
        "nuvemjr.project.appraisal.wizard.line",
        "wizard_id",
        string="Membros da Equipe",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        project_id = (
            res.get("project_id")
            or self.env.context.get("default_project_id")
            or self.env.context.get("active_id")
        )
        if not project_id:
            return res

        project = self.env["project.project"].browse(project_id)
        if not project.exists():
            return res
        if not project.can_generate_project_appraisals:
            raise AccessError(
                self.env._("Você não tem permissão para gerar avaliações neste projeto.")
            )

        res["project_id"] = project.id
        user = self.env.user
        is_full_scope = user.has_group(
            "hr_appraisal_oca.group_appraisal_hr_officer"
        ) or user.has_group("project.group_project_manager")

        members = project.sudo().nuvemjr_member_ids.filtered(
            lambda m: m.active and m.employee_id and m.employee_id.active
        )
        if not is_full_scope:
            members = members.filtered(lambda m: m.role == "projetista")

        open_appraisals = (
            self.env["hr.appraisal"]
            .sudo()
            .search(
                [
                    ("project_id", "=", project.id),
                    ("state", "in", ["1_new", "2_pending"]),
                ]
            )
        )
        open_emp_ids = set(open_appraisals.mapped("employee_id").ids)

        Appraisal = self.env["hr.appraisal"]
        line_commands = []
        for member in members:
            managers = Appraisal._get_project_appraisal_managers(
                project, member.employee_id, member.role
            )
            template = Appraisal._get_project_appraisal_template(member.role)
            warnings = []
            if member.employee_id.id in open_emp_ids:
                warnings.append("Já possui avaliação em aberto neste projeto")
            if not managers:
                warnings.append("Sem avaliador padrão — defina manualmente")
            line_commands.append(
                Command.create(
                    {
                        "selected": not bool(warnings),
                        "employee_id": member.employee_id.id,
                        "project_role": member.role,
                        "manager_ids": [Command.set(managers.ids)],
                        "appraisal_template_id": template.id if template else False,
                        "warning_note": "; ".join(warnings) if warnings else False,
                    }
                )
            )
        res["line_ids"] = line_commands
        return res

    def action_generate(self):
        self.ensure_one()
        project = self.project_id
        if not project.can_generate_project_appraisals:
            raise AccessError(
                self.env._("Você não tem permissão para gerar avaliações neste projeto.")
            )

        selected_lines = self.line_ids.filtered("selected")
        if not selected_lines:
            raise UserError(
                self.env._("Selecione ao menos um membro para gerar as avaliações.")
            )

        for line in selected_lines:
            emp_name = line.employee_id.sudo().name
            if not line.manager_ids:
                raise UserError(
                    self.env._(
                        "Defina ao menos um avaliador para %(emp)s antes de gerar.",
                        emp=emp_name,
                    )
                )
            if line.employee_id in line.manager_ids:
                raise UserError(
                    self.env._(
                        "O membro %(emp)s não pode ser avaliador da própria avaliação.",
                        emp=emp_name,
                    )
                )

        user = self.env.user
        is_hr_officer = user.has_group("hr_appraisal_oca.group_appraisal_hr_officer")
        is_proj_mgr = user.has_group("project.group_project_manager")
        if not is_hr_officer and not is_proj_mgr:
            for line in selected_lines:
                if (
                    line.project_role != "projetista"
                    or user not in line.manager_ids.sudo().user_id
                ):
                    raise AccessError(
                        self.env._(
                            "Coordenadores só podem gerar avaliações em que atuam como avaliadores dos projetistas."
                        )
                    )

        use_sudo = is_proj_mgr and not is_hr_officer
        AppraisalEnv = self.env["hr.appraisal"].sudo() if use_sudo else self.env["hr.appraisal"]
        tag_proj = self.env.ref(
            "nuvemjr_marketing_agency.appraisal_tag_projeto", raise_if_not_found=False
        )

        created = self.env["hr.appraisal"]
        role_labels = dict(
            self.env["nuvemjr.project.member"]._fields["role"].selection
        )
        summary_items = []
        for line in selected_lines:
            tmpl = (
                line.appraisal_template_id.sudo()
                if line.appraisal_template_id
                else AppraisalEnv._get_project_appraisal_template(line.project_role).sudo()
            )
            vals = {
                "employee_id": line.employee_id.id,
                "project_id": project.id,
                "project_role": line.project_role,
                "manager_ids": [Command.set(line.manager_ids.ids)],
                "date_close": self.date_close,
                "appraisal_template_id": tmpl.id if tmpl else False,
                "employee_feedback": (
                    tmpl.appraisal_employee_feedback_template or "" if tmpl else ""
                ),
                "manager_feedback": (
                    tmpl.appraisal_manager_feedback_template or "" if tmpl else ""
                ),
                "tag_ids": [Command.link(tag_proj.id)] if tag_proj else [],
            }
            appraisal = AppraisalEnv.create(vals)
            if self.confirm_immediately:
                appraisal.action_confirm()
            created |= appraisal
            summary_items.append(
                f"{line.employee_id.sudo().name} ({role_labels.get(line.project_role, line.project_role)})"
            )

        state_label = "confirmadas e notificadas" if self.confirm_immediately else "em rascunho"
        body = Markup(
            "<p><strong>Avaliações de projeto geradas (%(count)s):</strong> %(items)s "
            "— prazo %(date)s (%(state)s).</p>"
        ) % {
            "count": len(created),
            "items": ", ".join(summary_items),
            "date": self.date_close.strftime("%d/%m/%Y"),
            "state": state_label,
        }
        project.sudo().message_post(body=body, subtype_xmlid="mail.mt_note")

        visible_apps = self.env["hr.appraisal"].search([("id", "in", created.ids)])
        if visible_apps:
            return {
                "name": self.env._("Avaliações Geradas — %(name)s", name=project.name),
                "type": "ir.actions.act_window",
                "res_model": "hr.appraisal",
                "view_mode": "list,kanban,form",
                "domain": [("id", "in", visible_apps.ids)],
                "context": dict(self.env.context, default_project_id=project.id),
            }
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": self.env._("Avaliações de Projeto"),
                "type": "success",
                "message": self.env._(
                    "%(count)s avaliação(ões) gerada(s) com sucesso para os respectivos avaliadores.",
                    count=len(created),
                ),
                "next": {"type": "ir.actions.act_window_close"},
            },
        }


class NuvemjrProjectAppraisalWizardLine(models.TransientModel):
    _name = "nuvemjr.project.appraisal.wizard.line"
    _inherit = ["hr.mixin"]
    _description = "Linha de Geração de Avaliação de Projeto"

    wizard_id = fields.Many2one(
        "nuvemjr.project.appraisal.wizard",
        required=True,
        ondelete="cascade",
    )
    selected = fields.Boolean(string="Gerar", default=True)
    employee_id = fields.Many2one(
        "hr.employee",
        string="Membro",
        required=True,
        readonly=True,
    )
    project_role = fields.Selection(
        [
            ("coordenador", "Coordenador do Projeto"),
            ("projetista", "Projetista"),
        ],
        string="Papel no Projeto",
        required=True,
        readonly=True,
    )
    manager_ids = fields.Many2many(
        "hr.employee",
        "nuvemjr_proj_app_wiz_line_mgr_rel",
        "line_id",
        "employee_id",
        string="Avaliadores",
    )
    appraisal_template_id = fields.Many2one(
        "hr.appraisal.template",
        string="Template",
    )
    warning_note = fields.Char(string="Observação", readonly=True)
