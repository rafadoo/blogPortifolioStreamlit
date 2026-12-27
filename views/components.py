"""Componentes visuais reutilizáveis entre a home e o blog."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
import json
import re

import streamlit as st
from streamlit.components.v1 import html as components_html

from core.blog_loader import BlogPost
from core.post_authoring import normalize_slug

_HEADING_RE = re.compile(r"^(#{2,3})\s+(.+?)\s*$")
_FENCE_RE = re.compile(r"^\s*(```|~~~)")
_MARKDOWN_INLINE_RE = re.compile(r"[*_`]")


@dataclass(frozen=True)
class ArticleSection:
    """Uma seção H2/H3 do corpo do artigo, com âncora estável para o sumário."""

    title: str
    level: int
    anchor: str
    body: str


def _clean_heading(text: str) -> str:
    return _MARKDOWN_INLINE_RE.sub("", text).strip()


def split_sections(content: str) -> tuple[str, list[ArticleSection]]:
    """Divide o corpo em texto inicial e seções H2/H3, ignorando cabeçalhos dentro de código."""
    prefix: list[str] = []
    sections: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    used_anchors: dict[str, int] = {}
    in_fence = False

    for line in content.splitlines():
        if _FENCE_RE.match(line):
            in_fence = not in_fence
        match = None if in_fence else _HEADING_RE.match(line)
        if match:
            title = _clean_heading(match.group(2))
            base_anchor = normalize_slug(title) if _clean_heading(title) else "secao"
            count = used_anchors.get(base_anchor, 0) + 1
            used_anchors[base_anchor] = count
            anchor = base_anchor if count == 1 else f"{base_anchor}-{count}"
            current = {
                "title": title,
                "level": len(match.group(1)),
                "anchor": anchor,
                "lines": [line],
            }
            sections.append(current)
        elif current is not None:
            lines = current["lines"]
            assert isinstance(lines, list)
            lines.append(line)
        else:
            prefix.append(line)

    return "\n".join(prefix).strip("\n"), [
        ArticleSection(
            title=str(section["title"]),
            level=int(section["level"]),
            anchor=str(section["anchor"]),
            body="\n".join(str(line) for line in section["lines"]).strip("\n"),
        )
        for section in sections
    ]


def render_toc(sections: list[ArticleSection]) -> None:
    """Renderiza o índice de seções; não exibe nada quando não há H2/H3."""
    if not sections:
        return
    items = "".join(
        f'<li class="blog-toc-item blog-toc-level-{section.level}">'
        f'<a href="#{escape(section.anchor)}">{escape(section.title)}</a></li>'
        for section in sections
    )
    st.markdown(
        f'<nav class="blog-toc"><strong>Neste artigo</strong><ul>{items}</ul></nav>',
        unsafe_allow_html=True,
    )


def render_article_body(content: str) -> None:
    """Renderiza o corpo preservando Markdown nativo e inserindo âncoras das seções."""
    prefix, sections = split_sections(content)
    if prefix:
        st.markdown(prefix)
    for section in sections:
        st.markdown(
            f'<span id="{escape(section.anchor)}" class="blog-anchor"></span>',
            unsafe_allow_html=True,
        )
        st.markdown(section.body)


def render_post_card(
    post: BlogPost,
    *,
    key_prefix: str,
    button_label: str = "Ler artigo completo →",
    show_featured_badge: bool = True,
) -> None:
    """Card único de post, usado na home e no índice do blog."""
    with st.container(border=True):
        if post.cover:
            st.image(post.cover, use_container_width=True)
        else:
            st.markdown(
                '<div class="blog-cover-fallback">Artigo técnico</div>',
                unsafe_allow_html=True,
            )

        badge = "Destaque · " if post.featured and show_featured_badge else ""
        st.subheader(f"{badge}{post.title}")
        st.caption(
            f"{post.date_label}  ·  {post.reading_time_minutes} min de leitura  ·  {post.category}"
        )
        if post.summary:
            st.write(post.summary)
        if post.tags:
            st.markdown(" ".join(f"`{tag}`" for tag in post.tags))

        if st.button(
            button_label,
            key=f"{key_prefix}_{post.slug}",
            use_container_width=True,
        ):
            st.query_params["page"] = "blog"
            st.query_params["post"] = post.slug
            st.rerun()


def render_copy_link_button(url: str, *, key: str) -> None:
    """Botão HTML que copia a URL para a área de transferência."""
    safe_url = json.dumps(url)
    components_html(
        f"""
        <button class="blog-copy-button" onclick="
          navigator.clipboard.writeText({safe_url}).then(function() {{
            this.textContent = 'Link copiado';
          }}.bind(this));
        ">Copiar link</button>
        """,
        height=42,
    )
