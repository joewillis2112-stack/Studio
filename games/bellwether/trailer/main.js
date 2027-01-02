// Puts the shots together: one picture at a time for the eye, all of it at once for the ear. Opened by render.mjs.
import { Stage, clamp, mix, ease } from './stage.js';
import { shots, TUNE, CHORDS, BEAT, SIZE } from './shots.js';
import { dice, FIELDS } from '../src/rules.js';
import { Piece, knit, word, tuneBand, WOOL } from '../src/knit.js';
import { Sound } from '../src/sound.js';
const F = FIELDS[0], L = shots(), q = new URLSearchParams(location.search), W = +(q.get('w') || 1920), H = Math.round(W * 9 / 16), FPS = +(q.get('fps') || 30), u = W / 1920;
const hillC = Object.assign(document.createElement('canvas'), { width: W, height: H }), stage = new Stage(hillC), out = Object.assign(document.createElement('canvas'), { width: W, height: H }), g = out.getContext('2d'); document.body.append(out);
let R = dice(1); Math.random = () => R();
export const length = L.at(-1).at + L.at(-1).len;

const camAt = (K, t) => { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], k = ease(clamp((t - a[0]) / (b[0] - a[0]))); return { x: mix(a[1], b[1], k), y: mix(a[2], b[2], k), w: mix(a[3], b[3], k) }; };
const flowerAt = (S, i) => { const x = 240 + i * 38.5 + Math.sin(i * 2.4) * 7, row = TUNE[i][1]; return { x, y: S.L.Y((row + .5) / 10, x) + 3, row }; };

// ---------------------------------------------------------------- one shot, step by step
let now = null;
function open(n) {
  const o = L[n], S = o.set(...SIZE); R = dice(n * 7 + 3); stage.t = n * 11.3; S.light = o.light[0]; const K = typeof o.cams === 'function' ? o.cams(S) : o.cams; stage.shoot(S, K.map(c => ({ x: c[1], y: c[2], w: c[3] }))); stage.scarf = ['#c4412c', '#f3e8d0', '#2b3d69', '#dda32c', '#9a6298']; now = { n, o, S, K, t: -(o.pre || 0), rang: [] };
  if (o.lit !== undefined && !o.knit) TUNE.forEach((_, i) => { const f = flowerAt(S, i); stage.flowers.push({ x: f.x, y: f.y, t: -99, a: i * 1.9, lit: 0, s: S.L.big(.5) * 1.6, row: f.row, seed: .5 }); });
  while (now.t < -1e-6) tick(1 / FPS, true); return now;
}
function tick(dt, draw) {
  const { o, S } = now, t = now.t, say = (k, e = {}) => { const s = e.s; if (k === 'hears') return stage.hears(s); if (k === 'baa' && s) now.rang.push({ at: t + (e.in || 0), f: () => stage.talks(s, e.long || .62) }); if (k === 'bell' && e.w) stage.note({ ...e.w, x: e.w.x - S.me.face * 22 }); };
  S.t += dt; o.act(S, t, dt, say); for (const r of now.rang) if (!r.did && t >= r.at) { r.did = 1; r.f(); }
  if (o.lit !== undefined) TUNE.forEach(([b], i) => { const at = (b - o.lit) * BEAT; if (t >= at && t < at + dt) stage.light(i, 1); });
  if (draw) stage.show(dt, camAt(now.K, t), mix(o.light[0], o.light[1], clamp(t / o.len))); now.t += dt;
}

