# Roadmap

> **Fictional example.** The company, people and quotes are invented.

Crewbook · 2026-12-26 · n=5 interviews

**QA verdict: SHIP.** 19 checks passed, 5 warnings.

## Now

### R1: Count a month of real extras at two firms

- **Need:** OP1, I find out about extra work too late to charge for it.
- **Evidence:** S1-Q017, S2-Q007, S3-Q008, S5-Q010 (strong from 4 of 5 interviews, confidence high)
- **Expected outcome:** We have a minimum count of missed extras to compare against later.
- **Effort:** S · **Type:** learn
- **Riskiest assumption:** The losses are regular, and not just the one job each owner remembers.
- **Test before building:** Ask S2 and S3 for one month's job list, invoices, chat and signed sheets. For jobs with no extra recorded, call the crew or the customer. List every extra, its price, and whether it was paid.
- **Pass:** At least 4 extras were not paid for across the two firms. **Kill:** 0 or 1 extras were not paid for. Treat this as a reason to check again in R3, not as proof the problem is small.

### R2: Ask about extras before an invoice is sent

- **Need:** OP1, I find out about extra work too late to charge for it.
- **Evidence:** S2-Q007, S5-Q010, S5-Q012 (strong from 2 of 5 interviews, confidence high)
- **Expected outcome:** Extras the owner already knows about reach the invoice. If T9 fails, the engineers support R1 and R3. They do not start R4 early.
- **Effort:** S · **Type:** build
- **Riskiest assumption:** Owners often know about the extra and forget it, as S5 did. This cannot catch one that nobody mentioned, as happened to S1.
- **Test before building:** In the first week, take the 4 jobs S1 found, S2's shower valve and S5's patio. Count a catch only if the owner knew about the extra before the invoice was sent. List jobs where only a photo existed separately.
- **Pass:** At least 4 of 6 would have been caught. **Kill:** 0 or 1 of 6 would have been caught.

**Story: Ask what was added on the day.** As an owner, I want to be asked what was added on the day before I send an invoice, so that I remember an extra while I can still charge for it.

- Given an invoice is ready, when I press send, then I am asked "Was anything added on the day?"
- Given I answer no, when I continue, then the invoice sends and my answer is saved
- Given I skip the question, when I press send again, then the invoice sends

**Story: Price a missed extra and add it to the invoice.** As an owner, I want to add an extra and its price without leaving the invoice, so that the work gets paid for.

- Given I answer yes, when I enter a description and price, then it appears as a line on the invoice
- I can mark an extra as free, with a reason
- Each added extra is counted, so we can measure how many were caught

### R3: Five-week trial: crews text extras to a real person

- **Need:** OP3, What I ask my crew to write down on site does not get written down.
- **Evidence:** S1-Q020, S2-Q012, S3-Q012, S3-Q014, S5-Q008 (strong from 4 of 5 interviews, confidence medium)
- **Expected outcome:** We know whether crews send extras when the owner is not there, before any capture software is built.
- **Effort:** S · **Type:** learn
- **Riskiest assumption:** Crews will keep sending extras after the novelty wears off. S1's form lasted two weeks, S5's app three weeks and S2's about a month.
- **Test before building:** For five weeks, 3 crews text extras to a phone number while the owner is off site. A team member logs each one, texts the customer the price and asks for a yes. Each week, compare what was sent with receipts and a call to the customers.
- **Pass:** In weeks 4 and 5, at least 2 of 3 crews send 3 out of every 4 extras we can find. **Kill:** In weeks 4 and 5, 2 or more of the 3 crews send fewer than 1 in 4.

## Next

### R4: Record an extra on site with the customer's yes

- **Need:** OP2, When a customer disputes an extra, I have nothing to show that they agreed to it.
- **Evidence:** S1-Q013, S3-Q006, S3-Q007, S3-Q008 (strong from 2 of 5 interviews, confidence medium)
- **Expected outcome:** Fewer extras are missed, and fewer are argued over. Starts only if R3 passes, T7 passes and at least 2 of 4 firms pay a deposit (T3).
- **Effort:** M · **Type:** build
- **Riskiest assumption:** A text reply settles the bill as well as a signature does.
- **Test before building:** At 2 firms, alternate: a text reply for one extra, a signed sheet for the next, 10 extras each. Compare how many of each were argued over.
- **Pass:** Texted extras lead to at most 1 more argument than signed ones. **Kill:** Texted extras lead to 3 or more extra arguments.

## Later

### R5: Find out what a cancelled or rained-off day costs small firms

- **Need:** OP4, When a job moves on the day, I lose hours rearranging everyone.
- **Evidence:** S3-Q016, S3-Q017, S4-Q006 (strong from 2 of 5 interviews, confidence low)
- **Expected outcome:** We can say whether this hurts firms with 2 to 10 staff, or only larger ones.
- **Effort:** S · **Type:** learn
- **Riskiest assumption:** Firms in the target segment lose hours to this, not two phone calls.
- **Test before building:** In the next round, ask 5 firms with 2 to 10 staff to walk through the last job that moved on the day.
- **Pass:** At least 3 of 5 lost over an hour. **Kill:** 0 or 1 of 5 lost over an hour.

## Not building

| Idea | Why not | Evidence | Look again if |
|---|---|---|---|
| AI scheduling assistant | All 5 praised it when we showed it to them. The behaviour points the other way: planning takes S1 twenty minutes, S2 does it in his head, and S5 paid £290 for a scheduling app that was dropped after three weeks. | S1-Q002, S1-Q024, S2-Q014, S2-Q017, S3-Q019, S4-Q008, S5-Q003, S5-Q007, S5-Q008 | 2 or more target firms describe a recent week where planning cost them money or a customer. |
| A form or checklist for crews to fill in on site | It has been tried on paper and in software and was not used. | S1-Q021, S2-Q012, S2-Q013, S3-Q012 | The R3 trial shows crews send extras but owners cannot price them from a message. |
| Job map | Asked for once. When we asked when she last needed it, she said she had not. | S5-Q015, S5-Q019, S5-Q020 | A firm describes a day that went wrong because of travel. |
| Dark mode, colour coding, team chat and customer portal | Requests with no story behind them, given in answer to 'what features do you want'. | S1-Q029, S1-Q030, S5-Q017, S5-Q018 | The same need comes up in a story about something that happened. |
