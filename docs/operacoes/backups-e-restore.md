# Backups e Restore (Disaster Recovery)

A estratégia de backup do **ERP Nuvem Jr.** combina geração local automática (dump do PostgreSQL + arquivos do `filestore`) com envio externo para um **Google Shared Drive** institucional, usando uma **Service Account** sem depender de contas pessoais.

---

## 1. Como funciona a rotina de backup

Os scripts `scripts/backup_to_gdrive.ps1` (Windows) e `scripts/backup_to_gdrive.sh` (VPS Ubuntu), apoiados por `scripts/upload_backup_gdrive.py`, executam as seguintes etapas:

1. Geram o dump binário do PostgreSQL via `pg_dump -F c` no arquivo `nuvemjr-backup-<BANCO>-<YYYYMMDD-HHMMSS>.dump`.
2. Compactam o diretório `filestore/<BANCO>` (anexos, imagens, PDFs) em:
   - `nuvemjr-backup-<BANCO>-<YYYYMMDD-HHMMSS>-filestore.zip` (Windows)
   - `nuvemjr-backup-<BANCO>-<YYYYMMDD-HHMMSS>-filestore.tar.gz` (VPS Ubuntu)
3. Salvam localmente em `backups/scheduled/` e removem arquivos locais mais antigos que `RetentionDays` (**30 dias** por padrão).
4. Enviam ambos os arquivos para a pasta do **Google Shared Drive** via `upload_backup_gdrive.py` (com `supportsAllDrives=True`) e aplicam a mesma retenção de 30 dias no Drive para arquivos `nuvemjr-backup-*`.

!!! info "Credenciais fora do Git"
    O arquivo JSON da **Service Account** (`<CAMINHO_SA_JSON>`) e o ID da pasta no Shared Drive (`<ID_PASTA_SHARED_DRIVE>`) ficam apenas nas variáveis de ambiente `NUVEMJR_GDRIVE_SA_JSON` e `NUVEMJR_GDRIVE_BACKUP_FOLDER_ID` (ou passados por parâmetro) e guardados no cofre institucional — nunca no repositório.

---

## 2. Execução manual e agendamento diário (03:00)

