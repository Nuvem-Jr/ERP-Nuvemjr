<!-- Gerado automaticamente por scripts/generate_ontology_docs.py. Não edite este arquivo manualmente; atualize ontology/*.yaml e regenere. -->

# Modelo de Dados (Ontologia do ERP)

Referência oficial da camada semântica **Ontologia do ERP Nuvem Jr.** (versão `1.0.0`, alvo **Odoo 20.0**). Este portal é gerado automaticamente a partir dos arquivos YAML em `ontology/` e validado em CI contra o snapshot `ontology/snapshots/odoo_schema.json`.

## Resumo

- **Domínios:** 6
- **Entidades mapeadas:** 26
- **Campos catalogados:** 189
- **Modelos explicitamente fora da v1:** `hr.employee` (dados sensíveis de RH — usa-se `hr.employee.public`) e `hr.appraisal` (isolamento por avaliador/avaliado).

## Subsets de Visibilidade

| Subset | Entidades | Público-alvo | Política |
| --- | :---: | --- | --- |
| `member_public` | 19 | Todos os membros internos (incluindo Trainees) | Dados institucionais e operacionais amplamente acessíveis na EJ, sem informações financeiras restritas, dados pessoais sensíveis de RH ou avaliações individuais. |
| `effective_member` | 4 | Membros efetivos (Assessores, Gerentes e Diretoria; exceto Trainees) | Dados comerciais e de pesquisa restritos aos papéis operacionais efetivos, alinhados às regras de acesso do Odoo (res.users.role). |
| `restricted_finance` | 3 | Administrativo-Financeiro, Diretoria Executiva, Contador e Conselheiro | Contratos recorrentes, assinaturas/retainers e lançamentos financeiros. Documentados na ontologia para integridade do ER e validação de drift, mas nunca expostos no subset member_public. |

## Diagrama Entidade-Relacionamento (ER)

O diagrama abaixo exibe as entidades catalogadas e os relacionamentos declarados na ontologia:

```mermaid
erDiagram
    Cargo {
        string nome "name"
        ref diretoria FK "department_id"
        int qtd_membros "no_of_employee"
        bool ativo "active"
    }
    Diretoria {
        string nome "name"
        string nome_completo "complete_name"
        ref diretoria_pai FK "parent_id"
        string slug_horizonte "horizonte_external_slug"
        bool ativo "active"
    }
    Membro {
        string nome "name"
        string cargo_titulo "job_title"
        ref cargo FK "job_id"
        ref diretoria FK "department_id"
        ref gestor FK "parent_id"
        string email_trabalho "work_email"
        bool ativo "active"
    }
    MembroProjeto {
        ref projeto FK "project_id"
        ref diretoria FK "department_id"
        ref cargo FK "job_id"
        enum papel "role"
        date data_inicio "date_start"
        date data_fim "date_end"
        bool ativo "active"
    }
    CheckinKPI {
        ref kpi FK "node_id"
        float valor "value"
        text nota "note"
        datetime data_registro "recorded_at"
        enum origem "source"
    }
    CicloEstrategico {
        string codigo "code"
        int ano "year"
        enum trimestre "quarter"
        date data_inicio "start_date"
        date data_fim "end_date"
        bool atual "is_current"
        float tempo_decorrido_pct "elapsed_ratio"
    }
    EraEstrategica {
        string nome "name"
        int ano_inicio "start_year"
        int ano_fim "end_year"
        bool atual "is_current"
        text missao_titulo "mission_title"
        text missao_contexto "mission_description"
        rel valores "value_ids"
    }
    ItemEstrategico {
        string titulo "name"
        enum tipo "node_type"
        ref item_pai FK "parent_id"
        enum status "status"
        int ano_efetivo "effective_year"
        ref ciclo_efetivo FK "effective_cycle_id"
        rel diretorias "department_ids"
        bool transversal "is_transversal"
        rel valores_alinhados "aligned_value_ids"
        string unidade "unit"
        float linha_base "baseline"
        float valor_meta "target_value"
        float valor_atual "current_value"
        float progresso_pct "progress"
        float ritmo_esperado_pct "expected_pace"
        bool em_risco "is_at_risk"
        datetime ultimo_checkin "last_checkin_date"
        int qtd_checkins "checkin_count"
        enum fonte_indicador "auto_metric"
    }
    ValorFundamental {
        string nome "name"
        text descricao "description"
        ref era FK "era_id"
        int qtd_alinhados "aligned_count"
    }
    EtapaProjeto {
        string nome "name"
        int sequencia "sequence"
        bool recolhida "fold"
        bool ativo "active"
    }
    EtapaTarefa {
        string nome "name"
        int sequencia "sequence"
        bool recolhida "fold"
        rel projetos "project_ids"
    }
    MarcoProjeto {
        string nome "name"
        ref projeto FK "project_id"
        date prazo "deadline"
        bool atingido "is_reached"
        date data_conclusao "reached_date"
    }
    Projeto {
        string nome "name"
        ref etapa FK "stage_id"
        enum status_saude "last_update_status"
        ref cliente FK "partner_id"
        date data_inicio "date_start"
        date data_fim "date"
        int qtd_marcos "milestone_count"
        int qtd_marcos_concluidos "milestone_count_reached"
        rel equipe "nuvemjr_member_ids"
        bool ativo "active"
    }
    Tarefa {
        string titulo "name"
        ref projeto FK "project_id"
        ref etapa FK "stage_id"
        enum estado "state"
        enum prioridade "priority"
        datetime prazo "date_deadline"
        ref marco FK "milestone_id"
        bool fechada "is_closed"
        bool ativo "active"
    }
    ClienteContato {
        string nome "name"
        bool e_empresa "is_company"
        string cidade "city"
        string website "website"
        ref empresa_pai FK "parent_id"
        bool ativo "active"
    }
    EtapaCRM {
        string nome "name"
        int sequencia "sequence"
        bool ganho "is_won"
        bool recolhida "fold"
    }
    OportunidadeCRM {
        string nome "name"
        enum tipo "type"
        ref etapa FK "stage_id"
        ref cliente FK "partner_id"
        decimal receita_esperada "expected_revenue"
        float probabilidade "probability"
        date prazo_fechamento "date_deadline"
        enum status_ganho "won_status"
        datetime data_fechamento "date_closed"
        bool ativo "active"
    }
    PedidoVenda {
        string codigo "name"
        ref cliente FK "partner_id"
        enum status "state"
        datetime data_pedido "date_order"
        decimal valor_total "amount_total"
        date validade "validity_date"
        ref oportunidade FK "opportunity_id"
        enum status_faturamento "invoice_status"
    }
    ServicoCatalogo {
        string nome "name"
        string codigo "default_code"
        enum tipo "type"
        float preco_lista "list_price"
        bool ativo "active"
    }
    ContaSocial {
        string nome "name"
        string usuario "username"
        enum plataforma "media_type"
        enum servico_buffer "buffer_service"
        int seguidores "follower_count"
        float engajamento "engagement"
        int impressoes "impression_count"
        datetime ultima_atualizacao "last_update_account"
        int qtd_posts "post_count"
        bool ativo "active"
    }
    Evento {
        string nome "name"
        datetime data_inicio "date_begin"
        datetime data_fim "date_end"
        int inscritos "seats_used"
        int vagas_max "seats_max"
        ref organizador FK "organizer_id"
        bool ativo "active"
    }
    Pesquisa {
        string titulo "title"
        enum tipo "survey_type"
        enum modo_acesso "access_mode"
        int qtd_respostas "answer_count"
        bool ativo "active"
    }
    PostSocial {
        text mensagem "message"
        enum status "state"
        datetime data_agendamento "send_post_date"
        datetime data_publicacao "published_date"
        rel contas "account_ids"
        int curtidas "count_post_likes"
        int comentarios "count_post_comments"
        int cliques "count_post_clicks"
        bool ativo "active"
    }
    AssinaturaRetainer {
        string nome "name"
        string codigo "code"
        ref cliente FK "partner_id"
        date data_inicio "date_start"
        date data_fim "date"
        decimal valor_recorrente "recurring_total"
        bool em_andamento "in_progress"
        bool para_renovar "to_renew"
        bool ativo "active"
    }
    ContratoRecorrente {
        string nome "name"
        string codigo "code"
        ref cliente FK "partner_id"
        enum tipo "contract_type"
        date data_inicio "date_start"
        date data_fim "date_end"
        date proxima_fatura "recurring_next_date"
        enum periodicidade "recurring_rule_type"
        bool ativo "active"
    }
    FaturaLancamento {
        string numero "name"
        enum tipo "move_type"
        enum status "state"
        enum status_pagamento "payment_state"
        ref parceiro FK "partner_id"
        date data_emissao "invoice_date"
        date data_vencimento "invoice_date_due"
        date data_contabil "date"
        decimal valor_total "amount_total"
        decimal saldo_em_aberto "amount_residual"
    }

    AssinaturaRetainer }o--|| ClienteContato : "cliente"
    Cargo }o--|| Diretoria : "diretoria"
    CheckinKPI }o--|| ItemEstrategico : "kpi"
    ClienteContato }o--|| ClienteContato : "empresa_pai"
    ContratoRecorrente }o--|| ClienteContato : "cliente"
    Diretoria }o--|| Diretoria : "diretoria_pai"
    EraEstrategica ||--o{ ValorFundamental : "valores"
    EtapaTarefa }o--o{ Projeto : "projetos"
    Evento }o--|| ClienteContato : "organizador"
    FaturaLancamento }o--|| ClienteContato : "parceiro"
    ItemEstrategico }o--o{ Diretoria : "diretorias"
    ItemEstrategico }o--o{ ValorFundamental : "valores_alinhados"
    ItemEstrategico }o--|| CicloEstrategico : "ciclo_efetivo"
    ItemEstrategico }o--|| ItemEstrategico : "item_pai"
    MarcoProjeto }o--|| Projeto : "projeto"
    Membro }o--|| Cargo : "cargo"
    Membro }o--|| Diretoria : "diretoria"
    Membro }o--|| Membro : "gestor"
    MembroProjeto }o--|| Cargo : "cargo"
    MembroProjeto }o--|| Diretoria : "diretoria"
    MembroProjeto }o--|| Projeto : "projeto"
    OportunidadeCRM }o--|| ClienteContato : "cliente"
    OportunidadeCRM }o--|| EtapaCRM : "etapa"
    PedidoVenda }o--|| ClienteContato : "cliente"
    PedidoVenda }o--|| OportunidadeCRM : "oportunidade"
    PostSocial }o--o{ ContaSocial : "contas"
    Projeto ||--o{ MembroProjeto : "equipe"
    Projeto }o--|| ClienteContato : "cliente"
    Projeto }o--|| EtapaProjeto : "etapa"
    Tarefa }o--|| EtapaTarefa : "etapa"
    Tarefa }o--|| MarcoProjeto : "marco"
    Tarefa }o--|| Projeto : "projeto"
    ValorFundamental }o--|| EraEstrategica : "era"
```

---

## Organização & Pessoas

Estrutura organizacional da Nuvem Jr. (diretorias, cargos, diretório público de membros e alocação em equipes de projeto). Utiliza exclusivamente `hr.employee.public` para evitar exposição de dados sensíveis de RH.

### Cargo (`hr.job`)

Cargos e funções da estrutura da Empresa Júnior (Assessor, Gerente, Diretor, Trainee, etc.).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `cargo`, `cargos`, `funcao`, `funcoes`, `vaga`, `vagas`
- **Limite padrão / Ordenação:** até `50` registros | `name asc`
- **Documentação relacionada:** [guia gestao de pessoas](../diretoria/guia-gestao-de-pessoas.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Título do cargo. |
| `diretoria` | `department_id` | `many2one` | ✓ | ✓ | ✓ | Diretoria à qual o cargo pertence. — Rel.: `Diretoria` |
| `qtd_membros` | `no_of_employee` | `integer` | ✓ | — | — | Quantidade atual de membros ocupando o cargo. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o cargo está ativo. |

### Diretoria (`hr.department`)

Diretorias e áreas organizacionais da Nuvem Jr.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `diretoria`, `diretorias`, `departamento`, `departamentos`, `area`, `areas`, `setor`
- **Limite padrão / Ordenação:** até `50` registros | `name asc`
- **Documentação relacionada:** [guia gestao de pessoas](../diretoria/guia-gestao-de-pessoas.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome da diretoria. |
| `nome_completo` | `complete_name` | `char` | — | — | — | Caminho hierárquico completo da diretoria. |
| `diretoria_pai` | `parent_id` | `many2one` | — | ✓ | ✓ | Diretoria superior na hierarquia organizacional. — Rel.: `Diretoria` |
| `slug_horizonte` | `horizonte_external_slug` | `char` | — | ✓ | ✓ | Identificador estável usado para sincronização com snapshots do Horizonte. |
| `ativo` | `active` | `boolean` | ✓ | ✓ | ✓ | Indica se a diretoria está ativa. |

### Membro (`hr.employee.public`)

Diretório público de membros da Nuvem Jr. (sem dados pessoais privados de RH).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `membro`, `membros`, `pessoa`, `pessoas`, `colaborador`, `colaboradores`, `equipe`, `time`
- **Limite padrão / Ordenação:** até `100` registros | `name asc`
- **Documentação relacionada:** [guia gestao de pessoas](../diretoria/guia-gestao-de-pessoas.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome completo do membro. |
| `cargo_titulo` | `job_title` | `char` | ✓ | ✓ | ✓ | Título exibido do cargo. |
| `cargo` | `job_id` | `many2one` | — | ✓ | ✓ | Cargo estrutural do membro na EJ. — Rel.: `Cargo` |
| `diretoria` | `department_id` | `many2one` | ✓ | ✓ | ✓ | Diretoria atual do membro. — Rel.: `Diretoria` |
| `gestor` | `parent_id` | `many2one` | — | ✓ | ✓ | Gestor direto do membro. — Rel.: `Membro` |
| `email_trabalho` | `work_email` | `char` | ✓ | ✓ | — | E-mail institucional do membro. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o membro está ativo. |

### MembroProjeto (`nuvemjr.project.member`)

Alocação de membros em projetos de consultoria, distinguindo Coordenadores e Projetistas.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `membro projeto`, `alocacao`, `alocacoes`, `equipe projeto`, `projetista`, `projetistas`, `coordenador projeto`
- **Limite padrão / Ordenação:** até `100` registros | `role asc, id desc`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md), [nuvemjr marketing agency](../modulos/nuvemjr_marketing_agency.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `projeto` | `project_id` | `many2one` | ✓ | ✓ | ✓ | Projeto no qual o membro está alocado. — Rel.: `Projeto` |
| `diretoria` | `department_id` | `many2one` | ✓ | — | — | Diretoria de origem do membro. — Rel.: `Diretoria` |
| `cargo` | `job_id` | `many2one` | — | — | — | Cargo do membro na EJ. — Rel.: `Cargo` |
| `papel` | `role` | `selection` | ✓ | ✓ | ✓ | Papel desempenhado pelo membro no projeto. — Opções: `coordenador` (Coordenador do Projeto), `projetista` (Projetista) |
| `data_inicio` | `date_start` | `date` | — | ✓ | ✓ | Data de entrada na equipe do projeto. |
| `data_fim` | `date_end` | `date` | — | ✓ | ✓ | Data de encerramento da participação no projeto. |
| `ativo` | `active` | `boolean` | ✓ | ✓ | ✓ | Indica se a alocação está ativa. |

---

## Estratégia & OKRs (Horizonte)

Identidade organizacional (Eras, Missão e Valores), ciclos trimestrais, árvore em cascata de Objetivos/KRs/KPIs e histórico de check-ins do módulo `nuvemjr_horizonte`.

### CheckinKPI (`horizonte.metric.update`)

Registro histórico de aferição (check-in) de um KPI.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `checkin`, `checkins`, `afericao`, `afericoes`, `medicao`, `historico kpi`
- **Limite padrão / Ordenação:** até `100` registros | `recorded_at desc, id desc`
- **Documentação relacionada:** [nuvemjr horizonte](../modulos/nuvemjr_horizonte.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `kpi` | `node_id` | `many2one` | ✓ | ✓ | ✓ | KPI ao qual o check-in pertence. — Rel.: `ItemEstrategico` |
| `valor` | `value` | `float` | ✓ | ✓ | — | Valor aferido no check-in. |
| `nota` | `note` | `text` | ✓ | — | — | Contexto ou justificativa do valor registrado. |
| `data_registro` | `recorded_at` | `datetime` | ✓ | ✓ | ✓ | Data e hora do check-in. |
| `origem` | `source` | `selection` | ✓ | ✓ | ✓ | Origem do check-in. — Opções: `manual` (Manual), `odoo_query` (Automático (Odoo)), `import` (Importação JSON) |

### CicloEstrategico (`horizonte.cycle`)

Ciclo trimestral de acompanhamento estratégico (ex.: 2026-Q1).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `ciclo`, `ciclos`, `trimestre`, `trimestres`, `quarter`
- **Limite padrão / Ordenação:** até `40` registros | `year desc, quarter desc`
- **Documentação relacionada:** [nuvemjr horizonte](../modulos/nuvemjr_horizonte.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `codigo` | `code` | `char` | ✓ | ✓ | ✓ | Código do ciclo trimestral (ex.: 2026-Q1). |
| `ano` | `year` | `integer` | ✓ | ✓ | ✓ | Ano do ciclo. |
| `trimestre` | `quarter` | `selection` | ✓ | ✓ | ✓ | Número do trimestre no ano. — Opções: `1` (1º Trimestre (Q1)), `2` (2º Trimestre (Q2)), `3` (3º Trimestre (Q3)), `4` (4º Trimestre (Q4)) |
| `data_inicio` | `start_date` | `date` | ✓ | ✓ | ✓ | Data de início do trimestre. |
| `data_fim` | `end_date` | `date` | ✓ | ✓ | ✓ | Data de término do trimestre. |
| `atual` | `is_current` | `boolean` | — | — | — | Indica se a data atual está dentro deste trimestre. |
| `tempo_decorrido_pct` | `elapsed_ratio` | `float` | — | — | — | Percentual de tempo decorrido do ciclo. |

### EraEstrategica (`horizonte.era`)

Era estratégica e missão organizacional vigente em um intervalo de anos.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `era`, `eras`, `missao`, `identidade estrategica`
- **Limite padrão / Ordenação:** até `20` registros | `start_year desc`
- **Documentação relacionada:** [nuvemjr horizonte](../modulos/nuvemjr_horizonte.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome da Era estratégica. |
| `ano_inicio` | `start_year` | `integer` | ✓ | ✓ | ✓ | Ano inicial de vigência. |
| `ano_fim` | `end_year` | `integer` | ✓ | ✓ | ✓ | Ano final de vigência (vazio indica Era ativa). |
| `atual` | `is_current` | `boolean` | ✓ | ✓ | ✓ | Indica se esta é a Era estratégica atual. |
| `missao_titulo` | `mission_title` | `text` | ✓ | ✓ | — | Declaração principal da missão. |
| `missao_contexto` | `mission_description` | `text` | — | — | — | Contexto e detalhamento da missão. |
| `valores` | `value_ids` | `one2many` | — | — | — | Valores fundamentais vinculados à Era. — Rel.: `ValorFundamental` |

### ItemEstrategico (`horizonte.node`)

Nó estratégico da árvore de planejamento: Objetivo Anual, Resultado-Chave (KR) ou KPI.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `okr`, `okrs`, `meta`, `metas`, `objetivo`, `objetivos`, `kr`, `krs`, `kpi`, `kpis`, `indicador`, `indicadores`, `estrategia`
- **Limite padrão / Ordenação:** até `100` registros | `effective_year desc, sequence asc, id asc`
- **Documentação relacionada:** [nuvemjr horizonte](../modulos/nuvemjr_horizonte.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `titulo` | `name` | `char` | ✓ | ✓ | — | Título do Objetivo, KR ou KPI. |
| `tipo` | `node_type` | `selection` | ✓ | ✓ | ✓ | Tipo do nó na hierarquia estratégica. — Opções: `objective` (Objetivo Anual), `key_result` (Resultado-Chave (KR)), `kpi` (KPI / Indicador) |
| `item_pai` | `parent_id` | `many2one` | — | ✓ | ✓ | Objetivo ou KR pai na cascata estratégica. — Rel.: `ItemEstrategico` |
| `status` | `status` | `selection` | ✓ | ✓ | ✓ | Status atual de acompanhamento. — Opções: `not_started` (Não Iniciado), `on_track` (No Ritmo), `at_risk` (Em Risco), `off_track` (Fora do Ritmo), `done` (Concluído) |
| `ano_efetivo` | `effective_year` | `integer` | ✓ | ✓ | ✓ | Ano efetivo herdado da hierarquia. |
| `ciclo_efetivo` | `effective_cycle_id` | `many2one` | ✓ | ✓ | ✓ | Ciclo trimestral efetivo herdado da hierarquia. — Rel.: `CicloEstrategico` |
| `diretorias` | `department_ids` | `many2many` | — | ✓ | ✓ | Diretorias responsáveis pelo item. — Rel.: `Diretoria` |
| `transversal` | `is_transversal` | `boolean` | — | ✓ | ✓ | Indica se o item é transversal a todas as diretorias. |
| `valores_alinhados` | `aligned_value_ids` | `many2many` | — | ✓ | ✓ | Valores fundamentais alinhados ao item. — Rel.: `ValorFundamental` |
| `unidade` | `unit` | `char` | — | — | — | Unidade de medida do KPI (ex.: R$, %, projetos). |
| `linha_base` | `baseline` | `float` | — | ✓ | — | Valor inicial de referência do KPI. |
| `valor_meta` | `target_value` | `float` | ✓ | ✓ | — | Valor alvo do KPI. |
| `valor_atual` | `current_value` | `float` | ✓ | ✓ | — | Último valor aferido do KPI. |
| `progresso_pct` | `progress` | `float` | ✓ | ✓ | — | Progresso percentual calculado (0 a 100%). |
| `ritmo_esperado_pct` | `expected_pace` | `float` | — | ✓ | — | Ritmo esperado no período considerando o tempo decorrido. |
| `em_risco` | `is_at_risk` | `boolean` | ✓ | ✓ | ✓ | Flag automática indicando desvio de ritmo. |
| `ultimo_checkin` | `last_checkin_date` | `datetime` | — | ✓ | ✓ | Data/hora do último check-in registrado. |
| `qtd_checkins` | `checkin_count` | `integer` | — | ✓ | — | Total de check-ins registrados. |
| `fonte_indicador` | `auto_metric` | `selection` | — | ✓ | ✓ | Origem de atualização do KPI (manual ou consulta automática Odoo). — Opções: `manual` (Manual (Check-ins)), `sale_revenue` (Vendas Confirmadas — R$), `sale_count` (Pedidos Confirmados — Qtd), `invoiced_revenue` (Receita Faturada — R$), `crm_won_revenue` (Negócios Ganhos — R$), `crm_won_count` (Negócios Ganhos — Qtd), `crm_leads_count` (Novos Leads — Qtd), `projects_active` (Projetos Ativos — Qtd), `hr_active_members` (Membros Efetivos Ativos — Qtd) |

### ValorFundamental (`horizonte.value`)

Valor fundamental da cultura e identidade da Nuvem Jr.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `valor`, `valores`, `valor fundamental`, `cultura`
- **Limite padrão / Ordenação:** até `50` registros | `sequence asc, id asc`
- **Documentação relacionada:** [nuvemjr horizonte](../modulos/nuvemjr_horizonte.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome do valor fundamental. |
| `descricao` | `description` | `text` | ✓ | — | — | Explicação do valor. |
| `era` | `era_id` | `many2one` | ✓ | ✓ | ✓ | Era estratégica à qual o valor pertence. — Rel.: `EraEstrategica` |
| `qtd_alinhados` | `aligned_count` | `integer` | ✓ | — | — | Quantidade de objetivos, KRs ou KPIs alinhados ao valor. |

---

## Projetos & Entregas

Projetos de consultoria em marketing, etapas, tarefas operacionais e marcos (milestones). Filtra modelos/templates por padrão para retornar apenas projetos reais.

### EtapaProjeto (`project.project.stage`)

Etapas do fluxo de vida de um projeto.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `etapa projeto`, `etapas projeto`, `status projeto`
- **Limite padrão / Ordenação:** até `30` registros | `sequence asc, id asc`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome da etapa do projeto. |
| `sequencia` | `sequence` | `integer` | ✓ | ✓ | ✓ | Ordem da etapa no quadro. |
| `recolhida` | `fold` | `boolean` | — | ✓ | ✓ | Indica se a etapa aparece recolhida no Kanban. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se a etapa está ativa. |

### EtapaTarefa (`project.task.type`)

Colunas/etapas usadas nos quadros Kanban de tarefas.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `etapa tarefa`, `etapas tarefa`, `coluna tarefa`, `colunas tarefa`
- **Limite padrão / Ordenação:** até `50` registros | `sequence asc, id asc`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome da etapa da tarefa. |
| `sequencia` | `sequence` | `integer` | ✓ | ✓ | ✓ | Ordem da etapa no quadro. |
| `recolhida` | `fold` | `boolean` | — | ✓ | ✓ | Indica se a coluna aparece recolhida no Kanban. |
| `projetos` | `project_ids` | `many2many` | — | ✓ | ✓ | Projetos que utilizam esta etapa. — Rel.: `Projeto` |

### MarcoProjeto (`project.milestone`)

Marcos (milestones) e entregas-chave dentro de um projeto.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `marco`, `marcos`, `milestone`, `milestones`
- **Limite padrão / Ordenação:** até `100` registros | `deadline asc, id asc`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome do marco. |
| `projeto` | `project_id` | `many2one` | ✓ | ✓ | ✓ | Projeto ao qual o marco pertence. — Rel.: `Projeto` |
| `prazo` | `deadline` | `date` | ✓ | ✓ | ✓ | Data limite do marco. |
| `atingido` | `is_reached` | `boolean` | ✓ | ✓ | ✓ | Indica se o marco foi concluído. |
| `data_conclusao` | `reached_date` | `date` | — | ✓ | ✓ | Data efetiva de conclusão do marco. |

### Projeto (`project.project`)

Projetos ativos ou concluídos da Nuvem Jr. (exclui templates por padrão).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `projeto`, `projetos`, `entrega`, `entregas`, `consultoria`
- **Limite padrão / Ordenação:** até `50` registros | `id desc`
- **Filtro canônico (`default_domain`):** `[['is_template', '=', False]]`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md), [nuvemjr marketing agency](../modulos/nuvemjr_marketing_agency.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome do projeto. |
| `etapa` | `stage_id` | `many2one` | ✓ | ✓ | ✓ | Etapa atual do projeto. — Rel.: `EtapaProjeto` |
| `status_saude` | `last_update_status` | `selection` | ✓ | ✓ | ✓ | Status de saúde da última atualização do projeto. — Opções: `on_track` (No Ritmo), `at_risk` (Em Risco), `off_track` (Fora do Ritmo), `on_hold` (Em Espera), `to_define` (A Definir), `done` (Concluído) |
| `cliente` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente vinculado ao projeto. — Rel.: `ClienteContato` |
| `data_inicio` | `date_start` | `date` | ✓ | ✓ | ✓ | Data de início prevista. |
| `data_fim` | `date` | `date` | ✓ | ✓ | ✓ | Data prevista de conclusão. |
| `qtd_marcos` | `milestone_count` | `integer` | — | — | — | Quantidade total de marcos do projeto. |
| `qtd_marcos_concluidos` | `milestone_count_reached` | `integer` | — | — | — | Quantidade de marcos atingidos. |
| `equipe` | `nuvemjr_member_ids` | `one2many` | — | — | — | Membros alocados na equipe do projeto. — Rel.: `MembroProjeto` |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o projeto está ativo (não arquivado). |

### Tarefa (`project.task`)

Tarefas operacionais dentro dos projetos da Nuvem Jr.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `tarefa`, `tarefas`, `task`, `tasks`, `atividade`, `atividades`, `demanda`, `demandas`
- **Limite padrão / Ordenação:** até `100` registros | `date_deadline asc, priority desc, id desc`
- **Documentação relacionada:** [guia projetos](../diretoria/guia-projetos.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `titulo` | `name` | `char` | ✓ | ✓ | — | Título da tarefa. |
| `projeto` | `project_id` | `many2one` | ✓ | ✓ | ✓ | Projeto ao qual a tarefa pertence. — Rel.: `Projeto` |
| `etapa` | `stage_id` | `many2one` | ✓ | ✓ | ✓ | Etapa atual no quadro Kanban. — Rel.: `EtapaTarefa` |
| `estado` | `state` | `selection` | ✓ | ✓ | ✓ | Estado operacional da tarefa. — Opções: `01_in_progress` (Em Andamento), `02_changes_requested` (Alterações Solicitadas), `03_approved` (Aprovada), `1_done` (Concluída), `1_canceled` (Cancelada), `04_waiting_normal` (Aguardando) |
| `prioridade` | `priority` | `selection` | ✓ | ✓ | ✓ | Nível de prioridade da tarefa. — Opções: `0` (Baixa), `1` (Média), `2` (Alta), `3` (Urgente) |
| `prazo` | `date_deadline` | `datetime` | ✓ | ✓ | ✓ | Prazo de entrega da tarefa. |
| `marco` | `milestone_id` | `many2one` | — | ✓ | ✓ | Marco relacionado à tarefa. — Rel.: `MarcoProjeto` |
| `fechada` | `is_closed` | `boolean` | — | — | — | Indica se a tarefa está em estado finalizado. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se a tarefa está ativa. |

---

## Comercial & Clientes

Catálogo de serviços e contatos públicos (`member_public`), além do funil de oportunidades CRM e pedidos de venda (`effective_member`, não expostos para Trainees conforme os papéis do Odoo).

### ClienteContato (`res.partner`)

Cadastro básico público de empresas, clientes e parceiros (sem dados bancários ou fiscais restritos).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `cliente`, `clientes`, `contato`, `contatos`, `empresa`, `empresas`, `parceiro`, `parceiros`
- **Limite padrão / Ordenação:** até `50` registros | `name asc`
- **Documentação relacionada:** [guia comercial](../diretoria/guia-comercial.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome ou razão social do contato/empresa. |
| `e_empresa` | `is_company` | `boolean` | ✓ | ✓ | ✓ | Indica se o registro representa uma pessoa jurídica. |
| `cidade` | `city` | `char` | ✓ | ✓ | ✓ | Cidade do contato/cliente. |
| `website` | `website` | `char` | — | ✓ | — | Site institucional do cliente. |
| `empresa_pai` | `parent_id` | `many2one` | — | ✓ | ✓ | Empresa principal vinculada (para contatos de pessoas físicas). — Rel.: `ClienteContato` |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o contato está ativo. |

### EtapaCRM (`crm.stage`)

Etapas do funil comercial no CRM.

- **Visibilidade:** `effective_member`
- **Aliases (PT-BR):** `etapa crm`, `etapas crm`, `fase funil`, `funil`
- **Limite padrão / Ordenação:** até `30` registros | `sequence asc, id asc`
- **Documentação relacionada:** [guia comercial](../diretoria/guia-comercial.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | ✓ | Nome da etapa do funil. |
| `sequencia` | `sequence` | `integer` | ✓ | ✓ | ✓ | Ordem da etapa no pipeline. |
| `ganho` | `is_won` | `boolean` | ✓ | ✓ | ✓ | Indica se a etapa representa negócio ganho. |
| `recolhida` | `fold` | `boolean` | — | ✓ | ✓ | Indica se a etapa aparece recolhida no Kanban. |

### OportunidadeCRM (`crm.lead`)

Leads e oportunidades comerciais no pipeline do CRM.

- **Visibilidade:** `effective_member`
- **Aliases (PT-BR):** `oportunidade`, `oportunidades`, `lead`, `leads`, `negocio`, `negocios`, `prospeccao`, `crm`
- **Limite padrão / Ordenação:** até `50` registros | `id desc`
- **Documentação relacionada:** [guia comercial](../diretoria/guia-comercial.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Título da oportunidade ou lead. |
| `tipo` | `type` | `selection` | ✓ | ✓ | ✓ | Classificação entre lead e oportunidade. — Opções: `lead` (Lead), `opportunity` (Oportunidade) |
| `etapa` | `stage_id` | `many2one` | ✓ | ✓ | ✓ | Etapa atual no funil de vendas. — Rel.: `EtapaCRM` |
| `cliente` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente ou prospect associado. — Rel.: `ClienteContato` |
| `receita_esperada` | `expected_revenue` | `monetary` | ✓ | ✓ | — | Receita estimada da oportunidade. |
| `probabilidade` | `probability` | `float` | — | ✓ | — | Probabilidade estimada de fechamento (%). |
| `prazo_fechamento` | `date_deadline` | `date` | — | ✓ | ✓ | Previsão de fechamento. |
| `status_ganho` | `won_status` | `selection` | ✓ | ✓ | ✓ | Situação comercial (em aberto, ganho ou perdido). — Opções: `won` (Ganho), `lost` (Perdido), `pending` (Em Aberto) |
| `data_fechamento` | `date_closed` | `datetime` | — | ✓ | ✓ | Data/hora em que o negócio foi fechado. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se a oportunidade está ativa. |

### PedidoVenda (`sale.order`)

Propostas comerciais e pedidos de venda confirmados.

- **Visibilidade:** `effective_member`
- **Aliases (PT-BR):** `pedido`, `pedidos`, `venda`, `vendas`, `proposta`, `propostas`, `orcamento`, `orcamentos`
- **Limite padrão / Ordenação:** até `50` registros | `date_order desc, id desc`
- **Documentação relacionada:** [guia comercial](../diretoria/guia-comercial.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `codigo` | `name` | `char` | ✓ | ✓ | — | Número/referência da proposta ou pedido. |
| `cliente` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente da proposta/pedido. — Rel.: `ClienteContato` |
| `status` | `state` | `selection` | ✓ | ✓ | ✓ | Estado do orçamento ou pedido de venda. — Opções: `draft` (Orçamento), `sent` (Proposta Enviada), `sale` (Pedido Confirmado), `cancel` (Cancelado) |
| `data_pedido` | `date_order` | `datetime` | ✓ | ✓ | ✓ | Data da proposta ou confirmação. |
| `valor_total` | `amount_total` | `monetary` | ✓ | ✓ | — | Valor total do pedido. |
| `validade` | `validity_date` | `date` | — | ✓ | ✓ | Data de validade da proposta. |
| `oportunidade` | `opportunity_id` | `many2one` | — | ✓ | ✓ | Oportunidade de origem no CRM. — Rel.: `OportunidadeCRM` |
| `status_faturamento` | `invoice_status` | `selection` | — | ✓ | ✓ | Situação de faturamento do pedido. — Opções: `upselling` (Upselling), `invoiced` (Faturado), `to invoice` (A Faturar), `no` (Nada a Faturar) |

### ServicoCatalogo (`product.template`)

Serviços e produtos comercializados pela Nuvem Jr.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `servico`, `servicos`, `produto`, `produtos`, `catalogo`, `portfolio`
- **Limite padrão / Ordenação:** até `100` registros | `name asc`
- **Filtro canônico (`default_domain`):** `[['sale_ok', '=', True]]`
- **Documentação relacionada:** [guia comercial](../diretoria/guia-comercial.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome do serviço no catálogo. |
| `codigo` | `default_code` | `char` | ✓ | ✓ | ✓ | Código interno de referência. |
| `tipo` | `type` | `selection` | ✓ | ✓ | ✓ | Tipo do item (serviço, bem ou combo). — Opções: `consu` (Produto / Consumível), `service` (Serviço), `combo` (Combo) |
| `preco_lista` | `list_price` | `float` | ✓ | ✓ | — | Preço base de referência. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o serviço está ativo no catálogo. |

---

## Marketing, Social Media & Eventos

Contas sociais integradas via Buffer (excluindo tokens/segredos de API), publicações agendadas/publicadas, eventos e pesquisas.

### ContaSocial (`social.account`)

Contas de redes sociais gerenciadas pela Nuvem Jr. (apenas metadados e métricas públicas, sem tokens OAuth).

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `conta social`, `contas sociais`, `rede social`, `redes sociais`, `canal social`, `perfil social`
- **Limite padrão / Ordenação:** até `30` registros | `name asc`
- **Documentação relacionada:** [guia marketing social media](../diretoria/guia-marketing-social-media.md), [integracao social media buffer](../arquitetura/integracao-social-media-buffer.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome da conta social. |
| `usuario` | `username` | `char` | ✓ | ✓ | — | Handle/usuário na rede social. |
| `plataforma` | `media_type` | `selection` | ✓ | — | — | Tipo de plataforma conectada. — Opções: `buffer` (Buffer), `facebook` (Facebook), `instagram` (Instagram), `linkedin` (LinkedIn), `tiktok` (TikTok), `x` (X), `youtube` (YouTube) |
| `servico_buffer` | `buffer_service` | `selection` | ✓ | ✓ | ✓ | Rede de destino quando gerenciada pelo conector Buffer. — Opções: `instagram` (Instagram), `facebook` (Facebook), `linkedin` (LinkedIn), `twitter` (X / Twitter), `tiktok` (TikTok), `threads` (Threads), `youtube` (YouTube), `pinterest` (Pinterest), `bluesky` (Bluesky), `mastodon` (Mastodon), `googlebusiness` (Google Business), `other` (Outro) |
| `seguidores` | `follower_count` | `integer` | ✓ | ✓ | — | Número de seguidores sincronizado. |
| `engajamento` | `engagement` | `float` | — | ✓ | — | Taxa de engajamento registrada. |
| `impressoes` | `impression_count` | `integer` | — | ✓ | — | Total de impressões registradas. |
| `ultima_atualizacao` | `last_update_account` | `datetime` | — | ✓ | ✓ | Data/hora da última sincronização da conta. |
| `qtd_posts` | `post_count` | `integer` | — | — | — | Quantidade de publicações associadas à conta. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se a conta está ativa. |

### Evento (`event.event`)

Eventos institucionais, workshops e capacitações organizados pela Nuvem Jr.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `evento`, `eventos`, `workshop`, `workshops`, `capacitacao`, `capacitacoes`
- **Limite padrão / Ordenação:** até `50` registros | `date_begin desc`
- **Documentação relacionada:** [guia marketing social media](../diretoria/guia-marketing-social-media.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome do evento. |
| `data_inicio` | `date_begin` | `datetime` | ✓ | ✓ | ✓ | Data e hora de início. |
| `data_fim` | `date_end` | `datetime` | ✓ | ✓ | ✓ | Data e hora de término. |
| `inscritos` | `seats_used` | `integer` | ✓ | — | — | Quantidade de inscrições confirmadas. |
| `vagas_max` | `seats_max` | `integer` | — | ✓ | — | Capacidade máxima de inscritos. |
| `organizador` | `organizer_id` | `many2one` | — | ✓ | ✓ | Entidade organizadora do evento. — Rel.: `ClienteContato` |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o evento está ativo. |

### Pesquisa (`survey.survey`)

Pesquisas de satisfação, NPS, formulários e avaliações institucionais.

- **Visibilidade:** `effective_member`
- **Aliases (PT-BR):** `pesquisa`, `pesquisas`, `formulario`, `formularios`, `nps`, `questionario`, `questionarios`
- **Limite padrão / Ordenação:** até `50` registros | `id desc`
- **Documentação relacionada:** [guia marketing social media](../diretoria/guia-marketing-social-media.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `titulo` | `title` | `char` | ✓ | ✓ | — | Título da pesquisa. |
| `tipo` | `survey_type` | `selection` | ✓ | ✓ | ✓ | Tipo de pesquisa ou formulário. — Opções: `survey` (Pesquisa), `live_session` (Sessão ao Vivo), `assessment` (Avaliação / Quiz), `custom` (Personalizada), `recruitment` (Recrutamento) |
| `modo_acesso` | `access_mode` | `selection` | ✓ | ✓ | ✓ | Quem pode responder à pesquisa. — Opções: `public` (Público), `token` (Convidados (Token)) |
| `qtd_respostas` | `answer_count` | `integer` | ✓ | — | — | Total de respostas recebidas. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se a pesquisa está ativa. |

### PostSocial (`social.post`)

Publicações e rascunhos de conteúdo para redes sociais.

- **Visibilidade:** `member_public`
- **Aliases (PT-BR):** `post`, `posts`, `publicacao`, `publicacoes`, `conteudo social`, `postagem`, `postagens`
- **Limite padrão / Ordenação:** até `50` registros | `send_post_date desc, id desc`
- **Documentação relacionada:** [guia marketing social media](../diretoria/guia-marketing-social-media.md), [integracao social media buffer](../arquitetura/integracao-social-media-buffer.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `mensagem` | `message` | `text` | ✓ | ✓ | — | Legenda/texto da publicação. |
| `status` | `state` | `selection` | ✓ | ✓ | ✓ | Estado de publicação do post. — Opções: `draft` (Rascunho), `planned` (Agendado), `publishing` (Publicando), `partially_published` (Parcialmente Publicado), `published` (Publicado), `cancelled` (Cancelado) |
| `data_agendamento` | `send_post_date` | `datetime` | ✓ | ✓ | ✓ | Data e hora previstas para envio. |
| `data_publicacao` | `published_date` | `datetime` | ✓ | ✓ | ✓ | Data e hora efetivas de publicação. |
| `contas` | `account_ids` | `many2many` | — | ✓ | ✓ | Contas sociais de destino da publicação. — Rel.: `ContaSocial` |
| `curtidas` | `count_post_likes` | `integer` | — | — | — | Total de curtidas consolidadas. |
| `comentarios` | `count_post_comments` | `integer` | — | — | — | Total de comentários consolidados. |
| `cliques` | `count_post_clicks` | `integer` | — | — | — | Total de cliques consolidados. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o post está ativo. |

---

## Financeiro & Contratos (Restrito)

Contratos recorrentes, assinaturas/retainers e faturas/lançamentos contábeis. Pertencem ao subset `restricted_finance`: documentados para integridade do ER e detecção de drift em CI, mas nunca expostos em `member_public`.

### AssinaturaRetainer (`sale.subscription`)

Assinaturas e retainers recorrentes de clientes (OCA subscription_oca).

- **Visibilidade:** `restricted_finance`
- **Aliases (PT-BR):** `assinatura`, `assinaturas`, `retainer`, `retainers`, `recorrencia`
- **Limite padrão / Ordenação:** até `50` registros | `id desc`
- **Documentação relacionada:** [nuvemjr marketing agency](../modulos/nuvemjr_marketing_agency.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Nome da assinatura/retainer. |
| `codigo` | `code` | `char` | ✓ | ✓ | ✓ | Referência da assinatura. |
| `cliente` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente assinante. — Rel.: `ClienteContato` |
| `data_inicio` | `date_start` | `date` | ✓ | ✓ | ✓ | Data de início da assinatura. |
| `data_fim` | `date` | `date` | — | ✓ | ✓ | Data de encerramento prevista. |
| `valor_recorrente` | `recurring_total` | `monetary` | ✓ | ✓ | — | Valor recorrente periódico. |
| `em_andamento` | `in_progress` | `boolean` | ✓ | ✓ | ✓ | Indica se a assinatura está vigente. |
| `para_renovar` | `to_renew` | `boolean` | — | ✓ | ✓ | Indica se a assinatura está marcada para renovação. |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o registro está ativo. |

### ContratoRecorrente (`contract.contract`)

Contratos recorrentes geridos pelo módulo OCA Contract.

- **Visibilidade:** `restricted_finance`
- **Aliases (PT-BR):** `contrato`, `contratos`, `contrato recorrente`, `contratos recorrentes`
- **Limite padrão / Ordenação:** até `50` registros | `date_start desc, id desc`
- **Documentação relacionada:** [nuvemjr marketing agency](../modulos/nuvemjr_marketing_agency.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `nome` | `name` | `char` | ✓ | ✓ | — | Título/descrição do contrato. |
| `codigo` | `code` | `char` | ✓ | ✓ | ✓ | Código identificador do contrato. |
| `cliente` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente ou fornecedor do contrato. — Rel.: `ClienteContato` |
| `tipo` | `contract_type` | `selection` | ✓ | ✓ | ✓ | Direção do contrato (venda ou compra). — Opções: `sale` (Venda), `purchase` (Compra) |
| `data_inicio` | `date_start` | `date` | ✓ | ✓ | ✓ | Data de início da vigência. |
| `data_fim` | `date_end` | `date` | — | ✓ | ✓ | Data de término da vigência. |
| `proxima_fatura` | `recurring_next_date` | `date` | — | ✓ | ✓ | Data prevista da próxima recorrência. |
| `periodicidade` | `recurring_rule_type` | `selection` | — | ✓ | ✓ | Frequência de faturamento do contrato. — Opções: `daily` (Diária), `weekly` (Semanal), `monthly` (Mensal), `monthlylastday` (Mensal (último dia)), `quarterly` (Trimestral), `semesterly` (Semestral), `yearly` (Anual) |
| `ativo` | `active` | `boolean` | — | ✓ | ✓ | Indica se o contrato está ativo. |

### FaturaLancamento (`account.move`)

Faturas de clientes, contas a pagar e lançamentos contábeis.

- **Visibilidade:** `restricted_finance`
- **Aliases (PT-BR):** `fatura`, `faturas`, `nota fiscal`, `notas fiscais`, `lancamento`, `lancamentos`, `conta receber`, `conta pagar`, `financeiro`
- **Limite padrão / Ordenação:** até `50` registros | `date desc, id desc`
- **Documentação relacionada:** [nuvemjr marketing agency](../modulos/nuvemjr_marketing_agency.md)

| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |
| --- | --- | --- | :---: | :---: | :---: | --- |
| `numero` | `name` | `char` | ✓ | ✓ | — | Número da fatura ou lançamento. |
| `tipo` | `move_type` | `selection` | ✓ | ✓ | ✓ | Tipo de documento contábil/fiscal. — Opções: `entry` (Lançamento Contábil), `out_invoice` (Fatura de Cliente), `out_refund` (Nota de Crédito de Cliente), `in_invoice` (Conta de Fornecedor), `in_refund` (Nota de Crédito de Fornecedor), `out_receipt` (Recibo de Venda), `in_receipt` (Recibo de Compra) |
| `status` | `state` | `selection` | ✓ | ✓ | ✓ | Situação de validação do lançamento. — Opções: `draft` (Rascunho), `posted` (Lançado), `cancel` (Cancelado) |
| `status_pagamento` | `payment_state` | `selection` | ✓ | ✓ | ✓ | Estado de liquidação financeira. — Opções: `not_paid` (Não Pago), `in_payment` (Em Pagamento), `paid` (Pago), `partial` (Parcial), `reversed` (Estornado), `blocked` (Bloqueado), `invoicing_legacy` (Legado) |
| `parceiro` | `partner_id` | `many2one` | ✓ | ✓ | ✓ | Cliente ou fornecedor associado. — Rel.: `ClienteContato` |
| `data_emissao` | `invoice_date` | `date` | — | ✓ | ✓ | Data de emissão da fatura. |
| `data_vencimento` | `invoice_date_due` | `date` | ✓ | ✓ | ✓ | Data de vencimento. |
| `data_contabil` | `date` | `date` | — | ✓ | ✓ | Data contábil do lançamento. |
| `valor_total` | `amount_total` | `monetary` | ✓ | ✓ | — | Valor total do documento. |
| `saldo_em_aberto` | `amount_residual` | `monetary` | — | ✓ | — | Saldo ainda não pago. |
