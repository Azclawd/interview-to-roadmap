# Backlog export

`scripts/export_backlog.py` turns a SHIP roadmap into tickets. It refuses on HOLD, or when the synthesis changed after the verdict.

## What becomes a ticket

| Roadmap | Ticket |
|---|---|
| Each item | An epic: customer need, expected outcome, riskiest assumption, evidence |
| Its test | The first ticket in the epic: assumption, test, pass, stop if |
| Stories of a Now build | Stories with acceptance criteria, labelled `blocked-by-test` |
| Next and Later | Epic and test only. Stories written now would be guesses |
| Not building | Not a ticket. It is listed in `backlog.html`, so nobody adds it back by accident |

Labels: horizon, `op1` and so on, `evidence-high`, `discovery` or `delivery`, `blocked-by-test`.

## The simple way

Send `backlog/backlog.html`. It opens in any browser, works offline, and has a button and three steps for each tool.

| Tool | File | Good to know |
|---|---|---|
| Jira, as an admin | `jira.csv` | Uses the external system import. Keeps epics linked through Work item ID and Parent |
| Jira, not an admin | `jira-without-admin.csv` | Uses the ordinary bulk create, which cannot link parents. The epic is a label |
| Trello | copy buttons, `trello.csv` | Trello has no CSV import. Pasted lines become cards with titles only. Descriptions need a Power-Up or the push script |
| Linear | `linear.csv` | Uses Linear's importer in the terminal |
| Azure DevOps | `azure-devops.csv` | Add `--azure-process scrum`, `basic` or `cmmi` if the project is not Agile |
| Asana | `asana.csv` | Uses Parent Task for subtasks |
| GitLab | `gitlab.csv` | Title and description only, so labels go in as quick actions |
| Notion, ClickUp, monday, Excel | `any-tool.csv` | One row per ticket, with an Epic column |

Import screens change. If a step does not match what the user sees, check the tool's current help page rather than guessing.

## The direct way

If the user has a connector for their tool, offer to create the tickets there.

1. Read the project's fields first: work types, required fields, existing labels.
2. Show the list of tickets and where they will go. Creating them is visible to the whole team, so get a clear yes.
3. Search for each `Ref` first, so nothing is created twice.
4. Create epics first, then their tests, then their stories. Use `backlog.json`.
5. Report how many were created, with links, and anything that failed.

Without a connector, `scripts/push_backlog.py` creates Trello cards or GitHub issues. It only previews until `--go` is added, and it remembers what it made. The user sets their own Trello key and token. Never ask for them in chat.

## Privacy

Backlog tools have more readers than research folders. The default puts quote IDs in tickets. Exact quotes go in only when the profile has `quotes_in_backlog: verbatim`, which needs consent that covers it.

## After the tests run

The test ticket decides what happens next. On a pass, remove `blocked-by-test` and start the stories. On a stop, close the epic with the result and choose the next solution from the tree.
