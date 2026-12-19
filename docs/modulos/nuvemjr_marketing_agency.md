# `nuvemjr_marketing_agency` (Core)

Documentação técnica do módulo principal do ERP da Nuvem Jr., voltada para desenvolvedores júnior da EJ parceira que precisam dar manutenção ou criar novas funcionalidades em cima dele.

- Versão no `__manifest__.py`: `20.0.1.13.0`
- Categoria: `Services/Marketing Agency`
- Licença: `LGPL-3`
- Aplicação principal: `application: True` (`auto_install: False`)
- Hook inicial: `post_init_hook`

## 1. Propósito e escopo

Esse módulo adapta o Odoo 20.0 Community para a rotina da Nuvem Jr. (Empresa Júnior de Comunicação Social da UFSM). Ele amarra configuração de negócio, interface e controle de acesso em um único ponto.

Na prática, o módulo cobre:

- Identidade visual e navegação: tokens de cor Light e Dark sobre o `muk_web_theme`, fontes, logo, favicon, barra lateral oculta por padrão, página de login e website público. Usuários internos que acessam `/` são redirecionados para `/odoo`.
- Estrutura organizacional e papéis: 8 departamentos, 7 cargos e 4 motivos de desligamento típicos de EJ, ligados a 10 papéis (`res.users.role`). Trocar o departamento ou cargo de um funcionário no RH atualiza as permissões dele automaticamente.
- Offboarding: fluxo de desligamento com transição para Alumni (portal puro), Conselheiro (leitura total + Chatter) ou arquivamento, transferindo tarefas, leads e atividades abertas para outra pessoa.
- Comercial e localização BR: etapas do funil CRM voltadas a consultoria, catálogo de 7 serviços e 7 modelos de proposta, e botão de busca de CNPJ (BrasilAPI com fallback para ReceitaWS).
- Projetos e entregas: 7 projetos-template com 32 tarefas padrão, estágios de projeto e tarefa, e vínculo explícito entre cliente, equipe do projeto e gerente.
- Recorrência e financeiro: contratos mensais (`contract`), assinaturas (`subscription_oca`), plano analítico por diretoria, DRE Gerencial no MIS Builder (`l10n_br`) e importação de extratos `.ofx`/`.qfx`.
- Avaliações por projeto: cadastro da equipe (`nuvemjr.project.member`) e wizard em lote para gerar avaliações separadas para Coordenador e Projetista.
- Acesso Google e base demonstrativa: hardening de OAuth restrito a `@nuvemjr.com.br` e um fluxo completo marcado com `[Exemplo]` (cliente `Café Serra Gaúcha Ltda.`) para homologação e treinamento.

## 2. Dependências (`depends`)

O `__manifest__.py` declara 58 dependências. Para facilitar na hora de debugar erros de instalação ou versão, vale separar o que é nosso, o que vem do Odoo e o que mora em `vendor/`.

### Módulo customizado (`custom_addons/`): 1

`nuvemjr_horizonte`

### Módulos nativos do Odoo 20 Community: 35

| Área | Quantidade | Módulos |
| --- | --- | --- |
| Autenticação, site e portal | 6 | `auth_oauth`, `portal`, `website`, `website_project`, `website_event`, `website_hr_recruitment` |
| Contatos, CRM e vendas | 8 | `contacts`, `crm`, `sale_management`, `sale_crm`, `sale_margin`, `sale_pdf_quote_builder`, `link_tracker`, `utm` |
| Projetos, horas e avaliações | 9 | `project`, `sale_project`, `sale_project_margin`, `hr_timesheet`, `sale_timesheet`, `sale_timesheet_margin`, `project_account`, `project_todo`, `rating` |
| Marketing, pesquisas e eventos | 6 | `mass_mailing`, `mass_mailing_crm`, `survey`, `survey_crm`, `event`, `event_crm` |
| RH | 3 | `hr`, `hr_recruitment`, `hr_skills` |
| Contabilidade e localização BR nativa | 3 | `account`, `l10n_br`, `spreadsheet_dashboard_account` |

### Módulos OCA e terceiros (`vendor/`): 22

