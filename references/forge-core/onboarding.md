# Onboarding engine

Runs once per project, on the first use. After that the profile answers these questions.

## How to run it

1. Look before asking. Read `.agents/product-marketing.md`, a README, or files the user attached. Fill in what they already answer and show it back in one short list: "Here is what I already know. Correct anything that is wrong."
2. Ask in rounds of up to four questions, with choices where the likely answers are known. Use the question tool if there is one, otherwise a numbered list.
3. Offer "skip" every time. A skipped question takes its default, and the profile lists it under "Assumed, not told".
4. Stop as soon as you can do useful work. If they pasted transcripts and want results, ask only Round 1 and take defaults for the rest.
5. Save, then go straight into the work they came for.

## Round 1: needed for every mode

| Question | Why it matters | Default |
|---|---|---|
| What is the product, and what stage is it at? | Before launch, evidence is about the problem. After launch, it is also about usage. | Pre-launch |
| What decision must this research inform, and by when? | Without a decision, findings have nothing to change. | None. Offer: "what to build next quarter" |
| Which number should move? | It is the top of the tree. | None. Suggest one from the decision |
| Who is the target customer? | Evidence from outside the segment counts differently. | None. Ask in one line |

## Round 2: branch on what they have

**No interviews yet (PLAN or GUIDE)**
- What other evidence is there: tickets, analytics, reviews, sales calls?
- Who can you reach this month, and how?
- Skip the consent questions about past interviews. Plan consent into the new ones.

**Interviews in hand (SYNTHESISE or ROADMAP)**
- How many, where did the people come from, and are they transcripts, notes or recordings?
- Were people shown the idea during the interview? If so, expect compliments and look harder for behaviour.
- What did people agree to? See the privacy branch.

**A roadmap already exists (NEXT ROUND)**
- Which item are you least sure of?
- What would make you drop it?

## Round 3: privacy, only if real people's words are involved

| Question | Default |
|---|---|
| May names or company names appear in outputs? | No, redact both |
| May exact quotes go into Jira, Trello or similar, where more people can read them? | No, quote IDs only |
| Did people consent to this use? | Not confirmed. Say so once and carry on with redaction |
| Any names, places or projects the patterns will miss? | None |

If the interviews cover health, children, money trouble or legal matters, say that redaction by pattern is not enough and that a person must read the redacted files before they are shared.

## Round 4: decisions, only when a roadmap is coming

| Question | Default |
|---|---|
| Who can build, and for how long? | One quarter, team unknown |
| What does the team believe today that this research could prove wrong? Ask for 3 to 5. | None. The audit will be empty, so push once |
| Which backlog tool do you use? | Not chosen. Every format is exported |

Ask for beliefs as plain sentences that could be false. "Customers want simplicity" cannot be false. "Customers will switch from spreadsheets for a £20 tool" can.

## Saving

Write the answers to a JSON file with the keys in `examples/crewbook/onboarding-answers.json`, leaving out anything skipped, then run:

```
python3 SKILL/scripts/research_profile.py save answers.json
```

This writes `.interview-to-roadmap/profile.json` and a readable `profile.md`. When something changes later, use `research_profile.py set outcome.target "..."` and carry on. Do not restart onboarding.

If files do not persist between sessions, give the user `profile.json` and ask them to attach it next time.
