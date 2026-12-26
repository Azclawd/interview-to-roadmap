#!/usr/bin/env python3
"""Turn messy interview files into an index of every quotable statement.

  python3 build_quote_index.py work/redacted --out work/quote-index.json \
      --topics work/topics.json --overrides work/overrides.json

Reads: "Name: text", "[00:12] Name: text", name-on-its-own-line exports (Otter
style), WebVTT and SRT, Q:/A:, and rough notes. In notes only text inside
quotation marks is quotable; the rest is the researcher's paraphrase.

Each sentence gets an ID (S1-Q014), a speaker role, an evidence type and a
strength. The type is a first pass by rule. Read the index and correct mistakes in
overrides.json: {"S1-Q014": {"type": "opinion", "reason": "..."}}. Upgrades from
weak to strong are allowed, but the QA gate prints every one of them.
"""
import argparse
import re
from pathlib import Path

from common import ALL_TYPES, STRONG, die, load_json, natural_key, save_json, strength

TEXT_SUFFIXES = {".txt", ".md", ".vtt", ".srt", ".text"}
INTERVIEWER_LABELS = {"interviewer", "int", "q", "question", "moderator", "researcher", "host", "me"}
PARTICIPANT_LABELS = {"participant", "p", "a", "answer", "respondent", "customer", "user", "interviewee", "guest"}
HEADER_KEYS = {"participant", "company", "segment", "role", "date", "format", "interviewer", "consent", "title",
               "source", "notes by"}

STAMP = r"(?:[\[(]?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?[\])]?)"
NAME = r"[A-Z][\w'’.-]*(?: [A-Z][\w'’.-]*){0,2}|\[(?:PERSON|COMPANY)_\d+\]|Speaker \d+|[QAP]"
LABELLED = re.compile(rf"^\s*(?:[-*]\s*)?{STAMP}?\s*(?:[-–]\s*)?\**({NAME})\**\s*(?:\([^)]*\))?\s*:\**\s*(.*)$")
OTTER = re.compile(rf"^\s*({NAME})\s+{STAMP}\s*$")
VTT_VOICE = re.compile(r"^<v ([^>]+)>(.*?)(?:</v>)?$")
CUE_TIME = re.compile(r"^\s*(?:\d{2}:)?\d{2}:\d{2}[.,]\d{3}\s+-->\s+")

TYPE_RULES = [
    ("commitment", r"\b(?:I'll|I will|we'll|we will|let me|happy to) (?:introduce|intro|send you|pay|sign|pre-?order|put down|"
                   r"share|forward|book)\b|\b(?:put (?:me|us) down for|here's my card|take my deposit|you can have my|"
                   r"(?:I've|we've) (?:booked|signed|paid) (?:a|the) (?:deposit|pilot|trial))\b"),
    ("compliment", r"\b(?:love (?:it|this|that|the idea|the look|what you)|great (?:idea|product|app|tool|stuff)|brilliant|"
                   r"fantastic|amazing|awesome|genius|game.?changer|(?:really|so|very) (?:cool|slick|clever|impressive)|"
                   r"looks (?:great|good|lovely|brilliant|amazing)|you guys are|well done|nice work)\b"),
    ("hypothetical", r"\b(?:(?:I|we|I'd|we'd|people|everyone|they)(?: would| might| could|)(?: definitely| probably| totally|"
                     r" absolutely| happily| easily|) (?:use it|use that|buy it|buy that|pay for|switch to|sign up)|"
                     r"(?:I'd|we'd|I would|we would|would) (?:definitely|probably|totally|absolutely|happily|easily|love|use|"
                     r"buy|pay|switch|sign|recommend)|I can see (?:myself|us)|if (?:you|it|there|we|I) (?:built|made|had|could|did|"
                     r"were|was)\b.*\b(?:would|'d)|(?:I'll|we'll) probably|(?:one day|someday|in future|going to start))\b"),
    ("solution-request", r"\b(?:you should (?:add|build|have|make)|can you (?:add|make|build)|could you (?:add|make|build)|"
                         r"(?:I|we) (?:want|need|wish) (?:a|an|it|there|you|the app|the)\b|it (?:should|needs to|needs a|needs an)|"
                         r"(?:^|, |and |please )add (?:an?|some) \w+ (?:button|portal|page|screen|report|view|option)|what (?:I|we) (?:want|need) is|just give me|put (?:a|an) .* (?:in|on) it|"
                         r"there should be|has to have|must have (?:a|an))\b"),
    ("loss", r"\b(?:lost|wrote off|written off|write off|never charged|never got paid|cost (?:me|us))\b.*(?:£|\$|€|\bgrand|"
             r"\bhundred|\bthousand|\bcharged|\bpaid)|(?:£|\$|€)\s?\d[\d,.]* (?:down the drain|gone|lost)"),
    ("spend", r"(?:£|\$|€)\s?\d[\d,.]*|\b(?:paid|pay|cost|costs|spend|spent|spending)\b.*\b(?:hours?|"
              r"minutes?|days?|evenings?|quid|grand|pounds|hundred|thousand|a month|a week)\b|\bhired (?:a|an|someone)\b"),
    ("workaround", r"\b(?:spreadsheet|whats\s?app|notebook|post-?it|sticky note|on paper|by hand|manually|back of (?:a|an|the)|"
                   r"so (?:now )?(?:I|we) (?:just|now|keep|end up)|(?:I|we) end up|my own (?:list|system|sheet)|screenshots?|"
                   r"carbon.?copy|duplicate book)\b"),
    ("past-behaviour", r"\b(?:(?:that|it|which) took|(?:I|we|he|she|they)'d already|last (?:week|month|year|time|night|summer|winter|spring|autumn|january|february|march|april|may|"
                       r"june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|"
                       r"saturday|sunday)|yesterday|ago|(?:I|we|he|she|they|it|who|and|then|just|never|nobody|one|customer|client|lads?) "
                       r"(?:\w+ly )?(?:went|got|had|rang|sent|did|didn't|was|were|wasn't|told|said|asked|forgot|missed|tried|"
                       r"cancelled|stopped|started|bought|used|lost|found|took|gave|made|left|sat|wrote|drove|ended|called|"
                       r"argued|refused|agreed|turned|worked|knew|came|kept|noticed|checked|looked|switched|moved|quoted|"
                       r"invoiced|fitted|swapped|opened|set|put|paid|spent|signed|added|binned|remembered))\b"),
    ("opinion", r"\b(?:I think|I feel|I reckon|I guess|probably|should|important|annoying|hate|like|prefer|best|worst|better|"
                r"worse|people|everyone|always|never|usually|normally|generally)\b"),
]
TYPE_RULES = [(name, re.compile(rule, re.I)) for name, rule in TYPE_RULES]

