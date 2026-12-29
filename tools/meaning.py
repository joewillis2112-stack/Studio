"""What words mean, in 64 small numbers each, so that "looks like varnish" can find a lesson about shine.
tools/meaning.bin is boiled down from an open model, potion-base-8M by Minish (MIT, huggingface.co/minishlab/potion-base-8M): its English word pieces, the first 64 of its 256 numbers, rounded to whole ones. It knows words, not opinions. Without the file everything still works, on the words alone.

Measured 2026-12-29 on 209 questions by somebody who had never seen the library: the right lesson came first 78% of the time on words and cues alone, 81% with this; in the first three, 90% and 93%.

  python tools/meaning.py model.safetensors tokenizer.json      makes the file again"""
import array, json, math, os, re, sys
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'meaning.bin'); DIM = 64
_at, _all = None, None


def load():
    global _at, _all
    if _at is None:
        _at, _all = {}, array.array('b')
        if os.path.exists(FILE):
            b = open(FILE, 'rb').read(); i = b.index(b'\n'); _at = {w: k * DIM for k, w in enumerate(b[:i].decode().split(' '))}; _all.frombytes(b[i + 1:])
    return _at


def pieces(w):
    """A word as the model cuts it: the longest piece it knows, then the rest."""
    V, out, i = load(), [], 0
    while i < len(w):
        j = len(w)
        while j > i and ('##' if i else '') + w[i:j] not in V: j -= 1
        if j == i: return []
        out.append(V[('##' if i else '') + w[i:j]]); i = j
    return out


def meaning(text):
    """Where a text points, as 64 numbers of length 1; nothing if it says nothing known."""
    v = [0] * DIM
    for w in re.findall(r'[a-z0-9]+', text.lower()):
        for k in pieces(w): v = [a + b for a, b in zip(v, _all[k:k + DIM])]
    n = math.sqrt(sum(x * x for x in v)); return [round(x / n, 4) for x in v] if n else []


def near(a, b): return sum(x * y for x, y in zip(a, b)) if a and b else 0


if __name__ == '__main__':
    raw = open(sys.argv[1], 'rb').read(); n = int.from_bytes(raw[:8], 'little'); head = json.loads(raw[8:8 + n]); t = next(v for k, v in head.items() if k != '__metadata__'); assert t['dtype'] == 'F32', t['dtype']; rows, dim = t['shape']
    M = array.array('f'); M.frombytes(raw[8 + n + t['data_offsets'][0]:8 + n + t['data_offsets'][1]]); V = json.load(open(sys.argv[2]))['model']['vocab']; keep = [(w, i) for w, i in sorted(V.items(), key=lambda x: x[1]) if i < rows and re.fullmatch(r'(##)?[a-z0-9]+', w)]
    big = sorted(abs(M[i * dim + d]) for _, i in keep[::7] for d in range(DIM)); top = big[int(len(big) * .999)]; out = array.array('b', (max(-127, min(127, round(M[i * dim + d] / top * 127))) for _, i in keep for d in range(DIM)))
    open(FILE, 'wb').write(' '.join(w for w, _ in keep).encode() + b'\n' + out.tobytes()); print(f'{len(keep)} word pieces, {os.path.getsize(FILE) / 1e6:.1f} MB')
