---
claim: When the careful way runs dry, force strangers together
known: user 2026-10-05
asks: stuck, out of ideas, brainstorm, creative, random
cue: I've checked everything carefully three times and I'm out of ideas
cue: stuck with no new ideas for improvement
since: 2026-12-26 studio
---
The user's technique: take random strings of three to five words from the last 15 to 20 messages, pair strings from different messages, and force each pair into a question or claim about the work. It drags in what careful passes stopped looking at. `python3 tools/recombine.py SESSION.jsonl --last 20 --seeds 30` makes the pairs. A third are duds; mark them and move on. Best after research and before building.
