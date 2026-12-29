"""Do the starting files (tools/new.py) start right? Each main light is built, looked over and agreed with; one photograph and one film are drawn. Blender's Python: film/test_start.py [rooms 0 4: every fourth room, from the first]"""
import contextlib, importlib.util, io, os, random, re, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, 'films'), os.path.join(H, '..', 'tools')]; sys.dont_write_bytecode = True
import studio, new, spark


class Dice(random.Random):
    """Draws the light and the room it is told to, and everything else as it falls."""
    def __init__(s, light, room, seed): super().__init__(seed); s.want = (light, room)
    def choice(s, seq): return seq[s.want[0]] if seq is new.LIGHTS else s.want[1] if seq is new.ROOMS else super().choice(seq)


bad = []; part = [int(x) for x in sys.argv[2:4]] if 'rooms' in sys.argv else None; rooms = new.ROOMS[part[0]::part[1]] if part else ['lythwood_room']; T = tempfile.mkdtemp()
def build(name, text, draw=False):
    f = os.path.join(T, name + '.py'); open(f, 'w').write(text); s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); q = io.StringIO()
    with contextlib.redirect_stdout(q): film = studio.Film(name, **m.FILM); film.take = ''; m.build(film); film.scene.frame_set(1); said = film.look_over()
    left = [x for x in said if 'grey starting blocks' not in x]; bad.extend(f'{name}: {x}' for x in left); len(said) - len(left) == 1 or bad.append(f'{name}: nobody says the blocks are still in it'); m_ = re.search(r'(\d+) wrong', q.getvalue()); (not m_ or m_[1] == '0') or bad.append(f'{name}: {m_[0]}')
    bad.extend(f'{name} teaches a known mistake: {why} ({n.id})' for n, why in spark.caught('film', text)); hasattr(m, 'sound') and m.sound()
    print(f'{name}: {"right" if not left else left}', flush=True)

n = 0
for r in rooms:
    for i in range(len(new.LIGHTS)) if not part else [(n + part[0]) % 6, (n + part[0] + 3) % 6]: build(f'photo_{i}_{r}', new.make('photo', 'a "red" cup\nand it\'s wet', Dice(i, r, n))); n += 1
for i in range(0 if part else len(new.SKIES)): build(f'film_{i}', new.make('film', 'x', type('D', (random.Random,), dict(choice=lambda s, q, i=i: q[i]))(1)))
print('\n'.join(bad) or f'the starting files start right: {n} photographs, {0 if part else len(new.SKIES)} films'); sys.exit(bool(bad))
