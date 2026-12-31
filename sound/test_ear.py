"""Does the ear hear what is there? python sound/test_ear.py    Sounds whose answer is known, made here; then the palette, by calls nobody tuned it on."""
import os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ear
R = ear.R; bad = []; ok = lambda c, t: c or bad.append(t); t = np.arange(2 * R) / R; tone = lambda f, t: sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6)) * .2; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
half = np.arange(R // 2) / R; line = [60, 64, 67, 72, 71, 65, 62, 59]; fade = np.exp(-6 * half) * np.minimum(1, (half[-1] - half) * 50)
KNOWN = dict(line=np.concatenate([tone(hz(m), half) * fade for m in line]), sine=.5 * np.sin(2 * np.pi * 440 * t), semitone=.4 * (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 466.16 * t)), octave=.4 * (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 880 * t)), noise=np.random.default_rng(1).normal(0, .2, 2 * R), low=.6 * np.sin(2 * np.pi * 70 * t), hot=np.clip(3 * np.sin(2 * np.pi * 300 * t), -1, 1), cut=np.r_[tone(300.6, half), np.zeros(R // 4), tone(410, half)])
M = {k: ear.measure(x) for k, x in KNOWN.items()}
ok([n[1] for n in M['line']['notes']] == [ear.note(hz(m)) for m in line], f"a line of eight notes was written down as {[n[1] for n in M['line']['notes']]}"); ok(M['semitone']['rough'] > .7 > .1 > M['octave']['rough'], 'two tones that grate are not told from two that agree'); ok(M['noise']['noise'] > .15 > .02 > M['sine']['noise'], 'noise is not told from a tone')
ok(M['low']['phone'] < .1 and M['sine']['phone'] > .9, 'it does not know what a phone loses'); ok(M['hot']['clipped'] > 1000 and not M['sine']['clipped'], 'it does not see clipping'); ok(M['cut']['clicks'] and not M['sine']['clicks'] and not M['line']['clicks'], 'it does not see a click where a sound is cut off, or sees one where there is none')
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['node', os.path.join(ear.HERE, 'palette.js'), 'ewe', 'lamb', 'ram', '--seed', '21,22,23,24', '--out', d], check=True, capture_output=True); F = sorted(os.listdir(d)); X = [ear.load(os.path.join(d, f)) for f in F]
    L = ear.listen([KNOWN['sine'], KNOWN['noise'], *X], ['a sheep bleating', 'a cartoon boing', 'static noise', 'a synthesizer']); first = [r['names'][0][0] for r in L]; ok('Sine' in first[0], f'a sine wave is called {first[0]}'); ok(first[1] in ('Static', 'White noise', 'Pink noise', 'Noise'), f'noise is called {first[1]}')
    sheep = sum(n in ('Sheep', 'Bleat', 'Goat') for n in first[2:]); ok(sheep >= 9, f'only {sheep} of 12 sheep are heard as sheep: {first[2:]}'); ok(L[1]['like'][0][0] == 'static noise', 'the second listener does not know noise')
    p = ear.draw(X[:2], [{**ear.measure(x), **w} for x, w in zip(X, L[2:4])], F[:2], os.path.join(d, 'a.png')); ok(os.path.getsize(p) > 20000, 'the picture is empty')
print('\n'.join(bad) if bad else f'the ear hears: eight notes of eight, roughness, noise, clipping, clicks, what a phone loses; {sheep} of 12 made sheep are sheep'); sys.exit(bool(bad))
