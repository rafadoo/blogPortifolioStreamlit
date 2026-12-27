"""Ferramentas locais para criar, validar e publicar posts Markdown."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
import unicodedata
from typing import Any, Iterable

import yaml

from core.blog_loader import parse_post_file
from core.config import POSTS_DIR

_FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|$)", re.DOTALL)
_FIELD_RE_TEMPLATE = r"(?m)^{key}\s*:.*$"


def normalize_slug(title: str) -> str:
    """Normaliza um título em slug ASCII: minúsculas, sem acentos e hífens simples."""
    text = unicodedata.normalize("NFKD", str(title or ""))
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if not slug:
        raise ValueError("O título não contém caracteres úteis para gerar um slug.")
    return slug


def _quote(value: str) -> str:
    """Serializa texto como string JSON, que também é string YAML válida."""
    return json.dumps(value, ensure_ascii=False)


def draft_path(title: str, posts_dir: Path | None = None, today: date | None = None) -> Path:
    """Retorna o caminho do rascunho derivado do título e da data atual."""
    target_dir = posts_dir or POSTS_DIR
    slug = normalize_slug(title)
    creation_date = (today or date.today()).isoformat()
    return target_dir / f"{creation_date}-{slug}.md"


def create_draft(
    title: str,
    posts_dir: Path | None = None,
    today: date | None = None,
) -> Path:
    """Cria um rascunho com frontmatter padrão, H1 único e seções iniciais."""
    clean_title = str(title or "").strip()
    if not clean_title:
        raise ValueError("Informe um título para criar o rascunho.")

    path = draft_path(clean_title, posts_dir=posts_dir, today=today)
    if path.exists():
        raise FileExistsError(f"Já existe um arquivo para este rascunho: {path.name}")

    creation_date = (today or date.today()).isoformat()
    content = (
        "---\n"
        f"title: {_quote(clean_title)}\n"
        f"date: {creation_date}\n"
        'category: "Geral"\n'
        "tags: []\n"
        f"summary: {_quote('Resumo do artigo: substitua este texto antes de publicar.')}\n"
        "published: false\n"
        "---\n\n"
        f"# {clean_title}\n\n"
        "## Contexto\n\n"
        "Descreva o problema ou a motivação deste artigo.\n\n"
        "## Solução\n\n"
        "Apresente a abordagem técnica e as decisões tomadas.\n\n"
        "## Resultados\n\n"
        "Resuma os impactos e aprendizados.\n"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _split_frontmatter(raw_text: str) -> tuple[str, str, str] | None:
    """Divide o texto em (prefixo, bloco YAML, sufixo); None se não houver frontmatter."""
    match = _FRONTMATTER_RE.match(raw_text)
    if match is None:
        return None
    return raw_text[: match.start(1)], match.group(1), raw_text[match.end(1) :]


def _parse_iso_date(value: object) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip()[:10])
        except ValueError:
            return None
    return None


def _as_text_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    if isinstance(value, Iterable):
        return [str(part).strip() for part in value if str(part).strip()]
    return []


def validate_posts_dir(posts_dir: Path | None = None) -> list[str]:
    """Valida todos os posts `.md` e retorna os problemas encontrados, com nome de arquivo."""
    target_dir = posts_dir or POSTS_DIR
    if not target_dir.exists() or not target_dir.is_dir():
        return [f"Diretório de posts não encontrado: {target_dir}"]

    errors: list[str] = []
    slugs: dict[str, list[str]] = {}

    for file_path in sorted(target_dir.glob("*.md")):
        raw_text = file_path.open("r", encoding="utf-8", newline="").read()
        parts = _split_frontmatter(raw_text)
        if parts is None:
            # Post legado: sem frontmatter é aceito, sem exigir campos novos.
            slugs.setdefault(file_path.stem.lower(), []).append(file_path.name)
            continue

        _, yaml_block, _ = parts
        try:
            metadata = yaml.safe_load(yaml_block) or {}
        except (yaml.YAMLError, ValueError) as exc:
            errors.append(f"{file_path.name}: frontmatter YAML inválido ({exc}).")
            continue
        if not isinstance(metadata, dict):
            errors.append(f"{file_path.name}: o frontmatter deve ser um mapeamento YAML.")
            continue

        def reject_if_invalid(field: str) -> None:
            value = metadata.get(field)
            if value is not None and not isinstance(value, str):
                errors.append(f"{file_path.name}: o campo '{field}' deve ser texto.")

        for field in ("title", "category", "summary", "cover"):
            reject_if_invalid(field)

        cover = metadata.get("cover")
        if isinstance(cover, str) and cover.strip() and not cover.strip().lower().startswith(("http://", "https://")):
            base = target_dir.resolve()
            resolved = (base / cover.strip()).resolve()
            if not resolved.is_file():
                errors.append(f"{file_path.name}: cover local não encontrado: {cover.strip()}")
            elif not resolved.is_relative_to(base):
                errors.append(f"{file_path.name}: cover local fora do diretório de posts: {cover.strip()}")

        published = metadata.get("published", True)
        if not isinstance(published, bool):
            errors.append(f"{file_path.name}: o campo 'published' deve ser booleano.")
        for field in ("featured",):
            value = metadata.get(field)
            if value is not None and not isinstance(value, bool):
                errors.append(f"{file_path.name}: o campo '{field}' deve ser booleano.")

        tags = metadata.get("tags")
        if tags is not None and not isinstance(tags, (str, list, tuple)):
            errors.append(f"{file_path.name}: o campo 'tags' deve ser uma lista ou texto.")

        for field in ("date", "updated"):
            value = metadata.get(field)
            if value is not None and _parse_iso_date(value) is None:
                errors.append(f"{file_path.name}: o campo '{field}' deve estar no formato ISO (AAAA-MM-DD).")

        post = parse_post_file(file_path)
        if published and not post.title.strip():
            errors.append(f"{file_path.name}: posts publicados precisam de título.")
        if published and not post.summary.strip():
            errors.append(f"{file_path.name}: posts publicados precisam de resumo no frontmatter ou no corpo.")
        if published and post.date is None:
            errors.append(f"{file_path.name}: posts publicados precisam de data ISO válida.")

        slugs.setdefault(post.slug, []).append(file_path.name)

    for slug, filenames in slugs.items():
        if len(filenames) > 1:
            errors.append(
                f"Slug duplicado '{slug}' nos arquivos: {', '.join(sorted(filenames))}."
            )

    return errors


def _set_frontmatter_field(block: str, key: str, value: str) -> str:
    """Substitui ou insere uma chave no bloco YAML preservando as demais linhas."""
    pattern = re.compile(_FIELD_RE_TEMPLATE.format(key=re.escape(key)))
    if pattern.search(block):
        return pattern.sub(f"{key}: {value}", block, count=1)
    return f"{block.rstrip()}\n{key}: {value}"


def publish_post(
    slug: str,
    posts_dir: Path | None = None,
    today: date | None = None,
) -> Path:
    """Publica um rascunho pelo slug, atualizando apenas `date` e `published`."""
    target_dir = posts_dir or POSTS_DIR
    from core.blog_loader import get_post_by_slug, load_posts

    match = get_post_by_slug(load_posts(target_dir, include_drafts=True), slug)
    if match is None:
        raise ValueError(f"Rascunho não encontrado para o slug '{slug}'.")
    if match.published:
        raise ValueError(f"O post '{slug}' já está publicado.")

    path = target_dir / match.source_file
    raw_text = path.open("r", encoding="utf-8", newline="").read()
    parts = _split_frontmatter(raw_text)
    if parts is None:
        raise ValueError(f"O arquivo {path.name} não possui frontmatter para publicação.")

    prefix, yaml_block, suffix = parts
    publication_date = (today or date.today()).isoformat()
    new_block = _set_frontmatter_field(yaml_block, "date", publication_date)
    new_block = _set_frontmatter_field(new_block, "published", "true")
    path.open("w", encoding="utf-8", newline="").write(prefix + new_block + suffix)
    return path
