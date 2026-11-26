# Linux Authentication & Network Hardening Lab

Repositório de documentação técnica e estudos em Python voltado para boas práticas de segurança, autenticação e endurecimento (*hardening*) de servidores Linux.

## Estrutura do Projeto

```text
Linux-Auth-Hardening-Lab/
├── README.md
├── docs/
│   └── BEST_PRACTICES.md          # Guia de boas práticas para servidores Linux
├── scripts/
│   └── rate_limiter_demo.py       # Simulação de controle de taxa e bloqueio de login
└── samples/
    ├── usuarios_exemplo.txt       # Nomes de usuários fictícios para estudo
    └── senhas_fracas_exemplo.txt  # Exemplos didáticos de senhas fracas
```

## Conteúdo

- **Documentação Técnica ([`docs/BEST_PRACTICES.md`](docs/BEST_PRACTICES.md)):** aborda o uso de chaves SSH, substituição de FTP por SFTP, atualização e restrição de protocolos SMB (SMBv2/SMBv3) e adoção de autenticação em dois fatores (2FA).
- **Simulação de Rate Limiting ([`scripts/rate_limiter_demo.py`](scripts/rate_limiter_demo.py)):** script em Python utilizando apenas módulos da biblioteca padrão (`time` e `collections`) para demonstrar o bloqueio temporário de acesso após 3 tentativas incorretas consecutivas.
- **Arquivos de Exemplo (`samples/`):** listas curtas e puramente didáticas ilustrando nomes de usuários comuns e padrões de senhas fracas que devem ser evitados em ambientes reais.

## Como Executar o Script de Demonstração

Requer Python 3.8 ou superior:

```bash
python scripts/rate_limiter_demo.py
```

## Aviso Educacional

Todo o material presente neste repositório tem finalidade exclusivamente educacional e defensiva, destinado ao estudo de mecanismos de proteção e configuração segura de ambientes Linux.
