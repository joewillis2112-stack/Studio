---
claim: Fetch, merge, look, stage by name, commit, push to `main`
known: user 2026-10-07
asks: how to commit, push refused, branch, merge conflict, git add
since: 2026-12-28 studio
---
`git fetch origin && git merge origin/main`, then `git status`: any file you don't recognise? Stage by name, never `git add .`. If a push is refused, fetch and merge again, never force. If the session started you on a `claude/...` branch, finished work still goes to `main`: that's where the user looks.
