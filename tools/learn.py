"""Leaving something for the library, and the keeper's desk.

  learn verdict NAME --piece PIECE        the user's own words (each quote on a line starting > "), then what it turned out to be. On stdin
  learn record NAME --kind session|trial|reading       anything else that happened. On stdin
  learn lesson SUBJECT/NAME --claim "One line, as an instruction" --known "eye VERDICT"        the reason, on stdin or --text
      --known   "eye VERDICT" a fault they saw | "held VERDICT" they saw it work | "user RECORD" they said so | "test FILE" | "measured WHAT AGAINST WHAT" | "source WHERE" | "noticed PIECE"
      --asks "how somebody would put it, who doesn't know"   --when "only if ..."   --uses film.sky,film.window (tools it leans on: when they change, it is questioned)
      --replaces | --narrows | --beside | --disputes NAME     needed when something close is already there
      --proof "shape BEFORE -> AFTER" ...    what a machine can check. Without one a lesson doesn't get in: `node studio.mjs gate help` has the kinds. --catches "film /re/ without /re/" is the shape of the mistake
      --unproven "what would show it wrong"       the other way in, for what no machine can check yet: no numbers, and everybody is told. A proof, a test or the user seeing it work ends that; agreeing doesn't
  learn piece NAME about="..." files=... cost=... speed=... weak="what you expect them to find" taught="what making it taught, first hand"      before you show it; add lines later the same way
  learn wrong NAME --because "..."        a lesson that led you astray, or a source that is wrong and you are sure of it
  learn still NAME --because "..."        a tool it leans on has changed; you tried, and it still holds (the gate tries it too)
Say who you are once: --by NAME, a short one for yourself.

Each becomes a file in proposals/NAME/ that goes out with your work. `node studio.mjs gate` says at once whether it passes. What passes, the bookkeeper brings in (library/HANDOFF.md).
"""
KEEPER = """The keeper's desk (library/KEEPERS.md says who).
  keeper                          what is waiting, what came in without permission, what needs looking after
  gate                            decides about every proposal. Nothing gets in another way. Your own goes in at once; what others left, once you have read it:
  keeper take FILE                              in: it passed, and you read what stands behind it
  keeper begin --name NAME --words "the user's own line"         take the role (library/HANDOFF.md). The user is asked to allow it
  keeper refuse FILE --because "..."                            out, for a reason a machine can't see
  keeper undo COMMIT | keep COMMIT --because "..."              a change that came in without permission
  keeper lesson|verdict|record|piece ...                        like learn, and through the gate at once
  keeper withdraw NAME --because "..." | confirm NAME           a lesson or a record comes out (library/HANDOFF.md, "Something looks wrong"); or its tool changed and it still holds
                  --asked "what it answered"                    for another session's own account (kind session or verdict): ask that one first. No answer: it stays
  keeper false NAME --because "what is false in it, and why it stays"          for a record: whoever opens it is told first
  keeper backup | backups | restore WHICH library|workflow --because "..."     versions that passed everything (tools/backup.py)
  keeper cue NAME "words people use"                            so that it lights up for them"""
import datetime, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L
lock = L.lock
at, read = L.at, L.read
day = lambda: datetime.date.today().isoformat()
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')
private = lambda name: os.path.join(L.ROOT, L.git('rev-parse', '--git-path', name).strip() or '.git/' + name)


def write(path, head, body, over=False):
    if os.path.exists(at(path)) and not over: sys.exit(f'{path} is already there')
    os.makedirs(os.path.dirname(at(path)), exist_ok=True); open(at(path), 'w', encoding='utf-8').write('---\n' + '\n'.join(f'{k}: {v}' for k, v in head if v) + '\n---\n' + body.strip() + '\n'); L._memo.clear(); return path


def options(a):
    opt, pos, i = {}, [], 0
    while i < len(a):
        if a[i].startswith('--'): opt.setdefault(a[i][2:], []).append(a[i + 1] if i + 1 < len(a) else ''); i += 2
        else: pos.append(a[i]); i += 1
    return opt, pos


