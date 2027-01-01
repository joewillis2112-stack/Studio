"""The studio's shared memory. Every lesson and every record is a small file of its own, so any number of instances can write at once.
There is no index to keep: the map is worked out from the files each time it is asked for, so it cannot go stale.

  know WORDS           the few things that answer, best first
  know NAME            one lesson, verdict, piece, tool or asset: what it says, what leans on it, where it is used
  map [SUBJECT]        what there is: the subjects, or one subject's lessons by name
  guide SUBJECT        every current lesson of a subject, in working order
  know NAME NAME       several lessons opened at once
  know --check         is it sound?
  learn                leave something for it (tools/learn.py)

Reading only. Who may change it: tools/lock.py.

Run as `node studio.mjs know ...`. What it is and why it is built this way: library/README.md. Standard library only."""
import ast, datetime, difflib, hashlib, json, math, operator, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))



def whole(here, run):
    """Is all of the lock's history here? A new session's copy is a short one, and what it can't see it would have to take on trust: a lock somebody has blinded, an older library somebody merged back. So it fetches the history as far as the lock goes, once (about a second)."""
    f = os.path.join(here, run('rev-parse', '--git-path', 'shallow').strip()); cut = open(f).read() if os.path.isfile(f) else ''; tried = f + '-asked'
    if not cut or not any(run('rev-parse', '-q', '--verify', f'{c}:library/KEEPERS.md') for c in cut.split()): return True
    if os.path.exists(tried) and open(tried).read() == cut and time.time() - os.path.getmtime(tried) < 900: return False
    for b in ('main', 'backup'):
        try: subprocess.run(['git', '-C', here, 'fetch', '-q', '--shallow-since=2026-12-28', 'origin', f'+{b}:refs/remotes/origin/{b}'], capture_output=True, timeout=40)
        except subprocess.TimeoutExpired: break
    try: open(tried, 'w').write(open(f).read() if os.path.isfile(f) else '')
    except OSError: pass


def trusted(run):
    """The commit whose lock counts, if it is not the one here ('-')."""
    row = lambda c: set(re.findall(r'(?m)^\| (?:session|cse)_(\w+)', run('show', f'{c}:library/KEEPERS.md'))); ok = None
    for l in run('log', '--topo-order', '--reverse', '--format=%H %ce %(trailers:key=Claude-Session,valueonly,separator=%x2C)', '--', 'tools/lock.py', 'library/KEEPERS.md').split('\n'):
        c, mail, who = (l + '  ').split(' ')[:3]; now = row(c) if c else None; who = set(re.findall(r'(?:session|cse)_(\w+)', who))
        if not now: continue
        if ok is None or mail == 'noreply@github.com' or who & ok or len(now) == 1 and who == now and run('show', '--format=', '--name-only', c).split() == ['library/KEEPERS.md']: ok = now
        else: return f'{c}^'
    return '-'


