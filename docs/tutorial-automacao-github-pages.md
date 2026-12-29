# Tutorial: automação do GitHub para criar as páginas dos posts

Este guia explica como ativar e usar a automação do GitHub Actions que transforma os arquivos Markdown de `posts/` em páginas HTML publicadas no **GitHub Pages**. É ela que cria a página individual de cada artigo, o índice e o feed RSS usados para SEO e prévias em redes sociais.

O aplicativo Streamlit continua no [Streamlit Cloud](https://rafaeldoo.streamlit.app); a automação publica uma **vitrine estática** complementar em `https://rafadoo.github.io/blogPortifolioStreamlit/`.

## Visão geral

```text
posts/YYYY-MM-DD-slug.md  (published: true)
        │
        ▼
push na branch main  (ou disparo manual)
        │
        ▼
.github/workflows/publish-static-site.yml  (GitHub Actions)
        │  1. checkout + Python 3.12 + venv
        │  2. ./venv/bin/pip install -r requirements-dev.txt
        │  3. ./venv/bin/python scripts/generate_static_site.py --output-dir site
        │  4. actions/configure-pages@v5 + upload-pages-artifact@v3
        │  5. actions/deploy-pages@v4
        ▼
site/  →  GitHub Pages  →  https://rafadoo.github.io/blogPortifolioStreamlit/<slug>/
```

O que a automação gera a cada execução (a pasta `site/` é recriada do zero e é ignorada pelo Git):

| Arquivo | Conteúdo |
|---|---|
| `site/index.html` | Índice com links para todos os posts publicados e link para o feed |
| `site/<slug>/index.html` | Página do artigo com título, metadados, corpo HTML e capa no topo |
| `site/<slug>/<arquivo-da-capa>` | Cópia da capa local declarada no frontmatter (`cover: "images/..."`) |
| `site/feed.xml` | Feed RSS 2.0 dos artigos publicados |

Cada página de artigo inclui `canonical`, `og:title`, `og:description`, `og:url`, `og:image` e equivalentes `twitter:*`, além de um link de volta para a leitura interativa no Streamlit (`/?page=blog&post=<slug>`).

> **Importante:** `core/blog_loader.py` carrega apenas posts com `published: true` por padrão. Rascunhos (`published: false`) **não** geram página na vitrine.

---

## 1. Regras do repositório (configuração única)

O workflow `.github/workflows/publish-static-site.yml` já está versionado e ativo. Para que ele consiga publicar, o repositório precisa de três configurações no GitHub.

### 1.1. Ativar o GitHub Pages com *Source: GitHub Actions*

É o passo que faltava neste repositório: sem ele, o workflow falha no passo `Configurar GitHub Pages` com `Get Pages site failed... Pages enabled and configured to build using GitHub Actions`.

**Pela interface do GitHub:**

1. Abra o repositório → **Settings** → **Pages**.
2. Em **Build and deployment → Source**, selecione **GitHub Actions**.
3. Salve. Nenhum arquivo de configuração adicional é necessário: o próprio workflow faz o deploy.

**Pela CLI (`gh`, autenticado como `rafadoo`):**

```bash
gh api --method POST repos/rafadoo/blogPortifolioStreamlit/pages --input - <<'JSON'
{"build_type": "workflow"}
JSON
```

Confira com:

```bash
gh api repos/rafadoo/blogPortifolioStreamlit/pages --jq '{html_url,status,build_type}'
# esperado: "build_type": "workflow", "status": "built" após o primeiro deploy
```

### 1.2. Permissões do workflow e do Actions

O workflow já declara no topo do arquivo:

```yaml
permissions:
  contents: read
  pages: write
  id-token: write
```

E também:

- `concurrency: { group: github-pages, cancel-in-progress: false }` — evita que dois deploys concorrentes se sobrescrevam.
- `environment: github-pages` no job `deploy` — compatível com o *Source: GitHub Actions*.

Em **Settings → Actions → General → Workflow permissions**, mantenha **Read repository contents and packages permissions** (o token `GITHUB_TOKEN` ganha as permissões extras declaradas por cada workflow) e **Allow all actions and reusable workflows** habilitado. As actions usadas são mantidas pelo GitHub (`actions/checkout@v4`, `actions/setup-python@v5`, `actions/configure-pages@v5`, `actions/upload-pages-artifact@v3`, `actions/deploy-pages@v4`).

### 1.3. Ruleset de proteção da branch `main`

Para garantir que a branch publicável não seja acidentalmente apagada ou reescrita por force push, o repositório tem um **branch ruleset** criado em **Settings → Rules → Rulesets → New branch ruleset**:

- **Ruleset Name:** `Proteção da branch main`
- **Enforcement status:** `Active`
- **Target branches:** `Add target → Branch → main` (`refs/heads/main`)
- **Branch rules:**
  - *Restrict deletions*
  - *Block force pushes*

Equivalente pela CLI:

```bash
gh api --method POST repos/rafadoo/blogPortifolioStreamlit/rulesets --input - <<'JSON'
{
  "name": "Proteção da branch main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"}
  ]
}
JSON
```

Confira com `gh api repos/rafadoo/blogPortifolioStreamlit/rulesets`.

> **Por que não exigir o status check `build` neste ruleset?** O workflow dispara em `push` na `main` e em `workflow_dispatch`, mas **não** em `pull_request`. Se o ruleset exigisse `build`, todo push com um novo commit seria recusado (`Required status check "build" is expected`) e nenhum PR conseguiria obter esse check para mergear — a publicação travaria. Se no futuro você adicionar `pull_request` ao `on:` do workflow, aí sim poderá exigir `build` no ruleset e adotar merge via PR.

---

## 2. Publicar um post usando a automação

Todos os comandos rodam na **raiz do repositório**, usando a venv local (`./venv/bin/python`). Não instale dependências no Python global.

```bash
# 1. Criar o rascunho (gera posts/YYYY-MM-DD-slug.md com published: false)
./venv/bin/python scripts/new_post.py "Título do Artigo"

# 2. Editar o arquivo: title, date, summary, category, tags, cover, corpo em Markdown
#    (contrato completo em posts/_template.md.example)

# 3. Validar o acervo
./venv/bin/python scripts/validate_posts.py

# 4. Publicar: troca published para true e define date como hoje
./venv/bin/python scripts/publish.py slug-do-artigo

# 5. Conferir localmente (opcional)
./venv/bin/streamlit run streamlitApp.py

# 6. Enviar para a main — dispara a automação
git add posts/
git commit -m "Publicar post: slug-do-artigo"
git push origin main
```

Se preferir criar o arquivo direto pela interface do GitHub, copie `posts/_template.md.example` para `posts/YYYY-MM-DD-slug-do-artigo.md` e defina `published: true` e `date: AAAA-MM-DD` manualmente — o `publish.py` não existe na web.

Após o push:

1. A aba **Actions** do repositório mostra a execução de **Publicar vitrine estática do blog** (`push` na `main`).
2. O job `build` gera `site/` e envia o artefato; o job `deploy` publica no ambiente `github-pages`.
3. A página do artigo fica disponível em `https://rafadoo.github.io/blogPortifolioStreamlit/slug-do-artigo/`, o índice em `https://rafadoo.github.io/blogPortifolioStreamlit/` e o feed em `https://rafadoo.github.io/blogPortifolioStreamlit/feed.xml`.

> O slug vem do nome do arquivo (sem o prefixo `YYYY-MM-DD-`), normalizado para minúsculas, sem acentos e com hífens simples. Para não quebrar links já compartilhados, **não renomeie** o arquivo de um post publicado; para revisar o conteúdo, edite o `.md` e atualize `updated`.

---

## 3. Disparar a automação manualmente

O workflow tem `workflow_dispatch`, então pode ser executado sem novo commit — útil para regenerar a vitrine após alterar configuração, recuperar uma falha ou conferir capas e metadados.

**Pela interface:** aba **Actions** → **Publicar vitrine estática do blog** → botão **Run workflow** → selecione `main` → **Run workflow**.

**Pela CLI:**

```bash
gh workflow run "Publicar vitrine estática do blog" --ref main
gh run watch
```

A execução sempre reconstrói `site/` a partir do estado atual de `posts/` na `main`.

---

## 4. URL base e integração com o app

| Onde | Efeito |
|---|---|
| `DEFAULT_STATIC_SITE_URL` em `core/config.py` | Base padrão: `https://rafadoo.github.io/blogPortifolioStreamlit/` |
| `--static-site-url <URL>` no gerador | Sobrescreve a base na geração local ou em testes |
| Segredo `STATIC_SITE_URL` no Streamlit Cloud | Faz os botões de compartilhamento do app apontarem para a vitrine (com fallback para `/?page=blog&post=<slug>`) |
| `site_url` em `data/profile.yaml` | URL do app interativo, usada no link "Ler no aplicativo interativo" ao fim de cada página estática |

Os links internos da vitrine são **relativos** (`./<slug>/`, `../`, `feed.xml`), por isso funcionam sob o subpath `/blogPortifolioStreamlit/`. Já `canonical`, `og:url` e `twitter:url` usam a base absoluta — se o repositório ou domínio mudar, ajuste a base nos três pontos acima para não gerar links canônicos errados.

---

## 5. Verificar localmente antes do push

```bash
./venv/bin/python scripts/generate_static_site.py
# Vitrine gerada em: .../site

./venv/bin/pytest
```

Confira em `site/`:

- `index.html` lista apenas os artigos com `published: true`;
- `site/<slug>/index.html` contém `<link rel="canonical">`, `og:title` e `og:image` (quando há capa);
- capas locais declaradas como `cover: "images/capa.png"` foram copiadas para `site/<slug>/capa.png`.

A vitrine local pode ser servida com `./venv/bin/python -m http.server 8000 --directory site` e aberta em `http://localhost:8000/`.

---

## 6. Solução de problemas

| Sintoma | Causa provável | Correção |
|---|---|---|
| Workflow falha em `Configurar GitHub Pages` com `Get Pages site failed` | Pages desativado ou *Source* diferente de GitHub Actions | Settings → Pages → Source: **GitHub Actions** (ou `PUT /pages` com `build_type: workflow`); veja a seção 1.1 |
| Página 404 no endereço do post | Primeiro deploy ainda em andamento, ou `published: false` | Aguarde o job `deploy` ficar verde; confirme `published: true` e o slug |
| `403` no passo de deploy | Permissões ausentes no workflow | Confirme `pages: write`, `id-token: write` e o `environment: github-pages` |
| Push para `main` recusado com `Required status check "build" is expected` | Ruleset exigindo `build`, mas o workflow não roda em `pull_request` | Remova `required_status_checks` do ruleset (veja a seção 1.3) ou adicione `pull_request` ao `on:` do workflow |
| O post não aparece no índice/vitrine | Rascunho, YAML inválido ou push em outra branch | `./venv/bin/python scripts/validate_posts.py`; faça push na `main` |
| Capa quebrada na prévia social | Arquivo local inexistente ou fora de `posts/` | Use `cover: "images/arquivo.png"` com o arquivo versionado em `posts/images/`, ou URL absoluta `http(s)` |
| Prévia antiga após atualizar o post | Cache do navegador/CDN do GitHub Pages | Confira se o deploy mais recente terminou e faça hard refresh |
| Links compartilhados apontam para URL errada | `STATIC_SITE_URL` ou `DEFAULT_STATIC_SITE_URL` desatualizado | Ajuste a base conforme a seção 4 e rode o workflow manualmente |

---

## Checklist rápido

- [ ] GitHub Pages ativado com *Source: GitHub Actions* (`build_type: workflow`).
- [ ] Workflow `.github/workflows/publish-static-site.yml` ativo e permissões `pages: write` / `id-token: write` preservadas.
- [ ] Ruleset `Proteção da branch main` ativo (sem deleção e sem force push).
- [ ] Post com `published: true`, `date` ISO válida e `summary` preenchido.
- [ ] `./venv/bin/python scripts/validate_posts.py` sem erros.
- [ ] `git push origin main` concluído e execução do workflow verde em **Actions**.
- [ ] Índice, página `https://rafadoo.github.io/blogPortifolioStreamlit/<slug>/` e `feed.xml` conferidos.
- [ ] `STATIC_SITE_URL` conferido no Streamlit Cloud para os botões de compartilhamento.
