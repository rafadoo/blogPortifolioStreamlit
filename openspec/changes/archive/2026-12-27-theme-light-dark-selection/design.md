# Design

## Context

Veja proposal.md (Why). Estado atual verificado:

- `.streamlit/config.toml` fixa `base = "dark"` e `primaryColor = "#60a5fa"`, `backgroundColor = "#0e1117"`, `secondaryBackgroundColor = "#161b22"`, `textColor = "#e6edf3"`. O Streamlit lê isso uma única vez na inicialização — **não há API de runtime para trocar `base` por sessão**.
- `views/theme.py` concentra `GLOBAL_CSS` e `ARTICLE_CSS` com cores literais do modo escuro (`#0e1117`, `#161b22`, `#e6edf3`, `#8b949e`, `#30363d`, `#60a5fa`). `tests/test_theme.py` garante: `<style>` existe em ambos, nenhum `<style>` em `streamlitApp.py`/views, e `GLOBAL_CSS` é injetado pelo orquestrador.
- `streamlitApp.py` repete cores escuras nos `styles` do `option_menu` (`#8b949e`, `#60a5fa`, `#e6edf3`).
- `_sync_query_params_from_menu` remove apenas `post`/`project` ao trocar de página — um parâmetro `theme` sobrevive à navegação sem alterar o roteamento existente.
- `core/config.py::SiteProfile` + `data/profile.yaml` são a fonte central de configuração (padrões seguros em `_DEFAULT_DATA`).
- Vitrine estática (`scripts/generate_static_site.py::PAGE_STYLE`) já é clara e fica fora do escopo.
- Ambiente: Streamlit 1.68.0 (`st.radio` horizontal e `st.session_state` disponíveis).

## Goals / Non-Goals

**Goals:**
- Alternância clara/escura persistida na sessão e compartilhável via URL, com padrão configurável centralmente.
- Uma única fonte de tokens para as duas paletas, sem cores literais espalhadas por views/orquestrador.
- Coerência visual completa: app, sidebar, navegação, controles nativos, alertas, código e leitura de artigo acompanham o modo ativo.

**Non-Goals:**
- Alternância de tema na vitrine estática (`site/`), que permanece clara.
- Detecção automática de `prefers-color-scheme`, editor de cores ou tema por post.
- Alterar `base` do `config.toml` em runtime (impossível no Streamlit).

## Decisions

### 1. Mecanismo: variáveis CSS por paleta + injeção condicional

Manter `.streamlit/config.toml` alinhado à paleta **inicial/de fallback** (clara: `base = "light"`, `#f4efe6`, `#ebe3d5`, `#2c241b`, `#8c4a27`) para evitar flash no carregamento padrão. Em `views/theme.py`, definir:
- `THEME_PALETTES = {"dark": {...}, "light": {...}}` com tokens semânticos (`bg`, `surface`, `text`, `muted`, `border`, `accent`);
- `theme_tokens_css(theme: str) -> str`: um bloco `<style>` com `:root` definindo `--bg`, `--surface`, `--text`, `--muted`, `--border`, `--accent` (e variáveis de alerta) para a paleta ativa;
- `GLOBAL_CSS` e `ARTICLE_CSS` passam a consumir apenas `var(--...)`, preservando os nomes e o invariante de que todo `<style>` vive em `views/theme.py`.

`streamlitApp.py` injeta `theme_tokens_css(active_theme)` antes de `GLOBAL_CSS` (e `views/blog.py` continua injetando `ARTICLE_CSS`), ambos via `st.markdown(..., unsafe_allow_html=True)`. Alternativa rejeitada: editar `.streamlit/config.toml` em disco — não afeta sessões já abertas e é incompatível com deploy somente-leitura na Streamlit Cloud.

### 2. Paletas (mesma contenção, dois fundos)

| Token | Escuro | Claro (padrão) |
|---|---|---|
| `--bg` | `#111110` | `#f4efe6` |
| `--surface` | `#191816` | `#ebe3d5` |
| `--text` | `#eceae4` | `#2c241b` |
| `--muted` | `#9c988f` | `#6e6253` |
| `--border` | `#2b2926` | `#d6cab8` |
| `--accent` | `#d4a373` | `#8c4a27` |

