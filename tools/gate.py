"""The gate: what may come into the library. The repo decides, not whoever is asking.

  node studio.mjs gate              every proposal that waits: in or out, and why
  node studio.mjs gate FILE ...     only these
  node studio.mjs gate again [all]  does everything that got in on a proof still hold?

Anybody can run it. For everybody else it only says; when the bookkeeper runs it (library/HANDOFF.md), their own goes in, and what others left waits until they have read it (`keeper take FILE`, `keeper refuse FILE`). Every decision is one line in proposals/LEDGER.tsv, with its reason.

A lesson gets in on something a machine can check, given as `--proof` (more than one: all must hold):
  shape BEFORE -> AFTER          its own `--catches` fires on the file before and not on the file after. A file is a path, or COMMIT:PATH
  look BEFORE.py -> AFTER.py /what the look-over says/       both scenes are built; it says so about the first and not about the second
  run SCRIPT /what it prints/    a script in the repo. A self-test (test_*) must name the lesson. Any other is run twice, as `SCRIPT before` and `SCRIPT after`: the first has to fail, the second to pass
  way                            for a way of working (path/...): every step says something, all it names is there, and it is read in one go
  same                           for `learn still`: the tool gives the same as when the lesson was last confirmed (tried by itself when there is no other proof)
Every number in it (42%, 3 times, 18 ms) must be one that a proof prints. Then it must also be found by its own questions, say nothing that is there already, and drown nothing out. And it must be news: three Claudes who never saw this library get its questions, and what two of them say by themselves stays out, unless it speaks up when the mistake is typed (--catches). That starts four short sessions on the user's plan, once for each lesson.
A piece gets in when its scenes still build and draw, in every take, and its `weak` line owns up to whatever the look-over finds wrong in them. A record gets in when it is whole and signed by the session that left it; the user's words are evidence, and nothing here can check that they were said."""
import concurrent.futures, contextlib, datetime, hashlib, io, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L, learn, spark
at, lock = L.at, L.lock
LEDGER = L.LEDGER
PY = at('.cache/film/venv/bin/python')


class Later(Exception): 'Nothing was learned about it: the network failed, or a tool is not here. Neither in nor out.'
NET = re.compile(r'URLError|Connection (?:reset|refused|aborted)|timed out|Temporary failure in name resolution|RemoteDisconnected|IncompleteRead|HTTP Error (?:429|5\d\d)|Tunnel connection failed')


def sh(a, secs=200, cwd=None, again=2):
    if not os.path.exists(a[0]) and os.path.isabs(a[0]): raise Later('Blender is not set up here: node studio.mjs setup')
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=secs, cwd=cwd or L.ROOT, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}); out = r.stdout + r.stderr
        if r.returncode and NET.search(out):
            if again: return sh(a, secs, cwd, again - 1)
            raise Later('a download failed three times: ' + tail(out))
        return r.returncode, out
    except subprocess.TimeoutExpired: return 124, f'took longer than {secs} s'
    except OSError as x: return 127, str(x)


def text_of(where):
    """A path, or COMMIT:PATH."""
    if ':' in where: r = subprocess.run(['git', '-C', L.ROOT, 'show', where], capture_output=True, text=True); return r.stdout if r.returncode == 0 else None
    return open(at(where), errors='replace').read() if os.path.isfile(at(where)) else None


def tail(s): return L.clip(' '.join([l for l in s.strip().split('\n') if l.strip() and not re.match(r'Fra:|\d\d:\d\d', l)][-2:]), 200)


# ---------------------------------------------------------------- proofs: each gives (does it hold, what was seen)

RAW = []  # everything the proofs of the lesson at hand printed


def shape(n, rest):
    m = re.fullmatch(r'(\S+)\s*->\s*(\S+)', rest.strip()); S = spark.shapes(n)
    if not m or not S: return False, 'a shape needs `--catches` and two files: shape BEFORE -> AFTER'
    a, b = text_of(m[1]), text_of(m[2])
    if a is None or b is None: return False, f'{m[1] if a is None else m[2]} is not there'
    one, two = (any(spark.fires(s, x) for s in S) for x in (a, b))
    return one and not two, f'its shape {"fires" if one else "does not fire"} on {m[1]} and {"fires" if two else "not"} on {m[2]}'