| Área | Quantidade | Módulos |
| --- | --- | --- |
| Tema e papéis | 2 | `muk_web_theme`, `base_user_role` |
| Avaliações e redes sociais | 2 | `hr_appraisal_oca`, `social_media_base` |
| Localização Brasil OCA | 4 | `l10n_br_base`, `l10n_br_coa`, `l10n_br_crm`, `l10n_br_zip` |
| Contabilidade, DRE, datas e conciliação OCA | 11 | `account_usability`, `account_financial_report`, `account_tax_balance`, `mis_builder`, `mis_builder_budget`, `date_range`, `account_reconcile_oca`, `account_statement_import_file`, `account_statement_import_file_reconcile_oca`, `account_statement_import_sheet_file`, `account_statement_import_sheet_file_xlsx` |
| Contratos e assinaturas OCA | 3 | `contract`, `contract_sale`, `subscription_oca` |

## 3. Modelos e regras de negócio (`models/` e `wizard/`)

A maior parte da lógica estende modelos existentes via `_inherit`. Só três modelos são criados do zero com `_name`: o vínculo de equipe do projeto e as duas classes do wizard de avaliação em lote.

| Modelo (`_name` / `_inherit`) | Tipo | Arquivo | Campos principais | Métodos e automações |
| --- | --- | --- | --- | --- |
| `nuvemjr.project.member` | Criado (`_name`, `_inherit=["hr.mixin"]`) | `models/project_member.py` | `project_id`, `employee_id`, `user_id`, `department_id`, `job_id`, `role`, `active`, `date_start`, `date_end`, `company_id` | `_sync_coordinator_to_project_manager`, `create`, `write` mantêm o Coordenador alinhado com `project.user_id`. |
| `project.project` | Herdado (`_inherit`) | `models/project_project.py` | `nuvemjr_member_ids`, `nuvemjr_appraisal_count`, `can_generate_project_appraisals` | `_sync_user_id_to_project_member` espelha o gerente na equipe; `_is_user_project_coordinator` controla quem pode disparar avaliações; `action_open_project_appraisals` e `action_open_project_appraisal_wizard` abrem telas relacionadas; `_get_template_field_blacklist` ajusta criação por template. |
| `project.template.create.wizard` | Herdado (`_inherit`) | `models/project_project.py` | `partner_id` | `_compute_partner_id` e `_get_template_whitelist_fields` garantem o cliente visível e copiado ao instanciar um projeto de template. |
| `hr.appraisal` | Herdado (`_name` + `_inherit=["hr.appraisal", "hr.mixin"]`) | `models/hr_appraisal.py` | `project_id`, `project_role`, `appraisal_scope`, `manager_ids` | `_get_project_appraisal_template` e `_get_project_appraisal_managers` definem template e avaliadores conforme papel no projeto; `default_get` e `_onchange_project_appraisal_defaults` preenchem valores iniciais; `_check_nuvemjr_project_appraisal_rules` barra inconsistências. |
| `nuvemjr.project.appraisal.wizard` | Criado (`_name`, `TransientModel`) | `wizard/project_appraisal_wizard.py` | `project_id`, `date_close`, `confirm_immediately`, `line_ids` | `default_get` carrega a equipe ativa do projeto com sugestões de avaliadores; `action_generate` cria e, se marcado, confirma as avaliações em lote. |
| `nuvemjr.project.appraisal.wizard.line` | Criado (`_name`, `TransientModel`) | `wizard/project_appraisal_wizard.py` | `wizard_id`, `selected`, `employee_id`, `project_role`, `manager_ids`, `appraisal_template_id`, `warning_note` | Representa cada membro selecionado no wizard em lote, com aviso quando já existe avaliação ou falta dado. |
| `hr.employee` e `hr.employee.public` | Herdado (`_inherit`) | `models/hr_employee.py` | `nuvemjr_appraisal_count`, `nuvemjr_project_member_ids`, `nuvemjr_appraisal_ids` (no public) | Smart buttons e ações `action_open_nuvemjr_appraisals`, `action_create_nuvemjr_appraisal` e `action_new_departure`. |
| `hr.employee` (sync de roles) | Herdado (`_inherit`) | `models/hr_role_sync.py` | Nenhum campo novo | `_compute_nuvemjr_target_roles` calcula as roles alvo; `_check_nuvemjr_role_privilege_guard` bloqueia escalada indevida; `action_sync_nuvemjr_roles` e hooks em `create`/`write` atualizam linhas `is_hr_managed`. |
| `hr.department` e `hr.job` | Herdado (`_inherit`) | `models/hr_role_sync.py` | `nuvemjr_role_id`, `nuvemjr_role_exclusive` (em `hr.job`) | Associam cada diretoria ou cargo a uma `res.users.role`. Quando `nuvemjr_role_exclusive` está ativo, a role do cargo substitui a do departamento (caso de cargos como Diretor, Presidente, Trainee, Conselheiro e Alumni). |
| `hr.version` | Herdado (`_inherit`) | `models/hr_role_sync.py` | Nenhum campo novo | `create` e `write` disparam a sincronização de roles quando o contrato/cargo do funcionário muda no Odoo 20. |
| `res.users.role.line` | Herdado (`_inherit`) | `models/hr_role_sync.py` | `is_hr_managed` | `_check_direct_role_line_privilege` impede alteração manual direta sem privilégio suficiente em `create`, `write` e `unlink`. |
| `res.groups` (light groups e home action) | Herdado (`_inherit`) | `models/hr_role_sync.py` e `models/res_groups.py` | `home_action_id`, `home_action_priority` | `_get_light_group_xmlids` mantém `group_nuvemjr_alumni` fora de `base.group_user_regular` (portal puro). Os campos de home action definem a tela inicial por prioridade. |
| `hr.employee.departure` | Herdado (`_inherit`) | `models/hr_employee_departure.py` | `nuvemjr_outcome`, `handover_user_id`, `open_tasks_count`, `open_leads_count`, `open_activities_count` | `_check_departure_validity` valida o desligamento; `_transfer_pending_items` repassa tarefas, leads e atividades abertas; `action_register` aplica o destino (Alumni, Conselheiro ou arquivamento) e grava resumo no Chatter. |
| `res.partner` e `crm.lead` | Herdado (`_inherit`) | `models/l10n_br_cnpj_lookup.py` | Nenhum campo novo | `action_nuvemjr_cnpj_search` valida o CNPJ com `erpbrasil.base.fiscal.cnpj_cpf`, consulta BrasilAPI (timeout de 10s) com fallback para ReceitaWS, resolve município/UF/país, preenche os campos cadastrais e deixa nota no Chatter. |
| `res.users` | Herdado (`_inherit`) | `models/res_users.py` | `sidebar_type`, `chatter_position`, `dialog_size`, `is_nuvemjr_conselheiro` | Define padrões de interface (`sidebar_type="invisible"`), expõe `action_apply_nuvemjr_alumni_role` e `action_apply_nuvemjr_conselheiro_role`, e vincula usuários no login Google OAuth (`_auth_oauth_signin`, `_try_link_existing_nuvemjr_google_user`) apenas para o domínio `nuvemjr.com.br`. |
| `ir.http` | Herdado (`_inherit`, `AbstractModel`) | `models/ir_http.py` | Nenhum campo novo | `color_scheme` lê o cookie `color_scheme` (`dark`/`light`); `_get_nuvemjr_home_action_id` resolve a ação inicial por prioridade; `session_info` e `get_frontend_session_info` expõem os dados ao cliente web. |
| `base` | Herdado (`_inherit`, `AbstractModel`) | `models/mail_thread_conselheiro.py` | Nenhum campo novo | `_mail_get_operation_for_mail_message_operation` deixa Conselheiros comentarem no Chatter de qualquer registro em que tenham permissão de leitura. |
| `account.statement.import` | Herdado (`_inherit`, `TransientModel`) | `models/account_statement_import_ofx.py` | Nenhum campo novo | `_is_ofx_file` detecta arquivos `.ofx`/`.qfx` (extensão ou cabeçalho) e `_parse_file` processa o extrato usando `ofxparse`. |

