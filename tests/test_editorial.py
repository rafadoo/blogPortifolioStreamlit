"""Testes unitários para seleção de relacionados e navegação entre artigos."""

from __future__ import annotations

from datetime import date

from core.blog_loader import BlogPost
from core.editorial import get_adjacent_posts, get_related_posts


def _post(
    slug: str,
    day: int,
    *,
    category: str = "Infraestrutura",
    tags: tuple[str, ...] = (),
) -> BlogPost:
    return BlogPost(
        slug=slug,
        title=slug.replace("-", " ").title(),
        date=date(2026, 3, day),
        summary=f"Resumo de {slug}.",
        category=category,
        tags=tags,
    )


def test_related_posts_prefer_shared_tags_then_category():
    current = _post("atual", 5, tags=("Docker", "Linux"))
    posts = [
        current,
        _post("recente", 6, category="IA", tags=("RAG",)),
        _post("mesma-categoria", 4, tags=("Odoo",)),
        _post("duas-tags", 3, tags=("Docker", "Linux", "n8n")),
        _post("uma-tag", 2, category="IA", tags=("Docker",)),
    ]

    related = get_related_posts(current, posts, limit=3)

    assert [post.slug for post in related] == ["duas-tags", "uma-tag", "mesma-categoria"]
    assert current not in related


def test_related_posts_are_filled_with_recent_posts_when_few_match():
    current = _post("atual", 3, tags=("RAG",))
    posts = [
        current,
        _post("novo", 5, category="IA", tags=("Llama",)),
        _post("antigo", 1, category="Geral", tags=("Linux",)),
    ]

    related = get_related_posts(current, posts, limit=3)

    assert [post.slug for post in related] == ["novo", "antigo"]


def test_adjacent_posts_for_oldest_article_have_no_previous_link():
    posts = [
        _post("novo", 5),
        _post("meio", 3),
        _post("antigo", 1),
    ]

    previous, next_post = get_adjacent_posts("antigo", posts)

    assert previous is None
    assert next_post is not None and next_post.slug == "meio"


def test_adjacent_posts_for_newest_article_have_no_next_link():
    posts = [_post("novo", 5), _post("meio", 3), _post("antigo", 1)]

    previous, next_post = get_adjacent_posts("novo", posts)

    assert previous is not None and previous.slug == "meio"
    assert next_post is None


def test_adjacent_posts_with_unknown_slug_returns_no_links():
    assert get_adjacent_posts("inexistente", [_post("novo", 5)]) == (None, None)
