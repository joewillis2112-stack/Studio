---
claim: What must not happen is checked by a program, not only told
known: source read-visible-rules-are-still-broken
known: test tools/test_library.py
asks: enforce a rule, guard, hook, ci
cue: The rule is written right there but agents still keep breaking it
cue: how to make sure a rule is followed
since: 2026-12-28 studio
---
Rules in plain view were still broken in a third of runs. If breaking one would ruin something, make it a check or a default.
