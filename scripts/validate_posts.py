"""CLI para validar o acervo de posts antes de commitar/publicar."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import POSTS_DIR
from core.post_authoring import validate_posts_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida frontmatter, slugs e datas de todos os posts Markdown."
    )
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=POSTS_DIR,
        help=f"Diretório de posts (padrão: {POSTS_DIR})",
    )
    args = parser.parse_args(argv)

    errors = validate_posts_dir(args.posts_dir)
    if errors:
        for error in errors:
            print(f"ERRO: {error}")
        print(f"Validação falhou com {len(errors)} problema(s).", file=sys.stderr)
        return 1

    count = len(list(args.posts_dir.glob("*.md")))
    print(f"OK: {count} post(s) validado(s) em {args.posts_dir}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
