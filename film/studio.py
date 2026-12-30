"""Claude Studio, film: realistic pictures and video, rendered with Blender's Cycles.

A film is a Python file in film/films/ that defines build(film). See film/README.md.
Everything here is free: Blender (bpy), and CC0 skies, models and textures from Poly Haven,
downloaded on first use into .cache/film/assets.
"""
import re, json, math, os, random, urllib.request
import bpy                                                              # first: the others live inside it
import addon_utils, bmesh
from mathutils import Matrix, Quaternion, Vector, noise
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CACHE = os.path.join(ROOT, '.cache', 'film', 'assets')
UA = {'User-Agent': 'claude-studio-film'}


# ---- downloads -------------------------------------------------------------------------------

def _get(url, dest):
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True); part = f'{dest}.{os.getpid()}.part'  # (its own: two renders at once may want the same file)
        for tries in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(part, 'wb') as f:
                    f.write(r.read())
                break
            except OSError:
                if tries == 3: raise
        os.replace(part, dest)
    return dest


def _files(id):
    return json.load(open(_get(f'https://api.polyhaven.com/files/{id}', os.path.join(CACHE, id, 'files.json'))))


def _size(options, res):
    """The size asked for, or the nearest one there is."""
    want = int(res[:-1])
    return min(options, key=lambda k: abs(int(k[:-1]) - want))


def hash_of(*things): import hashlib; return hashlib.sha1(b'|'.join(np.round(t, 5).tobytes() if isinstance(t, np.ndarray) else repr(t).encode() for t in things)).hexdigest()[:16]


# ---- the film --------------------------------------------------------------------------------

# What real lights are: colour in kelvin (or as r, g, b for a coloured one), how green it leans (tubes and cheap LEDs do), and how strong it is: lumens for a lamp, for the sky and sun the lux that reach open ground.
# Blender's watt is 100 lumens here, and its watt per square metre 100 lux (measured, 2026-12-28), so a bulb and the sun can share a picture at their true strengths.
LIGHTS = dict(candle=(1900, 0, 12), sodium=((1, .46, .035), 0, 10000), bulb=(2700, 0, 800), halogen=(3000, 0, 800), led=(3000, .04, 800), tube=(4000, .09, 2500), screen=(7200, 0, 80), red=((1, .012, .004), 0, 150), green=((.03, 1, .06), 0, 300), blue=((.012, .04, 1), 0, 60),
              flash=(5600, 0, 600), strobe=(5600, 0, 1000000), sun=(5400, 0, 100000), low_sun=(3300, 0, 10000), overcast=(6800, 0, 10000), shade=(8500, 0, 10000), dusk=(9500, 0, 300), moon=(4100, 0, .2))


def light_color(c, watts=1.0):
    """A light's true colour as (r, g, b), with its power set so that a lamp of any colour is as bright as a white one: a name from LIGHTS, a number of kelvin, or an (r, g, b) by hand, left as it is.
    By hand they came out too polite: a "warm bulb" typed as (1, .78, .54) is a 4500 K light, and a real one is 2700 K, (1, .42, .10)."""
    if not isinstance(c, (str, int, float)): return tuple(c), watts
    if isinstance(c, str) and not isinstance(LIGHTS[c][0], (int, float)): r = np.array(LIGHTS[c][0], float); return tuple(float(v) for v in r), watts / float(r @ [.2126, .7152, .0722])
    K, green = LIGHTS[c][:2] if isinstance(c, str) else (c, 0); x = (-.2661239e9 / K ** 3 - .2343589e6 / K ** 2 + .8776956e3 / K + .179910) if K < 4000 else (-3.0258469e9 / K ** 3 + 2.1070379e6 / K ** 2 + .2226347e3 / K + .240390)
    y = (-1.1063814 * x ** 3 - 1.34811020 * x ** 2 + 2.18555832 * x - .20219683) if K < 2222 else (-.9549476 * x ** 3 - 1.37418593 * x ** 2 + 2.09137015 * x - .16748867) if K < 4000 else (3.0817580 * x ** 3 - 5.87338670 * x ** 2 + 3.75112997 * x - .37001483)
    r = np.maximum(np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ [x / y, 1, (1 - x - y) / y], .004) * [1, 1 + green, 1]; k = float(r @ [.2126, .7152, .0722]); return tuple(float(v) for v in r / r.max()), watts * float(r.max()) / k


