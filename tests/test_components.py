"""Testes de renderização dos componentes editoriais do blog."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from views.components import split_sections


def test_card_without_cover_uses_fallback_and_toc_is_hidden_without_headings():
    app = AppTest.from_string(
        """
from datetime import date
from core.blog_loader import BlogPost
from views.components import render_post_card, render_toc, split_sections

post = BlogPost(
    slug="sem-capa",
    title="Sem Capa",
    date=date(2026, 3, 1),
    summary="Resumo do artigo.",
    category="Geral",
)
render_post_card(post, key_prefix="card")
prefix, sections = split_sections("Texto corrido sem subtítulos.")
render_toc(sections)
"""
    ).run()

    assert not app.exception
    markdown = "\n".join(element.value for element in app.markdown)
    subheaders = "\n".join(element.value for element in app.subheader)
    assert "blog-cover-fallback" in markdown
    assert "Sem Capa" in subheaders
    assert "blog-toc" not in markdown


def test_split_sections_extracts_headings_and_ignores_code_fences():
    content = (
        "Introdução\n\n"
        "## Primeira Seção\n\nTexto um.\n\n"
        "### Subseção\n\nTexto dois.\n\n"
        "```python\n## dentro de código\n```\n\n"
        "## Primeira Seção\n\nTexto três.\n"
    )

    prefix, sections = split_sections(content)

    assert prefix == "Introdução"
    assert [section.title for section in sections] == [
        "Primeira Seção",
        "Subseção",
        "Primeira Seção",
    ]
    assert [section.anchor for section in sections] == [
        "primeira-secao",
        "subsecao",
        "primeira-secao-2",
    ]
    assert all(section.title != "dentro de código" for section in sections)
    assert "```python\n## dentro de código\n```" in sections[1].body


def test_toc_lists_sections_in_document_order():
    app = AppTest.from_string(
        """
from views.components import render_toc, split_sections

content = "## Um\\n\\nTexto.\\n\\n### Dois\\n\\nTexto.\\n\\n## Tres\\n\\nTexto."
_, sections = split_sections(content)
render_toc(sections)
"""
    ).run()

    assert not app.exception
    toc = "\n".join(element.value for element in app.markdown if "blog-toc" in element.value)
    assert toc.index("#um") < toc.index("#dois") < toc.index("#tres")
