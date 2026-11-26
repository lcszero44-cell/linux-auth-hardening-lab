# Boas Práticas de Hardening de Autenticação e Rede em Servidores Linux

Este guia reúne práticas essenciais para reduzir a superfície de ataque em serviços de autenticação e transferência de arquivos em servidores Linux.

---

## 1. Uso de Chaves SSH no Lugar de Senhas

A autenticação baseada em chaves criptográficas assimétricas elimina o risco de ataques de força bruta contra senhas no serviço SSH.

### Recomendações Práticas

1. **Prefira chaves Ed25519** (modernas, rápidas e seguras):
   ```bash
   ssh-keygen -t ed25519 -C "usuario@host"
   ```
   Proteja a chave privada com uma *passphrase* forte.

2. **Envie apenas a chave pública para o servidor:**
   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub usuario@servidor
   ```

3. **Endureça o `/etc/ssh/sshd_config`** (somente após validar o login por chave):
   ```sshconfig
   PubkeyAuthentication yes
   PasswordAuthentication no
   KbdInteractiveAuthentication no
   PermitRootLogin no
   MaxAuthTries 3
   AllowUsers operador auditor
   ```

4. **Valide e recarregue o serviço:**
   ```bash
   sudo sshd -t && sudo systemctl reload sshd
   ```

---

## 2. Uso de SFTP no Lugar de FTP

O protocolo FTP tradicional (porta 21) transmite credenciais e arquivos em texto claro, ficando exposto à interceptação (*sniffing*) e manipulação em trânsito.

### Por que migrar para SFTP?

- **Criptografia fim a fim:** o SFTP opera sobre o canal criptografado do SSH (porta 22 por padrão), protegendo tanto a autenticação quanto os dados transferidos.
- **Menor superfície de firewall:** não exige a abertura de faixas amplas de portas dinâmicas como o FTP ativo/passivo.
- **Reaproveitamento das políticas SSH:** herda autenticação por chaves, 2FA e restrições por usuário.

### Exemplo de Restrição de Usuário Apenas a SFTP (`/etc/ssh/sshd_config`)

```sshconfig
Subsystem sftp internal-sftp

Match Group sftp_users
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    AllowTcpForwarding no
    X11Forwarding no
```

> **Atenção:** desative e remova servidores FTP legados (`vsftpd`, `proftpd`) caso não sejam estritamente necessários.

---

## 3. Atualização e Endurecimento de Protocolos SMB

Versões antigas do protocolo SMB (especialmente **SMBv1 / NT1**) possuem falhas críticas de design e foram alvo de incidentes severos de segurança.

### Configurações Recomendadas no Samba (`/etc/samba/smb.conf`)

Na seção `[global]`:

```ini
[global]
   server min protocol = SMB2_10
   client min protocol = SMB2_10
   server max protocol = SMB3
   smb encrypt = required
   server signing = mandatory
   map to guest = never
```

### Pontos-Chave

- **Desative SMBv1 completamente:** garanta `server min protocol` e `client min protocol` em `SMB2_10` ou `SMB3`.
- **Habilite criptografia e assinatura:** o SMBv3 suporta criptografia nativa do tráfego (`smb encrypt = required`), protegendo os dados mesmo em redes internas compartilhadas.
- **Restrinja acesso anônimo:** evite compartilhamentos abertos (`guest ok = no`) e aplique o princípio do menor privilégio com permissões POSIX e ACLs adequadas.
- **Limite a exposição na rede:** nunca exponha a porta TCP 445 diretamente para a internet; utilize VPN ou segmentação de VLAN.

---

## 4. Autenticação em Dois Fatores (2FA / MFA)

Mesmo com chaves SSH ou senhas fortes, a autenticação multifator acrescenta uma camada independente de defesa caso uma credencial seja comprometida.

### Implementação de TOTP no SSH com PAM

1. **Instale o módulo PAM do Google Authenticator:**
   ```bash
   sudo apt update && sudo apt install -y libpam-google-authenticator
   ```

2. **Execute a configuração com o usuário desejado:**
   ```bash
   google-authenticator
   ```
   Recomendações durante o assistente:
   - Tokens baseados em tempo (TOTP): **Sim**
   - Atualizar `~/.google_authenticator`: **Sim**
   - Impedir reutilização do mesmo token: **Sim**
   - Habilitar limitação de taxa (*rate-limiting*): **Sim**

3. **Configure o PAM (`/etc/pam.d/sshd`):**
   Adicione a linha abaixo (use `nullok` apenas durante a migração controlada, removendo-o quando todos os usuários tiverem configurado o 2FA):
   ```text
   auth required pam_google_authenticator.so
   ```

4. **Combine chave pública + código TOTP no `/etc/ssh/sshd_config`:**
   ```sshconfig
   KbdInteractiveAuthentication yes
   AuthenticationMethods publickey,keyboard-interactive
   ```

5. **Guarde os códigos de emergência em local seguro** e mantenha uma sessão administrativa ativa ao testar alterações no PAM/SSH para evitar bloqueio acidental.

---

## 5. Controles Complementares

- **Limitação de taxa (*Rate Limiting*) e bloqueio automático:** combine `MaxAuthTries` com ferramentas como `fail2ban` ou regras de firewall (`nftables`/`ufw limit`) para mitigar tentativas repetidas de autenticação.
- **Monitoramento de logs:** acompanhe `/var/log/auth.log` ou `journalctl -u sshd` para identificar padrões anômalos de acesso.
- **Atualizações contínuas:** mantenha o sistema operacional, OpenSSH e Samba sempre atualizados com os patches de segurança mais recentes.