def scene(where):
    """What the look-over says about a scene that is built now."""
    t = text_of(where)
    if t is None: return None, f'{where} is not there'
    with tempfile.TemporaryDirectory(dir=at('film')) as d:  # (beside the kit, so that a scene finds what it borrows from the others)
        f = os.path.join(d, 'scene.py'); open(f, 'w').write(t); q = os.path.join(d, 'look.py'); open(q, 'w').write(LOOK); code, out = sh([PY, q, f], 280)
    return (out if code == 0 and 'look over:' in out else None), out


LOOK = '''import importlib.util, os, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path[:0] = [H, os.path.join(H, 'films')]
import bpy, studio
s = importlib.util.spec_from_file_location('scene', sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); T = getattr(m, 'TAKES', {}); t = next(iter(T), '')
f = studio.Film('scene', **{**getattr(m, 'FILM', {}), **T.get(t, {})}); f.take = t; m.build(f); f.scene.frame_set(1); f.look_over()
'''


def look(n, rest):
    m = re.fullmatch(r'(\S+)\s*->\s*(\S+)\s+/(.+)/', rest.strip())
    if not m: return False, 'two scenes and what the look-over says: look BEFORE.py -> AFTER.py /hovers/'
    (a, sa), (b, sb) = scene(m[1]), scene(m[2])
    if a is None or b is None: return False, f'{m[1] if a is None else m[2]} does not build: {tail(sa if a is None else sb)}'
    one, two = (bool(re.search(m[3], x)) for x in (a, b)); return one and not two, f'the look-over {"says" if one else "does not say"} "{m[3]}" of {m[1]} and {"says it" if two else "not"} of {m[2]}'


def script(n, rest):
    m = re.fullmatch(r'(\S+\.(?:py|mjs))(?:\s+/(.+)/)?', rest.strip())
    if not m or not os.path.isfile(at(m[1])) or os.path.relpath(at(m[1]), L.ROOT).startswith('..'): return False, 'a script that is in the repo: run PATH /what it prints/'
    want = re.compile(m[2] or r'\S'); bin_ = ['node'] if m[1].endswith('.mjs') else [PY if os.path.exists(PY) else sys.executable]
    if os.path.basename(m[1]).startswith('test_'):
        if n.id not in open(at(m[1])).read(): return False, f'{m[1]} does not name {n.id}: a test that passes anyway proves nothing about it'
        code, out = sh([*bin_, m[1]]); RAW.append(out); return code == 0 and bool(want.search(out)), f'{m[1]}: {tail(out)}'
    (c1, o1), (c2, o2) = sh([*bin_, m[1], 'before']), sh([*bin_, m[1], 'after']); RAW.extend([o1, o2]); one, two = c1 == 0 and bool(want.search(o1)), c2 == 0 and bool(want.search(o2))
    return two and not one, f'{m[1]}: before {"passes, so it cannot tell" if one else "fails"} ({tail(o1)}), after {"passes" if two else "fails"} ({tail(o2)})'


def same(n, rest=''):
    """Do the tools a lesson leans on still give what they gave when it was last confirmed? Old and new, on the same things."""
    base = L.git('log', '-1', '--format=%H', '--', n.path).strip(); kinds = {'develop' if u.startswith('develop.') else 'studio' if u.startswith(('film.', 'studio.')) else u for u in [x.split('@')[0] for x in n.many('uses')]}
    if not base or not kinds or not kinds <= {'develop', 'studio'}: return False, f'nothing here can compare {", ".join(sorted(kinds)) or "it"} with what it was: leave a proof of your own'
    said = []
    with tempfile.TemporaryDirectory() as d:
        tar = subprocess.run(['git', '-C', L.ROOT, 'archive', base, 'film', 'real'], capture_output=True).stdout; subprocess.run(['tar', '-x', '-C', d], input=tar); os.symlink(at('.cache'), os.path.join(d, '.cache')); f = os.path.join(d, 'same.py'); open(f, 'w').write(SAME)
        for k in sorted(kinds):
            if (k, base) not in TRIED: TRIED[k, base] = (sh([PY, f, k, d, d]), sh([PY, f, k, L.ROOT, d]))
            (code, a), (code2, b) = TRIED[k, base]; a, b = ([l for l in x.split('\n') if l.startswith('= ')] for x in (a, b))
            if code or code2 or not a: return False, f'{k} could not be tried: {tail(b[-1] if b else "no answer")}'
            gone = [l for l in a if l not in b]
            if gone: return False, f'{k} no longer gives the same: {L.clip(gone[0][2:], 120)}' + (f' and {len(gone) - 1} more' if len(gone) > 1 else '')
            said.append(f'{k}: {len(a)} things tried, all the same as at {base[:7]}')
    return True, '; '.join(said)