Ambas as paletas usam tons neutros/quentes contidos e acento único sóbrio, sem neon. O `.streamlit/config.toml` acompanha a paleta clara padrão para evitar flash inicial.

### 3. Superfícies nativas do Streamlit

`base = "dark"` faz os widgets e alertas nativos renderizarem escuros mesmo com CSS de página claro. `GLOBAL_CSS` sobrescreve via variáveis: `[data-testid="stAppViewContainer"]`, `[data-testid="stSidebar"]`, `[data-testid="stHeader"]`, `[data-testid="stTextInput"] input`, `[data-testid="stSelectbox"]`, `[data-testid="stAlert"]` (info/success/warning: fundo, borda e texto próprios por modo), `[data-testid="stCodeBlock"]`, `[data-testid="stCaptionContainer"]`, botões (`stButton`, `stLinkButton`) e bordas de `.stVerticalBlockBorderWrapper`. Seletores com `!important` quando necessário, isolados em `views/theme.py`. Risco de mudança de DOM do baseweb mitigado por centralização e testes visuais.

### 4. Estado, seletor e URL

- `core/config.py::SiteProfile` ganha `default_theme: str = "light"`, lido de `data/profile.yaml` (`default_theme: "light"`), com normalização segura (`str(...).strip().lower()`; fora de `{"dark","light"}` → `"light"`).
- Em `streamlitApp.py`, antes de `st.set_page_config`: resolver tema efetivo = `?theme=` válido → `st.session_state["blog_theme"]` válido → `profile.default_theme` → `"light"`; gravar em `st.session_state["blog_theme"]`.
- Sidebar: `st.radio("Tema", options=["dark", "light"], format_func=lambda v: "Escuro" if v == "dark" else "Claro", horizontal=True, key="blog_theme", on_change=...)`; o callback atualiza `st.query_params["theme"] = st.session_state["blog_theme"]`. Sem emoji, coerente com a identidade minimalista.
- `option_menu` recebe `styles` montados a partir de `THEME_PALETTES[active_theme]` (sem hex literal no orquestrador).
- `_sync_query_params_from_menu` continua preservando `theme` ao trocar de página.

### 5. Testes

- `tests/test_theme.py`: ambas as paletas definidas, `GLOBAL_CSS`/`ARTICLE_CSS` usando `var(--...)`, `<style>` ausente de `streamlitApp.py`/views e nenhum hex da paleta escura fora de `views/theme.py` (varredura de fonte).
- `tests/test_config.py`: `default_theme` padrão `"light"` e override por YAML (`"DARK"`)/valor inválido.
- `tests/test_app_navigation.py`: padrão claro; `?theme=dark` injeta tokens escuros e renderiza as 4 páginas sem exceção; `?theme=invalido` cai no padrão; seleção no radio atualiza `?theme=dark`.

## Risks / Trade-offs

- [Seletores internos do Streamlit (baseweb/testids) mudam entre versões] → concentrados em `views/theme.py`, verificados na versão instalada (1.68) e cobertos por AppTest + revisão visual; requisito executa em Streamlit >= 1.37.
- [Flash claro breve ao abrir `?theme=dark` em sessão nova] → aceito enquanto `default_theme` for `"light"` (alinhado ao `config.toml`); mitigável alinhando o `config.toml` se o padrão mudar.
- [Alertas nativos `st.info`/`success`/`warning` herdarem cor do `base="dark"`] → sobrescritas explícitas por tipo de alerta nas duas paletas, preservando o contrato "alertas só para mensagens de sistema" de `interface-identity`.

## Migration Plan

1. Tokens/paletas em `views/theme.py` → configuração padrão em `core/config.py`/`data/profile.yaml` → seletor/URL/nav em `streamlitApp.py` → testes → verificação completa.
2. `./venv/bin/pytest` após cada etapa. Sem migração de posts, imagens ou segredos; rollback trivial via `git revert`.

## Open Questions

- Nenhum bloqueante. Os valores exatos da paleta clara ficam centralizados em `THEME_PALETTES` para ajuste visual fino sem mudar contratos ou tasks.