Fora de `models/`, o controlador `NuvemJrWebsite` (`controllers/main.py`) intercepta a rota `/` e redireciona usuários internos logados para `/odoo` (ou `/odoo?open_apps=1` se não houver home action), exceto quando a URL traz `?site=1` ou `enable_editor`.

Já o arquivo `hooks.py` concentra 20 rotinas idempotentes chamadas pelo `post_init_hook`: branding e cores MuK, etapas de CRM, conta de receita de serviços (`3.01.01.01.01.06`), intervalos de data e instância da DRE, grupos de projeto, apontamento de horas de exemplo, dados mestres de offboarding, mapeamento de roles, metadados do Horizonte, setup de assinaturas e avaliações, deduplicação de cidades IBGE + ViaCEP, configuração do website, ordem dos menus, submenus de Conselheiro, regeneração de ícones, migração de membros para roles, 15 usuários de teste, sidebar oculta por padrão e hardening do Google OAuth. Como `post_init_hook` só roda na instalação inicial, qualquer ajuste em bancos já existentes vai em `migrations/<versao>/post-migrate.py` (o módulo já traz migrações de `20.0.1.1.0` até `20.0.1.13.0`).

## 4. Views, dados iniciais e relatórios (`views/` e `data/`)

Em vez de listar arquivo por arquivo fora de ordem, os XMLs e assets se agrupam por área funcional:

