# Design

## Context

Veja `proposal.md` (`Why`). Comportamento verificado diretamente no navegador (Streamlit 1.68.0, Firefox headless via Marionette):
- O contêiner rolável da aplicação é `[data-testid="stMain"]` (`overflow: auto; height: 100dvh;`), e não `window`.
- Ao rolar a Home até os cards de artigos (`scrollTop ≈ 3053px`) e clicar em `"Ler artigo completo →"`, o Streamlit executa `st.rerun()` e navega para `?page=blog&post=<slug>`. Na re-renderização, `[data-testid="stMain"].scrollTop` salta para **`8940.8px`** (`scrollHeight = 9623px`), abrindo o artigo exatamente no final da página.
- Isso ocorre em todas as transições com `st.rerun()` iniciadas abaixo da dobra (`render_post_card` em `views/components.py`, botões `"Continue lendo"` e anterior/próximo em `views/blog.py`, retorno à listagem, `"Ver todos os artigos →"` em `views/home.py`, abertura de projetos em `views/portfolio.py`), agravado pela ancoragem automática de rolagem do navegador (`overflow-anchor`) durante a montagem de imagens e `components.v1.html` (`render_copy_link_button`).
- `st.markdown("<script>...")` não executa JavaScript no Streamlit 1.68.0; apenas `streamlit.components.v1.html(...)` (como já usado em `views/components.py::render_copy_link_button`) executa JS em iframe same-origin com acesso a `window.parent.document`.

## Goals / Non-Goals

**Goals:**
- Garantir que toda entrada em uma nova rota — especialmente `?page=blog&post=<slug>` a partir de cards, botões anterior/próximo ou link direto — posicione `[data-testid="stMain"]` (e `window.parent`) no topo (`top: 0`), sem salto tardio para o rodapé.
- Impedir que a ancoragem automática de rolagem (`overflow-anchor`) puxe a tela para o fim durante a renderização assíncrona de imagens e iframes.
- Não interferir na navegação por âncoras internas (`#secao` do sumário do artigo) nem resetar a rolagem quando o usuário interage com controles na mesma rota (busca, filtros, troca de tema).

**Non-Goals:**
- Alterar o comportamento da vitrine estática (`scripts/generate_static_site.py`), que já realiza navegação HTTP tradicional por página.
- Modificar `views/components.py::render_copy_link_button` ou remover funcionalidades existentes da leitura dedicada.

## Decisions

### 1. Rastreamento da rota ativa em `streamlitApp.py`
- Definir uma tupla imutável de assinatura da rota atual, por exemplo:
  `current_route = (active_page, active_post_slug, active_project_slug)` (onde `active_post_slug` e `active_project_slug` só ficam preenchidos quando na página correspondente e após normalização).
- Comparar `current_route` com `st.session_state.get("_last_rendered_route")`:
  - Quando houver mudança de rota (ou na abertura inicial de um post/detalhe) e `st.session_state` registrar a transição, atualizar `_last_rendered_route = current_route` e acionar um helper dedicado (ex.: `_render_scroll_to_top_script(nonce)` em `streamlitApp.py` ou `views/components.py`) **ao final do fluxo principal** (após `_KEY_TO_RENDER[active_page](profile=profile)` e rodapé), para que o script execute somente depois que o conteúdo do artigo já tenha sido enfileirado.
  - Quando `current_route == _last_rendered_route` (ex.: digitar na busca do blog, filtrar por categoria/tag, alternar tema claro/escuro), **não** renderizar o script de scroll-to-top.
- **Alternativa rejeitada**: executar `scrollTo(0, 0)` incondicionalmente em todo rerun — quebraria a experiência de busca/filtros no blog e troca de tema no meio da página.

### 2. Execução do scroll via `components.v1.html` (same-origin) + `overflow-anchor: none`
- No script embutido via `components.v1.html(..., height=0)`:
  - Incluir um identificador único/rota (`current_route` + contador incremental em `st.session_state["_scroll_top_nonce"]`) em um comentário HTML/JS para forçar o Streamlit a remontar e reexecutar o iframe a cada transição de rota, inclusive quando o usuário volta para uma rota visitada anteriormente.
  - Verificar `if (!window.parent.location.hash)`: somente se não houver fragmento `#...` na URL, executar `scrollTo({ top: 0, left: 0, behavior: "instant" })` (com fallback `scrollTop = 0`) em `window.parent.document.querySelector('[data-testid="stMain"]')`, `window.parent.document.documentElement` e `window.parent`, repetindo via `requestAnimationFrame` e um `setTimeout(..., 80)` curto para cobrir o ciclo de layout após imagens/componentes montarem.
- Em `views/theme.py`:
  - Adicionar `overflow-anchor: none;` em `[data-testid="stMain"]` e `[data-testid="stMainBlockContainer"]` para eliminar saltos tardios de scroll-anchoring durante o carregamento de imagens e `render_copy_link_button`.
  - Ocultar o container do iframe de altura zero (`[data-testid="stMainBlockContainer"] [data-testid="stElementContainer"]:has(iframe[height="0"]) { display: none !important; }`) para evitar `gap: 1rem` extra no final da página.
- **Alternativa rejeitada**: injetar `<script>` via `st.markdown(..., unsafe_allow_html=True)` — sanitizado/ignorado pelo pipeline React/Markdown do Streamlit 1.68.0.

### 3. Preservação das âncoras do sumário (`render_toc`)
- Cliques nos links `<a href="#secao">` do sumário são tratados nativamente no browser sem acionar rerun no Streamlit; além disso, a checagem `if (!window.parent.location.hash)` protege aberturas diretas com hash (`?page=blog&post=<slug>#secao`).

## Risks / Trade-offs

- [Imagens altas ou `render_copy_link_button` carregarem após `80ms` em conexões lentas] → `overflow-anchor: none` no `[data-testid="stMain"]` impede que o navegador ajuste `scrollTop` para acompanhar inserções abaixo do topo, e o disparo após `requestAnimationFrame` + `80ms` garante que o `scrollTop = 0` inicial prevaleça sem prender o usuário se ele já rolar depois.
- [Navegação pelo botão Voltar/Avançar do navegador alterando `?page=...&post=...`] → a alteração dos query params aciona rerun no Streamlit, muda `current_route` e também dispara o reposicionamento ao topo (exceto quando houver `#hash`).
- [Testes unitários com `AppTest` não executam JavaScript real do iframe] → validar lógica de disparo único por transição de rota e não disparo em re-execuções na mesma rota em `tests/test_app_navigation.py`, regras CSS em `tests/test_theme.py`, e verificação ponta a ponta em navegador headless na etapa de validação.