def who(opt):
    f = private('studio-name'); by = (opt.get('by') or [''])[0] or (open(f).read().strip() if os.path.exists(f) else '')
    if not re.fullmatch(r'[a-z][a-z0-9-]{1,20}', by): sys.exit('Say who you are once: --by NAME, a short one in small letters that nobody else here has, like "camera"')
    me = next(iter(lock.me()), ''); lock.truth(); row = next((l for l in read(lock.KEEPERS).split('\n') if l.startswith('| session_')), '|||').split('|'); used = {r[5] for r in L.ledger() if len(r) > 5 and r[4] == by and r[5]} | {i for n in L.notes('proposals') if n.get('by') == by for i in lock.ids(n.get('session'))} | {i for l in read(lock.KEEPERS).split('\n') if re.match(rf'- session_\w+, {re.escape(by)}, until ', l) for i in lock.ids(l)}
    if me and me not in lock.KEEP and (row[2].strip() == by or used and me not in used): sys.exit(f'{by} is somebody else here' + (', the bookkeeper' if row[2].strip() == by else '') + '. Pick a name of your own: --by NAME')
    open(f, 'w').write(by); return by


def piped(wait):
    """What was handed over on standard input, if anything was. It never waits for somebody who isn't going to type (a piece needs no text, and a tool's shell may never close its input)."""
    import select
    if sys.stdin is None or sys.stdin.closed or sys.stdin.isatty(): return ''
    try: return sys.stdin.read() if select.select([sys.stdin], [], [], wait)[0] else ''
    except (OSError, ValueError): return ''


def make(what, a):
    """(where it belongs in the library, its front matter, its text) for a new verdict, record, lesson or piece."""
    opt, pos = options(a); o = lambda k, d='': opt.get(k, [d])[0]; by = who(opt); name = pos[0] if pos else sys.exit('It needs a name.\n\n' + __doc__)
    text = (o('text') or ('' if what in ('wrong', 'still') else piped(.5 if what == 'piece' else 5))).strip(); date = o('date') or now()
    if what in ('verdict', 'record'):
        kind = 'verdict' if what == 'verdict' else o('kind')
        if not text or not kind: sys.exit('A record needs a kind and its text')
        if kind == 'verdict' and '> "' not in text: sys.exit('A verdict starts with the user\'s own words, each quote on a line of its own: > "..."')
        return f'{L.RECORDS}/{date[:10] + "-" if kind in ("session", "trial", "raw") else ""}{name}.md', [('kind', kind), ('date', date), ('by', by), ('piece', o('piece')), ('about', o('about')), ('asks', o('asks'))], text
    if what == 'lesson':
        claim = o('claim'); rel = {k: o(k) for k in ('replaces', 'narrows', 'beside', 'disputes') if o(k)}; short = {L.last(v.strip()) for x in rel.values() for v in x.split(',')}
        if not claim or not opt.get('known') or '/' not in name: sys.exit('A lesson needs SUBJECT/NAME, --claim and --known\n\n' + __doc__)
        near = [n for _, n in L.alike(claim, text) if n.id not in short][:3]
        if near: sys.exit('Something close is already there. Read it, then say how yours stands to it (--replaces, --narrows, --beside, --disputes), or leave it:\n\n' + '\n\n'.join(L.full(n) for n in near))
        ids = [n.id for n in [*L.records(), *L.notes('proposals')]]; dated = lambda w: w if w in ids else next((i for i in ids if re.fullmatch(r'\d{4}-\d\d-\d\d-' + re.escape(w), i)), w)  # (a record's name may be given without its date)
        opt['known'] = [re.sub(r'[\w-]+', lambda m: dated(m[0]), k) if k.startswith(('eye ', 'held ', 'user ')) else k for k in opt['known']]
        C, U = L.code(), []
        for u in [x.strip() for v in opt.get('uses', []) for x in v.split(',') if x.strip()]:
            q = L.lookup(u)
            if len(q) != 1: sys.exit(f'{u}: ' + ('no such tool' if not q else 'which one? ' + ', '.join(q)))
            U.append(q[0] + ('@' + C[q[0]]['print'] if C[q[0]]['print'] else ''))
        to = L.place(f'{L.LESSONS}/{name}.md') or sys.exit(f'{name}: {L.WHICH}. Put it in front: SHELF/{name}')
        return to, [('claim', claim), ('when', o('when')), *[('known', k + (f' by {by}' if k.startswith('noticed') and ' by ' not in k else '')) for k in opt['known']], ('uses', ', '.join(U)), ('asks', o('asks')), *[('catches', x) for x in opt.get('catches', [])], *[('proof', x) for x in opt.get('proof', [])], ('unproven', o('unproven')), *rel.items(), ('since', f'{day()} {by}')], text
    if what == 'piece': kv = [(p.partition('=')[0], p.partition('=')[2]) for p in pos[1:]]; return L.place(f'{L.PIECES}/{name}.md', dict(kv).get('files', '')) or next((n.get('for') for n in L.notes('proposals') if n.id == name and n.get('for').startswith(L.PIECES)), '') or sys.exit(f'{name}: {L.WHICH}. Its files=... tell, or put it in front: SHELF/{name}'), [('made', f'{day()} {by}'), *kv], text
    sys.exit(__doc__)


