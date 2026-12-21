# Decisões Arquiteturais (ADRs)

Registramos aqui as decisões técnicas e de governança mais relevantes do **ERP Nuvem Jr.** usando o formato **ADR (Architecture Decision Record)** para que futuras gestões e a equipe de desenvolvimento entendam o *porquê* de cada escolha antes de alterá-la.

---

## Template de ADR

```markdown
## ADR-XXX: Título curto da decisão
- **Status:** Proposta | Aceita | Substituída
- **Contexto:** Qual problema ou restrição motivou a decisão.
- **Decisão:** O que foi decidido de forma objetiva.
- **Consequências:** Benefícios, trade-offs e cuidados decorrentes.
```

---

## ADR-001: Busca customizada de CNPJ em vez dos addons fiscais completos da OCA

- **Status:** Aceita
- **Contexto:** Os módulos fiscais completos da localização brasileira (`l10n_br_fiscal` e afins) trazem alta complexidade tributária (CFOP, NCM, regimes fiscais de venda de mercadorias, emissão de NF-e) que não reflete a realidade operacional de uma Empresa Júnior de consultoria em marketing, além de exigirem manutenção pesada na migração para o Odoo 20.0.
- **Decisão:** Utilizar apenas a base mínima de localização (`l10n_br_base`, `l10n_br_coa`, `l10n_br_crm`, `l10n_br_zip`) e atender a consulta/preenchimento cadastral via busca customizada de CNPJ no módulo próprio.
- **Consequências:** Menor superfície de bugs, manutenção mais simples para a equipe de desenvolvimento e banco de dados mais enxuto. Caso a Nuvem Jr. passe a exigir emissão fiscal automatizada (NFS-e) no futuro, será necessário avaliar um módulo/serviço dedicado em nova ADR.

---

## ADR-002: Separação entre Propriedade (Nuvem Jr.) e Operação Técnica (Equipe de Desenvolvimento)

- **Status:** Aceita
- **Contexto:** A Diretoria Executiva da Nuvem Jr. muda anualmente e tem perfil majoritariamente não-técnico, enquanto o desenvolvimento e a sustentação do ERP são feitos por uma equipe de desenvolvimento externa. Sem regras claras, contas críticas acabam presas em e-mails pessoais ou exclusivamente sob controle de terceiros.
- **Decisão:** Adotar o modelo **Proprietário Não-Técnico + Operador Técnico**: todas as contas raiz (VPS, domínio, Cloudflare, organização GitHub, Google Shared Drive e usuário *Break-Glass* de Superadmin no Odoo) pertencem legalmente à Nuvem Jr. e ficam no cofre institucional; a equipe de desenvolvimento opera com acessos técnicos dedicados e rotacionáveis na transição anual.
- **Consequências:** Garante soberania institucional e continuidade entre gestões sem exigir conhecimento técnico avançado da Direx, ao custo de manter um checklist anual obrigatório de passagem de bastão e governança de chamados.

---

## ADR-003: Portal de documentação fora da VPS (MkDocs Material + Cloudflare Pages + Google OAuth)

- **Status:** Aceita
- **Contexto:** Se a documentação estivesse hospedada dentro da mesma VPS do Odoo, qualquer queda do servidor, erro de proxy ou manutenção de emergência deixaria a Direx sem acesso justamente aos guias de contingência (*O que fazer se o ERP cair*, inventário do cofre e fluxo de chamados). Além disso, o plano gratuito do Cloudflare Zero Trust (Access) limita a 50 usuários autenticados, teto que a Nuvem Jr. ultrapassaria em menos de um ano considerando membros, trainees, conselheiros e equipe técnica externa.
- **Decisão:** Publicar a documentação estática com **MkDocs Material** no **Cloudflare Pages** a partir da branch `main` do repositório, protegida por um middleware (`functions/_middleware.js`) com **Google OAuth 2.0 (PKCE)** direto contra o Google — sem depender da VPS do Odoo. Internos entram com `@nuvemjr.com.br` (`ALLOWED_DOMAINS`) e externos autorizados entram pela lista `ALLOWED_EMAILS`.
- **Consequências:** O portal continua no ar mesmo se a VPS cair, aceita usuários ilimitados sem custo extra e reaproveita o Login com Google que a EJ já usa. A revogação de internos acontece ao suspender a conta no Google Workspace; a de externos, ao remover o e-mail de `ALLOWED_EMAILS` no Cloudflare Pages (sessões ativas expiram em até 8 horas).

---

## ADR-004: Armazenamento nativo de anexos no `filestore` do Odoo (descarte do `nuvemjr_gdrive_documents`)

