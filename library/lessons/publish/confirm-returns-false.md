---
claim: `confirm()` returns false on a claude.ai page
known: measured tried there
asks: are you sure dialog, delete save
catches: js /(?<![\w.])confirm\(/
cue: The confirm popup on my page just returns false straight away
cue: confirm dialog not working on published page
since: 2026-12-22 studio
---
Ask twice inside the page instead.
