"""CLI para criar um rascunho de artigo a partir de um título."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import POSTS_DIR
from core.post_authoring import create_draft


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cria um rascunho Markdown em posts/ com frontmatter e seções iniciais."
    )
    parser.add_argument("title", help="Título do artigo")
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=POSTS_DIR,
        help=f"Diretório de posts (padrão: {POSTS_DIR})",
    )
    args = parser.parse_args(argv)

    try:
        path = create_draft(args.title, posts_dir=args.posts_dir)
    except (ValueError, FileExistsError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(f"Rascunho criado: {path}")
    print("Próximo passo: editar o arquivo e executar ./venv/bin/python scripts/validate_posts.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
