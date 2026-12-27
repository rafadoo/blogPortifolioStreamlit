# Proposal

## Why

Hoje criar um artigo exige copiar manualmente um frontmatter, lembrar convenções de slug/data e editar arquivos diretamente em `posts/`. Isso gera riscos concretos: slugs duplicados ou com acentos, datas inconsistentes e rascunhos acidentalmente publicados. O autor escolheu manter o Markdown versionado no Git como fonte única — sem painel administrativo web e sem CMS —, então o ganho precisa vir de ferramentas locais repetíveis e validação automática.

## What Changes

- Adicionar um gerador de rascunho que cria `posts/YYYY-MM-DD-slug.md` a partir de um título, com slug normalizado, frontmatter completo (`published: false`), H1 e seções iniciais, recusando sobrescrever um arquivo existente.
- Adicionar um comando de publicação que localiza um rascunho pelo slug, define `date` como a data atual, muda `published` para `true` e preserva o restante do arquivo.
- Adicionar validação do acervo: campos obrigatórios e tipos válidos no frontmatter, slugs únicos, datas ISO quando presentes, `published` booleano e rejeição de posts publicados sem título/resumo. Posts legados sem frontmatter continuam aceitos e são sinalizados como legados.
- Expor a validação tanto como comando CLI quanto como teste automatizado executado por `./venv/bin/pytest`, com mensagens que identificam o arquivo e o problema.
- Criar `posts/_template.md.example` e documentar no `README.md` o fluxo "escrever → validar → publicar → commitar".
- Nenhuma mudança no comportamento de renderização do app e nenhuma dependência nova de runtime no Streamlit Cloud.

## Capabilities

### New Capabilities
- `post-authoring-workflow`: Criação, validação e publicação de posts Markdown versionados por ferramentas locais, com Markdown como fonte única de conteúdo.

### Modified Capabilities
<!-- Nenhuma: o comportamento de renderização existente permanece inalterado. -->

## Impact

- **Arquivos criados**: `core/post_authoring.py` (lógica pura), `scripts/new_post.py`, `scripts/validate_posts.py`, `scripts/publish.py`, `posts/_template.md.example`, `tests/test_post_authoring.py`.
- **Arquivos modificados**: `README.md` (seção de autoria) e `requirements-dev.txt` apenas se alguma dependência de teste faltar (previsto nenhuma).
- **Ambiente**: todos os comandos executados com `./venv/bin/python` e `./venv/bin/pytest`; as dependências atuais (`PyYAML`) já bastam.
- **Deploy**: nenhuma alteração no Streamlit Cloud. Cada publicação continua sendo um commit/push que dispara o redeploy.
