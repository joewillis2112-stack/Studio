// Bellwether's trailer, shot by shot. Every ring that is seen is a note of the tune that plays at the end: so all of it sits on one beat.
// A shot: { at, len, set(W, H) -> what is on the hill, cams [[time, x, y, width], ...], light [from, to], act(t, dt, say) }
import { start, ring, FIELDS, KINDS } from '../src/rules.js';
import { clamp, mix, ease } from './stage.js';
export const BEAT = .625, SIZE = [1067, 600];
const F = FIELDS[0], b = n => n * BEAT; // 96 to the minute
const P = (S, u, p) => ({ x: u * S.W, y: S.L.Y(p, u * S.W) });

// The evening's tune: [beat, row], in the order it is rung in the shots below, and then played back with everything under it
export const TUNE = [[0, 3], [2, 5], [3, 7], [4, 6], [5, 5], [6, 4], [7, 5], [8, 3], [10, 2], [11, 3], [12, 4], [13, 5], [14, 6], [15, 7], [16, 9], [20, 5]];
export const CHORDS = [[0, 4, 7], [5, 9, 12], [0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7], [0, 4, 7]];

// Puts a flock on a hill, everybody where they are told
function cast(n, who, { pen, me, seed = 3 } = {}) {
  const S = start(n, ...SIZE, { seed, pen }); S.T = 1e9; S.sheep = who.map(([kind, u, p, face = 1, o = {}], i) => ({ ...S.sheep[0], i, kind, ...P(S, u, p), vx: 0, vy: 0, st: 'graze', head: 0, face, s: (i * .37) % 1, a: null, turn: 1e9, say: 1e9, heed: 0, heedAt: -9, ...o }));
  if (me) Object.assign(S.me, P(S, ...me), { rang: -9, vx: 0, vy: 0, going: false }); else S.hide = true; S.t = 100; for (const w of S.wolves) w.born += 100; return S;
}
// Walks somebody along a line of places, [time, x, y], and turns them the way they go
function along(o, K, t) {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const [t0, x0, y0] = K[i], [t1, x1, y1] = K[i + 1], k = clamp((t - t0) / (t1 - t0)), last = i === K.length - 2, first = i === 0, e = first && last ? ease(k) : first ? k * k * (2 - k) * .5 + k * .5 * k + (k - k * k) * .5 : last ? 1 - (1 - k) * (1 - k) * .5 - (1 - k) * .5 : k;
  const x = mix(x0, x1, e), y = mix(y0, y1, e); if (Math.abs(x - o.x) > .05) o.face = Math.sign(x - o.x); o.x = x; o.y = y;
}
function walkMe(S, K, t, dt) { const m = S.me, x = m.x, y = m.y; along(m, K, t); m.vx = (m.x - x) / dt; m.vy = (m.y - y) / dt; m.going = Math.hypot(m.vx, m.vy) > 8; }

