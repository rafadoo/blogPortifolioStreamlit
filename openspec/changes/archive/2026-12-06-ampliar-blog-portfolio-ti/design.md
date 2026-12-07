# Design

## Context

O repositório atual (`blogPortifolioStreamlit`) é uma aplicação Streamlit modular (`streamlitApp.py` + `views/` + `posts/`) direcionada ao Streamlit Community Cloud. Hoje utiliza `streamlit==1.31.0` e `streamlit-option-menu==0.3.6`, lê arquivos Markdown diretamente via `os.listdir("posts")`, renderiza portfólio estático em Python (`views/portfolio.py`, além de manter `views/portifolio.py` órfão) e usa um formulário HTML injetado com `FormSubmit` em `views/contato.py`.

Consulte `proposal.md` para a lista completa de falhas encontradas na auditoria e motivação.

## Goals / Non-Goals

**Goals:**
- Unificar configuração de perfil/marca e remover duplicações e URLs conflitantes (`rafadoo` vs `rafaeldooubuntu`, LinkedIn placeholder).
- Garantir compatibilidade estável com Streamlit Cloud por meio de `.streamlit/config.toml` e atualização para versão suportada do Streamlit (>= 1.37.0) com `st.query_params` e `AppTest`.
- Tornar blog e portfólio orientados a dados (Markdown + YAML frontmatter em `posts/`, catálogo estruturado em `data/projects.yaml`) com busca, filtros, deep linking e CTAs de conversão.
- Substituir o formulário HTML inseguro por `st.form` nativo com validação, cooldown de sessão e envio via `st.secrets`.
- Estabelecer cobertura automatizada com `pytest` na `./venv`.

**Non-Goals:**
- Construção de banco de dados relacional externo ou painel administrativo autenticado (o conteúdo continuará versionado no Git via Markdown/YAML, ideal para Streamlit Cloud stateless).
- Criação de servidor HTTP separado ou SSR fora do runtime do Streamlit (limitações de meta tags Open Graph dinâmicas por rota do Streamlit Cloud são conhecidas e endereçadas via links compartilháveis e título dinâmico da página).

## Decisions

### 1. Camada de núcleo (`core/`) separada das views (`views/`)
- **Decisão**: Introduzir um pacote `core/` com módulos puros e testáveis (`core/config.py`, `core/blog_loader.py`, `core/portfolio_loader.py`, `core/contact_service.py`), deixando `views/` focado apenas em apresentação Streamlit.
- **Alternativa considerada**: Manter lógica de parsing e envio dentro de `views/blog.py` e `views/contato.py`. Rejeitada porque acopla regras de negócio à UI do Streamlit, dificultando testes unitários rápidos com `pytest`.

### 2. Roteamento via `st.query_params` mantendo navegação horizontal clara
- **Decisão**: Sincronizar `page` (`inicio`, `blog`, `portfolio`, `contato`), `post` (`<slug>`) e `project` (`<slug>`) usando `st.query_params` (disponível nativamente a partir do Streamlit 1.30+, estável em >= 1.37). Na navegação principal, utilizar componente consistente com tema escuro definido em `.streamlit/config.toml` (mantendo `streamlit-option-menu` atualizado ou navegação nativa estilizada com índice controlado por `query_params`).
- **Alternativa considerada**: Multi-page app nativo com diretório `pages/` e `st.navigation`. Mantemos o menu horizontal superior via `streamlitApp.py` para preservar a identidade visual de portal/portfólio solicitada, mas controlando o estado inicial e transições pelo `st.query_params` para garantir links compartilháveis.

### 3. Metadados em YAML Frontmatter nos posts e `data/projects.yaml` para portfólio
- **Decisão**: Usar `PyYAML` (`yaml.safe_load`) para ler cabeçalho `--- ... ---` nos `.md` de `posts/` e o catálogo `data/projects.yaml`. Posts sem frontmatter continuam funcionando via extração de primeiro H1 e prefixo `YYYY-MM-DD-` quando válido; posts sem data válida (como `exemplo.md`) ficam ao final da lista.
- **Alternativa considerada**: JSON ou TOML em cada post. YAML frontmatter é o padrão universal de blogs estáticos/Markdown (Hugo, Jekyll, MkDocs), facilitando edição manual e futura migração.

