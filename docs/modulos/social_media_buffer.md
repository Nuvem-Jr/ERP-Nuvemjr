# `social_media_buffer` (Social Media — Buffer)

Documentação técnica do módulo conector de redes sociais da Nuvem Jr. Ele aparece no Odoo dentro do app **Social Media** como o provedor **Buffer**.

- Versão no `__manifest__.py`: `20.0.1.0.0`
- Categoria: `Social Network`
- Licença: `AGPL-3`
- Status de desenvolvimento: `Beta`
- Hook de desinstalação: `uninstall_hook` (`env["social.account"]._remove_social_media("buffer")`)
- Exclusão declarada: `excludes: ["social"]` (conflita com o módulo Enterprise `social`)

## 1. Propósito e escopo

Esse módulo estende o `social_media_base` (OCA) para conectar o Odoo 20.0 Community à **API GraphQL oficial do Buffer** (`https://api.buffer.com`) e ao serviço de upload resumível **`tus`** (`https://uploads.buffer.com/uploads`). Ele elimina a necessidade de criar app na Meta, passar por App Review ou manter tokens OAuth com Redirect URI público.

O conector é genérico por canal: hoje atende o Instagram Business/Creator (`nuvemjr`), mas suporta qualquer rede conectada à organização do Buffer — **LinkedIn**, **TikTok**, **Facebook**, **X (Twitter)**, **Threads**, **YouTube**, **Pinterest**, **Bluesky**, **Mastodon** e **Google Meu Negócio** (no plano gratuito do Buffer cabem até 3 canais, ex.: Instagram + LinkedIn + TikTok).

Na prática, o módulo cobre:

- Descoberta e vínculo de organizações e canais via assistente (`wizard.social.account`) usando Personal API Key (`Bearer Token`).
- Publicação imediata (`mode: "shareNow"`) e agendamento nativo no Buffer (`mode: "customScheduled"` + `dueAt` em UTC), garantindo disparo mesmo se uma instância local do Odoo estiver desligada.
- Formatos específicos para Instagram (**Feed** com imagem única ou carrossel até 10 imagens, **Reels** e **Story**) com validações preventivas antes do envio.
- Exclusão remota via `deletePost` e verificação fail-open via `post(input: { id })` com atualização de status, link publicado e data de envio.
- Sincronização dos últimos 30 dias de posts (upsert idempotente por `remote_ref`) e métricas normalizadas (incluindo `follows` por post no Instagram), alimentando a série diária em `social.account.statistics`.
- Campo `follower_count` editável manualmente na conta Buffer (já que `Channel` ainda não expõe o total de seguidores na API do Buffer).

Para o passo a passo de uso no dia a dia, consulte o [Guia de Marketing](../diretoria/guia-marketing-social-media.md). Para o desenho detalhado de integração, protocolos e fallbacks, veja [Integração Social Media (Buffer)](../arquitetura/integracao-social-media-buffer.md).

## 2. Dependências (`depends`, `excludes` e Python)

O `__manifest__.py` mantém o módulo enxuto e desacoplado do core (`nuvemjr_marketing_agency`) e do `nuvemjr_horizonte`:

| Tipo | Declaração | Observação |
| --- | --- | --- |
| Módulo OCA (`vendor/oca_social/`) | `depends: ["social_media_base"]` | Fornece os modelos base de contas, posts, estatísticas e URLs assinadas. |
| Conflito | `excludes: ["social"]` | Incompatível com o módulo Enterprise `social`. |
| Dependência Python | `external_dependencies: {"python": ["requests"]}` | Usada em `buffer_client.py` e no download de avatares e mídias. |

Recomenda-se manter o `social_media_calendar` (`vendor/oca_social/`, `auto_install: True`) instalado junto com o `calendar` para habilitar a visão de calendário editorial em **Social Media → Posts**.

## 3. Modelos, cliente e rotas (`buffer_client.py`, `models/`, `wizards/`, `controllers/`)

O diagrama abaixo resume o fluxo entre os componentes internos do módulo e os endpoints do Buffer:

```mermaid
flowchart LR
    Wizard["wizard.social.account"] -->|"list_all_channels()"| Client["BufferClient (buffer_client.py)"]
    Wizard -->|"vincula canais"| Account["social.account"]
    Post["social.post"] -->|"publica ou agenda"| PostAcc["social.post.account"]
    Account -->|"upload_asset (tus)"| Tus["uploads.buffer.com/uploads"]
    PostAcc -->|"createPost / deletePost / post"| Client
    Client -->|"POST GraphQL"| GQL["api.buffer.com"]
    GQL -.->|"fallback URL assinada HMAC"| Ctrl["/social_buffer/get_image|get_video"]
    Account -->|"sync 30 dias + metricas"| Client
    PostAcc -->|"agrega por dia"| Stats["social.account.statistics"]
```

A maior parte da lógica estende os modelos do `social_media_base` via `_inherit`; apenas a linha de seleção de canais no assistente é criada do zero com `_name`:

| Modelo (`_name` / `_inherit`) | Tipo | Arquivo | Campos principais e computados | Métodos e regras de negócio |
| --- | --- | --- | --- | --- |
| `social.media` | Herdado (`_inherit`) | `models/social_media.py` | `media_type` (`selection_add`: `("buffer", "Buffer")`) | `action_open_account()` abre `wizard.social.account` com `default_media_id` para o provedor `buffer`. |
| `social.account` | Herdado (`_inherit`) | `models/social_account.py` | `buffer_organization_id`, `buffer_service`, `buffer_scheduling_type`, `buffer_new_follows_30d` | `_default_image` (retorna `BinaryBytes`); `_get_web_url` e `_get_buffer_account_url`; `_buffer_media_token` e `_media_public_url`; `_post_buffer_media`; `_delete_buffer_post`; `_sync_buffer_recent_posts(days=30)`; `_write_buffer_daily_statistics(days=30)`; `_refresh_post_statistics`; `_refresh_statistics`; `_backfill_statistics`; `_refresh_account_statistics`; `_compute_post_count`; `_compute_engagement`; `action_sync_buffer_posts`; `validate_access_token`; `_update_account_data`. |
| `social.post` | Herdado (`_inherit`) | `models/social_post.py` | `has_buffer_instagram`, `buffer_instagram_post_type` (`post`, `reel`, `story`), `buffer_instagram_share_to_feed` | `_get_locked_content_fields` trava formato após envio; `_get_post_errors` valida legenda (máx. 2.200 chars), mídia obrigatória, Reel (1 vídeo sem imagem), Story (1 arquivo), Carrossel (até 10 imagens) e proibição de misturar imagem e vídeo; `_get_post_warnings` avisa sobre agendamento direto no Buffer e URL local. |
| `social.post.account` | Herdado (`_inherit`) | `models/social_post_account.py` | `buffer_post_status`, `buffer_follows_count` | `_action_post` publica sob `_publish_guard()`; `_delete_post_account` delega para `_delete_buffer_post`; `_check_remote_post_exists` consulta `post(input: { id })` em contrato fail-open e sincroniza status, `post_account_url` e `published_date`. |
| `social.account.statistics` | Herdado (`_inherit`) | `models/social_account_statistics.py` | — | `get_dashboard_data` reconstrói `data["series"]` desempacotando a tupla `date:day` retornada pelo Odoo 20 e soma publicações importadas (`post_id = False`, `state = "posted"`) ao KPI `posts`. |
| `wizard.social.account` | Herdado (`_inherit`) | `wizards/wizard_social_account.py` | `buffer_api_key`, `buffer_save_api_key`, `buffer_scheduling_type`, `buffer_channel_ids`, `buffer_channels_fetched` | `action_buffer_fetch_channels` carrega organizações e canais; `_action_valid_add_account` e `_action_add_account` vinculam os canais selecionados (e salvam a chave padrão se marcado por admin); `_update_account` atualiza chave/dados do canal existente. |
| `wizard.social.account.buffer.channel` | Criado (`_name`, `TransientModel`) | `wizards/wizard_social_account.py` | `wizard_id`, `selected`, `channel_id`, `organization_id`, `organization_name`, `name`, `username`, `service`, `avatar_url`, `scheduling_type`, `already_linked` | Linha transitória exibida no wizard para seleção em lote dos canais encontrados na API do Buffer. |

### Cliente HTTP/GraphQL (`buffer_client.py`)

Encapsula toda a comunicação externa em `BufferClient`, facilitando mocks nos testes:

- **GraphQL (`https://api.buffer.com`):** `get_organizations()`, `get_channels(organization_id)`, `list_all_channels()`, `create_post(...)`, `get_post(post_id)`, `delete_post(post_id)` e `get_channel_posts(...)` (paginação por cursor com corte em `since_dt` e fallback automático de `QUERY_POSTS_WITH_METRICS` para `QUERY_POSTS_BASIC` caso falte escopo `insightsRead`).
- **Upload resumível `tus` (`https://uploads.buffer.com/uploads`):** `upload_asset(...)` envia arquivos de até 100 MB em requisição única com `Authorization: Bearer` e `Upload-Metadata` (`filename`, `organizationId`, `filetype`), retornando o `AssetId` do corpo JSON ou do header `Location`.
- **Parsers e exceções:** `parse_buffer_datetime(...)`, `parse_post_metrics(...)` (mapeia `reactions`/`likes`, `comments`, `shares`/`reposts`, `clicks`, `impressions`/`views`/`reach`, `follows` e `engagement_rate`), `BufferNotFoundError` e `BufferUploadScopeError`. HTTP `401`/`403` na API GraphQL levanta `SocialCredentialsError`.

### Rotas públicas de mídia (`controllers/social_media_buffer.py`)

Usadas apenas como fallback quando `upload_asset` retorna `BufferUploadScopeError` (falta de escopo `assets:write`) e `web.base.url` não é local:

- `GET /social_buffer/get_image/<int:image_id>?token=...` (`auth="public"`)
- `GET /social_buffer/get_video/<int:video_id>?token=...` (`auth="public"`)

Ambas validam `is_media_attachment(attachment)` (o anexo precisa pertencer a `social.post` ou `social.post.account`) e `hmac.compare_digest` com a assinatura gerada por `social.account._buffer_media_token(attachment.id)` usando `database.uuid`.

## 4. Interface, assets e tradução (`views/`, `wizards/`, `static/`, `i18n/`)

- **`views/social_account_views.xml`:** na aba *Configuração > Buffer* exibe `buffer_service`, `buffer_scheduling_type`, `follower_count` (editável), `buffer_new_follows_30d` (somente leitura), `buffer_organization_id` (somente `base.group_system`) e `remote_ref` (*ID do canal no Buffer*). No cabeçalho adiciona os botões **Sincronizar Posts (30 dias)** (`action_sync_buffer_posts`) e **Testar chave do Buffer** (`action_validate_access_token`).
- **`views/social_post_views.xml`:** adiciona na seção *Publicação* (`.o_social_form_grid`) os campos `buffer_instagram_post_type` e `buffer_instagram_share_to_feed`, visíveis apenas quando `has_buffer_instagram` é verdadeiro.
- **`wizards/wizard_social_account.xml`:** estende o wizard de associação com campo de API Key (com máscara de senha), tipo de agendamento, opção de salvar como chave padrão (`base.group_system`), botão **Buscar canais do Buffer** e tabela editável de seleção (`buffer_channel_ids`).
- **`static/src/xml/statistics_dashboard_pt_br.xml` (bundle `web.assets_backend`):** extensão QWeb de `social_media_base.StatisticsDashboard` que renderiza 100% do painel de **Estatísticas** em português (corrigindo inclusive o cabeçalho `Post`, que o Odoo core traduzia como `Publicar`) sem depender de arquivos `.po` dentro de `vendor/`.
- **`i18n/social_media_buffer.pot` e `i18n/pt_BR.po`:** seguindo a convenção AGPL-3/OCA, as strings-fonte do código ficam em inglês e a tradução completa é mantida em `i18n/pt_BR.po`. Os arquivos complementares `vendor/oca_social/social_media_base/i18n/pt_BR.po` e `vendor/oca_social/social_media_calendar/i18n/pt_BR.po` ficam fora do Git principal e precisam ser preservados ao substituir `vendor/oca_social/`.

## 5. Segurança e permissões (`security/`)

O arquivo `security/ir.access.csv` (formato unificado do Odoo 20) define 1 regra para o único modelo próprio do módulo:

| ID | Modelo | Grupo | Operação | Domínio |
| --- | --- | --- | --- | --- |
| `access_wizard_buffer_channel_user` | `wizard.social.account.buffer.channel` | `social_media_base.group_social_media_user` | `crud` | `[('create_uid', '=', user.id)]` |

Proteções adicionais em Python/ORM:

- `access_token` (herdado de `social_media_base`) e `buffer_organization_id` são restritos a `base.group_system`.
- O parâmetro global `social_media_buffer.default_api_key` em `ir.config_parameter` só é lido como valor padrão e gravado quando o usuário pertence a `base.group_system`, usando `get_str()`/`set_str()`.
- As rotas públicas `/social_buffer/get_image` e `/social_buffer/get_video` recusam qualquer ID sem token HMAC válido ou não ancorado a `social.post`/`social.post.account` (`404`).

## 6. Manutenção, contornos de compatibilidade e armadilhas conhecidas

Sem alterar nenhum arquivo em `vendor/`, o módulo isola seis contornos de compatibilidade do ambiente Odoo 20.0 + `oca_social`:

| Problema encontrado | Origem | Solução em `social_media_buffer` |
| --- | --- | --- |
| `TypeError: use BinaryValue instead of bytes` | `social_media_base/models/social_account.py` (`_default_image`) | Sobrescreve `_default_image()` retornando `BinaryBytes(...)` e lê `.content` de `attachment.sudo().raw`. |
| `get_param()` / `set_param()` removidos | Odoo 20 + `social_media_base/tools.py` | Usa `get_str()` / `set_str()` em todo o módulo e implementa `_buffer_media_token()` com o mesmo HMAC-SHA256. |
| `TypeError: unsupported operand type(s) for +: 'dict' and 'list'` | `social_media_linkedin` e `social_media_x` em `_fields_account_url()` | Sobrescreve `_get_web_url()` diretamente para contas `buffer`. |
| `engagement` sempre `0.0000` em contas não-X | `social_media_x` sobrescreve `_compute_engagement()` sem `super()` e carrega depois em ordem alfabética | Recalcula e grava `interactions_count` e `engagement` explicitamente em `_refresh_account_statistics()`. |
| Gráficos de Estatísticas zerados e KPI `Posts` sem importados | `formatted_read_group("date:day")` retorna tupla `('2026-12-04', '04 dez. 2026')` no Odoo 20; `get_dashboard_data()` conta apenas `social.post` | `models/social_account_statistics.py` desempacota `raw_day[0]` para reconstruir `data["series"]` e soma `social.post.account` importados (`post_id = False`). |
| Painel de Estatísticas em inglês / `Post` traduzido como `Publicar` | Traduções JS/QWeb do `vendor/oca_social/social_media_base` | Extensão QWeb `static/src/xml/statistics_dashboard_pt_br.xml` carregada em `web.assets_backend`. |

Outros cuidados operacionais:

- **`noupdate="1"` em `data/social_media_data.xml`:** alterações no registro `social.media` (**Buffer**) não são aplicadas em bancos já instalados com um simples `-u`; faça bump de `version` no `__manifest__.py` e adicione migração idempotente em `migrations/<nova_versao>/`.
- **Atualização separada do core:** `scripts/install_nuvemjr.ps1 -UpdateOnly` e `scripts/install_nuvemjr.sh -u` (sem `-m`) atualizam apenas `nuvemjr_marketing_agency` e `nuvemjr_horizonte`. Para atualizar o conector Buffer, passe `-u social_media_buffer` no `odoo-bin` local ou `-m social_media_buffer` no script da VPS (`sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d <NOME_BANCO> -u -m social_media_buffer`).
- **Reinício obrigatório do serviço:** após mudanças em Python, XML de assets OWL ou `i18n/pt_BR.po`, reinicie o serviço (`Restart-Service -Name "odoo-server-20.0" -Force` no Windows Admin ou `sudo systemctl restart odoo` na VPS) e recarregue o navegador com `Ctrl+F5`.
- **Limitações da API do Buffer:** o tipo GraphQL `Channel` não expõe `follower_count` (atualizado manualmente na conta); posts antigos do backfill podem trazer `assets[].id = null` (deduplicados pela URL em `media_refs`); ausência de `assets:write` aciona fallback para URL pública assinada e ausência de `insightsRead` aciona fallback para `QUERY_POSTS_BASIC`.
- **Testes automatizados:** a suíte fica em `tests/` (`test_buffer_client.py`, `test_wizard_buffer.py` e `test_social_post_buffer.py` — 15 testes) e roda com `--http-port=8099 --test-tags /social_media_buffer -d nuvemjr-test -u social_media_buffer --stop-after-init`.
