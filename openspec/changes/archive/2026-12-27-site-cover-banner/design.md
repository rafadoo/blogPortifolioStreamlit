# Design

## Context

Veja `proposal.md` (`Why`). Estado verificado no repositório:
- `site/capa.png` (`1917x1012` RGBA, ~1,9 MB) e `site/avatar.png` (~648 KB) existem localmente dentro de `site/`, que está no `.gitignore` e é apagado/recriado via `shutil.rmtree` por `scripts/generate_static_site.py`.
- `streamlitApp.py` hoje aponta `AVATAR_PATH = BASE_DIR / "site" / "avatar.png"` e renderiza a sidebar antes do `option_menu` horizontal.
- `views/theme.py` define `.block-container { padding-top: 4rem !important; ... }`, deixando um espaço superior amplo acima do menu.
- `tests/test_theme.py` garante que nenhum `<style>` e nenhum hex das paletas exista fora de `views/theme.py`. `tests/test_no_emoji_ui.py` garante ausência de emojis nas superfícies da UI.

## Goals / Non-Goals

**Goals:**
- Exibir a capa institucional cobrindo toda a faixa superior da área principal, mantendo sempre visível a parte superior da imagem ao recortar a altura.
- Manter a expansão discreta com o mesmo comportamento nativo da imagem do avatar (`stElementToolbar` / tela cheia nativa do `st.image`), sem botão textual extra abaixo do banner.
- Garantir persistência dos ativos visuais no Git e no deploy na Streamlit Cloud sem interferir no build da vitrine estática (`site/`).

**Non-Goals:**
- Incluir a capa na vitrine estática gerada em `site/` (`scripts/generate_static_site.py`).
- Criar interface administrativa para upload ou edição da capa em runtime.

## Decisions

### 1. Versionamento em `assets/` com fallback para `site/`
- Copiar `site/capa.png` → `assets/capa.png` e `site/avatar.png` → `assets/avatar.png`, versionados no Git.
- Em `core/config.py`, criar `ASSETS_DIR = PROJECT_ROOT / "assets"` e `resolve_site_asset(filename: str) -> Path | None` (`assets/` primeiro, fallback para `site/`).
- **Alternativa rejeitada**: abrir exceções `!site/capa.png` no `.gitignore` e proteger arquivos dentro de `generate_static_site.py` — mistura build efêmero de HTML estático com ativos permanentes do app Streamlit.

### 2. Posicionamento e ocultação na leitura de artigo
- Renderizar a capa em `streamlitApp.py` logo acima do `option_menu`, envolvida em `st.container(key="site_cover_banner")`, somente quando `not is_article_reading` (`page == "blog"` com `post=<slug>` válido).
- Reaproveitar a resolução de `article` já realizada para `page_title`, evitando duplicar leitura de posts.
- **Alternativa rejeitada**: colocar a capa apenas em `views/home.py` — o pedido solicita uma capa do site na área superior existente acima do conteúdo principal.

### 3. Estilo full-bleed ancorado no topo via `views/theme.py` e expansão nativa
- Quando `.st-key-site_cover_banner` está presente:
  - `.block-container:has(.st-key-site_cover_banner)` zera `padding-top: 0 !important;` (mantendo `3.5rem` quando não há capa, como na leitura dedicada de artigo).
  - `[data-testid="stAppViewContainer"]:has(.st-key-site_cover_banner) [data-testid="stHeader"]` fica com `background: transparent !important; pointer-events: none !important;` (preservando `pointer-events: auto` em botões/links do header) para o banner cobrir até a borda superior da janela.
  - `.st-key-site_cover_banner` expande de borda a borda (`width: calc(100% + 10rem); margin-left/right: -5rem` no desktop e `calc(100% + 2rem); -1rem` até `768px`).
  - A imagem em estado normal (`:not(:has([aria-label^="Close fullscreen"]))`) usa `height: 200px !important` (`140px !important` em mobile), `object-fit: cover !important`, `object-position: top center !important` (mantendo o topo da arte sempre visível), sem cantos arredondados e com `border-bottom: 1px solid var(--border) !important`.
  - `[data-testid="stElementToolbar"]` é reposicionado para o canto inferior direito dentro do banner (`top: auto !important; bottom: 0.6rem !important; right: 0.75rem !important`) para não ser cortado acima da viewport nem colidir com o `stToolbar`, preservando a estética discreta idêntica à imagem do avatar. Quando expandido para tela cheia (`[aria-label^="Close fullscreen"]` presente), volta para `object-fit: contain`.
- **Alternativa rejeitada**: botão textual `"Expandir capa"` + `st.dialog` abaixo do banner — adiciona ruído visual e destoa da discrição do controle nativo já presente na imagem do avatar.

## Risks / Trade-offs

- [Recorte inferior no modo banner (`object-fit: cover; object-position: top center`) ocultar a metade inferior de artes altas] → mantém a parte superior da arte sempre visível conforme desejado e libera a imagem completa em `object-fit: contain` ao acionar o ícone discreto de tela cheia.
- [Tamanho dos binários no repositório (`assets/capa.png` ~1,9 MB)] → aceito por ser ativo único versionado pelo autor; caso necessário no futuro, pode ser recomprimido sem mudar contratos ou código.
- [Seletores DOM do Streamlit (`[data-testid="stFullScreenFrame"]`, `[data-testid="stElementToolbar"]`, `:has(...)`)] → isolados em `views/theme.py`, testados via `AppTest` na versão 1.68.0 e verificados manualmente no navegador.
