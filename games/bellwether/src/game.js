// Bellwether: the evening itself. Rules in rules.js, pictures in draw.js, sound in sound.js, knitting in knit.js.
import { FIELDS, start, step, ring, far, land } from './rules.js';
import { Hill } from './draw.js';
import { Sound, arrange } from './sound.js';
import { Piece, tuneBand, knit, word, WOOL, BANDS, BELL } from './knit.js';
const $ = s => document.querySelector(s), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h !== undefined) e.innerHTML = h; return e; };

// ---------------------------------------------------------------- what is kept from one evening to the next
const KEEP = 'bellwether-1', kept = (() => { try { return JSON.parse(localStorage.getItem(KEEP)) || {}; } catch { return {}; } })();
const save = () => { try { localStorage.setItem(KEEP, JSON.stringify({ set, tunes, at })); } catch { } };
const set = { bell: .8, music: .7, weather: .6, long: false, left: false, still: matchMedia('(prefers-reduced-motion: reduce)').matches, ...kept.set }; let tunes = Array.isArray(kept.tunes) ? kept.tunes : [], at = clamp(kept.at | 0, 0, FIELDS.length - 1);

const hill = new Hill($('#hill')), sound = new Sound({ bell: set.bell, music: set.music, weather: set.weather }); let S, mode = 'title', view = {}, W, H, scale, playing = null, demo = 0;

// ---------------------------------------------------------------- Nan, who counts them in and knits
const SAYS = {
  cards: [
    ['Five ewes, and daylight to spare.', 'They come to where the bell rang, not to you. So stand where you want them.'],
    ['A lamb stops by the nearest ewe. Bring the ewes and you’ve brought the lot.', 'You can lose one. I’d rather you didn’t.'],
    ['They’ll not wet their feet. There’s stones across, halfway along the beck.', 'And the old ram wants telling twice.'],
    ['Two gaps in the wall. Mind which side they’re on.', 'The black one goes the other way, she always has. Stand behind her and ring.'],
    ['There’s an old wether up there with a bell of his own. Get to him first and the rest will follow him.', 'Wind’s up. It carries the sound off to the right.'],
  ],
  won: [['Every one. I’ve the kettle on.', 'All in, and it’s not even properly dark.', 'That’s the lot. I counted twice.'], ['One short. I’ll not say anything.', 'One short. The wood had its share.'], ['Two short, and home. It’s a hard hill, that one.']],
  lost: [n => `Dark, and ${n} still out. You’ll hear ${n === 'one' ? 'her' : 'them'} all night. So shall I.`, () => 'Too many gone to the wood. Sit down a minute.'],
  end: 'That’s the whole scarf, and every stitch of it you rang yourself. Put it on. It’s cold out.',
};
const number = n => ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] || n;

// ---------------------------------------------------------------- screens made of wool
const patches = [];
function patch(label, on, { ground = 'red', figure = 'cream', gauge = 4.6, edge = 'char', name = label, wide = 0 } = {}) {
  const b = el('button', 'patch'), c = el('canvas'); b.append(c); b.setAttribute('aria-label', name.charAt(0) + name.slice(1).toLowerCase()); b.paint = (t = label, g = ground, f = figure) => { const w = Math.max(wide, word(t)[0].length + 8), P = new Piece(w); P.teeth(edge, g).words(t, f, g, 1).teeth(edge, g); knit(c, P, Math.min(b.gauge || gauge, (innerWidth - 40) / w)); }; b.paint(); patches.push(b);
  b.addEventListener('click', e => { sound.wake(); sound.bell(74, { gain: .4, soft: .3 }); on(b, e); }); return b;
}
const SCREENS = ['title', 'settings', 'card', 'play', 'pause', 'won', 'lost', 'end'];
function show(m) { mode = m; for (const s of SCREENS) $('#' + s).classList.toggle('on', s === m || (s === 'play' && m === 'over')); const f = $('#' + m)?.querySelector('[data-first]'); if (f && byKey) f.focus({ preventScroll: true }); }
let byKey = false; addEventListener('keydown', () => { byKey = true; }, true); addEventListener('pointerdown', () => { byKey = false; }, true);

