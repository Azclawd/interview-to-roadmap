#!/usr/bin/env python3
"""Check an interview guide for questions that produce bad evidence.

  python3 lint_questions.py guide.md

Reads every line that contains a question mark. Exit code 1 if any fails.
"""
import re
import sys
from pathlib import Path

from common import die, lint_question


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        raise SystemExit(0 if len(sys.argv) == 2 else 2)
    path = Path(sys.argv[1])
    if not path.exists():
        die(f"{path} not found")
    checked = failed = 0
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for question in re.findall(r"[^.?!]*\?", line):
            checked += 1
            problems = lint_question(question)
            if problems:
                failed += 1
                print(f"line {number}: {question.strip()}\n    {'; '.join(problems)}")
    print(f"{checked} questions checked, {failed} failed.")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
