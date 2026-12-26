"""Shared rules for interview-to-roadmap. Python standard library only.

Everything that decides what counts as evidence lives here, so the index
builder, the QA gate, the reports and the backlog export cannot disagree.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

STRONG = {"past-behaviour", "workaround", "spend", "loss", "commitment"}
WEAK = {"opinion", "context"}
QUARANTINED = {"compliment", "hypothetical", "solution-request"}
ALL_TYPES = STRONG | WEAK | QUARANTINED

RISKS = ("desirability", "usability", "feasibility", "viability")
HORIZONS = ("now", "next", "later")
CONFIDENCE = ("low", "medium", "high")
SMALL_N = 30  # below this, percentages about people are banned


def die(message, code=2):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(code)


def load_json(path):
    path = Path(path)
    if not path.exists():
        die(f"{path} not found")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"{path} is not valid JSON: {exc}")


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def fingerprint(*paths):
    """Short hash of file contents. Ties a verdict to the exact files it judged."""
    digest = hashlib.sha256()
    for path in paths:
        digest.update(Path(path).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:16]


def roadmap_stamp(synthesis):
    """Short hash of the roadmap and its tests. Ties the blind pass to the version it last saw."""
    text = json.dumps([synthesis.get("roadmap"), synthesis.get("tree"), synthesis.get("not_building")], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def index_stamp(index):
    """Short hash of quote IDs and words. Ties a synthesis to the numbering its citations were written against."""
    text = json.dumps([[q["id"], q["text"]] for q in index["quotes"]], ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def strength(evidence_type):
    if evidence_type in STRONG:
        return "strong"
    if evidence_type in QUARANTINED:
        return "quarantined"
    return "weak"


def quotes_by_id(index):
    return {q["id"]: q for q in index["quotes"]}


def sources_of(quote_ids, quotes, only_strong=False):
    """Distinct interviews behind a list of quote IDs."""
    found = set()
    for qid in quote_ids:
        quote = quotes.get(qid)
        if quote and (not only_strong or quote["strength"] == "strong"):
            found.add(quote["source"])
    return sorted(found, key=natural_key)


def natural_key(text):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", str(text))]


def confidence_ceiling(opportunity, quotes):
    """Highest confidence the evidence allows. The writer may claim less, never more.

    high   = strong evidence from 3+ interviews, and dissent under half of support
    medium = strong evidence from 2+ interviews
    low    = anything else
    """
    support = len(sources_of(opportunity.get("supporting", []), quotes, only_strong=True))
    dissent = len(sources_of(opportunity.get("contradicting", []), quotes))
    if support >= 3 and dissent * 2 < support:
        return "high"
    if support >= 2:
        return "medium"
    return "low"


def solution_shaped(statement):
    """Reason the statement reads as a feature rather than a need, or None."""
    text = statement.strip()
    first = re.match(
        r"(?i)^(add|build|create|integrate|automate|launch|implement|develop|provide|offer|"
        r"introduce|enable|support|ship|design|give (?:users|customers|them))\b", text)
    if first:
        return f'starts with the build verb "{first.group(1)}"'
    noun = re.search(
        r"(?i)\b(dashboards?|buttons?|integrations?|chatbots?|widgets?|plug-?ins?|api|push notifications?|"
        r"toggles?|features?|templates?|portals?|dark mode|calendar view|colou?r[- ]cod\w+|optimi[sz]er|"
        r"assistant|AI|machine learning|automation|mobile app|an app)\b", text)
    if noun:
        return f'names a solution ("{noun.group(1)}")'
    return None


BANNED_QUESTION_PATTERNS = [
    (r"^\W*would\b", "hypothetical: asks for a prediction, not a memory"),
    (r"\b(?:whether|if) (?:you|they|clients|customers) would\b", "hypothetical: asks for a prediction, not a memory"),
    (r"\bdo(?:es)? (?:you|they|clients|customers) (?:want|need)\b", "asks for a wish: ask what they did last time"),
    (r"^\W*(?:is|are) .*\b(?:problem|issue|pain|frustrating|annoying|important)\b", "easy to say yes to: ask what it cost them"),
    (r"\bwould you\b", "hypothetical: asks for a prediction, not a memory"),
    (r"\b(?:could|can) you see yourself\b", "hypothetical: asks for a prediction, not a memory"),
    (r"\bdo you think\b|\bany thoughts\b", "asks for an opinion"),
    (r"\bhow likely\b", "hypothetical: likelihood scores predict nothing"),
    (r"\b(?:don't|wouldn't|isn't|aren't|won't|doesn't) (?:you|it|that|this)\b", "leading: pushes for a yes"),
    (r"\bis (?:that|this|it) an? .*\b(?:problem|issue|pain)\b", "easy to say yes to: ask what it cost them"),
    (r"\bhow much would\b", "hypothetical price: ask what they pay today"),
    (r"\b(?:do|did) you (?:like|love)\b", "fishes for a compliment"),
    (r"\bwhat features?\b", "asks the customer to design the product"),
    (r"\bif we (?:built|made|had|added|could)\b", "pitches the idea"),
    (r"\bour (?:app|product|idea|solution|tool)\b", "pitches the idea"),
    (r"\b(?:usually|typically|generally|normally)\b", "invites a generality: ask about the last time"),
]


def lint_question(question):
    """Mom Test problems in one interview question."""
    return list(dict.fromkeys(why for pattern, why in BANNED_QUESTION_PATTERNS if re.search(pattern, question, re.I)))


PII_PATTERNS = [
    ("EMAIL", r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    ("URL", r"\bhttps?://[^\s)>\]]+|\bwww\.[^\s)>\]]+"),
    ("NI_NUMBER", r"\b[A-CEGHJ-PR-TW-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b"),
    ("SSN", r"\b\d{3}-\d{2}-\d{4}\b"),
    ("IBAN", r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}(?:\s?[A-Z0-9]{1,3})?\b"),
    ("CARD", r"\b\d(?:[ -]?\d){12,18}\b"),
    ("SORT_CODE", r"\b\d{2}-\d{2}-\d{2}\b"),
    ("PHONE", r"(?<![\w£$€.])(?:\+\d{1,3}[\s-]?)?(?:\(0?\d{2,5}\)|0\d{2,4}|\d{3})[\s.-]?\d{3,4}[\s.-]?\d{3,4}(?!\w)"),
    ("ADDRESS", r"\b(?:\d{1,4}[A-Za-z]?\s+)?(?:[A-Z][a-z]+\s+){1,3}(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Close|Drive|Way|"
                r"Court|Crescent|Terrace|Place|Gardens|Grove)\b"),
    ("POSTCODE", r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b"),
]


def luhn(number):
    digits = [int(d) for d in re.sub(r"\D", "", number)]
    if len(digits) < 13:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def find_pii(text):
    """[(kind, match)] for structured personal data. Names need a name list."""
    hits, taken = [], []
    for kind, pattern in PII_PATTERNS:
        for m in re.finditer(pattern, text):
            if kind == "CARD" and not luhn(m.group(0)):
                continue
            if any(m.start() < end and start < m.end() for start, end in taken):
                continue
            taken.append((m.start(), m.end()))
            hits.append((kind, m.group(0)))
    return hits


def walk_strings(node, path=""):
    """Every string in a nested structure, with its path."""
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from walk_strings(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk_strings(value, f"{path}[{i}]")


def extra_tests(synthesis, item):
    """Other tests that must pass before this item is built, listed by ID in `also_needs`."""
    known = {t.get("id"): t for s in synthesis.get("tree", {}).get("solutions", []) for t in s.get("tests", [])}
    return [(tid, known.get(tid)) for tid in item.get("also_needs", [])]


def thin_evidence(synthesis, quotes):
    """True when fewer than 2 interviews show the target need with strong evidence: learn first, do not build."""
    target = synthesis.get("tree", {}).get("target")
    opp = next((o for o in synthesis.get("opportunities", []) if o.get("id") == target), None)
    return bool(opp) and len(sources_of(opp.get("supporting", []), quotes, only_strong=True)) < 2


def item_test(synthesis, item):
    """The assumption test for a roadmap item: a tree test ID, or one written inline."""
    test = item.get("test")
    if isinstance(test, dict):
        return test
    for solution in synthesis.get("tree", {}).get("solutions", []):
        for candidate in solution.get("tests", []):
            if candidate.get("id") == test:
                return candidate
    return None