function banner() { // hung over the hill like something put out to dry
  const tall = innerWidth < innerHeight * .9, P = new Piece(tall ? 44 : 74), [a, b, c, d] = ['red', 'cream', 'indigo', 'gold']; P.plain(tall ? 3 : 1, a); if (!tall) P.zig(b, a); P.plain(1, a).teeth(d, a).plain(1, c); if (tall) P.words('BELL', b, c, 1).words('WETHER', b, c, 1); else P.words('BELLWETHER', b, c, 2);
  P.plain(1, c).teeth(d, a); P.zig(b, a).plain(1, a).teeth('teal', a).flock(b, 'teal', 'char').plain(1, 'teal').teeth(a, 'teal'); if (innerHeight > 620) P.plain(1, a).diamonds(d, a).plain(2, a); const cv = el('canvas'); $('#banner').replaceChildren(cv); knit(cv, P, Math.min((innerWidth - (tall ? 26 : 80)) / (P.w + 1), tall ? 9.6 : 9.4, innerHeight * .44 / P.rows.length / .82), { fringe: 5 });
}

function titleScreen() {
  playing?.stop(); playing = null; load(0, [.18, .055]); S.T = 1e9; S.F = { ...S.F, from: .97, to: .97 }; view = { light: .97 }; hill.scarf = scarfOf(FIELDS.length); banner(); const n = Math.min(at, FIELDS.length - 1), box = $('#titleButtons'); box.replaceChildren(); const begin = patch(n ? 'CARRY ON' : 'BEGIN', () => card(n), { gauge: 5.2 }); begin.dataset.first = 1; box.append(begin);
  const row = el('div', 'row'); if (n) row.append(patch('START AGAIN', () => { at = 0; tunes = []; save(); card(0); }, { ground: 'cream', figure: 'char', edge: 'red', gauge: 3.9 })); row.append(patch('SETTINGS', () => settings('title'), { ground: 'cream', figure: 'indigo', edge: 'red', gauge: 3.9 })); box.append(row); show('title'); if (sound.ctx) hum();
}
function hum() { if (mode !== 'title' && mode !== 'settings') return; playing?.stop(); playing = sound.theme(); clearTimeout(hum.t); hum.t = setTimeout(() => (mode === 'title') && hum(), playing.len * 1000 + 7000); }
const scarfOf = n => Array.from({ length: Math.max(1, n) }, (_, i) => WOOL[BANDS[i][0]]);

function strip(k, label, [g, f, l]) { // a volume: how much of the strip has been knitted
  const box = el('div'), wrap = el('div', 'strip'), i = el('input'), c = el('canvas'), id = 'v-' + k, N = 48; i.type = 'range'; i.min = 0; i.max = 100; i.step = 2; i.value = set[k] * 100; i.id = id; const lab = el('label', '', label); lab.htmlFor = id;
  const paint = () => { const P = new Piece(N), on = Math.round(i.value / 100 * N); P.teeth(l, g).plain(1, g).diamonds(f, g).plain(1, g).teeth(l, g); for (const r of P.rows) for (let x = on; x < N; x++) r[x] = null; const u = Math.min(5.6, (innerWidth - 90) / (N + 14)), m = knit(c, P, u, { needles: true, upto: Math.max(0, on) - 1 + (on >= N ? 1e6 : 0) }), q = c.getContext('2d'), s = c.width / m.W; q.globalCompositeOperation = 'destination-over'; q.fillStyle = 'rgba(20,18,44,.38)'; q.beginPath(); q.roundRect(m.m * s, m.sh * 1.2 * s, N * m.sw * s, P.rows.length * m.sh * s, 6 * s); q.fill(); q.globalCompositeOperation = 'source-over'; };
  i.addEventListener('input', () => { sound.wake(); set[k] = i.value / 100; sound.volume(k, set[k]); paint(); }); i.addEventListener('change', () => { save(); if (k === 'bell') { sound.bell(69); sound.baa('ewe', { at: sound.now + .35 }); } else if (k === 'weather') sound.curlew(); else if (mode === 'settings') sound.pluck(66, { gain: .9 }); }); paint(); wrap.append(i, c); box.append(lab, wrap); return box;
}
function toggle(k, label, then) { const box = el('div'), lab = el('div', 'lab', label), b = patch(set[k] ? 'YES' : 'NO', () => { set[k] = !set[k]; draw(); save(); then?.(); }, { name: label, wide: 30, gauge: 4.2 }); const draw = () => { b.paint(set[k] ? 'YES' : 'NO', set[k] ? 'teal' : 'cream', set[k] ? 'cream' : 'char'); b.setAttribute('aria-checked', set[k]); }; b.setAttribute('role', 'switch'); draw(); box.append(lab, b); return box; }
function settings(back) {
  const s = $('#settings'), a = el('div', 'set'); s.replaceChildren(); a.append(strip('bell', 'Bell and flock', ['red', 'cream', 'char']), strip('music', 'Music', ['indigo', 'gold', 'cream']), strip('weather', 'Wind and water', ['teal', 'cream', 'char']), toggle('long', 'A longer dusk'), toggle('left', 'Bell on the left', apply), toggle('still', 'Less movement', apply));
  s.append(a, patch('BACK', () => { if (back === 'pause') pause(); else show(back); }, { gauge: 4.6 })); s.lastChild.dataset.first = 1; show('settings');
}
function apply() { document.body.classList.toggle('left', set.left); document.body.classList.toggle('still', set.still); hill.still = set.still; }

