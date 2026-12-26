#!/usr/bin/env python3
"""Redact personal data from interview files before anything else reads them.

  python3 redact_pii.py transcripts/ --out work/redacted --names "Dana Whitlock,Halden Electrical"

Emails, phones, addresses, postcodes, URLs, cards, bank and ID numbers are found
by pattern. People and companies are found from --names, --names-file and the
speaker labels. Nothing can find every name, so the script lists capitalised words it left
in place: read that list before sharing anything.

Money, dates and durations stay, because they are evidence.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from build_quote_index import detect_speakers, generic_label, read_header
from common import die, find_pii, load_json, natural_key, save_json, save_text

TEXT_SUFFIXES = {".txt", ".md", ".vtt", ".srt", ".text"}
COMMON_WORDS = set("""
I I'm I'd I'll I've A An And Are As At But By Did Do Does For From Had Has Have He Her His How If In Is It It's Its
Last My No Not Now Of Oh OK Okay On One Or Our She So Some That That's The Their Them Then There These They They're
This Those To Two Was We We'd We'll We're We've Well Were What When Where Which Who Why With Yeah Yes You Your
Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September
October November December Interviewer Participant Speaker Q WhatsApp Excel Google Word Gmail Outlook iPhone Android
VAT UK PDF SMS GPS Christmas Easter Instagram Facebook Zoom Teams Otter
Notes Note Transcript Call Interview Meeting Recording Audio Session
""".split())


def input_files(paths):
    files = []
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            files += [p for p in path.iterdir() if p.suffix.lower() in TEXT_SUFFIXES]
        elif path.exists():
            files.append(path)
        else:
            die(f"{path} not found")
    if not files:
        die("no .txt, .md, .vtt or .srt files found")
    return sorted(files, key=lambda p: natural_key(p.name))


class Redactor:
    def __init__(self, names):
        self.tokens = {}
        self.counts = {}
        self.names = []
        for name in names:
            self.add_name(name)

    def add_name(self, name, kind="PERSON"):
        name = name.strip()
        if len(name) < 2 or any(n == name for n, _ in self.names):
            return
        self.names.append((name, kind))
        self.names.sort(key=lambda pair: -len(pair[0]))

    def token(self, kind, value):
        key = (kind, re.sub(r"\s+", " ", value).lower())
        if key not in self.tokens:
            number = sum(1 for k, _ in self.tokens if k == kind) + 1
            self.tokens[key] = f"[{kind}_{number}]"
        self.counts[kind] = self.counts.get(kind, 0) + 1
        return self.tokens[key]

    def name_token(self, name, kind):
        # "Dana" and "Dana Whitlock" are the same person, so they share a token.
        for full, _ in self.names:
            if full != name and re.search(rf"\b{re.escape(name)}\b", full):
                return self.token(kind, full)
        return self.token(kind, name)

    def run(self, text):
        for kind, value in sorted(find_pii(text), key=lambda hit: -len(hit[1])):
            if value in text:
                text = text.replace(value, self.token(kind, value))
        for name, kind in self.names:
            pattern = rf"(?<!\[)\b(?:{re.escape(name)}|{re.escape(name.upper())})\b"
            if re.search(pattern, text):
                text = re.sub(pattern, lambda m: self.name_token(name, kind), text)
        return text


def names_in_filename(path, text):
    """Words in a file name that also appear capitalised in the text: often the customer's name."""
    words = re.findall(r"[A-Za-z]{3,}", path.stem)
    return [w.capitalize() for w in words if re.search(rf"\b(?:{w.capitalize()}|{w.upper()})\b", text)
            and w.capitalize() not in COMMON_WORDS]


def clean_filename(path, redactor):
    """File names travel with the work, so they must not carry a name either."""
    stem = path.stem
    for name, kind in redactor.names:
        if re.search(rf"(?<![A-Za-z]){re.escape(name)}(?![A-Za-z])", stem, re.I):
            stem = re.sub(rf"(?<![A-Za-z]){re.escape(name)}(?![A-Za-z])", redactor.name_token(name, kind).strip("[]"), stem, flags=re.I)
    return stem + path.suffix