SAME = '''import hashlib, os, sys
kind, root, old = sys.argv[1:4]; sys.path[:0] = [os.path.join(root, 'film'), os.path.join(root, 'film', 'films'), os.path.join(root, 'real')]; sys.dont_write_bytecode = True
import numpy as np
if kind == 'develop':  # one patch of light through every camera there was then
    import develop, re
    names = re.findall(r"(?m)^    (\\w+)=dict\\(", open(os.path.join(old, 'real', 'develop.py')).read().split('CAMERAS = dict(', 1)[1].split('\\n)', 1)[0])
    g = np.random.default_rng(1); y, x = np.mgrid[0:120, 0:160] / 120.; a = np.stack([.02 + x ** 3, .02 + .6 * x * y, .02 + (1 - y) ** 2], 2).astype(np.float32); a[30:40, 50:60] = 40; a += g.random(a.shape).astype(np.float32) * .01
    for k in ['', *names]: np.random.seed(1); r = develop.camera(k, a.copy()) if k else develop.develop(a.copy()); print('= camera', k or 'plain', hashlib.sha1(np.asarray(r).tobytes()).hexdigest()[:12])
else:  # the smallest film, as it was then: every thing, light and lens in it
    import bpy, studio, importlib.util
    for k, v in sorted(studio.LIGHTS.items()): print('= light', k, v)
    s = importlib.util.spec_from_file_location('t', os.path.join(old, 'film', 'test_film.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); f = studio.Film('t', **m.FILM); m.build(f); f.scene.frame_set(1)
    for o in f.scene.objects: print('=', o.type, o.name, [round(float(v), 4) for r in o.matrix_world for v in r], len(o.data.vertices) if o.type == 'MESH' else [round(o.data.energy, 3), *[round(c, 4) for c in o.data.color]] if o.type == 'LIGHT' else [round(o.data.lens, 3), round(o.data.dof.aperture_fstop, 3)] if o.type == 'CAMERA' else '')
    for b in ('phone', 'compact', 'old', 'studio', 'ds'):
        f = studio.Film('c', size=(80, 60), fps=24, seconds=1 / 24); f.photo(samples=1, camera=b); c = f.camera([(0, (0, -1, 1), (0, 0, 0))]); print('= body', b, round(c.data.lens, 3), round(c.data.dof.aperture_fstop, 3))
'''
TRIED = {}


def way(n, rest=''):
    """A way of working (path/...) claims nothing. It has to be whole: every step says or names something, everything it names is there, and all of it is read in one go."""
    if not L.named(n.get('for', n.path)).startswith('path/'): return False, 'only a way of working (path/...) is proven by being whole'
    S = L.steps(n); ids = {x.id for x in L.lessons()}; code = {*L.code(), *(k.split('.')[-1] for k in L.code())}; front = L.read('studio.mjs'); files = {f.split('/')[-1] for f in L.git('ls-files').split('\n')}; bad = []
    for i, name, what, tools, on in S:
        said = re.sub(r'`[^`]*`', '', what).strip(' .,'); bad += [f'step {i} names {x}, which is not there' for x in on if x not in ids] + ([] if said or on or tools else [f'step {i} says nothing'])
        for t in tools:
            if os.path.exists(at(t)) or t in files or t in code or t.split('(')[0] in code or all(w in front or any(w in L.read(k) for k in ('film/render.py', 'world/bake.py', 'tools/learn.py', 'world/look.mjs')) for w in re.findall(r'[\w-]{3,}', t) if not w.isupper()): continue
            bad.append(f'step {i} names `{t}`, which is not there')
    if (told := len(re.findall(r'(?m)^\d+\. ', n.body))) != len(S): bad.append(f'{told - len(S)} of its {told} numbered lines cannot be read as a step: number, two stars, a name, a full stop, two stars')
    size = round(len(L.walk(n)) / 4)
    if size > 2600: bad.append(f'{size} tokens is more than anybody should read before starting (2600)')
    return (not bad and len(S) > 2), '; '.join(bad[:4]) or f'{len(S)} steps, everything it names is there, {size} tokens to read'


