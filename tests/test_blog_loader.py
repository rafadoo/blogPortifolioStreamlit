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
    from core.config import POSTS_DIR

    monkeypatch.chdir(tmp_path)
    implicit = load_posts()
    explicit = load_posts(POSTS_DIR)

    assert POSTS_DIR.is_dir()
    assert [p.slug for p in implicit] == [p.slug for p in explicit]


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


def test_optional_editorial_metadata_is_parsed(tmp_path: Path):
    (tmp_path / "2026-03-01-completo.md").write_text(
        """---
title: Completo
date: 2026-03-01
summary: Resumo.
featured: true
cover: "https://example.com/cover.png"
updated: 2026-03-10
---

Conteúdo.
""",
        encoding="utf-8",
    )

    post = load_posts(posts_dir=tmp_path)[0]

    assert post.featured is True
    assert post.cover == "https://example.com/cover.png"
    assert post.updated == date(2026, 3, 10)


def test_editorial_metadata_defaults_for_invalid_and_legacy_posts(tmp_path: Path):
    (tmp_path / "2026-03-02-invalido.md").write_text(
        """---
title: Inválido
date: 2026-03-02
summary: Resumo.
featured: "talvez"
cover: "/imagem/relativa.png"
updated: 2026-13-40
---

Conteúdo.
""",
        encoding="utf-8",
    )
    (tmp_path / "legado.md").write_text("# Legado\n\nTexto antigo.", encoding="utf-8")

    posts = load_posts(posts_dir=tmp_path)
    by_slug = {post.slug: post for post in posts}

    assert by_slug["invalido"].featured is False
    assert by_slug["invalido"].cover == ""
    assert by_slug["invalido"].updated is None
    assert by_slug["legado"].featured is False
    assert by_slug["legado"].cover == ""
    assert by_slug["legado"].updated is None


def test_local_cover_resolves_inside_posts_dir_and_rejects_invalid(tmp_path: Path):
    images_dir = tmp_path / "images"
    images_dir.mkdir()
    (images_dir / "capa.png").write_bytes(b"\x89PNG dados falsos")
    (tmp_path / "2026-03-03-com-capa-local.md").write_text(
        """---
title: Capa Local
date: 2026-03-03
summary: Resumo.
cover: "images/capa.png"
---

Conteúdo.
""",
        encoding="utf-8",
    )
    (tmp_path / "2026-03-04-capa-inexistente.md").write_text(
        """---
title: Capa Inexistente
date: 2026-03-04
summary: Resumo.
cover: "images/nao-existe.png"
---

Conteúdo.
""",
        encoding="utf-8",
    )
    (tmp_path / "2026-03-05-capa-traversal.md").write_text(
        """---
title: Capa Traversal
date: 2026-03-05
summary: Resumo.
cover: "../secreto.png"
---

Conteúdo.
""",
        encoding="utf-8",
    )

    by_slug = {post.slug: post for post in load_posts(posts_dir=tmp_path)}

    assert by_slug["com-capa-local"].cover == str((images_dir / "capa.png").resolve())
    assert by_slug["capa-inexistente"].cover == ""
    assert by_slug["capa-traversal"].cover == ""


def test_repository_posts_keep_chronological_order():
    from core.config import PROJECT_ROOT

    posts = load_posts(PROJECT_ROOT / "posts")
    dated = [post.date for post in posts if post.date is not None]

    assert dated == sorted(dated, reverse=True)
    seen_undated = False
    for post in posts:
        if post.date is None:
            seen_undated = True
        else:
            assert not seen_undated, "post com data depois de post sem data"