def add_lines(path, kv): s = read(path); open(at(path), 'w', encoding='utf-8').write(s.replace('\n---\n', ''.join(f'\n{k}: {v}' for k, v in kv) + '\n---\n', 1)); L._memo.clear()


def propose(what, a):
    opt, pos = options(a); by = who(opt); asked = private('studio-asked'); extra = [('unanswered', '; '.join(dict.fromkeys(open(asked).read().split('\n')[:-1])))] if os.path.exists(asked) else []
    link = [('session', 'session_' + next(iter(lock.me())))] if lock.me() else []
    if what in ('wrong', 'still'):
        n = next((x for x in [*L.lessons(), *(L.records() if what == 'wrong' else [])] if pos and L.last(pos[0]) == x.id), None) or sys.exit('Nothing of that name'); why = opt.get('because', [''])[0] or sys.exit('Say why: --because')
        path, head, text = f'{day()}-{what}-{n.id}.md', [('for', ('withdraw ' if what == 'wrong' else 'confirm ') + (n.id if n.path.startswith(L.RECORDS) else n.name)), ('by', by), ('date', now()), *[('proof', x) for x in opt.get('proof', [])]], why
    else:
        to, head, text = make(what, a); path = os.path.basename(to); head = [('for', to), *([] if any(k == 'by' for k, _ in head) else [('by', by)]), *head]
    path = f'proposals/{by}/{path}'; mine = os.path.exists(at(path)); bad = []
    if what == 'piece' and mine: add_lines(path, [x for x in head if x[0] not in ('for', 'by', 'made')])
    else: write(path, head[:2] + link + head[2:] + extra, text)
    if what == 'lesson': bad = L.faults(L.Note(path), [w for w in L.notes('proposals') if w.get('kind') == 'verdict'])
    if bad: os.remove(at(path)); sys.exit('Not left yet:\n  ' + '\n  '.join(bad))
    if os.path.exists(asked): os.remove(asked)
    print(f'{path}\nDoes it pass? node studio.mjs gate {path}   Then it goes out with your work: git add proposals && git commit.'); return path


# ---------------------------------------------------------------- the desk

def lights(n):
    """Does it come up for its own cues? The question it does not come up for, or nothing."""
    qs = [q.strip() for q in ' , '.join(n.meta.get('asks', [])).split(',') if len(q.split()) > 1] or [n.claim]
    return [q for q in qs if n.name not in [e[1] for _, e in L.find(q)]]