- Empresa, identidade visual e website: `data/res_company_data.xml` e `data/res_config_settings.xml` ajustam a empresa principal e configurações globais. `views/web_layout.xml`, `views/website_templates.xml`, `views/website_event_templates.xml` e `views/website_recruitment_templates.xml` customizam login, site, eventos e vagas. Os estilos Light/Dark e scripts de interface ficam em `static/src/` (`color_scheme_systray.js` e `apps_menu_auto_open.js`).
- RH, papéis, offboarding e avaliações: `data/hr_department_data.xml` cria 8 departamentos, 7 cargos e 4 motivos de desligamento; `data/user_role_data.xml` cria 10 roles; `data/appraisal_data.xml` registra 5 tags e 5 templates (incluindo Projetista e Coordenador). As telas ficam em `views/hr_role_sync_views.xml`, `views/hr_offboarding_views.xml`, `views/hr_appraisal_employee_views.xml`, `views/hr_appraisal_project_views.xml` e `wizard/project_appraisal_wizard_views.xml`.
- Navegação e menus: `data/security_menu_data.xml` define 2 grupos de visibilidade (`group_menu_sales` e `group_menu_subscriptions`) e ajusta 23 menus raiz. `data/home_action_data.xml` associa telas iniciais às roles via `<function>`, `data/action_path_data.xml` configura 21 paths amigáveis de URL para ações OCA, e `views/res_groups_views.xml` expõe `home_action_id` e prioridade no formulário de grupos/roles.
- CRM, CNPJ, catálogo e propostas: `data/crm_data.xml` traz 8 tags e 5 motivos de perda; `data/product_and_sale_data.xml` carrega categorias, 7 serviços e 7 modelos de proposta; `views/l10n_br_cnpj_lookup_views.xml` adiciona o botão de consulta de CNPJ nos formulários de contato e lead.
- Projetos: `data/project_data.xml` monta 6 estágios de projeto, 6 estágios de tarefa, 9 tags, 7 projetos-template e 32 tarefas padrão. `views/project_project_views.xml` deixa o cliente sempre visível nas telas de projeto/tarefa e adiciona a aba de equipe e botões de avaliação.
- Contratos, assinaturas, analítica e DRE: `data/analytic_data.xml` cria o plano "Diretorias Nuvem Jr." com 6 contas analíticas; `data/contract_data.xml` define 3 tags e 2 templates de contrato; `data/subscription_data.xml` define 3 tags e 3 templates de retainer (mensal, trimestral e semestral). A visibilidade de assinaturas em telas relacionadas fica em `views/subscription_security_views.xml`. O relatório `DRE Gerencial — Nuvem Jr. (l10n_br)` mora em `data/mis_builder_dre_data.xml`, com 2 tipos de `date.range`, 4 estilos e 9 KPIs (`receita_bruta` até `margem_liquida_pct`).
- Fluxo demonstrativo: `data/demo_flow_data.xml` monta um ciclo ponta a ponta de exemplo: cliente `[Exemplo] Café Serra Gaúcha Ltda.`, lead no CRM, pedido de venda, projeto com 3 tarefas, contrato recorrente e pesquisa NPS (`survey_nps_nuvemjr`).

