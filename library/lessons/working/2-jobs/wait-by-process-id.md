---
claim: Wait on the process you started, by its id
known: noticed bench, watch by studio
asks: pgrep, wait for job
catches: command /\bp(?:grep|kill) -f/
cue: My wait-for-process check keeps finding itself and never ends
cue: waiting for background process to finish
since: 2026-12-22 studio
---
`pgrep -f name` finds its own command line.
