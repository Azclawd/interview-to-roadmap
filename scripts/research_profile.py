#!/usr/bin/env python3
"""Onboarding profile: say whether onboarding is needed, save answers, report gaps.

  python3 research_profile.py status                 # NEEDS_ONBOARDING or READY, plus what is known
  python3 research_profile.py save answers.json      # merge answers, fill defaults, write both files
  python3 research_profile.py set outcome.target "under 2 a month"

Files go to .interview-to-roadmap/ in the project (override with --dir), never into the
skill's own folder, so each project keeps its own profile.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from common import load_json, save_json, save_text

DEFAULTS = {
    "product": {"name": "", "description": "", "stage": "pre-launch"},
    "decision": "",
    "decide_by": "not set",
    "outcome": {"metric": "", "baseline": "unknown", "target": "not set"},
    "segment": "",
    "evidence_held": [],
    "interviews": {"count": 0, "source": "unknown", "format": "unknown"},
    "privacy": {"redact_names": True, "redact_companies": True, "quotes_in_backlog": "ids-only",
                "consent": "not confirmed", "names_to_redact": []},
    "capacity": {"team": "unknown", "timeframe": "one quarter"},
    "beliefs": [],
    "backlog": {"tool": "not chosen", "item_types": "epic-story"},
}
REQUIRED = {"product.name": "what the product is", "decision": "the decision this research must inform",
            "outcome.metric": "the number that should move", "segment": "who the target customer is"}


def merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        elif value not in (None, ""):
            base[key] = value
    return base


def get(data, dotted):
    for part in dotted.split("."):
        data = data.get(part, {}) if isinstance(data, dict) else {}
    return data


def normalise(profile):
    beliefs = []
    for i, belief in enumerate(profile.get("beliefs", []), 1):
        beliefs.append(belief if isinstance(belief, dict) else {"id": f"B{i}", "belief": belief})
    profile["beliefs"] = beliefs
    return profile


def paths(data, path=""):
    """Dotted names of everything the user actually answered."""
    found = []
    for key, value in data.items():
        here = f"{path}.{key}" if path else key
        found += paths(value, here) if isinstance(value, dict) else ([here] if value not in (None, "") else [])
    return found


def defaulted(profile, base=None, path=""):
    """Fields still at their default, so the skill can say which answers it assumed."""
    found = []
    for key, value in (base or DEFAULTS).items():
        here = f"{path}.{key}" if path else key
        if isinstance(value, dict):
            found += defaulted(profile, value, here)
        elif here not in profile.get("told", []) and get(profile, here) == value and value not in ("", 0, []):
            found.append(here)
    return found


def to_markdown(p):
    lines = [f"# Research profile: {p['product']['name'] or 'unnamed product'}", "",
             f"Updated {p['updated']}. Edit this by telling the skill what changed.", "",
             f"- **Product:** {p['product']['description'] or 'not given'} (stage: {p['product']['stage']})",
             f"- **Decision to inform:** {p['decision'] or 'not given'}. Decide by: {p['decide_by']}",
             f"- **Outcome metric:** {p['outcome']['metric'] or 'not given'}. Baseline: {p['outcome']['baseline']}. "
             f"Target: {p['outcome']['target']}",
             f"- **Target segment:** {p['segment'] or 'not given'}",
             f"- **Evidence held:** {', '.join(p['evidence_held']) or 'none yet'}",
             f"- **Interviews:** " + (f"{p['interviews']['count']}, {p['interviews']['format']}, from {p['interviews']['source']}"
                                     if p['interviews']['count'] else "none yet"),
             f"- **Privacy:** consent {p['privacy']['consent']}; quotes in backlog tools: {p['privacy']['quotes_in_backlog']}",
             f"- **Capacity:** {p['capacity']['team']}, {p['capacity']['timeframe']}",
             f"- **Backlog tool:** {p['backlog']['tool']}", "", "## What the team believes today", ""]
    lines += [f"- {b['id']}: {b['belief']}" for b in p["beliefs"]] or ["- None recorded, so the belief audit will be empty."]
    if p["assumed_defaults"]:
        lines += ["", "## Assumed, not told", ""] + [f"- {field}" for field in p["assumed_defaults"]]
    return "\n".join(lines)


def write(profile, folder):
    normalise(profile)
    profile["updated"] = date.today().isoformat()
    profile["assumed_defaults"] = defaulted(profile)
    save_json(folder / "profile.json", profile)
    save_text(folder / "profile.md", to_markdown(profile))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("status", "save", "set"))
    parser.add_argument("values", nargs="*")
    parser.add_argument("--dir", default=".interview-to-roadmap")
    args = parser.parse_args()
    folder = Path(args.dir)
    path = folder / "profile.json"
    current = load_json(path) if path.exists() else None

    if args.command == "status":
        if current is None:
            shared = [str(p) for p in (Path(".agents/product-marketing.md"), Path(".claude/product-marketing.md"),
                                       Path(".agents/product-marketing-context.md")) if p.exists()]
            print("NEEDS_ONBOARDING")
            print("Prefill from: " + (", ".join(shared) if shared else "nothing found, ask"))
            return
        gaps = [f"{field} ({why})" for field, why in REQUIRED.items() if not get(current, field)]
        print("READY" if not gaps else "READY_WITH_GAPS: " + "; ".join(gaps))
        print(to_markdown(current))
        return

    profile = merge(json.loads(json.dumps(DEFAULTS)), current or {})
    if args.command == "save":
        answers = load_json(args.values[0]) if args.values else parser.error("save needs a JSON file")
        merge(profile, answers)
        profile["told"] = sorted(set(profile.get("told", [])) | set(paths(answers)))
    else:
        if len(args.values) != 2:
            parser.error("set needs a field and a value")
        node, parts = profile, args.values[0].split(".")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        try:
            node[parts[-1]] = json.loads(args.values[1])
        except json.JSONDecodeError:
            node[parts[-1]] = args.values[1]
        profile["told"] = sorted(set(profile.get("told", [])) | {args.values[0]})
    write(profile, folder)
    gaps = [field for field in REQUIRED if not get(profile, field)]
    print(f"Saved {path}." + (f" Still missing: {', '.join(gaps)}." if gaps else " Complete."))


if __name__ == "__main__":
    main()
