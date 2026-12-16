# Guia operacional: Diretoria de Projetos

Quando o Comercial confirma uma venda, o projeto já cai pronto no colo da equipe de execução. O trabalho em Projetos é conduzir o Kick-off, quebrar as entregas em tarefas reais, acompanhar os prazos e fechar o ciclo com aprovação do cliente e NPS.

!!! info "Novo no Odoo?"
    Antes de sair mexendo nos quadros, dê uma passada em [Primeiros passos no Odoo](primeiros-passos.md) para entender filtros, Atividades e a diferença entre `Registrar Nota` e `Enviar Mensagem` no Chatter.

---

## 1. Visão geral, permissões e ciclo do projeto

### O que a Diretoria de Projetos acessa

Assessores e Gerentes com a role `Nuvem Jr. — Projetos` operam com permissão de Gerente de Projetos:

| Área ou aplicativo | Acesso | O que você faz lá |
| --- | --- | --- |
| Projetos | Gerente de Projetos | Cria e edita projetos, usa templates, ajusta etapas, delega tarefas, define marcos e aponta horas. |
| Vendas e CRM | Usuário (consulta) | Lê o Pedido de Venda, a proposta aprovada e o histórico comercial antes do Kick-off. |
| Pesquisas (`Pesquisas`) | Usuário | Cria e acompanha os formulários de satisfação (NPS / CSAT) no final do projeto. |
| Contatos | Operacional completo | Consulta telefones, e-mails e dados cadastrais da empresa cliente. |
| Financeiro / Contabilidade | Somente leitura | Consulta status financeiro do cliente sem editar nem emitir faturas. |
| Planejamento Estratégico | Contribuidor | Atualiza os KPIs de Projetos no Portal Horizonte. |
| Avaliações | Pessoal | Preenche suas próprias avaliações e 1:1s. |

!!! note "O que os Trainees conseguem ver"
    Quem está com o cargo Trainee (`Nuvem Jr. — Trainee`) só enxerga Projetos / Tarefas, Discuss, Calendário e Contatos. Eles **não** têm acesso a Vendas, CRM nem Financeiro. Por isso, o Gerente do Projeto precisa sempre copiar ou resumir o briefing importante no Chatter do próprio projeto ou da tarefa.

### Ciclo de um projeto no ERP

```mermaid
flowchart LR
    A["Pedido Confirmado (Comercial)"] --> B["Kick-off (Briefing e Equipe)"]
    B --> C["Em Andamento (Tarefas e Horas)"]
    C --> D["Revisão / Aprovação Cliente"]
    D --> E{"Aprovado?"}
    E -- "Ajustes" --> C
    E -- "Sim" --> F["Concluído (Rating e NPS)"]
    F --> G["Aviso ao Adm-Fin (se houver parcela final)"]
```

---

## 2. Abertura e estruturação em Projetos

### Projetos que já nascem da venda

Quando o Comercial confirma um Pedido de Venda usando um dos 7 serviços do catálogo, o Odoo abre o projeto sozinho a partir do template daquele serviço:

1. Entre em `Projetos` pelo menu de aplicativos.
2. Filtre pela coluna `Kick-off` (ou clique no botão `Projetos` direto dentro do Pedido de Venda em Vendas).
3. Leia o Chatter para pegar o briefing e os anexos que o Comercial deixou na passagem de bastão.

### Criando um projeto a partir de um template na mão

Se precisar abrir um projeto interno ou criar um manualmente:

1. Dentro de `Projetos`, vá em `Projetos > Modelos` (ou procure os projetos que ficam na etapa `Templates`).
2. Escolha o modelo certo, clique em `Criar Projeto` e informe o nome do projeto e o Cliente.
3. Na configuração da Nuvem Jr., o campo Cliente fica sempre visível e salvo mesmo em projetos internos ou que ainda não são faturáveis.

<!-- TODO: print do quadro Kanban de Projetos mostrando etapas e Templates -->

### Os 7 templates oficiais de projeto

Cada template já traz tags, etapas de tarefa, tarefas iniciais e estimativa de horas alocadas:

