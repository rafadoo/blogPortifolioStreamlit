# Proposal

## Why

A auditoria do código atual revelou falhas estruturais, bugs de ordenação/roteamento e limitações funcionais que impedem o projeto de operar de forma confiável no Streamlit Cloud como blog técnico e ferramenta de divulgação profissional em TI. Entre os problemas críticos estão código morto duplicado (`views/portifolio.py`), links quebrados ou inconsistentes (`linkedin.com/in/seu-usuario`, divergência entre `github.com/rafadoo/` e `github.com/rafaeldooubuntu`), ordenação incorreta de artigos (`exemplo.md` acima de posts datados), ausência de deep linking por URL para compartilhamento de artigos, ausência de tema explícito (`.streamlit/config.toml`), métricas de infraestrutura fictícias na sidebar, formulário de contato via HTML cru com `_captcha=false` e ausência total de testes automatizados (`pytest`).

## What Changes

- **Configuração centralizada, tema e navegação com deep linking**:
  - Centralizar dados de perfil, canais sociais, favicon e links de agendamento em módulo/configuração única, eliminando duplicações e inconsistências.
  - Adicionar `.streamlit/config.toml` com tema consistente para Streamlit Cloud, corrigir `page_icon` e substituir as métricas estáticas fictícias de "Status da Infra" por indicadores reais de atuação/disponibilidade.
  - Implementar sincronização de rotas e itens selecionados via `st.query_params` (`?page=...`, `&post=...`, `&project=...`) permitindo compartilhamento direto de artigos e projetos.
  - **BREAKING**: Remover o módulo obsoleto `views/portifolio.py` e atualizar `requirements.txt` (Streamlit moderno compatível com `st.query_params` e `AppTest`, além de `PyYAML` e `pytest` para validação).
- **Motor de blog Markdown com metadados, busca e leitura dedicada**:
  - Suportar YAML frontmatter (`title`, `date`, `summary`, `tags`, `category`, `published`) com fallback seguro para posts legados sem frontmatter, resolvendo caminhos a partir da raiz do projeto.
  - Ordenar artigos cronologicamente por data real de publicação (mais recentes primeiro), remover H1 duplicado no corpo, calcular tempo estimado de leitura e ocultar rascunhos (`published: false`).
  - Adicionar busca textual, filtro por categoria/tag, visualização dedicada por slug via URL e botões de compartilhamento/CTA ao final de cada artigo.
- **Portfólio orientado a dados e cases de TI**:
  - Migrar projetos e serviços de texto estático em `views/portfolio.py` para catálogo estruturado em arquivo de dados (`data/projects.yaml`), com problema, arquitetura, stack, resultados entregues e links de repositório/demo.
  - Permitir filtragem por pilar/tecnologia e link direto para cada case.
- **Captura de leads e contato segura e validada**:
  - Substituir o `<form>` HTML com `_captcha=false` por `st.form` nativo com validação de campos, proteção anti-spam em sessão e envio server-side configurável via `st.secrets` (webhook ou e-mail), sem expor endereço pessoal no HTML.
- **Suíte de testes automatizados (`pytest`)**:
  - Criar testes unitários e de renderização (`AppTest`) cobrindo parsing/ordenação do blog, carregamento do portfólio, roteamento via query params e validação do formulário de contato.

## Capabilities

### New Capabilities
- `site-navigation-and-config`: Configuração centralizada de identidade/marca, tema do Streamlit Cloud, remoção de código morto e roteamento bidirecional com `st.query_params`.
- `markdown-blog-engine`: Leitura segura de posts Markdown com frontmatter YAML e fallback legado, ordenação cronológica real, busca/filtros por tag, visualização dedicada por slug e compartilhamento.
- `portfolio-showcase`: Catálogo estruturado de cases e soluções de TI carregado de dados externos, com filtros por pilar/tecnologia, detalhamento técnico e links de conversão.
- `lead-capture-and-contact`: Formulário nativo de contato com validação, proteção anti-abuso e despacho configurável via `st.secrets` integrado aos canais oficiais.

### Modified Capabilities
<!-- Nenhuma especificação existente encontrada em openspec/specs/. -->

## Impact

- **Arquivos modificados/criados**: `streamlitApp.py`, `requirements.txt`, `.streamlit/config.toml`, `views/home.py`, `views/blog.py`, `views/portfolio.py`, `views/contato.py`, novo pacote utilitário/dados (`core/` e `data/`), remoção de `views/portifolio.py` e adição de `tests/`.
- **Dependências**: Atualização do `streamlit` (>= 1.37.0 para `st.query_params` e `streamlit.testing.v1.AppTest` estáveis), adição de `PyYAML` para frontmatter/catálogo e `pytest` (em `requirements-dev.txt` ou `requirements.txt` conforme estratégia de ambiente).
- **Deploy Streamlit Cloud**: Passa a requerer apenas configuração opcional de `st.secrets` caso o envio de formulário via webhook/SMTP seja habilitado; funciona com fallback informativo sem segredos configurados.
