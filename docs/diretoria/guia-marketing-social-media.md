# Guia de Marketing — Social Media (Buffer)

Este guia explica como o time de Marketing da Nuvem Jr. usa o módulo **Social Media** do ERP para planejar, publicar, agendar e acompanhar os resultados do Instagram (e futuros canais conectados ao Buffer) diretamente pelo Odoo.

!!! tip "Primeiro acesso ao Odoo?"
    Se você ainda não está familiarizado(a) com menus, busca, filtros e Chatter, leia antes o guia [Primeiros Passos no Odoo](primeiros-passos.md).

---

## Onde encontrar cada tela

Abra o aplicativo **Social Media** no menu principal do Odoo. Você terá cinco áreas principais:

| Menu | Para que serve |
| :--- | :--- |
| **Dashboard** | Visão rápida de cada conta (seguidores, posts, engajamento) e feed das publicações recentes. |
| **Posts** | Criação, edição, agendamento, pré-visualização e **Calendário editorial** dos conteúdos. |
| **Estatísticas** | Painel visual com KPIs (7, 30 ou 90 dias), gráficos de impressões e engajamento por dia, **Top posts** e detalhamento por conta. |
| **Contas** | Gerenciamento das contas vinculadas (ex.: `nuvemjr` no Instagram via Buffer), atualização de seguidores e sincronização manual. |
| **Configuração → Social Media** | Onde administradores adicionam novas contas e conectam novos canais do Buffer. |

---

## Como criar e publicar (ou agendar) um Post

1. Vá em **Social Media → Posts → Novo** (ou clique em **Novo Post** pelo **Dashboard**).
2. Em **Contas**, selecione `[BUFFER - INSTAGRAM] nuvemjr` (você pode marcar mais de uma conta se houver outros canais conectados).
3. Em **Mensagem**, escreva a legenda da publicação.
4. Em **Mídia**, anexe as imagens ou o vídeo do post.
5. Em **Publicação**, escolha:
    - **Formato no Instagram:**
        - **Feed (Post / Carrossel)** — 1 imagem, até 10 imagens (carrossel) ou 1 vídeo.
        - **Reels** — exatamente 1 vídeo (marque ou desmarque **Compartilhar Reel no Feed**).
        - **Story** — 1 imagem ou 1 vídeo.
    - **Enviar Post:**
        - **Agora** — publica imediatamente ao clicar em **Postar**.
        - **Agendar** — escolha a data e hora em **Data de envio do Post**.
6. Confira a **Pré-visualização** à direita e a seção **Validação** (o Odoo avisa antes de enviar se houver algum problema de formato).
7. Clique em **Postar**.

!!! info "Agendamento direto no Buffer"
    Quando você escolhe **Agendar** e clica em **Postar**, o conteúdo é enviado **diretamente para a fila agendada do Buffer**. Ele será publicado automaticamente no horário escolhido mesmo se o servidor local do Odoo estiver desligado.

### Regras de validação do Instagram (via Buffer)

| Formato | Mídia obrigatória | Limites |
| :--- | :--- | :--- |
| **Feed (Post / Carrossel)** | Sim | Até **10 imagens** ou **1 vídeo** (não misturar imagem e vídeo no mesmo post). |
| **Reels** | Sim | Exatamente **1 vídeo**, sem imagens. |
| **Story** | Sim | Exatamente **1 arquivo** (1 imagem ou 1 vídeo). |
| **Legenda** | — | Máximo de **2.200 caracteres**. |

---

## Como usar o Calendário Editorial

1. Acesse **Social Media → Posts**.
2. Clique no ícone de **Calendário** no canto superior direito da visualização.
3. Os posts aparecem distribuídos pelas datas de agendamento/publicação e coloridos conforme o status (**Rascunho**, **Planejado**, **Publicando**, **Publicado**, **Cancelado**).
4. Clique em qualquer card do calendário para abrir o post completo e conferir mídia, legenda ou status.

---

## Como excluir ou cancelar um post agendado

- **Se o post ainda estiver em Rascunho / Planejado (antes de clicar em Postar):** use o botão **Cancelar** dentro do próprio formulário do post.
- **Se o post já foi enviado para a fila do Buffer:** abra o **Dashboard** (ou a publicação em **Posts**) e clique em **Excluir post**. O Odoo envia o comando de exclusão para o Buffer e remove o agendamento por lá também.

!!! warning "Posts já publicados"
    Depois que um post já foi publicado na rede social, o Odoo trava a edição do texto e das mídias para manter o histórico fiel ao que está no ar. Para corrigir um erro em conteúdo já publicado, crie um novo post.

