// Bellwether: everything you hear, made here with Web Audio. No recordings.
import { dice } from './rules.js';
const hz = m => 440 * Math.pow(2, (m - 69) / 12), clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// ---------------------------------------------------------------- the tune: what was rung, made playable

const MAJOR = [[0, 4, 7], [5, 9, 12], [7, 11, 14], [9, 12, 16]], MINOR = [[0, 3, 7], [8, 12, 15], [10, 14, 17], [3, 7, 10], [5, 8, 12]], DORIAN = [[0, 3, 7], [5, 9, 12], [10, 14, 17], [3, 7, 10], [7, 10, 14]];
export const moods = F => ({ 62: F.T === 125 ? DORIAN : MAJOR, 67: MAJOR, 69: MINOR, 64: MINOR })[F.home];

// People ring when they have to, not on the beat. So the gaps between rings are read as short, plain, long or a breath, next to that evening's own usual gap.
export function arrange(tune, F, { most = 44, end = true } = {}) {
  let N = tune.filter((x, i) => !(i > 1 && tune[i - 1].row === x.row && tune[i - 2].row === x.row)); if (N.length > most) N = N.slice(-most); if (!N.length) N = [{ t: 0, row: 0, note: F.notes[0] }, { t: 1, row: 2, note: F.notes[2] }];
  const gaps = N.slice(1).map((x, i) => x.t - N[i].t), mid = [...gaps].sort((a, b) => a - b)[Math.floor(gaps.length / 2)] || 1, bpm = clamp(88 + N.length * .55, 88, 112), beat = 60 / bpm; let b = 0;
  const notes = N.map((x, i) => { const at = b, g = gaps[i]; if (g !== undefined) { const k = g / mid; b += k < .62 ? .5 : k < 1.5 ? 1 : k < 2.6 ? 2 : 3; if (b % 1 && k >= .62) b = Math.ceil(b); } return { i: tune.indexOf(x), beat: at, midi: x.note, row: x.row }; });
  if (end && (notes.at(-1).midi - F.home) % 12) notes.push({ i: -1, beat: b + 1, midi: F.notes.reduce((a, m) => (m - F.home) % 12 === 0 && Math.abs(m - notes.at(-1).midi) < Math.abs(a - notes.at(-1).midi) ? m : a, F.home), row: -1 });
  const last = notes.at(-1).beat, bars = Math.floor(last / 4) + 1, set = moods(F), chords = []; let was = 0;
  for (let k = 0; k < bars; k++) { const here = notes.filter(n => n.beat >= k * 4 && n.beat < k * 4 + 4); let best = 0, top = -9; set.forEach((c, i) => { let v = i === was ? -.35 : 0; for (const n of here) if (c.some(s => (n.midi - F.home - s) % 12 === 0)) v += n.beat % 4 === 0 ? 1.6 : 1; if (i === 0) v += .15; if (v > top) top = v, best = i; }); if (k === 0 || end && k === bars - 1) best = 0; chords.push(set[best]); was = best; }
  return { notes: notes.map(n => ({ ...n, t: n.beat * beat })), chords, beat, bars, len: (last + (end ? 5 : 1)) * beat, home: F.home };
}

// ---------------------------------------------------------------- the instruments

