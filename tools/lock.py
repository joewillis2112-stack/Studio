"""Who may change the library, and which version of it counts.
Nobody changes it but the user and the session that is its bookkeeper (library/KEEPERS.md; the role passes on the user's word, library/HANDOFF.md). Words alone don't hold (a rule in plain view is broken a third of the time), so it is checked twice: at the door, before a push, and by everybody who reads, so that a change without permission has no effect on anyone. Inside Claude Code the platform helps: .claude/settings.json refuses edits to library/ and asks the user about the rest.

  lock.py door     before a push; tools/hooks/pre-push hands over git's lines
  lock.py          the version that counts here, and anything that came in without permission

A session is known by the `Claude-Session:` line its commits carry; a commit made on github.com that names no session is the user's. The list of keepers is always read from what was there before the change, so nobody lets themselves in."""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.environ.get('LIBRARY_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PROGRAMS = tuple('tools/' + p for p in ('library.py', 'learn.py', 'gate.py', 'backup.py', 'lock.py', 'spark.py', 'meaning.py', 'meaning.bin'))
GUARDED = ('library', *PROGRAMS, 'tools/test_library.py', 'tools/test_lock.py', 'tools/test_gate.py', 'tools/test_backup.py', 'tools/strangers.tsv', 'tools/said.tsv', 'tools/blank.py', 'tools/hooks', 'CLAUDE.md', '.claude')
KEEPERS, SHARED = 'library/KEEPERS.md', ('refs/heads/main', 'refs/heads/backup')
KEEP = set()  # who keeps it now, once truth() has looked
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


def signed(c, mail, who, what):
    """(session, made by the user on github.com, subject). A pull request merged there carries GitHub's name, whoever wrote what is in it."""
    web = mail == 'noreply@github.com'; who = ids(who) | (ids(git('show', '-s', '--format=%B', c)) if web else set()); return who, web and not who, what


def look(commits):
    """{commit: what everything guarded looks like there}, all asked at once."""
    if not commits: return {}
    r = subprocess.run(['git', '-C', ROOT, 'cat-file', '--batch-check=%(objectname)'], input=''.join(f'{c}:{p}\n' for c in commits for p in GUARDED), capture_output=True, text=True).stdout.split('\n'); n = len(GUARDED)
    return {c: tuple(x if len(x) == 40 else '' for x in r[i * n:i * n + n]) for i, c in enumerate(commits)}


def handover(c, was, who):
    """One session takes the bookkeeper's role on the user's word: nothing guarded changes but the table, and in it only this: its own row, with what the user said, in place of the one that was there."""
    if len(who) != 1 or git('diff', '--name-only', was, c, '--', *GUARDED).split('\n') != [KEEPERS]: return False
    d = [l for l in git('diff', '-U0', was, c, '--', KEEPERS).split('\n') if re.match(r'[+-](?![+-]{2} )', l)]; new = [l for l in d if l.startswith('+|')]
    return len(new) == 1 and ids(new[0]) == who and bool(re.search(r'\| "[^"]+\s[^"]+" \(the user\) \|$', new[0])) and keepers(c) == who and all(re.match(r'\+\||-\| (?:session|cse)_|\+- (?:session|cse)_\w+, |[+-]$', l) for l in d)


def history(ref):
    """{commit: (parents, e-mail, session, subject)} as far as this copy goes, parents first and older before newer; and the commits where it was cut off.
    A new session's copy is a short one: git shows its oldest commits as if they had no parents. Where the parents are here all the same, they count; or an older library that somebody merged back looks like the beginning of everything (2026-12-29)."""
    H, when = {}, {}; f = os.path.join(ROOT, git('rev-parse', '--git-path', 'shallow')); cut = set(open(f).read().split()) if os.path.isfile(f) else set()
    for n, l in enumerate(git('log', '--topo-order', '--format=%H%x09%P%x09%ct%x09%ce%x09%(trailers:key=Claude-Session,valueonly,separator=%x2C)%x09%s', ref).split('\n')):
        if l: c, p, t, mail, who, what = (l.split('\t', 5) + [''] * 5)[:6]; H[c] = (p.split(), mail, who, what); when[c] = (int(t), -n)
    for c in cut & set(H): H[c] = ([l[7:] for l in git('cat-file', 'commit', c).split('\n\n')[0].split('\n') if l.startswith('parent ') and l[7:] in H], *H[c][1:])
    out = {}
    for c in sorted(H, key=when.get):
        todo = [c]
        while todo:
            if todo[-1] in out: todo.pop(); continue
            wait = [p for p in H[todo[-1]][0] if p in H and p not in out]
            if wait: todo += wait
            else: x = todo.pop(); out[x] = H[x]
    return out, {c for c in cut & set(H) if not H[c][0]}


def judge(ref):
    """(the newest version that counts, [changes without permission that nobody has dealt with], who keeps it now).
    What is judged is what the library looks like after each commit, not only what a commit says it touched: a merge can put an older library back, or drop one side's words, without a line of its own to show for it."""
    H, cut = history(ref); r = subprocess.run(['git', '-C', ROOT, 'cat-file', '--batch-check=%(objectname)'], input=''.join(f'{c}:{KEEPERS}\n' for c in H), capture_output=True, text=True).stdout.split('\n'); locked = [c for c, x in zip(H, r) if len(x) == 40]
    if not locked: return ref, [], set()
    S = look(list(H)); seal = locked[0]; right, dirt, age, law, turn = {}, {}, {}, {}, {}
    for i, (c, (parents, mail, who, what)) in enumerate(H.items()):
        if c == seal or c in cut and c in locked: right[c], dirt[c], age[c], law[c] = c, {}, i, keepers(c); continue  # where the lock begins, or where this copy does
        P = [p for p in parents if p in right]
        if not P: continue  # beside the lock, from before it was there: nobody needed permission yet. Whoever merges it in answers for it
        best = max((right[p] for p in P), key=age.get); law[c] = law[max(P, key=lambda p: (age[right[p]], turn.get(p, 0)))]; turn[c] = max(turn.get(p, 0) for p in P); bad = {k: v for p in P for k, v in dirt[p].items()}; now = S[c]
        if now == S[best]: right[c], dirt[c] = best, {}; continue  # everything is as it should be, whoever saw to that
        if any(now == S[p] and right[p] == best for p in P): right[c], dirt[c] = best, bad; continue  # it leaves things as they were
        who, user, what = signed(c, mail, who, what); kept = {k: v for k, v in bad.items() if not any(k.startswith(d) for d in dealt(c))}
        one = next((p for p in P if right[p] == best), P[0])
        if user or who & law[c]: law[c] = keepers(c) if KEEPERS in git('diff', '--name-only', one, c, '--', KEEPERS) else law[c]
        elif len(P) == 1 and handover(c, one, who): law[c], turn[c] = who, i  # (also when something is out of order: that may be why somebody new is needed)
        else: kept[c] = (who, what)
        if not kept: right[c], age[c] = c, i
        else: right[c] = best
        dirt[c] = kept
    end = git('rev-parse', ref); return (right[end], [(k, *v) for k, v in dirt[end].items()], law[end]) if end in right else (seal, [], law[seal])


def ref():
    """Where the newest version made with permission is: main, or the last backup (tools/backup.py), if main ever loses the library or gets an older one."""
    R = [r for r in ('origin/main', 'origin/backup') if has(r)]
    if len(R) < 2 or git('rev-parse', R[0]) == git('rev-parse', R[1]): return R[0] if R else 'HEAD'
    a, b = (judge(r)[0] for r in R); return R[1] if a != b and before(a, b) else R[0]


def me(): return ids(os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', ''))  # set by Claude Code in cloud sessions, for links back to the session
def keeper(): truth(); return bool(me() & KEEP)  # by the list that counts, not by the list as somebody may have left it


def truth():
    """judge(), on both shared branches, remembered until one of them moves."""
    now = ' '.join(git('rev-parse', '--verify', '-q', r) or '-' for r in ('origin/main', 'origin/backup', 'HEAD')); f = os.path.join(ROOT, git('rev-parse', '--git-path', 'studio-truth') or '.git/studio-truth')
    try: old = json.load(open(f))
    except (OSError, ValueError): old = {}
    global KEEP
    if old.get('at') == now and 'law' in old: KEEP = set(old['law']); return old['truth'], old['bad']
    r = ref(); t, bad, KEEP = judge(r); was = old.get('truth')
    for o in ('origin/main', 'origin/backup'):
        if o != r and has(o): bad += [x for x in judge(o)[1] if x[0] not in {y[0] for y in bad}]
        elif o != r and git('log', '-1', '--full-history', '--format=%H', o, '--', KEEPERS): bad.append((git('rev-parse', o), [], f'{o[7:]} has lost the library: somebody merged and kept only their own side'))
    tips = {o: git('rev-parse', '--verify', '-q', o) for o in ('origin/main', 'origin/backup')}
    for o, now_ in tips.items():
        if (then := (old.get('tips') or {}).get(o)) and now_ and run('cat-file', '-e', then).returncode == 0 and not before(then, now_): bad.append((now_, [], f'{o[7:]} was rewritten: what was there last time ({then[:7]}) is no longer part of it'))
    if was and run('cat-file', '-e', was).returncode == 0 and not any(before(was, o) for o in ([o for o in tips if tips[o]] or ['HEAD'])): t = was
    try: json.dump(dict(at=now, law=sorted(KEEP), tips=tips, truth=t, bad=[(b[0], sorted(b[1]), b[2]) for b in bad]), open(f, 'w'))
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
        if to == SHARED[1] and not me() & (judge('origin/main')[2] if has('origin/main') else keepers(here)): no.append('Only the bookkeeper adds to the backups: node studio.mjs keeper backup'); continue
        span = [f'{there}..{here}'] if not zero(there) else [here, '--not', '--remotes']
        if not has(here):
            if to in SHARED and not zero(there) and has(there): no.append(f'This would take the library off {name}. A merge that kept only your side does that: git merge --abort, or git reset --hard to before it, then git merge again, and keep theirs for library/, tools/, CLAUDE.md and .claude/.')
            continue  # nothing is locked there yet
        known = {b[0] for r in {there, 'origin/main', 'origin/backup'} if not zero(r) and has(r) for b in judge(r)[1]}; law = next((r for r in (there, 'origin/main', 'origin/backup') if not zero(r) and has(r)), None); ok = judge(law)[2] if law else keepers(here); _, bad, ok2 = judge(here); ok = ok | ok2
        fresh = set(git('rev-list', here, '--not', '--remotes').split()); guests |= not me() & ok
        for c, who, what in bad:
            if c not in known: no.append(f'{c[:7]} "{what}" changes the library ({", ".join(sorted({p for p in git("show", "--format=", "--name-only", "-m", "--first-parent", c).split(chr(10)) if guarded(p)})[:3]) or "an older one than there is"}) and {"its session is not the bookkeeper" if who else "does not say which session made it"}.' + (' It is a merge: what you want in library/, tools/, CLAUDE.md and .claude/ is theirs, not yours.' if len(git('rev-list', '--parents', '-1', c).split()) > 2 else ''))
        for l in git('log', '--format=%H%x09%ce%x09%(trailers:key=Claude-Session,valueonly,separator=%x2C)%x09%s', *span, '--', *GUARDED).split('\n'):
            c, mail, who, what = (l + '\t\t\t').split('\t')[:4]
            if c not in fresh: continue
            who, user, what = signed(c, mail, who, what)
            if me() and who and not who & me(): no.append(f'{c[:7]} "{what}" is signed by another session. Sign with your own: a Claude-Session line copied from the log says somebody else did it.')
            elif not me() and who & ok: no.append(f'{c[:7]} "{what}" changes the library in the name of a keeper, and nothing here says you are that session.')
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