| Template oficial | Tags padrão | Tarefas padrão (e horas alocadas) | Total base |
| --- | --- | --- | --- |
| Gestão de Redes Sociais *(Recorrente)* | `Social Media`, `Retainer Mensal` | 1. Onboarding, Briefing e Coleta de Acessos (3h)<br>2. Planejamento & Calendário Editorial Mensal (6h)<br>3. Produção de Artes, Reels & Copywriting (12h)<br>4. Aprovação, Agendamento e Gestão de Comunidade (5h)<br>5. Relatório Mensal de Métricas e Reunião de Alinhamento (4h) | **30h** |
| Gestão de Tráfego Pago *(Recorrente)* | `Tráfego Pago`, `Retainer Mensal` | 1. Auditoria de Contas (Meta/Google Ads) & Pixel/GTM (4h)<br>2. Definição de Funil, Públicos e Estrutura de Campanhas (5h)<br>3. Briefing/Produção de Criativos e Subida de Campanhas (6h)<br>4. Monitoramento Semanal e Otimização de Verba/Lances (8h)<br>5. Relatório Mensal de Performance (ROAS / CPL / CPA) (3h) | **26h** |
| Cobertura Real Time | `Real Time`, `Foto & Vídeo` | 1. Briefing, Cronograma e Roteiro de Cobertura (3h)<br>2. Checklist de Equipamentos, Escala e Templates Visuais (3h)<br>3. Captação e Publicação em Tempo Real (Stories / Reels) (10h)<br>4. Curadoria, Edição Pós-Evento e Entrega do Banco de Mídias (4h) | **20h** |
| Gestão de Eventos | `Eventos` | 1. Definição de Escopo, Cronograma e Orçamento do Evento (6h)<br>2. Identidade Visual, Divulgação e Gestão de Inscrições (12h)<br>3. Articulação de Fornecedores, Espaço e Logística (10h)<br>4. Produção, Credenciamento e Execução no Dia do Evento (12h)<br>5. Pesquisa de Satisfação e Relatório Pós-Evento (4h) | **44h** |
| Branding e Identidade Visual | `Branding`, `Design` | 1. Imersão, Briefing e Pesquisa de Posicionamento (6h)<br>2. Conceito Criativo e Moodboard de Referências (6h)<br>3. Desenvolvimento de Logotipo, Paleta e Tipografia (14h)<br>4. Aplicações da Marca e Manual de Identidade (Brandbook) (10h)<br>5. Apresentação, Aprovação Final e Entrega dos Arquivos (4h) | **40h** |
| Design Gráfico Avulso | `Design` | 1. Briefing da Peça e Recebimento de Insumos (1h)<br>2. Diagramação / Criação da Primeira Versão (4h)<br>3. Rodada de Ajustes e Revisão (2h)<br>4. Aprovação Final e Exportação para Impressão / Digital (1h) | **8h** |
| Capacitação de Foto e Vídeo | `Capacitação`, `Foto & Vídeo` | 1. Diagnóstico da Turma e Definição de Ementa (3h)<br>2. Elaboração de Material Didático, Slides e Roteiro Prático (8h)<br>3. Ministração do Workshop / Capacitação Prática (6h)<br>4. Feedback, Avaliação de Aprendizado e Certificados (2h) | **19h** |

### Etapas, tags e marcos

O quadro principal tem 6 etapas:

- `Kick-off`: projetos recém-chegados do Comercial, ainda no alinhamento inicial.
- `Em Andamento`: execução em curso com a equipe alocada.
- `Revisão / Aprovação Cliente`: entregas finais aguardando validação do cliente.
- `Concluído`: projeto encerrado (coluna recolhida).
- `Templates`: reservada apenas para os 7 modelos-base; nunca execute trabalho real dentro dela (coluna recolhida).
- `Cancelado`: projetos encerrados antes da entrega (coluna recolhida).

Para categorizar os projetos, use as tags oficiais: `Social Media`, `Tráfego Pago`, `Real Time`, `Eventos`, `Branding`, `Design`, `Foto & Vídeo`, `Capacitação` e `Retainer Mensal`.

Antes de começar a execução, abra as configurações do projeto para definir quem é o Gerente do Projeto, preencher a Data planejada (início e fim), cadastrar os Marcos (Milestones) das entregas principais e montar a equipe na aba **Equipe do Projeto**.

