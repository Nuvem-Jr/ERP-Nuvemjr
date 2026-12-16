# Chamados e Governança

Para evitar solicitações perdidas em conversas paralelas no WhatsApp, toda demanda de suporte, correção ou evolução do **ERP Nuvem Jr.** segue um fluxo único de governança entre a Nuvem Jr. e a equipe de desenvolvimento.

---

## O papel do Ponto Focal Interno do ERP

A Nuvem Jr. define um **Ponto Focal Interno do ERP** (geralmente a **Vice-Presidência** ou a **Diretoria Administrativo-Financeira**).

Cabe ao Ponto Focal Interno:

1. **Receber as demandas** dos membros e diretorias da Nuvem Jr.
2. **Filtrar dúvidas operacionais** (verificando se já não existe resposta nos [Guias Operacionais](guias-operacionais.md) ou se é apenas questão de permissão/uso).
3. **Priorizar o que realmente importa** para a gestão antes de acionar a equipe de desenvolvimento.
4. **Formalizar o chamado** nos formulários oficiais no Notion, garantindo que a descrição tenha todas as informações necessárias para o time técnico agir sem idas e vindas.

!!! info "Regra de ouro da comunicação"
    Membros não devem abrir demandas técnicas diretamente com desenvolvedores no WhatsApp privado. Em caso de **emergência real (ERP fora do ar)**, acione o Ponto Focal Interno imediatamente para que ele dispare o chamado urgente.

---

## Categorias de chamados

Ao abrir um chamado, classifique-o em um dos tipos abaixo e inclua as informações correspondentes:

| Tipo de Chamado | Quando usar | O que descrever obrigatoriamente |
| --- | --- | --- |
| **Bug (Urgente)** | Sistema fora do ar, erro que impede faturamento, perda de acesso generalizada ou falha crítica em operação do dia. | O que parou de funcionar, desde que horas ocorre, quantas pessoas afeta, print do erro e link da tela. |
| **Bug (Normal)** | Algo que funcionava parou de funcionar ou gera resultado errado, mas existe alternativa temporária e não trava a EJ. | Passo a passo para reproduzir o erro, o que era esperado vs. o que aconteceu, print e link. |
| **Melhoria** | Ajuste em algo que já existe no ERP (ex.: mudar um campo de lugar, melhorar um relatório ou texto de e-mail). | Qual tela/processo atual precisa de ajuste, por que a mudança ajuda a EJ e como deveria ficar. |
| **Nova Feature** | Criação de uma funcionalidade ou integração inédita que ainda não existe no sistema. | Qual problema de negócio precisa ser resolvido, qual diretoria será beneficiada e o resultado esperado (sem precisar propor solução técnica). |
| **Solicitação de Acesso** | Liberar, alterar ou remover acesso de membro, diretor, alumni ou conta institucional. | Nome completo, e-mail institucional (`@nuvemjr.com.br`), diretoria/cargo e nível de acesso desejado (ou data de desligamento). |
| **Dados / Migração** | Importação em massa de planilhas, correção de registros antigos ou exportação especial de dados. | Origem dos dados (planilha/sistema), volume aproximado, modelo/colunas envolvidas e prazo desejado. |
| **Infra / Ops** | Assuntos de domínio, SSL, backups, monitoramento, rotação de chaves SSH ou Cloudflare. | Qual serviço/domínio está envolvido, motivo da solicitação e janela de horário segura, se houver impacto. |
| **Documentação** | Criação ou atualização de manuais, guias operacionais ou fluxos neste portal. | Qual página precisa ser criada/atualizada, o que mudou no processo e quem valida o conteúdo. |

---

## Como abrir um chamado (formulários no Notion)

Os chamados de **bug** e de **solicitação de função (feature request)** são abertos diretamente pelos formulários oficiais no Notion. Campos de gestão como **Prioridade**, **Status** e **Data alvo** não precisam ser preenchidos por quem abre o chamado: eles são definidos e atualizados pelo time de desenvolvimento no quadro `Public Roadmap`.

### 1. Reportar um bug

- **Formulário:** [Abrir chamado de Bug no Notion](https://puffy-nerine-153.notion.site/28813b772d64822692b00168449f5eca?pvs=105)
- **Campos do formulário:**
  - `Título`: resumo curto do problema encontrado.
  - `Tipo` *(múltipla escolha)*: categoria do chamado.
  - `Seu email`: usado para agradecer e avisar quando o bug for resolvido.
  - `Como reproduzir o bug`: descreva como o erro aconteceu e o passo a passo que você fez até chegar nele.

### 2. Solicitação de função (feature request)

- **Formulário:** [Abrir Solicitação de Função no Notion](https://puffy-nerine-153.notion.site/c7413b772d64830d87eb8162f69ec52c?pvs=105)
- **Campos do formulário:**
  - `Seu email`: para informar o andamento da solicitação assim que possível.
  - `Nome para a sua ideia`: título curto da funcionalidade ou melhoria.
  - `Dê mais detalhes`: qual problema resolve e como deveria funcionar.
  - `Módulo` *(múltipla escolha)*: em qual área ou módulo do ERP a ideia se encaixa.
  - `Anexo`: print, rascunho ou arquivo de apoio (opcional).

!!! note "Respostas públicas na web"
    No formulário de **Solicitação de Função**, as respostas ficam visíveis no quadro público do roadmap na web. Não inclua senhas, dados pessoais de clientes ou informações confidenciais na descrição ou nos anexos.

### Classificação interna do time de desenvolvimento

Após a abertura do chamado, a equipe técnica define:

- **Prioridade:** `P1 🔥` (mais crítica), `P2`, `P3`, `P4` ou `P5` (menor urgência).
- **Status:** `Considerando` (padrão inicial), `Planejando`, `Proxima na Fila`, `Em progesso`, `Em Teste`, `Implementado` ou `Rejeitado`.
- **Data alvo:** previsão de entrega ou revisão quando o item entra no planejamento.