function card(n) {
  clearTimeout(hum.t); playing?.stop(); playing = null; at = n; save(); load(n); view = {}; hill.scarf = scarfOf(n + 1); const s = $('#card'), [g, f, l] = BANDS[n], c = el('canvas'), t = FIELDS[n].name, P = new Piece(Math.max(word(t)[0].length + 12, 50)); P.teeth(l, g).zig(f, g).words(t, f, g, 1).zig(f, g).teeth(l, g); s.replaceChildren(c, el('div', 'tape', SAYS.cards[n].join('<br>')), patch('RING', () => { if (mode !== 'card') return; show('play'); began = 0; tally(); teach(n); const w = ring(S); if (w) rang(w); }, { gauge: 5.6, wide: 38 })); knit(c, P, Math.min(7.4, (innerWidth - 40) / (P.w + 1)), { fringe: 4 }); s.lastChild.dataset.first = 1; show('card');
}

function pause() {
  if (!['play', 'settings', 'pause'].includes(mode)) return; const s = $('#pause'); s.replaceChildren(patch('GO ON', () => { show('play'); last = 0; }, { gauge: 5.4, wide: 48 }), patch('SETTINGS', () => settings('pause'), { ground: 'cream', figure: 'indigo', edge: 'red', gauge: 5.4 * .82, wide: 58 }), patch('START FIELD OVER', () => card(S.n), { ground: 'cream', figure: 'char', edge: 'red', gauge: 3.2 }), patch('LEAVE THE HILL', titleScreen, { ground: 'cream', figure: 'char', edge: 'red', gauge: 3.2 })); s.firstChild.dataset.first = 1; show('pause');
}

// ---------------------------------------------------------------- the field
function size() { const w = innerWidth, h = innerHeight, r = Math.min(devicePixelRatio || 1, 2, 2200 / Math.max(w, h)), a = w / h, c = $('#hill'); W = Math.sqrt(640000 * a); H = 640000 / W; c.width = Math.round(w * r); c.height = Math.round(h * r); scale = w / W; }
function load(n, pen) { S = start(n, W, H, { seed: 1 + Math.floor(Math.random() * 1e6), ease: set.long ? 1.45 : 1, pen }); hill.set(S); hill.ready(1); go.to = null; acc = 0; }
function resize() {
  const old = S, ow = W, oh = H; size(); if (!old) return; const n = start(old.n, W, H, { seed: 1, pen: mode === 'title' ? [.18, .055] : undefined }), move = o => { if (!o) return; const u = o.x / ow, p = old.L.P(o.x, o.y); o.x = u * W; o.y = n.L.Y(p, o.x); }; // the same evening on a hill of another shape
  const flowers = hill.flowers.map(f => { move(f); return f; }); for (const o of [old.me, ...old.sheep, ...old.wolves, ...old.waves]) move(o); for (const s of old.sheep) { s.tx = s.x; s.ty = s.y; if (s.st === 'home') { s.hx = n.fold.x + (s.hx - old.fold.x); s.hy = n.fold.y + (s.hy - old.fold.y); } } Object.assign(old, { L: n.L, W, H, fold: n.fold, gate: n.gate, bars: n.bars }); hill.set(old); hill.flowers = flowers; hill.ready(4); go.to = null;
  if (mode === 'title') banner(); patches.forEach(b => b.isConnected && b.paint()); tally(); if (mode === 'settings') settings(settings.back || 'title');
}