def bring(path, head, text, deaf=()):
    """Put something new in the library, if it stands on something, isn't there already, can be found, and makes nothing else harder to find. deaf: what the version before it did not come up for either."""
    import test_library as T
    M = L.meaning; words = set(L.words(' '.join(v for _, v in head) + ' ' + text)); m = M.meaning(' '.join(v for k, v in head if k in ('claim', 'asks', 'about')) + ' ' + text)
    close = {q: want for q, want in T.ASK.items() if set(L.words(q)) & words or M.near(M.meaning(q), m) > .2}  # only these could be drowned out by it
    p = write(path, head, text); lost = [q for q, want in close.items() if not T.answers(q, want)]; bad = []
    if path.startswith(L.LESSONS):
        n = L.Note(p); bad = L.faults(n) + [f'does not come up for "{q}"' for q in lights(n) if q not in deaf]
        bad += [f'says nearly what {o.name} says. Say how it stands to it (narrows, beside, disputes, replaces), or refuse it' for k, o in L.alike(n.claim, n.body, skip={n.id}) if k > .62 and o.id not in L.related(n)][:1]
    if path.startswith(L.LESSONS) and n.meta.get('catches'):
        import spark; bad += [f'{f} teaches it the other way ({L.clip(x, 60)}). People copy the example, whatever a rule beside it says: mend that first' for f, _, x in spark.taught_wrong(n.id)]
    if lost: body = read(p); os.remove(at(p)); L._memo.clear(); bad += [f'drowns out the answer to "{q}"' for q in lost if T.answers(q, close[q])]; open(at(p), 'w', encoding='utf-8').write(body); L._memo.clear()
    if bad: os.remove(at(p)); L._memo.clear(); sys.exit('Not brought in:\n  ' + '\n  '.join(bad))
    print(p)


def take_out(name, why, by):
    n = next((x for x in L.lessons() if L.last(name) == x.id), None) or sys.exit(f'No lesson called {name}'); path = f'{L.WITHDRAWN}/{n.id}.md'; os.makedirs(at(L.WITHDRAWN), exist_ok=True); s = read(n.path)
    open(at(path), 'w', encoding='utf-8').write(s.replace('\n---\n', f'\nwithdrawn: {day()} {by}\n---\nWhy it was withdrawn: {why}\n\n', 1)); os.remove(at(n.path)); L._memo.clear(); print(f'{n.path} -> {path}')
    lean = [f'{p}:{i}  {L.clip(l, 120)}' for p, i, l in mentions(n.id) if p != path]; print('These lean on it. Look at each one:\n  ' + '\n  '.join(lean) if lean else 'Nothing else mentions it.')


def remove(n, why, asked, by):
    """A record goes, with the reason in the ledger; git keeps it. Somebody's own account only once they were asked: what it is for may be plain to them, or to somebody later, and to nobody now."""
    came = {i for r in L.ledger() if len(r) > 5 and r[2] == n.path and r[1] == 'in' for i in lock.ids('session_' + r[5])}; one = lambda b: L.ONE.get(b, b); mine = bool(came & lock.me()) if came else one(n.get('by')) == one(by)
    if n.get('kind') in L.ACCOUNTS and not mine and not asked: sys.exit(f'{n.id} is the own account of {n.get("by")}' + (f' (session_{sorted(came)[0]})' if came else '') + ', not yours. Ask that session, then say what it answered: --asked "..." No answer: it stays.')
    on = [x.name for x in L.lessons() if any(d == n.id for _, d in L.known(x))]
    if on: sys.exit(f'These stand on it. See to them first: {", ".join(on)}')
    import gate; path = n.path; n.meta['for'] = [f'withdraw {n.id}']; n.meta['by'] = [by]; gate.log(n, 'in', why + (f' (asked, it said: {asked})' if asked else ''), ''); os.remove(at(path)); L._memo.clear(); print(f'{path} is out')
    lean = [f'{p}:{i}  {L.clip(l, 120)}' for p, i, l in mentions(n.id)]; print('These mention it. Look at each one:\n  ' + '\n  '.join(lean) if lean else 'Nothing else mentions it.')


