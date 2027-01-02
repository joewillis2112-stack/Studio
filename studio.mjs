#!/usr/bin/env node
// Claude Studio's front door. Prints little on purpose: every line it prints is a line some Claude has to read.
import { spawnSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const here = path.dirname(new URL(import.meta.url).pathname), py = path.join(here, '.cache/film/venv/bin/python'), build = path.join(here, 'build');
process.stdout.on('error', () => process.exit(0));  // somebody only wanted the first lines (| head)
const [cmd, name, ...rest] = process.argv.slice(2), has = k => rest.includes('--' + k), opt = (k, d) => { const i = rest.indexOf('--' + k); return i >= 0 ? rest[i + 1] : d; };
const HELP = `node studio.mjs ...
  setup                              Blender (pip, free) and three small packages; under a minute, once
  start                              first thing in a session: who pushed what lately, what's next (Claude Code runs it by itself)
  signal "REQUEST"                   what a request lights up in the library (Claude Code runs this too)
  know WORDS | NAME NAME | FILE      what is already known: a fault, a tool, a thing, what the user said; what is in a file of code
  map [SHELF|SUBJECT] | guide SUBJECT   what there is to know, by name (shelves: games pictures film animation sound screens stock studio); everything about one subject
  learn ...                          leave what you found out, as a proposal; alone, it says how
  gate [FILE]                        does a proposal get into the library? It decides, and says why. Anybody can ask
  keeper ...                         the bookkeeper's desk (library/HANDOFF.md: how a session takes that role)
  spent                              what this session cost so far, where it went, and what would make it cheaper
  test [games film sound pixel world voice real ui library] is everything in working order?
  py film/turn.py ID ...             any of the Python tools the guides name, with the studio's own Python
  find WORDS [--kind models|hdris|textures]   Poly Haven's CC0 library: ids and a contact sheet to look at
  new photo|film|screen NAME "WHAT WAS ASKED"               a file to start from: camera, lights, room, falling and wear are right in it already
  film NAME --still 40[,80] [--size 60] [--samples 10]     look before you render
  film NAME --render [--frames 1-120]                      in the background; carries on where it stopped
  film NAME --status
  film NAME --cut [--sound "wind=.4 fire=.8 crickets=.3"] [--frames 1-120]    frames to build/film/NAME.mp4
  screen FILE.html [out.png] [--tap "WORDS"]               a menu, HUD or page at four phone sizes in one picture, and what is wrong with it (ui/README.md)
  pixel NAME build | bots [games] | look SCRIPT.js [out.png]     2-bit games (pixel/README.md)
  say "WORDS" [--voice am_michael] [--speed .92] [--out x.wav] | voices      free speech, with the time of every sound (voice/voice.py)
  sounds [NAME ...] [--seed 1,2] [--loop]                  sounds by name, made from nothing: ewe owl rain coin knock ... as .wav files; a game or a film calls them itself (sound/palette.js)
  moves film/films/NAME.py | walk.glb [--loop]           what is wrong with a movement, for somebody who only sees stills: sliding feet, jumps, loops that don't meet (film/moves.py; a game: tools/track.mjs)
  hear FILE [FILE ...] [--like "a bell; a frying pan"]      what a sound is, for somebody who can't hear: its name, notes, faults, and a picture to look at (sound/ear.py)
  world NAME bake [--draft] [--only set,light,...] | pack | build | check | bots [nights] | look SHOTS.mjs [out.png] [--phone]     3D games (world/README.md)`;
const WORTH = /^(?!Fra:|\d\d:\d\d|.*CUEW|Saved:|\s*$)/;  // everything but Blender's own chatter. (A list of what to let through once hid what the lights, the physics and the camera had to say: 2026-12-29)
// Runs a tool and passes on only the lines worth reading, as they come; when it fails, the end of everything it said.
const run = (bin, args, keep) => new Promise(done => {
  const p = spawn(bin, args, { cwd: here, stdio: ['inherit', 'pipe', 'pipe'] }), all = [];
  const read = s => { let rest = ''; const line = l => { all.push(l); if (!keep || keep.test(l)) console.log(l); }; s.setEncoding('utf8').on('data', d => { const L = (rest + d).split('\n'); rest = L.pop(); L.forEach(line); }).on('end', () => rest && line(rest)); };
  for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.once(sig, () => { p.kill(); process.exit(1); });  // stopped: nothing is left running behind
  read(p.stdout); read(p.stderr); p.on('error', e => { console.log(e.message); process.exit(1); });
  p.on('close', code => { if (code) { if (keep) console.log(all.filter(l => !/^\d\d:\d\d|Fra:|CUEW/.test(l)).slice(-12).join('\n')); process.exit(1); } done(); });
});
const needPackages = async () => { if (!fs.existsSync(path.join(here, 'node_modules/three'))) await run('npm', ['install', '--no-audit', '--no-fund'], /added|ready/); };
const needBlender = async () => { if (!fs.existsSync(py)) await run('bash', ['film/setup.sh'], /ready/); };

// Whoever uses the studio at all has the check that runs before a push.
try { if (!/hooksPath/.test(fs.readFileSync(path.join(here, '.git/config'), 'utf8'))) spawnSync('git', ['-C', here, 'config', 'core.hooksPath', 'tools/hooks']); } catch {}

if (cmd === 'test') { await needPackages(); process.exit(spawnSync('node', ['tools/check.mjs', name, ...rest].filter(Boolean), { cwd: here, stdio: 'inherit' }).status); }
else if (cmd === 'setup') { await needPackages(); await run('bash', ['film/setup.sh'], /ready/); }
else if (cmd === 'py' && name) { await needBlender(); await run(py, [name, ...rest], WORTH); }
else if (cmd === 'know' && name) await run('python3', ['tools/library.py', name, ...rest]);
else if (['start', 'signal'].includes(cmd)) process.exit(spawnSync('python3', ['tools/spark.py', ...(cmd === 'start' ? ['start'] : []), name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (['map', 'guide'].includes(cmd)) process.exit(spawnSync('python3', ['tools/library.py', cmd, name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (cmd === 'spent') process.exit(spawnSync('python3', ['tools/spent.py', name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (cmd === 'new') process.exit(spawnSync('python3', ['tools/new.py', name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (cmd === 'gate') process.exit(spawnSync('python3', ['tools/gate.py', name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (['learn', 'keeper'].includes(cmd)) process.exit(spawnSync('python3', ['tools/learn.py', ...(cmd === 'keeper' ? ['keeper'] : []), name, ...rest].filter(x => x !== undefined), { cwd: here, stdio: 'inherit' }).status);
else if (cmd === 'find') { await needBlender(); await run(py, ['film/find.py', name, opt('kind', 'models')]); }
else if (cmd === 'say' && name) { await needBlender(); await run(py, ['voice/voice.py', 'say', name, ...rest]); }
else if (cmd === 'sounds') await run('node', ['sound/make.mjs', name, ...rest].filter(x => x !== undefined));
else if (cmd === 'moves' && name) { await needBlender(); await run(py, ['film/moves.py', path.resolve(process.cwd(), name), ...rest], WORTH); }
else if (cmd === 'hear' && name) { await needBlender(); await run(py, ['sound/ear.py', ...[name, ...rest].map(x => /\.\w{2,4}$/.test(x) ? path.resolve(process.cwd(), x) : x)]); }
else if (cmd === 'voices') { await needBlender(); await run(py, ['voice/voice.py', 'voices']); }
else if (cmd === 'film' && name) {
  await needBlender(); const film = `film/films/${name}.py`, dir = path.join(build, 'film', name), frames = () => fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => /^frame_\d+\.png$/.test(f)) : [];
  const pass = ['size', 'samples', 'frames'].flatMap(k => opt(k) ? ['--' + k, opt(k)] : []);
  if (opt('still')) await run(py, ['film/render.py', film, '--still', opt('still'), ...pass], WORTH);
  else if (has('render')) { fs.mkdirSync(dir, { recursive: true }); const log = fs.openSync(path.join(dir, 'log.txt'), 'w'); spawn('nice', ['-n', '10', py, 'film/render.py', film, ...pass], { cwd: here, detached: true, stdio: ['ignore', log, log] }).unref(); console.log(`rendering in the background: studio.mjs film ${name} --status`); }
  else if (has('status')) { const f = frames(), t = f.map(x => fs.statSync(path.join(dir, x)).mtimeMs).sort((a, b) => a - b), n = Math.min(10, t.length - 1); console.log(`${f.length} frames` + (n > 0 ? `, ${((t.at(-1) - t.at(-1 - n)) / n / 1000).toFixed(0)} s each lately` : '')); }
  else if (has('cut')) {
    const fps = +opt('fps', 24), [lo, hi] = (opt('frames') || `1-${frames().length}`).split('-').map(Number), secs = (hi - lo + 1) / fps, wav = path.join(build, 'film', name + '.wav'), out = path.join(build, 'film', name + '.mp4');
    if (opt('sound') === 'film') await run(py, ['film/foley.py', film, wav]); else if (opt('sound')) await run(py, ['film/sound.py', wav, String(secs), ...opt('sound').split(' ')]);  // 'film': its own cues
    // A little of the lens and the film: glow round the lights, a soft vignette, grain, and fades.
    const look = `split[a][b];[b]gblur=sigma=14,curves=all='0/0 0.6/0 1/0.55'[g];[a][g]blend=all_mode=screen,vignette=angle=0.26,noise=alls=3:allf=t,fade=t=in:d=0.5,fade=t=out:st=${secs - .5}:d=0.5,scale=1920:-2:flags=lanczos,format=yuv420p`;
    await run('ffmpeg', ['-y', '-v', 'error', '-framerate', String(fps), '-start_number', String(lo), '-i', path.join(dir, 'frame_%04d.png'), ...(opt('sound') ? ['-i', wav, '-c:a', 'aac', '-b:a', '160k'] : []), '-frames:v', String(hi - lo + 1), '-filter_complex', `[0:v]format=gbrp,${look}[v]`, '-map', '[v]', ...(opt('sound') ? ['-map', '1:a'] : []), '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-movflags', '+faststart', out]);
    console.log(`${out}  ${secs.toFixed(1)} s, ${(fs.statSync(out).size / 1e6).toFixed(1)} MB`);
  } else console.log(HELP);
} else if (cmd === 'screen' && name) { await needPackages(); await run('node', ['ui/screen.mjs', path.resolve(process.cwd(), name), ...rest]);
} else if (cmd === 'pixel' && name) {
  await needPackages();
  const [what, ...more] = rest;
  if (what === 'build') await run('node', ['pixel/build.mjs', name]); else if (what === 'bots') await run('node', ['pixel/bots.mjs', name, ...more]); else if (what === 'look') await run('node', ['pixel/look.mjs', name, ...more]); else console.log(HELP);
} else if (cmd === 'world' && name) {
  await needPackages();
  const [what, ...more] = rest;
  if (what === 'bake') { await needBlender(); await run(py, ['world/bake.py', name, ...more], /^(\[ *\d+s\]|look over|drop:|physics:|light:)/); } else if (what === 'pack') await run(py, ['world/pack.py', name]); else if (what === 'build') await run('node', ['world/build.mjs', name]); else if (what === 'bots') await run('node', [`world/games/${name}/bots.mjs`, ...more]); else if (what === 'look') await run('node', ['world/look.mjs', name, ...more]); else if (what === 'check') await run('node', ['world/check.mjs', name]); else console.log(HELP);
} else console.log(HELP);
