# Modes

## PLAN: design the research

Produce one page:

1. **The decision**, and what each answer would make the team do. If every answer leads to the same action, say the research is not needed.
2. **What we believe now**, from the profile, as sentences that could be false.
3. **What evidence exists already.** Tickets, reviews and analytics often answer "how often" better than interviews can.
4. **Who to talk to.** One segment at a time, 5 to 8 people. Include people who left, people who solved it another way, and the person who does the work as well as the person who pays.
5. **Where not to recruit.** Friends and waitlists already like the idea.
6. **When to stop.** Three interviews in a row that add nothing new, or the date of the decision.
7. **Consent wording** that covers recording, quotes, and where quotes will be stored.

## GUIDE: write the interview guide

1. List the 2 or 3 things you must learn. Each question serves one.
2. Write 4 to 6 story prompts using `mom-test-question-bank.md`. More will not fit in 30 minutes.
3. Add follow-ups for the moment you care about.
4. Leave the idea out. If it must be shown, show it in the last five minutes and treat the reaction as a compliment.
5. Write the screener as facts about recent behaviour ("When did you last..."), so people cannot guess the wanted answer.
6. End with a commitment ask.
7. Run `scripts/lint_questions.py` and fix what it flags.

## SYNTHESISE and ROADMAP

Follow the pipeline in `SKILL.md`. `forge-core/evidence-discipline.md` and `data-format.md` are the two files to have read.

If there are more than about ten interviews, index them all at once but read them in batches of five. Update the opportunities after each batch, and look for quotes that contradict what you already have.

For support tickets or reviews, save each source as notes with the customer's words in quotation marks. Say in the brief that tickets over-represent problems and reviews over-represent strong feelings.

## NEXT ROUND: close the gaps

1. Start from the roadmap. Which item would change most if one assumption were wrong?
2. Rank gaps by damage if wrong, then by how little evidence there is.
3. Name who is missing. Often it is the person whose behaviour has to change.
4. Write the guide as above, plus one question for each open objection from the blind pass.
5. When the interviews come back, add them to the same index and run the pipeline again. Keep earlier rounds, and say which conclusions changed.
