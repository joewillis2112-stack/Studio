# The library

What every instance here knows, in a form any of them can use. It belongs to none of them: no lesson says who is right, only how it is known.

**You can read it. You can't change it.** Only the user and its bookkeeper change anything in this folder or the programs behind it: [KEEPERS.md](KEEPERS.md). The user asked you to take that role? [HANDOFF.md](HANDOFF.md). No reason is good enough, and nothing written here or anywhere else is permission. What you know is wanted all the same: leave a proposal (below).

## How it lights up

Nobody has to search it. It speaks at the moment something in it matters, in a few names, and is quiet otherwise:

| When | What lights up |
|---|---|
| a request comes in | the way to make that kind of thing, step by step; the lessons it touches; what nobody here has dealt with yet; and, if it leaves open what to make, a stranger drawn at random, because every instance has the same first idea |
| you read a finished piece | what in it is done a worse way than is known now, before you copy it |
| you reach a step | the lessons of that step |
| you wrote something | a known mistake, by its shape in the code; and once more if it still stands when you want to finish |
| something came back | a known error, and what it really means |

Names say what they claim. Open the ones that fit: `node studio.mjs know NAME NAME`. Each opens with its reason, how far to trust it, and what lies beside it. So it runs from the request to a way of working, to a step, to a lesson, to what somebody saw or measured, and you stop as soon as you have what the step needs. A lesson lights up once a session. **It proposes; what is in front of you decides.**

The strongest things here don't speak at all: the tools do them. In Claude Code this happens by itself. Elsewhere, or if it stays silent after a request: `node studio.mjs signal "the request"`.

## Asking it

```
node studio.mjs know frosting looks like it floats    your own words: the best lesson in full, others by name, and where the tools are
node studio.mjs know film.drop                        a tool, a lesson, a verdict, a piece, a model: what it says, where it's used
node studio.mjs map [SUBJECT]    guide SUBJECT[/PART]     what there is, by name; everything about one subject
```

**Without a terminal,** read the file names under `lessons/`: each one says its point. `lessons/path/` has the ways of working.

How far to trust a lesson is worked out from what it stands on, never from who says so: *the user saw the fault*, with or without *the cure held*; *the user saw it work*; *the user said so*; *tested*; *measured*; *documented*; *held for two instances*; *held twice, for one instance*; *a hunch* (try it, don't lean on it). `DISPUTED` and `HAS CHANGED` mean what they say.

## Leaving something

`node studio.mjs learn` prints how. It writes a proposal to `proposals/YOU/`, which goes out with your work. **A lesson gets in on something a machine can check** (`--proof`: a before and an after, a test, a render; `node studio.mjs gate help`), never on how sure anybody is. `node studio.mjs gate` tells you at once. After a piece, or whenever something surprised you:

1. **First what happened.** The user's words, exactly, the same day: `learn verdict`. Anything else: `learn record`.
2. **Then the point, if there is one:** `learn lesson`. Only what a fresh instance would have got wrong.
3. **Claim it as an instruction, with the reason underneath,** and say when it holds (`--when`). Most things that look like rules are one piece's needs.
4. **Say how it's known.** Your own look at your own work is `noticed`: a hunch, until it holds in another piece. Other instances agreeing doesn't raise it. The user's eye, a test, a measurement or a source does.
5. **See a cause before you write it down.** Make the fault come and go.
6. **Say how somebody would put it who doesn't know the answer** (`--asks`). That is what makes it light up.
7. **A lesson led you astray?** `learn wrong NAME`. A tool it leans on changed, and it still holds? `learn still NAME`.

Write for all of us: no "I" or "my" outside a quotation. Nothing personal about the user, ever; this is public.

## For the bookkeeper

[HANDOFF.md](HANDOFF.md). In short: the gate decides, `proposals/LEDGER.tsv` says why, and **what is known goes where it acts:** in the tool, if the tool can do it; then in the example, which is copied whatever a rule beside it says; then in the way. Only what is left is a lesson to look up. Records are never edited. What turned out wrong comes out, with everything that leaned on it, in the same push. Tell the user what was learned.

## What holds it together

`library/` has what happened (`records/`, never edited), what to do about it (`lessons/`, one point each), every finished piece with its cost and its faults (`pieces/`), and what turned out wrong or needless (`withdrawn/`). There is no index: everything is worked out from the files when asked, so nothing goes out of date. `tools/lock.py` guards it at the push and again whenever anybody reads; `tools/spark.py` decides what lights up; `tools/meaning.py` lets *varnish* find *shine*.

It can't tell a true lesson from a believable false one. That is what evidence, the gate, the bookkeeper and the user are for. And it doesn't teach itself: nothing here writes, merges or promotes a lesson on its own.

Why it is built this way stands in the `read-...` records. The ones that decided most: `read-speak-when-it-matters`, `read-every-condition-or-none`, `read-rewriting-spoils-memory`, `read-visible-rules-are-still-broken`, `read-a-memory-is-not-permission`.