SHORT_FACT = re.compile(r"[£$€]\s?\d|\b(?:hours?|days?|weeks?|months?|evenings?)\b", re.I)

LEADING_QUESTION = re.compile(
    r"\bwould you\b|\bdo you think\b|\bhow likely\b|\bhow much would\b|\bwhat if\b|\bif we\b|\bimagine\b|"
    r"\b(?:don't|wouldn't|isn't|won't) (?:you|it|that)\b|\bdo you (?:like|love)\b|\bright\?\s*$", re.I)


def read_header(text):
    """Leading 'Key: value' lines (optionally between --- lines) and the body after them."""
    lines = text.splitlines()
    header, i = {}, 0
    if lines and lines[0].strip() == "WEBVTT":
        i = 1
    fenced = i < len(lines) and lines[i].strip() == "---"
    i += fenced
    while i < len(lines):
        line = lines[i].strip().lstrip("#").strip()
        match = re.match(r"^([A-Za-z ]+):\s*(.+)$", line)
        if fenced and lines[i].strip() == "---":
            i += 1
            break
        if match and match.group(1).strip().lower() in HEADER_KEYS:
            header[match.group(1).strip().lower()] = match.group(2).strip()
        elif match or (line and not fenced and not lines[i].lstrip().startswith("#") and not re.match(r"^NOTE\b", line)):
            break
        i += 1
    return header, "\n".join(lines[i:])


def detect_speakers(text):
    _, body = read_header(text)
    speakers = []
    for line in body.splitlines():
        match = LABELLED.match(line) or OTTER.match(line) or VTT_VOICE.match(line.strip())
        if match and match.group(1) not in speakers:
            speakers.append(match.group(1))
    return [s for s in speakers if s.lower() not in HEADER_KEYS]


def parse_turns(body):
    """[(speaker or None, text)]. None means unattributed notes."""
    turns, speaker = [], None
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or CUE_TIME.match(line) or re.fullmatch(r"\d+", stripped) or stripped == "WEBVTT":
            continue
        voice = VTT_VOICE.match(stripped)
        otter = OTTER.match(line)
        labelled = LABELLED.match(line)
        if voice:
            speaker = voice.group(1)
            turns.append([speaker, voice.group(2)])
        elif otter:
            speaker = otter.group(1)
            turns.append([speaker, ""])
        elif labelled:
            speaker = labelled.group(1)
            turns.append([speaker, labelled.group(2)])
        elif speaker is not None and turns:
            turns[-1][1] = f"{turns[-1][1]} {stripped}".strip()
        else:
            turns.append([None, stripped])
    merged = []
    for name, text in turns:
        if merged and name is not None and merged[-1][0] == name:
            merged[-1][1] = f"{merged[-1][1]} {text}".strip()
        elif text:
            merged.append([name, text])
    return merged


