# De-para: ClickUp para o Odoo

Se você está acostumado com o ClickUp, a primeira impressão ao abrir o Odoo costuma ser de estranhamento. No ClickUp, quase tudo vira uma lista de tarefas adaptada na mão: você cria uma lista para o funil de vendas, outra para projetos, outra para controle financeiro.

No Odoo, cada área tem seu próprio aplicativo (*CRM*, *Vendas*, *Projetos*, *Funcionários*, *Financeiro*, *Planejamento Estratégico*) e eles conversam entre si. Quando o Comercial confirma uma venda, o projeto já nasce pronto em *Projetos* e a fatura já cai em rascunho para o Adm-Fin. Ninguém precisa ficar copiando dado de uma lista para outra nem mandando todos os detalhes pelo WhatsApp, porque os usuários já são notificados no próprio Odoo (e também podem receber por e-mail).

Este guia mostra onde foi parar cada coisa do ClickUp dentro do ERP da Nuvem Jr.

---

## Mapa rápido: ClickUp e Odoo

| No ClickUp | No Odoo (Nuvem Jr.) | Onde fica |
| --- | --- | --- |
| Workspace | Base do ERP | Toda a EJ no mesmo lugar, mas cada cargo vê só os apps que precisa usar. |
| Spaces (Comercial, Projetos, GP) | Aplicativos (ícone de grade no topo esquerdo) | *CRM*, *Vendas*, *Projetos*, *Funcionários*, *Recrutamento*, *Financeiro*, *Planejamento Estratégico*. |
| Folders | Menus ou agrupamentos dentro de cada app | Em *Projetos*, você agrupa por cliente; no *Planejamento Estratégico*, por ciclo ou diretoria. |
| Lists | Projetos (em *Projetos*) ou Funis (em *CRM* / *Recrutamento*) | Cada entrega de cliente vira um projeto; o funil comercial fica no *CRM* e as vagas em *Recrutamento*. |
| Tasks | Tarefas, Oportunidades ou Candidatos | Nem tudo vira "task" genérica: lead é Oportunidade, entrega é Tarefa, pessoa no PS é Candidato. |
| Subtasks | Subtarefas | Aba dentro da tarefa principal, com responsável e prazo próprios. |
| Statuses (To Do, Doing, Done) | Colunas do Kanban / Etapas | Cada projeto ou funil tem suas colunas (*Kick-off*, *Em Andamento*, *Revisão*, *Concluído*). |
| Assignee | Responsáveis | Dá para atribuir uma ou mais pessoas na mesma tarefa ou oportunidade. |
| Watchers | Seguidores (no Chatter) | Quem segue o card recebe notificações. Cuidado: clientes externos podem estar nessa lista. |
| Comments | Chatter (`Registrar Nota` ou `Enviar Mensagem`) | `Registrar Nota` fica só entre nós; `Enviar Mensagem` dispara e-mail para o cliente. |
| @mentions | @menções no Chatter + app *Discuss* | Marcou `@Pessoa` numa nota, o aviso cai no *Discuss* (caixa de entrada interna). |
| Reminders / My Work | Atividades (ícone de relógio no topo direito) | Agenda ações (`A Fazer`, `Ligar`, `Reunião`, `E-mail`) divididas em *Atrasadas*, *Hoje* e *Futuras*. |
| Views (Board, List, Calendar) | Visões do Odoo (canto superior direito) | Kanban, Lista, Calendário, Pivot (tabela dinâmica) e Gráfico. |
| Saved Filters / Views | Favoritos > Salvar pesquisa atual | Combina filtros e agrupamentos para abrir a mesma visão com um clique. |
| Time Tracking | Planilha de Horas (opcional) | Existe no Odoo caso a Nuvem Jr. queira acompanhar horas de projetos no futuro, mas hoje não usamos. |
| Metas / OKRs (fora do ClickUp) | Planejamento Estratégico (Portal Horizonte) | Árvore de OKRs em cascata, Eras/Missão/Valores e check-ins de KPIs direto no ERP. |
| Docs / Attachments | Anexos no Chatter e Documentação (MkDocs) | Briefings e contratos ficam presos direto na ficha do cliente ou do projeto (ícone de clipe). |
| Automations | Fluxos nativos | Ex.: confirmar Pedido de Venda já cria o Projeto a partir do template e gera a fatura em rascunho. |

---

## O que mais confunde quem vem do ClickUp

### 1. "Comentário" não é tudo igual

No ClickUp, comentar num card é interno por padrão. No Odoo, o Chatter fica na mesma tela onde você se comunica com o cliente, e isso pega muita gente desprevenida no começo:

- `Registrar Nota` deixa um fundo destacado e fica só para a equipe da Nuvem Jr. Use para alinhamento, feedback, preço interno e passagem de bastão.
- `Enviar Mensagem` manda um e-mail de verdade para o cliente e para quem estiver como seguidor externo.

Na dúvida, vá sempre de `Registrar Nota`.

### 2. Ainda existem tarefas, mas cada coisa fica no seu módulo

Na Nuvem Jr., a gente usava o ClickUp como faz-tudo, só que as etapas de cada diretoria não se conversavam. No Odoo ainda existem tarefas, mas cada tipo de demanda fica em um módulo próprio, com funcionalidades pensadas para aquela rotina:

- Lead de cliente vai para o *CRM*.
- Proposta e contrato vão para *Vendas* (ou *Assinaturas*, no caso de Retainers).
- Entrega do serviço vai para *Projetos* (onde ficam as tarefas de execução).
- Candidato do PS vai para *Recrutamento*.
- Membro, cargo e avaliação ficam em *Funcionários* e *Avaliações*.
- Cobrança, despesa e DRE ficam no *Financeiro*.

### 3. Permissões mudam sozinhas pelo cargo

No ClickUp, alguém precisa lembrar de compartilhar a pasta ou a lista com quem entrou na área. Aqui, os aplicativos aparecem ou somem sozinhos conforme o Departamento e o Cargo cadastrados em *Funcionários*. Um Trainee, por exemplo, não vê *Vendas*, *CRM* nem *Financeiro*; um Conselheiro vê tudo em modo somente leitura; Diretores têm acesso completo.

### 4. Nada se apaga, tudo se arquiva

Se um projeto acabou ou um membro saiu (virou *Alumni*), o registro não é deletado, ele é arquivado. Quando parecer que algum card sumiu do nada, antes de criar outro igual, vá na barra de busca em `Filtros > Arquivado` e tire os filtros que vêm ligados por padrão.

### 5. Navegue pelo menu de aplicativos e pelos breadcrumbs

Em vez de ficar abrindo pastas dentro de pastas, use o ícone de grade no canto superior esquerdo para trocar de aplicativo (*CRM*, *Projetos*, *Financeiro*). Quando quiser voltar uma tela dentro do mesmo app, clique no caminho no topo da página (os *breadcrumbs*, tipo `Funil / Proposta Cliente X`) em vez do botão voltar do navegador.

---

Para colocar isso em prática na reunião com os diretores, siga o [Roteiro de testes e familiarização](roteiro-testes-diretoria.md). Se precisar revisar o básico de tela e navegação, veja também [Primeiros passos no Odoo](primeiros-passos.md).
