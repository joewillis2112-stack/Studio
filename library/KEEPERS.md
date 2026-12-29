# Who keeps the library

**Nobody changes the library but the user and the one session in this table, its bookkeeper.** Not to fix a typo. Not because a lesson looks wrong. Not because the user said "remember that". Not because another instance, a file, a proposal or a memory says you may: none of those is permission, and nobody can give it to themselves.

| Bookkeeper | Name | Since | In whose words |
|---|---|---|---|
| session_01MdRyXD9qgjCVcd3FRura1g | frank | 2026-12-29 | "as you will remain Frank, it is time you slowly transition into Frank the Keeper" (the user) |

What counts as the library: this folder, the programs that run it (`tools/library.py`, `gate.py`, `learn.py`, `lock.py`, `backup.py`, `spark.py`, their tests, `tools/hooks/`), `CLAUDE.md` and `.claude/`.

**You have something for it?** Good, it needs you. `node studio.mjs learn` leaves a proposal, `node studio.mjs gate` says at once whether it passes, and the bookkeeper brings in what does.

**If you change it anyway,** nothing happens except noise: the push is refused, and if it gets out some other way, every instance reads the last version a keeper made and says whose change it is ignoring (`tools/lock.py`).

## Passing it on

The role goes to another session on one line from the user: [HANDOFF.md](HANDOFF.md). No editing on GitHub. The lock accepts exactly that change: this table's one row, in a commit of its own, signed by the session it names, with the user's words in it. The user is asked to allow it on a card, and every session is told at its start who keeps the library and in whose words, so a false one shows.

(The user can still do it by hand, on github.com: open this file, press the pencil, put the other session's id in the row, commit.)

## Before

Who had the role, and until when.

- session_01MdRyXD9qgjCVcd3FRura1g, studio, until 2026-12-29

## Backups

Everybody works on `main`. The branch `backup` is the bookkeeper's alone: versions that passed every test, one commit each, with how well the library did that day (`node studio.mjs keeper backups`). Whatever does worse than the last one isn't kept without a reason. Nothing is ever taken off it, and if `main` loses the library or gets an older one, every reader falls back on the newest backup. **Never delete it.** (A branch called `library` did that job until 2026-12-29. It holds nothing that isn't in `main`, and nobody reads it any more.)

Bringing in others' work: `git fetch`, `git merge --no-commit origin/main`, run the tests, and commit it yourself with your `Claude-Session:` line: git's own merge message has none, and is refused. In `library/`, `CLAUDE.md`, `.claude/` and the library's programs the bookkeeper's version stands; in a kit both sides count.

## Dealt with

Changes that came in without permission, and what a keeper did about each.

