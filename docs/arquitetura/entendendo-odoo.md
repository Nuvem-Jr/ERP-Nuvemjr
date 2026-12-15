# Entendendo o Odoo e a OCA

Se esta é a sua primeira vez mexendo com Odoo, calma: a curva inicial parece estranha para quem vem de React, Django ou Node, mas as peças se encaixam rápido. Este guia resume como o sistema funciona por baixo dos panos e o que você precisa saber antes de abrir o primeiro PR no ERP da Nuvem Jr.

---

## 1. O que é o Odoo (e Community vs. Enterprise)

O Odoo é um framework open-source em Python e JavaScript feito para construir aplicações de gestão. CRM, Projetos, Vendas, Financeiro, RH e Contratos não são sistemas separados; são módulos rodando sobre o mesmo núcleo.

Ele existe em duas edições:

| Edição | Licença | Na prática |
| --- | --- | --- |
| Odoo Community | Gratuita e open-source (LGPLv3) | Traz o framework completo e os apps básicos (CRM, Projetos, Vendas, Contabilidade simples, RH). É a edição usada no ERP Nuvem Jr. |
| Odoo Enterprise | Paga por usuário/mês (proprietária) | Soma módulos fechados mantidos pela Odoo S.A., como Studio, Assinaturas oficiais, contabilidade avançada e tema visual próprio. |

