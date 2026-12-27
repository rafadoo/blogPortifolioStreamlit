"""Motor de carregamento, parsing, filtragem e ordenação de posts Markdown."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
import logging
import math
from pathlib import Path
import re
from typing import Iterable
import yaml

from core.config import POSTS_DIR

logger = logging.getLogger(__name__)

_FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", re.DOTALL)
_DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")
_H1_RE = re.compile(r"^#\s+(.+?)\s*$")


@dataclass(frozen=True)
class BlogPost:
    """Representa um artigo técnico carregado de Markdown."""

    slug: str
    title: str
    date: date | None
    summary: str
    category: str
    tags: tuple[str, ...] = field(default_factory=tuple)
    published: bool = True
    reading_time_minutes: int = 1
    content: str = ""
    source_file: str = ""
    featured: bool = False
    cover: str = ""
    updated: date | None = None

    @property
    def date_label(self) -> str:
        """Retorna data formatada (DD/MM/YYYY) ou texto neutro se ausente."""
        if self.date is None:
            return "Arquivo de referência"
        return self.date.strftime("%d/%m/%Y")


def _parse_date(value: object) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        candidate = value.strip()
        try:
            return date.fromisoformat(candidate[:10])
        except ValueError:
            return None
    return None


def _strip_frontmatter(raw_text: str) -> tuple[dict[str, object], str]:
    match = _FRONTMATTER_RE.match(raw_text)
    if not match:
        return {}, raw_text

    yaml_block = match.group(1)
    body = raw_text[match.end():]
    try:
        parsed = yaml.safe_load(yaml_block) or {}
        if not isinstance(parsed, dict):
            parsed = {}
    except (yaml.YAMLError, ValueError) as exc:
        logger.warning("Frontmatter YAML inválido ignorado: %s", exc)
        parsed = {}
    return parsed, body


def _extract_title_and_body(body: str, explicit_title: object) -> tuple[str, str]:
    lines = body.splitlines()
    title = str(explicit_title).strip() if explicit_title else ""

    h1_index: int | None = None
    for idx, line in enumerate(lines):
        match = _H1_RE.match(line)
        if match:
            h1_index = idx
            if not title:
                title = match.group(1).strip()
            break

    if h1_index is not None:
        cleaned_lines = lines[:h1_index] + lines[h1_index + 1 :]
        # Remove linha em branco imediatamente após H1 removido
        if h1_index < len(cleaned_lines) and not cleaned_lines[h1_index].strip():
            cleaned_lines.pop(h1_index)
        cleaned_body = "\n".join(cleaned_lines).lstrip("\n")
    else:
        cleaned_body = body.lstrip("\n")

    return (title or "Artigo Sem Título"), cleaned_body


def _extract_summary(body: str, explicit_summary: object) -> str:
    if explicit_summary and str(explicit_summary).strip():
        return str(explicit_summary).strip()

    for paragraph in body.split("\n\n"):
        cleaned = " ".join(
            line.strip()
            for line in paragraph.splitlines()
            if line.strip() and not line.strip().startswith("#")
        )
        if cleaned:
            cleaned = re.sub(r"[*_`]", "", cleaned)
            if len(cleaned) > 180:
                return cleaned[:177].rstrip() + "..."
            return cleaned
    return ""


def _estimate_reading_time(text: str) -> int:
    words = len(re.findall(r"\w+", text))
    return max(1, math.ceil(words / 200))


def _parse_bool(value: object) -> bool:
    """Interpreta booleanos do frontmatter com fallback seguro."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        candidate = value.strip().lower()
        if candidate in {"true", "1", "yes", "sim"}:
            return True
        if candidate in {"false", "0", "no", "não", "nao", ""}:
            return False
        return False
    return False


def _parse_cover(value: object, base_dir: Path) -> str:
    """Aceita URL absoluta http(s) ou caminho local existente dentro de `base_dir`.

    Retorna a URL como declarada, o caminho absoluto do arquivo local resolvido
    ou "" (fallback neutro) para valores ausentes, inexistentes ou que escapem
    do diretório de posts.
    """
    if not isinstance(value, str):
        return ""
    candidate = value.strip()
    if not candidate:
        return ""
    if candidate.lower().startswith(("http://", "https://")):
        return candidate
    base = base_dir.resolve()
    resolved = (base / candidate).resolve()
    if resolved.is_file() and resolved.is_relative_to(base):
        return str(resolved)
    logger.warning(
        "Capa local inválida ignorada: %r (inexistente ou fora de %s)",
        candidate,
        base_dir,
    )
    return ""


