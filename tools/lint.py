#!/usr/bin/env python3
"""Check that KBO scripts match the house wrapper and 본 대본 speech rules."""
import re
import sys

WRAPPER = [
    re.compile(r"^# .+ 10분 대본 — .+ vs .+ \(재작성 완성본\)$"),
    re.compile(r"^- 제목: .+$"),
    re.compile(r"^- 길이: 약 10분$"),
    re.compile(r"^- 경기: 2026년 8월 21일 오후 7시, .+$"),
    re.compile(r"^- 선발: .+$"),
]
LATIN = re.compile(r"[A-Za-z]")
BANNED_LINE = re.compile(r"^\s*(#|-\s|\*|\d+\.\s|\||>|\[)|\*\*|\d+:\d\d|\(.*\)")


def sections(text: str) -> dict:
    body = text.split("## 본 대본", 1)[1].split("\n---", 1)[0]
    chapters = text.split("## 챕터", 1)[1].split("\n---", 1)[0]
    desc = text.split("## 설명란", 1)[1].split("## 챕터", 1)[0]
    return {"body": body, "chapters": chapters, "desc": desc}


def main() -> None:
    failed = False
    for path in sys.argv[1:]:
        problems = []
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        head = [line for line in text.split("\n## 설명란")[0].split("\n") if line.strip()]
        for pattern, line in zip(WRAPPER, head):
            if not pattern.match(line):
                problems.append(f"wrapper line does not match: {line!r}")
        if len(head) != len(WRAPPER):
            problems.append(f"expected {len(WRAPPER)} header lines, found {len(head)}")

        part = sections(text)
        for line in part["body"].strip().split("\n"):
            if not line.strip():
                continue
            if BANNED_LINE.search(line):
                problems.append(f"banned markup in 본 대본: {line[:40]!r}")
            if LATIN.search(line):
                problems.append(f"latin letters in 본 대본: {line[:40]!r}")

        chapters = [line for line in part["chapters"].strip().split("\n") if line.strip()]
        if not 8 <= len(chapters) <= 9:
            problems.append(f"expected 8-9 chapters, found {len(chapters)}")
        for line in chapters:
            if not re.match(r"^\d+:\d\d \S", line):
                problems.append(f"chapter line malformed: {line!r}")

        desc = [line for line in part["desc"].strip().split("\n") if line.strip()]
        if len(desc) != 4:
            problems.append(f"expected 3 summary lines + 1 hashtag line, found {len(desc)}")
        elif not desc[-1].startswith("#"):
            problems.append("last 설명란 line is not the hashtag line")

        if "## 업로드 전 확인" not in text:
            problems.append("missing 업로드 전 확인 section")

        status = "FAIL" if problems else "ok"
        print(f"{path}: {status}")
        for problem in problems:
            print(f"    {problem}")
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
