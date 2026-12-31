"""What lights up, and when. The library speaks first, in a few names, at the moment something in it matters, and is quiet otherwise.

  a request comes in      the way to make that kind of thing, what in it touches a lesson, and what nobody here knows yet
  a finished piece is read    what in it is done a worse way than is known now, before it gets copied
  a step is reached       the first time one of its tools is used: the lessons of that step
  something is written    only what has the shape of a mistake made here before, in that file
  the turn is ending      the same, once, if it still stands: change it or say why it is right
  something comes back    a known message, and what it means

Names say what they claim. Whoever reads them picks, and opens what fits with `know NAME NAME`; each one opened names what lies beside it. That is the cascade: request, way, step, lesson, the evidence under it.
A lesson lights up once a session. Claude Code runs this by itself (.claude/settings.json); by hand: node studio.mjs signal "the request".
Names given with the request were opened 9 times in 9 by fresh instances, names listed after a file was written 0 times in 11, so nothing is listed there any more (record fresh-1).
Why it works this way: read-speak-when-it-matters, read-right-words-wrong-moment, read-cues-names-contents."""
import io, json, os, re, subprocess, sys, time, tokenize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L

# How far a lesson has to stand above its neighbours to light up: alone, or together with another from the same corner of the library. Loudness doesn't tell a cue from chatter, standing out does.
# Measured 2026-12-29: the right lesson lit in 74% of 209 situations told by strangers, and something lit in 10% of 87 sentences of plain chat.
ALONE, TOGETHER = 17, 10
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

def shapes(n):
    """[(lesson, where, [must be there], [must not be])] from its `catches:` lines, such as: film /sharpen=/ with /film.photo/ without /ds/"""
    out = []
    for c in n.meta.get('catches', []):
        where, _, rest = c.partition(' '); parts = re.split(r'(?:^|(?<=/)\s)(with |without )?(?=/)', rest); need, no, kind = [], [], ''
        for p in parts:
            if p in ('with ', 'without '): kind = p
            elif p and p.strip().startswith('/'): (no if kind == 'without ' else need).append(re.compile(p.strip()[1:-1])); kind = ''
        out.append((n, where, need, no))
    return out


catches = L.once(lambda: [s for n in L.lessons() for s in shapes(n)])


def fires(s, text):
    """Does this one shape fire on this file?"""
    _, where, need, no = s; w = bare(text, where); return all(r.search(w) for r in need) and not any(r.search(w) for r in no)


def bare(text, where):
    """The code without its comments and docstrings: saying it isn't doing it."""
    if where == 'js': return re.sub(r'(?m)^\s*//.*$', '', text)
    if where != 'film': return text
    try: t = [x for x in tokenize.generate_tokens(io.StringIO(text).readline)]
    except (tokenize.TokenError, IndentationError, SyntaxError): return re.sub(r'(?m)(^|\s)#[^\n]*$', r'\1', text)
    lines = text.split('\n'); start = True
    for x in t:
        if x.type == tokenize.COMMENT or x.type == tokenize.STRING and start and x.string.startswith(('"""', "'''")):
            for i in range(x.start[0] - 1, x.end[0]): lines[i] = lines[i][:x.start[1]] if i == x.start[0] - 1 else ''
        start = x.type in (tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT) or start and x.type == tokenize.STRING
    return '\n'.join(lines)


def caught(where, text, whole=None):
    """[(lesson, the words that gave it away)]. text: what was just written; whole: the file it is in, which is where the "with" and "without" of a shape are looked for."""
    slashes = where == 'js'; t = text if slashes else bare(text, where); w = bare(whole, where) if whole else t; out = []
    for n, at, need, no in catches():
        if at != where or not all(r.search(w) for r in need[1:]) or any(r.search(w) for r in no): continue
        hits = list(dict.fromkeys(m[0].strip() for m in need[0].finditer(t)))[:4]
        if hits: out.append((n, ', '.join(h for h in hits if len(h) < 40) or hits[0]))
    return out


