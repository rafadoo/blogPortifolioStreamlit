"""Testes de integração com AppTest cobrindo navegação, deep links e contato."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from core.blog_loader import load_posts
from core.config import PROJECT_ROOT

APP_PATH = str(PROJECT_ROOT / "streamlitApp.py")


def _run_app(query_params: dict[str, str] | None = None, secrets: dict[str, str] | None = None) -> AppTest:
    at = AppTest.from_file(APP_PATH)
    if query_params:
        for key, value in query_params.items():
            at.query_params[key] = value
    if secrets:
        for key, value in secrets.items():
            at.secrets[key] = value
    return at.run()


def test_renders_all_four_sections_and_invalid_page_fallback():
    home = _run_app()
    assert not home.exception
    assert any("Infraestrutura" in t.value for t in home.title)
    sidebar_md = "\n".join(m.value for m in home.sidebar.markdown)
    assert "Atuação & Disponibilidade" in sidebar_md
    assert "Status da Infra" not in sidebar_md

    blog = _run_app({"page": "blog"})
    assert not blog.exception
    assert any("Insights" in t.value for t in blog.title)

    portfolio = _run_app({"page": "portfolio"})
    assert not portfolio.exception
    assert any("Soluções Corporativas" in t.value for t in portfolio.title)

    contato = _run_app({"page": "contato"})
    assert not contato.exception
    assert any("construir algo juntos" in t.value for t in contato.title)

    fallback = _run_app({"page": "rota-desconhecida"})
    assert not fallback.exception
    assert fallback.query_params["page"] == "inicio"
    assert any("Infraestrutura" in t.value for t in fallback.title)


def test_blog_deep_link_and_unknown_slug_fallback():
    posts = load_posts()
    if not posts:
        pytest.skip("acervo de posts vazio; deep link sem artigo alvo")
    target = posts[0]

    at = _run_app({"page": "blog", "post": target.slug})
    assert not at.exception
    assert any(target.title in t.value for t in at.title)
    assert any("min de leitura" in c.value for c in at.caption)

    cta_btn = next(b for b in at.button if "Contato" in b.label)
    cta_btn.click().run()
    assert not at.exception
    assert at.query_params["page"] == "contato"
    assert any("construir algo juntos" in t.value for t in at.title)

    missing = _run_app({"page": "blog", "post": "post-inexistente"})
    assert not missing.exception
    assert any("não encontrado" in w.value for w in missing.warning)
    assert any("Insights" in t.value for t in missing.title)


def test_portfolio_deep_link_and_unknown_slug_fallback():
    at = _run_app({"page": "portfolio", "project": "rag-chatbot-corporativo"})
    assert not at.exception
    assert any("RAG Chatbot" in t.value for t in at.title)
    assert any("Desafio" in s.value for s in at.subheader)
    assert any("Arquitetura" in s.value for s in at.subheader)

    cta_btn = next(b for b in at.button if "Solicitar solução semelhante" in b.label)
    cta_btn.click().run()
    assert not at.exception
    assert at.query_params["page"] == "contato"

    missing = _run_app({"page": "portfolio", "project": "projeto-inexistente"})
    assert not missing.exception
    assert any("não encontrado" in w.value for w in missing.warning)
    assert any("Soluções Corporativas" in t.value for t in missing.title)


def test_contact_view_has_no_raw_formsubmit_and_validates_fields():
    at = _run_app({"page": "contato"})
    assert not at.exception

    rendered_markdown = "\n".join(m.value for m in at.markdown)
    assert "formsubmit.co" not in rendered_markdown
    assert "_captcha" not in rendered_markdown
    assert "rafaeldoo@protonmail.com" not in rendered_markdown

    at.text_input(key="contact_name").set_value("A")
    at.text_input(key="contact_email").set_value("invalido")
    at.text_area(key="contact_message").set_value("curta")
    at.button[0].click().run()

    assert not at.exception
    assert len(at.error) >= 1


def test_contact_fallback_without_secrets_and_webhook_with_cooldown():
    unconfigured = _run_app({"page": "contato"})
    unconfigured.text_input(key="contact_name").set_value("Maria Silva")
    unconfigured.text_input(key="contact_email").set_value("maria@empresa.com")
    unconfigured.text_area(key="contact_message").set_value(
        "Precisamos implantar automação com n8n e RAG local."
    )
    unconfigured.button[0].click().run()

    assert not unconfigured.exception
    assert any("Calendly" in info.value for info in unconfigured.info)

    configured = _run_app(
        {"page": "contato"},
        secrets={"CONTACT_WEBHOOK_URL": "https://n8n.example.com/webhook/lead"},
    )
    configured.text_input(key="contact_name").set_value("Maria Silva")
    configured.text_input(key="contact_email").set_value("maria@empresa.com")
    configured.text_area(key="contact_message").set_value(
        "Precisamos implantar automação com n8n e RAG local."
    )

    with patch(
        "core.contact_service.requests.post",
        return_value=SimpleNamespace(raise_for_status=lambda: None),
    ) as mocked_post:
        configured.button[0].click().run()
        assert not configured.exception
        assert mocked_post.call_count == 1
        assert any("sucesso" in s.value.lower() for s in configured.success)

        # Segundo envio imediato na mesma sessão deve acionar cooldown
        configured.button[0].click().run()
        assert not configured.exception
        assert mocked_post.call_count == 1
        assert any("Aguarde" in w.value for w in configured.warning)