const go = { to: null, x: 0, y: 0, held: false }, keys = new Set(); let began = 0, acc = 0, last = 0, told = 0;
const world = e => ({ x: e.clientX / scale, y: e.clientY / scale });
$('#hill').addEventListener('pointerdown', e => { sound.wake(); if (mode === 'title' && !playing) hum(); if (mode !== 'play') return; if (e.button === 2) return bell(); go.held = e.pointerId; go.to = world(e); $('#hill').setPointerCapture?.(e.pointerId); });
$('#hill').addEventListener('pointermove', e => { if (mode === 'play' && go.held === e.pointerId) go.to = world(e); }); for (const k of ['pointerup', 'pointercancel']) $('#hill').addEventListener(k, e => { if (go.held === e.pointerId) go.held = false; });
addEventListener('contextmenu', e => e.preventDefault()); $('#bell').addEventListener('pointerdown', e => { e.preventDefault(); sound.wake(); bell(); }); $('#bell').addEventListener('click', e => { if (e.detail === 0) bell(); });
const DIR = { ArrowUp: [0, -1], KeyW: [0, -1], ArrowDown: [0, 1], KeyS: [0, 1], ArrowLeft: [-1, 0], KeyA: [-1, 0], ArrowRight: [1, 0], KeyD: [1, 0] };
addEventListener('keydown', e => { if (e.code === 'Escape') { if (mode === 'play') pause(); else if (mode === 'pause') { show('play'); last = 0; } return; } if (mode !== 'play') return; if (DIR[e.code]) { keys.add(e.code); go.to = null; e.preventDefault(); } if ((e.code === 'Space' || e.code === 'Enter') && !e.repeat) { e.preventDefault(); sound.wake(); bell(); } });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => { keys.clear(); if (mode === 'play') pause(); }); document.addEventListener('visibilitychange', () => { if (document.hidden) { if (mode === 'play') pause(); sound.ctx?.suspend?.(); } else sound.ctx?.resume?.(); });
function bell() { if (mode !== 'play' || S.over) return; const w = ring(S); if (w) rang(w); }
const panOf = x => clamp((x / W - .5) * 1.5, -.8, .8);
function rang(w) { hill.note(w); sound.rung(S.F.notes[w.row], panOf(w.x)); knob.t = performance.now(); teach.rung = (teach.rung || 0) + 1; }

// the bell you press on a phone
const knob = { t: -1e9 };
function drawBell() { const c = $('#bell canvas'), g = c.getContext('2d'), age = (performance.now() - knob.t) / 1000, sw = Math.sin(age * 30) * .42 * Math.exp(-age * 3.6), dark = 1 - S.light; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 192, 192); g.fillStyle = `rgba(${dark > .5 ? '18,24,62' : '40,52,40'},.46)`; g.beginPath(); g.arc(96, 96, 84, 0, 7); g.fill(); g.strokeStyle = `rgba(255,243,206,${.55 + .45 * Math.exp(-age * 4)})`; g.lineWidth = 3; g.beginPath(); g.arc(96, 96, 84 + 6 * Math.exp(-age * 5), 0, 7); g.stroke(); g.translate(96, 40); g.rotate(sw); g.lineCap = 'round'; g.strokeStyle = '#5a3d30'; g.lineWidth = 13; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 26); g.stroke(); const m = g.createLinearGradient(-34, 0, 40, 0); m.addColorStop(0, '#f8df94'); m.addColorStop(.35, '#e3ad45'); m.addColorStop(1, '#8a5a20'); g.fillStyle = m; g.beginPath(); g.moveTo(-10, 28); g.bezierCurveTo(-24, 34, -20, 70, -38, 90); g.quadraticCurveTo(0, 101, 38, 90); g.bezierCurveTo(20, 70, 24, 34, 10, 28); g.closePath(); g.fill(); g.strokeStyle = 'rgba(70,40,14,.6)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-29, 78); g.quadraticCurveTo(0, 88, 29, 78); g.stroke(); g.fillStyle = 'rgba(255,252,226,.75)'; g.beginPath(); g.ellipse(-14, 54, 4, 15, .22, 0, 7); g.fill(); g.fillStyle = '#5b3a17'; g.beginPath(); g.arc(-sw * 34, 101, 9, 0, 7); g.fill(); }