def the_lock():
    """tools/lock.py watches everything but itself, so this watches the lock: if somebody who may not has changed it, or the list of keepers, the version before that is used. The role may pass on (library/HANDOFF.md): a commit that changes the table and nothing else, signed by the one it names."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); run = lambda *a: subprocess.run(['git', '-C', here, *a], capture_output=True, text=True).stdout
    if not os.environ.get('LIBRARY_HOME') and not os.environ.get('LIBRARY_ROOT'):
        def key():  # what the answer hangs on: the last commit here, how far back this copy goes, and the lock as it is on disk
            head, cut, note = (run('rev-parse', 'HEAD', '--git-path', 'shallow', '--git-path', 'studio-lock').split('\n') + ['', '', ''])[:3]; there = lambda p: open(p, 'rb').read() if p and os.path.isfile(p) else b''
            return hashlib.sha1(b'|'.join([head.encode(), there(os.path.join(here, cut)), there(os.path.join(here, 'tools/lock.py'))])).hexdigest(), os.path.join(here, note) if head and note else ''
        now, note = key()
        try: at_, use = open(note).read().split(' ')  # (every hook asks this, dozens of times in a session, and it was a git call for each commit that ever changed the table: 17 on 2026-12-30)
        except (OSError, ValueError): at_, use = '', ''
        if at_ != now:
            sure = whole(here, run); use = trusted(run)
            if sure and note:
                try: open(f'{note}-{os.getpid()}', 'w').write(f'{key()[0]} {use}'); os.replace(f'{note}-{os.getpid()}', note)
                except OSError: pass
        if use != '-':
            import types
            m = types.ModuleType('lock'); m.__file__ = os.path.join(here, 'tools/lock.py'); exec(compile(run('show', f'{use}:tools/lock.py'), m.__file__, 'exec'), m.__dict__); sys.modules['lock'] = m
    import lock
    return lock


lock = the_lock(); guarded = lock.guarded
import meaning
ROOT = os.path.abspath(os.environ.get('LIBRARY_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # the studio
HOME = os.path.abspath(os.environ['LIBRARY_HOME']) if os.environ.get('LIBRARY_HOME') else None  # the library, when the one here is not the one that counts (tools/lock.py)
LESSONS, RECORDS, PIECES, WITHDRAWN = ('library/' + d for d in ('lessons', 'records', 'pieces', 'withdrawn'))
# One library, on shelves, one for each craft. A piece draws on several, so what a film and a game both need stands once, where it belongs, and never mixed in with either.
# {shelf: (what is on it, the shelves it draws on besides the studio's own, its tools: a file, a folder or a function)}. A new craft is one more line.
SHELVES = dict(
    games=('rules, play, touch, worlds that run, two games in one', ('animation', 'sound', 'screens', 'stock'), ('games/README.md', 'world/README.md', 'pixel/README.md', 'tools/browser.mjs')),
    pictures=('stills: light, camera, surfaces, what passes for a photograph', ('stock',), ('real/README.md', 'film.photo', 'film.agree', 'real/measure.py', 'real/close.py', 'real/lineup.py', 'film/patch.py')),
    film=('video: shots that move, rendering them, cutting', ('pictures', 'animation', 'sound', 'stock'), ('film/README.md', 'film/render.py', 'film/views.py', 'film.camera')),
    animation=('what moves and lives: walks, breath, fur, falling, cloth, fire, water', ('stock',), ('film/beast.py', 'film/fire.py', 'film.drop', 'film.settle', 'film.sparks', 'film.grass', 'pixel/faces.js')),
    sound=('effects, music, voices', ('stock',), ('sound/ear.py', 'sound/palette.js', 'film/foley.py', 'film/sound.py', 'world/sound.js', 'games/bellwether/src/sound.js', 'P.music', 'voice/voice.py')),
    screens=('menus, HUDs, lettering, what a page says', ('stock',), ('ui/README.md', 'ui/screen.mjs', 'ui/type.py', 'ui/ink.js', 'games/bellwether/src/knit.js')),
    stock=('where models, surfaces, typefaces, photographs and recordings come from, and making your own', (), ('film/find.py', 'film/objaverse.py', 'film/turn.py', 'real/gather.py', 'world/looks.py', 'film/CREDITS.md')),
    studio=('how to work, this machine, publishing, the user, the library itself', (), ('studio.mjs', 'tools/draw.py', 'library/HANDOFF.md')))
KITS = ('film', 'real', 'world', 'pixel', 'games', 'sound', 'voice', 'ui', 'tools')
GUIDES = ('README.md', '.claude/skills/claude-studio/SKILL.md', 'film/README.md', 'real/README.md', 'world/README.md', 'world/LOOKS.md', 'pixel/README.md', 'games/README.md', 'ui/README.md', 'library/README.md', 'library/HANDOFF.md', 'docs/PLAN.md')
# What is read without being asked for has to be short. In tokens (characters / 4).
CEILING = {'CLAUDE.md': 950, '.claude/skills/claude-studio/SKILL.md': 900, 'README.md': 2500, 'library/README.md': 1800, 'docs/PLAN.md': 1900, 'real/README.md': 900, 'film/README.md': 1450, 'world/README.md': 1000, 'pixel/README.md': 1000, 'games/README.md': 900, 'ui/README.md': 1100}
at = lambda *p: os.path.join(HOME if HOME and p and p[0].startswith('library') else ROOT, *p)
git = lambda *a: (lambda r: r.stdout if r.returncode == 0 else '')(subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True))
read = lambda p: open(at(p), encoding='utf-8', errors='replace').read()
today = lambda: datetime.date.today().isoformat(); now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')


# ---------------------------------------------------------------- the files

class Note:
    """A file with `key: value` lines between two `---`, then text. A key may come more than once (`known:`)."""
    def __init__(self, path):
        self.path, s = path, read(path); self.id = os.path.basename(path)[:-3]; self.meta, self.body = {}, s
        m = re.match(r'---\n(.*?)\n---\n?(.*)', s, re.S)
        if m:
            self.body = m[2].strip()
            for l in m[1].split('\n'):
                k, _, v = l.partition(':')
                if k.strip(): self.meta.setdefault(k.strip(), []).append(v.strip())
    def get(self, k, d=''): return self.meta.get(k, [d])[0]
    def many(self, k): return [x.strip() for v in self.meta.get(k, []) for x in v.split(',') if x.strip()]
    @property
    def name(self): return named(self.path)
    @property
    def shelf(self): return on_shelf(self.path)
    @property
    def claim(self): return self.get('claim') or self.get('about') or re.sub(r'\s+', ' ', self.body[:110]) or self.id


def on_shelf(path): return next((p[2] for p in [path.split('/')] if len(p) > 3 and path.startswith((LESSONS + '/', PIECES + '/')) and p[2] in SHELVES), '')


def named(path):
    """What a lesson is called: its subject and its own name. The shelf is where it stands; it is the subject only of what stands straight on it (sound/recorded-sounds)."""
    if not path.startswith(LESSONS + '/'): return os.path.basename(path).removesuffix('.md')
    s, n = on_shelf(path), path[len(LESSONS) + 1:].removesuffix('.md'); return n if not s or n.count('/') < 2 else n[len(s) + 1:]


def place(path, files=''):
    """Where an entry stands, from what somebody says it is for: as it says, or where it stands already, or the one shelf its subject (a lesson) or its files (a piece) are on. Nothing, if only they can tell."""
    if not path.startswith((LESSONS + '/', PIECES + '/')) or on_shelf(path): return path
    folder = LESSONS if path.startswith(LESSONS + '/') else PIECES; rest = path[len(folder) + 1:]; there = next((n.path for n in (lessons() if folder == LESSONS else pieces()) if n.id == last(rest).removesuffix('.md') and n.shelf), None)
    on = {n.shelf for n in lessons() if n.shelf and n.name.split('/')[0] == rest.split('/')[0]} if folder == LESSONS else {dict(film='film' if '.mp4' in files else 'pictures', real='pictures', world='games', pixel='games', games='games', voice='sound', sound='sound', ui='screens').get(f.split('/')[0]) for f in re.findall(r'[\w./-]+', files)[:1]} - {None}
    return there or (f'{folder}/{on.pop()}/{rest}' if len(on) == 1 else '')


WHICH = 'which shelf? ' + '; '.join(f'{s}/ ({what})' for s, (what, *_) in SHELVES.items())


def notes(folder):
    out = []
    for d, dirs, files in os.walk(at(folder)):
        dirs.sort(); out += [Note(folder + '/' + os.path.relpath(os.path.join(d, f), at(folder)).replace(os.sep, '/')) for f in sorted(files) if f.endswith('.md') and f not in ('README.md', 'KEEPERS.md')]
    return out


_memo = {}
def once(f):
    """Worked out once a run."""
    def g(*a):
        if (f, a) not in _memo: _memo[f, a] = f(*a)
        return _memo[f, a]
    return g


lessons = once(lambda: notes(LESSONS)); records = once(lambda: notes(RECORDS)); pieces = once(lambda: notes(PIECES)); withdrawn = once(lambda: notes(WITHDRAWN))


# ---------------------------------------------------------------- how far a lesson can be trusted
# Worked out from what it stands on, never from what its author says about it. Repeating a claim adds nothing: instances of one model tend to be wrong together.

def known(n):
    """[(kind, detail)]: eye VERDICT (they saw the fault) | held VERDICT (they saw it work, or the fault was gone when shown again) | user RECORD | test FILE | measured WHAT | source WHERE | noticed PIECES by SESSIONS"""
    return [(v.split(' ', 1) + [''])[:2] for v in n.meta.get('known', [])]


ONE = dict(studio='frank', camera='claude')  # one session, two names: what it saw twice, one instance saw


def standing(n):
    K = known(n); kinds = {k for k, _ in K}
    if 'eye' in kinds: return 'the user saw the fault, ' + ('the cure held' if kinds & {'held', 'test', 'measured'} else 'the cure is not proven yet')  # the fault is theirs; what to do about it was some instance's idea
    for k, say in (('held', 'the user saw it work'), ('user', 'the user said so'), ('test', 'tested'), ('measured', 'measured'), ('source', 'documented')):
        if k in kinds: return say
    where, who = set(), set()
    for k, d in K:
        if k == 'noticed': a, _, b = d.partition(' by '); where |= {x.strip() for x in a.split(',') if x.strip()}; who |= {ONE.get(x.strip(), x.strip()) for x in b.split(',') if x.strip()}
    return 'a check shows it' if n.meta.get('proof') and len(where) < 2 else 'a hunch' if len(where) < 2 else 'held for two instances' if len(who) > 1 else 'held twice, for one instance'


def flags(n):
    out = []
    if n.meta.get('disputes'): out.append('DISPUTED by ' + ', '.join(n.many('disputes')))
    out += ['DISPUTED by ' + o.name for o in lessons() if n.id in [x.split('/')[-1] for x in o.many('disputes')]]
    out += [f'{u} HAS CHANGED since this was last confirmed' for u in stale(n)]
    return out


# ---------------------------------------------------------------- the tools themselves

def tools_in(p):
    """[(name, dict)] for the functions, classes and named settings of one file. film.X is a method of the film kit; anything else is file.X."""
    out, f, src = [], os.path.basename(p), read(p)
    if f.endswith('.py'):
        try: T = ast.parse(src)
        except SyntaxError: return out
        def take(body, pre):
            for c in body:
                if isinstance(c, ast.ClassDef):
                    init = next((f for f in c.body if isinstance(f, ast.FunctionDef) and f.name == '__init__'), None); out.append((f[:-3] + '.' + c.name, dict(at=f'{p}:{c.lineno}', sig=', '.join(x.arg for x in init.args.args[1:]) if init else '', doc=re.sub(r'\s+', ' ', ast.get_docstring(c) or ast.get_docstring(init or c) or ''), args=None, print=''))); take(c.body, 'film.' if c.name == 'Film' else c.name.lower() + '.')
                elif isinstance(c, ast.FunctionDef) and not c.name.startswith('__'):
                    doc = ast.get_docstring(c) or ''; a = c.args; bare = [s for s in c.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))]
                    names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs if x.arg != 'self']; dv = [None] * (len(a.args) - len(a.defaults)) + a.defaults; dflt = {x.arg: v for x, v in zip(a.args, dv) if v is not None}; dflt.update({x.arg: v for x, v in zip(a.kwonlyargs, a.kw_defaults) if v is not None})
                    sig = ', '.join(x + (f'={ast.unparse(dflt[x])}' if x in dflt else '') for x in names) + (', **' + a.kwarg.arg if a.kwarg else '')
                    out.append((pre + c.name, dict(at=f'{p}:{c.lineno}', sig=sig, doc=re.sub(r'\s+', ' ', doc), args=None if a.kwarg else names, print=hashlib.sha1(('|'.join(names) + ''.join(ast.dump(s) for s in bare)).encode()).hexdigest()[:6])))
                elif isinstance(c, ast.Assign) and isinstance(c.targets[0], ast.Name) and c.targets[0].id.isupper() and len(c.targets[0].id) > 4 and c.targets[0].id not in ('CACHE', 'FILES'): out.append((pre + c.targets[0].id, dict(at=f'{p}:{c.lineno}', sig='', doc='', args=None, print=hashlib.sha1(ast.dump(c.value).encode()).hexdigest()[:6])))
        take(T.body, f[:-3] + '.')
    else:
        X = src.split('\n')
        for i, l in enumerate(X):
            m = re.match(r'\s*export (?:default )?(?:async )?(?:function\*?|const|let|class) (\w+)\s*(\([^)]*\))?', l) or re.match(r'\s*(?:P|W)\.(\w+) = (?:async )?(\([^)]*\)|\w+) =>', l)
            if m: why = re.search(r'//\s*(.+)$|/\*+\s*(.+?)\*/', X[i - 1] if i and X[i - 1].strip().startswith(('//', '/*')) else l); out.append((('P.' if re.match(r'\s*P\.', l) else 'W.' if re.match(r'\s*W\.', l) else f.rsplit('.', 1)[0] + '.') + m[1], dict(at=f'{p}:{i + 1}', sig=(m[2] or '').strip('()'), doc=(why[1] or why[2] or '') if why else '', args=None, print='')))
    return out


@once
def code():
    """{name: dict(at, sig, doc, print, args)} for everything in the kits. Files that haven't changed are remembered."""
    out, new = {}, {}; memo = os.path.join(ROOT, git('rev-parse', '--git-path', 'studio-code').strip() or '.studio-code')
    try: old = json.load(open(memo))
    except (OSError, ValueError): old = {}
    for kit in KITS:
        for d, dirs, files in os.walk(at(kit)):
            dirs[:] = sorted(x for x in dirs if x not in ('__pycache__', 'node_modules', 'assets'))
            for f in sorted(files):
                p = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/'); st = os.stat(at(p))
                if not f.endswith('.py') and not (f.endswith(('.js', '.mjs')) and st.st_size < 3e5): continue
                mark = [st.st_mtime_ns, st.st_size]; new[p] = old[p] if old.get(p, [None])[0] == mark else [mark, tools_in(p)]
                for q, c in new[p][1]: out.setdefault(q if q not in out or not p.endswith('.py') else f[:-3] + '.' + q.split('.')[-1], {**c, 'args': None if c['args'] is None else set(c['args'])})
    if new != old and os.path.isdir(os.path.dirname(memo)):
        try: json.dump(new, open(memo, 'w'))
        except OSError: pass
    # film.photo() hands its arguments to the camera step
    if 'film.photo' in out and 'develop.develop' in out: out['film.photo']['args'] = (out['film.photo']['args'] or set()) | {'samples', 'camera'} | (out['develop.develop']['args'] or set())
    return out