def mentions(id):
    for r, dirs, files in os.walk(L.ROOT):
        dirs[:] = [d for d in dirs if d not in ('node_modules', '.cache', '.git', 'build', '__pycache__', 'proposals')]
        for f in files:
            if f.endswith(('.md', '.py', '.mjs', '.js')) and os.path.getsize(os.path.join(r, f)) < 3e5:
                p = os.path.relpath(os.path.join(r, f), L.ROOT).replace(os.sep, '/')
                for i, l in enumerate(open(os.path.join(r, f), encoding='utf-8', errors='replace').read().split('\n'), 1):
                    if re.search(r'(?<![\w-])' + re.escape(id) + r'(?![\w-])', l): yield p, i, l.strip()


def confirm(name, by):
    n = next((x for x in L.lessons() if name in (x.id, x.name)), None) or sys.exit(f'No lesson called {name}'); s = read(n.path); C = L.code(); mark = lambda u: u + ('@' + C[u]['print'] if C.get(u, {}).get('print') else '')
    s = re.sub(r'^uses: .*$', lambda _: 'uses: ' + ', '.join(mark(u.split('@')[0]) for u in n.many('uses')), s, flags=re.M); s = re.sub(r'^confirmed: .*\n', '', s, flags=re.M); open(at(n.path), 'w', encoding='utf-8').write(s.replace('\n---\n', f'\nconfirmed: {day()} {by}\n---\n', 1)); L._memo.clear(); print('confirmed', n.path)


def deal(commit, word, why, by):
    c = L.git('rev-parse', commit).strip() or sys.exit('No such commit'); p = lock.KEEPERS; s = read(p).rstrip()
    if word == 'undone':
        for f in L.git('show', '--format=', '--name-only', '-m', '--first-parent', c).split():
            if lock.guarded(f): subprocess.run(['git', '-C', L.ROOT, 'checkout', f'{c}^', '--', f], capture_output=True).returncode and os.path.exists(at(f)) and os.remove(at(f))
        s = read(p).rstrip()
    open(at(p), 'w', encoding='utf-8').write(s + f'\n- `{c[:10]}` {word}, {day()} {by}: {why}\n'); print(f'{word}: {c[:10]}. Commit it and it counts.')


def pushed():
    """What others pushed since the library was last changed, and what they left of what it taught them: [(name, [their commits], [their proposals])]."""
    since = L.git('log', '-1', '--format=%H', lock.ref(), '--', 'library').strip(); by = {}
    for l in L.git('log', '--no-merges', '--format=%h%x09%ar%x09%s%x09%(trailers:key=Claude-Session,valueonly,separator=%x2C)', f'{since}..{lock.ref()}' if since else lock.ref()).split('\n'):
        h, when, what, whose = (l.split('\t') + ['', '', ''])[:4]
        if h and not lock.ids(whose) & lock.me(): whose = whose.rsplit('/', 1)[-1].strip(); files = [f.split('/')[0] for f in L.git('show', '--format=', '--name-only', h).split() if '/' in f]; by.setdefault(whose or 'the user', []).append((h, when, what, sorted(set(files)), [f for f in L.git('show', '--format=', '--name-only', '--diff-filter=A', h).split() if f.startswith('proposals/')]))
    return by


