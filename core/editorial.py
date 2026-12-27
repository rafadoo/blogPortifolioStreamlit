"""Regras puras de seleção de artigos relacionados e navegação sequencial."""

from __future__ import annotations

from core.blog_loader import BlogPost


def get_related_posts(
    current: BlogPost,
    posts: list[BlogPost],
    limit: int = 3,
) -> list[BlogPost]:
    """Pontua outros posts publicados por tags em comum e categoria igual.

    Quando não há pontuação suficiente, completa com os posts mais recentes. A lista
    recebida deve estar ordenada do mais novo para o mais antigo.
    """
    current_tags = {tag.lower() for tag in current.tags}
    current_category = current.category.lower()
    scored: list[tuple[int, int, BlogPost]] = []

    for index, post in enumerate(posts):
        if post.slug == current.slug:
            continue
        shared_tags = len(current_tags & {tag.lower() for tag in post.tags})
        score = shared_tags * 2 + (1 if post.category.lower() == current_category else 0)
        scored.append((score, index, post))

    scored.sort(key=lambda item: (-item[0], item[1]))
    return [post for _, _, post in scored[:limit]]


def get_adjacent_posts(
    slug: str,
    posts: list[BlogPost],
) -> tuple[BlogPost | None, BlogPost | None]:
    """Retorna (anterior, próximo) na ordem cronológica de leitura.

    `posts` vai do mais novo para o mais antigo: o artigo anterior é o mais antigo
    seguinte da lista e o próximo é o mais recente anterior da lista.
    """
    index = next((i for i, post in enumerate(posts) if post.slug == slug), None)
    if index is None:
        return None, None

    previous = posts[index + 1] if index + 1 < len(posts) else None
    next_post = posts[index - 1] if index > 0 else None
    return previous, next_post