class Film:
    def __init__(self, name, size=(1280, 536), fps=24, seconds=6, samples=64, seed=1, blur=False, exposure=0.0):
        self.name, self.size, self.fps = name, size, fps
        self.frames = round(seconds * fps)
        self.random = random.Random(seed)
        self.lights = 'main'                                             # lamps added now belong to this group (world/bake.py bakes each apart)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        addon_utils.enable('cycles', default_set=True)
        s = self.scene = bpy.context.scene
        s.render.engine = 'CYCLES'
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *size, 100
        s.render.fps, s.frame_start, s.frame_end = fps, 1, self.frames
        s.render.use_persistent_data = True
        s.render.use_motion_blur, s.render.motion_blur_shutter = blur, 0.5     # triples a frame's time with many scattered things
        s.render.image_settings.file_format = 'PNG'
        c = s.cycles
        c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.04
        c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 2
        c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 4, 16, 0
        c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive = 6, False, False
        c.use_animated_seed = True
        s.view_settings.view_transform, s.view_settings.exposure = 'AgX', exposure
        self._placed, self._seen_to, self._subject, self._agreed = [], set(), None, False  # (what look_over needs)
        s.world = bpy.data.worlds.new('World')

    def photo(self, samples=300, **camera):
        """For one still meant to pass as a photograph (see ../real/README.md): light kept honest, then a camera's own faults. camera: what develop() takes (ev, iso, warm, ...)."""
        c = self.scene.cycles
        c.samples, c.adaptive_threshold, c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = samples, .012, 14, 6, 6, 12
        c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive, c.blur_glossy = 20, True, True, .3
        c.denoising_prefilter, c.denoising_input_passes, c.filter_width = 'ACCURATE', 'RGB_ALBEDO_NORMAL', 1.2
        self.camera_faults = camera; self.body = camera.get('camera')  # (from here on, a light with no colour given gets its true one)
        if not getattr(self, '_sky', None): w = self.scene.world; w.color = (0, 0, 0); w.use_nodes = True; [n.inputs['Strength'].__setattr__('default_value', 0) for n in w.node_tree.nodes if n.type == 'BACKGROUND']  # an empty world glows a faint grey, 16 lux of it: no room was ever dark
        i = self.scene.render.image_settings
        i.file_format, i.color_depth = 'OPEN_EXR', '16'

    # -- light

    def sky(self, id, res='4k', strength=1.0, turn=0.0, seen=1.0, tint=(1, 1, 1), cap=0.0, lux=None):
        """A photographed sky that lights the scene. turn: degrees; None: a room turns itself, once the camera is there, so that its bright side is on the main light's side. seen: how bright the camera sees it, against its light.
        cap: its own lamps and windows, held down to this many times its middle tone (4 is good), so it only fills. Always give it when something else (`window`, `sun`, `lamp`) is the main light: a photographed room has
        lamps of its own, and they light the wrong side of things ("the shadows, but still lit up as if they are in the light", the user, 2026-12-24). `agree()` checks.
        lux: how much light it gives, in place of strength: a room by day 100 to 500, an office 400, what comes back off the walls of a lamp-lit room 20 to 60, a dark room under 1."""
        self._free = turn is None; turn = turn or 0.0; f = _files(id)['hdri']
        r = _size(f, res)
        path = _get(f[r]['hdr']['url'], os.path.join(CACHE, id, f'{id}_{r}.hdr'))
        w = self.scene.world
        w.use_nodes = True
        t = w.node_tree
        t.nodes.clear()
        n, l = t.nodes.new, t.links.new
        coord, mapping, env, out = n('ShaderNodeTexCoord'), n('ShaderNodeMapping'), n('ShaderNodeTexEnvironment'), n('ShaderNodeOutputWorld')
        env.image = bpy.data.images.load(path)
        mapping.inputs['Rotation'].default_value[2] = math.radians(turn)
        l(coord.outputs['Generated'], mapping.inputs[0]); l(mapping.outputs[0], env.inputs[0])
        light, view, mix, ray = n('ShaderNodeBackground'), n('ShaderNodeBackground'), n('ShaderNodeMixShader'), n('ShaderNodeLightPath')
        if lux is not None: q = self._room(env.image, turn, 1.0, cap)['falls']; strength = lux / 100 / max(1e-6, sum(q(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))) / 5)
        for b, k in ((light, strength), (view, strength * seen)):
            tn = n('ShaderNodeMix'); tn.data_type, tn.blend_type = 'RGBA', 'MULTIPLY'
            tn.inputs[0].default_value = 1
            src = env.outputs[0]
            if cap and b is light:
                c = n('ShaderNodeMix'); c.data_type, c.blend_type = 'RGBA', 'DARKEN'; c.inputs[0].default_value = 1; l(src, c.inputs[6]); v = cap * self._room(env.image, turn, strength, cap)['middle']; c.inputs[7].default_value = (v, v, v, 1); src = c.outputs[2]
            l(src, tn.inputs[6]); tn.inputs[7].default_value = (*tint, 1)
            l(tn.outputs[2], b.inputs[0]); b.inputs[1].default_value = k
        self._sky = dict(image=env.image, turn=turn, strength=strength, cap=cap)
        l(ray.outputs['Is Camera Ray'], mix.inputs[0]); l(light.outputs[0], mix.inputs[1]); l(view.outputs[0], mix.inputs[2])
        l(mix.outputs[0], out.inputs[0])

    def _room(self, image, turn, strength, cap=0.0):
        """How much light a photographed sky puts on a surface facing each way."""
        w, h = image.size; a = np.empty(w * h * 4, np.float32); image.pixels.foreach_get(a); k = max(1, h // 256); a = a.reshape(h, w, 4)[..., :3][:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 3).mean((1, 3)) @ [.2126, .7152, .0722]; H, W = a.shape; mid = float(np.median(a)); a = np.minimum(a, cap * mid) if cap else a
        el = (np.arange(H) + .5) / H * np.pi - np.pi / 2; az = (.5 - (np.arange(W) + .5) / W) * 2 * np.pi - math.radians(turn); D = np.stack([np.cos(el)[:, None] * np.cos(az), np.cos(el)[:, None] * np.sin(az), np.repeat(np.sin(el)[:, None], W, 1)], 2); q = np.where(D[..., 2] > -.02, a * (np.cos(el) * np.pi / H * 2 * np.pi / W)[:, None], 0) * strength; self._sky = dict(image=image, turn=turn, strength=strength, cap=cap); return dict(middle=mid, falls=lambda n: float((q * np.maximum(D @ np.asarray(n, float), 0)).sum()))

    def _turn(self, at):
        """Turns the photographed room so that it lights the side the main light does: the bright side of the one is the bright side of the other, whatever room it is."""
        bpy.context.view_layer.update(); way = np.zeros(3)
        for o in self.scene.objects:
            if o.type != 'LIGHT' or o.name.startswith('flash'): continue
            M = np.array(o.matrix_world); r = M[:3, 2] if o.data.type == 'SUN' else M[:3, 3] - np.asarray(at, float); q = np.linalg.norm(r); way += r / q * o.data.energy / (1 if o.data.type == 'SUN' else 4 * math.pi * q * q)
        self._free = False; way[2] = 0; q = np.linalg.norm(way)
        if q < 1e-9: return
        way /= q; k = dict(self._sky); falls = self._room(**{**k, 'turn': 0.0})['falls']; rot = lambda v, d: (v[0] * math.cos(d) - v[1] * math.sin(d), v[0] * math.sin(d) + v[1] * math.cos(d), 0)
        best = max(range(0, 360, 15), key=lambda t: falls(rot(way, math.radians(t))) - falls(rot(-way, math.radians(t))))  # (turning the room one way is turning what it lights the other)
        self._sky = {**k, 'turn': float(best)}; next(n for n in self.scene.world.node_tree.nodes if n.type == 'MAPPING').inputs['Rotation'].default_value[2] = math.radians(best)

    def agree(self, at=(0, 0, 0), say=True):
        """Do the lights tell one story? Adds up what reaches each side of a small thing at `at`, main lights and photographed room apart. The side away from the shadow must be the bright one. Returns True if it holds."""
        bpy.context.view_layer.update(); S = dict(right=(1, 0, 0), left=(-1, 0, 0), front=(0, -1, 0), back=(0, 1, 0), top=(0, 0, 1)); key = dict.fromkeys(S, 0.0); way = np.zeros(3)
        for o in self.scene.objects:
            if o.type != 'LIGHT' or o.name.startswith('flash'): continue
            M = np.array(o.matrix_world); d = o.data
            if d.type == 'SUN': v, e = M[:3, 2], d.energy
            else: r = M[:3, 3] - np.asarray(at, float); q = np.linalg.norm(r); v = r / q; e = d.energy / (math.pi * q * q) * (max(0.0, float(M[:3, 2] @ v)) if d.type == 'AREA' else .25)
            way += v * e
            for n, f in S.items(): key[n] += e * max(0.0, float(np.dot(v, f)))
        k = getattr(self, '_sky', None); R = self._room(**k) if k else None; fill = {n: R['falls'](f) if R else 0.0 for n, f in S.items()}; full = {n: key[n] + fill[n] for n in S}; ok = True; sides = [n for n in S if n != 'top']
        lit = max(sides, key=(key if np.linalg.norm(way) > 0 else fill).get); dark = dict(right='left', left='right', front='back', back='front')[lit]
        if np.linalg.norm(way) > 0 and key[dark] < .25 * key[lit]: ok = fill[dark] < 1.35 * max(fill[lit], 1e-6) and full[dark] < .4 * full[lit]  # (or a second light of the scene's own explains that side)
        self._agreed = say; self._story = (ok, sum(key.values()), sum(fill.values()), lit, dark)
        if say: print('light:', ' '.join(f'{n} {full[n]:.1f}' for n in S), f"| main light from the {lit}; the far side gets {100 * full[dark] / max(full[lit], 1e-6):.0f}% of it; the room alone puts {fill[dark] / max(fill[lit], 1e-6):.1f} times as much there", '| agrees' if ok else '| THE LIGHTS DISAGREE: cap the sky, or turn it', flush=True)
        return ok

    def sun(self, elevation, heading, strength=None, color=(1, .9, .8), size=.5):
        d = bpy.data.lights.new('sun', 'SUN')
        color, strength = light_color(color, strength if strength is not None else LIGHTS[color][2] / 100 if isinstance(color, str) else 3); d.energy, d.color, d.angle = strength, color, math.radians(size); self.scene.cycles.sample_clamp_indirect = max(self.scene.cycles.sample_clamp_indirect, 3 * strength) if strength > 20 else self.scene.cycles.sample_clamp_indirect
        o = self.add(bpy.data.objects.new('sun', d))
        o.rotation_euler = (math.radians(90 - elevation), 0, math.radians(heading))
        return o

    def lamp(self, at, power=None, color=None, radius=.04, flicker=0.0, speed=6, seed=0, skip=(), only=(), dim=1.0, globe=0.0):
        """A small light. Leave power out and it is as strong as the real thing (LIGHTS); dim: 0 to 1, a dimmer. Its strength never depends on the picture: beside the sun a dim red bulb tints what is next to it and no more,
        in a black room the same bulb is all there is, because the camera opens up (the user, 2026-12-28).
        globe: the radius of a frosted globe you can see, which then gives the light itself. flicker: 0..1, how much its power wanders, as a flame's does.
        skip: things it doesn't light (the logs right under it, which it would bleach). only: the only things it lights."""
        color = color or ('bulb' if getattr(self, 'body', None) else (1, .55, .22)); color, power = light_color(color, power if power is not None else dim * (LIGHTS[color][2] if isinstance(color, str) else 800) / 100)
        if globe: bpy.ops.mesh.primitive_uv_sphere_add(radius=globe, location=at, segments=96, ring_count=48); o = bpy.context.object; o.name = 'globe'; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.append(self.paint((.78, .77, .74), .35, glow=(color, power / (4 * math.pi ** 2 * globe ** 2)), name='globe')); return o
        d = bpy.data.lights.new('lamp', 'POINT')
        d.energy, d.color, d.shadow_soft_size = power, color, radius
        o = self.add(bpy.data.objects.new('lamp', d))
        o.location = at
        o['lights'], o['power'] = self.lights, power
        if skip or only:
            col = bpy.data.collections.new('lit')
            for x in skip or only:
                for y in (x, *x.children_recursive): col.objects.link(y)
            o.light_linking.receiver_collection = col
            if skip:
                for c in col.collection_objects: c.light_linking.link_state = 'EXCLUDE'
        if flicker:
            for f in range(0, self.frames + 2):
                t = f / self.fps * speed
                k = noise.noise((t, seed * 7.3, 0)) * .7 + noise.noise((t * 2.7, seed * 7.3, 5)) * .3
                d.energy = power * (1 + flicker * k)
                d.keyframe_insert('energy', frame=f)
        return o

    # -- things

    def softbox(self, at, facing, size=(.9, 1.2), dim=1.0, color='strobe'):
        """A photographer's light: a flash behind a big white cloth, so strong for its instant that the room's own lamps hardly count. The key at 45 degrees and near; a second, dim=.2 or so, to fill; a third from behind for the edge."""
        color, power = light_color(color, dim * LIGHTS[color][2] / 100); d = bpy.data.lights.new('softbox', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', *size, power, color; o = self.add(bpy.data.objects.new('softbox', d)); o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(facing) - Vector(at)).to_track_quat('-Z', 'Y'); o.visible_camera = False
        c = self.scene.cycles; c.sample_clamp_indirect = max(c.sample_clamp_indirect, power); return o

    def flash(self, power=6.0, up=.055, side=-.03, color='flash'):
        """The little flash on a pocket camera or phone, just beside the lens: flat, hard, hot on anything shiny, and gone a couple of metres away. Call after camera(). Keep the room dim with it."""
        color, power = light_color(color, power); d = bpy.data.lights.new('flash', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', .022, .012, power, color; o = self.add(bpy.data.objects.new('flash', d)); o.parent = self.scene.camera; o.location = (side, up, .0); o.visible_camera = False; return o

    def add(self, o, parent=None):
        self.scene.collection.objects.link(o)
        if parent: o.parent = parent
        return o

    def group(self, name, at=(0, 0, 0), turn=0, tilt=(0, 0), scale=1):
        e = self.add(bpy.data.objects.new(name, None))
        e.location, e.scale = at, (scale,) * 3
        e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(turn))
        return e

    def load(self, id, res='2k', lod=0):
        """A Poly Haven model's objects, not placed yet. lod: the level of detail to keep, where it has them."""
        f = _files(id)['blend']
        r = _size(f, res)
        entry = f[r]['blend']
        base = os.path.join(CACHE, id, r)
        path = _get(entry['url'], os.path.join(base, os.path.basename(entry['url'])))
        for name, inc in entry.get('include', {}).items():
            _get(inc['url'], os.path.join(base, name))
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = src.objects
        objs = [o for o in dst.objects if o]
        # Some files also hold the demo the pieces were made for (a whole ball of grass): not a piece.
        objs = [o for o in objs if 'geometry_nodes' not in o.name and 'geonodes' not in o.name]
        # Others hold their animator's handles and labels (one put NO KEY on our garage wall, and lifted its tool chest off the floor): never drawn, never measured.
        objs = [o for o in objs if not o.name.lower().startswith(('wdg', 'wgt', 'widget', 'cs_')) and not (o.type == 'MESH' and not o.data.materials and o.hide_render)]
        level = lambda o: int(o.name.split('_LOD')[1][0]) if '_LOD' in o.name else 0
        base = lambda o: o.name.split('_LOD')[0]
        kept = {}
        for o in objs: kept.setdefault(base(o), []).append(o)
        drops = lambda a, b: len(b) == len(a) + 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))  # a slip of its maker: `boots_dirt_r_LOD0` beside `boots_dirty_r_LOD1` is one boot, not two
        for a in list(kept):
            if (b := next((b for b in kept if '_LOD' in kept[a][0].name and drops(a, b) and not {level(o) for o in kept[a]} & {level(o) for o in kept[b]}), None)): kept[b] += kept.pop(a)
        best = [min(v, key=lambda o: abs(level(o) - lod)) for v in kept.values()]                      # one of each
        for o in best:  # some hang their material on the object and leave the mesh's own place empty: whoever goes through a mesh's materials falls over it
            if o.type != 'MESH' or not any(s.link == 'OBJECT' and s.material for s in o.material_slots): continue
            if o.data.users > 1: o.data = o.data.copy()
            for x in o.material_slots:
                if x.link == 'OBJECT' and (m := x.material): x.link = 'DATA'; x.material = m
        return best

    def model(self, id, at=(0, 0, 0), turn=0, tilt=(0, 0), scale=1, res='2k', only=None, center=True, parent=None):
        """A Poly Haven model, set on the ground at a place. only: a part of the names to keep."""
        objs = [o for o in self.load(id, res) if o.type in ('MESH', 'EMPTY') and (not only or only in o.name)]
        root = self.group(id, at, turn, tilt, scale)
        if parent: root.parent = parent
        for o in objs: self.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
        mid = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2, (min(p.y for p in pts) + max(p.y for p in pts)) / 2, min(p.z for p in pts)))
        for o in objs:
            if o.parent not in objs:
                if center: o.location -= mid
                o.parent = root
        root['size'] = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]; root['some'] = bool(only); self._placed.append(root)
        return root

    def outside(self, uid, at=(0, 0, 0), turn=0, tilt=(0, 0), size=.3, only=None, still=None):
        """A thing from the big outside library: find it first with `python film/objaverse.py WORDS`. size: its longest side, in metres. only, still: part of the names to keep; the frame of its own animation to hold it at.
        Returns its meshes. They're other people's uploads: look at every side, and weather() them."""
        import objaverse; old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=objaverse.glb(uid)); new = [o for o in bpy.data.objects if o not in old]
        if still is not None: self.scene.frame_set(still)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
        for o in new:  # baked down to plain meshes: no bones, no parents, no surprises
            if o.type == 'MESH' and (not only or only in o.name) and len(o.data.polygons) and not o.name.startswith('Icosphere'): me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); out.append(self.add(bpy.data.objects.new(o.name.split('.')[0], me)))
        for o in new: bpy.data.objects.remove(o)
        P = np.concatenate([self._points(o) for o in out]); lo, hi = P.min(0), P.max(0); k = size / (hi - lo).max(); root = self.group('outside ' + uid[:6], at, turn, tilt)
        for o in out: o.data.transform(Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); o.parent = root
        bpy.context.view_layer.update(); return out

    def mesh(self, name, verts, faces, material=None, smooth=False, parent=None, uvs=None):
        m = bpy.data.meshes.new(name)
        m.from_pydata(verts, [], faces)
        if uvs:
            layer = m.uv_layers.new(name='UVMap')
            for loop in m.loops: layer.data[loop.index].uv = uvs[loop.vertex_index]
        if smooth: m.shade_smooth()
        o = self.add(bpy.data.objects.new(name, m), parent)
        if material: m.materials.append(material)
        return o

    def box(self, size, at=(0, 0, 0), rot=(0, 0, 0), material=None, bevel=.006, parent=None, rough=0.0, name='box'):
        """A beveled block. rough: how far its corners wander (metres), so cut wood isn't perfect."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector([self.random.uniform(-rough, rough) for _ in range(3)])
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .3), segments=2, affect='EDGES', profile=.6)
        m = bpy.data.meshes.new(name)
        bm.to_mesh(m); bm.free()
        o = self.add(bpy.data.objects.new(name, m), parent)
        o.location, o.rotation_euler = at, [math.radians(a) for a in rot]
        if material: m.materials.append(material)
        return o

    def tube(self, points, radius, material=None, parent=None, sides=6, name='tube'):
        """A round rod along points: rope, hoops, handles."""
        c = bpy.data.curves.new(name, 'CURVE')
        c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', radius, sides // 2, True
        s = c.splines.new('POLY')
        s.points.add(len(points) - 1)
        for p, q in zip(s.points, points): p.co = (*q, 1)
        o = self.add(bpy.data.objects.new(name, c), parent)
        if material: c.materials.append(material)
        return o

    def lathe(self, name, profile, material=None, at=(0, 0, 0), n=160):
        """Anything turned on a wheel: a mug, a glass, a bowl, a bottle, the foot of a lamp. profile: (radius, height) points, up the outside, over the rim and down the inside; studio.curve(points) makes them smooth.
        Drawn the other way round it comes out the same: a solid has to face outwards, or its glass looks like polished metal (seen by an instance called sinkhand, 2026-12-29)."""
        p = np.array(profile, float)
        if ((p[1:, 1] - p[:-1, 1]) * (p[1:, 0] + p[:-1, 0])).sum() < 0: p = p[::-1]
        v = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in p for j in range(n)]
        o = self.mesh(name, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)], material, smooth=True); o.location = at; return o

    # -- surfaces

    def material(self, id, scale=1.0, res='2k', tint=None, rough=None, bump=1.0, space='Object', dark=1.0):
        """A Poly Haven surface. scale: metres one tile covers. Projected from all sides, so any shape takes it."""
        f = _files(id)
        m = bpy.data.materials.new(id)
        m.use_nodes = True
        t = m.node_tree
        n, l = t.nodes.new, t.links.new
        bsdf = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
        coord, mapping = n('ShaderNodeTexCoord'), n('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (1 / scale,) * 3
        l(coord.outputs[space], mapping.inputs[0])

        def tex(kind, color):
            maps = next((f[k] for k in f if k.lower() == kind), None)
            if not maps: return None
            r = _size(maps, res)
            ext = 'jpg' if 'jpg' in maps[r] else 'png'
            i = n('ShaderNodeTexImage')
            i.image = bpy.data.images.load(_get(maps[r][ext]['url'], os.path.join(CACHE, id, f'{kind}_{r}.{ext}')), check_existing=True)
            if not color: i.image.colorspace_settings.name = 'Non-Color'
            if space != 'UV': i.projection, i.projection_blend = 'BOX', .25
            l(mapping.outputs[0], i.inputs[0])
            return i.outputs[0]

        col = tex('diffuse', True)
        mul = n('ShaderNodeMix'); mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
        mul.inputs[0].default_value = 1
        l(col, mul.inputs[6]); mul.inputs[7].default_value = (*[c * dark for c in (tint or (1, 1, 1))], 1)
        l(mul.outputs[2], bsdf.inputs['Base Color'])
        r = tex('rough', False)
        if rough is not None: bsdf.inputs['Roughness'].default_value = rough
        elif r: l(r, bsdf.inputs['Roughness'])
        h = tex('displacement', False)
        if h and bump:
            b = n('ShaderNodeBump')
            b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = min(1, bump), .012 * scale * max(1, bump)
            l(h, b.inputs['Height']); l(b.outputs[0], bsdf.inputs['Normal'])
        return m

    def slab(self, id, size, at=(0, 0, 0), thick=.04, tile=1.0, deep=None, step=.001, res='4k', shift=(0, 0), **material):
        """A flat surface with its cracks and gaps really cut into it, so they hold shadow (a bump map only paints them: "plasticky", the user, 2026-12-24). size: metres. deep: from the highest point to the lowest; left out, 6 mm for planks and stone and a third of a millimetre for what is smooth (veneer, laminate, marble): at 6 mm a veneered table is torn to splinters.
        Returns (what is seen, a coarser copy that is never drawn, for things to fall on)."""
        deep = deep if deep is not None else .0003 if re.search('veneer|laminate|marble|linoleum|plaster|granite_tile|leather|terrazzo', id) else .006
        mat = self.material(id, 1.0, res, space='UV', bump=material.pop('bump', .5), **material); f = _files(id); maps = next(f[k] for k in f if k.lower() == 'displacement'); r = _size(maps, res); ext = 'jpg' if 'jpg' in maps[r] else 'png'; i = bpy.data.images.load(_get(maps[r][ext]['url'], os.path.join(CACHE, id, f'displacement_{r}.{ext}')), check_existing=True); i.colorspace_settings.name = 'Non-Color'
        w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., 0]; a = (a + np.roll(a, 1, 0) + np.roll(a, 1, 1) + np.roll(a, (1, 1), (0, 1))) / 4; lo, hi = np.percentile(a, [.2, 99.8]); a = (np.clip((a - lo) / (hi - lo), 0, 1.05) - 1) * deep; out = []
        for st, seen in ((step, True), (max(step, .006), False)):
            nx, ny = int(size[0] / st) + 1, int(size[1] / st) + 1; X_, Y_ = np.meshgrid(np.linspace(0, size[0], nx), np.linspace(0, size[1], ny)); U, V = (X_ + shift[0]) / tile, (Y_ + shift[1]) / tile; k = max(1, int(st / tile * w / 2)); H = a if seen else np.maximum.reduce([np.roll(a, (j * k, q * k), (0, 1)) for j in (-1, 0, 1) for q in (-1, 0, 1)]); Z = H[(V * h).astype(int) % h, (U * w).astype(int) % w]
            rim = np.minimum.reduce([X_, size[0] - X_, Y_, size[1] - Y_]); Z = Z - .003 * np.clip(1 - rim / .004, 0, 1) ** 2; P = np.c_[(X_ - size[0] / 2).ravel(), (Y_ - size[1] / 2).ravel(), Z.ravel()]; idx = np.arange(nx * ny).reshape(ny, nx); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); ring = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; m = len(ring); n = len(P); low = P[ring].copy(); low[:, 2] = -thick; P = np.r_[P, low]; F = np.r_[F, np.stack([ring, n + np.arange(m), n + (np.arange(m) + 1) % m, np.roll(ring, -1)], -1)]
            me = bpy.data.meshes.new(f'slab_{id}'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); uv = np.r_[np.c_[U.ravel(), V.ravel()], np.c_[U.ravel(), V.ravel()][ring] + [0, thick / tile]]; L = me.uv_layers.new(name='uv'); L.data.foreach_set('uv', uv[F.ravel()].astype(np.float32).ravel()); me.materials.append(mat); o = self.add(bpy.data.objects.new(f'slab_{id}', me)); o.location = at; out.append(o)
        out[1].hide_render = True; out[0]['skip'] = out[1]['feel'] = 1; bpy.context.view_layer.update(); return out

    def weather(self, things, dust=.35, specks=.4, scuffs=.4, chips=.35, under=(.32, .30, .28), metal=0.0, dirt=(.42, .37, .30), soft=.6, near=.006, seed=0, skip=()):
        """What years do to a surface, over whatever material a thing already has: dust that settles on top and packs into corners, single specks, scuffs that change the shine, edges worn through to what is `under`.
        0 to 1 each. metal: 1 if what shows through is bare metal. soft: how much light scatters in the surface instead of sitting on it like on new plastic. Clean, even surfaces are what looks computer-made."""
        done = {}
        for o in (x for t in things for x in self._parts(t)):
            for slot in o.material_slots:
                m = slot.material
                if not m or not m.node_tree or any(k in m.name for k in skip): continue  # (skip: glass, by part of its material's name)
                if m.name in done: slot.material = done[m.name]; continue
                name = m.name; m = slot.material = done[name] = m.copy(); m['worn'] = 1; t = m.node_tree; b = next((x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if not b: continue
                n, l = t.nodes.new, t.links.new; I = b.inputs
                def mth(op, a, c=0.0, e=0.0):
                    x = n('ShaderNodeMath'); x.operation = op; x.use_clamp = op in ('MULTIPLY', 'ADD') and False
                    for i, v in enumerate((a, c, e)): l(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v)
                    return x.outputs[0]
                def ramp(v, lo, hi): x = n('ShaderNodeMapRange'); l(v, x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = lo, hi; return x.outputs[0]
                def mix(f, a, c, kind='RGBA'):
                    x = n('ShaderNodeMix'); x.data_type = kind; i, j, k = (6, 7, 2) if kind == 'RGBA' else (2, 3, 0); l(f, x.inputs[0]) if hasattr(f, 'links') else setattr(x.inputs[0], 'default_value', f)
                    for v, q in ((a, i), (c, j)): l(v, x.inputs[q]) if hasattr(v, 'links') else setattr(x.inputs[q], 'default_value', (*v, 1) if kind == 'RGBA' else v)
                    return x.outputs[k]
                val = lambda s_: I[s_].links[0].from_socket if I[s_].links else (tuple(I[s_].default_value)[:3] if s_ == 'Base Color' else I[s_].default_value); geo = n('ShaderNodeNewGeometry'); co = n('ShaderNodeTexCoord').outputs['Object']; sh = n('ShaderNodeVectorMath'); l(co, sh.inputs[0]); sh.inputs[1].default_value = (seed * 1.7, seed * .9, seed * 2.3); co = sh.outputs[0]
                def noise_(scale, detail=4, stretch=None, turn=0):
                    v = co
                    if stretch: q = n('ShaderNodeMapping'); q.inputs['Scale'].default_value, q.inputs['Rotation'].default_value = stretch, (turn * .7, turn * 1.3, turn); l(co, q.inputs[0]); v = q.outputs[0]
                    x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = scale, detail; l(v, x.inputs[0]); return x.outputs[0]
                z = n('ShaderNodeSeparateXYZ'); l(geo.outputs['Normal'], z.inputs[0]); up = ramp(z.outputs[2], .15, .95); ao = n('ShaderNodeAmbientOcclusion'); ao.samples, ao.inputs['Distance'].default_value = 3, near; pit = ramp(ao.outputs['AO'], .92, .45); big = noise_(26, 6); mid = noise_(140, 5); fine = noise_(900, 3); col, ro, me = val('Base Color'), val('Roughness'), val('Metallic')
                # worn edges: where a rounded copy of the surface disagrees with the real one
                bv = n('ShaderNodeBevel'); bv.samples, bv.inputs['Radius'].default_value = 4, near * .28; dt = n('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; l(bv.outputs[0], dt.inputs[0]); l(geo.outputs['Normal'], dt.inputs[1]); edge = mth('MULTIPLY', ramp(dt.outputs['Value'], .995, .90), mth('SUBTRACT', 1, pit)); worn = ramp(mth('ADD', mth('MULTIPLY', edge, .55 * chips + .12), mth('ADD', mth('MULTIPLY', mid, .55), mth('MULTIPLY', big, .30))), .66 - .10 * chips, .70 - .10 * chips); spot = ramp(mth('ADD', mth('MULTIPLY', noise_(330, 4), .7), mth('MULTIPLY', big, .3)), .745 - .07 * chips, .765 - .07 * chips); worn = mth('MAXIMUM', worn, spot); worn = mth('MULTIPLY', worn, 1.0 if chips else 0.0)
                # scuffs: long thin lines, several ways
                sc = [ramp(noise_(70, 2, (1, 34, 34), k * 1.1 + .3), .70 - .05 * scuffs, .73 - .05 * scuffs) for k in range(3)]; sc = mth('MULTIPLY', mth('MAXIMUM', mth('MAXIMUM', sc[0], sc[1]), sc[2]), ramp(big, .42, .60)); sc = mth('MULTIPLY', sc, min(1, scuffs * 1.6))
                # dust: a film on what faces up, packed in what is hidden, and grains one by one
                film_ = mth('MULTIPLY', mth('ADD', mth('MULTIPLY', up, mth('MULTIPLY', ramp(big, .30, .72), .55)), mth('MULTIPLY', pit, .8)), dust); film_ = mth('MULTIPLY', film_, ramp(fine, .25, .62)); vo = n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 900; l(co, vo.inputs[0]); pk = n('ShaderNodeSeparateColor'); l(vo.outputs['Color'], pk.inputs[0]); grain = mth('LESS_THAN', vo.outputs['Distance'], mth('MULTIPLY', ramp(pk.outputs[0], 1 - .16 * specks, 1), .55)); grain = mth('MULTIPLY', grain, mth('MULTIPLY', ramp(z.outputs[2], .0, .5), ramp(big, .38, .60)))
                col = mix(worn, col, under); lum = mth('MULTIPLY', sc, .30); col = mix(lum, col, (.55, .53, .50)); stain = n('ShaderNodeHueSaturation'); l(col, stain.inputs['Color']); l(mth('ADD', .86, mth('MULTIPLY', mid, .28)), stain.inputs['Value']); l(mth('ADD', .80, mth('MULTIPLY', big, .30)), stain.inputs['Saturation']); col = mix(film_, stain.outputs[0], dirt); col = mix(mth('MULTIPLY', grain, .85), col, tuple(min(1, 1.5 * c) for c in dirt)); l(col, I['Base Color'])
                r = mth('ADD', ro, mth('MULTIPLY', mth('SUBTRACT', mid, .5), .30)); r = mth('ADD', r, mth('MULTIPLY', mth('SUBTRACT', big, .5), .25)); r = mix(sc, r, .30, 'FLOAT'); r = mix(worn, r, .38 if metal else .7, 'FLOAT'); r = mix(mth('MAXIMUM', film_, grain), r, .95, 'FLOAT'); l(mth('MINIMUM', mth('MAXIMUM', r, .08), 1), I['Roughness'])
                me = mix(worn, me, metal, 'FLOAT'); l(mix(mth('MAXIMUM', film_, grain), me, 0.0, 'FLOAT'), I['Metallic']); I['Diffuse Roughness'].default_value = soft
                bp = n('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .6, .0002; hgt = mth('ADD', mth('MULTIPLY', fine, .55), mth('ADD', mth('MULTIPLY', grain, 1.5), mth('MULTIPLY', worn, -1.2))); hgt = mth('SUBTRACT', hgt, mth('MULTIPLY', sc, .5)); l(hgt, bp.inputs['Height'])
                if I['Normal'].links: l(I['Normal'].links[0].from_socket, bp.inputs['Normal'])
                l(bp.outputs[0], I['Normal'])

    def window(self, at, facing, size=(1.0, 1.2), power=None, color=None, panes=(2, 3), bar=.03):
        """A real window at a real distance: brighter near it than far from it, shadows sharp at the foot of a thing and soft at their end, and its bars in every reflection. at: its middle. facing: a point it looks at. Leave power out and it lets in what is really outside: color='overcast', 'shade', 'dusk', 'moon'.
        A photographed room alone (`sky`) lights everything evenly from very far away; turn it down to about a quarter and let this do the work."""
        color = color or ('overcast' if getattr(self, 'body', None) else (.86, .93, 1)); color, power = light_color(color, power if power is not None else .8 * size[0] * size[1] * LIGHTS[color][2] / 100 if isinstance(color, str) else 60); g = self.group('window', at); q = (Vector(facing) - Vector(at)).to_track_quat('-Z', 'Y'); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = q; nx, ny = panes; w, h = (size[0] - bar * (nx + 1)) / nx, (size[1] - bar * (ny + 1)) / ny
        for i in range(nx):
            for j in range(ny): d = bpy.data.lights.new('pane', 'AREA'); d.shape, d.size, d.size_y = 'RECTANGLE', w, h; k = .75 + .5 * j / max(1, ny - 1); d.energy = power * k / (nx * ny); d.color = tuple(c * (1 if c > .9 else .97 + .03 * k) for c in color); o = self.add(bpy.data.objects.new('pane', d), g); o.location = (-size[0] / 2 + bar + w / 2 + i * (w + bar), -size[1] / 2 + bar + h / 2 + j * (h + bar), 0); o.visible_camera = False
        return g

    def paint(self, color, rough=.6, metal=0.0, glow=None, name='paint'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = (*color, 1), rough, metal
        if glow: b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*glow[0], 1), glow[1]
        return m

    def set_down(self):
        """Remembers everything placed so far as something to rest things on. Call it after the big things, before scattering many small ones: `under` is then quick."""
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update(); V, F, k = [], [], 0
        for o in self.scene.objects:
            if o.type != 'MESH' or not o.data.polygons or o.get('skip') or (o.hide_render and not o.get('feel')): continue
            m, n = o.data, len(o.data.vertices); m.calc_loop_triangles(); v = np.empty(n * 3); m.vertices.foreach_get('co', v); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); M = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F.append(t.reshape(-1, 3) + k); k += n
        self.resting = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist())

    def under(self, x, y, top=3.0):
        """How high the first thing below (x, y) is: set things on it, not in it."""
        if getattr(self, 'resting', None): at = self.resting.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)))[0]; return at.z if at else 0.0
        hit, at, *_ = self.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, top)), Vector((0, 0, -1)))
        return at.z if hit else 0.0

    def _parts(self, o): return [o] if o.type == 'MESH' else [x for x in o.children_recursive if x.type == 'MESH' and x.data.polygons]  # (a placed model is one thing, whatever it is made of)

    def _solid(self, o):
        """A thing's points and triangles, all its parts together."""
        V, F, k = [], [], 0
        for x in self._parts(o): x.data.calc_loop_triangles(); v = self._points(x); V.append(v); F += [tuple(i + k for i in t.vertices) for t in x.data.loop_triangles]; k += len(v)
        return np.vstack(V), F

    def _points(self, o):
        if o.type != 'MESH': return np.vstack([self._points(x) for x in self._parts(o)])
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_basis if not o.parent else o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]

    def drop(self, things, onto, seconds=3.0, bounce=.12, grip=.7, loose=()):
        """Lets things fall, knock into each other and come to rest where physics puts them (cached). Place them above the table, apart, turned any way; `onto` is what they land on. Never set small things down by hand:
        most would be standing on an edge or passing through a neighbour, and that is the first thing people see (user, 2026-12-24)."""
        bpy.context.view_layer.update(); self._seen_to |= {o.name for t in [*things] for o in (t, *self._parts(t))}
        K = 25; key = os.path.join(CACHE, 'drop', hash_of(*[self._points(o)[::7] for o in [*things, *onto]], seconds, bounce, grip, 'outer 140') + '.npy')  # (the solver likes things a metre wide: everything is sized up and gravity with it)
        if not os.path.exists(key):
            sc = bpy.data.scenes.new('falling')  # (a scene of its own, so nothing else is worked out again at every tick)
            with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]): bpy.ops.rigidbody.world_add()
            w = sc.rigidbody_world; w.collection = bpy.data.collections.new('falling'); w.substeps_per_frame, w.solver_iterations = 14, 40; rate = 60; end = int(seconds * rate) + 1; sc.gravity = (0, 0, -9.81 * K); sc.render.fps = rate; sc.frame_start, sc.frame_end = 1, end; w.point_cache.frame_start, w.point_cache.frame_end = 1, end; twins = []
            for o, moving in [(o, True) for o in things] + [(o, False) for o in onto]:
                V = self._points(o); c = V.mean(0) if moving else np.zeros(3); m = bpy.data.meshes.new('twin')
                if moving:  # its outermost points only: that is all it can ever rest on, and it falls a hundred times faster
                    k = np.arange(140) + .5; ph, th = np.arccos(1 - 2 * k / 140), np.pi * (1 + 5 ** .5) * k; Q = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; _, sv, ax = np.linalg.svd(V[::max(1, len(V) // 3000)] - c, full_matrices=False); W = V[np.unique(((V - c) @ ax.T / np.maximum(sv, 1e-6 * sv[0]) @ Q.T).argmax(0))]; from scipy.spatial import ConvexHull; m.from_pydata(((W - c) * K).tolist(), [], ConvexHull(W, qhull_options='QJ').simplices.tolist())
                else:
                    V, F = self._solid(o)
                    if len(F) > 500000:  # (whatever lands on triangle number 2,097,152 of a body or a later one takes the whole program down without a word: a street 9 m long, 2026-12-30, tried on both sides of that number. Only what lies under and around the things can be landed on)
                        P = np.vstack([self._points(x) for x in things]); far = 1 + float(P[:, 2].max() - V[:, 2].min()) if len(P) else 1; near = ((V[:, :2] > P[:, :2].min(0) - far) & (V[:, :2] < P[:, :2].max(0) + far)).all(1); F = np.array(F); F = F[near[F].any(1)]; use, F = np.unique(F, return_inverse=True); V, F = V[use], F.reshape(-1, 3).tolist()
                        if len(F) > 2000000: raise ValueError(f'{o.name} has {len(F)} triangles where the things fall: too many to land on. Drop onto something simpler in the same place, such as film.box')
                    m.from_pydata((V * K).tolist(), [], F)
                t = bpy.data.objects.new('twin', m); t.location = c * K; sc.collection.objects.link(t); w.collection.objects.link(t); r = t.rigid_body; r.type, r.collision_shape = ('ACTIVE', 'CONVEX_HULL') if moving else ('PASSIVE', 'MESH'); r.friction, r.restitution, r.use_margin, r.collision_margin = grip, bounce, True, .0
                if moving: r.mass, r.linear_damping, r.angular_damping = .05, .12, .35; twins.append((t, c))
            for f in range(1, end + 1): sc.frame_set(f)
            D = sc.view_layers[0].depsgraph; out = []
            for t, c in twins: M = np.array(t.evaluated_get(D).matrix_world); R = M[:3, :3]; T = np.eye(4); T[:3, :3] = R; T[:3, 3] = M[:3, 3] / K - R @ c; out.append(T)
            for t in list(w.collection.objects): bpy.data.objects.remove(t)
            bpy.data.scenes.remove(sc); os.makedirs(os.path.dirname(key), exist_ok=True); np.save(key, np.array(out))
        for o, T in zip(things, np.load(key)): o.matrix_world = Matrix(T.tolist()) @ (o.matrix_basis if not o.parent else o.matrix_world)
        bpy.context.view_layer.update(); floor = min(self._points(x)[:, 2].min() for x in onto) - .01; stay = [o for o in things if self._points(o)[:, 2].min() > floor]; lost = [o.name for o in things if o not in stay]
        if lost: print(f'drop: {", ".join(lost[:6])} fell off, or through. A thin shell (a sink, a bowl, a tray) holds nothing up: drop onto a solid stand-in in its place, such as film.box, and remove that after', flush=True)
        return stay

    def physical(self, things, onto=(), say=True):
        """What a sharp eye would catch: things passing through each other, floating, or standing where they'd fall. Run it on every scene; an empty list is the pass mark."""
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update(); T = []; bad = []; self._seen_to |= {o.name for t in things for o in (t, *self._parts(t))}
        for o in [*things, *onto]: w, f = self._solid(o); c = w.mean(0); T.append((o, w, BVHTree.FromPolygons(w.tolist(), f), BVHTree.FromPolygons((c + (w - c) * .97).tolist(), f)))
        for i, (o, w, b, inner) in enumerate(T[:len(things)]):
            for j, (q, v, c, _) in enumerate(T[i + 1:], i + 1):  # (touching isn't passing through: the thing is drawn in by 3% first)
                if (v.min(0) > w.max(0)).any() or (v.max(0) < w.min(0)).any(): continue
                n = len(inner.overlap(T[j][3] if j < len(things) else c))
                if n: bad.append((o.name, 'passes through', q.name, n))
            low = w[w[:, 2] < w[:, 2].min() + .0012]; look = np.r_[w[::max(1, len(w) // 400)], w[np.argsort(w[:, 2])[:120]]]; lo, hi = w.min(0) - .002, w.max(0) + .002; by = [c for _, v, c, _ in T if c is not b and (v.min(0) < hi).all() and (v.max(0) > lo).all()]; near = [p for p in look if any(c.find_nearest(Vector(p), .0012)[0] is not None for c in by)]
            touch = np.array(near) if near else np.empty((0, 3)); mid = w.mean(0)
            if not len(touch): bad.append((o.name, 'floats', '', 0)); continue
            a = np.sort(np.arctan2(*(touch - mid)[:, :2].T)); gap = np.max(np.diff(np.r_[a, a[0] + 2 * np.pi])) if len(a) > 1 else 7
            if gap > np.pi + .25: bad.append((o.name, 'would tip', '', round(float(np.degrees(gap)))))
        if say: print(f'physics: {len(things)} things, {len(bad)} wrong', *bad[:12], flush=True)
        return bad

    def lighten(self, most=9e6):
        """Scanned trees come with every needle: five of them are 22 million faces, more than this machine can draw, and it is killed without a word (2026-12-30). So leaves and needles are thinned, evenly, until everything together is under `most` faces. render.py calls it. Returns (faces before, after)."""
        drawn = lambda: {i.object.original.data for i in bpy.context.evaluated_depsgraph_get().object_instances if i.object.type == 'MESH' and i.object.original.type == 'MESH' and not i.object.original.hide_render} | {o.data for o in self.scene.objects if o.type == 'MESH' and not o.hide_render}  # (repeated plants aren't in the scene themselves: 2026-12-30, a forest of 1,220 of them)
        own = drawn(); big = [m for m in own if len(m.polygons) > 3e5]; was = sum(len(m.polygons) for m in own); rest = was - sum(len(m.polygons) for m in big)
        if was <= most or not big: return was, was
        keep = max(.08, (most - rest) / (was - rest)); g = bpy.data.node_groups.new('thin', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = g.nodes.new, g.links.new
        a, z, isle, pick, cut = n('NodeGroupInput'), n('NodeGroupOutput'), n('GeometryNodeInputMeshIsland'), n('FunctionNodeRandomValue'), n('GeometryNodeDeleteGeometry'); pick.data_type = 'BOOLEAN'; cut.domain = 'FACE'
        next(x for x in pick.inputs if x.name == 'Probability').default_value = 1 - keep; l(isle.outputs['Island Index'], pick.inputs['ID']); l(a.outputs[0], cut.inputs[0]); l(next(x for x in pick.outputs if x.type == 'BOOLEAN'), cut.inputs['Selection']); l(cut.outputs[0], z.inputs[0])
        for m in big:
            t = bpy.data.objects.new('thin', m); self.scene.collection.objects.link(t); x = t.modifiers.new('thin', 'NODES'); x.node_group = g; get = lambda: bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); new = get()
            if not .5 * keep < len(new.polygons) / len(m.polygons) < min(1, 1.6 * keep + .02): bpy.data.meshes.remove(new); t.modifiers.clear(); x = t.modifiers.new('thin', 'DECIMATE'); x.ratio = keep; new = get()  # one piece, not many: coarser instead of thinner
            for o in [o for o in bpy.data.objects if o is not t and o.type == 'MESH' and o.data == m]: o.data = new
            bpy.data.objects.remove(t)
        return was, sum(len(m.polygons) for m in drawn())

    def look_over(self, ground=None):
        """What a sharp eye would catch, said at every look without being asked (render.py calls it): lights that tell two stories, placed models that hover, are sunk into something or pass through each other, a download that is
        several things, and, in a photograph, scanned things as clean as they came. Quiet about whatever the film checked itself. Returns what it said.
        ground: how high the ground is at (x, y), where that is a formula and not a thing (a game's `place.height`)."""
        self._ground = ground
        bpy.context.view_layer.update(); D = bpy.context.evaluated_depsgraph_get(); say, wrong, n = [], [], 0; eye = np.array(self.scene.camera.matrix_world.translation) if self.scene.camera else np.zeros(3); alive = lambda o: o.name in self.scene.objects and not o.hide_render
        if self._subject is not None and not self._agreed and any(o.type == 'LIGHT' and not o.name.startswith('flash') for o in self.scene.objects):
            self.agree(self._subject, say=False); ok, key, fill, lit, dark = self._story
            if not ok and key > fill: say.append(f'the lights disagree: the main one comes from the {lit}, and the photographed room lights the {dark}. Cap the sky (`cap=4`) or turn it')
        things = [r for r in self._placed if alive(r) and self._parts(r)]; own = {x.name: r for r in things for x in self._parts(r)}; around = []
        strings = []  # ropes, wires, necks: tubes hold things too
        for o in self.scene.objects:
            if o.type == 'CURVE' and not o.hide_render: e = o.evaluated_get(D); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; e.to_mesh_clear(); len(v) and strings.append((o, v.min(0), v.max(0), v)); continue
            if o.type != 'MESH' or not o.data.polygons or o.get('skip') or o.hide_render and not o.get('feel') or o.display_type == 'WIRE' or re.match('(?i)rain|splash|spray|mist|fog|smoke|steam|spark|snow', o.name): continue  # (nothing rests on rain)
            c = np.array([o.matrix_world @ Vector(v) for v in o.bound_box]); around.append((o, c.min(0), c.max(0)))
        for r in things:
            P = self._points(r); lo, hi = P.min(0), P.max(0); tall = hi[2] - lo[2]; big = (hi - lo).max(); far = np.linalg.norm(P.mean(0) - eye)
            if r.name in self._seen_to or any(x.name in self._seen_to for x in self._parts(r)) or not .01 < big < 4 or far > 80 * big: continue
            n += 1; called = r.name.split('.')[0]; near = [x for x in around if own.get(x[0].name) is not r]; best, sunk, name = self._rests(P, [x for x in around if own.get(x[0].name) is r], near, D)
            if best is None or best[0] > max(.004, .01 * tall):
                if not self._held(P, near, strings): wrong.append(f'{called} hovers {100 * best[0]:.1f} cm above {best[1]}' if best else f'{called} hangs in the air, touching nothing')
            elif sunk and not re.search('(?i)water|sea|pond|river|wave|pool', name): wrong.append(f'{called} is {100 * sunk:.0f} cm deep in {name}')
            for q in things[things.index(r) + 1:]:
                Q = self._points(q); a, b = Q.min(0), Q.max(0)
                if (a > hi).any() or (b < lo).any() or max(len(P), len(Q)) > 150000: continue
                from mathutils.bvhtree import BVHTree
                (v, f), (w, g) = self._solid(r), self._solid(q); c, e = v.mean(0), w.mean(0)
                if len(BVHTree.FromPolygons((c + (v - c) * .96).tolist(), f).overlap(BVHTree.FromPolygons((e + (w - e) * .96).tolist(), g))) > 3: wrong.append(f'{called} passes through {q.name.split(".")[0]}')
        mine = [x for x in [*around, *[x[:3] for x in strings]] if x[0].name not in own and not x[0].hide_render and x[0].name not in self._seen_to and .01 < (x[2] - x[1]).max() < 1.2]; spun = {o.name: v for o, _, _, v in strings}; heap = list(range(len(mine)))  # shapes made here: whatever touches is one thing
        if mine:
            lo, hi = np.array([a for _, a, _ in mine]) - .002, np.array([b for *_, b in mine]) + .002; kin = [x[0].name.split('.')[0] for x in mine]; kin = np.array([k if k not in ('box', 'tube') else i for i, k in enumerate(kin)], object); kin = (kin[:, None] == kin[None])[..., None] * .03  # (stones in a wall have joints: they are one thing)
            meet = (lo[:, None] < hi[None] + kin).all(2) & (lo[None] < hi[:, None] + kin).all(2)
            for i in range(len(mine)):
                for j in np.flatnonzero(meet[i, :i]): a, b = heap[i], heap[j]; heap = [b if h == a else h for h in heap] if a != b else heap
        for h in set(heap):
            group = [x for x, k in zip(mine, heap) if k == h]; P = np.vstack([spun[o.name] if o.name in spun else self._points(o) for o, *_ in group]); size = P.max(0) - P.min(0)
            if np.linalg.norm(P.mean(0) - eye) > 80 * size.max() or size.max() > 3: continue
            n += 1; names = {o.name for o, *_ in group}; near = [x for x in around if x[0].name not in names]; best, *_ = self._rests(P, [x for x in group if x[0].type == 'MESH'], near, D)
            if best and max(.004, .01 * size[2]) < best[0] < .1 and not self._held(P, near, [x for x in strings if x[0].name not in names]): wrong.append(f'{max(group, key=lambda x: (x[2] - x[1]).max())[0].name.split(".")[0]} hovers {100 * best[0]:.1f} cm above {best[1]}')
        wrong = list(dict.fromkeys(wrong))
        if wrong: say.append('; '.join(wrong[:8]) + ('...' if len(wrong) > 8 else '') + '. Let small things fall (`film.drop([thing], [what is under it])`), set big ones on `film.under(x, y)`')
        several = [(r.name.split('.')[0], k) for r in things if (k := self._heaps(r)) > 2 and not r.get('some')]
        if several: say.append(', '.join(f'{a} is {k} separate things side by side' for a, k in dict(several).items()) + ': `only=` keeps some of them')
        if getattr(self, 'camera_faults', None) is not None:
            clean = list(dict.fromkeys(r.name.split('.')[0] for r in things if not any(m.material and m.material.get('worn') for x in self._parts(r) for m in x.material_slots)))
            whole = [(r.name.split('.')[0], self._points(r)) for r in things] + [(max(g, key=lambda x: (x[2] - x[1]).max())[0].name.split('.')[0], np.vstack([self._points(o) for o, *_ in g])) for h in set(heap) if (g := [x for x, k in zip(mine, heap) if k == h and x[0].type == 'MESH'])]
            if self._subject is not None and self.scene.camera and (near_it := self._in_focus(whole)) and near_it[1] < .29: say.append(f'{near_it[0]}, which the camera is on, fills {100 * near_it[1]:.0f}% of the picture. In 38,000 real snapshots the thing photographed fills about two thirds, and three in four fill over 29%: go closer, unless the place is what the picture is of')
            if clean: say.append('as clean as they were downloaded: ' + ', '.join(clean[:8]) + '. `film.weather([...])`, by how each has lived')
        if (k := sum(o.name.startswith('start_block') and not o.hide_render for o in self.scene.objects)): say.append(f'{k} grey starting blocks are still in it (tools/new.py): your own things go there')
        if self.scene.camera and (shut := self._shut_in(D)): say.append(shut)
        print('look over: ' + ('\nlook over: '.join(say) if say else f'nothing wrong ({n} things looked at)'), flush=True); return say

    def _shut_in(self, D):
        """Does something stand between the lens and what it looks at? A camera in the branches of a tree, or in a wall, draws black, and nothing else says why."""
        c = self.scene.camera; M = c.matrix_world; at = M.translation; far = (self._subject - at).length if self._subject is not None else 3.0; frame = c.data.view_frame(scene=self.scene) if c.data.type == 'PERSP' else None
        if not frame or far < .05: return None
        x0, x1, y0, y1, z = min(v.x for v in frame), max(v.x for v in frame), min(v.y for v in frame), max(v.y for v in frame), frame[0].z; near = {}; n = 0
        for i in range(12):
            for j in range(12):
                d = (M.to_3x3() @ Vector((x0 + (i + .5) / 12 * (x1 - x0), y0 + (j + .5) / 12 * (y1 - y0), z))).normalized(); n += 1; hit, p, _, _, o, _ = self.scene.ray_cast(D, at, d, distance=max(.05, .6 * far))
                if hit: near[o.name.split('.')[0]] = near.get(o.name.split('.')[0], 0) + 1
        k = sum(near.values()); return f'the camera is shut in: {100 * k / n:.0f}% of the picture is taken up by what stands between it and what it looks at, most of it {max(near, key=near.get)}' if k > .6 * n else None

    def _in_focus(self, whole):
        """(the thing the camera is focused on, how much of the picture it fills: the square root of its box's share, as real snapshots were measured), or None when that is a surface or a whole place. whole: [(name, its points)]."""
        from bpy_extras.object_utils import world_to_camera_view as see
        at = np.array(self._subject); hit = [(np.prod(np.ptp(P, 0) + .002), n, P) for n, P in whole if not re.match('slab|ground|floor|wall|table|tile', n) and .02 < np.ptp(P, 0).max() < 1.2 and (at > P.min(0) - .02).all() and (at < P.max(0) + .02).all()]
        if not hit: return None
        _, name, P = max(hit, key=lambda h: h[0]); q = np.array([tuple(see(self.scene, self.scene.camera, Vector(p)))[:2] for p in P[::max(1, len(P) // 600)]]).clip(0, 1); w, h = np.ptp(q, 0); return name, float(math.sqrt(w * h))

    def _ray(self, those, at, way, D):
        """The first of `those` straight up (1) or down (-1) from a point: (height, object), or None."""
        hit = None; x, y, z = map(float, at)
        for o, a, b in those:
            if a[0] > x + 1e-6 or a[1] > y + 1e-6 or b[0] < x - 1e-6 or b[1] < y - 1e-6 or (a[2] > z if way < 0 else b[2] < z): continue
            M = o.matrix_world; I = M.inverted(); f, g = I @ Vector((x, y, z)), I @ Vector((x, y, z + 60 * way)); ok, q, *_ = o.ray_cast(f, (g - f).normalized(), distance=(g - f).length, depsgraph=D)
            if ok and (hit is None or ((M @ q).z - hit[0]) * way < 0): hit = ((M @ q).z, o)
        return hit

    def _rests(self, P, mine, near, D):
        """What is under a thing: ((the smallest gap, above what) or None, how deep most of its underside is sunk into one thing, which thing). Its whole underside is measured, not only its corners."""
        lo, hi = P.min(0), P.max(0); tall = hi[2] - lo[2]; up = max(.01, .25 * tall); near = [(o, a, b) for o, a, b in near if (a[:2] < hi[:2] + .01).all() and (b[:2] > lo[:2] - .01).all()]; feet = P[P[:, 2] < lo[2] + max(.004, .04 * tall)]
        X, Y = [np.linspace(lo[k] + .02 * (hi[k] - lo[k]), hi[k] - .02 * (hi[k] - lo[k]), 11) for k in (0, 1)]; under = [(x, y, h[0]) for x in X for y in Y if (h := self._ray(mine, (x, y, lo[2] - .01), 1, D)) and h[0] < lo[2] + up] + [*map(tuple, feet[::max(1, len(feet) // 40)])]
        wide = [x for x in near if (x[1][:2] < lo[:2] - .02).all() and (x[2][:2] > hi[:2] + .02).all()]; wide_ = {x[0].name for x in wide}; rest = [x for x in near if x[0].name not in wide_]; best = []  # (the ground can be at any height in it; what is smaller may be lying inside: tea in a mug)
        for x, y, z in under:
            h = max((h for h in (self._ray(wide, (x, y, hi[2]), -1, D), self._ray(rest, (x, y, z + up), -1, D)) if h), key=lambda h: h[0], default=None)
            if getattr(self, '_ground', None) and (h is None or self._ground(x, y) > h[0]): best.append((z - self._ground(x, y), 'the ground')); continue
            if h: best.append((z - h[0], h[1].name.split('.')[0]))
        if not best: return None, 0, ''
        name, sunk = max(((w, sorted(-g for g, v in best if v == w and g < -max(.03, .22 * tall))) for w in {v for _, v in best}), key=lambda x: len(x[1])); return min(best), sunk[len(sunk) // 2] if len(sunk) > .5 * len(under) else 0, name

    def _held(self, P, near, strings=()):
        """Does anything touch it anywhere: a hook, a rope, a wall?"""
        for _, a, b, v in strings:
            if (a < P.max(0) + .01).all() and (b > P.min(0) - .01).all():
                v = v[(v > P.min(0) - .01).all(1) & (v < P.max(0) + .01).all(1)]; Q = P[::max(1, len(P) // 1500)]
                if len(v) and min(np.linalg.norm(Q - w, axis=1).min() for w in v[::max(1, len(v) // 300)]) < .02: return True
        for o, a, b in near:
            if (a > P.max(0) + .006).any() or (b < P.min(0) - .006).any(): continue
            I = o.matrix_world.inverted(); k = max(1e-6, o.matrix_world.median_scale)
            for p in P[::max(1, len(P) // 300)]:
                ok, at, *_ = o.closest_point_on_mesh(I @ Vector(p), distance=.02 / k)
                if ok and (o.matrix_world @ at - Vector(p)).length < .006: return True
        return False

    def _heaps(self, r):
        """How many things that don't touch each other a model is made of."""
        B = [(q.min(0) - .004, q.max(0) + .004) for q in (self._points(x) for x in self._parts(r))]; heap = list(range(len(B)))
        for i in range(len(B)):
            for j in range(i):
                if (B[i][0] < B[j][1]).all() and (B[j][0] < B[i][1]).all(): a, b = heap[i], heap[j]; heap = [b if h == a else h for h in heap]
        return len(set(heap))

    def settle(self, o, frames=45, on=(), hold=(), **cloth):
        """Lets a mesh fall as cloth onto the things in `on`, then keeps it as it landed (cached: the fall takes a minute, the second time none). cloth: Blender's cloth settings, to change how it hangs."""
        n = len(o.data.vertices); P = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', P); Q = []
        for x in on: q = np.empty(len(x.data.vertices) * 3, np.float32); x.data.vertices.foreach_get('co', q); Q.append(hash_of(q, np.array(x.matrix_world)))
        key = os.path.join(CACHE, 'cloth', hash_of(P, np.array(o.matrix_world), frames, sorted(cloth.items()), Q, list(hold)) + '.npy')
        if not os.path.exists(key):
            hits = [(x, x.modifiers.new('hit', 'COLLISION')) for x in on]; m = o.modifiers.new('cloth', 'CLOTH'); s, c = m.settings, m.collision_settings
            for x, _ in hits: x.collision.thickness_outer, x.collision.cloth_friction = .0006, 12
            s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness, s.air_damping = 9, .22, 18, 18, 6, .35, 2
            c.use_self_collision, c.self_distance_min, c.distance_min, c.collision_quality = True, .0016, .0012, 3
            for k, v in cloth.items(): setattr(s, k, v)
            if len(hold): vg = o.vertex_groups.new(name='hold'); vg.add([int(i) for i in hold], 1.0, 'REPLACE'); s.vertex_group_mass = 'hold'
            m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
            for f in range(1, frames + 1): self.scene.frame_set(f)
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; e.vertices.foreach_get('co', P); os.makedirs(os.path.dirname(key), exist_ok=True); np.save(key, P); o.modifiers.remove(m); [x.modifiers.remove(h) for x, h in hits]; self.scene.frame_set(1)
        o.data.vertices.foreach_set('co', np.load(key)); o.data.update()
        return o

    # -- many things

    def scatter(self, ground, objects, density, scale=(.8, 1.2), sway=0.0, wind=(1, 0), mask=None, seed=0, near=None, stand=1.0):
        """Copies of objects over ground (density per square metre), as grass, stones or shrubs.
        sway: degrees they lean in the wind. mask: a vertex group name that says where. stand: 1 upright, 0 along the slope."""
        col = bpy.data.collections.new(f'scatter{seed}')
        for o in objects:
            o.location, o.rotation_euler, o.parent = (0, 0, 0), (0, 0, 0), None
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        g = bpy.data.node_groups.new('scatter', 'GeometryNodeTree')
        g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        n, l = g.nodes.new, g.links.new
        gin, gout = n('NodeGroupInput'), n('NodeGroupOutput')
        pts = n('GeometryNodeDistributePointsOnFaces')
        pts.inputs['Seed'].default_value = seed
        l(gin.outputs[0], pts.inputs['Mesh'])
        if mask:
            attr, mul = n('GeometryNodeInputNamedAttribute'), n('ShaderNodeMath')
            attr.data_type, attr.inputs['Name'].default_value = 'FLOAT', mask
            mul.operation, mul.inputs[1].default_value = 'MULTIPLY', density
            l(attr.outputs[0], mul.inputs[0]); l(mul.outputs[0], pts.inputs['Density'])
        else: pts.inputs['Density'].default_value = density
        info = n('GeometryNodeCollectionInfo')
        info.inputs['Collection'].default_value = col
        info.inputs['Separate Children'].default_value = info.inputs['Reset Children'].default_value = True
        inst = n('GeometryNodeInstanceOnPoints')
        inst.inputs['Pick Instance'].default_value = True
        l(pts.outputs['Points'], inst.inputs['Points']); l(info.outputs[0], inst.inputs['Instance'])
        size = n('FunctionNodeRandomValue')
        size.data_type = 'FLOAT'
        size.inputs[0].default_value, size.inputs[1].default_value, size.inputs['Seed'].default_value = scale[0], scale[1], seed + 11
        l(size.outputs[0], inst.inputs['Scale'])
        yaw, comb = n('FunctionNodeRandomValue'), n('ShaderNodeCombineXYZ')
        yaw.data_type = 'FLOAT'
        yaw.inputs[0].default_value, yaw.inputs[1].default_value, yaw.inputs['Seed'].default_value = 0, math.tau, seed + 23
        l(yaw.outputs[0], comb.inputs[2])
        l(comb.outputs[0], inst.inputs['Rotation'])
        last = inst.outputs[0]
        if sway:
            # Gusts: noise over the ground that drifts downwind, turning each copy about its foot.
            pos, time, off, nz = n('GeometryNodeInputPosition'), n('GeometryNodeInputSceneTime'), n('ShaderNodeVectorMath'), n('ShaderNodeTexNoise')
            drift, sub, amt = n('ShaderNodeCombineXYZ'), n('ShaderNodeMath'), n('ShaderNodeMath')
            nz.noise_dimensions = '4D'
            k1, k2, k3 = n('ShaderNodeMath'), n('ShaderNodeMath'), n('ShaderNodeMath')
            for k, v in ((k1, -wind[0] * 1.6), (k2, -wind[1] * 1.6), (k3, .35)):
                k.operation, k.inputs[1].default_value = 'MULTIPLY', v
                l(time.outputs['Seconds'], k.inputs[0])
            l(k1.outputs[0], drift.inputs[0]); l(k2.outputs[0], drift.inputs[1])
            off.operation = 'ADD'
            l(pos.outputs[0], off.inputs[0]); l(drift.outputs[0], off.inputs[1])
            l(off.outputs[0], nz.inputs['Vector']); l(k3.outputs[0], nz.inputs['W'])
            nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = .7, 3
            sub.operation, sub.inputs[1].default_value = 'SUBTRACT', .32
            l(nz.outputs[0], sub.inputs[0])
            amt.operation, amt.inputs[1].default_value = 'MULTIPLY', math.radians(sway) * 3
            l(sub.outputs[0], amt.inputs[0])
            axis = n('FunctionNodeAxisAngleToRotation')
            axis.inputs[0].default_value = Vector((-wind[1], wind[0], 0)).normalized()
            l(amt.outputs[0], axis.inputs[1])
            rot = n('GeometryNodeRotateInstances')
            rot.inputs['Local Space'].default_value = False
            l(last, rot.inputs['Instances']); l(axis.outputs[0], rot.inputs['Rotation'])
            l(pos.outputs[0], rot.inputs['Pivot Point'])                        # its own foot, not the world's middle
            last = rot.outputs[0]
        l(last, gout.inputs[0])
        host = self.add(bpy.data.objects.new(f'scatter{seed}', ground.data))
        host.matrix_world = ground.matrix_world
        mod = host.modifiers.new('scatter', 'NODES')
        mod.node_group = g
        return host

    def grass(self, height=.24, blades=34, width=.0042, spread=.075, kinds=6, dry=.7, seed=0):
        """Clumps of solid grass blades for scatter(): each blade a bent, tapering strip. Solid shapes render far faster
        than photographed cards, whose see-through parts every ray has to pass. dry: 0 green, 1 straw."""
        m = bpy.data.materials.new('blades'); m.use_nodes = True
        t = m.node_tree; t.nodes.clear(); n, l = t.nodes.new, t.links.new
        out, dif, tra, mix, col = n('ShaderNodeOutputMaterial'), n('ShaderNodeBsdfDiffuse'), n('ShaderNodeBsdfTranslucent'), n('ShaderNodeMixShader'), n('ShaderNodeAttribute')
        col.attribute_name = 'tint'; mix.inputs[0].default_value = .38
        for b in (dif, tra): l(col.outputs['Color'], b.inputs[0])
        l(dif.outputs[0], mix.inputs[1]); l(tra.outputs[0], mix.inputs[2]); l(mix.outputs[0], out.inputs[0])
        rnd, made = random.Random(seed), []
        for k in range(kinds):
            verts, faces, tints = [], [], []
            for _ in range(int(blades * rnd.uniform(.7, 1.3))):
                r, a = spread * rnd.random() ** .5, rnd.uniform(0, math.tau)
                x, y, face = r * math.cos(a), r * math.sin(a), rnd.uniform(0, math.tau)
                h, w = height * rnd.uniform(.35, 1.1), width * rnd.uniform(.7, 1.4)
                lean, bend = rnd.uniform(.05, .35) + r / spread * .35, rnd.uniform(.1, 1.3) * rnd.random()
                d = a + rnd.uniform(-.7, .7); dx, dy, sx, sy = math.cos(d), math.sin(d), -math.sin(face) * w, math.cos(face) * w
                straw = rnd.random() < dry
                tip = Vector((.42, .33, .16)) if straw else Vector((.12, .19, .05)); tip *= rnd.uniform(.6, 1.25); foot = tip * .35
                ang, px, pz, base, seg = lean, 0, 0, len(verts), 4
                for i in range(seg + 1):
                    u = i / seg; k_ = (1 - u) ** .7
                    verts += [(x + dx * px - sx * k_, y + dy * px - sy * k_, pz), (x + dx * px + sx * k_, y + dy * px + sy * k_, pz)] if i < seg else [(x + dx * px, y + dy * px, pz)]
                    tints += [(*foot.lerp(tip, min(1, u * 1.6)), 1)] * (2 if i < seg else 1)
                    px += math.sin(ang) * h / seg; pz += math.cos(ang) * h / seg; ang += bend / seg * (1 + u)
                for i in range(seg - 1): b = base + i * 2; faces.append((b, b + 1, b + 3, b + 2))
                b = base + (seg - 1) * 2; faces.append((b, b + 1, b + 2))
            me = bpy.data.meshes.new('clump'); me.from_pydata(verts, [], faces); me.shade_smooth(); me.materials.append(m)
            me.attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [c for v in tints for c in v])
            made.append(bpy.data.objects.new('clump', me))
        return made

    # -- fire

    def fire(self, at, size=.25, height=1.2, res=112, warm=40, wind=(0, 0), glow=30.0, smoke=.6, seed=0):
        """A simulated flame (film/fire.py). size: the bed's radius in metres. warm: frames burnt before the film starts.
        Kept in .cache/film/sim, so only its first run costs time."""
        import hashlib, fire
        key = hashlib.md5(repr((size, height, res, warm, wind, seed, self.frames, self.fps, open(fire.__file__).read())).encode()).hexdigest()[:12]
        folder = os.path.join(ROOT, '.cache', 'film', 'sim', key)
        if not os.path.exists(os.path.join(folder, 'done')):
            os.makedirs(folder, exist_ok=True)
            print('simulating the fire: a few minutes, once. If this is stopped, run it again and it carries on', flush=True)
            fire.simulate(folder, size, height, res, self.frames + 2, self.fps, warm, wind, seed=seed)
            open(os.path.join(folder, 'done'), 'w').close()
        v = bpy.data.volumes.new('fire')
        v.filepath = os.path.join(folder, 'fire_0001.vdb')
        v.is_sequence, v.frame_start, v.frame_duration, v.frame_offset = True, 1, self.frames + 1, 0
        o = self.add(bpy.data.objects.new('fire', v))
        o.location = at
        m = bpy.data.materials.new('flame')
        m.use_nodes = True
        t = m.node_tree; t.nodes.clear()
        n, l = t.nodes.new, t.links.new
        out, vol, flame, dens = n('ShaderNodeOutputMaterial'), n('ShaderNodeVolumePrincipled'), n('ShaderNodeAttribute'), n('ShaderNodeAttribute')
        flame.attribute_name, dens.attribute_name = 'flame', 'density'
        ramp, power, dm = n('ShaderNodeValToRGB'), n('ShaderNodeMath'), n('ShaderNodeMath')
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = 0, (1, .045, .002, 1)
        e[1].position, e[1].color = 1, (1, .62, .2, 1)
        x = e.new(.45); x.color = (1, .2, .018, 1)
        l(flame.outputs['Fac'], ramp.inputs[0]); l(ramp.outputs[0], vol.inputs['Emission Color'])
        power.operation, power.inputs[1].default_value = 'POWER', 1.35
        l(flame.outputs['Fac'], power.inputs[0])
        g = n('ShaderNodeMath'); g.operation, g.inputs[1].default_value = 'MULTIPLY', glow
        l(power.outputs[0], g.inputs[0]); l(g.outputs[0], vol.inputs['Emission Strength'])
        dm.operation, dm.inputs[1].default_value = 'MULTIPLY', smoke
        l(dens.outputs['Fac'], dm.inputs[0]); l(dm.outputs[0], vol.inputs['Density'])
        vol.inputs['Color'].default_value = (.12, .1, .09, 1)
        l(vol.outputs[0], out.inputs['Volume'])
        v.materials.append(m)
        return o

    def sparks(self, at, count=40, height=2.2, drift=(.3, .1), glow=60, seed=0):
        """Embers that ride the hot air up and go out."""
        rnd, m = random.Random(seed), self.paint((1, .3, .05), glow=((1, .28, .04), glow), name='spark')
        for i in range(count):
            r, life, start = rnd.uniform(.0014, .0032), rnd.uniform(.7, 1.9), rnd.uniform(-2, self.frames / self.fps)
            top, a, k = height * rnd.uniform(.4, 1), rnd.uniform(0, math.tau), rnd.uniform(.0, .12)
            o = self.box((r * 2,) * 3, material=m, bevel=0, name='spark')
            for f in range(0, self.frames + 2):
                u = (f / self.fps - start) / life
                if u < -.1 or u > 1.1: continue
                u = min(1, max(0, u)); h = top * (1 - (1 - u) ** 1.7)
                w = [noise.noise((i * 3.3, h * 2.6, j * 8 + seed)) * .28 * u ** .6 for j in range(2)]
                o.location = (at[0] + math.cos(a) * k + w[0] + drift[0] * h * u, at[1] + math.sin(a) * k + w[1] + drift[1] * h * u, at[2] + .1 + h)
                o.scale = (max(.001, math.sin(math.pi * min(1, u * 1.02)) ** .5 if 0 < u < 1 else .001),) * 3
                o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

    # -- camera

    def camera(self, keys, lens=None, fstop=None, focus=None, shake=0.0, cut=None, roll=0.0, fisheye=0):
        """keys: [(seconds, position, look at)], eased between. focus: a point in sharp focus. shake: metres of hand sway. roll: degrees off level (nobody holds a camera straight).
        cut: the second this camera takes over; call once a shot.
        lens, fstop: as on a full-size camera. Leave both out after photo(camera='phone' | 'compact' | 'old' | 'studio' | 'ds') and they are that camera's own: small ones can't blur a background much, and one camera's blur with
        another's grain is "a $3000 camera ... surrounded by a background that looked like much more like an iPhone image" (the user, 2026-12-28)."""
        own = dict(phone=(26, 9.8), compact=(35, 17), old=(35, 17), studio=(85, 8), ds=(33, 30), doorbell=(16, 22), bw35=(50, 4), cheap=(30, 20), instant=(42, 12)).get(getattr(self, 'body', None)); wide = (lens or (own or (35, 0))[0]) / (fstop or (own or (0, 2.8))[1])
        if own and wide > 1.7 * own[0] / own[1]: print(f'camera: a {self.body} cannot blur a background this much ({wide / (own[0] / own[1]):.1f} times too much). Leave lens and fstop out', flush=True)
        lens, fstop = lens or (own or (35, 0))[0], fstop or (own or (0, 2.8))[1]; d = bpy.data.cameras.new('camera')
        d.lens, d.sensor_width = lens, 36
        if fisheye:  # degrees across the picture's diagonal: a doorbell about 150
            d.type = 'PANO'; c = d if hasattr(d, 'panorama_type') else d.cycles; c.panorama_type = 'FISHEYE_EQUISOLID'; c.fisheye_fov = math.radians(min(360, fisheye * 1.3)); w, h = self.size; c.fisheye_lens = 36 * math.hypot(1, h / w) / 2 / (2 * math.sin(math.radians(fisheye) / 4))
        d.clip_end = 20000
        if self._subject is None: self._subject = Vector(focus if focus is not None else keys[0][2])
        if getattr(self, '_free', False) and getattr(self, '_sky', None): self._turn(self._subject)
        if focus is not None:
            d.dof.use_dof, d.dof.aperture_fstop = True, fstop
            self._focus = Vector(focus)
        o = self.add(bpy.data.objects.new('camera', d))
        o.rotation_mode = 'QUATERNION'
        self.scene.camera = o
        if cut is not None:
            if not hasattr(self, 'cuts'): self.cuts = []; bpy.app.handlers.frame_change_post.append(lambda sc, dg=None: setattr(sc, 'camera', [c for t, c in self.cuts if t <= (sc.frame_current - 1) / self.fps + 1e-6][-1]))
            self.cuts.append((cut, o))
        last = None
        for f in range(0, self.frames + 2):
            t = (f - 1) / self.fps
            a = max([k for k in keys if k[0] <= t] or [keys[0]], key=lambda k: k[0])
            b = min([k for k in keys if k[0] > t] or [keys[-1]], key=lambda k: k[0])
            u = 0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0])
            u = u * u * (3 - 2 * u) if len(keys) > 2 else u * u * (3 - 2 * u) * .5 + u * .5
            p, at = Vector(a[1]).lerp(Vector(b[1]), u), Vector(a[2]).lerp(Vector(b[2]), u)
            if shake:
                p += Vector([noise.noise((t * .5, i * 9.1, 3)) for i in range(3)]) * shake
                at += Vector([noise.noise((t * .6, i * 9.1, 40)) for i in range(3)]) * shake
            q = (at - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))
            if last and q.dot(last) < 0: q.negate()
            last = q
            o.location, o.rotation_quaternion = p, q
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            if focus is not None:
                d.dof.focus_distance = (self._focus - p).length
                d.dof.keyframe_insert('focus_distance', frame=f)
        return o


def curve(points, k=12):
    """A smooth line through points, for `lathe` and `tube`."""
    P = np.array(points, float); out = []; Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for t in np.linspace(0, 1, k, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def fbm(x, y, octaves=5, seed=0.0):
    """Smooth hills: about -1..1."""
    v, a = 0.0, .5
    for i in range(octaves):
        v += a * noise.noise((x, y, seed + i * 3.7)); x, y, a = x * 2.03, y * 2.03, a * .5
    return v * 1.6
