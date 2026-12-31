// Bellwether: the rules, with nothing drawn and nothing heard. Played by the game and by tests/bots.mjs.
// The world is as wide and high as the screen it is played on (always 640,000 units in all), so every place is given as a share of it.

export const ROWS = 10; // sheep tracks across the hill, and notes: low at the foot, high at the top
const TALL = 1.25; // the hill is seen at a slant: a step up it is longer than it looks
export const far = (a, b) => Math.hypot(a.x - b.x, (a.y - b.y) * TALL);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;

export function dice(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Kinds of sheep. pace: how fast they come; heed: how many rings before they do; ear: how much of a ring's reach they hear
export const KINDS = {
  ewe: { pace: 50, heed: 1, ear: 1, voice: 300 },
  lamb: { pace: 74, heed: 1, ear: .8, voice: 540 },
  ram: { pace: 42, heed: 2, ear: 1, voice: 165 },
  black: { pace: 54, heed: 1, ear: .85, voice: 255 }, // goes the other way
  wether: { pace: 66, heed: 1, ear: 1.3, voice: 210 }, // the bellwether: comes at once, stays with you, and the rest follow him
};

// Five fields. at: [kind, across, up] with up 0 at the foot and 1 at the trees. notes: the ten notes of the hill, foot to top (midi), and home, the note it rests on.
export const FIELDS = [
  { name: 'Low Field', T: 85, from: 1, to: .3, allow: 0, fold: [.40, .055], wolves: [], bell: 0, home: 62, notes: [62, 64, 66, 69, 71, 74, 76, 78, 81, 83],
    at: [['ewe', .30, .42], ['ewe', .62, .36], ['ewe', .70, .58], ['ewe', .22, .66], ['ewe', .50, .74]] },
  { name: 'Lamb Bank', T: 95, from: .92, to: .08, allow: 1, fold: [.36, .055], wolves: [.42], home: 67, notes: [62, 64, 67, 69, 71, 74, 76, 79, 81, 83],
    at: [['ewe', .20, .38], ['lamb', .24, .43], ['ewe', .80, .50], ['lamb', .76, .56], ['ewe', .45, .60], ['ewe', .33, .76], ['lamb', .58, .84], ['ewe', .86, .74]] },
  { name: 'Beck Side', T: 110, from: .85, to: 0, allow: 1, fold: [.30, .055], wolves: [.46, .26], home: 69, notes: [60, 62, 64, 67, 69, 72, 74, 76, 79, 81],
    bars: [{ kind: 'beck', line: [[1.06, .86], [.80, .70], [.70, .52], [.46, .40], [.30, .33], [.14, .20], [-.06, .17]], gaps: [[.58, .46, 46]] }],
    at: [['ewe', .22, .62], ['ewe', .36, .76], ['lamb', .30, .70], ['ewe', .54, .82], ['ewe', .15, .84], ['ram', .60, .66], ['ewe', .78, .34], ['ewe', .62, .22]] },
  { name: 'Long Wall', T: 125, from: .82, to: 0, allow: 1, fold: [.42, .055], wolves: [.48, .3], home: 64, notes: [59, 62, 64, 67, 69, 71, 74, 76, 79, 81],
    bars: [{ kind: 'wall', line: [[-.06, .50], [.22, .53], [.48, .47], [.74, .52], [1.06, .47]], gaps: [[.30, .52, 50], [.70, .515, 50]] }],
    at: [['ewe', .16, .70], ['ewe', .42, .66], ['ewe', .72, .74], ['ram', .80, .64], ['lamb', .68, .69], ['ewe', .55, .80], ['black', .50, .30], ['ewe', .24, .30]] },
  { name: 'Top Moor', T: 125, from: .66, to: 0, allow: 2, fold: [.44, .055], wolves: [.6, .42, .25], wind: .34, home: 62, notes: [60, 62, 65, 67, 69, 72, 74, 77, 79, 81],
    at: [['wether', .52, .88], ['ewe', .14, .50], ['ewe', .18, .78], ['lamb', .22, .72], ['ewe', .36, .66], ['ewe', .84, .44], ['lamb', .88, .50], ['ewe', .78, .80], ['ram', .66, .60], ['black', .60, .34]] },
];

// ---- the lie of the land: how far up the hill a place is, and where a sheep track runs

export function land(W, H, seed = 7) {
  const r = dice(seed * 977 + 5), wide = W > H, crest = H * (wide ? .27 : .215), foot = H * .985, a = [0, 1, 2, 3].map(() => r() * 6.283), swell = H * (wide ? .046 : .026);
  const top = x => { const u = x / W; return crest + H * (wide ? .062 : .032) * (Math.sin(u * 3.1 + a[0]) * .8 + Math.sin(u * 7.3 + a[1]) * .28); };
  const fold = (u, p) => Math.sin(u * 5.2 + a[2] + p * 2.6) * .7 + Math.sin(u * 11.7 + a[3] - p * 4.1) * .3; // the hill's own folds
  const Y = (p, x) => { const t = top(x); return mix(foot, t, Math.pow(p, .92)) + swell * fold(x / W, p) * Math.sin(clamp(p, 0, 1) * Math.PI); };
  const P = (x, y) => { let lo = 0, hi = 1; for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; Y(m, x) > y ? lo = m : hi = m; } return (lo + hi) / 2; };
  return { W, H, top, Y, P, fold, row: (x, y) => clamp(Math.floor(P(x, y) * ROWS), 0, ROWS - 1), big: p => mix(1.12, .74, p) };
}

