"""How much of the picture does the thing fill? A mug as a phone sees it from where a careful photographer would stand (three blank instances, asked: "40 to 70 cm", "arm's length") and from where people really hold it, against 38,000 real snapshots of things (Google's Open Images: whoever drew the boxes had never heard of us)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'real')); import gather
CUP = sorted(max(v['k'].get('coffee cup', 0), v['k'].get('mug', 0)) ** .5 for v in gather.snapshots().values() if 'coffee cup' in v['k'] or 'mug' in v['k']); low, mid = CUP[len(CUP) // 4], CUP[len(CUP) // 2]
d = dict(before=.55, after=.16)[sys.argv[1]]; share = math.sqrt(.11 / (d * 24 / 26) * (.10 / (d * 36 / 26)))  # a mug 11 by 10 cm, a phone's 26 mm lens, held upright
print(f'{100 * share:.0f}% of the picture from {100 * d:.0f} cm; in {len(CUP)} real ones the cup fills {100 * mid:.0f}%, and three in four fill over {100 * low:.0f}%: ' + ('like the real ones' if share > low else 'too far')); sys.exit(share <= low)
