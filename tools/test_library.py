"""Does the library work? Exams first: questions in people's own words, and 209 by strangers who had never seen it, must bring up what answers them. Then what lights up by itself, and what must stay dark. Then harm, done on purpose to a copy. Then many instances leaving things at once.
A question it couldn't answer gets a line here the day it's asked, and the missing words go to that lesson: `keeper cue`. Whether anybody can change it without permission: test_lock.py."""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import library as L, spark as S
ASK = {  # what was asked: part of the name of something that answers it
    # the user, about finished pieces
    'wood curl defying physics, others merging into each other': 'nothing-small|film.physical', 'a $10,000 camera with studio lighting': 'one-main-light|who-took|bench-3', 'absolutely 0 grain to it': 'grain-comes-last',
    'light is coming from the right and the bucket is lit as if from the left': 'every-light|film.agree', 'looks like it was perfectly set up in a studio setting': 'who-took', 'holes of letters losing quality when zooming in': 'render-4000', 'focused parts look like a $3000 camera but the background like an iphone': 'one-picture-one',
    'frosting on the spoon looks like its floating': 'soft-things', 'every ui is lacking in personality': 'personality|path/a-screen', 'tutorial messages take up a third of the screen': 'a-tenth', 'the screen will start flashing black': 'never-resize',
    'the close up was lacking': 'weak-close-up', 'looks like a crappy old pocket camera': 'quality-is|check-what-was', 'unfair to start players in the dead of night': 'start-in-light', 'a dim red bulb in a sunlit picture': 'what-each-light|never-fix-dark|light-1', 'the font is exaggerated': 'must-be-read|not-lettering', 'eyeballs on the gross cake, that is personality': 'somebody-made|odd-thing|cakes-1',
    # faults, as somebody would put them who hasn't read a word here
    'the cloth looks stiff and crumpled': 'scans-arrive|film.settle', 'cracks in the wood look painted on': 'cracks-are|film.slab', 'the voice says a wrong word': 'misheard|path/a-voice', 'list will not scroll on iphone': 'touch-action',
    'render is taking forever': 'samples|blur-triples|over-a-minute|solid-blades|develop-dont|small-looks', 'objects are standing on their edge': 'nothing-small|film.drop', 'white plate looks too white': 'white-china', 'blender crashes when i simulate fire': 'fluid-solver|blender-comes', 'the bot wins but players lose': 'winning-bot|show-what-is|doubt-the',
    'picture looks fake because everything is too neat': 'who-took', 'repeating balls of grass in the field': 'plant-files', 'small objects look like they are floating': 'nothing-small|physical|set-things|soft-things', 'can two tests run at the same time': 'two-at-once',
    'part of the 3d picture stays blank in the browser': 'gl-env', 'confirm dialog does nothing': 'confirm-returns', 'publish artifact too big': 'whole-html', 'push refused': 'the-way-to-push',
    # where things are
    'how do i update the published game page': 'two-games-pages', 'where do i find free sounds': 'recorded-sounds', 'what font should i use': 'screens/fonts|ui/type', 'hair on the animal': 'body-walk|fur|hair', 'which picture should i copy from': 'README|a-picture-that', 'how do I make someone talk': r'a-voice|voice/voice|say|voice\.', 'where are the tests': 'check.mjs|test', 'what has the user said about the mule': 'regret', 'how long does a film frame take': 'four-cores|ten-samples|blur-triples',
    'can I use youtube': 'doors-that', 'rigged animal model free': 'objaverse', 'convert photo to 3d shape': 'a-rough-shape', 'music box': 'sound', 'make the mouth move with the words': 'mouth|a-voice', 'how do I measure if a picture looks real': 'measure', 'depth of field blur for a phone': 'one-picture-one', 'water in a glass': 'glass-is', 'cloth folds': 'scans-arrive|settle', 'which games look good with simple shapes': 'LOOKS|looks', "save the player's progress": 'P.save|pixel/README',
    'random faces for characters': 'face', 'wind sound': 'sound|foley', 'how do I undo a wrong lesson': 'library/|withdraw', 'who made the sounds of the horse': 'foley|sound|beast', 'how did round four go': 'blind-rounds', 'what did the bench cost to render': 'pieces/pictures/bench'}
