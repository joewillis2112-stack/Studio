// Is the studio in working order? node studio.mjs test [film pixel world voice real library]   Under a minute once everything is downloaded.
// Each kit makes something small and the result is looked at, not just the exit code. Run it on a new machine, and after touching a kit.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const here = path.join(path.dirname(new URL(import.meta.url).pathname), '..'), py = path.join(here, '.cache/film/venv/bin/python'), out = path.join(here, 'build/test'); fs.mkdirSync(out, { recursive: true });
const run = (bin, args, secs = 170) => new Promise(done => { const p = spawn(bin, args, { cwd: here }); let t = ''; const stop = setTimeout(() => { t += `\nstopped after ${secs} s`; p.kill('SIGKILL'); }, secs * 1000); p.stdout.on('data', d => t += d); p.stderr.on('data', d => t += d); p.on('error', e => t += e.message); p.on('close', code => { clearTimeout(stop); done({ code, t }); }); });
const CHECKS = {
  library: [['the memory is sound', 'python3', ['tools/library.py', '--check'], /^the memory is sound/m], ['it answers, and catches planted mistakes', 'python3', ['tools/test_library.py'], /complaints find/]],
  pixel: [['a 2-bit game builds', 'node', ['pixel/build.mjs', 'long_dusk'], /KB/], ['bots play it, and a careful one can win', 'node', ['pixel/bots.mjs', 'long_dusk', '100'], /careful\s+wins ([2-9]\d|100)%/], ['it draws in a browser without errors', 'node', ['pixel/look.mjs', 'long_dusk', '-', path.join(out, 'pixel.png')], /no errors/]],
  world: [['a 3D game builds', 'node', ['world/build.mjs', 'long_dusk'], /MB/], ['bots play it', 'node', ['studio.mjs', 'world', 'long_dusk', 'bots', '10'], /steady\s+wins (9\d|100)%/], ['no black frames in a browser', 'node', ['world/check.mjs', 'long_dusk'], /^ok/m]],
  film: [['Blender draws a film frame', py, ['film/render.py', 'film/test_film.py', '--still', '12', '--size', '50', '--out', out], /^still 12/m], ['things fall, settle, and the lights agree', py, ['film/test_physics.py'], /^all well/m], ['a dim red bulb is a blush by day and the whole room at night', py, ['film/test_light.py', '12'], /: ok$/m]],
  voice: [['a voice speaks and a listener understands it', 'node', ['studio.mjs', 'say', 'The left mule has opinions.', '--voice', 'bf_emma'], /left mule has opinions/i, 600]],
  real: [['real photographs can be gathered', py, ['real/gather.py', 'table'], /table/, 400], ['a picture is measured against real ones', py, ['real/measure.py', 'film/films/bench.jpg'], /real photographs[\s\S]*grain/, 400]],
};
const want = process.argv.slice(2).filter(k => CHECKS[k]); let bad = 0;
if (!fs.existsSync(py)) { console.log('installing Blender (once, about 20 s)'); await run('bash', ['film/setup.sh'], 300); }
await Promise.all([['library', 'pixel', 'voice'], ['film', 'world', 'real']].map(async lane => { for (const kit of lane) if (!want.length || want.includes(kit)) for (const [say, bin, args, good, secs] of CHECKS[kit]) { const s = Date.now(), r = await run(bin, args, secs), ok = r.code === 0 && good.test(r.t); bad += !ok; console.log(`${ok ? 'ok  ' : 'FAIL'} ${kit}: ${say} (${((Date.now() - s) / 1000).toFixed(0)} s)${ok ? '' : '\n' + r.t.trim().split('\n').slice(-6).join('\n')}`); } }));
console.log(bad ? `${bad} FAILED` : 'the studio works'); process.exit(bad ? 1 : 0);
