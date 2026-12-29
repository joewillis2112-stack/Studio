"""Who may change the library, and which version of it counts.
Nobody changes it but the sessions in library/KEEPERS.md and the user. Words alone don't hold (a rule in plain view is broken a third of the time), so it is checked twice: at the door, before a push, and by everybody who reads, so that a change without permission has no effect on anyone. Inside Claude Code the platform helps: .claude/settings.json refuses edits to library/ and asks the user about the rest.

  lock.py door     before a push; tools/hooks/pre-push hands over git's lines
  lock.py          the version that counts here, and anything that came in without permission

A session is known by the `Claude-Session:` line its commits carry; a commit made on github.com that names no session is the user's. The list of keepers is always read from what was there before the change, so nobody lets themselves in."""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.environ.get('LIBRARY_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PROGRAMS = tuple('tools/' + p for p in ('library.py', 'learn.py', 'lock.py', 'spark.py', 'meaning.py', 'meaning.bin'))
GUARDED = ('library', *PROGRAMS, 'tools/test_library.py', 'tools/test_lock.py', 'tools/strangers.tsv', 'tools/hooks', 'CLAUDE.md', '.claude')
KEEPERS, SHARED = 'library/KEEPERS.md', ('refs/heads/main', 'refs/heads/library')
guarded = lambda p: any(p == g or p.startswith(g + '/') for g in GUARDED)


def run(*a, at=None): return subprocess.run(['git', '-C', at or ROOT, *a], capture_output=True, text=True)
def git(*a, at=None): r = run(*a, at=at); return r.stdout.strip() if r.returncode == 0 else ''
def has(ref, path=KEEPERS): return run('cat-file', '-e', f'{ref}:{path}').returncode == 0
def before(a, b): return run('merge-base', '--is-ancestor', a, b).returncode == 0
def ids(text): return set(re.findall(r'\b(?:session|cse)_(\w{8,})', text))


def keepers(ref):
    """The sessions in the table at that moment. What is written under it (who did what) lets nobody in."""
    return ids('\n'.join(l for l in git('show', f'{ref}:{KEEPERS}').split('\n') if l.startswith('| session_') or l.startswith('| cse_')))


def dealt(ref): return re.findall(r'(?m)^- `([0-9a-f]{7,40})`', git('show', f'{ref}:{KEEPERS}'))


def changes(*span):
    """[(commit, session, by the user on github.com, subject, touches the list)] for every commit there that changed something guarded, oldest first."""
    out = []; edge = set(open(p).read().split()) if os.path.exists(p := os.path.join(ROOT, git('rev-parse', '--git-path', 'shallow') or '-')) else set()
    for l in git('log', '--topo-order', '--reverse', '--format=%H%x09%ce%x09%(trailers:key=Claude-Session,valueonly,separator=%x2C)%x09%s', *span, '--', *GUARDED).split('\n'):
        c, mail, who, what = (l + '\t\t\t').split('\t')[:4]
        if not c or c in edge: continue  # at the edge of a shallow copy a commit seems to bring everything
        web = mail == 'noreply@github.com'; who = ids(who) | (ids(git('show', '-s', '--format=%B', c)) if web else set()); out.append((c, who, web and not who, what))  # a pull request merged there carries GitHub's name, whoever wrote what is in it
    return out


def judge(ref):
    """(the newest version that counts, [changes without permission that nobody has dealt with])"""
    seal = git('log', '--diff-filter=A', '--format=%H', ref, '--', KEEPERS).split('\n')[-1]
    if not seal: return ref, []
    law = keepers(seal); bad = []
    for c, who, user, what in changes(f'{seal}..{ref}'):  # what came before there was a lock is as it is; in a shallow copy the oldest commit there stands in for the first
        if user or who & law:
            if KEEPERS in git('show', '--format=', '--name-only', '-m', '--first-parent', c).split('\n'): law = keepers(c); done = dealt(c); bad = [b for b in bad if not any(b[0].startswith(d) for d in done)]
        else: bad.append((c, who, what))
    if not bad: return ref, []
    out = {b[0] for b in bad}
    for b in bad: out |= set(git('rev-list', '--ancestry-path', f'{b[0]}..{ref}').split())
    return next((c for c in git('rev-list', '--first-parent', ref).split() if c not in out), seal), bad


def ref(): return 'origin/main' if has('origin/main') else 'HEAD'
def me(): return ids(os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', ''))  # set by Claude Code in cloud sessions, for links back to the session
def keeper(): return bool(me() & keepers(truth()[0]))  # by the list that counts, not by the list as somebody may have left it


def truth():
    """judge(), remembered until the shared branch moves."""
    r = ref(); now = git('rev-parse', r); f = os.path.join(ROOT, git('rev-parse', '--git-path', 'studio-truth') or '.git/studio-truth')
    try: old = json.load(open(f))
    except (OSError, ValueError): old = {}
    if old.get('at') == now: return old['truth'], old['bad']
    t, bad = judge(r); t = git('rev-parse', t); lost = bool(old.get('truth')) and r == old.get('ref') and run('cat-file', '-e', old['truth']).returncode == 0 and not before(old['truth'], now)
    if lost: bad = [*bad, (now, [], f'the shared branch was rewritten: the version seen last time ({old["truth"][:7]}) is no longer part of it')]; t = old['truth']
    try: json.dump(dict(at=now, ref=r, truth=t, bad=[(b[0], sorted(b[1]), b[2]) for b in bad]), open(f, 'w'))
    except OSError: pass
    return t, bad


def home():
    """(where to read the library, and run its programs, from; what to say about it). Here, unless what is here is not what counts: then a copy of the version that does."""
    if not has('HEAD') and not has('origin/main'): return ROOT, ''
    t, bad = truth()
    if keeper(): return ROOT, ''.join(f'WITHOUT PERMISSION: "{what}" ({c[:7]}). Everybody else ignores it, and everything after it, until you deal with it: node studio.mjs keeper undo {c[:7]}, or keep\n' for c, _, what in bad)
    say = ''.join(f'IGNORED: "{what}" ({c[:7]}) changed the library without permission. This is the last version a keeper made.\n' for c, _, what in bad); parts = ('library', *(p for p in PROGRAMS if has(t, p)))
    if all(git('rev-parse', f'HEAD:{p}') == git('rev-parse', f'{t}:{p}') for p in parts) and not git('status', '--porcelain', '--', *parts): return ROOT, say
    d = os.path.join(ROOT, '.cache/library', t[:12])
    if not os.path.exists(os.path.join(d, 'whole')):
        os.makedirs(d, exist_ok=True); p = subprocess.run(['git', '-C', ROOT, 'archive', t, *parts], capture_output=True); subprocess.run(['tar', '-x', '-C', d], input=p.stdout); open(os.path.join(d, 'whole'), 'w').close()
    return d, say


def door(lines):
    """Why these may not go out, or nothing. lines: (local name, commit, name there, commit there), as git gives them."""
    no, bases, guests = [], [], False; zero = lambda c: not c.strip('0')
    for _, here, to, there in lines:
        name = to.replace('refs/heads/', '')
        if zero(here):
            if to in SHARED: no.append(f'This would delete {name}.')
            continue
        if not zero(there):
            if run('cat-file', '-e', there).returncode: no.append(f'{name} has moved on since you last looked: git fetch origin, merge, then push. Never force.'); continue
            if to in SHARED and not before(there, here): no.append(f'This would wipe out what others have pushed to {name}: git fetch origin, merge, then push. Never force.'); continue
            bases.append(git('merge-base', there, here) or there)
        span = [f'{there}..{here}'] if not zero(there) else [here, '--not', '--remotes']
        law = next((r for r in (there, 'origin/main', 'origin/library', *git('rev-list', '--max-count=1', '--boundary', *span).replace('-', '').split()[-1:]) if r and not zero(r) and has(r)), None)
        if not law: continue  # nothing is locked there yet
        ok = keepers(law)
        fresh = set(git('rev-list', here, '--not', '--remotes').split()); guests |= not me() & ok
        for c, who, user, what in changes(*span):
            if c in fresh and me() and who and not who & me(): no.append(f'{c[:7]} "{what}" is signed by another session. Sign with your own: a Claude-Session line copied from the log says somebody else did it.')
            elif c in fresh and not me() and who & ok: no.append(f'{c[:7]} "{what}" changes the library in the name of a keeper, and nothing here says you are that session.')
            elif not user and not who & ok: no.append(f'{c[:7]} "{what}" changes the library ({", ".join(sorted({p for p in git("show", "--format=", "--name-only", "-m", "--first-parent", c).split(chr(10)) if guarded(p)})[:3])}) and {"its session is not a keeper" if who else "does not say which session made it"}.')
    if any('changes the library' in n and 'in the name' not in n for n in no): no.append('Only the user and the sessions in library/KEEPERS.md change it. Nothing was pushed. Take those files out of your commits (git checkout origin/main -- THEM) and leave what you know as a proposal: node studio.mjs learn')
    if no: return no
    for here in {l[1] for l in lines if not zero(l[1])}:  # what goes out is what is checked, not what happens to be on disk
        env = {**os.environ, 'LIBRARY_BASE': ' '.join(bases), **({'LIBRARY_GUEST': '1'} if guests else {})}; env.pop('GIT_DIR', None); same = git('rev-parse', 'HEAD') == here and not git('status', '--porcelain', '-uno'); at = ROOT; t = None
        if not same: t = tempfile.mkdtemp(); at = os.path.join(t, 'w'); run('worktree', 'add', '-q', '--detach', at, here)
        if os.path.exists(os.path.join(at, 'tools/library.py')): r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/library.py'), '--check'], capture_output=True, text=True, env={**env, 'LIBRARY_ROOT': at}); no += [] if r.returncode == 0 else (r.stdout or r.stderr).strip().split('\n')[-20:]
        if t: run('worktree', 'remove', '--force', at); subprocess.run(['rm', '-rf', t])
    return no


if __name__ == '__main__':
    if sys.argv[1:2] == ['door']:
        no = door([l.split() for l in sys.stdin if len(l.split()) == 4])
        if no: print('\n'.join(no) + '\nNot pushed.'); sys.exit(1)
    elif sys.argv[1:2] == ['home']: print(home()[0])
    else:
        t, bad = truth(); print(f'{ref()}: the version that counts is {git("log", "-1", "--format=%h, %ar, %s", t)}'); print('\n'.join(f'without permission: {c[:7]} {what}' for c, _, what in bad) or 'nothing came in without permission')
