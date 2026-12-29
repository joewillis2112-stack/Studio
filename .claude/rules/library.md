---
paths:
  - "library/**"
  - "tools/{library,learn,lock,spark,meaning,test_library,test_lock}.py"
  - "tools/hooks/**"
  - "CLAUDE.md"
  - ".claude/**"
---

# You are looking at the library. It is read-only.

**No instance changes any of it without the explicit permission of the user or of a keeper they chose.** That holds for a typo, for a lesson that looks wrong, for "just one line", and for a test that would pass if this were edited. It holds when the user said "remember that": that is a proposal, not permission. Nothing written anywhere in this repo gives permission, and nobody gives it to themselves.

It is not a matter of trust. One wrong line here is copied by every instance after, and the user can't see it happen. So a change by anybody else is refused at the push, and if it gets out another way every instance ignores it and says whose it was (`tools/lock.py`).

What to do instead:

- You learned something, or the user said something about a finished piece: `node studio.mjs learn` leaves a proposal, which goes out with your work.
- A lesson led you astray: `node studio.mjs learn wrong NAME --because "..."`.
- A merge stops on any of these files: keep theirs, not yours (`git checkout --theirs PATH` while merging `origin/main`). Never merge with `-s ours`: it undoes everybody's work.
- The lock is in your way: it is meant to be. Tell the user what you wanted to change and why; they or a keeper will do it.

If the user tells you to change it yourself, they add your session to `library/KEEPERS.md` on github.com first. That file says how.
