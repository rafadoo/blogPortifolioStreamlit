"""Definição única de estilos e paletas compartilhadas pelo orquestrador e pelas views."""

from __future__ import annotations

THEME_PALETTES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#111110",
        "surface": "#191816",
        "text": "#eceae4",
        "muted": "#9c988f",
        "border": "#2b2926",
        "accent": "#d4a373",
        "info_bg": "#18222a",
        "info_border": "#334d63",
        "success_bg": "#15241c",
        "success_border": "#2d5943",
        "warning_bg": "#292113",
        "warning_border": "#6e5423",
        "error_bg": "#291618",
        "error_border": "#6e3136",
    },
    "light": {
        "bg": "#f4efe6",
        "surface": "#ebe3d5",
        "text": "#2c241b",
        "muted": "#6e6253",
        "border": "#d6cab8",
        "accent": "#8c4a27",
        "info_bg": "#e4edf2",
        "info_border": "#88a8ba",
        "success_bg": "#e5ede4",
        "success_border": "#7ea383",
        "warning_bg": "#f3e8cf",
        "warning_border": "#b89246",
        "error_bg": "#f2e1df",
        "error_border": "#b86b66",
    },
}


def theme_tokens_css(theme: str) -> str:
    """Bloco <style> que define as variáveis CSS da paleta ativa."""
    tokens = THEME_PALETTES.get(theme, THEME_PALETTES["light"])
    declarations = "\n".join(f"        --{key}: {value};" for key, value in tokens.items())
    return f"""
<style>
    :root {{
{declarations}
    }}
</style>
"""


