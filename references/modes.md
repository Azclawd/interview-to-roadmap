# Modes

Save what you make in the project folder: `research-plan.md`, `interview-guide.md` and `recruiting-messages.md`.

If someone has no interviews and does not know what to ask, they need PLAN and GUIDE together. Do both in one go.

## PLAN: design the research

One page:

1. **The decision and its date**, with a table that says what each answer leads to:

   | If we hear | From at least | We will |
   |---|---|---|
   | Clients forgot | 5 of 8 | Build reminders first |
   | Clients knew and did not come | 5 of 8 | Build deposits first |
   | Neither reaches 5 | | Build neither yet, and test both by hand |

   Agree the numbers before the first interview, because afterwards everyone picks the number that suits them. Say that they are judgement, not statistics. If every row leads to the same action, the research is not needed.
2. **What we believe now**, from the profile, as sentences that could be false, with the question that tests each.
3. **What evidence exists already.** Tickets, reviews, diaries and bank statements often answer "how often" better than interviews can.
4. **Who to talk to.** One segment at a time, 5 to 8 people. Include people who left, people who solved it another way, and the person who does the work as well as the person who pays. Ask who actually holds the fact you need: a shop owner can only guess why a customer did not come.
5. **Friends and contacts.** Use them to practise and to make introductions. Keep their answers separate, because they will be kind. Waitlists like the idea already, so do not rely on them either.
6. **When to stop.** Three interviews in a row that add nothing new, or the date of the decision.

## GUIDE: write the interview guide

1. List the 2 or 3 things you must learn. Each question serves one.
2. Write 4 to 6 story prompts using `mom-test-question-bank.md`. More will not fit in 30 minutes.
3. Add follow-ups for the moment you care about.
4. Start wide ("the last day that did not go to plan") to see whether they raise the problem without being asked.
5. Leave the idea out. If it must be shown, show it in the last five minutes and treat the reaction as a compliment.
6. End with a commitment ask.
7. Run `python3 SKILL/scripts/lint_questions.py interview-guide.md` and fix what it flags. It checks interview questions only, so keep recruiting messages in their own file.

Include in the guide:

- **Opening and consent.** For example: "I would like to record this so I can listen properly. I will use it to decide what to build. An AI tool will help me go through the notes, with your name removed. I will delete the recording by [date]. Is that all right?" Only promise what they will do. If they will quote people in Jira or similar, ask for that too.
- **A note sheet** for calls without a recording: exact words in quotation marks, plus the date, the cost and what they did about it. Note when someone is guessing about another person.
- **How to save it:** one file per interview, named so they sort (`01-...`), each turn starting with the speaker's name and a colon.

## Recruiting messages

Write three short ones: to someone they know, to a group, and a reply to volunteers with a time.

- Say what it is, how long it takes, and that nothing is for sale.
- Do not name the problem you suspect, or mostly people who have it will answer. "How you run your week" is better than "no-shows".
- Ask the group's admin before posting.
- Screen on facts: "When did you last...", not "Are you interested in...".

## What to tell the user after PLAN or GUIDE

The one thing the interviews must find out, how their beliefs get tested, who to talk to, dated next steps up to the decision, and anything to check before the first call.

## SYNTHESISE and ROADMAP

Follow the pipeline in `SKILL.md`. `forge-core/evidence-discipline.md` and `data-format.md` are the two files to have read.

If there are more than about ten interviews, index them all at once but read them in batches of five. Update the opportunities after each batch, and look for quotes that contradict what you already have.

For support tickets or reviews, save each source as notes with the customer's words in quotation marks. Say in the brief that tickets over-represent problems and reviews over-represent strong feelings.

## NEXT ROUND: close the gaps

1. Start from the roadmap. Which item would change most if one assumption were wrong?
2. Rank gaps by damage if wrong, then by how little evidence there is.
3. Name who is missing. Often it is the person whose behaviour has to change.
4. Write the guide as above, plus one question for each open objection from the blind pass.
5. When the interviews come back, add them to the same folder with names that sort last, so earlier quote IDs do not move, and run the pipeline again. Keep earlier rounds, and say which conclusions changed.