// who is in, who is out: a row of them, no numbers
function tally() {
  if (!S) return; const c = $('#tally'), n = S.sheep.length, u = innerWidth < 500 ? 23 : 27, r = Math.min(3, devicePixelRatio || 1), order = { home: 0, gone: 2 }, list = [...S.sheep].sort((a, b) => (order[a.st] ?? 1) - (order[b.st] ?? 1)); c.width = (n * u + 8) * r; c.height = 30 * r; c.style.width = n * u + 8 + 'px'; const g = c.getContext('2d'); g.scale(r, r); g.lineCap = 'round'; list.forEach((s, i) => { const x = i * u + 13, y = 14, z = s.kind === 'lamb' ? .72 : 1; g.save(); g.translate(x, y + (1 - z) * 7); g.scale(z, z); const st = s.st === 'home' ? 2 : s.st === 'gone' ? 0 : 1, body = new Path2D(); for (const [a, b, q] of [[-5, 0, 4.6], [0, -2.4, 5], [5, 0, 4.6], [0, 2, 5]]) { body.moveTo(a + q, b); body.arc(a, b, q, 0, 7); }
    g.globalAlpha = st === 0 ? .8 : 1; g.strokeStyle = '#12183c'; g.lineWidth = 5; g.stroke(body); g.beginPath(); g.moveTo(-4, 5); g.lineTo(-4, 9); g.moveTo(3, 5); g.lineTo(3, 9); g.moveTo(9, -1); g.lineTo(10.5, .5); g.stroke(); if (st === 0) { g.strokeStyle = '#e2604a'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(-6, -5); g.lineTo(6, 6); g.moveTo(6, -5); g.lineTo(-6, 6); g.stroke(); } else { g.fillStyle = st === 2 ? (s.kind === 'black' ? '#54495c' : '#fff4d8') : '#12183c'; g.strokeStyle = '#fff4d8'; g.lineWidth = 1.5; if (st === 1) { g.stroke(body); g.fill(body); } else g.fill(body); g.strokeStyle = '#fff4d8'; g.lineWidth = 1.7; g.beginPath(); g.moveTo(-4, 5.5); g.lineTo(-4, 9); g.moveTo(3, 5.5); g.lineTo(3, 9); g.stroke(); g.fillStyle = st === 2 ? '#2a2833' : '#fff4d8'; g.beginPath(); g.ellipse(9.4, -.6, 3.4, 2.4, .4, 0, 7); g.fill(); } g.restore(); });
  c.setAttribute('aria-label', `${S.home} of ${n} in the fold${S.gone ? `, ${S.gone} lost` : ''}`);
}

// said once each, and only when it's of use
function say(t, secs = 6) { const s = $('#say'); clearTimeout(say.t); if (!t) return s.classList.remove('in'); s.innerHTML = t; s.classList.add('in'); say.t = setTimeout(() => s.classList.remove('in'), secs * 1000); }
const touch = () => matchMedia('(hover: none)').matches;
function teach(n) { teach.at = 0; teach.rung = 0; teach.n = n; teach.done = new Set(); }
function lesson(dt) {
  const once = (k, t, secs) => { if (teach.done.has(k)) return; teach.done.add(k); say(t, secs); }; teach.at += dt; if (teach.n === 0) {
    if (teach.at > .8) once('walk', touch() ? 'Hold a finger on the hill to walk there.' : 'Hold the mouse on the hill to walk there, or use the arrow keys.', 7); if (Math.hypot(S.me.x - S.gate.x, S.me.y - S.gate.y) > 150 || teach.at > 9) once('ring', touch() ? 'Now ring. The nearest will come to the sound.' : 'Now ring, with Space. The nearest will come to the sound.', 7); if (S.sheep.some(s => s.st === 'called') && teach.rung > 1) once('home', 'Ring your way down to the fold, a stretch at a time.', 6); if (S.home) once('low', 'Low down, the bell carries far. High up it’s near, and quick.', 7);
  } else if (S.wolves.length) once('eyes', 'Eyes in the wood. The bell sends them back, if you’re close.', 6); if (S.F.at.some(a => a[0] === 'wether') && S.sheep.some(s => s.kind === 'wether' && s.keen > S.t)) once('wether', 'He’ll walk with you now. Ring now and then, to keep him.', 6);
}

