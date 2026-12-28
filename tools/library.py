"""The studio's shared memory. Every lesson and every record is a small file of its own, so any number of instances can write at once.
There is no index to keep: the map is worked out from the files each time it is asked for, so it cannot go stale.

  know WORDS           the few things that answer, best first
  know NAME            one lesson, verdict, piece, tool or asset: what it says, what leans on it, where it is used
  map [SUBJECT]        what there is: the subjects, or one subject's lessons by name
  guide SUBJECT        every current lesson of a subject, in working order
  learn                write something down (prints how)
  start NAME           pull; who pushed what lately, what is next, what just happened
  know --check         is the memory sound?

Run as `node studio.mjs know ...`. What it is and why it is built this way: library/README.md. Standard library only."""
import ast, datetime, difflib, hashlib, math, os, re, subprocess, sys

ROOT = os.path.abspath(os.environ.get('LIBRARY_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LESSONS, RECORDS, PIECES, WITHDRAWN = ('library/' + d for d in ('lessons', 'records', 'pieces', 'withdrawn'))
KITS = ('film', 'real', 'world', 'pixel', 'voice', 'ui', 'tools')
GUIDES = ('README.md', '.claude/skills/claude-studio/SKILL.md', 'film/README.md', 'real/README.md', 'world/README.md', 'world/LOOKS.md', 'pixel/README.md', 'ui/README.md', 'library/README.md', 'docs/PLAN.md')
# What is read without being asked for has to be short. In tokens (characters / 4).
CEILING = {'CLAUDE.md': 750, '.claude/skills/claude-studio/SKILL.md': 900, 'README.md': 2500, 'library/README.md': 1700, 'docs/PLAN.md': 1500, 'real/README.md': 900, 'film/README.md': 1450, 'world/README.md': 1000, 'pixel/README.md': 1000, 'ui/README.md': 1100}
at = lambda *p: os.path.join(ROOT, *p)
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
    def name(self): return self.path[len(LESSONS) + 1:-3] if self.path.startswith(LESSONS + '/') else self.id
    @property
    def claim(self): return self.get('claim') or self.get('about') or re.sub(r'\s+', ' ', self.body[:110]) or self.id


def notes(folder):
    out = []
    for d, dirs, files in os.walk(at(folder)):
        dirs.sort(); out += [Note(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')) for f in sorted(files) if f.endswith('.md') and f != 'README.md']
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


def standing(n):
    K = known(n); kinds = {k for k, _ in K}
    if 'eye' in kinds: return 'the user saw the fault, ' + ('the cure held' if kinds & {'held', 'test', 'measured'} else 'the cure is not proven yet')  # the fault is theirs; what to do about it was some instance's idea
    for k, say in (('held', 'the user saw it work'), ('user', 'the user said so'), ('test', 'tested'), ('measured', 'measured'), ('source', 'documented')):
        if k in kinds: return say
    where, who = set(), set()
    for k, d in K:
        if k == 'noticed': a, _, b = d.partition(' by '); where |= {x.strip() for x in a.split(',') if x.strip()}; who |= {x.strip() for x in b.split(',') if x.strip()}
    return 'a hunch' if len(where) < 2 else 'held for two instances' if len(who) > 1 else 'held twice, for one instance'


def flags(n):
    out = []
    if n.meta.get('disputes'): out.append('DISPUTED by ' + ', '.join(n.many('disputes')))
    out += ['DISPUTED by ' + o.name for o in lessons() if n.id in [x.split('/')[-1] for x in o.many('disputes')]]
    out += [f'{u} HAS CHANGED since this was last confirmed' for u in stale(n)]
    return out


# ---------------------------------------------------------------- the tools themselves

@once
def code():
    """{qualified name: dict(at, sig, doc, print, args)} for every function in the kits. film.X is a method of the film kit; anything else is file.X."""
    out = {}
    for kit in KITS:
        for d, dirs, files in os.walk(at(kit)):
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'node_modules', 'assets')]
            for f in sorted(files):
                p = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
                if f.endswith('.py'):
                    try: T = ast.parse(read(p))
                    except SyntaxError: continue
                    def take(body, pre):
                        for c in body:
                            if isinstance(c, ast.ClassDef):
                                init = next((f for f in c.body if isinstance(f, ast.FunctionDef) and f.name == '__init__'), None); out[f[:-3] + '.' + c.name] = dict(at=f'{p}:{c.lineno}', sig=', '.join(x.arg for x in init.args.args[1:]) if init else '', doc=re.sub(r'\s+', ' ', ast.get_docstring(c) or ast.get_docstring(init or c) or ''), args=None, print=''); take(c.body, 'film.' if c.name == 'Film' else c.name.lower() + '.')
                            elif isinstance(c, ast.FunctionDef) and not c.name.startswith('__'):
                                doc = ast.get_docstring(c) or ''; a = c.args; bare = [s for s in c.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))]
                                names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs if x.arg != 'self']; dv = [None] * (len(a.args) - len(a.defaults)) + a.defaults; dflt = {x.arg: v for x, v in zip(a.args, dv) if v is not None}; dflt.update({x.arg: v for x, v in zip(a.kwonlyargs, a.kw_defaults) if v is not None})
                                sig = ', '.join(x + (f'={ast.unparse(dflt[x])}' if x in dflt else '') for x in names) + (', **' + a.kwarg.arg if a.kwarg else '')
                                q = pre + c.name; q = q if q not in out else f[:-3] + '.' + c.name; out[q] = dict(at=f'{p}:{c.lineno}', sig=sig, doc=re.sub(r'\s+', ' ', doc), args=None if a.kwarg else set(names), print=hashlib.sha1(('|'.join(names) + ''.join(ast.dump(s) for s in bare)).encode()).hexdigest()[:6])
                            elif isinstance(c, ast.Assign) and isinstance(c.targets[0], ast.Name) and c.targets[0].id.isupper() and len(c.targets[0].id) > 4 and c.targets[0].id not in ('CACHE', 'FILES'): q = pre + c.targets[0].id; out.setdefault(q, dict(at=f'{p}:{c.lineno}', sig='', doc='', args=None, print=hashlib.sha1(ast.dump(c.value).encode()).hexdigest()[:6]))
                    take(T.body, f[:-3] + '.')
                elif f.endswith(('.js', '.mjs')) and os.path.getsize(at(p)) < 3e5:
                    L = read(p).split('\n')
                    for i, l in enumerate(L):
                        m = re.match(r'\s*export (?:default )?(?:async )?(?:function\*?|const|let|class) (\w+)\s*(\([^)]*\))?', l) or re.match(r'\s*(?:P|W)\.(\w+) = (?:async )?(\([^)]*\)|\w+) =>', l)
                        if m: why = re.search(r'//\s*(.+)$|/\*+\s*(.+?)\*/', L[i - 1] if i and L[i - 1].strip().startswith(('//', '/*')) else l); q = ('P.' if re.match(r'\s*P\.', l) else 'W.' if re.match(r'\s*W\.', l) else f.rsplit('.', 1)[0] + '.') + m[1]; out.setdefault(q, dict(at=f'{p}:{i + 1}', sig=(m[2] or '').strip('()'), doc=(why[1] or why[2] or '') if why else '', args=None, print=''))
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
    for d in ('film/films', 'world/games', 'pixel/games'):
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
    out = [('lesson', n.name, n.claim, n.path, ' '.join(n.meta.get('asks', [])) + ' ' + n.name.replace('/', ' ').replace('-', ' '), n.body + ' ' + n.get('when')) for n in lessons()]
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
    if os.path.exists(at('studio.mjs')): out += [('command', l.strip().split('  ')[0], l.strip(), 'studio.mjs', '', l) for l in re.findall(r'^  \w.*$', read('studio.mjs').split('HELP = `')[-1].split('`;')[0], re.M)]
    return [(e, words(e[2].split('(')[0].split('.')[-1] + ' ' + e[2].partition('(')[2] if e[0] == 'tool' else e[2]), words(e[4]), words(e[5])) for e in out]  # a tool is found by its own name, not by the family it belongs to