!!! info "Versão do projeto"
    Rodamos **Odoo 20.0 Community**. Para suprir o que só existe no Enterprise sem pagar licença por usuário, combinamos o core com módulos da [OCA (Odoo Community Association)](https://odoo-community.org/) e com os módulos próprios da Nuvem Jr. em `custom_addons/`.

---

## 2. Arquitetura em 3 camadas

```mermaid
flowchart TD
    FE["Frontend / Cliente Web\nOWL (JS reativo) + QWeb (templates XML e PDF)"]
    BE["Backend / Servidor Odoo\nPython + ORM próprio"]
    DB["Banco de Dados\nPostgreSQL (dados de negócio + metadados)"]
    FS["Filestore\nAnexos, imagens e PDFs em disco"]

    FE <-->|"Requisições HTTP / RPC"| BE
    BE <-->|"SQL gerado automaticamente"| DB
    BE <-->|"Leitura e gravação"| FS
```

A primeira coisa que costuma causar estranhamento no Odoo é o que vai para o banco de dados. O PostgreSQL guarda os dados do negócio (clientes, faturas, tarefas) e também os metadados do próprio sistema: definições de telas, menus, permissões e parâmetros. Já os arquivos pesados, como PDFs, fotos e anexos, ficam no disco dentro do diretório chamado Filestore (`data_dir`), apenas referenciados no banco.

No backend, o servidor em Python conversa com o PostgreSQL através do [ORM do Odoo](https://www.odoo.com/documentation/latest/developer/reference/backend/orm.html). Se você já usou Django ORM ou Prisma, vai se sentir em casa: cada classe Python mapeia uma tabela, com campos tipados e relacionamentos (`Many2one`, `One2many`, `Many2many`). A diferença é que você não escreve migrations SQL na mão para mudanças simples; ao atualizar o módulo, o Odoo cria e ajusta as colunas sozinho.

No navegador, a interface roda em cima do [OWL (Odoo Web Library)](https://github.com/odoo/owl), um framework JavaScript reativo baseado em componentes, bem próximo da lógica de React e Vue. Para montar as [views de tela](https://www.odoo.com/documentation/latest/developer/reference/backend/views.html) e gerar relatórios em PDF (propostas, contratos, faturas), o Odoo usa o QWeb, seu motor de templates em XML.

---

## 3. Linguagens e tecnologias do projeto

| Tecnologia | Onde entra | Exemplos no dia a dia |
| --- | --- | --- |
| Python | Modelos do [ORM](https://www.odoo.com/documentation/latest/developer/reference/backend/orm.html), regras de negócio, campos computados, controllers e wizards. | Validar um CNPJ, calcular progresso de OKR ou criar um projeto automaticamente quando uma venda é fechada. |
| XML | [Views (telas)](https://www.odoo.com/documentation/latest/developer/reference/backend/views.html), menus, ações, record rules, relatórios QWeb e dados iniciais. | Adicionar uma aba no cadastro do cliente, mudar colunas de uma lista ou cadastrar etapas do CRM. |
| JavaScript / [OWL](https://github.com/odoo/owl) | Componentes interativos, widgets customizados e telas dinâmicas no frontend. | Construir um widget próprio ou um painel interativo fora do padrão de formulário/lista. |
| SCSS | Estilos e ajustes visuais do tema. | Ajustar paleta de cores, tipografia ou layout de relatórios. |
| CSV | Permissões de acesso por modelo e grupo (`security/ir.model.access.csv`). | Liberar leitura, criação, edição ou exclusão de um modelo novo para cada diretoria. |

---

## 4. O que são módulos (addons) e como eles se organizam

No Odoo, tudo é módulo. Tanto o CRM que já vem de fábrica quanto uma pequena alteração de campo da Nuvem Jr. vivem dentro de pastas com a mesma estrutura:

```text
meu_modulo_nuvemjr/
├── __init__.py                  # Importa os pacotes Python (models, wizards etc.)
├── __manifest__.py              # Nome, versão, dependências ('depends') e lista de XML/CSV/assets
├── models/                      # Classes Python que criam ou estendem modelos no ORM
│   ├── __init__.py
│   └── meu_modelo.py
├── views/                       # XML de formulários, listas, kanbans, menus e ações
│   └── meu_modelo_views.xml
├── security/                    # Controle de acesso
│   ├── ir.model.access.csv      # Permissões CRUD por modelo e grupo
│   └── security.xml             # Grupos de usuários e record rules (quando houver)
├── data/                        # Dados iniciais carregados na instalação (etapas, categorias, templates)
│   └── dados_iniciais.xml
└── static/                      # Arquivos do frontend (JS/OWL, SCSS, ícones e imagens)
    ├── description/icon.png
    └── src/
```

Um detalhe que derruba muita gente no começo: a lista `'data'` dentro do `__manifest__.py` é carregada de cima para baixo. Se um menu aponta para uma ação que só foi declarada no arquivo de baixo, o Odoo falha na instalação. Por isso, arquivos de `security/` e definições de ações vêm antes das views e dos menus.

---

## 5. A regra de ouro: herança (nunca edite o core nem `vendor/`)

No Odoo, você não altera um arquivo do core para colocar um campo novo ou mudar uma tela. Você estende o que já existe usando herança, dentro do seu próprio módulo em `custom_addons/`. Assim, o código original continua intacto e futuras atualizações não apagam o seu trabalho.

### Herança de modelo em Python (`_inherit`)

Para adicionar um campo ao cadastro de contatos (`res.partner`), declaramos `_inherit` apontando para o modelo original (mais detalhes na [referência da ORM API](https://www.odoo.com/documentation/latest/developer/reference/backend/orm.html)):

```python
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    nuvemjr_segmento = fields.Char(string="Segmento de Mercado")
```

Na próxima atualização do módulo, o Odoo cria a coluna `nuvemjr_segmento` na tabela `res_partner` do PostgreSQL.

### Herança de view em XML (`inherit_id` + `xpath`)

O campo já existe no banco, mas ainda não aparece na tela. Para mostrar o campo no formulário de contatos, herdamos a view original com `inherit_id` e dizemos com `xpath` onde encaixá-lo (veja a [referência de Views](https://www.odoo.com/documentation/latest/developer/reference/backend/views.html)):

```xml
<record id="view_partner_form_nuvemjr" model="ir.ui.view">
    <field name="name">res.partner.form.nuvemjr</field>
    <field name="model">res.partner</field>
    <field name="inherit_id" ref="base.view_partner_form"/>
    <field name="arch" type="xml">
        <xpath expr="//field[@name='vat']" position="after">
            <field name="nuvemjr_segmento"/>
        </xpath>
    </field>
</record>
```

!!! danger "Nunca viole estas regras"
    - **Nunca altere tabelas ou colunas na mão no PostgreSQL** (`ALTER TABLE`, `DROP` etc.). O ORM do Odoo controla o schema a partir das classes Python.
    - **Nunca edite arquivos do core do Odoo nem nada dentro de `vendor/`.** Qualquer atualização vai sobrescrever a mudança ou quebrar o ambiente.
    - **Toda customização da Nuvem Jr. fica em `custom_addons/`**, via herança de modelos, views e assets.

---

## 6. O que é a OCA (Odoo Community Association)?

A [OCA](https://odoo-community.org/) é uma organização sem fins lucrativos que reúne desenvolvedores e empresas do mundo inteiro para manter milhares de módulos open-source no [GitHub](https://github.com/OCA), com revisão de código, testes automatizados e padrões rígidos de qualidade.

É a OCA que permite usar o Odoo Community em produção sem precisar pagar licença Enterprise. No ERP Nuvem Jr., dependemos de módulos da OCA para contratos recorrentes e assinaturas (`OCA/contract`), DRE e relatórios financeiros (`OCA/mis-builder` e `OCA/account-financial-reporting`), avaliação de desempenho em RH (`OCA/hr`) e localização brasileira ([`OCA/l10n-brazil`](https://github.com/OCA/l10n-brazil), com base cadastral, plano de contas e busca de CEP).

Esses repositórios ficam separados e travados em revisões específicas dentro de `vendor/`. Antes de mexer ou atualizar qualquer coisa ali, confira a lista exata de branches e PRs em [Dependências OCA & MuK](dependencias-oca.md).

---

## 7. Sobrevivência no dia a dia

### Quando reiniciar o servidor vs. quando atualizar o módulo (`-u`)

Todo mundo que começa no Odoo passa pela mesma cena: altera um arquivo, dá F5 no navegador e nada muda. Isso acontece porque o Python fica em memória e o XML fica salvo no PostgreSQL. Saber qual ação rodar poupa muito tempo:

| O que mudou | Reiniciar o Odoo? | Rodar `-u nome_do_modulo`? |
| --- | --- | --- |
| Só lógica Python (métodos, validações, controllers) | Sim | Não |
| Novos campos ou mudança de tipo em modelos Python | Sim | Sim (atualiza colunas no PostgreSQL) |
| Qualquer arquivo XML (views, menus, ações, relatórios, data) | Sim | Sim (recarrega metadados no banco) |
| `security/ir.model.access.csv` ou `__manifest__.py` | Sim | Sim |
| Assets JS/OWL ou SCSS | Sim (ou recarregar assets no debug) | Sim, se alterou o `__manifest__.py` |

### Modo desenvolvedor (`?debug=1`)

Coloque `?debug=1` na URL (ex.: `http://localhost:8069/odoo?debug=1`) ou ative em **Configurações → Ativar o modo de desenvolvedor**.

Com ele ligado, passar o mouse por cima de qualquer campo revela o nome técnico do campo e do modelo. Também aparece o ícone de besouro na barra superior, onde você pode abrir o XML da view atual para achar o `inherit_id` e o `xpath` sem ficar adivinhando, além de liberar os menus técnicos de modelos, ações, sequências e grupos de segurança.

### A armadilha do `noupdate="1"`

Em arquivos XML de `data/`, você vai encontrar blocos assim:

```xml
<odoo noupdate="1">
    <!-- registros criados apenas na 1ª instalação -->
</odoo>
```

Tudo que está dentro de `noupdate="1"` só entra no banco na primeira instalação do módulo. Rodar `-u nome_do_modulo` **não sobrescreve** esses registros. O Odoo faz isso de propósito para não apagar edições que a Diretoria já fez pela interface (como templates de proposta ou etapas personalizadas). Se você alterou um XML em `data/`, rodou `-u` e nada mudou no ERP, confira se o arquivo tem `noupdate="1"` antes de suspeitar de bug.

---

## 8. Links oficiais e trilha de estudo

!!! note "Atenção à versão na documentação oficial"
    Os links da Odoo abaixo apontam para `/latest/`. Use o seletor de versão no topo do site oficial para mudar para **`20.0`** sempre que precisar conferir o comportamento exato da nossa versão.

| Recurso | Quando consultar | Link |
| --- | --- | --- |
| Documentação oficial do Odoo (Desenvolvedores) | Referência geral de arquitetura, guias e APIs. | [odoo.com/documentation/latest/developer.html](https://www.odoo.com/documentation/latest/developer.html) |
| Tutoriais oficiais (Server Framework 101 e OWL) | Melhor ponto de partida prático para quem nunca mexeu com Odoo. | [odoo.com/documentation/latest/developer/tutorials.html](https://www.odoo.com/documentation/latest/developer/tutorials.html) |
| Referência da ORM API (Python) | Campos, decorators (`@api.depends`, `@api.constrains`), recordsets e herança. | [odoo.com/documentation/latest/developer/reference/backend/orm.html](https://www.odoo.com/documentation/latest/developer/reference/backend/orm.html) |
| Referência de Views e QWeb (XML) | Formulários, listas, kanbans, herança com `xpath` e relatórios PDF. | [odoo.com/documentation/latest/developer/reference/backend/views.html](https://www.odoo.com/documentation/latest/developer/reference/backend/views.html) |
| Framework OWL (GitHub e docs) | Código-fonte e documentação oficial do framework frontend do Odoo. | [github.com/odoo/owl](https://github.com/odoo/owl) |
| Código-fonte oficial Odoo Community | Ler como os módulos nativos resolvem problemas reais (ótima fonte de referência). | [github.com/odoo/odoo](https://github.com/odoo/odoo) |
| Portal oficial da OCA | Governança, projetos e catálogo de módulos comunitários. | [odoo-community.org](https://odoo-community.org/) |
| Repositórios da OCA no GitHub | Consultar módulos, issues e PRs de migração para a 20.0. | [github.com/OCA](https://github.com/OCA) |
| Localização brasileira da OCA (`l10n-brazil`) | Código dos módulos brasileiros usados em `vendor/oca_l10n_brazil`. | [github.com/OCA/l10n-brazil](https://github.com/OCA/l10n-brazil) |
| Boas práticas e contribuição da OCA | Padrões de código, linters e convenções usados pela comunidade. | [github.com/OCA/maintainer-tools](https://github.com/OCA/maintainer-tools) |
