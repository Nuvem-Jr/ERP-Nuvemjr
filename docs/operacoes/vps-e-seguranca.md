# VPS e Segurança

Este documento define as regras de acesso, isolamento e gestão de chaves SSH da VPS Ubuntu compartilhada entre o **ERP Nuvem Jr.** e o site institucional.

---

## 1. Política de acesso SSH para a equipe de desenvolvimento

- **Chaves individuais obrigatórias:** todo desenvolvedor da equipe de desenvolvimento que precisar acessar a VPS deve gerar uma chave **ED25519** própria com comentário no padrão `dev-ej-nome-ano`:

```bash
ssh-keygen -t ed25519 -C "dev-ej-joaosilva-2026"
```

- **Proibido compartilhar chaves:** nunca copie chaves privadas entre máquinas ou membros.
- **Autenticação por senha e root SSH desabilitados:** o servidor SSH (`/etc/ssh/sshd_config`) deve manter `PasswordAuthentication no` e `PermitRootLogin no`, liberando acesso apenas com usuário nominal + chave pública cadastrada e `sudo` restrito aos comandos operacionais do Odoo.

<!-- TODO: confirmar hardening final do sshd_config e migração de acesso root para usuário nominal com sudo restrito -->

- **Permissões de arquivos sensíveis:** o `/etc/odoo.conf` pertence a `root:odoo` com permissão `640` (`chmod 640`), e o token do Cloudflare Tunnel em `/etc/cloudflared/token` fica com permissão `600`.

---

## 2. Isolamento do ERP na mesma VPS

Como a VPS também hospeda o site institucional da Nuvem Jr., os dois serviços devem permanecer isolados em rede, processos e sistema de arquivos:

| Camada | Regra de isolamento |
| --- | --- |
| **Odoo HTTP (`8069`)** | Escuta apenas em `127.0.0.1` (loopback). Nunca abra a porta `8069` no firewall externo; todo tráfego externo entra exclusivamente pelo **Cloudflare Tunnel** (`cloudflared`). |
| **PostgreSQL (`5432`)** | Vinculado apenas a `127.0.0.1` / socket local. Porta `5432` fechada para a internet no firewall (UFW). |
| **Usuário e Python** | Usuário de sistema dedicado (`odoo`), virtualenv isolado em `/opt/odoo/venv` e `data_dir` exclusivo em `/opt/odoo/data_dir`. |
| **Serviço e Proxy** | Unidade `systemd` independente (`odoo.service`), com `proxy_mode = True` e `list_db = False` no `/etc/odoo.conf`. |

---

## 3. Onboarding e Offboarding de desenvolvedores

### Checklist de Onboarding

- [ ] Aprovação formal do **Ponto Focal Interno** da Nuvem Jr. (e registro no chamado de Acesso).
- [ ] Desenvolvedor gera chave **ED25519** individual com tag `dev-ej-nome-ano`.
- [ ] Chave pública adicionada ao `authorized_keys` do usuário autorizado na VPS.
- [ ] Acesso concedido ao repositório no GitHub (sem permissão de *Owner* na Organização da Nuvem Jr.).
- [ ] Se o dev precisar acessar o portal de docs ou ambiente protegido, adicionar o e-mail no **Cloudflare Access**.
- [ ] Registrar nome, e-mail, tag da chave e data de entrada no controle de acessos.

### Checklist de Offboarding (saída de membro ou troca de projeto)

- [ ] Remover a chave pública correspondente do `authorized_keys` na VPS imediatamente.
- [ ] Revogar acesso ao repositório na Organização GitHub da Nuvem Jr.
- [ ] Remover o e-mail das políticas do **Cloudflare Access** (se aplicável).
- [ ] Desativar ou rebaixar para Portal qualquer conta de teste/usuário do ex-membro dentro do Odoo.

---

## 4. Rotina anual de limpeza e rotação de chaves SSH

Durante a troca anual de gestão (alinhada ao checklist de [Transição Anual](../diretoria/transicao-anual.md)):

1. Liste todas as chaves em `~/.ssh/authorized_keys` na VPS e confira os comentários (`dev-ej-nome-ano`).
2. Remova qualquer chave sem identificação válida, de ex-membros ou de ciclos encerrados.
3. Solicite à nova equipe de desenvolvimento a geração/confirmação das chaves ativas para o ano vigente.
4. Confirme a conclusão da limpeza junto à Direx da Nuvem Jr.
