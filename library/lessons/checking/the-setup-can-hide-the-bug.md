---
claim: A test's own setup can hide the bug it's meant to find
known: noticed watch by studio
asks: cannot reproduce, clamp, limit
cue: Test passes, but maybe the setup quietly makes the bad case never happen
cue: test passes but bug still happens in real use
since: 2026-12-22 studio
---
So can a limit in the code that quietly keeps a value in bounds.
