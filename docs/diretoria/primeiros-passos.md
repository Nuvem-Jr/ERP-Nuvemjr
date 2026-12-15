# Primeiros passos no Odoo

Se você nunca abriu o ERP da Nuvem Jr. (Odoo 20.0 Community), comece por aqui. Esta página junta o básico que vale para todo mundo: login, navegação, busca, Chatter e atualização de OKRs.

!!! tip "Como usar este guia"
    Passe o olho aqui antes de ir para o guia da sua diretoria ([Comercial](guia-comercial.md), [Projetos](guia-projetos.md) ou [Gestão de Pessoas](guia-gestao-de-pessoas.md)). Não precisa decorar nada de primeira; volte quando travar em algum botão da tela.

---

## 1. Primeiro acesso, senha e modo escuro

### Ativando sua conta pelo convite

Quando Gestão de Pessoas (GP) ou a Diretoria cria seu cadastro, chega um e-mail de convite na sua caixa `@nuvemjr.com.br`. Abra o link do e-mail, escolha uma senha forte (de preferência guarde no seu gerenciador de senhas) e confirme. Depois disso, basta entrar direto pela URL do ERP com seu e-mail institucional e senha.

<!-- TODO: print tela de login do ERP Nuvem Jr. -->

### Preferências e modo escuro

No canto superior direito ficam duas coisas úteis. Clicando no seu nome ou avatar, você abre `Preferências` (para trocar foto, assinatura de e-mail e senha) ou sai da conta. Logo ao lado, há um ícone de lua (`Usar modo escuro`) ou de sol (`Usar modo claro`) para alternar o tema da tela na hora.

<!-- TODO: print barra superior direita destacando menu do usuário e botão de modo escuro -->

---

## 2. Como se localizar na tela

O ERP usa o tema MuK, então o caminho padrão fica sempre nos mesmos lugares:

1. No canto superior esquerdo, o ícone de grade abre o menu de aplicativos que o seu cargo e diretoria podem acessar (como *CRM*, *Vendas*, *Projetos*, *Funcionários* e *Planejamento Estratégico*).
2. Ao entrar em um aplicativo, os submenus dele aparecem na barra superior (por exemplo, dentro de *Projetos* você vê *Projetos*, *Tarefas*, *Relatórios* e *Configuração*).
3. Acima do conteúdo ficam os *breadcrumbs* (migalhas de pão, tipo `Funil / Proposta Cliente X`). Clique no nome anterior para voltar de tela em vez de usar o botão voltar do navegador, que às vezes recarrega a página inteira à toa.
4. Se você já sabe para onde quer ir, aperte `Ctrl + K` (ou `Cmd + K` no Mac), digite o nome do aplicativo ou menu e dê `Enter`. É o atalho mais rápido do Odoo.

<!-- TODO: print tela inicial com menu de aplicativos e breadcrumbs destacados -->

!!! info "Por que colegas de outras áreas veem aplicativos diferentes?"
    No ERP Nuvem Jr., os menus mudam sozinhos de acordo com o seu Departamento e Cargo no RH. Trainees, por exemplo, veem apenas *Projetos*, *Discuss*, *Calendário* e *Contatos*. Já *Vendas*, *CRM* e *Financeiro* ficam fechados para quem não atua nessas frentes.

---

## 3. As visões do Odoo

Quase toda tela deixa você trocar o jeito de enxergar os dados pelos ícones no canto superior direito:

| Visão | Como aparece | Quando vale a pena usar |
| --- | --- | --- |
| Kanban | Cartões em colunas | Para arrastar leads no funil, mover tarefas ou acompanhar candidatos. |
| Lista | Tabela comum | Para conferir vários registros juntos, ordenar por data ou valor e exportar dados. |
| Formulário | Ficha individual | Para editar um cliente, oportunidade, tarefa ou funcionário e usar o Chatter. |
| Calendário | Grade semanal ou mensal | Para bater o olho em prazos de entrega, reuniões ou eventos no mês. |
| Pivot / Gráfico | Tabela dinâmica e gráficos | Para reuniões de análise (motivos de perda no CRM, horas por projeto, tarefas por pessoa). |

---

## 4. Busca, filtros e favoritos

Na parte de cima das listas e quadros Kanban fica a barra de pesquisa. Digite o nome do cliente, projeto, membro ou CNPJ e aperte `Enter` para achar rápido.

Se quiser refinar a tela, abra a setinha ao lado da busca. Ali você combina **Filtros** (como `Minhas Tarefas`, `Em Andamento` ou um filtro customizado) com **Agrupar por** (como agrupar por `Projeto`, `Responsável` ou `Etapa`). Montou uma visão que você usa toda semana? Vá em `Favoritos > Salvar pesquisa atual` e marque como filtro padrão se quiser abrir sempre nela.

!!! tip "Sumiu um registro que você tinha certeza que estava lá?"
    Antes de cadastrar outro igual e duplicar tudo, faça dois testes na barra de busca:
    
    1. Tire filtros que já vêm ligados por padrão (tipo `Minhas Oportunidades` ou `Em Andamento`).
    2. Abra `Filtros > Arquivado`. No Odoo, projetos encerrados e ex-membros (como *Alumni*) são arquivados, não apagados.