def leftovers(text):
    """Capitalised words mid-sentence that may still be names."""
    text = re.sub(r"\[[A-Z_]+_\d+\]", " ", text)
    found = {}
    for m in re.finditer(r"(?<=[a-z,;] )([A-Z][a-z]+\b(?:\s[A-Z][a-z]+)*)", text):
        if not set(m.group(1).split()) <= COMMON_WORDS:
            found[m.group(1)] = found.get(m.group(1), 0) + 1
    return found


def redact(files, out_dir, names, keep_map=False):
    raw = {path: path.read_text(encoding="utf-8-sig") for path in files}
    redactor = Redactor([])
    for name in names:
        redactor.add_name(name)
        first = name.split()
        if len(first) == 2 and first[0][0].isupper():
            redactor.add_name(first[0])
    for text in raw.values():
        header, _ = read_header(text)
        if header.get("company"):
            redactor.add_name(header["company"], "COMPANY")
        for key in ("participant", "interviewer"):
            if header.get(key):
                redactor.add_name(header[key])
                redactor.add_name(header[key].split()[0])
        for speaker in detect_speakers(text):
            if not generic_label(speaker):
                redactor.add_name(speaker)
                redactor.add_name(speaker.split()[0])

    out_dir = Path(out_dir)
    renamed = {}
    remaining, report = {}, {"files": [], "replaced": {}, "check_by_eye": {}}
    for path, text in raw.items():
        clean = redactor.run(text)
        file_name = clean_filename(path, redactor)
        while file_name in report["files"]:
            file_name = f"{Path(file_name).stem}-2{path.suffix}"
        save_text(out_dir / file_name, clean)
        report["files"].append(file_name)
        if file_name != path.name:
            renamed[path.name] = file_name
        for word in names_in_filename(path, clean):
            remaining[word] = remaining.get(word, 0) + 1
        for word, count in leftovers(clean).items():
            remaining[word] = remaining.get(word, 0) + count
        still = find_pii(clean)
        if still:
            die(f"{path.name}: redaction left {still[0][0]} data behind", 1)
    report["replaced"] = redactor.counts
    report["check_by_eye"] = dict(sorted(remaining.items(), key=lambda kv: -kv[1]))
    save_json(out_dir / "redaction-report.json", report)
    if keep_map:
        save_json(out_dir / "pii-map.private.json",
                  {token: value for (_, value), token in redactor.tokens.items()})
    return report, renamed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+", help="files or folders")
    parser.add_argument("--out", required=True)
    parser.add_argument("--names", default="", help="comma-separated people and companies")
    parser.add_argument("--names-file", help="one name per line")
    parser.add_argument("--profile", help="also redact the names listed in the research profile")
    parser.add_argument("--keep-map", action="store_true",
                        help="also write the token-to-name map. It is personal data: never commit or share it")
    args = parser.parse_args()
    names = [n for n in args.names.split(",") if n.strip()]
    if args.names_file:
        names += [n for n in Path(args.names_file).read_text(encoding="utf-8").splitlines() if n.strip()]
    if args.profile:
        names += load_json(args.profile).get("privacy", {}).get("names_to_redact", [])
    report, renamed = redact(input_files(args.inputs), args.out, names, args.keep_map)
    replaced = ", ".join(f"{v} {k}" for k, v in sorted(report["replaced"].items())) or "nothing"
    print(f"Redacted {len(report['files'])} files. Replaced: {replaced}.")
    for old, new in renamed.items():  # shown once and not saved, because it says who is who
        print(f"  {old} is now {new}")
    if report["check_by_eye"]:
        print("Check by eye (may be names): " + ", ".join(list(report["check_by_eye"])[:25]))


if __name__ == "__main__":
    main()
