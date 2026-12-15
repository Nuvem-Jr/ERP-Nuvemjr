# Guia operacional: Diretoria Comercial

Aqui está o passo a passo da rotina comercial da Nuvem Jr. no Odoo, da entrada do lead até o momento em que o contrato assinado vira projeto e passa para a equipe de execução.

!!! info "Primeiro contato com o Odoo?"
    Se você ainda não sabe navegar pelos menus, usar filtros, agendar atividades ou diferenciar **`Registrar Nota`** de **`Enviar Mensagem`** no Chatter, leia antes o guia [Primeiros passos no Odoo](primeiros-passos.md).

---

## 1. Visão geral, permissões e fluxo de venda

### O que a Diretoria Comercial acessa

Assessores e Gerentes vinculados à role **`Nuvem Jr. — Comercial`** têm acesso montado para tocar o funil e as propostas sem depender de outras áreas:

| Área ou aplicativo | Acesso | O que você faz lá |
| --- | --- | --- |
| **CRM** | Operacional (todas as oportunidades) | Cadastra leads, conduz o funil e registra o histórico das reuniões de diagnóstico. |
| **Vendas** | Operacional completo | Monta cotações com os templates, confere margem, gera PDF e confirma pedidos. |
| **Assinaturas** | Operacional completo | Acompanha contratos recorrentes (*Retainers Mensais*) de Social Media e Tráfego Pago. |
| **Contatos** | Operacional completo | Cria clientes e puxa dados da Receita com o botão `Consultar CNPJ`. |
| **Projetos** | Usuário | Abre projetos criados pelas vendas para fazer a passagem de bastão. |
| **Financeiro / Contabilidade** | **Somente leitura** | Confere se um cliente já teve faturas emitidas ou pagas, sem poder criar nem editar. |
| **Planejamento Estratégico** | Contribuidor | Atualiza os KPIs comerciais no Portal Horizonte. |
| **Avaliações** | Pessoal | Preenche suas próprias avaliações e 1:1s. |

!!! warning "O que fica com outras áreas ou com a Diretoria Executiva"
    - **Emitir faturas, boletos e cobrança Pix:** tarefa exclusiva do Administrativo-Financeiro (Adm-Fin).
    - **Alterar o catálogo de serviços, preços-base ou modelos de proposta:** só a Diretoria Executiva faz (ou mediante alinhamento com Adm-Fin e Direx).

### Fluxo completo de vendas

```mermaid
flowchart LR
    A["Lead no CRM"] --> B["Qualificação e Diagnóstico"]
    B --> C["Nova Cotação (Vendas)"]
    C --> D["Envio da Proposta (PDF / Portal)"]
    D --> E{"Cliente aprovou?"}
    E -- "Não" --> F["Marcar como Perdida (Motivo)"]
    E -- "Sim (Contrato assinado)" --> G["Confirmar Pedido de Venda"]
    G --> H["Projeto criado (Projetos)"]
    G --> I["Assinatura / Retainer (se recorrente)"]
    G --> J["Fatura em Rascunho (Adm-Fin)"]
    H --> K["Passagem de Bastão (Kick-off)"]
```

---

## 2. Prospecção e funil no CRM

### Acessando o funil

Abra **`CRM`** no menu de aplicativos. A tela já cai em **`CRM > Vendas > Meu Funil`** (ou acesse **`CRM > Funil`**).

<!-- TODO: print do quadro Kanban do Funil do CRM -->

### Cadastrando uma nova oportunidade

Clique em **`Novo`** no topo da tela ou no `+` da primeira coluna do Kanban. Preencha o básico de forma legível para qualquer pessoa da diretoria bater o olho e entender:

- **Oportunidade:** use um padrão direto, como `[Nome da Empresa] — Gestão de Redes Sociais` (ou `[Nome da Empresa] — Branding`).
- **Cliente / Contato:** selecione um contato já existente ou crie na hora.
- **Receita Esperada:** valor estimado do projeto ou do pacote fechado.
- **E-mail** e **Telefone / WhatsApp** do decisor.

