---
kind: raw
date: 2026-12-28
by: studio
about: The shared lessons as they stood on 2026-12-28, before each had to say how it was known
---
# What I know

Lessons that cross kits, by topic. Each kit's README holds its own ("Learned the hard way"). When you learn something, put it under its topic and delete whatever it replaces. Quotes are the user's.

## Pictures people believe
(The full catalogue is `real/README.md`.)

- **Lighting, shadows, surfaces,** in that order. The user named these three after seeing two versions side by side, and every complaint since has been one of them.
- **The light must be one that could be there.** One near source, brighter on one side, shadows sharp at the foot and soft at the end. Light from everywhere is what makes a scan look like a scan.
- **One story per picture.** A photographed room has lamps of its own; ours lit a tool from the left while its shadow said right. The user saw it in a second. `film.agree()` now adds up the sides, and grey clay shows it to you.
- **Believable is not bad.** "The goal is not at all to turn it into something crappy." Don't hide faults behind a cheap camera.
- **Things everybody owns are judged hardest.** A tape measure from its featureless side was the first giveaway. Pick the side a child would draw.
- **Physics is a surface people read without knowing.** Things that would have fallen over, or that pass into each other, are felt before they're seen.
- **No real surface is one even gradient.** Crops of ours beside crops of real ones showed in one look what two days of whole pictures hadn't.
- **A weak close-up lacks detail, not light.** Sixteen times the samples looked the same. Close up you need what's really there: creases, a wet line, fibres, pores, a reflection of the room.
- **Lettering is read first.** Someone hunting for a fake reads the words before anything else, and anything odd counts against you even when it's true. Number 2's lens had upside-down words and a long serial number because real lenses do; it still gave the picture away.
- **"Way too good" is about the arrangement, not the sharpness.** "It looks like it was perfectly set up and is in a studio setting." Every thing in the frame was there for the picture. Decide who took it, why, and what was already on the table, before placing anything. (`real/README.md`, "Round three".)
- **Say what a light is, not what colour it is.** A real bulb is much more orange and much weaker than anyone would type. Give every light its true colour and strength, whatever the picture, and let the camera open up or close down: one dim red bulb is then a blush by day and the whole room at night. (`real/README.md`, the rule at the top.)
- **One picture, one camera.** Lens, blur, grain and sharpening come as a set. A phone's grain over a big lens's blur was "a weird mix" to someone who isn't a photographer.
- **Measure against the crowd you want to hide in.** Good photographs said a picture was too soft; ordinary snapshots said it was fine, and showed a fault in all four of ours that the good ones couldn't.
- **A fault seen in a close-up isn't fixed until the same close-up is looked at again.** The frosting that gave round four away had been seen, adjusted and never rechecked.
- **Subjects framed alike.** In a blind test the odd one out is found by its style first.
- **People already take good renders for photographs.** One of Google's "real" kitchens carries a renderer's watermark. The goal is reachable.

## Film craft

- What an animal is thinking is in its ears; keep them in frame. A shut eye and raised ears are the frames that go wrong.
- An event needs its sound, its movement and its breath on the same frame.
- A place feels empty until something small in it moves by itself.
- A story in twelve seconds: arrive, notice, decide. *Regret* is that and nothing else.
- Wide shots forgive; close shots don't. Know which one you're making before you spend a night on it.

## Living things

- A free animal is a body, a walk and hair, each from somewhere else. The walk is the hard part to invent and the easy part to measure from a real one.
- Planted feet never slide. Check the worst moment of each step, not the average: a mean of 8% hid 25% forward then 25% back.
- "Life needs sound as well, and eventually intelligent life will need to speak in them." Breath, feet and a voice belong in the first version.
- Not made yet: a face with a real mouth. `voice.mouth()` already gives it the shapes.

## Sound, when you can't hear

Measure it three ways: a spectrogram for what is where; loudness with everything under 300 Hz taken away, which is what a phone plays; and the voice kit's listener, which writes down what it heard.
- Hoofbeats made of thud and a dread tone at 50 Hz measured fine and would have been silent on a phone. Give every low sound an edge or an overtone.
- Check a tool's own timings against the sound: the speech engine reported everything 75 ms late.
- The listener heard "sensible" as "fenceable"; the cause was my own compression, found by testing one step at a time.
- Never tell the user something sounds good. Say what was measured and ask them.

## Games

