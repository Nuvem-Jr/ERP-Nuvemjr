#!/usr/bin/env bash
set -euo pipefail

DATABASE="nuvemjr-test"
UPDATE_ONLY=false
MODULE="nuvemjr_marketing_agency"
ODOO_CONF="/etc/odoo.conf"
ODOO_PYTHON="/opt/odoo/venv/bin/python3"
ODOO_BIN="/opt/odoo/odoo-server/odoo-bin"
ODOO_USER="odoo"

while [[ $# -gt 0 ]]; do
  case "$1" in
    -d|--database)
      DATABASE="$2"
      shift 2
      ;;
    -u|--update-only)
      UPDATE_ONLY=true
      shift
      ;;
    -m|--module)
      MODULE="$2"
      shift 2
      ;;
    -c|--conf)
      ODOO_CONF="$2"
      shift 2
      ;;
    -h|--help)
      echo "Uso: $0 [-d|--database DB] [-u|--update-only] [-m|--module MODULO] [-c|--conf ODOO_CONF]"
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
BACKUP_DIR="$REPO_ROOT/backups"
mkdir -p "$BACKUP_DIR"

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_FILE="$BACKUP_DIR/${DATABASE}-${TIMESTAMP}.dump"

echo ">>> Gerando backup de seguranca em $BACKUP_FILE..."
su - postgres -c "pg_dump -F c '${DATABASE}'" > "$BACKUP_FILE"

FLAG="-i"
if [[ "$UPDATE_ONLY" == true ]]; then
  FLAG="-u"
fi

echo ">>> Parando servico odoo..."
systemctl stop odoo || true

echo ">>> Executando odoo-bin ($FLAG $MODULE) no banco $DATABASE..."
su - "$ODOO_USER" -s /bin/bash -c \
  "'$ODOO_PYTHON' '$ODOO_BIN' -c '$ODOO_CONF' -d '$DATABASE' $FLAG '$MODULE' --stop-after-init --log-level=info"

echo ">>> Reiniciando servico odoo..."
systemctl start odoo
systemctl is-active odoo

echo ">>> Concluido com sucesso!"
