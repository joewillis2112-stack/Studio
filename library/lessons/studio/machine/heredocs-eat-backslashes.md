---
claim: Python heredocs eat backslashes
known: measured here
asks: escape, regex broken, shell script
catches: command /<<-?\s*(?![\x27"\\])(\w+)\n(?=[\s\S]*\\[nrtdswb])/
cue: My Python script lost all its backslashes when I pasted it in
cue: backslashes vanish when writing script from shell
since: 2026-12-22 studio
---
Write scripts to a file with a quoted `'EOF'`.
