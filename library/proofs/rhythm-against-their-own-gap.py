"""Things a player does when they have to (rings, shots, steps), 1.5 to 6 s apart, made into a tune. before: each on the nearest half beat of the clock. after: each gap read against that player's own middle gap, as short, plain, long or a breath. How long is the tune, and how much of it is empty bars?"""
import random, statistics, sys
def tune(t, how):
    if how == 'before': return [round(x / .3) * .5 for x in t]
    g = [b - a for a, b in zip(t, t[1:])]; m = statistics.median(g); out = [0.]
    for x in g: k = x / m; out.append(out[-1] + (.5 if k < .62 else 1 if k < 1.5 else 2 if k < 2.6 else 3))
    return out
L, E = [], []
for s in range(300):
    r = random.Random(s); t = [0]
    for _ in range(24): t.append(t[-1] + r.lognormvariate(1.0, .45))
    b = tune(t, sys.argv[1]); L.append((b[-1] - b[0]) * .6); bars = int(b[-1] // 4) + 1; E.append(100 * (bars - len({int(x // 4) for x in b})) / bars)
print(f'25 notes last {statistics.mean(L):.0f} seconds, {statistics.mean(E):.0f}% of the bars are empty' + (', a tune' if statistics.mean(L) < 30 else '')); sys.exit(statistics.mean(L) >= 30)