def lookup(name):
    """A tool by its full name, or by its last part when only one has it."""
    C = code(); name = name.rstrip('()')
    if name in C: return [name]
    return [q for q in C if q.split('.')[-1] == name.split('.')[-1] and ('.' not in name or q.endswith(name))] or [q for q in C if q.lower().split('.')[-1] == name.lower()]


def stale(n):
    out = []
    for u in n.many('uses'):
        q, _, mark = u.partition('@'); C = code().get(q)
        if mark and C and C['print'] and C['print'] != mark: out.append(q)
    return out


@once
def files():
    """{path: what it says it is}: everything in the repo that is not a lesson, a record or a guide."""
    out = {}
    for p in (git('ls-files') or '').split('\n'):
        if not p or p.startswith('library/') or p in GUIDES or not os.path.exists(at(p)): continue
        why = ''
        if p.endswith(('.py', '.js', '.mjs', '.sh', '.css')) and os.path.getsize(at(p)) < 3e5: m = re.match(r"""(?:#!.*\n)?\s*(?:\"{3}(.+?)(?:\n\s*\n|\"{3})|((?:(?://|#)[^\n]*\n)+)|/\*+(.+?)\*/)""", read(p)[:1500], re.S); why = re.sub(r'\s+', ' ', re.sub(r'(?m)^\s*(//|#)', '', next(x for x in m.groups() if x))).strip() if m else ''
        out[p] = why
    return out


@once
def uses():
    """{asset or helper name: [places]}: where each model, surface, sky and helper appears in the pieces."""
    out = {}
    for d in ('film/films', 'world/games', 'pixel/games', 'games'):
        for r, _, files in os.walk(at(d)):
            for f in files:
                if f.endswith('.py'):
                    p = os.path.relpath(os.path.join(r, f), ROOT).replace(os.sep, '/')
                    for i, l in enumerate(read(p).split('\n'), 1):
                        for a in set(re.findall(r"""(?:model|load|put|material|slab|sky|scan)\(\s*(?:film,\s*)?['"]([\w-]{4,})['"]""", l)): out.setdefault(a, []).append(f'{p}:{i}')
                        for a in set(re.findall(r'(?:film|\bB|\bL)\.(\w+)\(', l)): out.setdefault('()' + a, []).append(f'{p}:{i}')
    return out


# ---------------------------------------------------------------- finding

STOP = set('a an the and or of to in on at is it its be was were are as for with by from that this these those not no but so if then than one two what when which who how you your we our us i my me they them their he she do does did done has have had can cannot could will would should may into out up down over under just only very more most much any some all each every there here like look looks looking looked thing things make making makes made anything something absolutely really kinda genuinely actually bit little get gets got want wants need needs use using user said about because while also please tell'.split())


def stem(w):
    for e in ('ingly', 'edly', 'ings', 'ing', 'ies', 'ied', 'ness', 'ers', 'er', 'ed', 'es', 'ly', 's', 'y', 'e'):
        if w.endswith(e) and len(w) - len(e) >= 3: return w[:-len(e)]
    return w


def words(s):
    s = re.sub(r"[’']s\b", '', s); s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s).lower()
    return [stem(w) for w in re.findall(r'[a-z0-9]+', s) if w not in STOP and (len(w) > 1 or w.isdigit())]


@once
def shelf():
    """Everything that can be found: (sort, name, title, place, words people use, text)."""
    out = [('lesson', n.name, n.claim, n.path, ' '.join(n.meta.get('asks', []) + n.meta.get('cue', [])) + ' ' + n.name.replace('/', ' ').replace('-', ' '), n.body + ' ' + n.get('when')) for n in lessons()]
    out += [('record', n.id, n.claim, n.path, n.get('piece') + ' ' + ' '.join(n.meta.get('asks', [])), n.body) for n in records()]
    out += [('piece', n.id, n.claim, n.path, n.id + ' cost speed size how long', n.body + ' ' + ' '.join(v for k in ('weak', 'raised', 'files') for v in n.meta.get(k, []))) for n in pieces()]
    out += [('withdrawn', n.id, 'WITHDRAWN: ' + n.claim, n.path, '', n.body) for n in withdrawn()]
    out += [('tool', q, f"{q}({c['sig']})", c['at'], q.split('.')[-1].replace('_', ' '), c['doc']) for q, c in code().items() if not q.split('.')[-1].startswith('_') and '/test_' not in c['at']]
    for g in GUIDES:
        if not os.path.exists(at(g)): continue
        head, fence = '', False
        for i, l in enumerate(read(g).split('\n'), 1):
            if l.startswith('```'): fence = not fence; continue
            if l.startswith('#') and not fence: head = l.lstrip('# ').strip()
            elif len(l) > 40 and 'studio.mjs know' not in l and not re.match(r'\|[\s|:-]+$', l): out.append(('guide', f'{g}:{i}', head, f'{g}:{i}', '', l.strip()))
    out += [('file', p, p, p, re.sub(r'[/._-]', ' ', p), about) for p, about in files().items()]
    if os.path.exists(at('studio.mjs')): out += [('command', l.strip().split('  ')[0], l.strip(), 'studio.mjs', l.split()[0] + ' tests' * (l.split()[0] == 'test'), l) for l in re.findall(r'^  \w.*$', read('studio.mjs').split('HELP = `')[-1].split('`;')[0], re.M)]
    return [(e, words(e[2].split('(')[0].split('.')[-1] + ' ' + e[2].partition('(')[2] if e[0] == 'tool' else e[2]), words(e[4]), words(e[5])) for e in out]  # a tool is found by its own name, not by the family it belongs to


