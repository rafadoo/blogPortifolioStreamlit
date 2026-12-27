"""Testes da vitrine estática, metadados sociais, feed e links de compartilhamento."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from pathlib import Path

from core.blog_loader import BlogPost
from core.config import (
    DEFAULT_STATIC_SITE_URL,
    PROJECT_ROOT,
    load_profile,
)
from scripts.generate_static_site import generate_site
from views.blog import _article_share_url

BASE = "https://example.com/blog/"


def _post(slug: str, *, published: bool = True, cover: str = "", day: int | None = 5) -> BlogPost:
    return BlogPost(
        slug=slug,
        title=slug.replace("-", " ").title(),
        date=date(2026, 3, day) if day else None,
        summary=f"Resumo de {slug}.",
        category="Infraestrutura",
        published=published,
        cover=cover,
        content="## Contexto\n\nTexto do artigo.\n",
    )


def _write_post(directory: Path, post: BlogPost) -> None:
    prefix = post.date.isoformat() if post.date else "2026-03-01"
    lines = [
        "---",
        f'title: "{post.title}"',
        f"date: {prefix}",
        f'summary: "{post.summary}"',
        "category: Infraestrutura",
        f"published: {'true' if post.published else 'false'}",
    ]
    if post.cover:
        lines.append(f'cover: "{post.cover}"')
    lines.extend(["---", "", f"# {post.title}", "", post.content])
    (directory / f"{prefix}-{post.slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_generation_creates_pages_excludes_drafts_and_removes_stale_pages(tmp_path: Path):
    posts_dir = tmp_path / "posts"
    posts_dir.mkdir()
    output_dir = tmp_path / "site"
    stale = output_dir / "removido" / "index.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("antigo", encoding="utf-8")

    _write_post(posts_dir, _post("publicado"))
    _write_post(posts_dir, _post("rascunho", published=False))

    generate_site(posts_dir, output_dir, BASE)

    assert (output_dir / "index.html").exists()
    assert (output_dir / "feed.xml").exists()
    assert (output_dir / "publicado" / "index.html").exists()
    assert not (output_dir / "rascunho").exists()
    assert not stale.exists()

    index = (output_dir / "index.html").read_text(encoding="utf-8")
    article = (output_dir / "publicado" / "index.html").read_text(encoding="utf-8")
    assert 'href="./publicado/"' in index
    assert 'href="../"' in article
    assert 'href="feed.xml"' in index


def test_article_metadata_uses_cover_and_canonical_url(tmp_path: Path):
    posts_dir = tmp_path / "posts"
    posts_dir.mkdir()
    output_dir = tmp_path / "site"
    cover = "https://example.com/cover.png"

    _write_post(posts_dir, _post("com-capa", cover=cover))
    _write_post(posts_dir, _post("sem-capa"))

    generate_site(posts_dir, output_dir, BASE)

    with_cover = (output_dir / "com-capa" / "index.html").read_text(encoding="utf-8")
    without_cover = (output_dir / "sem-capa" / "index.html").read_text(encoding="utf-8")

    assert f'content="{cover}"' in with_cover
    assert with_cover.count('property="og:image"') == 1
    assert with_cover.count('name="twitter:image"') == 1
    assert 'rel="canonical" href="https://example.com/blog/com-capa/"' in with_cover
    assert 'name="twitter:card" content="summary_large_image"' in with_cover
    assert "og:image" not in without_cover
    assert "twitter:image" not in without_cover
    assert 'rel="canonical" href="https://example.com/blog/sem-capa/"' in without_cover


def test_article_local_cover_is_copied_and_referenced(tmp_path: Path):
    posts_dir = tmp_path / "posts"
    images_dir = posts_dir / "images"
    images_dir.mkdir(parents=True)
    output_dir = tmp_path / "site"
    image_bytes = b"\x89PNG dados falsos"
    (images_dir / "capa.png").write_bytes(image_bytes)

    _write_post(posts_dir, _post("com-capa-local", cover="images/capa.png"))
    _write_post(posts_dir, _post("com-capa-remota", cover="https://example.com/cover.png"))
    _write_post(posts_dir, _post("sem-capa"))

    generate_site(posts_dir, output_dir, BASE)

    local_page = (output_dir / "com-capa-local" / "index.html").read_text(encoding="utf-8")
    remote_page = (output_dir / "com-capa-remota" / "index.html").read_text(encoding="utf-8")
    plain_page = (output_dir / "sem-capa" / "index.html").read_text(encoding="utf-8")

    assert (output_dir / "com-capa-local" / "capa.png").read_bytes() == image_bytes
    assert 'content="https://example.com/blog/com-capa-local/capa.png"' in local_page
    assert '<img src="capa.png"' in local_page

    assert 'content="https://example.com/cover.png"' in remote_page
    assert '<img src="https://example.com/cover.png"' in remote_page
    assert not (output_dir / "com-capa-remota" / "cover.png").exists()

    assert "<img" not in plain_page


def test_feed_lists_published_posts_and_omits_drafts_and_invalid_dates(tmp_path: Path):
    posts_dir = tmp_path / "posts"
    posts_dir.mkdir()
    output_dir = tmp_path / "site"

    _write_post(posts_dir, _post("com-data"))
    _write_post(posts_dir, _post("sem-data", day=None))
    _write_post(posts_dir, _post("rascunho", published=False))

    generate_site(posts_dir, output_dir, BASE)

    feed = (output_dir / "feed.xml").read_text(encoding="utf-8")

    assert "<title>Com Data</title>" in feed
    assert "<title>Sem Data</title>" in feed
    assert "<title>Rascunho</title>" not in feed
    assert "<pubDate>" in feed
    assert "<lastBuildDate>" in feed
    assert feed.index("<title>Com Data</title>") < feed.index("<title>Sem Data</title>")


def test_share_links_use_static_site_or_canonical_app_fallback():
    profile = load_profile()
    post = _post("artigo-teste")

    static_url = _article_share_url(post, profile)

    assert profile.static_site_url == DEFAULT_STATIC_SITE_URL.rstrip("/")
    assert static_url.startswith("https://rafadoo.github.io/blogPortifolioStreamlit/")
    assert static_url.endswith("/artigo-teste/")

    fallback = _article_share_url(post, replace(profile, static_site_url=""))

    assert fallback == "https://rafaeldoo.streamlit.app/?page=blog&post=artigo-teste"


def test_static_site_url_can_be_overridden_by_secret():
    profile = load_profile(secrets={"STATIC_SITE_URL": "https://blog.example.com/"})

    assert profile.static_site_url == "https://blog.example.com"


def test_repository_generator_runs_from_venv_python():
    import subprocess
    import sys

    result = subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "scripts" / "generate_static_site.py"), "--help"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout.lower()
