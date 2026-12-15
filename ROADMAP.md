# Roadmap — ERP Nuvem Jr. (Odoo 20.0 Community)

> Fonte: [Notion — Roadmap Odoo Community](https://puffy-nerine-153.notion.site/Roadmap-Odoo-Community-9b413b772d6483a9b70101e1b974aaf4)  
> Última sincronização e atualização: **15 de dezembro de 2026**

---

## Fases do Projeto

| Fase | Período | Status |
| --- | --- | --- |
| **Fase 1 — Fundação** | 03/12/2026 → 11/12/2026 | Implementado |
| **Fase 2 — Testes de Uso Iniciais** | 10/12/2026 → 10/01/2027 | Em progresso |
| **Fase 3 — Fluxo de trabalho e Integrações** | 02/01/2027 → 30/01/2027 | Próxima na Fila |
| **Fase 4 — Infraestrutura VPS e Produção** | 29/01/2027 → 27/02/2027 | Planejando |
| **Fase 5 — Documentação, Migração e Go-Live** | 25/02/2027 → 21/03/2027 | Planejando |
| **Fase 6 — Ajustes, Suporte Contínuo e Transição** | 22/03/2027 → 29/03/2027 | Considerando |

---

## Em Teste

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Configurar envio de e-mails (SMTP) e registros DNS (SPF/DKIM/DMARC) | 15/12/2026 | Configurações, Outros | P1 | Infraestrutura / Operação | Configurar `ir.mail_server` com conta de disparo da Nuvem Jr., validar SPF/DKIM/DMARC no domínio `nuvemjr.com.br` e testar envios de convite de usuário, notificações de Avaliações (`hr_appraisal_oca`) e propostas comerciais. |
| Alterar ciclos do Planejamento Estratégico para trimestrais e ano em formato Date | 28/01/2027 | Planejamento Estratégico | P2 | Melhoria | Refatorar `horizonte.cycle` e `horizonte_cycle_data.xml` para cadência trimestral (Q1 a Q4), atualizar cálculo de `expected_pace` e filtros OWL, e converter o campo de ano de `fields.Integer` para `fields.Date` (eliminando separador `2.027`), migrando dados existentes. |
| Corrigir layout, conectores SVG e padronização visual dos cards do Planejamento Estratégico | 18/03/2027 | Planejamento Estratégico | P3 | Bug | Ajustes na árvore hierárquica (`horizonte_hierarchy_view.js`/`.scss`) e dashboard em teste após commits de 15/12/2026. |

---

## Em Progresso

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Configurar Shared Drive do Google, Service Account e agendar backup diário automático | 18/12/2026 | Configurações | P1 | Infraestrutura / Operação | Criar Shared Drive no Google Workspace, habilitar Google Drive API no Google Cloud e gerar Service Account JSON como Gerenciador de Conteúdo. *(Nota: documentação de backups diários para Drive removida do `README.md` em 15/12/2026).* |
| Auditar recursos, arquitetura e capacidade do VPS onde roda o site / testes | 22/01/2027 | Configurações, Outros | P1 | Infraestrutura / Operação | **Atualização 15/12/2026:** VPS de testes `vps72401` (Ubuntu 24.04, 1 GB RAM, 2 vCPUs, 40 GB) provisionada com 3 GiB Swap, PostgreSQL ajustado, Odoo 20.0 (`workers = 0`), scripts Bash (`scripts/*.sh`) e Cloudflare Tunnel em `https://erp.vitorkunz.com.br` (PC local em `https://erp1.vitorkunz.com.br`). Resta auditar o VPS de produção onde roda `nuvemjr.com.br`. |

---

## Próxima na Fila

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Cadastrar usuários pessoais da Direx 2027 e validar permissões | 06/01/2027 | Configurações, Funcionários | P1 | Solicitação de Acesso | Cadastrar `hr.employee` e `res.users` da Direx 2027 (`hr_role_sync`), disparar convites por e-mail e validar permissões por cargo (ambiente de testes já exposto em `https://erp.vitorkunz.com.br`). |
| Criar guias de uso, tutoriais por diretoria | 12/03/2027 | Configurações, Outros | P2 | Documentação | Publicar playbooks práticos com passo a passo e capturas de tela para cada diretoria (Planejamento Estratégico, CRM/Vendas, Projetos/Social Media, Faturamento/Assinaturas e Funcionários/Avaliações), incluindo tabela "Como Era vs. Como Fica". |
| Acesso de Vendors na página inicial | — | Configurações, Outros, Sites | — | Bug Report | Na página inicial, quando um vendor acessa *My Account*, pessoas sem acesso ao portal não conseguem voltar à página da conta. |
| Contraste do card de avaliação do gerente no darkmode | — | Avaliações | — | Bug / Melhoria UI | Ajustar contraste do card de avaliação do gerente quando o tema escuro está ativo. |

---

## Planejando

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Conduzir UAT final no VPS com Direx e Gestão 2027, testar restore e realizar Go-Live | 25/03/2027 | Outros | P1 | Infraestrutura / Operação | Validar fluxos ponta a ponta com Direx e Gestão no domínio definitivo (OFX, Pix, Drive, MCP, e-mails e guias), executar teste real de restore de backup, desativar instância local e manter ClickUp/Odoo Online read-only no corte. |
| Implementar módulo `nuvemjr_gdrive_documents` (Repositório Shared Drive) | 19/02/2027 | Outros | P2 | Funcionalidade | Criar addon com Google Drive API via Service Account, hierarquia automática `Clientes/` e `Financeiro/`, modelo `nuvemjr.gdrive.document`, Smart Buttons em Faturamento, Projetos e Assinaturas e wizard de upload/link. |
| Migrar domínio definitivo para `erp.nuvemjr.com.br` (DNS, SSL e base URL) | 17/02/2027 | Configurações, Outros | P3 | Infraestrutura / Operação | Apontar DNS `erp.nuvemjr.com.br` com SSL ativo para o Odoo no VPS de produção, congelar `web.base.url` (`web.base.url.freeze = True`), atualizar `website.domain` em `hooks.py` e validar WebSocket (`/websocket`). |
| Ajustar templates visuais no editor nativo de Sites do Odoo | 31/03/2027 | Eventos, Pesquisas, Recrutamento, Sites | P3 | Melhoria | Refinar blocos, espaçamentos, tipografia e responsividade das páginas públicas (Home, Eventos, Vagas e Portal `/my`) no Website Builder nativo e sincronizar com `website_templates.xml`. |
| *(Condicional)* Migrar ambiente de testes para laptop antigo dedicado (24/7) | 15/01/2027 | Outros | P3 | Infraestrutura / Operação | Substituído na prática pelo provisionamento da VPS de testes `vps72401` (`erp.vitorkunz.com.br`) em 15/12/2026; manter apenas como contingência caso necessário. |

---

## Considerando

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Validar viabilidade e compatibilidade de módulos de Social Media no Odoo 20 | 28/01/2027 | Social Media | P3 | Funcionalidade | Pesquisar e testar em ambiente isolado módulos comunitários ou combinações nativas (Calendário, Projetos, Eventos, Mail-marketing) sem conflitos com `nuvemjr_marketing_agency`. |
| Configurar módulo de Social Media, fluxo editorial e conexão OAuth do Meta | 19/02/2027 | Social Media | P3 | Funcionalidade | Estruturar calendário editorial e aprovação de artes integrado a Projetos e configurar apps Meta/LinkedIn (ativando Redirect URIs OAuth após domínio definitivo no VPS). |
| Configurar geração de QR Code do Pix nas faturas (PDF e Portal) | 02/03/2027 | Faturamento, Sites, Vendas | P3 | Melhoria | Configurar chave Pix, gerar payload BR Code (EMV + CRC16) com valor e `txid` da fatura, exibir QR Code e Pix Copia e Cola no PDF (`report_invoice_document`) e Portal (`/my/invoices`). |
| Migrar anexos históricos do Odoo Online para o Google Drive e validar vínculos | 26/02/2027 | Faturamento | P3 | Dados / Migração | Carga de NFs, contratos, boletos e comprovantes para o Shared Drive via `nuvemjr_gdrive_documents`, garantindo vínculo sem binários no `ir.attachment`. |
| Executar carga final de Cutover (ClickUp + Odoo Online), auditoria DRE e sanitização | 24/03/2027 | CRM, Configurações, Faturamento, Outros, Projetos, Recrutamento, Vendas | P3 | Dados / Migração | Rodar carga final idempotente, validar paridade financeira (`verify_financial_parity.py`) com divergência R$ 0,00 na DRE, arquivar usuários `[Teste]` e remover registros `[Exemplo]`. |
| Reapontar servidor MCP de IA para o Odoo 20 em produção | 10/03/2027 | Configurações, Outros | P4 | Funcionalidade | Criar usuário de serviço somente leitura e API Key dedicada, atualizar `ODOO_URL` (`https://erp.nuvemjr.com.br`), `ODOO_DB` e `ODOO_API_KEY` no servidor MCP. |
| Configurar monitoramento de uptime e alertas de falha | 17/03/2027 | Configurações, Outros | P4 | Infraestrutura / Operação | Checagem periódica HTTP/HTTPS em `/web/login` (ex.: UptimeRobot ou Cloudflare Health Checks) e alertas de queda. |
| Criar página de documentação técnica do código, infraestrutura e gestão anual | 18/03/2027 | Outros | P4 | Documentação | Documentação versionada cobrindo arquitetura, módulos customizados (`nuvemjr_marketing_agency`, `nuvemjr_horizonte`, `nuvemjr_gdrive_documents`), `vendor/`, deploy no VPS, backup/restore, MCP e transição anual (Alumni e `hr_role_sync`). |

---

## Implementado

| Item | Data | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Setup inicial do Odoo 20.0 Community, PostgreSQL e scripts de serviço Windows (e Bash na VPS) | 03/12/2026 | Outros | P1 | Infraestrutura / Operação | Setup Windows + atualização em 15/12/2026 com scripts Bash (`scripts/*.sh`) e VPS Ubuntu de testes (`https://erp.vitorkunz.com.br`). |
| Criação e versionamento do repositório GitHub (`vitorkunz/ERP-Nuvemjr`) | 05/12/2026 | Outros | P3 | Melhoria | Estrutura como código (`custom_addons/`, `scripts/`, `odoo.conf.example`, `.gitignore`, `README.md`). |
| Configuração de infraestrutura Cloudflare Tunnel (VPS + PC local) | 06/12/2026 | Outros | P2 | Infraestrutura / Operação | Scripts `setup_cloudflare_tunnel.ps1` e `setup_cloudflare_tunnel.sh`; túneis ativos em `erp.vitorkunz.com.br` (VPS) e `erp1.vitorkunz.com.br` (PC local). |
| Configuração dos módulos base, localização brasileira (`l10n_br`) e pacotes OCA | 05/12/2026 | Configurações, Outros | P3 | Funcionalidade | Compatibilidade Odoo 20.0 (`muk_web_theme`, `date_range`, `report_xlsx`, `account_usability`, `account_financial_report`, `mis_builder`, `contract`, `subscription_oca`, `hr_appraisal_oca`, `l10n_br_*`) + lookup de CNPJ (`l10n_br_cnpj_lookup.py`). |
| Estruturação das diretorias, cargos, hierarquia RBAC e sincronização automática de perfis | 06/12/2026 | Configurações, Funcionários, Outros | P1 | Melhoria | Perfis e regras configurados com `hr_role_sync`. |
| Cadastro de todos os membros atuais da Nuvem Jr. na base | 06/12/2026 | Configurações, Funcionários, Outros | P4 | Dados / Migração | Base de membros carregada. |
| Criação de usuários de teste para cada função, cargo e diretoria | 05/12/2026 | Configurações, Outros | P2 | Solicitação de Acesso | Contas `[Teste]` criadas por cargo/diretoria. |
| Configuração dos temas e identidade visual da Nuvem Jr. no Backend e Portal | 04/12/2026 | Configurações, Eventos, Outros, Painéis, Pesquisas, Recrutamento, Sites | P3 | Melhoria | Identidade visual aplicada. |
| Configuração comercial, catálogo de serviços, templates de proposta e projetos padrão | 04/12/2026 | CRM, Projetos, Vendas | P2 | Funcionalidade | Catálogo, propostas e 7 templates de projeto. |
| Estruturação da DRE gerencial no MIS Builder e importação de extratos OFX | 06/12/2026 | Faturamento | P2 | Funcionalidade | `mis_builder_dre_data.xml` e `account_statement_import_ofx.py`. |
| Desenvolvimento e transição do módulo Planejamento Estratégico (`nuvemjr_horizonte`) para o Odoo | 08/12/2026 | Planejamento Estratégico | P3 | Dados / Migração | Eras, Missão, Valores, Objetivos, KRs, KPIs, Árvore Estratégica OWL 3, Snapshot JSON e testes. |
| Configuração do fluxo de Avaliações de Desempenho (`hr_appraisal_oca`) | 09/12/2026 | Avaliações, Funcionários, Recrutamento | P2 | Funcionalidade | Ciclos, formulários, visão no funcionário e templates em português. |
| Extração e teste de migração de membros, tarefas, projetos e CRM do ClickUp | 05/12/2026 | CRM, Funcionários, Projetos | P1 | Dados / Migração | Pipeline ETL (`extract_clickup.py`, `load_clickup_to_odoo.py`, `test_pipeline.py`). |
| Extração, carga de teste e verificação financeira com dados atuais do Odoo Online | 06/12/2026 | Configurações, Faturamento, Outros | P2 | Dados / Migração | `extract_odoo_online_finance.py`, `load_odoo_online_finance.py`, `sync_catalog_and_partners.py` e `verify_financial_parity.py`. |

---

## Rejeitado

| Item | Data | Módulo / Diretoria | Prioridade | Motivo da Rejeição |
| --- | --- | --- | --- | --- |
| Configuração do módulo fiscal da OCA (`l10n_br_fiscal`) | 06/12/2026 | Faturamento | P2 | Complexidade excessiva para a rotina e manutenção da Nuvem Jr.; substituído pelo lookup leve de CNPJ via BrasilAPI/ReceitaWS (`l10n_br_cnpj_lookup.py`), mantendo o fluxo fiscal fora do Odoo. |
| Configuração operacional do módulo de Timesheet (apontamento de horas) | 05/12/2026 | Faturamento, Funcionários, Projetos | P3 | A Nuvem Jr. não realiza acompanhamento de horas trabalhadas por projeto na sua gestão atual. |
| Integração do CRM com o WhatsApp | 09/12/2026 | CRM, Configurações, Vendas | P4 | Complexidade técnica de manutenção, custo elevado de módulos pagos/API oficial e risco de bloqueio do número em conectores não oficiais. |
| Integração automática e API extraoficial com o Portal da Brasil Júnior (BJ) | 10/12/2026 | Assinaturas, Avaliações, Configurações, Faturamento, Outros | P5 | Excessivamente técnico para manter entre gestões e dependente da estabilidade e mudanças frequentes do Portal da BJ. |
