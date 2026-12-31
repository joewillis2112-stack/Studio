---
claim: Wait on the process you started, by its id
known: test library/proofs/wait-by-process-id.py
asks: pgrep, wait for job
catches: command /\bp(?:grep|kill) -f/
cue: My wait-for-process check keeps finding itself and never ends
cue: waiting for background process to finish
proof: run library/proofs/wait-by-process-id.py /done waiting/
since: 2026-12-22 studio
---
`pgrep -f name` finds its own command line. Any instance knows it when asked; this one stays because it speaks up when it is typed.