const cross = (a, b, c, d) => { const o = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };

export function start(n, W, H, { seed = 1, ease = 1, pen } = {}) {
  const F = FIELDS[n], L = land(W, H, n + 3), rnd = dice(seed * 7919 + n * 131), at = (u, p) => ({ x: u * W, y: L.Y(p, u * W) });
  const S = { n, F, L, W, H, rnd, t: 0, T: F.T * ease, light: F.from, sheep: [], wolves: [], waves: [], tune: [], events: [], over: null, home: 0, gone: 0, steps: 0 };
  S.fold = at(...(pen || F.fold)); S.gate = { x: S.fold.x, y: S.fold.y - 30 }; S.me = { ...at((pen || F.fold)[0], F.fold[1] + .12), vx: 0, vy: 0, face: 1, rang: -9, wet: 0 };
  S.bars = (F.bars || []).map(b => ({ kind: b.kind, pts: smooth(b.line.map(([u, p]) => at(u, p))), gaps: b.gaps.map(([u, p, r]) => ({ ...at(u, p), r })) }));
  for (const b of S.bars) for (const g of b.gaps) { let best = null, d = 1e9; for (let i = 1; i < b.pts.length; i++) { const m = { x: (b.pts[i].x + b.pts[i - 1].x) / 2, y: (b.pts[i].y + b.pts[i - 1].y) / 2 }, k = Math.hypot(m.x - g.x, m.y - g.y); if (k < d) d = k, best = { m, a: b.pts[i - 1], b: b.pts[i] }; } g.x = best.m.x; g.y = best.m.y; const l = Math.hypot(best.b.x - best.a.x, best.b.y - best.a.y); g.nx = -(best.b.y - best.a.y) / l; g.ny = (best.b.x - best.a.x) / l; }
  F.at.forEach(([kind, u, p], i) => S.sheep.push({ i, kind, ...at(u + (rnd() - .5) * .04, p + (rnd() - .5) * .03), vx: 0, vy: 0, st: 'graze', face: rnd() < .5 ? 1 : -1, head: 0, until: 0, heed: 0, heedAt: -9, tx: 0, ty: 0, a: rnd() * 6.28, turn: rnd() * 4, say: 2 + rnd() * 9, s: rnd() }));
  S.need = S.sheep.length - F.allow; return S;
}

function smooth(P) { const out = []; for (let i = 0; i < P.length - 1; i++) { const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < 8; k++) { const t = k / 8, c = (a, b, c, d) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); out.push({ x: c(p0.x, p1.x, p2.x, p3.x), y: c(p0.y, p1.y, p2.y, p3.y) }); } } out.push(P[P.length - 1]); return out; }

const barred = (S, a, b) => { for (const w of S.bars) { if (w.gaps.some(g => far(g, a) < g.r || far(g, b) < g.r)) continue; for (let i = 1; i < w.pts.length; i++) if (cross(a, b, w.pts[i - 1], w.pts[i])) return { w, i }; } return null; };
const between = (S, a, b) => { for (const w of S.bars) for (let i = 1; i < w.pts.length; i++) if (cross(a, b, w.pts[i - 1], w.pts[i])) return w; return null; };

// Low on the hill a bell carries far and pulls gently; high up it is bright, near and quick.
export const reach = p => mix(310, 165, p);

