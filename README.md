# ERP Nuvem Jr. — Odoo 20.0 Community

Configuracao como codigo do ERP da **Nuvem Jr.** (Empresa Junior de Consultoria em Marketing) sobre **Odoo 20.0 Community**.

## Estrutura do Projeto

- `custom_addons/nuvemjr_marketing_agency/` — Modulo principal de configuracao da Nuvem Jr. (diretorias, cargos, CRM, 7 templates de projeto, catalogo de servicos, templates de proposta, contratos recorrentes, DRE no MIS Builder e 1 fluxo `[Exemplo]`).
- `custom_addons/nuvemjr_horizonte/` — Modulo de visao estrategica e hierarquia de metas (OKRs/iniciativas).
- `vendor/` — Modulos externos para Odoo 20.0:
  - `muk_web/` (`muk-it/odoo-modules` @ `20.0`) -> `muk_web_theme`
  - `oca_server_ux/` (`OCA/server-ux` @ `20.0`) -> `date_range`
  - `oca_reporting_engine/` (`OCA/reporting-engine` @ `20.0`) -> `report_xlsx`
  - `oca_account_financial_tools/` (`OCA/account-financial-tools` @ `20.0`) -> `account_usability`
  - `oca_account_financial_reporting/` (`OCA/account-financial-reporting` @ `20.0` + PR `#1584`) -> `account_tax_balance`, `account_financial_report`
  - `oca_mis_builder/` (`OCA/mis-builder` PR `#842` + PR `#853`) -> `mis_builder`, `mis_builder_budget`
  - `oca_contract/` (`OCA/contract` PR `#1566` + PR `#1568` + port `19.0` -> `20.0`) -> `contract`, `contract_sale`, `subscription_oca`
  - `oca_hr/` (`OCA/hr` PR `#1636` @ `20.0-mig-hr_appraisal_oca`) -> `hr_appraisal_oca`
  - `oca_l10n_brazil/` (`OCA/l10n-brazil` @ `20.0` + PR `#5247`) -> `l10n_br_base`, `l10n_br_coa`, `l10n_br_crm`, `l10n_br_zip`
- `odoo.conf` — Configuracao local com todos os `addons_path` para CLI (`odoo-bin`).
- `scripts/*.sh` — Scripts Bash para operacao na VPS Ubuntu (`erp.vitorkunz.com.br`): `install_nuvemjr.sh`, `update_odoo_service_conf.sh` e `setup_cloudflare_tunnel.sh`.
- `scripts/*.ps1` — Scripts PowerShell para operacao local no Windows (`erp1.vitorkunz.com.br`).
- `docs/`, `mkdocs.yml`, `requirements-docs.txt` — Portal de documentacao do ERP em **MkDocs Material** (paginas iniciais e secao `Diretoria & Gestao`).

## Documentacao (MkDocs Material)

- **Portal online:** [`https://docs.vitorkunz.com.br`](https://docs.vitorkunz.com.br) (publicado via **Cloudflare Pages** a partir da branch `main` e protegido por **Cloudflare Access**).
- **Pre-visualizacao local:**

```bash
pip install -r requirements-docs.txt
mkdocs serve
```

Para gerar os arquivos estaticos em `site/` (ignorado pelo Git):

```bash
mkdocs build
```

## Operacao na VPS Ubuntu (`https://erp.vitorkunz.com.br`)

### Atualizando o codigo e os modulos

```bash
git -C /opt/odoo/erp-nuvemjr pull --ff-only
sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -u
```

### Atualizando `/etc/odoo.conf` e validando dependencias

```bash
sudo /opt/odoo/erp-nuvemjr/scripts/update_odoo_service_conf.sh
```

### Cloudflare Tunnel (VPS)

```bash
# Verificar status do cloudflared e do Odoo:
/opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode check

# Configurar Named Tunnel como servico systemd:
sudo /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode named --token "<TOKEN_CLOUDFLARE>" --install-service
```

## Operacao Local no Windows (`https://erp1.vitorkunz.com.br`)

### Ativando no Servico Windows (`http://localhost:8069`)

Abra o **PowerShell como Administrador** e execute:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
& "c:\Odoo ERP\scripts\update_odoo_service_conf.ps1"
```

### Atualizando o Modulo Customizado

```powershell
& "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -UpdateOnly
```

### Cloudflare Tunnel (Windows)

```powershell
# Verificar infraestrutura:
& "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Check

# Produção com domínio fixo (em PowerShell como Administrador para instalar como serviço):
& "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Named -TunnelToken "<TOKEN_CLOUDFLARE>" -InstallService
```
