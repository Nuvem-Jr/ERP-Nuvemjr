# Estrutura do Repositório

O repositório centraliza toda a configuração como código do **ERP Nuvem Jr.**, separando módulos próprios, dependências de terceiros, scripts operacionais e documentação.

---

## Mapa de Pastas e Arquivos

```text
.
├── custom_addons/
│   ├── nuvemjr_marketing_agency/   # Módulo principal (diretorias, cargos, CRM, 7 templates de projeto,
│   │                               # catálogo de serviços, templates de proposta, contratos, DRE e fluxo [Exemplo])
│   ├── nuvemjr_horizonte/          # Módulo de visão estratégica e hierarquia de metas (OKRs/iniciativas)
│   └── social_media_buffer/        # Conector GraphQL/tus para Buffer (Instagram Feed/Reels/Stories, sync 30d e estatísticas)
├── ontology/
│   ├── manifest.yaml               # Manifesto da camada semântica (subsets de visibilidade e domínios)
│   ├── domains/*.yaml              # Entidades, aliases PT-BR, campos e filtros canônicos por domínio
│   ├── snapshots/odoo_schema.json  # Snapshot somente de metadados do Odoo 20.0 (validado em CI)
│   └── requirements.txt            # Dependências leves da ontologia (pydantic, pyyaml, httpx, pytest)
├── mcp_server/
│   └── ontology.py                 # Carregador/registro tipado Pydantic v2 (base para o futuro servidor MCP)
├── vendor/                         # Módulos externos (OCA e MuK) fixados para Odoo 20.0
├── scripts/
│   ├── export_odoo_schema.py       # Exporta metadados do Odoo (odoo-bin ou /json/2) para odoo_schema.json
│   ├── validate_ontology.py        # Valida drift da ontologia, subsets, links docs/ e frescor do ER
│   ├── generate_ontology_docs.py   # Gera docs/arquitetura/modelo-dados.md (Mermaid ER + dicionário PT-BR)
│   ├── *.sh                        # Operação na VPS Ubuntu (instalação/update, odoo.conf, Cloudflare Tunnel, backup)
│   └── *.ps1                       # Operação local no Windows (serviço, update, Cloudflare Tunnel)
├── tests/
│   └── test_ontology.py            # Testes unitários da ontologia, subsets, aliases e detector de drift
├── docs/                           # Fontes Markdown do portal de documentação (MkDocs Material)
├── mkdocs.yml                      # Configuração do portal MkDocs Material e árvore de navegação
├── requirements-docs.txt           # Dependências Python para gerar/servir a documentação
└── odoo.conf.example               # Modelo seguro de configuração do Odoo (sem senhas reais)
```

---

## Regra de `addons_path` (`odoo.conf.example`)

No Odoo, a diretiva `addons_path` define **todas** as pastas onde o servidor procura módulos instaláveis. Conforme o [modelo de configuração](https://github.com/Nuvem-Jr/ERP-Nuvemjr/blob/main/odoo.conf.example), o `addons_path` deve listar explicitamente, separados por vírgula:

1. A pasta padrão de addons do **Odoo 20.0** (`server/odoo/addons`);
2. `custom_addons/` (módulos da Nuvem Jr.);
3. **Cada subpasta específica dentro de `vendor/`** (ex.: `vendor/muk_web`, `vendor/oca_server_ux`, `vendor/oca_mis_builder`, `vendor/oca_contract`, `vendor/oca_l10n_brazil`, etc.), pois o Odoo não faz busca recursiva automática em subdiretórios.

Além disso, o modelo define `proxy_mode = True` (necessário para operar atrás do Cloudflare Tunnel/proxy reverso) e `list_db = False` (impede a listagem pública de bancos na tela de login).

---

## Por que segredos nunca entram no Git

Arquivos sensíveis — como o `odoo.conf` real, arquivos `.env` e credenciais JSON de **Service Account** (usadas para backups no Google Shared Drive) — **nunca devem ser versionados no Git**:

- Contêm senhas de banco (`db_password`), senha mestre do Odoo (`admin_passwd`), tokens do Cloudflare Tunnel e chaves privadas de API.
- Mesmo em repositórios privados, o histórico do Git replica segredos para todas as máquinas clonadas e dificulta a revogação em caso de troca de gestão ou saída de membros.
- Por isso, apenas `odoo.conf.example` (com placeholders como `CHANGE_ME`) é versionado, enquanto `odoo.conf` e arquivos locais ficam listados no `.gitignore`.
