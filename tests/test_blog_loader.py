"""Testes unitários para o motor de blog Markdown."""

from datetime import date
from pathlib import Path

from core.blog_loader import (
    filter_posts,
    get_all_categories,
    get_all_tags,
    get_post_by_slug,
    load_posts,
)


def test_load_posts_works_from_arbitrary_cwd(monkeypatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    posts = load_posts()

    assert len(posts) >= 3
    slugs = [p.slug for p in posts]
    assert "ia-sem-cloud" in slugs


def test_chronological_sorting_places_dated_posts_before_undated(tmp_path: Path):
    (tmp_path / "exemplo.md").write_text("# Post Legado Sem Data\n\nConteúdo.", encoding="utf-8")
    (tmp_path / "2026-02-23-antigo.md").write_text("# Post Antigo\n\nTexto.", encoding="utf-8")
    (tmp_path / "2026-02-25-recente.md").write_text("# Post Recente\n\nTexto.", encoding="utf-8")

    posts = load_posts(posts_dir=tmp_path)

    assert [p.slug for p in posts] == ["recente", "antigo", "exemplo"]
    assert posts[0].date == date(2026, 2, 25)
    assert posts[2].date is None
    assert posts[2].date_label == "Arquivo de referência"


def test_frontmatter_parsing_strips_h1_and_excludes_drafts(tmp_path: Path):
    (tmp_path / "2026-03-01-rag-local.md").write_text(
        """---
title: "RAG Local Seguro"
date: 2026-03-01
summary: "Como rodar IA privada em servidores Linux."
category: "IA & RAG"
tags: ["Llama 3", "Docker"]
published: true
---

# RAG Local Seguro

Texto detalhado sobre arquitetura privada.
""",
        encoding="utf-8",
    )
    (tmp_path / "2026-03-02-rascunho.md").write_text(
        """---
title: "Rascunho Interno"
published: false
---

Conteúdo não publicado.
""",
        encoding="utf-8",
    )

    posts = load_posts(posts_dir=tmp_path)

    assert len(posts) == 1
    post = posts[0]
    assert post.title == "RAG Local Seguro"
    assert post.category == "IA & RAG"
    assert post.tags == ("Llama 3", "Docker")
    assert not post.content.startswith("# RAG Local Seguro")
    assert "Texto detalhado" in post.content
    assert post.reading_time_minutes == 1

    all_posts = load_posts(posts_dir=tmp_path, include_drafts=True)
    assert len(all_posts) == 2


def test_filter_and_lookup_by_slug(tmp_path: Path):
    (tmp_path / "2026-02-25-ia.md").write_text(
        "---\ntitle: IA Local\ncategory: IA\ntags: [Python, RAG]\n---\nConteúdo IA",
        encoding="utf-8",
    )
    (tmp_path / "2026-02-24-odoo.md").write_text(
        "---\ntitle: ERP Odoo\ncategory: ERP\ntags: [Odoo, Docker]\n---\nGestão integrada",
        encoding="utf-8",
    )

    posts = load_posts(posts_dir=tmp_path)

    assert get_all_categories(posts) == ["ERP", "IA"]
    assert get_all_tags(posts) == ["Docker", "Odoo", "Python", "RAG"]

    by_query = filter_posts(posts, query="integrada")
    assert [p.slug for p in by_query] == ["odoo"]

    by_tag = filter_posts(posts, tag="RAG")
    assert [p.slug for p in by_tag] == ["ia"]

    assert get_post_by_slug(posts, "odoo") is not None
    assert get_post_by_slug(posts, "inexistente") is None
