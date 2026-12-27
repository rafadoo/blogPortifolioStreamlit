"""Gera uma vitrine estática dos posts para indexação e prévias sociais."""

from __future__ import annotations

import argparse
from datetime import date
from html import escape
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import markdown

from core.blog_loader import BlogPost, load_posts
from core.config import DEFAULT_STATIC_SITE_URL, POSTS_DIR, PROJECT_ROOT


PAGE_STYLE = """
<style>
  body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto;
         padding: 0 1rem; color: #1a1a1a; line-height: 1.6; }
  a { color: #0077b6; }
  header, footer { border-bottom: 1px solid #ddd; padding-bottom: 1rem; }
  footer { border-bottom: 0; border-top: 1px solid #ddd; margin-top: 2rem; padding-top: 1rem; }
  .meta { color: #555; font-size: 0.9rem; }
  article img { max-width: 100%; }
</style>
"""


def _is_remote_cover(cover: str) -> bool:
    return str(cover or "").strip().lower().startswith(("http://", "https://"))


def _cover_meta_url(cover: str, base: str, slug: str) -> str:
    """URL absoluta para og:image/twitter:image; "" quando o post não tem capa."""
    candidate = str(cover or "").strip()
    if not candidate:
        return ""
    if _is_remote_cover(candidate):
        return candidate
    return f"{base.rstrip('/')}/{slug}/{Path(candidate).name}"


def _cover_image_tag(post: BlogPost) -> str:
    """Capa no topo do corpo: URL remota como declarada ou caminho relativo à cópia."""
    candidate = str(post.cover or "").strip()
    if not candidate:
        return ""
    src = candidate if _is_remote_cover(candidate) else Path(candidate).name
    return f'<img src="{escape(src)}" alt="{escape(post.title)}">'


def _copy_local_cover(post: BlogPost, article_dir: Path) -> None:
    """Copia a capa local para o diretório do artigo para a vitrine a servir."""
    candidate = str(post.cover or "").strip()
    if not candidate or _is_remote_cover(candidate):
        return
    source = Path(candidate)
    if source.is_file():
        shutil.copy2(source, article_dir / source.name)


def _article_url(base: str, slug: str) -> str:
    return f"{base.rstrip('/')}/{slug}/"


def _meta_tags(title: str, description: str, url: str, cover: str) -> str:
    tags = [
        f'<meta property="og:type" content="article">',
        f'<meta property="og:title" content="{escape(title)}">',
        f'<meta property="og:description" content="{escape(description)}">',
        f'<meta property="og:url" content="{escape(url)}">',
        f'<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{escape(title)}">',
        f'<meta name="twitter:description" content="{escape(description)}">',
        f'<meta name="twitter:url" content="{escape(url)}">',
    ]
    if cover:
        tags.append(f'<meta property="og:image" content="{escape(cover)}">')
        tags.append(f'<meta name="twitter:image" content="{escape(cover)}">')
    return "\n".join(tags)


def _article_page(post: BlogPost, base: str, app_url: str, site_name: str) -> str:
    url = _article_url(base, post.slug)
    cover = _cover_meta_url(post.cover, base, post.slug)
    cover_img = _cover_image_tag(post)
    body = markdown.markdown(post.content, extensions=["extra"])
    meta = " · ".join(
        part
        for part in (
            post.date_label,
            f"{post.reading_time_minutes} min de leitura",
            post.category,
        )
        if part
    )
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(post.title)} | {escape(site_name)}</title>
  <meta name="description" content="{escape(post.summary)}">
  <link rel="canonical" href="{escape(url)}">
  {_meta_tags(post.title, post.summary, url, cover)}
  {PAGE_STYLE}
</head>
<body>
  <header><a href="../">← Todos os artigos</a></header>
  <main>
    <h1>{escape(post.title)}</h1>
    <p class="meta">{escape(meta)}</p>
    <article>{cover_img}{body}</article>
  </main>
  <footer>
    <a href="{escape(app_url)}/?page=blog&amp;post={escape(post.slug)}">Ler no aplicativo interativo →</a>
  </footer>
</body>
</html>
"""


def _index_page(posts: list[BlogPost], base: str, site_name: str, description: str) -> str:
    base = base.rstrip("/")
    cards = "\n".join(
        f'<li><a href="./{escape(post.slug)}/">{escape(post.title)}</a> '
        f'<span class="meta">— {escape(post.date_label)}</span><p>{escape(post.summary)}</p></li>'
        for post in posts
    )
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(site_name)} — Artigos</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{escape(base + '/')}">
  {PAGE_STYLE}
</head>
<body>
  <header><h1>{escape(site_name)}</h1><p>{escape(description)}</p></header>
  <main><h2>Artigos</h2><ul>{cards}</ul></main>
  <footer><a href="feed.xml">Feed RSS →</a></footer>
</body>
</html>
"""


def _rfc822(day: date) -> str:
    return day.strftime("%a, %d %b %Y 00:00:00 GMT")


def _feed(posts: list[BlogPost], base: str, site_name: str, description: str) -> str:
    base = base.rstrip("/")
    items: list[str] = []
    for post in posts:
        url = _article_url(base, post.slug)
        date_tag = f"      <pubDate>{_rfc822(post.date)}</pubDate>\n" if post.date else ""
        items.append(
            "    <item>\n"
            f"      <title>{escape(post.title)}</title>\n"
            f"      <link>{escape(url)}</link>\n"
            f"      <guid isPermaLink=\"true\">{escape(url)}</guid>\n"
            f"      <description>{escape(post.summary)}</description>\n"
            f"{date_tag}"
            "    </item>"
        )

    dated = [post.date for post in posts if post.date is not None]
    build_date = f"  <lastBuildDate>{_rfc822(max(dated))}</lastBuildDate>\n" if dated else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        f"    <title>{escape(site_name)}</title>\n"
        f"    <link>{escape(base + '/')}</link>\n"
        f"    <description>{escape(description)}</description>\n"
        f"{build_date}"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )


def generate_site(
    posts_dir: Path | None = None,
    output_dir: Path | None = None,
    static_base_url: str | None = None,
) -> Path:
    """Gera índice, páginas por post e feed, substituindo arquivos obsoletos."""
    from core.config import load_profile

    source = posts_dir or POSTS_DIR
    target = output_dir or (PROJECT_ROOT / "site")
    profile = load_profile()
    base = (static_base_url or DEFAULT_STATIC_SITE_URL).strip().rstrip("/")
    site_name = profile.name
    description = profile.subheadline

    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    posts = load_posts(source)
    (target / "index.html").write_text(
        _index_page(posts, base, site_name, description), encoding="utf-8"
    )
    (target / "feed.xml").write_text(
        _feed(posts, base, site_name, description), encoding="utf-8"
    )

    for post in posts:
        article_dir = target / post.slug
        article_dir.mkdir(parents=True, exist_ok=True)
        _copy_local_cover(post, article_dir)
        (article_dir / "index.html").write_text(
            _article_page(post, base, profile.site_url, site_name), encoding="utf-8"
        )

    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gera a vitrine estática do blog a partir de posts/*.md."
    )
    parser.add_argument("--posts-dir", type=Path, default=POSTS_DIR)
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "site")
    parser.add_argument(
        "--static-site-url",
        default=DEFAULT_STATIC_SITE_URL,
        help=f"Base pública da vitrine (padrão: {DEFAULT_STATIC_SITE_URL})",
    )
    args = parser.parse_args(argv)

    target = generate_site(args.posts_dir, args.output_dir, args.static_site_url)
    print(f"Vitrine gerada em: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
