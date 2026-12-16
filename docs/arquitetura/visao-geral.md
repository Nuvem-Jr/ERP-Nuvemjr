# Visão Geral da Arquitetura

O **ERP Nuvem Jr.** é construído como **configuração como código** sobre o **Odoo 20.0 Community** com banco de dados **PostgreSQL**, exposto de forma segura via **Cloudflare Tunnel + Cloudflare Access** em uma VPS Ubuntu que também hospeda o site institucional (mantendo os serviços isolados entre si) e com rotina diária de backups para o **Google Shared Drive**.

---

## Stack Principal

| Camada | Tecnologia / Serviço | Papel na Arquitetura |
| --- | --- | --- |
| **Aplicação ERP** | Odoo 20.0 Community | Núcleo do ERP (CRM, Projetos, Vendas, Contratos, Financeiro, RH, OKRs e módulos customizados da Nuvem Jr.). |
| **Banco de Dados** | PostgreSQL | Persistência relacional dos dados do ERP. |
| **Rede, Proxy e Acesso** | Cloudflare Tunnel (`cloudflared`) + Cloudflare Access | Expõe o Odoo (`proxy_mode = True`) sem abrir portas diretas de banco/aplicação na internet e aplica autenticação na borda quando necessário. |
| **Hospedagem** | VPS Ubuntu (compartilhada com site institucional) | Executa o serviço do Odoo de forma isolada do site institucional. |
| **Backups** | Google Shared Drive | Armazenamento externo dos backups diários do banco e `filestore` na conta institucional da Nuvem Jr. |
| **Documentação** | MkDocs Material + Cloudflare Pages | Portal técnico e de governança hospedado fora da VPS. |

---

## Fluxo de Arquitetura

```mermaid
flowchart LR
    U["Usuários\n(Nuvem Jr. / Equipe de Desenvolvimento)"] --> CF["Cloudflare Access & Tunnel\n(Borda + Túnel Seguro)"]
    CF --> VPS["VPS Ubuntu\n(ERP isolado do site institucional)"]
    VPS --> ODOO["Odoo 20.0 + PostgreSQL"]
    ODOO -->|"Backup diário"| GDRIVE["Google Shared Drive\n(Conta Nuvem Jr.)"]
```

---

## Domínios: Temporário vs. Definitivo

!!! note "Transição de domínios"
    - **Domínio temporário atual (`*.vitorkunz.com.br`):** utilizado durante a fase de implantação e validação (`erp.vitorkunz.com.br` para produção na VPS, `erp1.vitorkunz.com.br` para ambiente local Windows e `docs.vitorkunz.com.br` para este portal).
    - **Domínio definitivo (`*.nuvemjr.com.br`):** após a validação final com a Diretoria, os apontamentos e políticas do Cloudflare Tunnel/Access/Pages serão migrados para o domínio institucional da Nuvem Jr.
