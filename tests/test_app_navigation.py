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
    next(b for b in at.button if b.label == "Enviar Proposta").click().run()

    assert not at.exception
    assert len(at.error) >= 1


def test_contact_fallback_without_secrets_and_webhook_with_cooldown():
    unconfigured = _run_app({"page": "contato"})
    unconfigured.text_input(key="contact_name").set_value("Maria Silva")
    unconfigured.text_input(key="contact_email").set_value("maria@empresa.com")
    unconfigured.text_area(key="contact_message").set_value(
        "Precisamos implantar automação com n8n e RAG local."
    )
    next(b for b in unconfigured.button if b.label == "Enviar Proposta").click().run()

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
        next(b for b in configured.button if b.label == "Enviar Proposta").click().run()
        assert not configured.exception
        assert mocked_post.call_count == 1
        assert any("sucesso" in s.value.lower() for s in configured.success)

        # Segundo envio imediato na mesma sessão deve acionar cooldown
        next(b for b in configured.button if b.label == "Enviar Proposta").click().run()
        assert not configured.exception
        assert mocked_post.call_count == 1
        assert any("Aguarde" in w.value for w in configured.warning)


def test_default_light_theme_and_dark_theme_across_all_sections():
    default_app = _run_app()
    assert not default_app.exception
    assert default_app.session_state["blog_theme"] == "light"
    assert default_app.query_params["theme"] == "light"
    assert "--bg: #f4efe6" in "\n".join(m.value for m in default_app.markdown)

    for theme, expected_bg, expected_accent in (
        ("light", "#f4efe6", "#8c4a27"),
        ("dark", "#111110", "#d4a373"),
    ):
        for page in ("inicio", "blog", "portfolio", "contato"):
            app = _run_app({"page": page, "theme": theme})
            assert not app.exception
            assert app.session_state["blog_theme"] == theme
            markdown = "\n".join(m.value for m in app.markdown)
            assert f"--bg: {expected_bg}" in markdown
            assert f"--accent: {expected_accent}" in markdown


def test_invalid_theme_falls_back_to_default():
    at = _run_app({"theme": "desconhecido"})

    assert not at.exception
    assert at.session_state["blog_theme"] == "light"
    assert at.query_params["theme"] == "light"
    assert "--bg: #f4efe6" in "\n".join(m.value for m in at.markdown)


def test_theme_radio_updates_query_param_and_palette():
    at = _run_app()
    radio = at.sidebar.radio[0]
    assert radio.label == "Tema"

    radio.set_value("dark").run()

    assert not at.exception
    assert at.query_params["theme"] == "dark"
    assert at.session_state["blog_theme"] == "dark"
    assert "--bg: #111110" in "\n".join(m.value for m in at.markdown)

    at.sidebar.radio[0].set_value("light").run()

    assert not at.exception
    assert at.query_params["theme"] == "light"
    assert at.session_state["blog_theme"] == "light"
    assert "--bg: #f4efe6" in "\n".join(m.value for m in at.markdown)


def _has_site_cover_banner(app: AppTest) -> bool:
    return any(
        "Ararauna" in str(img.proto)
        for img in app.main.image
    )


def test_site_cover_banner_renders_across_sections_without_extra_button():
    for theme in ("light", "dark"):
        for page in ("inicio", "blog", "portfolio", "contato"):
            app = _run_app({"page": page, "theme": theme})
            assert not app.exception
            assert _has_site_cover_banner(app)
            assert not any(b.label == "Expandir capa" for b in app.button)


def test_site_cover_banner_omitted_in_article_reading_and_when_missing():
    posts = load_posts()
    if posts:
        article_app = _run_app({"page": "blog", "post": posts[0].slug})
        assert not article_app.exception
        assert not _has_site_cover_banner(article_app)

    missing_post_app = _run_app({"page": "blog", "post": "post-inexistente"})
    assert not missing_post_app.exception
    assert _has_site_cover_banner(missing_post_app)

    with patch("core.config.resolve_site_asset", return_value=None):
        no_asset_app = _run_app()
        assert not no_asset_app.exception
        assert not _has_site_cover_banner(no_asset_app)


def test_scroll_to_top_triggers_only_on_route_transitions_and_preserves_hash():
    posts = load_posts()
    if not posts:
        pytest.skip("acervo de posts vazio; navegação de post indisponível")

    html_calls: list[tuple[str, int]] = []

    def _capture_html(body: str, height: int | None = None, **_kwargs):
        html_calls.append((body, height or 0))

    with patch("streamlit.components.v1.html", side_effect=_capture_html):
        app = _run_app({"page": "inicio"})
        assert not app.exception
        assert app.session_state["_last_rendered_route"] == ("inicio", "", "")
        assert app.session_state["_scroll_top_nonce"] == 1
        assert "main_nav" in app.session_state
        assert any(
            "scroll_to_top_anchor" in getattr(c.proto, "id", "")
            for c in app.main.children.values()
        )
        assert len(html_calls) == 1
        first_html, first_height = html_calls[-1]
        assert first_height == 0
        assert "window.parent" in first_html
        assert "location.hash" in first_html
        assert '[data-testid="stMain"]' in first_html

        # Troca de tema na mesma rota não deve disparar novo reset de rolagem
        app.sidebar.radio[0].set_value("dark").run()
        assert not app.exception
        assert app.session_state["_scroll_top_nonce"] == 1
        assert not any(
            "scroll_to_top_anchor" in getattr(c.proto, "id", "")
            for c in app.main.children.values()
        )
        assert len(html_calls) == 1

        # Abrir post a partir de card na Home dispara reset de rolagem
        read_btn = next(b for b in app.button if "Ler artigo completo" in b.label)
        read_btn.click().run()
        assert not app.exception
        assert app.query_params["page"] == "blog"
        opened_slug = app.query_params["post"]
        assert app.session_state["_last_rendered_route"] == ("blog", opened_slug, "")
        assert app.session_state["_scroll_top_nonce"] == 2
        scroll_calls_after_open = [c for c in html_calls if "scroll-reset:" in c[0]]
        assert len(scroll_calls_after_open) == 2

        # Se houver post relacionado ou adjacente, navegar para outro artigo dispara novo reset
        other_post_btns = [
            b for b in app.button if "Ler artigo →" in b.label or b.label.endswith("→") and "Contato" not in b.label
        ]
        if other_post_btns:
            other_post_btns[0].click().run()
            assert not app.exception
            assert app.session_state["_scroll_top_nonce"] == 3
            assert len([c for c in html_calls if "scroll-reset:" in c[0]]) == 3

        # Voltar ao índice do blog e usar filtros na mesma rota
        back_btn = next(b for b in app.button if "Voltar para todos os artigos" in b.label)
        back_btn.click().run()
        assert not app.exception
        assert app.session_state["_last_rendered_route"] == ("blog", "", "")
        nonce_at_blog = app.session_state["_scroll_top_nonce"]
        scroll_count_at_blog = len([c for c in html_calls if "scroll-reset:" in c[0]])

        app.text_input(key="blog_search_query").set_value("Open Source").run()
        assert not app.exception
        assert app.session_state["_scroll_top_nonce"] == nonce_at_blog
        assert len([c for c in html_calls if "scroll-reset:" in c[0]]) == scroll_count_at_blog
