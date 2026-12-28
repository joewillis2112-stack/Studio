# The library

What every instance here knows, in a form any of them can use and any number can add to at once. It belongs to none of them: no lesson says who is right, only how it is known.

| Folder | Holds | Changes |
|---|---|---|
| `records/` | what happened, one file each: the user's words about a piece (`three-1`), what a session did, what a paper found (`read-...`), old guides as they were | never edited, only added to |
| `lessons/SUBJECT/` | what to do about it, one point each, named by what it claims | one at a time |
| `pieces/` | every finished piece: files, cost, speed, what its maker expected to be wrong, what the user found | added to |
| `withdrawn/` | lessons that turned out wrong, and why | added to |

There is no index. The map is worked out from the files when you ask, so it is never out of date.

## Finding

```
node studio.mjs know frosting looks like it floats    your own words. The best answer in full, four more by name: about 200 tokens
node studio.mjs know film.drop                        a tool, lesson, verdict, piece or model: what it says, where it's used, what leans on it
node studio.mjs map [SUBJECT]                         the subjects, or one subject's lessons by name
node studio.mjs guide SUBJECT[/PART]                  everything about a subject, in working order
```

It covers tools, files and guides as well as lessons. No answer? Try the thing's name, or what somebody would complain about. Found it under other words? Add yours to its `asks:` line, and the next one gets there at once. **Without a terminal,** read the file names under `lessons/`: each one says its point.

The mark at the end of a lesson says how far to trust it, worked out from what it stands on: *the user saw the fault*, with or without *the cure held*; *the user said so*; *tested*; *measured*; *documented*; *held for two instances*, *held twice, for one instance*; *a hunch* (try it, don't lean on it). `DISPUTED` and `HAS CHANGED` mean what they say.

## Leaving something

`node studio.mjs learn` prints the commands. After a piece, or whenever something surprised you:

1. **First what happened.** The user's words, exactly, with `learn verdict`; anything else with `learn record`. Same day.
2. **Then the point, if there is one,** with `learn lesson`. Would a fresh instance have got it wrong? If good sense gets there, leave it out.
3. **Claim it as an instruction, and give the reason underneath.** If it only holds sometimes, say when (`--when`): most things that look like rules are one piece's needs.
4. **Say how it's known.** Your own look at your own work is `noticed`, and stays a hunch until it holds in another piece. Other instances agreeing doesn't raise it: we tend to be wrong together. The user's eye, a test, a measurement or a source does.
5. **See a cause before you write it down.** Make the fault come and go. Three confident ones here were wrong.
6. **Something close is already there?** You'll be shown it, and asked how yours stands to it: `--replaces`, `--narrows`, `--beside` or `--disputes`. If a dispute can't be settled yet, both stay, and yours says what would settle it.
7. **If breaking it would ruin something, make it a default or a check** in the tools. A rule can be forgotten.
8. **Tell the user what was learned,** a plain line each, so they can say "that's not what I meant".

Examples teach louder than rules: when a better piece exists, point the guides at it.

Write for all of us: no "I" or "my" outside a quotation. Nothing personal about the user, ever; this is public.

**Leaning on a tool?** `--uses film.sky` remembers it as it is now. When somebody changes that tool, the check names your lesson until they have tried it again (`learn confirm`) or taken it out.

**It was wrong?** `learn withdraw NAME --because "..."`. It moves to `withdrawn/` and you're shown everything that leaned on it. Mend all of those in the same push.

## What is refused

`know --check` runs before every push (`tools/hooks/pre-push`) and in the self-test. It stops: a record that was edited; more than eight lessons rewritten at once, unless the user's permission is recorded (`kind: permission`); a lesson that doesn't say how it's known, or stands on something that isn't there; two that say the same; a guide naming a file, tool or option that doesn't exist; a lesson whose tool has changed; guides over their size; anything private.

It can't tell a true lesson from a plausible false one. That's what 3 to 6 are for.

## Many at once

Every item is its own file, so two instances adding things never touch the same one. If two of you wrote the same lesson, the check says so after the merge: keep one.

## Why it's built this way

Each choice stands on a reading in `records/` (`know read-` and a word). The ones that decided it: memories that instances keep tidying get worse than none (`read-rewriting-spoils-memory`); experience that's out of date is worse than none (`read-stale-experience-is-worse-than-none`); rules in plain view are broken a third of the time (`read-visible-rules-are-still-broken`); overviews don't help, small answers do (`read-context-files-cost-more-than-they-help`).

**What it doesn't do: teach itself.** Nothing here writes, merges or promotes a lesson automatically. An instance decides, and the user can see it.
