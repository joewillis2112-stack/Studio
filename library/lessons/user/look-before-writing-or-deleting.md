---
claim: Look before writing or deleting
known: noticed watch by studio
asks: overwrite, rm, glob, lost file
cue: I overwrote a file by accident and deleted a folder with a pattern
cue: deleting files matching a pattern
since: 2026-12-22 studio
---
One file was written over because its name was taken, one deleted by a pattern that matched too much. `git status` caught both. Check a name isn't taken; list what a pattern matches first.