@once
def points():
    """{a thing on the shelf: where its title, its text and each of its cues point}: tools/meaning.py. Remembered between runs."""
    if not meaning.load(): return {}
    memo = os.path.join(ROOT, git('rev-parse', '--git-path', 'studio-meanings').strip() or '.studio-meanings'); new, out = {}, {}; cue = {n.name: [n.claim, *n.meta.get('cue', [])] for n in lessons()}
    try: old = json.load(open(memo))
    except (OSError, ValueError): old = {}
    for e, *_ in shelf():
        T = [e[2] + ' ' + e[4] if e[0] != 'lesson' else e[2] + ' ' + ' '.join(e[4].split()[:40]), e[2] + '. ' + e[5][:900], *(cue.get(e[1], []) if e[0] == 'lesson' else [])]; k = hashlib.sha1('\n'.join(T).encode()).hexdigest()[:12]
        new[k] = old.get(k) or [[round(x * 127) for x in meaning.meaning(t)] for t in T]; out[e[0], e[1]] = new[k]
    if new.keys() != old.keys():
        try: json.dump(new, open(memo, 'w'))
        except OSError: pass
    return out


WEIGHT = dict(lesson=1.35, record=.9, tool=1, guide=.7, piece=.8, file=.7, command=.9, withdrawn=.7)


# ---------------------------------------------------------------- what kind of thing is it about?
SORT = dict(photograph='photo', film='film', screens='screen', world='3d', pixel='2d', games='game', screen='screen', phone='screen', game='game', real='photo', ui='screen', library='itself', tools='itself'); WAY = {'a-picture-that-passes-for-a-photograph': 'photo', 'a-film-or-still': 'film', 'a-2-bit-game': '2d', 'a-3d-game': '3d', 'a-game': 'game', 'a-mashup': 'game', 'a-screen': 'screen'}
UNBACKED = .8  # one instance's word and nothing else comes after what something shows
STRANGE = 22  # below this nothing here really answers
FOREIGN = .55  # what is about another kind of thing counts for this much
GOES = dict(photo={'photo', 'film'}, film={'photo', 'film'}, **{'2d': {'2d', 'game', 'screen'}, '3d': {'3d', 'game', 'screen', 'film'}}, screen={'screen', 'game'}, game={'2d', '3d', 'game', 'screen'})
PLACE = re.compile(r'(?i)\b(?:at|in|on|under|over|by|near|with|through|behind|inside|beside|against|during|after|before|made of|full of|and)\b'); TALK = re.compile(r"(?i)\b(?:is|are|was|were|does|do|did|don't|can|could|how|what|why|where|which|when|who|should|too|not|no|looks?|look|i|my|me|it|its|you|we|this|that|keeps?|fails?|error|wrong)\b")


@once
def calls(): return [(WAY[n.id], re.compile(r'(?i)\b(?:' + n.get('calls').strip('/') + r')\b')) for n in lessons() if n.id in WAY and n.get('calls')]


def sort_of(e):
    """What an entry is about, or nothing when it is about everything: its subject says so, or else its shelf."""
    return (WAY.get(last(e[1])) or SORT.get(e[1].split('/')[0]) or dict(pictures='photo', film='film', games='game', screens='screen').get(on_shelf(e[3])) if e[0] in ('lesson', 'piece') else SORT.get(e[3].split('/')[0]) if e[0] in ('tool', 'file', 'guide') else None)


def wanted(q):
    """What kind of thing a message is about: {'photo', 'film'}, {'2d', 'game', 'screen'} ... or nothing, when it doesn't say. A scene, and no word of what it is to become, is a picture."""
    hit = {k for k, c in calls() if c.search(q)}; hit |= {'game'} if re.search(r'(?i)\bgames?\b', q) and not hit & {'2d', '3d'} else set(); hit -= {'film'} if hit & {'2d', '3d', 'game', 'screen'} else set()
    if not hit and len(q.split()) <= 14 and PLACE.search(q) and not TALK.search(q): hit = {'photo'}
    return set().union(*(GOES[k] for k in hit)) if hit else None


def find(q, top=5):
    """Best first. What somebody said brings along the lessons that came of it."""
    Q, S = list(dict.fromkeys(words(q))), shelf(); N = len(S); df = {}
    for _, a, b, c in S:
        for w in set(a) | set(b) | set(c): df[w] = df.get(w, 0) + 1
    Q = list(dict.fromkeys(w if w in df else next(iter(difflib.get_close_matches(w, df, 1, .8)), w) for w in Q))  # a word nobody here has used is probably misspelt
    mean = [max(1, sum(len(x[k]) for x in S) / N) for k in (1, 2, 3)]; about = wanted(q); out = []; at_ = points(); me = [round(x * 127) for x in meaning.meaning(q)] if at_ else []
    for x in S:
        s = hit = 0
        for w in Q:
            tf = sum(f * x[k + 1].count(w) / (.45 + .55 * len(x[k + 1]) / mean[k]) if len(x[k + 1]) else 0 for k, f in enumerate((2.6, 2.2, 1)))
            if tf: s += math.log(1 + (N - df[w] + .5) / (df[w] + .5)) * tf * 2.2 / (tf + 1.2); hit += 1
        s *= WEIGHT[x[0][0]] * (.7 if x[0][0] == 'tool' and not x[0][5] else 1) * (.55 + .45 * hit / max(1, len(Q))); m = max([0, *(sum(map(operator.mul, me, v)) for v in at_.get((x[0][0], x[0][1]), ()) if v)]) / 16129 if me else 0; s += 30 * m * WEIGHT[x[0][0]]
        if s > 3: out.append((s if about is None or (k := sort_of(x[0])) is None or k in about else s * FOREIGN, x[0]))
    weak = {n.name for n in lessons() if not n.meta.get('proof') and standing(n) in ('a hunch', 'held twice, for one instance')}; out = [(s * (UNBACKED if e[0] == 'lesson' and e[1] in weak else 1), e) for s, e in out]
    own = {e[1]: s for s, e in out if e[0] == 'lesson'}; out = [(s * (1.7 if e[0] in ('piece', 'record') and e[1] in q.lower().split() else 1), e) for s, e in out]
    if about is None and out and max(s for s, _ in out) < STRANGE and 1 < len(q.split()) <= 14 and not TALK.search(q): out = [(s * (1 if sort_of(e) in (None, *GOES['photo']) else FOREIGN), e) for s, e in out]  # nobody here has a word for it, and it asks nothing: somebody describes a picture
    out.sort(key=lambda r: -r[0]); best, seen = [], set()
    for s, e in out[:max(top * 3, 15)] + [x for x in out[max(top * 3, 15):] if x[1][0] not in ('lesson', 'withdrawn')][:4]:
        if e[0] == 'record':  # what came of it answers the question; the record itself says why
            on = sorted((n.name for n in lessons() if any(k in ('eye', 'held', 'user') and d == e[1] for k, d in known(n)) and n.name not in seen), key=lambda n: -own.get(n, 0))[:2]
            for n in on: seen.add(n); best.append((s, next(y[0] for y in S if y[0][:2] == ('lesson', n))))
        if e[1] not in seen: seen.add(e[1]); best.append((s * .99, e))
    best.sort(key=lambda r: -r[0])
    if top > 5: return best[:top]
    know = [b for b in best if b[1][0] in ('lesson', 'withdrawn')][:top]; where = [b for b in best if b not in know and b[1][0] not in ('lesson', 'withdrawn') and b[0] > .45 * best[0][0]][:2]  # what to know, and where it is
    return sorted(know + where, key=lambda r: -r[0])


# ---------------------------------------------------------------- showing

def clip(s, n): s = re.sub(r'\s+', ' ', s).strip(); return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' ...'


