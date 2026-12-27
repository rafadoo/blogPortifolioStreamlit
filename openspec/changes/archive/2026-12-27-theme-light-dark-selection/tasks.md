# Tasks

## 1. Tokens CSS e paletas

- [x] 1.1 Em `views/theme.py`, definir `THEME_PALETTES` (`dark`/`light`) e `theme_tokens_css(theme)` com `--bg`, `--surface`, `--text`, `--muted`, `--border`, `--accent` e tokens de alerta; converter `GLOBAL_CSS` e `ARTICLE_CSS` para consumir `var(--...)` em vez de hex literais.
- [x] 1.2 Em `GLOBAL_CSS`, sobrescrever as superfícies nativas do Streamlit com as variáveis (app view, sidebar, header, inputs, selects, `stAlert` info/success/warning, `stCodeBlock`, caption, botões e bordas de container), mantendo legibilidade nos dois modos.
- [x] 1.3 Atualizar `tests/test_theme.py`: ambas as paletas, uso de `var(--...)`, nenhum `<style>` duplicado e nenhum hex da paleta escuro fora de `views/theme.py` (varredura de `streamlitApp.py` e demais views).

## 2. Configuração central e seletor

- [x] 2.1 Adicionar `default_theme: str = "light"` a `SiteProfile` em `core/config.py` (com normalização segura: fora de `{"dark","light"}` → `"light"`), `default_theme: "light"` em `data/profile.yaml` e alinhamento/documentação do papel de fallback em `.streamlit/config.toml`.
- [x] 2.2 Em `streamlitApp.py`, resolver o tema efetivo de `?theme=` → `st.session_state["blog_theme"]` → `profile.default_theme` → `"light"`, injetar `theme_tokens_css(active_theme)` antes de `GLOBAL_CSS` e montar os `styles` do `option_menu` a partir de `THEME_PALETTES[active_theme]` (sem hex literais).
- [x] 2.3 Adicionar na sidebar `st.radio("Tema", ["dark", "light"], format_func=..., horizontal=True, key="blog_theme", on_change=...)` que sincroniza `st.query_params["theme"]`, preservando o roteamento existente.

## 3. Testes de integração

- [x] 3.1 Atualizar `tests/test_config.py` para `default_theme` (padrão `"light"`, override válido `"DARK"` e inválido) e perfil atualizado em `data/profile.yaml`.
- [x] 3.2 Atualizar `tests/test_app_navigation.py` cobrindo: padrão claro, `?theme=dark` com tokens escuros e as quatro páginas sem exceção, `?theme=invalido` com fallback ao padrão e seleção no radio atualizando `?theme=dark`.

## 4. Verificação integrada

- [x] 4.1 Executar `./venv/bin/pytest` completo e `./venv/bin/python scripts/validate_posts.py`; conferir visualmente no app (`./venv/bin/streamlit run streamlitApp.py`) a alternância claro/escuro nas quatro páginas, inclusive formulário, alertas, cards e leitura de artigo com capa.

## Workflow follow-up

- Se necessário, refinar os valores de `THEME_PALETTES` (contraste do acento claro) sem alterar specs nem tasks; se o padrão passar a ser claro, alinhar `.streamlit/config.toml` para evitar flash inicial.
- Ao aprovar a implementação, arquivar a change com o workflow `openspec-archive-change` para sincronizar as specs principais.