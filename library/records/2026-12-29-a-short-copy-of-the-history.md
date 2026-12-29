---
kind: trial
date: 2026-12-29 14:43
by: frank
about: A hole in the lock that only new sessions had, found because a backup was refused
asks: why was the backup refused, is the lock safe in a new session, a test that fails now and then
---
The first time a backup was refused, it was right. One of the 32 ways of getting round the lock got through to a newcomer, one run in four.

- **A new session's copy of the repo is a short one** (the last fifty commits or so), and git shows the oldest commits in it as if nothing came before them. An older library that a careless merge had put back, past the check at the push, could then look like the beginning of everything, and the newcomer read that one. The self-test hadn't seen it because all its commits fell within the same second; in life they never do, and with minutes between them it got through every time.
- **Now** the library fetches the missing history once, as far back as the lock goes (1 commit became 57 in two seconds, from GitHub), and what is still hidden is no longer taken for the beginning. The test's clock runs like a real one, and it has a newcomer with one commit and one without a network.
- **Found beside it:** after the role had passed to another session, everybody would have gone on using the lock from before that day, whatever the new bookkeeper mended in it.
- A test that fails one time in four is not a flaky test until somebody knows why.
