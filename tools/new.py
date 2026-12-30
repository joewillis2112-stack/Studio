"""A file to start from, with what goes wrong most already right in it.

  node studio.mjs new photo|film|screen NAME "what was asked, word for word"

Measured (library/records/2026-12-29-fresh-1): a lesson named after the work was written was opened 0 times in 11; what stood in the file they copied was kept. So the lessons are in here as code, not as advice:
a photograph starts with a real camera, lights called what they are, a photographed room held down so it only fills, things that fall, wear, and a person's height. Which room, which light and where it comes from are
drawn anew each time: one starting picture would make everybody's pictures look alike. The grey blocks are there to be thrown out, and every look says so until they are."""
import os, random, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); at = lambda *p: os.path.join(ROOT, *p)
ROOMS = 'garage bathroom hospital_room school_hall hayloft comfy_cafe phone_shop pine_attic storeroom small_empty_room_1 kiara_interior hotel_room lythwood_room church_meeting_room entrance_hall glasshouse_interior auto_service artist_workshop cowboy_town_saloon newman_cafeteria'.split()
LIGHTS = [  # (the room's lux, the one main light)
    (120, "film.window((-1.4, -.3, TOP + .8), (0, 0, TOP), (.7, .9), color='overcast')"),
    (90, "film.window((1.3, .5, TOP + .7), (0, 0, TOP), (.9, 1.1), color='shade')"),
    (60, "film.window((.3, 1.6, TOP + .9), (0, 0, TOP), (1.1, 1.2), color='overcast')"),
    (25, "film.lamp((.35, .3, TOP + 1.25), color='bulb')"),
    (40, "film.lamp((-.2, -.25, TOP + 1.5), color='tube', radius=.12)"),
    (15, "film.lamp((-.42, .22, TOP + .42), color='led', dim=.5)")]
SKIES = [('belfast_sunset_puresky', -115, 'candle'), ('overcast_soil_puresky', 40, 'bulb'), ('kloppenheim_07_puresky', 45, 'sodium')]


def make(kind, asked, dice=random.SystemRandom()):
    """The text of a new file."""
    ext = 'html' if kind == 'screen' else 'py'; t = open(at('ui' if kind == 'screen' else 'film/start', 'start.html' if kind == 'screen' else kind + '.py'), encoding='utf-8').read(); say = re.sub(r'\s+', ' ', asked).strip()
    if ext == 'html': return t.replace('ASKED FOR', say.replace('--', '-') or 'ASKED FOR')
    t = t.replace("ASKED = ''", f'ASKED = {say!r}')
    if kind == 'photo':
        lux, light = dice.choice(LIGHTS); t = re.sub(r"film\.sky\('\w+', lux=\d+", f"film.sky('{dice.choice(ROOMS)}', lux={lux}", t); t = re.sub(r'(?m)^    film\.window\(.*?\)(?=  )', lambda m: '    ' + light, t)
        x = dice.uniform(-.17, .17); t = t.replace('(0, (.02, -.24, TOP + .22)', f'(0, ({x:.2f}, {-(.24 ** 2 - x * x) ** .5:.2f}, TOP + {dice.uniform(.14, .3):.2f})').replace('roll=1.5', f'roll={dice.uniform(-2.5, 2.5):.1f}')
    if kind == 'film': sky, turn, lamp = dice.choice(SKIES); t = t.replace("'belfast_sunset_puresky'", f"'{sky}'").replace('turn=-115', f'turn={turn}').replace("'candle'", f"'{lamp}'")
    return t


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ('photo', 'film', 'screen') or not re.fullmatch(r'[\w./-]+', a[1]): sys.exit(__doc__.split('\n\n')[1])
    kind, name, asked = a[0], a[1], ' '.join(a[2:])
    f = name if name.endswith('.html') or kind == 'screen' and '/' in name else f'build/{name}.html' if kind == 'screen' else f'film/films/{os.path.basename(name).removesuffix(".py")}.py'; f += '' if f.endswith(('.html', '.py')) else '.html'
    if os.path.exists(at(f)): sys.exit(f'{f} is there already: another name, or carry on with it')
    os.makedirs(os.path.dirname(at(f)), exist_ok=True); open(at(f), 'w', encoding='utf-8').write(make(kind, asked)); stem = os.path.splitext(os.path.basename(f))[0]
    print(f'{f}: answer its first line, then put your own things where the grey blocks are.' if kind != 'screen' else f'{f}: answer the four questions at its top first.')
    if kind != 'screen' and not asked: print('Put what was asked into ASKED, word for word: every look reads it back to you.')
    print(f'Look: node studio.mjs screen {f}' if kind == 'screen' else f'Look: node studio.mjs film {stem} --still 1 --size 20')
