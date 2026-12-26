# QA gate

Two halves. The script checks everything that can be checked by rule. The blind pass attacks what cannot. SHIP needs both.

**SHIP means the evidence supports starting this roadmap, tests first.** It does not mean the ideas will work.

## 1. Script checks

`scripts/check_evidence.py` prints PASS or FAIL at each stage, and SHIP or HOLD at the end.

| Check | Refuses |
|---|---|
| E01 | A quote that is not in its source word for word |
| E02 | Emails, phone numbers, addresses, cards or IDs left in the work |
| E03 | A job statement with no quote |
| E04 | An opportunity with no quote, an unknown quote ID, or support from a quarantined quote |
| E05 | An opportunity that names a feature, or a feature request with no need behind it |
| E06 | An opportunity that shows no dissent and does not say you looked |
| E07 | Confidence above what the evidence allows |
| E08 | Percentages or "most users" from a small sample, or a wrong `n` |
| E09 | Fewer than three solutions that work in different ways |
| E10 | A missing risk, tests not in cost order, or a kill criterion with no number |
| E11 | A roadmap item with missing fields, no evidence, or evidence its opportunity does not list |
| E12 | A roadmap item with no test before building |
| E13 | A Now build with strong evidence from fewer than 2 interviews, or with n under 3 |
| E14 | A Now build with no backlog-ready stories |
| E15 | An empty or unreasoned not-building list |
| E16 | A team belief that was not audited |
| E17 | A next-round question that leads, pitches or asks for a prediction |
| E18 | Placeholder text |
| E19 | A missing blind pass, an unanswered serious objection, or a roadmap the reviewer has not seen |

Warnings do not block. They mark judgement a person should look at, such as evidence types upgraded by hand.

What the script cannot see: a real quote used to support something it does not say. That is what the blind pass is for.

## 2. Blind adversarial pass

The reviewer must not have seen the reasoning, because anyone who has will repeat it.

1. Build a packet with the decision, outcome, segment, capacity, the quote index (ID, type, strength, leading flag, text), and the **titles only** of the roadmap and the not-building list.
2. Give it to a fresh reviewer: a new session or a subagent where the user allows it, or a colleague. If none is possible, do it yourself from the packet alone write "same session, not truly blind" in `method`, and set `independent` to false. The verdict then carries a warning, so tell the user.
3. Ask for this:

> Argue the opposite roadmap as strongly as this evidence honestly allows. Then list the 4 to 6 most damaging objections to the proposed one. Cite only quote IDs in the packet. Look for: what the sample cannot show, who was not interviewed, prompted answers, single stories treated as frequent, items that repeat something the quotes show already failed, quotes that do not say what they are used for, and items in the wrong order. Do not invent an objection you do not believe.

4. Record it in `work/blind-pass.json`. The format is in `../data-format.md`.
5. Answer each objection: **accepted** and what changed, **rebutted** and with which quotes, or **open**. A high-severity objection left open is a HOLD.
6. If anything changed, show the reviewer the new roadmap for a closing check. Record the roadmap stamp (`check_evidence.py --index ... --synthesis ... --stamp` prints it). This stops a roadmap changing after it was reviewed.

Accepting nothing is a warning sign. So is accepting everything without the roadmap changing.

## 3. Verdict

- **HOLD, learn first**: the target need has strong evidence from fewer than 2 interviews. Research can start and can go into the backlog. Builds cannot.
- **HOLD, with errors**: say what is missing and the cheapest way to get it, often two or three more interviews. The export refuses to run. `--draft` overrides that and marks every ticket.
- **SHIP**: render the reports and export the backlog. If the synthesis is edited afterwards, the export refuses until the gate has run again.
