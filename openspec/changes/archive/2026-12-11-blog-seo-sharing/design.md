# Design

## Context

O Streamlit Cloud serve uma SPA: não há metadados Open Graph por rota e crawlers não executam o WebSocket necessário para ler `?page=blog&post=<slug>`. Hoje a URL pública diverge entre `core/config.py`/`data/profile.yaml` (`rafaeldo-infra.streamlit.app`) e `README.md` (`rafaeldoo.streamlit.app`), e `views/blog.py` monta links de compartilhamento com `profile.site_url`. Os posts Markdown já são a fonte única de conteúdo. Veja `proposal.md` para a motivação.

## Goals / Non-Goals

**Goals:**
- Eliminar a divergência de URL canônica em configuração, documentação e links gerados.
- Gerar uma vitrine estática legível por crawlers a partir dos mesmos `.md`, sem editar conteúdo duas vezes.
- Manter o app interativo no Streamlit Cloud como destino final do leitor.

**Non-Goals:**
- Implementar SSR do Streamlit, domínio próprio obrigatório ou migração do app para outro provedor.
- Alterar o motor de blog nem criar um CMS.
- Adicionar dependências ao `requirements.txt` usado pelo Cloud.

## Decisions

### 1. URL canônica única e base opcional da vitrine
- **Decisão**: `https://rafaeldoo.streamlit.app` passa a ser o valor padrão em `core/config.py`, `data/profile.yaml` e `README.md`; um campo opcional `static_site_url` (override por `st.secrets` via `STATIC_SITE_URL`) guarda a base da vitrine, com valor inicial `https://rafadoo.github.io/blogPortifolioStreamlit/`.
- **Alternativa considerada**: manter a URL em cada view. Rejeitada porque foi exatamente a causa dos links divergentes.

### 2. Vitrine gerada, nunca editada à mão
- **Decisão**: `scripts/generate_static_site.py` lê posts publicados via `core.blog_loader`, converte Markdown para HTML e grava `site/` com índice, páginas por slug e `feed.xml`; o diretório gerado não é versionado e é limpo antes de cada geração.
- **Alternativa considerada**: escrever as páginas estáticas manualmente. Rejeitada por duplicar conteúdo e criar deriva em relação ao app.

### 3. Metadados sociais apontam para a própria vitrine
- **Decisão**: `og:url`, `twitter:url` e `canonical` de cada página apontam para a URL estática daquele artigo, que contém um CTA explícito para o deep link do app. Assim o scraper social lê metadados reais; os botões de compartilhamento do app usam a URL da vitrine quando ela estiver configurada e caem para o deep link canônico quando não estiver.
- **Alternativa considerada**: apontar metadados para o app. Rejeitada porque o SPA não fornece tags e o preview social continuaria vazio.

### 4. Links relativos
- **Decisão**: todos os links internos e de assets gerados são relativos, de modo que a vitrine funcione sob o subpath do GitHub Pages sem ajustes por ambiente.
- **Alternativa considerada**: URLs absolutas montadas em tempo de geração. Rejeitada por quebrar em repositórios com subpath e domínios customizados.

### 5. Conversor Markdown declarado só no desenvolvimento
- **Decisão**: adicionar `markdown` a `requirements-dev.txt`; o gerador roda em `./venv/bin/python` localmente e, no CI, dentro de um `venv` criado pelo workflow. `requirements.txt` permanece intacto.
- **Alternativa considerada**: converter Markdown com expressões regulares. Rejeitada por risco de HTML inválido e escape incorreto.

### 6. Deploy por GitHub Actions com permissões nativas
- **Decisão**: workflow disparado em `push` na branch principal e em `workflow_dispatch`; instala dependências no venv, gera `site/` e publica via actions oficiais de Pages usando `GITHUB_TOKEN` com permissões de `pages: write` e `id-token: write`.
- **Alternativa considerada**: action de terceiros com PAT. Rejeitada por exigir segredo adicional e ampliar permissões.

## Risks / Trade-offs

- **[Base do GitHub Pages incorreta]** → valor configurável; a página gerada usa links relativos e um teste valida o formato da base.
- **[Capa com URL relativa ou ausente]** → metadados de imagem só são emitidos quando `cover` é absoluta; caso contrário são omitidos, evitando links quebrados.
- **[Duplicação de conteúdo no índice]** → a vitrine é somente leitura e gerada; nenhuma edição é feita nela.
- **[Falha no workflow]** → afeta apenas a vitrine; o deploy do Streamlit Cloud é independente.
- **[Posts sem data]** → entram no índice, mas sem `pubDate`/`lastBuildDate` inválidos no feed.

## Migration Plan

1. Alinhar a URL canônica em código, perfil, documentação e exemplo de secrets; adicionar teste de consistência.
2. Adicionar o gerador, a dependência de desenvolvimento e os testes de HTML/metadados/feed.
3. Adicionar `static_site_url` à configuração e ajustar os links de compartilhamento com fallback.
4. Habilitar GitHub Pages no repositório, adicionar o workflow e executar uma vez manualmente para validar a publicação.
5. **Rollback**: desabilitar Pages/workflow e manter o app; a URL canônica corrigida permanece.

## Open Questions

- Confirmar a base definitiva do GitHub Pages. O padrão proposto é `https://rafadoo.github.io/blogPortifolioStreamlit/`; se houver domínio customizado ou outro nome de repositório, apenas a configuração `static_site_url` muda.
- Definir se o `og:image` padrão (quando o post não tem capa) será um asset do repositório ou será omitido. A proposta atual omite.
