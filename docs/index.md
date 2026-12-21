# Documentação do ERP Nuvem Jr.

Este portal reúne os guias de uso do Odoo para a equipe da Nuvem Jr. e a referência técnica para a equipe de desenvolvimento que mantém o sistema no ar.

---

## Para a Diretoria e membros da Nuvem Jr.

Se você entrou agora na empresa júnior ou quer tirar dúvidas sobre a sua rotina no ERP, comece pelo básico em [Primeiros passos no Odoo](diretoria/primeiros-passos.md). Lá você aprende a navegar pelos menus, filtrar listas, agendar atividades e usar o Chatter sem mandar nota interna para o cliente por engano.

Depois, vá direto para o guia da sua área ou de governança:

- [Guia comercial](diretoria/guia-comercial.md) para tocar leads no CRM, consultar CNPJ, montar propostas e passar o bastão.
- [Guia de projetos](diretoria/guia-projetos.md) para acompanhar etapas, subtarefas, entregas e envio de NPS.
- [Guia de Gestão de Pessoas](diretoria/guia-gestao-de-pessoas.md) para processo seletivo, cadastro de membros, avaliações 1:1 e offboarding.
- [Guia de Marketing](diretoria/guia-marketing-social-media.md) para publicação e agendamento no Instagram via Buffer, calendário editorial e acompanhamento de métricas.
- [Manual do proprietário](diretoria/manual-do-proprietario.md) e [Chamados e governança](diretoria/chamados-e-governanca.md) para saber quem é dono de cada conta, o que fazer se o sistema cair e como abrir demandas sem perder pedidos no WhatsApp.

---

## Para a equipe de desenvolvimento

Se você faz parte da equipe técnica responsável por customizar, subir correções ou operar o servidor, o caminho mais rápido começa por [Entendendo o Odoo e a OCA](arquitetura/entendendo-odoo.md). Esse texto explica a arquitetura em 3 camadas, a regra de ouro de herança (`_inherit`) e os erros mais comuns de quem mexe com Odoo 20.0 Community pela primeira vez.

Para trabalhar no repositório e na infraestrutura, consulte também a [Visão geral da arquitetura](arquitetura/visao-geral.md), a lista travada de branches e PRs em [Dependências OCA & MuK](arquitetura/dependencias-oca.md), a referência técnica dos módulos em [Módulos Customizados](modulos/index.md) (`nuvemjr_marketing_agency`, `nuvemjr_horizonte` e `social_media_buffer`) e o passo a passo de ambiente em [Setup local e homologação](operacoes/setup-local.md).

!!! info "Rotinas de servidor e produção"
    Procedimentos de deploy, rollback, chaves SSH na VPS, Cloudflare Tunnel e restauração de backups no Google Shared Drive ficam reunidos na aba **Operações & VPS**.