WEIGHT = dict(lesson=1.35, record=.9, tool=1, guide=.7, piece=.8, file=.7, command=.9, withdrawn=.7)


def find(q, top=5):
    """Best first. What somebody said brings along the lessons that came of it."""
    Q, S = list(dict.fromkeys(words(q))), shelf(); N = len(S); df = {}
    for _, a, b, c in S:
        for w in set(a) | set(b) | set(c): df[w] = df.get(w, 0) + 1
    Q = list(dict.fromkeys(w if w in df else next(iter(difflib.get_close_matches(w, df, 1, .8)), w) for w in Q))  # a word nobody here has used is probably misspelt
    mean = [max(1, sum(len(x[k]) for x in S) / N) for k in (1, 2, 3)]; out = []
    for x in S:
        s = hit = 0
        for w in Q:
            tf = sum(f * x[k + 1].count(w) / (.45 + .55 * len(x[k + 1]) / mean[k]) if len(x[k + 1]) else 0 for k, f in enumerate((2.6, 2.2, 1)))
            if tf: s += math.log(1 + (N - df[w] + .5) / (df[w] + .5)) * tf * 2.2 / (tf + 1.2); hit += 1
        if s: out.append((s * WEIGHT[x[0][0]] * (.7 if x[0][0] == 'tool' and not x[0][5] else 1) * (.55 + .45 * hit / len(Q)), x[0]))
    own = {e[1]: s for s, e in out if e[0] == 'lesson'}; out = [(s * (1.7 if e[0] in ('piece', 'record') and e[1] in q.lower().split() else 1), e) for s, e in out]
    out.sort(key=lambda r: -r[0]); best, seen = [], set()
    for s, e in out[:top * 3]:
        if e[0] == 'record':  # what came of it answers the question; the record itself says why
            on = sorted((n.name for n in lessons() if any(k in ('eye', 'held', 'user') and d == e[1] for k, d in known(n)) and n.name not in seen), key=lambda n: -own.get(n, 0))[:2]
            for n in on: seen.add(n); best.append((s, next(y[0] for y in S if y[0][:2] == ('lesson', n))))
        if e[1] not in seen: seen.add(e[1]); best.append((s * .99, e))
    best.sort(key=lambda r: -r[0]); return best[:top]


