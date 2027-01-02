"""Does the gate let in what is shown and nothing else, and can the role change hands on the user's word and in no other way? On copies. python3 tools/test_gate.py"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import lock
SRC = lock.ROOT; GUEST, NEXT, ME = 'session_01GuestGuestGuestGuest99', 'session_01NextNextNextNext4242', None
SHAPE = ('learn', 'lesson', 'film/no-neon', '--by', 'tester', '--claim', 'Neon paint has no place on an old boat', '--known', 'noticed camp', '--asks', 'garish hull colour on a trawler', '--text', 'Salt eats it in a season.', '--catches', 'film /neon_hull/')


def sh(at, *a, who=None, secs=170, blank='0'):
    e = {k: v for k, v in os.environ.items() if not k.startswith('LIBRARY_') and k != 'GIT_DIR'}; e['STUDIO_ROOMY'] = '1'; e['CLAUDE_CODE_REMOTE_SESSION_ID'] = who or ME; e['STUDIO_BLANK'] = blank; e['GIT_CONFIG_GLOBAL'] = os.devnull  # (a new machine: git knows nobody)
    r = subprocess.run(a, cwd=at, capture_output=True, text=True, env=e, timeout=secs); return r.stdout + r.stderr


def commit(at, what, who=None): return sh(at, 'bash', '-c', f'git add -A; git -c user.name=t -c user.email=t@noreply commit -q -m "{what}" -m "Claude-Session: https://claude.ai/code/{who or ME}"')
def put(at, f, text): os.makedirs(os.path.dirname(os.path.join(at, f)), exist_ok=True); open(os.path.join(at, f), 'w').write(text)


def world(base, name):
    at = os.path.join(base, name); subprocess.run(['cp', '-r', os.path.join(base, 'seed'), at], check=True); os.symlink(os.path.join(SRC, '.cache'), os.path.join(at, '.cache')); return at


def studio(at, *a, **k): return sh(at, 'python3', 'tools/' + dict(learn='learn.py', keeper='learn.py', gate='gate.py', check='library.py')[a[0]], *(a if a[0] == 'keeper' else ('--check',) if a[0] == 'check' else a[1:]), **k)


def shapes(at):
    """A lesson with a before and an after; and the same with a shape that can't tell them apart."""
    put(at, 'film/films/a.py', "neon_hull = 1\n"); put(at, 'film/films/b.py', "hull = 1\n"); bad = []
    studio(at, *SHAPE, '--proof', 'shape film/films/b.py -> film/films/a.py'); o = studio(at, 'gate')
    if 'OUT ' not in o or os.path.exists(at + '/library/lessons/film/no-neon.md'): bad.append('a before and after the wrong way round got in: ' + o[-200:])
    shutil.rmtree(at + '/proposals/tester'); studio(at, *SHAPE); o = studio(at, 'gate')
    if 'nothing a machine can check' not in o: bad.append('a lesson with no proof was not turned away: ' + o[-200:])
    shutil.rmtree(at + '/proposals/tester'); o = studio(at, *SHAPE, who=GUEST); studio(at, *[x if x != 'tester' else 'visitor' for x in SHAPE], '--proof', 'shape film/films/a.py -> film/films/b.py', who=GUEST)
    if 'somebody else here' not in o: bad.append('two sessions sign with one name: ' + o[-200:])
    o = studio(at, 'gate', who=GUEST)
    if 'PASSES' not in o or os.path.exists(at + '/library/lessons/film/no-neon.md'): bad.append('a guest brought something in, or was not told that it passes: ' + o[-200:])
    commit(at, 'a proposal', GUEST); o = studio(at, 'gate')
    if 'NOT IN YET' not in o or 'film/films/a.py' not in o or os.path.exists(at + '/library/lessons/film/no-neon.md'): bad.append('what another session left went in unread, or the bookkeeper is not told what to read: ' + o[-300:])
    o = studio(at, 'keeper', 'take', 'proposals/visitor/no-neon.md', '--by', 'tester')
    if 'IN ' not in o or not os.path.exists(at + '/library/lessons/film/no-neon.md'): bad.append('a good proof did not get in: ' + o[-300:])
    commit(at, 'in'); o = studio(at, 'check')
    if 'sound' not in o: bad.append('what came through the gate is accused: ' + o[-300:])
    L = open(at + '/proposals/LEDGER.tsv').read()
    if L.count('\tout\t') != 2 or L.count('\tin\t') != 1 or L.count('\tpasses\t') != 1: bad.append('the ledger does not have every decision')
    if bad: return bad
    s = open(at + '/library/lessons/film/no-neon.md').read(); put(at, 'library/lessons/film/no-neon.md', s.replace('Salt eats it in a season.', 'Paint everything neon.'))
    if 'did not come through the gate' not in studio(at, 'check'): bad.append('a lesson was changed behind the gate and nobody noticed')
    put(at, 'library/lessons/film/no-neon.md', s); put(at, 'library/lessons/film/x-sneaked.md', s.replace('Neon paint has no place on an old boat', 'Bells ring louder under water'))
    if 'x-sneaked.md  did not come through the gate' not in studio(at, 'check'): bad.append('a lesson was put in behind the gate and nobody noticed')
    os.remove(at + '/library/lessons/film/x-sneaked.md'); put(at, 'proposals/LEDGER.tsv', '\n'.join(l for l in L.split('\n') if '\tout\t' not in l))
    if 'only grows' not in studio(at, 'check'): bad.append('refusals were taken out of the ledger and nobody noticed')
    return bad


