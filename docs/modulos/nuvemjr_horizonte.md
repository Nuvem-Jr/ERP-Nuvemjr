# `nuvemjr_horizonte` (Estratégia e OKRs)

Documentação técnica do módulo de planejamento estratégico da Nuvem Jr. Ele aparece no Odoo com o nome **Plan. Estratégico**.

- Versão no `__manifest__.py`: `20.0.1.2.0`
- Categoria: `Productivity/Strategy`
- Licença: `LGPL-3`
- Aplicação principal: `application: True` (`auto_install: False`)

## 1. Propósito e escopo

Esse módulo traz o planejamento estratégico para dentro do Odoo 20.0, sem depender de planilhas soltas ou ferramentas externas. Ele junta duas camadas no mesmo lugar: a identidade organizacional de longo prazo (Eras, Missão e Valores Fundamentais) e a execução em cascata por ano e trimestre.

A hierarquia de metas funciona em três níveis:

- Objetivo Anual (`objective`), sempre na raiz da árvore.
- Resultado-Chave (`key_result`), ligado a um Objetivo Anual.
- KPI / Indicador (`kpi`), ligado a um KR ou diretamente a um Objetivo Anual.

Na rotina da EJ, os ciclos trimestrais (`Q1` a `Q4`) dão o ritmo temporal. Cada KPI recebe check-ins diretos ou pelo assistente (`horizonte.metric.update`), o cálculo de ritmo esperado (`expected_pace`) aponta atrasos comparando com o progresso real, e um cron diário sincroniza 8 indicadores direto do ERP (`auto_metric`). Quando é preciso migrar ou fazer backup da estratégia inteira, o assistente de Snapshot JSON importa e exporta os dados (incluindo o template inicial `data/seed_portal_horizonte.json`).

## 2. Dependências (`depends`)

O `__manifest__.py` declara 5 dependências, todas nativas do Odoo 20 Community. Este módulo não depende de nenhum pacote em `vendor/` nem do `nuvemjr_marketing_agency` (a relação é inversa: o core depende do Horizonte).

- `base`
- `mail`
- `hr`
- `web`
- `web_hierarchy` (fornece a visão em árvore usada na tela principal de OKRs)

## 3. Modelos e hierarquia de dados (`models/` e `wizard/`)

O diagrama abaixo mostra como os modelos se conectam na prática:

```mermaid
erDiagram
    HORIZONTE_ERA ||--o{ HORIZONTE_VALUE : "define"
    HORIZONTE_VALUE }o--o{ HORIZONTE_NODE : "alinha"
    HORIZONTE_CYCLE ||--o{ HORIZONTE_NODE : "enquadra"
    HORIZONTE_NODE ||--o{ HORIZONTE_NODE : "parent_id (Objetivo -> KR -> KPI)"
    HORIZONTE_NODE ||--o{ HORIZONTE_METRIC_UPDATE : "registra check-ins"
    HR_DEPARTMENT }o--o{ HORIZONTE_NODE : "responsabilidade"
    RES_USERS }o--o{ HORIZONTE_NODE : "responsaveis"
```

Quase tudo fica em modelos próprios (`_name`); a única herança de modelo nativo é `hr.department`.

