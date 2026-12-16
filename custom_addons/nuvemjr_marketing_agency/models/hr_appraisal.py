from odoo import Command, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class HrAppraisal(models.Model):
    _name = "hr.appraisal"
    _inherit = ["hr.appraisal", "hr.mixin"]

    project_id = fields.Many2one(
        "project.project",
        string="Projeto",
        domain="[('is_template', '=', False)]",
        index=True,
        ondelete="set null",
        tracking=True,
    )
    project_role = fields.Selection(
        [
            ("coordenador", "Coordenador do Projeto"),
            ("projetista", "Projetista"),
        ],
        string="Papel no Projeto",
        compute="_compute_project_role",
        store=True,
        readonly=False,
        tracking=True,
    )
    appraisal_scope = fields.Selection(
        [
            ("department", "Diretoria"),
            ("project", "Projeto"),
        ],
        string="Contexto",
        compute="_compute_appraisal_scope",
        store=True,
    )
    manager_ids = fields.Many2many(
        "hr.employee",
        "hr_appraisal_managers_rel",
        "hr_appraisal_id",
        compute="_compute_manager_ids",
        domain="[('id', '!=', employee_id)]",
        check_company=True,
        required=True,
        store=True,
        readonly=False,
    )

    @api.model
    def _get_project_appraisal_template(self, role):
        xmlid = (
            "nuvemjr_marketing_agency.appraisal_tmpl_projeto_coordenador"
            if role == "coordenador"
            else "nuvemjr_marketing_agency.appraisal_tmpl_projeto_projetista"
        )
        return self.env.ref(xmlid, raise_if_not_found=False)

    @api.model
    def _get_project_appraisal_managers(self, project, employee, role):
        """Resolve os avaliadores padrão de uma avaliação no contexto de projeto."""
        Employee = self.env["hr.employee"].sudo()
        if not project:
            return employee.sudo().parent_id.filtered(lambda e: e.active and e != employee) if employee else Employee

        dept_projetos = self.env.ref(
            "nuvemjr_marketing_agency.hr_dept_projetos", raise_if_not_found=False
        )
        proj_dept_mgr = (
            dept_projetos.sudo().manager_id.filtered(lambda e: e.active and e != employee)
            if dept_projetos
            else Employee
        )
        parent_mgr = (
            employee.sudo().parent_id.filtered(lambda e: e.active and e != employee)
            if employee
            else Employee
        )

        if role == "coordenador":
            return proj_dept_mgr or parent_mgr

        coords = (
            project.sudo()
            .nuvemjr_member_ids.filtered(
                lambda m: m.active
                and m.role == "coordenador"
                and m.employee_id
                and m.employee_id.active
                and m.employee_id != employee
            )
            .mapped("employee_id")
        )
        if coords:
            return coords

        pm_emp = (
            project.sudo()
            .user_id.employee_ids.filtered(lambda e: e.active and e != employee)[:1]
            if project.sudo().user_id
            else Employee
        )
        if pm_emp:
            return pm_emp

        return proj_dept_mgr or parent_mgr

    @api.depends("project_id")
    def _compute_appraisal_scope(self):
        for rec in self:
            rec.appraisal_scope = "project" if rec.project_id else "department"

    @api.depends("project_id", "employee_id")
    def _compute_project_role(self):
        Member = self.env["nuvemjr.project.member"].sudo().with_context(active_test=False)
        for rec in self:
            if not rec.project_id:
                rec.project_role = False
                continue
            member = (
                Member.search(
                    [
                        ("project_id", "=", rec.project_id.id),
                        ("employee_id", "=", rec.employee_id.id),
                    ],
                    order="active desc, id desc",
                    limit=1,
                )
                if rec.employee_id
                else Member
            )
            if member:
                rec.project_role = member.role
            elif not rec.project_role:
                rec.project_role = "projetista"

    @api.depends("employee_id", "project_id", "project_role")
    def _compute_manager_ids(self):
        dept_recs = self.filtered(lambda r: not r.project_id)
        if dept_recs:
            super(HrAppraisal, dept_recs)._compute_manager_ids()
        for rec in self - dept_recs:
            managers = self._get_project_appraisal_managers(
                rec.project_id,
                rec.employee_id,
                rec.project_role or "projetista",
            )
            rec.manager_ids = [Command.set(managers.ids)]

    @api.depends_context("uid")
    @api.depends("state", "project_id")
    def _compute_employee_domain_ids(self):
        dept_recs = self.filtered(lambda r: not r.project_id)
        if dept_recs:
            super(HrAppraisal, dept_recs)._compute_employee_domain_ids()
        proj_recs = self - dept_recs
        if not proj_recs:
            return

        user = self.env.user
        Employee = self.env["hr.employee"]
        if user.has_group("hr_appraisal_oca.group_appraisal_hr_officer"):
            allowed = Employee.search([])
            for rec in proj_recs:
                rec.employee_domain_ids = allowed
            return

        self_emp = user.sudo().employee_ids.filtered("active")[:1]
        is_proj_mgr = user.has_group("project.group_project_manager")
        for rec in proj_recs:
            members = rec.project_id.sudo().nuvemjr_member_ids.filtered("active")
            if is_proj_mgr:
                allowed_ids = members.mapped("employee_id").ids
            elif rec.project_id._is_user_project_coordinator(user):
                allowed_ids = members.filtered(
                    lambda m: m.role == "projetista"
                ).mapped("employee_id").ids
            else:
                allowed_ids = []
            if self_emp and self_emp.id not in allowed_ids:
                allowed_ids.append(self_emp.id)
            rec.employee_domain_ids = Employee.browse(allowed_ids)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        project_id = res.get("project_id")
        if not project_id:
            return res

        project = self.env["project.project"].sudo().browse(project_id)
        employee_id = res.get("employee_id")
        employee = (
            self.env["hr.employee"].sudo().browse(employee_id)
            if employee_id
            else self.env["hr.employee"].sudo()
        )

        role = res.get("project_role")
        if not role and employee:
            member = (
                self.env["nuvemjr.project.member"]
                .sudo()
                .with_context(active_test=False)
                .search(
                    [("project_id", "=", project.id), ("employee_id", "=", employee.id)],
                    order="active desc, id desc",
                    limit=1,
                )
            )
            role = member.role if member else "projetista"
        role = role or "projetista"
        res["project_role"] = role

        if not self.env.context.get("default_appraisal_template_id"):
            tmpl = self._get_project_appraisal_template(role)
            if tmpl:
                tmpl_sudo = tmpl.sudo()
                res["appraisal_template_id"] = tmpl_sudo.id
                res["employee_feedback"] = (
                    tmpl_sudo.appraisal_employee_feedback_template or ""
                )
                res["manager_feedback"] = (
                    tmpl_sudo.appraisal_manager_feedback_template or ""
                )

        tag_proj = self.env.ref(
            "nuvemjr_marketing_agency.appraisal_tag_projeto", raise_if_not_found=False
        )
        if tag_proj:
            existing_tags = list(res.get("tag_ids") or [])
            existing_tags.append(Command.link(tag_proj.id))
            res["tag_ids"] = existing_tags

        if employee and not res.get("manager_ids"):
            managers = self._get_project_appraisal_managers(project, employee, role)
            if managers:
                res["manager_ids"] = [Command.set(managers.ids)]

        return res

    @api.onchange("project_id", "project_role", "employee_id")
    def _onchange_project_appraisal_defaults(self):
        tag_proj = self.env.ref(
            "nuvemjr_marketing_agency.appraisal_tag_projeto", raise_if_not_found=False
        )
        Member = self.env["nuvemjr.project.member"].sudo().with_context(active_test=False)
        for rec in self:
            if rec.state != "1_new" or not rec.project_id:
                continue
            if rec.employee_id:
                member = Member.search(
                    [
                        ("project_id", "=", rec.project_id.id),
                        ("employee_id", "=", rec.employee_id.id),
                    ],
                    order="active desc, id desc",
                    limit=1,
                )
                if member and rec.project_role != member.role:
                    rec.project_role = member.role
            role = rec.project_role or "projetista"
            tmpl = self._get_project_appraisal_template(role)
            if tmpl and rec.appraisal_template_id != tmpl:
                tmpl_sudo = tmpl.sudo()
                rec.appraisal_template_id = tmpl_sudo.id
                rec.employee_feedback = (
                    tmpl_sudo.appraisal_employee_feedback_template or ""
                )
                rec.manager_feedback = (
                    tmpl_sudo.appraisal_manager_feedback_template or ""
                )
            if tag_proj and tag_proj not in rec.tag_ids:
                rec.tag_ids = [Command.link(tag_proj.id)]

    @api.constrains("project_id", "employee_id", "manager_ids")
    def _check_nuvemjr_project_appraisal_rules(self):
        user = self.env.user
        is_privileged = (
            self.env.su
            or user.has_group("hr_appraisal_oca.group_appraisal_hr_officer")
            or user.has_group("project.group_project_manager")
        )
        for rec in self:
            if rec.employee_id and rec.employee_id in rec.manager_ids:
                raise ValidationError(
                    self.env._(
                        "O avaliado (%(emp)s) não pode ser avaliador da própria avaliação.",
                        emp=rec.employee_id.sudo().name,
                    )
                )
            if (
                not is_privileged
                and rec.project_id
                and rec.employee_id.sudo().user_id != user
            ):
                if (
                    not rec.project_id._is_user_project_coordinator(user)
                    or user not in rec.manager_ids.sudo().user_id
                ):
                    raise AccessError(
                        self.env._(
                            "Apenas Coordenadores do projeto (como avaliadores), Diretoria de Projetos "
                            "ou Gestão de Pessoas podem criar avaliações de projeto para outros membros."
                        )
                    )
