# Proposal

## Why

O blog hoje é apenas uma aba entre quatro, com uma lista simples e leitura sem apoios editoriais: não há capas, destaques, sumário, artigos relacionados nem navegação entre artigos. A home não aproveita o conteúdo produzido. Para posicionar o blog como ativo central de divulgação profissional — mantendo a aplicação no Streamlit Cloud — é preciso dar destaque visual e melhorar a experiência de leitura sem transformar o projeto em um CMS.

## What Changes

- Estender o frontmatter com `featured` (booleano), `cover` (URL absoluta da imagem de capa) e `updated` (data ISO), com valores padrão para os posts atuais e para posts legados sem frontmatter.
- Exibir na home um bloco "Últimos artigos" com até três cards e CTA para o blog; fixar posts `featured: true` no topo do índice com um selo de destaque.
- Criar um componente de card de post reutilizável (título, resumo, data, tempo de leitura, categoria, tags e capa com fallback), usado na home e no blog.
- Na leitura de um artigo: sumário com âncoras para seções H2/H3, artigos relacionados por tags/categoria, navegação para o artigo anterior e o seguinte por data, botão de copiar link e exibição da data de atualização quando existir.
- Definir o título da aba do navegador com o título do artigo quando uma URL `?page=blog&post=<slug>` estiver ativa.
- Centralizar os tokens de CSS em um único módulo compartilhado entre o orquestrador e as views, eliminando estilos duplicados.
- **BREAKING**: nenhum. Campos novos são opcionais e todos os posts existentes continuam renderizando.

## Capabilities

### New Capabilities
- `blog-editorial-presentation`: Apresentação editorial do blog — cards reutilizáveis, destaque na home e no índice, sumário, artigos relacionados, navegação sequencial e identidade visual compartilhada.

### Modified Capabilities
- `markdown-blog-engine`: Passa a interpretar os metadados opcionais `featured`, `cover` e `updated`, preservando o fallback para posts sem frontmatter.

## Impact

- **Arquivos modificados**: `core/blog_loader.py`, `views/blog.py`, `views/home.py`, `streamlitApp.py`, `tests/test_blog_loader.py`, `tests/test_app_navigation.py` e, opcionalmente, os posts atuais para demonstrar `featured`/`cover`.
- **Arquivos criados**: `views/components.py` (card e sumário), `core/editorial.py` (seleção de relacionados/anterior/próximo), `views/theme.py` (tokens CSS), `tests/test_editorial.py`.
- **Dependências**: nenhuma nova. A implementação usa apenas Streamlit e a biblioteca padrão já disponíveis.
- **Deploy**: mantido no Streamlit Cloud; mudanças são apenas de código e metadados opcionais dos posts.
