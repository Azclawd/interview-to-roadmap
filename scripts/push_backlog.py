#!/usr/bin/env python3
"""Create the backlog directly in Trello or GitHub. Prints a preview unless you add --go.

  export TRELLO_KEY=... TRELLO_TOKEN=...
  python3 push_backlog.py trello --backlog backlog/backlog.json --board BOARD_ID
  python3 push_backlog.py github --backlog backlog/backlog.json --repo owner/name   # uses the gh CLI

Run it as often as you like: created tickets are recorded in pushed.json beside the backlog
and are not created twice.
"""
import argparse
import json
import os
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from common import die, load_json, save_json

TRELLO = "https://api.trello.com/1"


def trello(method, path, **fields):
    key, token = os.environ.get("TRELLO_KEY"), os.environ.get("TRELLO_TOKEN")
    if not key or not token:
        die("set TRELLO_KEY and TRELLO_TOKEN first (trello.com/power-ups/admin)")
    # The credentials go in a header, so they never appear in a URL or a log.
    request = urllib.request.Request(
        f"{TRELLO}/{path}", method=method, data=urllib.parse.urlencode(fields).encode() if method == "POST" else None,
        headers={"Authorization": f'OAuth oauth_consumer_key="{key}", oauth_token="{token}"'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        die(f"Trello refused {method} {path.split('?')[0]}: {exc.code} {exc.read().decode(errors='replace')[:200]}", 1)
    except urllib.error.URLError as exc:
        die(f"could not reach Trello: {exc.reason}", 1)


def push_trello(tickets, board, done, record):
    lists = {x["name"].lower(): x["id"] for x in trello("GET", f"boards/{board}/lists")}
    labels = {x["name"]: x["id"] for x in trello("GET", f"boards/{board}/labels?limit=1000") if x["name"]}
    for name in ("Later", "Next", "Now"):
        if name.lower() not in lists:
            lists[name.lower()] = trello("POST", "lists", name=name, idBoard=board, pos="top")["id"]
    for ticket in tickets:
        if ticket["key"] in done:
            continue
        for label in ticket["all_labels"]:
            if label not in labels:
                labels[label] = trello("POST", "labels", name=label, color="", idBoard=board)["id"]
        card = trello("POST", "cards", idList=lists[ticket["horizon"]], name=ticket["title"], desc=ticket["body"],
                      idLabels=",".join(labels[x] for x in ticket["all_labels"]), pos="bottom")
        record(ticket, card["shortUrl"])


def push_github(tickets, repo, done, record):
    def gh(*args):
        try:
            result = subprocess.run(["gh", *args], capture_output=True, text=True)
        except FileNotFoundError:
            die("the GitHub CLI is not installed (cli.github.com)")
        if result.returncode:
            die(f"gh {args[0]} {args[1]} failed: {result.stderr.strip()}", 1)
        return result.stdout.strip()
    for label in sorted({x for t in tickets if t["key"] not in done for x in t["all_labels"]}):
        gh("label", "create", label, "--repo", repo, "--force")
    for ticket in tickets:
        if ticket["key"] not in done:
            labels = [part for x in ticket["all_labels"] for part in ("--label", x)]
            record(ticket, gh("issue", "create", "--repo", repo, "--title", ticket["title"], "--body", ticket["body"], *labels))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tool", choices=("trello", "github"))
    parser.add_argument("--backlog", required=True)
    parser.add_argument("--board", help="Trello board ID, from the board's address")
    parser.add_argument("--repo", help="GitHub owner/name")
    parser.add_argument("--go", action="store_true", help="really create the tickets")
    args = parser.parse_args()
    place = args.board if args.tool == "trello" else args.repo
    if not place:
        parser.error("trello needs --board, github needs --repo")

    data = load_json(args.backlog)
    titles = {i["key"]: i["title"] for i in data["items"]}
    tickets = [{**i, "all_labels": i["labels"] + [f"epic-{i['parent'].lower()}"],
                "body": f"**Part of:** {titles[i['parent']]}\n\n{i['markdown']}"}
               for i in data["items"] if i["kind"] != "epic"]
    ledger_path = Path(args.backlog).parent / "pushed.json"
    ledger = load_json(ledger_path) if ledger_path.exists() else {}
    done = ledger.setdefault(f"{args.tool}:{place}", {})

    todo = [t for t in tickets if t["key"] not in done]
    print(f"{data['project']} (verdict {data['verdict']}): {len(todo)} to create in {args.tool} {place}, {len(done)} already there.")
    for ticket in todo:
        print(f"  [{ticket['horizon']}] {ticket['title']}")
    if not args.go:
        print("Preview only. Add --go to create them.")
        return

    def record(ticket, url):
        done[ticket["key"]] = url
        save_json(ledger_path, ledger)
        print(f"  created {ticket['key']}: {url}")
    (push_trello if args.tool == "trello" else push_github)(tickets, place, done, record)


if __name__ == "__main__":
    main()