export function ring(S) {
  const m = S.me; if (S.over || S.t - m.rang < .32) return null;
  m.rang = S.t; const p = S.L.P(m.x, m.y), row = clamp(Math.floor(p * ROWS), 0, ROWS - 1), R = reach(p), wind = (S.F.wind || 0) * R;
  const w = { x: m.x, y: m.y, cx: m.x + wind, R, p, row, t: S.t, heard: new Set() }; S.waves.push(w);
  S.tune.push({ t: S.t, row, u: m.x / S.W, v: m.y / S.H, note: S.F.notes[row] }); S.events.push({ k: 'ring', row, x: m.x, y: m.y, R }); return w;
}

function hear(S, w, s) {
  const K = KINDS[s.kind], quick = mix(.92, 1.25, w.p); w.heard.add(s);
  if (s.kind === 'ram') { s.heed = S.t - s.heedAt < 5 ? s.heed + 1 : 1; s.heedAt = S.t; if (s.heed < K.heed) { s.st = 'listen'; s.until = S.t + 2; S.events.push({ k: 'answer', s, no: 1 }); return; } }
  s.pace = K.pace * quick; s.st = 'called'; s.until = S.t + mix(3.4, 4.4, w.p) * (s.kind === 'lamb' ? .7 : 1);
  if (s.kind === 'black') { const d = Math.hypot(s.x - w.x, s.y - w.y) || 1; s.tx = s.x + (s.x - w.x) / d * 260; s.ty = s.y + (s.y - w.y) / d * 260; }
  else { const a = S.rnd() * 6.28, k = 8 + S.rnd() * 20; s.tx = w.x + Math.cos(a) * k; s.ty = w.y + Math.sin(a) * k * .7; }
  if (s.kind === 'wether') s.keen = S.t + 14;
  S.events.push({ k: 'answer', s });
}

// go: { x, y } a direction (-1..1), or { to: { x, y } } a place to walk to
export function step(S, dt, go) {
  if (S.over) return; S.t += dt; S.steps++;
  S.light = mix(S.F.from, S.F.to, Math.pow(clamp(S.t / S.T, 0, 1), 1.12));
  const m = S.me, L = S.L; let dx = 0, dy = 0;
  if (go && go.to) { dx = go.to.x - m.x; dy = go.to.y - m.y; const d = Math.hypot(dx, dy); if (d < 7) dx = dy = 0; else { dx /= d; dy /= d; } } else if (go) { dx = go.x || 0; dy = go.y || 0; const d = Math.hypot(dx, dy); if (d > 1) { dx /= d; dy /= d; } }
  m.wet = S.bars.some(b => b.kind === 'beck' && b.pts.some(q => Math.hypot(q.x - m.x, q.y - m.y) < 13) && !b.gaps.some(g => far(g, m) < g.r)) ? 1 : 0; const over = !m.wet && S.bars.some(b => b.kind === 'wall' && b.pts.some(q => Math.hypot(q.x - m.x, q.y - m.y) < 11) && !b.gaps.some(g => far(g, m) < g.r));
  m.over = over; const v = 104 * (m.wet || over ? .45 : 1) * (dy < 0 ? .92 : 1); m.vx += (dx * v - m.vx) * Math.min(1, dt * 9); m.vy += (dy * v / 1.12 - m.vy) * Math.min(1, dt * 9);
  m.x = clamp(m.x + m.vx * dt, 14, S.W - 14); m.y = clamp(m.y + m.vy * dt, L.Y(.965, m.x), S.H - 16); if (Math.abs(m.vx) > 8) m.face = Math.sign(m.vx); m.going = Math.hypot(m.vx, m.vy) > 10;

  for (const w of S.waves) { const r = (S.t - w.t) * 420; if (!w.done) for (const s of S.sheep) if (!w.heard.has(s) && (s.st === 'graze' || s.st === 'called' || s.st === 'listen')) { const d = far(s, { x: w.cx, y: w.y }); if (d < r && d < w.R * KINDS[s.kind].ear) hear(S, w, s); } if (r > w.R * 1.35) w.done = 1; }
  S.waves = S.waves.filter(w => S.t - w.t < 2.4);

  const out = S.sheep.filter(s => s.st !== 'home' && s.st !== 'gone'), lead = out.find(s => s.kind === 'wether' && s.keen > S.t);
  for (const s of S.sheep) if (s.st === 'home') { s.x += (s.hx - s.x) * Math.min(1, dt * 2.2); s.y += (s.hy - s.y) * Math.min(1, dt * 2.2); s.vx = s.vy = 0; } else if (s.st !== 'gone') sheep(S, s, dt, out, lead);
  wolves(S, dt, out);

  const left = out.filter(s => s.st !== 'home' && s.st !== 'gone').length;
  if (!left) finish(S, S.home >= S.need); else if (S.sheep.length - S.gone < S.need) finish(S, false); else if (S.t >= S.T) { finish(S, S.home >= S.need); S.dark = left; }
}