def says(n):
    """A name, and its claim where the name doesn't already say it."""
    return n.id + (f': {n.claim}' if len([w for w in words(n.claim) if w not in words(n.id)]) > 1 else '')


def line(e):
    """One thing in a list: enough to know whether to open it (`know NAME`), and no more. How far to trust it is said when it is opened, but for what can't be leaned on."""
    sort, name, title, place, _, text = e
    if sort == 'lesson': n = next(x for x in lessons() if x.name == name); weak = [s for s in [standing(n)] if s == 'a hunch'] + flags(n); return says(n) + (f' [{"; ".join(weak)}]' if weak else '')
    if sort == 'tool': return f'{place}  {clip(title, 80)}' + (f'  {clip(text, 90)}' if text else '')
    if sort in ('record', 'withdrawn', 'piece'): return f'{name}: {clip(title, 110)}'
    if sort == 'guide': return f'{place}  {clip(text, 170)}'
    if sort == 'file': return f'{place}' + (f'  {clip(text, 130)}' if text else '')
    if sort == 'command': return 'node studio.mjs ' + clip(title, 150)
    return f'{place}  {clip(title, 110)}'


def full(n, short=False):
    when = f'\nWhen: {n.get("when")}' if n.get('when') else ''; o = f'{n.name}  {n.claim} [{"; ".join([standing(n)] + flags(n))}]{when}\n{n.body}'
    if short: return o + (f'\nBeside it: {", ".join(b)}' if (b := beside(n)) else '')
    rel = [f'{k} {v}' for k in ('replaces', 'narrows', 'beside', 'disputes') for v in n.many(k)] + [f'{o_.name} {k} this' for o_ in lessons() for k in ('narrows', 'beside', 'disputes') if n.id in [x.split('/')[-1] for x in o_.many(k)]]
    return o + '\nKnown from: ' + '; '.join(n.meta.get('known', [])) + ('\nLeans on: ' + ', '.join(u.split('@')[0] + f" ({code()[u.split('@')[0]]['at']})" if u.split('@')[0] in code() else u for u in n.many('uses')) if n.meta.get('uses') else '') + ('\n' + '; '.join(rel) if rel else '') + f'\n{n.path}, since {n.get("since")}'


def walk(n):
    """A way of working with what matters at each step, in order: read once, before starting."""
    by = {x.id: x for x in lessons()}; told = set(); out = [f'{n.name}  {n.claim} [{"; ".join([standing(n)] + flags(n))}]', n.body.split('\n\n')[0]]
    for i, name, what, _, on in steps(n):
        out.append(f'{i}. **{name}.** {what}')
        for x in on:
            if x in by and x not in told: told.add(x); o = by[x]; out.append(f'   - {o.claim}{"" if o.claim[-1:] in ".?!:" else "."} {clip(o.body, 190)}' + (f' (When: {o.get("when")})' if o.get('when') else '') + (f' [{x}]' if len(o.body) > 190 or flags(o) else ''))
    return '\n'.join(out)


def beside(n, most=3):
    """What lies next to a lesson: one short step, by what they share. A relation somebody wrote down counts most, then the same evidence, the same step of the same way, the same tool."""
    near = {}; add = lambda o, k: o != n.id and near.__setitem__(o, near.get(o, 0) + k); L = {x.id: x for x in lessons()}; ev = {d for k, d in known(n) if k in ('eye', 'held', 'user') and '-' in d}; use = {u.split('@')[0] for u in n.many('uses')}
    for v in related(n): add(v, 3)
    for o in lessons():
        if n.id in related(o): add(o.id, 3)
        both = ev & {d for _, d in known(o)}
        if both: add(o.id, 2)
        both = use & {u.split('@')[0] for u in o.many('uses')}
        for u in both: add(o.id, 3 / max(2, sum(u in [x.split('@')[0] for x in q.many('uses')] for q in lessons())))
    for w in lessons():
        if w.name.startswith('path/'):
            for *_, on in steps(w):
                if n.id in on:
                    for o in on: add(o, .8)
    return [o for o, k in sorted(near.items(), key=lambda x: -x[1]) if k > .7 and o in L][:most]


undated = lambda id: re.sub(r'^\d{4}-\d\d-\d\d-', '', id)  # a record goes by its name without the date too


def unheard(q):
    """The words of a question that stand nowhere here: in no note, waiting and withdrawn ones too, no page, no tool. Then what comes back is near it at best, and may be no answer."""
    P = [f'{d}/{f}' for top in ('library', 'proposals') for d, _, F in os.walk(at(top)) for f in F if f.endswith('.md')]; all_ = '\n'.join([open(p, encoding='utf8').read() for p in P] + [read(p) for p in PAGES if os.path.exists(at(p))] + [f'{k} {c["doc"]}' for k, c in code().items()]).lower()
    return [w for w in dict.fromkeys(re.findall(r"[a-z][a-z'-]{2,}", q.lower())) if words(w) and re.sub(r"(?:'s|s|ed|ing|y)$", '', w) not in all_]


def called(notes, k):
    """The notes of that name: the whole one, or the one that has it without its date, if there is only one."""
    X = list(notes); return [n for n in X if n.id == k] or (W if len(W := [n for n in X if undated(n.id) == k]) == 1 else [])


def entity(name):
    """Everything about one name, or nothing if there is no such name."""
    out = []; k = name.strip().rstrip('()').strip('`')
    for n in lessons():
        if k in (n.id, n.name, f'{n.shelf}/{n.name}'): out.append(walk(n) if n.name.startswith('path/') else full(n))
    for n in called(records(), k):
            on = [x for x in lessons() if any(d == n.id for _, d in known(x))]; out.append(f'{n.id}  {n.claim}  {n.get("date")}\n{n.body}\n' + ('Lessons standing on it:\n' + '\n'.join('  ' + line(('lesson', x.name, '', '', '', '')) for x in on) if on else 'No lesson stands on it.') + f'\n{n.path}')
    for n in pieces():
        if n.id == k: rec = [r.id for r in records() if r.get('piece') == k]; out.append(f'{n.id}  {n.claim}\n' + '\n'.join(f'{a}: {v}' for a, vs in n.meta.items() if a not in ('about',) for v in vs) + ('\n' + n.body if n.body else '') + (f'\nWhat the user said: {", ".join(rec)}' if rec else ''))
    for n in called(notes('proposals'), k): out.append(f'{n.id}  {n.claim}  WAITING: nobody has checked it yet\n{n.body}\n{n.path}')
    for n in withdrawn():
        if n.id == k: out.append(f'WITHDRAWN: {n.claim}\n{n.body}\n{n.path}')
    if not out and re.search(r'\.(?:py|js|mjs)$', k) and os.path.exists(at(k)) and (o := outline(k)): return o
    if not out or '.' in k:
        for q in lookup(k)[:4]:
            c = code()[q]; on = [x for x in lessons() if q in [u.split('@')[0] for u in x.many('uses')]]; used = uses().get('()' + q.split('.')[-1], []); out.append(f"{c['at']}  {q}({c['sig']})\n{c['doc']}".strip() + (f'\nUsed in: {", ".join(used[:6])}{" ..." if len(used) > 6 else ""}' if used else '') + ('\nLessons:\n' + '\n'.join('  ' + line(('lesson', x.name, '', '', '', '')) for x in on) if on else ''))
    if k in uses() and not k.startswith('()'): out.append(f'{k}, a model, surface or sky. Used in: ' + ', '.join(uses()[k][:8]) + ''.join(f'\n  {line(("lesson", x.name, "", "", "", ""))}' for x in lessons() if k in x.body))
    return '\n\n'.join(out)


def outline(p):
    """A file of code without opening it: what it is, and every function in it, with its line and what it does."""
    T = sorted(tools_in(p), key=lambda x: int(x[1]['at'].split(':')[1])); return f'{p}  {files().get(p, "")}\n' + '\n'.join(f"{c['at'].split(':')[1]:>5}  {q.split('.', 1)[-1]}({clip(c['sig'], 70)})" + (f"  {clip(c['doc'], 120)}" if c['doc'] else '') for q, c in T) if len(T) > 1 else ''


