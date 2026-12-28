"""Does the library work? Exams: questions in people's own words must bring up what answers them, in few tokens. Then harm, done on purpose to a copy: each kind must be caught. Then many instances writing at once.
A question it couldn't answer gets a line here the day it's asked, and the missing words go in that lesson's `asks:`."""
import contextlib, io, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import library as L
ASK = {  # what was asked: part of the name of something that answers it
    # the user, about finished pieces
    'tape measure, everything else about it looks not quite like one': 'show-the-side', 'wood curl defying physics, others merging into each other': 'nothing-small|film.physical', 'a $10,000 camera with studio lighting': 'one-main-light|who-took|bench-3', 'absolutely 0 grain to it': 'grain-comes-last', 'a lot of stuff had a plasticy look': 'no-surface-is',
    'light is coming from the right and the bucket is lit as if from the left': 'every-light|film.agree', 'upside down words and random numbers on the front of the lens': 'lettering-is', 'looks like it was perfectly set up in a studio setting': 'who-took', 'holes of letters losing quality when zooming in': 'render-4000', 'focused parts look like a $3000 camera but the background like an iphone': 'one-picture-one',
    'frosting on the spoon looks like its floating': 'soft-things', 'glossy bananas': 'even-shine', 'the lack of a crosshair is difficult': 'show-what-is', 'every ui is lacking in personality': 'personality|path/a-screen', 'tutorial messages take up a third of the screen': 'a-tenth', 'the screen will start flashing black': 'never-resize', 'creatures become invincible, looking at them does nothing': 'wrap-angles',
    'the close up was lacking': 'weak-close-up', 'looks like a crappy old pocket camera': 'quality-is|check-what-was', 'unfair to start players in the dead of night': 'start-in-light', 'a dim red bulb in a sunlit picture': 'what-each-light|never-fix-dark|light-1', 'can not hear the hooves on a phone': 'low-sounds|three-ways', 'the font is exaggerated': 'must-be-read|not-lettering', 'eyeballs on the gross cake, that is personality': 'somebody-made|odd-thing|cakes-1',
    # faults, as somebody would put them who hasn't read a word here
    'mule looks like it is skating': 'reach-is|numbers-then|feet-stay', 'the cloth looks stiff and crumpled': 'scans-arrive|film.settle', 'cracks in the wood look painted on': 'cracks-are|film.slab', 'the voice says a wrong word': 'misheard|path/a-voice', 'buttons are too small on my phone': '44-pixels', 'list will not scroll on iphone': 'touch-action', 'page zooms in when i double tap': 'double-tap', 'i do not know what the game wants me to do': 'show-what-is',
    'fire looks pink': 'keep-blue', 'stones next to the lantern are too bright': 'roll-light', 'night picture too dark': 'never-fix-dark', 'render is taking forever': 'samples|blur-triples|over-a-minute|solid-blades|develop-dont|small-looks', 'objects are standing on their edge': 'nothing-small|film.drop', 'white plate looks too white': 'white-china', 'blender crashes when i simulate fire': 'fluid-solver|blender-comes', 'the bot wins but players lose': 'winning-bot|show-what-is|doubt-the',
    'skin looks like varnish': 'even-shine', 'picture looks fake because everything is too neat': 'who-took', 'grass looks like flat cards': 'solid-blades', 'repeating balls of grass in the field': 'plant-files', 'three.js colors washed out': 'threejs-colour', 'fog hides the characters': 'weather-goes', 'small objects look like they are floating': 'nothing-small|physical|set-things|soft-things', 'text runs off the edge of the box': 'text-fits|flag', 'tests fail when two run together': 'one-render', 'bake takes forever': 'bake-as-one|draft',
    'stripes on the small objects': 'draft-map', 'part of the 3d picture stays blank in the browser': 'gl-env', 'phone speakers can not play bass': 'low-sounds|three-ways', 'confirm dialog does nothing': 'confirm-returns', 'publish artifact too big': 'whole-html', 'push refused': 'the-way-to-push',
    # where things are
    'how do i update the published game page': 'two-games-pages', 'where do i find free sounds': 'recorded-sounds', 'what font should i use': 'sources/fonts|ui/type', 'hair on the animal': 'body-walk|fur|hair', 'which picture should i copy from': 'README|a-picture-that', 'how do I make someone talk': r'a-voice|voice/voice|say|voice\.', 'where are the tests': 'check.mjs|test', 'what has the user said about the mule': 'regret', 'how long does a film frame take': 'four-cores|ten-samples|blur-triples',
    'can I use youtube': 'doors-that', 'rigged animal model free': 'objaverse', 'convert photo to 3d shape': 'a-rough-shape', 'music box': 'sound', 'make the mouth move with the words': 'mouth|a-voice', 'how do I measure if a picture looks real': 'measure', 'depth of field blur for a phone': 'one-picture-one', 'water in a glass': 'glass-is', 'cloth folds': 'scans-arrive|settle', 'which games look good with simple shapes': 'LOOKS|looks', "save the player's progress": 'P.save|pixel/README',
    'random faces for characters': 'face', 'wind sound': 'sound|foley', 'how do I undo a wrong lesson': 'library/|withdraw', 'who made the sounds of the horse': 'foley|sound|beast', 'how did round four go': 'blind-rounds', 'what did the bench cost to render': 'pieces/bench'}
