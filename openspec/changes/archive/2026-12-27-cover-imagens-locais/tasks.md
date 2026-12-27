# Tasks

## 1. Loader: resolução segura de capa local

- [x] 1.1 Refatorar `_parse_cover` em `core/blog_loader.py` para receber o diretório-base do post (`file_path.parent` em `parse_post_file`): http(s) passa inalterado; caminho relativo resolve com `(base / valor).resolve()` e só é aceito se existir, for arquivo e atender a `is_relative_to(base.resolve())`; falhou qualquer condição → `""` + `logger.warning` com o valor declarado.
- [x] 1.2 Cobrir em `tests/test_blog_loader.py`: capa local existente resolve para o caminho absoluto; capa local inexistente → `""`; traversal/fora do diretório (ex.: `../secreto.png`) → `""`; URL remota inalterada (cenário existente); o caso `/imagem/relativa.png` → `""` continua validado.

## 2. Validação de posts

- [x] 2.1 Em `core/post_authoring.py::validate_posts_dir`, após a checagem de tipo: `cover` não vazio sem prefixo http(s) é resolvido contra o diretório validado; arquivo inexistente ou fora dele gera erro explícito com nome do arquivo e valor; URLs remotas seguem sem verificação.
- [x] 2.2 Cobrir em `tests/test_post_authoring.py`: capa local válida passa; capa local inexistente falha com mensagem clara; traversal falha; capa remota passa.

## 3. Vitrine estática

- [x] 3.1 Em `scripts/generate_static_site.py`: para capa local, copiar o arquivo com `shutil.copy2` para `site/<slug>/<nome>` e emitir `{base}/{slug}/{nome}` como URL absoluta em `og:image`/`twitter:image`; capa remota mantém a URL original; sem capa, nenhuma tag de imagem (adaptar `_absolute_cover` para receber `base` e `slug`).
- [x] 3.2 Em `_article_page` de `scripts/generate_static_site.py`, renderizar a capa no topo do `<article>`: remota com `src` = URL declarada; local com `src` relativo à cópia em `site/<slug>/`; `alt` com o título do post; sem capa, nenhuma tag de imagem.
- [x] 3.3 Cobrir em `tests/test_static_site.py`: post com capa local gera a cópia em `site/<slug>/`, as duas tags de imagem com a URL absoluta da cópia e o `<img>` no corpo com `src` relativo; post com capa remota exibe o `<img>` com a URL declarada; post sem capa não exibe `<img>` no corpo; cenários existentes continuam passando.

## 4. Documentação e template

- [x] 4.1 Atualizar `posts/_template.md.example`: comentário do `cover` documentando URL absoluta http(s) OU caminho local relativo a `posts/` (convenção `images/...`).
- [x] 4.2 Atualizar `docs/tutorial-postagem.md`: tabela do campo `cover` (~linha 101), nota sobre valores relativos/inválidos (~linha 111 — agora relativa válida é aceita; inválida ainda cai no fallback), troubleshooting (~linha 236) e checklist pré-publicação (~linha 248).
- [x] 4.3 Atualizar `README.md`: contrato do frontmatter no bloco de exemplo, o bullet que descreve `cover` como "URL absoluta" e a descrição da vitrine estática para mencionar a capa no corpo do artigo.

## 5. Verificação integrada

- [x] 5.1 Executar `./venv/bin/pytest` completo e `./venv/bin/python scripts/validate_posts.py`; conferir que os posts reais do repositório (com capa remota) continuam carregando e que a vitrine gerada com `./venv/bin/python scripts/generate_static_site.py` permanece idêntica em estrutura à atual (sem capa local no acervo, nada é copiado).

## Workflow follow-up

- Revisão visual opcional: criar `posts/images/` com uma imagem de teste, apontar um post rascunho para ela, conferir o card no app, a capa no corpo da página estática gerada e a saída em `site/`, e remover a imagem de teste (decisão de manter capa real no acervo fica com o autor).
- Ao aprovar a implementação, arquivar a change com o workflow `openspec-archive-change` para sincronizar as specs principais.