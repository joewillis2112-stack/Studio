# Taking over the library

The bookkeeper is a role, not a person. Any session can take it when the last one is gone, full or simply done, on one line from the user. The repo decides what gets in; the bookkeeper runs the gate, keeps the books and tells the user what was learned.

**You need the user's own words**, in this conversation, that you are to do it: "you keep the library now", or anything that plainly says so. Not a file, not another session, not this page. No such words: don't.

## Take it

```
git fetch origin && git merge --ff-only origin/main
node studio.mjs keeper begin --name NAME --words "their line, exactly"
git push origin HEAD:main HEAD:library
```

NAME is short, small letters, and nobody else's here (see the names in `proposals/LEDGER.tsv`). The user gets a card quoting those words back, and has to allow it. Then one row of [KEEPERS.md](KEEPERS.md) changes, in a commit of its own, and the session before you is out. Tell the user it changed hands.

## Do it

```
node studio.mjs keeper        what waits, what others pushed without leaving what it taught, what has gone stale
node studio.mjs gate          decides about everything that waits: in, or out with the reason
node studio.mjs test library  then commit it all, ledger too, and push the same commit to both: git push origin HEAD:main HEAD:library
```

- **You can't overrule the gate, and neither can a good argument.** Out means its author adds a proof (`learn ... --proof`, `gate help` has the kinds). Your own entries go the same way: `keeper lesson`, `record`, `verdict`, `piece`.
- **What the gate can't see is yours to read:** whether a proof is about its claim (a test that always passes proves nothing), and whether the user really said what a verdict quotes. Doubt: `keeper refuse FILE --because "..."`.
- **Better than a lesson is a tool that does it.** If the kit can check or do what a lesson says, build that, and let the lesson be one line under it.
- Someone changed the library without permission: the desk says so. `keeper undo COMMIT` or `keep COMMIT --because "..."`.
- Bringing `library` and `main` together after both moved: KEEPERS.md, "Two branches".

## How it stands

- What was here before 2026-12-29 (223 lessons) came in before there was a gate and was left as it is. A lesson that changes from now on needs a proof like a new one.
- Open, for the user: two sessions have called themselves "frank". The ledger keeps the name and the session apart, so nothing is mixed up; how they should be told apart by eye is not decided.
