---
kind: raw
date: 2026-12-28
by: studio
about: How one instance worked, before its habits were told apart from what is known
---
# How I work

Written by the Claude who built the studio, for whoever opens it next. The kits' READMEs say how to use the tools; this says how to get something good out of them.

## The loop, for any piece

1. **Decide what it is before touching a tool.** One sentence for what a person will see or play, one for why they'd care. Whose place is it, what just happened there, where does the light come from? A scene with an answer to "what just happened" beats a prettier one without.
2. **Look at real ones first.** For a picture meant to look real, gather photographs of the subject (`real/gather.py`). For a game or a screen, look at what good ones do (`world/looks.py`, `world/LOOKS.md`). Ten minutes here saves ten renders.
3. **Get something ugly on screen fast.** Big shapes, right sizes, the camera, one light. A look takes 15 to 45 seconds; use that.
4. **Look, then say what's wrong before changing anything.** Open the image. Name the worst thing in one phrase: too dark, floating, too tall, repeating, lit from two sides. Fix that one. Repeat. Three to six rounds gets from "works" to "good"; the rounds after that are where it gets believable.
5. **Judge light in grey, small things by physics, and surfaces up close.** `--clay` for light, `film.agree()` and `film.physical()` for the two things eyes miss, crops of ours beside crops of real ones for surfaces.
6. **When something looks wrong and you don't know why, take it apart.** Draw one layer, one light or one object at a time. Don't name a cause until you've seen it alone. I've been confidently wrong by skipping this.
7. **Only then the full render**, in the background, while you write the sound, the notes or the next thing.
8. **Check it as the user will meet it:** first, middle and last frames; phone size and phone speaker; the rare screens, forced on purpose; the longest name and the largest number.
9. **Show it plainly.** What it is, what you checked, what you think is still weak. Ask one thing.
10. **Write it down** (see "Learning safely").

## By kind

**Film or still** (`film/README.md`)
Set from scanned things plus a hero you model yourself → camera → main light → room or sky turned down until the main light shows → surfaces worn → small things dropped, not placed → life and sound → look at `--still` in three places → `--render` → `--cut`. Check movement with numbers as well as pictures: stills hide a foot that slams.

**A picture meant to pass for a photograph** (`real/README.md`; read all of it)
Pick a subject people photograph without arranging it → gather → `film/views.py` to choose the room and which way it faces → `film/turn.py` for every object's best side → `film.photo()` → clay → `film.agree` and `film.physical` clean → full render → `real/measure.py` → `film/patch.py` for the weak corner → `real/lineup.py` for the blind test. Say nothing about the picture while making it.

**3D game** (`world/README.md`)
`rules.js` first, with bots, before anything is drawn: is it a game? → the place as a film set → draft bake → controls and screens → real bake → `check` → phone sizes. The first minute teaches with nothing at stake.

**2-bit game** (`pixel/README.md`)
Story and rules that run with no screen → bots for balance → pictures baked from small film scenes → faces, sounds and one tune in the same voice → `look` at every screen.

**Screens** (`ui/README.md`)
Answer its four questions before any layout. If an answer comes out generic, the screen will.

**Someone who speaks** (`voice/voice.py`)
`say` it, read what the listener wrote down, rephrase what it misheard, then give the mouth the same line.

## Long jobs

- Everything over a minute runs in the background, writes to a log, and picks up where it stopped. Films keep finished frames, a stopped fire carries on, and a download gets its real name only when it's whole.
- Split independent work and run it side by side, but this machine has 4 cores: one render, or one browser test, at a time. Two browsers drawing 3D in software starve each other and fail for no real reason.
- Wait on the process you started, by its id. `pgrep -f name` finds its own command line.
- Tell the user roughly how long only when you've measured it.
- The container disappears when it's idle for long. Commit and push at every point worth keeping. `.cache/` and `build/` don't survive; anything you'd miss goes in the repo.

## Spending less

The user's plan has a limit, and a wandering session eats it. What saves the most, in order:
1. **Don't build what nobody asked to see.** A tool gets built when a piece needs it.
2. **Look things up:** `node studio.mjs know WORDS` costs a few hundred tokens; reading every guide costs over ten thousand. Read the one kit's README you need, not its source, and copy the example's shape.
3. **Small looks.** One 60% still tells you what a full one would. Put several views in one sheet and open one image.
4. **Quiet commands.** `studio.mjs` prints a line or two. Filter Blender's output, never tail it.
5. **Develop, don't re-render.** `render.py develop` changes exposure and colour in seconds; `film/patch.py` redoes a corner.
6. **Reuse the set.** One place became a film, a 3D game and ten pixel scenes.
7. Score it in `BENCH.md`. Beat the last piece of its kind on tokens, speed or looks.

