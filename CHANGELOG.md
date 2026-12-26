# Changelog

## 1.1.0 (2026-12-26)

Fixes from running the skill with fresh Claude sessions on interviews it had not seen.

- Reads more transcript styles, including `SPEAKER 1:` in capitals, lower-case names and time-first lines. An interview that gives no quotes now fails the check.
- Note headings such as "Wants:" can no longer be quoted as the customer's words.
- Citations are locked to the quote numbering, so adding an interview cannot point them at the wrong quotes.
- New "HOLD, learn first" verdict: building is blocked, but the research can go into your backlog.
- A SHIP that nobody independent reviewed says so. The decision brief shows who disagrees.
- Extra tests become their own tickets and block the stories. Trello, Linear and GitLab tickets carry the need and outcome.
- Text in a transcript that gives orders to an AI is flagged and not followed.
- Names are removed from file names too.
- The question checker catches more leading questions. Planning now covers recruiting, consent and decision cut-offs.

## 1.0.0 (2026-12-26)

First release.