export function shots() {
  const out = []; let at = 0; const shot = (beats, o) => { out.push({ at: b(at), len: b(beats), from: at, ...o }); at += beats; };

  // 1. The hill, the light going, and nobody where they should be
  shot(8, { name: 'hill', light: [.99, .9], words: [[2.2, 7.4, 'GETTING DARK.', 'AND THEY’RE ALL STILL OUT.']],
    set: () => cast(0, [['ewe', .30, .42, -1], ['ewe', .62, .36], ['ewe', .70, .60, -1], ['ewe', .20, .68], ['ewe', .48, .76], ['lamb', .655, .37, -1], ['black', .84, .30], ['ram', .40, .20, -1]], { me: [.13, .16] }),
    cams: [[0, 533, 299, 1055], [5, 548, 318, 950]],
    act(S, t, dt, say) { walkMe(S, [[-1, 30, S.L.Y(.30, 30)], [9, 380, S.L.Y(.33, 380)]], t, dt); S.sheep[1].x += dt * 2.2; S.sheep[3].x -= dt * 1.6; if (t < dt) { say('curlew', { in: .5, pan: .5 }); say('baa', { kind: 'ewe', in: 2.9, pan: .5, gain: .25 }); say('baa', { kind: 'lamb', in: 3.5, pan: .2, gain: .25 }); } } });

  // 2. The shepherd stops, and rings. One note, and the whole track shakes with it
  shot(4, { name: 'first', light: [.88, .86], pre: 2.4,
    set: () => cast(0, [['ewe', .66, .47, -1]], { me: [.33, .35] }), cams: [[-3, 430, 372, 300], [0, 428, 370, 290], [b(1), 440, 366, 320], [b(4), 455, 360, 400]],
    act(S, t, dt, say) { const y = S.L.Y(.35, 395); walkMe(S, [[-2.4, 280, y + 10], [-.55, 395, y], [20, 395.01, y]], t, dt); rings(S, t, dt, say, [[0, 3]]); } });

  // 3. Somebody heard
  shot(4, { name: 'heard', light: [.86, .85], pre: 1,
    set: () => cast(0, [['ewe', .60, .50, -1, { chew: 0 }], ['ewe', .655, .535, 1]], {}), cams: [[0, 640, 300, 170], [1.2, 640, 297, 176], [2.5, 628, 299, 205]],
    act(S, t, dt, say) { const e = S.sheep[0], o = S.sheep[1]; once(S, t, .32, () => { e.st = 'listen'; e.look = 1; say('hears', { s: e }); }); once(S, t, .62, () => { o.look = .9; say('hears', { s: o }); }); e.chew = t > .95 && t < 1.25 ? 1 : 0; once(S, t, b(2), () => say('baa', { kind: 'ewe', s: e, midi: 57, gain: .95, pan: 0 }));
      e.tilt = t > .5 && t < 1.2 ? -.10 : 0; if (t > b(2) + .55) { e.st = 'called'; e.v = Math.min(44, (e.v || 0) + dt * 110); e.face = -1; e.x -= e.v * dt; e.y += e.v * .10 * dt; } if (t > b(3)) { o.face = -1; o.st = 'called'; o.v = Math.min(40, (o.v || 0) + dt * 90); o.x -= o.v * dt; } } });

  // 4. Ring, and they come to the sound. Cut on the beat; each time higher or lower on the hill, each time more of them
  const reap = (name, beats, rows, u, who, cams, o = {}) => shot(beats, { name, light: o.light || [.8, .76], pre: 1.2, words: o.words, cams, set: () => cast(o.n || 0, who, { me: [u, (rows[0][1] + .5) / 10] }),
    act(S, t, dt, say) { const m = S.me, go = o.go ? o.go(S) : [[-1.2, m.x - 1, m.y], [9, m.x - .9, m.y]]; walkMe(S, S.path ||= go, t, dt); rings(S, t, dt, say, rows); herd(S, t, dt, say, o.pace || 1); } });
  reap('low', 4, [[0, 5], [1, 7], [2, 6], [3, 5]], .44, [['ewe', .26, .62], ['ewe', .30, .50], ['ewe', .64, .70, -1], ['ewe', .68, .46, -1], ['lamb', .66, .52, -1], ['ewe', .58, .80, -1]], [[0, 470, 275, 520], [2.5, 470, 280, 470]],
    { go: S => [[-.3, 430, S.L.Y(.55, 430)], [b(.95), 462, S.L.Y(.75, 462)], [b(1.95), 480, S.L.Y(.65, 480)], [b(2.95), 500, S.L.Y(.55, 500)], [b(5), 500.1, S.L.Y(.55, 500)]], words: [[.25, 4.4, 'RING AND THEY COME', 'TO THE SOUND.']] });
  reap('down', 4, [[0, 4], [1, 5], [2, 3]], .52, [['ewe', .36, .44], ['ewe', .40, .58], ['ewe', .66, .56, -1], ['lamb', .69, .50, -1], ['ewe', .62, .34, -1], ['ewe', .44, .30]], [[0, 560, 345, 430], [2.5, 556, 356, 380]],
    { go: S => [[-.3, 560, S.L.Y(.45, 560)], [b(.95), 575, S.L.Y(.55, 575)], [b(1.95), 548, S.L.Y(.35, 548)], [b(5), 548.1, S.L.Y(.35, 548)]] });
  shot(4, { name: 'feet', light: [.74, .72], pre: 1.2, set: () => cast(0, [['ewe', .30, .30], ['ewe', .36, .345], ['lamb', .405, .30], ['ewe', .43, .36], ['ewe', .24, .34]], {}), cams: [[0, 420, 410, 205], [2.5, 520, 408, 205]],
    act(S, t, dt, say) { for (const s of S.sheep) { s.st = 'called'; s.look = .95; s.head = 1; const v = s.kind === 'lamb' ? 62 : 44 + s.i * 1.1; s.face = 1; s.x += v * dt; s.y = S.L.Y(s.p ??= S.L.P(s.x, s.y), s.x); if (s.kind === 'lamb') { const q = ((t + 9) % 1.25) / .44; s.hop = q < 1 ? Math.sin(q * Math.PI) * 11 : 0; s.land = q >= 1 && q < 1.35 ? Math.sin((q - 1) / .35 * Math.PI) : 0; } } bells(S, t, say, [[0, 2], [1, 3], [2, 4], [3, 5]]); once(S, t, .1, () => say('baa', { kind: 'lamb', s: S.sheep[2], gain: .7, midi: 74 })); } });
  reap('all', 4, [[0, 6]], .50, [['ewe', .33, .60], ['ewe', .38, .72], ['ewe', .41, .52], ['ewe', .60, .58, -1], ['ewe', .64, .70, -1], ['lamb', .58, .76, -1], ['lamb', .36, .64], ['ewe', .68, .62, -1]], [[0, 533, 268, 360], [2.5, 533, 272, 520]], { light: [.7, .66], pace: 1.15 });

  // 5. The old ram wants telling twice. The music stops for him
  shot(12, { name: 'ram', light: [.62, .58], pre: 1, quiet: true, side: 'right', words: [[3.6, 7.2, 'THE RAM WANTS', 'TELLING TWICE.']],
    set: () => cast(0, [['ram', .55, .42, -1]], { me: [.43, .42] }), cams: [[0, 545, 345, 255], [3.4, 545, 343, 245], [3.5, 548, 343, 242], [7.5, 535, 343, 262]],
    act(S, t, dt, say) { const r = S.sheep[0]; walkMe(S, [[-1, 458, S.L.Y(.42, 458)], [99, 458.1, S.L.Y(.42, 458)]], t, dt); S.me.face = 1; rings(S, t, dt, say, [[1, 0]], 57); once(S, t, b(1) + .35, () => { r.look = 1; r.st = 'listen'; say('hears', { s: r }); }); r.chew = t > b(3) && t < b(5.2) ? 1 : 0; r.shut = t > b(4) && t < b(4) + .32; once(S, t, b(5.6), () => { r.look = 0; r.st = 'graze'; });
      rings(S, t, dt, say, [[7.5, 0], [8, 0]], 57); once(S, t, b(8) + .3, () => { r.look = 1; r.st = 'called'; }); once(S, t, b(9), () => say('baa', { kind: 'ram', s: r, gain: 1, midi: 45, long: .9 })); if (t > b(10)) { r.v = Math.min(36, (r.v || 0) + dt * 60); r.x -= r.v * dt; } } });

  // 6. Then the eyes
  shot(4, { name: 'eyes', light: [.3, .24], pre: .2, quiet: true, fear: .35, set: () => { const S = cast(1, [], {}); S.wolves = [{ i: 0, x: 560, y: S.L.top(560) + 4, st: 'lurk', until: 1e9, born: 100.4, a: 2 }, { i: 1, x: 655, y: S.L.top(655) + 2, st: 'lurk', until: 1e9, born: 101.3, a: 4 }]; return S; }, cams: [[0, 600, 168, 250], [2.5, 600, 168, 222]],
    act(S, t, dt, say) { once(S, t, .15, () => say('howl', { pan: .3 })); } });
  shot(4, { name: 'lamb', light: [.24, .2], pre: 1, quiet: true, fear: .8, set: () => { const S = cast(1, [['lamb', .50, .80, -1]], {}); S.wolves = [{ i: 0, x: 628, y: S.L.Y(.90, 628), st: 'creep', until: 1e9, born: 91, a: 2, prey: S.sheep[0] }]; return S; }, cams: S => [[0, 575, S.L.Y(.87, 560), 240], [2.5, 562, S.L.Y(.86, 560), 190]],
    act(S, t, dt, say) { const l = S.sheep[0], w = S.wolves[0]; w.x -= dt * 15; w.y += dt * 2.6; once(S, t, .7, () => { l.look = 1; say('baa', { kind: 'lamb', s: l, gain: .8, midi: 76 }); }); once(S, t, 1.5, () => { l.face = 1; }); } });
  shot(4, { name: 'run', light: [.2, .2], pre: 1, fear: 1, quiet: true, set: () => { const S = cast(1, [['lamb', .50, .80, 1, { look: 1 }]], { me: [.30, .93] }); S.wolves = [{ i: 0, x: 588, y: S.L.Y(.875, 588), st: 'creep', until: 1e9, born: 91, a: 2, prey: S.sheep[0] }]; return S; }, cams: S => [[0, 480, S.L.Y(.90, 500), 340], [b(1.95), 508, S.L.Y(.90, 500), 290], [b(2.35), 512, S.L.Y(.88, 500), 380], [2.5, 512, S.L.Y(.88, 500), 384]],
    act(S, t, dt, say) { const w = S.wolves[0]; if (t < b(2)) w.x -= dt * 9; walkMe(S, [[-1, 255, S.L.Y(.95, 255)], [b(1.75), 487, S.L.Y(.93, 487)], [9, 487.1, S.L.Y(.93, 487)]], t, dt); rings(S, t, dt, say, [[2, 9]]); once(S, t, b(2) + .16, () => { w.st = 'flinch'; say('growl', { pan: .3 }); }); if (w.st === 'flinch') { w.x += dt * 105; w.y -= dt * 46; } } });

  // 7. In, one at a time, and the gate counts them
  shot(8, { name: 'gate', light: [.16, .1], pre: 1, set: () => { const S = cast(0, ['ewe', 'ewe', 'ram', 'ewe', 'lamb'].map((k, i) => [k, .5, .3, 1]), { pen: [.5, .10], me: [.60, .185] }); S.me.face = -1; return S; }, cams: [[0, 540, 478, 330], [5, 536, 488, 300]],
    act(S, t, dt, say) { walkMe(S, [[-1, 634, S.L.Y(.17, 634)], [99, 633.9, S.L.Y(.17, 634)]], t, dt); S.me.face = -1; const g = S.gate, f = S.fold; S.sheep.forEach((s, i) => { const late = i === 4, T = b(late ? 6.5 : 1 + i), lamb = s.kind === 'lamb', slot = [f.x + [44, 2, 22, -36, 3][i], f.y + [0, -6, 13, 3, 17][i]]; s.look = 1; s.st = 'called'; along(s, [[T - (late ? 2.5 : 4), g.x - 214, g.y - 84], [T - .62, g.x - 14, g.y - 30], [T, g.x + 1, g.y + 6], [T + .9, ...slot]], t); s.face = t > T + 1.5 + i * .13 && i % 3 === 0 ? -1 : 1; if (t > T + .9) s.look = i % 3 ? .3 : 1; const q = (t - T + .30) / .46, h = lamb ? 15 : 8; s.hop = q > 0 && q < 1 ? Math.sin(q * Math.PI) * h : 0; s.land = q >= 1 && q < 1.4 ? Math.sin((q - 1) / .4 * Math.PI) : 0; if (late) { const k = clamp((t - T + .08) / .34); s.perch = 47 * (1 - (1 - k) * (1 - k)) + Math.sin(k * Math.PI) * 7; } once(S, t, T, () => say('knock', { midi: F.home - 12 + [0, 4, 7, 12, 24][i] })); if (late) once(S, t, T + .62, () => say('baa', { kind: 'lamb', s, gain: .8, midi: 78 })); if (late) once(S, t, T - 1.1, () => say('baa', { kind: 'lamb', s, gain: .6, midi: 74 })); }); } });

  // 8. What was rung comes back. Every bell planted a flower, and they light in the order they were rung, like notes on ten lines
  const field = () => { const S = cast(0, [['ewe', .47, .055], ['ewe', .53, .05, -1], ['lamb', .505, .022, 1, { perch: 42 }], ['ewe', .455, .03, 1], ['ram', .545, .03, -1], ['ewe', .49, .07], ['lamb', .515, .065, -1]], { pen: [.5, .055], me: [.60, .11] }); S.me.face = -1; for (const s of S.sheep) { s.st = 'home'; s.look = .6 + (s.i % 3) * .2; } return S; }, still = (S, t, dt) => { S.me.face = -1; };
  shot(12, { name: 'lit', light: [.1, .06], pre: 2.5, lit: 0, words: [[.5, 5.2, 'EVERY RING', 'WAS A NOTE.']], set: field, cams: [[0, 268, 330, 190], [2, 330, 318, 230], [7.5, 590, 318, 330]], act: still });
  shot(8, { name: 'knit', light: [0, 0], pre: 0, lit: 12, knit: true, set: () => cast(0, [], {}), cams: [[0, 533, 330, 640], [5, 533, 330, 640]], act() { } });
  shot(8, { name: 'whole', light: [.05, .0], pre: 2.5, lit: 20, set: field, cams: [[0, 533, 335, 620], [5, 533, 303, 1055]], act: still });

  // 9. And its name
  shot(10, { name: 'name', light: [0, 0], pre: .2, title: true, set: () => cast(0, [], {}), cams: [[0, 533, 330, 640], [7.5, 533, 320, 620]], act() { } });
  return out;
}