---

## 5. Chatter, menções e atividades

Em quase toda ficha (oportunidades, pedidos, projetos, tarefas, candidatos e funcionários) você vai ver um painel de histórico chamado **Chatter**, na lateral direita ou embaixo do formulário. É ali que mora o maior perigo para quem está começando.

!!! warning "Cuidado com 'Enviar Mensagem' vs. 'Registrar Nota'"
    - **`Enviar Mensagem`** dispara um e-mail real para o cliente e para quem estiver como seguidor externo do registro.
    - **`Registrar Nota`** grava um comentário só interno, com fundo destacado, visível apenas para a equipe da Nuvem Jr.
    
    Nunca use `Enviar Mensagem` para comentar preço interno, alinhamento de equipe ou feedback sensível. Para falar com colegas, use sempre **`Registrar Nota`** e digite `@NomeDaPessoa` para ela receber a notificação.

### Anexos e o relógio de atividades

No mesmo Chatter, o ícone de clipe serve para anexar briefings, contratos assinados, PDFs ou imagens direto na ficha, em vez de deixar arquivo solto no WhatsApp.

Já o botão **`Atividades`** agenda uma tarefa com prazo e responsável (`A Fazer`, `Ligar`, `E-mail`, `Reunião`). No canto superior direito da tela do ERP tem um ícone de relógio que junta todas as suas pendências divididas em `Atrasadas`, `Hoje` e `Futuras`. Crie o hábito de abrir esse relógio todo dia.

<!-- TODO: print do Chatter destacando Registrar Nota, Enviar Mensagem e ícone do relógio de Atividades -->

---

## 6. Discuss e suas avaliações

### Discuss

No menu de aplicativos, abra **`Discuss`**. A caixa de entrada junta todas as `@menções` e respostas que você recebeu no Chatter pelo ERP inteiro; clicando no aviso, você cai direto no card certo. O *Discuss* também tem mensagens diretas e canais internos para conversar rápido com a equipe e com conselheiros sem misturar assunto de trabalho no WhatsApp pessoal.

### Minhas avaliações

Todo membro efetivo e trainee acompanha suas avaliações e 1:1s por ali mesmo:

1. Abra **`Funcionários`** (ou o app **`Avaliações`**, se aparecer no seu menu) e entre na sua ficha.
2. Clique no botão **`Avaliações`** no topo ou na aba **`Avaliações`** lá embaixo.
3. Quando houver um ciclo aberto no seu nome, preencha sua autoavaliação seguindo o combinado com GP.

---

## 7. OKRs e check-ins no Portal Horizonte

O aplicativo **`Planejamento Estratégico`** (Portal Horizonte) guarda a identidade da Nuvem Jr., os OKRs da gestão e os KPIs das diretorias.

| Menu | O que você encontra lá | Quem usa |
| --- | --- | --- |
| `Planejamento Estratégico > OKRs` | Árvore de Objetivos, Resultados-Chave (KRs), KPIs e barra de progresso geral. | Todos veem; contribuidores e Direx atualizam. |
| `Planejamento Estratégico > Check-ins (KPIs)` | Fila rápida para atualizar o valor dos indicadores sob sua responsabilidade. | Assessores, Gerentes e Diretores. |
| `Planejamento Estratégico > Identidade > Eras & Missão` / `Valores Fundamentais` | Missão, visão, era atual e valores da Nuvem Jr. | Todos os membros. |
| `Planejamento Estratégico > Análise` | Gráficos e tabelas dinâmicas das metas. | Todos os membros. |
| `Planejamento Estratégico > Configuração > Ciclos Semestrais` | Abertura, edição e fechamento dos ciclos semestrais. | Apenas Diretoria Executiva. |

### Como registrar um check-in de KPI

1. Entre em **`Planejamento Estratégico > Check-ins (KPIs)`** (ou abra o KPI direto pela tela de **`OKRs`**).
2. Clique em **`Check-in`** no topo do formulário.
3. Coloque o valor atual e escreva uma nota curta explicando o andamento ou o que travou o número. Alguns KPIs automáticos são sincronizados direto pela Diretoria.
4. Salve para recalcular o progresso do KR e do Objetivo pai.

<!-- TODO: print da tela de OKRs e botão de Check-in no Portal Horizonte -->

---

## 8. Onde pedir ajuda

| Situação | Com quem falar |
| --- | --- |
| Dúvida de processo da área (precificação, etapas, fluxo) | Gerente ou Diretor da sua diretoria |
| Acesso faltando, troca de cargo ou diretoria, 1:1 | Gestão de Pessoas (GP), ou Diretoria Executiva para acessos administrativos |
| Faturas, cobrança Pix, recebimentos ou pagamentos | Administrativo-Financeiro (Adm-Fin) |
| Erro no sistema, bug ou pedido de melhoria no ERP | Ponto Focal Interno do ERP, seguindo [Chamados e governança](chamados-e-governanca.md) |

---

## Guias por diretoria

- [Guia — Comercial](guia-comercial.md)
- [Guia — Projetos](guia-projetos.md)
- [Guia — Gestão de Pessoas (GP)](guia-gestao-de-pessoas.md)
- [Voltar para Guias operacionais por diretoria](guias-operacionais.md)
