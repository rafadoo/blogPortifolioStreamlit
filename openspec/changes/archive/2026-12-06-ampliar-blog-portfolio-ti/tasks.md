# Tasks

## 1. Ambiente, Tema e Configuração Centralizada

- [x] 1.1 Atualizar `requirements.txt` (`streamlit>=1.37.0`, `streamlit-option-menu>=0.4.0`, `PyYAML>=6.0`, `requests>=2.31.0`), criar `requirements-dev.txt` com `pytest>=8.0.0`, e instalar via `./venv/bin/pip install -r requirements-dev.txt` verificando que `./venv/bin/pytest --version` executa sem erros.
- [x] 1.2 Criar `.streamlit/config.toml` com tema escuro alinhado à paleta `#00d4ff` e `.streamlit/secrets.toml.example` documentando chaves opcionais de contato (`CONTACT_WEBHOOK_URL`, `SMTP_*`), verificando o parsing TOML com `./venv/bin/python`.
- [x] 1.3 Criar `data/profile.yaml` e `core/config.py` centralizando identidade do autor, avatar único, favicon (`page_icon`), links oficiais (GitHub, LinkedIn, Calendly, site público) e destaques reais de atuação; incluir testes unitários em `tests/test_config.py` e validar com `./venv/bin/pytest tests/test_config.py`.
- [x] 1.4 Remover o módulo obsoleto `views/portifolio.py` e atualizar `views/home.py` e a sidebar de `streamlitApp.py` para consumir `core/config.py` (substituindo métricas estáticas fictícias de "Status da Infra" por disponibilidade e pilares reais).

## 2. Motor de Blog Markdown (`core/blog_loader.py` e `views/blog.py`)

- [x] 2.1 Implementar `core/blog_loader.py` com descoberta de `posts/` relativa à raiz do projeto, parsing de frontmatter YAML (`title`, `date`, `summary`, `tags`, `category`, `published`), fallback seguro para posts legados sem frontmatter, extração sem duplicação do H1, cálculo de tempo estimado de leitura e ordenação cronológica real (posts sem data ao final).
- [x] 2.2 Adicionar testes unitários em `tests/test_blog_loader.py` cobrindo CWD arbitrário, frontmatter válido, fallback legado (`exemplo.md` vs `2026-02-25-ia-sem-cloud.md`), exclusão de rascunhos (`published: false`), filtro por busca/tag e lookup por slug; validar com `./venv/bin/pytest tests/test_blog_loader.py`.
- [x] 2.3 Atualizar `posts/` existentes com frontmatter YAML coerente (mantendo ao menos um cenário compatível nos testes) e refatorar `views/blog.py` com busca textual, filtro por categoria/tag, visualização dedicada por slug (`?page=blog&post=<slug>`), links de compartilhamento e CTA de consultoria ao final do artigo.

## 3. Portfólio Orientado a Dados (`core/portfolio_loader.py` e `views/portfolio.py`)

- [x] 3.1 Criar `data/projects.yaml` estruturando os cases de TI (IA & RAG, Automação n8n, Odoo ERP, Nextcloud/Self-Hosting, Bancos de Dados) com `slug`, `title`, `category`, `summary`, `problem`, `solution`, `stack`, `impact` e links opcionais, e implementar `core/portfolio_loader.py` com suporte a filtros e lookup por slug.
- [x] 3.2 Criar testes unitários em `tests/test_portfolio_loader.py` validando carregamento, fallback quando catálogo ausente/vazio, filtragem por pilar/tecnologia e lookup por slug; validar com `./venv/bin/pytest tests/test_portfolio_loader.py`.
- [x] 3.3 Refatorar `views/portfolio.py` para renderizar os cases de `data/projects.yaml` com filtros interativos, destaque via `?page=portfolio&project=<slug>` e CTA direcionando para agendamento/contato.

## 4. Captura de Leads Segura e Roteamento Global (`core/contact_service.py`, `views/contato.py`, `streamlitApp.py`)

- [x] 4.1 Implementar `core/contact_service.py` com validação de campos (nome, e-mail, serviço, mensagem), detecção de honeypot, controle de cooldown por sessão e despacho configurável via webhook (`CONTACT_WEBHOOK_URL`) ou SMTP em `st.secrets`, com fallback gracioso quando segredos não estiverem configurados; cobrir todos os cenários em `tests/test_contact_service.py` e validar com `./venv/bin/pytest tests/test_contact_service.py`.
- [x] 4.2 Refatorar `views/contato.py` para usar `st.form` nativo (removendo `<form>` HTML cru com `_captcha=false` e e-mail exposto) e exibir canais oficiais provenientes de `core/config.py`.
- [x] 4.3 Refatorar `streamlitApp.py` para roteamento bidirecional via `st.query_params` (`page`, `post`, `project`) com fallback seguro para parâmetros inválidos, favicon configurado e CSS compatível com `.streamlit/config.toml`.

## 5. Verificação Integrada e Documentação

- [x] 5.1 Criar testes de integração com `streamlit.testing.v1.AppTest` em `tests/test_app_navigation.py` validando renderização das 4 seções, deep links `?page=blog&post=...` e `?page=portfolio&project=...`, e submissão/validação do formulário de contato; executar `./venv/bin/pytest` completo sem falhas.
- [x] 5.2 Atualizar `README.md` com a nova estrutura do projeto, instruções de criação de posts/cases, configuração opcional de `st.secrets` para Streamlit Cloud e comando de execução de testes (`./venv/bin/pytest`).