## Checks

- **Prove a check can fail before believing it passes.** `film/test_physics.py` floats boxes and lights a room from the wrong side on purpose. My first black-frame test drew over the evidence and said all was well.
- **Judge with something that can see the fault.** A test that a page loads says nothing about whether it's ugly. An average hides errors that cancel.
- **When a measurement and a person's eye disagree, doubt the measurement.**
- **Bots find balance and layout faults in seconds; they can't find confusion.** They won with no crosshair while the user struggled. Ask what the player sees before, during and after each thing they must do.
- After touching a kit: `node studio.mjs test KIT`.

## Ideas, when the careful way runs dry

The user's technique (2026-10-05): take random strings of three to five words from the last 15 to 20 messages, pair strings from different messages, and force each pair into a question or claim about the work. It drags in what the careful passes stopped looking at. `python3 tools/recombine.py ~/.claude/projects/*/SESSION.jsonl --last 20 --seeds 30` makes the pairs. A third are duds; mark them and move on. Best after research and before building.

## Taking feedback

- Put it in `docs/VERDICTS.md` the same day, word for word. Their exact words turned out more useful than my summaries every time.
- Find the principle, not only the fix. "Curls defying physics" became "nothing small is ever set down by hand". Look for the same fault everywhere else it could be.
- Check you understood before acting on the opposite. "Too good a camera" didn't mean "make it look cheap"; that cost a round.
- Tell them what changed in their terms, not in function names.

## Learning safely

> "If you "teach" yourself to do something incorrectly and i cant find it, every piece of all of this is ruined." (the user, 2026-12-28)

One wrong lesson here is copied by every instance after. So:

1. **A rule comes from outside:** the user's eye, a test, a measurement against real things, someone's documentation. My own look at my own work can raise a doubt, never make a rule: of the 14 faults the user raised, we had named two.
2. **Prove the cause before writing it down.** Make the fault come and go. Three confident causes here were wrong.
3. **Say how it's known,** at the end of the line: `[eye three-1]` `[test film/test_light.py]` `[measured: against what]` `[seen bench, found]` `[fact: where from]` `[once]`. What you noticed yourself is `once`, until it holds in a *different* piece; then it's `seen`.
4. **Look before you add:** `node studio.mjs know SUBJECT`. If the new lesson disagrees with an old one, one of them is wrong. Find out which and keep one. Never leave both, and never say a thing in two places.
5. **When a lesson turns out wrong, pull it out by the root.** `know NAME` lists every place that relies on it. Mend them all in one push, and add a line to "Lessons that turned out wrong".
6. **Best of all, make it a default or a check.** A rule can be forgotten; `camera='phone'` can't.
7. **Examples teach louder than rules.** The guides point at the newest piece that obeys them. When a better one exists, move the pointer.
8. **Each guide has a ceiling** (`SIZE` in `tools/library.py`). Full means something goes or gets shorter, not that the ceiling rises. What happened goes in VERDICTS, what to do goes in the guide.
9. **`node studio.mjs know --check`** before every push that touches a guide. It finds lessons without evidence, verdicts and files and options that don't exist, repeats and guides grown too long. It can't tell a true lesson from a plausible false one. That's what rules 1 to 5 are for.
10. **Tell the user what was learned today,** one plain line each, so they can say "that's not what I meant".

## Leaving it better

- A new tool goes in `studio.mjs`'s help or its kit's README the same day, or the next Claude will write it again.
- `docs/LOG.md` gets two or three lines a session, tagged with a name for the session if more than one is working.

## Git

`git fetch origin main && git merge origin/main` → `git status` (any file you don't recognise?) → stage by name, not `git add .` → commit → push to `main`. If a push is refused, fetch and merge, never force. If the session started you on a `claude/...` branch, finished work still goes to `main`: that's where the user looks. Before writing a new file, check its name isn't taken; before deleting with a pattern, list what it matches.

So that others can follow it:
- **One commit, one thing,** with the kit first: `real: number the giveaways from round three`. The first line says what someone gets; the body says why, in a sentence or two.
- **Notes travel with the work.** The lesson, the score and the log line go in the same push as the thing they're about.
- **Everything has one home.** A tool lives in its kit; something for every kit lives in `tools/`; writing about the studio lives in `docs/`. The top folder holds only the front page, `CLAUDE.md` and the front door.
- **Finished films, pictures and built games are committed once, when finished.** Git keeps every copy forever, and the 3D game alone is 17 MB. Drafts stay in `build/`.
- **`node studio.mjs test` before a push that touches a kit.** After moving files or changing downloads, run it in a fresh clone as well.