# ---------------------------------------------------------------- showing

def clip(s, n): s = re.sub(r'\s+', ' ', s).strip(); return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' ...'


def line(e):
    sort, name, title, place, _, text = e
    if sort == 'lesson': n = next(x for x in lessons() if x.name == name); return f'{name}  {n.claim} [{"; ".join([standing(n)] + flags(n))}]'
    if sort == 'tool': return f'{place}  {clip(title, 110)}' + (f'  {clip(text, 110)}' if text else '')
    if sort == 'guide': return f'{place}  {clip(text, 170)}'
    if sort == 'file': return f'{place}' + (f'  {clip(text, 130)}' if text else '')
    if sort == 'command': return 'node studio.mjs ' + clip(title, 150)
    return f'{place}  {clip(title, 110)}'


def full(n, short=False):
    when = f'\nWhen: {n.get("when")}' if n.get('when') else ''; o = f'{n.name}  {n.claim} [{"; ".join([standing(n)] + flags(n))}]{when}\n{n.body}'
    if short: return o
    rel = [f'{k} {v}' for k in ('replaces', 'narrows', 'beside', 'disputes') for v in n.many(k)] + [f'{o_.name} {k} this' for o_ in lessons() for k in ('narrows', 'beside', 'disputes') if n.id in [x.split('/')[-1] for x in o_.many(k)]]
    return o + '\nKnown from: ' + '; '.join(n.meta.get('known', [])) + ('\nLeans on: ' + ', '.join(u.split('@')[0] + f" ({code()[u.split('@')[0]]['at']})" if u.split('@')[0] in code() else u for u in n.many('uses')) if n.meta.get('uses') else '') + ('\n' + '; '.join(rel) if rel else '') + f'\n{n.path}, since {n.get("since")}'


