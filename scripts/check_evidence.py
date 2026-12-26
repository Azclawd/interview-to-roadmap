#!/usr/bin/env python3
"""The QA gate. Refuses any conclusion the interviews do not support.

  python3 check_evidence.py --index work/quote-index.json --synthesis work/synthesis.json \
      --profile .interview-to-roadmap/profile.json --blind work/blind-pass.json \
      --transcripts work/redacted --out work/qa-report.json

Run it after each stage with --stage index | opportunities | tree | roadmap, and at the end
with --stage all, the only stage that can return SHIP.

Exit codes: 0 = pass or SHIP, 1 = errors or HOLD, 2 = bad input.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from build_quote_index import parse_turns, read_header
from common import (CONFIDENCE, HORIZONS, RISKS, SMALL_N, confidence_ceiling, die, extra_tests, find_pii, fingerprint, index_stamp, item_test,
                    lint_question, load_json, natural_key, quotes_by_id, roadmap_stamp, save_json, solution_shaped, sources_of,
                    thin_evidence, walk_strings)

STAGES = ("index", "opportunities", "tree", "roadmap", "all")
PERCENT = re.compile(r"\d\s?%|\bper ?cent\b", re.I)
VAGUE_CROWD = re.compile(r"\b(?:most|the majority of|(?<!how )many|nearly all|almost all|a lot of) (?:users|customers|people|"
                         r"participants|interviewees|respondents|businesses|owners)\b", re.I)
PLACEHOLDER = re.compile(r"\b(?:TBD|TODO|TBC|lorem ipsum|xxx+)\b|\[(?:insert|your|add)[^\]]*\]", re.I)
PERCENT_ALLOWED = ("meta.outcome", "meta.capacity")


class Gate:
    def __init__(self, index, synthesis, profile, blind, transcripts):
        self.index, self.syn, self.profile, self.blind = index, synthesis, profile, blind
        self.transcripts = transcripts
        self.quotes = quotes_by_id(index)
        self.n = index["n_sources"]
        self.errors, self.warnings, self.passed, self.holds = [], [], [], []
        self.opps = {o.get("id"): o for o in synthesis.get("opportunities", [])}

    def error(self, code, where, message):
        self.errors.append({"check": code, "where": where, "message": message})

    def warn(self, code, where, message):
        self.warnings.append({"check": code, "where": where, "message": message})

    def run(self, checks, *functions):
        """Run functions, then record which of the named checks came out clean."""
        for function in functions:
            function()
        failed = {e["check"] for e in self.errors}
        self.passed += [{"check": code, "title": title} for code, title in checks.items() if code not in failed]

    def cite(self, code, where, quote_ids, need=True, allow_quarantined=False):
        """Quote IDs exist and can carry a claim. The heart of 'no quote, no claim'."""
        if not quote_ids:
            if need:
                self.error(code, where, "no quote cited, so the claim cannot stand")
            return
        for qid in quote_ids:
            quote = self.quotes.get(qid)
            if not quote:
                self.error(code, where, f"cites {qid}, which is not in the quote index")
            elif quote["strength"] == "quarantined" and not allow_quarantined:
                self.error(code, where, f"uses {qid} as support, but it is a {quote['type']} (quarantined)")

    # ---- index -----------------------------------------------------------
    def check_index(self):
        if not self.quotes:
            self.error("E01", "index", "the index has no quotes")
        if len(self.quotes) != len(self.index["quotes"]):
            self.error("E01", "index", "duplicate quote IDs")
        if self.syn and self.syn.get("meta", {}).get("index") != index_stamp(self.index):
            self.error("E01", "meta.index", "the synthesis was written against different quote numbering, so its citations may "
                                            f"point at the wrong quotes. Check them, then set meta.index to {index_stamp(self.index)}")
        for planted in self.index.get("planted_instructions", []):
            self.warn("W09", planted["source"], f"holds text aimed at an AI, which was not followed: \"{planted['text']}\"")
        for source in self.index["sources"]:
            if not source["quotes"]:
                self.error("E01", source["id"], f"{source['file']} gave no quotes, so this interview would be silently ignored. "
                                                f"Fix its speaker labels, or leave the file out and say so")
        originals = {s["id"]: s["text"] for s in self.index["sources"]}
        if self.transcripts:
            for source in self.index["sources"]:
                path = Path(self.transcripts) / source["file"]
                if not path.exists():
                    self.error("E01", source["id"], f"source file {source['file']} is missing")
                    continue
                header, body = read_header(path.read_text(encoding="utf-8-sig"))
                originals[source["id"]] = re.sub(r"\s+", " ", " ".join(t for _, t in parse_turns(body, header)))
        strong = {q["source"] for q in self.quotes.values() if q["strength"] == "strong"}
        if len(strong) < 2:
            self.warn("W07", "index", f"only {len(strong)} of {self.n} interviews hold strong evidence, so the most this can "
                                      "support is more research")
        for quote in self.quotes.values():
            if quote["text"] not in originals.get(quote["source"], ""):
                self.error("E01", quote["id"], "quote text is not in its source word for word")
            if quote.get("upgraded"):
                self.warn("W01", quote["id"], f"upgraded by hand from {quote['auto_type']} to {quote['type']}: "
                                              f"{quote['override_reason']}")

    def check_privacy(self):
        targets = [(f"index {q['id']}", q["text"]) for q in self.quotes.values()]
        targets += list(walk_strings(self.syn))
        for where, text in targets:
            for kind, _ in find_pii(text):
                self.error("E02", where, f"contains unredacted {kind} data")

    # ---- opportunities ---------------------------------------------------
    def check_jobs(self):
        if not self.syn.get("jobs"):
            self.error("E03", "jobs", "no jobs written")
        for job in self.syn.get("jobs", []):
            jid = job.get("id", "job ?")
            for part in ("struggling_moment", "workaround", "functional", "emotional", "social"):
                block = job.get(part)
                if not block:
                    self.error("E03", f"{jid}.{part}", 'missing. If no quote shows it, write {"not_evidenced": "why"}')
                elif not block.get("not_evidenced"):
                    self.cite("E03", f"{jid}.{part}", block.get("quotes"))
            for part in ("hire", "fire"):
                for i, line in enumerate(job.get(part, [])):
                    self.cite("E03", f"{jid}.{part}[{i}]", line.get("quotes"))

    def check_opportunities(self):
        if not self.opps:
            self.error("E04", "opportunities", "no opportunities written")
        for oid, opp in self.opps.items():
            self.cite("E04", oid, opp.get("supporting"))
            self.cite("E04", f"{oid}.contradicting", opp.get("contradicting"), need=False, allow_quarantined=True)
            if opp.get("supporting") and not sources_of(opp["supporting"], self.quotes, only_strong=True):
                self.warn("W02", oid, "rests on weak evidence only (opinions, no behaviour)")
            if set(opp.get("supporting", [])) & set(opp.get("contradicting", [])):
                self.error("E04", oid, "the same quote both supports and contradicts it")

    def check_solution_shape(self):
        for oid, opp in self.opps.items():
            why = solution_shaped(opp.get("statement", ""))
            if why:
                self.error("E05", oid, f"is a solution in disguise: {why}. Rewrite it as the customer's need")
            for i, item in enumerate(opp.get("translated_from", [])):
                where = f"{oid}.translated_from[{i}]"
                self.cite("E05", where, item.get("quotes"), allow_quarantined=True)
                if not item.get("job"):
                    self.error("E05", where, "feature request has no underlying job written")

    def check_dissent(self):
        for oid, opp in self.opps.items():
            if not opp.get("contradicting") and not opp.get("contradiction_note"):
                self.error("E06", oid, "shows no contradicting evidence and does not say that you looked")

    def check_confidence(self):
        for oid, opp in self.opps.items():
            claimed, ceiling = opp.get("confidence"), confidence_ceiling(opp, self.quotes)
            if claimed not in CONFIDENCE:
                self.error("E07", oid, f"confidence must be one of {CONFIDENCE}")
            elif CONFIDENCE.index(claimed) > CONFIDENCE.index(ceiling):
                self.error("E07", oid, f"claims {claimed} confidence; the evidence allows {ceiling}")
            if opp.get("severity") not in ("low", "medium", "high") or not opp.get("severity_reason"):
                self.error("E07", oid, "needs a severity (low, medium, high) and a severity_reason")

    def check_numbers(self):
        for path, text in walk_strings(self.syn):
            if path.startswith(PERCENT_ALLOWED):
                continue
            if self.n < SMALL_N and PERCENT.search(text):
                self.error("E08", path, f"uses a percentage with n={self.n}. Write a count such as '3 of {self.n}'")
            crowd = VAGUE_CROWD.search(text)
            if crowd and not re.search(rf"\d+ of {self.n}\b", text):
                self.error("E08", path, f"says \"{crowd.group(0)}\" without a count. Write 'x of {self.n}'")
            claimed = re.search(r"\b(\d+) of (\d+) (?:interviews|participants|interviewees|people|customers)\b", text)
            if claimed and int(claimed.group(2)) != self.n and not path.startswith(("next_round", "tree", "roadmap")):
                self.error("E08", path, f"says \"{claimed.group(0)}\" but there are {self.n} interviews")

    # ---- tree ------------------------------------------------------------
    def check_tree(self):
        tree = self.syn.get("tree", {})
        if tree.get("target") not in self.opps:
            self.error("E09", "tree", "target opportunity is not in the opportunity list")
        if not tree.get("target_reason"):
            self.error("E09", "tree", "no reason given for choosing the target opportunity")
        solutions = tree.get("solutions", [])
        if thin_evidence(self.syn, self.quotes) and not solutions:
            return  # too early to design solutions
        mechanisms = {s.get("mechanism", "").strip().lower() for s in solutions}
        if len(solutions) < 3 or len(mechanisms) < 3 or "" in mechanisms:
            self.error("E09", "tree", f"needs 3 solutions with different mechanisms (has {len(solutions)}, "
                                      f"{len(mechanisms - {''})} different)")
        for solution in solutions:
            sid, tests = solution.get("id", "solution ?"), solution.get("tests", [])
            self.cite("E09", f"{sid}.evidence", solution.get("evidence"), need=False)
            missing = [r for r in RISKS if r not in {t.get("risk") for t in tests}]
            if missing:
                self.error("E10", sid, f"no assumption test for {', '.join(missing)}")
            costs = [t.get("cost_days", 0) for t in tests]
            if costs != sorted(costs):
                self.error("E10", sid, "tests are not in cheapest-first order")
            for test in tests:
                self.check_test(f"{sid}.{test.get('id', '?')}", test)

    def check_test(self, where, test):
        for field in ("assumption", "test", "pass", "kill"):
            if not test.get(field):
                self.error("E10", where, f"test has no {field}")
        if test.get("kill") and not re.search(r"\d", test["kill"]):
            self.error("E10", where, "kill criterion has no number, so nobody can tell when it is met")

    # ---- roadmap ---------------------------------------------------------
    def check_roadmap(self):
        items = self.syn.get("roadmap", [])
        if not any(i.get("horizon") == "now" for i in items):
            self.error("E11", "roadmap", "nothing in Now")
        for item in items:
            rid = item.get("id", "item ?")
            self.cite("E11", rid, item.get("evidence"))
            for field in ("title", "expected_outcome", "riskiest_assumption"):
                if not item.get(field):
                    self.error("E11", rid, f"no {field}")
            if item.get("horizon") not in HORIZONS:
                self.error("E11", rid, f"horizon must be one of {HORIZONS}")
            if item.get("effort") not in ("S", "M", "L"):
                self.error("E11", rid, "effort must be S, M or L")
            if item.get("kind") not in ("learn", "build"):
                self.error("E11", rid, "kind must be learn or build")
            opp = self.opps.get(item.get("opportunity"))
            if not opp:
                self.error("E11", rid, "is not linked to an opportunity in this synthesis")
                continue
            stray = set(item.get("evidence", [])) - set(opp.get("supporting", []))
            if stray:
                self.error("E11", rid, f"cites {', '.join(sorted(stray))}, which {opp['id']} does not list as support")
            test = item_test(self.syn, item)
            if not test:
                self.error("E12", rid, "has no test that runs before building")
            else:
                self.check_test(f"{rid}.test", test)
            for tid, extra in extra_tests(self.syn, item):
                if not extra:
                    self.error("E12", rid, f"also_needs {tid}, which is not a test in the tree")
                else:
                    self.check_test(f"{rid}.{tid}", extra)
            strong = sources_of(item.get("evidence", []), self.quotes, only_strong=True)
            if item.get("horizon") == "now" and item.get("kind") == "build" and len(strong) < 2:
                self.error("E13", rid, f"is a Now build on strong evidence from {len(strong)} interview(s). It needs 2")
            if item.get("horizon") == "now" and item.get("kind") == "build" and self.n < 3:
                self.error("E13", rid, f"commits to a build with n={self.n}. With under 3 interviews, Now can only learn")
            if item.get("horizon") == "now" and item.get("kind") == "build":
                stories = item.get("stories", [])
                if not stories:
                    self.error("E14", rid, "is a Now build with no stories, so it cannot go into a backlog")
                for i, story in enumerate(stories):
                    where = f"{rid}.stories[{i}]"
                    self.cite("E14", where, story.get("quotes"))
                    if not all(story.get(k) for k in ("title", "as", "want", "so")) or len(story.get("acceptance", [])) < 2:
                        self.error("E14", where, "needs title, as, want, so and at least 2 acceptance criteria")
        if thin_evidence(self.syn, self.quotes):
            self.holds.append("Learn first. Fewer than 2 interviews show the target need with strong evidence, so nothing here is "
                              "ready to build. The research in Now can start, and is what would change this.")
            for item in items:
                if item.get("kind") == "build" and item.get("horizon") != "later":
                    self.error("E13", item.get("id", "item ?"), "is a build, but the evidence only supports learning. Move it to Later")
        if self.n < 5:
            self.warn("W03", "roadmap", f"n={self.n}. Treat every item as a bet until the next round is done")

    def check_kills(self):
        killed = self.syn.get("not_building", [])
        if not killed:
            self.error("E15", "not_building", "is empty. Name what the evidence says not to build")
        for i, item in enumerate(killed):
            where = f"not_building[{i}]"
            self.cite("E15", where, item.get("evidence"), need=not item.get("no_evidence"), allow_quarantined=True)
            for field in ("title", "reason", "revisit_if"):
                if not item.get(field):
                    self.error("E15", where, f"no {field}")

    def check_beliefs(self):
        audited = {b.get("id"): b for b in self.syn.get("beliefs", [])}
        for belief in self.profile.get("beliefs", []):
            if belief["id"] not in audited:
                self.error("E16", belief["id"], "team belief from onboarding was not audited")
        for bid, belief in audited.items():
            verdict = belief.get("verdict")
            if verdict not in ("supported", "contradicted", "untested"):
                self.error("E16", bid, "verdict must be supported, contradicted or untested")
            elif verdict == "supported":
                self.cite("E16", bid, belief.get("supporting"))
            elif verdict == "contradicted":
                self.cite("E16", bid, belief.get("contradicting"))
            elif belief.get("supporting") and sources_of(belief["supporting"], self.quotes, only_strong=True):
                self.warn("W04", bid, "is marked untested but cites strong evidence")

    def check_next_round(self):
        plan = self.syn.get("next_round", {})
        for field in ("gaps", "screener", "guide", "commitment_ask"):
            if not plan.get(field):
                self.error("E17", f"next_round.{field}", "is missing")
        prompts = [(f"guide[{i}]", p) for i, step in enumerate(plan.get("guide", []))
                   for p in [step.get("prompt", "")] + step.get("follow_ups", [])]
        for where, prompt in prompts:
            for why in lint_question(prompt):
                self.error("E17", f"next_round.{where}", f'"{prompt}" is {why}')

    def check_placeholders(self):
        for path, text in walk_strings(self.syn):
            if PLACEHOLDER.search(text):
                self.error("E18", path, "contains placeholder text")

    def check_blind(self):
        if not self.blind:
            self.error("E19", "blind pass", "has not been run. Without an adversarial read there is no SHIP")
            return
        if self.blind.get("independent") is not True:
            self.warn("W06", "blind pass", "was not done by an independent reviewer. Ask a colleague to argue against this too")
        if not self.blind.get("opposing_roadmap") or not self.blind.get("objections"):
            self.error("E19", "blind pass", "needs an opposing_roadmap and objections")
        for objection in self.blind.get("objections", []):
            where = f"blind {objection.get('id', '?')}"
            for qid in objection.get("quotes", []):
                if qid not in self.quotes:
                    self.error("E19", where, f"cites {qid}, which is not in the quote index")
            status = objection.get("status")
            if status not in ("accepted", "rebutted", "open") or (status != "open" and not objection.get("response")):
                self.error("E19", where, "needs a status (accepted, rebutted, open) and a response")
            elif status == "open" and objection.get("severity") == "high":
                self.error("E19", where, "is a high-severity objection nobody has answered")
            elif status == "open":
                self.warn("W05", where, f"left open: {objection.get('claim', '')}")

        seen, now = self.blind.get("closing_check", {}).get("roadmap"), roadmap_stamp(self.syn)
        if seen != now:
            self.error("E19", "blind pass", f"the reviewer has not seen this version of the roadmap. Get a closing check, "
                                            f'then record "closing_check": {{"roadmap": "{now}", "result": "..."}}')

    def execute(self, stage):
        level = STAGES.index(stage)
        self.run({"E01": "Every quote is in its source word for word",
                  "E02": "No personal data in the index or synthesis"}, self.check_index, self.check_privacy)
        if level >= 1:
            self.run({"E03": "Every job statement cites quotes",
                      "E04": "Every opportunity cites real, usable evidence",
                      "E05": "No opportunity is a solution in disguise",
                      "E06": "Contradicting evidence is shown",
                      "E07": "Confidence is no higher than the evidence allows",
                      "E08": "No percentages or vague crowds from a small sample"},
                     self.check_jobs, self.check_opportunities, self.check_solution_shape, self.check_dissent,
                     self.check_confidence, self.check_numbers)
        if level >= 2:
            self.run({"E09": "Three genuinely different solutions for the target",
                      "E10": "Four risks tested, cheapest first, with kill criteria"}, self.check_tree)
        if level >= 3:
            self.run({"E11": "Every roadmap item has a complete evidence trail",
                      "E12": "Every roadmap item has a test before building",
                      "E13": "Now items clear the evidence bar",
                      "E14": "Now builds have backlog-ready stories" if any(
                          i.get("kind") == "build" and i.get("horizon") == "now" for i in self.syn.get("roadmap", []))
                      else "Not applicable: no builds in Now",
                      "E15": "The not-building list is filled in and reasoned"}, self.check_roadmap, self.check_kills)
        if level >= 4:
            self.run({"E16": "Every team belief was audited",
                      "E17": "Next-round questions pass the Mom Test",
                      "E18": "No placeholders",
                      "E19": "Blind adversarial pass run and answered"},
                     self.check_beliefs, self.check_next_round, self.check_placeholders, self.check_blind)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--index", required=True)
    parser.add_argument("--synthesis")
    parser.add_argument("--profile")
    parser.add_argument("--blind")
    parser.add_argument("--transcripts", help="redacted source folder, to re-check quotes against the originals")
    parser.add_argument("--stamp", action="store_true", help="only print the roadmap stamp for the closing check")
    parser.add_argument("--stage", choices=STAGES, default="all")
    parser.add_argument("--out", help="write the full report as JSON")
    args = parser.parse_args()
    if args.stage != "index" and not args.synthesis:
        die("--synthesis is required after the index stage")
    index = load_json(args.index)
    synthesis = load_json(args.synthesis) if args.synthesis else {}
    if args.stamp:
        print(roadmap_stamp(synthesis))
        return
    profile = load_json(args.profile) if args.profile else {}
    blind = load_json(args.blind) if args.blind and Path(args.blind).exists() else None
    gate = Gate(index, synthesis, profile, blind, args.transcripts)
    gate.execute(args.stage)
    if args.stage == "all" and not args.profile:
        gate.error("E16", "profile", "no profile given, so team beliefs cannot be audited")
    elif args.stage == "all" and not profile.get("outcome", {}).get("metric"):
        gate.warn("W08", "profile", "no outcome metric, so nobody can tell later whether this worked")
    verdict = ("HOLD" if gate.errors or gate.holds else "SHIP") if args.stage == "all" else ("FAIL" if gate.errors else "PASS")
    report = {
        "verdict": verdict, "stage": args.stage, "n_interviews": gate.n,
        "independent_review": bool(blind and blind.get("independent") is True), "learn_first": bool(gate.holds) and not gate.errors, "holds": gate.holds,
        "errors": gate.errors, "warnings": gate.warnings,
        "passed": sorted(gate.passed, key=lambda p: natural_key(p["check"])),
        "fingerprint": fingerprint(args.index, args.synthesis) if args.synthesis else fingerprint(args.index),
    }
    if args.out:
        save_json(args.out, report)
    print(f"{verdict}  stage={args.stage}  n={gate.n}  passed={len(report['passed'])}  "
          f"errors={len(gate.errors)}  warnings={len(gate.warnings)}")
    for reason in gate.holds:
        print(f"  HOLD  {reason}")
    for label, rows in (("ERROR", gate.errors), ("warn ", gate.warnings)):
        for row in rows:
            print(f"  {label} {row['check']} {row['where']}: {row['message']}")
    sys.exit(1 if verdict in ("HOLD", "FAIL") else 0)


if __name__ == "__main__":
    main()
