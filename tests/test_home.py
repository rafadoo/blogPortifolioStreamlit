"""Testes de integração do bloco de artigos recentes na home."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from core.blog_loader import load_posts
from core.config import PROJECT_ROOT

APP_PATH = str(PROJECT_ROOT / "streamlitApp.py")


def test_home_shows_recent_posts_block_and_blog_cta():
    posts = load_posts()
    expected_cards = min(3, len(posts))
    if expected_cards == 0:
        pytest.skip("acervo de posts vazio; bloco de recentes omitido por design")

    at = AppTest.from_file(APP_PATH).run()

    assert not at.exception
    assert any("Últimos artigos" in header.value for header in at.header)
    cards = [button for button in at.button if button.label == "Ler artigo completo →"]
    assert len(cards) == expected_cards

    cta = next(button for button in at.button if button.label == "Ver todos os artigos →")
    cta.click().run()

    assert not at.exception
    assert at.query_params["page"] == "blog"


def test_home_omits_recent_block_when_there_are_no_posts():
    with patch("views.home.load_posts", return_value=[]):
        at = AppTest.from_file(APP_PATH).run()

    assert not at.exception
    assert not any("Últimos artigos" in header.value for header in at.header)