Clique em **`Adicionar`** e abra o cartão criado para preencher o resto.

### Preenchimento automático com `Consultar CNPJ`

Em vez de copiar endereço e razão social na mão, use a busca de CNPJ embutida tanto na ficha da oportunidade (**`CRM`**) quanto em **`Contatos`**:

1. Digite os 14 dígitos do CNPJ no campo **`CNPJ / CPF`**.
2. Clique em **`Consultar CNPJ`**, logo ao lado.
3. O sistema consulta a BrasilAPI (e tenta a ReceitaWS automaticamente se a primeira falhar). Ele preenche Razão Social, Nome Fantasia (se o nome estiver vazio), endereço completo com CEP/cidade/UF, telefone e e-mail, e ainda deixa uma nota no Chatter com a **Situação Cadastral** da empresa.

<!-- TODO: print da ficha do CRM destacando o campo CNPJ / CPF e o botão Consultar CNPJ -->

!!! tip "Consulte o CNPJ antes da proposta"
    Rode o **`Consultar CNPJ`** assim que qualificar o lead. Quando o contrato fechar, o Adm-Fin já encontra a razão social e o endereço certinhos na hora de faturar.

### Tags oficiais do CRM

Na ficha da oportunidade, marque a tag (ou tags) correspondente ao serviço conversado:

- `Gestão de Redes Sociais`
- `Tráfego Pago (Ads)`
- `Cobertura Real Time`
- `Gestão de Eventos`
- `Branding & Identidade Visual`
- `Design Gráfico Avulso`
- `Capacitação Foto e Vídeo`
- `Indicação MEJ / FEJERS`

### Diagnóstico e follow-up

Depois de cada reunião ou ligação, escreva o resumo no Chatter usando **`Registrar Nota`** (lembrando: nunca use `Enviar Mensagem` para anotações internas, senão o cliente recebe por e-mail). Anexe briefings ou referências pelo ícone de clipe.

Antes de fechar a aba do lead, agende o próximo passo em **`Atividades`** (ex.: enviar proposta até sexta, cobrar retorno na terça). Oportunidade aberta sem atividade agendada costuma esfriar e sumir no meio da semana.

### Marcando uma oportunidade como perdida

Se a venda não avançar, abra o cartão e clique em **`Perdido`** no topo. Escolha um dos 5 motivos cadastrados no ERP:

- `Orçamento / Preço`
- `Sem Fit de Escopo`
- `Concorrência`
- `Sem Retorno do Lead`
- `Projeto Adiado`

Se der, deixe uma linha no Chatter explicando o motivo real (por exemplo, se fechou com outra agência por preço ou prazo). Isso ajuda muito na revisão comercial do semestre.

---

## 3. Propostas e orçamentos em Vendas

### Gerando uma cotação a partir do CRM

Dentro da oportunidade no **`CRM`**, clique em **`Nova Cotação`** no canto superior esquerdo. Fazer por ali liga a proposta ao cartão do funil sozinho. Se precisar montar um orçamento avulso sem lead prévio, vá por **`Vendas > Pedidos > Cotações > Novo`**.

### Templates de proposta e catálogo de serviços

No formulário da cotação, escolha um **`Modelo de Cotação`**. O Odoo já traz o prazo de validade, o texto base de escopo e o produto oficial correspondente:

| Código | Serviço oficial | Categoria | Template de proposta (`Modelo de Cotação`) | Validade | Preço-base de ref.* | Cobrança / entrega |
| --- | --- | --- | --- | --- | --- | --- |
| `NJR-SOCIAL` | Gestão de Redes Sociais (Mensal) | Retainers Mensais | `Proposta — Gestão de Redes Sociais (Retainer)` | 15 dias | R\$ 1.200,00 | Pedido + Assinatura (`Retainer Mensal`) |
| `NJR-ADS` | Gestão de Tráfego Pago (Mensal) | Retainers Mensais | `Proposta — Gestão de Tráfego Pago (Retainer)` | 15 dias | R\$ 1.000,00 | Pedido + Assinatura (`Retainer Mensal`) |
| `NJR-REALTIME` | Cobertura Real Time | Projetos (Escopo Fechado) | `Proposta — Cobertura Real Time` | 15 dias | R\$ 950,00 | Projeto escopo fechado |
| `NJR-EVENTO` | Gestão de Eventos | Capacitações & Eventos | `Proposta — Gestão de Eventos` | 20 dias | R\$ 2.800,00 | Projeto escopo fechado |
| `NJR-BRAND` | Branding e Identidade Visual | Projetos (Escopo Fechado) | `Proposta — Branding e Identidade Visual` | 20 dias | R\$ 2.400,00 | Projeto escopo fechado |
| `NJR-DESIGN` | Design Gráfico Avulso | Demandas Avulsas / Horas | `Proposta — Design Gráfico Avulso (Pacote 10h)` | 15 dias | R\$ 85,00 / h | Faturado por horas apontadas |
| `NJR-CAPFV` | Capacitação de Foto e Vídeo | Capacitações & Eventos | `Proposta — Capacitação de Foto e Vídeo` | 15 dias | R\$ 1.600,00 | Projeto escopo fechado |

*\*Os preços da tabela são apenas os valores-base cadastrados no catálogo. Ajuste na cotação conforme a precificação negociada e aprovada na diretoria.*

### Condições de pagamento, margem e PDF

1. Em **Condições de Pagamento**, escolha o formato combinado: `50% Entrada + 50% na Entrega` (50% no dia 0 e 50% em 30 dias), `3x Parcelas (30/60/90 dias)` (33,34% / 33,33% / 33,33%) ou `Mensalidade Retainer (10 dias)` (vencimento em 10 dias).
2. Confira o campo **Margem** na aba **`Linhas do Pedido`** para checar se o valor fechado cobre custos diretos e horas previstas dentro do padrão da EJ.
3. Revise o texto de escopo e a aba **`Construtor de PDF`** para personalizar a apresentação da proposta.
4. Clique em **`Visualizar`** para conferir como o cliente vai enxergar o link no portal e use **`Enviar por E-mail`** quando estiver pronto para disparar o PDF.

<!-- TODO: print da tela de Cotação mostrando Modelo de Cotação, Condições de Pagamento e Construtor de PDF -->

---

## 4. Fechamento, retainers e limite com o Adm-Fin

### Confirmando o pedido de venda

Só confirme o pedido depois que o cliente aprovar a proposta **e assinar o contrato**:

1. Anexe o contrato assinado no Chatter da cotação usando o ícone de clipe.
2. Clique em **`Confirmar`** no topo da cotação. Ela vira um **Pedido de Venda**.
3. Volte na oportunidade do **`CRM`** e mova o cartão para **`Ganho`** (ou clique no botão **`Ganho`**).

### O que o ERP cria automaticamente

Ao confirmar um pedido com qualquer um dos 7 serviços `NJR-*`, o Odoo dispara duas automações:

- **Criação do projeto:** nasce um projeto novo já montado com as tarefas e horas-base do template daquele serviço. Um botão **`Projetos`** aparece no topo do Pedido de Venda para você abrir direto.
- **Assinatura / Retainer (para `NJR-SOCIAL` e `NJR-ADS`):** o sistema vincula a recorrência usando um dos 3 modelos de assinatura cadastrados na Nuvem Jr.:
  - `Retainer Mensal (Contínuo)` (`RET`), sem data de término;
  - `Retainer Mensal — Ciclo Trimestral (3 meses)` (`RET3`), com 3 mensalidades;
  - `Retainer Mensal — Ciclo Semestral (6 meses)` (`RET6`), com 6 mensalidades.

!!! warning "Onde termina Comercial e começa o Adm-Fin"
    Todas as assinaturas e retainers da Nuvem Jr. nascem com faturamento em modo **Rascunho**.
    
    O time Comercial **não** emite nota, não confirma fatura e não gera cobrança Pix. Assim que confirmar o Pedido de Venda e anexar o contrato assinado, deixe uma nota interna (`Registrar Nota`) marcando o responsável do **`@Adm-Fin`** para que eles confiram as parcelas ou o retainer e façam a cobrança.

