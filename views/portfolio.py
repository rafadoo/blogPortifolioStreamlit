"""View do portfólio técnico orientado a dados e estudos de caso."""

from __future__ import annotations

import streamlit as st

from core.config import SiteProfile, load_profile
from core.portfolio_loader import (
    PortfolioProject,
    filter_projects,
    get_project_by_slug,
    get_project_categories,
    get_project_technologies,
    load_projects,
)


def _render_project_detail(project: PortfolioProject, profile: SiteProfile) -> None:
    if st.button("← Ver todos os projetos", key="portfolio_back_to_list"):
        st.query_params["page"] = "portfolio"
        if "project" in st.query_params:
            del st.query_params["project"]
        st.rerun()

    st.title(project.title)
    st.caption(f"Pilar: {project.category}")
    st.write(project.summary)

    if project.stack:
        st.markdown("**Stack utilizada:** " + " ".join(f"`{t}`" for t in project.stack))

    st.divider()
    col_prob, col_sol = st.columns(2, gap="large")
    with col_prob:
        st.subheader("Desafio")
        st.write(project.problem)
    with col_sol:
        st.subheader("Arquitetura & Solução")
        st.write(project.solution)

    if project.impact:
        st.subheader("Resultados & Entregas")
        for item in project.impact:
            st.markdown(f"- {item}")

    st.divider()
    share_url = f"{profile.site_url}/?page=portfolio&project={project.slug}"
    st.caption("Link direto deste estudo de caso:")
    st.code(share_url, language=None)

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if project.repo_url:
            st.link_button(
                "Ver código no GitHub",
                project.repo_url,
                use_container_width=True,
            )
    with col_b:
        if project.demo_url:
            st.link_button(
                "Acessar demo",
                project.demo_url,
                use_container_width=True,
            )
    with col_c:
        st.link_button(
            "Agendar diagnóstico",
            profile.calendly_url,
            use_container_width=True,
        )

    if st.button("Solicitar solução semelhante →", key=f"cta_proj_{project.slug}"):
        st.query_params["page"] = "contato"
        if "project" in st.query_params:
            del st.query_params["project"]
        st.rerun()


def render(profile: SiteProfile | None = None) -> None:
    """Renderiza o catálogo interativo de projetos e estudos de caso."""
    prof = profile or load_profile()
    projects = load_projects()

    if not projects:
        st.title("Soluções Corporativas & Ecossistema Open Source")
        st.info(
            "Catálogo de projetos em atualização. Entre em contato para conhecer casos recentes."
        )
        return

    selected_slug = str(st.query_params.get("project") or "").strip()
    if selected_slug:
        target = get_project_by_slug(projects, selected_slug)
        if target is not None:
            _render_project_detail(target, prof)
            return
        st.warning(
            f"Projeto '{selected_slug}' não encontrado. Exibindo todos os cases disponíveis."
        )

    st.title("Soluções Corporativas & Ecossistema Open Source")
    st.markdown(
        """
        Minhas soluções são focadas na **soberania de dados** e na **eficiência operacional**.
        Utilizo ferramentas de código aberto para entregar performance de nível empresarial sem custos de licenciamento abusivos.
        """
    )
    st.divider()

    col_cat, col_tech = st.columns(2)
    with col_cat:
        categories = ["Todas"] + get_project_categories(projects)
        selected_category = st.selectbox(
            "Filtrar por pilar",
            categories,
            key="portfolio_filter_category",
        )
    with col_tech:
        techs = ["Todas"] + get_project_technologies(projects)
        selected_tech = st.selectbox(
            "Filtrar por tecnologia",
            techs,
            key="portfolio_filter_tech",
        )

    filtered = filter_projects(
        projects,
        category=selected_category,
        tech=selected_tech,
    )

    if not filtered:
        st.info("Nenhum projeto encontrado para os filtros selecionados.")
        return

    for project in filtered:
        with st.container(border=True):
            badge = "Destaque · " if project.featured else ""
            st.subheader(project.title)
            st.caption(f"{badge}{project.category}")
            st.write(project.summary)
            if project.stack:
                st.markdown(" ".join(f"`{tech}`" for tech in project.stack))

            col_btn1, col_btn2 = st.columns([1, 1])
            with col_btn1:
                if st.button(
                    "Ver estudo de caso →",
                    key=f"open_project_{project.slug}",
                    use_container_width=True,
                ):
                    st.query_params["page"] = "portfolio"
                    st.query_params["project"] = project.slug
                    st.rerun()
            with col_btn2:
                if project.repo_url:
                    st.link_button(
                        "GitHub",
                        project.repo_url,
                        use_container_width=True,
                    )

    st.divider()
    with st.container(border=True):
        st.markdown(
            "**Precisa de uma solução personalizada?** Estou pronto para projetar a arquitetura ideal para sua necessidade."
        )
    if st.button("Falar sobre um projeto →", key="portfolio_bottom_cta"):
        st.query_params["page"] = "contato"
        st.rerun()
