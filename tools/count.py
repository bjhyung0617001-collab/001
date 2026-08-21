#!/usr/bin/env python3
"""Count hangul characters in the 본 대본 section of a KBO script file."""
import re
import sys

HANGUL = re.compile(r"[\uac00-\ud7a3\u3131-\u318e]")


def body(text: str) -> str:
    start = text.index("## 본 대본") + len("## 본 대본")
    end = text.index("\n---", start)
    return text[start:end]


def main() -> None:
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as handle:
            section = body(handle.read())
        hangul = len(HANGUL.findall(section))
        nonspace = len("".join(section.split()))
        paragraphs = [p for p in section.strip().split("\n") if p.strip()]
        longest = max(len(p) for p in paragraphs)
        print(
            f"{path}\n  한글 {hangul} / 공백제외 {nonspace} / "
            f"문단 {len(paragraphs)} / 최장문단 {longest}자"
        )


if __name__ == "__main__":
    main()