---

## 5. Passagem de bastão para Projetos

Antes de entregar o cliente para a Diretoria de Projetos começar a produção, confira estes quatro pontos:

- [ ] Cadastro do cliente completo no ERP (CNPJ consultado via `Consultar CNPJ`, razão social, endereço e contato do decisor).
- [ ] Proposta final e contrato assinado anexados no Chatter do Pedido de Venda.
- [ ] Briefing escrito no Projeto: entre pelo botão **`Projetos`** no topo do Pedido de Venda, clique em **`Registrar Nota`** e anote objetivo do cliente, escopo exato, o que ficou **fora** do combinado (como verba de tráfego pago ou limite de revisões), prazos críticos e canal preferido de contato.
- [ ] Na mesma nota interna do projeto, marque com `@` o Gerente ou Diretor de Projetos avisando que pode puxar o **Kick-off**.

A partir daí, o fluxo segue no [Guia operacional: Diretoria de Projetos](guia-projetos.md).

---

## 6. Metas e OKRs no Portal Horizonte

Toda semana (ou antes da reunião da diretoria), atualize os números comerciais em **`Planejamento Estratégico > Check-ins (KPIs)`** (ou por **`Planejamento Estratégico > OKRs`**). Abra os KPIs ligados a Comercial (faturamento fechado, propostas enviadas, taxa de conversão), clique em **`Check-in`**, lance o valor atualizado e escreva uma linha rápida explicando o cenário da semana.

---

## 7. Checklists de rotina

### Rotina diária (10 a 15 min)

- [ ] Abrir o relógio de **Atividades** no topo direito e matar os follow-ups do dia.
- [ ] Conferir leads novos no **`CRM`**, atribuir responsável e colocar a tag certa.
- [ ] Atualizar colunas de quem avançou no funil e registrar notas das reuniões feitas.

### Rotina semanal

- [ ] Cobrar retorno de cotações paradas há mais de 7 dias.
- [ ] Encerrar leads sem fit ou sem resposta com **`Perdido`** e o motivo certo.
- [ ] Checar se toda venda confirmada da semana já teve passagem de bastão para **Projetos** e aviso no Chatter para o **Adm-Fin**.
- [ ] Atualizar os **Check-ins (KPIs)** em **`Planejamento Estratégico`**.

---

## 8. Dúvidas frequentes e problemas comuns

??? question "Cliquei em 'Consultar CNPJ' e deu erro"
    Confira três coisas antes de tentar de novo:
    
    1. Veja se o CNPJ tem exatamente 14 dígitos válidos.
    2. BrasilAPI e ReceitaWS saem do ar às vezes por instabilidade externa; espere alguns segundos e clique de novo.
    3. Se o cliente for pessoa física (CPF), preencha os campos na mão, porque a consulta só funciona para CNPJ.

??? question "Confirmei o Pedido de Venda, mas não acho o Projeto criado"
    Abra o Pedido de Venda confirmado e procure o botão **`Projetos`** no topo direito da ficha.
    
    Se ele não estiver lá, provavelmente foi usado um produto avulso em vez de um dos 7 serviços oficiais (`NJR-*`). Produtos sem vínculo de template não criam projeto sozinhos.

??? question "Não consigo editar ou confirmar uma fatura no Financeiro"
    Normal. A role **`Nuvem Jr. — Comercial`** dá acesso somente de leitura ao Financeiro para consultar pagamentos e histórico. Quem cria, ajusta e envia faturas é o **Adm-Fin**.

??? question "O cliente pediu mudança de escopo depois que o pedido já foi confirmado"
    Não apague nem sobrescreva o pedido original. Alinhe com o Gerente/Diretor de Projetos e com o Adm-Fin se o ajuste vai entrar como aditivo (novo pedido complementar) ou alteração contratual antes de mexer nas entregas.