function hears() {
  for (const e of S.events) { const p = e.s ? panOf(e.s.x) : e.x ? panOf(e.x) : 0;
    if (e.k === 'answer') { hill.hears(e.s); if (!e.no && Math.random() < .5) { hill.talks(e.s); sound.baa(e.s.kind, { at: sound.now + .18 + Math.random() * .3, pan: p, gain: .75, midi: S.F.notes[Math.floor(Math.random() * 5) * 2] - 12 }); } }
    else if (e.k === 'baa') { hill.talks(e.s); sound.baa(e.s.kind, { pan: p, gain: .42 }); } else if (e.k === 'home') { sound.knock({ midi: S.F.home - 12 + [0, 4, 7, 12, 16, 19, 24, 28, 31, 36][Math.min(9, e.n - 1)] - ([69, 64].includes(S.F.home) || S.n === 4 ? [0, 1, 0, 0, 1, 0, 0, 1, 0, 0][Math.min(9, e.n - 1)] : 0), pan: p }); hill.spark(e.s.x, e.s.y, 'home'); tally(); }
    else if (e.k === 'taken') { sound.gone(p); hill.spark(e.s.x, e.s.y, 'wool'); tally(); } else if (e.k === 'eyes') sound.howl({ pan: p }); else if (e.k === 'flinch') sound.growl(panOf(e.w.x)); else if (e.k === 'won' || e.k === 'lost') over(e.k); }
  S.events.length = 0;
}

function over(k) { say(''); keys.clear(); tunes[S.n] = S.tune.map(({ t, row, note }) => ({ t: +t.toFixed(2), row, note })); mode = 'over'; if (k === 'won') { at = Math.min(FIELDS.length - 1, S.n + 1); tunes.length = Math.max(tunes.length, S.n + 1); save(); setTimeout(() => mode === 'over' && won(), 1500); } else setTimeout(() => mode === 'over' && lost(), 1700); }

function won() {
  const s = $('#won'), n = S.n, A = arrange(tunes[n], FIELDS[n]), gauge = innerHeight < 700 ? 4.6 : 5.4, c = el('canvas'), notes = A.notes.filter(x => x.i >= 0), fits = Math.floor(Math.min((innerWidth - 30) / gauge - 14, Math.max(44, notes.length * 2 + 4))), P0 = tuneBand(notes, n, fits, 0), box = el('div'); box.style.cssText = 'line-height:0;filter:drop-shadow(0 6px 6px rgba(8,8,28,.5))'; box.append(c);
  const said = SAYS.won[Math.min(2, S.gone)], words = el('div', 'tape fade', said[Math.floor(Math.random() * said.length)]), row = el('div', 'row fade'), last = n === FIELDS.length - 1, then = patch(last ? 'THE WHOLE SCARF' : 'NEXT FIELD', () => { playing?.stop(); last ? end() : card(n + 1); }, { gauge: last ? 3.7 : 4.8 }); then.dataset.first = 1; row.append(then, patch('AGAIN', () => { playing?.stop(); won(); }, { ground: 'cream', figure: 'indigo', edge: 'red', gauge: last ? 3.7 : 4.8, name: 'HEAR IT AGAIN' })); s.replaceChildren(box, words, row);
  const draw = k => { const P = tuneBand(notes, n, fits, k); knit(c, P, gauge, { needles: true, upto: k > notes.length - 1 ? 1e9 : (P.x[Math.max(0, k)] ?? P.x[Math.max(0, k - 1)] + 2) - 1 }); }; draw(0); show('won'); view = { light: S.light, to: Math.min(S.light, .16), hold: 1 }; let k = 0; playing?.stop(); playing = sound.play(A, { flock: S.sheep.filter(x => x.st === 'home').map(x => x.kind).slice(0, 6), onNote: x => { k++; draw(k); if (x.i >= 0) hill.light(x.i); else for (let i = 0; i < hill.flowers.length; i++) hill.light(i, .8); } });
  setTimeout(() => words.classList.add('in'), 900); setTimeout(() => { if (mode === 'won') { row.classList.add('in'); } }, Math.min(4200, A.len * 400)); setTimeout(() => { if (mode === 'won') draw(1e9); }, A.len * 1000);
}

