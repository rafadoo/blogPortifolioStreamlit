# Design

## Context

`posts/` contém artigos com frontmatter YAML e um post legado (`exemplo.md`) sem frontmatter. `core/blog_loader.py` já ignora rascunhos (`published: false`) e aceita posts sem metadados. O `README.md` descreve autoria manual. Não existe diretório `scripts/` nem validação automatizada do conteúdo. Veja `proposal.md` para a motivação.

## Goals / Non-Goals

**Goals:**
- Reduzir os passos manuais e as decisões implícitas ao criar e publicar um artigo.
- Detectar erros de autoria antes do commit/push que dispara o deploy no Streamlit Cloud.
- Manter Markdown versionado como fonte única, sem estado no servidor.

**Non-Goals:**
- Painel administrativo autenticado, CMS externo ou escrita de arquivos pelo runtime do Cloud.
- Alterar o parsing, a ordenação ou a renderização existentes, nem reescrever os posts atuais.
- Instalar dependências no Python global: todo comando usa `./venv/bin/python` e `./venv/bin/pytest`.

## Decisions

### 1. Lógica pura em `core/post_authoring.py`, CLIs finos em `scripts/`
- **Decisão**: Funções como normalização de slug, criação de rascunho, validação e publicação ficam em módulo puro e testável; `scripts/new_post.py`, `scripts/validate_posts.py` e `scripts/publish.py` apenas interpretam argumentos e imprimem resultados.
- **Alternativa considerada**: colocar toda a lógica dentro dos scripts. Rejeitada porque dificulta testes unitários e reuso da validação pelo pytest.

### 2. Edição textual controlada do frontmatter na publicação
- **Decisão**: localizar o bloco delimitado por `---` no início do arquivo e substituir/inserir apenas as chaves `date` e `published`, preservando ordem das demais chaves, comentários e todo o corpo do artigo byte a byte.
- **Alternativa considerada**: carregar YAML com `safe_load` e reescrever com `safe_dump`. Rejeitada porque reformataria todos os posts e poderia alterar o corpo Markdown.

### 3. Rascunhos no próprio diretório `posts/`
- **Decisão**: o gerador cria o arquivo em `posts/` com `published: false`; o carregador existente já o oculta da listagem pública.
- **Alternativa considerada**: diretório separado `posts/drafts/`. Rejeitada porque exigiria mudanças em `core/blog_loader.py`, em caminhos e nos testes, sem benefício para o volume atual.
- O modelo de referência usa extensão `.md.example` para não ser confundido com um post pelo `glob("*.md")` do carregador.

### 4. Uma única função de validação, exposta por CLI e por teste
- **Decisão**: `validate_posts_dir()` retorna uma lista de problemas com nome de arquivo e motivo; a CLI imprime e sai com status diferente de zero quando há erros; `tests/test_post_authoring.py` chama a mesma função e falha se houver erros.
- **Alternativa considerada**: regras duplicadas entre script e teste. Rejeitada por gerar divergência silenciosa.

### 5. Data de publicação é a data em que o rascunho é publicado
- **Decisão**: o prefixo `YYYY-MM-DD-` do nome do arquivo registra a criação; o campo `date` do frontmatter passa a valer a data da publicação, pois ele tem precedência no `core/blog_loader.py`.
- **Alternativa considerada**: manter a data de criação como data de publicação. Rejeitada porque um rascunho antigo apareceria como novo.

## Risks / Trade-offs

- **[Posts legados sem frontmatter]** → a validação os classifica como legados e não falha por isso; somente violações do contrato geram erro.
- **[Slugs colidindo após normalização]** → a normalização é determinística e a validação rejeita duplicatas apontando ambos os arquivos.
- **[Edição textual de YAML]** → a substituição é limitada ao bloco de frontmatter e coberta por testes com os arquivos reais do repositório.
- **[Deploy ainda depende de Git]** → o script de publicação apenas atualiza o arquivo e imprime o próximo comando `git add/commit/push`; não tenta publicar via API.

## Migration Plan

1. Adicionar `core/post_authoring.py`, os três scripts, `posts/_template.md.example` e os testes, usando apenas a venv local.
2. Executar `./venv/bin/python scripts/validate_posts.py` sobre o acervo atual e corrigir eventuais violações reais antes de adicionar o teste ao conjunto padrão.
3. Atualizar o `README.md` com o novo fluxo de autoria.
4. **Rollback**: remover os scripts, o módulo, o template e os testes; nenhum dado de posts é modificado pela remoção.

## Open Questions

Nenhuma.
