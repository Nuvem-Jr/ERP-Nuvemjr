# AGENTS.md — ERP Nuvem Jr. (Odoo 20.0 Community)

Configuration-as-code ERP for **Nuvem Jr.** (Empresa Júnior de Comunicação Social da UFSM), built on **Odoo 20.0 Community** + **PostgreSQL**, exposed via **Cloudflare Tunnel**, with documentation built in **MkDocs Material** and hosted on **Cloudflare Pages**.

- **Local dev (Windows):** `c:\Odoo ERP`, Windows service `odoo-server-20.0`, test DB `nuvemjr-test` (`http://localhost:8069`).
- **Production (Ubuntu VPS):** `/opt/odoo/erp-nuvemjr`, systemd service `odoo`, config `/etc/odoo.conf`.
- **Docs portal:** Deployed to Cloudflare Pages automatically from `main` (`docs.vitorkunz.com.br` → future `*.nuvemjr.com.br`).

---

## Repository Map & Progressive Disclosure

```text
custom_addons/
  nuvemjr_marketing_agency/  # Core config, roles, CRM, projects, DRE, CNPJ, offboarding (LGPL-3)
  nuvemjr_horizonte/         # Strategy, Eras, Values, OKRs & KPIs — Plan. Estratégico (LGPL-3)
  social_media_buffer/       # Buffer GraphQL/tus connector for social_media_base (AGPL-3)
vendor/                      # Gitignored pinned OCA & MuK repos/PRs (READ-ONLY)
scripts/                     # Paired *.ps1 (Windows) and *.sh (VPS) ops scripts + migration/
docs/                        # MkDocs Material source in PT-BR (mkdocs.yml, requirements-docs.txt)
functions/_middleware.js     # Cloudflare Pages Google OAuth middleware for docs
odoo.conf.example            # Safe config template (odoo.conf is gitignored)
```

Read the relevant doc before changing an area:

| Area | Doc to read first |
| --- | --- |
| Architecture & ADRs | `docs/arquitetura/visao-geral.md`, `docs/arquitetura/decisoes-arquiteturais.md`, `docs/arquitetura/estrutura-repositorio.md` |
| External `vendor/` pins | `docs/arquitetura/dependencias-oca.md` |
| Core agency module | `docs/modulos/nuvemjr_marketing_agency.md` |
| Strategy & OKRs module | `docs/modulos/nuvemjr_horizonte.md` |
| Buffer social connector | `docs/arquitetura/integracao-social-media-buffer.md` |
| Local setup & deploy/rollback | `docs/operacoes/setup-local.md`, `docs/operacoes/deploy-e-rollback.md` |

---

## Commands & Verification (Windows Local Dev)

Run upgrades and tests on an isolated `--http-port=8099` to avoid colliding with `odoo-server-20.0` on port `8069`:

```powershell
# Upgrade + run automated tests for a single module
& "C:\Program Files\Odoo 20.0.20261203\python\python.exe" `
  "C:\Program Files\Odoo 20.0.20261203\server\odoo-bin" `
  -c "c:\Odoo ERP\odoo.conf" -d nuvemjr-test -u <module> `
  --http-port=8099 --test-tags /<module> --stop-after-init --log-level=test

# Core update with pre-upgrade pg_dump backup (updates nuvemjr_marketing_agency + nuvemjr_horizonte, NOT social_media_buffer)
& "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -Database nuvemjr-test -UpdateOnly

# Sync Windows service odoo.conf, addons_path, and Python dependencies (Admin PowerShell)
& "c:\Odoo ERP\scripts\update_odoo_service_conf.ps1"

# Restart local Odoo service (required after Python, JS, or pt_BR.po changes)
Restart-Service -Name "odoo-server-20.0" -Force

