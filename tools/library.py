"""The studio's memory: look things up in it, trace them, and prove it is in order.
  node studio.mjs know WORDS ...      the few lessons that answer, instead of reading every guide
  node studio.mjs know three-1        one verdict in full, and every place that relies on it
  node studio.mjs know --check        is the memory sound? (part of the self-test)
How a lesson is written, and what its mark means: docs/WORKFLOW.md, "Learning safely"."""
import ast, glob, math, os, re, sys
ROOT = os.path.abspath(os.environ.get('LIBRARY_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); at = lambda *p: os.path.join(ROOT, *p); read = lambda p: open(at(p), encoding='utf-8').read()
# Every guide has a ceiling, in tokens (characters / 4). Full means something in it has to go or be said shorter: a guide nobody can afford to read teaches nobody.
SIZE = {'CLAUDE.md': 1400, 'README.md': 2500, '.claude/skills/claude-studio/SKILL.md': 1100, 'docs/WORKFLOW.md': 2700, 'docs/KNOWLEDGE.md': 4300, 'docs/PLAN.md': 1500, 'docs/LOG.md': 1800, 'docs/BENCH.md': 2600, 'docs/VERDICTS.md': 6000,
        'real/README.md': 3000, 'film/README.md': 2300, 'world/README.md': 1900, 'world/LOOKS.md': 1000, 'pixel/README.md': 1200, 'ui/README.md': 1800}
VERDICTS, KINDS = 'docs/VERDICTS.md', ('eye', 'test', 'measured', 'seen', 'fact', 'once'); MARK = re.compile(r'\[(eye|test|measured|seen|fact|once)(?::? ([^\[\]]+))?\]')
# In these guides every bullet and numbered point must say how it is known, wherever it stands, except under these headings (how to call a tool, not what was learned).
PLAIN = {'docs/KNOWLEDGE.md': r'Free sources|Working with|Mistakes', 'real/README.md': r'^$', 'film/README.md': r'^(Film|Something alive)', 'world/README.md': r'^World$', 'world/LOOKS.md': r'^$', 'pixel/README.md': r'^Pixel$', 'ui/README.md': r'^(Start here|`ink|Personality in)'}
STOP = set('a an the and or of to in on at is it its be was were are as for with by from that this these those not no but so if then than one two what when which who how you your we our us i my me they them their he she do does did done has have had can cannot could will would should may into out up down over under just only very more most much any some all each every there here like look looks looking looked thing things make makes made anything absolutely perfectly get gets got really kinda genuinely actually bit little'.split())


def stem(w):
    for e in ('ingly', 'edly', 'ings', 'ing', 'ies', 'ied', 'ness', 'ers', 'er', 'ed', 'es', 'ly', 's', 'y', 'e'):
        if w.endswith(e) and len(w) - len(e) >= 3: return w[:-len(e)]
    return w


words = lambda s: [stem(w) for w in re.findall(r"[a-z0-9]+", s.lower().replace('’', "'").replace("'s", '')) if w not in STOP and (len(w) > 1 or w.isdigit())]
# People and guides name the same thing differently. Kept short on purpose: add a pair only when a real question missed.
SAME = [set(map(stem, g.split())) for g in ('light lighting lit lamp bulb sun', 'shadow shadows dark', 'grain gain noise grainy', 'letter lettering text word words writing numbers', 'plastic plasticky plasticy surface', 'phone iphone mobile', 'physics floating floats hovering falling merging fall', 'screen screens ui ui\'s menu hud', 'sound audio hear heard volume', 'blur blurry focus focused background', 'sharp sharpen sharpening crisp', 'colour color cast warm', 'photo photograph picture image', 'staged arranged arrangement setup', 'glossy shiny shine', 'slow speed fps frame frames', 'speak speaks voice speech')]


def parts():
    """Everything worth finding: (file, line, heading, text). A guide's bullet, numbered point or table row is one; a verdict is one."""
    for f in SIZE:
        if f == 'docs/LOG.md' or not os.path.exists(at(f)): continue
        head, code, block = '', False, None
        for n, l in enumerate(read(f).split('\n'), 1):
            if l.startswith('```'): code = not code
            if l.startswith('#'):
                if block: yield block; block = None
                head = l.lstrip('# ').strip()
                if f == VERDICTS and re.match(r'### [\w-]+', l): block = [f, n, head, l[4:]]
            elif block: block[3] += '\n' + l
            elif re.match(r'\s*(- |\d+\. |\| )', l) and not re.match(r'\|[\s|:-]+$', l): yield [f, n, head, l.strip()]
            elif len(l) > 60: yield [f, n, head, l.strip()]
        if block: yield block


def find(q, top=6):
    P = [(p, words(p[3]), words(p[2])) for p in parts()]; N = len(P); df = {}; Q = words(q)
    for _, w, h in P:
        for x in set(w + h): df[x] = df.get(x, 0) + 1
    out = []; mean = sum(len(w) for _, w, _ in P) / N
    for p, w, h in P:
        s = 0
        for x in dict.fromkeys(Q):
            alike = next((g for g in SAME if x in g), {x})
            for y in alike | {x}:
                tf = w.count(y) + 2 * h.count(y)
                if tf: s += (1 if y == x else .45) * math.log(1 + N / df[y]) * tf * 2.2 / (tf + 1.2 * (.4 + .6 * len(w) / mean))
        if p[0] not in PLAIN and p[0] != VERDICTS: s *= .5  # (plans, scores and front pages mention everything; the guides answer)
        if s: out.append((s, p))
    out = sorted(out, key=lambda r: -r[0]); first = out[:top]; came = {}
    # What somebody said leads to the rules that came of it: a verdict brings along the lessons marked with its name, right behind it.
    for s, p in first:
        if p[0] == VERDICTS and re.match(r'[\w]+(-\w+)* ·', p[3]):
            id = p[3].split(' ')[0]
            for q, _, _ in P:
                if any(k == 'eye' and id in [x.strip() for x in v.split(',')] for k, v in MARK.findall(q[3])): came.setdefault((q[0], q[1]), (s * .99, q))
    first = [r for r in first if (r[1][0], r[1][1]) not in came] + list(came.values())
    return sorted(first, key=lambda r: -r[0])


def verdicts(): return {re.match(r'[\w-]+', p[3]).group(0): p for p in parts() if p[0] == VERDICTS and re.match(r'[\w]+(-\w+)* ·', p[3])}


def relies(id):
    out = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('node_modules', '.cache', '.git', 'build', '__pycache__')]
        for f in files:
            if f.endswith(('.md', '.py', '.mjs', '.js')) and os.path.getsize(os.path.join(root, f)) < 4e5:
                p = os.path.relpath(os.path.join(root, f), ROOT)
                for n, l in enumerate(open(os.path.join(root, f), encoding='utf-8', errors='ignore'), 1):
                    if re.search(r'(?<![\w-])' + re.escape(id) + r'(?![\w-])', l) and not l.startswith(f'### {id} '): out.append((p, n, l.strip()))
    return out


def signatures():
    """What the film kit and the camera step really accept: {name: set of argument names, or None when anything goes}."""
    S = {}
    for f, methods in (('film/studio.py', True), ('real/develop.py', False)):
        if not os.path.exists(at(f)): continue
        T = ast.parse(read(f))
        for c in ast.walk(T):
            if isinstance(c, ast.FunctionDef): a = c.args; S[c.name if methods or c.name == 'develop' else 'develop.' + c.name] = None if a.kwarg and c.name not in ('photo', 'camera', 'slab') else {x.arg for x in a.args + a.kwonlyargs}
    if 'develop' in S:
        S['photo'] = (S.get('photo') or set()) | S['develop'] | {'camera'}
    return S


def check():
    bad, V = [], verdicts(); say = lambda f, n, why, l='': bad.append(f"{f}{':' + str(n) if n else ''}  {why}{'  | ' + l[:90] if l else ''}")
    films = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(at('film/films/*.py'))} | {'watch', 'dusk', 'camp'}; tests = read('tools/check.mjs') if os.path.exists(at('tools/check.mjs')) else ''; S = signatures(); help_ = read('studio.mjs') if os.path.exists(at('studio.mjs')) else ''; seen = {}
    for f, top in SIZE.items():
        if not os.path.exists(at(f)): say(f, 0, 'is missing'); continue
        s = read(f); size = len(s) // 4; head = ''; code = False
        if size > top: say(f, 0, f'is {size} tokens, over its ceiling of {top}: shorten it, or move what happened to {VERDICTS}')
        for n, l in enumerate(s.split('\n'), 1):
            if l.startswith('```'): code = not code
            if l.startswith('#') and not code: head = l.lstrip('# ').strip()
            lesson = f in PLAIN and not re.search(PLAIN[f], head) and not code and re.match(r'(- |\d+\. )', l)
            M = MARK.findall(l)
            if lesson and not M: say(f, n, 'a lesson that does not say how it is known', l)
            for k, v in M:
                if k == 'eye' and (not v or any(x.strip() not in V for x in v.split(','))): say(f, n, f'stands on a verdict that is not there: {v}', l)
                if k == 'test' and (not v or not all(os.path.exists(at(x.strip())) for x in v.split(','))): say(f, n, f'names a test that is not there: {v}', l)
                elif k == 'test' and not all(os.path.basename(x.strip()) in tests or 'check.mjs' in x for x in v.split(',')): say(f, n, f'names a test the self-test never runs: {v}', l)
                if k in ('measured', 'fact') and not v: say(f, n, f'"{k}" without saying against what, or where from', l)
                if k == 'seen' and len({x.strip() for x in v.split(',')} & films) < 2: say(f, n, f'"seen" needs two different pieces: {v}', l)
            if lesson:
                w = frozenset(words(re.sub(MARK, '', l)))
                for (g, m), o in seen.items():
                    if len(w) > 7 and len(w & o) / len(w | o) > .6: say(f, n, f'says again what {g}:{m} says', l)
                seen[(f, n)] = w
            # what a guide says exists has to exist
            for m in re.findall(r'\]\((?!http)([^)#\s]+)[^)]*\)', l):
                if not os.path.exists(at(os.path.dirname(f), m)): say(f, n, f'link to nothing: {m}')
            for g, part in re.findall(r'\(?[\[`]+(?:\.\./)?([\w/.-]+\.md)`?\)?,? "([^"]+)"', l) + re.findall(r'\]\((?:\.\./)?([\w/.-]+\.md)\), "([^"]+)"', l):
                if os.path.exists(at(g)) and not re.search(r'^#.*' + re.escape(part), read(g), re.M): say(f, n, f'points to a part of {g} that is not there: "{part}"')
            for span in re.findall(r'`([^`]+)`', l) + ([l] if code else []):
                for m in re.findall(r'(?<![\w/.-])((?:film|real|world|pixel|voice|ui|docs|tools)/[\w./-]+\.\w+)', span):
                    if not os.path.exists(at(m)) and 'NAME' not in m and '/x.py' not in m and 'hello' not in m: say(f, n, f'names a file that is not there: {m}')
                for fn, args in re.findall(r'(?:film\.|(?<![\w.]))(\w+)\(([^()]*(?:\([^()]*\)[^()]*)*)\)', span):
                    if f'film.{fn}(' in span and fn not in S: say(f, n, f'film.{fn}() does not exist')
                    if S.get(fn) and (f'film.{fn}(' in span or fn == 'develop'):
                        for kw in re.findall(r'(\w+)=', re.sub(r'\([^()]*\)', '', args)):
                            if kw not in S[fn]: say(f, n, f'{fn}() has no "{kw}"')
                m = re.match(r'(?:node )?studio\.mjs (\w+)', span)
                if m and not re.search(rf'^  {m.group(1)}\b|\b{m.group(1)}\b', help_, re.M): say(f, n, f'studio.mjs has no "{m.group(1)}"')
    for id, p in V.items():
        if '> "' not in p[3]: say(VERDICTS, p[1], f'{id} has no words from the user in it')
    dup = [p[3].split(' ')[0] for p in parts() if p[0] == VERDICTS and re.match(r'[\w]+(-\w+)* ·', p[3])]
    for d in {x for x in dup if dup.count(x) > 1}: say(VERDICTS, 0, f'{d} is there twice')
    return bad


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == '--check':
        bad = check(); print('\n'.join(bad + [f'{len(bad)} things wrong with the memory' if bad else 'the memory is sound: every lesson says how it is known, and everything it names is there'])); sys.exit(bool(bad))
    V = verdicts()
    if a[0] in V:
        p = V[a[0]]; print(p[3].strip()); print('\nRelied on by:'); [print(f'  {f}:{n}  {l[:150]}') for f, n, l in relies(a[0])] or print('  nothing'); sys.exit()
    hit = find(' '.join(a))
    for s, (f, n, h, t) in hit[:9]:
        if f == VERDICTS: t = re.sub(r'\s*\n\s*', ' ', t.split('\n', 1)[1] if '\n' in t else t).strip(); print(f'{f}  {h}\n  {t[:200]} ...')
        else: print(f'{f}:{n}  ({h})\n  {t[:420]}{" ..." if len(t) > 420 else ""}')
    if not hit: print('nothing about that yet')
