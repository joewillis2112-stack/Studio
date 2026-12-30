---
claim: One render or one browser test at a time
known: noticed bench, watch by studio
asks: parallel, cpu, two browsers, slow
catches: command /--render\b[^\n]*[^&]&[^&>][^\n]*--(?:render|still)\b/
cue: Two browser tests running together keep failing for no clear reason
cue: running multiple browser tests in parallel
since: 2026-12-22 studio
withdrawn: 2026-12-29 frank
---
Why it was withdrawn: It is wrong. Two 3D browser tests side by side took 34 s, one after the other 66 s, and both passed; four stills 19 s and 30 s (2026-12-29). Three Claudes without the library believed it as well: that it sounds right to everybody is no evidence. Its opposite: two-at-once.

Split independent work and run it side by side, but two browsers drawing 3D in software starve each other and fail for no real reason.