function finish(S, won) { S.over = won ? 'won' : 'lost'; S.events.push({ k: S.over }); }

function sheep(S, s, dt, out, lead) {
  const K = KINDS[s.kind], L = S.L; let ax = 0, ay = 0, pace = 0, calm = false;
  if (s.st === 'called' && S.t > s.until || s.st === 'listen' && S.t > s.until || s.st === 'bolt' && S.t > s.until) s.st = 'graze';
  if (s.kind === 'wether' && s.keen > S.t && s.st !== 'bolt') { const d = far(s, S.me); if (d > 44) { s.st = 'called'; s.tx = S.me.x; s.ty = S.me.y; s.until = S.t + .5; s.pace = d > 120 ? 84 : 62; } if (S.waves.some(w => w.heard.has(s) && S.t - w.t < 2)) s.keen = S.t + 14; }
  else if (lead && s !== lead && s.kind !== 'black' && s.st === 'graze' && far(s, lead) < 170 && far(s, lead) > 34) { s.st = 'called'; s.tx = lead.x; s.ty = lead.y; s.until = S.t + .7; s.pace = K.pace * 1.1; s.after = 1; }
  if (s.st === 'called' || s.st === 'bolt') {
    let tx = s.tx, ty = s.ty; const w = between(S, s, { x: tx, y: ty });
    if (w) { const g = w.gaps.reduce((a, b) => far(s, a) < far(s, b) ? a : b); if (far(s, g) < 175) { const side = Math.sign((s.x - g.x) * g.nx + (s.y - g.y) * g.ny) || 1, near = far(s, g) < 20 || s.through > S.t; if (near) s.through = S.t + .8; tx = g.x - g.nx * side * (near ? 46 : -6); ty = g.y - g.ny * side * (near ? 46 : -6); } }
    const d = Math.hypot(tx - s.x, ty - s.y); if (d > 16) { ax = (tx - s.x) / d; ay = (ty - s.y) / d; pace = s.pace * (d < 40 ? .7 : 1); } else if (!w) { s.st = 'graze'; s.until = 0; }
  } else if (s.st === 'graze') {
    calm = true; s.turn -= dt; if (s.turn < 0) { s.turn = 2 + S.rnd() * 5; s.a = S.rnd() < .45 ? null : S.rnd() * 6.283; }
    if (s.kind === 'lamb') { const e = out.filter(o => o.kind !== 'lamb' && o.kind !== 'black').reduce((a, b) => !a || far(s, b) < far(s, a) ? b : a, null), d = e ? far(s, e) : 999; s.lone = d > 150; if (e && d < 150 && d > 26) { ax = (e.x - s.x) / d; ay = (e.y - s.y) / d; pace = d > 60 ? 60 : 30; calm = false; } else if (s.a != null) { ax = Math.cos(s.a); ay = Math.sin(s.a) * .6; pace = 12; } }
    else if (s.a != null) { ax = Math.cos(s.a) * .9; ay = Math.sin(s.a) * .5 - .5; pace = 7 + (1 - S.light) * 5; } // they climb as it gets dark
  }
  let vx = ax * pace, vy = ay * pace;
  for (const o of out) if (o !== s) { const d = far(s, o); if (d < 24 && d > .01) { const k = (24 - d) * 2.4; vx += (s.x - o.x) / d * k; vy += (s.y - o.y) / d * k; } else if (!calm && s.st === 'called' && s.kind !== 'black' && d < 80) { vx += (o.x - s.x) / d * 3; vy += (o.y - s.y) / d * 3; } }
  const md = far(s, S.me); if (md < 20) { vx += (s.x - S.me.x) / (md || 1) * 40; vy += (s.y - S.me.y) / (md || 1) * 40; }
  s.vx += (vx - s.vx) * Math.min(1, dt * 5); s.vy += (vy - s.vy) * Math.min(1, dt * 5);
  const to = { x: clamp(s.x + s.vx * dt, 16, S.W - 16), y: clamp(s.y + s.vy * dt, L.Y(.955, s.x), S.H - 18) }, hit = barred(S, s, { x: to.x + s.vx * .12, y: to.y + s.vy * .12 });
  if (hit) { const a = hit.w.pts[hit.i - 1], b = hit.w.pts[hit.i], l = Math.hypot(b.x - a.x, b.y - a.y), tx = (b.x - a.x) / l, ty = (b.y - a.y) / l, k = s.vx * tx + s.vy * ty; s.vx = tx * k; s.vy = ty * k; const go = { x: clamp(s.x + s.vx * dt, 16, S.W - 16), y: s.y + s.vy * dt }; if (!barred(S, s, go)) { s.x = go.x; s.y = go.y; } s.stuck = S.t; if (s.st === 'graze') s.a = null; } else { s.x = to.x; s.y = to.y; }
  if (Math.abs(s.vx) > 6) s.face = Math.sign(s.vx); s.speed = Math.hypot(s.vx, s.vy); s.head += ((s.st === 'graze' && s.speed < 14 ? 0 : 1) - s.head) * Math.min(1, dt * 6);
  s.say -= dt; if (s.say < 0) { s.say = s.lone ? 2.2 + S.rnd() * 2 : 7 + S.rnd() * 14; S.events.push({ k: 'baa', s }); }
  if (s.st !== 'bolt' && far(s, S.gate) < 40) { s.st = 'home'; const k = S.home++; s.hx = S.fold.x + ((k % 5) - 2) * 19 + (S.rnd() - .5) * 6; s.hy = S.fold.y - 6 + (k % 2) * 12 + (S.rnd() - .5) * 4; S.events.push({ k: 'home', s, n: S.home }); }
}

