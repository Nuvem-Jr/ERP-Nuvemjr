# Roteiro de testes e familiarização com a Diretoria

Este roteiro serve para rodar uma sessão prática com os diretores da Nuvem Jr. A ideia é dupla: validar se os fluxos do Odoo estão redondos antes da virada oficial e fazer todo mundo mexer na ferramenta sem depender de explicação teórica longa, sempre comparando com o que já fazíamos no ClickUp.

!!! warning "Antes de começar"
    Usem apenas cadastros fictícios com `[TESTE]` no nome (tipo `[TESTE] Padaria Central`). Não usem `Enviar Mensagem` em cards com e-mails reais de clientes durante a dinâmica.

---

## Preparação (antes da reunião)

- [ ] Confirmar que o ambiente de testes está no ar e com backup recente salvo.
- [ ] Conferir se cada diretor está com o usuário ativo e com o Departamento e Cargo certos em *Funcionários*.
- [ ] Deixar aberto ou enviar antes o [De-para: ClickUp para o Odoo](comparativo-clickup-odoo.md).
- [ ] Combinar onde vocês vão anotar o que travou, o que ficou confuso e o que fez falta do ClickUp.

---

## Bloco 1: aquecimento geral (15 a 20 min)

Todo mundo faz junto. É a parte para perder o medo da tela e pegar os atalhos que valem para qualquer diretoria.

### 1.1 Login, tema e navegação básica
No ClickUp você navegava pela barra lateral de Spaces e listas. No Odoo, você troca de área pelo menu de aplicativos no canto superior esquerdo:

- [ ] Entre com seu usuário e senha.
- [ ] No canto superior direito, clique no ícone de lua/sol para testar o modo escuro/claro e abra `Preferências` para conferir seu perfil.
- [ ] Clique no ícone de grade no canto superior esquerdo, abra *Projetos*, entre em qualquer registro e volte usando os *breadcrumbs* (o caminho que aparece no topo da tela).

Reparem se todos conseguem entrar sem erro e se os menus esperados aparecem.

### 1.2 Visões, filtros e favoritos
No ClickUp vocês alternavam entre *Board*, *List* e *Calendar* e salvavam *Views*.

- [ ] Em *Projetos*, troque entre a visão Kanban e a visão Lista no canto superior direito.
- [ ] Na barra de busca, abra a setinha, aplique um filtro (como `Meus Projetos` ou `Em Andamento`) e teste `Agrupar por`.
- [ ] Vá em `Favoritos > Salvar pesquisa atual` e salve uma visão sua.

Vale testar também tirar os filtros que vêm ligados por padrão, porque esse é o motivo número um de alguém achar que um card "sumiu".

### 1.3 Chatter, @menção e atividades
No ClickUp, comentar numa task era sempre interno. Aqui precisa de atenção redobrada.

- [ ] Abra uma tarefa de teste qualquer e clique em `Registrar Nota` (nunca `Enviar Mensagem`).
- [ ] Digite `@` e marque outro diretor que está aqui.
- [ ] Anexe um arquivo qualquer pelo ícone de clipe.
- [ ] Clique em `Atividades`, agende um `A Fazer` para hoje e confira se ele apareceu no ícone de relógio lá no topo direito.
- [ ] Quem foi marcado abre o app *Discuss* e clica na notificação para cair direto no card.

O ponto aqui é garantir que ninguém confunda `Registrar Nota` (interno) com `Enviar Mensagem` (e-mail real para o cliente).

### 1.4 Portal Horizonte (OKRs e check-in de KPI)
Centraliza os OKRs, KPIs e os valores da Nuvem Jr. dentro do próprio ERP, sem precisar espalhar isso em planilhas ou docs soltos.

- [ ] Abra `Planejamento Estratégico > OKRs` e navegue pela árvore da gestão.
- [ ] Entre em `Planejamento Estratégico > Check-ins (KPIs)` e simule a atualização de um indicador da sua área.

Vejam se a árvore de OKRs bate com o que a Direx acompanha hoje e se atualizar KPI ali está prático.

---

## Bloco 2: missões por diretoria (30 a 40 min)

Cada diretor (ou dupla) roda o fluxo da própria área e mostra rápido para o resto da mesa como os dados passam de um setor para o outro.

### Comercial (`CRM` -> `Vendas` -> `Assinaturas`)
No ClickUp isso ficava numa lista de funil cheia de campo manual. Aqui *CRM* e *Vendas* já empurram o pedido direto para *Projetos* e *Financeiro*.

- [ ] Em `CRM > Funil`, crie a oportunidade `[TESTE] Diagnóstico Agência X`, coloque um valor estimado e arraste entre as colunas.
- [ ] Na ficha do cliente em *Contatos* (ou direto pelo lead), teste o botão `Consultar CNPJ` e confira tags e origem.
- [ ] Clique em `Nova Cotação`, escolha um dos serviços/modelos do catálogo, olhe a margem e gere o PDF da proposta.
- [ ] Clique em `Confirmar` no Pedido de Venda e confira se o sistema criou o projeto em *Projetos*, deixou a fatura em rascunho para o Adm-Fin e gerou assinatura (se for Retainer).
- [ ] Crie um segundo lead `[TESTE] Lead Perdido` e marque como *Perdido* escolhendo um motivo.

Confiram se os 7 templates de proposta/serviço estão certos, se os motivos de perda cobrem a realidade de vocês e se a passagem de bastão no Chatter fica clara para quem pega o projeto depois.

### Projetos (`Projetos` -> `Tarefas` -> `Pesquisas`)
É a parte mais parecida com o ClickUp, só que o projeto já nasce pronto quando a venda é fechada.

