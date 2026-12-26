#!/usr/bin/env python3
"""Turn a passed roadmap into files that Jira, Trello and other backlog tools import.

  python3 export_backlog.py --index work/quote-index.json --synthesis work/synthesis.json \
      --qa work/qa-report.json --profile .interview-to-roadmap/profile.json --out backlog/

Open backlog/backlog.html, pick a tool, download its file, follow three steps.

Each roadmap item becomes an epic. Its test becomes the first ticket. Now builds also get
their stories, labelled blocked-by-test until the test passes. On a "learn first" HOLD only the
research is exported. Exports are refused on any other HOLD, or when the synthesis changed after the verdict. --draft exports anyway and marks every title.
"""
import argparse
import csv
import html
import io
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from common import (die, extra_tests, find_pii, fingerprint, item_test, load_json, quotes_by_id, save_json, save_text, sources_of)

PRIORITY = {"now": "High", "next": "Medium", "later": "Low"}
AZURE_TYPES = {"agile": ("Epic", "User Story", "Task"), "scrum": ("Epic", "Product Backlog Item", "Product Backlog Item"),
               "basic": ("Epic", "Issue", "Issue"), "cmmi": ("Epic", "Requirement", "Requirement")}
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "backlog-template.html"


# ---- one neutral backlog -------------------------------------------------
def build_items(syn, index, verbatim, draft, learn_only=False):
    quotes, n = quotes_by_id(index), index["n_sources"]
    opps = {o["id"]: o for o in syn["opportunities"]}
    prefix = "[DRAFT, NOT VALIDATED] " if draft else ""
    items = []

    def add(**item):
        item["number"] = len(items) + 1
        item["title"] = prefix + item["title"]
        items.append(item)
        return item

    def evidence(ids):
        strong = len(sources_of(ids, quotes, True))
        rows = [f'"{quotes[q]["text"]}" ({q})' for q in ids] if verbatim else [f"Quote IDs: {', '.join(ids)}"]
        return (f"Evidence (strong from {strong} of {n} interviews)", rows)

    def who(ids):
        people = {s["id"]: s for s in index["sources"]}
        return ("Who said it", [f"{sid}: {people[sid]['role']}, {people[sid]['segment']}".replace("not stated, ", "").replace(
            ", not stated", "").replace("not stated", "interview " + sid[1:]) for sid in sources_of(ids, quotes)])

    for horizon in ("now", "next", "later"):
        for road in (r for r in syn["roadmap"] if r["horizon"] == horizon):
            if learn_only and road["kind"] != "learn":
                continue
            opp, test = opps[road["opportunity"]], item_test(syn, road)
            tags = [horizon, opp["id"].lower(), f"evidence-{opp['confidence']}"]
            epic = add(key=road["id"], kind="epic", parent=None, horizon=horizon, title=road["title"],
                       labels=tags, effort=road["effort"], evidence=road["evidence"], sections=[
                           ("Customer need", [opp["statement"]]),
                           ("Expected outcome", [road["expected_outcome"]]),
                           ("Riskiest assumption", [road["riskiest_assumption"]]),
                           evidence(road["evidence"]), who(road["evidence"])])
            add(key=f"{road['id']}-T", kind="test", parent=epic["key"], horizon=horizon,
                title=f"Test first: {test.get('short', test['assumption'])}", labels=tags + ["discovery"], effort="S",
                evidence=road["evidence"], sections=[
                    ("Assumption", [test["assumption"]]), ("Test", [test["test"]]),
                    ("Pass", [test["pass"]]), ("Stop if", [test["kill"]]),
                    ("Done when", ["The result is written on this ticket",
                                   "The epic is marked go or stop"])])
            blockers = [f"{road['id']}-T"]
            for tid, extra in extra_tests(syn, road):
                blockers.append(f"{road['id']}-{tid}")
                add(key=blockers[-1], kind="test", parent=epic["key"], horizon=horizon,
                    title=f"Also test: {extra.get('short', extra['assumption'])}", labels=tags + ["discovery"], effort="S",
                    evidence=road["evidence"], sections=[
                        ("Assumption", [extra["assumption"]]), ("Test", [extra["test"]]), ("Pass", [extra["pass"]]),
                        ("Stop if", [extra["kill"]]), ("Done when", ["The result is written on this ticket"])])
            for i, story in enumerate(road.get("stories", []), 1):
                add(key=f"{road['id']}-S{i}", kind="story", parent=epic["key"], horizon=horizon, title=story["title"],
                    labels=tags + ["delivery", "blocked-by-test"], effort=story.get("effort", road["effort"]),
                    evidence=story["quotes"], sections=[
                        ("Story", [f"As {story['as']}, I want {story['want']}, so that {story['so']}."]),
                        ("Acceptance criteria", story["acceptance"]),
                        ("Blocked by", [f"{' and '.join(blockers)}. Do not start until "
                                        f"{'that test passes' if len(blockers) == 1 else 'they all pass'}."]),
                        evidence(story["quotes"])])
    return items


