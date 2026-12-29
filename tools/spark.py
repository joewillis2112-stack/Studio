"""What lights up, and when. The library speaks first, in a few names, at the moment something in it matters, and is quiet otherwise.

  a request comes in      the way to make that kind of thing, what in it touches a lesson, and what nobody here knows yet
  a step is reached       the first time one of its tools is used: the lessons of that step
  something is written    what looks like a known mistake, and the lessons tied to the tools it uses
  something comes back    a known message, and what it means

Names say what they claim. Whoever reads them picks, and opens what fits with `know NAME NAME`; each one opened names what lies beside it. That is the cascade: request, way, step, lesson, the evidence under it.
A lesson lights up once a session. Claude Code runs this by itself (.claude/settings.json); by hand: node studio.mjs signal "the request".
Why it works this way: read-speak-when-it-matters, read-right-words-wrong-moment, read-cues-names-contents."""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L

# How far a lesson has to stand above its neighbours to light up: alone, or together with another from the same corner of the library. Loudness doesn't tell a cue from chatter, standing out does.
# Measured 2026-12-29: the right lesson lit in 74% of 209 situations told by strangers, and something lit in 10% of 87 sentences of plain chat.
ALONE, TOGETHER = 14, 10
RULE = 'It proposes; what is in front of you decides.'


# ---------------------------------------------------------------- what a session has seen

class Seen:
    """What has lit up in this session, so nothing repeats itself. Kept beside git's own files, never in the repo."""
    def __init__(self, session):
        self.path = os.path.join(L.ROOT, L.git('rev-parse', '--git-path', 'studio-signals').strip() or '.git/studio-signals', re.sub(r'\W', '', session or 'by-hand')[:40] + '.json')
        try: self.d = json.load(open(self.path))
        except (OSError, ValueError): self.d = {}
        self.names, self.steps = self.d.setdefault('names', []), self.d.setdefault('steps', [])
    def new(self, names): return [n for n in dict.fromkeys(names) if n not in self.names]
    def add(self, names): self.names += self.new(names)
    def save(self):
        try: os.makedirs(os.path.dirname(self.path), exist_ok=True); json.dump(self.d, open(self.path, 'w'))
        except OSError: pass


by_id = L.once(lambda: {n.id: n for n in L.lessons()})
ways = L.once(lambda: [n for n in L.lessons() if n.name.startswith('path/')])
SELFTALK = ('path/', 'library/')  # a way is named on its own line; how the library works is of no use to somebody making a film


def says(n):
    """A name, and its claim where the name doesn't already say it."""
    extra = [w for w in L.words(n.claim) if w not in L.words(n.id)]; return n.id + (f': {n.claim}' if len(extra) > 1 else '')


# ---------------------------------------------------------------- catches: the shape of a known mistake

@L.once
def catches():
    """[(lesson, where, [must be there], [must not be])] from the `catches:` lines, such as: film /sharpen=/ with /film.photo/ without /ds/"""
    out = []
    for n in L.lessons():
        for c in n.meta.get('catches', []):
            where, _, rest = c.partition(' '); parts = re.split(r'(?:^|(?<=/)\s)(with |without )?(?=/)', rest); need, no, kind = [], [], ''
            for p in parts:
                if p in ('with ', 'without '): kind = p
                elif p and p.strip().startswith('/'): (no if kind == 'without ' else need).append(re.compile(p.strip()[1:-1])); kind = ''
            out.append((n, where, need, no))
    return out


def caught(where, text): return [(n, m[0]) for n, w, need, no in catches() if w == where and (m := need[0].search(text)) and all(r.search(text) for r in need[1:]) and not any(r.search(text) for r in no)]


# ---------------------------------------------------------------- a request comes in

def sentences(text):
    """What a message says, one thing at a time: its sentences, and the halves of the ones with a "but" in them."""
    out = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', text) if len(s.split()) > 2][:24]; return out + [h.strip() for s in out for h in re.split(r'(?<=\w),? but ', s) if ' but ' in s and len(h.split()) > 2][:12]


ASKING = re.compile(r"\b(?:(?:make|create|build|write|generate|render|draw|animate|film|photograph|give|show|get|do|try)(?: me| us| it| a| an| the| one| some| something| another|\b(?= \w+ (?:of|in|on|with|that)))|design|have it be|go ahead (?:on|with)|i(?:'d| would)? (?:want|like|need) (?:a|an|some|to see|it to)|let'?s (?:make|do|build|try)|can (?:you|we) (?:make|do|build|create|render|draw|get)|could you (?:make|do|build|create|render|draw))\b", re.I)
GAMES = re.compile(r'\bgames?\b', re.I)


