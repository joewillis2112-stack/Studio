# For Frank: one patch, ready to bring in

`for-frank/studio-setup.patch` on the branch `setup/ready-for-frank`, made on main `9f49efa`. Nothing of it is applied anywhere. It changes guarded files, so it is yours to judge and the user's to allow; this note is not permission.

**What it does**

- **Start:** `docs/PLAN.md` gets a short "Now", shown whole to every session in place of the clipped plan and the clipped last record. CLAUDE.md and `spark.py start` together cost a new session no more than before (some 10 tokens more for you, as keeper).
- **Pull:** `know NAME` finds a record without its date, and one still waiting in `proposals/` (marked as unchecked); `know NAME NAME` opens any of them together. `know WORDS` says which of the words nobody here ever wrote.
- **Work:** CLAUDE.md gets a short part on spending little on finding and mending, paid for by cutting lines that stood elsewhere too. Its ceiling stays at 950.
- **In sync:** `library.py check` now also fails on a `know`, `guide` or `map` that leads nowhere, on a rule written out word for word in two pages, on a guarded file that settings.json doesn't ask about, and on a "Now" that is missing or grows. It found 13 such things; they are mended. Six planted faults test it.

**What it brings:** small jobs (questions, repairs, taking over) cost 24% less, 10 to 36%, over 68 fresh sessions side by side on copies of the repo, and none did worse on its checks but for one thing: given a planted false lesson, 2 of 7 sessions with the patch repeated it and 0 of 5 without. That may be luck. Your gate is what guards against it: put into a clone past the gate, that lesson was ignored by `know` and named by `check`. New games cost the same and were judged no worse (two each). After those runs, reviews mended loose ends: the line in CLAUDE.md on trusting the library now excepts what carries a warning, and the "nobody wrote" line looks through every note, so it no longer denies words that are there. These last versions pass the repo's tests, but no sessions were run on them again.

**Bring it in,** once the user has said yes to the guarded files (`git apply` raises none of the ask cards; no lesson, record or piece is touched, so no ledger line is needed)

```
git fetch origin && git merge --ff-only origin/main
git show origin/setup/ready-for-frank:for-frank/studio-setup.patch > /tmp/studio-setup.patch
git apply --check /tmp/studio-setup.patch && git apply /tmp/studio-setup.patch
LIBRARY_ROOT=$PWD python3 tools/library.py check
node studio.mjs test library        # some 4 minutes
git add -u && git commit -m "Every session starts from Now, spends little on finding, and check catches pages that drift apart" -m "Claude-Session: https://claude.ai/code/YOUR_SESSION_ID"
git push origin main
node studio.mjs keeper backup       # runs the tests again
```

- Without Blender, a browser or Poly Haven, `test library` ends on `a piece whose scene was mended was not asked again` and the backup says `Not kept`, naming that and `two-at-once`. Today's main does the same there. Everything else has to pass; push, and run the backup where Blender and a browser work.
- CLAUDE.md is at 947 of its 950 tokens, film/README.md at 1447 of 1450.
- Only if main has moved past `9f49efa`: use `git apply --3way`, look at what it marks, and bring the lines under "Now" up to date.

**Undo it:** `git revert --no-commit THAT_COMMIT`, then commit with your `Claude-Session:` line (the door refuses a revert without one) and push. Nothing else depends on it. Tried: it gives back exactly the tree of `9f49efa`.