def examples():
    """[(file, its code)] that people copy from: what the ways point to, and the code on the kits' own pages."""
    named = [p for w in ways() for p in re.findall(r'`((?:film|world|pixel|voice|ui|real)/[\w./-]+)`', re.split(r'(?m)^1\. ', w.body)[0])]; named = [q for p in named for q in ([p + f for f in sorted(os.listdir(L.at(p)))] if p.endswith('/') and os.path.isdir(L.at(p)) else [p])]
    named += ['film/start/photo.py', 'film/start/film.py', 'ui/start.html']  # (tools/new.py hands these out)
    out = [(p, L.read(p)) for p in named if (p.endswith(('.py', '.js', '.mjs', '.css')) or p == 'ui/start.html') and os.path.isfile(L.at(p))]
    return list(dict(out + [(f'{p} (its example)', c) for p in L.GUIDES if os.path.exists(L.at(p)) for c in re.findall(r'(?s)```(?:python|js|css)\n(.*?)```', L.read(p))]).items())


def taught_wrong(only=None):
    """An example that makes a known mistake teaches it, whatever a rule beside it says: [(file, the lesson, what gave it away)]."""
    return [(p, n.id, shape) for p, c in examples() for k in [kind(p) or ('js' if '.js' in p else 'film')] for n, shape in caught(k, c) if only in (None, n.id)]


# ---------------------------------------------------------------- a request comes in

def sentences(text):
    """What a message says, one thing at a time: its sentences, and the halves of the ones with a "but" in them."""
    out = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', text) if len(s.split()) > 2][:24]; return out + [h.strip() for s in out for h in re.split(r'(?<=\w),? but ', s) if ' but ' in s and len(h.split()) > 2][:12]


ASKING = re.compile(r"\b(?:(?:make|create|build|write)(?= (?:film|world|pixel)/)|(?:make|create|build|write|generate|render|draw|animate|film|photograph|give|show|get|do|try)(?: me| us| it| a| an| the| one| some| something| another|\b(?= \w+ (?:of|in|on|with|that)))|design|have it be|go ahead (?:on|with)|i(?:'d| would)? (?:want|like|need) (?:a|an|some|to see|it to)|let'?s (?:make|do|build|try)|can (?:you|we) (?:make|do|build|create|render|draw|get)|could you (?:make|do|build|create|render|draw))\b", re.I)
GAMES = re.compile(r'\bgames?\b', re.I)
NUMBER = 'one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|forty|sixty'
LASTS = re.compile(r'(?i)\W*(?:an?|some|two|three)\s+(?!(?:render|test|run|build|look|minute|second|bit|lot|few)\b)[^.!?]*?(?<!took )(?<!takes )(?<!take )(?<!after )(?<!every )(?<!within )(?<!wait )\b(?:(?:\d+|' + NUMBER + r')[- ]|half a )(?:seconds?|secs?|minutes?)\b')  # a thing described, and how long it lasts


def opening(text):
    """The first sentence, and what comes after a colon in it."""
    one = (re.split(r'(?<=[.!?])\s+|\n+', text.strip()) or [''])[0]; return [one, *re.split(r':\s+', one, maxsplit=1)[1:]]


def described(x, call=None):
    """Somebody just says what it is to be: "main menu for a submarine game, brass dials". Not "the main menu is broken", not "I like the main menu". Rather too seldom than wrongly: the skill names the ways too."""
    x = re.sub(r"(?i)\b(?:where|that lets?|in which) (?:i|u|you|we)\b", '', x)
    if not 4 <= len(x.split()) <= 40 or re.match(r"(?i)\W*(?:ha+(?:ha)*|lol|ngl|ok(?:ay)?|yeah|yes|no|thanks?|thx|wow|damn|oh|hey|hi|so|but|and|also|before|after|when|if|once|just|every|all)\b", x): return False
    if re.match(r'(?i)\W*(?:the|this|that|these|those|ur|your)\b', x) and not (call and any(re.match(r'(?i)(?: of|\s+(?:for|of|with|where|about|from))\b', x[m.end():]) or m[0].lower().endswith(' of') for m in call.finditer(x))): return False
    return not re.search(r"(?i)\b(?:i|u|me|you|we|they|she|he|is|are|was|were|has|have|had|does|did|do|gave|made|forgot|broke|crash\w*|lags?|played|look(?:s|ed) (?!like)|seems?|feels?|works?|gets?|goes|went|came|still|again|yesterday|last night|why|what|whats|how)\b|n['’]t\b|\b(?:it|that|there)['’]\w+|\?", x)


