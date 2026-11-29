# Estruturação On-Premises, Hardening e Auditoria Nativa

Especificação técnica dos controles implementados na infraestrutura local antes da integração com o Data Lake de segurança.

## 1. Segmentação e Active Directory (AD DS)
* **Isolamento de Domínio:** Segregação lógica entre a rede corporativa interna e estações de acesso externo para mitigação de movimentação lateral.
* **Princípio do Menor Privilégio (OUs e Grupos):**
  * `OU_OPERACIONAL_A` & `OU_OPERACIONAL_B`: Acesso restrito exclusivamente aos diretórios departamentais.
  * `OU_ADMINISTRATIVO`: Isolamento de sistemas administrativos e financeiros.
  * `OU_DIRETORIA`: Permissões de leitura global e auditoria.
  * `OU_VISITANTES`: Bloqueio de mapeamento de rede interna via GPO (`net use * /delete`).

## 2. Gestão de Identidade e Ciclo de Vida
* Padronização de contas baseada em identificador único corporativo, desvinculado de credenciais pessoais externas.
* Política de senhas com expiração a cada **90 dias**, requisitos de complexidade e alteração obrigatória no primeiro logon.
* Fluxo de offboarding com desativação imediata e movimentação para `OU_INATIVOS` para preservação de trilhas de auditoria.

## 3. Auditoria de Arquivos e Eventos Monitorados
Habilitação de *Audit File System* nos repositórios críticos (`D:\CORPORATIVO`) com foco nos seguintes **Windows Event IDs**:
* **Event ID 4663:** Tentativa de acesso ou modificação de objeto (rastreabilidade de leitura e escrita).
* **Event ID 4660:** Exclusão de objeto (indicador primário para detecção de Ransomware ou sabotagem interna).
* **Event ID 4625:** Falha de autenticação (detecção de ataques de força bruta ou *password spraying*).

## 4. Resiliência e Migração Zero-Downtime
* Armazenamento configurado em **RAID 10** para garantir alta disponibilidade de I/O e tolerância a falhas sem penalidade severa de reconstrução (*rebuild*).
* Migração de Controlador de Domínio executada via promoção de DC secundário, replicação íntegra de SYSVOL/GPOs, transferência controlada das **5 FSMO Roles** e preservação de ACLs/NTFS via `robocopy /COPYALL /ZB`.
