#!/usr/bin/env python3
"""Count hangul in 본 대본. Target for 3-min Charon TTS: 1100-1250."""
import re
import sys
from pathlib import Path

HANGUL = re.compile(r"[\uac00-\ud7a3]")
LATIN = re.compile(r"[A-Za-z]")
BANNED_MARKUP = re.compile(r"^\s*(#|-\s|\*|\d+\.\s|\||>)|\*\*")


def body(text: str) -> str:
    start = text.index("## 본 대본") + len("## 본 대본")
    if "\n---" in text[start:]:
        return text[start : start + text[start:].index("\n---")]
    return text[start:]


def main() -> None:
    paths = [Path(p) for p in sys.argv[1:]]
    if not paths:
        paths = sorted(Path("scripts/baccarat-30days").glob("[0-9][0-9]-*.md"))
    failed = False
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if "## 본 대본" not in text:
            print(f"{path.name}: skip (no 본 대본)")
            continue
        section = body(text)
        hangul = len(HANGUL.findall(section))
        latin = LATIN.findall(section)
        problems = []
        if hangul < 1100 or hangul > 1250:
            problems.append(f"hangul {hangul} outside 1100-1250")
        if latin:
            problems.append(f"latin {''.join(sorted(set(latin)))}")
        for line in section.splitlines():
            if line.strip() and BANNED_MARKUP.search(line):
                problems.append(f"markup: {line[:40]!r}")
        status = "FAIL" if problems else "ok"
        if problems:
            failed = True
        print(f"{path.name}: hangul={hangul} {status}")
        for problem in problems:
            print(f"    {problem}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
