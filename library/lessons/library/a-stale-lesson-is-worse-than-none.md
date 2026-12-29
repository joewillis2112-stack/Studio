---
claim: A stale lesson is worse than none
known: source read-stale-experience-is-worse-than-none
known: test tools/test_library.py
asks: outdated, tool changed, still true
cue: A tool changed and now some old notes in the library seem wrong
cue: changed a tool that old notes rely on
since: 2026-12-28 studio
---
When a tool changes, try the lessons that lean on it (`know --check` names them), then `learn confirm` or `learn withdraw` each. Do it in the same push: nobody else knows what changed.
