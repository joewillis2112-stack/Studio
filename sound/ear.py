"""Hearing, for somebody who can't: what a sound is, written down and drawn. node studio.mjs hear a.wav [b.wav ...] [--like "a small bell; a frying pan"]   (any file ffmpeg reads)
For each: what a listener who was told nothing calls it; its notes; how loud, bright, rough and long it is; what a phone's speaker loses. And one picture of them all, to look at: pitch upwards, time to the right, build/hear.png
--like: which of several descriptions suits it best, in shares of 100. Compare sounds with it, or takes of one; alone it says little.
The listeners are free and run here (AST for names, trained on 527 kinds of sound; CLAP for descriptions; BSD and Apache licences), about 260 MB, fetched on first use.
From Python: `import ear; ear.hear('a.wav')` -> dict. Notes are right for one line; in full music they are the strongest of each moment.
Tried on 2026-12-31: of 40 labelled recordings it named 34 right at once and 36 in its first four guesses (crickets and wind it misses), and 50 of 50 bell notes. What it can't tell is whether anybody will like it: ask a person."""
import json, os, re, subprocess, sys, urllib.request
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..')); CACHE = os.path.join(ROOT, '.cache', 'ear'); R = 48000
HUB = 'https://huggingface.co/Xenova/'; FILES = {'ast.onnx': 'ast-finetuned-audioset-10-10-0.4593/resolve/main/onnx/model_quantized.onnx', 'ast.json': 'ast-finetuned-audioset-10-10-0.4593/resolve/main/config.json',
    'clap.onnx': 'clap-htsat-unfused/resolve/main/onnx/model_quantized.onnx', 'clap.json': 'clap-htsat-unfused/resolve/main/tokenizer.json'}
NAMES = 'C C# D D# E F F# G G# A A# B'.split()
note = lambda f: (lambda m: f'{NAMES[m % 12]}{m // 12 - 1}')(int(round(69 + 12 * np.log2(f / 440)))); midi = lambda f: 69 + 12 * np.log2(f / 440)


