"""Small living touches: animated faces (breathing embers, a molten layer, frost glints, a simmering broth) and particle
sources. A source is an element's "emit" entry, (particle, (x0, z0, x1, z1)): now and then the mod spawns that particle
at a random point of this area, on the element's top (gen_dishes.py lists each model's sources in effects.json).
moved() and turn() do not carry "emit", so sources go on finished elements."""
import math, random, zlib
from PIL import Image
from .engine import Anim, img, lit, mix, sh, vgrad

N, FT = 8, 10                       # glows: 8 frames of 10 ticks (4 s), blended by the game
SN = 16                             # simmering: 16 frames of 10 ticks (8 s)

def wave(i, phase=0, n=N):
    """0..1..0 over the cycle, smooth."""
    return (1 - math.cos(2 * math.pi * ((i + phase) % n) / n)) / 2

def emits(e, particle, area=None):
    """Element e as a source of particle, over area (x0, z0, x1, z1) of its top, by default all of it."""
    return dict(e, emit=(particle, area or (e['from'][0], e['from'][2], e['to'][0], e['to'][2])))

# ------------------------------------------------------------------ animated painters
def glow(lo, hi, phase=0):
    """A plain face breathing between two colours."""
    return Anim(lambda w, h, i: img(w, h, mix(lo, hi, wave(i, phase))), N, FT)

def halo(top, x0, z0, spots, col, radius=1.8, k=0.45):
    """The face painted by top, warmed by col round each spot (x, z, phase) in step with its breath; (x0, z0) is the
    face's corner, spots are in model units."""
    def frame(w, h, i):
        im = top(w, h)
        for sx, sz, ph in spots:
            for py in range(im.height):
                for px in range(im.width):
                    t = k * max(0.0, 1 - math.hypot(px + 0.5 - (sx - x0), py + 0.5 - (sz - z0)) / radius) * wave(i, ph)
                    if t > 0: im.putpixel((px, py), mix(im.getpixel((px, py)), col, t))
        return im
    return Anim(frame, N, FT)

def molten(base, hot):
    """A molten layer: it breathes, and one soft hot spot crosses it each cycle."""
    def frame(w, h, i):
        im = vgrad(lit(base, 0.9 + 0.2 * wave(i)), 1.1, 0.85)(w, h)
        c = (i + 0.5) * im.width / N
        for x in range(im.width):
            g = 0.6 * math.exp(-((x + 0.5 - c) / 0.9) ** 2)
            for y in range(im.height): im.putpixel((x, y), mix(im.getpixel((x, y)), hot, g * (1 if y == 0 else 0.6)))
        return im
    return Anim(frame, N, FT)

def warmed_from_below(side, hot):
    """A face over a molten layer: its lowest row warms and cools with the layer's breath."""
    def frame(w, h, i):
        im = side(w, h); y = im.height - 1
        for x in range(im.width): im.putpixel((x, y), mix(im.getpixel((x, y)), hot, 0.45 * wave(i)))
        return im
    return Anim(frame, N, FT)

def glint(base, frost, phase):
    """Frost catching the light once a cycle."""
    def frame(w, h, i):
        k = (i + phase) % N
        return img(w, h, mix(base, frost, 0.6 if k == 0 else 0.25 if k in (1, N - 1) else 0))
    return Anim(frame, N, FT)

def simmer(top, spots):
    """A broth simmering: at each spot (x, y on the face, first frame, ring) a bubble slowly swells (a lighter texel, a
    faint shadow on its south side so it shows on pale broths too), bursts (the texel dips, a faint ring on the neighbours listed in ring) and the surface settles, in small steps the
    game blends from frame to frame."""
    def frame(w, h, i):
        im = top(w, h)
        def tint(x, y, f, t):
            if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), mix(im.getpixel((x, y)), f(im.getpixel((x, y))), t))
        light, dark = (lambda c: lit(c, 1.35, 0.8)), (lambda c: sh(c, 0.75))
        for x, y, t0, ring in spots:
            k = (i - t0) % SN
            if k < 3:
                tint(x, y, light, (0.18, 0.32, 0.42)[k])
                if (0, 1) in ring: tint(x, y + 1, dark, (0.08, 0.15, 0.2)[k])
            elif k < 5:
                tint(x, y, dark, (0.25, 0.1)[k - 3])
                for dx, dy in ring: tint(x + dx, y + dy, light, (0.2, 0.1)[k - 3])
        return im
    return Anim(frame, SN, FT)

# ------------------------------------------------------------------ the liquid of a bowl or cup
def liquid(els):
    """The highest wide, flat element under the middle (8, 8): the broth or the tea, not a garnish."""
    wide = [e for e in els if 'rotation' not in e and 'up' in e['faces'] and e['from'][0] <= 8 <= e['to'][0] and e['from'][2] <= 8 <= e['to'][2]
            and (e['to'][0] - e['from'][0]) * (e['to'][2] - e['from'][2]) >= 20]
    return max(wide, key=lambda e: e['to'][1])