def called(text):
    """The ways of working this calls for. A thing has to be asked for, not only mentioned; a complaint has to sound like one twice, or touch something."""
    out = []
    for w in ways():
        call = re.compile(r'(?i)\b(?:' + w.get('calls').strip('/') + r')\b') if w.get('calls') else None
        if not call: continue
        if w.id == 'from-a-complaint-to-a-cure': n = 0 if described(opening(text)[0]) else len({m.lower() for m in call.findall(text)}); n and out.append((n, w)); continue
        short = len(text.split()) < 40
        for x in [text] if short else sentences(text):
            m = call.search(x)
            if m and (w.id == 'before-you-leave' or ASKING.search(x) or (w.name.startswith('path/a-') and any(call.search(y) and described(y, call) for y in opening(text))) or re.search(r"(?i)\b(?:an?|some|\d+|half an?|" + NUMBER + r")\s+(?:[\w'’-]+,?\s+){0,7}?$", x[:m.start()])): out.append((9, w)); break
    made = [(re.search(r'(?i)\b(?:' + w.get('calls').strip('/') + r')\b', text).start(), w) for _, w in out if w.name.startswith('path/a-')]  # what is named first is what is wanted: a screen of a game, not the game; a picture inside of it is no photograph
    if made and any(w.id == 'a-picture-that-passes-for-a-photograph' for _, w in made) and not re.sub(r'(?i)(?:shots?|scenes?) of', '', text) == text: out = [x for x in out if x[1].id != 'a-film-or-still' or re.search(r'(?i)\b(?:videos?|films?|movies?|clips?|footage|animat\w+|seconds)\b', text)]
    if made: first = min(made, key=lambda x: x[0])[1].id; drop = {'a-screen': ('a-picture-that-passes-for-a-photograph', 'a-film-or-still'), 'a-2-bit-game': ('a-picture-that-passes-for-a-photograph', 'a-film-or-still', 'a-3d-game'), 'a-3d-game': ('a-picture-that-passes-for-a-photograph', 'a-film-or-still')}.get(first, ()); out = sorted((x for x in out if x[1].id not in drop), key=lambda x: (x[1].id != first, 0))
    if not any(w.name.startswith('path/a-') for _, w in out) and any(LASTS.match(x) for x in sentences(text) or [text]): out.append((9, by_id()['a-film-or-still']))
    if not any(w.name.startswith('path/a-') for _, w in out) and any(GAMES.search(x) and described(x) or GAMES.search(x) and re.search(r'(?i)\b(?:make|create|build|design|want|do|go ahead)\b', x) for x in sentences(text)): out.append((9, by_id()['a-game']))  # (which tells the kinds apart)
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
            if w not in PLAIN and w not in L.STOP and L.words(w) and not {*L.words(w), re.sub(r'(?:en|y)$', '', w)} & heard() and thing(w): out.append(w)
    return list(dict.fromkeys(out))[:5]


def touched(text):
    """[(how clearly, lesson)] that something in the text touches, each sentence for itself."""
    out = {}; corner = lambda n: n.rsplit('/', 1)[0]
    for s in sentences(text) or [text]:
        R = [(k, e[1]) for k, e in L.find(s, 40) if e[0] == 'lesson' and not e[1].startswith(SELFTALK)]; rest = [k for k, _ in R[5:15]] or [0]; floor = sum(rest) / len(rest); R = [(k - floor, n) for k, n in R[:5]]
        for k, n in R:
            if k > ALONE or k > TOGETHER and any(m != n and j > TOGETHER and corner(m) == corner(n) for j, m in R): out[n] = max(k, out.get(n, 0))
    return sorted(((k, by_id()[L.last(n)]) for n, k in out.items()), key=lambda x: -x[0])


STARTS = {'a-picture-that-passes-for-a-photograph': 'photo', 'a-film-or-still': 'film', 'a-screen': 'screen'}


def route(w):
    start = f'Start from `node studio.mjs new {STARTS[w.id]} NAME "their words"`: what goes wrong most is right in that file already. ' if w.id in STARTS else ''
    return start + f'{w.claim}, with what matters at each step: `node studio.mjs know {w.name}` (once, before starting; {max(1, round(len(L.walk(w)) / 4000))},000 tokens at most). ' + ' > '.join(name for _, name, *_ in L.steps(w))


