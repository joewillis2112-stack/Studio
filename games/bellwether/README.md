# Bellwether

A short browser game. You're a shepherd on a hillside at dusk, bringing a scattered flock home before dark, with no dog, only a hand bell. Everything is made in code: drawn strokes and gradients, and Web Audio for every sound. No pictures, recordings, fonts or libraries are loaded.

**Play:** open `dist/bellwether.html` (one file, about 115 KB, works offline). Hold on the hill to walk, or use the arrow keys. Ring with the bell button or Space. Five fields, seven or eight minutes.

## How it works

- **The hill is the instrument.** The ten sheep tracks across it are the lines of a stave: low at the foot, high at the trees. Ring, and the track you stand on shakes like a string. Low notes carry far and pull gently; high ones are near and quick.
- **The flock comes to where the bell rang,** not to you. Lambs stop by the nearest ewe. The old ram wants telling twice. The black one goes the other way. The bellwether, on the last field, walks with you, and the rest follow him.
- **Every ring plants a harebell.** When the flock is in, they light up in the order you rang them and your tune plays back, on the beat and with chords under it.
- **Nan knits.** Every screen is a piece of one scarf, and each field's tune becomes its next band. Lose a field and it comes undone.
- No numbers on screen: the light is the clock, and a row of sheep is the count.

## Files

| | |
|---|---|
| `src/rules.js` | the game with nothing drawn: fields, sheep, wolves, the bell's reach |
| `src/draw.js` | the hill, painted once at four hours of the evening and faded between them; everything on it |
| `src/sound.js` | the instruments, the weather, and `arrange()`, which makes a tune of what was rung. Everything alive (five kinds of sheep, owl, curlew, wolf) comes from the studio's own set, `sound/palette.js`, and the build takes it along |
| `src/knit.js` | the stitches, the lettering, and a tune as a band of knitting |
| `src/game.js`, `style.css`, `index.html` | the evening from title to scarf |
| `build.mjs` | puts it all in `dist/bellwether.html` |

## Checks

- `node games/bellwether/tests/bots.mjs`: bots play 1,800 evenings on three shapes of screen. Doing nothing never wins, nor does ringing at the gate; herding the way people do does.
- `node games/bellwether/tests/sound.mjs`: every sound is there, none clips, none is lost on a phone's speaker, every tune comes home. With `--wav DIR` it keeps them as files, for `node studio.mjs hear`: does a listener who is told nothing call them what they are?
- `node games/bellwether/tests/play.mjs`: the whole evening in a real browser, as a phone and as a PC, with taps and keys.

## The trailer

`node games/bellwether/trailer/render.mjs` draws it one picture at a time and writes its sound: 64 s, `build/bellwether-trailer.mp4`, some six minutes. `--look 5.1,16,39 out.png` shows moments on one sheet, `--only ram,gate` draws some shots again, `--sound` only the sound, `--size 1280` a quick one.

- `shots.js`: who stands where, where the camera goes, what happens when. It counts in beats: every ring that is seen is a note of the tune at the end.
- `stage.js`: the game's own hill with a camera that can go close, painted again as sharp as the closest view needs. Its sheep and shepherd are redrawn for that: a foot on the ground goes back exactly as fast as the body goes forward, heads start late and go a little too far, the bell is drawn back before it swings.
- `main.js`: puts pictures, captions (knitted) and sound together.

A field is a few lines in `FIELDS` in `rules.js`: where the sheep are, where the fold is, the wall or beck, when the wolves come, and its ten notes.