def _bbox(e):
    """(x0, y0, z0, x1, y1, z1) round the element, after its rotation."""
    (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    r = e.get('rotation')
    if r:
        a = math.radians(r['angle']); ca, sa = math.cos(a), math.sin(a); o = r['origin']
        i, j = {'y': (0, 2), 'x': (2, 1), 'z': (1, 0)}[r['axis']]
        def rot(p):
            q = list(p); di, dj = p[i] - o[i], p[j] - o[j]
            q[i] = o[i] + di * ca + dj * sa; q[j] = o[j] - di * sa + dj * ca; return q
        pts = [rot(p) for p in pts]
    return tuple(f(p[k] for p in pts) for f in (min, max) for k in range(3))

def simmering(els, seed, bubbles=3):
    """The liquid simmers: bubbles at texels no garnish hides, at least 2 apart, picked by seed; a ring shows only where
    the broth does."""
    s = liquid(els); (x0, _, z0), (x1, top, z1) = s['from'], s['to']
    W, H = math.ceil(x1 - x0), math.ceil(z1 - z0)
    others = [_bbox(e) for e in els if e is not s]
    def free(px, py):
        x, z = x0 + px + 0.5, z0 + py + 0.5
        return not any(b[0] - 0.5 < x < b[3] + 0.5 and b[2] - 0.5 < z < b[5] + 0.5 and b[4] > top + 0.01 and b[1] < top + 2 for b in others)
    cells = [(px, py) for py in range(1, H - 1) for px in range(1, W - 1) if free(px, py)]
    random.Random(zlib.crc32(seed.encode())).shuffle(cells)
    spots = []
    for px, py in cells:
        if len(spots) < bubbles and all(max(abs(px - x), abs(py - y)) >= 2 for x, y, *_ in spots):
            ring = [(dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= px + dx < W and 0 <= py + dy < H and free(px + dx, py + dy)]
            spots.append((px, py, (0, 5, 11)[len(spots)], ring))
    assert spots, f'{seed}: the garnish hides the whole broth, no room for a bubble'
    return [dict(e, faces={**e['faces'], 'up': simmer(e['faces']['up'], spots)}) if e is s else e for e in els]

def steaming(els, area=None):
    """Steam rises from the liquid: over area, by default the middle half of its top."""
    s = liquid(els); (x0, _, z0), (x1, _, z1) = s['from'], s['to']
    area = area or (x0 + (x1 - x0) / 4, z0 + (z1 - z0) / 4, x1 - (x1 - x0) / 4, z1 - (z1 - z0) / 4)
    return [emits(e, 'steam', area) if e is s else e for e in els]

# ------------------------------------------------------------------ which dishes steam and simmer
SIMMER = ('candlelight:mushroom_soup', 'candlelight:tomato_soup', 'farm_and_charm:barley_soup', 'farm_and_charm:onion_soup',
          'farm_and_charm:potato_soup', 'farm_and_charm:simple_tomato_soup', 'nethersdelight:strider_moss_stew', 'aquamirae:sea_stew',
          'biomeswevegone:allium_oddion_soup', 'biomeswevegone:white_puffball_stew', 'hexalia:mandrake_stew')
HOT = {**{item: None for item in SIMMER}, 'aquamirae:sea_stew': (4.5, 5, 7, 11),       # over open broth, clear of the fish head
       'farm_and_charm:nettle_tea_cup': None, 'farm_and_charm:ribwort_tea_cup': None, 'farm_and_charm:strawberry_tea_cup': None,
       'create:builders_tea': None}

def apply(item, make):
    """The recipe, with its liquid simmering and steaming when the dish is served hot."""
    if item not in HOT: return make
    def hot(n):
        els = make(n)
        if item in SIMMER: els = simmering(els, item)
        return steaming(els, HOT[item])
    return hot

# ------------------------------------------------------------------ particle sprites (textures/particle/)
STEAM = (238, 242, 244)
CURLS = ["""
........
........
........
...45...
..4875..
...574..
........
........""", """
........
........
....3...
...585..
..47.4..
...46...
........
........""", """
........
....34..
...6..4.
..47....
..5...3.
...465..
........
........""", """
.....3..
....5.3.
...4....
..4..42.
..3..3..
...343..
........
........""", """
....2...
.....3..
...3....
..2..2..
...2.2..
....2...
........
........"""]

def _curl(art):
    im = Image.new('RGBA', (8, 8), STEAM + (0,))
    for y, row in enumerate(art.strip('\n').split('\n')):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), STEAM + (round(255 * int(ch) / 9),))
    return im

def particle_sprites():
    """{sprite name: image}: a curl of steam as it rises and thins (cold mist uses it too, tinted), and a spark."""
    out = {f'steam_{i}': _curl(a) for i, a in enumerate(CURLS)}
    out['spark'] = Image.new('RGBA', (1, 1), (255, 184, 74, 255))
    return out

PARTICLES = {'steam': [f'steam_{i}' for i in range(len(CURLS))], 'cold_mist': [f'steam_{i}' for i in range(len(CURLS))], 'spark': ['spark']}
