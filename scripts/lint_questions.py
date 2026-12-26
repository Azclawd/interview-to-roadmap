#!/usr/bin/env python3
"""Check an interview guide for questions that produce bad evidence.

  python3 lint_questions.py guide.md

Reads every question, and every prompt that starts "Tell me", "Walk me", "Show me", "Describe" or "Talk me".
Skips sections whose heading says they are not for the interview, such as "Do not ask", "Recruiting" or
"Consent". Exit code 1 if any question fails.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from common import die, lint_question

PROMPT = re.compile(r"[^.?!]*\?|\b(?:Tell|Walk|Show|Talk) me\b[^.?!]*[.?!]?|\bDescribe\b[^.?!]*[.?!]?", re.I)
NOT_INTERVIEW = re.compile(r"\b(?:do not ask|don't ask|avoid|banned|recruit\w*|outreach|messages?|invitations?|consent)\b", re.I)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        raise SystemExit(0 if len(sys.argv) == 2 else 2)
    path = Path(sys.argv[1])
    if not path.exists():
        die(f"{path} not found")
    checked = failed = 0
    skipping = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            skipping = bool(NOT_INTERVIEW.search(line))
        if skipping:
            continue
        for question in PROMPT.findall(line):
            checked += 1
            problems = lint_question(question)
            if problems:
                failed += 1
                print(f"line {number}: {question.strip()}\n    {'; '.join(problems)}")
    print(f"{checked} questions checked, {failed} failed.")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
