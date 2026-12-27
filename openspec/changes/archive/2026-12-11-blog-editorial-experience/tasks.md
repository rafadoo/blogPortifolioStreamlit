# Tasks

## 1. Metadados editoriais no motor de blog

- [x] 1.1 Estender `BlogPost` com `featured`, `cover` e `updated`, com conversão segura e padrões ausentes, e verificar em `tests/test_blog_loader.py` os cenários de frontmatter completo, campos ausentes/inválidos e post legado sem frontmatter.
- [x] 1.2 Documentar `featured`, `cover` e `updated` na seção de posts do `README.md` e verificar que um post de exemplo com esses campos continua carregando em `load_posts()`.

## 2. Seleção e apresentação reutilizável

- [x] 2.1 Criar `core/editorial.py` com relacionados por tags/categoria e navegação anterior/próxima por data, e verificar com `tests/test_editorial.py` os cenários de tags compartilhadas, complemento por posts recentes e artigo mais antigo sem link anterior.
- [x] 2.2 Criar `views/components.py` com o card de post e o índice de seções, e verificar com teste de renderização que um card sem capa usa fallback e que o índice não é exibido quando não há H2/H3.

## 3. Integração nas views e no orquestrador

- [x] 3.1 Criar `views/theme.py` com os tokens CSS compartilhados e verificar que `streamlitApp.py` e as views consomem a mesma definição, sem estilos duplicados.
- [x] 3.2 Atualizar `views/home.py` com o bloco "Últimos artigos" (no máximo três cards e CTA para o blog) e verificar via `AppTest` que os três cards aparecem e que a home não quebra quando não há posts publicados.
- [x] 3.3 Atualizar `views/blog.py` com posts destacados no topo do índice, sumário com âncoras, relacionados, anterior/próximo, botão de copiar link e data de atualização, verificando via `AppTest` um artigo com seções e outro sem relacionados.
- [x] 3.4 Ajustar `streamlitApp.py` para resolver o slug de `?post=` antes de `st.set_page_config` e verificar via `AppTest` que um slug válido muda o título da página e um slug inválido mantém o título padrão.
- [x] 3.5 Opcionalmente marcar um post existente com `featured: true` e outro com `cover`, e verificar que ambos continuam visíveis e que a ordem cronológica dos demais é preservada.

## 4. Verificação integrada

- [x] 4.1 Executar `./venv/bin/pytest` completo e conferir, via `AppTest`, que as quatro páginas renderizam sem exceções.
