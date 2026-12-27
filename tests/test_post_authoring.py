"""Testes unitários e de CLI para o toolkit de autoria de posts."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import subprocess
import sys

import pytest

from core.blog_loader import load_posts
from core.config import PROJECT_ROOT
from core.post_authoring import (
    create_draft,
    normalize_slug,
    publish_post,
    validate_posts_dir,
)

SCRIPTS_DIR = PROJECT_ROOT / "scripts"
POSTS_DIR_REPO = PROJECT_ROOT / "posts"


def _write_post(path: Path, body: str = "Conteúdo de teste.\n") -> Path:
    path.write_text(body, encoding="utf-8")
    return path


def _frontmatter_post(*, published: bool = True, date_value: str = "2026-03-01", **fields: str) -> str:
    lines = ["---", 'title: "Post de Teste"']
    if date_value:
        lines.append(f"date: {date_value}")
    lines.append('summary: "Resumo de teste."')
    lines.append(f"published: {'true' if published else 'false'}")
    for key, value in fields.items():
        lines.append(f"{key}: {value}")
    lines.extend(["---", "", "# Post de Teste", "", "Conteúdo de teste.", ""])
    return "\n".join(lines)


# --- 1.1 Slug determinístico ---

def test_slug_normalization_strips_accents_and_punctuation():
    assert normalize_slug("Análise de Dados: IA & RAG!") == "analise-de-dados-ia-rag"
    assert normalize_slug("Soberania Digital: IA e Open Source") == "soberania-digital-ia-e-open-source"


def test_slug_normalization_rejects_title_without_usable_characters():
    with pytest.raises(ValueError, match="caracteres úteis"):
        normalize_slug("!!! ??? ---")


# --- 1.2 Criação de rascunho ---

def test_create_draft_uses_iso_prefix_and_refuses_overwrite(tmp_path: Path):
    title = "Soberania Digital: IA e Open Source"
    path = create_draft(title, tmp_path, today=date(2026, 3, 1))

    assert path.name == "2026-03-01-soberania-digital-ia-e-open-source.md"
    content = path.read_text(encoding="utf-8")
    assert "published: false" in content
    assert content.count("\n# ") == 1
    for section in ("## Contexto", "## Solução", "## Resultados"):
        assert section in content

    original = path.read_bytes()
    with pytest.raises(FileExistsError, match=path.name):
        create_draft(title, tmp_path, today=date(2026, 3, 1))
    assert path.read_bytes() == original


# --- 1.3 Validação do acervo ---

def test_validate_current_posts_collection():
    assert validate_posts_dir(POSTS_DIR_REPO) == []


def test_validation_reports_duplicate_slug_with_both_filenames(tmp_path: Path):
    _write_post(tmp_path / "2026-03-01-duplicado.md", _frontmatter_post())
    _write_post(tmp_path / "2026-03-02-duplicado.md", _frontmatter_post())

    errors = validate_posts_dir(tmp_path)

    assert any("Slug duplicado" in error and "2026-03-01-duplicado.md" in error and "2026-03-02-duplicado.md" in error for error in errors)


def test_validation_reports_missing_summary_and_invalid_date(tmp_path: Path):
    no_summary = "---\ntitle: Sem Resumo\ndate: 2026-03-01\npublished: true\n---\n\n# Sem Resumo\n"
    bad_date = "---\ntitle: Data Ruim\ndate: 2026-13-99\nsummary: Resumo.\npublished: true\n---\n\nTexto.\n"
    _write_post(tmp_path / "sem-resumo.md", no_summary)
    _write_post(tmp_path / "data-ruim.md", bad_date)

    errors = validate_posts_dir(tmp_path)

    assert any("sem-resumo.md" in error and "resumo" in error.lower() for error in errors)
    assert any("data-ruim.md" in error and "data" in error.lower() for error in errors)


def test_validation_accepts_legacy_post_and_draft_without_date(tmp_path: Path):
    _write_post(tmp_path / "exemplo.md", "# Post Legado\n\nTexto sem frontmatter.\n")
    draft = _frontmatter_post(published=False, date_value="")
    draft = draft.replace('summary: "Resumo de teste."\n', "")
    _write_post(tmp_path / "rascunho.md", draft)

    assert validate_posts_dir(tmp_path) == []


def test_validation_checks_local_cover_existence_and_location(tmp_path: Path):
    images_dir = tmp_path / "images"
    images_dir.mkdir()
    (images_dir / "capa.png").write_bytes(b"\x89PNG dados falsos")

    _write_post(tmp_path / "capa-valida.md", _frontmatter_post(cover='"images/capa.png"'))
    _write_post(tmp_path / "capa-ausente.md", _frontmatter_post(cover='"images/sumiu.png"'))
    _write_post(tmp_path / "capa-fora.md", _frontmatter_post(cover='"../secreto.png"'))
    _write_post(tmp_path / "capa-remota.md", _frontmatter_post(cover='"https://example.com/capa.png"'))

    errors = validate_posts_dir(tmp_path)

    assert not any("capa-valida.md" in error for error in errors)
    assert not any("capa-remota.md" in error for error in errors)
    assert any("capa-ausente.md" in error and "não encontrado" in error for error in errors)
    assert any("capa-fora.md" in error for error in errors)


# --- 1.4 Publicação por slug ---

def test_publish_updates_date_and_preserves_body(tmp_path: Path):
    path = create_draft("Rascunho Para Publicar", tmp_path, today=date(2026, 3, 1))
    original_body = path.read_text(encoding="utf-8").split("---\n", 2)[2]

    published = publish_post("rascunho-para-publicar", tmp_path, today=date(2026, 3, 5))

    content = published.read_text(encoding="utf-8")
    assert "date: 2026-03-05" in content
    assert "published: true" in content
    assert content.split("---\n", 2)[2] == original_body
    assert "category: \"Geral\"" in content


def test_publish_rejects_unknown_and_already_published_without_changes(tmp_path: Path):
    path = create_draft("Rascunho Unico", tmp_path, today=date(2026, 3, 1))
    before = path.read_bytes()

    with pytest.raises(ValueError, match="não encontrado"):
        publish_post("inexistente", tmp_path, today=date(2026, 3, 5))
    assert path.read_bytes() == before

    publish_post("rascunho-unico", tmp_path, today=date(2026, 3, 5))
    published = path.read_bytes()
    with pytest.raises(ValueError, match="já está publicado"):
        publish_post("rascunho-unico", tmp_path, today=date(2026, 3, 6))
    assert path.read_bytes() == published


# --- 2.1-2.3 CLIs ---

@pytest.mark.parametrize("script", ["new_post.py", "validate_posts.py", "publish.py"])
def test_cli_help_runs_with_venv_python(script: str):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script), "--help"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout.lower()


def test_new_post_cli_creates_draft(tmp_path: Path):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "new_post.py"), "CLI de Teste", "--posts-dir", str(tmp_path)],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert len(list(tmp_path.glob("*.md"))) == 1


def test_validate_posts_cli_success_and_failure(tmp_path: Path):
    ok = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "validate_posts.py")],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    assert ok.returncode == 0, ok.stderr

    _write_post(tmp_path / "quebrado.md", "---\ntitle: Quebrado\ndate: 2026-99-99\nsummary: x\npublished: true\n---\n\nTexto.\n")
    bad = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "validate_posts.py"), "--posts-dir", str(tmp_path)],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    assert bad.returncode != 0
    assert "quebrado.md" in bad.stdout + bad.stderr


def test_publish_cli_prints_next_git_steps(tmp_path: Path):
    create_draft("Publicar Via CLI", tmp_path, today=date(2026, 3, 1))
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "publish.py"), "publicar-via-cli", "--posts-dir", str(tmp_path)],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "git add" in result.stdout
    assert "git commit" in result.stdout
    assert "git push" in result.stdout


# --- 3.1 Template e 3.3 validação integrada ---

def test_template_example_is_not_loaded_as_post(tmp_path: Path):
    template = POSTS_DIR_REPO / "_template.md.example"
    (tmp_path / template.name).write_text(template.read_text(encoding="utf-8"), encoding="utf-8")

    assert template.exists()
    assert [post.source_file for post in load_posts(tmp_path)] == []