def entity(name):
    """Everything about one name, or nothing if there is no such name."""
    out = []; k = name.strip().rstrip('()').strip('`')
    for n in lessons():
        if k in (n.id, n.name): out.append(full(n))
    for n in records():
        if n.id == k:
            on = [x for x in lessons() if any(d == k for _, d in known(x))]; out.append(f'{n.id}  {n.claim}  {n.get("date")}\n{n.body}\n' + ('Lessons standing on it:\n' + '\n'.join('  ' + line(('lesson', x.name, '', '', '', '')) for x in on) if on else 'No lesson stands on it.') + f'\n{n.path}')
    for n in pieces():
        if n.id == k: rec = [r.id for r in records() if r.get('piece') == k]; out.append(f'{n.id}  {n.claim}\n' + '\n'.join(f'{a}: {v}' for a, vs in n.meta.items() if a not in ('about',) for v in vs) + ('\n' + n.body if n.body else '') + (f'\nWhat the user said: {", ".join(rec)}' if rec else ''))
    for n in withdrawn():
        if n.id == k: out.append(f'WITHDRAWN: {n.claim}\n{n.body}\n{n.path}')
    if not out or '.' in k:
        for q in lookup(k)[:4]:
            c = code()[q]; on = [x for x in lessons() if q in [u.split('@')[0] for u in x.many('uses')]]; used = uses().get('()' + q.split('.')[-1], []); out.append(f"{c['at']}  {q}({c['sig']})\n{c['doc']}".strip() + (f'\nUsed in: {", ".join(used[:6])}{" ..." if len(used) > 6 else ""}' if used else '') + ('\nLessons:\n' + '\n'.join('  ' + line(('lesson', x.name, '', '', '', '')) for x in on) if on else ''))
    if k in uses() and not k.startswith('()'): out.append(f'{k}, a model, surface or sky. Used in: ' + ', '.join(uses()[k][:8]) + ''.join(f'\n  {line(("lesson", x.name, "", "", "", ""))}' for x in lessons() if k in x.body))
    return '\n\n'.join(out)


def subjects():
    out = {}
    for n in lessons():
        p = n.name.split('/'); out.setdefault(p[0], {}).setdefault(re.sub(r'^\d+-', '', p[1]) if len(p) > 2 else '', []).append(n)
    return out


def map_(subject=None):
    S = subjects()
    if subject:
        if subject not in S: return f'no subject called {subject}. There are: ' + ', '.join(S)
        return '\n'.join((f'{g}: ' if g else '') + ', '.join(n.id + ('?' if standing(n) == 'a hunch' else '') + ('!' if flags(n) else '') for n in L) for g, L in S[subject].items()) + '\n(? a hunch, ! disputed or its tool has changed)'
    kinds = {}
    for r in records(): kinds[r.get('kind')] = kinds.get(r.get('kind'), 0) + 1
    own = {}
    for q, c in code().items(): own[c['at'].split('/')[0]] = own.get(c['at'].split('/')[0], 0) + 1
    out = ['LESSONS  ' + ' | '.join(f'{s} {sum(map(len, g.values()))}' + (': ' + ' '.join(x for x in g if x) if any(g) else '') for s, g in S.items()), 'RECORDS  ' + ', '.join(f'{v} {k}' for k, v in sorted(kinds.items(), key=lambda x: -x[1])) + f' | PIECES  {" ".join(p.id for p in pieces())} | {len(withdrawn())} lessons withdrawn', 'TOOLS  ' + ', '.join(f'{k} {v}' for k, v in own.items())]
    return '\n'.join(out + ['map SUBJECT for its lessons by name, guide SUBJECT for all of them, know WORDS or know NAME for one thing'])


def guide(subject):
    S = subjects(); sub, _, grp = subject.partition('/'); grp = re.sub(r'^\d+-', '', grp)
    if sub not in S or (grp and grp not in S[sub]): return map_(sub)
    return '\n'.join((f'\n## {g}\n' if g else '') + '\n'.join(f'- **{n.claim}{"" if n.claim[-1:] in ".?!:" else "."}** {n.body}' + (f' (When: {n.get("when")})' if n.get('when') else '') + f' [{"; ".join([standing(n)] + flags(n))}]' for n in L) for g, L in S[sub].items() if not grp or g == grp).strip()


# ---------------------------------------------------------------- is it sound?

def git(*a):
    r = subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True); return r.stdout if r.returncode == 0 else ''


def bases():
    """What others already have: where this work left the shared branch, the same branch on the server, and whatever is being pushed to (the hook says)."""
    out = []
    for b in ('origin/main', '@{u}', 'origin/' + git('branch', '--show-current').strip(), *os.environ.get('LIBRARY_BASE', '').split()):
        m = git('merge-base', 'HEAD', b).strip()
        if m and m not in out: out.append(m)
    return out


SELF = re.compile(r"\b(I|I'm|I'd|I've|I'll|my|My|me|mine|myself)\b"); PRIVATE = re.compile(r'[\w.+-]+@(?!noreply|users\.noreply|anthropic)[\w-]+\.(?:com|net|org|edu|io)\b|\b(?:hf|ghp|gho|sk|xox[bp])[_-][A-Za-z0-9]{16,}')
plain = lambda s: re.sub(r'`[^`]*`|"[^"]*"|“[^”]*”|^>.*$', ' ', s, flags=re.M)