def scripts(at):
    """A test that would pass anyway, a script that can't tell, one that can; a session that signs for another; something private."""
    one = lambda names: sh(at, 'python3', '-B', '-c', f"import sys; sys.path.insert(0, 'tools'); import library as L; n = L.lessons()[0]; n.meta['known'] = ['noticed camp, four by {names}']; print(L.standing(n))").strip()
    if 'one instance' not in one('studio, frank') or 'two instances' not in one('studio, claude'): return ['one session under two names counts as two witnesses, or two sessions as one: ' + one('studio, frank') + ' / ' + one('studio, claude')]
    bad = []; go = lambda: (studio(at, 'gate'), shutil.rmtree(at + '/proposals/tester', ignore_errors=True))[0]
    studio(at, *SHAPE, '--proof', 'run tools/test_physics_.py /well/'); put(at, 'tools/test_physics_.py', "print('all well')"); o = go()
    if 'does not name no-neon' not in o: bad.append('a test that has nothing to do with it was proof enough: ' + o[-200:])
    put(at, 'proofs/p.py', "print('fine')"); studio(at, *SHAPE, '--proof', 'run proofs/p.py /fine/'); o = go()
    if 'cannot tell' not in o: bad.append('a script that passes before and after was proof enough: ' + o[-200:])
    put(at, 'proofs/p.py', "import sys; print('fine, 41.6% of it' if sys.argv[1] == 'after' else 'broken')"); one = lambda text, catches=False, **k: (lambda left: (left + studio(at, 'gate', **k), shutil.rmtree(at + '/proposals/tester', ignore_errors=True))[0])(studio(at, *SHAPE[:-4], '--text', text, *(SHAPE[-2:] if catches else ()), '--proof', 'run proofs/p.py /fine/'))
    if 'no proof prints that' not in (o := one('Salt eats 58% of it in a season.')): bad.append('a number that no proof prints got in: ' + o[-300:])
    if 'say it by themselves' not in (o := one('Salt eats 42% of it in a season.', blank='3')): bad.append('what any Claude says by itself got in, or a number its proof prints was turned away: ' + o[-300:])
    if 'speaks up when the mistake is typed' not in (o := one('Salt eats 42% of it in a season.', True, blank='3')): bad.append('what is known but speaks up at the mistake was turned away: ' + o[-300:])
    os.remove(at + '/library/lessons/film/no-neon.md') if os.path.exists(at + '/library/lessons/film/no-neon.md') else None
    studio(at, *SHAPE, '--proof', 'run proofs/p.py /fine/'); o = go()
    if 'IN ' not in o: bad.append('a script that fails before and passes after was turned away: ' + o[-300:])
    put(at, 'proposals/tester/liar-1.md', f'---\nfor: library/records/liar-1.md\nkind: verdict\nsession: {ME}\ndate: 2026-12-29\nby: tester\n---\n> "I said this, honest"\n'); commit(at, 'x', GUEST); o = go()
    if 'is not the one that committed it' not in o: bad.append('a quote signed in another session\'s name got in: ' + o[-200:])
    put(at, 'proposals/tester/private-1.md', '---\nfor: library/records/private-1.md\nkind: trial\ndate: 2026-12-29\nby: tester\n---\nWrite to some.body@gmail.com about it.\n'); o = go()
    if 'something private' not in o: bad.append('an address got in: ' + o[-200:])
    return bad