- [ ] Abra o projeto criado na missão do Comercial (ou crie um manual pelos modelos em `Projetos > Modelos`).
- [ ] Crie e mova tarefas entre as colunas (*Kick-off*, *Em Andamento*, *Revisão*, *Concluído*), defina responsável e prazo e teste subtarefas e dependências.
- [ ] Dê uma olhada em como o cliente vê o andamento pelo portal (`/my`) sem precisar entrar como convidado no sistema.
- [ ] Mova para concluído e veja como dispara ou se vincula a pesquisa de satisfação (NPS) em *Pesquisas*.

Chequem se as etapas padrão do Kanban atendem os serviços da EJ e se a organização das tarefas faz sentido para Assessores e Trainees no dia a dia.

### Gestão de Pessoas (`Recrutamento` -> `Funcionários` -> `Avaliações`)
Tira o controle de membros, PS e 1:1s de listas soltas no ClickUp e planilhas paralelas.

- [ ] Em *Recrutamento*, abra uma vaga (como *Processo Seletivo Trainee*), crie um candidato `[TESTE] Candidato Silva`, arraste no funil e deixe um parecer usando `Registrar Nota`.
- [ ] Converta o candidato em funcionário (`Criar Funcionário`), defina Departamento e Cargo (por exemplo, Projetos e Assessor) e confira se a role dele sincronizou sozinha.
- [ ] Em *Funcionários* e *Avaliações*, veja onde ficam as habilidades e simule uma avaliação ou 1:1.
- [ ] Em um cadastro `[TESTE]`, abra a tela de *Offboarding* só para ver os motivos (*Fim de Gestão / Egresso*, *Transição para Conselho*, *Desligamento Voluntário/Compulsório*) e como as pendências são transferidas.

Validem se a passagem Trainee -> Efetivo -> Conselho/Alumni bate com o processo atual de GP.

### Administrativo-Financeiro (`Vendas` -> `Financeiro` -> `DRE / MIS Builder`)
Hoje o Adm-Fin já usa o Odoo Online só com o módulo do Financeiro. Aqui, a diferença é que ele passa a conversar direto com o que Comercial vendeu e com o resto da EJ.

- [ ] No *Financeiro* (ou pelo pedido confirmado pelo Comercial), ache a fatura em rascunho, confira cliente e valores e confirme o lançamento.
- [ ] Verifique os dados de cobrança e parcelamento da fatura do cliente `[TESTE]`.
- [ ] Lance uma despesa ou reembolso `[TESTE] Reembolso Evento` e vincule ao centro de custo/analítico, se aplicável.
- [ ] Abra os relatórios financeiros (incluindo a DRE no MIS Builder) para ver como a receita e a despesa já aparecem consolidadas.

Conferir se o plano de contas e as linhas da DRE batem com o fechamento mensal que vocês fazem hoje.

### Marketing (`CRM` + `Email Marketing` + `Eventos` + `Website` + `Pesquisas`)
Reúne os aplicativos que Marketing tem liberados no ERP para testar campanhas, eventos, pesquisas e o site da EJ.

- [ ] Crie ou abra um lead no *CRM* e teste os campos de campanha/origem (UTM, mídia, origem) para ver como o rastreamento funciona.
- [ ] Em *Eventos*, crie um evento `[TESTE] Workshop Nuvem Jr.` e veja como funciona a lista de inscritos e a publicação no site.
- [ ] Dê uma passada em *Email Marketing*, *Pesquisas* e nas opções de site/social media disponíveis para a área.

Vejam o que faz sentido trazer para o Odoo na rotina de Marketing e o que ainda precisaria de ajuste.

### Presidência e Estratégia (`Planejamento Estratégico` + `Painéis` + visão geral)
Permite acompanhar os números, os painéis executivos e o andamento da EJ direto no ERP, sem precisar juntar relatórios de várias ferramentas.

- [ ] Em `Planejamento Estratégico > Configuração > Ciclos Semestrais`, veja como os ciclos são geridos e como os KRs em cascata ligam a Presidência às diretorias.
- [ ] Abra o app *Painéis* e navegue pelos gráficos e indicadores consolidados da EJ (vendas, financeiro e projetos).
- [ ] Passe em modo consulta pelo *CRM* (pipeline e motivos de perda), *Projetos* (atrasos e entregas em revisão) e *Financeiro* (faturamento e DRE).
- [ ] Se tiver um usuário de teste com cargo de Trainee ou Conselheiro, confira se as travas de permissão estão barrando certinho o que não deve aparecer.

A pergunta principal aqui é: dá para conduzir uma reunião semanal de Direx olhando só para o Odoo, sem abrir o ClickUp?

---

## Bloco 3: teste ponta a ponta (15 min)

Com todo mundo olhando para a mesma tela, façam um único ciclo completo do início ao fim:

1. Comercial cria um lead `[TESTE] Cliente Jornada Completa`, gera a cotação e confirma a venda.
2. Projetos abre o projeto que nasceu sozinho, cria duas tarefas e deixa uma nota interna no Chatter.
3. Adm-Fin abre a fatura gerada pela venda e confirma o lançamento.
4. Presidência confere o reflexo disso nos painéis e nos OKRs.

---

## Bloco 4: o que ajustar depois do teste

No final da reunião, cada diretoria preenche rápido o que sentiu na prática:

| Diretoria | O que funcionou bem | O que travou ou gerou dúvida | O que fazia no ClickUp e sentiu falta | Prioridade (Alta/Média/Baixa) |
| --- | --- | --- | --- | --- |
| Presidência | | | | |
| Comercial | | | | |
| Projetos | | | | |
| Marketing | | | | |
| Gestão de Pessoas | | | | |
| Adm-Fin | | | | |