def alike(claim, body, skip=()):
    """Lessons that already say something close, closest first."""
    a = set(words(claim)); w = set(words(claim + ' ' + body)); out = []
    for n in lessons():
        if n.id in skip: continue
        c = set(words(n.claim)); b = set(words(n.claim + ' ' + n.body)); s = max(len(a & c) / max(1, len(a | c)), 1.35 * len(w & b) / max(1, len(w | b)))
        if s > .42: out.append((s, n))
    return sorted(out, key=lambda x: -x[0])


def check():
    bad = []; say = lambda p, why: bad.append(f'{p}  {why}'); L, R = lessons(), {r.id: r for r in records()}; ids = {}; P = {p.id for p in pieces()}; tests = read('tools/check.mjs') if os.path.exists(at('tools/check.mjs')) else ''
    for n in L:
        if n.id in ids: say(n.path, f'has the same name as {ids[n.id]}: two lessons, two names')
        ids[n.id] = n.path; txt = n.claim + '\n' + n.body
        if not n.get('claim'): say(n.path, 'has no claim')
        if len(n.claim) > 110: say(n.path, 'its claim is longer than a line')
        if len(n.body) > 900: say(n.path, f'is {len(n.body) // 4} tokens. One lesson, one point: split it, or put the story in a record')
        if not n.get('since'): say(n.path, 'does not say since when, and by whom')
        K = known(n)
        if not K: say(n.path, 'does not say how it is known')
        for k, d in K:
            if k not in ('eye', 'held', 'user', 'test', 'measured', 'source', 'noticed'): say(n.path, f'"{k}" is not a way of knowing')
            elif not d: say(n.path, f'says "{k}" without saying what')
            elif k in ('eye', 'held') and (d not in R or '> "' not in R[d].body): say(n.path, f'stands on "{d}", and there is no record of that name with the user\'s own words')
            elif k == 'test' and not os.path.exists(at(d)): say(n.path, f'names a test that is not there: {d}')
            elif k == 'test' and os.path.basename(d) not in tests and d != 'tools/check.mjs': say(n.path, f'names a test the self-test never runs: {d}')
            elif k in ('user', 'source') and re.fullmatch(r'[a-z]+(-[a-z0-9]+)+', d) and d not in R: say(n.path, f'names a record that is not there: {d}')
            elif k == 'noticed' and ' by ' not in d: say(n.path, 'was noticed, but not by whom')
        for u in n.many('uses'):
            q = u.partition('@')[0]
            if q not in code(): say(n.path, f'leans on {q}, which does not exist')
        for q in stale(n): say(n.path, f'leans on {q}, which has changed. Still true? `learn confirm {n.id}`. Not any more? `learn withdraw {n.id}`')
        for k in ('narrows', 'beside', 'disputes'):
            for v in n.many(k):
                if v.split('/')[-1] not in {x.id for x in L}: say(n.path, f'{k} "{v}", which is not there')
        m = SELF.search(plain(txt))
        if m: say(n.path, f'speaks as one instance ("{m[0]}"). A lesson belongs to all of them')
        rel = {v.split('/')[-1] for k in ('narrows', 'beside', 'disputes') for v in n.many(k)}
        for s, o in alike(n.claim, n.body, skip={n.id}):
            if s > .62 and (o.get('since'), o.id) < (n.get('since'), n.id) and o.id not in rel and n.id not in {v.split('/')[-1] for k in ('narrows', 'beside', 'disputes') for v in o.many(k)}: say(n.path, f'says nearly what {o.name} says: keep one, or say how they differ (narrows, beside, disputes)')
        for problem in untrue(txt, n.path): say(n.path, problem)
    for r in records():
        if not r.get('kind') or not r.get('date'): say(r.path, 'needs a kind and a date')
        if r.get('kind') == 'verdict' and '> "' not in r.body: say(r.path, 'is a verdict without the user\'s words')
        if r.get('piece') and r.get('piece') not in P: say(r.path, f'is about a piece that is not there: {r.get("piece")}')
    for p, top in CEILING.items():
        if os.path.exists(at(p)):
            size = len(read(p)) // 4
            if size > top: say(p, f'is {size} tokens, over its ceiling of {top}. What was learned belongs in the library, where it costs nothing until it is asked for')
            for problem in untrue(read(p), p): say(p, problem)
    for folder in ('library', 'docs'):
        for d, _, files in os.walk(at(folder)):
            for f in files:
                p = os.path.relpath(os.path.join(d, f), ROOT); m = PRIVATE.search(read(p)) if f.endswith('.md') else None
                if m: say(p, 'holds something private: an address or a key')
    for old, new in (('VERDICTS', '`learn verdict`'), ('KNOWLEDGE', '`learn lesson`'), ('WORKFLOW', '`learn lesson`'), ('LOG', '`learn record NAME --kind session`'), ('BENCH', '`learn piece`')):
        if os.path.exists(at(f'docs/{old}.md')): say(f'docs/{old}.md', f'was replaced by library/ on 2026-12-28. Move what is new in it with {new}, then delete it')
    # What happened is never rewritten, and what is known is changed a piece at a time. Rewriting a memory wholesale is how it goes bad.
    for b in bases():
        gone = 0
        for l in git('diff', '--numstat', '--no-renames', b, '--', 'library').split('\n'):
            f = l.split('\t')
            if len(f) == 3 and f[1].isdigit() and int(f[1]):
                if f[2].startswith(RECORDS): say(f[2], 'is a record, and some of it was changed or taken away. Records only grow: add below what is there')
                if f[2].startswith(LESSONS) and re.search(r'^-(?!--|uses:|confirmed:|asks:)', git('diff', '--no-renames', '-U0', b, '--', f[2]), re.M): gone += 1
        if gone > 8 and not any(r.get('kind') == 'permission' and git('diff', '--name-only', '--diff-filter=A', b, '--', r.path) for r in records()): say(LESSONS, f'{gone} lessons rewritten or removed at once. Change a few at a time, or record the user\'s permission (kind: permission)')
    bad = list(dict.fromkeys(bad))
    return bad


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


