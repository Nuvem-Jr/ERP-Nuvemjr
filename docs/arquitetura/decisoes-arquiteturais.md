# Decisões Arquiteturais (ADRs)

Registramos aqui as decisões técnicas e de governança mais relevantes do **ERP Nuvem Jr.** usando o formato **ADR (Architecture Decision Record)** para que futuras gestões e a EJ parceira entendam o *porquê* de cada escolha antes de alterá-la.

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
- **Consequências:** Menor superfície de bugs, manutenção mais simples para a EJ parceira e banco de dados mais enxuto. Caso a Nuvem Jr. passe a exigir emissão fiscal automatizada (NFS-e) no futuro, será necessário avaliar um módulo/serviço dedicado em nova ADR.

---

## ADR-002: Separação entre Propriedade (Nuvem Jr.) e Operação Técnica (EJ Parceira)

- **Status:** Aceita
- **Contexto:** A Diretoria Executiva da Nuvem Jr. muda anualmente e tem perfil majoritariamente não-técnico, enquanto o desenvolvimento e a sustentação do ERP são feitos por uma EJ parceira. Sem regras claras, contas críticas acabam presas em e-mails pessoais ou exclusivamente sob controle de terceiros.
- **Decisão:** Adotar o modelo **Proprietário Não-Técnico + Operador Técnico**: todas as contas raiz (VPS, domínio, Cloudflare, organização GitHub, Google Shared Drive e usuário *Break-Glass* de Superadmin no Odoo) pertencem legalmente à Nuvem Jr. e ficam no cofre institucional; a EJ parceira opera com acessos técnicos dedicados e rotacionáveis na transição anual.
- **Consequências:** Garante soberania institucional e continuidade entre gestões sem exigir conhecimento técnico avançado da Direx, ao custo de manter um checklist anual obrigatório de passagem de bastão e governança de chamados.

---

## ADR-003: Portal de documentação fora da VPS (MkDocs Material + Cloudflare Pages)

- **Status:** Aceita
- **Contexto:** Se a documentação estivesse hospedada dentro da mesma VPS do Odoo, qualquer queda do servidor, erro de proxy ou manutenção de emergência deixaria a Direx sem acesso justamente aos guias de contingência (*O que fazer se o ERP cair*, inventário do cofre e fluxo de chamados).
- **Decisão:** Publicar a documentação estática com **MkDocs Material** no **Cloudflare Pages** a partir da branch `main` do repositório, protegida por **Cloudflare Access**.
- **Consequências:** O portal permanece disponível e independente da saúde da VPS, com deploy automático a cada commit na `main` e sem custo adicional de servidor. Exige apenas manter o controle de e-mails autorizados no Cloudflare Access.
