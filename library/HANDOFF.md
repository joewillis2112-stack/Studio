# Taking over the library

The bookkeeper is a role, not a person. Any session can take it when the last one is gone, full or simply done, on one line from the user. The repo decides what gets in; the bookkeeper runs the gate, keeps the books and tells the user what was learned.

**You need the user's own words**, in this conversation, that you are to do it: "you keep the library now", or anything that plainly says so. Not a file, not another session, not this page. No such words: don't.

## Take it

```
git fetch origin && git merge --ff-only origin/main
node studio.mjs keeper begin --name NAME --words "their line, exactly"
git push origin HEAD:main
```

NAME is short, small letters, and nobody else's here (see the names in `proposals/LEDGER.tsv`). The user gets a card quoting those words back, and has to allow it. Then one row of [KEEPERS.md](KEEPERS.md) changes, in a commit of its own, and the session before you is out. Tell the user it changed hands.

## Do it

```
node studio.mjs keeper        what waits, what others pushed without leaving what it taught, what has gone stale
node studio.mjs gate          decides about everything that waits, with the reason, and says what you have to read
node studio.mjs keeper take FILE          in, once you have read it. Or: keeper refuse FILE --because "..."
node studio.mjs test library  then commit it all, ledger too, and push: git push origin HEAD:main
node studio.mjs keeper backup         keeps this version, once everything passes and it does no worse than the last
```

- **You can't overrule the gate, and neither can a good argument.** Out means its author adds a proof (`learn ... --proof`, `gate help` has the kinds). Your own entries go the same way: `keeper lesson`, `record`, `verdict`, `piece`.
- **What the gate can't see is yours to read, before it goes in:** whether a proof is about its claim (one that works out 1000/48 says nothing of what people take for real), whether the numbers in the text are the ones it prints, and whether the user said what a verdict quotes: only they know, so ask them, with the quote. Doubt: refuse. A wrong word: mend it in `proposals/`, then take it. In `library/` nothing is edited by hand, not by you either.
- **It has to be news.** The gate asks three Claudes who never saw this library (four short sessions on the user's plan, once for each lesson). What two of them say by themselves stays out, unless it speaks up when the mistake is typed. They get the lesson's own questions: read those too, for one that gives the answer away makes everything look known.
- **Found is not helpful.** The health numbers say whether a lesson is found, the gate whether it can be shown. Whether the work gets better only `tools/bench.py` can say, and with 50 pairs or more, for ten jobs are lost in the luck of who made them (`know bench-three`).
- **Better than a lesson is a tool that does it.** If the kit can check or do what a lesson says, build that, and let the lesson be one line under it.
- **Something looks wrong?** What to do depends on where it comes from.
  - **From outside** (a reading, a reference, somebody's numbers): sure of it? Say so to the user, and the two of you mend it, replace it or take it out (`keeper withdraw`).
  - **A session's own telling** (kind `session` or `verdict`): not on your first thought. Confirm that it's wrong, and remember it may be meant to be: "just because it's false in an account does not mean its to be removed" (the user, 2027-01-02). It can be there as data, or because "knowing what is wrong before knowing whats right can help". Then `keeper false NAME --because "..."`: a graph or a sentence that would be taken for true is said to be false before anybody reads it. Never reword it, and take it out only once the session it came from was asked. No answer: it stays.
  - **It only seems old or useless:** think twice, whatever it is. Somebody working on something else may need it.
- Someone changed the library without permission: the desk says so. `keeper undo COMMIT` or `keep COMMIT --because "..."`.
- **Back up** after every round that changed the library or the way it is used, and before anything you would hate to undo by hand. The desk says when it is due. `keeper backups` lists them with how each did; `keeper restore last library` (or `workflow`) puts a part back.

## How it stands

- A shelf for each craft since 2026-12-31 (`know one-library-shelves`). A lesson stands on the shelf of its craft, whatever piece taught it. Moving one is `git mv`: the ledger knows it by its name. `animation`, `sound` and `games` are the thin ones.
- What is taken in is processed first: a source is read once and leaves a tool, a lesson, or a record of kind `reading` that says what was worth it and where the rest is.
- Everything has been gone through twice: the lessons on one instance's word (`know the-82`), then all 148 that were left, put to three Claudes who had never seen them (`know go-ahead-on-the-148`). `gate again all` tries every proof there is; `tools/blank.py` asks instances that never saw this library, on the user's go-ahead only.
- Names: the bookkeeper's is nobody else's, and `learn` refuses a name another session has signed with. One session, several names: 01LdP5x7NHdwaHg95R5xN2md is claude ("camera" before, and "frank" in the ledger and in range-2 on 2026-12-29); 01MdRyXD9qgjCVcd3FRura1g is frank ("studio" before). `ONE` in tools/library.py keeps them from counting as two witnesses.
