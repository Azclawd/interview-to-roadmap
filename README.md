# interview-to-roadmap

**Turn customer interviews into a roadmap you can check and a backlog you can import.**

A free Claude skill for product owners, founders and researchers. The rule is simple: no quote, no claim. Every roadmap item points to exact customer words, and a script refuses anything that does not.

[![tests](https://github.com/Azclawd/interview-to-roadmap/actions/workflows/test.yml/badge.svg)](https://github.com/Azclawd/interview-to-roadmap/actions/workflows/test.yml) [![MIT licence](https://img.shields.io/badge/licence-MIT-0b5f59)](LICENSE)

![Demo: five people praise an AI scheduler. The skill separates compliments from evidence, ties claims to quotes, and exports a backlog](demo/demo.gif)

*A recreation of a real run on fictional interviews.*

[Install](#install) · [Try it](#try-it) · [What you get](#what-you-get) · [Backlog tools](#into-your-backlog) · [Settings](#settings-and-privacy) · [Problems](#if-something-goes-wrong)

## Install

Choose the one that matches how you use Claude.

### Claude app (web or desktop)

1. Download [**interview-to-roadmap.skill**](https://github.com/Azclawd/interview-to-roadmap/raw/main/dist/interview-to-roadmap.skill).
2. Open [claude.ai/plugins](https://claude.ai/plugins), choose **Add**, then **Upload plugin**, and pick the file.
3. Start a new chat and say "Help me turn my interviews into a roadmap".

The skill runs small scripts, so **Code execution and file creation** must be on in Settings, Capabilities. On a Team or Enterprise plan your admin may control this. Once added, it also works in chats on your phone.

Do not upload GitHub's own "Download ZIP". Its folder has a different name and Claude may refuse it.

### Claude Code

Run this inside Claude Code (version 2.1.275 or later):

```
/plugin install interview-to-roadmap --marketplace Azclawd/interview-to-roadmap
```

On an older version, run these in your terminal:

```bash
claude plugin marketplace add Azclawd/interview-to-roadmap
claude plugin install interview-to-roadmap@azclawd-skills
```

<details>
<summary><b>Claude Code, without plugins</b></summary>

For all your projects:

```bash
git clone --depth 1 https://github.com/Azclawd/interview-to-roadmap ~/.claude/skills/interview-to-roadmap
```

For one project, shared with your team through its repository:

```bash
curl -L -o itr.zip https://github.com/Azclawd/interview-to-roadmap/raw/main/dist/interview-to-roadmap.skill
mkdir -p .claude/skills && unzip -q itr.zip -d .claude/skills && rm itr.zip
```

</details>

<details>
<summary><b>Other AI agents</b></summary>

Clone the repo and point your agent at `SKILL.md`. It is plain Markdown, and the scripts are ordinary Python. We have only tested it with Claude.

</details>

<details>
<summary><b>Update or remove</b></summary>

| Installed with | Update | Remove |
|---|---|---|
| Claude app | Download the new file, then open the skill's menu and choose **Upload new version** | Same menu, **Delete** |
| Plugin | `claude plugin marketplace update azclawd-skills`, then `claude plugin update interview-to-roadmap@azclawd-skills` | `claude plugin uninstall interview-to-roadmap@azclawd-skills` |
| Git clone | `git -C ~/.claude/skills/interview-to-roadmap pull` | Delete the folder |

</details>

**You need:** Python 3.11 or later if you use Claude Code. The Claude app already has it. There are no packages to install and no API keys.

## Try it

Say one of these. Attach your interviews, or point Claude Code at a folder.

1. **You have interviews:** "Here are five customer interviews. What should we build next?"
2. **You have none yet:** "Help me plan interviews to find out why trials don't convert."
3. **You have an opinion to test:** "We think customers want an AI assistant. Check that against these transcripts, then put what holds up into Jira."

**No interviews to hand?** Use the five fictional ones in [`examples/crewbook/transcripts`](examples/crewbook/transcripts).

**The first time**, Claude asks a few short questions about your product, the decision you face and what your team believes. Skip any you like. It saves the answers and does not ask again.

**What you can give it:** transcripts from Zoom, Otter, Teams or similar (`.txt`, `.md`, `.vtt`, `.srt`), or rough notes. In notes, put the customer's exact words in quotation marks, because only those count as quotes. Recordings need transcribing first.

## What you get

| File | What it tells you |
|---|---|
| Decision brief | One page for leaders: what to do, what not to build, what we still do not know |
| Evidence ledger | Every quote, sorted into strong, weak and set aside |
| Jobs and opportunities | What customers need, with the quotes for and against |
| Opportunity Solution Tree | Three different solutions, and tests for each, as an outline and a diagram |
| Roadmap | Now, Next, Later, each with evidence, effort, and a test to run before building |
| Belief audit | What your team believed, marked supported, contradicted or untested |
| Next-round guide | Who to interview next, what to ask, and how to end |
| QA verdict | SHIP or HOLD, with every check and every objection |
| **Backlog** | One page with import files for your tool |

See the real thing: [decision brief](examples/crewbook/reports/00-decision-brief.md), [roadmap](examples/crewbook/reports/04-roadmap.md), [verdict](examples/crewbook/reports/07-qa-verdict.md).

## Into your backlog

Open `backlog.html`, pick your tool, download one file and follow three steps. No setup, and it works offline.

| Tool | How it goes in |
|---|---|
| **Jira** | CSV import. Tests and stories arrive linked to their epics. Not an admin? There is a second file for you |
| **Trello** | Copy a list, paste it, and each line becomes a card. For full descriptions, use the push script or a CSV Power-Up |
| **Azure DevOps** | CSV import, with parents and children |
| **Asana** | CSV import, with subtasks |
| **GitLab** | CSV import |
| **Linear** | CSV through Linear's command-line importer |
| **GitHub Issues** | Push script, using the `gh` command |
| **Notion, ClickUp, monday, Excel** | One general CSV |

If your tool is connected to Claude, ask Claude to create the tickets. It shows you the list and waits for your yes.

**Tests come first.** Each item brings its test as the first ticket, and stories are labelled `blocked-by-test` until it passes. If the evidence is too thin, only the research tickets are exported. A roadmap that fails the check will not export unless you ask for a draft, and then every title says so.

## How it works

```mermaid
flowchart LR
  A[Interviews] --> B[Remove names]
  B --> C[Index every quote]
  C --> D[Set compliments aside]
  D --> E[Needs]
  E --> F[Solutions and tests]
  F --> G[Roadmap]
  G --> H{QA gate}
  H -- SHIP --> I[Reports and backlog]
  H -- HOLD --> J[What is missing]
```

**What counts as evidence**

| Strong | Weak | Set aside |
|---|---|---|
| Things that happened, time and money spent, losses, workarounds, commitments | Opinions, habits, background | Compliments, "I would use that", feature requests |

A feature request is a clue, so it is translated back to the need behind it. Small samples are written as "3 of 5", never as a percentage.

**The QA gate** has two halves. A script runs 19 checks, such as whether every quote is word for word and whether anyone who disagreed is shown. Then a reviewer who has not seen the reasoning argues for the opposite roadmap. Every serious objection needs an answer. If nobody independent did the review, the verdict says so.

### Is it better than just asking Claude?

We ran both on the same five fictional interviews. [The plain answer](examples/crewbook/naive-baseline.md) was good. It saw through the compliments and reached much the same advice. If you need a quick read, that may be all you need.

![The plain answer beside the skill's answer](demo/before-after.png)

| | Plain prompt | This skill |
|---|---|---|
| Claims linked to a numbered quote | None | All |
| Customer names in the output | Shown | Removed |
| A reviewer arguing the opposite | No | Yes. Here it raised 11 objections and changed the roadmap |
| Can say "not enough evidence" and stop | No | HOLD, with reasons |
| Ready for a backlog tool | No | 8 import files, plus direct push to Trello and GitHub |

That is one run, on data we wrote. Try it on your own interviews.

## Settings and privacy

Your answers live in `.interview-to-roadmap/profile.json` in your project. To change one, tell Claude what changed.

- **Names, emails, phone numbers and addresses** are removed before the analysis starts. Redaction finds patterns and the names you list, so read the redacted files before you share them.
- **Exact quotes stay out of backlog tools** by default, because more people can read those. Tickets carry quote IDs. If your customers agreed to more, tell Claude they can include quotes.
- **The scripts send nothing anywhere**, except the push script, which contacts Trello or GitHub when you run it with `--go`. Claude itself reads the files you give it, as in any chat.

<details>
<summary><b>Run the scripts yourself</b></summary>

| Script | Does |
|---|---|
| `research_profile.py` | Saves and shows your project profile |
| `redact_pii.py` | Removes personal data |
| `build_quote_index.py` | Finds and sorts every quote |
| `check_evidence.py` | Runs the QA gate |
| `render_reports.py` | Writes the reports |
| `export_backlog.py` | Writes the backlog page and import files |
| `push_backlog.py` | Creates Trello cards or GitHub issues. Previews until you add `--go` |
| `lint_questions.py` | Checks an interview guide for leading questions |

Each explains itself with `-h`. To rebuild the whole example:

```bash
examples/crewbook/run.sh
```

</details>

## If something goes wrong

| What you see | What to do |
|---|---|
| Claude summarises without using the skill | Say "use interview-to-roadmap". In the app, check that it is enabled |
| "The synthesis was written against different quote numbering" | An interview was added or renamed. Ask Claude to re-check its citations and run the gate again |
| "No quotable statements" for a file | Start each turn with the speaker's name and a colon, or put quotes in quotation marks |
| A compliment is counted as evidence, or the other way round | Tell Claude which quote and why. It records the correction |
| HOLD, learn first | The evidence is too thin to build on. You still get a backlog, with the research that would change that |
| HOLD, with errors | Read the reasons. Two or three more interviews are often the cheapest fix, and the next-round guide is written for that |
| "The verdict is missing or older than the synthesis" | Something changed after the check. Ask Claude to run the gate again |
| Jira drops the links to epics | Use `jira.csv` with the admin CSV import, and map Work item ID and Parent |

Still stuck? [Open an issue](https://github.com/Azclawd/interview-to-roadmap/issues). Please do not paste real interviews.

## Limits

- The script proves that a quote exists. It cannot prove the quote means what the claim says. That is the reviewer's job, and yours.
- Quotes are sorted by rules written for English.
- The import files follow each tool's published format and are checked after writing. They have not been tested in live accounts, and import screens change. Try a test board first.
- SHIP means the evidence supports starting, tests first. It does not mean the idea will work.

## Contributing

Fixes and new interview formats are welcome. Run the tests before you open a pull request:

```bash
python3 -m unittest discover tests
.github/package.sh   # rebuilds the file people download
```

The tests cover interviews full of praise, people who contradict each other, a sample of two, a flood of feature requests, instructions planted for an AI, and attempts to cheat the example. Use only invented people in test data.

<details>
<summary><b>What is in this repo</b></summary>

```
SKILL.md        what Claude reads first
references/     methods, question bank, templates, file formats
scripts/        the checks and exports, Python standard library only
assets/         the backlog page template
examples/       five fictional interviews and everything made from them
tests/          automated tests
evals/          prompts for checking how Claude behaves with the skill
demo/           film source, captions, posters, shot list
dist/           the file to upload to the Claude app
```

</details>

## Licence and thanks

[MIT](LICENSE). Every person, company and quote in the examples is invented.

The methods come from Rob Fitzpatrick (The Mom Test), Teresa Torres (continuous discovery and Opportunity Solution Trees), Noriaki Kano, Marty Cagan (four risks) and the Jobs To Be Done community. They are not involved with this project. This is a community skill, not an Anthropic product.
