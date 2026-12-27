# Tasks

## 1. Núcleo de autoria em `core/post_authoring.py`

- [x] 1.1 Implementar a normalização de slug (minúsculas, remoção de acentos, hífens simples) e verificar com `./venv/bin/pytest tests/test_post_authoring.py -k slug` que "Análise de Dados: IA & RAG!" gera `analise-de-dados-ia-rag` e que um título sem caracteres úteis é rejeitado.
- [x] 1.2 Implementar a criação de rascunho com frontmatter `published: false`, H1 único e seções iniciais, recusando sobrescrever arquivo existente; verificar com teste em diretório temporário que o nome gerado tem prefixo ISO e que um segundo chamado falha sem alterar o arquivo.
- [x] 1.3 Implementar a validação do acervo (tipos de frontmatter, slugs únicos, data ISO para publicados, título/resumo presentes, `published` booleano e tolerância a posts legados) e verificar com testes que duplicata, resumo ausente e data inválida nomeiam o arquivo na mensagem, enquanto `exemplo.md` sem frontmatter e um rascunho sem data são aceitos.
- [x] 1.4 Implementar a publicação por slug (define `date` como a data atual e `published: true`, preserva corpo e demais campos) e verificar com testes que slug inexistente ou post já publicado falham sem modificar arquivos.

## 2. Comandos de linha de autoria

- [x] 2.1 Criar `scripts/new_post.py` com argumento de título e opção de diretório de posts, e verificar com `./venv/bin/python scripts/new_post.py --help` e teste de CLI criando um rascunho em diretório temporário.
- [x] 2.2 Criar `scripts/validate_posts.py` e verificar que `./venv/bin/python scripts/validate_posts.py` termina com sucesso no acervo atual e que um post inválido em diretório temporário produz mensagem com o nome do arquivo e status de falha.
- [x] 2.3 Criar `scripts/publish.py` e verificar que a CLI publica um rascunho temporário e imprime o próximo passo (`git add`/`commit`/`push`).

## 3. Modelo, documentação e verificação integrada

- [x] 3.1 Criar `posts/_template.md.example` com o contrato de frontmatter e seções iniciais, e verificar com teste que a extensão `.example` não é carregada como post por `load_posts()`.
- [x] 3.2 Atualizar `README.md` com o fluxo "escrever → validar → publicar → commitar" e os três comandos, verificando que cada comando documentado executa com `./venv/bin/python`.
- [x] 3.3 Executar `./venv/bin/pytest` completo sem falhas e confirmar que `./venv/bin/python scripts/validate_posts.py` aprova o acervo atual.
