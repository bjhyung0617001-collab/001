#!/usr/bin/env python3
"""Count hangul syllables (spaces excluded) per script file."""
import sys
import re
from pathlib import Path

HANGUL = re.compile(r"[\uac00-\ud7a3]")
BANNED = ["#", "**", "- ", "* ", "|", "해시태그", "챕터", "타임스탬프"]


def report(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    hangul = len(HANGUL.findall(text))
    nonspace = len("".join(text.split()))
    lines = [line for line in text.splitlines() if line.strip()]
    flags = [token for token in BANNED if token in text]
    print(
        f"{path.name}: hangul={hangul} nonspace={nonspace} "
        f"paragraphs={len(lines)} flags={flags or '-'}"
    )
    print(f"  first line: {lines[0][:70] if lines else '(empty)'}")


def main() -> None:
    targets = [Path(arg) for arg in sys.argv[1:]]
    if not targets:
        targets = sorted(Path("scripts/2026-08-22-npb").glob("*.md"))
    for target in targets:
        report(target)


if __name__ == "__main__":
    main()