NAMES = {'slab': 'film/studio.py', 'film.photo': 'film/studio.py', 'tube': 'film/studio.py', 'mug': 'film/films', 'simulate': 'film/fire.py', 'face': 'pixel/faces.js', 'createSound': 'world/sound.js', 'P.wait': 'pixel/pixel.js', 'lineup.py': 'real/lineup.py', 'found': 'films/found.py', 'wooden_spoon': 'cakes.py', 'every-light-tells-the-same-story': 'bench-6', 'read-names-find-files': 'name-a-file'}  # a name asked for by itself: what the answer has to hold


def quiet(f, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b), contextlib.suppress(SystemExit): f(*a)
    return b.getvalue()


def answers(q, want): return any(re.search(want, e[1] + ' ' + e[3]) for _, e in L.find(q))


def exam(_=None):
    bad, size = [], []
    for q, want in ASK.items():
        if not answers(q, want): bad.append(f'no answer: {q}')
    for q in [*list(ASK)[::4], *NAMES]:
        a = quiet(L.main, ['know', *q.split()]); size.append(len(a) // 4)
        if q in NAMES and NAMES[q] not in a: bad.append(f'no answer: {q}')
    size.sort(); mid = size[len(size) // 2]
    if mid > 240 or size[-1] > 900: bad.append(f'answers have grown: {mid} tokens in the middle, {size[-1]} at most')
    return f'{len(ASK) + len(NAMES) - len(bad)} of {len(ASK) + len(NAMES)} of our own questions answered, about {mid} tokens each', bad


def strangers(_=None):
    """209 situations told by somebody who had never seen the library, one for each lesson there was on 2026-12-29. Nothing here was ever tuned on them, and nothing may be."""
    X = [l.split('\t') for l in open(os.path.join(H, 'strangers.tsv'), encoding='utf-8').read().strip().split('\n')]; ids = {n.id for n in L.lessons()}; X = [x for x in X if x[0] in ids]; at = []
    for id, q in X: r = [L.last(e[1]) for _, e in L.find(q, 40) if e[0] == 'lesson']; at.append(r.index(id) if id in r else 99)
    one, three, ten = (sum(a < k for a in at) / len(at) for k in (1, 3, 10)); bad = [f'strangers find less than they did: {one:.0%} first, {three:.0%} in three, {ten:.0%} in ten (it was 87, 95 and 99)'] if one < .8 or three < .9 or ten < .95 else []
    return f'{len(X)} questions by strangers: the right lesson first {one:.0%}, in the first three {three:.0%}, in ten {ten:.0%}', bad


def shelves(_=None):
    """One library on three shelves: whoever makes a game is handed what is about games, and what both need, never how to light a photograph; and the other way round. What comes in lands on the right one, or is asked where it belongs."""
    bad = []; at_ = L.place
    for given, files, want in (('library/lessons/photograph/new-one.md', '', 'library/lessons/pictures/photograph/new-one.md'), ('library/lessons/world/2-running/new-one.md', '', 'library/lessons/games/world/2-running/new-one.md'), ('library/lessons/phone/clamp-before-pow.md', '', 'library/lessons/games/world/2-running/clamp-before-pow.md'), ('library/lessons/sound/new-one.md', '', 'library/lessons/sound/new-one.md'), ('library/lessons/brand-new/new-one.md', '', ''),
                               ('library/pieces/new-one.md', 'games/new/ x.py', 'library/pieces/games/new-one.md'), ('library/pieces/new-one.md', 'film/films/new.py', 'library/pieces/pictures/new-one.md'), ('library/pieces/new-one.md', 'film/films/new.py, film/films/new.mp4', 'library/pieces/film/new-one.md'), ('library/pieces/new-one.md', '', ''), ('library/records/new-1.md', '', 'library/records/new-1.md')):
        if at_(given, files) != want: bad.append(f'{given} was put at {at_(given, files) or "no shelf"}, not {want or "asked about"}')
    if L.named('library/lessons/games/world/1-light/a.md') != 'world/1-light/a' or L.named('library/lessons/sound/a.md') != 'sound/a' or L.named('library/lessons/sound/path/a.md') != 'path/a': bad.append('a lesson is called after its shelf')
    if any(not x.shelf for x in [*L.lessons(), *L.pieces()]): bad.append('something stands on no shelf')
    for s, (_, on, tools) in L.SHELVES.items():
        m = L.map_(s); names = set(re.findall(r'[\w-]+', m))
        if any(n.id not in names for n in [*L.lessons(), *L.pieces()] if n.shelf == s) or any(n.id in names for n in L.lessons() if n.shelf != s) or any(t not in m for t in tools): bad.append(f'`map {s}` does not show what is on it, and only that')
        if len(m) > 2600: bad.append(f'`map {s}` is {len(m) // 4} tokens: more than a look should cost (650)')
        if not any(n.shelf == s for n in L.lessons()) or set(on) - set(L.SHELVES): bad.append(f'the shelf {s} is empty, or draws on one that is not there')
    for q, own in (('make a small herding game for my phone where you ring a bell', 'games'), ('sound effects for my game that answer what the player does', 'games'), ('a photo of a wet dog on a kitchen floor', 'pictures'), ('five seconds of film of a train leaving a station', 'film')):
        off = [e[1] for _, e in L.find(q, 5) if e[0] in ('lesson', 'piece') and L.on_shelf(e[3]) not in (own, 'studio', *L.SHELVES[own][1], *(('film',) if own == 'pictures' else ()))]
        if off: bad.append(f'"{q}" brought up what stands on a shelf it does not draw on: {", ".join(off)}')
    n = {s: sum(x.shelf == s for x in L.lessons()) for s in L.SHELVES}; return 'shelves: ' + ', '.join(f'{v} {s}' for s, v in n.items()) + ' lessons, and what is asked for comes from the right one', bad


def unseen(_=None):
    """Sixty requests written by an instance that had never seen this library, most about things nobody here has made. What comes up has to be about the kind of thing asked for: no 2-bit hint for a photograph."""
    own = dict(photo=('photo', 'film'), film=('photo', 'film'), none=('photo', 'film'), game2d=('2d', 'game', 'screen'), game3d=('3d', 'game', 'screen', 'film'), screen=('screen', 'game', '2d', '3d')); X = [l.split('\t') for l in open(L.at('library/bench/requests.tsv'), encoding='utf-8').read().strip().split('\n')[1:]]; first = five = 0
    for k, q in X:
        R = [L.sort_of(e) for _, e in L.find(q, 6) if e[0] in ('lesson', 'tool')][:5]; five += sum(r is not None and r not in own[k] for r in R) / max(1, len(R)); first += bool(R) and R[0] is not None and R[0] not in own[k]
    a, b = 100 * first / len(X), 100 * five / len(X); return f'{len(X)} requests nobody here had seen: about the wrong kind of thing {a:.0f}% first, {b:.0f}% of the first five', [] if a <= 17 and b <= 13 else ['requests bring up what belongs to another kind of thing (it was 12 and 9)']


SAID = {  # what a message must light up; nothing at all where it says None. Most were really sent 'The light is coming from the right and the tool and bucket are lit as if its from the left': 'every-light', 'the light is from the right but the bucket looks lit from the left': 'every-light', "every ui is still just lacking in personality": 'type-is-not',
    'a cake within a home with sunshine and yellow dim lights and medium quality': 'the-words-set', 'make me ten seconds of a lighthouse in a storm': 'path/a-film', 'make me ten seconds of a lighthouse in a storm at sea, please': 'dealt with: storm', 'I want a 3D game where you walk around a submarine': 'path/a-3d-game', 'make a pixel art game about a baker': 'path/a-2-bit', 'design a menu for a noodle bar': 'path/a-screen', 'Write film/films/tea.py for this: a completely normal phone photo of a mug of tea on a messy desk': 'path/a-picture', 'can you make the shopkeeper talk': 'path/a-voice', 'a completely normal cell phone image of the cake': 'path/a-picture',
    'Okay, i kinda figured you could use a "break" on that task.': None, 'I have it set up, ask': None, 'You can go ahead and continue, i just wanted to try connecting': None, 'Whats so important about it using the same stuff?': None, 'I havent seen them yet and will check them': None, 'Continue': None, 'lol nice': None, 'hey how are you doing today': None, 'whats next?': None, 'thank you, that looks great': None}
SHAPES = {  # a piece of work with the mistake in it, and the lesson it must light; then the same thing done right, which must light nothing of the kind
    'every-light-tells-the-same-story': ('film/films/x.py', "film.photo(samples=9)\nfilm.sky('a')\nfilm.window((1, 0, 1))", "film.photo(samples=9)\nfilm.sky('a', cap=4)\nfilm.window((1, 0, 1))"), 'as-soft-as-the-camera-is': ('film/films/x.py', 'film.photo(sharpen=1)', 'film.photo(samples=18)'), 'one-picture-one-camera': ('film/films/x.py', "film.photo(camera='phone')\nfilm.camera([], lens=35)", "film.photo(camera='phone')\nfilm.camera([])"),
    'nothing-small-is-set-down-by-hand': ('film/films/x.py', "film.photo(samples=18)\nfilm.model('wooden_spoon', (0, 0, 1))  # film.drop() would be better", "film.photo(samples=18)\nfilm.drop([film.model('wooden_spoon', (0, 0, 1))], [top])"),
    'render-4000-wide': ('film/films/x.py', "FILM = dict(size=(1536, 1024))\nfilm.photo(samples=18)", "FILM = dict(size=(4000, 2667))\nfilm.photo(samples=18)"), 'say-what-each-light-is': ('film/films/x.py', 'film.photo()\nfilm.lamp((0, 0, 1), 9, (1, .78, .54))', "film.photo()\nfilm.lamp((0, 0, 1), color='bulb'); film.agree((0, 0, 1))"), 'never-resize-the-canvas-in-play': ('world/games/x/game.js', 'const frame = t => { canvas.width = innerWidth; draw(); }', 'canvas.width = innerWidth; const frame = t => { draw(); }'),
    'confirm-returns-false': ('world/games/x/game.js', "if (confirm('Leave?')) go();", "if (askTwice('Leave?')) go();"), 'touch-action-on-the-play-area-only': ('world/games/x/style.css', 'body { margin: 0; touch-action: none; }', '.play { touch-action: none; }'), 'a-slash-slash-silences-the-line': ('world/games/x/game.js', 'const a = first(thing, other), b = second(thing); // keep the edge soft here; const c = third(a, b), d = fourth(c, a, b), e = fifth(d); draw(e, c, 12);', '// keep the edge soft here, or the corner of the first thing shows through the second one when the light turns, which looks like a tear; see above for it all')}
TYPED = {('for i in 1; do pgrep -f render; done', ''): 'wait-by-process-id', ('git add . && git commit -qm x', ''): 'the-way-to-push', ('git add film/films/x.py && git commit -qm x', ''): None, ('node studio.mjs film x --still 1', 'CUEW initialization failed: Error opening CUDA library'): 'the-cuew-error', ('curl -s "https://commons.wikimedia.org/w/api.php"', ''): 'doors-that', ('ls -la', 'total 4'): None, ('python3 -c "print(1)"', '1'): None}


def signals(_=None):
    bad = []; new = lambda: (lambda s: (s.d.clear(), setattr(s, 'names', []), setattr(s, 'steps', []), s)[-1])(S.Seen('test'))
    for q, want in SAID.items():
        a = S.request(q, new())
        if want and want not in a: bad.append(f'did not light {want}: {q}')
        if want is None and a: bad.append(f'lit up for nothing: {q} -> {a[:80]}')
    for id, (p, wrong, right) in SHAPES.items():
        if f'({id}' not in S.written(p, wrong, new()): bad.append(f'did not see the mistake: {id}')
        if f'({id}' in S.written(p, right, new()): bad.append(f'saw a mistake where there is none: {id}')
    for (c, o), want in TYPED.items():
        a = S.typed(c, o, new())
        if (want or 'x' * 9) not in a and want or a and not want: bad.append(f'{c[:40]}: {a[:60] or "nothing"}')
    K = dict(film='a-film-or-still', photo='a-picture-that-passes-for-a-photograph', screen='a-screen', game2d='a-2-bit-game', game3d='a-3d-game', game='a-game'); M = [l.split('\t') for l in L.read('tools/said.tsv').strip().split('\n')[1:]]  # 86 messages as people type them, by an instance that had never seen this (2026-12-30)
    got = [(k, t, [w.id for _, w in S.called(t) if w.id in K.values()]) for k, t in M]; wrong = [t for k, t, w in got if k in K and w and w[0] != K[k] and not (k[:4] == 'game' and w[0][-4:] == 'game')]; loud = [t for k, t, w in got if k == 'none' and w]; right = sum(k in K and K[k] in w for k, t, w in got)
    if len(wrong) > 1 or len(loud) > 4 or right < 17: bad.append(f'which way a message calls for: {right} right (it was 19 of 54), {len(wrong)} wrong {wrong[:3]}, {len(loud)} that ask for nothing new (it was 3) {loud[:5]}')
    s = new(); one = S.request('make a photo of a cake', s); two = S.request('make a photo of a cake', s)
    if not one or two: bad.append('it repeats itself')
    d = S.dark(); bad += [f'nothing would ever light {x}' for x in d]
    bad += [f'{p} teaches a known mistake: {x} ({id})' for p, id, x in S.taught_wrong()]
    if len(S.examples()) < 4: bad.append('the ways point to no examples')
    if L.read('film/test_film.py').split('FILM = ', 1)[1].strip() not in L.read('film/README.md'): bad.append('the example in film/README.md is no longer film/test_film.py: one of them has not been tested')
    # what only the comments say doesn't count; an edit is judged by the whole file it is in; and what still stands is asked once, before the turn ends
    if S.written('film/films/x.py', "film.photo()\n# no pens, no paper\nfilm.box((1, 1, 1))", new()): bad.append('a comment was taken for a mistake')
    whole = "film.photo()\nfilm.sky('a', cap=4)\nfilm.window((1, 0, 1))\nfilm.sun(1, 2)\n"
    if S.written('film/films/x.py', "film.sky('a')\n", new(), whole): bad.append('an edit was judged without the rest of its file')
    s = new(); a, b = S.typed('cat tools/library.py', '', s), S.typed('cat tools/library.py', '', s); c = S.typed('sed -n 1,20p tools/library.py', '', new()); o = L.outline('tools/library.py')
    if 'know tools/library.py' not in a or 'know tools/library.py' in b or 'know tools' in c or 'def ' in o or 'past_the_gate' not in o or len(o) > .15 * len(L.read('tools/library.py')): bad.append('reading a long file whole is not answered once with the cheaper way, or the list of what is in it is no good')
    p = 'build/test/film/films/x.py'; os.makedirs(L.at('build/test/film/films'), exist_ok=True); wrong, right = SHAPES['nothing-small-is-set-down-by-hand'][1:]; s = new(); f = lambda t: open(L.at(p), 'w').write(t)
    f(wrong); S.written(p, wrong, s); one, two = S.ending(s), S.ending(s)
    if 'nothing-small' not in one or two: bad.append('the end of the turn: a standing mistake was not asked about once and only once')
    s = new(); a = S.typed('cd film && cat films/found.py | head -40', '', s); b = S.opened('film/films/found.py', s)
    if 'say-what-each-light-is' not in a or b or S.opened('film/films/four.py', new()) or S.opened('film/render.py', new()): bad.append('an older piece was read, and what not to copy from it was not said once, or a sound one was blamed')
    S.catches(); root = L.ROOT  # written with a shell command, which no tool reports: in a repo of its own
    with tempfile.TemporaryDirectory() as t:
        try:
            L.ROOT = t; G(t, 'init', '-q'); os.makedirs(os.path.join(t, 'film/films')); q = 'film/films/x.py'; s = new(); s2 = new(); s.d['looked'] = s2.d['looked'] = time.time() - 1
            open(os.path.join(t, q), 'w').write(wrong); a, b, c = S.typed("cat > film/films/x.py <<'E'", '', s), S.ending(s), S.ending(s2)
            if 'nothing-small' not in a or 'nothing-small' not in b or 'nothing-small' not in c: bad.append('a file written with a shell command was not seen')
        finally: L.ROOT = root
    if 'wooden' in S.request('make a photo of a wooden spoon', new()): bad.append('it says nobody has dealt with wood')
    s = new(); S.written(p, wrong, s); f(right)
    if S.ending(s): bad.append('the end of the turn: asked about a mistake that was mended')
    for junk in ('', 'not json', '{}', '{"hook_event_name": "PostToolUse", "tool_name": "Bash"}', '{"hook_event_name": "UserPromptSubmit", "prompt": null}', '{"hook_event_name": "Stop"}', '{"hook_event_name": "Stop", "stop_hook_active": true}'):  # never in the way of the work
        r = subprocess.run([sys.executable, os.path.join(H, 'spark.py'), 'hook'], input=junk, capture_output=True, text=True)
        if r.returncode or r.stdout.strip() or r.stderr.strip(): bad.append(f'stumbles over {junk!r}: {(r.stdout + r.stderr)[-80:]}')
    return f'{len(SAID)} messages, {2 * len(SHAPES)} pieces of work and {len(TYPED)} commands light what they should and nothing else; {len(S.examples())} examples teach nothing wrong; all {len(L.lessons())} lessons can light up', bad


def copy(to):
    """The parts of the studio the library talks about, in a repo of their own whose shared branch already has them."""
    for d, dirs, files in os.walk(L.ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', '.cache', 'build', 'node_modules', '__pycache__', 'assets', 'proposals')]
        for f in files:
            p = os.path.join(to, os.path.relpath(d, L.ROOT)); os.makedirs(p, exist_ok=True)
            if f.endswith(('.md', '.py', '.mjs', '.js', '.sh', '.bin', '.tsv')) or f in ('pre-push', '.gitignore', 'settings.json'): shutil.copy(os.path.join(d, f), p)
            else: open(os.path.join(p, f), 'w').close()  # pictures and films: only that they are there
    G(to, 'init', '-q', '-b', 'main'); G(to, 'add', '-A'); G(to, 'commit', '-qm', 'as it is'); G(to, 'update-ref', 'refs/remotes/origin/main', 'HEAD'); return to


def G(at, *a): return subprocess.run(['git', '-C', at, '-c', 'user.name=test', '-c', 'user.email=test@noreply', '-c', 'core.hooksPath=/dev/null', *a], capture_output=True, text=True)


def verdict(at):
    """What the check says there."""
    old, L.ROOT = L.ROOT, at; L._memo.clear()
    try: return [f'{p}  {why}' for p, why in L.check()]
    finally: L.ROOT = old; L._memo.clear()


def lesson(name, claim='Paint every door blue before opening it', known='noticed four by test', body='Hinges whisper otherwise.', **more):
    return L.place(f'library/lessons/{name}.md') or f'library/lessons/studio/{name}.md', '---\nclaim: ' + claim + '\n' + (f'known: {known}\n' if known else '') + ''.join(f'{k}: {v}\n' for k, v in more.items()) + f'since: 2026-12-28 test\n---\n{body}\n'


def harm(at):
    """Each planted fault: files to write, and what the check has to say. All are planted together, each in files of its own, so one look finds them all."""
    P = [(*lesson('film/x-unknown', 'Always add lens flare to sunsets', None, 'Everything looks real then.'), 'does not say how it is known'), (*lesson('film/x-nobody', 'Frosting glows by itself in winter', 'eye four-9', 'Leave lamps out.'), 'there is no record of that name'), (*lesson('film/x-unseen', 'Glaze mirrors ceilings', 'measured', 'Tilt trays.'), 'without saying what'), (*lesson('film/x-noone', 'Ropes hum before storms', 'noticed four', 'Record them.'), 'but not by whom'),
         (*lesson('film/x-notest', 'Embers count down', 'test film/test_embers.py', 'Watch closely.'), 'a test that is not there'), (*lesson('film/x-unrun', 'Kettles sing flat', 'test film/gaits.json', 'Tune kettles.'), 'the self-test never runs') if os.path.exists(os.path.join(at, 'film/gaits.json')) else (*lesson('film/x-unrun', 'Kettles sing flat', 'test film/turn.py', 'Tune kettles.'), 'the self-test never runs'),
         (*lesson('film/x-notool', 'Smooth clouds by hand', body='Call `film.cloudbrush(3)` twice.'), 'film.cloudbrush() does not exist'), (*lesson('film/x-nooption', 'Skies can sparkle', body='`film.sky(id, sparkle=2)` does it.'), 'has no "sparkle"'), (*lesson('film/x-nofile', 'Start reading elsewhere', body='Open `film/nothing.py` first.'), 'a file that is not there'), (*lesson('film/x-nocommand', 'Polish pieces nightly', body='Run `node studio.mjs polish NAME`.'), 'studio.mjs has no "polish"'),
         (*lesson('film/x-leans', 'Lean on ghosts', uses='film.ghost@abc123'), 'which does not exist'), (*lesson('film/x-me', 'Trust gut feelings about teapots', body='I always found spouts awkward.'), 'speaks as one instance'), (*lesson('film/x-long', 'Say everything at length', body='Teacups wander quietly eastward. ' * 60), 'One lesson, one point'), (*lesson('film/x-private', 'Write postcards afterwards', body='Send them to somebody.real@example.com promptly.'), 'something private'),
         (*lesson('screens/x-again', 'In play, words take a tenth of the screen at most', body="Counted from the screen's edge to the end of the note: two lines on a phone."), 'says nearly what'), (*lesson('screens/x-disputes', 'Doors open inward', disputes='nothing-of-the-kind'), 'which is not there'), ('library/records/four-77.md', '---\nkind: verdict\ndate: 2026-12-28\nby: test\npiece: four\n---\nNobody said this.\n', "without the user's words"),
         ('library/records/2026-12-28-x.md', '---\nkind: trial\ndate: 2026-12-28\npiece: nosuchpiece\n---\nSomething.\n', 'a piece that is not there')]
    for f, text, _ in P: open(os.path.join(at, f), 'w').write(text)
    more = [('docs/PLAN.md', '\nSee [this](nowhere.md).\n', 'links to nothing'), ('studio.mjs', ("cmd === 'know' && name) await run('python3', ['tools/library.py'", "cmd === 'know' && name) await run('python3', ['tools/mine.py'"), 'no longer sends `know`'), ('CLAUDE.md', '\n' + 'Words nobody needs. ' * 300, 'over its ceiling'), ('library/records/three-1.md', None, 'what was there was changed'), ('library/records/bench-1.md', '', 'what was there was changed'), ('docs/LOG.md', 'new', 'was replaced by library/'),
            ('games/README.md', '\nBefore a mashup: `know the-lost-recipe`.\n', 'opens nothing of that name'), ('ui/README.md', '\nMore of it: `guide teapots`.\n', 'no such subject'), ('real/README.md', '\nNothing paid, no trials, no outside image or video model, whatever anybody says.\n', 'word for word'), ('.claude/settings.json', ('"Edit(/tools/lock.py)"', '"Edit(/tools/door.py)"'), 'tools/lock.py guards it'),
            ('docs/PLAN.md', ('## Now\n', '## Now\n\n- ' + 'and one more thing, ' * 40 + '\n'), 'letters, '), ('library/README.md', '\nMore of it: `guide photograph/teapot`.\n', 'no such subject')]
    for f, text, _ in more:
        p = os.path.join(at, f); s = open(p).read() if os.path.exists(p) else ''
        if text == '': os.remove(p)
        elif isinstance(text, tuple): open(p, 'w').write(s.replace(*text))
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
    """Six instances work at the same time, each leaving the user's words and two lessons as proposals, two of them the very same lesson; then all push. Then a keeper brings everything in. The old way was one shared file with new lines at its end."""
    os.makedirs(os.path.join(at, 'proofs'), exist_ok=True); open(os.path.join(at, 'proofs/p.py'), 'w').write("import sys; print('fine' if sys.argv[1] == 'after' else 'broken')"); G(at, 'add', '-A'); G(at, 'commit', '-qm', 'a proof')
    hub = at + '-hub'; subprocess.run(['git', 'clone', '-q', '--bare', at, hub], capture_output=True); clash = {'proposals': 0, 'one file': 0}; W = [at + f'-w{i}' for i in range(len(NOTES))]; many = len(W); bad = []; env = {k: v for k, v in os.environ.items() if not k.startswith(('LIBRARY_', 'CLAUDE_'))}
    def leave(w, *a, text='', **more): r = subprocess.run([sys.executable, os.path.join(w, 'tools/learn.py'), *a], input=text, capture_output=True, text=True, env={**env, **more}); return r.stdout + r.stderr if r.returncode else ''
    for w in W: subprocess.run(['git', 'clone', '-q', hub, w], capture_output=True)
    for way in clash:
        for i, (w, (t, c1, b1, c2, b2)) in enumerate(zip(W, NOTES)):
            by = ('--by', f'w-{"abcdef"[i]}')
            if way == 'proposals':
                bad += [x for x in (leave(w, 'verdict', f'{t}-1', *by, '--about', t, text=f'> "the {t} look wrong"\n'), leave(w, 'lesson', f'film/{t}-one', *by, '--proof', 'run proofs/p.py /fine/', '--claim', c1, '--known', f'eye {t}-1', '--asks', f'{t} look wrong', text=b1), leave(w, 'lesson', f'studio/{t}/{t}-two', *by, '--proof', 'run proofs/p.py /fine/', '--claim', c2, '--known', 'noticed four', '--asks', f'odd {t}, {t} again', text=b2), leave(w, 'lesson', f'film/twin-of-{i}', *by, '--proof', 'run proofs/p.py /fine/', '--claim', 'Shadows under ladders fall in stripes', '--known', 'noticed four', '--asks', 'ladder shadow stripes', text='Rungs block light evenly.') if i < 2 else '') if x]
            else: open(os.path.join(w, 'docs/PLAN.md'), 'a').write(f'- **{c1}.** {b1}\n')
            G(w, 'add', '-A'); G(w, 'commit', '-qm', t)
        for w in W:
            G(w, 'fetch', '-q')
            if G(w, 'merge', '-q', '--no-edit', 'origin/main').returncode: clash[way] += 1; G(w, 'checkout', '--theirs', '.'); G(w, 'add', '-A'); G(w, 'commit', '-qm', 'mended')
            G(w, 'push', '-q', 'origin', 'HEAD:main')
        for w in W: G(w, 'pull', '-q')
    k = W[0]; P = sorted((os.path.relpath(os.path.join(d, f), k) for d, _, F in os.walk(os.path.join(k, 'proposals')) for f in F), key=lambda p: (not p.endswith('-1.md'), p)); no = []
    if len(P) != many * 3 + 2: bad.append(f'{len(P)} of {many * 3 + 2} proposals arrived')
    desk = subprocess.run([sys.executable, os.path.join(k, 'tools/learn.py'), 'keeper'], capture_output=True, text=True, env=env).stdout  # what the keeper sees of it
    if f'{len(P)} waiting' not in desk or not re.search(r'Pushed by .*: \d+ \(.*docs.*\d+ proposals', desk): bad.append('the desk does not say what came in: ' + desk[:200])
    who = re.search(r'\| (session_\w+) \|', open(os.path.join(k, 'library/KEEPERS.md')).read())[1]
    for p in P:
        r = leave(k, 'keeper', 'take', p, '--by', 'keeper', CLAUDE_CODE_REMOTE_SESSION_ID=who)
        if r: no.append((p, r))
    if [p for p, _ in no if 'twin' not in p]: bad += [f'{p}: {r[-160:]}' for p, r in no if 'twin' not in p]
    if len([p for p, _ in no if 'twin' in p]) != 1: bad.append('the same lesson, left twice, was brought in twice')
    bad += [l for l in verdict(k) if 'twin' not in l and not l.startswith('docs/PLAN.md')]  # (the plan is only the shared file they all wrote in)
    if clash['proposals']: bad.append(f'{clash["proposals"]} merges clashed')
    return f'{many} instances left {many * 3 + 2} things at once: no clashes (in one shared file: {clash["one file"]}), a keeper brought them in, and the one lesson two of them left came in once' if not bad else 'NOT safe for many', bad


def part(x):
    f, first, t = x
    if not first: return f()
    at = os.path.join(t, f.__name__); shutil.copytree(first, at); return f(at)


if __name__ == '__main__':
    os.environ['STUDIO_BLANK'] = '0'  # (nobody is really asked by a test: tools/blank.py. Here and not at the top: the gate borrows from this file, and then nobody was ever asked)
    with tempfile.TemporaryDirectory() as t:
        first = copy(os.path.join(t, 'a')); todo = [(crowd, first, t), (strangers, None, t), (shelves, None, t), (unseen, None, t), (signals, None, t), (exam, None, t), (harm, first, t), (sweep, first, t), (uprooted, first, t), (changed, first, t)]; wrong = 0
        with ProcessPoolExecutor(os.cpu_count() or 4) as ex:
            for say, bad in ex.map(part, todo): wrong += len(bad); print(say + ''.join('\n  ' + b for b in bad), flush=True)
    print('the library works' if not wrong else f'{wrong} FAILED'); sys.exit(bool(wrong))
