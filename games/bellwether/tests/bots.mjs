// Is it a game? Bots that see only what a player could, over many evenings. node games/bellwether/tests/bots.mjs [games] [bot]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { FIELDS, start, step, ring, far, reach } from '../src/rules.js';
const SHAPES = { wide: [1067, 600], tall: [544, 1177], square: [800, 800] };

// Fetches the way people do: up to the farthest one, then down again with whoever is about, a stretch at a time, ring, wait, go on. When those are in, back up for the rest.
// lag: how long they take to see what to do. gap: how often they ring. blur: how far beside the right place they stand
const herder = (lag, gap, blur) => S => {
  let think = 0, since = 9, to = S.me, call = false, mode = 'fetch', slow = 0, alone = 0; const m = S.me, up = o => S.L.P(o.x, o.y), miss = q => ({ x: q.x + (S.rnd() - .5) * blur * 2, y: q.y + (S.rnd() - .5) * blur * 1.6 });
  return dt => {
    think -= dt; since += dt; slow += dt; let r = false;
    if (call && since > gap && far(m, to) < 14 + blur * .5) { r = true; since = 0; call = false; think = Math.max(think, lag); slow = 0; }
    if (think < 0) {
      think = .35 + S.rnd() * .3; const A = S.sheep.filter(s => s.st !== 'home' && s.st !== 'gone'), tame = A.filter(s => s.kind !== 'black'), black = A.find(s => s.kind === 'black'); if (!A.length) return {};
      const near = tame.filter(s => far(s, m) < 135); alone = near.length ? 0 : alone + .45; const gate = { x: S.gate.x, y: S.gate.y + 8 };
      if (black && (!tame.length || far(black, S.gate) < 150 && !near.length)) { const d = Math.hypot(black.x - S.gate.x, black.y - S.gate.y) || 1; const q = miss({ x: black.x + (black.x - S.gate.x) / d * 58, y: black.y + (black.y - S.gate.y) / d * 48 }); if (since > gap || far(m, q) > 60) to = q; call = true; mode = 'fetch'; }
      else if (mode === 'fetch') { const f = tame.reduce((a, b) => far(b, S.gate) > far(a, S.gate) ? b : a); if (far(m, f) < 60) { mode = 'drive'; slow = 0; alone = 0; } else if (far(m, to) < 20 || to === m || S.rnd() < .5) to = miss(f); call = false; }
      if (mode === 'drive') {
        if (alone > 2.2) { mode = 'fetch'; call = false; to = m; }
        else if (!call && slow > 1.2) {
          const bar = S.bars.map(b => b.gaps.reduce((p, q) => far(q, m) < far(p, m) ? q : p)).find(g => near.some(s => ((s.x - g.x) * g.nx + (s.y - g.y) * g.ny) * ((S.gate.x - g.x) * g.nx + (S.gate.y - g.y) * g.ny) < 0)), side = bar && Math.sign((S.gate.x - bar.x) * bar.nx + (S.gate.y - bar.y) * bar.ny);
          const goal = bar ? { x: bar.x + bar.nx * side * 34, y: bar.y + bar.ny * side * 34 } : gate, c = near.length ? near.reduce((a, s) => ({ x: a.x + s.x / near.length, y: a.y + s.y / near.length }), { x: 0, y: 0 }) : m, d = Math.hypot(goal.x - c.x, goal.y - c.y), k = Math.min(1, 120 / (d || 1));
          to = miss({ x: c.x + (goal.x - c.x) * k, y: c.y + (goal.y - c.y) * k }); call = true;
        }
      }
    }
    return { go: { to }, ring: r };
  };
};
const BOTS = {
  idle: () => () => ({}),
  'rings at the gate': S => { let t = 0; return dt => { t += dt; const r = t > 1.6; if (r) t = 0; return { go: { to: { x: S.gate.x, y: S.gate.y } }, ring: r }; }; },
  'a beginner': herder(1.6, 2.6, 34), 'a player': herder(.7, 1.9, 20), 'a good player': herder(.2, 1.4, 8),
};

function play(name, n, W, H, games) {
  let won = 0, home = 0, notes = 0, secs = 0, kinds = 0, lost = 0;
  for (let k = 0; k < games; k++) { const S = start(n, W, H, { seed: k + 1 }), bot = BOTS[name](S), dt = 1 / 24; while (!S.over) { const a = bot(dt); if (a.ring) ring(S); step(S, dt, a.go); S.events.length = 0; } won += S.over === 'won'; home += S.home / S.sheep.length; lost += S.gone; notes += S.tune.length; secs += S.t; kinds += new Set(S.tune.map(x => x.row)).size; }
  return { won: won / games, home: home / games, notes: notes / games, secs: secs / games, kinds: kinds / games, lost: lost / games };
}

if (!isMainThread) { const { jobs, games } = workerData; for (const j of jobs) parentPort.postMessage({ ...j, r: play(j.bot, j.n, ...SHAPES[j.shape], games) }); }
else {
  const games = +process.argv[2] || 24, only = process.argv[3], jobs = Object.keys(SHAPES).flatMap(shape => Object.keys(BOTS).filter(b => !only || b.includes(only)).flatMap(bot => FIELDS.map((_, n) => ({ shape, bot, n })))), T = {}, bad = [];
  await Promise.all([0, 1, 2, 3].map(i => new Promise(done => { const w = new Worker(new URL(import.meta.url), { workerData: { jobs: jobs.filter((_, k) => k % 4 === i), games } }); w.on('message', m => { T[m.shape + m.bot + m.n] = m.r; }); w.on('error', e => { throw e; }); w.on('exit', done); })));
  for (const shape of Object.keys(SHAPES)) {
    console.log(`\n${shape}`.padEnd(20) + FIELDS.map(f => f.name.padEnd(21)).join(''));
    for (const bot of Object.keys(BOTS)) { if (!T[shape + bot + 0]) continue; console.log(bot.padEnd(19) + FIELDS.map((F, n) => { const r = T[shape + bot + n], w = Math.round(r.won * 100), at = ` (${shape})`;
      if (bot === 'idle' && w > 0) bad.push(F.name + ' is won by doing nothing' + at); if (bot === 'rings at the gate' && w > 10) bad.push(F.name + ' is won by standing at the gate' + at);
      if (bot === 'a good player' && w < 80) bad.push(`${F.name} is too hard for a good player: ${w}%` + at); if (bot === 'a player' && w < 50) bad.push(`${F.name} is too hard for a player: ${w}%` + at); if (bot === 'a beginner' && n === 0 && w < 85) bad.push(`the first field turns beginners away: ${w}%` + at);
      return `${w}% ${Math.round(r.home * 100)}h ${r.lost.toFixed(1)}w ${Math.round(r.notes)}/${Math.round(r.kinds)}n ${Math.round(r.secs)}s`.padEnd(21); }).join('')); }
  }
  console.log('\n(won, share home, taken by wolves, notes rung / different ones, seconds)\n' + (bad.length ? 'NOT YET:\n  ' + bad.join('\n  ') : 'it is a game')); process.exit(bad.length ? 1 : 0);
}
