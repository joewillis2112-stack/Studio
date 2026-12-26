"""The blind test: one picture of ours among five real snapshots, for a person to find.
  python real/lineup.py look "camera" [--not "person,man"] [--size .15,.75]    a numbered sheet of real snapshots with that thing in them (Open Images, CC BY): .cache/real/lineup/look.jpg
  python real/lineup.py make ours.jpg 33,26,36,40,30 [--out build/round.jpg]   the six, same size, in an order nobody has seen; prints the makers' names, never the answer
  python real/lineup.py answer                                                 which one was ours, after they've chosen
Choose five that are framed like ours: same kind of thing, same distance, same sort of place, or the odd one out is found by its style. Develop ours at `width=1000`, the size it is shown at, so its grain survives.
Say nothing about the picture while making it, in messages or in the names of steps. Then ask what gave it away: that answer is worth more than the score."""
import concurrent.futures as cf, html, io, json, os, random, secrets, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont
import gather
D = os.path.join(gather.CACHE, 'lineup'); PEOPLE = 'person,man,woman,girl,boy,human face,clothing,human hand,poster,human body,human head,human arm,human leg'; a = sys.argv[1:]; opt = lambda k, d='': a[a.index(k) + 1] if k in a else d; W, H = 1000, 667


def fit(im):
    w, h = im.size
    if w / h > W / H: n = int(h * W / H); im = im.crop(((w - n) // 2, 0, (w - n) // 2 + n, h))
    else: n = int(w * H / W); y = int((h - n) * .55); im = im.crop((0, y, w, y + n))
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


if not a: sys.exit(__doc__)
os.makedirs(D, exist_ok=True)
if a[0] == 'look':
    S = gather.snapshots(); thing = a[1].lower(); bad = {x.strip() for x in (PEOPLE + ',' + opt('--not')).split(',') if x.strip()}; lo, hi = map(float, opt('--size', '.15,.75').split(',')); ids = [i for _, i in sorted((abs(r['k'][thing] - .4), i) for i, r in S.items() if lo < r['k'].get(thing, 0) < hi and not bad & set(r['k']))][:60]
    if not ids: sys.exit(f'nothing called "{thing}": `gather.py LABELS` prints what can be asked for')
    with cf.ThreadPoolExecutor(8) as ex: ims = list(ex.map(lambda i: Image.open(io.BytesIO(urllib.request.urlopen(f"https://s3.amazonaws.com/open-images-dataset/{S[i]['set']}/{i}.jpg", timeout=40).read())).convert('RGB'), ids))
    s = Image.new('RGB', (1800, 150 * -(-len(ims) // 10)), '#222'); d = ImageDraw.Draw(s)
    for k, im in enumerate(ims): im.save(os.path.join(D, f'{k}.jpg'), quality=96); t = im.copy(); t.thumbnail((178, 146)); s.paste(t, (k % 10 * 180, k // 10 * 150)); d.text((k % 10 * 180 + 4, k // 10 * 150 + 4), str(k), fill='yellow')
    json.dump([dict(id=i, by=html.unescape(S[i].get('by', '')), page=S[i].get('page', '')) for i in ids], open(os.path.join(D, 'look.json'), 'w')); s.save(os.path.join(D, 'look.jpg'), quality=88); print(len(ids), 'pictures. Look:', os.path.join(D, 'look.jpg'))
elif a[0] == 'make':
    P = json.load(open(os.path.join(D, 'look.json'))); real = [int(x) for x in a[2].split(',')]; L = [('ours', Image.open(a[1]).convert('RGB'))] + [(k, Image.open(os.path.join(D, f'{k}.jpg')).convert('RGB')) for k in real]; random.Random(secrets.randbits(64)).shuffle(L); o = Image.new('RGB', (W * 2 + 20, (H + 20) * -(-len(L) // 2) - 20), 'white'); d = ImageDraw.Draw(o); f = ImageFont.load_default(size=44)
    for i, (k, im) in enumerate(L): x, y = i % 2 * (W + 20), i // 2 * (H + 20); o.paste(fit(im), (x, y)); d.rectangle((x + 14, y + 14, x + 66, y + 66), fill='white'); d.text((x + 28, y + 13), str(i + 1), fill='black', font=f)
    out = opt('--out', os.path.join(gather.HERE, '..', 'build', 'round.jpg')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); o.save(out, quality=92); json.dump([k for k, _ in L].index('ours') + 1, open(os.path.join(D, 'answer.json'), 'w')); print(os.path.normpath(out)); print('The real ones, in no order (Flickr, CC BY 2.0):', ', '.join(sorted(P[k]['by'] for k in real)))
elif a[0] == 'answer': print('ours was number', json.load(open(os.path.join(D, 'answer.json'))))
