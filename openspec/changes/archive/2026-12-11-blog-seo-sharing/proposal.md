# Proposal

## Why

A URL pública está divergente: `core/config.py` e `data/profile.yaml` usam `rafaeldo-infra.streamlit.app`, enquanto o `README.md` anuncia `rafaeldoo.streamlit.app` — e é exatamente `profile.site_url` que monta os links de compartilhamento. Além disso, o Streamlit Cloud serve uma aplicação SPA, sem metadados Open Graph por artigo, então links compartilhados em redes sociais e a indexação em busca têm baixa qualidade. A solução precisa preservar o Streamlit Cloud como hospedagem do app.

## What Changes

- Corrigir a URL canônica para `https://rafaeldoo.streamlit.app` em `core/config.py`, `data/profile.yaml`, `README.md` e em todos os links gerados pelo app.
- Criar um gerador que transforma os mesmos `.md` de `posts/` em uma vitrine estática mínima: índice, uma página HTML por post publicado com metadados Open Graph/Twitter/canonical e um feed `feed.xml` (RSS). O conteúdo continua existindo apenas em `posts/`.
- Publicar a vitrine gerada no GitHub Pages por um workflow do GitHub Actions disparado a cada push na branch principal, sem alterar o deploy do Streamlit Cloud.
- Fazer os botões de compartilhamento do app usarem a URL da vitrine quando uma base URL estiver configurada (via config/secrets), com fallback para o deep link canônico do app.
- Adicionar testes para metadados gerados, feed, exclusão de rascunhos, consistência da URL canônica e links de compartilhamento, além de documentar a configuração do GitHub Pages.
- **BREAKING**: nenhuma. A aplicação continua funcionando sem a vitrine estática.

## Capabilities

### New Capabilities
- `static-seo-front-door`: Vitrine estática gerada a partir dos posts para indexação, Open Graph, RSS e links de compartilhamento, apontando para o app no Streamlit Cloud.

### Modified Capabilities
- `site-navigation-and-config`: Passa a exigir uma única URL pública canônica, refletida de forma consistente em configuração, perfil, documentação e links gerados.

## Impact

- **Arquivos modificados**: `core/config.py`, `data/profile.yaml`, `README.md`, `.streamlit/secrets.toml.example`, `views/blog.py` e testes relacionados.
- **Arquivos criados**: `scripts/generate_static_site.py`, `.github/workflows/publish-static-site.yml`, `tests/test_static_site.py`, diretório de saída gerado (por exemplo `site/`, não versionado).
- **Dependências**: `markdown` (conversor Markdown→HTML) adicionada apenas a `requirements-dev.txt`; o `requirements.txt` do Cloud permanece inalterado.
- **Infraestrutura**: GitHub Pages precisa ser habilitado no repositório; o workflow usa o `GITHUB_TOKEN` com permissões de Pages. Nenhuma mudança é exigida no plano do Streamlit Cloud.