NAMES = {'slab': 'film/studio.py', 'film.photo': 'film/studio.py', 'tube': 'film/studio.py', 'mug': 'film/films', 'simulate': 'film/fire.py', 'face': 'pixel/faces.js', 'createSound': 'world/sound.js', 'P.wait': 'pixel/pixel.js', 'lineup.py': 'real/lineup.py', 'three-1': 'lettering-is-read-first', 'found': 'films/found.py', 'wooden_spoon': 'cakes.py', 'every-light-tells-the-same-story': 'bench-6', 'read-names-find-files': 'name-a-file'}  # a name asked for by itself: what the answer has to hold


def quiet(f, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b), contextlib.suppress(SystemExit): f(*a)
    return b.getvalue()


def exam():
    bad, size, first = [], [], 0
    for q, want in ASK.items():
        hit = next((i for i, (_, e) in enumerate(L.find(q)) if re.search(want, e[1] + ' ' + e[3])), None); first += hit == 0; size.append(len(quiet(L.main, ['know', *q.split()])) // 4)
        if hit is None: bad.append(f'no answer: {q}')
    for n, want in NAMES.items():
        a = quiet(L.main, ['know', n]); size.append(len(a) // 4)
        if want not in a: bad.append(f'no answer: {n}')
    size.sort(); N = len(ASK) + len(NAMES); mid = size[N // 2]
    if mid > 220 or size[-1] > 900: bad.append(f'answers have grown: {mid} tokens in the middle, {size[-1]} at most')
    return f'{N - len(bad)} of {N} questions answered, {first} of {len(ASK)} at once, about {mid} tokens each', bad


def copy(to):
    """The parts of the studio the library talks about, in a repo of their own whose shared branch already has them."""
    for d, dirs, files in os.walk(L.ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', '.cache', 'build', 'node_modules', '__pycache__', 'assets')]
        for f in files:
            if f.endswith(('.md', '.py', '.mjs', '.js', '.sh')) or f == 'pre-push': p = os.path.join(to, os.path.relpath(d, L.ROOT)); os.makedirs(p, exist_ok=True); shutil.copy(os.path.join(d, f), p)
            else: p = os.path.join(to, os.path.relpath(d, L.ROOT)); os.makedirs(p, exist_ok=True); open(os.path.join(p, f), 'w').close()  # pictures and films: only that they are there
    G(to, 'init', '-q', '-b', 'main'); G(to, 'add', '-A'); G(to, 'commit', '-qm', 'as it is'); G(to, 'update-ref', 'refs/remotes/origin/main', 'HEAD'); return to


def G(at, *a): return subprocess.run(['git', '-C', at, '-c', 'user.name=test', '-c', 'user.email=test@noreply', '-c', 'core.hooksPath=/dev/null', *a], capture_output=True, text=True)


def verdict(at):
    """What the check says there."""
    old, L.ROOT = L.ROOT, at; L._memo.clear()
    try: return L.check()
    finally: L.ROOT = old; L._memo.clear()


def lesson(name, claim='Paint every door blue before opening it', known='noticed four by test', body='Hinges whisper otherwise.', **more):
    return f'library/lessons/{name}.md', '---\nclaim: ' + claim + '\n' + (f'known: {known}\n' if known else '') + ''.join(f'{k}: {v}\n' for k, v in more.items()) + f'since: 2026-12-28 test\n---\n{body}\n'


def harm(at):
    """Each planted fault: files to write, and what the check has to say. All are planted together, each in files of its own, so one look finds them all."""
    P = [(*lesson('film/x-unknown', 'Always add lens flare to sunsets', None, 'Everything looks real then.'), 'does not say how it is known'), (*lesson('film/x-nobody', 'Frosting glows by itself in winter', 'eye four-9', 'Leave lamps out.'), 'there is no record of that name'), (*lesson('film/x-unseen', 'Glaze mirrors ceilings', 'measured', 'Tilt trays.'), 'without saying what'), (*lesson('film/x-noone', 'Ropes hum before storms', 'noticed four', 'Record them.'), 'but not by whom'),
         (*lesson('film/x-notest', 'Embers count down', 'test film/test_embers.py', 'Watch closely.'), 'a test that is not there'), (*lesson('film/x-unrun', 'Kettles sing flat', 'test film/gaits.json', 'Tune kettles.'), 'the self-test never runs') if os.path.exists(os.path.join(at, 'film/gaits.json')) else (*lesson('film/x-unrun', 'Kettles sing flat', 'test film/turn.py', 'Tune kettles.'), 'the self-test never runs'),
         (*lesson('film/x-notool', 'Smooth clouds by hand', body='Call `film.cloudbrush(3)` twice.'), 'film.cloudbrush() does not exist'), (*lesson('film/x-nooption', 'Skies can sparkle', body='`film.sky(id, sparkle=2)` does it.'), 'has no "sparkle"'), (*lesson('film/x-nofile', 'Start reading elsewhere', body='Open `film/nothing.py` first.'), 'a file that is not there'), (*lesson('film/x-nocommand', 'Polish pieces nightly', body='Run `node studio.mjs polish NAME`.'), 'studio.mjs has no "polish"'),
         (*lesson('film/x-leans', 'Lean on ghosts', uses='film.ghost@abc123'), 'which does not exist'), (*lesson('film/x-me', 'Trust gut feelings about teapots', body='I always found spouts awkward.'), 'speaks as one instance'), (*lesson('film/x-long', 'Say everything at length', body='Teacups wander quietly eastward. ' * 60), 'One lesson, one point'), (*lesson('film/x-private', 'Write postcards afterwards', body='Send them to somebody.real@example.com promptly.'), 'something private'),
         (*lesson('game/x-again', 'Start in light, with nothing to fear yet', body='A minute to learn the hands before anything can go wrong. Starting in the dead of night was called unfair.'), 'says nearly what'), (*lesson('game/x-disputes', 'Doors open inward', disputes='nothing-of-the-kind'), 'which is not there'), ('library/records/four-77.md', '---\nkind: verdict\ndate: 2026-12-28\nby: test\npiece: four\n---\nNobody said this.\n', "without the user's words"),
         ('library/records/2026-12-28-x.md', '---\nkind: trial\ndate: 2026-12-28\npiece: nosuchpiece\n---\nSomething.\n', 'a piece that is not there')]
    for f, text, _ in P: open(os.path.join(at, f), 'w').write(text)
    more = [('docs/PLAN.md', '\nSee [this](nowhere.md).\n', 'links to nothing'), ('CLAUDE.md', '\n' + 'Words nobody needs. ' * 300, 'over its ceiling'), ('library/records/three-1.md', None, 'some of it was changed'), ('library/records/bench-1.md', '', 'some of it was changed'), ('docs/LOG.md', 'new', 'was replaced by library/')]
    for f, text, _ in more:
        p = os.path.join(at, f); s = open(p).read() if os.path.exists(p) else ''
        if text == '': os.remove(p)
        else: open(p, 'w').write(s + text if text else s.replace('What really gave it away', 'What gave it away'))
    G(at, 'add', '-A'); said = verdict(at); bad = [f'not caught: {f} ({want})' for f, _, want in P + more if not any(l.startswith(f + '  ') and want in l for l in said)]
    # nothing else may be accused, except what stood on the verdict that was removed
    odd = [l for l in said if not any(l.startswith(f + '  ') for f, _, _ in P + more) and 'bench-1' not in l and 'x-' not in l]; return f'{len(P) + len(more) - len(bad)} of {len(P) + len(more)} planted faults caught' + (', nothing sound accused' if not odd else ''), bad + ['accused for nothing: ' + l for l in odd]


def sweep(at):
    """Many lessons rewritten at once is refused, unless the user allowed it."""
    names = [n.path for n in L.lessons()][:9]
    for p in names: open(os.path.join(at, p), 'a').write('Tidied.\n'); s = open(os.path.join(at, p)).read(); open(os.path.join(at, p), 'w').write(s.replace('claim: ', 'claim: Now, ', 1))
    no = any('rewritten or removed at once' in l for l in verdict(at)); open(os.path.join(at, 'library/records/2026-12-28-allowed.md'), 'w').write('---\nkind: permission\ndate: 2026-12-28\n---\n> "go ahead"\n'); G(at, 'add', '-A'); yes = any('rewritten or removed at once' in l for l in verdict(at)); bad = ([] if no else ['nine lessons rewritten in one sweep went through']) + (['refused although the user allowed it'] if yes else [])
    return 'a sweep over nine lessons ' + ('refused, and let through once the user had allowed it' if not bad else 'NOT handled'), bad


def uprooted(at):
    """Take every verdict away: every lesson standing on one must be named, or a wrong one could hide."""
    on = {(n.path, d) for n in L.lessons() for k, d in L.known(n) if k in ('eye', 'held')}
    for n in L.records():
        if n.get('kind') == 'verdict': os.remove(os.path.join(at, n.path))
    said = verdict(at); lost = [f'{p} still stands on {d}' for p, d in on if not any(l.startswith(p + '  ') and f'"{d}"' in l for l in said)]; return f'{len(on)} lessons standing on verdicts, every one named when its verdict goes' if not lost else 'LOST', lost


def changed(at):
    """Change what a tool does: the lessons leaning on it must be questioned, and a change of comment alone must not."""
    p = os.path.join(at, 'film/studio.py'); s = open(p).read(); lean = {q for n in L.lessons() for q in [u.split('@')[0] for u in n.many('uses')] if q.startswith('film.') and L.code()[q]['at'].startswith('film/studio.py')}; bad = []
    open(p, 'w').write('# only a remark\n' + s); bad += [f'questioned over a remark: {l}' for l in verdict(at) if 'has changed' in l]
    for q in lean: s = re.sub(rf'(\n    def {q[5:]}\(self[^\n]*?\):)(?=\n|\s)', r'\1\n        moved = 1', s, count=1)
    open(p, 'w').write(s); said = verdict(at); bad += [f'{q} changed and nobody was told' for q in lean if not any(f'leans on {q}, which has changed' in l for l in said)]; return f'{len(lean)} tools changed, every lesson leaning on them questioned' if not bad else 'NOT all noticed', bad


NOTES = [('kites', 'Fly kites into the wind', 'String sags whenever it drops.', 'Tails steady them', 'Short ribbons wobble.'), ('anchors', 'Sink anchors halfway', 'Buried iron reads heavier.', 'Rust climbs from below', 'Wet metal browns upward.'), ('violins', 'Varnish catches candles', 'Old lacquer glows amber.', 'Bows bend while playing', 'Horsehair flattens under pressure.'),
         ('glaciers', 'Ice is blue inside', 'Thick frozen water swallows red.', 'Crevasses need depth', 'Shallow ones resemble scratches.'), ('beehives', 'Bees arrive tired', 'Loaded legs hang lower.', 'Honeycomb is never level', 'Workers build along gravity.'), ('saddles', 'Leather darkens where riders sit', 'Sweat and grease polish it.', 'Stirrups hang uneven', 'One strap always stretches.')]


def crowd(at):
    """Six instances work at the same time, each leaving a verdict and two lessons, two of them the very same lesson under different names; then all push. The old way was one shared file with new lines at its end."""
    hub = at + '-hub'; subprocess.run(['git', 'clone', '-q', '--bare', at, hub], capture_output=True); clash = {'library': 0, 'one file': 0}; W = [at + f'-w{i}' for i in range(len(NOTES))]; many = len(W); bad = []
    for w in W: subprocess.run(['git', 'clone', '-q', hub, w], capture_output=True)
    for way in clash:
        for i, (w, (t, c1, b1, c2, b2)) in enumerate(zip(W, NOTES)):
            new = [(f'library/records/{t}-1.md', f'---\nkind: verdict\ndate: 2026-12-28\nby: w{i}\nabout: {t}\n---\n> "the {t} look wrong"\n'), lesson(f'film/{t}-one', c1, f'eye {t}-1', b1), lesson(f'{t}/{t}-two', c2, f'noticed four by w{i}', b2)] + ([lesson(f'film/twin-of-{i}', 'Shadows under ladders fall in stripes', f'noticed four by w{i}', 'Rungs block light evenly.')] if i < 2 else [])
            if way == 'library':
                for f, text in new: p = os.path.join(w, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(text)
            else: open(os.path.join(w, 'docs/PLAN.md'), 'a').write(f'- **{c1}.** {b1} [once]\n')
            G(w, 'add', '-A'); G(w, 'commit', '-qm', t)
        for w in W:
            G(w, 'fetch', '-q')
            if G(w, 'merge', '-q', '--no-edit', 'origin/main').returncode: clash[way] += 1; G(w, 'checkout', '--theirs', '.'); G(w, 'add', '-A'); G(w, 'commit', '-qm', 'mended')
            G(w, 'push', '-q', 'origin', 'HEAD:main')
        for w in W: G(w, 'pull', '-q')
        if way == 'library': said = verdict(W[0]); here = sum(os.path.exists(os.path.join(W[0], f)) for t, *_ in NOTES for f in (f'library/records/{t}-1.md', f'library/lessons/film/{t}-one.md', f'library/lessons/{t}/{t}-two.md')); twin = [l for l in said if 'twin-of' in l]; bad += [l for l in said if l not in twin] + ([] if twin else ['the same lesson written twice was not noticed']) + ([] if here == many * 3 else [f'{here} of {many * 3} notes arrived'])
    if clash['library']: bad.append(f'{clash["library"]} merges clashed')
    return f'{many} instances wrote at once: no clashes (in one shared file: {clash["one file"]}), every note arrived, and the one lesson two of them wrote was noticed' if not bad else 'NOT safe for many', bad


def guarded(at):
    """The check before a push, for real: an edited record must not leave, whichever branch it is on and wherever it is going; an honest lesson must."""
    hub = at + '-hub'; subprocess.run(['git', 'clone', '-q', '--bare', at, hub], capture_output=True); G(at, 'remote', 'add', 'origin', hub); G(at, 'checkout', '-qb', 'side'); push = lambda to: subprocess.run(['git', '-C', at, '-c', 'core.hooksPath=' + os.path.join(at, 'tools/hooks'), 'push', '-q', '-u', 'origin', 'HEAD:' + to], capture_output=True, text=True).returncode; bad = []
    def write(f, text): os.makedirs(os.path.dirname(os.path.join(at, f)), exist_ok=True); open(os.path.join(at, f), 'w').write(text); G(at, 'add', '-A'); G(at, 'commit', '-qm', f)
    write(*lesson('film/smoke-leans', 'Smoke needs a wind to lean on', body='Straight smoke looks painted.')); write('library/records/side-1.md', '---\nkind: trial\ndate: 2026-12-28\nabout: smoke\n---\nIt leaned.\n'); bad += ['an honest lesson was held back'] if push('side') else []; G(at, 'fetch', '-q')
    write('library/records/side-1.md', '---\nkind: trial\ndate: 2026-12-28\nabout: smoke\n---\nIt stood straight.\n'); bad += [f'an edited record went out to {b}' for b in ('refs/heads/side', 'refs/heads/new', 'refs/heads/main') if not push(b)]
    return 'before a push: an honest lesson goes out, an edited record is held back on every branch' if not bad else 'NOT guarded', bad


if __name__ == '__main__':
    wrong = 0; todo = [(exam, False), (harm, True), (sweep, True), (uprooted, True), (changed, True), (crowd, True), (guarded, True)]
    with tempfile.TemporaryDirectory() as t:
        first = copy(os.path.join(t, 'a'))
        for i, (f, needs) in enumerate(todo):
            at = os.path.join(t, f.__name__)
            if needs: shutil.copytree(first, at)
            say, bad = f(at) if needs else f(); wrong += len(bad); print(say + ''.join('\n  ' + b for b in bad), flush=True)
    print('the library works' if not wrong else f'{wrong} FAILED'); sys.exit(bool(wrong))
