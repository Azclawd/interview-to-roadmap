#!/usr/bin/env python3
"""Write every report from synthesis.json, so no report can drift from the evidence.

  python3 render_reports.py --index work/quote-index.json --synthesis work/synthesis.json \
      --qa work/qa-report.json --blind work/blind-pass.json --out reports/
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill folder
from common import (confidence_ceiling, extra_tests, fingerprint, item_test, load_json, natural_key, quotes_by_id, save_text,
                    sources_of)

HORIZON_TITLES = {"now": "Now", "next": "Next", "later": "Later"}


class Reports:
    def __init__(self, index, syn, qa, blind):
        self.index, self.syn, self.qa, self.blind = index, syn, qa, blind
        self.quotes = quotes_by_id(index)
        self.n = index["n_sources"]
        self.opps = {o["id"]: o for o in syn["opportunities"]}
        self.meta = syn["meta"]

    def head(self, title):
        lines = [f"# {title}", ""]
        if self.meta.get("fictional"):
            lines += ["> **Fictional example.** The company, people and quotes are invented.", ""]
        return lines + [f"{self.meta['project']} · {self.meta['date']} · n={self.n} interviews", ""]

    def cite(self, ids):
        return ", ".join(ids) if ids else "none"

    def quote_lines(self, ids, indent=""):
        return [f'{indent}- "{self.quotes[q]["text"]}" ({q}, {self.quotes[q]["type"]})' for q in ids]

    def count(self, ids, strong=False):
        return f"{len(sources_of(ids, self.quotes, strong))} of {self.n}"

    def verdict_line(self):
        if not self.qa:
            return "**QA verdict: not run yet.** Do not act on this."
        errors = len(self.qa["errors"])
        if self.qa["verdict"] == "SHIP":
            alone = "" if self.qa.get("independent_review") else (" **Not independently reviewed:** the author checked their own "
                                                                  "work, so ask a colleague to argue against it.")
            return f"**QA verdict: SHIP.**{alone} {len(self.qa['passed'])} checks passed, {len(self.qa['warnings'])} warnings."
        if self.qa.get("learn_first"):
            return f"**QA verdict: HOLD. {self.qa['holds'][0]}**"
        return f"**QA verdict: {self.qa['verdict']}.** {errors} problem{'s' * (errors != 1)} to fix before acting on this."

    def brief(self):
        target = self.opps[self.syn["tree"]["target"]]
        now = [i for i in self.syn["roadmap"] if i["horizon"] == "now"]
        lines = self.head("Decision brief") + [self.verdict_line(), "", f"**Decision:** {self.meta['decision']}", "",
                                              f"**{'Need to look into' if self.qa and self.qa.get('learn_first') else 'Go after this need first'}:** {target['statement']}", "",
                                              f"Strong evidence from {self.count(target['supporting'], True)} interviews. "
                                              f"Confidence {target['confidence']}. {self.syn['tree']['target_reason']}", "",
                                              f"**Against it:** {self.count(target.get('contradicting', []))} interviews. "
                                              f"{target.get('contradiction_note', '')}", "",
                                              "## Do now", ""]
        for item in now:
            test = item_test(self.syn, item)
            lines += [f"- **{item['title']}** ({item['id']}, effort {item['effort']}). "
                      f"First run: {test['test']} Stop if: {test['kill']}"]
        lines += ["", "## Do not build", ""]
        lines += [f"- **{k['title']}.** {k['reason']}" for k in self.syn["not_building"]]
        wrong = [b for b in self.syn["beliefs"] if b["verdict"] == "contradicted"]
        if wrong:
            lines += ["", "## Beliefs the evidence contradicts", ""]
            lines += [f"- {b['belief']} {b['note']}" for b in wrong]
        lines += ["", "## Biggest thing we still do not know", "", self.syn["next_round"]["gaps"][0]["gap"]]
        if self.qa and self.qa["verdict"] == "HOLD":
            lines += ["", "## Cheapest way to change this verdict", "", self.syn["next_round"]["sample"]]
        return lines

    def ledger(self):
        tally = {k: [q for q in self.index["quotes"] if q["strength"] == k] for k in ("strong", "weak", "quarantined")}
        lines = self.head("Evidence ledger")
        lines += ["| Interview | Segment | Role | Format | Quotes | Strong | Weak | Quarantined |",
                  "|---|---|---|---|---|---|---|---|"]
        for s in self.index["sources"]:
            per = [sum(q["source"] == s["id"] for q in tally[k]) for k in tally]
            lines.append(f"| {s['id']} | {s['segment']} | {s['role']} | {s['format']} | {s['quotes']} | "
                         f"{per[0]} | {per[1]} | {per[2]} |")
        lines += ["", "Quarantined quotes are compliments, predictions and feature requests. They cannot support a "
                      "conclusion. Feature requests are kept as pointers to the need behind them.", ""]
        used = {}
        for opp in self.syn["opportunities"]:
            for qid in opp["supporting"]:
                used.setdefault(qid, []).append(opp["id"])
            for qid in opp.get("contradicting", []):
                used.setdefault(qid, []).append(f"against {opp['id']}")
        for key, title in (("strong", "Strong evidence: things that happened, money and time spent, workarounds, commitments"),
                           ("quarantined", "Quarantined"), ("weak", "Weak evidence: opinions and context")):
            if not tally[key]:
                lines += [f"## {title}", "", "None.", ""]
                continue
            lines += [f"## {title}", "", "| ID | Quote | Type | Used in |", "|---|---|---|---|"]
            for q in tally[key]:
                note = f"{q['type']}*" if q.get("override_reason") else q["type"]
                lines.append(f"| {q['id']} | {q['text'].replace('|', '/')} | {note} | {', '.join(used.get(q['id'], [])) or '·'} |")
            lines.append("")
        changed = [q for q in self.index["quotes"] if q.get("override_reason")]
        if changed:
            lines += ["## Types corrected by hand (*)", ""]
            lines += [f"- {q['id']}: {q['auto_type']} to {q['type']}. {q['override_reason']}" for q in changed]
        return lines

    def jobs(self):
        lines = self.head("Jobs and opportunities") + [
            "Labels: **observation** is what people said happened. **Inference** is our reading of it. "
            "**Solution request** is a feature someone asked for, translated back to the need behind it.", ""]
        for job in self.syn["jobs"]:
            lines += [f"## {job['id']}: {job['segment']}", ""]
            for part, title, label in (("struggling_moment", "Struggling moment", "observation"),
                                       ("workaround", "Current workaround", "observation"),
                                       ("functional", "Functional job", "inference"),
                                       ("emotional", "Emotional job", "inference"),
                                       ("social", "Social job", "inference")):
                block = job[part]
                if block.get("not_evidenced"):
                    lines += [f"**{title}:** not evidenced. {block['not_evidenced']}", ""]
                else:
                    lines += [f"**{title}** ({label}): {block['text']}", ""] + self.quote_lines(block["quotes"]) + [""]
            for part, title in (("hire", "They hire an alternative when"), ("fire", "They fire it when")):
                if job.get(part):
                    lines += [f"**{title}**", ""]
                    lines += [f"- {x['text']} ({self.cite(x['quotes'])})" for x in job[part]] + [""]
        lines += ["## Opportunities, ranked", "",
                  "| ID | Need | Strong evidence from | Against | Severity | Confidence | Kano (provisional) |",
                  "|---|---|---|---|---|---|---|"]
        for o in self.syn["opportunities"]:
            lines.append(f"| {o['id']} | {o['statement']} | {self.count(o['supporting'], True)} | "
                         f"{self.count(o.get('contradicting', []))} | {o['severity']} | {o['confidence']} | {o['kano']} |")
        lines.append("")
        for o in self.syn["opportunities"]:
            lines += [f"### {o['id']}: {o['statement']}", "",
                      f"Inference. Segment: {o['segment']}. Severity {o['severity']}: {o['severity_reason']} "
                      f"Confidence {o['confidence']} (the evidence allows up to {confidence_ceiling(o, self.quotes)}).", "",
                      "**For**", ""] + self.quote_lines(o["supporting"]) + ["", "**Against**", ""]
            lines += self.quote_lines(o.get("contradicting", [])) or ["- No contradicting quote found."]
            if o.get("contradiction_note"):
                lines += ["", o["contradiction_note"]]
            if o.get("translated_from"):
                lines += ["", "**Solution requests translated**", ""]
                lines += [f"- Asked for: {t['request']} ({self.cite(t['quotes'])}). Need behind it: {t['job']}"
                          for t in o["translated_from"]]
            lines += ["", f"**Kano:** {o['kano']}. {o['kano_basis']}", ""]
        return lines

    def tree(self):
        tree, target = self.syn["tree"], self.opps[self.syn["tree"]["target"]]
        outcome = self.meta["outcome"]
        lines = self.head("Opportunity Solution Tree") + [
            f"- **Outcome:** {outcome['metric']} (from {outcome['baseline']} to {outcome['target']})"]
        for o in self.syn["opportunities"]:
            chosen = o["id"] == target["id"]
            lines.append(f"  - **{o['id']}{' (target)' if chosen else ''}:** {o['statement']}")
            if chosen:
                for s in tree["solutions"]:
                    lines.append(f"    - **{s['id']}: {s['title']}.** {s['how']}"
                                 + (f" Seen working: {self.cite(s['evidence'])}." if s.get("evidence") else ""))
                    lines += [f"      - {t['id']} ({t['risk']}, {t['cost_days']:g} days): {t['test']}" for t in s["tests"]]
        lines += ["", f"**Why this target:** {tree['target_reason']}", "", "```mermaid", "flowchart TD",
                  f'  OUT["Outcome: {self.safe(outcome["metric"])}"]']
        for o in self.syn["opportunities"]:
            lines.append(f'  OUT --> {o["id"]}["{o["id"]}: {self.safe(o["statement"])}"]')
        for s in tree["solutions"]:
            lines.append(f'  {target["id"]} --> {s["id"]}("{s["id"]}: {self.safe(s["title"])}")')
            first = s["tests"][0]
            lines.append(f'  {s["id"]} --> {first["id"]}{{{{"First test: {self.safe(first["short"])}"}}}}')
        lines += [f"  style {target['id']} stroke-width:4px", "```", ""]
        for s in tree["solutions"]:
            lines += [f"## {s['id']}: {s['title']}", "", f"Mechanism: {s['mechanism']}. {s['how']}", "",
                      "| Test | Risk | Assumption | Test | Days | Pass | Kill |", "|---|---|---|---|---|---|---|"]
            lines += [f"| {t['id']} | {t['risk']} | {t['assumption']} | {t['test']} | {t['cost_days']:g} | {t['pass']} | "
                      f"{t['kill']} |" for t in s["tests"]] + [""]
        return lines

    @staticmethod
    def safe(text):
        return text.replace('"', "'").replace("\n", " ")

    def roadmap(self):
        lines = self.head("Roadmap") + [self.verdict_line(), ""]
        for horizon, title in HORIZON_TITLES.items():
            lines += [f"## {title}", ""]
            items = [i for i in self.syn["roadmap"] if i["horizon"] == horizon]
            if not items:
                lines += ["Nothing here yet.", ""]
            for i in items:
                test, opp = item_test(self.syn, i), self.opps[i["opportunity"]]
                lines += [f"### {i['id']}: {i['title']}", "",
                          f"- **Need:** {opp['id']}, {opp['statement']}",
                          f"- **Evidence:** {self.cite(i['evidence'])} (strong from {self.count(i['evidence'], True)} "
                          f"interviews, confidence {opp['confidence']})",
                          f"- **Expected outcome:** {i['expected_outcome']}",
                          f"- **Effort:** {i['effort']} · **Type:** {i['kind']}",
                          f"- **Riskiest assumption:** {i['riskiest_assumption']}",
                          f"- **Test before building:** {test['test']}",
                          f"- **Pass:** {test['pass']} **Kill:** {test['kill']}"]
                lines += [f"- **Also needs {tid}:** {t['test']} Pass: {t['pass']}" for tid, t in extra_tests(self.syn, i)] + [""]
                for story in i.get("stories", []):
                    lines += [f"**Story: {story['title']}.** As {story['as']}, I want {story['want']}, so that {story['so']}.", ""]
                    lines += [f"- {a}" for a in story["acceptance"]] + [""]
        lines += ["## Not building", "", "| Idea | Why not | Evidence | Look again if |", "|---|---|---|---|"]
        lines += [f"| {k['title']} | {k['reason']} | {self.cite(k.get('evidence', []))} | {k['revisit_if']} |"
                  for k in self.syn["not_building"]]
        return lines

    def beliefs(self):
        lines = self.head("Belief audit") + ["What the team believed before the research, checked against the interviews.", "",
                                             "| ID | Belief | Verdict | For | Against | Note |", "|---|---|---|---|---|---|"]
        lines += [f"| {b['id']} | {b['belief']} | **{b['verdict']}** | {self.cite(b.get('supporting', []))} | "
                  f"{self.cite(b.get('contradicting', []))} | {b['note']} |" for b in self.syn["beliefs"]]
        return lines

    def next_round(self):
        plan = self.syn["next_round"]
        lines = self.head("Next-round interview guide") + ["## Gaps to close", ""]
        lines += [f"{i}. **{g['gap']}** {g['why']}" for i, g in enumerate(plan["gaps"], 1)]
        lines += ["", "## Who to recruit", "", plan["sample"], "", "**Screener**", ""] + [f"- {s}" for s in plan["screener"]]
        lines += ["", "## Conversation", "", "Follow the story, not the list. Ask for the last time it happened, then stay "
                  "in that moment. If they compliment the idea, thank them and go back to the story.", ""]
        for i, step in enumerate(plan["guide"], 1):
            lines += [f"{i}. **{step['prompt']}**", f"   Why: {step['purpose']}"]
            lines += [f"   - {f}" for f in step.get("follow_ups", [])]
        return lines + ["", "## End with an ask", "", plan["commitment_ask"]]

    def verdict(self):
        lines = self.head("QA verdict") + [self.verdict_line(), "", "## Checks", ""]
        lines += [f"- PASS {p['check']}: {p['title']}" for p in self.qa["passed"]]
        lines += [f"- **FAIL {e['check']}** {e['where']}: {e['message']}" for e in self.qa["errors"]]
        if self.qa["warnings"]:
            lines += ["", "## Warnings", ""] + [f"- {w['check']} {w['where']}: {w['message']}" for w in self.qa["warnings"]]
        if self.blind:
            lines += ["", "## Blind adversarial pass", "", self.blind["method"], "",
                      f"**The opposite case:** {self.blind['thesis']}", "", "**Opposing roadmap**", ""]
            lines += [f"- {line}" for line in self.blind["opposing_roadmap"]]
            lines += ["", "| Objection | Severity | Evidence | Status | Response |", "|---|---|---|---|---|"]
            lines += [f"| {o['id']}: {o['claim']} | {o['severity']} | {self.cite(o.get('quotes', []))} | {o['status']} | "
                      f"{o.get('response', '')} |" for o in self.blind["objections"]]
        return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--index", required=True)
    parser.add_argument("--synthesis", required=True)
    parser.add_argument("--qa")
    parser.add_argument("--blind")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    qa = load_json(args.qa) if args.qa else None
    if qa and qa["fingerprint"] != fingerprint(args.index, args.synthesis):
        print("WARNING: the verdict is for an older synthesis. Run check_evidence.py again. Rendering without it.")
        qa = None
    reports = Reports(load_json(args.index), load_json(args.synthesis), qa, load_json(args.blind) if args.blind else None)
    files = {"00-decision-brief": reports.brief, "01-evidence-ledger": reports.ledger,
             "02-jobs-and-opportunities": reports.jobs, "03-opportunity-solution-tree": reports.tree,
             "04-roadmap": reports.roadmap, "05-belief-audit": reports.beliefs,
             "06-next-round-guide": reports.next_round}
    if qa:
        files["07-qa-verdict"] = reports.verdict
    for name in sorted(files, key=natural_key):
        save_text(Path(args.out) / f"{name}.md", "\n".join(files[name]()))
    print(f"Wrote {len(files)} reports to {args.out}")


if __name__ == "__main__":
    main()