---

## Como acompanhar Estatísticas e Posts dos últimos 30 dias

### Sincronizar dados do Buffer

1. Acesse **Social Media → Contas** e abra a conta **`nuvemjr`**.
2. Clique em **Sincronizar Posts (30 dias)** no cabeçalho (ou **Atualizar estatísticas**).
3. O Odoo busca na API do Buffer:
    - Os posts publicados e agendados dos últimos **30 dias** (legenda, data, link do Instagram e imagens/vídeos).
    - As métricas normalizadas de cada post (**likes/reações**, **comentários**, **compartilhamentos**, **cliques**, **impressões/views**, **engajamento** e **novos seguidores ganhos pelo post**).
    - A série diária que alimenta os gráficos do painel **Estatísticas**.

!!! tip "Evite clicar várias vezes seguidas"
    Se um post tiver carrossel grande (6 a 8 imagens), a primeira sincronização pode levar alguns segundos enquanto baixa as imagens. Nas próximas execuções, imagens já salvas **não são baixadas novamente**.

### Onde consultar os resultados

- **Dashboard:** mostra os cards de cada conta (**Seguidores**, **Posts**, **Engajamento**) e o feed visual das publicações recentes.
- **Estatísticas:** use os botões **7 dias**, **30 dias** ou **90 dias** no topo, filtre por conta se desejar e clique em **Visão detalhada** para abrir os gráficos/pivôs nativos do Odoo e exportar para Excel/CSV.

---

## Como atualizar o número de Seguidores

A API do Buffer ainda **não fornece automaticamente** o total de seguidores do perfil do Instagram. Por isso, esse número é atualizado manualmente no Odoo:

1. Vá em **Social Media → Contas** e abra **`nuvemjr`**.
2. Na aba **Configuração → Buffer**, edite o campo **Seguidores** (ex.: `1680`).
3. Salve o registro.

Logo abaixo de **Seguidores**, o campo **Novos seguidores (30 dias)** mostra automaticamente a soma de novos seguidores atribuídos aos posts sincronizados dos últimos 30 dias (métrica `follows` do Instagram via Buffer).

---

## Como adicionar novos canais do Buffer (para Administradores)

Se a Nuvem Jr. conectar outro canal no Buffer (como LinkedIn, Facebook, TikTok ou X):

1. Acesse **Social Media → Configuração → Social Media**.
2. No card **Buffer**, clique em **Associar conta**.
3. A **Chave da API do Buffer** já virá preenchida (se tiver sido salva como padrão). Caso contrário, cole a chave pessoal gerada no Buffer.
4. Escolha o **Tipo de agendamento**:
    - **Automático** — para contas Business/Creator com publicação automática.
    - **Notificação (lembrete no celular)** — para perfis pessoais que exigem confirmação no app do celular.
5. Clique em **Buscar canais do Buffer**.
6. Na tabela **Canais disponíveis no Buffer**, marque a caixinha **Vincular** nos canais desejados.
    - A coluna **Já vinculado** é apenas informativa (indica se aquele canal já existe no Odoo).
7. Clique em **Associar**.

Para trocar a chave ou atualizar nome/foto de perfil de uma conta já existente, abra a conta em **Social Media → Contas** e clique em **Atualizar conta** (ou **Testar chave do Buffer** para apenas validar se a chave está funcionando).

---

## Perguntas frequentes (FAQ)

**Por que o botão mostra "Postar" mesmo quando eu escolho "Agendar"?**  
No fluxo com Buffer, clicar em **Postar** envia o conteúdo imediatamente para o Buffer — se você escolheu **Agendar**, o Buffer guarda na fila e só publica na rede social na data/hora definida.

**Por que a primeira sincronização trouxe os posts antigos sem eu ter criado no Odoo?**  
A sincronização dos últimos 30 dias importa também os posts que já estavam publicados no Instagram/Buffer dentro desse período, para que o **Dashboard** e o painel de **Estatísticas** já comecem preenchidos.

**Preciso manter o Odoo local ligado para um post agendado sair no Instagram?**  
Não. Uma vez enviado para o Buffer, a publicação no horário agendado é responsabilidade do próprio Buffer.

**E se o Odoo exibir aviso de URL local ao anexar imagens?**  
O envio direto de imagens/vídeos funciona normalmente mesmo em ambiente local se a chave do Buffer tiver o escopo `assets:write`. Caso contrário, o Odoo precisará estar acessível por HTTPS (ex.: Cloudflare Tunnel) no momento de enviar o post.
