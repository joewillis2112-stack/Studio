"""The cameras really are far apart: python real/test_range.py. One made-up scene, dim and bright, through each of them. Range is the point (range-1 in docs/VERDICTS.md), so nothing may quietly pull them together."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from develop import camera
y, x = np.mgrid[0:800, 0:1200].astype(float); g = np.random.default_rng(1); fine = .5 + .5 * np.sign(np.sin(x / 1.15) * np.sin(y / 1.15)); base = np.where(x < 600, .30, .10 + .5 * fine) * np.where(y < 400, 1, .6); scene = base[..., None] * [1, .97, .92]
def grain(p): a = p[40:-40, 30:p.shape[1] // 2 - 60].astype(float).mean(2); return float((a - (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4)[2:-2, 2:-2].std())
def detail(p): a = p[40:-40, p.shape[1] // 2 + 60:-30].astype(float).mean(2); return float(a.std())
bad = []
for name, lux in (('bright', 5.0), ('dim', .05)):
    P = {k: camera(k, scene * lux, jpeg=0) for k in ('studio', 'phone', 'ds')}; G, D = {k: grain(p) for k, p in P.items()}, {k: detail(p) for k, p in P.items()}; print(name, 'grain', {k: round(v, 2) for k, v in G.items()}, 'fine detail', {k: round(v, 1) for k, v in D.items()}, flush=True)
    if not G['ds'] > 1.5 * max(G['phone'], G['studio']) or name == 'dim' and not G['phone'] > 2 * G['studio']: bad.append(name + ': grain')  # (in good light a phone is as clean as anything: it wipes its grain away, and detail with it)
    if not (D['studio'] > 1.2 * D['phone'] > 1.44 * D['ds']): bad.append(name + ': detail')
    if P['ds'].shape[1] != 640 or P['studio'].shape[1] != 1200: bad.append('size')
print('range: ' + ('ok' if not bad else 'WRONG ' + ', '.join(bad))); sys.exit(bool(bad))