def _derive_slug_and_date(filename: str, metadata: dict[str, object]) -> tuple[str, date | None]:
    stem = Path(filename).stem
    prefix_match = _DATE_PREFIX_RE.match(stem)

    file_date: date | None = None
    default_slug = stem
    if prefix_match:
        file_date = _parse_date(prefix_match.group(1))
        if file_date is not None:
            default_slug = prefix_match.group(2)

    meta_date = _parse_date(metadata.get("date"))
    final_date = meta_date if meta_date is not None else file_date

    raw_slug = str(metadata.get("slug") or default_slug).strip().lower()
    slug = re.sub(r"[^a-z0-9-]+", "-", raw_slug).strip("-") or stem.lower()
    return slug, final_date


def parse_post_file(file_path: Path) -> BlogPost:
    """Lê e interpreta um arquivo Markdown em um objeto BlogPost."""
    raw_text = file_path.read_text(encoding="utf-8")
    metadata, raw_body = _strip_frontmatter(raw_text)

    slug, post_date = _derive_slug_and_date(file_path.name, metadata)
    title, clean_body = _extract_title_and_body(raw_body, metadata.get("title"))
    summary = _extract_summary(clean_body, metadata.get("summary"))

    raw_tags = metadata.get("tags") or []
    if isinstance(raw_tags, str):
        tags = tuple(tag.strip() for tag in raw_tags.split(",") if tag.strip())
    elif isinstance(raw_tags, Iterable):
        tags = tuple(str(tag).strip() for tag in raw_tags if str(tag).strip())
    else:
        tags = ()

    category = str(metadata.get("category") or "Geral").strip() or "Geral"
    published_raw = metadata.get("published", True)
    published = bool(published_raw) if not isinstance(published_raw, str) else published_raw.strip().lower() not in {"false", "0", "no"}

    return BlogPost(
        slug=slug,
        title=title,
        date=post_date,
        summary=summary,
        category=category,
        tags=tags,
        published=published,
        reading_time_minutes=_estimate_reading_time(clean_body),
        content=clean_body,
        source_file=file_path.name,
        featured=_parse_bool(metadata.get("featured", False)),
        cover=_parse_cover(metadata.get("cover", ""), file_path.parent),
        updated=_parse_date(metadata.get("updated")),
    )


def load_posts(
    posts_dir: Path | None = None,
    include_drafts: bool = False,
) -> list[BlogPost]:
    """Carrega todos os posts do diretório configurado ordenados cronologicamente."""
    target_dir = posts_dir or POSTS_DIR
    if not target_dir.exists() or not target_dir.is_dir():
        return []

    posts: list[BlogPost] = []
    for file_path in sorted(target_dir.glob("*.md")):
        try:
            post = parse_post_file(file_path)
        except Exception as exc:
            logger.exception("Erro ao carregar post %s: %s", file_path, exc)
            continue

        if include_drafts or post.published:
            posts.append(post)

    posts.sort(
        key=lambda p: (p.date is not None, p.date or date.min, p.source_file),
        reverse=True,
    )
    return posts


def filter_posts(
    posts: list[BlogPost],
    query: str = "",
    category: str | None = None,
    tag: str | None = None,
) -> list[BlogPost]:
    """Filtra posts por texto livre, categoria e tag."""
    q = query.strip().lower()
    filtered = posts

    if category and category != "Todas":
        filtered = [p for p in filtered if p.category.lower() == category.lower()]

    if tag and tag != "Todas":
        tag_lower = tag.lower()
        filtered = [p for p in filtered if any(t.lower() == tag_lower for t in p.tags)]

    if q:
        filtered = [
            p
            for p in filtered
            if q in p.title.lower()
            or q in p.summary.lower()
            or q in p.content.lower()
            or any(q in t.lower() for t in p.tags)
        ]

    return filtered


def get_post_by_slug(posts: list[BlogPost], slug: str) -> BlogPost | None:
    """Busca um artigo pelo slug."""
    target = slug.strip().lower()
    for post in posts:
        if post.slug.lower() == target:
            return post
    return None


def get_all_tags(posts: list[BlogPost]) -> list[str]:
    """Lista todas as tags únicas ordenadas alfabeticamente."""
    seen: dict[str, str] = {}
    for post in posts:
        for tag in post.tags:
            seen.setdefault(tag.lower(), tag)
    return sorted(seen.values(), key=str.lower)


def get_all_categories(posts: list[BlogPost]) -> list[str]:
    """Lista todas as categorias únicas ordenadas alfabeticamente."""
    seen: dict[str, str] = {}
    for post in posts:
        seen.setdefault(post.category.lower(), post.category)
    return sorted(seen.values(), key=str.lower)
