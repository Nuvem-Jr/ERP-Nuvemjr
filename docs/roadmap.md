# Roadmap do ERP Nuvem Jr.

> Fonte: [Notion: Roadmap Odoo Community](https://puffy-nerine-153.notion.site/Roadmap-Odoo-Community-9b413b772d6483a9b70101e1b974aaf4)  
> Última sincronização automática: **19/12/2026 19:53 (BRT)**

Esta página é sincronizada automaticamente a cada hora com o banco `Public Roadmap` no Notion.
Para reportar um bug ou sugerir uma funcionalidade, use os formulários em [Chamados e governança](diretoria/chamados-e-governanca.md).

---

## Fases do Projeto

| Fase | Período | Status |
| --- | --- | --- |
| **Fase 1 Fundação** | 03/12/2026 → 11/12/2026 | Implementado |
| **Fase 2 Testes de Uso Iniciais** | 10/12/2026 → 10/01/2027 | Em Progresso |
| **Fase 3 Fluxo de trabalho e Integrações** | 02/01/2027 → 30/01/2027 | Próxima na Fila |
| **Fase 4 Infraestrutura VPS e Produção** | 29/01/2027 → 27/02/2027 | Planejando |
| **Fase 5 Documentação, Migração e Go-Live** | 25/02/2027 → 21/03/2027 | Planejando |
| **Fase 6 Ajustes e Suporte Continuo e Transição** | 22/03/2027 → 29/03/2027 | Considerando |

---

## Em Teste

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Cadastrar usuários pessoais da Direx 2027 e validar permissões | 06/01/2027 | Configurações, Funcionários | P1 🔥 | Solicitação de Acesso | Como perfis e regras já estão configurados (hr_role_sync), cadastrar hr.employee e res.users da Direx 2027, disparar convites por e-mail, expor ambiente via setup_cloudflare_tunnel.ps1 -Mode Quick e validar permissões por cargo. |
| Auditar recursos, arquitetura e capacidade do VPS onde roda o site | 22/01/2027 | Outros, Configurações | P1 🔥 | Infraestrutura / Operação | Mapear especificações (RAM, CPU, disco, SO, Docker/systemd) e consumo atual do VPS onde roda nuvemjr.com.br, definindo dimensionamento de workers do Odoo 20 e PostgreSQL, estratégia de proxy reverso (Nginx/Caddy ou Cloudflare Tunnel) e isolamento para não afetar o site institucional. |
| Configurar módulo de Social Media, fluxo editorial e conexão OAuth do Meta | 19/02/2027 | Social Media | P3 | Funcionalidade | Instalar solução do Validar viabilidade e compatibilidade de módulos de Social Media no Odoo 20 , estruturar calendário editorial e aprovação de artes integrado a Projetos e configurar apps Meta/LinkedIn (ativando Redirect URIs OAuth após o domínio definitivo no VPS). |
| Criar página de documentação técnica do código, infraestrutura e gestão anual | 18/03/2027 | Outros | P4 | Documentação | Publicar página técnica versionada cobrindo arquitetura do sistema, módulos customizados (nuvemjr_marketing_agency, nuvemjr_horizonte, nuvemjr_gdrive_documents), dependências vendor/, deploy no VPS, backup/restore, MCP e playbook de transição anual de gestão (Alumni e hr_role_sync). |

---

## Em Progresso

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Configurar Shared Drive do Google, Service Account e agendar backup diário automático | 18/12/2026 | Configurações | P1 🔥 | Infraestrutura / Operação | Criar Shared Drive no Google Workspace, habilitar Google Drive API no Google Cloud, gerar Service Account JSON como Gerenciador de Conteúdo e agendar backup diário às 03:00 via scripts/backup_to_gdrive.ps1 -RegisterScheduledTask. |
| Pagina de Login do Portal de Documentação | 22/12/2026 | Outros | P2 | Documentação | — |
| Criar guias de uso, tutoriais por diretoria | 12/03/2027 | Outros, Configurações | P2 | Documentação | Publicar playbooks práticos com passo a passo e capturas de tela para cada diretoria (Planejamento Estratégico, CRM/Vendas, Projetos/Social Media, Faturamento/Assinaturas e Funcionários/Avaliações), incluindo tabela "Como Era vs. Como Fica" para onboarding dos membros. |

---

## Próxima na Fila

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Acesso de Vendos na pagina Inicial | — | Outros, Sites, Configurações | P2 | Bug | — |
| Configurar monitoramento de uptime e alertas de falha | 17/03/2027 | Outros, Configurações | P4 | Infraestrutura / Operação | Configurar checagem periódica de disponibilidade HTTP/HTTPS em https://erp.nuvemjr.com.br/web/login (ex.: UptimeRobot ou Cloudflare Health Checks) e alertas automáticos para quedas do serviço, falhas de backup ou erros de sincronização. |

---

## Planejando

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Conduzir UAT final no VPS com Direx e Gestão 2027, testar restore e realizar Go-Live | 25/03/2027 | Outros | P1 🔥 | Infraestrutura / Operação | Validar fluxos ponta a ponta com Direx e Gestão 2026 no domínio definitivo (OFX, Pix, Drive, MCP, e-mails e guias), executar teste real de restore de backup, desativar instância local e manter ClickUp/Odoo Online read-only no período de corte. |
| Migrar domínio definitivo para erp.nuvemjr.com.br (DNS, SSL e base URL) | 17/02/2027 | Outros, Configurações | P3 | Infraestrutura / Operação | Apontar registro DNS erp.nuvemjr.com.br com certificado SSL ativo para o serviço do Odoo no VPS, congelar web.base.url (web.base.url.freeze = True), atualizar website.domain em hooks.py e validar roteamento de WebSocket (/websocket). |
| Ajustar templates visuais no editor nativo de Sites do Odoo | 31/03/2027 | Sites, Eventos, Pesquisas, Recrutamento | P3 | Melhoria | Refinar blocos, espaçamentos, tipografia e responsividade das páginas públicas (Home, Eventos, Vagas e Portal /my) diretamente no Website Builder nativo do Odoo 20 e sincronizar ajustes com website_templates.xml. |
| Reapontar servidor MCP de IA para o Odoo 20 em produção | 10/03/2027 | Outros, Configurações | P4 | Funcionalidade | Criar usuário de serviço somente leitura e API Key dedicada no Odoo 20, atualizar ODOO_URL (https://erp.nuvemjr.com.br), ODOO_DB e ODOO_API_KEY no servidor MCP e validar consultas cruzadas com o Google Drive. |

---

## Considerando

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Migrar anexos históricos do Odoo Online para o Google Drive e validar vínculos | 26/02/2027 | Faturamento | P3 | Dados / Migração | Executar carga dos anexos históricos extraídos do Odoo Online (NFs, contratos, boletos e comprovantes de despesas) para as pastas do Shared Drive via nuvemjr_gdrive_documents, garantindo vínculo correto com clientes, faturas e despesas sem binários no ir.attachment |
| Configurar geração de QR Code do Pix nas faturas (PDF e Portal) | 02/03/2027 | Vendas, Faturamento, Sites | P3 | Melhoria | Configurar chave Pix no diário/conta bancária da Nuvem Jr., gerar payload BR Code (EMV + CRC16) com valor e txid da fatura, exibir QR Code e Pix Copia e Cola no PDF (report_invoice_document) e Portal (/my/invoices) e validar leitura em app bancário real. |
| Executar carga final de Cutover (ClickUp + Odoo Online), auditoria DRE e sanitização | 24/03/2027 | CRM, Faturamento, Projetos, Vendas, Outros, Configurações, Recrutamento | P3 | Dados / Migração | Janela de congelamento de dados: rodar carga final idempotente do ClickUp e Odoo Online no VPS, validar paridade financeira (verify_financial_parity.py) com divergência R$ 0,00 na DRE, arquivar usuários [Teste] e remover registros [Exemplo]. |
| (Sem título) | — | — | — | — | — |

---

## Implementado

| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |
| --- | --- | --- | --- | --- | --- |
| Setup inicial do Odoo 20.0 Community, PostgreSQL e scripts de serviço Windows | 03/12/2026 | Outros | P1 🔥 | Infraestrutura / Operação | — |
| Extração e teste de migração de membros, tarefas, projetos e CRM do ClickUp | 05/12/2026 | CRM, Projetos, Funcionários | P1 🔥 | Dados / Migração | Desenvolvimento do pipeline ETL (extract_clickup.py, load_clickup_to_odoo.py e testes unitários em test_pipeline.py) e execução de testes de carga de leads, projetos e tarefas ativas no Odoo 20. |
| Estruturação das diretorias, cargos, hierarquia RBAC e sincronização automática de perfis | 06/12/2026 | Funcionários, Configurações, Outros | P1 🔥 | Melhoria | — |
| Configurar envio de e-mails (SMTP) e registros DNS (SPF/DKIM/DMARC) | 15/12/2026 | Configurações, Outros | P1 🔥 | Infraestrutura / Operação | Configurar ir.mail_server com conta de disparo da Nuvem Jr., validar SPF/DKIM/DMARC no domínio nuvemjr.com.br e testar envios de convite de usuário, notificações de Avaliações (hr_appraisal_oca) e propostas comerciais |
| Configuração comercial, catálogo de serviços, templates de proposta e projetos padrão | 04/12/2026 | CRM, Vendas, Projetos | P2 | Funcionalidade | — |
| Criação de usuários de teste para cada função, cargo e diretoria | 05/12/2026 | Configurações, Outros | P2 | Solicitação de Acesso | — |
| Configuração de infraestrutura Cloudflare Tunnel e scripts de backup para Google Drive | 06/12/2026 | Outros | P2 | Infraestrutura / Operação | Criação dos scripts scripts/setup_cloudflare_tunnel.ps1 (modos Check, Quick e Named Tunnel) e scripts/backup_to_gdrive.ps1 + scripts/upload_backup_gdrive.py para dump PostgreSQL e compactação de filestore. |
| Estruturação da DRE gerencial no MIS Builder e importação de extratos OFX | 06/12/2026 | Faturamento | P2 | Funcionalidade | Criação da estrutura da DRE da Nuvem Jr. (mis_builder_dre_data.xml) e desenvolvimento do importador de extratos bancários OFX (account_statement_import_ofx.py) para conciliação financeira. |
| Extração, carga de teste e verificação financeira com dados atuais do Odoo Online | 06/12/2026 | Faturamento, Configurações, Outros | P2 | Dados / Migração | Desenvolvimento dos scripts de migração financeira (extract_odoo_online_finance.py, load_odoo_online_finance.py, sync_catalog_and_partners.py e verify_financial_parity.py) e execução de testes de carga incluindo faturas em rascunho e validação de paridade. |
| Configuração do fluxo de Avaliações de Desempenho (hr_appraisal_oca) | 09/12/2026 | Funcionários, Recrutamento, Avaliações | P2 | Funcionalidade | Configuração de ciclos, formulários, visão no cadastro do funcionário (hr_appraisal_employee_views.xml) e templates de e-mail em português com a identidade visual da Nuvem Jr. |
| Migrar ambiente de testes para meu servidor pessoal de 1GB (24/7) | 15/01/2027 | Outros | P2 | Infraestrutura / Operação | — |
| Alterar ciclos do Planejamento Estratégico para trimestrais e ano em formato Date | 28/01/2027 | Planejamento Estratégico | P2 | Melhoria | Refatorar horizonte.cycle e horizonte_cycle_data.xml para cadência trimestral (Q1 a Q4), atualizar cálculo de expected_pace e filtros OWL, e converter o campo de ano de fields.Integer para fields.Date (eliminando separador 2.027), migrando dados existentes. |
| Configuração dos temas e identidade visual da Nuvem Jr. no Backend e Portal | 04/12/2026 | Outros, Eventos, Pesquisas, Sites, Recrutamento, Painéis, Configurações | P3 | Melhoria | — |
| Configuração dos módulos base, localização brasileira (l10n_br) e pacotes OCA | 05/12/2026 | Configurações, Outros | P3 | Funcionalidade | Integração e ajuste de compatibilidade Odoo 20.0 dos módulos externos (muk_web_theme, date_range, report_xlsx, account_usability, account_financial_report, mis_builder, contract, subscription_oca, hr_appraisal_oca e l10n_br_*), além de lookup automático de CNPJ via BrasilAPI/ReceitaWS (l10n_br_cnpj_lookup.py). |
| Criação e versionamento do repositório GitHub (vitorkunz/ERP-Nuvemjr) | 05/12/2026 | Outros | P3 | Melhoria | Estruturação do repositório de configuração como código (custom_addons/, scripts/, odoo.conf.example, .gitignore e README.md) com histórico de commits e controle de versão das evoluções. |
| Desenvolvimento e transição do módulo Planejamento Estratégico (nuvemjr_horizonte) para o Odoo | 08/12/2026 | Planejamento Estratégico | P3 | Dados / Migração | Criação do módulo customizado nuvemjr_horizonte (Eras, Missão, Valores Fundamentais, Objetivos, KRs e KPIs com check-ins, sparklines e sincronização opcional via consultas Odoo), Árvore Estratégica em OWL 3, importação/exportação de Snapshot JSON e suíte de testes |
| Validar viabilidade e compatibilidade de módulos de Social Media no Odoo 20 | 28/01/2027 | Social Media | P3 | Funcionalidade | Pesquisar e testar em ambiente isolado quais módulos comunitários ou combinações nativas (Calendário, Projetos, Eventos e Mail-marketing) atendem ao fluxo de Social Media no Odoo sem conflitos de dependência com nuvemjr_marketing_agency. |
| Corrigir layout, conectores SVG e padronização visual dos cards do Planejamento Estratégico | 18/03/2027 | Planejamento Estratégico | P3 | Bug | — |
| Cadastro de todos os membros atuais da Nuvem Jr. na base | 06/12/2026 | Funcionários, Configurações, Outros | P4 | Dados / Migração | — |

---

## Rejeitado

| Item | Data | Módulo / Diretoria | Prioridade | Motivo da Rejeição |
| --- | --- | --- | --- | --- |
| Configuração do módulo fiscal da OCA (l10n_br_fiscal) | 06/12/2026 | Faturamento | P2 | Rejeitado por apresentar complexidade excessiva para a rotina e manutenção da Nuvem Jr. Foi substituído pelo lookup leve de CNPJ via BrasilAPI/ReceitaWS (l10n_br_cnpj_lookup.py), mantendo o fluxo fiscal fora do Odoo. |
| Implementar módulo nuvemjr_gdrive_documents (Repositório Shared Drive) | 19/02/2027 | Outros | P2 | Criar addon com Google Drive API via Service Account, hierarquia automática Clientes/ e Financeiro/, modelo nuvemjr.gdrive.document, Smart Buttons em Faturamento, Projetos e Assinaturas e wizard de upload/link. |
| Configuração operacional do módulo de Timesheet (apontamento de horas) | 05/12/2026 | Projetos, Funcionários, Faturamento | P3 | Embora o módulo esteja instalado na base, a configuração e adoção operacional foram rejeitadas pois a Nuvem Jr. não realiza acompanhamento de horas trabalhadas por projeto na sua gestão atual. |
| (Condicional) Migrar ambiente de testes para laptop antigo dedicado (24/7) | 15/01/2027 | Outros | P3 | Apenas se a Direx 2027 confirmar uso contínuo antes da ida para o VPS. Exportar pg_dump, filestore e vendor/, configurar energia, Ethernet e serviços automáticos no laptop dedicado e subir Quick Tunnel. |
| Integração do CRM com o WhatsApp | 09/12/2026 | CRM, Vendas, Configurações | P4 | Rejeitado devido à complexidade técnica de manutenção ou ao custo elevado de módulos pagos/API oficial, além do risco de bloqueio do número de WhatsApp da EJ em conectores não oficiais por violação dos Termos de Serviço da Meta. |
| Integração automática e API extraoficial com o Portal da Brasil Júnior (BJ) | 10/12/2026 | Faturamento, Assinaturas, Avaliações, Configurações, Outros | P5 | Rejeitado por ser excessivamente técnico para manter entre gestões e por depender diretamente da estabilidade, lentidão e mudanças frequentes e inconsistentes do Portal da Brasil Júnior. |
