#!/usr/bin/env bash
set -euo pipefail

ALLOW_LIST_DB=false
SERVICE_CONF="/etc/odoo.conf"
ODOO_PYTHON="/opt/odoo/venv/bin/python3"
ODOO_SERVER_ADDONS="/opt/odoo/odoo-server/addons"
DATA_DIR="/opt/odoo/data_dir"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --allow-list-db)
      ALLOW_LIST_DB=true
      shift
      ;;
    -c|--conf)
      SERVICE_CONF="$2"
      shift 2
      ;;
    -h|--help)
      echo "Uso: $0 [--allow-list-db] [-c|--conf /etc/odoo.conf]"
      exit 0
      ;;
    *)
      echo "Opcao desconhecida: $1" >&2
      exit 1
      ;;
  esac
done

if [[ $EUID -ne 0 ]]; then
  echo "Este script precisa ser executado como root (use sudo)." >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo ">>> Parando servico odoo..."
systemctl stop odoo || true

mkdir -p "$DATA_DIR/filestore"
chown -R odoo:odoo "$DATA_DIR"

if [[ -f "$SERVICE_CONF" ]]; then
  TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
  BACKUP_CONF="${SERVICE_CONF}.bak-${TIMESTAMP}"
  cp "$SERVICE_CONF" "$BACKUP_CONF"
  echo ">>> Backup salvo em: $BACKUP_CONF"
fi

CANDIDATE_ADDONS=(
  "$ODOO_SERVER_ADDONS"
  "$REPO_ROOT/custom_addons"
  "$REPO_ROOT/vendor/muk_web"
  "$REPO_ROOT/vendor/oca_server_ux"
  "$REPO_ROOT/vendor/oca_server_backend"
  "$REPO_ROOT/vendor/oca_reporting_engine"
  "$REPO_ROOT/vendor/oca_account_financial_tools"
  "$REPO_ROOT/vendor/oca_account_financial_reporting"
  "$REPO_ROOT/vendor/oca_mis_builder"
  "$REPO_ROOT/vendor/oca_contract"
  "$REPO_ROOT/vendor/oca_account_reconcile"
  "$REPO_ROOT/vendor/oca_bank_statement_import"
  "$REPO_ROOT/vendor/oca_l10n_brazil"
  "$REPO_ROOT/vendor/oca_social"
  "$REPO_ROOT/vendor/oca_hr"
)

EXISTING_ADDONS=()
for path in "${CANDIDATE_ADDONS[@]}"; do
  if [[ -d "$path" ]]; then
    EXISTING_ADDONS+=("$path")
  fi
done

NEW_ADDONS_PATH="$(IFS=,; echo "${EXISTING_ADDONS[*]}")"
LIST_DB_VAL="False"
if [[ "$ALLOW_LIST_DB" == true ]]; then
  LIST_DB_VAL="True"
fi

"$ODOO_PYTHON" - << PYEOF
import configparser

conf_path = "${SERVICE_CONF}"
cfg = configparser.RawConfigParser()
cfg.optionxform = str
with open(conf_path, "r", encoding="utf-8-sig") as fh:
    cfg.read_file(fh)

if not cfg.has_section("options"):
    cfg.add_section("options")

cfg.set("options", "data_dir", "${DATA_DIR}")
cfg.set("options", "addons_path", "${NEW_ADDONS_PATH}")
cfg.set("options", "proxy_mode", "True")
cfg.set("options", "list_db", "${LIST_DB_VAL}")

for sec in cfg.sections():
    if sec != "options":
        for bad_opt in ("proxy_mode", "list_db", "data_dir", "addons_path"):
            if cfg.has_option(sec, bad_opt):
                cfg.remove_option(sec, bad_opt)

with open(conf_path, "w", encoding="utf-8", newline="\n") as fh:
    cfg.write(fh)
PYEOF

chown root:odoo "$SERVICE_CONF"
chmod 640 "$SERVICE_CONF"

echo ">>> Validando sintaxe do $SERVICE_CONF..."
"$ODOO_PYTHON" - << PYEOF
import configparser
p = configparser.RawConfigParser()
p.read("${SERVICE_CONF}", encoding="utf-8")
assert "options" in p.sections(), "Secao [options] ausente"
assert p.get("options", "proxy_mode") == "True", "proxy_mode invalido"
assert p.get("options", "list_db") == "${LIST_DB_VAL}", "list_db invalido"
print("CONF_OK data_dir:", p.get("options", "data_dir"), "proxy_mode:", p.get("options", "proxy_mode"), "list_db:", p.get("options", "list_db"))
PYEOF

echo ">>> Verificando dependencias Python no virtualenv..."
MISSING=()
"$ODOO_PYTHON" -c "import brazilcep" 2>/dev/null || MISSING+=("brazilcep")
"$ODOO_PYTHON" -c "import tweepy" 2>/dev/null || MISSING+=("tweepy")
"$ODOO_PYTHON" -c "import linkedin_api" 2>/dev/null || MISSING+=("linkedin-api-client")
"$ODOO_PYTHON" -c "import erpbrasil.base" 2>/dev/null || MISSING+=("erpbrasil.base")

if [[ ${#MISSING[@]} -gt 0 ]]; then
  echo ">>> Instalando dependencias ausentes: ${MISSING[*]}"
  su - odoo -s /bin/bash -c "'$ODOO_PYTHON' -m pip install ${MISSING[*]}"
fi

echo ">>> Iniciando servico odoo..."
systemctl start odoo
sleep 4
systemctl is-active odoo

echo ">>> Verificando http://127.0.0.1:8069/web/login..."
for _ in $(seq 1 20); do
  CODE="$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8069/web/login || true)"
  if [[ "$CODE" == "200" ]]; then
    echo ">>> HTTP 200 OK!"
    exit 0
  fi
  sleep 1
done

echo "AVISO: Servico ativo, mas /web/login nao retornou 200 em 20s." >&2
