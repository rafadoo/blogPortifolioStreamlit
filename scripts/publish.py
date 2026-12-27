"""CLI para publicar um rascunho existente pelo slug."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import POSTS_DIR
from core.post_authoring import publish_post


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Marca um rascunho como publicado e define a data atual no frontmatter."
    )
    parser.add_argument("slug", help="Slug do rascunho (sem data nem extensão)")
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=POSTS_DIR,
        help=f"Diretório de posts (padrão: {POSTS_DIR})",
    )
    args = parser.parse_args(argv)

    try:
        path = publish_post(args.slug, posts_dir=args.posts_dir)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(f"Post publicado: {path}")
    print("Próximos passos:")
    print(f"  git add {path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path}")
    print(f"  git commit -m \"Publicar post: {args.slug}\"")
    print("  git push")
    return 0


if __name__ == "__main__":
    sys.exit(main())
