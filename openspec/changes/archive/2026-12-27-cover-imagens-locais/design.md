# Design

## Context

Veja proposal.md (Why). Estado atual verificado no código:

- `core/blog_loader.py::_parse_cover(value)` aceita somente `http://`/`https://`; qualquer outro valor vira `""` (descarte silencioso). `BlogPost.cover` é `str` em dataclass frozen.
- `views/components.py::render_post_card` faz `st.image(post.cover, use_container_width=True)` — `st.image` já aceita caminhos locais, então a view não precisa mudar.
- `scripts/generate_static_site.py::_absolute_cover` refiltra http(s) para `og:image`/`twitter:image`; o gerador faz `shutil.rmtree` na saída a cada execução e publica tudo via GitHub Pages.
- `core/post_authoring.py::validate_posts_dir` só checa que `cover` é string; não conhece URLs nem arquivos.
- Testes que fixam o comportamento atual: `tests/test_blog_loader.py` (URL remota preservada; `/imagem/relativa.png` → `""`), `tests/test_static_site.py` (`og:image` só com URL absoluta).
- Docs do contrato: `posts/_template.md.example`, `docs/tutorial-postagem.md` (linhas ~101, ~111, ~236, ~248), `README.md` (bloco do frontmatter + bullet do `cover`).

## Goals / Non-Goals

**Goals:**
- `cover` aceitar URL remota (como hoje) **ou** caminho local relativo ao diretório de posts, com resolução segura.
- Falha graciosa em toda camada: app nunca quebra (fallback neutro), validação aponta o problema antes da publicação, vitrine só emite meta de imagem resolvível.
- Capa local versionada no repositório alimente também o `og:image` da vitrine (URL absoluta da cópia publicada).
- A página estática do artigo exiba a capa (remota ou local) no topo do corpo.

**Non-Goals:**
- Whitelist de extensões, redimensionamento/otimização de imagem ou upload automático.
- Capas em outros contextos (portfólio não tem `cover`; posts legados sem frontmatter continuam válidos).

## Decisions

### 1. Convenção de armazenamento: `posts/images/`

Imagens locais vivem em `posts/images/` e o frontmatter referencia o caminho **relativo ao diretório de posts** (ex.: `cover: "images/capa.png"`). Racional: mantém o asset junto do conteúdo, funciona com `load_posts(posts_dir=...)` de qualquer diretório (tests usam `tmp_path`) e não exige nova variável de configuração. A pasta é convenção documentada, não regra de código — qualquer caminho relativo dentro do diretório de posts é aceito. Alternativa rejeitada: diretório raiz `assets/` (afastaria o image do conteúdo e criaria segundo ponto de configuração).

### 2. Representação: `BlogPost.cover` único, já resolvido

`cover` passa a conter exatamente um de:
- URL `http(s)` como declarada (inalterado);
- caminho **absoluto** do arquivo local resolvido em parse time;
- `""` (ausente/inválido) — contrato de fallback inalterado.

Racional: `st.image` consome URL e caminho local indistintamente; o gerador estático diferencia pelo prefixo `http`. Um campo só, sem superfície nova de API na dataclass frozen (tests constroem `BlogPost(...)` por kwargs). Alternativa rejeitada: campo extra `cover_path` — duplicaria informação e obrigaria todo consumidor a decidir qual usar.

### 3. Resolução segura no loader

`_parse_cover` ganha o diretório-base (`file_path.parent` em `parse_post_file`):
1. Valor não-string ou vazio → `""`.
2. Prefixo `http://`/`https://` → valor trimado, como hoje.
3. Caso contrário: `(base / valor).resolve()`; aceitar somente se **existe**, **é arquivo** e **está dentro de `base.resolve()`** (`Path.is_relative_to`, o que elimina `../` e symlinks escapando). Falhou qualquer condição → `""` + `logger.warning` com o valor declarado.

### 4. Validação antes da publicação

Em `validate_posts_dir`, após a checagem de tipo existente: `cover` não vazio sem prefixo http(s) é resolvido contra o diretório validado; arquivo inexistente ou fora dele gera erro explícito (`"{arquivo}: cover local não encontrado: {valor}"` / `"fora do diretório de posts"`). URLs remotas seguem sem verificação de disponibilidade (mesma postura de hoje). Racional: o fluxo do projeto é validar antes de publicar; capa quebrada deve falhar alto na validação, não silenciosamente no app.

### 5. Vitrine estática: cópia por artigo + URL absoluta

No `generate_site`, para cada post com capa local: `shutil.copy2` para `site/<slug>/<nome-do-arquivo>` e `og:image`/`twitter:image` = `{base}/{slug}/{nome-do-arquivo}` (URL absoluta — requisito de OG/Twitter). Capa remota: URL passada inalterada (caminho atual). Sem capa: nenhuma tag (caminho atual). Cópia por diretório de artigo evita colisão de nomes entre posts e aproveita o `rmtree` inicial para nunca deixar cópia obsoleta. `_absolute_cover` vira helper que devolve a URL de meta (ou `""`), recebendo `base` e `slug`.

Além dos metadados, `_article_page` renderiza a capa no topo do `<article>`: remota como `<img src="{url}">`; local como `<img src="{nome-do-arquivo}">` (relativa, mesma pasta da página); `alt` = título do post; sem capa, nenhuma tag. O `PAGE_STYLE` já contém `article img { max-width: 100%; }`, então nenhum CSS novo é necessário.

### 6. Sem whitelist de extensões (trade-off)

Qualquer arquivo existente é aceito como capa local. Racional: simplicidade e coerência com a filosofia de fallback do projeto; erro de tipo (ex.: `.txt`) é raro e visível. Trade-off registrado em Risks.

## Risks / Trade-offs

- [Arquivo não-imagem como capa quebra o render no browser] → aceito (decisão 6); a validação cobre inexistência/traversal, não tipo. Se virar problema, adicionar whitelist é incremento isolado no loader.
- [Imagens pesadas incham o repositório e o GitHub Pages] → orientação nos docs (recomendar ~1–2 MB, formatos comuns); sem código de otimização nesta change.
- [`st.image` com caminho absoluto no Streamlit Cloud] → o app roda a partir do repositório na Cloud; `posts/` está presente. Risco baixo; teste de integração (AppTest) cobre a renderização do card com capa local.
- [Nomes de arquivo com espaços/acentos na URL da vitrine] → convenção `posts/images/` com slugs ASCII documentada; `escape()` HTML já aplicado nos atributos.
- [Capa remota hotlinkada no corpo da página cria dependência do host externo] → já era o comportamento dos metadados sociais; autor controla as URLs declaradas. Capa local não tem esse problema (cópia publicada).

## Migration Plan

1. Camadas independentes: loader → validação → vitrine → docs → testes.
2. `./venv/bin/pytest` após cada camada; suíte completa no final.
3. Sem migração de dados: posts existentes (com capa remota ou sem capa) inalterados. Rollback trivial via `git revert`.

## Open Questions

- Nenhum.