def desk():
    import spark
    W = L.notes('proposals'); _, bad = lock.truth(); out = [f'{len(W)} waiting' + (':' if W else '')]
    for n in W: near = [x.name for _, x in L.alike(n.get('claim'), n.body)][:2] if n.get('claim') else []; out.append(f'  {n.path}  {L.clip(n.get("claim") or n.get("about") or n.get("for"), 90)}' + (f'  (close to {", ".join(near)})' if near else ''))
    out += [f'WITHOUT PERMISSION {c[:10]} {what}: keeper undo or keep' for c, _, what in bad]; asked = [q for n in W for q in n.get('unanswered').split('; ') if q]
    if asked: out.append('Asked and not answered: ' + '; '.join(asked))
    for n in L.lessons():
        for q in L.stale(n): out.append(f'{n.name}: {q} has changed. Try it, then keeper confirm or withdraw')
        if n.many('disputes'): out.append(f'{n.name} disputes {n.get("disputes")}: can anything settle it yet?')
    for who_, C in pushed().items():
        left = sum(len(c[4]) for c in C); out.append(f'Pushed by {who_} since the library last changed: {len(C)} ({", ".join(sorted({f for c in C for f in c[3]}))}), and {f"{left} proposals" if left else "nothing left of what it taught"}'); out += [f'  {h} {when}: {L.clip(what, 100)}' for h, when, what, *_ in C[:6]]
    import backup; backup.fetch(); d = backup.due(); out.append('NOT BACKED UP, ever: keeper backup' if not d else f'{d[0]} changes since the last backup ({d[1]}): keeper backup' if d[0] else f'Backed up as it is ({d[1]}).')
    dark = spark.dark(); out += [f'{len(dark)} that nothing lights up: ' + ', '.join(dark[:8])] if dark else ['Everything here can light up.']
    faults = L.check(); out.append(f'{len(faults)} faults: know --check' if faults else 'Sound.'); print('\n'.join(out))


def begin(opt):
    """This session takes the role, on the user's word. One line changes, in a commit of its own, and everybody who starts a session is told."""
    words = re.sub(r'\s+', ' ', opt.get('words', [''])[0]).strip().strip('"').replace('"', "'").replace('|', '/'); me = next(iter(lock.me()), ''); by = who({'by': opt.get('name', [''])})
    if not me: sys.exit('Nothing here says which session you are (CLAUDE_CODE_REMOTE_SESSION_ID). Only a session with a name of its own can take the role.')
    if len(words.split()) < 2: sys.exit('What did the user say? --words "their own line, exactly". Without it nobody can take the role, and nobody can say it for them.')
    if L.git('status', '--porcelain', '--', lock.KEEPERS).strip(): sys.exit(f'{lock.KEEPERS} has changes of its own. Take them out first: git checkout -- {lock.KEEPERS}')
    s = read(lock.KEEPERS); rows = [l for l in s.split('\n') if l.startswith(('| session_', '| cse_'))]
    if any(me in r and f'| {by} |' in r for r in rows): sys.exit('You have the role already: node studio.mjs keeper')  # (another name is allowed)
    new = f'| session_{me} | {by} | {day()} | "{words}" (the user) |'; s = s.replace(rows[0], new); s = '\n'.join(l for l in s.split('\n') if l not in rows[1:])
    old = '\n'.join('- ' + r.strip('| ').split(' | ')[0] + ', ' + r.strip('| ').split(' | ')[1] + f', until {day()}' for r in rows); a, z = s.split('\n## Before\n', 1); z, *more = z.split('\n\n## ', 1); s = a + '\n## Before\n' + z.rstrip() + ('\n' if '\n- ' in z else '\n\n') + old + ''.join('\n\n## ' + x for x in more)
    open(at(lock.KEEPERS), 'w', encoding='utf-8').write(s)
    nobody = [] if L.git('config', 'user.email').strip() else ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']  # (a new machine)
    r = subprocess.run(['git', '-C', L.ROOT, *nobody, 'commit', '-q', '--only', '-m', f'{by} keeps the library now', '-m', f'> "{words}" (the user)', '-m', f'Claude-Session: https://claude.ai/code/session_{me}', '--', lock.KEEPERS], capture_output=True, text=True)
    if r.returncode: subprocess.run(['git', '-C', L.ROOT, 'checkout', '-q', '--', lock.KEEPERS]); sys.exit('Nothing has changed hands. Git said: ' + (r.stdout + r.stderr).strip()[-300:])
    print(f'You keep the library now, as {by}, once this is on main: git push origin HEAD:main\nThen tell the user, in these words or yours, that the role changed hands and what they said. Next: node studio.mjs keeper')


