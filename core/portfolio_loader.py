"""Carregamento e filtragem estruturada de cases do portfólio de TI."""

from __future__ import annotations

from dataclasses import dataclass, field
import logging
from pathlib import Path
import yaml

from core.config import DATA_DIR

logger = logging.getLogger(__name__)

DEFAULT_PROJECTS_PATH = DATA_DIR / "projects.yaml"


@dataclass(frozen=True)
class PortfolioProject:
    """Representa um projeto ou estudo de caso técnico."""

    slug: str
    title: str
    category: str
    summary: str
    problem: str
    solution: str
    stack: tuple[str, ...] = field(default_factory=tuple)
    impact: tuple[str, ...] = field(default_factory=tuple)
    repo_url: str = ""
    demo_url: str = ""
    featured: bool = False
    published: bool = True


def load_projects(
    projects_path: Path | None = None,
    include_unpublished: bool = False,
) -> list[PortfolioProject]:
    """Carrega projetos do catálogo YAML com tratamento seguro de erros."""
    target = projects_path or DEFAULT_PROJECTS_PATH
    if not target.exists():
        return []

    try:
        raw = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        logger.warning("Erro ao ler catálogo de projetos %s: %s", target, exc)
        return []

    items = raw.get("projects", []) if isinstance(raw, dict) else []
    if not isinstance(items, list):
        return []

    projects: list[PortfolioProject] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        published = bool(item.get("published", True))
        if not include_unpublished and not published:
            continue

        slug = str(item.get("slug") or "").strip().lower()
        title = str(item.get("title") or "").strip()
        if not slug or not title:
            continue

        projects.append(
            PortfolioProject(
                slug=slug,
                title=title,
                category=str(item.get("category") or "Geral").strip(),
                summary=str(item.get("summary") or "").strip(),
                problem=str(item.get("problem") or "").strip(),
                solution=str(item.get("solution") or "").strip(),
                stack=tuple(str(s).strip() for s in (item.get("stack") or []) if str(s).strip()),
                impact=tuple(str(i).strip() for i in (item.get("impact") or []) if str(i).strip()),
                repo_url=str(item.get("repo_url") or "").strip(),
                demo_url=str(item.get("demo_url") or "").strip(),
                featured=bool(item.get("featured", False)),
                published=published,
            )
        )

    projects.sort(key=lambda p: (not p.featured, p.title.lower()))
    return projects


def filter_projects(
    projects: list[PortfolioProject],
    category: str | None = None,
    tech: str | None = None,
) -> list[PortfolioProject]:
    """Filtra projetos por pilar/categoria e tecnologia da stack."""
    filtered = projects
    if category and category != "Todas":
        filtered = [p for p in filtered if p.category.lower() == category.lower()]
    if tech and tech != "Todas":
        tech_lower = tech.lower()
        filtered = [
            p for p in filtered if any(t.lower() == tech_lower for t in p.stack)
        ]
    return filtered


def get_project_by_slug(
    projects: list[PortfolioProject], slug: str
) -> PortfolioProject | None:
    """Busca um projeto pelo slug."""
    target = slug.strip().lower()
    for project in projects:
        if project.slug == target:
            return project
    return None


def get_project_categories(projects: list[PortfolioProject]) -> list[str]:
    """Retorna categorias únicas ordenadas."""
    seen: dict[str, str] = {}
    for project in projects:
        seen.setdefault(project.category.lower(), project.category)
    return sorted(seen.values(), key=str.lower)


def get_project_technologies(projects: list[PortfolioProject]) -> list[str]:
    """Retorna tecnologias únicas da stack ordenadas."""
    seen: dict[str, str] = {}
    for project in projects:
        for tech in project.stack:
            seen.setdefault(tech.lower(), tech)
    return sorted(seen.values(), key=str.lower)