function lost() {
  const s = $('#lost'), n = S.n, [g, f, l] = BANDS[n], c = el('canvas'), P = new Piece(Math.min(64, Math.floor((innerWidth - 50) / 6))), out = S.sheep.filter(x => x.st !== 'home' && x.st !== 'gone').length; P.teeth(l, g).zig(f, g).words('DARK', f, g, 2).zig(f, g).teeth(l, g).diamonds(f, g).plain(2, g).zig(f, g); const words = el('div', 'tape fade', S.dark ? SAYS.lost[0](number(out)) : SAYS.lost[1]()), row = el('div', 'row fade'), again = patch('TRY AGAIN', () => card(n), { gauge: 5 }); again.dataset.first = 1; row.append(again, patch('LEAVE THE HILL', titleScreen, { ground: 'cream', figure: 'char', edge: 'red', gauge: 3.4 })); s.replaceChildren(c, words, row); show('lost');
  view = { light: S.light, to: 0, hold: 1 }; const t0 = performance.now(), un = () => { if (mode !== 'lost') return; const k = clamp((performance.now() - t0) / 2600, 0, 1), e = k * k * (3 - 2 * k); knit(c, P, 6, { ravel: .02 + e * .50, fringe: 9 }); if (k < 1) requestAnimationFrame(un); }; un(); if (sound.ctx) { const h = S.F.home, t = sound.now; sound.pad([h - 24, h - 17, h - 12 + 3], { at: t, len: 5, gain: 1.1, bright: 420 }); [12, 10, 7, 3, 0].forEach((x, i) => sound.bell(h + x - 12, { at: t + .5 + i * .62, gain: .5, bus: 'music', soft: .7 })); sound.howl({ at: t + 3.4, gain: .8, pan: .5 }); for (let i = 0; i < Math.min(3, out); i++) sound.baa('ewe', { at: t + 4.6 + i * 1.7, gain: .3, pan: i - 1 }); } setTimeout(() => words.classList.add('in'), 900); setTimeout(() => row.classList.add('in'), 1700);
}

function end() { // all five, one under the other, played from the first ring to the last
  const s = $('#end'), c = el('canvas'), box = el('div'), wide = Math.floor(Math.min(innerWidth - 40, 560) / 5), parts = FIELDS.map((F, n) => { const t = tunes[n] || [], A = arrange(t.slice(-15), F, { end: n === FIELDS.length - 1, most: 15 }); return { n, A, notes: A.notes.filter(x => x.i >= 0) }; }); box.id = 'scarf'; box.append(c);
  const words = el('div', 'tape fade', SAYS.end), row = el('div', 'row fade'); row.append(patch('HEAR IT AGAIN', () => { playing?.stop(); end(); }, { ground: 'cream', figure: 'indigo', edge: 'red', gauge: 3.6 }), patch('HOME', () => { at = 0; save(); titleScreen(); }, { gauge: 4.4 })); row.lastChild.dataset.first = 1; s.replaceChildren(box, words, row); show('end'); view = { light: .06, to: 0, hold: 1 }; hill.scarf = scarfOf(FIELDS.length);
  const w = Math.min(wide, 64), draw = (n, k) => { const P = new Piece(w); parts.forEach((p, i) => { const b = tuneBand(p.notes, i, w, i < n ? 1e9 : i === n ? k : 0); P.rows.push(...(i <= n ? b.rows : b.rows.map(r => r.map(() => null)))); }); knit(c, P, Math.min(5.4, (innerWidth - 36) / (w + 1), innerHeight * .60 / P.rows.length / .82), { fringe: n >= parts.length - 1 && k > 90 ? 5 : 0 }); }; draw(0, 0);
  let i = 0; const next = () => { if (mode !== 'end') return; if (i >= parts.length) { draw(4, 1e9); words.classList.add('in'); row.classList.add('in'); return; } const n = i++, p = parts[n]; let k = 0; playing = sound.play(p.A, { flock: n === 4 ? ['ewe', 'lamb', 'ram', 'wether', 'ewe'] : [], onNote: () => { draw(n, ++k); hill.light(Math.floor(Math.random() * hill.flowers.length)); } }); clearTimeout(end.t); end.t = setTimeout(next, (n === 4 ? p.A.len : Math.ceil(p.A.notes.at(-1).beat / 4 + .01) * 4 * p.A.beat) * 1000); }; next(); setTimeout(() => mode === 'end' && row.classList.add('in'), 6000);
}

