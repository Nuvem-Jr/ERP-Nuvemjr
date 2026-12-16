from datetime import date, timedelta

from odoo import Command
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestProjectAppraisals(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env["res.users"].with_context(
            no_reset_password=True,
            skip_nuvemjr_role_sync=True,
            skip_nuvemjr_privilege_check=True,
        )
        Employees = cls.env["hr.employee"].with_context(
            skip_nuvemjr_role_sync=True,
            skip_nuvemjr_privilege_check=True,
        )

        cls.dept_projetos = cls.env.ref("nuvemjr_marketing_agency.hr_dept_projetos")
        cls.dept_comercial = cls.env.ref("nuvemjr_marketing_agency.hr_dept_comercial")
        cls.dept_marketing = cls.env.ref("nuvemjr_marketing_agency.hr_dept_marketing")
        cls.dept_gp = cls.env.ref("nuvemjr_marketing_agency.hr_dept_gestao_pessoas")

        cls.role_projetos = cls.env.ref("nuvemjr_marketing_agency.role_nuvemjr_projetos")
        cls.role_comercial = cls.env.ref("nuvemjr_marketing_agency.role_nuvemjr_comercial")
        cls.role_marketing = cls.env.ref("nuvemjr_marketing_agency.role_nuvemjr_marketing")
        cls.role_gp = cls.env.ref("nuvemjr_marketing_agency.role_nuvemjr_gp")
        cls.role_conselheiro = cls.env.ref("nuvemjr_marketing_agency.role_nuvemjr_conselheiro")

        cls.job_diretor = cls.env.ref("nuvemjr_marketing_agency.hr_job_diretor")
        cls.job_gerente = cls.env.ref("nuvemjr_marketing_agency.hr_job_gerente")
        cls.job_assessor = cls.env.ref("nuvemjr_marketing_agency.hr_job_assessor")
        cls.job_conselheiro = cls.env.ref("nuvemjr_marketing_agency.hr_job_conselheiro")

        def _make_member(name, login, dept, job, role, parent=False):
            user = Users.create(
                {
                    "name": name,
                    "login": login,
                    "email": login,
                    "role_line_ids": [Command.create({"role_id": role.id, "is_hr_managed": True})],
                }
            )
            user.set_groups_from_roles(force=True)
            emp = Employees.create(
                {
                    "name": name,
                    "user_id": user.id,
                    "department_id": dept.id,
                    "job_id": job.id,
                    "parent_id": parent.id if parent else False,
                    "work_email": login,
                }
            )
            return user, emp

        # Liderança de Projetos (Diretor de Projetos para manager_id do depto Projetos, usando role Projetos para testar escopo PM)
        cls.user_dir_projetos, cls.emp_dir_projetos = _make_member(
            "Líder Projetos Test",
            "test.lider.projetos@nuvemjr.local",
            cls.dept_projetos,
            cls.job_gerente,
            cls.role_projetos,
        )
        cls.dept_projetos.sudo().write({"manager_id": cls.emp_dir_projetos.id})

        # Comercial: Gerente (supervisor direto) -> Assessor Comercial (atuará como Projetista)
        cls.user_ger_comercial, cls.emp_ger_comercial = _make_member(
            "Gerente Comercial Test",
            "test.ger.comercial@nuvemjr.local",
            cls.dept_comercial,
            cls.job_gerente,
            cls.role_comercial,
        )
        cls.user_ass_comercial, cls.emp_ass_comercial = _make_member(
            "Assessor Comercial Test",
            "test.ass.comercial@nuvemjr.local",
            cls.dept_comercial,
            cls.job_assessor,
            cls.role_comercial,
            parent=cls.emp_ger_comercial,
        )

        # Marketing: Assessor Marketing (sem hr.group_hr_user, sem project_manager) atuará como Coordenador do Projeto
        cls.user_coord_mkt, cls.emp_coord_mkt = _make_member(
            "Coordenador Mkt Test",
            "test.coord.mkt@nuvemjr.local",
            cls.dept_marketing,
            cls.job_assessor,
            cls.role_marketing,
        )

        # Substituto para testes de co-coordenação e offboarding
        cls.user_backup_proj, cls.emp_backup_proj = _make_member(
            "Backup Projetos Test",
            "test.backup.proj@nuvemjr.local",
            cls.dept_projetos,
            cls.job_assessor,
            cls.role_projetos,
            parent=cls.emp_dir_projetos,
        )

        # GP (HR Officer) e Conselheiro
        cls.user_gp, cls.emp_gp = _make_member(
            "GP Officer Test",
            "test.gp.officer@nuvemjr.local",
            cls.dept_gp,
            cls.job_gerente,
            cls.role_gp,
        )
        cls.user_conselheiro, cls.emp_conselheiro = _make_member(
            "Conselheiro Test",
            "test.conselheiro.proj@nuvemjr.local",
            cls.dept_projetos,
            cls.job_conselheiro,
            cls.role_conselheiro,
        )

        cls.project = cls.env["project.project"].create(
            {
                "name": "Campanha Teste Matriz",
                "user_id": cls.user_coord_mkt.id,
            }
        )
        cls.member_projetista = cls.env["nuvemjr.project.member"].create(
            {
                "project_id": cls.project.id,
                "employee_id": cls.emp_ass_comercial.id,
                "role": "projetista",
            }
        )

    def test_01_project_manager_sync_and_uniqueness(self):
        """Definir/trocar user_id sincroniza Coordenador mantendo co-coordenadores e unicidade."""
        coord_line = self.project.nuvemjr_member_ids.filtered(
            lambda m: m.employee_id == self.emp_coord_mkt
        )
        self.assertEqual(len(coord_line), 1)
        self.assertEqual(coord_line.role, "coordenador")
        self.assertTrue(coord_line.active)

        # Promover/adicionar segundo coordenador via user_id preserva o primeiro
        self.project.write({"user_id": self.user_backup_proj.id})
        coords = self.project.nuvemjr_member_ids.filtered(
            lambda m: m.active and m.role == "coordenador"
        ).mapped("employee_id")
        self.assertIn(self.emp_coord_mkt, coords)
        self.assertIn(self.emp_backup_proj, coords)

        # Duplicar o mesmo funcionário no mesmo projeto viola constraint SQL
        with self.assertRaises(Exception):
            with self.env.cr.savepoint():
                self.env["nuvemjr.project.member"].create(
                    {
                        "project_id": self.project.id,
                        "employee_id": self.emp_ass_comercial.id,
                        "role": "coordenador",
                    }
                )

    def test_02_evaluator_and_template_resolution(self):
        """Projetista é avaliado pelo Coordenador; Coordenador pela Liderança de Projetos (com fallback)."""
        tmpl_proj = self.env.ref("nuvemjr_marketing_agency.appraisal_tmpl_projeto_projetista")
        tmpl_coord = self.env.ref("nuvemjr_marketing_agency.appraisal_tmpl_projeto_coordenador")
        tag_proj = self.env.ref("nuvemjr_marketing_agency.appraisal_tag_projeto")

        # 1. Projetista via default_get / create
        vals_p = self.env["hr.appraisal"].with_context(
            default_project_id=self.project.id,
            default_employee_id=self.emp_ass_comercial.id,
        ).default_get(
            [
                "project_id",
                "employee_id",
                "project_role",
                "appraisal_template_id",
                "manager_ids",
                "tag_ids",
                "employee_feedback",
                "manager_feedback",
            ]
        )
        vals_p["date_close"] = date.today() + timedelta(days=7)
        app_p = self.env["hr.appraisal"].create(vals_p)
        self.assertEqual(app_p.project_role, "projetista")
        self.assertEqual(app_p.appraisal_template_id, tmpl_proj)
        self.assertIn(self.emp_coord_mkt, app_p.manager_ids)
        self.assertIn(tag_proj, app_p.tag_ids)

        # 2. Coordenador do Projeto -> avaliado pelo manager_id do departamento Projetos
        vals_c = self.env["hr.appraisal"].with_context(
            default_project_id=self.project.id,
            default_employee_id=self.emp_coord_mkt.id,
        ).default_get(
            [
                "project_id",
                "employee_id",
                "project_role",
                "appraisal_template_id",
                "manager_ids",
                "tag_ids",
            ]
        )
        vals_c["date_close"] = date.today() + timedelta(days=7)
        app_c = self.env["hr.appraisal"].create(vals_c)
        self.assertEqual(app_c.project_role, "coordenador")
        self.assertEqual(app_c.appraisal_template_id, tmpl_coord)
        self.assertEqual(app_c.manager_ids, self.emp_dir_projetos)

        # 3. Fallback: se o próprio Líder de Projetos for Coordenador, usa parent_id e nunca autoavaliação
        self.emp_dir_projetos.sudo().write({"parent_id": self.emp_gp.id})
        self.env["nuvemjr.project.member"].create(
            {
                "project_id": self.project.id,
                "employee_id": self.emp_dir_projetos.id,
                "role": "coordenador",
            }
        )
        mgrs_self = self.env["hr.appraisal"]._get_project_appraisal_managers(
            self.project, self.emp_dir_projetos, "coordenador"
        )
        self.assertEqual(mgrs_self, self.emp_gp)
        self.assertNotIn(self.emp_dir_projetos, mgrs_self)

    def test_03_strict_context_isolation(self):
        """Isolamento total: Gerente da diretoria não vê avaliação de projeto; Coordenador não vê de diretoria."""
        Appraisal = self.env["hr.appraisal"]
        dept_app = Appraisal.create(
            {
                "employee_id": self.emp_ass_comercial.id,
                "date_close": date.today() + timedelta(days=10),
            }
        )
        proj_app = Appraisal.with_context(
            default_project_id=self.project.id,
            default_employee_id=self.emp_ass_comercial.id,
        ).create(
            {
                "employee_id": self.emp_ass_comercial.id,
                "project_id": self.project.id,
                "project_role": "projetista",
                "date_close": date.today() + timedelta(days=10),
            }
        )

        # Gerente Comercial (supervisor direto) vê a da Diretoria, mas NÃO vê a de Projeto
        ger_search = Appraisal.with_user(self.user_ger_comercial).search(
            [("id", "in", [dept_app.id, proj_app.id])]
        )
        self.assertIn(dept_app, ger_search)
        self.assertNotIn(proj_app, ger_search)
        with self.assertRaises(AccessError):
            proj_app.with_user(self.user_ger_comercial).read(["state"])

        # Coordenador (Marketing, sem hr.group_hr_user) cria, lê, confirma e conclui avaliação do Projetista
        coord_created = Appraisal.with_user(self.user_coord_mkt).create(
            {
                "employee_id": self.emp_ass_comercial.id,
                "project_id": self.project.id,
                "project_role": "projetista",
                "manager_ids": [Command.set([self.emp_coord_mkt.id])],
                "date_close": date.today() + timedelta(days=15),
            }
        )
        coord_created.with_user(self.user_coord_mkt).action_confirm()
        coord_created.with_user(self.user_coord_mkt).write(
            {"manager_feedback": "<p>Excelente execução no projeto.</p>"}
        )
        coord_created.with_user(self.user_coord_mkt).action_done()
        self.assertEqual(coord_created.state, "3_done")

        # Coordenador NÃO enxerga a avaliação de Diretoria do Projetista
        coord_search = Appraisal.with_user(self.user_coord_mkt).search(
            [("id", "in", [dept_app.id, proj_app.id])]
        )
        self.assertNotIn(dept_app, coord_search)
        self.assertIn(proj_app, coord_search)

        # Avaliado enxerga ambas as suas avaliações
        emp_search = Appraisal.with_user(self.user_ass_comercial).search(
            [("id", "in", [dept_app.id, proj_app.id])]
        )
        self.assertEqual(set(emp_search.ids), {dept_app.id, proj_app.id})

        # GP (HR Officer) enxerga todas
        gp_search = Appraisal.with_user(self.user_gp).search(
            [("id", "in", [dept_app.id, proj_app.id])]
        )
        self.assertEqual(set(gp_search.ids), {dept_app.id, proj_app.id})

        # Conselheiro lê Equipe do Projeto, mas não acessa Avaliações
        self.assertTrue(
            self.env["nuvemjr.project.member"]
            .with_user(self.user_conselheiro)
            .search([("project_id", "=", self.project.id)])
        )
        with self.assertRaises(AccessError):
            Appraisal.with_user(self.user_conselheiro).search([])

        # Autoavaliação em manager_ids é barrada
        with self.assertRaises(ValidationError):
            Appraisal.create(
                {
                    "employee_id": self.emp_ass_comercial.id,
                    "project_id": self.project.id,
                    "project_role": "projetista",
                    "manager_ids": [Command.set([self.emp_ass_comercial.id])],
                    "date_close": date.today() + timedelta(days=5),
                }
            )

    def test_04_batch_wizard_coordinator_and_projects_dir(self):
        """Wizard respeita escopo do Coordenador vs. Diretoria de Projetos e previne duplicidade."""
        Wizard = self.env["nuvemjr.project.appraisal.wizard"]

        # Coordenador vê apenas Projetistas no wizard
        wiz_coord = (
            Wizard.with_user(self.user_coord_mkt)
            .with_context(default_project_id=self.project.id)
            .create({})
        )
        self.assertEqual(wiz_coord.line_ids.mapped("employee_id"), self.emp_ass_comercial)
        wiz_coord.confirm_immediately = True
        wiz_coord.action_generate()

        generated_p = self.env["hr.appraisal"].search(
            [
                ("project_id", "=", self.project.id),
                ("employee_id", "=", self.emp_ass_comercial.id),
            ]
        )
        self.assertEqual(len(generated_p), 1)
        self.assertEqual(generated_p.state, "2_pending")
        self.assertTrue(generated_p.activity_ids)

        # Líder de Projetos vê Coordenador e Projetista; Projetista vem desmarcado por já ter avaliação aberta
        wiz_pm = (
            Wizard.with_user(self.user_dir_projetos)
            .with_context(default_project_id=self.project.id)
            .create({})
        )
        line_p = wiz_pm.line_ids.filtered(lambda l: l.employee_id == self.emp_ass_comercial)
        line_c = wiz_pm.line_ids.filtered(lambda l: l.employee_id == self.emp_coord_mkt)
        self.assertFalse(line_p.selected)
        self.assertTrue(line_p.warning_note)
        self.assertTrue(line_c.selected)
        self.assertEqual(line_c.manager_ids, self.emp_dir_projetos)

        wiz_pm.action_generate()
        generated_c = self.env["hr.appraisal"].search(
            [
                ("project_id", "=", self.project.id),
                ("employee_id", "=", self.emp_coord_mkt.id),
            ]
        )
        self.assertEqual(len(generated_c), 1)
        self.assertEqual(generated_c.state, "1_new")

    def test_05_offboarding_transfers_coordinator_and_archives_projetista(self):
        """Offboarding arquiva vínculos ativos e transfere coordenação para o substituto."""
        reason = self.env.ref("nuvemjr_marketing_agency.hr_departure_reason_fim_gestao")

        # 1. Offboarding do Coordenador transferindo para Backup Projetos
        dep_coord = self.env["hr.employee.departure"].create(
            {
                "employee_id": self.emp_coord_mkt.id,
                "departure_reason_id": reason.id,
                "departure_date": date.today(),
                "action_date": date.today(),
                "nuvemjr_outcome": "alumni",
                "handover_user_id": self.user_backup_proj.id,
            }
        )
        dep_coord.action_register()

        old_coord_membership = (
            self.env["nuvemjr.project.member"]
            .with_context(active_test=False)
            .search(
                [
                    ("project_id", "=", self.project.id),
                    ("employee_id", "=", self.emp_coord_mkt.id),
                ]
            )
        )
        self.assertFalse(old_coord_membership.active)
        self.assertEqual(old_coord_membership.date_end, date.today())

        new_coord_membership = self.env["nuvemjr.project.member"].search(
            [
                ("project_id", "=", self.project.id),
                ("employee_id", "=", self.emp_backup_proj.id),
            ]
        )
        self.assertTrue(new_coord_membership.active)
        self.assertEqual(new_coord_membership.role, "coordenador")

        # 2. Offboarding do Projetista arquiva participação no projeto
        dep_proj = self.env["hr.employee.departure"].create(
            {
                "employee_id": self.emp_ass_comercial.id,
                "departure_reason_id": reason.id,
                "departure_date": date.today(),
                "action_date": date.today(),
                "nuvemjr_outcome": "alumni",
            }
        )
        dep_proj.action_register()
        self.member_projetista.invalidate_recordset()
        self.assertFalse(self.member_projetista.active)
        self.assertEqual(self.member_projetista.date_end, date.today())
