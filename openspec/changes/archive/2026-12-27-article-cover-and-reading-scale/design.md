# Design

## Context

Veja proposal.md (Why). Estado atual verificado:

- `views/blog.py::_render_post_detail` começa com o botão "← Voltar para todos os artigos", seguido de `st.title(post.title)`, metadata caption, tags, divisores, `render_toc(sections)` e `render_article_body(post.content)` — não há chamada a `st.image` para `post.cover`.
- `core.blog_loader` já resolve `cover` para URL `http(s)` ou caminho absoluto de arquivo local existente (change `cover-imagens-locais`), e `st.image` aceita ambos. O post ativo do repositório usa capa local (`posts/images/capa_assistentes-rag-multi-contexto.png`).
- `views/theme.py` concentra `GLOBAL_CSS`, injetado por `streamlitApp.py`; `tests/test_theme.py` garante que `streamlitApp.py` e nenhuma view contêm `<style>` literal. O arquivo já usa o padrão `.st-key-contact_hp_website` para estilizar um elemento chaveado pelo Streamlit.
- O app roda com `st.set_page_config(layout="wide")` e `.block-container` com padding lateral de 5rem, portanto o texto do artigo ocupa toda a largura larga.
- `AppTest` expõe as imagens renderizadas em `at.image` (inclui o avatar da sidebar, hoje 1 elemento); a vitrine estática (`scripts/generate_static_site.py`) já exibe a capa e fica fora do escopo.

## Goals / Non-Goals

**Goals:**
- Capa visível na leitura dedicada do app, para capas remotas e locais, sem placeholder quando ausente.
- Tipografia do artigo ampliada em 50% de forma declarativa (`--article-scale: 1.5`), com entrelinha e coluna de leitura confortáveis.
- Isolamento total dos estilos à área de leitura, preservando a identidade minimalista do restante do app.

**Non-Goals:**
- Mudar a escala global do tema (`.streamlit/config.toml` ou `GLOBAL_CSS`), botões, navegação, sidebar, cards ou blocos de compartilhamento.
- Alterar a vitrine estática (`site/`), que já exibe a capa no corpo do artigo.
- Exibir imagens locais referenciadas dentro do Markdown do corpo (o `st.markdown` do app não serve arquivos locais; demanda suporte do motor de renderização, fora desta change).

## Decisions

### 1. Posição e renderização da capa

Dentro da área de leitura, **antes do título** (após o botão de voltar): `st.image(post.cover, width="stretch")` somente quando `post.cover` não for vazio. Racional: alinha a capa à coluna de leitura e evita o `use_container_width` deprecado. Sem capa, nenhum elemento ou fallback é renderizado — o fallback neutro permanece apenas nos cards da home/índice, onde há o grid de capas.

### 2. Isolamento via `ARTICLE_CSS` + container chaveado

Adicionar `ARTICLE_CSS` em `views/theme.py` (contendo o único `<style>` novo) e injetá-lo somente em `_render_post_detail` via `st.markdown(ARTICLE_CSS, unsafe_allow_html=True)`. Envolver capa, título, metadados, TOC e corpo em `with st.container(key="article_reading")`: o Streamlit aplica a classe `.st-key-article_reading` ao container, permitindo seletores CSS sem HTML frágil de abertura/fechamento entre blocos `st.*`. Racional: mantém o invariante testado de que nenhum `<style>` é duplicado nas views e reutiliza padrão já presente no projeto (`.st-key-contact_hp_website`). Alternativa rejeitada: `<div class="article-reading">` aberto e fechado em `st.markdown` separados — DOM instável entre reruns do Streamlit.

### 3. Escala 1,5× declarativa e coluna de leitura

`ARTICLE_CSS` define `--article-scale: 1.5` e aplica dentro de `.st-key-article_reading`:
- `.st-key-article_reading { max-width: 70ch; margin-inline: auto; }` — coluna centralizada de ~70 caracteres;
- `h1` (`st.title`), `h2`, `h3`, `p`, `li`, `code`/`stCodeBlock` com `font-size: calc(<base> * var(--article-scale)) !important` (base: 2.25rem/1.5rem/1.25rem/1rem/0.9rem) e `line-height: 1.65` no corpo;
- override específico `.st-key-article_reading .blog-toc li` mantendo o sumário em escala base (~0,95rem) para não competir com o texto;
- caption de metadados permanece na escala padrão do app (informação acessória).

Racional: valores em `rem` evitam composição multiplicada de `em` em containers aninhados; a variável `--article-scale` deixa o fator 50% explícito e ajustável em um único ponto. Alternativa rejeitada: `font-size: 150%` no `.block-container` — sobrescreve menus, botões e cards da própria página.

### 4. Verificabilidade

- `tests/test_theme.py`: `ARTICLE_CSS` está em `views/theme.py`, nenhum `<style>` em `streamlitApp.py` ou `views/*.py`, presença de `--article-scale: 1.5` e `.st-key-article_reading`.
- `tests/test_blog_editorial.py` (ou AppTest dedicado): deep link de artigo com capa gera um elemento de imagem além do avatar da sidebar; artigo sem capa (post sintético via patch de `load_posts`/`get_post_by_slug`) não gera imagem adicional; nenhuma exceção e TOC/corpo preservados.

## Risks / Trade-offs

- [Tipografia 1,5× em blocos de código longos] → Streamlit já rola blocos `stCodeBlock` horizontalmente; escala do código fica em `0.9rem × 1,5` (ligeiramente abaixo do corpo) para reduzir quebra.
- [Seletor `.st-key-article_reading` depende da convenção de DOM do Streamlit] → padrão já usado no projeto e coberto por testes existentes de key-based CSS; se o Streamlit mudar a convenção, o ajuste fica isolado em `views/theme.py` e `views/blog.py`.
- [Capa grande no topo empurra o texto para baixo em telas pequenas] → `width="stretch"` dentro da coluna de 70ch mantém proporção responsiva; sem altura fixa.
- [Depreciações pré-existentes do Streamlit (`use_container_width`, `st.components.v1.html`)] → o código novo usa `width="stretch"`; a limpeza das chamadas antigas fica fora desta change.

## Migration Plan

1. `views/theme.py` (`ARTICLE_CSS`) → `views/blog.py` (container chaveado + `st.image`) → testes → verificação completa.
2. `./venv/bin/pytest` após cada etapa. Sem migração de dados, posts, YAML ou segredos; rollback trivial via `git revert`.

## Open Questions

- Nenhum. O fator `1.5` e a coluna `70ch` ficam centralizados em `ARTICLE_CSS` para ajuste visual fino após a implementação, sem alterar contratos ou tasks.