def steps(n):
    """[(number, name, what to do, [its tools], [its lessons])] of one way of working (path/...)."""
    return [(int(i), name, re.sub(r'\s*\([a-z0-9, -]+\)$', '', t).strip(), re.findall(r'`([^`]+)`', t), [x.strip() for x in (re.search(r'\(([a-z0-9, -]+)\)$', t) or [0, ''])[1].split(',') if x.strip()]) for i, name, t in re.findall(r'(?m)^(\d+)\. \*\*(.+?)\.\*\*\s*(.*)$', n.body)]


def subjects(shelf=None):
    out = {}
    for n in lessons():
        if shelf and n.shelf != shelf: continue
        p = n.name.split('/'); out.setdefault(p[0], {}).setdefault(re.sub(r'^\d+-', '', p[1]) if len(p) > 2 else '', []).append(n)
    return out


def row(S): return ' | '.join(f'{s} {sum(map(len, g.values()))}' + (': ' + ' '.join(x for x in g if x) if any(g) else '') for s, g in S.items())


def map_(subject=None):
    if subject in SHELVES:
        what, on, tools = SHELVES[subject]; said = lambda t: clip((code().get(t) or {}).get('doc') or files().get(t) or re.sub(r'(?m)^#.*$|\s+', ' ', read(t)[:400] if os.path.exists(at(t)) else '').strip(), 95)
        return '\n'.join([f'{subject.upper()}: {what}' + (f'. Draws on: {", ".join(on)}' if on else ''), *(f'{s}: ' + ', '.join(n.id for L in g.values() for n in L) for s, g in subjects(subject).items()), *([f'pieces: {", ".join(p.id for p in pieces() if p.shelf == subject)}'] if any(p.shelf == subject for p in pieces()) else []), *(f'  {t}  {said(t)}' for t in tools)])
    S = subjects()
    if subject:
        if subject not in S: return f'no subject called {subject}. There are: ' + ', '.join(S)
        return '\n'.join((f'{g}: ' if g else '') + ', '.join(n.id + ('?' if standing(n) == 'a hunch' else '') + ('!' if flags(n) else '') for n in L) for g, L in S[subject].items()) + '\n(? a hunch, ! disputed or its tool has changed)'
    kinds = {}
    for r in records(): kinds[r.get('kind')] = kinds.get(r.get('kind'), 0) + 1
    own = {}
    for q, c in code().items(): own[c['at'].split('/')[0]] = own.get(c['at'].split('/')[0], 0) + 1
    out = [f'{s.upper():10}' + row(subjects(s)) + (' | PIECES ' + ' '.join(p.id for p in pieces() if p.shelf == s) if any(p.shelf == s for p in pieces()) else '') for s in SHELVES] + ['RECORDS  ' + ', '.join(f'{v} {k}' for k, v in sorted(kinds.items(), key=lambda x: -x[1])) + f' | {len(withdrawn())} lessons withdrawn', 'TOOLS  ' + ', '.join(f'{k} {v}' for k, v in own.items())]
    return '\n'.join(out + ['map SHELF or map SUBJECT for its lessons by name, guide SUBJECT for all of them, know WORDS or know NAME for one thing'])


def guide(subject):
    if subject in SHELVES: return '\n\n'.join(f'# {s}\n' + guide(f'{subject}/{s}') for s in subjects(subject))
    of, _, rest = subject.partition('/'); S = subjects(of if of in SHELVES else None); subject = rest if of in SHELVES else subject; sub, _, grp = subject.partition('/'); grp = re.sub(r'^\d+-', '', grp)
    if sub not in S or (grp and grp not in S[sub]): return map_(sub)
    return '\n'.join((f'\n## {g}\n' if g else '') + '\n'.join(f'- **{n.claim}{"" if n.claim[-1:] in ".?!:" else "."}** {n.body}' + (f' (When: {n.get("when")})' if n.get('when') else '') + f' [{"; ".join([standing(n)] + flags(n))}]' for n in L) for g, L in S[sub].items() if not grp or g == grp).strip()


# ---------------------------------------------------------------- is it sound?


def bases():
    """What others already have: where this work left the shared branch, the same branch on the server, and whatever is being pushed to (the door says)."""
    out = []
    for b in ('origin/main', '@{u}', 'origin/' + git('branch', '--show-current').strip(), *os.environ.get('LIBRARY_BASE', '').split()):
        m = git('merge-base', 'HEAD', b).strip()
        if m and m not in out: out.append(m)
    return out


SELF = re.compile(r"\b(I|I'm|I'd|I've|I'll|my|My|me|mine|myself)\b"); PRIVATE = re.compile(r'[\w.+-]+@(?!noreply|users\.noreply|anthropic)[\w-]+\.(?:com|net|org|edu|io)\b|\b(?:hf|ghp|gho|sk|xox[bp])[_-][A-Za-z0-9]{16,}')
plain = lambda s: re.sub(r'`[^`]*`|"[^"]*"|“[^”]*”|^>.*$', ' ', s, flags=re.M); last = lambda v: v.split('/')[-1]


def alike(claim, body, skip=()):
    """Lessons that already say something close, closest first."""
    a = set(words(claim)); w = set(words(claim + ' ' + body)); out = []
    for n in lessons():
        if n.id in skip: continue
        c = set(words(n.claim)); b = set(words(n.claim + ' ' + n.body)); s = max(len(a & c) / max(1, len(a | c)), 1.35 * len(w & b) / max(1, len(w | b)))
        if s > .42: out.append((s, n))
    return sorted(out, key=lambda x: -x[0])


def related(n): return {last(v) for k in ('narrows', 'beside', 'disputes') for v in n.many(k)}


def faults(n, more=()):
    """What is wrong with one lesson, or with one that wants to be. more: records waiting beside it."""
    out = []; say = out.append; R = {r.id: r for r in [*records(), *more]}; L = {x.id for x in lessons()}; tests = read('tools/check.mjs') if os.path.exists(at('tools/check.mjs')) else ''; txt = n.claim + '\n' + n.body
    way = named(n.get('for', n.path)).startswith('path/')  # (one that is still a proposal, too)
    if not n.get('claim'): say('has no claim')
    if not (on_shelf(n.path) or on_shelf(place(n.get('for')))): say(f'stands on no shelf: {WHICH}')
    if len(n.claim) > 110: say('its claim is longer than a line')
    if way:
        for x in [x for *_, on in steps(n) for x in on if x not in L]: say(f'names a lesson that is not there: {x}')
    if len(n.body) > (2600 if way else 900): say(f'is {len(n.body) // 4} tokens. One lesson, one point: split it, or put the story in a record')
    if not n.get('since'): say('does not say since when, and by whom')
    if not known(n): say('does not say how it is known')
    for k, d in known(n):
        if k not in ('eye', 'held', 'user', 'test', 'measured', 'source', 'noticed'): say(f'"{k}" is not a way of knowing')
        elif not d: say(f'says "{k}" without saying what')
        elif k in ('eye', 'held') and (d not in R or '> "' not in R[d].body): say(f'stands on "{d}", and there is no record of that name with the user\'s own words')
        elif k == 'test' and not os.path.exists(at(d)): say(f'names a test that is not there: {d}')
        elif k == 'test' and os.path.basename(d) not in tests and d != 'tools/check.mjs' and not (d.startswith('library/proofs/') and os.path.exists(at(d))):  # (gate again runs those)
             say(f'names a test the self-test never runs: {d}')
        elif k in ('user', 'source') and re.fullmatch(r'[a-z]+(-[a-z0-9]+)+', d) and d not in R: say(f'names a record that is not there: {d}')
        elif k == 'noticed' and ' by ' not in d: say('was noticed, but not by whom')
    for u in n.many('uses'):
        if u.partition('@')[0] not in code(): say(f'leans on {u.partition("@")[0]}, which does not exist')
    for k in ('narrows', 'beside', 'disputes', 'replaces'):
        for v in n.many(k):
            if last(v) not in L and k != 'replaces': say(f'{k} "{v}", which is not there')
    m = SELF.search(plain(txt))
    if m: say(f'speaks as one instance ("{m[0]}"). A lesson belongs to all of them')
    return out + untrue(txt, n.path)