=== "Windows (`scripts/backup_to_gdrive.ps1`)"

    ```powershell
    # Execução manual com envio ao Google Shared Drive:
    & "c:\Odoo ERP\scripts\backup_to_gdrive.ps1" `
      -Database <NOME_BANCO> `
      -ServiceAccountJson "<CAMINHO_SA_JSON>" `
      -DriveFolderId "<ID_PASTA_SHARED_DRIVE>"

    # Somente backup local (sem upload):
    & "c:\Odoo ERP\scripts\backup_to_gdrive.ps1" -Database <NOME_BANCO> -SkipDriveUpload

    # Registrar tarefa agendada diária às 03:00 (PowerShell como Administrador):
    & "c:\Odoo ERP\scripts\backup_to_gdrive.ps1" `
      -Database <NOME_BANCO> `
      -ServiceAccountJson "<CAMINHO_SA_JSON>" `
      -DriveFolderId "<ID_PASTA_SHARED_DRIVE>" `
      -RegisterScheduledTask -TaskTime "03:00"
    ```

    O parâmetro `-RegisterScheduledTask` cria a tarefa `NuvemJr-Odoo-Backup` no Agendador de Tarefas do Windows.

=== "VPS Ubuntu (`scripts/backup_to_gdrive.sh`)"

    ```bash
    # Execução manual com envio ao Google Shared Drive:
    /opt/odoo/erp-nuvemjr/scripts/backup_to_gdrive.sh \
      -d <NOME_BANCO> \
      --sa-json "<CAMINHO_SA_JSON>" \
      --folder-id "<ID_PASTA_SHARED_DRIVE>"

    # Somente backup local:
    /opt/odoo/erp-nuvemjr/scripts/backup_to_gdrive.sh -d <NOME_BANCO> --skip-drive-upload

    # Registrar cron diário às 03:00 (0 3 * * *), gravando log em /var/log/odoo/backup.log:
    sudo /opt/odoo/erp-nuvemjr/scripts/backup_to_gdrive.sh \
      -d <NOME_BANCO> \
      --sa-json "<CAMINHO_SA_JSON>" \
      --folder-id "<ID_PASTA_SHARED_DRIVE>" \
      --register-cron
    ```

---

## 3. Procedimento de Disaster Recovery (Restore e Teste de Integridade)

<!-- TODO: definir periodicidade de teste de restore (ex.: trimestral) e registrar local do log de validação -->

Use este passo a passo tanto para recuperação após desastre quanto para **simulações periódicas de integridade** em um banco limpo:

### Passo 1: Baixar o par de arquivos do Google Shared Drive

No Google Shared Drive de backups da Nuvem Jr., baixe o par do **mesmo timestamp**:

- `nuvemjr-backup-<BANCO>-<TIMESTAMP>.dump`
- `nuvemjr-backup-<BANCO>-<TIMESTAMP>-filestore.tar.gz` (ou `.zip`)

### Passo 2: Criar um banco PostgreSQL limpo

=== "VPS Ubuntu"

    ```bash
    sudo -u postgres createdb -O odoo "<BANCO_RESTORE>"
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:PGPASSWORD = "<SENHA_DB_POSTGRES>"
    & "C:\Program Files\Odoo 20.0.20261203\PostgreSQL\bin\createdb.exe" -h localhost -U odoo "<BANCO_RESTORE>"
    ```

### Passo 3: Restaurar o dump PostgreSQL

=== "VPS Ubuntu"

    ```bash
    sudo -u postgres pg_restore -d "<BANCO_RESTORE>" --no-owner --role=odoo \
      "/tmp/nuvemjr-backup-<BANCO>-<TIMESTAMP>.dump"
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:PGPASSWORD = "<SENHA_DB_POSTGRES>"
    & "C:\Program Files\Odoo 20.0.20261203\PostgreSQL\bin\pg_restore.exe" `
      -h localhost -U odoo -d "<BANCO_RESTORE>" --no-owner --role=odoo `
      "c:\Odoo ERP\backups\<ARQUIVO>.dump"
    ```

### Passo 4: Restaurar o `filestore` e ajustar permissões

=== "VPS Ubuntu"

    ```bash
    sudo mkdir -p "/opt/odoo/data_dir/filestore/<BANCO_RESTORE>"
    sudo tar -xzf "/tmp/nuvemjr-backup-<BANCO>-<TIMESTAMP>-filestore.tar.gz" \
      -C "/opt/odoo/data_dir/filestore/<BANCO_RESTORE>"
    sudo chown -R odoo:odoo "/opt/odoo/data_dir/filestore/<BANCO_RESTORE>"
    ```

=== "Windows (PowerShell)"

    ```powershell
    $TargetFs = "c:\Odoo ERP\data_dir\filestore\<BANCO_RESTORE>"
    New-Item -ItemType Directory -Force -Path $TargetFs | Out-Null
    Expand-Archive -Path "c:\Odoo ERP\backups\<ARQUIVO>-filestore.zip" -DestinationPath $TargetFs -Force
    ```

### Passo 5: Se for um teste de integridade (não produção), neutralizar ações automáticas

Antes de subir o Odoo sobre `<BANCO_RESTORE>` em ambiente de teste, garanta `web.base.url.freeze = True` e desative temporariamente servidores de e-mail de saída e crons se não quiser disparos reais:

```sql
INSERT INTO ir_config_parameter (key, value)
VALUES ('web.base.url.freeze', 'True')
ON CONFLICT (key) DO UPDATE SET value = 'True';

-- Opcional em testes: desativar crons e SMTP de saída
UPDATE ir_cron SET active = false;
UPDATE ir_mail_server SET active = false;
```

### Passo 6: Validar o ambiente restaurado

1. Inicie o Odoo apontando para `<BANCO_RESTORE>` (ou verifique se o serviço sobe sem erros).
2. Faça login e confira:
   - Anexos, logos e imagens carregam normalmente (prova de que o `filestore` bateu com o banco).
   - Registros recentes de **CRM**, **Projetos**, **Contratos** e **Financeiro** estão íntegros.
3. Registre a data do teste, o timestamp do backup utilizado e o resultado da validação.
