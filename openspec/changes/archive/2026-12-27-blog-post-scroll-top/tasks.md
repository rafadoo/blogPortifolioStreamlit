# Tasks

## 1. Estabilização de rolagem no tema compartilhado

- [x] 1.1 Atualizar `views/theme.py` com `overflow-anchor: none` em `[data-testid="stMain"]` e `[data-testid="stMainBlockContainer"]` e ocultação de containers com `iframe[height="0"]` dentro de `[data-testid="stMainBlockContainer"]`, e adicionar asserções dessas regras em `tests/test_theme.py` (`./venv/bin/pytest tests/test_theme.py` passa).

## 2. Reset de rolagem nas transições de rota em `streamlitApp.py`

- [x] 2.1 Implementar em `streamlitApp.py` o rastreamento de rota `(active_page, active_post_slug, active_project_slug)` via `st.session_state` e o helper de scroll-to-top via `streamlit.components.v1.html(..., height=0)` executado somente quando a rota muda (respeitando `window.parent.location.hash` e rolando `[data-testid="stMain"]` e `window.parent` para o topo após renderização).
- [x] 2.2 Adicionar testes em `tests/test_app_navigation.py` verificando disparo do reset de rolagem ao abrir `?page=blog&post=<slug>` a partir da Home/Blog e ao trocar de artigo, ausência de disparo ao interagir com filtros/busca ou troca de tema na mesma rota, e proteção contra override quando há hash (`./venv/bin/pytest tests/test_app_navigation.py` passa).

## 3. Verificação integrada e validação no navegador

- [x] 3.1 Executar `./venv/bin/pytest` (todos os testes verdes) e validar em navegador real/headless (`./venv/bin/streamlit run streamlitApp.py`) que abrir um post a partir de um card rolado na Home/Blog, dos cards relacionados ou dos botões anterior/próximo posiciona `[data-testid="stMain"]` em `scrollTop = 0`, mantendo funcional o salto pelas âncoras do sumário (`#secao`).

## Workflow follow-up

- Após aprovação e homologação visual, arquivar a change com `openspec-archive-change` para sincronizar as specs principais em `openspec/specs/`.
