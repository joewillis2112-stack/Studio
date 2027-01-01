---
by: frank
kind: reading
date: 2027-01-01 14:30
about: Where a session's tokens really go: the conversation read again at every step, not the library
asks: why is a small job expensive, are jobs getting cheaper, unused connectors, when to start a new session, how long should a session get, what does a step cost
---
> "All jobs should be decreasing in tokens as you continue to learn. So you either have unnecessary skills/tools you abuse or you're overusing your memory in places unneeded, or possibly something else i dont have the ability to find." (the user, 2027-01-01)

They were right on all three. Counted over one session of three and a half weeks: 5,500 steps, 2.1 billion tokens read, 98 in 100 of them read before. `node studio.mjs spent` does the count for any session.

- **The conversation, not the library.** It held 387,000 tokens on average and was let grow to 784,000, all of it paid for again at every step. The library costs 1,160 at the start and about 130 an answer.
- **One thing at a time.** Of 100 steps, 86 did a single thing, and a third of all that was read again went to steps that only looked something up. Asked for together, they cost one step.
- **Things nobody uses.** A new cloud session holds some 125,000 tokens before the first word (worked out from the length of what it is sent, not counted). About a third of that is connectors and plugins, over thirty of them; three at most were used in those weeks. A repo can't turn a connector off in the cloud: only the user can (claude.ai/customize/connectors). The rest is the tool's own and stays.

**How long to let it get.** Those 5,500 steps worked through again with other limits: 500,000 costs 78 of 100, 400,000 costs 71, 300,000 costs 68, 200,000 costs 91, for then it is summed up all the time. What is forgotten at each summing up isn't in that count, so 400,000 is the better end. Prices used: read again a tenth, kept an hour twice, written five times.

**Not known:** whether jobs here have been getting cheaper. Nobody had measured one job against the next. From now on a session record ends with the `cost:` line `spent` prints, so it can be seen.