- **Status:** Aceita
- **Contexto:** A VPS de produção contará com 40 GB de armazenamento interno, enquanto a base atual do ERP é enxuta (~13 MB de banco PostgreSQL e ~4,16 MB de anexos históricos extraídos do Odoo Online). Manter um módulo customizado (`nuvemjr_gdrive_documents`) com API do Google Drive e Service Account adicionaria complexidade de desenvolvimento e manutenção entre gestões sem necessidade real de espaço.
- **Decisão:** Armazenar os anexos operacionais (NFs, contratos, boletos, comprovantes e propostas) diretamente no `filestore` nativo do Odoo (`ir.attachment`), manter arquivos pesados de mídia e Social Media fora do ERP (apenas linkados por URL nas tarefas/projetos) e utilizar o Google Shared Drive exclusivamente para backups diários *off-site*.
- **Consequências:** Elimina o desenvolvimento e a sustentação de um addon dedicado para documentos na API do Drive, reduzindo a superfície de bugs entre gestões. Exige manter retenção local curta de backups na VPS (ex.: 5 a 7 dias, preservando os 30 dias no Google Shared Drive) para evitar esgotamento dos 40 GB com cópias redundantes do `filestore`.

---

## ADR-005: Camada semântica (ontologia) em YAML tipado com Pydantic v2

- **Status:** Aceita
- **Contexto:** A Nuvem Jr. planeja expor consultas somente leitura do ERP via servidor MCP (e gerar um dicionário de dados e diagrama ER vivos no portal de documentação). Uma abordagem formal com **LinkML** traria metadados extras em `annotations:` sem tipagem nativa para conceitos específicos do Odoo (`odoo_model`, `odoo_field`, `default_domain`, `max_limit`), além de adicionar dependências pesadas (`linkml`, `rdflib`, `sqlalchemy`) ao CI e ao build do Cloudflare Pages e elevar a curva de aprendizado nas transições anuais de gestão.
- **Decisão:** Adotar **Plain YAML + Pydantic v2** (`ontology/manifest.yaml`, `ontology/domains/*.yaml` e `mcp_server/ontology.py`) como fonte única de verdade semântica do ERP, validada em CI contra um snapshot somente de metadados do Odoo 20.0 (`ontology/snapshots/odoo_schema.json`). A governança de acesso é explícita por subsets: `member_public` (todos os membros internos, incluindo Trainees), `effective_member` (membros efetivos; inclui `crm.lead`, `crm.stage`, `sale.order` e `survey.survey`) e `restricted_finance` (`contract.contract`, `sale.subscription`, `account.move`). Os modelos `hr.employee` (dados sensíveis de RH) e `hr.appraisal` (isolamento por avaliador/avaliado) ficam explicitamente fora da v1 sob chave compartilhada. A página `docs/arquitetura/modelo-dados.md` (diagrama ER Mermaid + dicionário PT-BR) é gerada por `scripts/generate_ontology_docs.py` e versionada no Git, mantendo `requirements-docs.txt` enxuto.
- **Consequências:** Baixa barreira de entrada para futuras equipes de desenvolvimento, validação forte dos campos específicos do Odoo, zero impacto no tempo de build do Cloudflare Pages e contrato explícito e revisável em PR sobre quais dados podem ser expostos a agentes de IA. Caso no futuro seja necessária exportação formal em RDF/OWL/JSON-LD, a estrutura YAML enxuta pode ser convertida mecanicamente para LinkML.

---

## ADR-005: Conector de Social Media via API do Buffer (`social_media_buffer`) em vez de OAuth direto da Meta

- **Status:** Aceita
- **Contexto:** Os conectores nativos da OCA (`social_media_instagram`, `social_media_linkedin`, etc.) exigem criação e manutenção de aplicativos em cada rede social, App Review na Meta, permissões avançadas e renovação periódica de tokens OAuth com Redirect URIs públicos — um custo operacional elevado para uma Empresa Júnior cuja gestão muda anualmente.
- **Decisão:** Construir e manter o módulo próprio [`custom_addons/social_media_buffer`](../modulos/social_media_buffer.md) (`AGPL-3`) sobre o `social_media_base`, integrando à **API GraphQL oficial do Buffer** (`https://api.buffer.com`) com **Personal API Key** e ao serviço de upload resumível **`tus`** (`https://uploads.buffer.com/uploads`, com fallback para URL pública assinada HMAC). Um único conector genérico atende todos os canais da organização (no plano gratuito do Buffer cabem até 3 canais, ex.: Instagram, LinkedIn e TikTok).
- **Consequências:** Elimina o App Review/OAuth direto da Meta e permite agendamento nativo direto na fila do Buffer (publicando mesmo se uma instância local do Odoo estiver desligada). Em contrapartida, exige manter contornos de compatibilidade com Odoo 20 e `oca_social` dentro de `custom_addons/social_media_buffer/` (sem editar `vendor/`), além de atualizar o total de **Seguidores** manualmente até que o objeto `Channel` da API do Buffer passe a expor `follower_count`.