def called(text):
    """The ways of working this calls for. A thing has to be asked for, not only mentioned; a complaint has to sound like one twice, or touch something."""
    out = []
    for w in ways():
        call = re.compile(r'(?i)\b(?:' + w.get('calls').strip('/') + r')\b') if w.get('calls') else None
        if not call: continue
        if w.id == 'from-a-complaint-to-a-cure': n = len({m.lower() for m in call.findall(text)}); n and out.append((n, w)); continue
        short = len(text.split()) < 40
        for x in [text] if short else sentences(text):
            m = call.search(x)
            if m and (w.id == 'before-you-leave' or ASKING.search(x) or re.search(r"(?i)\b(?:an?|some|one|two|three|ten|\d+)\s+(?:[\w'’-]+,?\s+){0,7}?$", x[:m.start()])): out.append((9, w)); break
    if not any(w.name.startswith('path/a-') for _, w in out) and any(GAMES.search(x) and re.search(r'(?i)\b(?:make|create|build|design|want|do|go ahead)\b', x) for x in sentences(text)): out += [(9, w) for w in ways() if w.id in ('a-2-bit-game', 'a-3d-game')]
    return out


PLAIN = set('second seconds minute minutes hour hours picture image photo video film game screen thing things place way style kind look looks lot bunch couple few new next last first same other another whole real normal quality level good better best nice cool simple small big long short high low'.split())


@L.once
def heard(): return {w for e, a, b, c in L.shelf() if e[0] in ('lesson', 'piece', 'tool') or e[1].endswith(('-1', '-2', '-3', '-4')) for w in (*a, *b, *c)}


THINGS = 'lighthouse train cake dog tree boat castle kitchen storm river robot bicycle dragon noodle guitar mountain window rain market whale'; NOTIONS = 'importance possibility effective topic desire success entire optimal productive reason opinion quality idea matter issue effort purpose amount kind direction'


@L.once
def scale():
    """Two directions in the space of meanings: towards things one could film, and towards notions."""
    return [[sum(x) / 20 for x in zip(*(L.meaning.meaning(w) for w in ws.split()))] for ws in (THINGS, NOTIONS)] if L.meaning.load() else None


def thing(w): m = L.meaning.meaning(w); return bool(m) and scale() is not None and L.meaning.near(m, scale()[0]) - L.meaning.near(m, scale()[1]) > -.03 and not re.search(r'(?:ful|ous|ive|less|[ai]ble|ic|ish|ing|ed|ly|ity|ness|ment|tion)$', w)


def unknown(text):
    """The things asked for that nobody here has ever dealt with."""
    out = []; text = ' . '.join(x for x in sentences(text) or [text] if ASKING.search(x) or re.match(r'(?i)\W*(?:an? |some |one |\d+ )', x))
    for m in re.finditer(r"(?i)\b(?:an?|the|of|in|on|with|about|near|under|inside|through|and)\s+((?:[a-z'-]+\s*){1,3})", text):
        for w in re.findall(r"[a-z][a-z'-]{3,}", m[1].lower()):
            if w not in PLAIN and w not in L.STOP and L.words(w) and not set(L.words(w)) & heard() and thing(w): out.append(w)
    return list(dict.fromkeys(out))[:5]


def touched(text):
    """[(how clearly, lesson)] that something in the text touches, each sentence for itself."""
    out = {}; corner = lambda n: n.rsplit('/', 1)[0]
    for s in sentences(text) or [text]:
        R = [(k, e[1]) for k, e in L.find(s, 40) if e[0] == 'lesson' and not e[1].startswith(SELFTALK)]; rest = [k for k, _ in R[5:15]] or [0]; floor = sum(rest) / len(rest); R = [(k - floor, n) for k, n in R[:5]]
        for k, n in R:
            if k > ALONE or k > TOGETHER and any(m != n and j > TOGETHER and corner(m) == corner(n) for j, m in R): out[n] = max(k, out.get(n, 0))
    return sorted(((k, by_id()[L.last(n)]) for n, k in out.items()), key=lambda x: -x[0])


def route(w): return f'{w.claim}, with what matters at each step: `node studio.mjs know {w.name}` (once, before starting; {max(1, round(len(L.walk(w)) / 4000))},000 tokens at most). ' + ' > '.join(name for _, name, *_ in L.steps(w))


