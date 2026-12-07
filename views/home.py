"""View da página inicial (proposta de valor, pilares e stack técnica)."""

from __future__ import annotations

import streamlit as st

from core.config import SiteProfile, load_profile


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza a página inicial com dados centralizados do perfil."""
    prof = profile or load_profile()

    st.title(prof.headline)
    st.subheader(prof.subheadline)
    st.markdown("---")

    col_foto, col_bio = st.columns([1, 2], gap="large")

    with col_foto:
        st.image(prof.avatar_url, width=280)
        st.markdown("### 📍 Localização")
        st.write(prof.location)

    with col_bio:
        st.markdown(
            """
            ### Proposta de Valor
            Ajudo empresas e pessoas a escalarem suas operações com tecnologias **Open Source**, eliminando custos e garantindo total soberania sobre seus dados.

            Com mais de 10 anos de atuação em TI e sólida experiência em **Linux** e ecossistemas **Python**, projeto infraestruturas robustas que integram desde a inovação da IA generativa à estabilidade de ERPs modernos.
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
                "💻 Projetos no GitHub",
                prof.github_url,
                use_container_width=True,
            )

    st.markdown("---")

    st.header("Soluções Estratégicas")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### 🤖 IA & RAG")
        st.write(
            "Implementação de LLMs locais com contexto de documentos (Llama/LangChain) para automação de conhecimento."
        )

    with c2:
        st.markdown("#### 📦 ERP & Gestão")
        st.write(
            "Deploy e customização de Odoo ERP para centralizar vendas, estoque e financeiro em uma única plataforma."
        )

    with c3:
        st.markdown("#### ⚙️ Automação (n8n)")
        st.write(
            "Integração de APIs e fluxos de trabalho que economizam centenas de horas manuais mensalmente."
        )

    st.markdown("---")

    st.header("🛠️ Stack de Infraestrutura & Confiança")
    col_infra, col_db = st.columns(2)

    with col_infra:
        st.markdown("##### 🐳 DevOps & OS")
        st.info(
            """
            - **OS:** Linux (Ubuntu/Debian)
            - **Containers:** Docker & Docker Compose
            - **Cloud:** Nextcloud & Self-Hosting
            """
        )

    with col_db:
        st.markdown("##### 📊 Bancos de Dados")
        st.success(
            """
            - **Relacionais:** PostgreSQL, MySQL, Firebird, MSSQL
            - **Vetoriais:** ChromaDB / Pinecone (IA)
            - **NoSQL:** MongoDB
            """
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.warning(
        "💡 **Diferencial:** Todos os projetos são entregues com documentação técnica e containers prontos para produção, além do suporte humanizado."
    )
