# Tasks

## 1. Tokens CSS da leitura

- [x] 1.1 Adicionar `ARTICLE_CSS` em `views/theme.py`: um único bloco `<style>` com `--article-scale: 1.5`, `.st-key-article_reading { max-width: 70ch; margin-inline: auto; }`, escala 1,5× (`calc(<base> * var(--article-scale))`) para `h1`/`h2`/`h3`/`p`/`li`/`code`/`stCodeBlock` dentro do container, `line-height: 1.65` no corpo e override mantendo `.blog-toc li` na escala base.
- [x] 1.2 Atualizar `tests/test_theme.py` para verificar que `ARTICLE_CSS` existe em `views/theme.py`, contém `--article-scale: 1.5` e `.st-key-article_reading`, e que `<style>` continua ausente de `streamlitApp.py` e das views.

## 2. View de leitura dedicada

- [x] 2.1 Em `views/blog.py::_render_post_detail`, importar e injetar `ARTICLE_CSS` via `st.markdown(ARTICLE_CSS, unsafe_allow_html=True)` e envolver capa, título, metadados, tags, `render_toc` e `render_article_body` em `with st.container(key="article_reading")`.
- [x] 2.2 No início desse container (antes do título), renderizar `st.image(post.cover, width="stretch")` somente quando `post.cover` não for vazio; sem capa, nenhum placeholder. Verificar que o botão de voltar, o sumário e o corpo continuam funcionando dentro do container chaveado.

## 3. Testes de renderização

- [x] 3.1 Adicionar testes via `AppTest` cobrindo: artigo com capa (local ou remota) exibe um elemento de imagem adicional além do avatar da sidebar; artigo sem capa (post sintético com `cover=""`, via patch de `load_posts`/`get_post_by_slug`) não exibe imagem adicional nem placeholder; nenhuma exceção e TOC/corpo presentes nos dois casos.

## 4. Verificação integrada

- [x] 4.1 Executar `./venv/bin/pytest` completo e `./venv/bin/python scripts/validate_posts.py`; conferir visualmente `./venv/bin/streamlit run streamlitApp.py` na deep link do artigo (capa alinhada à coluna, texto 1,5×, sumário compacto, sem impacto na home/índice/portfólio/contato).

## Workflow follow-up

- Se o resultado visual parecer grande ou estreito demais, ajustar apenas `--article-scale` e `max-width` em `views/theme.py` (sem mudança de spec ou de tasks).
- Ao aprovar a implementação, arquivar a change com o workflow `openspec-archive-change` para sincronizar as specs principais.