// ---------------------------------------------------------------- what is said, on bands of knitting
const bands = new Map(); function band(text, ground, figure) { const k = text + ground; let b = bands.get(k); if (!b) { const t = text.replace(/’/g, "'"), P = new Piece(word(t)[0].length + 8); P.teeth('char', ground).words(t, figure, ground, 1).teeth(ground, 'char'); b = { P, c: document.createElement('canvas') }; bands.set(k, b); } return b; }
function words(list, t, right) { const wide = right && list ? Math.max(...list[0].slice(2).map((s, i) => (word(s.replace(/’/g, "'"))[0].length + 8) * 7.4 + i * 34)) : 0; for (const [a, z, ...lines] of list || []) if (t > a && t < z + .4) lines.forEach((s, i) => { const b = band(s, i ? 'cream' : 'red', i ? 'red' : 'cream'), gauge = 7.4, k = clamp((t - a - i * .22) / .5), off = clamp((t - z - i * .06) / .32); if (k <= 0) return; knit(b.c, b.P, gauge, { dpr: u, upto: k >= 1 ? 1e9 : ease(k) * b.P.w }); const x = right ? 1920 - 110 - wide + off * off * 1500 : 96 - off * off * 1500, y = 1080 - 232 + i * 82 + Math.sin(t * 1.3 + i) * 1.5; g.save(); g.shadowColor = 'rgba(10,8,20,.45)'; g.shadowBlur = 14 * u; g.shadowOffsetY = 5 * u; g.translate((x + i * 34) * u, y * u); g.rotate(i ? .006 : -.008); g.drawImage(b.c, 0, 0); g.restore(); }); }