| Modelo (`_name` / `_inherit`) | Tipo | Arquivo | Campos principais e computados | Regras de negócio |
| --- | --- | --- | --- | --- |
| `horizonte.era` | Criado (`_name`, `_inherit=["mail.thread"]`) | `models/horizonte_era.py` | `name`, `start_year`, `end_year`, `is_current`, `mission_title`, `mission_description`, `value_ids`, `value_count`, `external_uid` | `_check_era_years` impede sobreposição e intervalos inválidos de ano; `get_active_for_year` devolve a Era vigente; `action_open_strategy_board` abre o painel estratégico. |
| `horizonte.value` | Criado (`_name`, `_inherit=["mail.thread"]`) | `models/horizonte_value.py` | `era_id`, `name`, `description`, `sequence`, `start_year`, `end_year`, `aligned_node_ids`, `aligned_count`, `external_uid` | `action_open_strategy_lens` abre os nós estratégicos alinhados ao valor. |
| `horizonte.cycle` | Criado (`_name`) | `models/horizonte_cycle.py` | `code` (ex.: `2026-Q1`), `year`, `quarter` (`1` a `4`), `start_date`, `end_date`, `is_current`, `elapsed_ratio`, `node_ids`, `external_uid` | `get_elapsed_pct` e `_compute_time_metrics` calculam se o trimestre está vigente e quanto tempo já passou. |
| `horizonte.node` | Criado (`_name`, `_inherit=["mail.thread", "mail.activity.mixin"]`, `_parent_store=True`) | `models/horizonte_node.py` | `node_type`, `parent_id`, `parent_path`, `child_ids`, `status`, `weight`, `year`, `cycle_id`, `effective_cycle_id`, `effective_year`, `department_ids`, `is_transversal`, `assignee_ids`, `effective_department_ids`, `effective_assignee_ids`, `aligned_value_ids`, `unit`, `baseline`, `target_value`, `current_value`, `direction`, `manual_progress`, `progress`, `expected_pace`, `is_at_risk`, `checkin_count`, `last_checkin_date`, `days_since_checkin`, `auto_metric`, `last_sync_date` | `_check_hierarchy_invariants` barra ciclos circulares e exige Objetivo como raiz, KR filho de Objetivo e KPI filho de KR ou Objetivo. `_compute_progress` faz média ponderada dos filhos (ou usa `manual_progress` quando não há filhos). `_compute_pace_and_risk` marca `is_at_risk=True` em `at_risk`/`off_track` ou quando `(progress + 20.0) < expected_pace` dentro da janela ativa (exceto `done`). `write` cria um `horizonte.metric.update` ao alterar `current_value` de um KPI. `_cron_refresh_risk_and_sync_metrics` roda todo dia (`data/horizonte_cron_data.xml`). `get_dashboard_summary` alimenta o painel OWL. |
| `horizonte.metric.update` | Criado (`_name`) | `models/horizonte_metric_update.py` | `node_id`, `value`, `note`, `user_id`, `recorded_at`, `source`, `external_uid` | `_check_kpi_node` só aceita registros ligados a nós do tipo `kpi`. `_sync_latest_to_nodes` propaga o valor mais recente para `horizonte.node.current_value`. |
| `hr.department` | Herdado (`_inherit`) | `models/hr_department.py` | `horizonte_description`, `horizonte_external_slug` | O slug externo pareia as diretorias do Odoo com as equipes em snapshots JSON. |
| `horizonte.checkin.wizard` | Criado (`_name`, `TransientModel`) | `wizard/horizonte_checkin_wizard.py` | `node_id`, `new_value`, `note` (e campos `related` de leitura) | `action_confirm` grava um novo check-in de KPI pelo modal rápido. |
| `horizonte.snapshot.wizard` | Criado (`_name`, `TransientModel`) | `wizard/horizonte_snapshot_wizard.py` | `mode`, `import_strategy`, `confirm_replace`, `json_file`, `json_filename`, `export_file`, `export_filename`, `preview_report` | `action_export_snapshot` gera JSON; `action_load_template_seed` carrega `data/seed_portal_horizonte.json`; `action_preview_import` simula o resultado; `action_execute_import` aplica a importação (travado por `_ensure_admin`). |

O campo `auto_metric` em `horizonte.node` oferece `manual` e 8 presets automáticos ligados ao ERP: `sale_revenue`, `sale_count`, `invoiced_revenue`, `crm_won_revenue`, `crm_won_count`, `crm_leads_count`, `projects_active` e `hr_active_members`.

## 4. Interface e componentes frontend (`views/` e `static/`)

Os menus ficam em `views/horizonte_menus.xml`, sob o app raiz **Plan. Estratégico** (visível para `group_horizonte_viewer`):

- `OKRs` (`hierarchy,kanban,list,form`)
- `Check-ins (KPIs)` (`list,form`)
- `Identidade` (`Eras & Missão` e `Valores Fundamentais`)
- `Análise` (`graph,pivot,list,form`)
- `Configuração` (`Ciclos Trimestrais`, só para Admin, e `Snapshot JSON (Importar / Exportar)`, visível ao Viewer)

Nas views XML (`views/` e `wizard/`):

- `views/horizonte_node_views.xml` entrega formulário, árvore `hierarchy`, kanban, lista, busca (com o filtro `at_risk`), fila de check-ins (`horizonte.node.checkin_queue.list`), gráfico e pivô.
- `views/horizonte_identity_views.xml` traz kanban, lista e formulário para Eras e Valores.
- `views/horizonte_cycle_views.xml` traz lista e formulário para Ciclos Trimestrais.
- `wizard/horizonte_checkin_wizard_views.xml` e `wizard/horizonte_snapshot_wizard_views.xml` montam os modais de check-in rápido e importação/exportação JSON.

No frontend OWL (`static/src/`), o painel de resumo acompanha o filtro ativo:

- `HorizonteDashboard` (`static/src/components/horizonte_dashboard.{js,xml,scss}`, bundle `web.assets_backend`): escuta eventos `update` no `searchModel`, chama `horizonte.node.get_dashboard_summary`, abre Objetivos em um clique (`openObjective`) e alterna o filtro de risco (`toggleAtRiskFilter`).
- `horizonte_dashboard_kanban` e `horizonte_dashboard_list` (`static/src/views/horizonte_views.{js,xml}`, bundle `web.assets_backend`): estendem `KanbanRenderer` e `ListRenderer` para renderizar o `HorizonteDashboard` no topo.
- `horizonte_dashboard_hierarchy` (`static/src/views/horizonte_hierarchy_view.{js,xml,scss}`, bundles `web.assets_backend_lazy` e `web.assets_backend_lazy_dark`): estende o `web_hierarchy` com o `HorizonteDashboard` no topo e o `HorizonteHierarchyCard`. O método `_fitDepartmentTags()` mede a largura disponível do card e esconde tags excedentes atrás de uma pílula `...` com tooltip.

