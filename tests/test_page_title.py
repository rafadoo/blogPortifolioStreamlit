"""Testes do título da aba para deep links de artigos."""

from __future__ import annotations

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from core.blog_loader import load_posts
from core.config import PROJECT_ROOT, load_profile

APP_PATH = str(PROJECT_ROOT / "streamlitApp.py")


def _capture_page_title(monkeypatch, query_params: dict[str, str]) -> str:
    captured: dict[str, str] = {}
    original = st.set_page_config

    def recording_config(*args, **kwargs):
        captured.update(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(st, "set_page_config", recording_config)
    app = AppTest.from_file(APP_PATH)
    for key, value in query_params.items():
        app.query_params[key] = value
    app.run()

    assert not app.exception
    return str(captured["page_title"])


def test_valid_article_slug_sets_article_title(monkeypatch):
    posts = load_posts()
    if not posts:
        pytest.skip("acervo de posts vazio; deep link sem artigo alvo")
    target = posts[0]

    title = _capture_page_title(
        monkeypatch,
        {"page": "blog", "post": target.slug},
    )

    assert title.startswith(target.title)
    assert title.endswith(load_profile().name)


def test_invalid_article_slug_keeps_default_title(monkeypatch):
    title = _capture_page_title(
        monkeypatch,
        {"page": "blog", "post": "post-inexistente"},
    )

    assert title == "Rafael do Ó | Infraestrutura, Open Source & IA"
