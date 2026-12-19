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
- [ ] No **Google Cloud Console**, adicionar `https://docs.nuvemjr.com.br/_auth/callback` nos *Authorized redirect URIs* do cliente OAuth usado pela documentação (e remover a URI temporária após validar o acesso).
- [ ] No **Cloudflare Pages** (`erp-nuvemjr-docs` → **Settings → Variables and Secrets**), confirmar as variáveis de autenticação (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SESSION_SECRET`, `ALLOWED_DOMAINS` e `ALLOWED_EMAILS`) e desativar eventual aplicação do Cloudflare Access no domínio do MkDocs para não duplicar login.
- [ ] No Odoo (`?debug=1` → Parâmetros do Sistema), atualizar `web.base.url` para `https://erp.nuvemjr.com.br` e confirmar `web.base.url.freeze = True`.
- [ ] No **Google Cloud Console** (cliente OAuth do Login com Google), adicionar `https://erp.nuvemjr.com.br/auth_oauth/signin` nos *Authorized redirect URIs* e remover as URIs temporárias após validar o acesso.
- [ ] Testar login, carregamento de assets/CSS, geração de links em e-mails e desativar/redirecionar as rotas temporárias de `*.vitorkunz.com.br`.

---

## 4. Controle de acesso do portal de documentação (`functions/_middleware.js`)

O portal MkDocs no **Cloudflare Pages** usa `functions/_middleware.js` com **Google OAuth 2.0 (PKCE)** direto contra o Google, sem depender da VPS do Odoo e sem esbarrar no limite de 50 usuários do Cloudflare Access Free (veja a [ADR-003](../arquitetura/decisoes-arquiteturais.md)).

### Configuração no Google Cloud Console

1. Use um cliente OAuth do tipo **Web application** (pode ser dedicado à documentação ou o mesmo projeto do Google Cloud, mantendo a tela de consentimento em modo **External** e publicada com apenas os escopos básicos `openid email profile`, que não exigem verificação do Google).
2. Em **Authorized redirect URIs**, cadastre a URL exata de callback do domínio da documentação:
   - `https://<dominio-da-doc>/_auth/callback` (ex.: `https://docs.nuvemjr.com.br/_auth/callback`)
   - Se usar previews do Cloudflare Pages com domínio fixo de homologação, adicione também a URI correspondente.

### Variáveis e segredos no Cloudflare Pages

Em **Workers & Pages → `erp-nuvemjr-docs` → Settings → Variables and Secrets**, configure em **Production** (e **Preview**, se usado):

| Variável | Tipo | Valor / Exemplo |
| --- | --- | --- |
| `GOOGLE_CLIENT_ID` | Plaintext ou Secret | Client ID do cliente OAuth no Google Cloud Console. |
| `GOOGLE_CLIENT_SECRET` | Secret (criptografado) | Client Secret do cliente OAuth. |
| `SESSION_SECRET` | Secret (criptografado) | String aleatória com pelo menos 32 caracteres (ex.: gerada com `[Convert]::ToBase64String((1..48 | ForEach-Object { Get-Random -Maximum 256 }))` no PowerShell). |
| `ALLOWED_DOMAINS` | Plaintext | `nuvemjr.com.br` (múltiplos domínios podem ser separados por vírgula). |
| `ALLOWED_EMAILS` | Plaintext | Lista de e-mails Google externos autorizados, separados por vírgula (ex.: `dev1@ejparceira.com.br,contador@gmail.com`). |

### Como liberar e revogar acesso de externos

- **Membro interno (`@nuvemjr.com.br`):** entra direto com o botão **Entrar com Google**. O middleware exige `email_verified = true` e valida o domínio hospedado (`hd`). Ao suspender a conta no Google Workspace, novos logins param imediatamente (sessões já abertas expiram em até 8 horas).
- **Externo (EJ parceira, devs, contador):** adicione o e-mail da conta Google dele em `ALLOWED_EMAILS` e dispare um novo deploy (ou salve a variável e rode *Retry deployment* no Cloudflare Pages). Para revogar, remova o e-mail da variável e republique.
- **Desativar login duplo:** se o domínio da documentação já tiver uma aplicação em **Zero Trust → Access controls → Applications**, remova ou desative-a após confirmar que o middleware está ativo.

### Checklist rápido de validação (aba anônima)

1. Acessar `https://<dominio-da-doc>/search/search_index.json` redireciona (`302`) para `/_auth/login` sem expor o índice de busca.
2. Entrar com uma conta Google `@nuvemjr.com.br` ou listada em `ALLOWED_EMAILS` libera o portal.
3. Entrar com uma conta Google fora das regras exibe HTTP `403` com mensagem de acesso negado.
4. Acessar `/_auth/logout` limpa o cookie e volta para `/_auth/login`.