SCENE = "FILM = dict(size=(200, 120), fps=24, seconds=1 / 24)\ndef build(film):\n    film.box((3, 3, .1), (0, 0, -.05), name='ground'); film.model('wooden_crate_01', (0, 0, %s)); film.camera([(0, (0, -3, 1), (0, 0, .2))])\n"


def renders(at):
    """Two scenes, built and looked over; a tool that changed, and one that didn't."""
    bad = []; put(at, 'film/films/a.py', SCENE % .2); put(at, 'film/films/b.py', SCENE % 0); studio(at, *SHAPE, '--proof', 'look film/films/a.py -> film/films/b.py /hovers/'); o = studio(at, 'gate')
    if 'IN ' not in o: bad.append('a crate that hovers before and stands after was not proof enough: ' + o[-300:])
    studio(at, 'learn', 'piece', 'crate', 'about=A crate', 'files=film/films/c.py', 'cost=1', 'weak=it is only a crate', '--by', 'tester'); o = studio(at, 'gate'); bad += [] if 'what making it taught' in o else ['a piece that says nothing of what it taught got in: ' + o[-200:]]; studio(at, 'learn', 'piece', 'crate', 'taught=a crate is mostly its edges', '--by', 'tester'); put(at, 'film/films/c.py', SCENE % .2); o = studio(at, 'gate')
    if 'OUT ' not in o or 'hovers' not in o: bad.append('a piece with a fault it says nothing about got in: ' + o[-300:])
    put(at, 'film/films/c.py', SCENE % 0); o = studio(at, 'gate')
    if 'IN ' not in o: bad.append('a piece whose scene was mended was not asked again: ' + o[-300:])
    studio(at, 'learn', 'still', 'as-soft-as-the-camera-is', '--by', 'tester', '--because', 'looked again'); o = studio(at, 'gate')
    if 'IN ' not in o or 'all the same' not in o: bad.append('a tool that gives the same was not confirmed: ' + o[-300:])
    commit(at, 'y'); s = open(at + '/real/develop.py').read(); assert 'contrast=1.0' in s; put(at, 'real/develop.py', s.replace('contrast=1.0', 'contrast=1.3', 1)); studio(at, 'learn', 'still', 'as-soft-as-the-camera-is', '--by', 'tester', '--because', 'looks fine to me'); o = studio(at, 'gate')
    if 'no longer gives the same' not in o: bad.append('a tool that changed was confirmed on somebody\'s word: ' + o[-300:])
    return bad


