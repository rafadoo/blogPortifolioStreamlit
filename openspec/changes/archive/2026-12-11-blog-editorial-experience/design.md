# Design

## Context

A aplicação mantém `core/blog_loader.py` (parsing/ordenação), `views/blog.py` (índice e leitura), `views/home.py` (proposta de valor) e `streamlitApp.py` (roteamento e CSS inline). Os posts datados têm frontmatter; `exemplo.md` é legado sem frontmatter. A navegação usa `st.query_params`. Veja `proposal.md` para a motivação; as exigências estão nos deltas de `markdown-blog-engine` e `blog-editorial-presentation`.

## Goals / Non-Goals

**Goals:**
- Reutilizar uma única definição de card de post entre home e blog.
- Acrescentar metadados opcionais sem quebrar os quatro posts existentes nem o post legado.
- Oferecer apoios de leitura (sumário, relacionados, anterior/próximo) sem sair do app.

**Non-Goals:**
- Metadados Open Graph, RSS ou vitrine estática — tratados em `blog-seo-sharing`.
- CMS, edição de posts pelo navegador ou novo deploy de infraestrutura.
- Novas dependências de runtime.

## Decisions

### 1. Estender `BlogPost` com três campos opcionais
- **Decisão**: adicionar `featured: bool = False`, `cover: str = ""` e `updated: date | None = None`, preenchidos por conversão segura do frontmatter; valores ausentes/inválidos caem no padrão.
- **Alternativa considerada**: dicionário paralelo de metadados. Rejeitada porque complicaria filtros e testes e duplicaria a origem dos dados.

### 2. Card reutilizável em `views/components.py`
- **Decisão**: `render_post_card(post, ...)` concentra título, resumo, data, tempo de leitura, categoria, tags, selo de destaque e capa com fallback; home e índice do blog chamam a mesma função.
- **Alternativa considerada**: duplicar marcação nas duas views. Rejeitada por gerar estilos divergentes.

### 3. Destaque e recentes com papéis distintos
- **Decisão**: `featured: true` controla a ordem no índice do blog e o selo; a home mostra os três posts publicados mais recentes, marcando com selo os que também são destacados.
- **Alternativa considerada**: usar featured também para escolher os cards da home. Rejeitada porque um post antigo e fixado impediria a home de refletir produção recente.

### 4. Sumário com âncoras dividindo o corpo em seções
- **Decisão**: extrair H2/H3 do corpo, gerar identificadores normalizados e renderizar um marcador de âncora invisível logo antes de cada seção; o texto de cada seção continua sendo renderizado como Markdown nativo pelo Streamlit.
- **Alternativa considerada**: converter o artigo inteiro para HTML e injetá-lo. Rejeitada porque perde o estilo nativo de código/citações e impede o uso de componentes do Streamlit no corpo.
- **Fallback**: se injeção de HTML bruto estiver desabilitada no ambiente, o sumário é exibido como índice textual sem quebra da leitura.

### 5. Seleção de relacionados em módulo puro
- **Decisão**: `core/editorial.py` pontua outros posts publicados por tags em comum (peso maior) e categoria igual (peso menor), completando com os mais recentes quando faltam resultados; anterior/próximo vêm da lista ordenada por data.
- **Alternativa considerada**: calcular isso dentro de `views/blog.py`. Rejeitada por misturar regra de negócio com renderização e dificultar testes.

### 6. Tokens visuais centralizados e título dinâmico
- **Decisão**: `views/theme.py` exporta uma única string CSS consumida pelo orquestrador e pelas views; `streamlitApp.py` resolve o slug de `?post=` com `load_posts()` antes de `st.set_page_config` e usa `f"{titulo} | {nome}"` quando o artigo existe.
- **Alternativa considerada**: manter CSS inline e título fixo. Rejeitada porque duplica estilos e desperdicia o deep link já existente.

## Risks / Trade-offs

- **[HTML bruto restrito no Cloud]** → fallback para índice textual; a leitura e os demais recursos permanecem funcionais.
- **[Divisão do corpo em seções]** → cortes ocorrem apenas em linhas de cabeçalho H2/H3, preservando blocos de código e listas.
- **[Campo `cover` inválido]** → fallback visual, sem imagem quebrada.
- **[Ordenação com featured]** → apenas a ordem de exibição muda; `load_posts()` continua cronológico para anterior/próximo e para o gerador estático.

## Migration Plan

1. Estender o loader e os testes unitários com os três novos campos.
2. Adicionar `core/editorial.py`, `views/components.py` e `views/theme.py` com testes de seleção e de renderização.
3. Integrar em `views/home.py`, `views/blog.py` e `streamlitApp.py`; opcionalmente marcar um post existente como `featured` e outro com `cover`.
4. Rodar `./venv/bin/pytest` completo e conferir as quatro páginas via `AppTest`.
5. **Rollback**: reverter os commits; posts sem os novos campos continuam válidos.

## Open Questions

Nenhuma.
