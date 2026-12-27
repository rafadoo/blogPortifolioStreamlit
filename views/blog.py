"""View do blog técnico com busca, filtros, leitura dedicada e compartilhamento."""

from __future__ import annotations

from urllib.parse import quote
import streamlit as st

from core.blog_loader import (
    BlogPost,
    filter_posts,
    get_all_categories,
    get_all_tags,
    get_post_by_slug,
    load_posts,
)
from core.config import SiteProfile, load_profile
from core.editorial import get_adjacent_posts, get_related_posts
from views.components import (
    render_article_body,
    render_copy_link_button,
    render_post_card,
    render_toc,
    split_sections,
)
from views.theme import ARTICLE_CSS


def _open_post(slug: str) -> None:
    st.query_params["page"] = "blog"
    st.query_params["post"] = slug
    st.rerun()


def _article_share_url(post: BlogPost, profile: SiteProfile) -> str:
    """Usa a vitrine estática quando configurada; cai para o deep link do app."""
    static_base = str(getattr(profile, "static_site_url", "") or "").strip().rstrip("/")
    if static_base:
        return f"{static_base}/{post.slug}/"
    return f"{profile.site_url}/?page=blog&post={post.slug}"


def _render_post_detail(
    post: BlogPost,
    profile: SiteProfile,
    posts: list[BlogPost],
) -> None:
    if st.button("← Voltar para todos os artigos", key="blog_back_to_list"):
        st.query_params["page"] = "blog"
        if "post" in st.query_params:
            del st.query_params["post"]
        st.rerun()

    st.markdown(ARTICLE_CSS, unsafe_allow_html=True)
    with st.container(key="article_reading"):
        if post.cover:
            st.image(post.cover, width="stretch")

        st.title(post.title)
        tags_md = " · ".join(f"`{tag}`" for tag in post.tags) if post.tags else ""
        meta_parts = [
            post.date_label,
            f"{post.reading_time_minutes} min de leitura",
            post.category,
        ]
        if post.updated is not None:
            meta_parts.append(f"Atualizado em {post.updated.strftime('%d/%m/%Y')}")
        st.caption("  ·  ".join(meta_parts))
        if tags_md:
            st.markdown(tags_md)

        st.divider()
        _, sections = split_sections(post.content)
        if sections:
            st.subheader("Índice")
            render_toc(sections)
        render_article_body(post.content)

    st.divider()

    share_url = _article_share_url(post, profile)
    encoded_url = quote(share_url, safe="")
    encoded_text = quote(f"{post.title} — por {profile.name}", safe="")

    st.subheader("Compartilhar este artigo")
    render_copy_link_button(share_url, key=f"copy_link_{post.slug}")
    st.code(share_url, language=None)
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        st.link_button(
            "Compartilhar no LinkedIn",
            f"https://www.linkedin.com/sharing/share-offsite/?url={encoded_url}",
            use_container_width=True,
        )
    with col_s2:
        st.link_button(
            "Enviar no WhatsApp",
            f"https://wa.me/?text={encoded_text}%20{encoded_url}",
            use_container_width=True,
        )
    with col_s3:
        st.link_button(
            "Agendar Consultoria",
            profile.calendly_url,
            use_container_width=True,
        )

    with st.container(border=True):
        st.markdown(
            "**Quer aplicar esta arquitetura na sua empresa?** "
            "Agende uma conversa ou envie uma proposta na aba **Contato**."
        )
    if st.button("Ir para Contato →", key=f"cta_contact_{post.slug}"):
        st.query_params["page"] = "contato"
        if "post" in st.query_params:
            del st.query_params["post"]
        st.rerun()

    related = get_related_posts(post, posts, limit=3)
    if related:
        st.divider()
        st.subheader("Continue lendo")
        for related_post in related:
            render_post_card(
                related_post,
                key_prefix=f"related_{post.slug}",
                button_label="Ler artigo →",
                show_featured_badge=False,
            )

    previous_post, next_post = get_adjacent_posts(post.slug, posts)
    if previous_post or next_post:
        st.divider()
        col_prev, col_next = st.columns(2)
        with col_prev:
            if previous_post is not None and st.button(
                f"← {previous_post.title}",
                key=f"previous_post_{post.slug}",
                use_container_width=True,
            ):
                _open_post(previous_post.slug)
        with col_next:
            if next_post is not None and st.button(
                f"{next_post.title} →",
                key=f"next_post_{post.slug}",
                use_container_width=True,
            ):
                _open_post(next_post.slug)


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza a listagem ou a leitura dedicada do blog."""
    prof = profile or load_profile()
    posts = load_posts()

    if not posts:
        st.title("Insights & Tecnologia")
        st.info("Preparando conteúdo exclusivo. Volte em breve!")
        return

    selected_slug = str(st.query_params.get("post") or "").strip()
    if selected_slug:
        target = get_post_by_slug(posts, selected_slug)
        if target is not None:
            _render_post_detail(target, prof, posts)
            return
        st.warning(
            f"Artigo '{selected_slug}' não encontrado. Exibindo o índice completo abaixo."
        )

    st.title("Insights & Tecnologia")
    st.markdown(
        """
        Explorando o ecossistema **Open Source**, **IA** e **Infraestrutura**.
        Aqui compartilho visões técnicas, estratégicas para negócios e devaneios.
        """
    )
    st.divider()

    col_search, col_cat, col_tag = st.columns([2, 1, 1])
    with col_search:
        query = st.text_input(
            "Buscar artigos",
            placeholder="Ex.: Llama, Odoo, Docker, licenças...",
            key="blog_search_query",
        )
    with col_cat:
        categories = ["Todas"] + get_all_categories(posts)
        selected_category = st.selectbox(
            "Categoria",
            categories,
            key="blog_filter_category",
        )
    with col_tag:
        tags = ["Todas"] + get_all_tags(posts)
        selected_tag = st.selectbox(
            "Tag",
            tags,
            key="blog_filter_tag",
        )

    filtered = filter_posts(
        posts,
        query=query,
        category=selected_category,
        tag=selected_tag,
    )

    if not filtered:
        st.info(
            "Nenhum artigo encontrado para os filtros atuais. Limpe a busca ou selecione 'Todas' para ver todos os artigos."
        )
        return

    featured_posts = [post for post in filtered if post.featured]
    remaining_posts = [post for post in filtered if not post.featured]

    for post in featured_posts:
        render_post_card(post, key_prefix="blog_featured_post")

    for post in remaining_posts:
        render_post_card(
            post,
            key_prefix="blog_post",
            show_featured_badge=False,
        )
