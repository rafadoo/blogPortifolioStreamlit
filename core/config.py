"""Configuração centralizada de perfil, identidade visual e caminhos do projeto."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
DATA_DIR = PROJECT_ROOT / "data"
POSTS_DIR = PROJECT_ROOT / "posts"
DEFAULT_PROFILE_PATH = DATA_DIR / "profile.yaml"
DEFAULT_STATIC_SITE_URL = "https://rafadoo.github.io/blogPortifolioStreamlit/"


@dataclass(frozen=True)
class SiteProfile:
    """Representa os dados centralizados do autor e do site."""

    name: str
    role: str
    headline: str
    subheadline: str
    location: str
    page_title: str
    page_icon: str
    avatar_url: str
    site_url: str
    github_url: str
    linkedin_url: str
    calendly_url: str
    default_theme: str = "light"
    static_site_url: str = ""
    office_hours: tuple[str, ...] = field(default_factory=tuple)
    consulting_highlights: tuple[str, ...] = field(default_factory=tuple)
    footer_left: str = ""
    footer_right: str = ""


_DEFAULT_DATA: dict[str, Any] = {
    "name": "Ararauna <Cooperativa de TI e Código Livre>",
    "role": "Especialistas em Tecnologia",
    "headline": "Especialista em Infraestrutura de TI",
    "subheadline": "Transformando tecnologia livre em eficiência operacional para o seu negócio.",
    "location": "São Paulo, Brasil",
    "page_title": "Rafael do Ó | Infraestrutura, Open Source & IA",
    "page_icon": "",
    "default_theme": "light",
    "avatar_url": "https://ibb.co/0pcbgdwC",
    "site_url": "https://rafaeldoo.streamlit.app",
    "static_site_url": DEFAULT_STATIC_SITE_URL,
    "github_url": "https://github.com/rafadoo",
    "linkedin_url": "",
    "calendly_url": "https://calendly.com/rafaeldooubuntu",
    "office_hours": [
        "Segunda a Sexta: 09h às 18h",
        "Resposta média: Menos de 24 horas",
    ],
    "consulting_highlights": [
        "Consultoria aberta para novos projetos",
        "IA Local (RAG) & Automação n8n",
        "Odoo ERP, Docker & Infraestrutura Linux",
    ],
    "footer_left": "© 2026 Rafael do Ó - Consultoria em TI",
    "footer_right": "Powered by Python & Open Source",
}


def resolve_site_asset(filename: str, *, project_root: Path | None = None) -> Path | None:
    """Resolve um ativo visual permanente em assets/ com fallback para site/."""
    assets_dir = (project_root / "assets") if project_root is not None else ASSETS_DIR
    site_dir = (project_root / "site") if project_root is not None else (PROJECT_ROOT / "site")
    for directory in (assets_dir, site_dir):
        candidate = directory / filename
        if candidate.is_file():
            return candidate
    return None


def read_secrets_safely(secrets_obj: Any) -> dict[str, Any]:
    """Converte um objeto st.secrets em dict sem falhar se secrets.toml estiver ausente."""
    if secrets_obj is None:
        return {}
    try:
        return {k: secrets_obj[k] for k in secrets_obj}
    except Exception:
        return {}


def load_profile(
    profile_path: Path | None = None,
    secrets: Mapping[str, Any] | None = None,
) -> SiteProfile:
    """Carrega o perfil central a partir de YAML com fallback seguro e overrides opcionais."""
    target = profile_path or DEFAULT_PROFILE_PATH
    merged: dict[str, Any] = dict(_DEFAULT_DATA)

    if target.exists():
        raw = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
        if isinstance(raw, dict):
            for key, value in raw.items():
                if key in merged and value is not None:
                    merged[key] = value

    safe_secrets = secrets if isinstance(secrets, Mapping) and type(secrets) is dict else read_secrets_safely(secrets)
    if safe_secrets:
        if safe_secrets.get("SITE_URL"):
            merged["site_url"] = str(safe_secrets["SITE_URL"]).strip().rstrip("/")
        if safe_secrets.get("LINKEDIN_URL"):
            merged["linkedin_url"] = str(safe_secrets["LINKEDIN_URL"]).strip()
        if safe_secrets.get("STATIC_SITE_URL"):
            merged["static_site_url"] = str(safe_secrets["STATIC_SITE_URL"]).strip()

    page_icon = str(merged.get("page_icon") or "").strip() or ""
    default_theme = str(merged.get("default_theme") or "").strip().lower()
    if default_theme not in {"dark", "light"}:
        default_theme = "light"

    return SiteProfile(
        name=str(merged["name"]),
        role=str(merged["role"]),
        headline=str(merged["headline"]),
        subheadline=str(merged["subheadline"]),
        location=str(merged["location"]),
        page_title=str(merged["page_title"]),
        page_icon=page_icon,
        default_theme=default_theme,
        avatar_url=str(merged["avatar_url"]),
        site_url=str(merged["site_url"]).rstrip("/"),
        github_url=str(merged["github_url"]),
        linkedin_url=str(merged.get("linkedin_url") or "").strip(),
        calendly_url=str(merged["calendly_url"]),
        static_site_url=str(merged.get("static_site_url") or "").strip().rstrip("/"),
        office_hours=tuple(str(item) for item in merged.get("office_hours", [])),
        consulting_highlights=tuple(
            str(item) for item in merged.get("consulting_highlights", [])
        ),
        footer_left=str(merged["footer_left"]),
        footer_right=str(merged["footer_right"]),
    )