export class Sound {
  constructor(vol = {}) { this.vol = { bell: .8, music: .7, weather: .6, ...vol }; this.ctx = null; this.rnd = dice(4242); this.plucks = new Map(); this.stops = new Set(); }
  // Called from the first touch: a browser lets nothing sound before that
  wake(ctx) {
    if (this.ctx) { if (this.ctx.state !== 'running') this.ctx.resume?.(); return this; }
    try { if (globalThis.navigator?.audioSession) navigator.audioSession.type = 'playback'; } catch { } // heard on an iPhone with its side switch on silent, too
    const C = globalThis.AudioContext || globalThis.webkitAudioContext; if (!ctx && !C) return this; const c = this.ctx = ctx || new C({ latencyHint: 'interactive' }), g = v => { const n = c.createGain(); n.gain.value = v; return n; };
    const out = c.createDynamicsCompressor(); out.threshold.value = -12; out.ratio.value = 5; out.attack.value = .004; out.release.value = .22; this.master = g(1.55); this.master.connect(out); out.connect(c.destination);
    this.noise = this.buffer(3, (i, n, r) => r() * 2 - 1); let a = 0, b = 0, d = 0; this.pink = this.buffer(6, (i, n, r) => { const w = r() * 2 - 1; a = .997 * a + .029 * w; b = .985 * b + .032 * w; d = .95 * d + .048 * w; return (a + b + d + w * .02) * 2.4; });
    this.room = c.createConvolver(); this.room.buffer = this.valley(); this.wet = g(.55); this.room.connect(this.wet); this.wet.connect(this.master);
    this.bus = {}; for (const k of ['bell', 'music', 'weather']) { this.bus[k] = g(this.vol[k] ** 1.6); this.bus[k].connect(this.master); const s = this.bus[k + 'Room'] = g(this.vol[k] ** 1.6); s.connect(this.room); }
    this.weather(); return this;
  }
  volume(k, v) { this.vol[k] = v; if (this.ctx) for (const b of [this.bus[k], this.bus[k + 'Room']]) b.gain.setTargetAtTime(v ** 1.6, this.ctx.currentTime, .04); }
  buffer(secs, f) { const c = this.ctx, n = Math.round(secs * c.sampleRate), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0), r = dice(7 + n); for (let i = 0; i < n; i++) d[i] = f(i, n, r); return b; }
  valley() { // the far side answers after a third of a second, then the wood soaks it up
    const c = this.ctx, n = Math.round(2.6 * c.sampleRate), b = c.createBuffer(2, n, c.sampleRate); for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch), r = dice(11 + ch); let lp = 0; for (let i = 0; i < n; i++) { const t = i / c.sampleRate, far = t > .31 + ch * .023 ? Math.exp(-(t - .31) * 3.4) * .55 : 0, near = Math.exp(-t * 6.5) * .5; lp += ((r() * 2 - 1) - lp) * clamp(.55 - t * .2, .06, 1); d[i] = lp * (near + far) * .5; } } return b;
  }
  env(peak, at, a, d, hold = 0) { const g = this.ctx.createGain(); g.gain.setValueAtTime(.0001, at); g.gain.exponentialRampToValueAtTime(Math.max(peak, .0002), at + a); if (hold) g.gain.setValueAtTime(Math.max(peak, .0002), at + a + hold); g.gain.exponentialRampToValueAtTime(.0001, at + a + hold + d); return g; }
  to(node, bus, pan = 0, send = .3) { const c = this.ctx, p = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); if (p.pan) p.pan.value = clamp(pan, -1, 1); node.connect(p); p.connect(this.bus[bus]); const s = c.createGain(); s.gain.value = send; p.connect(s); s.connect(this.bus[bus + 'Room']); }
  osc(type, f, at, len, into) { const o = this.ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, at); o.connect(into); o.start(at); o.stop(at + len + .05); return o; }
  hiss(at, len, into, buf = this.noise) { const s = this.ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.connect(into); s.start(at, this.rnd() * 2); s.stop(at + len); return s; }
  band(f, q, type = 'bandpass') { const b = this.ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; return b; }
  get now() { return this.ctx ? this.ctx.currentTime : 0; }

  // A hand bell: the note itself, its twelfth strong above it, the clapper, and two of everything a hair apart so that it breathes
  bell(midi, { at = this.now, gain = 1, pan = 0, bus = 'bell', send = .5, soft = 0 } = {}) {
    if (!this.ctx) return; const f = hz(midi), mix = this.ctx.createGain(); mix.gain.value = .30 * gain; const bright = clamp((midi - 58) / 28, 0, 1);
    for (const [r, a, d] of [[.5, .10, 2.2], [1, 1, 3.0 - bright], [1.0035, .45, 2.6 - bright], [2.0, .12, 1.5], [3.0, .42 - soft * .22, 1.15], [3.012, .16, .9], [4.18, .15 * (1 - soft * .8), .5], [5.43, .13 * (1 - soft), .34], [6.79, .09 * (1 - soft), .2]]) { if (f * r > 12000) continue; const e = this.env(a, at, soft ? .008 : .0025, d); this.osc('sine', f * r, at, d + .1, e); e.connect(mix); }
    if (!soft) { const k = this.env(.34, at, .001, .035), b = this.band(Math.min(5200, f * 5), 1.4); this.hiss(at, .06, b); b.connect(k); k.connect(mix); } this.to(mix, bus, pan, send);
  }

  // A small harp: a plucked string, worked out once for each note
  pluck(midi, { at = this.now, gain = 1, pan = 0, bus = 'music', send = .35 } = {}) {
    if (!this.ctx) return; const c = this.ctx; let b = this.plucks.get(midi); if (!b) { const f = hz(midi), n = Math.max(2, Math.round(c.sampleRate / f - .5)), r = dice(midi * 9 + 1), ring = new Float32Array(n); let s = 0; for (let i = 0; i < n; i++) { s += ((r() * 2 - 1) - s) * .42; ring[i] = s; } let k = 0; const keep = clamp(.9985 - (midi - 50) * .00006, .99, .9992); b = this.buffer(2.6, i => { const v = ring[k], nx = ring[(k + 1) % n]; ring[k] = (v * .5 + nx * .5) * keep; k = (k + 1) % n; return v * Math.min(1, i / 40); }); this.plucks.set(midi, b); }
    const s = c.createBufferSource(); s.buffer = b; const g = c.createGain(); g.gain.setValueAtTime(.62 * gain, at); g.gain.setTargetAtTime(0, at + 1.7, .28); const lp = this.band(2600, .5, 'lowpass'); s.connect(lp); lp.connect(g); s.start(at); s.stop(at + 2.6); this.to(g, bus, pan, send); return s;
  }

  // Held notes under everything: two reeds, a little out of tune with each other
  pad(midis, { at = this.now, len = 4, gain = 1, bright = 700, bus = 'music' } = {}) { if (!this.ctx) return; const g = this.ctx.createGain(), lp = this.band(bright, .4, 'lowpass'); g.gain.setValueAtTime(.0001, at); g.gain.linearRampToValueAtTime(.055 * gain, at + Math.min(1.4, len * .4)); g.gain.setValueAtTime(.055 * gain, at + len * .7); g.gain.linearRampToValueAtTime(.0001, at + len + 1.2); for (const m of midis) for (const [t, d] of [['sawtooth', -5], ['triangle', 4]]) { const o = this.osc(t, hz(m), at, len + 1.3, lp); o.detune.value = d; } lp.connect(g); this.to(g, bus, 0, .4); return g; }

  // A sheep: a buzzing throat behind a mouth that opens. Lambs are high and short; the old ram is a door
  baa(kind, { at = this.now, gain = 1, pan = 0, midi = 0 } = {}) {
    if (!this.ctx) return; const K = { ewe: [300, .62, 1], lamb: [560, .36, 1.32], ram: [150, .85, .8], black: [235, .6, .92], wether: [190, .7, .88] }[kind] || [300, .6, 1], c = this.ctx, r = this.rnd; let f = midi ? hz(midi) : K[0] * (.92 + r() * .16); while (midi && f > K[0] * 1.45) f /= 2; while (midi && f < K[0] * .7) f *= 2; const len = K[1] * (.8 + r() * .45), mix = c.createGain(); mix.gain.value = 1;
    const throat = c.createGain(); throat.gain.value = 1; const o = this.osc('sawtooth', f, at, len + .1, throat), o2 = this.osc('square', f * 1.004, at, len + .1, throat); for (const x of [o, o2]) { x.frequency.setValueAtTime(f * .93, at); x.frequency.linearRampToValueAtTime(f * 1.05, at + len * .22); x.frequency.linearRampToValueAtTime(f * .9, at + len); }
    const shake = 7.5 + r() * 3 + (kind === 'lamb' ? 2 : 0), v = c.createGain(); v.gain.value = f * .035; this.osc('sine', shake, at, len + .1, v); v.connect(o.frequency); v.connect(o2.frequency); const trem = c.createGain(); trem.gain.value = .68; const tg = c.createGain(); tg.gain.value = .32; this.osc('sine', shake, at, len + .1, tg); tg.connect(trem.gain);
    for (const [fr, q, a] of [[620, 5, .9], [1180, 7, .75], [2500, 8, .34]]) { const b = this.band(fr * K[2], q), g = c.createGain(); g.gain.value = a; b.frequency.setValueAtTime(fr * K[2] * .72, at); b.frequency.linearRampToValueAtTime(fr * K[2], at + len * .25); b.frequency.linearRampToValueAtTime(fr * K[2] * .85, at + len); throat.connect(b); b.connect(g); g.connect(trem); }
    const breath = this.band(1900 * K[2], 1.2), bg = c.createGain(); bg.gain.value = .10; this.hiss(at, len, breath); breath.connect(bg); bg.connect(trem); const e = this.env(.34 * gain, at, .05, len * .55, len * .4); trem.connect(e); this.to(e, 'bell', pan, .35);
  }

  knock({ at = this.now, midi = 62, gain = 1, pan = 0 } = {}) { if (!this.ctx) return; const g = this.env(.5 * gain, at, .002, .09), b = this.band(640, 3); this.hiss(at, .12, b); b.connect(g); const h = this.env(.35 * gain, at, .002, .13); this.osc('triangle', 210, at, .15, h).frequency.exponentialRampToValueAtTime(120, at + .1); this.to(g, 'bell', pan, .2); this.to(h, 'bell', pan, .2); this.pluck(midi, { at: at + .03, gain: .8 * gain, pan, bus: 'bell' }); } // the gate, and a string for each one that is in
  step(kind = 'grass', pan = 0) { if (!this.ctx) return; const at = this.now, wet = kind === 'water', g = this.env(wet ? .4 : .55, at, .006, wet ? .16 : .07), b = this.band(wet ? 900 + this.rnd() * 500 : 2100 + this.rnd() * 900, wet ? 2 : .8); this.hiss(at, .2, b); b.connect(g); this.to(g, 'weather', pan, .1); }
  gone(pan = 0) { if (!this.ctx) return; const at = this.now; this.baa('ewe', { at, gain: .8, pan }); const g = this.env(.30, at + .16, .02, .7), b = this.band(260, 1.5); this.hiss(at + .16, .8, b); b.connect(g); this.to(g, 'bell', pan, .7); for (const [m, d] of [[45, 0], [46, .02]]) this.pluck(m, { at: at + .2 + d, gain: 1.1, bus: 'music' }); }
  howl({ at = this.now, gain = 1, pan = 0 } = {}) { if (!this.ctx) return; const f = 300 + this.rnd() * 60, g = this.env(.10 * gain, at, .5, 1.5, 1.2), b = this.band(700, .8, 'lowpass'); for (const [t, k] of [['triangle', 1], ['sine', 2.01]]) { const o = this.osc(t, f * k, at, 3.3, b); o.frequency.setValueAtTime(f * k * .8, at); o.frequency.exponentialRampToValueAtTime(f * k * 1.42, at + .7); o.frequency.setValueAtTime(f * k * 1.42, at + 1.5); o.frequency.exponentialRampToValueAtTime(f * k * .95, at + 3.2); } b.connect(g); this.to(g, 'weather', pan, 1.5); }
  growl(pan = 0) { if (!this.ctx) return; const at = this.now, g = this.env(.6, at, .04, .5, .1), b = this.band(420, 2.4), t = this.ctx.createGain(); t.gain.value = .5; const l = this.ctx.createGain(); l.gain.value = .5; this.osc('sawtooth', 27, at, .7, l); l.connect(t.gain); this.osc('sawtooth', 88, at, .7, b); b.connect(t); t.connect(g); this.to(g, 'bell', pan, .3); }
  curlew({ at = this.now, pan = 0, gain = 1 } = {}) { if (!this.ctx) return; const g = this.ctx.createGain(); g.gain.value = .045 * gain; let t = at; for (let i = 0; i < 3; i++) { const e = this.env(1, t, .05, .16, .22), o = this.osc('sine', 1150, t, .5, e); o.frequency.setValueAtTime(1150, t); o.frequency.exponentialRampToValueAtTime(1950 + i * 60, t + .4); e.connect(g); t += .62 - i * .04; } for (let i = 0; i < 9; i++) { const e = this.env(.8 - i * .06, t, .02, .07), o = this.osc('sine', 1700, t, .1, e); o.frequency.exponentialRampToValueAtTime(2250 - i * 40, t + .07); e.connect(g); t += .105; } this.to(g, 'weather', pan, 1.2); }
  owl({ at = this.now, pan = 0 } = {}) { if (!this.ctx) return; for (const [d, l] of [[0, .5], [1.05, .13], [1.3, .7]]) { const e = this.env(.06, at + d, .05, l * .6, l * .4), v = this.ctx.createGain(); v.gain.value = 9; const o = this.osc('sine', 372, at + d, l + .1, e); this.osc('sine', 11, at + d, l + .1, v); v.connect(o.frequency); this.to(e, 'weather', pan, 1.2); } }

  weather() { // wind in grass, a whistle over the wall, water: always there, turned up and down
    const c = this.ctx, make = (buf, f, q, type) => { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; const b = this.band(f, q, type), g = c.createGain(); g.gain.value = 0; s.connect(b); b.connect(g); g.connect(this.bus.weather); s.start(0, this.rnd() * 2); return { b, g }; };
    this.air = { low: make(this.pink, 420, .5), grass: make(this.noise, 3600, .4), whistle: make(this.pink, 980, 14), beck: make(this.noise, 1500, .7) }; this.gust = 0; this.next = 0;
  }
  // Every frame or so: how windy, how near the water, how dark, how near the wolves
  mood({ wind = .3, water = 0, light = 1, fear = 0, F, quiet = false }) {
    if (!this.ctx) return; const t = this.now, s = (p, v, k = .5) => p.setTargetAtTime(v, t, k); if (t > (this.gustAt || 0)) { this.gust = this.rnd(); this.gustAt = t + 1.5 + this.rnd() * 4; } const w = wind * (.55 + this.gust * .8);
    s(this.air.low.g.gain, .5 * w, 1.1); s(this.air.low.b.frequency, 300 + 380 * w, 1.2); s(this.air.grass.g.gain, .022 * w, .9); s(this.air.whistle.g.gain, .5 * Math.max(0, w - .42), 1); s(this.air.whistle.b.frequency, 760 + 520 * this.gust, 1.4); s(this.air.beck.g.gain, .085 * water, .3); s(this.air.beck.b.frequency, 1300 + 500 * this.gust, .3);
    if (water > .15 && this.rnd() < .25 * water) { const e = this.env(.03 * water, t, .01, .06), o = this.osc('sine', 500 + this.rnd() * 700, t, .1, e); o.frequency.exponentialRampToValueAtTime(900 + this.rnd() * 900, t + .06); this.to(e, 'weather', this.rnd() - .5, .2); }
    if (F && !quiet && t > this.next) { const set = moods(F), ch = set[this.turn = ((this.turn ?? -1) + 1) % Math.min(3, set.length)], h = F.home - 24; this.pad([h + ch[0], h + ch[2], h + 12 + ch[1]], { len: 7.5, gain: .75 + .35 * (1 - light), bright: 380 + 520 * light }); this.next = t + 7.2; this.now_ = ch; this.root = F.home; }
    if (fear > .05 && t >= (this.thud || 0)) { const g = this.env(.34 * fear, t, .01, .2), o = this.osc('triangle', 330, t, .25, g); o.frequency.exponentialRampToValueAtTime(130, t + .16); const kn = this.env(1.5 * fear, t, .002, .07), kb = this.band(640, 1.6); this.hiss(t, .07, kb); kb.connect(kn); this.to(kn, 'music', 0, .1); this.to(g, 'music', 0, .1); const g2 = this.env(.2 * fear, t + .2, .01, .2); this.osc('triangle', 220, t + .2, .25, g2); this.to(g2, 'music', 0, .1); this.thud = t + 1.5 - fear * .75; }
  }
  // The bell in play: the hill's own chord answers it, quietly, a moment later
  rung(midi, pan) { this.bell(midi, { pan, gain: 1 }); const ch = this.now_, t = this.now; if (!ch) return; const near = [...ch, ...ch.map(x => x + 12)].map(x => this.root - 12 + x).sort((a, b) => Math.abs(a - midi + 5) - Math.abs(b - midi + 5)); this.pluck(near[0], { at: t + .22, gain: .34, pan: -pan * .6 }); this.pluck(near[1], { at: t + .42, gain: .24, pan: pan * .3 }); }

  // Plays an arranged tune. onNote(i) as each note sounds. Returns { len, stop() }
  play(A, { onNote = () => { }, gain = 1, at = this.now + .15, flock = [], timers = globalThis } = {}) {
    const T = []; let dead = false; const g0 = this.ctx ? this.bus.music.gain.value : 0;
    if (this.ctx) { A.chords.forEach((ch, k) => { const t = at + k * 4 * A.beat, h = A.home, end = k === A.chords.length - 1; this.pad([h - 24 + ch[0], h - 12 + ch[1], h - 12 + ch[2]], { at: t, len: 4 * A.beat * (end ? 1.3 : .96), gain: 1.0 * gain, bright: 900 }); this.pluck(h - 24 + ch[0], { at: t, gain: .85 * gain }); if (!end) { this.pluck(h - 24 + ch[2], { at: t + 2 * A.beat, gain: .55 * gain }); [0, 1, 2, 1, 0, 2, 1, 2].forEach((c, i) => i && i !== 4 && this.pluck(h - 12 + ch[c] + (i > 4 ? 12 : 0), { at: t + i * A.beat / 2, gain: (.20 + (i % 2 ? 0 : .06)) * gain, pan: i % 2 ? .35 : -.35 })); } else [0, 1, 2, 3].forEach(i => this.pluck(h - 12 + (ch[i % 3] + (i > 2 ? 12 : 0)), { at: t + i * .09, gain: .42 * gain, pan: i * .2 - .3 })); });
      for (const n of A.notes) { this.bell(n.midi, { at: at + n.t, gain: .82 * gain, bus: 'music', soft: .35, send: .6, pan: (n.row - 4.5) * .05 }); } flock.forEach((k, i) => this.baa(k, { at: at + A.notes.at(-1).t + A.beat * 1.2 + i * .11 + this.rnd() * .1, gain: .34, midi: A.home + [0, 7, 4, 12][i % 4], pan: (i % 2 ? 1 : -1) * .4 })); }
    const now = this.now; for (const n of A.notes) T.push(timers.setTimeout(() => dead || onNote(n), Math.max(0, (at + n.t - now) * 1000))); return { len: A.len + (at - now), stop: () => { if (dead) return; dead = true; T.forEach(timers.clearTimeout); if (this.ctx) { const b = [this.bus.music, this.bus.musicRoom], t = this.now, v = this.vol.music ** 1.6; for (const x of b) { x.gain.cancelScheduledValues(t); x.gain.setTargetAtTime(0, t, .12); } this.bus.music = this.ctx.createGain(); this.bus.musicRoom = this.ctx.createGain(); this.bus.music.gain.value = this.bus.musicRoom.gain.value = v; this.bus.music.connect(this.master); this.bus.musicRoom.connect(this.room); this.next = 0; } } };
  }

  // The title's own tune: a slow three, as somebody would hum it walking down
  theme(o = {}) {
    const B = .74, L = [[0, 69, 1], [1, 71, .5], [1.5, 74, 1.5], [3, 78, 1], [4, 76, 1], [5, 74, 1], [6, 71, 1.5], [7.5, 69, .5], [8, 66, 1], [9, 69, 3], [12, 71, 1], [13, 74, 1], [14, 76, 1], [15, 78, 1.5], [16.5, 81, .5], [17, 78, 1], [18, 76, 1], [19, 74, .5], [19.5, 71, .5], [20, 69, 1], [21, 74, 3]], C = [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2], [-7, -3, 0], [0, 4, 7], [-5, -1, 2], [0, 4, 7]];
    const at = this.now + .2, T = []; let dead = false; if (this.ctx) { C.forEach((c, k) => { const t = at + k * 3 * B; this.pad(c.map(x => 50 + x + (x < 0 ? 12 : 0)), { at: t, len: 3 * B, gain: .8, bright: 650 }); this.pluck(38 + c[0] + (c[0] < -5 ? 12 : 0), { at: t, gain: .7 }); this.pluck(62 + c[1], { at: t + B, gain: .3, pan: -.3 }); this.pluck(62 + c[2], { at: t + 2 * B, gain: .3, pan: .3 }); }); for (const [b, m] of L) this.bell(m, { at: at + b * B, gain: .6, bus: 'music', soft: .5, send: .7 }); }
    return { len: 24 * B + 6, stop: () => { if (!dead) { dead = true; this.play({ chords: [], notes: [{ t: 0, midi: 60, row: 0 }], beat: 1, len: 0, home: 60 }, { gain: 0, timers: { setTimeout: () => 0, clearTimeout() { } } }).stop(); } } };
  }
}
