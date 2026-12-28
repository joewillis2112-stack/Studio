"""Does the memory work? Two proofs. 1: the user's own complaints, in their words, must each bring up the lesson that answers them. 2: mistakes planted on purpose must each be caught.
A new kind of complaint gets a line here the day it's made."""
import os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import library as L
ASK = [  # what was said, and what the answer has to contain
    ('tape measure, everything else about it looks not quite like one', r'turn\.py'), ('wood curl defying physics, others merging into each other', r'film\.(drop|physical)|agree|fallen'), ('a $10,000 camera with studio lighting', r'could be there|near window|window\('), ('absolutely 0 grain to it', r'width='),
    ('a lot of stuff had a plasticy look', r'weather|even gradient'), ('light is coming from the right and the bucket is lit as if from the left', r'agree|one story'), ('upside down words and random numbers on the front of the lens', r'[Ll]etter'), ('looks like it was perfectly set up in a studio setting', r'who took|[Aa]rrange'),
    ('holes of letters losing quality when zooming in', r'4000'), ('focused parts look like a $3000 camera but the background like an iphone', r'[Oo]ne (picture, one )?camera'), ('frosting on the spoon looks like its floating', r'smear|thins|hang'), ('glossy bananas', r'[Ww]axy|rough'),
    ('the lack of a crosshair is difficult', r'aim|asked to do'), ('every ui is lacking in personality', r'[Ww]hose hand'), ('tutorial messages take up a third of the screen', r'tenth'), ('the screen will start flashing black', r'[Rr]esiz'), ('creatures become invincible, looking at them does nothing', r'wrap'),
    ('the close up was lacking', r'detail'), ('looks like a crappy old pocket camera', r'crappy|not bad'), ('unfair to start players in the dead of night', r'[Ss]tart in light'), ('a dim red bulb in a sunlit picture', r'strength|true colour'), ('can not hear the hooves on a phone', r'300 Hz'), ('the font is exaggerated', r'loud lettering|book face')]
PLANT = [  # (file, find, put instead, what the check must say)
    ('real/README.md', None, '\n- Always add lens flare; it makes everything look real.\n', 'does not say how it is known'), ('real/README.md', None, '\n- Frosting glows by itself. [eye four-9]\n', 'verdict that is not there'), ('real/README.md', None, '\n- Grain comes from `film.grain(3)`. [once]\n', 'does not exist'), ('real/README.md', None, '\n- Use `film.sky(id, sparkle=2)`. [once]\n', 'has no "sparkle"'),
    ('docs/KNOWLEDGE.md', None, '\n## Extra\n- Bigger is better. [measured]\n', 'without saying against what'), ('docs/KNOWLEDGE.md', None, '\n## Extra\n- Cloth always fails at dusk. [seen four]\n', 'two different pieces'), ('docs/KNOWLEDGE.md', None, '\n## Extra\n- Fire is blue. [test film/test_fire.py]\n', 'test that is not there'), ('docs/KNOWLEDGE.md', None, '\n## Extra\n- Look at `film/nothing.py` first. [once]\n', 'file that is not there'),
    ('docs/KNOWLEDGE.md', None, '\n## Extra\n- **Start in light.** Give a minute to learn the hands before anything can go wrong for the player. [once]\n- **Start in light.** Give a minute to learn the hands before anything can go wrong for the player. [once]\n', 'says again'), ('docs/WORKFLOW.md', None, '\n' + 'Words nobody needs. ' * 900, 'over its ceiling'),
    ('docs/VERDICTS.md', None, '\n### four-7 · 2026-12-28 · made up\nNobody said this.\n', 'no words from the user'), ('docs/PLAN.md', None, '\nSee [this](nowhere.md).\n', 'link to nothing'), ('docs/WORKFLOW.md', None, '\nRun `node studio.mjs polish NAME`.\n', 'has no "polish"'), ('docs/PLAN.md', None, '\nSee `real/README.md`, "Round nine".\n', 'part of real/README.md that is not there')]


def exam(top=5):
    miss = [q for q, want in ASK if not any(re.search(want, p[3], re.I) for _, p in L.find(q, top))]
    return len(ASK) - len(miss), miss


def planted():
    out = []
    for f, _, text, want in PLANT:
        with tempfile.TemporaryDirectory() as t:
            for p in list(L.SIZE) + ['studio.mjs', 'tools/check.mjs', 'film/studio.py', 'real/develop.py']:
                os.makedirs(os.path.dirname(os.path.join(t, p)) or t, exist_ok=True)
                if os.path.exists(L.at(p)): shutil.copy(L.at(p), os.path.join(t, p))
            before = subprocess.run([sys.executable, L.__file__, '--check'], capture_output=True, text=True, env={**os.environ, 'LIBRARY_ROOT': t}).stdout; open(os.path.join(t, f), 'a').write(text)
            after = subprocess.run([sys.executable, L.__file__, '--check'], capture_output=True, text=True, env={**os.environ, 'LIBRARY_ROOT': t}).stdout; new = [l for l in after.split('\n') if l not in before.split('\n')]
            if not any(want in l for l in new): out.append(f'not caught: {text.strip()[:70]}')
    return out


def uprooted():
    """Take back a verdict, any verdict: every lesson standing on it must be named, or a wrong one could hide."""
    lost = []; text = L.read(L.VERDICTS)
    for id in L.verdicts():
        on = {(f, n) for f, n, l in L.relies(id) if f in L.SIZE and f != L.VERDICTS and any(k == 'eye' and id in [x.strip() for x in v.split(',')] for k, v in L.MARK.findall(l))}
        with tempfile.TemporaryDirectory() as t:
            for p in list(L.SIZE) + ['studio.mjs', 'tools/check.mjs', 'film/studio.py', 'real/develop.py']: os.makedirs(os.path.dirname(os.path.join(t, p)) or t, exist_ok=True); shutil.copy(L.at(p), os.path.join(t, p))
            open(os.path.join(t, L.VERDICTS), 'w').write(re.sub(rf'^### {id} ·.*?(?=^#)', '', text, flags=re.M | re.S)); out = subprocess.run([sys.executable, L.__file__, '--check'], capture_output=True, text=True, env={**os.environ, 'LIBRARY_ROOT': t}).stdout
        lost += [f'{id}: {f}:{n}' for f, n in on if not re.search(rf'^{re.escape(f)}:{n}  stands on a verdict', out, re.M)]
    return lost


if __name__ == '__main__':
    n, miss = exam(); print(f'{n} of {len(ASK)} complaints find their lesson' + ''.join(f'\n  missed: {q}' for q in miss)); bad = planted(); print(f'{len(PLANT) - len(bad)} of {len(PLANT)} planted mistakes caught' + ''.join('\n  ' + b for b in bad)); lost = uprooted(); print(f'{len(L.verdicts())} verdicts taken back one at a time: ' + ('every lesson on them was named' if not lost else 'MISSED ' + ', '.join(lost))); sys.exit(bool(miss or bad or lost))
