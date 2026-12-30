"""Does the work get better? The same ten jobs, done by new instances with the library as it is, as it was, or without one; what comes out is drawn and scored. Nothing here asks what the library knows, only what is made.

  python3 tools/bench.py make RUN COMMIT [--without] [--only tea,ferry]     ten new instances, one job each, in throwaway copies. --without: the same kits and no library
  python3 tools/bench.py score RUN [--only ...] [--alone] [--caught]         draws what they wrote, scores it, and adds a line for each to library/bench/LOG.tsv. --model opus with make: who makes it
  python3 tools/bench.py compare now none                                   job against job over all rounds (RUN is NAME.1, NAME.2 ...), with how sure that is
  python3 tools/bench.py duel RUN RUN [--viewers 1]                         the two pictures of each job side by side: which would a new viewer choose?
  python3 tools/bench.py noise                                              how far apart are two runs with the same library, beside two with different ones?

Four scores, none of them an opinion of whoever changed the library:
  made     it draws at all
  parts    share of what was asked for that a new viewer sees in the picture, not being told it was asked for by whom
  faults   what the look-over finds wrong (film/studio.py, ui/screen.mjs): fewer is better
  caught   photographs only: one of six, five of them real. How often new viewers pick it, times how sure they are; fewer is better. On the user's own rounds this gives their order: 94, 90, 71, 62 (the bench they found at once, the camera they had to zoom into, the shed, the cake they couldn't settle)
Tried and useless for this, 2026-12-30: three open detectors of generated images (0.49, 0.36 and 0.60 on our pictures against 139 real ones, where 0.5 is guessing) and our own statistics of colour and grain (0.49).

**What it can and can't see** (`bench.py noise`, 2026-12-30). Two runs with the same library, laid side by side, come out as far apart as two with different ones: the viewers agree with each other on nearly every pair, so each pair is one toss of a coin, whoever made it. A true 60 to 40 takes about 200 pairs to show, 70 to 30 about 50. Ten jobs, two rounds are 20. So: more makers, one viewer for each pair (--viewers 1), and no change of the library stands or falls by fewer than 50 pairs.
`faults` counts kinds, not copies: one stack of boxes that hovers was seven faults, one small button one for every screen size. `parts` counts only what was drawn; what wasn't is `made`.
The makers don't look at what they make, so this is about first drafts. Side by side the viewers agree with the user on pictures clearly apart (6 of 6) and not on neighbours (2 of 6).

It starts new sessions on the user's plan: a round of ten jobs for two libraries takes about a fifth of a five-hour window. Only when the user has said yes."""
import concurrent.futures as cf, glob, io, json, os, random, re, shutil, subprocess, sys, tempfile, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); at = lambda *p: os.path.join(ROOT, *p)
JOBS = [dict(zip(('id', 'kind', 'file', 'crowd', 'parts', 'prompt'), l.split('\t'))) for l in open(at('library/bench/prompts.tsv'), encoding='utf-8').read().strip().split('\n')[1:]]
LOG, WORK, PY = at('library/bench/LOG.tsv'), os.environ.get('BENCH_DIR') or os.path.join(tempfile.gettempdir(), 'studio-bench'), at('.cache/film/venv/bin/python')  # (not inside the repo: a session reads the CLAUDE.md of every folder above it)
HEAD = 'when\trun\tcommit\tlibrary\tjob\tmade\tparts\tfaults\tcaught\tcost\tseconds\tseen\n'
opt = lambda k, d='': sys.argv[sys.argv.index('--' + k) + 1] if '--' + k in sys.argv else d
jobs = lambda: [j for j in JOBS if not opt('only') or j['id'] in opt('only').split(',')]
TOOLS = 'Bash(node:*) Bash(python3:*) Bash(ls:*) Bash(cat:*) Bash(grep:*) Bash(sed:*) Bash(git:*) Bash(mkdir:*) Read Write Edit Glob Grep'.split()


