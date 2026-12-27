"""Orquestrador principal da aplicação Streamlit com roteamento via URL."""

from __future__ import annotations

import json
from typing import Callable
import streamlit as st
from streamlit.components.v1 import html as components_html
from streamlit_option_menu import option_menu

from core.blog_loader import get_post_by_slug
from core.config import SiteProfile, load_profile, read_secrets_safely, resolve_site_asset
from views import blog, contato, home, portfolio
from views.theme import GLOBAL_CSS, THEME_PALETTES, theme_tokens_css

NAV_ITEMS: tuple[tuple[str, str, str, Callable[[SiteProfile | None], None]], ...] = (
    ("inicio", "Início", "", home.render),
    ("blog", "Blog", "", blog.render),
    ("portfolio", "Portfólio", "", portfolio.render),
    ("contato", "Contato", "", contato.render),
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


def _sync_theme_query_param() -> None:
    selected = str(st.session_state.get("blog_theme", "")).strip().lower()
    if selected in THEME_PALETTES:
        st.query_params["theme"] = selected


def _route_signature(page: str) -> tuple[str, str, str]:
    """Retorna assinatura imutável da rota ativa para detectar transições."""
    post_slug = str(st.query_params.get("post") or "").strip() if page == "blog" else ""
    project_slug = str(st.query_params.get("project") or "").strip() if page == "portfolio" else ""
    return (page, post_slug, project_slug)


def _render_scroll_to_top_script(route: tuple[str, str, str], nonce: int) -> None:
    """Reposiciona o contêiner principal no topo após transição de rota sem hash."""
    route_token = json.dumps({"route": list(route), "nonce": nonce})
    with st.container(key="scroll_to_top_anchor"):
        components_html(
            f"""
        <!-- scroll-reset:{route_token} -->
        <script>
        (function() {{
            var parentWin = window.parent;
            if (!parentWin || (parentWin.location && parentWin.location.hash)) {{
                return;
            }}
            var scrollTopAll = function() {{
                if (parentWin.location && parentWin.location.hash) {{
                    return;
                }}
                var doc = parentWin.document;
                var main = doc ? doc.querySelector('[data-testid="stMain"]') : null;
                if (main) {{
                    if (typeof main.scrollTo === 'function') {{
                        main.scrollTo({{ top: 0, left: 0, behavior: 'instant' }});
                    }}
                    main.scrollTop = 0;
                }}
                if (doc && doc.documentElement) {{
                    doc.documentElement.scrollTop = 0;
                }}
                if (typeof parentWin.scrollTo === 'function') {{
                    parentWin.scrollTo(0, 0);
                }}
            }};
            scrollTopAll();
            if (typeof parentWin.requestAnimationFrame === 'function') {{
                parentWin.requestAnimationFrame(scrollTopAll);
            }}
            parentWin.setTimeout(scrollTopAll, 80);
        }})();
        </script>
        """,
            height=0,
        )


def _resolve_active_theme(prof: SiteProfile) -> str:
    candidates = (
        st.query_params.get("theme"),
        st.session_state.get("blog_theme"),
        prof.default_theme,
    )
    for candidate in candidates:
        if isinstance(candidate, (list, tuple)):
            candidate = candidate[0] if candidate else ""
        normalized = str(candidate or "").strip().lower()
        if normalized in THEME_PALETTES:
            return normalized
    return "light"


profile = load_profile(secrets=read_secrets_safely(st.secrets))
active_theme = _resolve_active_theme(profile)
st.session_state["blog_theme"] = active_theme
if str(st.query_params.get("theme") or "").strip().lower() != active_theme:
    st.query_params["theme"] = active_theme
palette = THEME_PALETTES[active_theme]

# 1. Configuração da página (título do artigo quando há deep link válido)
page_title = profile.page_title
is_article_reading = False
if resolve_page_key(st.query_params.get("page")) == "blog":
    article_slug = str(st.query_params.get("post") or "").strip()
    if article_slug:
        article = get_post_by_slug(blog.load_posts(), article_slug)
        if article is not None:
            page_title = f"{article.title} | {profile.name}"
            is_article_reading = True

st.set_page_config(
    page_title=page_title,
    page_icon=profile.page_icon,
    layout="wide",
)

# --- CSS COMPARTILHADO (views/theme.py) ---
st.markdown(theme_tokens_css(active_theme), unsafe_allow_html=True)
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    avatar_path = resolve_site_asset("avatar.png")
    if avatar_path is not None:
        st.image(str(avatar_path), width=100)
    st.markdown(f"### {profile.name}")
    st.caption(profile.role)
    st.radio(
        "Tema",
        options=["dark", "light"],
        format_func=lambda value: "Escuro" if value == "dark" else "Claro",
        horizontal=True,
        key="blog_theme",
        on_change=_sync_theme_query_param,
    )
    st.divider()

    st.markdown("**Parcerias e Negócios**")
    st.link_button("Agendar Consultoria", profile.calendly_url, use_container_width=True)
    st.link_button("GitHub", profile.github_url, use_container_width=True)
    if profile.linkedin_url:
        st.link_button("LinkedIn", profile.linkedin_url, use_container_width=True)

    st.divider()
    st.markdown("**Atuação & Disponibilidade**")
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

# --- CAPA DO SITE ---
cover_path = None if is_article_reading else resolve_site_asset("capa.png")
if cover_path is not None:
    with st.container(key="site_cover_banner"):
        st.image(str(cover_path), width="stretch", alt=profile.name)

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
                "background-color": "transparent",
                "margin-bottom": "20px",
            },
            "icon": {"font-size": "0px"},
            "nav-link": {
                "font-size": "15px",
                "color": palette["muted"],
            },
            "nav-link-selected": {
                "background-color": "transparent",
                "border-bottom": f"2px solid {palette['accent']}",
                "color": palette["text"],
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

current_route = _route_signature(active_page)
if st.session_state.get("_last_rendered_route") != current_route:
    st.session_state["_last_rendered_route"] = current_route
    scroll_nonce = int(st.session_state.get("_scroll_top_nonce", 0)) + 1
    st.session_state["_scroll_top_nonce"] = scroll_nonce
    _render_scroll_to_top_script(current_route, scroll_nonce)
