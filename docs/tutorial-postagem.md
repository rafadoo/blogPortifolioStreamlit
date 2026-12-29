# Tutorial: publicando artigos no blog

Este guia mostra como criar, revisar e publicar artigos no blog do projeto sem precisar lembrar convenções de frontmatter, nomes de arquivo ou slugs. O conteúdo continua versionado em `posts/` e o Streamlit Cloud segue sendo a hospedagem da aplicação.

## Visão geral

```text
escrever  →  validar  →  publicar  →  commitar/push
   │            │           │              │
   │            │           │              ├─ Streamlit Cloud reconstrói o app
   │            │           │              └─ GitHub Actions gera e publica a vitrine no GitHub Pages
   │            │           └─ published: true + date de hoje
   │            └─ checa frontmatter, slugs e datas
   └─ scripts/new_post.py cria o rascunho
```

Todos os comandos abaixo são executados na **raiz do repositório** e com o ambiente virtual local (`./venv/bin/...`). Não instale dependências no Python global do sistema.

---

## 1. Preparar o ambiente

Se ainda não fez isso:

```bash
./venv/bin/pip install -r requirements-dev.txt
```

Para conferir a aplicação localmente antes de publicar:

```bash
./venv/bin/streamlit run streamlitApp.py
```

---

## 2. Criar um rascunho

```bash
./venv/bin/python scripts/new_post.py "Análise de Dados: IA & RAG!"
```

O comando cria algo como `posts/2026-12-11-analise-de-dados-ia-rag.md` com este conteúdo inicial:

```markdown
---
title: "Análise de Dados: IA & RAG!"
date: 2026-12-11
category: "Geral"
tags: []
summary: "Resumo do artigo: substitua este texto antes de publicar."
published: false
---

# Análise de Dados: IA & RAG!

## Contexto

Descreva o problema ou a motivação deste artigo.

## Solução

Apresente a abordagem técnica e as decisões tomadas.

## Resultados

Resuma os impactos e aprendizados.
```

Se um arquivo com o mesmo nome já existir, o comando avisa e **não sobrescreve** nada.

### Como o slug é gerado

| Título | Slug |
|---|---|
| `Análise de Dados: IA & RAG!` | `analise-de-dados-ia-rag` |
| `Soberania Digital: IA e Open Source` | `soberania-digital-ia-e-open-source` |
| `!!!` | rejeitado (sem caracteres úteis) |

Regras: minúsculas, sem acentos, hífens simples, sem hífens nas pontas.

> O prefixo `YYYY-MM-DD-` do nome do arquivo registra a **criação**. O campo `date` do frontmatter é a **data de publicação** e tem precedência no blog.

---

## 3. Escrever e configurar o artigo

Edite o arquivo gerado. Preencha o frontmatter e escreva o corpo em Markdown.

### Campos do frontmatter

| Campo | Obrigatório para publicar? | Descrição |
|---|---|---|
| `title` | sim | Título exibido na listagem e na aba do navegador |
| `date` | sim | Data ISO (`AAAA-MM-DD`). Definida automaticamente por `publish.py` |
| `summary` | sim | Resumo exibido no card; se vazio, o loader tenta extrair o 1º parágrafo |
| `category` | não | Alimenta o filtro "Categoria" (padrão: `Geral`) |
| `tags` | não | Lista; alimenta filtros e artigos relacionados |
| `published` | sim | `false` = rascunho oculto; `true` = visível |
| `featured` | não | `true` fixa o artigo no topo do índice do blog |
| `cover` | não | URL absoluta `http(s)` **ou** caminho local relativo a `posts/` (ex.: `images/capa.png`) |
| `updated` | não | Data ISO da última revisão; aparece na leitura |

Modelo completo também disponível em `posts/_template.md.example`.

### Dicas para o corpo

- Use **um único H1** (o loader o remove e usa como título).
- Use `##` e `###` para seções: elas alimentam o índice "Neste artigo" com âncoras.
- Blocos de código, listas e tabelas em Markdown funcionam tanto no app quanto na vitrine estática.
- `cover` aceita URL absoluta `http(s)` ou imagem local versionada em `posts/images/` (ex.: `cover: "images/capa.png"`); o validador exige que o arquivo local exista.
- `cover` inexistente ou fora de `posts/` é ignorado: o card usa um fallback neutro e os metadados sociais não geram imagem quebrada.
- A home mostra os **3 artigos publicados mais recentes**, independentemente de `featured`.

---

## 4. Validar antes de publicar

```bash
./venv/bin/python scripts/validate_posts.py
```

Saída esperada quando está tudo certo:

```text
OK: 5 post(s) validado(s) em .../posts.
```

A validação verifica:

- YAML do frontmatter válido e tipos corretos (`published` e `featured` booleanos, `tags` lista/texto, datas ISO).
- Título e resumo presentes em posts publicados.
- Data válida em posts publicados (rascunhos podem ficar sem data).
- Slugs únicos — duplicatas são rejeitadas com os nomes dos arquivos envolvidos.
- Posts legados sem frontmatter continuam aceitos.