# Validate MkDocs documentation portal
mkdocs build        # Static build check (site/ is gitignored)
mkdocs serve        # Local live preview
```

Valid `<module>` names: `nuvemjr_marketing_agency`, `nuvemjr_horizonte`, `social_media_buffer`.
VPS equivalents (`scripts/install_nuvemjr.sh -u`, `scripts/update_odoo_service_conf.sh`) are documented in `docs/operacoes/deploy-e-rollback.md` — **do not run them against production without explicit user approval**.

---

## Odoo 20.0 API & Coding Standards

### Inspect Core & Vendor Read-Only
When verifying Odoo 20.0 or OCA signatures and behavior, read the local source directly:
- Odoo core: `C:\Program Files\Odoo 20.0.20261203\server\odoo` (VPS: `/opt/odoo/odoo-server/odoo`)
- External modules: `c:\Odoo ERP\vendor\`

Implement **all** overrides, extensions, and compatibility workarounds inside `custom_addons/` — never modify core or `vendor/`.

### Required Odoo 20.0 Patterns
- **Unified security (`security/ir.access.csv`):** Odoo 20 replaces `ir.model.access.csv` + `<record model="ir.rule">` XML with a single `security/ir.access.csv` using columns `id,name,model_id,group_id/id,operation,domain`. Leaving `group_id/id` empty defines a global record rule. In `security/*_security.xml`, use `res.groups.privilege` (`privilege_id`) and `user_ids`.
- **SQL constraints:** Use `models.Constraint(...)` instead of deprecated `_sql_constraints`.
- **Binary fields & attachments:** Wrap raw bytes in `BinaryBytes` (`from odoo.tools import BinaryBytes`) and read `.content` from `attachment.sudo().raw`.
- **System parameters:** Use typed `ir.config_parameter` methods `get_str()` / `set_str()` instead of removed `get_param()` / `set_param()`.
- **Relational writes:** Use `odoo.Command` (`Command.create`, `update`, `unlink`, `link`, `set`, `clear`) instead of legacy tuple commands.
- **HR versions/contracts:** Odoo 20 uses `hr.version` alongside `hr.employee`; hooks affecting job/department role sync must cover both.
- **Views:** Use `<list>` (not `<tree>`), `<chatter/>`, and inline `invisible`/`readonly`/`required` Python expressions (not `attrs`/`states`).

### Language & i18n Conventions
- **Identifiers:** Always English (model `_name`, fields, methods, XML IDs, file names, branch/PR code symbols).
- **`nuvemjr_marketing_agency` & `nuvemjr_horizonte` (`LGPL-3`):** Write UI labels, view strings, and user-facing messages directly in **PT-BR**.
- **`social_media_buffer` (`AGPL-3`) and generic/OCA-style addons:** Write source strings in **English** and maintain `i18n/<module>.pot` + `i18n/pt_BR.po`.
- **`docs/`:** Always write documentation in **PT-BR**.

### Automated Tests
- Place tests in `<module>/tests/test_*.py` using `TransactionCase` and `@tagged("post_install", "-at_install")`.
- When creating fixture users/employees in `nuvemjr_marketing_agency` tests, pass `skip_nuvemjr_role_sync=True, skip_nuvemjr_privilege_check=True` in context where appropriate (see `custom_addons/nuvemjr_marketing_agency/tests/test_project_appraisals.py`).
- Run with `--test-tags /<module>` on `nuvemjr-test`.

---

## Domain-Specific Guardrails & Gotchas

- **`noupdate="1"` requires version bump + migration:**
  - 13 of 16 XML files in `nuvemjr_marketing_agency/data/`, both XMLs in `nuvemjr_horizonte/data/`, and `social_media_buffer/data/social_media_data.xml` use `noupdate="1"`.
  - `post_init_hook` only runs on fresh installation.
  - To apply changes to existing databases, bump `version` in `__manifest__.py` and add an idempotent `migrations/<new_version>/pre-migrate.py` or `post-migrate.py` defining `def migrate(cr, version):`.
- **HR-driven role sync (`nuvemjr_marketing_agency/models/hr_role_sync.py`):**
  - Saving `hr.employee` or `hr.version` immediately recalculates `is_hr_managed` lines in `res.users.role.line`.
  - Jobs with `nuvemjr_role_exclusive=True` override department roles.
  - `_check_nuvemjr_role_privilege_guard` blocks privilege escalation; never manually edit `is_hr_managed` role lines.
- **Horizonte (`nuvemjr_horizonte`):**
  - Any `write()` updating `current_value` on a KPI auto-creates a `horizonte.metric.update` check-in. Pass `horizonte_skip_auto_checkin=True` in context for bulk scripts or migrations.
  - Preserve `hr.department.horizonte_external_slug` so JSON Snapshot imports continue matching departments.
  - Preloaded quarters in `data/horizonte_cycle_data.xml` cover up to `2027-Q4`.
- **Core UI, assets & demo data (`nuvemjr_marketing_agency`):**
  - `web.assets_backend` explicitly removes 3 `social_media_base` dark-mode assets to avoid conflicting with `color_scheme_systray.js`; verify asset bundles after any `oca_social` update.
  - `controllers/main.py` redirects logged-in internal users from `/` to `/odoo` (use `/?site=1` to inspect the public website).
  - `[Exemplo]` records (`data/demo_flow_data.xml`) and 15 seeded test users (`post_init_hook`) are for dev/staging only.
- **Buffer / OCA workarounds (`social_media_buffer`):**
  - Keep all `oca_social` compatibility workarounds (e.g., `BinaryBytes`, `get_str()`, `_get_web_url()`, `_refresh_account_statistics()`, KPI count) inside `custom_addons/social_media_buffer`.
  - `vendor/oca_social/social_media_base/i18n/pt_BR.po` and `vendor/oca_social/social_media_calendar/i18n/pt_BR.po` are untracked by Git — preserve them if `vendor/oca_social` is replaced.
- **Restored DB safety (`web.base.url.freeze`):**
  - On restored or staging DBs, verify `web.base.url.freeze = True` and the intended `web.base.url` so logging in via `http://localhost:8069` does not overwrite portal/email links.

---

## Autonomy, Safety Boundaries & Git Workflow

### Autonomy Levels
- **Do freely (local dev):** Edit repository files (outside forbidden paths), run `odoo-bin -u` and `--test-tags` on `nuvemjr-test`, run `mkdocs build`, restart `odoo-server-20.0`, and create local Git commits.
- **Ask before doing:** `git push` (pushing to `main` deploys MkDocs live to Cloudflare Pages), destructive DB commands (`dropdb`, `pg_restore`, wiping data), or any VPS/production operation.
- **Never do:**
  - Edit `vendor/` or Odoo core (`C:\Program Files\Odoo 20.0.20261203`), or blindly `git pull`/upgrade `vendor/` (many folders are pinned to Odoo 20 migration PRs).
  - Commit `odoo.conf`, `.env`, service account JSONs, API keys, passwords, or tunnel tokens.
  - Manually edit `docs/roadmap.md` (auto-synced hourly from Notion via `.github/workflows/sync-roadmap.yml`).
  - Point local config or commands at production DBs or the VPS.

### Git Workflow
- Use **Conventional Commits** (`feat`, `fix`, `docs`, `chore`, `refactor`, optional scope) in English or PT-BR — e.g., `feat(horizonte): add quarterly pace warning` or `fix(buffer): handle null asset id on backfill`.
- Commit directly on the current branch for routine changes; create a feature branch for large/risky changes or when explicitly requested.

---

## Definition of Done

Before finishing a task, verify every applicable item:

- [ ] Affected module(s) upgrade cleanly (`-u <module>`) and automated tests pass (`--test-tags /<module>`) on `nuvemjr-test`.
- [ ] New features and bug fixes include corresponding Odoo tests.
- [ ] If any `noupdate="1"` XML data changed, `__manifest__.py` `version` is bumped and an idempotent migration script is added under `migrations/<new_version>/`.
- [ ] Relevant `docs/` files are updated (and a new ADR is added to `docs/arquitetura/decisoes-arquiteturais.md` for architectural decisions), and `mkdocs build` passes cleanly.
- [ ] Operational script changes keep paired `scripts/*.ps1` and `scripts/*.sh` in sync.
- [ ] For `social_media_buffer` (or OCA-style addons), `i18n/pt_BR.po` is updated when user-facing strings change.
- [ ] `git status` and `git diff` confirm no secrets, stray artifacts, or out-of-scope edits.