// The needles, close: the same tune, a stitch for every note
const wool = document.createElement('canvas'); function needles(t) {
  const notes = TUNE.slice(0, 15).map(([b, row]) => ({ row })), P = new Piece(74), k = TUNE.findIndex(([b]) => b > 12 + t / BEAT), on = k < 0 ? 15 : k, since = 12 + t / BEAT - TUNE[Math.max(0, on - 1)][0]; P.zig('indigo', 'cream').plain(1, 'cream').diamonds('gold', 'cream').plain(1, 'cream'); const B = tuneBand(notes, 0, 74, 1e9), y0 = P.rows.length; P.rows.push(...B.rows); P.plain(1, 'teal').zig('cream', 'teal').plain(2, 'teal');
  const x = (B.x[on - 1] ?? 0) + 3.4 * ease(clamp(since / .8)), gauge = 30, upto = x; const all = new Piece(74); all.rows = P.rows.map((r, y) => y < y0 || y >= y0 ? r : r); const q = knit(wool, all, gauge, { dpr: u, upto, needles: true });
  g.fillStyle = '#1b1626'; g.fillRect(0, 0, W, H); const cx = q.m + (upto + 1) * gauge, mid = q.H / 2; now.px = mix(now.px ?? cx, cx, .09); g.save(); g.translate(W * .60, H * .5); g.rotate(-.035 + Math.sin(t * BEAT * 20) * .002); g.drawImage(wool, -now.px * u, -mid * u); g.restore(); const v = g.createRadialGradient(W * .55, H * .5, H * .3, W * .5, H * .5, W * .68); v.addColorStop(0, 'rgba(20,10,30,0)'); v.addColorStop(1, 'rgba(16,8,26,.72)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
}
const sign = document.createElement('canvas'); let signP; function title(t) {
  signP ||= (() => { const P = new Piece(70), [a, b, c, d] = ['red', 'cream', 'indigo', 'gold']; return P.plain(1, a).zig(b, a).plain(1, a).teeth(d, a).plain(1, c).words('BELLWETHER', b, c, 2).plain(1, c).teeth(d, a).plain(1, a).flock(b, 'teal', 'char').plain(1, 'teal').teeth(a, 'teal').plain(2, a); })();
  const k = clamp((t - .1) / 1.9), q = knit(sign, signP, 19, { dpr: u, upto: k >= 1 ? 1e9 : k * 71, fringe: k >= 1 ? 5 : 0, needles: k < 1 }), sw = Math.sin(t * 1.5) * .006 * clamp(t - 1.6); g.save(); g.translate(W / 2, 90 * u); g.rotate(sw); g.shadowColor = 'rgba(4,4,20,.6)'; g.shadowBlur = 40 * u; g.shadowOffsetY = 16 * u; g.drawImage(sign, -q.W / 2 * u, 0); g.restore();
  if (t > 2.6) { const b = band('PLAY IT IN A BROWSER', 'cream', 'red'), r = clamp((t - 2.6) / .5), z = knit(b.c, b.P, 8.6, { dpr: u, upto: r >= 1 ? 1e9 : ease(r) * b.P.w }); g.drawImage(b.c, (W - z.W * u) / 2, 842 * u); }
}

// The picture at a moment. Shots are opened from their beginning, so ask for them in order
export function picture(i) {
  const T = i / FPS + 1e-6, n = Math.max(0, L.findLastIndex(o => T >= o.at)), o = L[n]; if (!now || now.n !== n || now.t > T - o.at + 1 / FPS + 1e-6) open(n); while (now.t <= T - o.at + 1e-6) tick(1 / FPS, true); const t = T - o.at;
  if (o.knit) needles(t); else { g.drawImage(hillC, 0, 0); if (o.title) { g.fillStyle = `rgba(8,8,28,${.35 * clamp(t)})`; g.fillRect(0, 0, W, H); title(t); } } words(o.words, t, o.side === 'right');
  const dark = Math.max(n === 0 ? 1 - clamp(T / .8) : 0, clamp((T - length + .9) / .8)); if (dark > 0) { g.fillStyle = `rgba(8,7,16,${dark})`; g.fillRect(0, 0, W, H); } return out;
}

// ---------------------------------------------------------------- all that is heard, written down before it is played
export async function ear(SR = 48000) {
  const ctx = new OfflineAudioContext(2, Math.ceil(length * SR), SR), s = new Sound({ bell: .8, music: .75, weather: .7 }).wake(ctx), E = []; const at = b => L[0].at + b * BEAT, start = n => L.find(o => o.name === n).at;
  for (const o of L) { const S = o.set(...SIZE), dt = 1 / 30, K = typeof o.cams === 'function' ? o.cams(S) : o.cams; for (let t = -(o.pre || 0); t < o.len; t += dt) { S.t += dt; const c = camAt(K, t); o.act(S, t, dt, (k, e = {}) => { if (t >= -.001 && k !== 'hears') E.push({ k, at: o.at + t + (e.in || 0), ...e, pan: e.pan ?? (e.s || e.x ? clamp(((e.s?.x ?? e.x) - c.x) / c.w * 1.5, -.8, .8) : 0), quiet: o.quiet, name: o.name }); }); } }
  for (const e of E) { const a = { at: Math.max(.02, e.at), pan: e.pan, gain: e.gain ?? 1 }; if (e.k === 'bell') { s.bell(e.midi, { ...a, gain: e.off ? .5 : e.name === 'first' || e.name === 'run' ? 1.15 : .85, send: e.name === 'first' ? .9 : .5 }); } else if (e.k === 'baa') s.baa(e.kind, { ...a, gain: a.gain * 1.5, midi: e.midi || 0 }); else if (e.k === 'curlew') s.curlew({ ...a, gain: 1.5 }); else if (e.k === 'howl') s.howl({ ...a, gain: 1.9 }); else if (e.k === 'growl') s.cry('growl', { ...a, gain: .34, bus: 'bell' }); else if (e.k === 'knock') s.knock({ ...a, midi: e.midi, gain: .9 }); }
  const step = (t, gain = .3, pan = 0) => { const v = s.env(gain, t, .008, .07), f = s.band(1900 + s.rnd() * 1300, .8); s.hiss(t, .2, f); f.connect(v); s.to(v, 'weather', pan, .08); };
  for (let t = .3; t < start('first') - .1; t += .46) step(t, .10 + t * .012, -.4); for (let t = start('first') + .02; t < start('first') + .01; t += .4) step(t); for (let i = 0; i < 46; i++) step(start('feet') + i * .054 + s.rnd() * .03, .16 + s.rnd() * .16, s.rnd() - .5); for (let t = start('run'); t < start('run') + 1.15; t += .24) step(t, .4, -.3);
  // wind: always there, least where the old ram is being waited for
  const air = (t, v) => { s.air.low.g.gain.setTargetAtTime(.15 * v, t, .5); s.air.low.b.frequency.setTargetAtTime(300 + 380 * v, t, .6); s.air.grass.g.gain.setTargetAtTime(.010 * v, t, .5); s.air.whistle.g.gain.setTargetAtTime(.25 * Math.max(0, v - .42), t, .6); }; air(0, .8); air(2.5, .6); air(4.2, .15); air(start('first') + 1.4, .5); air(start('low'), .3); air(start('ram'), .42); air(start('eyes'), .62); air(start('run') + 1.3, .2); air(start('lit'), .12);
  // under the rings: nothing for the first, then a held chord, then a harp that gets busier
  const H0 = F.home, chord = (b, c, n, g = 1) => s.pad([H0 - 24 + c[0], H0 - 12 + c[1], H0 - 12 + c[2]], { at: at(b), len: n * BEAT * .95, gain: g, bright: 850 }), harp = (b, c, n, g = 1) => { for (let i = 0; i < n * 2; i++) s.pluck(H0 - 12 + c[[0, 2, 1, 2, 0, 1, 2, 1][i % 8]] + (i % 8 > 4 ? 12 : 0), { at: at(b + i / 2), gain: (i % 2 ? .2 : .3) * g, pan: i % 2 ? .35 : -.35 }); s.pluck(H0 - 24 + c[0], { at: at(b), gain: .8 * g }); };
  const D = [0, 4, 7], G = [5, 9, 12], A = [7, 11, 14], Bm = [-3, 0, 4]; chord(8.5, D, 7.5, .6); chord(16, D, 4); harp(16, D, 4, .8); chord(20, G, 4); harp(20, G, 4, .9); chord(24, Bm, 4); harp(24, Bm, 4, 1); chord(28, A, 4, 1.1); harp(28, A, 3, 1.1);
  s.pluck(H0 - 24, { at: at(42), gain: .7 }); for (let t = start('eyes') + .3, g = .3; t < start('run') + 1.1; t += g > .7 ? .46 : .78, g += .075) { for (const [d, v] of [[0, 1], [.17, .6]]) { const e = s.env(.5 * g * v, t + d, .008, .2), o = s.osc('triangle', 300, t + d, .25, e); o.frequency.exponentialRampToValueAtTime(110, t + d + .15); s.to(e, 'music', 0, .12); const kn = s.env(1.2 * g * v, t + d, .002, .06), kb = s.band(620, 1.6); s.hiss(t + d, .07, kb); kb.connect(kn); s.to(kn, 'music', 0, .1); } } s.pad([38, 45, 46], { at: start('eyes'), len: start('run') + 1.0 - start('eyes'), gain: 1.1, bright: 420 });
  chord(56.2, D, 4, .9); chord(60, G, 2, .9); chord(62, A, 2, .9); for (let i = 0; i < 8; i++) s.pluck(H0 - 24 + [0, 7, 0, 7, 5, 12, 7, 14][i], { at: at(56 + i), gain: .55 }); s.owl({ at: start('lit') - .9, pan: .5 });
  const t0 = start('lit'), N = TUNE.map(([b, row], i) => ({ i, t: b * BEAT, beat: b, midi: F.notes[row], row })), tune = { notes: N, chords: CHORDS, beat: BEAT, bars: 7, len: 28 * BEAT, home: H0 }; s.play(tune, { at: t0, gain: 1.15, flock: ['ewe', 'ram', 'lamb'], timers: { setTimeout: () => 0, clearTimeout() { } } });
  const e = start('name'); [74, 78, 81].forEach((m, i) => s.bell(m, { at: e + i * .02, gain: .55, bus: 'music', soft: .3, send: .8 })); s.pad([38, 50, 54, 57], { at: e, len: 4.2, gain: 1.1, bright: 800 }); s.bell(69, { at: e + 2.05, gain: 1, send: .8 }); s.baa('lamb', { at: e + 3.7, gain: .7, pan: .35 }); s.baa('ram', { at: e + 4.5, gain: .5, pan: -.4 });
  const buf = await ctx.startRendering(), a = buf.getChannelData(0), b = buf.getChannelData(1), d = new Int16Array(a.length * 2); let peak = 0; for (let i = 0; i < a.length; i++) { peak = Math.max(peak, Math.abs(a[i]), Math.abs(b[i])); } for (let i = 0; i < a.length; i++) { const f = Math.min(1, (a.length - i) / (SR * .9)) * .94 / Math.max(peak, .94); d[2 * i] = a[i] * f * 32767; d[2 * i + 1] = b[i] * f * 32767; } return { d, peak, SR };
}
Object.assign(globalThis, { trailer: { picture, ear, length, FPS, L: L.map(o => ({ name: o.name, at: o.at, len: o.len })) } });
