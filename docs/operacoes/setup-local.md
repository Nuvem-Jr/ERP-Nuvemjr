# Setup Local e Homologação

Este runbook mostra como subir um ambiente local ou de homologação do **Odoo 20.0** para desenvolver e testar alterações **sem encostar no banco de produção**.

!!! danger "Regra zero: nunca aponte seu ambiente local para produção"
    O `odoo.conf` local deve sempre apontar para `localhost` e usar um banco isolado (ex.: `nuvemjr-test` ou `nuvemjr-dev`). Nunca use credenciais ou túneis de produção na máquina de desenvolvimento.

---

## 1. Pré-requisitos

- **Odoo 20.0 Community** e **PostgreSQL** instalados localmente.
- Repositório `vitorkunz/ERP-Nuvemjr` clonado.
- Acesso ao cofre institucional caso precise de credenciais de homologação (nunca grave senhas no Git).

---

## 2. Criar o `odoo.conf` local a partir do exemplo

1. Copie `odoo.conf.example` para `odoo.conf` na raiz do repositório (este arquivo já está no `.gitignore`):

=== "Windows (PowerShell)"

    ```powershell
    Copy-Item "c:\Odoo ERP\odoo.conf.example" "c:\Odoo ERP\odoo.conf"
    ```

=== "Linux / WSL"

    ```bash
    cp odoo.conf.example odoo.conf
    ```

2. Edite `odoo.conf` substituindo os placeholders por valores locais seguros:
   - `db_host = localhost`
   - `db_user = odoo`
   - `db_password = <SENHA_DB_LOCAL>`
   - `admin_passwd = <ADMIN_PASSWD_LOCAL>`
   - `data_dir` apontando para a pasta `data_dir` local
   - `addons_path` listando os addons core, `custom_addons` e todas as subpastas necessárias de `vendor/`

---

## 3. Sincronizar serviço, `addons_path` e dependências Python

Use os scripts do repositório para configurar o serviço local, garantir `proxy_mode = True` / `list_db = False`, sincronizar o `filestore` e instalar as dependências Python dos módulos.

=== "Windows (PowerShell como Administrador)"

    ```powershell
    Set-ExecutionPolicy -Scope Process Bypass -Force
    & "c:\Odoo ERP\scripts\update_odoo_service_conf.ps1"
    ```

    Para instalar também as dependências usadas pelo Cloudflare Tunnel, leitura OFX e envio de backup ao Google Drive (`google-api-python-client`, `google-auth`, `ofxparse`, `requests`):

    ```powershell
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Check -InstallPythonDeps
    ```

=== "Linux / VPS (Bash)"

    ```bash
    sudo /opt/odoo/erp-nuvemjr/scripts/update_odoo_service_conf.sh
    sudo /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode check --install-python-deps
    ```

O script `update_odoo_service_conf` realiza automaticamente:

1. Para o serviço do Odoo (`odoo-server-20.0` no Windows / `odoo` no Linux).
2. Faz backup do `odoo.conf` atual (`*.bak-<timestamp>`).
3. Atualiza `data_dir`, `addons_path`, `proxy_mode = True` e `list_db = False` na seção `[options]`.
4. Verifica e instala dependências Python ausentes (`brazilcep`, `tweepy`, `linkedin-api-client` e, no Linux, `erpbrasil.base`).
5. Reinicia o serviço e valida `HTTP 200` em `http://127.0.0.1:8069/web/login`.

---

## 4. Instalar ou atualizar os módulos em um banco de teste

Crie um banco limpo para testes (ou restaure um dump de homologação conforme [Backups e Restore](backups-e-restore.md)) e rode o instalador:

=== "Windows (PowerShell)"

    ```powershell
    # Primeira instalação (-i nuvemjr_marketing_agency) com pg_dump prévio:
    & "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -Database nuvemjr-test

    # Atualização após alterar XML, CSV ou novos campos (-u):
    & "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -Database nuvemjr-test -UpdateOnly
    ```

=== "Linux / VPS (Bash)"

    ```bash
    # Primeira instalação:
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d nuvemjr-test

    # Atualização (-u):
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d nuvemjr-test -u
    ```

---

## 5. Proteger URLs em bancos restaurados (`web.base.url.freeze`)

!!! warning "Proteja os links de e-mail: `web.base.url.freeze = True`"
    No Odoo, sempre que um usuário administrador faz login, o sistema atualiza automaticamente o parâmetro `web.base.url` com a URL usada no navegador.

    Se você restaurar uma cópia do banco e logar em `http://localhost:8069`, o Odoo sobrescreve `web.base.url` para `localhost:8069` — quebrando links de propostas, portal do cliente, reset de senha e e-mails automáticos caso esse banco volte para homologação/produção.

**Como garantir o bloqueio antes de navegar no ERP:**

1. Acesse com o modo desenvolvedor ativo (`?debug=1`).
2. Vá em **Configurações → Técnico → Parâmetros → Parâmetros do Sistema**.
3. Confira ou crie os dois registros:
   - `web.base.url` = URL oficial do ambiente (ex.: `https://erp1.vitorkunz.com.br` em homologação Windows ou `https://erp.vitorkunz.com.br` em produção).
   - `web.base.url.freeze` = `True`

Se preferir conferir ou ajustar direto no banco local após um restore (substituindo `<NOME_BANCO>` e `<URL_AMBIENTE>`):

```sql
INSERT INTO ir_config_parameter (key, value)
VALUES ('web.base.url.freeze', 'True')
ON CONFLICT (key) DO UPDATE SET value = 'True';

INSERT INTO ir_config_parameter (key, value)
VALUES ('web.base.url', '<URL_AMBIENTE>')
ON CONFLICT (key) DO UPDATE SET value = '<URL_AMBIENTE>';
```
