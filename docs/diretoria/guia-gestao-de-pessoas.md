# Guia operacional: Gestão de Pessoas (GP)

Todo o ciclo de quem passa pela Nuvem Jr. passa pela rotina de Gestão de Pessoas: da vaga publicada no site e processo seletivo até a sincronização automática de acessos, 1:1s mensais e o desligamento com transferência de pendências.

!!! info "Ainda pegando o jeito no Odoo?"
    Se precisar se localizar nos menus, filtros, Atividades ou na diferença entre `Registrar Nota` e `Enviar Mensagem` no Chatter, confira antes [Primeiros passos no Odoo](primeiros-passos.md).

---

## 1. Visão geral, permissões e jornada do membro

### O que GP acessa no ERP

Assessores e Gerentes vinculados à role `Nuvem Jr. — Gestão de Pessoas` operam os módulos de pessoas e apoiam outras áreas:

| Área ou aplicativo | Acesso | O que você faz lá |
| --- | --- | --- |
| Funcionários | Operacional (RH) | Cadastra membros, define departamento e cargo, registra habilidades, sincroniza acessos e roda o offboarding. |
| Recrutamento | Operacional (RH) | Abre vagas, publica no site institucional e conduz candidatos pelo funil de seleção. |
| Avaliações | Oficial de RH (`HR Officer`) | Cria e acompanha ciclos semestrais, 1:1s mensais e avaliações de Processo Trainee. |
| Planilha de Horas *(opcional, não usada hoje)* | Aprovador | Disponível caso a Nuvem Jr. passe a registrar horas no futuro; hoje o menu fica oculto para os membros. |
| Eventos | Operacional | Organiza integrações, capacitações internas, assembleias e controla inscrições. |
| Website | Editor restrito | Publica ou tira do ar páginas de vagas e eventos no site. |
| Projetos e CRM | Usuário | Acompanha tarefas internas e apoia demandas entre diretorias. |
| Financeiro / Contabilidade | Somente leitura | Consulta informações financeiras sem editar nem lançar documentos. |
| Planejamento Estratégico | Contribuidor | Atualiza os KPIs de GP no Portal Horizonte. |

### Jornada do membro no ERP

```mermaid
flowchart LR
    A["Vaga no Site (Recrutamento)"] --> B["Candidato Aprovado"]
    B --> C["Cadastro Funcionário + Trainee"]
    C --> D["Efetivação (Dept + Cargo)"]
    D --> E["Sync Automático de Role"]
    E --> F["1:1s, Habilidades e Avaliações"]
    F --> G["Offboarding Nuvem Jr."]
    G --> H["Conselheiro (Somente Leitura)"]
    G --> I["Alumni (Acesso Portal)"]
    G --> J["Arquivado (Sem Acesso)"]
```

---

## 2. Processo seletivo e recrutamento

### Vagas e publicação no site

Abra `Recrutamento` no menu de aplicativos. Em `Recrutamento > Cargos`, ficam todas as vagas criadas (como *Processo Seletivo Trainee*). Para colocar uma vaga no ar ou tirar do site da Nuvem Jr., clique no cartão da vaga e troque o botão de publicação (`Publicado` ou `Não Publicado`).

<!-- TODO: print do painel de Recrutamento com vagas e candidatos -->

### Conduzindo candidatos no funil

1. Clique no botão de inscrições da vaga para abrir o Kanban de candidatos.
2. Arraste os cartões conforme as etapas (*Qualificação Inicial*, *Dinâmica / Entrevista*, *Proposta*).
3. Escreva pareceres de entrevista no Chatter usando `Registrar Nota` (nunca `Enviar Mensagem` para anotações da banca).
4. Se a pessoa não passar, clique em `Recusar` e escolha o motivo para deixar o registro completo.
5. Para quem foi aprovado, abra a ficha do candidato e clique em `Criar Funcionário` para puxar o cadastro direto para o módulo de Funcionários.

---

## 3. Onboarding, cargos e sincronização de acessos

### Cadastro do membro em `Funcionários`

Abra `Funcionários > Funcionários` e entre na ficha gerada pelo Recrutamento (ou clique em `Novo`). Confira quatro campos essenciais:

- Nome e e-mail institucional (`@nuvemjr.com.br`);
- Departamento e cargo na ficha vigente;
- Gestor e Mentor / Coach (define quem acompanha a pessoa e aparece nas avaliações);
- Usuário Relacionado na aba `Configurações` (vincule ou crie o usuário ali para a pessoa conseguir fazer login).

### Estrutura oficial de diretorias e cargos