WHO = """accordion maker, accountant, air traffic controller, archivist, baker, barber, beekeeper, bell founder, bookbinder, bouncer, bricklayer, bus driver, butcher, carpet fitter, cartographer, caretaker, chemist, chimney sweep, choir director, cobbler, coroner, courier, crane operator, customs officer, dentist, diver, dog groomer, draughtsman, dressmaker,
electrician, elevator inspector, falconer, farmhand, fencing teacher, firefighter, fishmonger, florist, forger, furrier, geologist, glazier, gravedigger, grocer, hairdresser, harbour pilot, horologist, hotel porter, ice cream seller, interpreter, janitor, jockey, judge, knife grinder, lab technician, laundry worker, librarian, lift attendant, lighthouse keeper, locksmith, lorry driver,
magician's assistant, market trader, midwife, milkman, miner, model railway builder, mountain guide, music teacher, night nurse, notary, optician, organ tuner, paperboy, park ranger, pastry cook, pawnbroker, piano mover, pharmacist, plasterer, plumber, postal clerk, potter, prison cook, projectionist, puppeteer, radio amateur, referee, retired spy, roofer, saddler, schoolchild, scrap dealer,
seamstress, seed merchant, sexton, sheep shearer, shipwright, sign painter, solicitor, stage manager, station master, stenographer, stonemason, street sweeper, stunt double, surveyor, tailor, tattooist, tax inspector, taxidermist, telephone operator, toy repairer, translator, travelling salesman, tyre fitter, umbrella mender, undertaker, upholsterer, usher, vet, vicar, wallpaper hanger,
weaver, weather observer, wedding photographer, welder, wig maker, window cleaner, woodcarver, zookeeper"""
HOW = """who keeps every receipt, who hates waste, who was warned, who counts everything twice, who is proud of the wrong thing, who has done this for forty years, on the first day, who does it left-handed, who is never late, who hums, who can't throw string away, who labels things, who lost a bet, who is saving up, who is being watched, who used to be famous locally, who measures in hands, who mends instead of buying,
who doesn't trust electricity, who writes to the newspaper, who only likes one colour, who is in a hurry, who has all night, who is hiding something small, who does it for a sister, who learned it from a book, who is allergic to dust, who talks to the tools, who reuses envelopes, who is better at another job, who tidies when worried, who never finished school, who has read everything about it, who sleeps badly,
who owes a neighbour, who wins raffles, who paints on Sundays, who swears it was better before, who is colour-blind, who forgets names, who sings in a choir, who was told to make it cheaper, who made it twice as strong as it needs to be, who took a photograph of it first, who is moving out tomorrow"""


OPEN = re.compile(r"(?i)\b(?:surprise me|any ?thing|some ?thing (?:\w+ )?(?:nice|new|different|cool|fun|cosy|cozy|weird|strange|else|you)|what ?ever|your (?:own )?(?:idea|choice|pick|call)|(?:you|u) (?:choose|pick|decide)|up to (?:you|u)|don'?t (?:care|mind) what|some idea|ideas? of your own)\b")  # nobody said what it is to be


def stranger():
    """Every instance has the same first idea: the same mind read the same sentence. So something from outside comes with a request that leaves it open (and with no other: nothing speaks for it there, bench-three), drawn at random: somebody, a way of being, a place, a year."""
    import random, zoneinfo
    g = random.SystemRandom(); pick = lambda t: g.choice([x.strip() for x in t.replace('\n', ' ').split(',')])
    places = [z.split('/')[-1].replace('_', ' ') for z in zoneinfo.available_timezones() if z.split('/')[0] in ('Africa', 'America', 'Asia', 'Atlantic', 'Australia', 'Europe', 'Indian', 'Pacific', 'Arctic') and not re.search(r'GMT|UTC|\d|_(?:East|West|North|South|ACT|NSW)$', z)] or ['somewhere cold']
    return f'{pick(WHO)} {pick(HOW)}, {g.choice(places)}, {g.randint(1895, 2035)}'