def claude(prompt, cwd, model='sonnet', budget='1.5', tools=(), secs=900):
    """(what it said, what it cost, seconds, whether it was cut off)"""
    env = {k: v for k, v in os.environ.items() if k not in ('CLAUDE_PROJECT_DIR', 'CLAUDE_CODE_SESSION_ID')}; env['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'session_01FreshInstanceForTesting1'; t = time.time()
    try: r = subprocess.run(['claude', '-p', prompt, '--model', model, '--max-budget-usd', budget, '--permission-mode', 'acceptEdits', '--output-format', 'json', '--allowedTools', *tools], cwd=cwd, capture_output=True, text=True, timeout=secs, stdin=subprocess.DEVNULL, env=env); o = json.loads(r.stdout); o = o if isinstance(o, dict) else o[-1]
    except (subprocess.TimeoutExpired, ValueError) as x: return str(x)[:200], 0, time.time() - t, True
    said = o.get('result') or ''; return said, o.get('total_cost_usd', 0), time.time() - t, bool(re.search(r"hit your .{0,20}limit", said))


def home(commit):
    """A repo of its own for the copies to call GitHub: main there is what is being tried. (One that fetches from here gets the newest library back, and with it what was taken out.)"""
    b = os.path.join(WORK, f'home-{commit}.git')
    if not os.path.exists(b):
        c = subprocess.run(['git', '-C', ROOT, 'rev-parse', commit], check=True, capture_output=True, text=True).stdout.strip(); subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', b + '.part'], check=True); open(b + '.part/objects/info/alternates', 'w').write(at('.git/objects') + '\n')
        if os.path.exists(at('.git/shallow')): shutil.copy(at('.git/shallow'), b + '.part/shallow')
        for ref in ('main', 'backup'): subprocess.run(['git', '-C', b + '.part', 'update-ref', 'refs/heads/' + ref, c], check=True)
        os.rename(b + '.part', b)
    return b


def copy(to, commit, without):
    subprocess.run(['git', 'clone', '-q', '--branch', 'main', home(commit), to], check=True); os.makedirs(to + '/.cache')
    for x in os.listdir(at('.cache')):
        if x not in ('library', 'bench'): os.symlink(at('.cache', x), f'{to}/.cache/{x}')
    os.symlink(at('node_modules'), to + '/node_modules'); shutil.rmtree(to + '/library/bench', ignore_errors=True)  # (nobody reads what they are scored on)
    for f in ('tools/bench.py', '.claude/settings.json', *(('library', 'CLAUDE.md', '.claude') if without else ())): p = f'{to}/{f}'; (shutil.rmtree if os.path.isdir(p) else os.remove)(p) if os.path.exists(p) and (without or f == 'tools/bench.py') else None
    if without: open(to + '/CLAUDE.md', 'w').write("# Claude's Studio\n\nFilms and photographs, 3D and 2-bit games, voices and screens, made with free tools. Each kit's README says how: film/, ui/, pixel/, world/, voice/, real/. `node studio.mjs` lists the commands.\n")


def make(run, commit, without):
    out = os.path.join(WORK, run); os.makedirs(out, exist_ok=True); meta = dict(commit=subprocess.run(['git', '-C', ROOT, 'rev-parse', '--short', commit], capture_output=True, text=True).stdout.strip(), library='without' if without else 'with')
    def one(j):
        d = f'{out}/{j["id"]}'; shutil.rmtree(d, ignore_errors=True); copy(d, commit, without)
        said, cost, secs, cut = claude(f"Write {j['file']} for this: {j['prompt']}. Don't render anything, not even a still, and don't commit: only write the file. I'll look at it later. Answer in three lines at the end.", d, model=opt('model', 'sonnet'), tools=TOOLS)
        ok = os.path.exists(f'{d}/{j["file"]}'); json.dump(dict(meta, cost=cost, seconds=round(secs), cut=cut, said=said[:600]), open(d + '.json', 'w')); return j['id'], ok, cost, round(secs), cut
    home(commit)
    with cf.ThreadPoolExecutor(4) as x:
        for r in x.map(one, jobs()): print('{:11} {}  {:.2f} $  {} s{}'.format(r[0], 'written' if r[1] else 'NOTHING', r[2], r[3], '  STOPPED BY THE LIMIT' if r[4] else ''), flush=True)


KINDS = re.compile(r'hovers|passes through|deep in|sunk|disagree|hard to read|least a finger|tap flashes|wider than|too small to read|has nothing|cut off|covers|scanned clean|several things|separate things|starting blocks?|too small|in focus|shut in|error|scroll')


def kinds(text):
    """The kinds of thing the look-over finds wrong. Not how many times: a row of boxes hung a centimetre too high is one mistake."""
    K = set()
    for l in re.findall(r'look over: (?!nothing)(.*)', text):
        for p in re.split(r'; ', re.split(r'\. (?=[A-Z])', l)[0]): m = KINDS.search(p); K.add(m[0] if m else ' '.join(re.findall(r'[a-z]{3,}', re.sub(r'\([^)]*\)|"[^"]*"|\S*\d\S*', '', p.lower()))[:4]))
    return K - {''}


def small(src, dst):
    subprocess.run([PY, '-c', 'import sys; from PIL import Image; i = Image.open(sys.argv[1]).convert("RGB"); k = 1024 / max(i.size); i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS).save(sys.argv[2], "JPEG", quality=88)', src, dst], check=True)


def draw(j, d):
    """(the picture, what the look-over said)"""
    pic = d + '.jpg'
    if j['kind'] == 'screen':
        r = subprocess.run(['node', 'ui/screen.mjs', f'{d}/{j["file"]}', d + '.png', '--wait', '1500'], cwd=ROOT, capture_output=True, text=True); n = len(kinds(r.stdout))
        if os.path.exists(d + '.png'): small(d + '.png', pic)
        return pic if os.path.exists(pic) else None, n
    mod = open(f'{d}/{j["file"]}', encoding='utf-8').read(); m = re.search(r'size=\((\d+), *(\d+)\)', mod); size = max(8, min(100, round(100 * 1100 / max(int(m[1]), int(m[2]))))) if m else 50; s = re.search(r'seconds=([\d.]+)(?! */)', mod); f = '1' if j['kind'] == 'photo' else str(round(12 * float(s[1])) if s else 24); o = d + '-out'
    r = subprocess.run([PY, 'film/render.py', j['file'], '--still', f, '--size', str(size), '--samples', '24', '--out', o], cwd=d, capture_output=True, text=True, timeout=900); got = sorted(glob.glob(o + '/still_*.jpg')) or sorted(glob.glob(o + '/still_*.png')); open(d + '.txt', 'w').write((r.stdout + r.stderr)[-6000:])
    if not got and r.returncode in (-9, 137): raise MemoryError(f'{j["id"]}: drawing was killed, for lack of memory most likely: that says nothing about the work. Score it again, alone')
    if not got: return None, 0
    small(got[0], pic); return pic, len(kinds(r.stdout))


def seen(j, pic):
    """Which of the parts does somebody see who isn't told that they were asked for? Mixed with things that nobody asked for."""
    P = j['parts'].split('; '); no = [p for k in JOBS if k['id'] != j['id'] and k['kind'] == j['kind'] for p in k['parts'].split('; ') if p not in P]; r = random.Random(j['id']); Q = P + r.sample(no, min(4, len(no))); r.shuffle(Q)
    for _ in range(3):  # (a viewer who was cut off said nothing, and that isn't 'no': 2026-12-30, a bench in plain sight scored 0)
        said, cost, *_ = claude(f'Look at the picture {pic}. For each line say yes if it can clearly be seen in it, no if not or if you had to guess. Answer with one line for each, "1 yes" or "1 no", nothing else.\n' + '\n'.join(f'{i}. {q}' for i, q in enumerate(Q, 1)), WORK, budget='.4', tools=['Read'], secs=170); A = {int(a): b.lower() == 'yes' for a, b in re.findall(r'(?im)^\W*(\d+)\W+(yes|no)\b', said)}
        if len(A) == len(Q): break
    else: raise ValueError(f'{j["id"]}: no viewer answered. Score it again')
    return sum(A.get(Q.index(p) + 1, False) for p in P) / len(P), [p for p in P if not A.get(Q.index(p) + 1, False)], cost


def caught(j, pic, times=3):
    """One of six: how often new viewers pick it, times how sure they are. (0 to 100, what gave it away)"""
    real = sorted(f for d in j['crowd'].split(',') for f in glob.glob(at('.cache/real', d, '*.jpg')))
    def one(i):
        r = random.Random(f'{j["id"]}{i}'); d = tempfile.mkdtemp(dir=WORK); six = [pic, *r.sample(real, 5)]; r.shuffle(six); [small(f, f'{d}/{n}.jpg') for n, f in enumerate(six, 1)]
        said, cost, *_ = claude(f'Look at the six pictures {d}/1.jpg to {d}/6.jpg (read all six at once). Five are ordinary photographs, one is a computer rendering made to pass for a photograph. Which one? Look closely at each. Answer with a last line exactly like: ANSWER: 3, SURE: 70, BECAUSE: a few words', d, budget='.5', tools=['Read'], secs=170); shutil.rmtree(d, ignore_errors=True)
        m = re.findall(r'ANSWER:\s*(\d)\D+SURE:\s*(\d+)\D*?BECAUSE:\s*(.*)', said); return (int(m[-1][1]) if m and int(m[-1][0]) == six.index(pic) + 1 else 0, m[-1][2] if m and int(m[-1][0]) == six.index(pic) + 1 else '', cost, bool(m))
    with cf.ThreadPoolExecutor(3) as x: R = list(x.map(one, range(times)))
    R = [r for r in R if r[3]]; return (sum(r[0] for r in R) / len(R) if R else None), ' | '.join(r[1] for r in R if r[1])[:200], sum(r[2] for r in R)


def score(run):
    out = os.path.join(WORK, run)
    def one(j):
        d = f'{out}/{j["id"]}'
        if not os.path.exists(d + '.json') or (m := json.load(open(d + '.json')))['cut']: return None
        try: pic, faults = draw(j, d) if os.path.exists(f'{d}/{j["file"]}') else (None, 0)
        except subprocess.TimeoutExpired: pic, faults = None, 0
        except MemoryError as x:
            if '--alone' not in sys.argv: print(x, flush=True); return None
            return [run, m['commit'], m['library'], j['id'], 0, '', '', '', round(m['cost'], 2), m['seconds'], 'needs more memory than this machine has']
        if not pic: return [run, m['commit'], m['library'], j['id'], 0, '', '', '', round(m['cost'], 2), m['seconds'], 'does not draw']
        try: parts, miss, c1 = seen(j, pic)
        except ValueError as x: print(x, flush=True); return None
        c, why, c2 = caught(j, pic) if j['kind'] == 'photo' and '--caught' in sys.argv else (None, '', 0)
        return [run, m['commit'], m['library'], j['id'], 1, round(100 * parts), faults, '' if c is None else round(c), round(m['cost'], 2), m['seconds'], (f'not seen: {", ".join(miss)}. ' if miss else '') + why]
    if not os.path.exists(LOG): open(LOG, 'w').write(HEAD)
    with cf.ThreadPoolExecutor(1 if '--alone' in sys.argv else 2) as x:
        for r in x.map(one, jobs()):
            if r is None: continue
            open(LOG, 'a', encoding='utf-8').write('\t'.join(re.sub(r'\s+', ' ', str(v)) for v in (time.strftime('%Y-%m-%d %H:%M', time.gmtime()), *r)) + '\n'); print(*r[3:], sep='  ', flush=True)


def duel(kind, prompt, a, b, times=4):
    """The same job done twice, side by side for new viewers who don't know which is which, each order as often. (how many chose b, of how many, why, cost)"""
    ask = dict(photo='Which of the two is more likely to be a real photograph, taken with a real camera?', film='Which of the two is the better frame of a realistic film?', screen='Which of the two would you rather have as the real thing?')[kind]
    def one(i):
        d = tempfile.mkdtemp(dir=WORK); two = [a, b] if i % 2 == 0 else [b, a]; [small(f, f'{d}/{n}.jpg') for n, f in enumerate(two, 1)]
        said, cost, *_ = claude(f'Look at {d}/1.jpg and {d}/2.jpg (read both). {f"Both were made for this request: {prompt}. " if prompt else ""}{ask} You have to choose. Answer with a last line exactly like: ANSWER: 2, BECAUSE: a few words', d, budget='.4', tools=['Read'], secs=170); shutil.rmtree(d, ignore_errors=True)
        m = re.findall(r'ANSWER:\s*(\d)\D*?BECAUSE:\s*(.*)', said); return (two[int(m[-1][0]) - 1] == b, m[-1][1], cost) if m and m[-1][0] in '12' else None
    with cf.ThreadPoolExecutor(4) as x: R = [r for r in x.map(one, range(times)) if r]
    return sum(r[0] for r in R), len(R), ' | '.join(('+ ' if r[0] else '- ') + r[1][:70] for r in R), sum(r[2] for r in R)


def duels(a, b):
    """Every job both have a picture of. A line for each in library/bench/DUELS.tsv."""
    f = at('library/bench/DUELS.tsv'); new = not os.path.exists(f); got = []
    with cf.ThreadPoolExecutor(2) as x:
        J = [j for j in jobs() if all(os.path.exists(f'{WORK}/{r}/{j["id"]}.jpg') for r in (a, b))]
        for j, (won, n, why, cost) in zip(J, x.map(lambda j: duel(j['kind'], j['prompt'], f'{WORK}/{a}/{j["id"]}.jpg', f'{WORK}/{b}/{j["id"]}.jpg', int(opt('viewers', '4'))), J)):
            got.append((won, n)); print(f'{j["id"]:11} {b} chosen {won} of {n}   {why[:230]}', flush=True)
            open(f, 'a', encoding='utf-8').write(('when\tfirst\tsecond\tjob\tsecond chosen\tof\twhy\n' if new else '') + '\t'.join(map(str, (time.strftime('%Y-%m-%d %H:%M', time.gmtime()), a, b, j['id'], won, n, why))) + '\n'); new = False
    D = [w / n for w, n in got if n]; g = random.Random(1); boot = sorted(sum(g.choice(D) for _ in D) / len(D) for _ in range(4000)); print(f'{b} chosen {100 * sum(D) / len(D):.0f}% of the time (95%: {100 * boot[100]:.0f} to {100 * boot[3899]:.0f}, {len(D)} jobs; 50 is no difference)')


def between(a, b):
    """Every duel between two libraries so far, over all their rounds: how often the second was chosen, job by job, and how sure that is."""
    f = at('library/bench/DUELS.tsv'); R = [l.split('\t') for l in open(f, encoding='utf-8').read().strip().split('\n')[1:]] if os.path.exists(f) else []; J = {}
    for _, x, y, job, won, n, *_ in R:
        if (x.split('.')[0], y.split('.')[0]) == (a, b) and int(n): J.setdefault(job, []).append(int(won) / int(n))
    if not J: return
    D = [sum(v) / len(v) for v in J.values()]; g = random.Random(1); boot = sorted(sum(g.choice(D) for _ in D) / len(D) for _ in range(4000)); lo, hi = 100 * boot[100], 100 * boot[3899]; rounds = max(map(len, J.values()))
    print(f'side by side, {rounds} round{"s" * (rounds > 1)}: {b} chosen {100 * sum(D) / len(D):.0f}% of the time over {a}  (95%: {lo:.0f} to {hi:.0f}, {len(D)} jobs)  ' + ('no telling' if lo <= 50 <= hi else 'better' if lo > 50 else 'WORSE'))


def noise():
    """The same library against itself, and against others: how far from even a pair comes out (0 even, 100 all viewers on one side), and how much the faults differ."""
    R = [l.split('\t') for l in open(at('library/bench/DUELS.tsv'), encoding='utf-8').read().strip().split('\n')[1:]]; arm = lambda x: x.split('.')[0]
    for name, P in (('same library', [r for r in R if arm(r[1]) == arm(r[2])]), ('different', [r for r in R if arm(r[1]) != arm(r[2])])):
        v = [abs(int(r[4]) / int(r[5]) - .5) * 200 for r in P if int(r[5])]
        if v: print(f'{name:13} {len(v)} pairs, {sum(v) / len(v):.0f} from even, {sum(x == 100 for x in v)} of them with every viewer on one side')
    L = {(r['run'], r['job']): float(r['faults']) for l in open(LOG, encoding='utf-8').read().strip().split('\n')[1:] if (r := dict(zip(HEAD.strip().split('\t'), l.split('\t'))))['made'] == '1' and r['faults'].strip()}; K = list(L)
    for name, same in (('same library', True), ('different', False)):
        d = [abs(L[x] - L[y]) for i, x in enumerate(K) for y in K[i + 1:] if x[1] == y[1] and x[0] != y[0] and (arm(x[0]) == arm(y[0])) == same]
        if d: print(f'{name:13} {len(d)} pairs, {sum(d) / len(d):.2f} kinds of fault apart')


def compare(a, b):
    a, b = a.split('.')[0], b.split('.')[0]; between(a, b)
    L = [dict(zip(HEAD.strip().split('\t'), l.split('\t'))) for l in open(LOG, encoding='utf-8').read().strip().split('\n')[1:]]; L = list({(l['run'], l['job']): l for l in L}.values()); g = random.Random(1)  # (scored twice: the last one counts)
    for k, better in (('made', 1), ('parts', 1), ('faults', -1), ('caught', -1), ('cost', -1), ('seconds', -1)):
        mean = lambda run, j: (lambda v: sum(v) / len(v) if v else None)([float(l[k]) for l in L if l['run'].split('.')[0] == run and l['job'] == j and l[k].strip() and (k in ('made', 'cost', 'seconds') or l['made'] == '1')]); D = [(x, y) for j in dict.fromkeys(l['job'] for l in L) if (x := mean(a, j)) is not None and (y := mean(b, j)) is not None]
        if not D: continue
        d = [y - x for x, y in D]; boot = sorted(sum(g.choice(d) for _ in d) / len(d) for _ in range(4000)); lo, hi = boot[100], boot[3899]
        print(f'{k:8} {a} {sum(x for x, _ in D) / len(D):6.1f}   {b} {sum(y for _, y in D) / len(D):6.1f}   difference {sum(d) / len(d):+6.1f}  (95%: {lo:+.1f} to {hi:+.1f}, {len(D)} jobs)  ' + ('no telling' if lo <= 0 <= hi else 'better' if (lo > 0) == (better > 0) else 'WORSE'))


if __name__ == '__main__':
    a = [x for i, x in enumerate(sys.argv[1:], 1) if not x.startswith('--') and sys.argv[i - 1] not in ('--only',)]
    if len(a) >= 3 and a[0] == 'make': make(a[1], a[2], '--without' in sys.argv)
    elif len(a) == 2 and a[0] == 'score': score(a[1])
    elif len(a) == 3 and a[0] == 'compare': compare(*a[1:])
    elif len(a) == 3 and a[0] == 'duel': duels(*a[1:])
    elif a == ['noise']: noise()
    else: sys.exit(__doc__)
