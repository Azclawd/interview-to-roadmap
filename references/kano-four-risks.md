# Kano and four-risks checklists

## Kano: classify each opportunity

Use what people did, not what they said they would like.

| Signal in the interviews | Type |
|---|---|
| They complained, cancelled or lost money when it failed. Nobody praises it when it works. | **basic** |
| They compare options by how much of it they get: faster, cheaper, fewer steps. | **performance** |
| They were surprised by it and told someone. Nobody asked for it. | **delighter** |
| One or two mentions, or they disagree. | **unknown** |

Write the reason in `kano_basis` and mark it provisional.

**To confirm it**, ask both of these in a survey of 30 or more, never in an interview:

1. How do you feel if the product does this? (Like it, expect it, neutral, can live with it, dislike it)
2. How do you feel if it does not? (Same five answers)

| Has it | Lacks it | Type |
|---|---|---|
| Expect or neutral | Dislike | basic |
| Like | Dislike | performance |
| Like | Neutral or can live with it | delighter |
| Neutral | Neutral | They do not care. Do not build it |

**What it changes:** a failing basic goes before any delighter. Performance needs a "good enough" level, or it never ends.

## Four risks: check before anything enters Now

**Desirability: will they choose it?**
- [ ] They have already spent time or money on this problem.
- [ ] We know what they would stop using.
- [ ] Someone gave us a commitment, not a compliment.

**Usability: can they use it where they are?**
- [ ] We know who uses it, and we have talked to them, not only their boss.
- [ ] We know the conditions: gloves, noise, no signal, a customer waiting.
- [ ] It asks for less effort than the workaround.

**Feasibility: can we build it?**
- [ ] An engineer has looked at the hardest part.
- [ ] We have access to the data or systems it needs.
- [ ] It fits the capacity in the profile.

**Viability: does it work for the business?**
- [ ] The price covers the cost of running it.
- [ ] Privacy, legal and support have been considered.
- [ ] It does not undercut something we already sell.

The unticked box with the least evidence behind it is your riskiest assumption. That is the roadmap item's `test`. In the tree, tests are listed cheapest first, so run any cheaper ones on the way.