def request(text, seen):
    """What a message from the user lights up, in a few lines, or nothing."""
    if text.lstrip().startswith(('<', '/', '[Request')): return ''
    lit = touched(text); W = called(text); wrong = [w for n, w in W if w.id == 'from-a-complaint-to-a-cure' and (n > 1 or lit)]; make = [w for n, w in W if w.id != 'from-a-complaint-to-a-cure'][:2]
    if wrong and any(k > 20 for k, _ in lit): make = []
    if not make and not wrong and re.match(r'(?i)\W*an? ', text) and any(n.name.startswith('photograph/') for _, n in lit): make = [by_id()['a-picture-that-passes-for-a-photograph']]  # a thing described, and nothing said about what kind
    fresh = [w for w in make if w.id not in seen.names and w.name.startswith('path/a-') and w.id != 'a-voice']; out = [route(w) for w in [*make, *wrong[:1]] if w.id not in seen.names]; seen.add([w.id for w in [*make, *wrong[:1]]])
    if make: seen.d['way'] = make[0].id
    new = [n for _, n in lit if n.id not in seen.names][:5]; seen.add([n.id for n in new]); out += [says(n) for n in new]
    if (fresh and OPEN.search(text)) or not make and not wrong and 'stranger' not in seen.names and re.match(r'(?i)\W*(?:(?:can you|please|just|ok(?:ay)?|now)\W+)*(?:surprise me|(?:make|create|build)(?: me)? some ?thing)\b', text): seen.add(['stranger']); out.append(f'What it is to be is left to you, and every instance has the same first idea. Drawn for this session alone, to pull yours off its track: {stranger()}. Use a part of it, or none.')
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


def mistake(n, shape, path, seen):
    """Said once for each file, whether or not the lesson has been read: knowing isn't using."""
    key = f'{n.id}@{path}'
    if key in seen.d.setdefault('caught', []): return []
    seen.d['caught'].append(key); seen.add([n.id]); return [(f'{os.path.basename(path)} does what went wrong here before' if path else 'That went wrong here before') + f' (`{L.clip(shape, 60)}`). {n.claim}: {L.clip(n.body, 260)} ({n.id})' + (' Change it now, or say why it is right this time.' if path else '')]


def changed(seen):
    """Files that changed since the last look, whatever changed them: many are written with a shell command, not with the tool for it."""
    last = seen.d.get('looked') or 0; seen.d['looked'] = time.time(); out = []
    if not last: return out
    for l in L.git('status', '--porcelain', '-uall', '--no-renames').split('\n'):
        p = l[3:].strip('"')
        try:
            if l and l[:2] != ' D' and kind(p) and os.path.getmtime(L.at(p)) > last - 1: out.append(p)
        except OSError: pass
    return out[:12]


def ending(seen):
    """The turn is about to end: what still stands of the mistakes named in the files written since the last time, once."""
    out = []; asked = seen.d.setdefault('asked', []); told = seen.d.setdefault('caught', [])
    for path in dict.fromkeys([*seen.d.pop('files', []), *changed(seen)]):
        try: text = open(os.path.join(L.ROOT, path), errors='replace').read()
        except OSError: continue
        for w in ({'js', 'css'} if path.endswith('.html') else {kind(path)}):
            for n, shape in caught(w, text):
                key = f'{n.id}@{path}'
                if key not in asked: asked.append(key); told.append(key); out.append(f'{os.path.basename(path)}: `{L.clip(shape, 60)}`. {n.claim}: {L.clip(n.body, 200)} ({n.id})')
    return 'Before you finish. This still stands, and it went wrong here before. Change it, or keep it and say why it is right this time. Then give your whole answer again: the user may read only your last message.\n' + '\n'.join(out) if out else ''


def written(path, text, seen, whole=None):
    """What was just written has the shape of a known mistake? Only that is said: a list of names here was never opened."""
    k = kind(path); out = []
    if not k: return ''
    try: whole = whole or open(os.path.join(L.ROOT, path), errors='replace').read()
    except OSError: whole = text
    seen.d['files'], seen.d['mine'] = [*dict.fromkeys([*seen.d.get('files', []), path])][-20:], [*dict.fromkeys([*seen.d.get('mine', []), path])][-60:]
    seen.d['way'] = seen.d.get('way') or ('a-3d-game' if '/world/' in '/' + path else 'a-2-bit-game' if '/pixel/' in '/' + path else 'a-game' if path.startswith('games/') or '/games/' in path else 'a-picture-that-passes-for-a-photograph' if 'film.photo(' in whole else 'a-film-or-still')
    for w in ({'js', 'css'} if path.endswith('.html') else {k}):
        for n, shape in caught(w, text, whole): out += mistake(n, shape, path, seen)
    reached(text, seen); return '\n'.join(out)


def near(f):
    """A path as it was typed, from wherever, as one from the top of the studio."""
    f = os.path.normpath(f); p = os.path.relpath(f, L.ROOT) if os.path.isabs(f) else f
    return next((q for q in (p, 'film/' + p, 'film/films/' + p) if os.path.isfile(L.at(q))), p)


