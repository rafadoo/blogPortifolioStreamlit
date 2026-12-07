"""Testes unitários para o carregador do portfólio."""

from pathlib import Path

from core.portfolio_loader import (
    filter_projects,
    get_project_by_slug,
    get_project_categories,
    get_project_technologies,
    load_projects,
)


def test_load_projects_reads_default_catalog():
    projects = load_projects()

    assert len(projects) >= 4
    slugs = [p.slug for p in projects]
    assert "rag-chatbot-corporativo" in slugs
    assert "orquestracao-workflows-n8n" in slugs
    assert all("rafaeldooubuntu" not in p.repo_url for p in projects)


def test_load_projects_missing_or_empty_returns_empty_list(tmp_path: Path):
    assert load_projects(projects_path=tmp_path / "missing.yaml") == []

    empty_file = tmp_path / "empty.yaml"
    empty_file.write_text("projects: []\n", encoding="utf-8")
    assert load_projects(projects_path=empty_file) == []


def test_filter_projects_by_category_and_tech(tmp_path: Path):
    catalog = tmp_path / "projects.yaml"
    catalog.write_text(
        """projects:
  - slug: "proj-ia"
    title: "Projeto IA"
    category: "IA & RAG"
    summary: "Resumo"
    problem: "Problema"
    solution: "Solução"
    stack: ["Llama 3", "Docker"]
    published: true
  - slug: "proj-oculto"
    title: "Oculto"
    category: "Automação"
    summary: "Resumo"
    problem: "Problema"
    solution: "Solução"
    stack: ["n8n"]
    published: false
  - slug: "proj-erp"
    title: "Projeto ERP"
    category: "ERP"
    summary: "Resumo"
    problem: "Problema"
    solution: "Solução"
    stack: ["Odoo", "Docker"]
    published: true
""",
        encoding="utf-8",
    )

    projects = load_projects(projects_path=catalog)
    assert len(projects) == 2
    assert get_project_categories(projects) == ["ERP", "IA & RAG"]
    assert get_project_technologies(projects) == ["Docker", "Llama 3", "Odoo"]

    by_cat = filter_projects(projects, category="IA & RAG")
    assert [p.slug for p in by_cat] == ["proj-ia"]

    by_tech = filter_projects(projects, tech="Docker")
    assert len(by_tech) == 2

    assert get_project_by_slug(projects, "proj-erp") is not None
    assert get_project_by_slug(projects, "proj-oculto") is None