### Equipe do Projeto (Coordenadores e Projetistas) e Avaliações

Como os membros da Nuvem Jr. atuam em projetos independentemente da sua diretoria de origem, cada projeto conta com a aba **Equipe do Projeto** para registrar quem atua como **Coordenador do Projeto** e quem atua como **Projetista**:

- **Sincronização automática:** ao definir ou alterar o `Gerente do Projeto`, o membro entra automaticamente como `Coordenador do Projeto` na aba `Equipe do Projeto` (e é possível adicionar co-coordenadores se o projeto tiver mais de um).
- **Quem avalia quem no projeto:**
  - **Projetistas** são avaliados pelo(s) **Coordenador(es) do Projeto**.
  - **Coordenadores do Projeto** são avaliados pela **Liderança da Diretoria de Projetos** (`Gerente` configurado no departamento `Projetos` — caso ele mesmo seja o coordenador, o sistema usa seu supervisor direto como fallback).
- **Como gerar avaliações:** clique no botão **Gerar Avaliações** no topo do projeto (ou **Gerar Avaliações da Equipe** dentro da aba `Equipe do Projeto`). No encerramento de projetos pontuais ou ao fechar um ciclo em retainers mensais, revise a lista de membros, a `Data Limite` e escolha se deseja criar em rascunho ou confirmar e notificar na hora.
- **Privacidade:** as avaliações de projeto são totalmente isoladas por contexto — apenas o avaliado, os avaliadores daquela avaliação e Gestão de Pessoas / Diretoria Executiva têm acesso. O supervisor da diretoria de origem não enxerga a avaliação de projeto do seu liderado, e o Coordenador do Projeto não enxerga os 1:1s ou avaliações semestrais de diretoria dos seus projetistas.

---

## 3. Tarefas no dia a dia

### As 6 etapas no Kanban

Ao abrir um projeto, você entra no Kanban de tarefas com estas 6 colunas:

1. `Aguardando`: tarefas já planejadas que ainda dependem de material do cliente ou de outra tarefa anterior.
2. `A Fazer`: prontas para alguém puxar.
3. `Em Execução`: o que está sendo produzido agora.
4. `Aprovação Cliente`: enviado para o cliente validar.
5. `Concluído`: entrega fechada (coluna recolhida, com avaliação/rating ativada).
6. `Cancelado`: tarefa descartada (coluna recolhida).

<!-- TODO: print do Kanban de tarefas com as 6 colunas -->

### Como organizar cada tarefa

Toda tarefa ativa precisa de pelo menos um nome em `Responsáveis` e de um `Prazo`. Se uma tarefa grande juntar várias peças (como 10 posts dentro de *Produção de Artes, Reels & Copywriting*), quebre em subtarefas para facilitar o acompanhamento de cada entrega.

Quando uma entrega só puder andar depois que outra terminar (como *Agendamento* depois de *Produção de Artes*), ligue as duas na aba `Bloqueada por`. Assim qualquer pessoa enxerga na hora o que está segurando a fila.

Nos retainers mensais (Gestão de Redes Sociais e Gestão de Tráfego Pago), ative a Recorrência nas tarefas mensais (como *Relatório Mensal de Métricas*). Quando você conclui a tarefa do mês, o Odoo cria a do mês seguinte sem apagar o histórico. E para lembretes rápidos do seu próprio dia que não pertencem a nenhum projeto de cliente, use o app `To-Do` (dá para converter em tarefa de projeto depois com um clique).

---

## 4. Apontamento de horas (opcional, não utilizado hoje)

!!! info "Status atual na Nuvem Jr."
    A Nuvem Jr. **não utiliza apontamento de horas** no dia a dia. Por isso, o menu `Planilha de Horas` foi removido da visualização dos membros. O recurso continua disponível no Odoo apenas caso a diretoria decida adotar esse controle no futuro.

### Como funcionaria (sugestão caso decidam ativar)

Se algum dia a Nuvem Jr. quiser registrar horas trabalhadas, a sugestão de fluxo é esta:

1. Abrir a tarefa trabalhada e acessar a aba `Planilha de Horas`.
2. Clicar em `Adicionar uma linha` e preencher data, funcionário, uma descrição objetiva da entrega (por exemplo, *"Criação de 3 carrosséis da campanha de maio"*) e tempo gasto no formato `HH:MM` (`01:30` para 1h30).
3. Acompanhar a barra de Horas Alocadas vs. Horas Gastas para identificar estouro de escopo cedo.

Nesse cenário futuro, dois times passariam a aproveitar os registros:

- Em serviços por hora como Design Gráfico Avulso (`NJR-DESIGN`), o Adm-Fin poderia faturar exatamente as horas apontadas e comparar o custo real com a receita do projeto.
- Gestão de Pessoas (GP) poderia usar os dados consolidados para perceber sobrecarga de trabalho e equilibrar demandas com as aulas da UFSM nos 1:1s.

<!-- TODO: print da aba Planilha de Horas dentro de uma tarefa (caso seja reativado) -->

---

## 5. Cliente, portal e aprovações

### Compartilhando pelo portal (`/my`)

Quando o cliente precisar acompanhar o andamento das entregas pela web, clique em `Compartilhar` no topo do projeto ou da tarefa para liberar o acesso via Portal do Cliente (`/my`) ou adicionar o contato como seguidor. O cliente vê apenas o status das entregas liberadas, sem acesso aos dados internos da Nuvem Jr.

!!! warning "Atenção ao Chatter em projetos compartilhados"
    Antes de mandar qualquer mensagem dentro de um projeto ou tarefa, escolha o botão certo: use `Registrar Nota` para discussões internas, revisões de design e `@menções` da equipe, e deixe `Enviar Mensagem` apenas para o que o cliente deve receber por e-mail (como o link de uma peça na etapa `Aprovação Cliente`).

---

## 6. Encerramento, avaliação e NPS

Quando todas as entregas estiverem aprovadas:

1. Mova as tarefas finais para `Concluído` (essa etapa tem avaliação rápida `rating` habilitada).
2. Abra o aplicativo `Pesquisas` no menu de apps e envie a pesquisa de satisfação (NPS) pós-projeto para o cliente.
3. No Chatter do projeto, registre uma nota interna (`Registrar Nota`) com as lições aprendidas: o que rodou bem, onde houve retrabalho e se as horas ficaram dentro do previsto.
4. Mova o projeto de `Revisão / Aprovação Cliente` para `Concluído`.
5. Se o contrato tiver parcela na entrega (como `50% Entrada + 50% na Entrega`), deixe uma nota marcando `@Adm-Fin` no Chatter do Pedido de Venda ou do Projeto avisando que a entrega fechou e a última parcela pode ser faturada.

---

## 7. Metas e OKRs no Portal Horizonte

Mantenha os indicadores da diretoria em dia: abra `Planejamento Estratégico > Check-ins (KPIs)` (ou `Planejamento Estratégico > OKRs`), procure os KPIs de Projetos (entregas no prazo e nota média de NPS), clique em `Check-in` e lance o número atualizado com um resumo curto do período.

---

## 8. Checklists de rotina

### Kick-off

- [ ] Ler o briefing completo do Comercial no Chatter do projeto e checar o Pedido de Venda.
- [ ] Definir responsáveis nas tarefas e ajustar prazos de entrega.
- [ ] Cadastrar Marcos (Milestones) e dependências (`Bloqueada por`).
- [ ] Passar o projeto de `Kick-off` para `Em Andamento` logo após a reunião inicial com o cliente.

### Rotina semanal

- [ ] Conferir se os cartões de tarefa estão na coluna certa (`A Fazer`, `Em Execução`, `Aprovação Cliente`).
- [ ] Destravar tarefas presas em `Aguardando` ou com prazo vencido.
- [ ] Atualizar os Check-ins (KPIs) em `Planejamento Estratégico`.

### Encerramento

- [ ] Confirmar aprovação do cliente e entrega final de todos os arquivos.
- [ ] Fechar todas as tarefas em `Concluído`.
- [ ] Enviar Pesquisa de Satisfação (NPS) pelo aplicativo `Pesquisas`.
- [ ] Anotar Lições Aprendidas com `Registrar Nota` no Chatter do projeto.
- [ ] Avisar o Adm-Fin se houver parcela final para faturar.
- [ ] Mover o projeto para `Concluído`.

