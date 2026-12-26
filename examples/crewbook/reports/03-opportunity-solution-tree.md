# Opportunity Solution Tree

> **Fictional example.** The company, people and quotes are invented.

Crewbook · 2026-12-26 · n=5 interviews

- **Outcome:** Extra work agreed on site that is invoiced and paid (from unknown to set after R1 gives a minimum count)
  - **OP1 (target):** I find out about extra work too late to charge for it.
    - **SOL1: Send the extra as a message.** The crew sends a photo or voice note to a number. Unlike a WhatsApp group, it is tied to a job, the owner is alerted the same day, and it stays open until priced.
      - T1 (desirability, 1 days): Read the October chat export S2 offered. List the extras and mark which were posted the same day.
      - T2 (feasibility, 2 days): Take 20 messages from the same export and match each to a job by hand, using only the message, sender and time.
      - T3 (viability, 2 days): Ask S1, S2, S3 and S5 for a £30 deposit on a four-week pilot.
      - T4 (usability, 8 days): For five weeks, 3 crews text extras to a phone number while the owner is off site. A team member logs each one, texts the customer the price and asks for a yes. Each week, compare what was sent with receipts and a call to the customers.
    - **SOL2: Get the customer to approve by text.** The crew enters a price. The customer gets a text and replies yes. The reply is the proof.
      - T5 (desirability, 1 days): Read the ten duplicate sheets S3 offered. For each unsigned one, ask her what stopped it.
      - T6 (feasibility, 1 days): Ask 3 firms to check their last 10 jobs for a mobile number.
      - T7 (viability, 3 days): At 2 firms, alternate: a text reply for one extra, a signed sheet for the next, 10 extras each. Compare how many of each were argued over.
      - T8 (usability, 3 days): Watch 3 fitters price and text an extra using a paper mock-up.
    - **SOL3: Ask about extras before the invoice goes.** Before an invoice is sent, the owner is asked what was added on the day. Photos and receipts can be added later if they can be matched to jobs.
      - T9 (desirability, 1 days): In the first week, take the 4 jobs S1 found, S2's shower valve and S5's patio. Count a catch only if the owner knew about the extra before the invoice was sent. List jobs where only a photo existed separately.
      - T10 (usability, 2 days): Give 3 owners a printed invoice with flagged receipts and ask them to decide on each.
      - T11 (viability, 3 days): Run last month's invoices for 2 firms by hand and add up what was missed.
      - T12 (feasibility, 4 days): Try 30 real receipts from 2 wholesalers.
  - **OP2:** When a customer disputes an extra, I have nothing to show that they agreed to it.
  - **OP3:** What I ask my crew to write down on site does not get written down.
  - **OP4:** When a job moves on the day, I lose hours rearranging everyone.

**Why this target:** It is the only need where all 4 target firms lost money on a job they could name, and it moves the outcome directly.

```mermaid
flowchart TD
  OUT["Outcome: Extra work agreed on site that is invoiced and paid"]
  OUT --> OP1["OP1: I find out about extra work too late to charge for it."]
  OUT --> OP2["OP2: When a customer disputes an extra, I have nothing to show that they agreed to it."]
  OUT --> OP3["OP3: What I ask my crew to write down on site does not get written down."]
  OUT --> OP4["OP4: When a job moves on the day, I lose hours rearranging everyone."]
  OP1 --> SOL1("SOL1: Send the extra as a message")
  SOL1 --> T1{{"First test: count extras already posted in one firm's chat"}}
  OP1 --> SOL2("SOL2: Get the customer to approve by text")
  SOL2 --> T5{{"First test: read ten signed duplicate sheets"}}
  OP1 --> SOL3("SOL3: Ask about extras before the invoice goes")
  SOL3 --> T9{{"First test: replay 6 missed jobs"}}
  style OP1 stroke-width:4px
```

## SOL1: Send the extra as a message

Mechanism: catch it on site, through a habit crews already have. The crew sends a photo or voice note to a number. Unlike a WhatsApp group, it is tied to a job, the owner is alerted the same day, and it stays open until priced.

