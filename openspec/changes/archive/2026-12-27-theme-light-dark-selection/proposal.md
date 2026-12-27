# Proposal

## Why

O tema do blog estava fixado em `base = "dark"` no `.streamlit/config.toml`, com cores literais em `views/theme.py` e nos estilos do `option_menu` (`streamlitApp.py`). Não havia forma de um visitante alternar entre leitura em tema claro e escuro em tempo de execução. Como o `config.toml` só é lido na inicialização do servidor, a seleção precisa acontecer em runtime via tokens CSS.

## What Changes

- Adicionar um seletor de tema textual na sidebar ("Escuro" / "Claro", sem emoji), persistido em `st.session_state` e sincronizado com o parâmetro `?theme=`, de modo que o link compartilhado preserve a preferência.
- Tema padrão centralizado em `data/profile.yaml` (`default_theme: "light"`), carregado por `core/config.py` com fallback seguro para `"light"` quando ausente ou inválido.
- Refatorar `views/theme.py` para um sistema de tokens CSS por paleta (fundo, superfície, texto, texto secundário, borda, acento) com `GLOBAL_CSS`/`ARTICLE_CSS` consumindo variáveis CSS; adicionar sobrescritas para superfícies nativas do Streamlit (alertas `info`/`success`/`warning`, campos, selects, blocos de código, botões e bordas) para que o modo claro não deixe controles escuros.
- Aplicar os mesmos tokens aos estilos do `option_menu` em `streamlitApp.py`, eliminando as cores escuras literais do orquestrador e das views.
- Manter `.streamlit/config.toml` alinhado à paleta clara como paleta **inicial/de fallback** (restrição do Streamlit: `base` não muda em runtime), documentada como tal, evitando flash escuro no carregamento padrão.
- Testes: seleção clara/escura, persistência por query param, fallback de valor inválido, ausência de cores hardcoded nas views e renderização sem exceções nas quatro páginas nos dois modos.
- **BREAKING**: o tema padrão passa a ser o modo claro (`default_theme: "light"`), com alternância imediata para escuro no seletor ou via `?theme=dark`. Rotas, conteúdo, capas e contato permanecem inalterados.

## Capabilities

### New Capabilities

(nenhuma — evolução de contratos existentes)

### Modified Capabilities
- `site-navigation-and-config`: configuração explícita de tema passa a ser a paleta inicial/de fallback, complementada por seleção em runtime persistida em sessão/URL e por `default_theme` na configuração central.
- `interface-visual-identity`: a paleta contida de base neutra + acento único passa a valer tanto para o modo escuro quanto para o modo claro, mantendo legibilidade e ausência de acentos neon.

## Impact

- **Arquivos modificados**: `views/theme.py` (tokens e sobrescritas das duas paletas), `streamlitApp.py` (seletor, sincronização de `?theme=`, estilos do nav), `core/config.py` e `data/profile.yaml` (`default_theme`), `.streamlit/config.toml` (documentação do papel de fallback), `tests/test_theme.py`, `tests/test_config.py`, `tests/test_app_navigation.py`.
- **Dependências**: nenhuma nova (Streamlit >= 1.37 já oferece `st.radio` horizontal e `st.session_state`).
- **Deploy**: inalterado (Streamlit Cloud).
- **Fora de escopo**: alternância de tema na vitrine estática (`site/`, que permanece clara e já é gerada com `PAGE_STYLE` próprio), detecção automática de `prefers-color-scheme`, personalização de cores pelo visitante e temas por post.