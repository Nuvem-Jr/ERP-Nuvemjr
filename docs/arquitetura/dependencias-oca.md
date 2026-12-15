# Dependências Externas (OCA & MuK)

Os módulos externos ficam versionados em `vendor/` para garantir builds reproduzíveis no **Odoo 20.0 Community**.

!!! danger "NUNCA faça upgrade cego de `vendor/`"
    Diversos módulos em `vendor/` utilizam **branches de migração ou Pull Requests específicos** para o Odoo 20.0 — especialmente `oca_contract`, `oca_mis_builder`, `oca_hr` e `oca_l10n_brazil`.

    **Não** sobrescreva essas pastas com `git pull` genérico, download direto da branch padrão ou atualização em lote sem antes verificar cada PR/branch abaixo e testar em ambiente local. Um upgrade cego pode quebrar o carregamento de módulos ou corromper dados em produção.

---

## Inventário exato de `vendor/`

| Pasta em `vendor/` | Repositório | Branch / PR exato (Odoo 20.0) | Módulos instalados |
| --- | --- | --- | --- |
| `muk_web/` | `muk-it/odoo-modules` | `@ 20.0` | `muk_web_theme` |
| `oca_server_ux/` | `OCA/server-ux` | `@ 20.0` | `date_range` |
| `oca_reporting_engine/` | `OCA/reporting-engine` | `@ 20.0` | `report_xlsx` |
| `oca_account_financial_tools/` | `OCA/account-financial-tools` | `@ 20.0` | `account_usability` |
| `oca_account_financial_reporting/` | `OCA/account-financial-reporting` | `@ 20.0` + PR `#1584` | `account_tax_balance`, `account_financial_report` |
| `oca_mis_builder/` | `OCA/mis-builder` | PR `#842` + PR `#853` | `mis_builder`, `mis_builder_budget` |
| `oca_contract/` | `OCA/contract` | PR `#1566` + PR `#1568` + port `19.0` → `20.0` | `contract`, `contract_sale`, `subscription_oca` |
| `oca_hr/` | `OCA/hr` | PR `#1636` @ `20.0-mig-hr_appraisal_oca` | `hr_appraisal_oca` |
| `oca_l10n_brazil/` | `OCA/l10n-brazil` | `@ 20.0` + PR `#5247` | `l10n_br_base`, `l10n_br_coa`, `l10n_br_crm`, `l10n_br_zip` |