def roles_for(turns, header):
    """Which speakers are interviewers. Falls back to who asks the questions."""
    names = [n for n, _ in turns if n]
    roles, unsure = {}, []
    interviewer = header.get("interviewer", "").lower()
    for name in dict.fromkeys(names):
        low = name.lower()
        if low in INTERVIEWER_LABELS or (interviewer and low in interviewer):
            roles[name] = "interviewer"
        elif low in PARTICIPANT_LABELS or low == header.get("participant", "").lower():
            roles[name] = "participant"
        else:
            unsure.append(name)
    if unsure and "interviewer" not in roles.values() and len(unsure) > 1:
        def question_rate(name):
            texts = [t for n, t in turns if n == name]
            return sum(t.count("?") for t in texts) / max(1, len(texts))
        asker = max(unsure, key=question_rate)
        if question_rate(asker) > 0:
            roles[asker] = "interviewer"
    for name in unsure:
        roles.setdefault(name, "participant")
    return roles


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?…])[\"”']?\s+(?=[\"“'£$A-Z\[0-9])", text)
    return [p.strip() for p in parts if p.strip()]


def classify(sentence):
    for name, rule in TYPE_RULES:
        if rule.search(sentence):
            return name
    return "context"


def quotable(sentence, evidence_type):
    """Skip fragments and questions, but keep short facts ("Three hours.") and requests put as questions."""
    if sentence.endswith("?"):
        return evidence_type == "solution-request"
    words = len(sentence.split())
    return words >= 3 or (words == 2 and bool(SHORT_FACT.search(sentence)))


def topics_for(sentence, topics):
    low = sentence.lower()
    return [t for t, words in topics.items() if any(re.search(rf"\b{re.escape(w.lower())}", low) for w in words)]


def build(files, topics=None, overrides=None):
    topics, overrides = topics or {}, overrides or {}
    sources, quotes, skipped = [], [], 0
    for number, path in enumerate(files, 1):
        sid = f"S{number}"
        header, body = read_header(path.read_text(encoding="utf-8-sig"))
        turns = parse_turns(body)
        roles = roles_for(turns, header)
        is_notes = not any(role == "participant" for role in roles.values())
        flat = re.sub(r"\s+", " ", " ".join(t for _, t in turns))
        question, count = "", 0
        for name, text in turns:
            if roles.get(name) == "interviewer":
                question = text
                continue
            if name is None:
                units = [m.strip() for m in re.findall(r"[\"“]([^\"”]{8,})[\"”]", text)]
                skipped += 1 if not units else 0
            else:
                units = [text]
            for unit in units:
                for sentence in sentences(unit):
                    auto = classify(sentence)
                    if not quotable(sentence, auto):
                        continue
                    count += 1
                    qid = f"{sid}-Q{count:03d}"
                    led = bool(question and LEADING_QUESTION.search(question))
                    quotes.append({
                        "id": qid, "source": sid, "speaker": name or "participant (from notes)",
                        "role": "participant", "text": sentence, "topics": topics_for(sentence, topics),
                        "type": auto, "auto_type": auto, "strength": strength(auto), "after_leading_question": led,
                        "question": question[:240],
                    })
        sources.append({
            "id": sid, "file": path.name, "segment": header.get("segment", "not stated"),
            "role": header.get("role", "not stated"), "date": header.get("date", "not stated"),
            "format": "notes" if is_notes else "transcript", "quotes": count, "text": flat,
        })
        if count == 0:
            print(f"WARNING: {path.name} produced no quotable statements. Check its format.")

    known = {q["id"]: q for q in quotes}
    for qid, change in overrides.items():
        if qid not in known:
            die(f"overrides: {qid} is not in the index")
        if change.get("type") not in ALL_TYPES:
            die(f"overrides: {qid} has unknown type {change.get('type')!r}. Use one of {sorted(ALL_TYPES)}")
        if not change.get("reason"):
            die(f"overrides: {qid} needs a reason")
        quote = known[qid]
        quote.update(type=change["type"], strength=strength(change["type"]), override_reason=change["reason"],
                     upgraded=change["type"] in STRONG and quote["auto_type"] not in STRONG)
    return {"n_sources": len(sources), "sources": sources, "quotes": quotes, "paraphrased_lines_skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+", help="redacted files or folders")
    parser.add_argument("--out", required=True)
    parser.add_argument("--topics", help='JSON: {"topic": ["keyword", ...]}')
    parser.add_argument("--overrides", help="JSON of corrected evidence types, each with a reason")
    args = parser.parse_args()
    files = []
    for raw in map(Path, args.inputs):
        if not raw.exists():
            die(f"{raw} not found")
        files += [p for p in raw.iterdir() if p.suffix.lower() in TEXT_SUFFIXES] if raw.is_dir() else [raw]
    if not files:
        die("no .txt, .md, .vtt or .srt files found")
    index = build(sorted(files, key=lambda p: natural_key(p.name)),
                  load_json(args.topics) if args.topics else None,
                  load_json(args.overrides) if args.overrides else None)
    save_json(args.out, index)
    tally = {}
    for quote in index["quotes"]:
        tally[quote["strength"]] = tally.get(quote["strength"], 0) + 1
    print(f"Indexed {len(index['quotes'])} quotes from {index['n_sources']} interviews: "
          f"{tally.get('strong', 0)} strong, {tally.get('weak', 0)} weak, {tally.get('quarantined', 0)} quarantined.")


if __name__ == "__main__":
    main()
