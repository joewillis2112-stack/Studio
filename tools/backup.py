"""Backups: the branch `backup` holds versions of the studio that passed everything, one commit each, with how healthy each was. The bookkeeper alone adds to it, and nothing is ever taken off it.

  node studio.mjs keeper backup [--because "..."]      tries everything, compares it with the last backup, keeps it. Worse than last time: not kept, unless you say why it should be
  node studio.mjs keeper backups                       every one there is, and how it did
  node studio.mjs keeper restore WHICH library|workflow --because "..."      puts one part back as it was then, as a new change on top. Nothing is wiped out. WHICH: a date, a commit or `last`

library:  everything known (library/), but for who keeps it. The ledger stays: it only grows
workflow: how an instance is made to know it (CLAUDE.md, .claude/, tools/, studio.mjs, docs/)

And when these programs are what broke: git fetch origin backup && git checkout FETCH_HEAD -- CLAUDE.md .claude tools studio.mjs docs"""
import concurrent.futures, json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L
lock, at = L.lock, L.at
PARTS = dict(library=['library'], workflow=['CLAUDE.md', '.claude', 'tools', 'studio.mjs', 'docs'])
REF = 'refs/remotes/origin/backup'
TESTS = ('test_library.py', 'test_gate.py', 'test_lock.py', 'test_backup.py')
# what is measured: (what it is, which way is better, how much worse is still the same)
MARKS = dict(first=('strangers\' questions answered by the first lesson, %', 1, 1.5), three=('in the first three, %', 1, 1.5), ten=('in ten, %', 1, 1.5), foreign=('requests answered with another kind of thing first, %', -1, 2), own=('our own questions answered, %', 1, 0), caught=('planted faults caught, %', 1, 0),
             answer=('tokens an answer takes', -1, 10), front=('tokens every session starts with', -1, 8), alike=('pairs of lessons that say nearly the same', -1, 1), unbacked=('lessons on one instance\'s word, %', -1, 1))


def git(*a, **k): r = subprocess.run(['git', '-C', L.ROOT, *a], capture_output=True, text=True, **k); return r.stdout.strip() if r.returncode == 0 else ''
def fetch(): git('fetch', '-q', 'origin', '+main:refs/remotes/origin/main'); git('fetch', '-q', 'origin', '+backup:' + REF)


def every():
    """[(commit, date, the main commit it keeps, how healthy it was, subject)], newest first."""
    out = []
    for l in git('log', '--first-parent', '--format=%H%x09%cI%x09%P%x09%(trailers:key=Health,valueonly,separator=%x2C)%x09%s', REF).split('\n'):
        c, when, parents, health, what = (l.split('\t') + [''] * 5)[:5]
        if health: out.append((c, when[:16].replace('T', ' '), parents.split()[-1], json.loads(health), what))
    return out


def tests():
    """(what failed, everything the tests said)"""
    def one(t): r = subprocess.run([sys.executable, at('tools/' + t)], capture_output=True, text=True); return t, r.returncode, r.stdout + r.stderr
    with concurrent.futures.ThreadPoolExecutor(4) as x: R = list(x.map(one, TESTS))
    return [f'{t}: {o.strip()[-600:]}' for t, code, o in R if code], '\n'.join(o for *_, o in R)


def health(said):
    """In numbers: does it find what is needed, what does it cost, is it tidy?"""
    f = lambda p: re.search(p, said); a, b, c = f(r'first (\d+)%, in the first three (\d+)%, in ten (\d+)%'), f(r'(\d+) of (\d+) of our own questions answered, about (\d+) tokens'), f(r'(\d+) of (\d+) planted faults caught'); w = f(r'wrong kind of thing (\d+)% first'); N = L.lessons(); near = set()
    for n in N:
        for _, o in L.alike(n.claim, n.body, skip={n.id}):
            if not (n.name.startswith('path/') and o.name.startswith('path/')): near.add(tuple(sorted((n.id, o.id))))
    start = subprocess.run([sys.executable, at('tools/spark.py'), 'start'], capture_output=True, text=True, env={**os.environ, 'CLAUDE_CODE_REMOTE_SESSION_ID': 'session_01SomebodyNewSomebody00'}).stdout
    return dict(foreign=int(w[1]) if w else 0, first=int(a[1]), three=int(a[2]), ten=int(a[3]), own=round(100 * int(b[1]) / int(b[2])), answer=int(b[3]), caught=round(100 * int(c[1]) / int(c[2])), front=round((len(L.read('CLAUDE.md')) + len(start)) / 4), alike=len(near),
                unbacked=round(100 * sum(not n.meta.get('proof') and L.standing(n) in ('a hunch', 'held twice, for one instance') for n in N) / len(N)), lessons=len(N), records=len(L.records()), pieces=len(L.pieces()))


def worse(was, now): return [f'{say}: {was[k]} last time, {now[k]} now' for k, (say, way, slack) in MARKS.items() if k in was and k in now and way * (was[k] - now[k]) > slack]


def due():
    """(changes to the library and what runs it since the last backup, its date), or None when there is no backup."""
    B = every(); return (len([x for x in git('log', '--format=%h', f'{B[0][2]}..HEAD', '--', *lock.GUARDED, 'studio.mjs').split('\n') if x]), B[0][1]) if B else None


