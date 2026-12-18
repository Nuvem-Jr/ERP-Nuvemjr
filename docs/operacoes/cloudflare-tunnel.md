# Cloudflare Tunnel

O **ERP Nuvem Jr.** não expõe portas diretamente na internet. Todo acesso externo passa pelo **Cloudflare Tunnel (`cloudflared`)**, tanto na VPS Ubuntu quanto em testes locais no Windows.

---

## 1. Requisitos obrigatórios no `odoo.conf`

Para que o Odoo funcione corretamente atrás do Cloudflare Tunnel sem vazar a listagem de bancos nem gerar URLs HTTP quebradas, duas diretivas são obrigatórias na seção `[options]` do `odoo.conf`:

```ini
proxy_mode = True
list_db = False
```

- **`proxy_mode = True`:** faz o Odoo confiar nos cabeçalhos `X-Forwarded-*` enviados pelo túnel, preservando HTTPS em redirecionamentos, links e cookies de sessão.
- **`list_db = False`:** bloqueia o gerenciador público de bancos (`/web/database/manager`) e impede a enumeração de bancos na tela de login.

Os scripts `update_odoo_service_conf.ps1` e `update_odoo_service_conf.sh` garantem automaticamente essas duas configurações.

### Regra obrigatória na Cloudflare (`X-Forwarded-Host`)

No **Odoo 20.0**, o middleware `ProxyFix` só é ativado quando **`proxy_mode = True` e o cabeçalho `X-Forwarded-Host` está presente** na requisição. Como o **Cloudflare Tunnel (`cloudflared`)** não envia `X-Forwarded-Host` por padrão, sem essa regra o Odoo gera redirecionamentos e URLs de callback (como `/auth_oauth/signin` no Login com Google) com **`http://`** em vez de **`https://`**, causando erro `redirect_uri_mismatch`.

Configure na zona Cloudflare (**Rules → Transform Rules → Modify Request Header**, fase `http_request_late_transform`):

- **Expressão:** `(http.host in {"erp.vitorkunz.com.br" "erp1.vitorkunz.com.br"})`
- **Ação:** `Set dynamic` → header `X-Forwarded-Host` = `http.host`

---

## 2. Uso do script `setup_cloudflare_tunnel`

### Modo `Check` (diagnóstico)

Verifica se o `cloudflared` está instalado, o status do serviço `cloudflared`, o status do serviço do Odoo, se o endpoint `/web/login` responde HTTP 200 e se as bibliotecas Python auxiliares (`google-api-python-client`, `google-auth`, `ofxparse`, `requests`) estão presentes.

=== "Windows (PowerShell)"

    ```powershell
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Check

    # Para instalar também as dependências Python (PowerShell como Admin):
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Check -InstallPythonDeps
    ```

=== "VPS Ubuntu (Bash)"

    ```bash
    /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode check

    # Para instalar dependências Python no virtualenv:
    sudo /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode check --install-python-deps
    ```

### Modo `Quick` (túnel temporário para teste rápido)

Sobe um túnel efêmero (`*.trycloudflare.com`) em primeiro plano apontando para o Odoo local (`Ctrl+C` encerra). Se o `cloudflared` não estiver instalado, o script instala automaticamente (`winget` no Windows ou `.deb` oficial no Ubuntu).

=== "Windows (PowerShell)"

    ```powershell
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Quick
    ```

=== "VPS Ubuntu (Bash)"

    ```bash
    /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode quick
    ```

### Modo `Named` (produção com domínio fixo e serviço)

Conecta o ambiente ao túnel nomeado criado no painel **Cloudflare Zero Trust → Networks → Tunnels** usando o token do túnel (salvo no cofre institucional):

=== "Windows (PowerShell como Administrador)"

    ```powershell
    # Instalar e iniciar como serviço do Windows:
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Named -TunnelToken "<TOKEN_CLOUDFLARE>" -InstallService

    # Ou apenas testar em primeiro plano (sem -InstallService):
    & "c:\Odoo ERP\scripts\setup_cloudflare_tunnel.ps1" -Mode Named -TunnelToken "<TOKEN_CLOUDFLARE>"
    ```

=== "VPS Ubuntu (Bash com `sudo`)"

    ```bash
    # Salva o token em /etc/cloudflared/token (chmod 600) e cria/ativa cloudflared.service:
    sudo /opt/odoo/erp-nuvemjr/scripts/setup_cloudflare_tunnel.sh --mode named --token "<TOKEN_CLOUDFLARE>" --install-service
    ```

---

## 3. Checklist de migração de domínio (`*.vitorkunz.com.br` → `*.nuvemjr.com.br`)

<!-- TODO: definir data do cutover definitivo para *.nuvemjr.com.br -->

Quando a Nuvem Jr. realizar a virada dos domínios temporários para o domínio definitivo:

- [ ] No **Cloudflare Zero Trust → Tunnels**, configurar o *Public Hostname* `erp.nuvemjr.com.br` apontando para `http://127.0.0.1:8069`.
- [ ] Na zona `nuvemjr.com.br` (**Rules → Transform Rules → Modify Request Header**), criar a regra que define `X-Forwarded-Host = http.host` para `erp.nuvemjr.com.br`.
- [ ] No **Cloudflare Pages** (`erp-nuvemjr-docs`), associar o domínio customizado `docs.nuvemjr.com.br` e confirmar o registro DNS `CNAME` proxied na zona `nuvemjr.com.br`.
- [ ] No **Cloudflare Access**, replicar/atualizar as aplicações protegidas e as políticas de e-mails liberados para `docs.nuvemjr.com.br` (e quaisquer rotas restritas em `*.nuvemjr.com.br`).
- [ ] No Odoo (`?debug=1` → Parâmetros do Sistema), atualizar `web.base.url` para `https://erp.nuvemjr.com.br` e confirmar `web.base.url.freeze = True`.
- [ ] No **Google Cloud Console** (cliente OAuth do Login com Google), adicionar `https://erp.nuvemjr.com.br/auth_oauth/signin` nos *Authorized redirect URIs* e remover as URIs temporárias após validar o acesso.
- [ ] Testar login, carregamento de assets/CSS, geração de links em e-mails e desativar/redirecionar as rotas temporárias de `*.vitorkunz.com.br`.
