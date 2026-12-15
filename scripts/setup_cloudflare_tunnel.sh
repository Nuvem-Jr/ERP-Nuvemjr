#!/usr/bin/env bash
set -euo pipefail

MODE="check"
TUNNEL_TOKEN=""
INSTALL_SERVICE=false
TARGET_URL="http://127.0.0.1:8069"
INSTALL_PYTHON_DEPS=false
ODOO_PYTHON="/opt/odoo/venv/bin/python3"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      MODE="${2,,}"
      shift 2
      ;;
    --token)
      TUNNEL_TOKEN="$2"
      shift 2
      ;;
    --install-service)
      INSTALL_SERVICE=true
      shift
      ;;
    --target-url)
      TARGET_URL="$2"
      shift 2
      ;;
    --install-python-deps)
      INSTALL_PYTHON_DEPS=true
      shift
      ;;
    -h|--help)
      echo "Uso: $0 [--mode check|quick|named] [--token TOKEN] [--install-service] [--target-url URL] [--install-python-deps]"
      exit 0
      ;;
    *)
      echo "Opcao desconhecida: $1" >&2
      exit 1
      ;;
  esac
done

install_cloudflared_if_needed() {
  if command -v cloudflared >/dev/null 2>&1; then
    return 0
  fi
  echo ">>> cloudflared nao encontrado. Instalando pacote oficial..."
  wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb -O /tmp/cloudflared.deb
  dpkg -i /tmp/cloudflared.deb
  rm -f /tmp/cloudflared.deb
}

if [[ "$INSTALL_PYTHON_DEPS" == true ]]; then
  echo ">>> Instalando dependencias Python no virtualenv do Odoo..."
  su - odoo -s /bin/bash -c "'$ODOO_PYTHON' -m pip install --upgrade google-api-python-client google-auth ofxparse requests"
fi

case "$MODE" in
  check)
    echo "=== Status Infraestrutura ==="
    if command -v cloudflared >/dev/null 2>&1; then
      echo "[OK] cloudflared: $(command -v cloudflared) ($(cloudflared --version 2>&1 | head -n1))"
    else
      echo "[PENDENTE] cloudflared: nao instalado"
    fi

    echo "[INFO] cloudflared.service: $(systemctl is-active cloudflared 2>/dev/null || echo 'inativo')"
    echo "[INFO] odoo.service: $(systemctl is-active odoo 2>/dev/null || echo 'inativo')"

    CODE="$(curl -s -o /dev/null -w '%{http_code}' "$TARGET_URL/web/login" || true)"
    echo "[INFO] Odoo HTTP ($TARGET_URL/web/login): $CODE"
    ;;

  quick)
    install_cloudflared_if_needed
    echo ">>> Iniciando Cloudflare Quick Tunnel para $TARGET_URL..."
    exec cloudflared tunnel --no-autoupdate --url "$TARGET_URL"
    ;;

  named)
    if [[ -z "$TUNNEL_TOKEN" ]]; then
      echo "Para --mode named, informe --token '<TOKEN_DO_TUNEL>'." >&2
      exit 1
    fi
    install_cloudflared_if_needed
    if [[ "$INSTALL_SERVICE" == true ]]; then
      if [[ $EUID -ne 0 ]]; then
        echo "Instalar servico requer root (sudo)." >&2
        exit 1
      fi
      mkdir -p /etc/cloudflared
      printf '%s' "$TUNNEL_TOKEN" > /etc/cloudflared/token
      chmod 600 /etc/cloudflared/token

      cat << 'EOF' > /etc/systemd/system/cloudflared.service
[Unit]
Description=Cloudflare Named Tunnel for Odoo
After=network-online.target odoo.service
Wants=network-online.target

[Service]
Type=simple
ExecStart=/usr/bin/cloudflared tunnel --no-autoupdate run --token-file /etc/cloudflared/token
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
      systemctl daemon-reload
      systemctl enable --now cloudflared
      systemctl is-active cloudflared
    else
      echo ">>> Executando Named Tunnel em foreground..."
      exec cloudflared tunnel --no-autoupdate run --token "$TUNNEL_TOKEN"
    fi
    ;;

  *)
    echo "Modo invalido: $MODE (use check, quick ou named)" >&2
    exit 1
    ;;
esac
