# Chamados e Governança

Para evitar solicitações perdidas em conversas paralelas no WhatsApp, toda demanda de suporte, correção ou evolução do **ERP Nuvem Jr.** segue um fluxo único de governança entre a Nuvem Jr. e a EJ parceira de desenvolvimento.

---

## O papel do Ponto Focal Interno do ERP

A Nuvem Jr. define um **Ponto Focal Interno do ERP** (geralmente a **Vice-Presidência** ou a **Diretoria Administrativo-Financeira**).

Cabe ao Ponto Focal Interno:

1. **Receber as demandas** dos membros e diretorias da Nuvem Jr.
2. **Filtrar dúvidas operacionais** (verificando se já não existe resposta nos [Guias Operacionais](guias-operacionais.md) ou se é apenas questão de permissão/uso).
3. **Priorizar o que realmente importa** para a gestão antes de acionar a EJ parceira.
4. **Formalizar o chamado** no canal oficial combinado, garantindo que a descrição tenha todas as informações necessárias para o time técnico agir sem idas e vindas.

!!! info "Regra de ouro da comunicação"
    Membros não devem abrir demandas técnicas diretamente com desenvolvedores da EJ parceira no WhatsApp privado. Em caso de **emergência real (ERP fora do ar)**, acione o Ponto Focal Interno imediatamente para que ele dispare o chamado urgente.

---

## Taxonomia de Chamados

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

## Template copiável de chamado

Copie o modelo abaixo, preencha os campos e envie ao Ponto Focal Interno (ou registre diretamente no quadro oficial de chamados):

```text
[TIPO]: Bug (Urgente) / Bug (Normal) / Melhoria / Nova Feature / Acesso / Dados / Infra / Docs
[TÍTULO CURTO]: Ex.: Erro ao gerar QR Code Pix na fatura #123

1. O que aconteceu:
Descreva de forma objetiva o problema ou a necessidade.

2. Onde aconteceu:
Informe o módulo, menu ou tela do ERP (e cole o link da página, se houver).

3. Print ou evidência:
Anexe captura de tela ou copie a mensagem de erro exibida.

4. Urgência e impacto:
- Baixa (pode esperar o próximo ciclo)
- Média (atrapalha a rotina, mas há contorno)
- Alta (trava operação crítica ou impede o uso do sistema)
```