PROOFS = dict(shape=shape, look=look, run=script, same=same, way=way)


def prove(n):
    """(does everything it stands on hold, what was seen)"""
    out = []; RAW.clear()
    for p in n.meta.get('proof', []):
        kind, _, rest = p.partition(' '); ok, seen = PROOFS[kind](n, rest) if kind in PROOFS else (False, f'no such proof: {kind}. There are {", ".join(PROOFS)}'); out.append(seen)
        if not ok: return False, seen
    return bool(out), '; '.join(out)


def loose(n):
    """Numbers in a lesson that say how much, and that nothing it stands on prints: '42%', '3 times', '18 ms'. (2026-12-30: "a fifth lower", and its own proof said 8%.)"""
    if any(k.startswith('source ') for k in n.meta.get('known', [])): return []
    seen = [float(x) for o in RAW for x in re.findall(r'\d+(?:\.\d+)?', o)]; out = []
    for m in re.finditer(r'(?<![\w.,/@-])(\d+(?:\.\d+)?) ?(%|times\b|ms\b|fps\b|s\b|seconds?\b|minutes?\b|[MG]B\b)', re.sub(r'`[^`]*`', '', n.get('claim') + '. ' + n.body)):
        d = len(m[1].partition('.')[2])
        if not any(abs(round(x, d) - float(m[1])) < 1e-9 for x in seen): out.append(m[0])
    return out


def needed(n):
    """(is it news to the one who reads it, what was seen)"""
    import blank
    asks = [q for q in [*n.meta.get('cue', []), *[a.strip() for a in ' , '.join(n.meta.get('asks', [])).split(',')]] if len(q.split()) > 2] or [f'what matters here: {n.name.split("/")[-1].replace("-", " ")}?']
    try: k, what = (int(os.environ['STUDIO_BLANK']), 'canned, for a test') if os.environ.get('STUDIO_BLANK', '').isdigit() else blank.said(n.get('claim'), n.body, asks, learn.private('studio-blank'))
    except blank.Nobody as x: raise Later(f'three Claudes who never saw this should be asked whether they know it already, and that failed: {x}')
    if k < 2: return True, f'{k} of 3 blank Claudes say it by themselves'
    if n.meta.get('catches'): return True, f'{k} of 3 blank Claudes know it, but it speaks up when the mistake is typed'
    return False, f'{k} of 3 Claudes who never saw this library say it by themselves, so it costs every reader and teaches nobody ({L.clip(what, 240)}). It gets in if it acts: --catches, or a check in the tool'


# ---------------------------------------------------------------- one proposal

def signed(n):
    """Left by the session it says? A file that isn't committed yet is one's own."""
    c = L.git('log', '--diff-filter=A', '--format=%(trailers:key=Claude-Session,valueonly,separator=%x2C)', '-1', '--', n.path).strip(); own = lock.ids(n.get('session')); return not c and (not own or own == lock.me() or not lock.me()) or bool(own & lock.ids(c))


def faults(out):
    """What the look-over finds wrong, not what it advises: (what it says, the things it says it of)."""
    G = [(m[0], *[x for x in m.groups() if x]) for m in re.finditer(r'(\w+) (?:hovers [\d.]+ cm above|is \d+ cm deep in|passes through) (\w+)|(\w+) hangs in the air|(\w+) is \d+ separate things', out)]
    return list(dict.fromkeys(G + [('the lights disagree', 'lights')] * ('look over: the lights disagree' in out)))