Os departamentos e cargos já vêm pré-cadastrados no ERP da Nuvem Jr.:

- Diretorias operacionais: `Presidência`, `Comercial`, `Marketing`, `Projetos`, `Gestão de Pessoas` e `Administrativo-Financeiro` (além de `Conselho` e `Alumni` para pós-gestão).
- Hierarquia de cargos: `Trainee` (entra sem diretoria designada), `Assessor`, `Gerente`, `Diretor`, `Presidente`, além de `Conselheiro` e `Alumni`.

### Sincronização automática de roles

Você não precisa sair marcando permissões tela por tela para cada membro novo. Toda vez que um funcionário tem usuário vinculado e GP cria a ficha ou muda o Departamento ou o Cargo, o ERP ajusta as permissões sozinho e posta no Chatter `Roles sincronizadas pelo RH: ... -> ...`.

| Cargo + Departamento no RH | Role aplicada automaticamente | O que o membro enxerga no Odoo |
| --- | --- | --- |
| `Trainee` *(cargo exclusivo)* | `Nuvem Jr. — Trainee` | Projetos / Tarefas, Discuss, Calendário, Contatos, suas Avaliações e visualização no Horizonte. |
| `Assessor` ou `Gerente` + Diretoria | Role da respectiva diretoria (`Nuvem Jr. — Comercial`, `Projetos`, `Gestão de Pessoas`, `Marketing` ou `Administrativo-Financeiro`) | Todos os aplicativos e permissões daquela área. |
| `Diretor` ou `Presidente` *(cargos exclusivos)* | `Nuvem Jr. — Diretoria Executiva` | Acesso administrativo completo aos aplicativos e configurações. |
| `Conselheiro` *(cargo exclusivo)* | `Nuvem Jr. — Conselheiro` | Visualização somente leitura nos módulos de negócio + Chatter e Discuss. |
| `Alumni` *(cargo exclusivo)* | `Nuvem Jr. — Alumni` | Acesso só de Portal (`/my` e eventos), sem backend do ERP. |

Se precisar forçar a atualização na hora depois de vincular um usuário, clique em `Sincronizar Role` no cabeçalho da ficha do funcionário.

<!-- TODO: print da ficha do funcionário destacando Departamento, Cargo e botão Sincronizar Role -->

!!! warning "Trava de privilégios: erros de permissão que são esperados"
    Por segurança, Assessores e Gerentes de GP não conseguem conceder nem remover dois níveis de acesso:

    1. Diretoria Executiva (`Diretor` ou `Presidente`): só quem já é Diretor ou Administrador consegue promover alguém para Diretor/Presidente ou alterar um Diretor atual.
    2. Administrativo-Financeiro: só membros do Adm-Fin ou Diretores conseguem dar ou tirar a role `Nuvem Jr. — Administrativo-Financeiro`.

    Se aparecer um aviso de acesso negado ao tentar uma dessas duas trocas, peça para o Diretor de GP ou para a Presidência aplicar a mudança.

---

## 4. Desenvolvimento, habilidades e avaliações

### Habilidades e currículo

Na ficha do membro em `Funcionários`, use a aba `Currículo` para registrar formação, experiências e Habilidades técnicas ou comportamentais desenvolvidas durante a passagem pela EJ.

### Avaliações de desempenho e 1:1s

1. Entre na ficha do funcionário em `Funcionários` (Assessores e Gerentes também conseguem iniciar pela ficha pública).
2. Clique no botão `Avaliações` no topo ou vá na aba `Avaliações` e clique em `Nova Avaliação` (ou entre direto pelo aplicativo `Avaliações`).
3. Escolha o modelo e a tag do ciclo:

| Template oficial | Quando usar | O que ele traz pronto |
| --- | --- | --- |
| `Avaliação de Desempenho Semestral — Nuvem Jr.` | Avaliação formal do semestre | Autoavaliação (entregas, cultura MEJ, fortalezas, PDI) e Avaliação da Liderança/GP. |
| `Acompanhamento 1:1 Mensal` | Check-in mensal de bem-estar | Visão do Membro (motivação, equilíbrio Nuvem Jr. x UFSM x vida pessoal, travas) e Visão da Liderança. |
| `Avaliação de Processo Trainee` | Acompanhamento e efetivação de trainees | Autoavaliação do Trainee (aprendizados, integração, diretoria de interesse) e Parecer de GP/Mentoria. |
| `Avaliação de Projeto — Projetista` | Fim de projeto ou ciclo de retainer | Autoavaliação do Projetista e Avaliação da Coordenação do Projeto (qualidade técnica, prazos, colaboração). |
| `Avaliação de Projeto — Coordenador` | Fim de projeto ou ciclo de retainer | Autoavaliação do Coordenador e Avaliação da Diretoria de Projetos (escopo, liderança da equipe, cliente). |

