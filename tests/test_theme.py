"""Testes para a definição única de estilos da aplicação."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from core.config import PROJECT_ROOT
from views.theme import ARTICLE_CSS, GLOBAL_CSS, THEME_PALETTES, theme_tokens_css


def test_theme_css_is_shared_and_not_duplicated_in_views():
    orchestrator = (PROJECT_ROOT / "streamlitApp.py").read_text(encoding="utf-8")

    assert "<style>" in GLOBAL_CSS
    assert "from views.theme import GLOBAL_CSS" in orchestrator
    assert "st.markdown(GLOBAL_CSS" in orchestrator
    assert "<style>" not in orchestrator

    for view_name in ("home.py", "blog.py", "portfolio.py", "contato.py", "components.py"):
        source = (PROJECT_ROOT / "views" / view_name).read_text(encoding="utf-8")
        assert "<style>" not in source, f"Estilo duplicado em views/{view_name}"


def test_article_css_defines_scaled_reading_column_centrally():
    assert "<style>" in ARTICLE_CSS
    assert "--article-scale: 1.5" in ARTICLE_CSS
    assert ".st-key-article_reading" in ARTICLE_CSS
    assert "max-width: 70ch" in ARTICLE_CSS
    assert "ARTICLE_CSS" in (PROJECT_ROOT / "views" / "blog.py").read_text(encoding="utf-8")


def test_both_palettes_use_centralized_tokens_without_hardcoded_colors():
    assert set(THEME_PALETTES) == {"dark", "light"}
    for name, tokens in THEME_PALETTES.items():
        assert {"bg", "surface", "text", "muted", "border", "accent"} <= set(tokens)
        css = theme_tokens_css(name)
        assert "<style>" in css
        assert f"--bg: {tokens['bg']}" in css

    assert "var(--bg)" in GLOBAL_CSS
    assert "var(--accent)" in GLOBAL_CSS
    assert "stAlertContentInfo" in GLOBAL_CSS
    assert ".st-key-site_cover_banner" in GLOBAL_CSS
    assert "object-fit: cover" in GLOBAL_CSS
    assert "object-position: top center" in GLOBAL_CSS
    assert "border-bottom: 1px solid var(--border)" in GLOBAL_CSS
    assert "padding-top: 0 !important" in GLOBAL_CSS
    assert "display: none !important" in GLOBAL_CSS
    assert "overflow-anchor: none" in GLOBAL_CSS
    assert ".st-key-scroll_to_top_anchor" in GLOBAL_CSS
    assert 'iframe[height="0"]' not in GLOBAL_CSS
    assert '[data-testid="stToolbar"]' in GLOBAL_CSS
    assert '[data-testid="stFullScreenFrame"]:not(:has([aria-label^="Close fullscreen"])) > div' in GLOBAL_CSS
    assert "stElementToolbar" in GLOBAL_CSS

    sources = [PROJECT_ROOT / "streamlitApp.py"] + [
        path for path in sorted((PROJECT_ROOT / "views").glob("*.py")) if path.name != "theme.py"
    ]
    palette_hexes = {
        value.lower()
        for tokens in THEME_PALETTES.values()
        for value in tokens.values()
    }
    for path in sources:
        content = path.read_text(encoding="utf-8").lower()
        for hex_color in palette_hexes:
            assert hex_color not in content, f"Cor fixa {hex_color} em {path.name}"

    streamlit_config = (PROJECT_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8").lower()
    assert 'base = "light"' in streamlit_config
    assert THEME_PALETTES["light"]["bg"].lower() in streamlit_config
    assert THEME_PALETTES["light"]["accent"].lower() in streamlit_config


def test_app_renders_shared_css_without_errors():
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlitApp.py")).run()

    assert not app.exception
    assert any("blog-cover-fallback" in element.value for element in app.markdown)
