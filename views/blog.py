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


def _render_post_detail(post: BlogPost, profile: SiteProfile) -> None:
    if st.button("← Voltar para todos os artigos", key="blog_back_to_list"):
        st.query_params["page"] = "blog"
        if "post" in st.query_params:
            del st.query_params["post"]
        st.rerun()

    st.title(post.title)
    tags_md = " · ".join(f"`{tag}`" for tag in post.tags) if post.tags else ""
    meta_parts = [
        f"📅 {post.date_label}",
        f"⏱️ {post.reading_time_minutes} min de leitura",
        f"📂 {post.category}",
    ]
    st.caption("  |  ".join(meta_parts))
    if tags_md:
        st.markdown(tags_md)

    st.divider()
    st.markdown(post.content)
    st.divider()

    share_url = f"{profile.site_url}/?page=blog&post={post.slug}"
    encoded_url = quote(share_url, safe="")
    encoded_text = quote(f"{post.title} — por {profile.name}", safe="")

    st.subheader("Compartilhar este artigo")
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
            "📅 Agendar Consultoria",
            profile.calendly_url,
            use_container_width=True,
        )

    st.info(
        "💡 **Quer aplicar esta arquitetura na sua empresa?** "
        "Agende uma conversa ou envie uma proposta na aba **Contato**."
    )
    if st.button("Ir para Contato →", key=f"cta_contact_{post.slug}"):
        st.query_params["page"] = "contato"
        if "post" in st.query_params:
            del st.query_params["post"]
        st.rerun()


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza a listagem ou a leitura dedicada do blog."""
    prof = profile or load_profile()
    posts = load_posts()

    if not posts:
        st.title("📝 Insights & Tecnologia")
        st.info("Preparando conteúdo exclusivo. Volte em breve!")
        return

    selected_slug = str(st.query_params.get("post") or "").strip()
    if selected_slug:
        target = get_post_by_slug(posts, selected_slug)
        if target is not None:
            _render_post_detail(target, prof)
            return
        st.warning(
            f"Artigo '{selected_slug}' não encontrado. Exibindo o índice completo abaixo."
        )

    st.title("📝 Insights & Tecnologia")
    st.markdown(
        """
        Explorando o ecossistema **Open Source**, **IA** e **Infraestrutura**.
        Aqui compartilho visões técnicas e estratégicas para negócios.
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

    for post in filtered:
        with st.container(border=True):
            st.subheader(f"📄 {post.title}")
            st.caption(
                f"📅 {post.date_label}  |  ⏱️ {post.reading_time_minutes} min de leitura  |  📂 {post.category}"
            )
            if post.summary:
                st.write(post.summary)
            if post.tags:
                st.markdown(" ".join(f"`{tag}`" for tag in post.tags))

            if st.button("Ler artigo completo →", key=f"open_post_{post.slug}"):
                st.query_params["page"] = "blog"
                st.query_params["post"] = post.slug
                st.rerun()
