"""Orquestrador principal da aplicação Streamlit com roteamento via URL."""

from __future__ import annotations

from typing import Callable
import streamlit as st
from streamlit_option_menu import option_menu

from core.config import SiteProfile, load_profile, read_secrets_safely
from views import blog, contato, home, portfolio

NAV_ITEMS: tuple[tuple[str, str, str, Callable[[SiteProfile | None], None]], ...] = (
    ("inicio", "Início", "house", home.render),
    ("blog", "Blog", "journal-text", blog.render),
    ("portfolio", "Portfólio", "code-square", portfolio.render),
    ("contato", "Contato", "envelope", contato.render),
)

_KEY_TO_INDEX = {key: idx for idx, (key, _, _, _) in enumerate(NAV_ITEMS)}
_KEY_TO_LABEL = {key: label for key, label, _, _ in NAV_ITEMS}
_LABEL_TO_KEY = {label: key for key, label, _, _ in NAV_ITEMS}
_KEY_TO_RENDER = {key: fn for key, _, _, fn in NAV_ITEMS}


def resolve_page_key(raw_page: object) -> str:
    """Resolve o identificador de página válido com fallback seguro para 'inicio'."""
    if isinstance(raw_page, (list, tuple)):
        raw_page = raw_page[0] if raw_page else ""
    candidate = str(raw_page or "").strip().lower()
    if candidate in _KEY_TO_RENDER:
        return candidate
    return "inicio"


def _sync_query_params_from_menu(menu_key: str) -> None:
    selected_label = st.session_state.get(menu_key)
    new_page = _LABEL_TO_KEY.get(str(selected_label), "inicio")
    st.query_params["page"] = new_page
    if new_page != "blog" and "post" in st.query_params:
        del st.query_params["post"]
    if new_page != "portfolio" and "project" in st.query_params:
        del st.query_params["project"]


profile = load_profile(secrets=read_secrets_safely(st.secrets))

# 1. Configuração da página
st.set_page_config(
    page_title=profile.page_title,
    page_icon=profile.page_icon,
    layout="wide",
)

# --- CSS COMPATÍVEL COM .streamlit/config.toml ---
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 4rem !important;
            padding-bottom: 1rem;
            padding-left: 5rem;
            padding-right: 5rem;
        }

        header[data-testid="stHeader"] {
            background: rgba(0, 0, 0, 0);
            height: 3rem;
        }

        button[kind="header"] {
            background-color: transparent;
            color: #00d4ff !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .nav-link {
            padding: 8px 20px !important;
        }

        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR ---
with st.sidebar:
    st.image(profile.avatar_url, width=100)
    st.markdown(f"### {profile.name}")
    st.caption(profile.role)
    st.markdown("---")

    st.success("**Parcerias e Negócios**")
    st.link_button("📅 Agendar Consultoria", profile.calendly_url, use_container_width=True)
    st.link_button("💻 GitHub Oficial", profile.github_url, use_container_width=True)
    if profile.linkedin_url:
        st.link_button("🔗 LinkedIn", profile.linkedin_url, use_container_width=True)

    st.markdown("---")
    st.markdown("🧭 **Atuação & Disponibilidade**")
    for item in profile.consulting_highlights:
        st.markdown(f"• {item}")

# --- ROTEAMENTO BIDIRECIONAL VIA QUERY PARAMS ---
raw_qp_page = st.query_params.get("page")
active_page = resolve_page_key(raw_qp_page)
if raw_qp_page is not None and str(raw_qp_page).strip().lower() != active_page:
    st.query_params["page"] = active_page
    for stale_key in ("post", "project"):
        if stale_key in st.query_params:
            del st.query_params[stale_key]

target_index = _KEY_TO_INDEX[active_page]
target_label = _KEY_TO_LABEL[active_page]
current_menu_value = st.session_state.get("main_nav")
manual_select = target_index if current_menu_value != target_label else None

# --- MENU SUPERIOR ---
with st.container():
    selected = option_menu(
        menu_title=None,
        options=[label for _, label, _, _ in NAV_ITEMS],
        icons=[icon for _, _, icon, _ in NAV_ITEMS],
        default_index=target_index,
        manual_select=manual_select,
        orientation="horizontal",
        key="main_nav",
        on_change=_sync_query_params_from_menu,
        styles={
            "container": {
                "padding": "0!important",
                "background-color": "#1a1a1a",
                "border-radius": "8px",
                "margin-bottom": "20px",
            },
            "icon": {"color": "#00d4ff", "font-size": "18px"},
            "nav-link": {
                "font-size": "15px",
                "color": "#fafafa",
                "text-transform": "uppercase",
            },
            "nav-link-selected": {
                "background-color": "#262626",
                "border-bottom": "3px solid #00d4ff",
                "font-weight": "bold",
            },
        },
    )

# Caso o componente retorne seleção diferente sem acionar on_change (ex.: estado inicial)
resolved_from_selected = _LABEL_TO_KEY.get(str(selected))
if resolved_from_selected and resolved_from_selected != active_page and manual_select is None:
    active_page = resolved_from_selected
    st.query_params["page"] = active_page

# --- EXECUÇÃO DA VIEW ---
with st.container():
    _KEY_TO_RENDER[active_page](profile=profile)

# --- RODAPÉ ---
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("---")
col_f1, col_f2 = st.columns([3, 1])
with col_f1:
    st.caption(profile.footer_left)
with col_f2:
    st.caption(profile.footer_right)