def opened(path, seen):
    """A finished piece was read, perhaps to copy from. If it does something a worse way, that is said now: an example is copied whatever a rule beside it says."""
    k = kind(path); key = f'read@{path}'
    if not k or path in seen.d.get('mine', []) or key in seen.d.setdefault('caught', []) or not L.git('ls-files', '--', path).strip(): return ''
    seen.d['caught'].append(key); hits = [(n, x) for w in ({'js', 'css'} if path.endswith('.html') else {k}) for n, x in caught(w, L.read(path))]
    return f'{os.path.basename(path)} is older than some of what is known. Don\'t copy these from it: ' + '; '.join(f'`{L.clip(x, 44)}` ({n.claim}: {n.id})' for n, x in hits) if hits else ''


def whole(path, seen):
    """A long file of code was read from end to end. Said once a session: there is a cheaper way, and the whole of it is rarely what somebody was after. (All the long ones together: 171,000 tokens read, 11,000 as lists.)"""
    if 'outline' in seen.d.setdefault('caught', []) or not re.search(r'\.(?:py|js|mjs)$', path) or not os.path.isfile(L.at(path)) or (n := os.path.getsize(L.at(path)) // 4) < 1500 or not (o := L.outline(path)): return ''
    seen.d['caught'].append('outline'); return f'That was {n:,} tokens. `node studio.mjs know {path}` lists every function in it with its line, in {len(o) // 4:,}: then read the lines you need.'


def typed(command, output, seen):
    """A command and what came back."""
    out = []; seen.add([L.last(n) for n in re.findall(r'(?m)^([a-z]+/[\w/-]+)  \S.* \[', output) if L.last(n) in by_id()])  # opened, not only named
    m = re.search(r'\b(?:path/)?(a-(?:picture-that-passes-for-a-photograph|film-or-still|3d-game|2-bit-game|game|mashup|screen|voice))\b', command)
    if m and 'know' in command: seen.d['way'] = m[1]
    for w, text in (('command', command), ('output', output[-6000:])):
        for n, shape in caught(w, text): out += mistake(n, shape, '', seen)
    if re.search(r'>|\btee\b|\bsed -i|\bcp\b|\bmv\b|\bpython3? ', command):
        for p in changed(seen): text = L.read(p); out += [x for x in [written(p, text, seen, text)] if x]
    if re.search(r'\b(?:cat|sed|head|tail|less|bat)\b', command): out += [x for f in dict.fromkeys(re.findall(r'[\w./-]+\.(?:py|js|mjs|css)\b', command)) if (x := opened(near(f), seen))]; out += [x for f in re.findall(r'\bcat\s+([\w./-]+)\s*(?:$|[;&\n])', command) if (x := whole(near(f), seen))]
    if re.search(r'studio\.mjs|/(?:film|real|world|pixel|voice|ui)/', command):
        for name, on in reached(command, seen): names = on[:4]; seen.add(names); names and out.append(f'{name}: ' + ', '.join(names))
    return '\n'.join(out)


# ---------------------------------------------------------------- the first minute

def first(seen, source='startup'):
    """What an instance is told when it opens its eyes here."""
    L.git('config', 'core.hooksPath', 'tools/hooks'); L.git('fetch', '-q', 'origin', '+main:refs/remotes/origin/main'); L.git('fetch', '-q', 'origin', '+backup:refs/remotes/origin/backup');  # (one at a time: a missing one must not cost the other)
    away = L.git('rev-list', '--count', 'HEAD..origin/main').strip(); new = [l for l in L.git('log', 'origin/main', '--since=3.days', '--no-merges', '--format=%ar: %s').strip().split('\n') if l][:3]; out = []
    if away not in ('', '0'): out.append(f'{away} changes on main are not in this copy yet (git merge origin/main).')
    if new: out.append('Pushed lately, somebody may still be on it: ' + ' | '.join(L.clip(l, 80) for l in new))
    if os.path.exists(L.at('docs/PLAN.md')): out += ['Next in docs/PLAN.md: ' + L.clip(re.sub(r'\*\*', '', m), 170) for m in re.findall(r'^1\. (.*)$', L.read('docs/PLAN.md'), re.M)[:1]]
    out += [f'{r.get("date")[:10]}, {r.get("by")}: {L.clip(r.body, 200)}' for r in sorted((r for r in L.records() if r.get('kind') == 'session'), key=lambda r: (r.get('date'), r.id))[-1:]]
    if L.front_door(): out.append('WITHOUT PERMISSION: studio.mjs no longer leads to the library. Until a keeper mends it: python3 tools/library.py know WORDS. Tell the user.')
    if L.lock.keeper():
        import backup; wait, (_, bad), d = L.notes('proposals'), L.lock.truth(), backup.due(); out.append(f'You are the library\'s bookkeeper: {len(wait)} proposals waiting' + (', never backed up (`keeper backup`)' if not d else f', {d[0]} changes since the last backup (`keeper backup`)' if d[0] else '') + (f', {len(bad)} CHANGES WITHOUT PERMISSION' if bad else '') + '. `node studio.mjs gate` decides about them; `node studio.mjs keeper` shows what others pushed and what needs looking after (library/HANDOFF.md).')
    else:
        row = next((l.strip('| ').split(' | ') for l in L.read(L.lock.KEEPERS).split('\n') if l.startswith(('| session_', '| cse_'))), None)
        out.append((f'{row[1].capitalize()} the Keeper has kept the library since {row[2]}, on the user\'s word: {L.clip(row[3], 80)}. ' if row and len(row) > 3 else '') + 'Nobody else changes it: leave a proposal (`node studio.mjs learn`, then `gate`).')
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
    if not seen.d.get('looked'): seen.d['looked'] = time.time()
    say = first(seen, d.get('source')) if e == 'SessionStart' else request(d.get('prompt') or '', seen) if e == 'UserPromptSubmit' else written(path, i.get('content') or i.get('new_string') or '', seen) if tool in ('Write', 'Edit') else '\n'.join(x for x in (opened(path, seen), '' if i.get('limit') else whole(path, seen)) if x) if tool == 'Read' else typed(i.get('command') or '', r + ' ' + str(d.get('error') or ''), seen) if tool == 'Bash' else ending(seen) if e == 'Stop' and not d.get('stop_hook_active') else ''
    if say and e not in ('SessionStart', 'Stop'): say = ('From the studio\'s library. ' + RULE + ' `node studio.mjs know NAME NAME` opens them.\n' if not seen.d.get('told') else 'From the library:\n') + say; seen.d['told'] = True
    seen.save(); return say


HANGS = re.compile(r"\b(?:while|until)\b[^;\n]*\bpgrep\s+(?:-\w+\s+)*-\w*f\w*\s+(?!['\"]?[^'\"\s]*\[)")  # (a pattern with a [ in it doesn't find itself)


def before(d):
    """(what to do, why) before a command runs, or nothing. One command is the user's to allow: a session taking the bookkeeper's role. The card they get quotes their own words back. One never ends, and a word about it afterwards comes ten minutes late (a new bookkeeper, 2026-12-30)."""
    c = (d.get('tool_input') or {}).get('command') or ''
    if HANGS.search(c): return 'deny', 'This would wait for ever: `pgrep -f` finds its own command line. Wait on the process you started, by its id (id=$!; wait $id, or kill -0 $id in the loop), or for the file it writes (wait-by-process-id).'
    m = re.search(r'\bkeeper\s+begin\b', c)
    if not m: return None
    w = re.search(r'--words[= ]+("[^"]*"|\'[^\']*\'|\S+)', c); return 'ask', 'This session wants to become the library\'s bookkeeper, and says you told it to: ' + (w[1] if w else 'nothing at all') + '. Allow only if those are your words.'


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['hook']:
        try:
            d = json.load(sys.stdin)
            if d.get('hook_event_name') == 'PreToolUse': say = before(d); say and print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': say[0], 'permissionDecisionReason': say[1]}})); sys.exit()
            say = hook(d); say and print(json.dumps({'decision': 'block', 'reason': say} if d.get('hook_event_name') == 'Stop' else {'hookSpecificOutput': {'hookEventName': d.get('hook_event_name'), 'additionalContext': say}}))
        except Exception as x:  # never in the way of the work; the keeper sees it
            try: open(os.path.join(L.ROOT, L.git('rev-parse', '--git-path', 'studio-signals.log').strip()), 'a').write(f'{time.strftime("%F %T")} {type(x).__name__}: {x}\n')
            except OSError: pass
    elif a[:1] == ['start']: s = Seen(''); print(first(s))
    elif a: print(request(' '.join(a), Seen('')) or 'Nothing lights up. Ask: node studio.mjs know WORDS')
    else: print(__doc__)
