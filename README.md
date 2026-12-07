# Rafael do Ó - Portfolio & Infra Solutions

Bem-vindo ao meu ecossistema digital. Este projeto é mais do que um portfólio; é uma plataforma modular em **Python** e **Streamlit** para divulgação profissional em TI, estudos de caso e artigos técnicos sobre **Open Source**, **IA Generativa (RAG)**, **Automação** e **Infraestrutura Escalável**.

## 🌐 Links Oficiais
- **Live Demo:** [rafaeldo-infra.streamlit.app](https://rafaeldoo.streamlit.app)
- **GitHub:** [github.com/rafadoo](https://github.com/rafadoo)
- **Agendamento:** [calendly.com/rafaeldooubuntu](https://calendly.com/rafaeldooubuntu)

## 🛠️ Stack Tecnológica
- **Linguagem:** Python 3.10+
- **Frontend/UI:** Streamlit (`>= 1.37.0`) & Streamlit Option Menu
- **Dados & Configuração:** PyYAML (`data/profile.yaml`, `data/projects.yaml` e frontmatter em `posts/*.md`)
- **Integrações:** Webhook HTTP (`requests` — ex.: n8n) ou SMTP configuráveis via `st.secrets`
- **Testes:** `pytest` com testes unitários e de integração (`streamlit.testing.v1.AppTest`)

## 📁 Estrutura do Projeto
```text
├── .streamlit/
│   ├── config.toml               # Tema escuro padrão para Streamlit Cloud
│   └── secrets.toml.example      # Modelo opcional de segredos de contato/links
├── core/
│   ├── config.py                 # Carregamento centralizado de perfil e secrets
│   ├── blog_loader.py            # Motor de posts Markdown + YAML frontmatter
│   ├── portfolio_loader.py       # Catálogo de projetos e filtros por pilar/stack
│   └── contact_service.py        # Validação, anti-spam (honeypot/cooldown) e envio
├── data/
│   ├── profile.yaml              # Identidade, canais oficiais e destaques de atuação
│   └── projects.yaml             # Estudos de caso estruturados do portfólio
├── posts/                        # Artigos técnicos em Markdown (.md)
├── views/
│   ├── home.py                   # Proposta de valor e stack de infraestrutura
│   ├── blog.py                   # Busca, filtros, leitura dedicada (?page=blog&post=...)
│   ├── portfolio.py              # Cases filtráveis (?page=portfolio&project=...)
│   └── contato.py                # Formulário nativo (st.form) e canais oficiais
├── tests/                        # Suíte pytest (unitários + AppTest)
├── streamlitApp.py               # Orquestrador e roteamento via st.query_params
├── requirements.txt              # Dependências de produção (Streamlit Cloud)
└── requirements-dev.txt          # Dependências de produção + pytest
```

## 🚀 Execução Local (`./venv`)

Instale as dependências de desenvolvimento no ambiente virtual do projeto e inicie a aplicação:

```bash
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/streamlit run streamlitApp.py
```

## 📝 Como Criar Novos Posts no Blog

Adicione um arquivo `.md` em `posts/` (preferencialmente `YYYY-MM-DD-slug-do-artigo.md`) com frontmatter YAML:

```markdown
---
title: "Título do Artigo"
date: 2026-03-01
category: "IA & RAG"
tags: ["Llama 3", "Docker", "Linux"]
summary: "Resumo exibido na listagem do blog."
published: true
---

Texto do artigo em Markdown...
```

- Defina `published: false` para manter o artigo como rascunho oculto da listagem pública.
- Posts legados sem frontmatter continuam suportados com ordenação após os artigos datados.
- Cada artigo possui link direto compartilhável em `/?page=blog&post=<slug>`.

## 💼 Como Adicionar Cases no Portfólio

Adicione um novo item na lista `projects:` em `data/projects.yaml`:

```yaml
  - slug: "meu-novo-case"
    title: "Título do Estudo de Caso"
    category: "Automação"
    summary: "Resumo executivo da solução."
    problem: "Desafio de negócio enfrentado pelo cliente."
    solution: "Arquitetura técnica implementada."
    stack:
      - "n8n"
      - "Docker"
      - "PostgreSQL"
    impact:
      - "Resultado mensurável entregue"
    repo_url: "https://github.com/rafadoo"
    demo_url: ""
    featured: true
    published: true
```

Cada estudo de caso pode ser compartilhado diretamente via `/?page=portfolio&project=<slug>`.

## 🔐 Configuração Opcional de `st.secrets` (Streamlit Cloud)

A aplicação funciona normalmente sem segredos configurados (exibindo canais diretos de agendamento e GitHub no formulário de contato). Para habilitar o envio automático de leads:

1. No ambiente local, copie `.streamlit/secrets.toml.example` para `.streamlit/secrets.toml` (não versionado no Git).
2. No **Streamlit Cloud**, abra **App settings → Secrets** e configure uma das opções:
   - **Webhook (recomendado — ex.: n8n):**
     ```toml
     CONTACT_WEBHOOK_URL = "https://seu-n8n.exemplo.com/webhook/contato-portfolio"
     ```
   - **SMTP:**
     ```toml
     SMTP_HOST = "smtp.exemplo.com"
     SMTP_PORT = 587
     SMTP_USER = "usuario@exemplo.com"
     SMTP_PASSWORD = "sua-senha-de-aplicativo"
     SMTP_FROM = "noreply@exemplo.com"
     SMTP_TO = "destino@exemplo.com"
     ```
   - **Overrides opcionais de perfil:** `SITE_URL` e `LINKEDIN_URL`.

## 🧪 Testes Automatizados

Execute toda a suíte de testes unitários e de integração com:

```bash
./venv/bin/pytest
```