// ---------------------------------------------------------------- the clock
const HOP = 1 / 60; let stride = 0, wild = 6;
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.05, last ? (now - last) / 1000 : .016); last = now; if (!S) return;
  if (mode === 'play' || mode === 'title') {
    let g = null; if (mode === 'play') { let x = 0, y = 0; for (const k of keys) { x += DIR[k][0]; y += DIR[k][1]; } g = x || y ? { x, y } : go.to ? { to: go.to } : null; }
    acc += dt; while (acc > HOP && !S.over) { acc -= HOP; step(S, HOP, g); } if (mode === 'title') S.events.length = 0; else { hears(); if (mode === 'play') lesson(dt); if (S.me.going) { stride += dt; if (stride > .36) { stride = 0; sound.step(S.me.wet ? 'water' : 'grass', panOf(S.me.x)); } } }
  } else if (view.hold) { view.light = Math.max(view.to, view.light - dt * .16); for (const s of S.sheep) s.speed = 0; S.me.going = false; S.me.vx = S.me.vy = 0; S.t += dt; for (const w of S.waves) if (S.t - w.t > 2) S.waves = []; }
  hill.frame(dt, { light: view.light });
  if (mode === 'play' || mode === 'over') drawBell();
  if (sound.ctx) { const fear = S.wolves.reduce((a, w) => w.st === 'creep' && w.prey ? Math.max(a, clamp(1 - far(w, w.prey) / 240, 0, 1)) : a, 0), b = S.bars.find(b => b.kind === 'beck'), d = b ? Math.min(...b.pts.map(p => far(p, S.me))) : 1e9; sound.mood({ wind: mode === 'title' ? .25 : S.F.wind ? .95 : .35 + .08 * S.n, water: clamp(1.15 - d / 300, b ? .12 : 0, 1), light: view.light ?? S.light, fear: mode === 'play' ? fear : 0, F: S.F, quiet: mode !== 'play' }); wild -= dt; if (wild < 0 && mode === 'play') { wild = 14 + Math.random() * 16; const p = Math.random() * 1.4 - .7; S.light > .3 ? S.n > 0 && sound.curlew({ pan: p }) : sound.owl({ pan: p }); } }
}

size(); apply(); $('#stop').append((() => { const b = patch('II', pause, { ground: 'cream', figure: 'char', edge: 'red', gauge: 3.4, name: 'PAUSE', wide: 15 }); return b; })()); titleScreen(); let rs; addEventListener('resize', () => { clearTimeout(rs); rs = setTimeout(resize, 120); }); requestAnimationFrame(frame);
if (location.hash.startsWith('#test')) globalThis.bellwether = { get S() { return S; }, get mode() { return mode; }, get view() { return view; }, set, hill, sound, card, won, lost, end, over, settings, pause, titleScreen, step, ring, go, tunes: t => { tunes = t; }, hurry: secs => { const n = Math.round(secs / HOP); for (let i = 0; i < n && !S.over; i++) { step(S, HOP, go.to ? { to: go.to } : null); hears(); } }, bell };