# ---------------------------------------------------------------- writing

HOW = '''learn verdict NAME --piece PIECE --by YOU            the user's own words ("> " before each quote), then what it turned out to be. On stdin
learn record NAME --kind trial|session|reading|permission --by YOU     anything else that happened. On stdin. Records are never edited, only added to
learn lesson SUBJECT/NAME --claim "One line, as an instruction" --known "eye VERDICT" --by YOU     the point, on stdin (or --text)
      "eye" is a fault they saw. "held VERDICT" is something they saw work; add it to an "eye" once it was shown again and the fault was gone
      --known also: "user RECORD" (they said so), "test FILE", "measured WHAT AGAINST WHAT", "source WHERE", "noticed PIECE by YOU"; give it more than once if you can
      --uses film.sky,film.window   tools it leans on: if they change, it is questioned      --asks "words people would use"      --when "only if ..."
      --replaces NAME | --narrows NAME | --beside NAME | --disputes NAME   needed when something close is already there
learn confirm NAME --by YOU         a tool it leans on changed, and it still holds: you tried
learn withdraw NAME --because "..." --by YOU      it was wrong. It moves to library/withdrawn with the reason, and you get the list of what leaned on it
learn piece NAME --by YOU about=... files=... tokens=... speed=... size=... weak="what you expect them to find"      before you show it'''