def draws(n):
    """Every scene a piece names still builds and draws, small, in every take; and what the look-over finds wrong in it, the piece says itself."""
    seen, weak = [], ' '.join(n.meta.get('weak', []) + [n.body]).lower()
    for f in [x.strip() for v in n.meta.get('files', []) for x in re.split(r'[,\s]+', v) if x.strip()]:
        if not os.path.exists(at(f)): return False, f'{f} is not there'
        if re.search(r'film/films/\w+\.py$', f):
            src = open(at(f)).read(); T = re.search(r'(?ms)^TAKES = dict\((.*?)\)\n(?=\S|\n)', src); takes = re.findall(r'(\w+)=dict\(', T[1]) if T else []; name = os.path.basename(f)
            def one(t):
                with tempfile.TemporaryDirectory() as d: return t, *sh([PY, 'film/render.py', f, '--still', '1', '--size', '6', '--samples', '1', '--out', d, *(['--take', t] if t else [])], 280)
            with concurrent.futures.ThreadPoolExecutor(2) as x: R = list(x.map(one, takes or ['']))
            for t, code, out in R:
                if code or 'still 1:' not in out: return False, f'{f}{" " + t if t else ""} does not draw: {tail(out)}'
            hid = [f'{t + ": " if t else ""}{w[0]}' for t, _, out in R for w in faults(out) if not any(x.lower().replace('_', ' ') in weak.replace('_', ' ') for x in w[1:])]  # (all of them at once, so that it comes back once)
            if hid: return False, f'the look-over finds what the piece\'s `weak` line does not own up to, in {name}: {"; ".join(hid[:8])}{" ..." if len(hid) > 8 else ""}. Mend it, or say so'
            seen.append(f'{name} draws' + (f' in all {len(takes)} takes' if len(takes) > 1 else ''))
        elif f.endswith('.html'):
            code, out = sh(['node', 'ui/screen.mjs', f, os.path.join(tempfile.gettempdir(), 'gate.png'), '--wait', '900'])
            if code or 'look over: error' in out: return False, f'{f}: {tail(out)}'
            seen.append(f'{os.path.basename(f)} opens at four sizes without an error')
    return True, '; '.join(seen) or 'its files are there'


def decide(n, book):
    """(in or out, why). With `book`, what gets in is in when this returns."""
    to = L.place(n.get('for'), ' '.join(n.meta.get('files', [])))
    if not to and n.get('for'): return False, L.WHICH + '. Say it in its `for:` line'
    n.meta['for'] = [to]; quiet = io.StringIO()
    if not signed(n): return False, 'the session it names is not the one that committed it'
    if L.PRIVATE.search(L.read(n.path)): return False, 'it holds something private: an address or a key'
    if to.startswith('confirm '):
        o = next((x for x in L.lessons() if to[8:] in (x.id, x.name)), None)
        if not o: return False, f'there is no lesson {to[8:]}'
        ok, why = prove(n) if n.meta.get('proof') else same(o)
        if ok and book: 
            with contextlib.redirect_stdout(quiet): learn.confirm(o.name, n.get('by'))
        return ok, why
    if to.startswith('withdraw ') and any(r.id == to[9:] for r in L.records()): raise Later('pointed out. A record is looked at by the keeper and the user together: keeper withdraw, or keeper false if it is there on purpose; then keeper refuse for this note')
    if to.startswith('withdraw '):
        if not n.meta.get('proof'): return False, 'say what a machine can see of it being wrong (--proof), or bring the user\'s words as a verdict and ask the bookkeeper'
        ok, why = prove(n)
        if ok and book:
            with contextlib.redirect_stdout(quiet): learn.take_out(to[9:], n.body, n.get('by'))
        return ok, why
    if to.startswith(L.LESSONS):
        if n.get('unproven') and not n.meta.get('proof'):  # the second way in: no proof, and it says so
            if n.meta.get('catches'): return False, 'what is unproven does not speak up as a known mistake: leave out --catches, or prove it'
            if x := re.search(r'\d\S*|\b(?:percent|half|twice|double|triple|(?:two|three|four|five|six|seven|eight|nine|ten) times|a (?:third|quarter|fifth|tenth) of)\b', re.sub(r'`[^`]*`', '', f'{n.get("claim")} {n.get("when")} {n.body}')): return False, f'it says {x[0]}, and nothing shows that. An unproven lesson states no number'
            why = 'unproven, and it says so'
        elif not n.meta.get('proof'):
            rec = next((d for k, d in L.known(n) if k in ('eye', 'held', 'user')), None)
            return False, 'nothing a machine can check stands behind it' + (f'. The user\'s words count on their own, as {rec}; what is made of them needs a proof' if rec else '. Leave a before and an after, or a test: --proof. Or, if it cannot be shown yet: --unproven "what would show it wrong"')
        else:
            n.path_, ok_why = n.path, prove(n)
            if not ok_why[0]: return ok_why
            why = ok_why[1]
        if n.meta.get('proof') and (x := loose(n) if not L.named(to).startswith('path/') else []): return False, f'it says {", ".join(x[:4])}, and no proof prints that. A number needs a proof that runs and prints it; or leave it in the record and out of the lesson'
    elif to.startswith(L.PIECES):
        if not os.path.exists(at(to)) and not n.get('taught'): return False, 'it does not say what making it taught: taught="...", first hand. What did you believe that turned out wrong, and what can be done here now that could not before?'
        ok, why = draws(n)
        if not ok: return False, why
    elif to.startswith(L.RECORDS):
        if n.get('kind') == 'verdict' and '> "' not in n.body: return False, 'a verdict starts with the user\'s own words, each quote on a line starting > "'
        if n.get('piece') and n.get('piece') not in {p.id for p in L.pieces()}: return False, f'it is about a piece that is not in: {n.get("piece")}'
        why = 'whole, and signed by the session that left it' + ('. That the user said it is not something a machine can check' if n.get('kind') == 'verdict' else '')
    else: return False, f'it says it is for {to or "nothing"}'
    head = [(k, v) for k, vs in n.meta.items() if k not in ('for', 'session', 'unanswered') and not (k == 'by' and to.startswith(L.LESSONS)) for v in vs]; there = os.path.exists(at(to)); old = L.read(to) if there else ''
    if there and to.startswith(L.RECORDS): return False, 'a record of that name is there. Add below it, or take it out first (keeper withdraw)'
    try:
        with contextlib.redirect_stdout(quiet):
            if there and to.startswith(L.PIECES): learn.add_lines(to, [h for h in head if h[0] not in ('made', 'by')])
            else:
                deaf = learn.lights(L.Note(to)) if there and to.startswith(L.LESSONS) else ()
                if there: os.remove(at(to)); L._memo.clear()
                learn.bring(to, head, n.body, deaf)
    except SystemExit as x:
        if there: open(at(to), 'w', encoding='utf-8').write(old)
        L._memo.clear(); return False, re.sub(r'\s+', ' ', str(x)).replace('Not brought in: ', '')
    if to.startswith(L.LESSONS) and not L.named(to).startswith('path/') and f'\nclaim: {n.get("claim")}\n' not in old:  # (last, because it is the one that costs something: four short questions on the user's plan)
        try: ok, news = needed(n)
        except Later: ok, news = None, sys.exc_info()[1]
        if not ok:
            os.remove(at(to)); L._memo.clear()
            if there: open(at(to), 'w', encoding='utf-8').write(old)
            if ok is None: raise news
            return False, news
        why += '; ' + news
    if not book:
        os.remove(at(to)); L._memo.clear()
        if there: open(at(to), 'w', encoding='utf-8').write(old)
    return True, why


