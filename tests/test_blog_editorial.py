"""Testes de integração da experiência editorial do blog."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from core.blog_loader import BlogPost
from core.config import PROJECT_ROOT

APP_PATH = str(PROJECT_ROOT / "streamlitApp.py")


def _post(
    slug: str,
    day: int,
    *,
    content: str,
    tags: tuple[str, ...] = (),
    featured: bool = False,
    updated: date | None = None,
    cover: str = "",
) -> BlogPost:
    return BlogPost(
        slug=slug,
        title=slug.replace("-", " ").title(),
        date=date(2026, 3, day),
        summary=f"Resumo de {slug}.",
        category="Infraestrutura",
        tags=tags,
        content=content,
        featured=featured,
        updated=updated,
        cover=cover,
    )


def _run(posts: list[BlogPost], *, slug: str | None = None) -> AppTest:
    query_params = {"page": "blog"}
    if slug:
        query_params["post"] = slug
    with patch("views.blog.load_posts", return_value=posts):
        at = AppTest.from_file(APP_PATH)
        for key, value in query_params.items():
            at.query_params[key] = value
        return at.run()


def test_article_with_sections_has_toc_and_no_related_posts():
    post = _post(
        "com-secoes",
        5,
        content="Introdução.\n\n## Contexto\n\nTexto.\n\n### Detalhes\n\nMais texto.\n",
        updated=date(2026, 3, 9),
    )

    at = _run([post], slug="com-secoes")

    assert not at.exception
    assert any("Índice" in value for value in (sub.value for sub in at.subheader))
    markdown = "\n".join(element.value for element in at.markdown)
    assert "blog-toc" in markdown
    assert "#contexto" in markdown and "#detalhes" in markdown
    assert not any("Continue lendo" in value for value in (sub.value for sub in at.subheader))
    assert any("09/03/2026" in value for value in (cap.value for cap in at.caption))


def test_article_with_shared_tags_shows_related_and_adjacent_posts():
    current = _post("atual", 3, content="Texto.", tags=("Docker", "Linux"))
    other = _post("relacionado", 2, content="Texto.", tags=("Docker", "Linux"))
    newer = _post("mais-recente", 5, content="Texto.", tags=("RAG",))

    at = _run([newer, current, other], slug="atual")

    assert not at.exception
    subheaders = [sub.value for sub in at.subheader]
    assert any("Continue lendo" in value for value in subheaders)
    assert any(button.label == "Ler artigo →" for button in at.button)
    labels = [button.label for button in at.button]
    assert any("Relacionado" in label for label in labels)
    assert any("Mais Recente" in label for label in labels)


def test_featured_post_is_pinned_before_newer_posts_in_index():
    featured = _post("antigo-em-destaque", 1, content="Texto.", featured=True)
    newer = _post("recente", 5, content="Texto.")

    at = _run([newer, featured])

    assert not at.exception
    subheaders = [sub.value for sub in at.subheader]
    article_titles = [value for value in subheaders if "Antigo Em Destaque" in value or "Recente" in value]
    assert article_titles[0].startswith("Destaque · Antigo Em Destaque")
    assert "Recente" in article_titles[1]


def test_article_with_cover_renders_cover_image_and_scaled_reading_css():
    post = _post(
        "com-capa",
        5,
        content="## Contexto\n\nTexto do artigo.\n",
        cover="https://example.com/capa.png",
    )

    at = _run([post], slug=post.slug)

    assert not at.exception
    assert len(at.image) == len(at.sidebar.image) + 1
    assert any("example.com/capa.png" in str(img.proto) for img in at.image)
    assert any("--article-scale: 1.5" in md.value for md in at.markdown)
    assert any("blog-toc" in md.value for md in at.markdown)


def test_article_without_cover_renders_no_extra_image_or_placeholder():
    post = _post("sem-capa", 5, content="## Contexto\n\nTexto do artigo.\n")

    at = _run([post], slug=post.slug)

    assert not at.exception
    assert len(at.image) == len(at.sidebar.image)
    assert not any('<div class="blog-cover-fallback">' in md.value for md in at.markdown)
    assert any("blog-toc" in md.value for md in at.markdown)
