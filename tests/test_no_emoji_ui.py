"""Regressão: as superfícies da UI não devem conter emojis.

Cobre o orquestrador e todas as views (inclui theme e components). Posts em
Markdown e scripts fora da varredura: conteúdo é autoral e a vitrine estática
é um artefato separado. Setas tipográficas (U+2190-U+21FF) e © ficam de fora
deste teste por serem caracteres tipográficos permitidos.
"""

from __future__ import annotations

import re

from core.config import PROJECT_ROOT

EMOJI_RE = re.compile(
    r"["
    r"\U0001F000-\U0001FAFF"
    r"\U00002600-\U000027BF"
    r"\U00002B00-\U00002BFF"
    r"\U0000FE00-\U0000FE0F"
    r"\U0001F1E6-\U0001F1FF"
    r"]"
)


def _ui_sources() -> list:
    sources = [PROJECT_ROOT / "streamlitApp.py"]
    sources.extend(sorted((PROJECT_ROOT / "views").glob("*.py")))
    return sources


def test_ui_sources_are_free_of_emoji():
    offenders: list[str] = []
    for path in _ui_sources():
        text = path.read_text(encoding="utf-8")
        for match in EMOJI_RE.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            offenders.append(f"{path.relative_to(PROJECT_ROOT)}:{line}")
    assert not offenders, "Emoji encontrado nas superfícies da UI: " + ", ".join(offenders)