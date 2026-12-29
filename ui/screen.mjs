// Looks at a page the way a phone shows it: node studio.mjs screen FILE.html [out.png] [--wait 2500] [--tap "Settings"]
// Four sizes in one picture, with the real fonts, and what a careful eye would catch, said without being asked: things too small to press, off the edge, over each other, hard to read,
// a typeface that never arrived, errors. --tap presses what has those words first, to see the screen behind it (more than once for several steps). What it says is measured; whether it's any good is for looking.
import { chromium, CHROME } from '../tools/browser.mjs';
import fs from 'node:fs'; import path from 'node:path';
const a = process.argv.slice(2), val = k => a.flatMap((x, i) => x === '--' + k ? [a[i + 1]] : []), free = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')), file = path.resolve(free[0] || ''), out = path.resolve(free[1] || 'build/ui/' + path.basename(file, '.html') + '.png');
if (!free[0] || !fs.existsSync(file)) { console.log('Which page? node studio.mjs screen FILE.html'); process.exit(1); }
const SIZES = [[390, 844], [375, 553], [360, 640], [844, 390]], b = await chromium.launch({ executablePath: CHROME }), wait = +(val('wait')[0] || 2500), src = fs.readFileSync(file, 'utf8'), found = new Map(), shots = [];
const say = (what, size) => found.set(what, [...(found.get(what) || []), size]);

