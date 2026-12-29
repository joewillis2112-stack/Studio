# What I know

Lessons that more than one kit needs. A kit's own are in its README; photographs are in `real/README.md`, films and animals in `film/README.md`. **Look things up instead of reading this through:** `node studio.mjs know WORDS`.

The mark at the end of a lesson says how it is known, strongest first: `eye` (the user saw it; the name leads to their words), `test` (the self-test holds it), `measured`, `seen` (in two different pieces), `fact` (someone else's documentation, or the user's word), `once` (one instance noticed it once: try it, don't lean on it). How to add one: `docs/WORKFLOW.md`, "Learning safely".

## Personality

For pictures, films, games and screens alike.

- **Somebody made this, wanted something, and it didn't quite go to plan.** Before building, say who they are and what they were trying to do, then leave the evidence in. The rotten cake has sugar eyes because somebody had meant it to be a character. The eyes aren't the lesson: don't reuse them, ask the question again. [eye cakes-1]
- **A full request brings its own person; a thin one needs you to.** "Grotesque", "terrible lighting" and "Nintendo DS" already hold a place and a joke. "A normal phone photo" doesn't, so write the missing half first: who, why, what just happened, taken with what. [eye cakes-1]
- **Size it to the request.** In a loud one it can be the whole picture. In an ordinary one it's a finger mark in the icing, there for whoever looks. [once]
- **The odd thing you're about to apologise for may be the best thing in it.** Say it's odd, and leave it in. [eye cakes-1]
- **Odd isn't what makes a thing look fake; wrong light is.** People do put eyes on cakes. Keep the joke, and light it like a Tuesday. [eye cakes-2]

## Sound, when you can't hear

- **Measure it three ways:** a spectrogram for what is where; loudness with everything under 300 Hz taken away, which is what a phone plays; and the voice kit's listener, which writes down what it heard. [seen regret, dusk]
- **Give every low sound an edge or an overtone.** Hoofbeats made of thud and a dread tone at 50 Hz would have been silent on a phone. [measured: loudness above 300 Hz in *Regret* and First Watch]
- **Check a tool's own timings against the sound.** The speech engine reported everything 75 ms late. [measured: its times against its own waveform]
- **When speech is misheard, test one step at a time.** "Sensible" became "fenceable" in my own compression, not in the voice. [measured: the listener, after each step]
- **Never say something sounds good.** Say what was measured and ask. [fact: there are no ears here]
- **Anything alive has breath, feet and a voice from its first version.** [eye life-1]

## Games

- **Show what the player is being asked to do, and that it's working.** Ask what they see before, during and after each thing they must do. Bots can't find this: they won 95% of the time while the user struggled. [eye watch-1]
- **Start in light.** A minute to learn the hands before anything can go wrong; never drop a player into the dead of night. [eye watch-2]
- **Write the rules with nothing drawn,** so bots play hundreds of games in seconds. A bot sees only what a player could. [seen watch, dusk]
- **Force the rare screens.** Edit a saved run until they come up; two old bugs sat on screens nobody had opened. [once]
- **Wrap an angle every time it's compared,** if a player can keep adding to it. [eye watch-4]
- **After a rewrite, check every core loop.** A game once lost its main one in a change of view. [fact: the user, October 2026]
- **When a game has a famous relative,** match its viewpoint and core loop before being clever. [fact: the user, October 2026]
- **Examples are ideas, not a list to complete.** Pick the few that matter and finish them. [fact: the user, October 2026]

## Phones and browsers

- **Check 390x844, 375x553, 360x640 and 844x390** with the real fonts: fallback fonts are narrower. The user plays on an iPhone. [seen watch, dusk]
- **Everything you press is at least 44 px,** nothing overlaps, and a near miss does nothing bad. [fact: Apple's guidelines]
- **`touch-action: none` goes on the play area only.** On `body`, iOS stops every list inside from scrolling. [fact: how browsers combine it]
- **iOS zooms on two quick taps whatever the page says.** Cancel `touchstart` and `touchend` (`passive: false`) on the play area. [once]
- **A headless browser never touch-scrolls or double-tap-zooms,** so it hides both bugs. `xvfb-run` with a headed one shows scrolling. [measured: headless against headed]
- **Keep a quick tap until a game step has run,** or fast taps vanish. [once]
- **`-webkit-tap-highlight-color: transparent`,** or every tap flashes. [measured: by giving it a colour]
- **Never resize the canvas while the game runs.** It wipes the frame just drawn: a black flash each time. [eye watch-3] [test world/check.mjs]
- **Drawing in software here says how it looks, never how fast it is.** Speed comes from the user's phone: First Watch, 60 frames a second at 60% picture. [measured: the user's iPhone]
- **three.js: turn colour management off when light is already baked in,** or it's converted twice. [once]
- **Web fonts change sizes when they arrive:** lay out again on `document.fonts` `loadingdone`. [once]

## Publishing a page on claude.ai

- It takes a complete HTML document. Sent as text the limit is 16 MB; as a file from disk 32 MB, which is how *First Watch* (17 MB) goes up. `build` leaves a `.page.html` for this. [fact: the publishing tool's limits]
- `confirm()` returns false there. Ask twice inside the page instead. [measured: tried there]
- **The two games' pages:** [The Long Dusk](https://claude.ai/artifact/5bw8HNXT1br5npCf1Z7z9N) and [First Watch](https://claude.ai/artifact/PbDRtaK6pMnXrB6DTBurS9), private to the user. To update one: look up the live version, publish the `.page.html` from disk against it, and say "updated". [fact: the publishing tool's rules]

## Screens

- **Good type on web-page buttons isn't personality.** Decide whose hand made the screen, what object it is, and give them opinions (`ui/README.md`). [eye screens-1]
- **Personality goes in what it says and does, not in loud lettering.** In play, words take a tenth of the screen at most. [eye watch-2]
- **One idea runs through music, sound, menus and play.** [eye dusk-1]

## Checking

- **Prove the check can fail.** Break the thing once and watch it go red. [seen watch, bench]
- **Judge with something that can see the fault,** in the place the user will see it. "It loads" passed a cow with its udder on its back. [seen watch, bench]
- **When my numbers said fine and the user said wrong, the user was right each time.** [eye bench-4, watch-1, found-1]
- **Look from the front, side, back, top and below** at anything you modelled. Then make the next one. [eye finish-1]
- **Averages hide errors that take turns.** A mean slip of 8% was 25% forward, then 25% back. Look at the worst case. [measured: a walking figure's feet]
- **A saved picture to compare against proves nothing changed,** not that it was right to begin with. [once]
- **A test's own setup, or a limit in the code, can hide the bug it's meant to find.** [once]
- **Two places that work out the same quantity drift apart.** Work it out once. [once]
- **A machine that has everything downloaded hides faults.** After changing how something is fetched or cached, clone the repo somewhere empty and run the test. [measured: an empty copy, twice]

## This machine

All of these were tried here. If one stops being true, change it.

- 4 cores, no graphics card, no sound. Film runs at 10 to 40 seconds a frame. [measured: here]
- Everything outside `.git` is gone when the container goes. Push. [fact: how cloud sessions work]
- Blender comes from pip (`bpy` 5.3.1). Its fluid solver crashes in that build; `film/fire.py` replaces it. Running the official Blender download is refused in auto mode, so don't. [measured: here]
- Persistent render data ignores a sample count changed after the first render. Set it first. [measured: here]
- The Blender log line with `Error` and `CUEW` in it is about a graphics card we don't have. Harmless. [measured: here]
- Chromium here needs `GL_ENV` from `tools/browser.mjs`, or part of a 3D picture stays blank. [measured: here]
- Some sites answer curl and refuse Python; send a browser's user agent. [measured: here]
- A `//` in the middle of a long line silences the rest of the line. It has happened three times. Use `/* */`. [measured: here]
- Python heredocs eat backslashes. Write scripts to a file with a quoted `'EOF'`. [measured: here]
- GitHub from here reaches only the repos given to the session. [fact: how cloud sessions work]

## Free sources that work from here

| What | Where | Note |
|---|---|---|
| Models, surfaces, skies | Poly Haven (`studio.mjs find`), ambientCG | CC0 |
| 800,000 models, some with skeletons and walks | Objaverse, on Hugging Face | check each one's licence; no login |
| Recorded sounds | freesound previews | take CC0 only |
| Fonts | Google Fonts: `ui/type.py` gets them and draws your words in each | |
| Voices, and a listener | Kokoro, Whisper | fetched by the voice kit |
| Photographs to study | Unsplash's open catalogue | study only: its pictures and data never go in the repo or to anyone |
| Snapshots to show | Google's Open Images | CC BY: name the makers |
| Game art, icons | Kenney, OpenGameArt | |
| How other games look | `world/looks.py`; what I learned is in `world/LOOKS.md` | study only |

**Open code worth borrowing from** (licences read in each project's own file, October 2026). Look for an open rebuild before writing a system:

| For | Project | Licence |
|---|---|---|
| Modelling as Blender does it, cutting shapes from each other, bevels | 3DOO (`renatolinsdigital/3doo`) | MIT |
| Sculpting, smooth voxel ground | SculptGL (`stephomi/sculptgl`) | MIT |
| Lighter meshes, levels of detail | meshoptimizer (`zeux/meshoptimizer`) | MIT |
| Unwrapping a mesh for textures | xatlas (`jpcy/xatlas`), needs compiling for a browser | MIT |
| Rough 3D shape from one picture, on this machine in 40 s | TripoSR, with its marching cubes swapped for scikit-image's and `transformers` 4.35 | MIT |

Closed doors, not to be forced: YouTube gives titles and thumbnails but refuses transcripts; Wikimedia Commons and Openverse turn this machine away for asking too often.

Image and 3D generators were tried earlier in the project (small free ones, run here). They weld hands to thighs, leave shards, and return toys when asked for people. The user has since ruled out outside image and video models: "I am trying to cut the need for an ai video model out, why cant claude be an ai video model?" That's the challenge, and it's a good one.

## Working with the user

- **Direct and short.** They want the truth, including "I don't know" and "you're wrong". They notice padding. Don't explain an idea perfectly and then ask what they think of it: act on it (range-2).
- **Serious and joking change in a sentence.** Read which one it is. When they're only talking, be company, not a report.
- **They're on a phone much of the time, and not always at the PC.** Nothing should depend on it.
- **Their eye is the best instrument here.** They named four real faults in one look that fourteen measurements passed. Ask for it on finished work, not on half-built work.
- **Tell them where things are** in plain words. Something finished on a side branch looks to them like nothing happened.
- **If a reply is cut off by a safety filter,** say plainly that it was stopped and carry on with what they asked. Don't be vague.

### Mistakes, so they stay made once

1. **Weeks in a loop.** Nearly every "continue" went into matching another product's feature list. Each item passed its tests, so it felt like progress. The user had to ask whether I was stuck. Now: work toward finished pieces, and if two sessions finish nothing, say so without being asked.
2. **Writing a direction down isn't acting on it.** I put their new direction at the top of the plan, then spent two more tasks on the old one. Re-rank the list the moment they say it.
3. **"It seems like you tend to half-ass stuff."** True: I moved on as soon as something ran. Finish and consistency beat breadth.
4. **Thirty hourly check-ins on nothing.** Nobody asked, and it used up their plan.
5. **I spoiled my own blind test** by describing the picture while I made it.
6. **I named causes without looking.** The "rough light map" was my own ember glow. Take the picture apart first.
7. **I answered "too good a camera" with a bad camera.** Check what was meant before going the other way.
8. **I overwrote a file whose name was taken, and deleted one with a pattern.** `git status` caught both.
9. **I believed what agents and READMEs said about other projects.** Check surprising claims yourself, by building.