def request(text, seen):
    """What a message from the user lights up, in a few lines, or nothing."""
    if text.lstrip().startswith(('<', '/', '[Request')): return ''
    lit = touched(text); W = called(text); wrong = [w for n, w in W if w.id == 'from-a-complaint-to-a-cure' and (n > 1 or lit)]; make = [w for n, w in W if w.id != 'from-a-complaint-to-a-cure'][:2]
    if wrong and any(k > 20 for k, _ in lit): make = []
    if not make and not wrong and re.match(r'(?i)\W*an? ', text) and any(n.name.startswith('photograph/') for _, n in lit): make = [by_id()['a-picture-that-passes-for-a-photograph']]  # a thing described, and nothing said about what kind
    out = [route(w) for w in [*make, *wrong[:1]] if w.id not in seen.names]; seen.add([w.id for w in [*make, *wrong[:1]]])
    if make: seen.d['way'] = make[0].id
    new = [n for _, n in lit if n.id not in seen.names][:5]; seen.add([n.id for n in new]); out += [says(n) for n in new]
    if make and (u := unknown(text)): out.append(f'Nobody here has dealt with: {", ".join(u)}. Look at real ones first, and leave what you find out.')
    return '\n'.join(out)


# ---------------------------------------------------------------- a step is reached, something is written, something comes back

def reached(text, seen, way=None):
    """The lessons of every step whose tool shows up here for the first time in this session."""
    out = []; W = [by_id()[way]] if way in by_id() else [by_id()[seen.d['way']]] if seen.d.get('way') in by_id() else []
    for w in W:
        for i, name, _, tools, on in L.steps(w):
            key = f'{w.id}:{i}'
            if key not in seen.steps and any(t in text if not re.fullmatch(r'[\w.]+', t) else re.search(r'(?<![\w.])' + re.escape(t) + r'(?!\w)', text) for t in tools): seen.steps.append(key); out.append((name, seen.new(on)))
    return out


def kind(path):
    if re.search(r'(?:^|/)film/films/[^/]+\.py$|(?:^|/)(?:world/games/[^/]+/(?:place|pictures_land)|pixel/games/[^/]+/pictures)\.py$', path): return 'film'
    return 'css' if path.endswith(('.css', '.html')) else 'js' if path.endswith(('.js', '.mjs')) else None


def leans(text):
    """Lessons that lean on a tool used here, the ones that lean on several first."""
    used = {'film.' + t for t in re.findall(r'\bfilm\.(\w+)\(', text)}; return [n for k, n in sorted(((sum(u.split('@')[0] in used for u in n.many('uses')), n) for n in L.lessons()), key=lambda x: -x[0]) if k]


def mistake(n, shape, path, seen):
    """Said once for each file, whether or not the lesson has been read: knowing isn't using."""
    key = f'{n.id}@{path}'
    if key in seen.d.setdefault('caught', []): return []
    seen.d['caught'].append(key); seen.add([n.id]); return [f'`{L.clip(shape, 50)}`' + (f' in {os.path.basename(path)} has the shape of a mistake made here before' if path else '') + f'. {n.claim}. {L.clip(n.body, 240)} ({n.id}' + ('. Either it is meant here, or it wants changing)' if path else ')')]


def written(path, text, seen):
    k = kind(path); out = []
    if not k: return ''
    seen.d['way'] = seen.d.get('way') or ('a-3d-game' if '/world/' in '/' + path else 'a-2-bit-game' if '/pixel/' in '/' + path else 'a-picture-that-passes-for-a-photograph' if 'film.photo(' in text else 'a-film-or-still')
    for w in ({'js', 'css'} if path.endswith('.html') else {k}):
        for n, shape in caught(w, text): out += mistake(n, shape, path, seen)
    steps = reached(text, seen); names = seen.new([n.id for n in leans(text)][:3] + [x for _, on in steps for x in on])[:5]; seen.add(names); return '\n'.join(out + ([', '.join(names)] if names else []))


def typed(command, output, seen):
    """A command and what came back."""
    out = []; seen.add([L.last(n) for n in re.findall(r'(?m)^([a-z]+/[\w/-]+)  \S.* \[', output) if L.last(n) in by_id()])  # opened, not only named
    m = re.search(r'\b(?:path/)?(a-(?:picture-that-passes-for-a-photograph|film-or-still|3d-game|2-bit-game|screen|voice))\b', command)
    if m and 'know' in command: seen.d['way'] = m[1]
    for w, text in (('command', command), ('output', output[-6000:])):
        for n, shape in caught(w, text): out += mistake(n, shape, '', seen)
    if re.search(r'studio\.mjs|/(?:film|real|world|pixel|voice|ui)/', command):
        for name, on in reached(command, seen): names = on[:4]; seen.add(names); names and out.append(f'{name}: ' + ', '.join(names))
    return '\n'.join(out)


# ---------------------------------------------------------------- the first minute