### 4. Envio de formulário via `st.form` + `requests` (Webhook / FormSubmit API ou SMTP) via `st.secrets`
- **Decisão**: Validar campos em Python (`core/contact_service.py`), aplicar honeypot + cooldown em `st.session_state` e enviar via webhook configurado em `st.secrets["CONTACT_WEBHOOK_URL"]` (compatível com n8n — alinhado à stack do autor! — Discord/Slack, Formspree/FormSubmit endpoint) ou fallback SMTP (`st.secrets["SMTP_*"]`). Quando nenhum segredo estiver configurado (ex.: ambiente local de desenvolvimento), exibir aviso claro sem quebrar o app e manter links diretos (Calendly, LinkedIn, GitHub).
- **Alternativa considerada**: Manter `<form action="https://formsubmit.co/...">` com `_captcha=false`. Rejeitada por expor o e-mail pessoal no HTML, desabilitar proteção anti-bot e perder controle de estado/feedback dentro do Streamlit.

### 5. Separação de dependências de runtime e desenvolvimento
- **Decisão**: Manter `requirements.txt` enxuto para o deploy no Streamlit Cloud (`streamlit>=1.37.0`, `streamlit-option-menu>=0.4.0`, `PyYAML>=6.0`, `requests>=2.31.0`) e adicionar `requirements-dev.txt` contendo `-r requirements.txt` e `pytest>=8.0.0`, instalando ambos na `./venv` local para cumprir `./venv/bin/pytest`.

## Risks / Trade-offs

- **Limitação de SEO / Open Graph no Streamlit Cloud** → O Streamlit serve um único `index.html` SPA; crawlers sociais não executam WebSocket para ler `?page=blog&post=...`. Mitigação: incluir resumo copiável / botões de compartilhamento formatados para LinkedIn e WhatsApp e manter `README.md` / página inicial bem estruturados.
- **Possível conflito de estado entre `option_menu` e `st.query_params` em reruns** → `streamlit-option-menu` usa estado próprio de componente (`manual_select` / `key`). Mitigação: mapear explicitamente o índice inicial a partir de `st.query_params.get("page")` e atualizar `st.query_params` apenas quando houver mudança real de página, evitando loops de rerun; validar via `AppTest`.
- **Links externos do autor (`github.com/rafadoo/` vs `rafaeldooubuntu` e `linkedin.com/in/seu-usuario`)** → Como há divergência no código atual, o arquivo central `data/profile.yaml` (ou `core/config.py`) deixará esses campos claramente parametrizados (e permitiremos override via `st.secrets`), destacando na revisão da especificação qual URL oficial deve prevalecer.

## Migration Plan

1. Instalar dependências atualizadas e `pytest` exclusivamente em `./venv/bin/pip`.
2. Criar `.streamlit/config.toml`, `data/profile.yaml`, `data/projects.yaml` e os módulos em `core/`.
3. Atualizar os posts existentes em `posts/` com frontmatter YAML (preservando `exemplo.md` ou adicionando frontmatter opcional para testar ambos os caminhos nos testes).
4. Refatorar `streamlitApp.py` e `views/` (`home.py`, `blog.py`, `portfolio.py`, `contato.py`) e remover `views/portifolio.py`.
5. Executar `./venv/bin/pytest` e validar renderização de todas as páginas e fluxos via `AppTest`.
6. **Rollback**: Como todas as alterações são versionadas em Git e sem banco externo, qualquer reversão é feita via `git revert` ou restauração do commit anterior no Streamlit Cloud.

## Open Questions

- Qual é o handle oficial definitivo para GitHub (`github.com/rafadoo/` ou `github.com/rafaeldooubuntu`) e a URL real do LinkedIn para substituir `https://linkedin.com/in/seu-usuario` em `data/profile.yaml`? (Pode ser ajustado antes ou logo após a aprovação da especificação.)
