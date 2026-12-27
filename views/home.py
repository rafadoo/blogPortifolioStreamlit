"""View da página inicial (proposta de valor, pilares e stack técnica)."""

from __future__ import annotations

import streamlit as st

from core.blog_loader import load_posts
from core.config import SiteProfile, load_profile
from views.components import render_post_card


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza a página inicial com dados centralizados do perfil."""
    prof = profile or load_profile()

    st.title(prof.headline)
    st.subheader(prof.subheadline)
    st.markdown("---")

    col_foto, col_bio = st.columns([1, 2], gap="large")

    with col_foto:
        st.image(prof.avatar_url, width=280)
        st.markdown("### Localização")
        st.write(prof.location)

    with col_bio:
        st.markdown(
            """
            ### Rafael Silva do Ó

            Sou um profissional da tecnologia entusiasta da comunidade de código livre. 

            Ajudo empresas e pessoas a escalarem suas operações com tecnologias **Open Source**, eliminando custos e garantindo soberania sobre seus dados.

            Com mais de 10 anos de atuação em TI e sólida experiência em **Linux** e ecossistemas **Python**, projeto infraestruturas que integram desde a inovação da IA generativa à estabilidade de ERPs modernos e analise de dados.
            """
        )

        col_cta1, col_cta2 = st.columns(2)
        with col_cta1:
            st.link_button(
                "Solicitar Orçamento de Projeto",
                prof.calendly_url,
                use_container_width=True,
            )
        with col_cta2:
            st.link_button(
                "Projetos no GitHub",
                prof.github_url,
                use_container_width=True,
            )

    st.markdown("---")

    st.header("Soluções Estratégicas")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### IA & RAG")
        st.write(
            "Implementação de LLMs locais com contexto de documentos (Llama/LangChain) para automação de conhecimento."
        )

    with c2:
        st.markdown("#### ERP & Gestão")
        st.write(
            "Deploy e customização de Odoo ERP para centralizar vendas, estoque e financeiro em uma única plataforma, entre outros."
        )

    with c3:
        st.markdown("#### Automação")
        st.write(
            "Integração de APIs e fluxos de trabalho que economizam centenas de horas manuais mensalmente."
        )

    st.markdown("---")

    st.header("Stack de Infraestrutura & Confiança")
    col_infra, col_db = st.columns(2)

    with col_infra:
        st.markdown("##### DevOps & OS")
        with st.container(border=True):
            st.markdown(
                """
                - **OS:** Linux (Ubuntu/Debian)
                - **Containers:** Docker & Docker Compose
                - **Cloud:** Nextcloud & Self-Hosting
                """
            )

    with col_db:
        st.markdown("##### Bancos de Dados")
        with st.container(border=True):
            st.markdown(
                """
                - **Relacionais:** PostgreSQL, MySQL, Firebird, MSSQL
                - **Vetoriais:** ChromaDB
                - **NoSQL:** MongoDB
                """
            )

    st.markdown("<br>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            "**Diferencial:** Todos os projetos são entregues com documentação técnica e containers prontos para produção, além do suporte humanizado."
        )

    recent_posts = load_posts()[:3]
    if not recent_posts:
        return

    st.markdown("---")
    st.header("Últimos artigos")
    st.caption("Ideias recentes sobre infraestrutura, Open Source e IA.")
    for post in recent_posts:
        render_post_card(post, key_prefix="home_recent_post")

    if st.button(
        "Ver todos os artigos →",
        key="home_all_posts",
        use_container_width=True,
    ):
        st.query_params["page"] = "blog"
        st.rerun()
