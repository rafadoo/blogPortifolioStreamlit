# Proposal

## Why

A leitura dedicada do blog no app Streamlit (`?page=blog&post=<slug>`) não exibe a capa do artigo — nem as URLs remotas nem as imagens locais já suportadas pelo loader — embora a vitrine estática já mostre a capa no corpo da página. Além disso, o texto do artigo usa a tipografia padrão do app esticada por todo o layout `wide`, produzindo linhas longas e cansativas em artigos técnicos densos.

## What Changes

- Exibir a capa no topo da leitura dedicada do artigo, antes do título, quando `post.cover` não for vazio: funciona tanto para URL absoluta `http(s)` quanto para imagem local resolvida pelo loader; sem capa, nada é renderizado no lugar da imagem.
- Ampliar a tipografia do conteúdo do artigo em **50% (escala 1,5×)** — corpo, listas, títulos de seção e blocos de código — com entrelinha confortável, dentro de uma **coluna de leitura de ~70 caracteres** centralizada.
- Escopo restrito à área de leitura: navegação, sidebar, cards relacionados, compartilhamento e a paleta minimalista permanecem na escala atual.
- Manter os estilos centralizados em `views/theme.py` (bloco `ARTICLE_CSS` injetado somente na view de leitura), preservando a regra de que nenhuma view duplica `<style>`.
- Testes de renderização (capa presente/ausente) e de presença dos tokens de escala no CSS compartilhado.
- **BREAKING**: nenhum. Roteamento por query params, sumário, compartilhamento, contato e vitrine estática permanecem inalterados.

## Capabilities

### New Capabilities

(nenhuma — evolução de contrato existente)

### Modified Capabilities
- `blog-editorial-presentation`: a leitura dedicada passa a exigir a exibição da capa quando declarada e uma apresentação de leitura ampliada (tipografia 1,5× em coluna de ~70 caracteres), sem afetar as demais superfícies.

## Impact

- **Arquivos modificados**: `views/blog.py` (injeção de `ARTICLE_CSS`, `st.container(key="article_reading")` e `st.image` da capa), `views/theme.py` (`ARTICLE_CSS`), `tests/test_theme.py`, `tests/test_blog_editorial.py`.
- **Dependências**: nenhuma nova. `st.image` já aceita URL e caminho local; usa-se `width="stretch"` (substitui o `use_container_width` obsoleto).
- **Deploy**: inalterado (Streamlit Cloud). A vitrine estática (`scripts/generate_static_site.py`) já exibe a capa e não precisa mudar.
- **Fora de escopo**: alterar globalmente o tema/base do app, ampliar botões/cards/related, zoom de página inteira, galeria de imagens ou exibição de capturas no corpo do artigo (que depende de suporte a imagem local no Markdown do app).