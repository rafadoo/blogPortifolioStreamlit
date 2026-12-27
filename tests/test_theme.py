"""Testes para a definição única de estilos da aplicação."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from core.config import PROJECT_ROOT
from views.theme import ARTICLE_CSS, GLOBAL_CSS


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


def test_app_renders_shared_css_without_errors():
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlitApp.py")).run()

    assert not app.exception
    assert any("blog-cover-fallback" in element.value for element in app.markdown)