export function once(S, t, at, f) { const k = at.toFixed(3) + f.toString().length; if (t >= at && !(S.did ||= new Set()).has(k)) { S.did.add(k); f(); } }
// Rings of the bell, on the beat, seen: [beat in the shot, row]
function rings(S, t, dt, say, L, midi) { const next = L.find(([at]) => b(at) > t); S.me.soon = next ? b(next[0]) - t : 9; for (const [at, row] of L) { const k = 'r' + at; if (t >= b(at) - .001 && !(S.did ||= new Set()).has(k)) { S.did.add(k); S.me.rang = S.t; const w = { x: S.me.x, y: S.me.y, cx: S.me.x, R: 230, p: .5, row, t: S.t, heard: new Set() }; S.waves.push(w); say('bell', { midi: midi || F.notes[row], row, w, x: S.me.x }); } } }
// and only heard, while we look at somebody else
function bells(S, t, say, L) { for (const [at, row] of L) { const k = 'b' + at; if (t >= b(at) - .001 && !(S.did ||= new Set()).has(k)) { S.did.add(k); say('bell', { midi: F.notes[row], row, off: 1 }); } } }
// Everybody who heard comes to where it rang, as in the game, but quicker off the mark: a trailer hasn't the time
function herd(S, t, dt, say, pace) {
  for (const w of S.waves) for (const s of S.sheep) { const d = Math.hypot(s.x - w.x, (s.y - w.y) * 1.25), at = w.t + d / 420; if (S.t >= at && !w.heard.has(s)) { w.heard.add(s); s.look = 1; if (s.st !== 'called') { say('hears', { s }); s.wait = S.t + .16 + (s.i % 3) * .09; if (s.i % 3 === 0) say('baa', { kind: s.kind, s, gain: .55, midi: F.notes[(s.i * 2) % 5] - 12, in: .2 }); } s.st = 'called'; s.tx = w.x; s.ty = w.y; } }
  for (const s of S.sheep) { let vx = 0, vy = 0; if (s.st === 'called' && S.t > s.wait) { const dx = s.tx - s.x, dy = s.ty - s.y, d = Math.hypot(dx, dy) || 1, v = KINDS[s.kind].pace * 1.15 * pace * clamp((d - 26) / 22); vx = dx / d * v; vy = dy / d * v; } for (const o of S.sheep) if (o !== s) { const d = Math.hypot(s.x - o.x, (s.y - o.y) * 1.6) || 1; if (d < 30) { vx += (s.x - o.x) / d * (30 - d) * 2.6; vy += (s.y - o.y) / d * (30 - d) * 1.6; } } const md = Math.hypot(s.x - S.me.x, (s.y - S.me.y) * 1.6) || 1; if (md < 30) { vx += (s.x - S.me.x) / md * (30 - md) * 4; vy += (s.y - S.me.y) / md * (30 - md) * 3; }
    s.vx += (vx - s.vx) * Math.min(1, dt * 7); s.vy += (vy - s.vy) * Math.min(1, dt * 7); s.x += s.vx * dt; s.y += s.vy * dt; if (Math.abs(s.vx) > 7) s.face = Math.sign(s.vx); }
  S.waves = S.waves.filter(w => S.t - w.t < 2.4);
}