# ---- text formats --------------------------------------------------------
def as_markdown(item):
    return "\n\n".join(f"**{h}**\n" + "\n".join(f"- {r}" for r in rows) for h, rows in item["sections"]) + f"\n\nRef: {item['key']}"


def as_jira(item):
    return "\n\n".join(f"*{h}*\n" + "\n".join(f"* {r}" for r in rows) for h, rows in item["sections"]) + f"\n\nRef: {item['key']}"


def as_plain(item):
    return "\n\n".join(f"{h}:\n" + "\n".join(f"• {r}" for r in rows) for h, rows in item["sections"]) + f"\n\nRef: {item['key']}"


def as_html(item):
    return "".join(f"<p><strong>{html.escape(h)}</strong></p><ul>" + "".join(f"<li>{html.escape(r)}</li>" for r in rows) + "</ul>"
                   for h, rows in item["sections"]) + f"<p>Ref: {item['key']}</p>"


def cell(value):
    """Stop spreadsheets from running a cell as a formula."""
    text = str(value)
    return "'" + text if re.match(r"^[=+\-@\t\r]", text) else text


def to_csv(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows([[cell(v) for v in row] for row in rows])
    return out.getvalue()


def label_columns(items, extra=lambda item: []):
    width = max(len(i["labels"] + extra(i)) for i in items)
    return width, lambda i: (i["labels"] + extra(i) + [""] * width)[:width]


def make_files(items, azure_process):
    number = {i["key"]: i["number"] for i in items}
    title = {i["key"]: i["title"] for i in items}
    kinds = {"epic": "Epic", "story": "Story", "test": "Task"}
    epics = {i["key"]: dict(i["sections"]) for i in items if i["kind"] == "epic"}

    def part_of(item):
        """For tools without epics: carry the epic's need and outcome on every ticket."""
        epic = epics[item["parent"]]
        return (f"**Part of:** {title[item['parent']]}\n**Customer need:** {epic['Customer need'][0]}\n"
                f"**Expected outcome:** {epic['Expected outcome'][0]}\n\n")
    files = {}

    width, labels = label_columns(items)
    files["jira.csv"] = to_csv(
        ["Work item ID", "Work type", "Parent", "Summary", "Description", "Priority"] + ["Labels"] * width,
        [[i["number"], kinds[i["kind"]], number.get(i["parent"], ""), i["title"], as_jira(i), PRIORITY[i["horizon"]]]
         + labels(i) for i in items])

    children = [i for i in items if i["kind"] != "epic"]

    def epic_label(item):
        return [f"epic-{item['parent'].lower()}"]
    width, labels = label_columns(children, epic_label)
    files["jira-without-admin.csv"] = to_csv(
        ["Summary", "Work type", "Description", "Priority"] + ["Labels"] * width,
        [[i["title"], kinds[i["kind"]], f"*Epic:* {title[i['parent']]}\n\n{as_jira(i)}", PRIORITY[i["horizon"]]] + labels(i)
         for i in children])

    # Trello has no epics, so the epic travels as a label and in the description.
    files["trello.csv"] = to_csv(
        ["List", "Card Name", "Card Description", "Labels"],
        [[i["horizon"].capitalize(), i["title"], f"{part_of(i)}{as_markdown(i)}",
          ", ".join(i["labels"] + epic_label(i))] for i in children])

    files["linear.csv"] = to_csv(
        ["Title", "Description", "Priority", "Status", "Assignee", "Labels"],
        [[i["title"], f"{part_of(i)}{as_markdown(i)}", PRIORITY[i["horizon"]], "Backlog", "",
          ", ".join(i["labels"] + epic_label(i))] for i in children])

    epic, story, task = AZURE_TYPES[azure_process]
    azure_kind = {"epic": epic, "story": story, "test": task}
    files["azure-devops.csv"] = to_csv(
        ["ID", "Work Item Type", "Title 1", "Title 2", "Priority", "Tags", "Description"],
        [["", azure_kind[i["kind"]], i["title"] if i["kind"] == "epic" else "", "" if i["kind"] == "epic" else i["title"],
          {"High": 1, "Medium": 2, "Low": 3}[PRIORITY[i["horizon"]]], "; ".join(i["labels"]), as_html(i)] for i in items])

    # Asana: a subtask that also names a section is imported as a parent, so subtasks leave it empty.
    files["asana.csv"] = to_csv(
        ["Task Name", "Description", "Section", "Assignee", "Collaborators", "Start Date", "Due Date", "Type", "Dependents",
         "Priority", "Labels", "Parent Task"],
        [[i["title"], as_plain(i), i["horizon"].capitalize() if i["kind"] == "epic" else "", "", "", "", "", "Task", "",
          PRIORITY[i["horizon"]], ", ".join(i["labels"]), title.get(i["parent"], "")] for i in items])

    files["gitlab.csv"] = to_csv(
        ["title", "description"],
        [[i["title"], f"{part_of(i)}{as_markdown(i)}\n\n/label "
          + " ".join(f'~"{x}"' for x in i["labels"] + epic_label(i))] for i in children])

    files["any-tool.csv"] = to_csv(
        ["Name", "Type", "Horizon", "Status", "Priority", "Effort", "Epic", "Labels", "Evidence", "Description", "Ref"],
        [[i["title"], {"epic": "Epic", "story": "Story", "test": "Test"}[i["kind"]], i["horizon"].capitalize(), "Backlog",
          PRIORITY[i["horizon"]], i["effort"], title.get(i["parent"], ""), ", ".join(i["labels"]), ", ".join(i["evidence"]),
          as_plain(i), i["key"]] for i in items])
    return files


# ---- check what was written ---------------------------------------------
def verify(files, items):
    """Read every file back the way an importer would. Returns a list of problems."""
    problems = []
    children = [i for i in items if i["kind"] != "epic"]
    titles = {i["title"] for i in items}
    if len(titles) != len(items):
        problems.append("two tickets share a title, which breaks parent links in Asana")
    for name, text in files.items():
        rows = list(csv.reader(io.StringIO(text)))
        header, body = rows[0], rows[1:]
        expected = items if name in ("jira.csv", "azure-devops.csv", "asana.csv", "any-tool.csv") else children
        if len(body) != len(expected):
            problems.append(f"{name}: {len(body)} rows, expected {len(expected)}")
        if any(len(r) != len(header) for r in body):
            problems.append(f"{name}: a row has the wrong number of columns")
        if find_pii(text):
            problems.append(f"{name}: contains unredacted personal data")
        if name == "jira.csv":
            seen = set()
            for row in body:
                if row[2] and row[2] not in seen:
                    problems.append(f"{name}: row {row[0]} comes before its parent")
                if any(" " in label for label in row[6:]):
                    problems.append(f"{name}: row {row[0]} has a label with a space")
                seen.add(row[0])
        if name == "asana.csv":
            seen = set()
            for row in body:
                if row[-1] and (row[-1] not in seen or row[2]):
                    problems.append(f"{name}: subtask '{row[0]}' has no earlier parent, or names a section")
                seen.add(row[0])
        if name == "azure-devops.csv" and (body[0][2] == "" or any(bool(r[2]) == bool(r[3]) for r in body)):
            problems.append(f"{name}: hierarchy columns are wrong")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--index", required=True)
    parser.add_argument("--synthesis", required=True)
    parser.add_argument("--qa", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--out", required=True)
    parser.add_argument("--quotes", choices=("verbatim", "ids-only"), help="overrides the profile")
    parser.add_argument("--azure-process", choices=sorted(AZURE_TYPES), default="agile")
    parser.add_argument("--draft", action="store_true", help="export despite HOLD, with every title marked")
    args = parser.parse_args()

    index, syn, qa = load_json(args.index), load_json(args.synthesis), load_json(args.qa)
    profile = load_json(args.profile) if args.profile else {}
    current = qa["fingerprint"] == fingerprint(args.index, args.synthesis) and qa["stage"] == "all"
    if not args.draft:
        if not current:
            die("the verdict is missing or older than the synthesis. Run check_evidence.py --stage all again", 1)
        if qa["verdict"] != "SHIP" and not qa.get("learn_first"):
            die("the verdict is HOLD. Fix the errors, or use --draft to export tickets marked as not validated", 1)
    learn_only = current and bool(qa.get("learn_first"))
    draft = not learn_only and not (current and qa["verdict"] == "SHIP")
    mode = args.quotes or profile.get("privacy", {}).get("quotes_in_backlog", "ids-only")

    items = build_items(syn, index, mode == "verbatim", draft, learn_only)
    if not items:
        die("nothing to export: there are no research items in the roadmap", 1)
    files = make_files(items, args.azure_process)
    problems = verify(files, items)
    if problems:
        die("export check failed:\n  " + "\n  ".join(problems), 1)

    if mode != "verbatim":
        text = json.dumps([i["sections"] for i in items], ensure_ascii=False)
        leaked = [q["id"] for q in index["quotes"] if len(q["text"].split()) >= 5 and any(
            " ".join(q["text"].split()[k:k + 5]) in text for k in range(len(q["text"].split()) - 4))]
        if leaked:
            print(f"WARNING: tickets repeat customers' words ({', '.join(leaked)}), but the profile allows quote IDs only. "
                  "Reword the synthesis.")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8", newline="")
    data = {"project": syn["meta"]["project"], "fictional": bool(syn["meta"].get("fictional")),
            "verdict": "DRAFT" if draft else "HOLD, LEARN FIRST" if learn_only else qa["verdict"], "n": index["n_sources"], "fingerprint": qa["fingerprint"],
            "quotes": mode, "items": [{**i, "markdown": as_markdown(i)} for i in items],
            "not_building": syn["not_building"]}
    save_json(out / "backlog.json", data)
    payload = json.dumps({**data, "files": files}, ensure_ascii=False).replace("</", "<\\/")
    save_text(out / "backlog.html", TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/null", payload))
    kinds = [i["kind"] for i in items]
    print(f"Wrote {len(files)} import files and backlog.html to {out}: {kinds.count('epic')} epics, "
          f"{kinds.count('test')} tests, {kinds.count('story')} stories. Quotes: {mode}. All files read back cleanly.")


if __name__ == "__main__":
    main()