LEDGER = 'proposals/LEDGER.tsv'


def ledger():
    """Every decision of the gate: [when, decision, entry, why, from, its session, decided in session, mark]"""
    return [(l.split('\t') + [''] * 8)[:8] for l in read(LEDGER).split('\n')[1:] if l.strip()] if os.path.exists(at(LEDGER)) else []


def past_the_gate():
    """[(file, why)] for what is new or changed in the library since there is a gate, and has no line in its ledger."""
    since = [x for x in git('log', '--diff-filter=A', '--format=%H', '--', LEDGER).split('\n') if x]; out = []
    if not since or not os.path.exists(at(LEDGER)): return [(LEDGER, 'the ledger is gone. It is the only record of what was let in and why: git checkout origin/main -- ' + LEDGER)] if since else []
    now_ = set(read(LEDGER).split('\n')); had = [l[1:] for l in (git('log', '-p', '-U0', '--format=', '--', LEDGER) + '\n' + git('diff', '-U0', 'HEAD', '--', LEDGER)).split('\n') if re.match(r'-\d{4}-\d\d-\d\d ', l)]  # every line that was ever taken away
    if any(l not in now_ for l in had): out.append((LEDGER, 'lines were taken out of the ledger, and it only grows'))
    key = lambda p: (p.split('/')[1], last(p)) if p.count('/') > 1 else p; ok = {(key(r[2]), r[7]) for r in ledger() if r[1] in ('in', 'begun')}; names = {p for p, _ in ok}; was = {key(p): p for p in git('ls-tree', '-r', '--name-only', since[-1], '--', LESSONS, RECORDS, PIECES).split('\n') if p}  # (by name: moving something to another shelf changes nothing about it)
    for l in git('diff', '--name-status', '--no-renames', since[-1], '--', LESSONS, RECORDS, PIECES).split('\n') + ['A\t' + f for f in git('ls-files', '--others', '--exclude-standard', '--', LESSONS, RECORDS, PIECES).split('\n') if f]:
        k, _, p = l.partition('\t')
        if k not in ('A', 'M') or not p.endswith('.md') or not os.path.exists(at(p)): continue
        if p.startswith(LESSONS):
            n = Note(p); mark = lambda n: hashlib.sha1('|'.join([n.get('claim'), n.get('when'), n.body]).encode()).hexdigest()[:10]
            if key(p) in was and (o := git('show', f'{since[-1]}:{was[key(p)]}')) and (m := re.match(r'---\n(.*?)\n---\n?(.*)', o, re.S)):
                h = dict(reversed([(x.partition(':')[0].strip(), x.partition(':')[2].strip()) for x in m[1].split('\n')])); 
                if (h.get('claim', ''), h.get('when', ''), m[2].strip()) == (n.get('claim'), n.get('when'), n.body): continue  # only a cue, a mark or a date
            if (key(p), mark(n)) not in ok: out.append((p, 'did not come through the gate as it is now: node studio.mjs learn, then gate'))
        elif key(p) not in was and key(p) not in names: out.append((p, 'did not come through the gate: node studio.mjs learn, then gate'))
    return out


def front_door():
    """Anyone may add tools to studio.mjs, but the words that lead to the library lead there and nowhere else."""
    if not os.path.exists(at('studio.mjs')): return []
    doors = [l for l in read('studio.mjs').split('\n') if re.search(r'\bcmd\b', l)]; out = []
    for word, prog in dict(know='library', map='library', guide='library', signal='spark', start='spark', learn='learn', keeper='learn', gate='gate').items():
        l = next((l for l in doors if re.search(rf"['\"`]{word}['\"`]", l)), '')
        if f"'tools/{prog}.py'" not in l or len(re.findall(r'\.(?:py|mjs|js|sh)\b', l)) > 1: out.append(f'no longer sends `{word}` to tools/{prog}.py and nowhere else. Only the user and the keepers change what leads to the library')
    return out


def check():
    """[(file, what is wrong)]"""
    bad = []; say = lambda p, why: bad.append((p, why)); ids = {}; P = {p.id for p in pieces()}
    for n in lessons():
        if n.id in ids: say(n.path, f'has the same name as {ids[n.id]}: two lessons, two names')
        ids[n.id] = n.path
        for why in faults(n): say(n.path, why)
        for q in stale(n): say(n.path, f'leans on {q}, which has changed. Does it still hold?')
        for s, o in alike(n.claim, n.body, skip={n.id}):
            if s > .62 and (o.get('since'), o.id) < (n.get('since'), n.id) and o.id not in related(n) and n.id not in related(o): say(n.path, f'says nearly what {o.name} says: keep one, or say how they differ (narrows, beside, disputes)')
    for s, (_, on, tools) in SHELVES.items():
        for t in tools:
            if t not in code() and not os.path.exists(at(t)): say('tools/library.py', f'the shelf {s} names a tool that is not there: {t}')
    for x in pieces():
        if not x.shelf: say(x.path, f'stands on no shelf: {WHICH}')
    for r in records():
        if not r.get('kind') or not r.get('date'): say(r.path, 'needs a kind and a date')
        if r.get('kind') == 'verdict' and '> "' not in r.body: say(r.path, 'is a verdict without the user\'s words')
        if r.get('piece') and r.get('piece') not in P: say(r.path, f'is about a piece that is not there: {r.get("piece")}')
    waiting = notes('proposals')
    for n in waiting:
        if not n.get('for') or not n.get('by'): say(n.path, 'is a proposal that does not say what for, or by whom (node studio.mjs learn writes them)')
        elif n.get('for').startswith(LESSONS):
            for why in faults(n, [w for w in waiting if w.get('kind') == 'verdict']): say(n.path, why)
        elif n.get('kind') == 'verdict' and '> "' not in n.body: say(n.path, 'is a verdict without the user\'s words')
    for p in {*GUIDES, *CEILING}:
        if os.path.exists(at(p)):
            text = read(p); size = len(text) // 4
            if size > CEILING.get(p, 9999): say(p, f'is {size} tokens, over its ceiling of {CEILING[p]}. What was learned belongs in the library, where it costs nothing until it is asked for')
            for why in untrue(text, p): say(p, why)
    for p, why in astray(): say(p, why)
    for why in front_door(): say('studio.mjs', why)
    for p, why in past_the_gate(): say(p, why)
    for folder in ('library', 'docs', 'proposals'):
        for d, _, files in os.walk(at(folder)):
            for f in files:
                p = folder + '/' + os.path.relpath(os.path.join(d, f), at(folder)); m = PRIVATE.search(read(p)) if f.endswith('.md') else None
                if m: say(p, 'holds something private: an address or a key')
    for old, new in (('VERDICTS', '`learn verdict`'), ('KNOWLEDGE', '`learn lesson`'), ('WORKFLOW', '`learn lesson`'), ('LOG', '`learn record NAME --kind session`'), ('BENCH', '`learn piece`')):
        if os.path.exists(at(f'docs/{old}.md')): say(f'docs/{old}.md', f'was replaced by library/ on 2026-12-28. Leave what is new in it with {new}, then delete it')
    # What happened is never rewritten, and what is known is changed a piece at a time. Rewriting a memory wholesale is how it goes bad.
    for b in bases():
        gone = 0
        for p in git('diff', '--name-only', '--no-renames', '--diff-filter=MDT', b, '--', 'library').split('\n'):
            if p.startswith(RECORDS) and not (os.path.exists(at(p)) and read(p).startswith(git('show', f'{b}:{p}').rstrip('\n'))): say(p, 'is a record, and what was there was changed. Records only grow: add below what is there')
            if p.startswith(LESSONS) and re.search(r'^-(?!--|uses:|confirmed:|asks:)', git('diff', '--no-renames', '-U0', b, '--', p), re.M): gone += 1
        if gone > 8 and not any(r.get('kind') == 'permission' and git('diff', '--name-only', '--diff-filter=A', b, '--', r.path) for r in records()): say(LESSONS, f'{gone} lessons rewritten or removed at once. Change a few at a time, or record the user\'s permission (kind: permission)')
    return list(dict.fromkeys(bad))