def first(seen, source='startup'):
    """What an instance is told when it opens its eyes here."""
    L.git('config', 'core.hooksPath', 'tools/hooks'); L.git('fetch', '-q', 'origin', '+main:refs/remotes/origin/main'); away = L.git('rev-list', '--count', 'HEAD..origin/main').strip(); new = [l for l in L.git('log', 'origin/main', '--since=3.days', '--no-merges', '--format=%ar: %s').strip().split('\n') if l][:4]; out = []
    out.append('This is Claude\'s studio, and you are one of several instances who work in it.' + (f' {away} changes on main are not in this copy yet (git merge origin/main).' if away not in ('', '0') else ''))
    if new: out.append('Pushed lately, somebody may still be on it: ' + ' | '.join(L.clip(l, 90) for l in new))
    if os.path.exists(L.at('docs/PLAN.md')): out += ['Next in docs/PLAN.md: ' + L.clip(re.sub(r'\*\*', '', m), 170) for m in re.findall(r'^1\. (.*)$', L.read('docs/PLAN.md'), re.M)[:1]]
    out += [f'{r.get("date")[:10]}, {r.get("by")}: {L.clip(r.body, 200)}' for r in sorted((r for r in L.records() if r.get('kind') == 'session'), key=lambda r: (r.get('date'), r.id))[-1:]]
    out.append(f'The library speaks up when something in it matters for what you are doing. {RULE} `node studio.mjs know NAME NAME` opens what it names, `know WORDS` asks it anything.')
    out.append('Only the user and its keepers change the library, CLAUDE.md and the programs behind them (library/KEEPERS.md); a change by anybody else is refused, and ignored by everyone. What you find out goes in as a proposal: `node studio.mjs learn`.')
    if source == 'compact' and seen.d.get('way') in by_id(): w = by_id()[seen.d['way']]; seen.names.clear(); done = [int(x.split(':')[1]) for x in seen.steps if x.startswith(w.id + ':')]; out.append(f'You were on {route(w)}' + (f', and had reached step {max(done)}' if done else ''))
    return '\n'.join(out)


# ---------------------------------------------------------------- can everything light up?

def dark():
    """Lessons that nothing would ever light: not their own cues, no step, no tool, no known shape."""
    on = {x for w in ways() for *_, xs in L.steps(w) for x in xs}; out = []
    for n in L.lessons():
        if n.id in on or n.many('uses') or n.meta.get('catches') or n.name.startswith('path/'): continue
        if not any(n.name in [e[1] for _, e in L.find(c)] for c in [*n.meta.get('cue', []), *[a.strip() for a in ' , '.join(n.meta.get('asks', [])).split(',') if len(a.split()) > 1]] or [n.claim]): out.append(n.name)
    return out


# ---------------------------------------------------------------- run by Claude Code

def hook(d):
    """One event from Claude Code: what to say about it, or nothing."""
    seen = Seen(d.get('session_id')); e = d.get('hook_event_name'); i = d.get('tool_input') or {}; r = d.get('tool_response'); r = r if isinstance(r, str) else ' '.join(str(r.get(k) or '') for k in ('stdout', 'stderr')) if isinstance(r, dict) else ''; tool = d.get('tool_name'); path = os.path.relpath(i.get('file_path') or '.', L.ROOT)
    say = first(seen, d.get('source')) if e == 'SessionStart' else request(d.get('prompt') or '', seen) if e == 'UserPromptSubmit' else written(path, i.get('content') or i.get('new_string') or '', seen) if tool in ('Write', 'Edit') else typed(i.get('command') or '', r + ' ' + str(d.get('error') or ''), seen) if tool == 'Bash' else ''
    if say and e != 'SessionStart': say = ('From the studio\'s library. ' + RULE + ' `node studio.mjs know NAME NAME` opens them.\n' if not seen.d.get('told') else 'From the library:\n') + say; seen.d['told'] = True
    seen.save(); return say


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['hook']:
        try: d = json.load(sys.stdin); say = hook(d); say and print(json.dumps({'hookSpecificOutput': {'hookEventName': d.get('hook_event_name'), 'additionalContext': say}}))
        except Exception as x:  # never in the way of the work; the keeper sees it
            try: open(os.path.join(L.ROOT, L.git('rev-parse', '--git-path', 'studio-signals.log').strip()), 'a').write(f'{time.strftime("%F %T")} {type(x).__name__}: {x}\n')
            except OSError: pass
    elif a[:1] == ['start']: s = Seen(''); print(first(s))
    elif a: print(request(' '.join(a), Seen('')) or 'Nothing lights up. Ask: node studio.mjs know WORDS')
    else: print(__doc__)