def digest(n): return hashlib.sha1('|'.join([n.get('claim'), n.get('when'), n.body]).encode()).hexdigest()[:10]


def log(n, word, why, mark):
    f = at(LEDGER); os.makedirs(os.path.dirname(f), exist_ok=True); new = not os.path.exists(f); who = next(iter(lock.ids(n.get('session'))), ''); me = next(iter(lock.me()), '')
    with open(f, 'a', encoding='utf-8') as h:
        if new: h.write('when\tdecision\tentry\twhy\tfrom\tits session\tdecided in session\tmark\n')
        h.write('\t'.join(re.sub(r'\s+', ' ', str(x)).strip() for x in (datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M'), word, n.get('for'), why, n.get('by'), who, me, mark)) + '\n')


def reading(n):
    """What only a reader can tell of a proposal that passes, and where to look. (2026-12-30: a proof that worked out 1000/48 stood behind "people take it for real", and passed)"""
    if n.get('kind') == 'verdict': return 'Only the user knows whether they said this: ask them, with the quote, before you take it. And is what was made of it no more than what they said?'
    seen = list(dict.fromkeys(re.findall(r'[\w./-]+\.(?:py|mjs|js|css|html)\b', ' '.join([*n.meta.get('proof', []), *n.meta.get('files', [])]))))
    return f'Read {" and ".join([n.path, *seen[:4]])}. ' + ('Does the proof show what the claim says, or something else that is true? Do the numbers in the text match what it prints? (A wrong word: mend it in the proposal, then take it)' if n.get('for').startswith((L.LESSONS, 'withdraw', 'confirm')) else 'Is it what happened, and does it name nobody?')


def told(s):
    """Says it, and carries on if nobody listens any more (`| head -2` once left a proposal half brought in)."""
    try: print(s, flush=True)
    except BrokenPipeError: sys.stdout = open(os.devnull, 'w')


def run(paths=None, say=told):
    """Every proposal, or these. (how many in, how many out)"""
    book = lock.keeper(); N = [L.Note(os.path.relpath(at(p), L.ROOT).replace(os.sep, '/')) for p in paths] if paths else L.notes('proposals'); done = {(L.last(r[2]), r[7]): r[1] for r in L.ledger()}; because = {(L.last(r[2]), r[7]): r[3] for r in L.ledger()}; got = lost = 0
    order = lambda n: (0 if n.get('for').startswith(L.PIECES) else 1 if n.get('for').startswith(L.RECORDS) else 2, n.path)
    for n in sorted(N, key=order):
        proof = '|'.join(n.meta.get('proof', [])); shown = [text_of(w) or '' for w in re.findall(r'[\w./:-]+\.(?:py|mjs|js|css|html)', ' '.join([proof, *n.meta.get('files', [])]))]; says = '|'.join(v for k in ('weak', 'taught', 'catches', 'asks', 'cue', 'unproven') for v in n.meta.get(k, []))  # (a mended proof, scene, `weak` line, shape or question is asked again)
        mark = hashlib.sha1('|'.join([digest(n), proof, says, *shown, str(signed(n))]).encode()).hexdigest()[:10]; to = n.get('for')
        mine = book and (bool(paths) or bool(lock.ids(n.get('session')) & lock.me())); read = f'       NOT IN YET: another session left it, and you are the one who reads. {reading(n)}\n       Then: node studio.mjs keeper take {n.path}   or: keeper refuse {n.path} --because "..."' if book and not mine else ''
        if not paths and done.get((L.last(to), mark)) in ('out', 'passes') and not (mine and done[L.last(to), mark] == 'passes'): say(f'STILL {done[L.last(to), mark].upper():6} {to}  (nothing in it has changed since)\n       {because[L.last(to), mark]}' + ('\n' + read if read and done[L.last(to), mark] == 'passes' else '')); continue
        try: ok, why = decide(n, mine)
        except Later as x: say(f'LATER  {to}\n       {x}'); continue
        to = n.get('for') or to; word = 'in' if ok and mine else 'passes' if ok else 'out'; got += ok; lost += not ok
        if ok and mine and to.startswith((L.LESSONS, L.RECORDS, L.PIECES)): mark = digest(L.Note(to))  # (what is in the library now, so that a later change can't pass for it)
        log(n, word, why, mark); say(f'{word.upper():6} {to}\n       {why}')
        if ok and to.startswith(L.LESSONS) and (near := [e[1] for _, e in L.find(n.get('claim'), 8) if e[0] == 'lesson' and L.last(e[1]) != L.last(to)[:-3]][:2]): say(f'       A machine can\'t tell whether that is new. Closest: {", ".join(near)}')
        if ok and read: say(read)
        if ok and mine: os.remove(at(n.path)); L._memo.clear()
    if not N: say('Nothing is waiting.')
    elif got and not book: say('What passes goes in when the bookkeeper runs this. Commit your proposals and the ledger with your work.')
    return got, lost


ALONE = ('two-at-once',)  # its clock is worth nothing while something else is running


def again(all_=False, say=print):
    """Does everything that got in on a proof still hold? What a lesson says can stop being true when a tool or the machine changes. [what no longer does]"""
    N = [n for n in L.lessons() if n.meta.get('proof')]; quick = [n for n in N if n.id not in ALONE]; bad = []
    with concurrent.futures.ThreadPoolExecutor(3) as x: R = list(zip(quick, x.map(lambda n: held(n), quick)))
    for n, (ok, seen) in R + [(n, held(n)) for n in N if all_ and n.id in ALONE]:
        if ok is False: bad.append(f'{n.name}: {seen}')
        elif ok is None: say(f'LATER  {n.name}: {seen}')
    say('\n'.join(f'NO LONGER  {b}' for b in bad) or f'every proof still holds: {len(R) + (len(N) - len(quick) if all_ else 0)} of {len(N)} tried'); return bad


def held(n):
    try: return prove(n)
    except Later as x: return None, str(x)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['again']: sys.exit(bool(again('all' in a)))
    if a[:1] in (['-h'], ['--help'], ['help']): print(__doc__); sys.exit()
    for p in a:
        if not os.path.isfile(at(p)): sys.exit(f'No such proposal: {p}')
    run(a or None)
