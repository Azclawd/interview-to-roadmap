# Data format

`examples/crewbook/work/` has a complete, passing set of these files. Copy its shape.

## Interviews

Text, Markdown, VTT or SRT. These header lines at the top are optional but useful: `Participant`, `Company`, `Segment`, `Role`, `Date`, `Interviewer`. In rough notes, put the customer's exact words in quotation marks. Everything else is treated as your paraphrase and cannot be cited.

## work/topics.json and work/overrides.json

```json
{"extras": ["extra", "variation"], "planning": ["plan", "week"]}
```

```json
{"S1-Q020": {"quote": "Two weeks it", "type": "past-behaviour", "reason": "Describes what happened to one real form"}}
```

`quote` holds the opening words of the quote being corrected. If the numbering has moved, the script stops instead of correcting the wrong one.

Quote IDs follow file name order. Name new interviews so they sort last (`06-...`), and earlier IDs stay the same. If the numbering does move, the gate holds until you have checked the citations and updated `meta.index`.

Sentences too short to cite ("Last Tuesday.") are kept in the next quote's `just_before`, so you can see when something happened.

## work/synthesis.json

| Key | Holds |
|---|---|
| `meta` | `project`, `date`, `decision`, `outcome` {`metric`, `baseline`, `target`}, `index` (the stamp `build_quote_index.py` prints), `fictional` (true for invented or test interviews, so every report says so; look for this in the file headings) |
| `jobs[]` | `id`, `segment`, then `struggling_moment`, `workaround`, `functional`, `emotional`, `social`, each {`text`, `quotes`} or {`not_evidenced`}; `hire[]` and `fire[]` of {`text`, `quotes`} |
| `opportunities[]` | `id`, `statement`, `segment`, `supporting[]`, `contradicting[]`, `contradiction_note`, `severity`, `severity_reason`, `confidence`, `translated_from[]` of {`request`, `quotes`, `job`}, `kano`, `kano_basis` |
| `tree` | `target`, `target_reason`, `solutions[]` of {`id`, `title`, `mechanism`, `how`, `tests[]`, and optionally `evidence[]`: quotes that show this approach working for someone} |
| test | `id`, `risk`, `cost_days`, `short` (used as the ticket title), `assumption`, `test`, `pass`, `kill` |
| `roadmap[]` | `id`, `horizon` (now, next, later), `kind` (learn, build), `title`, `opportunity`, `solution`, `evidence[]`, `expected_outcome`, `effort` (S, M, L), `riskiest_assumption`, `test` (an ID from the tree, or a whole test), `also_needs[]` (IDs of other tests that must pass before building) |
| `roadmap[].stories[]` | Required for a Now build: `title`, `as`, `want`, `so`, `effort`, `quotes[]`, `acceptance[]` (2 or more) |
| `not_building[]` | `title`, `reason`, `evidence[]` (or `no_evidence: true`), `revisit_if` |
| `beliefs[]` | `id` from the profile, `belief`, `verdict`, `supporting[]`, `contradicting[]`, `note` |
| `next_round` | `gaps[]` of {`gap`, `why`}, `sample`, `screener[]`, `guide[]` of {`prompt`, `purpose`, `follow_ups[]`}, `commitment_ask` |

A roadmap item may only cite quotes its opportunity lists as support. The first gap appears in the decision brief, so put the biggest one first.

Effort bands: **S** up to 1 week, **M** up to 4 weeks, **L** longer, for the team in the profile.

## work/blind-pass.json

```json
{
  "independent": true,
  "method": "Who reviewed it and what they were shown",
  "thesis": "The opposite case in two or three sentences",
  "opposing_roadmap": ["Now: ...", "Next: ..."],
  "objections": [
    {"id": "X1", "claim": "...", "severity": "high", "quotes": ["S2-Q007"], "would_change": "...",
     "status": "accepted", "response": "What changed, or why not"}
  ],
  "closing_check": {"roadmap": "the stamp the script prints", "result": "What the reviewer said about the final version"}
}
```
