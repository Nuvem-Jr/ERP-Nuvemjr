# Módulos customizados

A pasta `custom_addons/` guarda todo o código próprio da Nuvem Jr. construído sobre o Odoo 20.0 Community. Ela fica separada do core do Odoo e das dependências de terceiros em `vendor/`, o que facilita atualizar o servidor sem perder regras de negócio ou identidade visual.

Hoje o repositório tem três módulos customizados:

| Módulo | Propósito | Público principal | Comando de atualização |
| --- | --- | --- | --- |
| [`nuvemjr_marketing_agency`](./nuvemjr_marketing_agency.md) | Módulo principal (core) do ERP. Configura identidade visual, diretorias, cargos, papéis de acesso, CRM, catálogo de serviços, propostas, projetos, contratos e assinaturas, DRE no MIS Builder, consulta de CNPJ, offboarding e avaliações por projeto. | Toda a EJ: Presidência, Diretorias, Gerentes, Assessores, Trainees, Conselheiros, Contador e Alumni no portal. | `-u nuvemjr_marketing_agency` |
| [`nuvemjr_horizonte`](./nuvemjr_horizonte.md) | Módulo complementar do Portal Horizonte. Concentra iniciativas estratégicas, metas/KPIs e acompanhamento das diretorias. É dependência direta do `nuvemjr_marketing_agency`. | Diretoria Executiva, gestores de área e membros acompanhando metas e estratégia. | `-u nuvemjr_horizonte` |
| [`social_media_buffer`](./social_media_buffer.md) | Conector GraphQL/tus do módulo comunitário `social_media_base` para a API do Buffer. Suporta publicação imediata e agendamento nativo (Instagram Feed, Carrossel, Reels e Stories, além de LinkedIn, TikTok e outros canais), sincronização dos últimos 30 dias, estatísticas diárias, seguidores editáveis e tradução PT-BR do painel de Estatísticas. | Diretoria de Marketing, equipe de Social Media e administradores. | `-u social_media_buffer` |

## Como atualizar os módulos

Use os scripts oficiais para aplicar mudanças sem reinstalar o banco do zero:

=== "VPS Ubuntu (Produção / Homologação)"

    ```bash
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -u
    ```

=== "Windows (Ambiente Local)"

    ```powershell
    & "c:\Odoo ERP\scripts\install_nuvemjr.ps1" -UpdateOnly
    ```

Quando você estiver mexendo em um único módulo no ambiente de desenvolvimento, também dá para passar `-u <nome_do_modulo>` direto para o binário do Odoo e encurtar o ciclo de teste.

!!! note "Atualização do `social_media_buffer`"
    Os comandos padrão (`install_nuvemjr.sh -u` e `install_nuvemjr.ps1 -UpdateOnly`) atualizam apenas o core (`nuvemjr_marketing_agency` e `nuvemjr_horizonte`). Para atualizar o conector Buffer na VPS, informe explicitamente o módulo:

    ```bash
    sudo /opt/odoo/erp-nuvemjr/scripts/install_nuvemjr.sh -d <NOME_BANCO> -u -m social_media_buffer
    ```

!!! tip "Onde colocar novas customizações"
    Toda nova feature, correção ou ajuste da EJ parceira entra em `custom_addons/`, evoluindo um dos módulos já existentes ou criando um módulo novo lá dentro. Não edite arquivos em `vendor/` nem no core do Odoo: qualquer mudança fora de `custom_addons/` é sobrescrita na primeira atualização de imagem ou submódulo.