function wolves(S, dt, out) {
  const F = S.F; F.wolves.forEach((l, i) => { if (S.light < l && !S.wolves.some(w => w.i === i)) { const s = out[Math.floor(S.rnd() * out.length)], x = clamp((s ? s.x : S.W / 2) + (S.rnd() - .5) * 200, 40, S.W - 40); S.wolves.push({ i, x, y: S.L.top(x) + 2, st: 'lurk', until: S.t + 5, born: S.t, a: S.rnd() * 9 }); S.events.push({ k: 'eyes', x }); } });
  for (const w of S.wolves) {
    for (const v of S.waves) if (S.t - v.t < .5 && w.shy !== v && far(w, v) < v.R * .62 && w.st === 'creep') { w.shy = v; w.st = 'flinch'; w.until = S.t + 3.2; S.events.push({ k: 'flinch', w }); }
    if (w.st === 'lurk' && S.t > w.until) {
      let best = null, score = -1e9; for (const s of out) { if (s.st === 'home' || s.st === 'gone' || far(s, S.gate) < 150) continue; const alone = Math.min(...out.filter(o => o !== s).map(o => far(o, s)), 220), v = alone * .8 + Math.min(far(s, S.me), 260) - far(s, w) * .55; if (v > score) score = v, best = s; }
      if (best) { w.prey = best; w.st = 'creep'; w.until = S.t + 30; } else w.until = S.t + 2;
    }
    let tx = w.x, ty = S.L.top(w.x) + 2, v = 0;
    if (w.st === 'creep') { const s = w.prey; if (!s || s.st === 'home' || s.st === 'gone' || far(s, S.gate) < 130 || S.t > w.until) { w.st = 'flinch'; w.until = S.t + 2; } else { tx = s.x; ty = s.y; v = 24 + 16 * (1 - S.light); if (far(w, S.me) < 105) { v = -30; w.until -= dt * 3; } if (far(w, s) < 15) { s.st = 'gone'; s.at = S.t; S.gone++; S.events.push({ k: 'taken', s }); w.st = 'flinch'; w.until = S.t + 14; for (const o of out) if (o !== s && far(o, s) < 130 && o.st !== 'home') { const d = far(o, s) || 1; o.st = 'bolt'; o.until = S.t + 1.6; o.pace = 95; o.tx = o.x + (o.x - s.x) / d * 160; o.ty = o.y + (o.y - s.y) / d * 160; } } } }
    if (w.st === 'flinch') { v = 96; if (S.t > w.until && Math.abs(w.y - ty) < 6) { w.st = 'lurk'; w.until = S.t + 2.5 + S.rnd() * 3; } }
    const d = Math.hypot(tx - w.x, ty - w.y); if (d > 2 && v) { w.x += (tx - w.x) / d * v * dt; w.y += (ty - w.y) / d * v * dt; w.x = clamp(w.x, 20, S.W - 20); }
  }
}
