# Proposal

## Why

Hoje o campo `cover` aceita apenas URLs absolutas `http(s)`: `core/blog_loader.py::_parse_cover` descarta silenciosamente qualquer outro valor, e a validação de posts não conhece o assunto. Para usar uma imagem local como capa, o autor é obrigado a hospedá-la externamente antes de publicar — fricção desnecessária num blog cujo fluxo é 100% repositório (escrever → validar → publicar → commitar). Capas locais deixariam o fluxo autocontido e ainda alimentariam os metadados sociais da vitrine estática com a própria imagem versionada.

## What Changes

- Estender a semântica de `cover` no frontmatter: além de URLs absolutas `http(s)`, aceitar caminhos relativos resolvidos a partir do diretório de posts (convenção: `images/<arquivo>`, ou seja, `posts/images/...`).
- Resolução segura no loader: o caminho local só é aceito se existir de fato como arquivo dentro do diretório de posts; path traversal (`../`) e caminhos fora do diretório são rejeitados. Valor inválido/ausente continua caindo no fallback neutro (`cover: ""`), com aviso em log — a aplicação nunca quebra por capa.
- Validação de posts (`core/post_authoring.py`): capa local inexistente ou fora do diretório vira erro claro com nome do arquivo, bloqueando a publicação acidental de capa quebrada.
- Vitrine estática (`scripts/generate_static_site.py`): capas locais são copiadas para `site/<slug>/<arquivo>` e usadas como URL absoluta em `og:image`/`twitter:image`; URLs remotas continuam passando inalteradas.
- A página estática de cada artigo passa a exibir a capa no topo do corpo do artigo: URL remota referenciada como declarada; capa local referenciada pelo caminho relativo à cópia em `site/<slug>/`; sem capa, nenhuma imagem.
- Cards e leitura de artigos no app: nenhuma mudança de código esperada — `st.image` já aceita caminhos locais e o card já renderiza `post.cover` quando não vazio.
- Documentação: `posts/_template.md.example`, `docs/tutorial-postagem.md` e `README.md` passam a documentar as duas formas de capa.
- **BREAKING**: nenhum. Capas URL existentes (inclusive nos posts atuais) comportam-se exatamente igual; capas locais inválidas caem no mesmo fallback de hoje.

## Capabilities

### New Capabilities

(nenhuma — o comportamento novo é evolução de contratos existentes)

### Modified Capabilities
- `markdown-blog-engine`: o requisito "Optional editorial metadata on posts" passa a aceitar caminhos locais de imagem relativos ao diretório de posts em `cover`, com resolução segura e fallback para valor ausente quando o arquivo não existe ou está fora do diretório.
- `static-seo-front-door`: o requisito "Social metadata on generated article pages" passa a tratar capa local copiando o arquivo para a saída estática e emitindo `og:image`/`twitter:image` como URL absoluta da cópia.

## Impact

- **Arquivos modificados**: `core/blog_loader.py` (resolução de `cover`), `core/post_authoring.py` (validação), `scripts/generate_static_site.py` (cópia + URL absoluta), `posts/_template.md.example`, `docs/tutorial-postagem.md`, `README.md`, `tests/test_blog_loader.py`, `tests/test_post_authoring.py`, `tests/test_static_site.py`.
- **Arquivos criados**: nenhum em produção; convenção nova `posts/images/` (diretório opcional, criado na primeira capa local).
- **Dependências**: nenhuma nova.
- **Deploy**: inalterado. A vitrine estática continua publicada pelo mesmo workflow do GitHub Pages; as cópias de imagem viajam dentro de `site/`.
- **Fora de escopo**: whitelist de extensões de imagem, otimização/redimensionamento e upload/geração de imagens.