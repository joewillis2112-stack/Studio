"""Things nobody at Poly Haven has scanned: 46,000 sorted ones out of Objaverse's 800,000 (Hugging Face, free, no login).
  python film/objaverse.py teddy bear [--more]      a sheet to look at: build/objaverse.jpg, numbered; prints each one's id, licence, size and name
Then, in a film:  film.outside('ID', at=(x, y, z), turn=30, size=.35)      size: its longest side in metres. Only licences that let anyone use it (CC0, CC BY, CC BY-SA); the maker is written into film/CREDITS.md by itself.
People's uploads: the labels are often wrong, many are toys or cartoons, and scale and front are anyone's guess. Look before using (film.outside, then film/turn.py's eight sides), and weather it: they arrive clean."""
import concurrent.futures as cf, gzip, io, json, os, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '..', '.cache', 'film', 'objaverse'); HF = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'; FREE = {'by': 'CC BY', 'by-sa': 'CC BY-SA', 'cc0': 'CC0'}
SAY = {'CC Attribution': 'by', 'CC Attribution-ShareAlike': 'by-sa', 'CC0 Public Domain': 'cc0', 'CC0': 'cc0'}


def get(url, dest=None):
    if dest and os.path.exists(dest): return open(dest, 'rb').read()
    b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'claude-studio-film'}), timeout=90).read()
    if dest: os.makedirs(os.path.dirname(dest), exist_ok=True); open(f'{dest}.{os.getpid()}', 'wb').write(b); os.replace(f'{dest}.{os.getpid()}', dest)
    return b


def table(name): return json.loads(gzip.decompress(get(HF + name, os.path.join(C, name))))


def about(uid):
    """Its name, maker and licence, asked of the place it came from."""
    j = json.loads(get(f'https://api.sketchfab.com/v3/models/{uid}', os.path.join(C, 'about', uid + '.json'))); l = SAY.get((j.get('license') or {}).get('label', ''), ''); pics = sorted((j.get('thumbnails') or {}).get('images', []), key=lambda i: abs(i['width'] - 300)); return dict(uid=uid, name=j.get('name', ''), by=(j.get('user') or {}).get('displayName', '?'), url=j.get('viewerUrl', ''), licence=l, faces=j.get('faceCount') or 0, likes=j.get('likeCount') or 0, pic=pics[0]['url'] if pics else None, adult=bool(j.get('isAgeRestricted')))


def glb(uid):
    """The file itself. Refuses anything whose licence doesn't let everybody use it, and writes down whose it is."""
    a = about(uid)
    if a['licence'] not in FREE: raise SystemExit(f"{uid} ({a['name']}) can't be used: its licence doesn't allow it")
    p = os.path.join(C, 'glb', uid + '.glb'); get(HF + table('object-paths.json.gz')[uid], p); f = os.path.join(H, 'CREDITS.md'); line = f"- \"{a['name'].strip()}\" by {a['by'].strip()}, {FREE[a['licence']]}, {a['url']}\n"; old = open(f).read() if os.path.exists(f) else '# Whose things these are\n\nModels from Objaverse (Sketchfab) used in our films and pictures. Some were changed: dirtied, bent, cut or repainted.\n\n'
    if a['url'] not in old: open(f, 'w').write(old + line)
    return p


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    w = [x.lower() for x in sys.argv[1:] if not x.startswith('--')]; sys.exit(__doc__) if not w else 0; L = table('lvis-annotations.json.gz'); names = [k for k in L if '_'.join(w) == k.lower()] or [k for k in L if all(x in k.lower() for x in w)]; ids = [u for k in names for u in L[k]]
    if not ids: near = sorted(k for k in L if any(x[:4] in k.lower() for x in w)); sys.exit('nothing sorted under that. Near it: ' + ', '.join(near[:40]))
    def try_(u):
        try: return about(u)
        except Exception: return None
    with cf.ThreadPoolExecutor(8) as ex: A = [a for a in ex.map(try_, ids[:160]) if a and a['licence'] in FREE and a['pic'] and not a['adult']]
    A.sort(key=lambda a: -(a['likes'] + 3 * (20000 < a['faces'] < 900000) + 2 * (a['faces'] > 3000))); A = A[:48 if '--more' in sys.argv else 24]
    def pic(a):
        try: return Image.open(io.BytesIO(get(a['pic'], os.path.join(C, 'pics', a['uid'] + '.jpg')))).convert('RGB')
        except Exception: return None
    s = Image.new('RGB', (6 * 300, -(-len(A) // 6) * 186), '#222'); d = ImageDraw.Draw(s)
    with cf.ThreadPoolExecutor(8) as ex:
        for i, (a, im) in enumerate(zip(A, ex.map(pic, A))):
            if im: im.thumbnail((298, 170)); s.paste(im, (i % 6 * 300, i // 6 * 186))
            d.text((i % 6 * 300 + 4, i // 6 * 186 + 172), f"{i} {a['name'][:40]}", fill='yellow'); print(i, a['uid'], FREE[a['licence']], f"{a['faces']:,} faces,", a['likes'], 'likes,', a['name'][:50])
    o = os.path.join(H, '..', 'build', 'objaverse.jpg'); os.makedirs(os.path.dirname(o), exist_ok=True); s.save(o, quality=88); print(f'{len(names)} kinds ({", ".join(names[:6])}), {len(ids)} things. Look:', os.path.normpath(o))