As 5 tags oficiais disponíveis são `Avaliação Semestral`, `1:1 Mensal`, `Processo Trainee`, `Feedback de Projeto` e `PDI / Desenvolvimento`. Cada avaliação anda por três estados: `Novo`, `Pendente` (enquanto avaliado e liderança preenchem) e `Concluído`.

#### Avaliações por Projeto e Isolamento de Contexto

- Na ficha do membro (aba **Projetos**), GP e a equipe consultam em quais projetos o membro atua ou atuou como **Coordenador do Projeto** ou **Projetista**.
- Quando uma avaliação está vinculada a um `Projeto`, o sistema seleciona automaticamente o template e a tag `Feedback de Projeto`, além de preencher os avaliadores pelo papel no projeto (`Coordenador(es)` para Projetistas; `Gerente` do departamento `Projetos` para Coordenadores).
- **Isolamento total por contexto:** em avaliações de projeto, apenas o avaliado, os avaliadores daquele projeto e GP/Direx conseguem visualizar o registro (supervisores da diretoria de origem não têm acesso, mantendo os feedbacks de projeto separados dos 1:1s e da semestral de diretoria).
- **Pré-requisito de configuração:** mantenha o campo `Gerente` do departamento `Projetos` (em `Funcionários > Departamentos > Projetos`) preenchido com a liderança da Diretoria de Projetos para que as avaliações de Coordenadores já apontem para o avaliador correto.
- **No Offboarding:** ao desligar um membro com projetos ativos, o sistema encerra automaticamente sua participação na `Equipe do Projeto` (preservando o histórico com data de fim) e, se ele era Coordenador, transfere a coordenação para o responsável escolhido em `Transferir pendências para`.

<!-- TODO: print da aba Avaliações na ficha do funcionário com botão Nova Avaliação -->

---

## 5. Eventos internos e Planilha de Horas (opcional)

### Eventos internos

Para integrações, imersões, capacitações ou assembleias, abra `Eventos`, cadastre data, local ou link e vagas, controle os inscritos no próprio ERP e publique no site se o evento for aberto ao público.

### `Planilha de Horas` (não utilizada hoje)

A Nuvem Jr. **não utiliza apontamento de horas** atualmente, por isso o menu `Planilha de Horas` foi removido da visualização dos membros. Se no futuro a gestão decidir ativar esse controle (conforme descrito como sugestão no [Guia de Projetos](guia-projetos.md)), GP poderia usar o perfil de Aprovador em Lista e Pivot para identificar sobrecarga (como acúmulo de entregas em semana de provas da UFSM) ou baixa alocação e levar o tema aos 1:1s.

---

## 6. Offboarding (desligamento, Conselho e Alumni)

Quando alguém termina a gestão, vai para o Conselho ou sai da Nuvem Jr., todo o desligamento passa pelo botão `Offboarding`. Assim nenhuma tarefa nem oportunidade fica solta sem dono, e os acessos são cortados ou convertidos no ato.

### Passo a passo do Offboarding

1. Abra a ficha do membro em `Funcionários` e clique em `Offboarding` no cabeçalho superior.
2. Escolha o Motivo do Desligamento. O sistema já marca automaticamente o destino mais comum para aquele motivo:

| Motivo do desligamento | Destino sugerido automaticamente | O que acontece ao confirmar |
| --- | --- | --- |
| `Fim de Gestão / Egresso` | Alumni (Acesso somente Portal) | Muda cargo e departamento para `Alumni`, converte o login para Portal (`/my`, sem backend) e arquiva o funcionário. |
| `Desligamento Voluntário` | Alumni (Acesso somente Portal) | Mesmo fluxo de Alumni (dá para trocar manualmente para *Arquivar sem acesso* se for o caso). |
| `Transição para Conselho` | Conselheiro (Visualização em tudo) | Mantém o funcionário **ativo** no departamento `Conselho`, com leitura nos módulos de negócio + Chatter e Discuss. |
| `Desligamento Compulsório` | Arquivar sem acesso (Bloquear login) | Remove todas as roles, bloqueia/arquiva o usuário e arquiva o funcionário. |