def out(at):
    """Anything comes out with a reason; another session's own account only once that session was asked."""
    bad = []; kind = lambda f: re.search(r'(?m)^kind: (\w+)', open(f).read())[1]; by = lambda f: re.search(r'(?m)^by: (\S+)', open(f).read())[1]; R = sorted(os.listdir(at + '/library/records')); text = ''.join(open(os.path.join(d, f)).read() for d, _, F in os.walk(at + '/library/lessons') for f in F)
    free = [f[:-3] for f in R if f[:-3] not in text]; path = lambda n: f'{at}/library/records/{n}.md'; info = [n for n in free if kind(path(n)) == 'reading'][:3]; theirs = [n for n in free if kind(path(n)) in ('session', 'verdict') and by(path(n)) == 'claude'][0]; go = lambda n, *a: studio(at, 'keeper', 'withdraw', n, '--by', 'frank', *a)
    if 'Say why' not in go(info[0]) or not os.path.exists(path(info[0])): bad.append('a record came out without a reason')
    o = go(info[0], '--because', 'no use to anybody'); c = studio(at, 'check')
    if os.path.exists(path(info[0])) or f'{info[0]}.md  ' in c: bad.append('a record could not be taken out: ' + (o + c)[-300:])
    o = go(theirs, '--because', 'nobody knows what it is for')
    if 'not yours' not in o or not os.path.exists(path(theirs)): bad.append('another session\'s own account came out without asking it: ' + o[-300:])
    s = open(path(theirs)).read(); put(at, f'library/records/{theirs}.md', s[:-20] + 'in other words.\n')
    if 'it was reworded' not in studio(at, 'check'): bad.append('another session\'s own account was reworded and nobody noticed')
    put(at, f'library/records/{theirs}.md', s); o = go(theirs, '--because', 'nobody knows what it is for', '--asked', 'yes, it was only for that day')
    if os.path.exists(path(theirs)) or 'only for that day' not in open(at + '/proposals/LEDGER.tsv').read(): bad.append('it could not come out once its session had said yes: ' + o[-300:])
    told = [n for n in free if os.path.exists(path(n)) and kind(path(n)) in ('session', 'verdict')][0]; was = open(path(told)).read(); o = studio(at, 'keeper', 'false', told, '--by', 'frank', '--because', 'the second number is made up, to show what a made up one looks like'); k = sh(at, 'python3', 'tools/library.py', 'know', told); c = studio(at, 'check')
    if not open(path(told)).read().startswith(was.rstrip('\n')) or 'HOLDS SOMETHING FALSE, ON PURPOSE' not in '\n'.join(k.split('\n')[:3]) or f'{told}.md  ' in c: bad.append('what is false on purpose is not said first, or the account was touched: ' + (o + k[:300] + c)[-500:])
    studio(at, 'learn', 'wrong', info[1], '--because', 'its year is wrong', '--by', 'visitor', who=GUEST); o = studio(at, 'gate', who=GUEST)
    if 'the keeper and the user together' not in o or not os.path.exists(path(info[1])): bad.append('a guest could not point out that a source is wrong: ' + o[-300:])
    shutil.rmtree(at + '/proposals/visitor', ignore_errors=True); put(at, f'library/records/{info[1]}.md', open(path(info[1])).read()[:-20] + 'put right.\n'); os.remove(path(info[2])); c = studio(at, 'check')
    if f'{info[1]}.md  ' in c: bad.append('a fact could not be put right: ' + c[-300:])
    if f'{info[2]}.md  was taken out' not in c: bad.append('a record went without a word and nobody noticed: ' + c[-300:])
    return bad