def keep(why=''):
    fetch(); head = git('rev-parse', 'HEAD')
    if not lock.keeper(): sys.exit('Backups are the bookkeeper\'s: library/HANDOFF.md')
    if git('status', '--porcelain', '-uno'): sys.exit('Commit first: what is kept is what is on main.')
    if head != git('rev-parse', 'origin/main'): sys.exit('What is kept is what everybody has: bring this and origin/main together first, and push.')
    if (bad := lock.truth()[1]): sys.exit(f'Something came in without permission: {bad[0][2]}. Deal with it first (keeper undo, or keep).')
    B = every(); print('trying everything, about a minute ...', flush=True); wrong = L.check(); fails, said = tests(); import gate; fails += gate.again(True, lambda s: None)  # (afterwards: one of them needs the machine to itself)
    if wrong or fails: sys.exit('Not kept. A backup is a version that works:\n' + '\n'.join([*[' '.join(map(str, w)) if isinstance(w, tuple) else str(w) for w in wrong], *fails]))
    now = health(said); less = worse({**B[0][3], **{k: min(b[3][k] for b in B if k in b[3]) for k in ('front', 'answer') if any(k in b[3] for b in B)}}, now) if B else []  # (what it costs: against the cheapest there ever was, or it creeps up a little each time)
    if less and not why: sys.exit('Not kept. It works, but it does worse than the last one:\n  ' + '\n  '.join(less) + '\nMend it, or say why that is right: --because "..."')
    me = next(iter(lock.me())); msg = f'Backup: {now["lessons"]} lessons, {now["records"]} records, {now["pieces"]} pieces' + (f'\n\nWorse than the last one, and kept because: {why}\n' + '\n'.join(less) if less else '') + f'\n\nHealth: {json.dumps(now)}\nClaude-Session: https://claude.ai/code/session_{me}'
    nobody = [] if git('config', 'user.email') else ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']; last = git('rev-parse', '-q', '--verify', REF)
    c = git(*nobody, 'commit-tree', f'{head}^{{tree}}', *(['-p', last] if last else []), '-p', head, '-F', '-', input=msg); r = subprocess.run(['git', '-C', L.ROOT, 'push', '-q', 'origin', f'{c}:refs/heads/backup'], capture_output=True, text=True)
    if not c or r.returncode: sys.exit('Not kept: ' + r.stderr[-400:])
    fetch(); fault = proven(c)
    print(('KEPT, BUT ' + fault) if fault else f'kept {c[:7]}: {head[:7]} on main, and read back whole from GitHub\n' + table([every()[0]]))
    if fault: sys.exit(1)


def proven(c):
    """Fetched again and unpacked somewhere else: is it all there, and does it run?"""
    if git('rev-parse', REF) != c: return 'the backup on GitHub is not the one that was made'
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(['git', '-C', L.ROOT, 'archive', c, *[x for v in PARTS.values() for x in v], 'proposals'], capture_output=True).stdout; subprocess.run(['tar', '-x', '-C', d], input=p)
        r = subprocess.run([sys.executable, os.path.join(d, 'tools/library.py'), 'know', 'light'], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('LIBRARY_')}, cwd=d); return '' if r.returncode == 0 and len(r.stdout) > 80 else 'it does not run when it is unpacked: ' + (r.stdout + r.stderr)[-300:]


def table(B): return '\n'.join(f'{c[:7]}  {when}  {h["lessons"]} lessons, {h["records"]} records | finds it {h["first"]}/{h["three"]}/{h["ten"]}% (first, three, ten) | {h["answer"]} tokens an answer, {h["front"]} at the start | {h["alike"]} near-doubles, {h["unbacked"]}% on one instance\'s word' for c, when, _, h, _ in B)


def restore(which, part, why):
    fetch(); B = every(); hit = [b for b in B if which == 'last' or b[0].startswith(which) or b[2].startswith(which) or b[1].startswith(which)]
    if not lock.keeper(): sys.exit('Restoring is the bookkeeper\'s: library/HANDOFF.md')
    if not hit or part not in PARTS or not why: sys.exit(__doc__ if hit else f'No backup {which}. There are:\n' + table(B))
    if git('status', '--porcelain', '-uno'): sys.exit('Commit or drop what is not committed first: this writes over it.')
    c, when, *_ = hit[0]; P = PARTS[part]; stay = {lock.KEEPERS: L.read(lock.KEEPERS)} if part == 'library' else {}
    subprocess.run(['git', '-C', L.ROOT, 'rm', '-rqf', '--ignore-unmatch', '--', *P], check=True); there = [p for p in P if git('ls-tree', c, '--', p)]; subprocess.run(['git', '-C', L.ROOT, 'checkout', c, '--', *there], check=True)
    for f, s in stay.items(): os.makedirs(os.path.dirname(at(f)), exist_ok=True); open(at(f), 'w', encoding='utf-8').write(s)
    git('add', '-A', '--', *P); changed = [x for x in git('diff', '--cached', '--name-only').split('\n') if x]
    if not changed: print(f'The {part} is just as it was on {when}.'); return
    me = next(iter(lock.me())); nobody = [] if git('config', 'user.email') else ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']
    r = subprocess.run(['git', '-C', L.ROOT, *nobody, 'commit', '-q', '-m', f'The {part} as it was on {when} ({c[:7]})', '-m', why, '-m', f'Claude-Session: https://claude.ai/code/session_{me}'], capture_output=True, text=True)
    if r.returncode: sys.exit('Put back, not committed: ' + (r.stdout + r.stderr)[-300:])
    print(f'{len(changed)} files are as they were on {when}. Look: git show --stat. Then node studio.mjs test library, and git push origin HEAD:main. Wrong after all: git revert HEAD, signed with your Claude-Session line')