3. Transferência de pendências: olhe os contadores de Pendências atuais do membro (`Tarefas`, `Oportunidades` e `Atividades`). Se houver itens abertos, ou se a pessoa for Gestor ou Mentor de outros membros, escolha quem vai herdar tudo em `Transferir pendências para`. Ao confirmar, o Odoo reatribui tarefas abertas, projetos gerenciados, oportunidades do CRM, atividades pendentes e vínculos de gestão (`Gestor`, `Mentor/Coach` e `Gerente de Departamento`). O resumo completo fica salvo no Chatter do funcionário.
4. Confira o campo `Aplicar Offboarding em` (para rodar na hora, precisa estar com a data de hoje ou anterior) e confirme.

<!-- TODO: print do formulário de Offboarding mostrando Destino, Transferência e badges de pendências -->

### Como achar Alumni e Conselheiros depois

Em `Funcionários`, clique na barra de busca, abra `Filtros` e marque `Alumni` (para ver egressos arquivados) ou `Conselheiros` (para listar quem está ativo no Conselho).

!!! tip "Troca anual de Diretoria Executiva (Direx)"
    Quando for passagem de gestão da Direx inteira (cofre de senhas, Google Shared Drive, GitHub, Cloudflare e alinhamento com a equipe de desenvolvimento), siga também o checklist de [Transição anual (Passagem de bastão)](transicao-anual.md).

---

## 7. Metas e OKRs no Portal Horizonte

Mantenha os números de GP atualizados em `Planejamento Estratégico > Check-ins (KPIs)` ou por `Planejamento Estratégico > OKRs`. Abra os KPIs da área (adesão a 1:1s, avaliações semestrais fechadas, eNPS, retenção), clique em `Check-in`, atualize o valor e deixe uma nota curta explicando o resultado do mês.

---

## 8. Checklists de rotina

### Processo seletivo e onboarding

- [ ] Publicar vaga em `Recrutamento > Cargos` e acompanhar inscrições.
- [ ] Registrar feedbacks das entrevistas com `Registrar Nota` no Chatter.
- [ ] Converter aprovados com `Criar Funcionário`, vincular usuário, marcar cargo `Trainee` e mandar o link de [Primeiros passos no Odoo](primeiros-passos.md).
- [ ] Na efetivação, preencher Departamento e Cargo (`Assessor` ou `Gerente`) e conferir no Chatter se a Role sincronizou.

### Rotina mensal de GP

- [ ] Abrir registros de `Acompanhamento 1:1 Mensal` para os membros acompanhados.
- [ ] Atualizar habilidades e cobrar avaliações semestrais ou de Trainee em aberto.
- [ ] Atualizar os Check-ins (KPIs) em `Planejamento Estratégico`.

### Offboarding

- [ ] Checar os contadores de `Tarefas`, `Oportunidades` e `Atividades` no formulário de `Offboarding`.
- [ ] Preencher `Transferir pendências para` com quem vai assumir as demandas e liderados.
- [ ] Confirmar o Destino do Offboarding (`Alumni`, `Conselheiro` ou `Arquivar sem acesso`).
- [ ] Validar a nota de resumo no Chatter do funcionário.
- [ ] Cortar acessos fora do Odoo (e-mail Google Workspace, redes sociais e cofre de senhas).

---

## 9. Dúvidas frequentes e problemas comuns

??? question "Deu erro de acesso ao tentar mudar alguém para Diretor, Presidente ou Adm-Fin"
    É a trava de privilégios (*Privilege Guard*) funcionando como deveria: apenas Diretores ou Administradores alteram a role Diretoria Executiva (`Diretor` / `Presidente`), e apenas Adm-Fin ou Diretores alteram a role Administrativo-Financeiro.

    Peça para o Diretor de GP, Presidência ou Adm-Fin aplicar essa alteração na ficha do membro.

??? question "Troquei o departamento ou cargo de alguém, mas os menus dele não mudaram"
    1. Veja no Chatter do funcionário se saiu a nota `Roles sincronizadas pelo RH`.
    2. Se não saiu, confira se o Usuário Relacionado está preenchido na aba Configurações e clique em `Sincronizar Role` no cabeçalho.
    3. Peça para o membro apertar `F5` (ou sair e entrar no ERP) para recarregar os menus.

??? question "O Offboarding deu erro dizendo que a data de aplicação ainda não chegou"
    O campo `Aplicar Offboarding em` está com uma data futura. Se o desligamento vale a partir de hoje, troque para a data atual e confirme de novo.

??? question "Um membro desligado como Alumni sumiu da lista de Funcionários"
    Ele não foi apagado, só arquivado automaticamente para não misturar com o time ativo. Em `Funcionários`, abra `Filtros` na barra de busca e marque `Alumni`.