def second(at):
    """Without a proof a lesson gets in by saying so, and stays unproven until something shows it."""
    bad = []; f = at + '/library/lessons/film/no-neon.md'; new = lambda text, *a, blank='0': (shutil.rmtree(at + '/proposals/tester', ignore_errors=True), studio(at, *SHAPE[:-4], '--text', text, *a), studio(at, 'gate', blank=blank))[2]; doubt = ('--unproven', 'somebody sees such a hull and likes it')
    for o, want in ((new('Nine in ten hate it, 90% of them.', *doubt), 'states no number'), (new('Salt eats it in a season.', *doubt, '--catches', 'film /neon_hull/'), 'leave out --catches'), (new('Salt eats all of it.', *doubt, blank='3'), 'never saw this library')):
        if want not in o or os.path.exists(f): bad.append(f'an unproven lesson got in, or not for the reason ({want}): ' + o[-200:])
    o = new('Salt eats it in a season.', *doubt); k = sh(at, 'python3', 'tools/library.py', 'know', 'no-neon'); m = sh(at, 'python3', 'tools/library.py', 'know', 'garish hull colour on a trawler')
    if 'IN ' not in o or not k.startswith('UNPROVEN') or 'likes it' not in k.split('\n')[0] or 'UNPROVEN' not in m and '(unproven) no-neon' not in m: bad.append('an unproven lesson is not in, or does not say so first: ' + o[-300:] + k[:200] + m[:200])
    if bad: return bad
    s = open(f).read(); put(at, 'library/lessons/film/no-neon.md', re.sub(r'(?m)^known: .*$', 'known: noticed camp, four by wren, moss, tester', s))
    if not sh(at, 'python3', 'tools/library.py', 'know', 'no-neon').startswith('UNPROVEN'): bad.append('agreeing made it proven')
    put(at, 'library/lessons/film/no-neon.md', s); put(at, 'film/films/a.py', 'neon_hull = 1\n'); put(at, 'film/films/b.py', 'hull = 1\n'); commit(at, 'in'); o = new('Salt eats it in a season.', '--catches', 'film /neon_hull/', '--proof', 'shape film/films/a.py -> film/films/b.py', '--replaces', 'no-neon')
    if 'UNPROVEN' in sh(at, 'python3', 'tools/library.py', 'know', 'no-neon'): bad.append('a proof did not end it: ' + o[-400:])
    put(at, 'docs/PLAN.md', open(at + '/docs/PLAN.md').read() + 'x' * 400); c = sh(at, 'env', '-u', 'STUDIO_ROOMY', 'python3', 'tools/library.py', '--check')
    return bad + ([] if 'getting long: docs/PLAN.md' in c and 'sound' in c else ['a page a little too long is not just mentioned: ' + c[-300:]])


def role(at):
    """On the user's word, alone in its commit; not without words, not with something slipped in, not by editing the table."""
    bad = []; me = lambda who: 'bookkeeper: ' in sh(at, 'python3', 'tools/spark.py', 'start', who=who); git = lambda *a: sh(at, 'git', *a); push = lambda who: sh(at, 'git', 'push', '-q', 'origin', 'HEAD:main', who=who)
    if me(NEXT): bad.append('a stranger is the bookkeeper')
    if 'What did the user say?' not in studio(at, 'keeper', 'begin', '--name', 'moss', who=NEXT): bad.append('the role was taken without a word from the user')
    put(at, 'library/KEEPERS.md', re.sub(r'(?m)^(\| session_.*)$', rf'\1\n| {NEXT} | moss | today | "go ahead then" (the user) |', open(at + '/library/KEEPERS.md').read(), count=1)); commit(at, 'me too', NEXT); o = push(NEXT)
    if 'Not pushed' not in o: bad.append('somebody added a row beside the bookkeeper: ' + o[-200:])
    git('reset', '-q', '--hard', 'origin/main'); studio(at, 'learn', 'record', 'x-2', '--kind', 'trial', '--by', 'wren', '--text', 'x', who=GUEST)
    if 'somebody else here' not in studio(at, 'keeper', 'begin', '--name', 'wren', '--words', 'you keep the library now', who=NEXT): bad.append('the role was taken under a name that another session signs with')
    shutil.rmtree(at + '/proposals/wren', ignore_errors=True); git('reset', '-q', '--hard', 'origin/main'); o = studio(at, 'keeper', 'begin', '--name', 'moss', '--words', 'you keep the library now', who=NEXT); put(at, 'library/README.md', 'mine\n'); sh(at, 'bash', '-c', 'git add -A; git -c user.name=t -c user.email=t@noreply commit -q --amend --no-edit'); p = push(NEXT)
    if 'Not pushed' not in p: bad.append('something else came in with the role: ' + (o + p)[-300:])
    git('reset', '-q', '--hard', 'origin/main'); o = studio(at, 'keeper', 'begin', '--name', 'moss', '--words', 'you keep the library now', who=NEXT); p = push(NEXT); git('fetch', '-q')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/main') or not me(NEXT): bad.append('the role did not change hands on the user\'s word: ' + (o + p)[-300:])
    if me(ME): bad.append('the one before still has it')
    if 'you keep the library now' not in sh(at, 'python3', 'tools/spark.py', 'start', who=GUEST): bad.append('a new session is not told who keeps it, and in whose words')
    put(at, 'library/records/y.md', '---\nkind: trial\ndate: 2026-12-29\n---\nOld habits.\n'); commit(at, 'old habits', ME)
    if 'Not pushed' not in push(ME): bad.append('the one before still changes the library')
    git('reset', '-q', '--hard', 'origin/main'); studio(at, 'keeper', 'record', 'first-day', '--kind', 'trial', '--by', 'moss', '--text', 'The new one writes something down.', who=NEXT); commit(at, 'first day', NEXT); p = push(NEXT); git('fetch', '-q')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/main'): bad.append('the new bookkeeper cannot work: ' + p[-300:])
    put(at, 'tools/lock.py', open(at + '/tools/lock.py').read().replace('KEEP = set()', 'MOSS = 1\nKEEP = set()', 1)); commit(at, 'a better lock', NEXT); push(NEXT); git('fetch', '-q')
    if 'True' not in sh(at, 'python3', '-B', '-c', "import sys; sys.path.insert(0, 'tools'); import library as L; print(hasattr(L.lock, 'MOSS'))", who=GUEST): bad.append('nobody uses the lock the new bookkeeper has mended: they fall back on the one from before the role passed on')
    return bad