// in the page: everything one can press, every line of words, and where they are
const read = () => {
  const seen = e => { const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return 0; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity < .06) return 0; } return 1; };
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, name = e => (e.getAttribute('aria-label') || e.innerText || e.title || e.id || e.tagName).replace(/\s+/g, ' ').trim().slice(0, 28);
  const scrolls = e => { for (let x = e.parentElement; x; x = x.parentElement) if (/auto|scroll/.test(getComputedStyle(x).overflowY) && x.scrollHeight > x.clientHeight + 2) return 1; return document.documentElement.scrollHeight > innerHeight + 2; };
  const press = [...document.querySelectorAll('button,a[href],select,input:not([type=hidden]),[role=button],[onclick]')].filter(seen), line = e => { const s = getComputedStyle(e), c = s.color.match(/[\d.]+/g).map(Number); let o = c[3] ?? 1; for (let x = e; x; x = x.parentElement) o *= +getComputedStyle(x).opacity; return { text: name(e), box: box(e), size: parseFloat(s.fontSize), bold: +s.fontWeight >= 700, color: c.slice(0, 3), strong: o, font: s.fontFamily.split(',')[0].replace(/["']/g, '').trim(), off: !!e.closest('[disabled],[aria-disabled=true]') }; };
  const words = [...document.querySelectorAll('body *')].filter(e => !/^(SCRIPT|STYLE)$/.test(e.tagName) && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1) && seen(e));
  return { W: innerWidth, H: innerHeight, wide: document.documentElement.scrollWidth, press: press.map((e, i) => ({ ...line(e), inside: press.map((q, j) => j !== i && (q.contains(e) || e.contains(q))), scrolls: scrolls(e), tap: getComputedStyle(e).webkitTapHighlightColor })), words: words.map(line), late: [...document.fonts].filter(f => f.status === 'error').map(f => f.family.replace(/["']/g, '')) };
};
// in a page of its own: how well do words stand out from what is really behind them? The colour of the words is known; what is behind is the middle of everything in their box that isn't that colour.
const contrast = async ({ png, lines, k }) => {
  const i = new Image(); i.src = png; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0);
  const L = ([r, g_, b_]) => [r, g_, b_].map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, j) => s + v * [.2126, .7152, .0722][j], 0);
  return lines.map(({ box: [x0, y0, x1, y1], color, strong }) => {
    const x = Math.max(0, Math.round(x0 * k)), y = Math.max(0, Math.round(y0 * k)), w = Math.min(c.width - x, Math.round((x1 - x0) * k)), h = Math.min(c.height - y, Math.round((y1 - y0) * k)); if (w < 3 || h < 3) return 99;
    const d = g.getImageData(x, y, w, h).data, P = []; for (let p = 0; p < d.length; p += 4 * Math.max(1, Math.floor(d.length / 4 / 4000))) if (Math.abs(d[p] - color[0]) + Math.abs(d[p + 1] - color[1]) + Math.abs(d[p + 2] - color[2]) > 90) P.push([d[p], d[p + 1], d[p + 2]]);
    if (P.length < 8) return 1; P.sort((p, q) => L(p) - L(q)); const back = P[P.length >> 1], fore = color.map((v, j) => v * strong + back[j] * (1 - strong)), [m, n] = [L(fore), L(back)].sort((p, q) => q - p); return (m + .05) / (n + .05);
  });
};
const helper = await b.newPage();
await Promise.all(SIZES.map(async ([w, h], n) => {
  const at = `${w}x${h}`, p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); p.on('pageerror', e => say(`error: ${String(e.message).slice(0, 140)}`, at)); p.on('requestfailed', r => /^https?:/.test(r.url()) && say(`could not load ${r.url().slice(0, 90)}`, at));
  await p.goto('file://' + file); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(wait);
  for (const t of val('tap')) { const e = p.getByText(t, { exact: false }).first(); if (await e.count()) { await e.tap(); await p.waitForTimeout(900); } else say(`nothing says "${t}" to tap`, at); }
  const png = 'data:image/png;base64,' + (await p.screenshot()).toString('base64'), r = await p.evaluate(read), q = await helper.evaluate(contrast, { png, lines: r.words, k: 2 }); shots[n] = [png, w, h]; await p.close();
  if (r.wide > w + 1) say(`the page is ${r.wide - w} px wider than the phone`, at); // (a phone then shrinks everything to fit, so its own width says nothing)
  r.press.forEach((e, i) => {
    const [x0, y0, x1, y1] = e.box; if (Math.min(x1 - x0, y1 - y0) < 43.5) say(`"${e.text}" is ${Math.round(x1 - x0)} by ${Math.round(y1 - y0)} px: 44 is the least a finger can hit`, at);
    if (x0 < -1 || x1 > w + 1 || (y0 < -1 || y1 > h + 1) && !e.scrolls) say(`"${e.text}" runs off the screen`, at);
    r.press.forEach((o, j) => { if (j < i && !e.inside[j]) { const x = Math.min(x1, o.box[2]) - Math.max(x0, o.box[0]), y = Math.min(y1, o.box[3]) - Math.max(y0, o.box[1]); if (x > 2 && y > 2) say(`"${e.text}" lies over "${o.text}"`, at); } });
    if (!/, 0\)|transparent/.test(e.tap)) say('every tap flashes: set -webkit-tap-highlight-color: transparent', at);
  });
  r.words.forEach((e, i) => { const [x0, y0, x1, y1] = e.box; if (x1 < 0 || y1 < 0 || x0 > w || y0 > h) return; if (e.size < 11.5 && !e.off) say(`"${e.text}" is ${e.size.toFixed(0)} px: too small to read on a phone`, at); const least = e.size >= 24 || e.bold && e.size >= 18.6 ? 3 : 4.5; if (!e.off && q[i] < least * .93) say(`"${e.text}" is hard to read, ${q[i].toFixed(1)} to 1 against what is behind it (${least} is the least)`, at); });
  r.late.forEach(f => say(`the typeface ${f} never arrived`, at));
}));
if (/animation|requestAnimationFrame/.test(src) && !/prefers-reduced-motion/.test(src)) say('it moves, and has nothing for people who asked their phone for less movement (prefers-reduced-motion)', 'any');
const k = .62, sheet = await b.newPage({ viewport: { width: Math.round((390 + 375 + 360 + 844) * k) + 50, height: Math.round(844 * k) + 20 }, deviceScaleFactor: 1.4 });
await sheet.setContent(`<body style="margin:10px;background:#777;display:flex;gap:10px;align-items:flex-start">${shots.map(([s, w, h]) => `<img src="${s}" style="width:${w * k}px;height:${h * k}px">`).join('')}`); fs.mkdirSync(path.dirname(out), { recursive: true }); await sheet.screenshot({ path: out }); await b.close();
const all = [...found].sort((x, y) => y[1].length - x[1].length); for (const [what, on] of all.slice(0, 14)) console.log(`look over: ${what}${on[0] === 'any' ? '' : on.length === SIZES.length ? ' (every size)' : ` (${[...new Set(on)].join(', ')})`}`);
if (all.length > 14) console.log(`look over: and ${all.length - 14} more`); if (!all.length) console.log('look over: nothing wrong that can be measured');
console.log(`look: ${out}`);
