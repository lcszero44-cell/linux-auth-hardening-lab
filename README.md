# 🛡️ Auditoria de Credenciais & Hardening de Serviços Linux (Kali Linux & Medusa Lab)

![Kali Linux](https://img.shields.io/badge/Kali_Linux-557C94?style=for-the-badge&logo=kalilinux&logoColor=white)
![Linux](https://img.shields.io/badge/Linux_Administration-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Python](https://img.shields.io/badge/Python_Defense_Demo-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Security](https://img.shields.io/badge/Blue_Team_%26_Hardening-0284C7?style=for-the-badge&logo=securityscorecard&logoColor=white)

> **Aviso Ético (Disclaimer):** Todo o conteúdo, comandos e scripts deste repositório foram desenvolvidos exclusivamente para fins educacionais em ambiente controlado de laboratório isolado (máquinas virtuais em rede *Host-Only*), seguindo as boas práticas de Ethical Hacking e Defesa Cibernética.

---

## 📌 Visão Geral do Projeto

Este repositório documenta a implementação prática de um laboratório de auditoria de credenciais e análise de superfície de ataque utilizando **Kali Linux** e a ferramenta **Medusa** contra serviços propositalmente vulneráveis (**Metasploitable 2** e **DVWA**), além de apresentar um simulador defensivo em Python (`scripts/rate_limiter_demo.py`) e um guia completo de remediação (`docs/BEST_PRACTICES.md`).

### Objetivos Técnicos Alcançados
* Configuração de topologia de rede isolada (*VirtualBox Host-Only*) entre estação de auditoria e servidor alvo;
* Mapeamento de portas e identificação de versões de serviços com **Nmap**;
* Execução controlada de testes de autenticação paralela com **Medusa** nos protocolos **FTP**, **HTTP (Formulário Web DVWA)** e **SMB** (*Password Spraying*);
* Validação pós-auditoria de acesso a compartilhamentos via **`smbclient`**;
* Análise crítica sobre controles defensivos modernos (WAF, tokens anti-CSRF, Rate Limiting, Account Lockout e MFA).

---

## 🏗️ Arquitetura do Laboratório (Rede Isolada)

```mermaid
flowchart LR
    subgraph VirtualBox["VirtualBox Host-Only Network (192.168.56.0/24)"]
        Kali["🐉 Kali Linux (Auditoria)<br/>IP: 192.168.56.101<br/>Nmap • Medusa • smbclient"]
        Target["🎯 Metasploitable 2 / DVWA<br/>IP: 192.168.56.102<br/>FTP (21) • HTTP (80) • SMB (139/445)"]
        
        Kali -->|"1. Reconhecimento (Nmap)"| Target
        Kali -->|"2. Auditoria FTP (Porta 21)"| Target
        Kali -->|"3. Formulário Web DVWA (Porta 80)"| Target
        Kali -->|"4. Password Spraying SMB (Porta 445)"| Target
    end
