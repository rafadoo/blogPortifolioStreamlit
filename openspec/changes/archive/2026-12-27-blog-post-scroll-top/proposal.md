# Proposal

## Why

Ao navegar para a leitura dedicada de um post (`?page=blog&post=<slug>`), seja a partir dos cards da Home/Blog ou da navegação interna entre artigos ("Continue lendo" e posts anterior/próximo), a página abre rolada até o final do artigo em vez de começar pelo topo. Isso ocorre porque o Streamlit 1.68.0 mantém o `scrollTop` do contêiner `[data-testid="stMain"]` entre execuções (`st.rerun()`) e a ancoragem de rolagem do navegador (`overflow-anchor`) desloca o ponto de visualização para o fim do conteúdo à medida que blocos inferiores (como `components.v1.html` e imagens) são montados.

## What Changes

- Garantir que a transição para a leitura dedicada de um artigo (`?page=blog&post=<slug>`) — e mudanças de rota entre páginas/itens via botões e menu — reinicie a rolagem de `[data-testid="stMain"]` (e `window`) para o topo (`y = 0`), quando não houver fragmento de âncora (`#...`) ativo na URL.
- Desativar a ancoragem automática de rolagem (`overflow-anchor: none`) no contêiner principal em `views/theme.py` para evitar saltos verticais tardios durante o carregamento de imagens e componentes HTML incorporados.
- Preservar o comportamento esperado de navegação intra-artigo (links do sumário `#secao`) e interações na mesma página (busca, filtros, troca de tema) sem forçar retorno indevido ao topo.
- Adicionar testes unitários e de integração (`tests/test_app_navigation.py`, `tests/test_theme.py`) cobrindo disparo do reset de rolagem na troca de rota/artigo, não disparo em interações na mesma rota e regras CSS centralizadas.
- **BREAKING**: nenhum. URLs, roteamento por query params, sumário de artigos e demais views permanecem compatíveis.

## Capabilities

### New Capabilities

(nenhuma — evolução dos contratos existentes de navegação do site e apresentação editorial do blog)

### Modified Capabilities

- `site-navigation-and-config`: passa a exigir que transições de rota para uma nova página ou item (`?page=blog&post=<slug>`, `?page=portfolio&project=<slug>`, troca de seção) reposicionem a área principal para o topo, preservando navegação por âncora de hash quando presente e mantendo a rolagem atual em interações dentro da mesma rota.
- `blog-editorial-presentation`: passa a cobrir a abertura da leitura dedicada de artigo pelo topo da página (tanto em links diretos quanto ao clicar em cards ou artigos adjacentes/relacionados), sem deslocamento para o rodapé e sem quebrar o salto pelas âncoras do sumário interno.

## Impact

- **Arquivos modificados**: `streamlitApp.py` (detecção de transição de rota via `st.session_state` e disparo único do componente de scroll-to-top), `views/theme.py` (`overflow-anchor: none` no contêiner principal e ocultação de eventual container de altura zero do utilitário de scroll), `tests/test_app_navigation.py`, `tests/test_theme.py`.
- **Dependências**: nenhuma nova (`streamlit.components.v1.html` já disponível e utilizado no projeto).
- **Vitrine estática**: `scripts/generate_static_site.py` gera HTML estático tradicional (sem `st.rerun()`), permanecendo inalterado.