def learn(a):
    if not a: return print(HOW)
    what, a = a[0], a[1:]; opt = {}; pos = []; i = 0
    while i < len(a):
        if a[i].startswith('--'): opt.setdefault(a[i][2:], []).append(a[i + 1] if i + 1 < len(a) else ''); i += 2
        else: pos.append(a[i]); i += 1
    o = lambda k, d='': opt.get(k, [d])[0]; who = at(git('rev-parse', '--git-path', 'studio-name').strip() or '.git/studio-name'); by = o('by') or (open(who).read().strip() if os.path.exists(who) else ''); name = pos[0] if pos else ''
    if not name or not by: sys.exit('it needs a name, and who you are (--by, or `start` first)\n\n' + HOW)
    text = lambda: (o('text') or ('' if sys.stdin.isatty() else sys.stdin.read())).strip()
    def put(path, head, body):
        if os.path.exists(at(path)): sys.exit(f'{path} is already there')
        os.makedirs(os.path.dirname(at(path)), exist_ok=True); open(at(path), 'w', encoding='utf-8').write('---\n' + '\n'.join(f'{k}: {v}' for k, v in head if v) + '\n---\n' + body + '\n'); print(path)
    if what in ('verdict', 'record'):
        body = text(); kind = 'verdict' if what == 'verdict' else o('kind')
        if not body or not kind: sys.exit('a record needs a kind and its text')
        if kind == 'verdict' and '> "' not in body: sys.exit('a verdict starts with the user\'s own words, each quote on a line of its own: > "..."')
        put(f'{RECORDS}/{(o("date") or today())[:10]}-{name}.md' if kind in ('session', 'trial', 'raw') else f'{RECORDS}/{name}.md', [('kind', kind), ('date', o('date') or now()), ('by', by), ('piece', o('piece')), ('about', o('about')), ('asks', o('asks'))], body)
    elif what == 'lesson':
        body = text(); claim = o('claim'); rel = {k: o(k) for k in ('replaces', 'narrows', 'beside', 'disputes') if o(k)}; short = {v.strip().split('/')[-1] for x in rel.values() for v in x.split(',')}
        if not claim or not opt.get('known'): sys.exit('a lesson needs --claim and --known\n\n' + HOW)
        near = [n for _, n in alike(claim, body) if n.id not in short][:3]
        if near: sys.exit('something close is already there. Read it, then say how yours stands to it (--replaces, --narrows, --beside, --disputes), or leave it:\n\n' + '\n\n'.join(full(n) for n in near))
        C = code(); U = []
        for u in [x.strip() for v in opt.get('uses', []) for x in v.split(',') if x.strip()]:
            q = lookup(u)
            if len(q) != 1: sys.exit(f'{u}: ' + ('no such tool' if not q else 'which one? ' + ', '.join(q)))
            U.append(q[0] + ('@' + C[q[0]]['print'] if C[q[0]]['print'] else ''))
        for r in [x.strip().split('/')[-1] for x in rel.get('replaces', '').split(',') if x.strip()]: take_out(r, f'Replaced by {name}.', by)
        put(f'{LESSONS}/{name}.md', [('claim', claim), ('when', o('when')), *[('known', k) for k in opt['known']], ('uses', ', '.join(U)), ('asks', o('asks')), *rel.items(), ('since', f'{today()} {by}')], body)
    elif what == 'confirm':
        n = next((x for x in lessons() if name in (x.id, x.name)), None) or sys.exit('no such lesson'); s = read(n.path); C = code()
        s = re.sub(r'^uses: .*$', 'uses: ' + ', '.join(u.split('@')[0] + ('@' + C[u.split('@')[0]]['print'] if C.get(u.split('@')[0], {}).get('print') else '') for u in n.many('uses')), s, flags=re.M); s = re.sub(r'^confirmed: .*\n', '', s, flags=re.M); s = s.replace('\n---\n', f'\nconfirmed: {today()} {by}\n---\n', 1); open(at(n.path), 'w', encoding='utf-8').write(s); print('confirmed', n.path)
    elif what == 'withdraw': take_out(name, o('because') or sys.exit('say why: --because'), by)
    elif what == 'piece':
        kv = [(p.partition('=')[0], p.partition('=')[2]) for p in pos[1:]]; path = f'{PIECES}/{name}.md'
        if os.path.exists(at(path)): s = read(path); s = s.replace('\n---\n', ''.join(f'\n{k}: {v}' for k, v in kv) + '\n---\n', 1); open(at(path), 'w', encoding='utf-8').write(s); print('added to', path)
        else: put(path, [('made', f'{today()} {by}'), *kv], text() if not sys.stdin.isatty() else '')
    else: sys.exit(HOW)


def take_out(name, why, by):
    n = next((x for x in lessons() if name.split('/')[-1] == x.id), None) or sys.exit(f'no lesson called {name}'); path = f'{WITHDRAWN}/{n.id}.md'; os.makedirs(at(WITHDRAWN), exist_ok=True); s = read(n.path)
    open(at(path), 'w', encoding='utf-8').write(s.replace('\n---\n', f'\nwithdrawn: {today()} {by}\n---\nWhy it was withdrawn: {why}\n\n', 1)); os.remove(at(n.path)); print(f'{n.path} -> {path}')
    lean = [f'{p}:{i}  {clip(l, 120)}' for p, i, l in mentions(n.id) if p != path]; print('These lean on it. Look at each one:\n  ' + '\n  '.join(lean) if lean else 'Nothing else mentions it.')


