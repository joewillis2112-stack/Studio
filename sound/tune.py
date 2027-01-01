"""Finds the numbers of a sound by listening: python sound/tune.py NAME [NAME ...] [--tries 140] [--luck 1: other dice] [--check: only says how each one is heard]    about two minutes each
From what settings.js has it tries others, near and far, and keeps what both listeners of ear.py agree on: hundreds by the quick one, the best of those by the slow one. Then it listens to eight takes that had no part in the choosing, and writes settings.js only if more of those are heard as what they are. It can't say whether a sound is lovely."""
import json, os, random, re, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ear
HERE = ear.HERE; FILE = os.path.join(HERE, 'settings.js')
ABOVE = {'Animal', 'Domestic animals, pets', 'Livestock, farm animals, working animals', 'Wild animals', 'Outside, rural or natural', 'Sound effect'}  # true of it, but says nothing
DECOYS = ['a cartoon boing', 'a synthesizer', 'static noise', 'a person speaking', 'music', 'an engine running']
HEARD = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{ HEARD }} from '{HERE}/palette.js'; console.log(JSON.stringify(HEARD))"], capture_output=True, text=True, check=True).stdout)
settings = lambda: {m[1]: json.loads(m[2]) for m in re.finditer(r'^  (\w+): (\{.*\}),?$', open(FILE).read(), re.M)}


def takes(jobs):
    """[(name, settings with a seed)] -> samples"""
    with tempfile.TemporaryDirectory() as d:
        J = [dict(f=f'{d}/{i}.f32', name=n, o=o) for i, (n, o) in enumerate(jobs)]; subprocess.run(['node', os.path.join(HERE, 'make.mjs'), '--many'], input=json.dumps(J), text=True, check=True); return [np.fromfile(j['f'], np.float32).astype(float) for j in J]


def level(x): return x * min(1, 10 ** ((-17 - ear.loudness(x)) / 20))
SAY = list(dict.fromkeys(v[1] for v in HEARD.values())) + DECOYS
def suits(n, r): kin = {v[1] for v in HEARD.values() if set(v[0]) & set(HEARD[n][0])}; return sum(s for t, s, _ in r['like'] if t in kin)


def judge(jobs):
    """[(how well 0 to 1, is it named right at once, the first name, both listeners' say)]"""
    out = []
    for (n, _), r in zip(jobs, ear.listen([level(x) for x in takes(jobs)], SAY, 40)):
        tags = HEARD[n][0]; p = dict(map(tuple, r['names'])); w = max(p.get(t, 0) for t in tags); u = max([v for t, v in p.items() if t not in tags and t not in ABOVE], default=0); first = next(t for t, _ in r['names'] if t not in ABOVE or t in tags); a = w / (w + u + 1e-9) * min(1, w / .15); b = suits(n, r); out.append((float(np.sqrt(a * b)), first in tags, first, (round(w, 2), round(b, 2))))
    return out


def sift(n, C, keep):
    """Many settings, by the quick listener alone: the best few."""
    J = [(n, {**c, 'seed': s}) for c in C for s in (1, 2)]; R = ear.listen([level(x) for x in takes(J)], SAY, 0); v = [min(suits(n, R[2 * i]), suits(n, R[2 * i + 1])) for i in range(len(C))]; return [C[i] for i in np.argsort(v)[::-1][:keep]]


def other(p, g, by):
    """The same settings, some of them moved."""
    def move(v):
        if isinstance(v, list): return [move(x) for x in v]
        return v if g.random() < .35 or isinstance(v, bool) else type(v)(max(1, round(v * np.exp(g.gauss(0, by))))) if isinstance(v, int) and v > 20 else float(f'{v * np.exp(g.gauss(0, by)):.3g}')
    return {k: move(v) for k, v in p.items()}


def held(n, p): R = judge([(n, {**p, 'seed': s}) for s in range(101, 109)]); return sum(r[1] for r in R), float(np.mean([r[0] for r in R])), R


if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index('--' + k) + 1]) if '--' + k in a else d; names = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1] in ('--luck', '--tries'))] or list(HEARD)
    for n in names:
        S = settings(); best = S[n]; was = held(n, best)
        if '--check' not in a:
            g = random.Random(n + str(opt('luck', 0)))
            for by, tries, keep in ((.6, opt('tries', 140), 9), (.28, opt('tries', 140) // 2, 7), (.12, opt('tries', 140) // 4, 5)):  # far, near, nearer; the slow listener hears only what the quick one liked
                C = [best, *sift(n, [other(best, g, by * g.choice((.5, 1, 1.5))) for _ in range(tries)], keep)]; R = judge([(n, {**c, 'seed': s}) for c in C for s in (1, 2)]); best = C[int(np.argmax([min(R[2 * i][0], R[2 * i + 1][0]) + .3 * (R[2 * i][0] + R[2 * i + 1][0]) for i in range(len(C))]))]
            now = held(n, best)
            if now[:2] > was[:2] and best != S[n]: S = settings(); S[n] = best; s = open(FILE).read(); open(FILE, 'w').write(re.sub(rf'^  {n}: \{{.*\}}(,?)$', lambda m: f'  {n}: {json.dumps(best, separators=(",", ":"))}{m[1]}', s, flags=re.M)); was_, was = was, now; print(f'{n}: {was_[0]} of 8 before, {now[0]} now. Written', flush=True)
        print(f"{n}: {was[0]} of 8 heard as what it is ({was[1]:.2f}); called " + ', '.join(f'{t} x{c}' for t, c in sorted({t: sum(r[2] == t for r in was[2]) for t in {r[2] for r in was[2]}}.items(), key=lambda x: -x[1])[:4]), flush=True)
