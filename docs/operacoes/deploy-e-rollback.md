# Deploy e Rollback

Este runbook define o fluxo seguro para publicar atualizações dos módulos do **ERP Nuvem Jr.** e reverter o ambiente caso algo falhe após o deploy.

!!! info "Ambientes atuais: Windows (local) vs. VPS Ubuntu (produção)"
    - **Ambiente local / túnel Windows (`erp1.vitorkunz.com.br`):** serviço Windows `odoo-server-20.0` e scripts `scripts/*.ps1`.
    - **Ambiente VPS Ubuntu (`erp.vitorkunz.com.br`):** serviço `systemd` (`odoo`), configuração em `/etc/odoo.conf`, repositório em `/opt/odoo/erp-nuvemjr` e scripts `scripts/*.sh`.

    <!-- TODO: atualizar comandos systemd/Docker após cutover para VPS -->

---

## 1. Checklist obrigatório pré-deploy

Execute antes de qualquer atualização em homologação ou produção:

- [ ] Alterações testadas localmente, revisadas e mergeadas na branch `main`.
- [ ] **Backup obrigatório** do banco gerado via `pg_dump -F c` imediatamente antes do update.
- [ ] Se houve mudança em anexos, templates ou dados binários, garantir também backup do `filestore`.
- [ ] Avisar o **Ponto Focal Interno** da Nuvem Jr. sobre a janela breve de reinicialização do serviço.
- [ ] Verificar se houve alteração em `addons_path` (novas pastas em `vendor/`) ou novas bibliotecas Python — se sim, rodar `update_odoo_service_conf` antes de subir o módulo.

---

## 2. Comandos reais de deploy (`-u`)

Os scripts `install_nuvemjr.ps1` e `install_nuvemjr.sh` já geram um dump prévio em `backups/<banco>-<timestamp>.dump` via `pg_dump -F c` antes de rodar o `odoo-bin` com `--stop-after-init`.

=== "VPS Ubuntu (produção)"

    ```bash
    # 1. Atualizar o código como dono do repositório
    sudo -u odoo git -C /opt/odoo/erp-nuvemjr pull --ff-only

    # 2. (Somente se mudou addons_path ou dependências Python)
    sudo /opt/odoo/erp-nuvemjr/scripts/update_odoo_service_conf.sh

    # 3. Backup prévio + parada do serviço + upgrade (-u) + start automático
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d <NOME_BANCO> -u
    ```

    Para atualizar outro módulo específico (ex.: `nuvemjr_horizonte`):

    ```bash
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d <NOME_BANCO> -u -m nuvemjr_horizonte
    ```

=== "Windows (local / `erp1`)"

    ```powershell
    # 1. Atualizar código
    git -C "c:\Odoo ERP" pull --ff-only

    # 2. (Opcional) Parar serviço caso esteja rodando antes de atualizar o banco
    Stop-Service -Name "odoo-server-20.0"

    # 3. Backup prévio + upgrade (-u nuvemjr_marketing_agency)
    & "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -Database <NOME_BANCO> -UpdateOnly

    # 4. Iniciar serviço e validar
    Start-Service -Name "odoo-server-20.0"
    ```

### Validação pós-deploy

```bash
# VPS Ubuntu: confirmar serviço ativo e resposta HTTP 200
systemctl is-active odoo
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8069/web/login
```

---

## 3. Passo a passo de Rollback

Se o serviço não subir, retornar erro 500 ou quebrar uma tela crítica após o deploy:

### Passo 1: Parar o serviço do Odoo

=== "VPS Ubuntu"

    ```bash
    sudo systemctl stop odoo
    ```

=== "Windows (PowerShell Admin)"

    ```powershell
    Stop-Service -Name "odoo-server-20.0" -Force
    ```

### Passo 2: Voltar o código para o último commit estável

Identifique o commit anterior (`git log -n 5 --oneline`) e volte o repositório para a revisão estável:

```bash
# Na VPS (como usuário odoo):
sudo -u odoo git -C /opt/odoo/erp-nuvemjr checkout <COMMIT_ESTAVEL>
```

*(Depois do incidente estabilizado, crie um `git revert` na `main` para não deixar a VPS em `detached HEAD`.)*

### Passo 3: Restaurar o dump pré-deploy

Use o arquivo `.dump` gerado em `backups/` antes da atualização:

=== "VPS Ubuntu"

    ```bash
    sudo -u postgres dropdb --if-exists "<NOME_BANCO>"
    sudo -u postgres createdb -O odoo "<NOME_BANCO>"
    sudo -u postgres pg_restore -d "<NOME_BANCO>" --no-owner --role=odoo \
      "/opt/odoo/erp-nuvemjr/backups/<ARQUIVO_PRE_DEPLOY>.dump"
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:PGPASSWORD = "<SENHA_DB_POSTGRES>"
    & "C:\Program Files\Odoo 20.0.20261203\PostgreSQL\bin\dropdb.exe" -h localhost -U odoo --if-exists "<NOME_BANCO>"
    & "C:\Program Files\Odoo 20.0.20261203\PostgreSQL\bin\createdb.exe" -h localhost -U odoo "<NOME_BANCO>"
    & "C:\Program Files\Odoo 20.0.20261203\PostgreSQL\bin\pg_restore.exe" -h localhost -U odoo -d "<NOME_BANCO>" --no-owner --role=odoo "c:\Odoo ERP\backups\<ARQUIVO_PRE_DEPLOY>.dump"
    ```

### Passo 4: Reiniciar e conferir logs

=== "VPS Ubuntu"

    ```bash
    sudo systemctl start odoo
    sudo journalctl -u odoo -n 100 --no-pager
    curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8069/web/login
    ```

=== "Windows (PowerShell Admin)"

    ```powershell
    Start-Service -Name "odoo-server-20.0"
    Invoke-WebRequest -Uri "http://127.0.0.1:8069/web/login" -UseBasicParsing | Select-Object StatusCode
    ```