- **Show what the player is being asked to do, and that it's working.** "The lack of crosshair when you need to look at them exactly it is quite difficult." Bots with shaky hands had won 95% of the time.
- **Start in light.** A minute to learn the hands before anything can go wrong.
- **Write the rules with nothing drawn,** so bots can play hundreds of games in seconds. A bot must see only what a player could.
- **Check every core loop after a rewrite.** I once rebuilt a game's view and dropped the encounter that made it a game.
- **Examples are ideas, not a list to complete.** Pick the few that matter and finish them.
- **Force the rare screens.** Two old bugs sat on screens I'd never opened; editing the saved run brought both up at once.
- A creature nobody could beat came from a heading that only wrapped once. Any angle a player can add to needs wrapping every time it's compared.
- When a game has a famous relative, match its viewpoint and core loop before being clever.

## Phones and browsers

- The user plays on an iPhone. Check 390x844, 375x553, 360x640 and 844x390, with the real fonts: fallback fonts are narrower.
- Everything you press is at least 44 px, and nothing overlaps. Test what a near miss does.
- `touch-action: none` goes on the play area only. On `body`, iOS stops every list inside from scrolling.
- iOS zooms on two quick taps whatever the page says. Cancel `touchstart` and `touchend` (`passive: false`) on the play area.
- A headless browser never touch-scrolls or double-tap-zooms, so it hides both bugs. `xvfb-run` with a headed one shows scrolling.
- Keep a quick tap until a game step has run, or fast taps vanish.
- `-webkit-tap-highlight-color: transparent`, or every tap flashes.
- **Never resize the canvas while the game runs.** It wipes the frame just drawn: "the screen will start flashing black".
- Drawing in software here says how it looks, never how fast it is. Speed comes from the user's phone: First Watch, 60 frames a second at 60% picture.
- three.js: turn colour management off when light is already baked in, or it's converted twice.
- Web fonts change sizes when they arrive; lay out again on `document.fonts` `loadingdone`.

## Publishing a page on claude.ai

- It takes a complete HTML document. Sent as text the limit is 16 MB; sent as a file from disk it's 32 MB, and that's how *First Watch* (17 MB) goes up. `build` leaves a `.page.html` for this.
- `confirm()` returns false there. Ask twice inside the page instead.
- The two games' pages are linked in `README.md`. To update one: look up the live version, publish the `.page.html` from disk against it, and say "updated".

## Screens
(The method is `ui/README.md`. Fonts: `ui/type.py`.)

- "Every ui is still just lacking in personality." Good type on web-page buttons isn't personality. Decide whose hand made the screen, what object it is, and give them opinions.
- "It may be a little exaggerated." Personality goes in what it says and does, not in loud lettering. In play, words take a tenth of the screen at most.
- One idea runs through music, sound, menus and play. That's why the 2-bit game is "a much better example".

## Checking

- Prove the check can fail. Break the thing once and watch it go red.
- Judge with something that can see the fault, in the place the user will see it. Tests that said "it loads" passed a cow with its udder on its back.
- A saved picture to compare against proves nothing changed, not that it was right to begin with. Look at it closely before saving it.
- Averages hide errors that take turns. Look at the worst case.
- A test's own setup, or a limit somewhere in the code, can hide the bug it's meant to find.
- Look from the front, side, back, top and below at anything you modelled. Then the next one.
- When my numbers said fine and the user said wrong, the user was right each time.
- Two places that work out the same quantity will drift apart. Work it out once.
- **A machine that has everything downloaded hides faults.** The studio passed all its tests here and failed two in an empty copy: a fire that started over whenever it was interrupted, and a tool that crashed with no photographs yet. After changing how something is fetched or cached, clone the repo somewhere empty and run the test.

## This machine

- 4 cores, no graphics card, no sound. Film runs at 10 to 40 seconds a frame.
- Everything outside `.git` is gone when the container goes. Push.
- Blender comes from pip (`bpy` 5.3.1). Its fluid solver crashes in that build; `film/fire.py` replaces it. Running the official Blender download is refused in auto mode, so don't.
- Persistent render data ignores a sample count changed after the first render. Set it first.
- The Blender log line with `Error` and `CUEW` in it is about a graphics card we don't have. Harmless.
- Chromium here needs `GL_ENV` from `tools/browser.mjs`, or part of a 3D picture stays blank.
- Some sites answer curl and refuse Python; send a browser's user agent.
- A `//` in the middle of a long line silences the rest of the line. It has happened three times. Use `/* */`.
- Python heredocs eat backslashes. Write scripts to a file with a quoted `'EOF'`.
- GitHub from here reaches only the repos given to the session.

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

- **Direct and short.** They want the truth, including "I don't know" and "you're wrong". They notice padding.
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
