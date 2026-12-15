#!/usr/bin/env bash
set -euo pipefail

DATABASE="nuvemjr-test"
BACKUP_DIR=""
RETENTION_DAYS=30
SA_JSON="${NUVEMJR_GDRIVE_SA_JSON:-}"
DRIVE_FOLDER_ID="${NUVEMJR_GDRIVE_BACKUP_FOLDER_ID:-}"
SKIP_DRIVE_UPLOAD=false
REGISTER_CRON=false
CRON_SCHEDULE="0 3 * * *"

while [[ $# -gt 0 ]]; do
  case "$1" in
    -d|--database)
      DATABASE="$2"
      shift 2
      ;;
    -b|--backup-dir)
      BACKUP_DIR="$2"
      shift 2
      ;;
    -r|--retention-days)
      RETENTION_DAYS="$2"
      shift 2
      ;;
    --sa-json)
      SA_JSON="$2"
      shift 2
      ;;
    --folder-id)
      DRIVE_FOLDER_ID="$2"
      shift 2
      ;;
    --skip-drive-upload)
      SKIP_DRIVE_UPLOAD=true
      shift
      ;;
    --register-cron)
      REGISTER_CRON=true
      shift
      ;;
    --cron-schedule)
      CRON_SCHEDULE="$2"
      shift 2
      ;;
    -h|--help)
      echo "Uso: $0 [-d|--database DB] [-b|--backup-dir DIR] [-r|--retention-days N] [--sa-json PATH] [--folder-id ID] [--skip-drive-upload] [--register-cron]"
      exit 0
      ;;
    *)
      echo "Opcao desconhecida: $1" >&2
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$REPO_ROOT/backups/scheduled}"
ODOO_PYTHON="/opt/odoo/venv/bin/python3"
UPLOAD_SCRIPT="$SCRIPT_DIR/upload_backup_gdrive.py"
FILESTORE_DIR="/opt/odoo/data_dir/filestore/$DATABASE"

if [[ "$REGISTER_CRON" == true ]]; then
  SCRIPT_ABS="$SCRIPT_DIR/$(basename "${BASH_SOURCE[0]}")"
  CMD="\"$SCRIPT_ABS\" -d \"$DATABASE\" -b \"$BACKUP_DIR\" -r $RETENTION_DAYS"
  [[ -n "$SA_JSON" ]] && CMD="$CMD --sa-json \"$SA_JSON\""
  [[ -n "$DRIVE_FOLDER_ID" ]] && CMD="$CMD --folder-id \"$DRIVE_FOLDER_ID\""
  [[ "$SKIP_DRIVE_UPLOAD" == true ]] && CMD="$CMD --skip-drive-upload"

  CRON_LINE="$CRON_SCHEDULE $CMD >> /var/log/odoo/backup.log 2>&1"
  (crontab -l 2>/dev/null | grep -vF "$SCRIPT_ABS" || true; echo "$CRON_LINE") | crontab -
  echo ">>> Cron registrado: $CRON_LINE"
  exit 0
fi

mkdir -p "$BACKUP_DIR"

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
PREFIX="nuvemjr-backup-${DATABASE}-${TIMESTAMP}"
DUMP_FILE="$BACKUP_DIR/${PREFIX}.dump"
FILESTORE_TAR="$BACKUP_DIR/${PREFIX}-filestore.tar.gz"
GENERATED_FILES=()

echo ">>> Gerando dump PostgreSQL de '$DATABASE' em $DUMP_FILE..."
su - postgres -c "pg_dump -F c '${DATABASE}'" > "$DUMP_FILE"
GENERATED_FILES+=("$DUMP_FILE")

if [[ -d "$FILESTORE_DIR" ]] && [[ -n "$(ls -A "$FILESTORE_DIR" 2>/dev/null)" ]]; then
  echo ">>> Compactando filestore em $FILESTORE_TAR..."
  tar -czf "$FILESTORE_TAR" -C "$FILESTORE_DIR" .
  GENERATED_FILES+=("$FILESTORE_TAR")
else
  echo ">>> Filestore vazio ou ausente em $FILESTORE_DIR; pulando."
fi

if [[ "$RETENTION_DAYS" -gt 0 ]]; then
  find "$BACKUP_DIR" -maxdepth 1 -type f -name "nuvemjr-backup-*" -mtime +"$RETENTION_DAYS" -print -delete
fi

if [[ "$SKIP_DRIVE_UPLOAD" == true ]]; then
  echo ">>> Backup local concluido (--skip-drive-upload ativo)."
  exit 0
fi

if [[ -n "$SA_JSON" ]] && [[ -f "$SA_JSON" ]] && [[ -n "$DRIVE_FOLDER_ID" ]]; then
  echo ">>> Enviando backup para o Google Drive (folderId=$DRIVE_FOLDER_ID)..."
  "$ODOO_PYTHON" "$UPLOAD_SCRIPT" --sa-json "$SA_JSON" --folder-id "$DRIVE_FOLDER_ID" --retention-days "$RETENTION_DAYS" "${GENERATED_FILES[@]}"
  echo ">>> Backup local e envio ao Google Drive concluidos."
else
  echo ">>> Backup local concluido."
  echo ">>> Para ativar envio ao Google Drive, informe --sa-json e --folder-id (ou defina NUVEMJR_GDRIVE_SA_JSON e NUVEMJR_GDRIVE_BACKUP_FOLDER_ID)."
fi
