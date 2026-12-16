# Manual do Proprietário

Este manual explica como funciona a governança do **ERP Nuvem Jr.** sob o modelo **Proprietário Não-Técnico + Operador Técnico**:

- **Proprietário Não-Técnico (Nuvem Jr.):** a empresa júnior é a **dona legal e institucional** de todas as contas, domínios, dados, código-fonte e backups. A Diretoria Executiva não precisa saber programar nem administrar servidores, mas precisa manter a posse e o controle administrativo dos ativos.
- **Operador Técnico (Equipe de Desenvolvimento):** a equipe responsável pelo desenvolvimento atua como operadora técnica, realizando manutenção, atualizações, correções e novas funcionalidades mediante alinhamento com o Ponto Focal da Nuvem Jr.

!!! info "Princípio de Soberania da Nuvem Jr."
    Mesmo quando a equipe de desenvolvimento opera a infraestrutura no dia a dia, **nenhuma conta principal deve ficar no nome pessoal de um membro ou apenas sob controle de terceiros**. Todas as contas pertencem à instituição Nuvem Jr. e possuem acesso de emergência (*Break-Glass*) guardado no cofre de senhas institucional.

---

## Tabela de Propriedade vs. Operação

| Ativo / Serviço | Proprietário Legal (Dono) | Operador no Dia a Dia | Como a Nuvem Jr. garante o controle |
| --- | --- | --- | --- |
| **VPS / Hospedagem** | Nuvem Jr. | Equipe de Desenvolvimento | Conta contratada no e-mail institucional da Nuvem Jr.; acesso administrativo guardado no cofre institucional. |
| **Domínio e Cloudflare** | Nuvem Jr. | Equipe de Desenvolvimento (com acesso delegado) | Domínio registrado em nome da Nuvem Jr.; conta raiz da Cloudflare sob controle da Direx. |
| **Repositório GitHub** | Organização da Nuvem Jr. no GitHub | Equipe de Desenvolvimento (como mantenedora/colaboradora) | A organização pertence à Nuvem Jr., com pelo menos dois diretores como *Owners*. |
| **Backups no Google Shared Drive** | Nuvem Jr. (Google Workspace institucional) | Rotina automática / Equipe de Desenvolvimento | Drive compartilhado pertencente à Nuvem Jr., com Direx como gestora de conteúdo. |
| **Superadmin do Odoo** | Nuvem Jr. | Equipe de Desenvolvimento (conta técnica dedicada) | A Nuvem Jr. mantém uma conta **Break-Glass** (acesso de emergência) salva exclusivamente no cofre institucional. |

---

## O que fazer se o ERP cair

Se você ou alguém da equipe perceber que o ERP não está abrindo ou está apresentando erro geral, siga estes passos na ordem:

1. **Verifique se o problema é só na sua rede ou geral:**
   tente abrir o sistema em outro navegador, aba anônima ou rede (ex.: 4G do celular) e confirme se outros membros também estão sem acesso.
2. **Cheque os alertas e canais oficiais:**
   verifique se já existe algum aviso de manutenção programada ou alerta automático no canal de monitoramento/comunicação combinado com a equipe de desenvolvimento.
3. **Acione o Ponto Focal Interno do ERP:**
   não mande mensagens avulsas para vários desenvolvedores no WhatsApp. Avise imediatamente o **Ponto Focal Interno** da Nuvem Jr. informando o horário em que o sistema parou e o erro exibido na tela.
4. **Abertura de chamado urgente com a equipe de desenvolvimento:**
   o Ponto Focal registra um chamado de **Bug Urgente** seguindo as orientações da página [Chamados e Governança](chamados-e-governanca.md) e aciona o contato de plantão/suporte da equipe de desenvolvimento.

!!! warning "O que NÃO fazer em caso de queda"
    - **Não tente reiniciar o servidor** nem alterar configurações na Cloudflare por conta própria sem orientação técnica, pois isso pode agravar a indisponibilidade.
    - **Não compartilhe a senha do acesso Break-Glass** em grupos de WhatsApp ou chats abertos.

!!! info "Quando usar o acesso Break-Glass"
    O acesso *Break-Glass* (Superadmin de emergência guardado no cofre) só deve ser utilizado em situações excepcionais — por exemplo, perda total de contato com a equipe de desenvolvimento ou necessidade imediata de revogar acessos administrativos em uma emergência de segurança.

---

## Inventário de Contas e Cofre

Mantenha esta tabela sempre atualizada no portal (sem **nunca** escrever senhas, tokens ou chaves secretas nesta página — registre apenas o nome do item dentro do cofre institucional).

| Serviço | Dono da Conta | Nome do Item no Cofre | Frequência de Revisão |
| --- | --- | --- | --- |
| Cofre de Senhas Institucional | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| Provedor da VPS / Hospedagem | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| Registro de Domínio | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| Cloudflare (DNS, Pages e Access) | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| GitHub (Organização Nuvem Jr.) | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| Google Shared Drive (Backups) | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
| Odoo — Superadmin (*Break-Glass*) | <!-- TODO: preencher --> | <!-- TODO: preencher --> | <!-- TODO: preencher --> |
