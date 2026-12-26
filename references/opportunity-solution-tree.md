# Opportunity Solution Tree guide

```
Outcome        one number the team can move
  Opportunity  a need, pain or desire, in the customer's words
    Solution   one way to meet it (at least three)
      Test     the cheapest way to find out if an assumption is false
```

## Write the outcome

It is something customers do, that the team can influence this quarter.

- Too far away: revenue, churn.
- An output, not an outcome: "launch the invoice check".
- Right: "extra work agreed on site that is invoiced and paid".

## Write opportunities

Start with "I" or "When". If the sentence tells an engineer what to build, it is a solution.

| Solution in disguise | Ask | Opportunity |
|---|---|---|
| I need an invoice button | What does that let you do? | I forget to bill for work added on the day. |
| Users want a dashboard | What do you do when you do not have it? | I find out about a problem after the customer does. |
| Add offline mode | When did you last lose signal? What happened? | Work I record on site disappears before I am back. |
| We should use AI to plan the week | What went wrong in planning last week? | Often: nothing. Then there is no opportunity. |

An opportunity must allow at least three different solutions. If you can only think of one, go up a level.

## Choose the target

Compare opportunities on four things and write the reason in `target_reason`:

1. How many interviews in the target segment show it with strong evidence?
2. How much did it cost them, in their own numbers?
3. Does it move this outcome directly?
4. Can this team do something about it in this timeframe?

Choose one. Two targets means no target.

## Write three different solutions

Different means a different **mechanism**, not a different size. Vary who acts, when, or where:

- **When:** before it happens, as it happens, or afterwards.
- **Who:** the customer, their staff, their client, or us.
- **How:** prevent it, catch it, or make it cheap to fix.

"Basic, standard and advanced photo logging" is one solution at three prices.

Always consider one that needs no software and one that asks nothing of the person who has already failed to do it.

## Write tests

One assumption for each risk. Put the cheapest first.

| Test | Days | Good for |
|---|---|---|
| Read records they already have | 1 | Does this happen, and how often? |
| Ask for a commitment | 1 to 2 | Will they pay? |
| Paper or clickable mock-up, watched | 2 to 3 | Can they use it? |
| Do it by hand behind the scenes | 3 to 7 | Will they keep using it? |
| Technical spike | 1 to 5 | Can we build it? |

Each test needs a **pass** number and a **kill** number, written before it runs. Between the two, the result is unclear: talk to more people or change the test. "Users respond well" is not a pass number. "2 of 3 crews send 3 or more with no reminder" is.

Pass marks from small tests are decision rules, not statistics. Say that if someone quotes them as proof.
