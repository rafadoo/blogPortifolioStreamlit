# Rafael do Ó - Portfolio & Infra Solutions

Bem-vindo ao meu ecossistema digital. Este projeto é mais do que um portfólio; é uma plataforma modular em **Python** e **Streamlit** para divulgação profissional em TI, estudos de caso e artigos técnicos sobre **Open Source**, **IA Generativa (RAG)**, **Automação** e **Infraestrutura Escalável**.

## Links Oficiais
- **Live Demo:** [rafaeldoo.streamlit.app](https://rafaeldoo.streamlit.app)
- **GitHub:** [github.com/rafadoo](https://github.com/rafadoo)
- **Agendamento:** [calendly.com/rafaeldooubuntu](https://calendly.com/rafaeldooubuntu)

## Stack Tecnológica
- **Linguagem:** Python 3.10+
- **Frontend/UI:** Streamlit (`>= 1.37.0`) & Streamlit Option Menu
- **Dados & Configuração:** PyYAML (`data/profile.yaml`, `data/projects.yaml` e frontmatter em `posts/*.md`)
- **Integrações:** Webhook HTTP (`requests` — ex.: n8n) ou SMTP configuráveis via `st.secrets`
- **Testes:** `pytest` com testes unitários e de integração (`streamlit.testing.v1.AppTest`)

## Estrutura do Projeto
```text
├── .streamlit/
│   ├── config.toml               # Tema escuro padrão para Streamlit Cloud
│   └── secrets.toml.example      # Modelo opcional de segredos de contato/links
├── core/
│   ├── config.py                 # Perfil, secrets e URL canônica/vitrine estática
│   ├── blog_loader.py            # Motor de posts Markdown + metadados editoriais
│   ├── post_authoring.py         # Slug, rascunho, validação e publicação locais
│   ├── editorial.py              # Relacionados e navegação anterior/próxima
│   ├── portfolio_loader.py       # Catálogo de projetos e filtros por pilar/stack
│   └── contact_service.py        # Validação, anti-spam (honeypot/cooldown) e envio
├── data/
│   ├── profile.yaml              # Identidade, canais oficiais e destaques de atuação
│   └── projects.yaml             # Estudos de caso estruturados do portfólio
├── docs/
│   ├── tutorial-postagem.md      # Tutorial completo de criação e publicação de posts
│   └── tutorial-automacao-github-pages.md # Ativação e uso da automação do GitHub Pages
├── posts/                        # Artigos técnicos em Markdown (.md)
├── scripts/                      # new_post.py, validate_posts.py, publish.py, gerador da vitrine
├── views/
│   ├── home.py                   # Proposta de valor + últimos artigos
│   ├── blog.py                   # Busca, filtros e leitura dedicada (?page=blog&post=...)
│   ├── components.py             # Card de post, índice e cópia de link
│   ├── theme.py                  # Tokens CSS compartilhados
│   ├── portfolio.py              # Cases filtráveis (?page=portfolio&project=...)
│   └── contato.py                # Formulário nativo (st.form) e canais oficiais
├── .github/workflows/            # Publicação automática da vitrine no GitHub Pages
├── tests/                        # Suíte pytest (unitários + AppTest)
├── streamlitApp.py               # Orquestrador e roteamento via st.query_params
├── requirements.txt              # Dependências de produção (Streamlit Cloud)
└── requirements-dev.txt          # Dependências de produção + pytest + markdown
```

## Execução Local (`./venv`)

Instale as dependências de desenvolvimento no ambiente virtual do projeto e inicie a aplicação:

```bash
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/streamlit run streamlitApp.py
```

## Como Criar Novos Posts no Blog

O fluxo é **escrever → validar → publicar → commitar**. Veja o **[tutorial completo de postagem](docs/tutorial-postagem.md)** com exemplos, configuração de capa/destaque, validação e solução de problemas. Todos os comandos usam a venv local:

```bash
# 1. Escrever: cria posts/YYYY-MM-DD-slug.md com published: false e seções iniciais
./venv/bin/python scripts/new_post.py "Título do Artigo"

# 2. Editar o arquivo gerado (frontmatter + corpo) e validar o acervo
./venv/bin/python scripts/validate_posts.py

# 3. Publicar: troca published para true e define date como hoje
./venv/bin/python scripts/publish.py slug-do-artigo

# 4. Commitar: o push dispara o redeploy no Streamlit Cloud
git add posts/
git commit -m "Publicar post: slug-do-artigo"
git push
```

O contrato de frontmatter está em `posts/_template.md.example`:

```yaml
---
title: "Título do Artigo"
date: 2026-03-01          # data de publicação (ISO)
category: "IA & RAG"
tags: ["Llama 3", "Docker", "Linux"]
summary: "Resumo exibido na listagem do blog."
published: false
featured: false           # opcional: fixa no topo do índice
cover: ""                 # opcional: URL absoluta http(s) ou caminho local relativo a posts/ (ex.: "images/capa.png")
updated: 2026-03-10       # opcional: data da última revisão (ISO)
---
```

- `featured: true` fixa o artigo no topo do índice do blog; `cover` aceita uma URL absoluta de imagem ou um caminho local relativo a `posts/` (convenção `images/...`, com o arquivo versionado no repositório); `updated` registra a data da última revisão — todos são opcionais e posts antigos continuam válidos sem eles.
- A validação também roda dentro de `./venv/bin/pytest`, apontando arquivo e problema em caso de erro.
- Slugs são normalizados (minúsculas, sem acentos, hífens simples) e duplicatas são rejeitadas.
- Posts legados sem frontmatter continuam suportados com ordenação após os artigos datados.
- Cada artigo possui link direto compartilhável em `/?page=blog&post=<slug>`.

## Vitrine Estática (SEO e compartilhamento)

O Streamlit Cloud serve uma SPA, que não fornece metadados por artigo para redes sociais e buscadores. O gerador converte os mesmos `.md` de `posts/` em uma vitrine estática mínima (índice, página por artigo com a capa no corpo quando declarada, `feed.xml` com Open Graph/Twitter/canonical). Capas locais são copiadas para a página do artigo e viram URL absoluta nos metadados sociais:

```bash
./venv/bin/python scripts/generate_static_site.py
```

A saída fica em `site/` (gerada, não versionada) e é publicada no GitHub Pages pelo workflow `.github/workflows/publish-static-site.yml` a cada push na branch principal. A base padrão é `https://rafadoo.github.io/blogPortifolioStreamlit/` e pode ser alterada via `--static-site-url` ou pelo segredo `STATIC_SITE_URL` no Streamlit Cloud; os links internos gerados são relativos, então funcionam sob o subpath do repositório. O app continua no Streamlit Cloud e os botões de compartilhamento usam a URL da vitrine quando ela está configurada, com fallback para `/?page=blog&post=<slug>`.

Veja o **[tutorial de automação do GitHub Pages](docs/tutorial-automacao-github-pages.md)** para ativar o Pages (*Source: GitHub Actions*), configurar o ruleset da `main`, disparar o workflow manualmente e solucionar falhas de publicação.

## Como Adicionar Cases no Portfólio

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

## Configuração Opcional de `st.secrets` (Streamlit Cloud)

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

## Testes Automatizados

Execute toda a suíte de testes unitários e de integração com:

```bash
./venv/bin/pytest
```