---

## 9. Dúvidas frequentes e problemas comuns

### Projetos e CRM

??? question "Um Trainee disse que não consegue abrir o Pedido de Venda ou o CRM do projeto"
    É assim mesmo. A role `Nuvem Jr. — Trainee` não libera acesso a Vendas nem a CRM. Se o Trainee precisar de detalhe comercial para executar a tarefa, o Gerente do Projeto deve copiar o briefing para o Chatter (via `Registrar Nota`) ou para a descrição da tarefa.

??? question "De onde puxo o histórico do cliente antes do Kick-off?"
    Como o projeto nasce do Pedido de Venda (que por sua vez está ligado à oportunidade no `CRM`), abra o Pedido de Venda vinculado ao projeto para ver a proposta aprovada, os anexos do contrato e as notas comerciais. Se você tem a role `Nuvem Jr. — Projetos`, pode consultar Vendas e CRM em modo leitura para entender o contexto antes da primeira reunião com o cliente.

??? question "Se eu mexer nas tarefas de um Template, isso muda projetos antigos?"
    Não. Cada projeto criado é uma cópia independente. Só tome cuidado para nunca executar um projeto real de cliente dentro de um cartão que esteja na coluna `Templates`.

??? question "Posso criar subtarefas e marcar uma tarefa como bloqueada por outra?"
    Sim. Dentro de qualquer tarefa, você pode adicionar subtarefas para dividir entregas grandes (como várias artes ou vídeos) e usar a aba `Bloqueada por` para sinalizar dependências. Quando a primeira tarefa ainda não terminou, a seguinte fica claramente sinalizada como travada.

??? question "Preciso abrir um projeto interno ou demandas pessoais: coloco junto com os clientes?"
    Para demandas rápidas só suas (lembretes do dia), use o app `To-Do`. Para iniciativas internas da diretoria que envolvem várias pessoas, crie um projeto fora da etapa `Templates` com uma tag ou nome claro de projeto interno (o campo Cliente continua salvo sem atrapalhar os projetos pagos).

??? question "O cliente pausou ou cancelou o projeto no meio do caminho"
    Não apague o projeto, senão você perde o histórico das entregas e decisões no Chatter. Escreva o motivo em `Registrar Nota`, mova para `Cancelado` e avise Comercial e Adm-Fin no mesmo dia para resolver distrato ou encerramento de cobrança.

### Portal `/my` (clientes e parceiros externos)

??? question "O que um cliente ou parceiro externo consegue ver no acesso `/my`?"
    O `/my` é o Portal externo do Odoo, separado do painel interno da equipe. Quem recebe um link de compartilhamento ou usuário de portal vê **apenas** os projetos, tarefas, propostas, faturas ou assinaturas que foram compartilhados com aquele contato. Ele **não** enxerga notas internas (`Registrar Nota`), outros clientes, o CRM, os bastidores da Nuvem Jr. nem o restante dos aplicativos.

??? question "Como liberar acesso ao `/my` para um cliente ou parceiro externo?"
    Abra o projeto ou a tarefa desejada, clique em `Compartilhar` no topo e copie o link ou adicione o e-mail do contato como seguidor/colaborador com permissão de leitura ou edição no portal. Para que ele receba atualizações de uma entrega específica, sempre escreva usando `Enviar Mensagem` (nunca `Registrar Nota`, porque notas internas ficam ocultas no portal).

??? question "Um cliente ou parceiro pode comentar e anexar arquivos pelo portal?"
    Sim. Dentro da tarefa ou projeto compartilhado em `/my`, o contato externo consegue acompanhar o andamento, enviar comentários e anexar materiais (como logos, fotos ou feedbacks de aprovação), e tudo aparece automaticamente no Chatter da tarefa para a equipe.

??? question "O projeto ou parceria acabou: preciso tirar o acesso do `/my`?"
    Sim, é boa prática revisar quem segue o projeto ao encerrá-lo. Abra os seguidores no ícone de boneco do Chatter do projeto e remova parceiros externos que não precisam mais acompanhar atualizações futuras, ou ajuste o link de compartilhamento se necessário.