def state():
    """The lines of docs/PLAN.md, "Now": the one place that says how things stand. Every session is shown them."""
    m = re.search(r'(?ms)^## Now\n(.*?)(?=^## |\Z)', read('docs/PLAN.md')) if os.path.exists(at('docs/PLAN.md')) else None; return re.findall(r'(?m)^(?:[-*] |[ \t]+\S).*$', m[1]) if m else []


STATE = 700  # letters the lines under "Now" may take: every session pays for them
PAGES = tuple(dict.fromkeys(('CLAUDE.md', 'library/README.md', *GUIDES, 'library/KEEPERS.md')))  # the first that says a thing is its home


def astray():
    """[(file, what is wrong)]: a pointer that opens something else, a rule written out in two places, a list that has fallen behind its original. One home for each thing, and the others point to it."""
    out = []; said = {}; P = [p for p in PAGES if os.path.exists(at(p))]
    if len(lessons()) < 20: return out  # a corner of a library, set up for a test
    for p in [*P, *(n.path for n in lessons())]:
        for span in re.findall(r'`([^`\n]+)`', read(p)):
            m = re.match(r'(?:node )?(?:studio\.mjs )?(know|guide|map) ([a-z0-9][\w/-]*)$', span)
            if not m or m[2] in ('a-film-or-still',): continue
            if m[1] == 'know' and '-' in m[2] and not entity(m[2]): out.append((p, f'`{span}` opens nothing of that name'))
            s = m[2].partition('/')[2] if m[2].split('/')[0] in SHELVES else m[2]; sub, _, grp = s.partition('/'); S = subjects()
            if m[1] == 'guide' and s and (sub not in S or grp and re.sub(r'^\d+-', '', grp) not in S[sub]): out.append((p, f'`{span}`: there is no such subject'))
            if m[1] == 'map' and m[2] not in SHELVES and m[2] not in subjects(): out.append((p, f'`{span}`: there is no such shelf'))
    for p in P:
        W = re.findall(r"[a-z0-9']+", re.sub(r'(?s)```.*?```|"[^"\n]*"|\]\([^)]*\)', ' . ', read(p)).lower())
        for i in range(len(W) - 9):
            k = ' '.join(W[i:i + 10]); o = said.setdefault(k, p)
            if o != p: out.append((p, f'says word for word what {o} says: "{k} ...". One home, and a pointer to it')); break
    if not state() and os.path.exists(at('docs/PLAN.md')): out.append(('docs/PLAN.md', 'has no "## Now" with its lines: it is what every session is shown first'))
    if len('\n'.join(state())) > STATE: out.append(('docs/PLAN.md', f'"Now" is {len(chr(10).join(state()))} letters, {STATE} at most: every session is shown it'))
    if os.path.exists(at('.claude/settings.json')):
        have = re.findall(r'"Edit\(/([^)]*?)(?:/\*\*)?\)"', read('.claude/settings.json')); out += [('.claude/settings.json', f'does not ask before {g} is changed, and tools/lock.py guards it') for g in lock.GUARDED if not any(g == h or g.startswith(h + '/') for h in have)]
    return out


def untrue(text, where):
    """What a text says exists has to exist: links, files, tools, options, commands."""
    out = []; C = code(); help_ = read('studio.mjs') if os.path.exists(at('studio.mjs')) else ''
    for m in re.findall(r'\]\((?!http)([^)#\s]+)[^)]*\)', text):
        if not os.path.exists(at(os.path.dirname(where), m)): out.append(f'links to nothing: {m}')
    for span in re.findall(r'`([^`\n]+)`', text) + re.findall(r'^(?:python|node) .*$', text, re.M):
        for m in re.findall(r'(?<![\w/.-])((?:film|real|world|pixel|voice|ui|docs|tools|library)/[\w./-]+\.\w+)', span):
            if not os.path.exists(at(m)) and not re.search(r'NAME|/x\.py|hello', m): out.append(f'names a file that is not there: {m}')
        for fn, args in re.findall(r'film\.(\w+)\(([^()]*(?:\([^()]*\)[^()]*)*)\)', span):
            c = C.get('film.' + fn)
            if not c: out.append(f'film.{fn}() does not exist')
            elif c['args']: out += [f'film.{fn}() has no "{k}"' for k in re.findall(r'(\w+)=', re.sub(r'\([^()]*\)|\{[^{}]*\}', '', args)) if k not in c['args']]
        m = re.match(r'(?:node )?studio\.mjs (\w+)', span)
        if m and f"'{m[1]}'" not in help_: out.append(f'studio.mjs has no "{m[1]}"')
    return out


def main(a):
    if not a: sys.exit(__doc__)
    if a[0] in ('--check', 'check'):
        bad = check(); mine = [b for b in bad if not guarded(b[0])] if os.environ.get('LIBRARY_GUEST') else bad; print('\n'.join(f'{p}  {why}' for p, why in mine)); theirs = len(bad) - len(mine)
        if theirs: print(f'(and {theirs} things for a keeper to look at)')
        print(f'{len(mine)} things wrong' if mine else f'the memory is sound: {len(lessons())} lessons, {len(records())} records, {len(pieces())} pieces'); sys.exit(bool(mine))
    if a[0] == 'map': return print(map_(a[1] if len(a) > 1 else None))
    if a[0] == 'guide': return print(guide(a[1]) if len(a) > 1 else map_())
    a = a[1:] if a[0] == 'know' else a; q = ' '.join(a); by = {n.id: n for n in lessons()}
    if len(a) > 1 and all(last(x) in by for x in a): return print('\n\n'.join(walk(by[last(x)]) if by[last(x)].name.startswith('path/') else full(by[last(x)], short=True) for x in a))  # several opened at once
    if len(a) > 1 and all(last(x) in by or re.search('[-_]', x) and (called(records(), x) or called(notes('proposals'), x) or any(n.id == x for n in [*pieces(), *withdrawn()])) for x in a): return print('\n\n'.join(entity(last(x)) for x in a))  # other notes among them
    if len(a) == 1 or re.fullmatch(r'[\w./-]+\(?\)?', q):
        e = entity(q)
        if e:
            print(e); more = [] if '.' in q or not lookup(q) else [line(x) for _, x in find(q) if x[0] != 'tool' and x[1] not in e][:3]
            return print('See also:\n  ' + '\n  '.join(more)) if more else None
        if q in subjects() or q in SHELVES: return print(map_(q))
    hit = find(q)
    if not hit: return print('Nothing about that yet. If you find out, leave it: node studio.mjs learn')
    if (u := unheard(q)): print(f'Nobody here wrote: {", ".join(u)}. See whether what follows answers you all the same.')
    first = hit[0][1]; n = next((x for x in lessons() if first[0] == 'lesson' and x.name == first[1]), None); print(f'{n.name}  {n.claim}: ' + ' > '.join(x for _, x, *_ in steps(n)) if n and n.name.startswith('path/') else full(n, short=True) if n else line(first)); print('\n'.join(line(e) for _, e in hit[1:]))


def right_copy():
    """Read the version of the library that counts, with the programs it was made for."""
    if os.environ.get('LIBRARY_HOME') or os.environ.get('LIBRARY_ROOT'): return
    d, say = lock.home()
    if say: print(say, end='')
    if d != ROOT: sys.stdout.flush(); p = os.path.join(d, 'tools/library.py'); os.execve(sys.executable, [sys.executable, p, *sys.argv[1:]], {**os.environ, 'LIBRARY_HOME': d, 'LIBRARY_ROOT': ROOT})


if __name__ == '__main__':
    try:
        if sys.argv[1:2] not in (['--check'], ['check']): right_copy()
        main(sys.argv[1:]); sys.stdout.flush()
    except BrokenPipeError: os._exit(0)  # somebody only wanted the first lines
