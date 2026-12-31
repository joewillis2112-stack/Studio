// Sounds by name, made from nothing, for a film and a game alike: plain samples, so the same line works in a browser and in node.
//   import { make, NAMES } from '../sound/palette.js'      const x = make('ewe', { seed: 3 }, 48000)      a Float32Array, peak about 0.9, ready for an AudioBuffer
//   node sound/palette.js ewe lamb --seed 3 --out build/sounds       the same as .wav files, for film/foley.py or `studio.mjs hear`
// A sound gets a name here when the ear, told nothing, calls it that too: sound/test_ear.py asks again.
const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const dice = seed => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };
// A line that wanders: a new value `rate` times a second, joined smoothly. -1 to 1.
const drift = (rnd, rate, secs) => { const p = Array.from({ length: Math.ceil(secs * rate) + 3 }, () => rnd() * 2 - 1); return t => { const x = Math.max(0, t * rate), i = Math.min(p.length - 2, x | 0); return mix(p[i], p[i + 1], smooth(0, 1, x - i)); }; };
const finish = (x, peak = .9) => { let m = 1e-9; for (const v of x) m = Math.max(m, Math.abs(v)); const n = Math.min(x.length, 200); for (let i = 0; i < x.length; i++) x[i] *= peak / m * Math.min(1, i / 60, (x.length - 1 - i) / n); return x; };

// A throat. The folds give a buzz with every overtone and some breath in it; the mouth lets through what fits its shape.
//   f: pitch over time, t in 0..1 of the call; mouth: [[Hz, width, gain], ...] over time; shake: how fast and deep it trembles; rasp: every other beat weaker; breath: noise
function throat(R, rnd, { secs, f, mouth, loud, shake = [8, .5, .03], rasp = .2, breath = .3, tilt = 1, jitter = .012 }) {
  const n = Math.round(R * secs), x = new Float32Array(n), wob = drift(rnd, 26, secs), slow = drift(rnd, 3, secs), sp = rnd() * TAU, H = 64, z = [], step = 48; let ph = 0, beat = 1, tr = sp;
  let M = mouth(0), amp = new Float64Array(H + 1), next = new Float64Array(H + 1), f0 = f(0);
  const shape = (hz, M) => { let s = 0; for (const [c, w, g] of M) { const d = (hz - c) / w; s += g / (1 + d * d); } return s; };
  const load = (a, f0, M) => { for (let k = 1; k <= H; k++) { const hz = k * f0; a[k] = hz < R * .45 ? shape(hz, M) / k ** tilt : 0; } };
  load(next, f0, M); for (let i = 0; i < n; i++) {
    const t = i / R, u = i / n; if (i % step === 0) { amp.set(next); M = mouth(u); f0 = f(u); load(next, f0, M); }
    const k_ = (i % step) / step; tr += TAU * shake[0] * (1 + .25 * slow(t)) / R; const s = Math.sin(tr), hz = f0 * (1 + shake[2] * s + jitter * wob(t)), was = ph; ph += TAU * hz / R; if (Math.floor(ph / TAU) !== Math.floor(was / TAU)) beat = beat > .99 ? 1 - rasp * (.6 + .8 * rnd()) : 1;
    let v = 0; for (let k = 1; k <= H; k++) { const a = amp[k] + (next[k] - amp[k]) * k_; if (a > 1e-4) v += a * Math.sin(k * ph); }
    const puff = (rnd() * 2 - 1) * breath * (.35 + .65 * (.5 + .5 * Math.cos(ph))); let w = 0; for (let j = 0; j < M.length; j++) { const [c, b, g] = M[j], q = z[j] ||= [0, 0], r = Math.exp(-Math.PI * b * 1.6 / R), y = puff * g * (1 - r) * 2.2 + 2 * r * Math.cos(TAU * c / R) * q[0] - r * r * q[1]; q[1] = q[0]; q[0] = y; w += y; }
    x[i] = (v * beat + w * 3) * loud(u) * (1 - shake[1] * (.5 + .5 * s)); }
  return x;
}

const sheep = (base_, secs_, size_, o_ = {}) => (R, rnd, more = {}) => { const { base = base_, secs = secs_, size = size_, open: gape = 1, ...o } = { ...o_, ...more }; const len = secs * (.85 + .3 * rnd()), b = base * (.94 + .12 * rnd()), top = .06 + .05 * rnd();
  return throat(R, rnd, { secs: len, f: u => b * (1 + top * Math.sin(Math.PI * clamp(u * 1.3)) - .16 * smooth(.7, 1, u)), loud: u => smooth(0, .09, u) * (1 - smooth(.72, 1, u)),
    mouth: u => { const open = smooth(.02, .16, u) * (1 - .5 * smooth(.8, 1, u)); return [[mix(300, 780, open * gape) * size, 130, 1], [mix(1100, 1750, open * gape) * size, 190, .75 * open + .08], [2650 * size, 260, .55 * open + .03], [3700 * size, 380, .35 * open], [5200 * size, 700, .16 * open]]; }, shake: [8.5, .55, .028], rasp: .35, breath: .5, tilt: .55, jitter: .02, ...o }); };

// (Numbers found by trying variations until two listeners who don't know each other both said sheep; then tried on calls neither had heard: 2026-12-31.)
const MAKE = {
  ewe: sheep(186, 1.02, 1.05, { open: .75, shake: [9.4, .52, .04], rasp: .33, breath: .3, tilt: .4, jitter: .034 }),
  lamb: sheep(385, .82, 1.2, { open: .8, shake: [10, .48, .04], rasp: .42, breath: .13, tilt: .4, jitter: .025 }),
  ram: sheep(106, 1.2, .8, { open: .8, shake: [10.1, .5, .03], rasp: .35, breath: .13, tilt: .5, jitter: .022 }) };
export const NAMES = Object.keys(MAKE);
export function make(name, { seed = 1, ...o } = {}, rate = 48000) { if (!MAKE[name]) throw new Error(`no sound called ${name}. There are: ${NAMES.join(' ')}`); return finish(MAKE[name](rate, dice(seed + 7), o)); }

if (typeof process !== 'undefined' && process.argv?.[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  const fs = await import('node:fs'), a = process.argv.slice(2), opt = (k, d) => a.includes('--' + k) ? a[a.indexOf('--' + k) + 1] : d, dir = opt('out', 'build/sounds'), names = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')); fs.mkdirSync(dir, { recursive: true });
  if (!names.length) console.log(NAMES.join(' '));
  for (const n of names) for (const seed of String(opt('seed', '1')).split(',')) { const R = 48000, x = make(n, { seed: +seed }, R), b = Buffer.alloc(44 + x.length * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + x.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(R, 24); b.writeUInt32LE(R * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(x.length * 2, 40); x.forEach((v, i) => b.writeInt16LE(Math.round(v * 32767), 44 + i * 2)); const f = `${dir}/${n}-${seed}.wav`; fs.writeFileSync(f, b); console.log(f, (x.length / R).toFixed(2) + ' s'); }
}
