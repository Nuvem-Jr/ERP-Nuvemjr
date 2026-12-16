from odoo import api, fields, models
from odoo.exceptions import AccessError


class ProjectProject(models.Model):
    _inherit = "project.project"

    nuvemjr_member_ids = fields.One2many(
        "nuvemjr.project.member",
        "project_id",
        string="Equipe do Projeto",
    )
    nuvemjr_appraisal_count = fields.Integer(
        string="Avaliações",
        compute="_compute_nuvemjr_appraisal_count",
    )
    can_generate_project_appraisals = fields.Boolean(
        compute="_compute_can_generate_project_appraisals",
    )

    @api.model_create_multi
    def create(self, vals_list):
        projects = super().create(vals_list)
        projects.filtered(lambda p: not p.is_template and p.user_id)._sync_user_id_to_project_member()
        return projects

    def write(self, vals):
        res = super().write(vals)
        if not self.env.context.get("skip_nuvemjr_member_sync") and (
            "user_id" in vals or "is_template" in vals
        ):
            self.filtered(lambda p: not p.is_template and p.user_id)._sync_user_id_to_project_member()
        return res

    def _sync_user_id_to_project_member(self):
        """Garante o Gerente do Projeto como Coordenador ativo na aba Equipe do Projeto."""
        if self.env.context.get("skip_nuvemjr_member_sync"):
            return
        Member = (
            self.env["nuvemjr.project.member"]
            .sudo()
            .with_context(active_test=False, skip_nuvemjr_member_sync=True)
        )
        for project in self:
            if project.is_template or not project.user_id:
                continue
            emp = project.user_id.sudo().employee_ids.filtered("active")[:1]
            if not emp:
                continue
            existing = Member.search(
                [("project_id", "=", project.id), ("employee_id", "=", emp.id)],
                limit=1,
            )
            if existing:
                update_vals = {}
                if not existing.active:
                    update_vals["active"] = True
                if existing.role != "coordenador":
                    update_vals["role"] = "coordenador"
                if existing.date_end:
                    update_vals["date_end"] = False
                if update_vals:
                    existing.write(update_vals)
            else:
                Member.create(
                    {
                        "project_id": project.id,
                        "employee_id": emp.id,
                        "role": "coordenador",
                        "active": True,
                    }
                )

    def _is_user_project_coordinator(self, user=None):
        """Retorna True se o usuário é Gerente do Projeto ou Coordenador ativo na equipe."""
        self.ensure_one()
        user = user or self.env.user
        if not user:
            return False
        if self.user_id == user:
            return True
        return bool(
            self.sudo().nuvemjr_member_ids.filtered(
                lambda m: m.active and m.role == "coordenador" and m.user_id == user
            )
        )

    @api.depends_context("uid")
    @api.depends(
        "is_template",
        "user_id",
        "nuvemjr_member_ids.user_id",
        "nuvemjr_member_ids.role",
        "nuvemjr_member_ids.active",
    )
    def _compute_can_generate_project_appraisals(self):
        user = self.env.user
        has_appraisal = user.has_group("hr_appraisal_oca.group_appraisal_user")
        is_officer_or_pm = user.has_group(
            "hr_appraisal_oca.group_appraisal_hr_officer"
        ) or user.has_group("project.group_project_manager")
        for project in self:
            if project.is_template or not has_appraisal:
                project.can_generate_project_appraisals = False
            elif is_officer_or_pm:
                project.can_generate_project_appraisals = True
            else:
                project.can_generate_project_appraisals = (
                    project._is_user_project_coordinator(user)
                )

    @api.depends_context("uid")
    def _compute_nuvemjr_appraisal_count(self):
        if not self.env.user.has_group("hr_appraisal_oca.group_appraisal_user") or not self.ids:
            for project in self:
                project.nuvemjr_appraisal_count = 0
            return
        data = self.env["hr.appraisal"]._read_group(
            domain=[("project_id", "in", self.ids)],
            groupby=["project_id"],
            aggregates=["__count"],
        )
        counts = {proj.id: count for proj, count in data if proj}
        for project in self:
            project.nuvemjr_appraisal_count = counts.get(project.id, 0)

    def action_open_project_appraisals(self):
        self.ensure_one()
        return {
            "name": self.env._("Avaliações — %(name)s", name=self.name),
            "type": "ir.actions.act_window",
            "res_model": "hr.appraisal",
            "view_mode": "list,kanban,form",
            "domain": [("project_id", "=", self.id)],
            "context": dict(self.env.context, default_project_id=self.id),
        }

    def action_open_project_appraisal_wizard(self):
        self.ensure_one()
        if not self.can_generate_project_appraisals:
            raise AccessError(
                self.env._(
                    "Você não tem permissão para gerar avaliações neste projeto."
                )
            )
        return {
            "name": self.env._("Gerar Avaliações — %(name)s", name=self.name),
            "type": "ir.actions.act_window",
            "res_model": "nuvemjr.project.appraisal.wizard",
            "view_mode": "form",
            "target": "new",
            "context": dict(self.env.context, default_project_id=self.id),
        }

    @api.depends("partner_id.company_id", "company_id")
    def _compute_partner_id(self):
        """Preserva o cliente mesmo quando o projeto não está marcado como faturável."""
        for project in self:
            if (
                project.company_id
                and project.partner_id.company_id
                and project.company_id != project.partner_id.company_id
            ):
                project.partner_id = False

    @api.model
    def _get_template_field_blacklist(self):
        """Permite herdar o partner_id definido em modelos de projeto."""
        return [
            field_name
            for field_name in super()._get_template_field_blacklist()
            if field_name != "partner_id"
        ]


class ProjectTemplateCreateWizard(models.TransientModel):
    _inherit = "project.template.create.wizard"

    partner_id = fields.Many2one(
        "res.partner",
        compute="_compute_partner_id",
        store=True,
        readonly=False,
    )

    @api.depends("template_id")
    def _compute_partner_id(self):
        for wizard in self:
            if wizard.template_id.partner_id and not wizard.partner_id:
                wizard.partner_id = wizard.template_id.partner_id

    def _get_template_whitelist_fields(self):
        res = super()._get_template_whitelist_fields()
        if "partner_id" not in res:
            res.append("partner_id")
        return res