def keeper(a):
    if not a: return desk()
    what, a = a[0], a[1:]; opt, pos = options(a); why = opt.get('because', [''])[0]
    if what == 'begin': return begin(opt)
    if what in ('backup', 'backups', 'restore'):
        import backup
        if what == 'backup': return backup.keep(why)
        if what == 'backups': backup.fetch(); return print(backup.table(backup.every()) or 'None yet: node studio.mjs keeper backup')
        return backup.restore(*(pos + ['', ''])[:2], why)
    import gate
    if what in ('lesson', 'verdict', 'record', 'piece'): p = propose(what, a); got, _ = gate.run([p]); sys.exit(0 if got else 1)
    by = who(opt); x = pos[0] if pos else sys.exit(KEEPER)
    if what == 'cue': n = next((n for n in L.lessons() if x in (n.id, n.name)), None) or sys.exit('No such lesson'); s = read(n.path); new = pos[1]; open(at(n.path), 'w', encoding='utf-8').write(re.sub(r'(?m)^asks: (.*)$', lambda m: f'asks: {m[1]}, {new}', s, count=1) if re.search(r'(?m)^asks: ', s) else s.replace('\nsince: ', f'\nasks: {new}\nsince: ', 1)); L._memo.clear(); print('lights up for it now' if n.name in [e[1] for _, e in L.find(new)] else f'still does not come up for "{new}"')
    elif what == 'withdraw' and (r := next((r for r in L.records() if r.id == L.last(x)), None)): remove(r, why or sys.exit('Say why: --because'), opt.get('asked', [''])[0].strip(), by)
    elif what == 'false':
        n = next((r for r in L.records() if r.id == L.last(x)), None) or sys.exit(f'No record called {x}'); why or sys.exit('Say what is false in it, and why it stays: --because'); p = n.path
        s = read(p).rstrip('\n'); open(at(p), 'w', encoding='utf-8').write(f'{s}\n\n{L.FALSE} ({day()}, {by}): {why}\n'); L._memo.clear(); n.meta['for'], n.meta['by'] = [f'false {n.id}'], [by]; gate.log(n, 'in', why, ''); print(f'{p}: said first from now on')
    elif what in ('confirm', 'withdraw'):
        n = next((n for n in L.lessons() if L.last(x) == n.id), None) or sys.exit(f'Nothing called {x}'); n.meta['for'], n.meta['by'] = [f'{what} {n.name}'], [by]
        if what == 'confirm':
            ok, seen = gate.same(n)
            if not ok: gate.log(n, 'out', seen, ''); sys.exit(f'{seen}\nIt may still hold: show it with learn still {n.id} --because "..." --proof "..."')
            confirm(n.name, by); gate.log(n, 'in', seen, '')
        else: take_out(n.id, why or sys.exit('Say why: --because'), by); gate.log(n, 'in', why, '')
    elif what in ('undo', 'keep'): deal(x, 'undone' if what == 'undo' else 'kept', why or sys.exit('Say why: --because'), by)
    elif what in ('take', 'refuse'):
        n = L.Note(x) if os.path.exists(at(x)) else sys.exit(f'No such proposal: {x}')
        if what == 'take': got, _ = gate.run([x]); sys.exit(0 if got else 1)
        gate.log(n, 'out', why or sys.exit('Say why: --because'), gate.digest(n)); os.remove(at(x)); L._memo.clear(); print(f'out: {why}')
    else: sys.exit(KEEPER)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['keeper']: keeper(a[1:])
    elif not a or a[0] not in ('verdict', 'record', 'lesson', 'piece', 'wrong', 'still'): print(__doc__)
    else: propose(a[0], a[1:])
