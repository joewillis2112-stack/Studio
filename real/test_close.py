"""The close look finds the one busy corner of an empty picture (the-close-look). python real/test_close.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import close
g = np.random.default_rng(1); a = np.full((1500, 2200, 3), 120, np.uint8); a[1290:1410, 60:260] = g.integers(0, 255, (120, 200, 3)); P = close.places(Image.fromarray(a), 8); b = P[0]
assert b[0] <= 60 and b[2] >= 260 and b[1] <= 1290 and b[3] >= 1410, f'missed the corner: {b}'
assert all(0 <= p[0] and 0 <= p[1] and p[2] <= 2200 and p[3] <= 1500 for p in P), 'a place hangs over the edge'
assert len(close.places(Image.fromarray(a[:300, :400]), 8)) == 1, 'a small picture is one place'
q = close.places(Image.fromarray(a), 3, at=[(.5, .5)])[0]; assert q[0] < 1100 < q[2] and q[1] < 750 < q[3], 'the subject was not looked at first'
import tempfile; f = os.path.join(tempfile.mkdtemp(), 'x.png'); Image.fromarray(a).save(f); assert Image.open(close.glance([f, f, f])).size == (540, 180), 'the far look lays them side by side'
print('close: ok')