| Test | Risk | Assumption | Test | Days | Pass | Kill |
|---|---|---|---|---|---|---|
| T1 | desirability | Crews already mention extras in chat on the day. | Read the October chat export S2 offered. List the extras and mark which were posted the same day. | 1 | At least 6 of the first 10 extras were posted the same day. | Fewer than 3 of the first 10 were posted the same day. |
| T2 | feasibility | A message holds enough to match it to a job. | Take 20 messages from the same export and match each to a job by hand, using only the message, sender and time. | 2 | At least 16 of 20 matched. | Fewer than 10 of 20 matched. |
| T3 | viability | Owners will pay for this alone. | Ask S1, S2, S3 and S5 for a £30 deposit on a four-week pilot. | 2 | At least 2 of 4 pay. | 0 of 4 pay. |
| T4 | usability | Crews will send extras without being chased. | For five weeks, 3 crews text extras to a phone number while the owner is off site. A team member logs each one, texts the customer the price and asks for a yes. Each week, compare what was sent with receipts and a call to the customers. | 8 | In weeks 4 and 5, at least 2 of 3 crews send 3 out of every 4 extras we can find. | In weeks 4 and 5, 2 or more of the 3 crews send fewer than 1 in 4. |

## SOL2: Get the customer to approve by text

Mechanism: the customer confirms before the work starts. The crew enters a price. The customer gets a text and replies yes. The reply is the proof.

| Test | Risk | Assumption | Test | Days | Pass | Kill |
|---|---|---|---|---|---|---|
| T5 | desirability | Customers will confirm on the spot when asked. | Read the ten duplicate sheets S3 offered. For each unsigned one, ask her what stopped it. | 1 | The customer refused on 2 or fewer of the unsigned sheets. | The customer refused on 5 or more of the 10. |
| T6 | feasibility | Firms hold a mobile number for the person on site. | Ask 3 firms to check their last 10 jobs for a mobile number. | 1 | At least 24 of 30 jobs have one. | Fewer than 15 of 30 have one. |
| T7 | viability | A text reply settles the bill as well as a signature does. | At 2 firms, alternate: a text reply for one extra, a signed sheet for the next, 10 extras each. Compare how many of each were argued over. | 3 | Texted extras lead to at most 1 more argument than signed ones. | Texted extras lead to 3 or more extra arguments. |
| T8 | usability | A fitter can price an extra in front of the customer. | Watch 3 fitters price and text an extra using a paper mock-up. | 3 | At least 2 of 3 finish in under 2 minutes. | 0 of 3 finish in under 2 minutes. |

## SOL3: Ask about extras before the invoice goes

Mechanism: catch it at the desk, with nothing asked of the crew. Before an invoice is sent, the owner is asked what was added on the day. Photos and receipts can be added later if they can be matched to jobs.

| Test | Risk | Assumption | Test | Days | Pass | Kill |
|---|---|---|---|---|---|---|
| T9 | desirability | The owner already knew about the extra before the invoice went out. | In the first week, take the 4 jobs S1 found, S2's shower valve and S5's patio. Count a catch only if the owner knew about the extra before the invoice was sent. List jobs where only a photo existed separately. | 1 | At least 4 of 6 would have been caught. | 0 or 1 of 6 would have been caught. |
| T10 | usability | Owners can judge a flagged item quickly. | Give 3 owners a printed invoice with flagged receipts and ask them to decide on each. | 2 | At least 2 of 3 decide on every item in under 5 minutes. | 0 of 3 finish. |
| T11 | viability | The recovered money is worth more than the price. | Run last month's invoices for 2 firms by hand and add up what was missed. | 3 | At least £100 a month for both firms. | Under £30 a month for both firms. |
| T12 | feasibility | Receipts can later be read and tied to a job. | Try 30 real receipts from 2 wholesalers. | 4 | At least 24 of 30 tied to the right job. | Fewer than 15 of 30. |