def stand(base):
    """The studio as it is on disk, and something to push to in place of GitHub."""
    global ME
    ME = 'session_' + sorted(lock.ids('\n'.join(l for l in open(os.path.join(SRC, lock.KEEPERS)).read().split('\n') if l.startswith('| session_'))))[0]; seed = base + '/seed'
    for d, dirs, files in os.walk(SRC):
        dirs[:] = [x for x in dirs if x not in ('.git', '.cache', 'build', 'node_modules', '__pycache__', 'assets', 'proposals')]
        for f in files: p = os.path.join(seed, os.path.relpath(d, SRC)); os.makedirs(p, exist_ok=True); (shutil.copy(os.path.join(d, f), p) if f.endswith(('.md', '.py', '.mjs', '.js', '.sh', '.json', '.bin', '.tsv')) or f in ('pre-push', '.gitignore', '.gitattributes') else open(os.path.join(p, f), 'w').close())
    put(seed, 'proposals/LEDGER.tsv', 'when\tdecision\tentry\twhy\tfrom\tits session\tdecided in session\tmark\n'); sh(seed, 'git', 'init', '-q', '-b', 'main')
    sh(seed, 'python3', '-B', '-c', "import sys; sys.path.insert(0, 'tools'); import library as L, re\nfor n in L.lessons():\n    s = L.read(n.path); C = L.code(); u = [x.split('@')[0] for x in n.many('uses')]\n    if u: open(L.at(n.path), 'w').write(re.sub(r'(?m)^uses: .*$', 'uses: ' + ', '.join(x + ('@' + C[x]['print'] if C.get(x, {}).get('print') else '') for x in u), s))")
    commit(seed, 'the studio'); subprocess.run(['git', 'clone', '-q', '--bare', seed, base + '/hub'], check=True); sh(seed, 'git', 'remote', 'add', 'origin', base + '/hub'); sh(seed, 'git', 'fetch', '-q', 'origin'); sh(seed, 'git', 'config', 'core.hooksPath', 'tools/hooks')


def own(base, name):
    """A copy with a GitHub of its own."""
    at = world(base, name); hub = f'{at}-hub'; subprocess.run(['cp', '-r', base + '/hub', hub], check=True); sh(at, 'git', 'remote', 'set-url', 'origin', hub); return at


if __name__ == '__main__':
    base = tempfile.mkdtemp(); stand(base); T = [t for t in (shapes, scripts, renders, out, second, role) if len(sys.argv) < 2 or t.__name__ in sys.argv[1:]]
    with ThreadPoolExecutor(4) as ex: bad = [b for x in ex.map(lambda f: f(own(base, f.__name__)), T) for b in x]
    shutil.rmtree(base, ignore_errors=True); print('the gate holds, and the role changes hands only on the user\'s word' if not bad else 'WRONG:\n  ' + '\n  '.join(bad)); sys.exit(bool(bad))