## 5. Segurança e permissões (`security/`)

O privilégio `privilege_horizonte` ("Horizonte — Planejamento Estratégico") em `security/horizonte_security.xml` cria três níveis cumulativos:

- `group_horizonte_viewer` (Visualizador, herda `base.group_user`): lê Eras, Valores, Ciclos, Nós e Check-ins. Pode abrir o wizard de Snapshot JSON para exportar.
- `group_horizonte_contributor` (Contribuidor / Diretoria, herda Viewer): cria e edita KRs e KPIs e registra check-ins ligados à própria diretoria ou atribuídos diretamente a si.
- `group_horizonte_admin` (Administrador, herda Contributor, inclui `base.user_root` e `base.user_admin`): CRUD completo em tudo, incluindo Eras, Missão, Valores, Ciclos, Objetivos Anuais, `auto_metric` e importação de Snapshots JSON.

Assim como no resto do repositório em Odoo 20, todas as permissões e *record rules* ficam em `security/ir.access.csv` (15 linhas):

| Modelo | Viewer | Contributor | Admin |
| --- | --- | --- | --- |
| `horizonte.cycle`, `horizonte.era`, `horizonte.value` | `r` | (herda `r`) | `crud` |
| `horizonte.node` | `r` | `cu` onde `node_type in ('key_result', 'kpi')` e usuário está em `effective_assignee_ids` ou sua diretoria está em `effective_department_ids` | `crud` |
| `horizonte.metric.update` | `r` | `cu` apenas para `node_id.node_type == 'kpi'` da própria diretoria ou atribuído a si | `crud` |
| `horizonte.checkin.wizard` | Sem acesso | `crud` | `crud` |
| `horizonte.snapshot.wizard` | `crud` (importação bloqueada em Python) | (herda) | `crud` |

As regras do CSV são reforçadas em Python dentro de `models/horizonte_node.py`. Para quem não é Admin, `create` e `write` bloqueiam os campos em `ADMIN_ONLY_FIELDS` (`auto_metric` e `last_sync_date`), a criação de Objetivos Anuais, a troca de `node_type` e a mudança de `parent_id`. Se um Contribuidor criar um KR sem informar `department_ids`, o código preenche automaticamente com as diretorias do usuário. Já em `wizard/horizonte_snapshot_wizard.py`, `_ensure_admin()` impede que um Viewer execute importações mesmo tendo acesso ao modal para exportar.

## 6. Manutenção na troca de gestão e armadilhas conhecidas

- Ciclos trimestrais prontos só até `2027-Q4`: `data/horizonte_cycle_data.xml` cadastra 16 trimestres (`2024-Q1` a `2027-Q4`). Na virada para 2028 e anos seguintes, um Admin precisa criar os novos ciclos em *Configuração > Ciclos Trimestrais* ou adicioná-los via migração.
- Virada de ano e nova Era: ao iniciar a gestão anual, cadastre os novos Objetivos Anuais com o `year` correspondente e vincule KRs aos `cycle_id` daquele ano. Se a EJ revisar Missão e Valores, feche o `end_year` da Era anterior antes de criar a nova para não esbarrar na validação `_check_era_years`.
- `noupdate="1"` em ciclos e cron: tanto `data/horizonte_cycle_data.xml` quanto `data/horizonte_cron_data.xml` têm `noupdate="1"`. Alterações em registros já existentes não sobem com `-u`; é preciso escrever um script em `migrations/<versao>/pre-migrate.py` ou `post-migrate.py` (como `migrations/20.0.1.2.0/pre-migrate.py`, que trocou os antigos ciclos semestrais `S1`/`S2` pelos trimestrais `Q1`-`Q4`).
- Pareamento de diretorias no Snapshot JSON: o wizard usa `hr.department.horizonte_external_slug` para casar equipes entre o arquivo e o banco. Se uma diretoria nova for criada sem slug (ou renomeada), o preview da importação acusa em `unmatched_teams`.
- Check-in implícito ao editar `current_value`: qualquer `write` alterando `current_value` de um KPI cria automaticamente um registro em `horizonte.metric.update` com `source="manual"`. Em scripts em lote ou migrações em que isso não deve duplicar histórico, passe `horizonte_skip_auto_checkin=True` no contexto.
- Testes automatizados: a suíte do módulo fica em `tests/test_horizonte.py` e roda com `odoo --test-tags /nuvemjr_horizonte -d <banco_de_teste> -u nuvemjr_horizonte --stop-after-init`.
