from odoo import api, fields, models


class NuvemjrProjectMember(models.Model):
    _name = "nuvemjr.project.member"
    _inherit = ["hr.mixin"]
    _description = "Membro da Equipe do Projeto"
    _order = "role asc, employee_id asc"

    project_id = fields.Many2one(
        "project.project",
        string="Projeto",
        required=True,
        ondelete="cascade",
        index=True,
    )
    employee_id = fields.Many2one(
        "hr.employee",
        string="Membro",
        required=True,
        ondelete="cascade",
        index=True,
    )
    user_id = fields.Many2one(
        "res.users",
        related="employee_id.user_id",
        string="Usuário",
        store=True,
        readonly=True,
    )
    department_id = fields.Many2one(
        "hr.department",
        related="employee_id.department_id",
        string="Diretoria",
        readonly=True,
    )
    job_id = fields.Many2one(
        "hr.job",
        related="employee_id.job_id",
        string="Cargo na EJ",
        readonly=True,
    )
    role = fields.Selection(
        [
            ("coordenador", "Coordenador do Projeto"),
            ("projetista", "Projetista"),
        ],
        string="Papel no Projeto",
        required=True,
        default="projetista",
    )
    active = fields.Boolean(string="Ativo no Projeto", default=True)
    date_start = fields.Date(string="Início", default=fields.Date.context_today)
    date_end = fields.Date(string="Fim")
    company_id = fields.Many2one(
        "res.company",
        related="project_id.company_id",
        store=True,
        readonly=True,
    )

    _project_employee_unique = models.Constraint(
        "UNIQUE(project_id, employee_id)",
        "Este membro já está cadastrado na equipe deste projeto.",
    )

    @api.depends("employee_id.name", "role")
    def _compute_display_name(self):
        role_labels = dict(self._fields["role"].selection)
        for rec in self:
            emp_name = rec.employee_id.sudo().name or ""
            role_label = role_labels.get(rec.role, "")
            if emp_name and role_label:
                rec.display_name = f"{emp_name} ({role_label})"
            else:
                rec.display_name = emp_name or role_label or rec._description

    def _sync_coordinator_to_project_manager(self):
        """Se o projeto ainda não tem Gerente do Projeto, define o coordenador adicionado."""
        if self.env.context.get("skip_nuvemjr_member_sync"):
            return
        for rec in self:
            if (
                not rec.active
                or rec.role != "coordenador"
                or not rec.project_id
                or rec.project_id.is_template
                or rec.project_id.user_id
            ):
                continue
            user = rec.employee_id.sudo().user_id
            if user and user.active:
                rec.project_id.sudo().with_context(skip_nuvemjr_member_sync=True).write(
                    {"user_id": user.id}
                )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_coordinator_to_project_manager()
        return records

    def write(self, vals):
        res = super().write(vals)
        if any(k in vals for k in ("role", "active", "employee_id", "project_id")):
            self._sync_coordinator_to_project_manager()
        return res