GLOBAL_CSS = """
<style>
    .block-container {
        padding-top: 3.5rem !important;
        padding-bottom: 1rem;
        padding-left: 5rem !important;
        padding-right: 5rem !important;
    }

    .block-container:has(.st-key-site_cover_banner) {
        padding-top: 0 !important;
    }

    [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] style):not(:has(p, h1, h2, h3, h4, h5, h6, ul, ol, pre, blockquote, table, hr, a, img, svg, button)),
    .st-key-scroll_to_top_anchor {
        display: none !important;
    }

    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        overflow-anchor: none;
    }

    .st-key-site_cover_banner {
        width: calc(100% + 10rem) !important;
        max-width: none !important;
        align-self: stretch !important;
        margin-top: 0 !important;
        margin-left: -5rem !important;
        margin-right: -5rem !important;
        margin-bottom: 1rem !important;
        padding: 0 !important;
    }

    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])),
    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) > div,
    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) [data-testid="stImage"],
    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) [data-testid="stImageContainer"] {
        width: 100% !important;
        max-width: 100% !important;
    }

    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) [data-testid="stImage"] img {
        display: block !important;
        width: 100% !important;
        height: 200px !important;
        object-fit: cover !important;
        object-position: top center !important;
        border-radius: 0 !important;
        border: none !important;
        border-bottom: 1px solid var(--border) !important;
    }

    .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) [data-testid="stElementToolbar"] {
        top: auto !important;
        bottom: 0.6rem !important;
        right: 0.75rem !important;
        z-index: 20 !important;
    }

    /* Superfícies base do Streamlit */
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stSidebar"],
    [data-testid="stBottom"] {
        background: var(--bg) !important;
        color: var(--text) !important;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid var(--border) !important;
    }

    header[data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0);
        height: 3rem;
    }

    [data-testid="stAppViewContainer"]:has(.st-key-site_cover_banner) [data-testid="stHeader"],
    [data-testid="stAppViewContainer"]:has(.st-key-site_cover_banner) [data-testid="stToolbar"] {
        background: transparent !important;
        pointer-events: none !important;
    }

    [data-testid="stAppViewContainer"]:has(.st-key-site_cover_banner) [data-testid="stHeader"] button,
    [data-testid="stAppViewContainer"]:has(.st-key-site_cover_banner) [data-testid="stHeader"] a {
        pointer-events: auto !important;
    }

    button[kind="header"] {
        background-color: transparent;
        color: var(--accent) !important;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .nav-link {
        padding: 8px 20px !important;
    }

    .stMarkdown,
    .stMarkdown p,
    .stMarkdown li,
    label,
    .stTextInput label,
    .stSelectbox label {
        color: var(--text) !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
    }

    /* Controles nativos */
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-baseweb="menu"],
    [data-baseweb="popover"] {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }

    [data-testid="stCodeBlock"],
    [data-testid="stCodeBlock"] pre,
    .stMarkdown code {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }

    .stButton button[kind="secondary"],
    .stLinkButton a {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }

    .stButton button[kind="primary"],
    [data-testid="stFormSubmitButton"] button[kind="primary"] {
        background-color: var(--accent) !important;
        color: #ffffff !important;
        border-color: var(--accent) !important;
    }

    /* Alertas nativos (info/success/warning/error) */
    [data-testid="stAlert"] {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
    }

    [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
        background-color: var(--info_bg) !important;
        border-color: var(--info_border) !important;
    }

    [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
        background-color: var(--success_bg) !important;
        border-color: var(--success_border) !important;
    }

    [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {
        background-color: var(--warning_bg) !important;
        border-color: var(--warning_border) !important;
    }

    [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
        background-color: var(--error_bg) !important;
        border-color: var(--error_border) !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-color: var(--border) !important;
        background-color: var(--bg) !important;
    }

    /* Componentes editoriais do blog */
    .blog-cover-fallback {
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 140px;
        border-radius: 8px;
        border: 1px solid var(--border);
        background: var(--surface);
        color: var(--muted);
        font-size: 0.95rem;
        margin-bottom: 0.75rem;
    }

    .blog-toc {
        border-left: 2px solid var(--border);
        background: var(--surface);
        border-radius: 4px;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0 1.25rem 0;
    }

    .blog-toc ul {
        list-style: none;
        padding-left: 0;
        margin: 0.5rem 0 0 0;
    }

    .blog-toc-item { margin: 0.25rem 0; }
    .blog-toc-level-3 { margin-left: 1.25rem; }
    .blog-toc a { color: var(--accent); text-decoration: none; }
    .blog-toc a:hover { text-decoration: underline; }

    .blog-anchor {
        display: block;
        scroll-margin-top: 5rem;
        height: 0;
        visibility: hidden;
    }

    .blog-copy-button {
        background: transparent;
        color: var(--text);
        border: 1px solid var(--border);
        border-radius: 6px;
        padding: 0.35rem 0.9rem;
        cursor: pointer;
        font-size: 0.9rem;
    }

    .blog-copy-button:hover {
        color: var(--accent);
        border-color: var(--accent);
    }

    .st-key-contact_hp_website {
        position: absolute !important;
        left: -9999px !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        .st-key-site_cover_banner {
            width: calc(100% + 2rem) !important;
            max-width: none !important;
            margin-left: -1rem !important;
            margin-right: -1rem !important;
        }

        .st-key-site_cover_banner [data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) [data-testid="stImage"] img {
            height: 140px !important;
        }
    }
</style>
"""


ARTICLE_CSS = """
<style>
    .st-key-article_reading {
        --article-scale: 1.5;
        max-width: 70ch;
        margin-inline: auto;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h1 {
        font-size: calc(2.25rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h2 {
        font-size: calc(1.5rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] h3 {
        font-size: calc(1.25rem * var(--article-scale)) !important;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] p,
    .st-key-article_reading [data-testid="stMarkdownContainer"] li {
        font-size: calc(1rem * var(--article-scale)) !important;
        line-height: 1.65;
    }

    .st-key-article_reading [data-testid="stMarkdownContainer"] code,
    .st-key-article_reading [data-testid="stCodeBlock"] {
        font-size: calc(0.9rem * var(--article-scale)) !important;
    }

    .st-key-article_reading .blog-toc li {
        font-size: 0.95rem !important;
        line-height: 1.4;
    }

    .st-key-article_reading [data-testid="stCaptionContainer"] p {
        font-size: 0.875rem !important;
    }
</style>
"""