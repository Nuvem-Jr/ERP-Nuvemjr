# Integração Social Media (Buffer API)

Este documento descreve a arquitetura, o fluxo de dados, os contornos de compatibilidade com o Odoo 20 e a operação técnica do módulo próprio [`custom_addons/social_media_buffer`](https://github.com/Nuvem-Jr/ERP-Nuvemjr/tree/main/custom_addons/social_media_buffer).

Para a ficha técnica completa de modelos, campos e permissões, veja [`social_media_buffer` em Módulos Customizados](../modulos/social_media_buffer.md). Para o passo a passo de uso pela equipe, consulte o [Guia de Marketing](../diretoria/guia-marketing-social-media.md).

---

## Por que usar o Buffer em vez do OAuth direto da Meta?

O módulo comunitário `social_media_base` (OCA) suporta conectores diretos como `social_media_instagram`, mas exige criação de App na Meta, App Review, permissões avançadas e renovação de tokens OAuth com Redirect URI público.

O conector `social_media_buffer`:

- Utiliza a **API GraphQL oficial do Buffer** (`https://api.buffer.com`) com **Personal API Key** (`Bearer Token`), eliminando toda a burocracia de OAuth da Meta.
- É **genérico por canal**: começa atendendo o Instagram Business/Creator (`nuvemjr`), mas suporta qualquer rede conectada na conta do Buffer (LinkedIn, Facebook, TikTok, X, Threads, YouTube, Pinterest, Bluesky, Mastodon, Google Meu Negócio).
- Permite **agendamento nativo no Buffer** (`customScheduled` + `dueAt` em UTC), garantindo publicação mesmo quando uma instância local do Odoo está desligada.

---

## Arquitetura e Fluxos

```mermaid
flowchart LR
    subgraph Odoo["Odoo 20 (social_media_buffer)"]
        Wizard["wizard.social.account"]
        Account["social.account"]
        Post["social.post"]
        PostAcc["social.post.account"]
        Stats["social.account.statistics"]
        Ctrl["Controller /social_buffer/get_image|get_video"]
        Client["buffer_client.py"]
    end

    subgraph Buffer["Buffer API"]
        GQL["GraphQL API<br/>https://api.buffer.com"]
        Tus["Upload Service (tus)<br/>https://uploads.buffer.com/uploads"]
    end

    Wizard -->|"account / channels"| Client
    Post --> PostAcc
    PostAcc -->|"createPost / deletePost / post"| Client
    Account -->|"upload_asset (primário)"| Tus
    Client -->|"POST GraphQL"| GQL
    GQL -.->|"fallback URL assinada HMAC"| Ctrl
    Account -->|"posts (30 dias + metrics)"| Client
    PostAcc -->|"agrega por dia"| Stats
```

### 1. Conexão e Descoberta de Canais (`wizard.social.account`)
- O usuário informa a **API Key do Buffer** (ou reaproveita a chave salva em `ir.config_parameter` sob `social_media_buffer.default_api_key`).
- `BufferClient.list_all_channels()` consulta `account { organizations { id name } }` e `channels(input: { organizationId })`.
- Os canais encontrados são listados no modelo transitório `wizard.social.account.buffer.channel` com indicador de `already_linked` (`remote_ref == channel_id`).
- Ao confirmar, `social.account._associate_account()` cria/atualiza cada conta salvando `access_token`, `buffer_organization_id`, `buffer_service`, `buffer_scheduling_type` e o avatar baixado via `BinaryBytes`.

### 2. Publicação e Upload de Mídia
- **Upload primário (`tus`):** `BufferClient.upload_asset()` envia os bytes diretamente para `https://uploads.buffer.com/uploads` (limite de 100 MB em requisição única, escopo `assets:write`) e passa `{kind: {"id": asset_id}}` em `createPost`. Esse fluxo funciona **mesmo com Odoo rodando em `localhost`**.
- **Fallback por URL assinada:** se o serviço de upload rejeitar por falta do escopo `assets:write` (`401`/`403` → `BufferUploadScopeError`) e `web.base.url` for público (não `localhost`/`127.0.0.1`), o módulo gera uma URL assinada via HMAC-SHA256 (`/social_buffer/get_image/<id>?token=...` ou `/social_buffer/get_video/<id>?token=...`).
- **Modo de envio:**
  - `send_post == "schedule"` com `send_post_date` no futuro → `mode: "customScheduled"` + `dueAt` (ISO-8601 UTC).
  - Caso contrário → `mode: "shareNow"`.
- **Metadata do Instagram:** envia `metadata.instagram = {type: "post" | "reel" | "story", shouldShareToFeed: bool}`.
- **Exclusão e verificação:** `_delete_post_account()` chama `deletePost(input: { id })` (tratando `not found` graciosamente); `_check_remote_post_exists()` consulta `post(input: { id })` seguindo o contrato **fail-open** do `social_media_base` e sincroniza `buffer_post_status`, `post_account_url` e `published_date`.

### 3. Sincronização de Posts e Estatísticas (30 dias)
- `BufferClient.get_channel_posts()` pagina `posts(first: 50, after, input: {organizationId, filter: {channelIds, status: [sent, scheduled]}, sort: [{field: dueAt, direction: desc}]})` e interrompe a paginação assim que atinge posts mais antigos que 30 dias.
- **Fallback de escopo `insightsRead`:** se a chave não permitir consultar `metrics`, o cliente cai automaticamente para `QUERY_POSTS_BASIC` para não quebrar a importação dos posts.
- **Normalização (`parse_post_metrics`):**

| Métrica no Buffer (`PostMetric.type`) | Campo no Odoo (`social.post.account`) |
| :--- | :--- |
| `reactions`, `likes`, `favorites` | `like_count` |
| `comments`, `replies` | `comment_count` |
| `shares`, `reposts`, `retweets`, `reblogs` | `share_count` |
| `clicks`, `link_clicks` | `click_count` |
| `impressions`, `views`, `plays` (fallback: `reach`) | `impression_count` |
| `follows`, `new_follows`, `followers_gained` | `buffer_follows_count` |
| `engagement_rate` / `engagementRate` | `engagement` (convertido para razão `0..1`) |

- **Upsert idempotente:** `_sync_buffer_recent_posts(days=30)` busca por `(account_id, remote_ref)` em `social.post.account` (incluindo arquivados). Imagens são baixadas apenas se o `asset.id` (ou URL, quando `id` é `null`) ainda não existir em `media_refs`. Vídeos marcam `has_video = True`.
- **Série diária:** `_write_buffer_daily_statistics(days=30)` agrupa as publicações `posted` por `published_date.date()` e grava em `social.account.statistics` via `_write_statistics_rows()`.
- **Hooks do `social_media_base`:** o módulo implementa `_refresh_post_statistics()`, `_refresh_statistics()`, `_backfill_statistics()` e expõe o botão `action_sync_buffer_posts()`.

---

## Mapa de Arquivos do Módulo

```text
custom_addons/social_media_buffer/
├── __init__.py                        # Imports e uninstall_hook (_remove_social_media("buffer"))
├── __manifest__.py                    # Dependência: social_media_base | Exclui: social
├── buffer_client.py                   # Cliente GraphQL + upload tus + parsers de data/métricas
├── controllers/
│   └── social_media_buffer.py         # Rotas públicas assinadas HMAC para imagem/vídeo
├── data/
│   └── social_media_data.xml          # Registro social.media (media_type='buffer', noupdate=1)
├── i18n/
│   ├── social_media_buffer.pot        # Template exportado via odoo-bin i18n export
│   └── pt_BR.po                       # Tradução completa pt_BR
├── models/
│   ├── social_media.py                # Selection add ('buffer', 'Buffer') + action_open_account
│   ├── social_account.py              # Campos Buffer, upload, publicação, sync 30d e estatísticas
│   ├── social_account_statistics.py   # Soma posts importados no KPI de get_dashboard_data()
│   ├── social_post.py                 # Seletor Feed/Reels/Story + validações e avisos
│   └── social_post_account.py         # buffer_post_status, buffer_follows_count e ciclo de vida
├── security/
│   └── ir.access.csv                  # Permissões Odoo 20 para linhas do wizard
├── static/
│   ├── description/icon.png           # Ícone do card Buffer
│   └── src/xml/
│       └── statistics_dashboard_pt_br.xml  # Extensão QWeb PT-BR do painel de Estatísticas
├── tests/
│   ├── test_buffer_client.py          # Testes unitários do cliente GraphQL/tus/parsers
│   ├── test_wizard_buffer.py          # Testes do wizard de descoberta e vínculo
│   └── test_social_post_buffer.py     # Testes de validação, publicação, fallback, sync e controller
├── views/
│   ├── social_account_views.xml       # Aba Buffer (Seguidores editável) + botões no header
│   └── social_post_views.xml          # Campos de formato Instagram na seção Publishing
└── wizards/
    ├── wizard_social_account.py       # Descoberta de canais, vínculo e atualização de chave
    └── wizard_social_account.xml      # Interface do wizard
```

---

## Contornos de Compatibilidade (Odoo 20 + OCA)

Sem alterar código Python em `vendor/`, o módulo contorna seis incompatibilidades encontradas no ambiente Odoo 20.0 + `oca_social`:

| Problema encontrado | Onde ocorre | Como `social_media_buffer` resolve |
| :--- | :--- | :--- |
| `TypeError: use BinaryValue instead of bytes` | `social_media_base/models/social_account.py` (`_default_image`) | Sobrescreve `_default_image()` retornando `BinaryBytes(...)` e usa `.content` ao ler `attachment.sudo().raw`. |
| `ir.config_parameter.get_param/set_param` removidos | Odoo 20 + `social_media_base/tools.py` | Usa `get_str()`/`set_str()` em todo o módulo e implementa `_buffer_media_token()` compatível com o mesmo HMAC-SHA256. |
| `TypeError: unsupported operand type(s) for +: 'dict' and 'list'` | `social_media_linkedin` e `social_media_x` em `_fields_account_url()` | Sobrescreve `_get_web_url()` diretamente para contas `buffer`. |
| `engagement` sempre `0.0000` em contas não-X | `social_media_x` sobrescreve `_compute_engagement()` sem `super()` (e carrega alfabeticamente depois de `social_media_buffer`) | Recalcula e grava `interactions_count` e `engagement` explicitamente em `_refresh_account_statistics()`. |
| Gráficos de Estatísticas zerados (`date:day` em tupla) | `social_media_base/models/social_account_statistics.py` (`str(day)[:10]`) | Desempacota `raw_day[0]` da tupla `('2026-12-04', '04 dez. 2026')` retornada por `formatted_read_group("date:day")` e reconstrói `data["series"]` em `models/social_account_statistics.py`. |
| KPI `Posts` mostra apenas `social.post` criados no Odoo | `social.account.statistics.get_dashboard_data()` e `social.account._compute_post_count()` | Soma publicações `social.post.account` importadas (`post_id = False`, `state = 'posted'`). |

---

## Traduções (`pt_BR`)

- **`custom_addons/social_media_buffer/i18n/pt_BR.po`**: 100% traduzido e versionado no repositório principal.
- **`custom_addons/social_media_buffer/static/src/xml/statistics_dashboard_pt_br.xml`**: extensão QWeb carregada em `web.assets_backend` que garante todo o painel de **Estatísticas** em PT-BR (incluindo o cabeçalho `Post` no lugar de `Publicar`) independentemente dos arquivos `.po` em `vendor/`.
- **`vendor/oca_social/social_media_base/i18n/pt_BR.po`** (396 entradas) e **`vendor/oca_social/social_media_calendar/i18n/pt_BR.po`** (8 entradas): criados para traduzir as telas base e o calendário editorial mantendo termos de marketing em inglês (`Social Media`, `Dashboard`, `Posts`, `Story`, `Reels`, `Feed`, `Likes`, `Top posts`) e o botão `Post` como **Postar**.

!!! warning "Atenção ao atualizar `vendor/oca_social`"
    Como `vendor/oca_social/` não faz parte do controle Git principal, guarde ou reaplique os dois arquivos `pt_BR.po` caso a pasta seja substituída ou reclonada.

---

## Limitações Conhecidas da API do Buffer

- **Total de seguidores (`follower_count`):** o tipo GraphQL `Channel` ainda não expõe o total de seguidores da conta. Por isso, o campo **Seguidores** é editável manualmente na conta Buffer, enquanto `buffer_follows_count` captura os novos seguidores atribuídos a cada post do Instagram.
- **Assets antigos sem ID (`id: null`):** posts trazidos pelo backfill do Buffer podem retornar `assets[].id = null`; o conector usa a URL da imagem como chave de deduplicação em `media_refs`.

---

## Testes Automatizados e Operação

Executar a suíte completa do módulo (15 testes de cliente, wizard, validações, publicação, fallback, sync 30d e controller HTTP):

```powershell
& "C:\Program Files\Odoo 20.0.20261203\python\python.exe" "C:\Program Files\Odoo 20.0.20261203\server\odoo-bin" `
  -c "c:\Odoo ERP\odoo.conf" -d nuvemjr-test -u social_media_buffer `
  --http-port=8099 --test-tags /social_media_buffer --stop-after-init --log-level=test
```

Após atualizar código Python ou arquivos `pt_BR.po`, reinicie o serviço do Odoo (em PowerShell como Administrador) para recarregar o código e o cache de traduções JS em memória:

```powershell
Restart-Service -Name "odoo-server-20.0" -Force
```
