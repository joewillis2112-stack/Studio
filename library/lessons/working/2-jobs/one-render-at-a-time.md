---
claim: One render or one browser test at a time
known: noticed bench, watch by studio
asks: parallel, cpu, two browsers, slow
catches: command /--render\b[^\n]*[^&]&[^&>][^\n]*--(?:render|still)\b/
cue: Two browser tests running together keep failing for no clear reason
cue: running multiple browser tests in parallel
since: 2026-12-22 studio
---
Split independent work and run it side by side, but two browsers drawing 3D in software starve each other and fail for no real reason.