### Atenção com `noupdate="1"`

Ao rodar `-u nuvemjr_marketing_agency`, o Odoo respeita o atributo `noupdate` do arquivo XML:

| Comportamento no `-u` | Arquivos |
| --- | --- |
| Ignoram edição em registros já existentes (`noupdate="1"`, 13 arquivos em `data/`) | `analytic_data.xml`, `appraisal_data.xml`, `contract_data.xml`, `crm_data.xml`, `demo_flow_data.xml`, `hr_department_data.xml`, `mis_builder_dre_data.xml`, `product_and_sale_data.xml`, `project_data.xml`, `res_company_data.xml`, `res_config_settings.xml`, `subscription_data.xml`, `user_role_data.xml` |
| Reaplicados a cada `-u` (`noupdate="0"` ou ausente) | `security/nuvemjr_security.xml`, `security/ir.access.csv`, `data/action_path_data.xml`, `data/home_action_data.xml`, `data/security_menu_data.xml`, e todas as views em `views/` e `wizard/` |

Mudar um registro que já existe dentro de um arquivo com `noupdate="1"` só surte efeito em bancos novos. Para atualizar uma base que já está rodando, suba o número de `version` no `__manifest__.py` e crie um script idempotente em `migrations/<nova_versao>/post-migrate.py`.

## 5. Segurança e permissões (`security/`)

O controle de acesso combina grupos de segurança, papéis gerenciados pelo RH e o arquivo unificado do Odoo 20.

### Grupos e papéis

Em `security/nuvemjr_security.xml`, o privilégio `privilege_nuvemjr_roles` ("Nuvem Jr. — Papéis de Offboarding") agrupa três perfis:

- `group_nuvemjr_conselheiro`: leitura em todos os módulos de negócio (CRM, Vendas, Projetos, Contratos, Financeiro/DRE, RH, Eventos, Pesquisas e Marketing), participação em Chatter e Discuss, sem Configurações ou Aplicativos.
- `group_nuvemjr_alumni`: marcado com `share=True`, herda apenas `base.group_portal` para restringir ex-membros ao portal (`/my`) e ao site público.
- `group_nuvemjr_contador`: acesso de Financeiro (`account.group_account_manager`, `mis_builder.group_edit_annotation`) somado a leitura de Vendas e Assinaturas, sem acesso ao CRM.

Em `data/security_menu_data.xml`, entram mais dois grupos de controle de menu: `group_menu_sales` e `group_menu_subscriptions`. Já `data/user_role_data.xml` declara as 10 roles usadas pelo `base_user_role`: Comercial, Marketing, Projetos, Gestão de Pessoas, Administrativo-Financeiro, Diretoria Executiva, Trainee, Conselheiro, Alumni e Contador.

### Permissões e regras de registro em `security/ir.access.csv`

No Odoo 20.0, este módulo não usa a dupla antiga `ir.model.access.csv` + `ir.rule` em XML. Todas as 147 permissões e regras de registro ficam em `security/ir.access.csv`, com as colunas `id,name,model_id,group_id/id,operation,domain`.

| Escopo / grupo | Linhas | O que controla |
| --- | --- | --- |
| `group_nuvemjr_conselheiro` | 86 | Permissões `r` cobrindo leitura nos módulos de negócio. |
| Regras globais (sem `group_id/id`) | 43 | Expressões Python no campo `domain` agindo como *record rules*: bloqueiam `cud` do Conselheiro em modelos liberados para `base.group_user`, travam leitura/escrita de `sale.subscription*` sem `group_menu_subscriptions` ou `base.group_system`, restringem `hr.appraisal*` a usuários de avaliação e isolam avaliações de projeto (`restrict_nuvemjr_appraisal_project_isolation`: apenas RH, Admin, avaliado ou `manager_ids` do projeto acessam). |
| `group_nuvemjr_contador` | 9 | Leitura (`r`) em `sale.report`, `sale.order.template*` e `sale.subscription*`. |
| `nuvemjr.project.member`, wizard e CEP | 9 | `nuvemjr.project.member` (`r` para `base.group_user`; `crud` para `project.group_project_manager` e `hr_appraisal_oca.group_appraisal_hr_officer`), `nuvemjr.project.appraisal.wizard` e linhas (`group_appraisal_user` e `group_appraisal_hr_officer`) e `l10n_br.zip*` (`base.group_user`). |