def mentions(id):
    for r, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('node_modules', '.cache', '.git', 'build', '__pycache__')]
        for f in files:
            if f.endswith(('.md', '.py', '.mjs', '.js')) and os.path.getsize(os.path.join(r, f)) < 3e5:
                p = os.path.relpath(os.path.join(r, f), ROOT).replace(os.sep, '/')
                for i, l in enumerate(read(p).split('\n'), 1):
                    if re.search(r'(?<![\w-])' + re.escape(id) + r'(?![\w-])', l): yield p, i, l.strip()


def start(name):
    if not re.fullmatch(r'[a-z][a-z0-9-]{1,20}', name): sys.exit('pick a short name for yourself in small letters, one that nobody else at work has, like "camera"')
    git('config', 'core.hooksPath', 'tools/hooks'); git('fetch', '-q', 'origin'); git('fetch', '-q', 'origin', '+main:refs/remotes/origin/main'); clean = not git('status', '--porcelain', '-uno').strip()
    if clean: git('merge', '-q', '--ff-only', '@{u}')
    open(at(git('rev-parse', '--git-path', 'studio-name').strip() or '.git/studio-name'), 'w').write(name); _memo.clear(); behind = git('rev-list', '--count', 'HEAD..origin/main').strip()
    print(f'You are "{name}"' + (f'. The shared branch has {behind} changes that are not here: git merge origin/main' if behind not in ('', '0') else ', up to date'))
    new = git('log', 'origin/main', '--since=3.days', '--no-merges', '--format=%ar: %s').strip().split('\n'); print('Pushed lately (somebody may still be on it):\n  ' + '\n  '.join(clip(l, 110) for l in new[:5]) if new[0] else 'Nothing pushed in the last three days.' if git('rev-parse', '-q', '--verify', 'origin/main') else 'The shared branch could not be reached: what others pushed is unknown.')
    if os.path.exists(at('docs/PLAN.md')): print('Next: ' + ' / '.join(clip(re.sub(r'\*\*', '', m), 200) for m in re.findall(r'^1\. (.*)$', read('docs/PLAN.md'), re.M)[:1]) + ' (docs/PLAN.md)')
    for r in sorted((r for r in records() if r.get('kind') == 'session'), key=lambda r: (r.get('date'), r.id))[-2:]: print(f'{r.get("date")} {r.get("by")}: {clip(r.body, 280)}')
    bad = check(); print('The memory is sound.' if not bad else f'The memory has {len(bad)} faults: node studio.mjs know --check')


def main(a):
    if not a: sys.exit(__doc__)
    if a[0] in ('--check', 'check'):
        bad = check(); print('\n'.join(bad + [f'{len(bad)} things wrong with the memory']) if bad else f'the memory is sound: {len(lessons())} lessons, {len(records())} records, {len(pieces())} pieces'); sys.exit(bool(bad))
    if a[0] == 'map': return print(map_(a[1] if len(a) > 1 else None))
    if a[0] == 'guide': return print(guide(a[1]) if len(a) > 1 else map_())
    if a[0] == 'learn': return learn(a[1:])
    if a[0] == 'start': return start(a[1] if len(a) > 1 else '')
    a = a[1:] if a[0] == 'know' else a; q = ' '.join(a)
    if len(a) == 1 or re.fullmatch(r'[\w./-]+\(?\)?', q):
        e = entity(q)
        if e:
            print(e); more = [] if '.' in q or not lookup(q) else [line(x) for _, x in find(q) if x[0] != 'tool' and x[1] not in e][:3]
            return print('See also:\n  ' + '\n  '.join(more)) if more else None
        if q in subjects(): return print(map_(q))
    hit = find(q)
    if not hit: return print('Nothing about that yet. If you find out, leave it here: node studio.mjs learn')
    first = hit[0][1]; n = next((x for x in lessons() if first[0] == 'lesson' and x.name == first[1]), None); print(full(n, short=True) if n else line(first)); print('\n'.join(line(e) for _, e in hit[1:]))


if __name__ == '__main__':
    try: main(sys.argv[1:]); sys.stdout.flush()
    except BrokenPipeError: os._exit(0)  # somebody only wanted the first lines
