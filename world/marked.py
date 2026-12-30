"""Was the light baked for the set as it is now? The atlas changes with the set, so old light on new shapes looks like camouflage; and a draft's stripes on small things are its size (512 pixels for everything), not a fault. bake.py notes what it baked, bake.py and pack.py say when it no longer fits, and build.mjs looks once more."""
import hashlib, json, os, re


def mark(dir):
    """The place's code in ten letters, comments and spacing aside (build.mjs works it out the same way)."""
    return hashlib.sha1(re.sub(r'\s+', ' ', re.sub(r'(^|\s)#[^\n]*', r'\1', open(os.path.join(dir, 'place.py'), encoding='utf-8').read())).encode()).hexdigest()[:10]


def read(out): f = os.path.join(out, 'baked.json'); return json.load(open(f)) if os.path.exists(f) else {}
def note(out, steps, now, draft): B = read(out); B.update({s: [now, bool(draft)] for s in steps}); json.dump(B, open(os.path.join(out, 'baked.json'), 'w'))


def stale(out, now):
    """What to say about it, or nothing."""
    B = {k: v for k, v in read(out).items() if k in ('set', 'light', 'ground', 'pano')}; old = [k for k, (m, _) in B.items() if m != now]; draft = [k for k, (_, d) in B.items() if d]
    return ([f'place.py has changed since {", ".join(old)} {"was" if len(old) == 1 else "were"} baked: bake again, all of it, or old light lies on new shapes like camouflage'] if old else []) + ([f'draft light in {", ".join(draft)}: stripes and blotches on small things are its size, not a fault'] if draft else [])
