"""Typefaces from Google Fonts, all free to use: gets the files and draws your own words in each, to choose by looking.
  python ui/type.py "Grenze Gotisch, IM Fell English, Jersey 10" ["The words to try"]    -> .cache/fonts/*.ttf and .cache/fonts/look.png
Then put one in a game: `python world/fonts.py fonts.css "Family=.cache/fonts/File.ttf"` (3D, pages) or `python pixel/font.py fonts.json title=.cache/fonts/File.ttf` (2-bit)."""
import os, re, sys, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.cache', 'fonts'); RAW = 'https://raw.githubusercontent.com/google/fonts/main/'
get = lambda u: urllib.request.urlopen(u, timeout=60).read()


def family(name):
    """The family's upright file: the variable one (every weight) if there is one, else the regular."""
    slug = re.sub(r'[^a-z0-9]', '', name.lower())
    for lic in ('ofl', 'apache', 'ufl'):
        try: meta = get(f'{RAW}{lic}/{slug}/METADATA.pb').decode()
        except Exception: continue
        F = [dict(re.findall(r'(\w+): "?([^"\n]*)"?', f)) for f in re.findall(r'fonts \{(.*?)\n\}', meta, re.S)]; F = [f for f in F if f.get('style') == 'normal'] or F; f = min(F, key=lambda f: ('[' not in f['filename'], abs(int(f.get('weight', 400)) - 400)))['filename']; p = os.path.join(OUT, re.sub(r'\[.*?\]', '', f))
        if not os.path.exists(p): open(p, 'wb').write(get(f'{RAW}{lic}/{slug}/{urllib.parse.quote(f)}'))
        return p


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True); words = sys.argv[2] if len(sys.argv) > 2 else 'Keep the fire. 3 nights, 214 miles'; got = [(n.strip(), family(n.strip())) for n in sys.argv[1].split(',')]; ok = [(n, p) for n, p in got if p]; s = Image.new('RGB', (1500, 110 * max(1, len(ok))), 'white'); d = ImageDraw.Draw(s); small = ImageFont.load_default(size=15)
    for i, (n, p) in enumerate(ok): d.text((14, i * 110 + 4), n, fill='#888', font=small); d.text((14, i * 110 + 26), words, fill='black', font=ImageFont.truetype(p, 56)); print(f'{n}: {os.path.relpath(p)}')
    for n, p in got: p or print(f'{n}: not in Google Fonts under that name')
    s.save(os.path.join(OUT, 'look.png')); print('Look:', os.path.relpath(os.path.join(OUT, 'look.png')))