## 6. Como testar e atualizar com segurança

1. Rode a atualização primeiro no ambiente local ou em homologação antes de encostar na VPS:

    === "Windows (Local)"

        ```powershell
        & "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -UpdateOnly
        ```

    === "VPS Ubuntu"

        ```bash
        sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -u
        ```

2. Execute a suíte de testes automatizados do módulo em uma base de teste (hoje há dois arquivos em `tests/`: `test_google_oauth.py` e `test_project_appraisals.py`):

    ```bash
    odoo --test-tags /nuvemjr_marketing_agency -d <banco_de_teste> -u nuvemjr_marketing_agency --stop-after-init
    ```

3. Faça um smoke test rápido conforme a área alterada:
    - Mudou `hr_role_sync.py` ou `user_role_data.xml`: troque o Departamento ou Cargo de um funcionário de teste e confira se as linhas `is_hr_managed` em `res.users` acompanharam a mudança sem travar o próprio acesso.
    - Mudou `security/ir.access.csv` ou `data/security_menu_data.xml`: teste login com um usuário comum, um Conselheiro e um Alumni.
    - Mudou um arquivo `data/` com `noupdate="1"`: confira se o `version` em `__manifest__.py` subiu e se existe um `migrations/<versao>/post-migrate.py` para atualizar bases antigas.
    - Mudou SCSS ou JS em `static/src/`: recarregue com `?debug=assets` e confira tanto o tema claro quanto o escuro.

## 7. Armadilhas conhecidas (gotchas)

- Editar um XML com `noupdate="1"` e esperar efeito no `-u`: 13 dos 16 arquivos em `data/` têm `noupdate="1"`. Se você não subir a versão do módulo e escrever uma migração em `migrations/<versao>/post-migrate.py`, a base já instalada não muda nada.
- Dados `[Exemplo]` e 15 usuários de teste: `data/demo_flow_data.xml` cria o fluxo do cliente `[Exemplo] Café Serra Gaúcha Ltda.`, e o `post_init_hook` chama `ensure_test_role_users(env)` criando 15 usuários/funcionários de teste. Eles ajudam muito em homologação e treinamento, mas precisam ser removidos ou arquivados antes de abrir a base de produção real.
- Trocar Departamento ou Cargo mexe em permissões na hora: `hr_role_sync.py` recalcula as roles gerenciadas pelo RH ao salvar `hr.employee` ou `hr.version`. Cargos com `nuvemjr_role_exclusive=True` substituem a role do departamento, e `_check_nuvemjr_role_privilege_guard` barra escalada indevida de privilégios. Evite mexer manualmente em `res.users.role.line` quando `is_hr_managed` estiver marcado.
- Segurança unificada no Odoo 20: se você procurar `ir.model.access.csv` ou `<record model="ir.rule">` no módulo, não vai achar nada. Isso não significa ausência de controle: todas as 147 regras estão em `security/ir.access.csv` com `operation` e `domain`.
- Dark mode do `social_media_base` removido via manifest: em `web.assets_backend`, o `__manifest__.py` remove três arquivos de dark mode do `social_media_base` para evitar conflito com o systray próprio (`color_scheme_systray.js`). Se uma atualização futura do `social_media_base` renomear esses caminhos, o bundle de assets pode falhar.
- Redirecionamento da raiz `/` para `/odoo`: `controllers/main.py` joga qualquer usuário interno logado direto para o backend ao abrir `/`. Para ver o site público estando autenticado, acesse `/?site=1`.
