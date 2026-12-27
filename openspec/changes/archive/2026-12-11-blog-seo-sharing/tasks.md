# Tasks

## 1. URL canônica única

- [x] 1.1 Alterar `core/config.py` e `data/profile.yaml` para usar `https://rafaeldoo.streamlit.app`, preservando o override por secrets, e verificar com `tests/test_config.py` que perfil e links gerados usam esse host.
- [x] 1.2 Corrigir o texto do link em `README.md` e o exemplo em `.streamlit/secrets.toml.example`, e verificar que nenhuma referência a `rafaeldo-infra` permanece em arquivos versionados do projeto.

## 2. Gerador da vitrine estática

- [x] 2.1 Adicionar `markdown` a `requirements-dev.txt`, instalar com `./venv/bin/pip install -r requirements-dev.txt` e verificar `./venv/bin/python -c "import markdown"` e `./venv/bin/pytest --version`.
- [x] 2.2 Implementar `scripts/generate_static_site.py` para gerar índice, uma página por post publicado e links relativos, removendo arquivos obsoletos, e verificar com `tests/test_static_site.py` que rascunhos são excluídos e páginas antigas de posts removidos desaparecem.
- [x] 2.3 Emitir metadados Open Graph/Twitter/canonical e o feed `feed.xml`, e verificar com testes que `cover` absoluta vira `og:image`, que posts sem capa não geram imagem quebrada e que rascunhos não entram no feed.
- [x] 2.4 Documentar no `README.md` como executar o gerador localmente e onde fica a saída, verificando que o comando documentado roda com `./venv/bin/python`.

## 3. Publicação automatizada e compartilhamento

- [x] 3.1 Adicionar `static_site_url` à configuração com override por `STATIC_SITE_URL` e ajustar os links de compartilhamento em `views/blog.py` com fallback para o deep link canônico, verificando com testes ambos os caminhos (vitrine configurada e não configurada).
- [x] 3.2 Criar `.github/workflows/publish-static-site.yml` com gatilhos `push` na branch principal e `workflow_dispatch`, instalação em venv, geração e deploy via actions oficiais do GitHub Pages, e verificar que o YAML é válido e que o job não altera o deploy do Streamlit Cloud.
- [x] 3.3 Registrar a base padrão `https://rafadoo.github.io/blogPortifolioStreamlit/` como configurável em `README.md` e verificar com teste de formato que a URL gerada para um artigo é absoluta e termina no slug do post.

## 4. Verificação integrada

- [x] 4.1 Executar `./venv/bin/pytest` completo, gerar a vitrine localmente e conferir manualmente o índice, o feed e uma página de artigo com metadados.