A mesma validação roda dentro da suíte de testes:

```bash
./venv/bin/pytest
```

### Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| `posts publicados precisam de resumo` | `summary` ausente e nenhum parágrafo no corpo | Preencha `summary` |
| `o campo 'date' deve estar no formato ISO` | Data inválida, ex.: `2026-13-40` | Use `AAAA-MM-DD` válido |
| `Slug duplicado '...' nos arquivos: ...` | Dois posts com o mesmo slug | Renomeie um dos arquivos/títulos |
| `o campo 'published' deve ser booleano` | `published: "true"` com aspas | Use `published: true` |

---

## 5. Publicar o rascunho

```bash
./venv/bin/python scripts/publish.py analise-de-dados-ia-rag
```

O comando:

- localiza o post pelo slug (rascunhos e publicados);
- troca `published` para `true`;
- define `date` como a data de hoje (para que um rascunho antigo apareça como recente);
- preserva o corpo e todos os outros campos byte a byte.

Se o slug não existir ou o post já estiver publicado, nada é alterado e uma mensagem explica o motivo. Para **revisar** um post já publicado, edite o arquivo diretamente (veja a seção 9).

---

## 6. Conferir localmente

```bash
./venv/bin/streamlit run streamlitApp.py
```

- Acesse **Blog** no menu: o artigo deve aparecer na ordem correta (destacados primeiro).
- Abra o artigo: confira capa, índice, relacionados, navegação anterior/próximo e botão de copiar link.
- Link direto: `http://localhost:8501/?page=blog&post=<slug>`.

---

## 7. Enviar e publicar

```bash
git add posts/
git commit -m "Publicar post: analise-de-dados-ia-rag"
git push
```

Depois do push:

1. **Streamlit Cloud** reconstrói o app automaticamente (o novo artigo passa a aparecer).
2. **GitHub Pages** recebe a vitrine estática gerada pelo workflow `.github/workflows/publish-static-site.yml` — desde que o Pages esteja habilitado no repositório com *Source: GitHub Actions*. Para o passo a passo de ativação, regras do repositório, disparo manual e solução de problemas, veja o **[tutorial de automação do GitHub Pages](tutorial-automacao-github-pages.md)**.
3. Os botões de compartilhamento do app passam a usar a URL da vitrine. Se ela não estiver configurada, cai para `https://rafaeldoo.streamlit.app/?page=blog&post=<slug>`.

Para gerar a vitrine localmente sem fazer push:

```bash
./venv/bin/python scripts/generate_static_site.py
# saída: site/ (pasta ignorada pelo Git)
```

---

## 8. Publicar sem usar o terminal (pelo GitHub)

Também é possível criar o arquivo direto no repositório:

1. Abra `posts/_template.md.example` no GitHub e copie o conteúdo.
2. Crie um novo arquivo em `posts/` chamado `YYYY-MM-DD-slug-do-artigo.md`.
3. Preencha `title`, `date`, `summary`, `published: true` e o corpo.
4. Faça o commit na branch principal.
5. Se puder, rode `./venv/bin/python scripts/validate_posts.py` localmente antes ou após sincronizar o repositório.

> Atenção: o comando `publish.py` não existe na interface web. Se usar esse caminho, defina `published: true` e `date` manualmente.

---

## 9. Atualizar um artigo já publicado

1. Edite o `.md` correspondente em `posts/`.
2. Atualize o campo `updated` com a data de hoje (ISO).
3. O **slug não muda** — links compartilhados continuam válidos.
4. Rode `./venv/bin/python scripts/validate_posts.py` e faça o commit/push.

Não use `publish.py` para artigos já publicados: ele recusa a operação.

---

## 10. Solução de problemas

| Sintoma | Verificação |
|---|---|
| O artigo não aparece no blog | `published: true`? `date` válida? push feito e deploy do Cloud concluído? |
| O post aparece como rascunho | Confira se `published` está sem aspas e em minúsculas |
| A capa não aparece | `cover` precisa ser URL absoluta `http(s)` ou caminho local existente em `posts/`; rode `validate_posts.py` |
| O índice "Neste artigo" não aparece | Use `##`/`###`; o corpo precisa ter seções |
| Links compartilhados mostram prévia vazia | Vitrine estática não publicada ou `STATIC_SITE_URL` apontando para base errada |
| Dois artigos com endereço parecido | Slugs duplicados: rode o validador e renomeie |

---

## Checklist rápido

- [ ] Rascunho criado com `new_post.py` (ou copiado do template).
- [ ] `title`, `summary`, `category`, `tags` preenchidos.
- [ ] Corpo com H1 único e seções `##`/`###`.
- [ ] `cover` (URL absoluta ou imagem local em `posts/images/`) e `featured`/`updated` quando fizer sentido.
- [ ] `validate_posts.py` sem erros.
- [ ] `publish.py <slug>` executado (ou `published: true` manual).
- [ ] Conferido localmente no Streamlit.
- [ ] `git add` + `git commit` + `git push`.
- [ ] Deploy do Cloud e da vitrine conferidos.
