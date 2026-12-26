"""How good games look, to study before making one: python world/looks.py "Firewatch" "Sable" ...  -> .cache/looks/look.jpg, four of each game's own store pictures in a row.
Study only: other people's pictures stay in .cache and never go in the repo or a game. What was learned from them is in world/LOOKS.md."""
import concurrent.futures as cf, io, json, os, sys, urllib.parse, urllib.request
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.cache', 'looks'); get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()


def shots(name, n=4):
    found = json.loads(get('https://store.steampowered.com/api/storesearch/?cc=us&l=en&term=' + urllib.parse.quote(name)))['items']
    if not found: return name + ': not found', []
    d = json.loads(get(f"https://store.steampowered.com/api/appdetails?appids={found[0]['id']}&filters=basic,screenshots"))[str(found[0]['id'])]['data']; U = [s['path_full'] for s in d.get('screenshots', [])]; k = max(1, len(U) // n)
    return d['name'], [Image.open(io.BytesIO(get(u))).convert('RGB').resize((480, 270), Image.LANCZOS) for u in U[::k][:n]]


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(shots, sys.argv[1:]))
    s = Image.new('RGB', (1920, 290 * len(rows)), '#222'); d = ImageDraw.Draw(s)
    for y, (name, I) in enumerate(rows): d.text((6, y * 290 + 4), name, fill='white'); [s.paste(i, (x * 480, y * 290 + 20)) for x, i in enumerate(I)]; print(f'{name}: {len(I)} pictures')
    s.save(os.path.join(OUT, 'look.jpg'), quality=86); print('Look:', os.path.relpath(os.path.join(OUT, 'look.jpg')))