def load(path):
    """One line of samples: the mean of the sides. (ffmpeg's own way to one side makes stereo 3 dB louder, and two films seemed to clip that did not.)"""
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True).stdout.strip().split('\n')[0].strip(',') or 1)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); x = x[:len(x) // n * n].reshape(-1, n).mean(1); return x if len(x) else np.zeros(R // 10)


def frames(x, n, hop): x = np.pad(x, (n // 2, n)); i = np.arange(0, max(1, len(x) - n), hop); return np.lib.stride_tricks.sliding_window_view(x, n)[i]


# ---------------------------------------------------------------- what can be worked out

def loudness(x):
    """As loud as it seems at its loudest, over 0.4 s, in LUFS: the ear's own weighting (ITU-R BS.1770)."""
    from scipy.signal import lfilter
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x); x = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x); w = int(.4 * R)
    return -.691 + 10 * np.log10(max((np.mean(x[i:i + w] ** 2) * min(1, len(x[i:i + w]) / w) for i in range(0, max(1, len(x) - w + 1), w // 4)), default=0) + 1e-12)


def peaks(mag, freq, most=12):
    """The strongest partials of one moment: [(frequency, strength)]."""
    i = np.nonzero((mag[1:-1] > mag[:-2]) & (mag[1:-1] >= mag[2:]) & (mag[1:-1] > .03 * mag.max()))[0] + 1; i = i[np.argsort(-mag[i])[:most]]; a, b, c = (np.log(mag[i + k] + 1e-12) for k in (-1, 0, 1)); d = np.clip(.5 * (a - c) / (a - 2 * b + c - 1e-12), -.5, .5); return (i + d) * (freq[1] - freq[0]), mag[i]


def rough(f, a):
    """How much the partials of one moment grate on each other: 0 none, about 1 for two equal tones a semitone apart (Plomp and Levelt's curve, as Sethares writes it)."""
    if len(f) < 2: return 0.
    i, j = np.triu_indices(len(f), 1); lo = np.minimum(f[i], f[j]); d = np.abs(f[i] - f[j]) * .24 / (.0207 * lo + 18.96); return float((np.minimum(a[i], a[j]) * (np.exp(-3.51 * d) - np.exp(-5.75 * d))).sum() / (.18 * a.max()))


def pitch(f, a):
    """The note one moment is heard at: the fundamental that explains most of its partials, or None."""
    if not len(f): return None
    best = (0, None); full = a.sum()
    for q in {float(x / k) for x in f[:6] for k in (1, 2, 3, 4)}:
        if not 50 < q < 5000: continue
        k = np.maximum(1, np.round(f / q)); near = np.abs(f / q - k) < .03 * np.minimum(k, 4) ** .5; own = a[np.abs(f / q - 1) < .03].sum(); s = (a * near / k ** .35).sum() + .35 * own
        if s > best[0] * 1.02: best = (s, q)
    return best[1] if best[0] > .45 * full else None


def notes(x, S, freq, hop):
    """[(second, note, how long, frequency)]: where something begins, and what is heard there."""
    e = np.sqrt((S ** 2).sum(1)); L = np.log1p(200 * S / (S.max() + 1e-12)); up = np.maximum(0, np.diff(np.r_[L[:1] * 0, L], axis=0)).sum(1); up /= up.max() + 1e-12; out = []; last = -9
    starts = [i for i in range(len(up)) if up[i] == up[max(0, i - 4):i + 5].max() and up[i] > .12 + 1.4 * np.median(up[max(0, i - 40):i + 40]) and e[min(len(e) - 1, i + 3)] > .02 * e.max()]; starts = [i for k, i in enumerate(starts) if (not k or i - starts[k - 1] > 4) and i < len(up) - 6] or [int(np.argmax(e > .1 * e.max()))]
    for k, i in enumerate(starts):
        end = min(starts[k + 1] if k + 1 < len(starts) else len(S), len(S)); P = [pitch(*peaks(S[j], freq)) for j in range(min(i + 3, len(S) - 1), min(end, i + 30))]; P = [p for p in P if p]
        if P and len(P) >= .5 * max(1, min(end, i + 30) - i - 3): M = np.round(midi(np.array(P))); q = float(np.median([p for p, m in zip(P, M) if m == max(set(M), key=list(M).count)])); alive = np.nonzero(e[i:end] > .1 * e[i:min(end, i + 20)].max())[0]; out.append((round(i * hop / R, 2), note(q), round(len(alive) * hop / R, 2), round(q, 1)))
    return out


def measure(x):
    n, hop = 4096, 480; peak = np.abs(x).max() + 1e-12; W = np.hanning(n); S = np.abs(np.fft.rfft(frames(x, n, hop) * W)) / (W.sum() / 2); freq = np.fft.rfftfreq(n, 1 / R); p = S ** 2; e = p.sum(1); on = e > 1e-3 * e.max(); env = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same')); top = int(env.argmax()); go = int(np.argmax(env > .05 * env.max())); w = p[on].sum(0)
    after = np.nonzero(env[top:] < .1 * env.max())[0]; RO = [rough(*peaks(S[i], freq)) for i in np.nonzero(on)[0][::3]]; flat = np.exp(np.log(p[on][:, 5:1000] + 1e-14).mean(1)) / (p[on][:, 5:1000].mean(1) + 1e-14); d = np.abs(np.diff(np.pad(x, 960), 2)); q = np.sqrt(np.convolve(d ** 2, np.ones(480) / 480)); snap = d / (np.minimum(np.r_[np.zeros(3), q[:len(d) - 3]], np.r_[q[482:], np.zeros(482)][:len(d)]) + .002); snap[:1440] = snap[-1440:] = 0  # (a corner in the wave that neither what comes before nor what comes after explains)
    return dict(seconds=round(len(x) / R, 2), starts=round(go / R, 3), attack=round((top - go) / R, 3), rings=round(after[0] / R, 2) if len(after) else None, loud=round(loudness(x), 1), peak=round(peak, 2), clipped=int((np.abs(x) > .995).sum()), clicks=int((snap > 60).any() and (np.diff(np.nonzero(snap > 60)[0]) > 480).sum() + 1),
        centre=round(float((w * freq).sum() / w.sum())), rough=round(float(np.average(RO, weights=e[on][::3])), 2) if RO else 0., noise=round(float(np.average(flat, weights=e[on])), 3), phone=round(float(w[freq > 300].sum() / w.sum()), 2), notes=notes(x, S, freq, hop))


def words(m):
    """The same in words."""
    c = m['centre']; N = m['notes']; tone = 'dark' if c < 350 else 'warm' if c < 1000 else 'bright' if c < 2800 else 'sharp'; grain = 'smooth' if m['rough'] < .25 else 'a little rough' if m['rough'] < .7 else 'rough'; begin = 'struck' if m['attack'] < .03 else 'quick' if m['attack'] < .12 else 'swells up'
    out = [f"{m['seconds']} s" + (f", {begin}, {'rings ' + str(m['rings']) + ' s' if m['rings'] is not None else 'still sounding at the end'}" if len(N) < 3 or m['seconds'] < 2 else ''), f"{tone}, {grain}, {'a clear tone' if m['noise'] < .02 else 'part tone, part noise' if m['noise'] < .15 else 'noise'}", f"loudest {m['loud']:.0f} LUFS, peak {m['peak']}"]
    if N: out.append(f'{len(N)} note{"s" if len(N) > 1 else ""}: ' + ' '.join(n[1] for n in N[:40]) + (' ...' if len(N) > 40 else ''))
    wrong = [w for w, x in ((f"clips at {m['clipped']} points", m['clipped'] > 3), (f"{m['clicks']} clicks", m['clicks']), (f"a phone loses {1 - m['phone']:.0%} of it", m['phone'] < .4), (f"starts {m['starts']:.2f} s late", m['starts'] > .3), ('hardly there', m['loud'] < -45)) if x]
    return '; '.join(out) + ('. LOOK: ' + ', '.join(wrong) if wrong else '')


# ---------------------------------------------------------------- what only a listener can say. They run in the voice kit's Python, which has the engine for it

def _listen(path, like, top=6):
    import onnxruntime as rt
    X = np.load(path); o = rt.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('EAR_THREADS', 4)); run = lambda f: rt.InferenceSession(os.path.join(CACHE, f), o, providers=['CPUExecutionProvider']); out = []
    mel = lambda f: 1127 * np.log(1 + f / 700)
    def bank(sr, n, bins, lo, hi, scale):
        f = np.fft.rfftfreq(n, 1 / sr); m = scale(f); p = np.linspace(scale(lo), scale(hi), bins + 2); return np.maximum(0, np.minimum((m[:, None] - p[:-2]) / (p[1:-1] - p[:-2]), (p[2:] - m[:, None]) / (p[2:] - p[1:-1])))
    s = run('ast.onnx') if top else None; names = json.load(open(os.path.join(CACHE, 'ast.json')))['id2label']; B = bank(16000, 512, 128, 20, 8000, mel)
    for k in X.files:
        if not top: out.append({}); continue
        x = X[k]; n = len(x) // 3; y = np.fft.irfft(np.fft.rfft(x[:n * 3])[:n // 2 + 1], n) / 3; y = np.tile(y, 1)[:16000 * 10]; y = y - y.mean(); y = np.pad(y, (0, max(0, 400 - len(y)))); F = np.lib.stride_tricks.sliding_window_view(y, 400)[::160]; F = F - F.mean(1, keepdims=True); F = np.c_[F[:, :1] * .03, F[:, 1:] - .97 * F[:, :-1]] * np.hanning(400)
        G = np.log(np.maximum(np.abs(np.fft.rfft(F * 32768 / 32768, 512)) ** 2 @ B, 1.1920929e-07)); G = np.pad(G, ((0, max(0, 1024 - len(G))), (0, 0)))[:1024]; G = (G + 4.2677393) / (4.5689974 * 2); z = s.run(None, {s.get_inputs()[0].name: G[None].astype(np.float32)})[0][0]; p = 1 / (1 + np.exp(-z)); out.append(dict(names=[(names[str(i)], round(float(p[i]), 2)) for i in np.argsort(-p)[:top]]))
    if like:
        import tokenizers
        T = tokenizers.Tokenizer.from_file(os.path.join(CACHE, 'clap.json')); T.enable_padding(pad_id=1, pad_token='<pad>'); E = T.encode_batch(like); c = run('clap.onnx'); need = {i.name for i in c.get_inputs()}
        sl = lambda f: np.where(f < 1000, f * 3 / 200, 15 + np.log(np.maximum(f, 1) / 1000) * 27 / np.log(6.4)); f = sl(np.array([50., 14000.])); hz = np.linspace(f[0], f[1], 66); hz = np.where(hz < 15, hz * 200 / 3, 1000 * np.exp(np.log(6.4) / 27 * (hz - 15))); q = np.fft.rfftfreq(1024, 1 / 48000)
        B = np.maximum(0, np.minimum((q[:, None] - hz[:-2]) / np.diff(hz)[:-1], (hz[2:] - q[:, None]) / np.diff(hz)[1:])) * 2 / (hz[2:] - hz[:-2])
        def heard(x): x = x[:480000]; x = np.pad(np.tile(x, max(1, 480000 // len(x))), (0, 480000))[:480000]; y = np.pad(x, 512, 'reflect'); F = np.lib.stride_tricks.sliding_window_view(y, 1024)[::480] * np.hanning(1025)[:-1]; return 10 * np.log10(np.maximum(np.abs(np.fft.rfft(F)) ** 2 @ B, 1e-10)).astype(np.float32)
        for i in range(0, len(out), 12):  # (a dozen at a time, so the descriptions are read once for all of them)
            z = {'input_ids': np.array([e.ids for e in E], np.int64), 'attention_mask': np.array([e.attention_mask for e in E], np.int64), 'input_features': np.stack([heard(X[k]) for k in X.files[i:i + 12]])[:, None]}; got = dict(zip([o.name for o in c.get_outputs()], c.run(None, {a: b for a, b in z.items() if a in need})))['logits_per_audio']
            for r, l in zip(out[i:i + 12], got): p = np.exp(l - l.max()); p /= p.sum(); r['like'] = sorted(((t, round(float(v), 3), round(float(w), 1)) for t, v, w in zip(like, p, l)), key=lambda v: -v[1])
    print(json.dumps(out))


def listen(X, like=(), top=6):
    """What the listeners make of several sounds: [dict(names=[(name, how sure)], like=[(description, share, score)])]. top=0: only the second one, which is fifteen times as fast."""
    sys.path.insert(0, os.path.join(ROOT, 'voice')); import tempfile, voice
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(voice.PY): voice.setup()
    for f, url in FILES.items():
        p = os.path.join(CACHE, f)
        if not os.path.exists(p): subprocess.run(['curl', '-sfL', '-o', p + '.part', HUB + url], check=True); os.replace(p + '.part', p)
    with tempfile.TemporaryDirectory() as t:
        np.savez(os.path.join(t, 'x.npz'), **{f's{i:04}': x.astype(np.float32) for i, x in enumerate(X)}); r = subprocess.run([voice.PY, os.path.abspath(__file__), '_listen', os.path.join(t, 'x.npz'), json.dumps(list(like)), str(top)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-900:])
    return json.loads(r.stdout.strip().split('\n')[-1])


def hear(paths, like=()):
    one = isinstance(paths, str); X = [load(p) for p in ([paths] if one else paths)]; out = [{**measure(x), **w} for x, w in zip(X, listen(X, like))]; return out[0] if one else out


# ---------------------------------------------------------------- the picture

def draw(X, M, labels, out):
    """Each sound as a strip: pitch upwards (a line at every C), time to the right, brighter is louder, the notes that were heard marked, its loudness underneath."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(15); H, W, cols = 230, 620, 1 if len(X) < 3 else 2 if len(X) < 9 else 3; rows = -(-len(X) // cols); im = Image.new('RGB', (cols * W, rows * (H + 74)), (18, 18, 24)); d = ImageDraw.Draw(im); lo, hi = 36., 122.
    for k, (x, m, t) in enumerate(zip(X, M, labels)):
        ox, oy = k % cols * W + 34, k // cols * (H + 74) + 24; w = W - 46; n = 8192 if len(x) > R else 4096; hop = max(1, len(x) // w); f = np.fft.rfftfreq(n, 1 / R); S = np.abs(np.fft.rfft(frames(x, n, hop)[:w] * np.hanning(n))); q = 440 * 2 ** ((np.linspace(hi, lo, H) - 69) / 12); Y = np.stack([np.interp(q, f, s) for s in S], 1); Y = np.clip(1 + 20 * np.log10(Y / (Y.max() + 1e-12) + 1e-6) / 62, 0, 1)
        c = np.stack([np.clip(Y * 1.7, 0, 1) ** 1.3 * 255, np.clip(Y * 1.5 - .35, 0, 1) * 240, np.clip(.25 * (Y > .02) + Y * 1.1 - .9 * np.clip(Y - .55, 0, 1), 0, 1) * 190], -1).astype(np.uint8); im.paste(Image.fromarray(c), (ox, oy)); y_ = lambda mid: oy + (hi - mid) / (hi - lo) * H
        for o in range(36, 122, 12): d.line([(ox, y_(o)), (ox + w, y_(o))], fill=(70, 74, 96)); d.text((ox - 28, y_(o) - 9), f'C{o // 12 - 1}', font=font, fill=(150, 154, 170))
        for s, name, long, fq in m['notes'][:60]: a = ox + s * R / hop; b = min(ox + w, a + max(4, long * R / hop)); d.line([(a, y_(midi(fq))), (b, y_(midi(fq)))], fill=(90, 230, 255), width=2)
        env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop + 1, hop)][:w]); env = env / (env.max() + 1e-12) * 20; [d.line([(ox + i, oy + H + 24 - v), (ox + i, oy + H + 24)], fill=(120, 170, 140)) for i, v in enumerate(env)]
        d.text((ox, oy - 21), f'{t}   {len(x) / R:.1f} s   {m["names"][0][0] if m.get("names") else ""}'[:78], font=font, fill=(235, 235, 240)); d.text((ox, oy + H + 26), ' '.join(z[1] for z in m['notes'][:22]), font=font, fill=(90, 230, 255))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); im.save(out); return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['_listen']: _listen(a[1], json.loads(a[2]), int(a[3])); sys.exit()
    opt = lambda k, d='': a[a.index('--' + k) + 1] if '--' + k in a else d; files = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1] in ('--like', '--out'))]
    if not files: sys.exit(__doc__)
    like = [t.strip() for t in opt('like').split(';') if t.strip()]; X = [load(f) for f in files]; M = [{**measure(x), **w} for x, w in zip(X, listen(X, like))]; labels = [os.path.basename(f).rsplit('.', 1)[0] for f in files]
    for t, m in zip(labels, M): print(f'{t}: heard as ' + ', '.join(f'{n} {p:.0%}' for n, p in m['names'][:4] if p >= .05 or n == m['names'][0][0]) + '. ' + words(m) + ('\n   like: ' + ', '.join(f'{n} {p:.0%}' for n, p, _ in m['like']) if like else ''))
    print(draw(X, M, labels, opt('out', os.path.join(ROOT, 'build', 'hear.png'))))
