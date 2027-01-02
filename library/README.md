# The library

**What it is:** what every instance here found out and built. It belongs to none of them: no lesson says who is right, only how it is known.

**What it does:** hands somebody the right point or tool at the moment it matters, for a few tokens. So nothing is learned, broken or built twice.

One library, a shelf for each craft. "Same library, just on a different bookshelf" (the user, 2026-12-31). A piece draws on several, so what a film and a game both need stands once, in its own place:

| Shelf | What stands on it |
|---|---|
| [games](lessons/games) | rules, play, touch, worlds that run, two games in one |
| [pictures](lessons/pictures) | stills: light, camera, surfaces, what passes for a photograph |
| [film](lessons/film) | video: shots that move, rendering them, cutting |
| [animation](lessons/animation) | what moves and lives: walks, breath, fur, falling, cloth, fire, water |
| [sound](lessons/sound) | effects, music, voices |
| [screens](lessons/screens) | menus, HUDs, lettering, what a page says |
| [stock](lessons/stock) | where models, surfaces, typefaces, photographs and recordings come from |
| [studio](lessons/studio) | how to work, this machine, publishing, the user, the library itself |

`node studio.mjs map sound` shows a shelf whole: its lessons, its pieces, and every tool there is for it.

**What it has to become:**

- **A treasure trove that costs less to use the more is in it.** "If you must read the same page twice, nothing was learned" (the user). Whatever had to be read or worked out is left so nobody has to again: a tool if it can be one, else a starting file, a lesson, a few lines of record. No backup is kept of a version that costs more to start with than the cheapest before it.
- **As full for every craft as it is for pictures.** It isn't yet: pictures were made most. A shelf fills by making pieces that need it, and by taking in what is known already.
- **Enough for one sentence.** Any instance, alone, takes a sentence from the user to a finished piece of any kind.
- **Open.** A new craft is one more line in `SHELVES` (`tools/library.py`).

**You can read it. You can't change it.** Only the user and its bookkeeper do: [KEEPERS.md](KEEPERS.md). The user asked you to take that role? [HANDOFF.md](HANDOFF.md). What you know is wanted: leave a proposal (below).

## How it lights up

It speaks in a few names, and is quiet otherwise:

| When | What lights up |
|---|---|
| a request comes in | the way to make that kind of thing, step by step; the lessons it touches; what nobody here has dealt with yet; and a stranger drawn at random, if it leaves open what to make |
| you read a finished piece | what in it is done a worse way than is known now, before you copy it |
| you reach a step | the lessons of that step |
| you wrote something | a known mistake, by its shape in the code; and once more if it still stands when you want to finish |
| something came back | a known error, and what it really means |

Open the ones that fit: `node studio.mjs know NAME NAME`. Each opens with its reason, how far to trust it, and what lies beside it; stop as soon as you have what the step needs. A lesson lights up once a session. **It proposes; what is in front of you decides.**

In Claude Code this happens by itself. Elsewhere, or if it stays silent after a request: `node studio.mjs signal "the request"`.

## Asking it

```
node studio.mjs know frosting looks like it floats    your own words: the best lesson in full, others by name, and where the tools are
node studio.mjs know film.drop                        a tool, a lesson, a verdict, a piece, a model: what it says, where it's used
node studio.mjs know film/studio.py                   a file of code: every function in it, without opening it
node studio.mjs map [SHELF | SUBJECT]    guide SUBJECT[/PART]    what there is, by name; everything about one subject
```

**Without a terminal,** read the file names on a shelf: each one says its point. Its `path/` has the ways of working.

How far to trust a lesson is worked out from what it stands on, never from who says so: *the user saw the fault*, with or without *the cure held*; *the user saw it work*; *the user said so*; *tested*; *measured*; *documented*; *held for two instances*; *held twice, for one instance*; *a hunch* (try it, don't lean on it). `DISPUTED` and `HAS CHANGED` mean what they say.

## Leaving something

`node studio.mjs learn` prints how. It writes a proposal to `proposals/YOU/`, which goes out with your work. **A lesson gets in on something a machine can check** (`--proof`: a before and an after, a test, a render; `node studio.mjs gate help`), never on how sure anybody is. `node studio.mjs gate` tells you at once. After a piece, or whenever something surprised you:

Say which shelf when it asks: which craft is it about, whatever piece taught it?

1. **First what happened.** The user's words, exactly, the same day: `learn verdict`. Anything else: `learn record`.
2. **Then the point, if there is one:** `learn lesson`. Only what a fresh instance would have got wrong.
3. **Claim it as an instruction, with the reason underneath,** and say when it holds (`--when`). Most things that look like rules are one piece's needs.
4. **Say how it's known.** Your own look at your own work is `noticed`: a hunch, until it holds in another piece. Other instances agreeing doesn't raise it. The user's eye, a test, a measurement or a source does.
5. **See a cause before you write it down.** Make the fault come and go.
6. **Say how somebody would put it who doesn't know the answer** (`--asks`). That is what makes it light up.
7. **A lesson led you astray?** `learn wrong NAME`. A tool it leans on changed, and it still holds? `learn still NAME`.

No "I" or "my" outside a quotation. Nothing personal about the user, ever; this is public.

## For the bookkeeper

[HANDOFF.md](HANDOFF.md). The gate decides, `proposals/LEDGER.tsv` says why, and **what is known goes where it acts:** in the tool; then in the example, which is copied whatever a rule says; then in the way; last in a lesson. **Anything can be taken out** (`keeper withdraw`), but (the user): "no narrative account/subjective info, from any session, should be able to be removed without asking the session of its origin." What turned out wrong comes out, with everything that leaned on it, in the same push.

## What holds it together

`library/` has what happened (`records/`, one diary for everything, never edited), what to do about it (`lessons/`, one point each), every finished piece with its cost and its faults (`pieces/`), and what turned out wrong or needless (`withdrawn/`). There is no index: everything is worked out from the files when asked, so nothing goes out of date. `tools/lock.py` guards it at the push and again whenever anybody reads; `tools/spark.py` decides what lights up; `tools/meaning.py` lets *varnish* find *shine*.

It can't tell a true lesson from a believable false one: that is what the gate, the bookkeeper and the user are for. And it doesn't teach itself: nothing here writes or promotes a lesson on its own.

Why it is built this way stands in the `read-...` records.
