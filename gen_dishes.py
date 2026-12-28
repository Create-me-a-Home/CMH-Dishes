"""Generates the placed-dish block models and their 16x16 textures (CMH Served Dishes).

For each entry of src/main/resources/cmh_dishes/dishes.json ({"<ns>:<item>": "<shape>"}, or {"<ns>:<item>": {"shape":
"<shape>", "replaced_by": ["<mod id>", ...]}}) the item icon is read from the mod jars (never copied: only its colours
are sampled), and the model (plus _2.._4 for stackable shapes) is written. A dish with a recipe in dishgen/ gets its
own model and texture sheets from that recipe (an animated sheet is a strip of 16x16 frames with its .mcmeta); any other
dish gets its shape's generic model and a 16x16 sheet painted in fixed zones. A model containing "cmh_hand_made": true is
never rewritten. effects.json lists where each model's particles come from, and the particle sprites are painted too.
Needs Pillow.
Usage: python gen_dishes.py --mods <profile mods folder> [--exclude <jar glob>]... [--preview <dir>]
"""
import argparse, colorsys, fnmatch, io, json, random, re, sys, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))  # dishgen/ sits beside this script, also under python -I
import dishgen
from dishgen import effects, engine, parts

ROOT = Path(__file__).parent
OUT = ROOT / 'src/main/resources/assets/cmh_dishes'
DISHES = ROOT / 'src/main/resources/cmh_dishes/dishes.json'
SHAPES = ['bowl_soup', 'bowl_chunky', 'plate_meat', 'plate_pasta', 'plate_fish', 'plate_flat', 'whole_roast', 'sandwich',
          'cake_slice', 'pie_slice', 'whole_pie', 'cupcake', 'cookies', 'pastry', 'cup', 'skewer', 'sweets']
STACKABLE = {'cookies', 'cupcake', 'sweets', 'cake_slice', 'pie_slice', 'sandwich', 'pastry'}
WOOD, BONE, HERB = (150, 108, 62, 255), (232, 222, 196, 255), (88, 142, 52, 255)

def max_portions(shape): return 4 if shape in STACKABLE else 1

def load_dishes(path=DISHES):
    """{item: shape} from dishes.json; an entry is a shape name or an object with "shape" (and "replaced_by", read by the mod)."""
    raw = json.loads(Path(path).read_text(encoding='utf-8'))
    return {item: v if isinstance(v, str) else v['shape'] for item, v in raw.items()}

def model_id(item, portions):
    ns, name = item.split(':')
    return f'cmh_dishes:block/dish/{ns}/{name}' + (f'_{portions}' if portions > 1 else '')

# ---------------------------------------------------------------- colours

def hsv(c): return colorsys.rgb_to_hsv(*(v / 255 for v in c[:3]))
def rgb(h, s, v): return tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, max(0, min(1, s)), max(0, min(1, v)))) + (255,)
def shade(c, f):
    h, s, v = hsv(c); return rgb(h, s, v * f)
def mix(a, b, t): return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)
def hue_gap(a, b): return min(abs(a - b), 1 - abs(a - b))
def mean(px): return tuple(sum(p[i] for p in px) // len(px) for i in range(3)) + (255,)

def _dominant(px, step):
    q = Counter((p[0] // step, p[1] // step, p[2] // step) for p in px).most_common(1)[0][0]
    return mean([p for p in px if (p[0] // step, p[1] // step, p[2] // step) == q])

def palette(icon):
    """(base, accent, dark): same method as cmh-book-piles gen_textures.palette (base = dominant mid-value colour, accent =
    most frequent saturated colour away from the base hue), plus dark = mean of the darkest fifth of the pixels."""
    px = [p for p in icon.convert('RGBA').get_flattened_data() if p[3] > 200]
    cover = [p for p in px if 0.18 < hsv(p)[2] < 0.8 and not (hsv(p)[1] < 0.12 and hsv(p)[2] > 0.6)] or px
    base = _dominant(cover, 24)
    bh = hsv(base)[0]
    acc = [p for p in px if hsv(p)[1] > 0.35 and hsv(p)[2] > 0.35 and hue_gap(hsv(p)[0], bh) > 0.06]
    if acc:
        accent = _dominant(acc, 32)
    else:
        h, s, v = hsv(base); accent = rgb(h, s * 0.8, min(1, v * 1.6 + 0.15))
    darkest = sorted(px, key=lambda p: hsv(p)[2])[:max(1, len(px) // 5)]
    dark = mean(darkest)
    if hsv(dark)[2] > 0.8 * hsv(base)[2]: dark = shade(base, 0.6)
    return base, accent, dark

def colors(icon):
    """Palette plus two extra roles: light (mean of the brightest sixth, for cream/frosting) and extra (a third hue)."""
    base, accent, dark = palette(icon)
    px = [p for p in icon.get_flattened_data() if p[3] > 200]
    light = mean(sorted(px, key=lambda p: -sum(p[:3]))[:max(1, len(px) // 6)])
    if sum(light[:3]) < sum(base[:3]) + 60: light = mix(base, (250, 244, 228, 255), 0.55)
    hb, ha = hsv(base)[0], hsv(accent)[0]
    ex = [p for p in px if hsv(p)[1] > 0.3 and hsv(p)[2] > 0.3 and hue_gap(hsv(p)[0], hb) > 0.08 and hue_gap(hsv(p)[0], ha) > 0.08]
    extra = _dominant(ex, 32) if len(ex) >= 3 else HERB
    # Colour clusters (most frequent first) so shapes can pick a role by hue: meat, pasta, greens...
    q = Counter((p[0] // 32, p[1] // 32, p[2] // 32) for p in px if 0.15 < hsv(p)[2] and not (hsv(p)[1] < 0.12 and hsv(p)[2] > 0.6))
    cl = [mean([p for p in px if (p[0] // 32, p[1] // 32, p[2] // 32) == k]) for k, cnt in q.most_common() if cnt >= 3]
    return {'base': base, 'accent': accent, 'dark': dark, 'light': light, 'extra': extra, 'clusters': cl}

GREEN = lambda h, s, v: 0.17 < h < 0.48 and s > 0.25
MEATY = lambda h, s, v: (h < 0.11 or h > 0.92) and s > 0.25 and 0.15 < v < 0.85
BREADY = lambda h, s, v: 0.04 < h < 0.15 and s > 0.25 and v > 0.45
PASTA = lambda h, s, v: 0.07 < h < 0.18 and v > 0.6 and s > 0.2

def pick(c, pred, fallback, avoid=()):
    """Most frequent icon colour matching pred(h, s, v) and not close in hue to any colour in avoid."""
    for col in c['clusters']:
        if pred(*hsv(col)) and all(hue_gap(hsv(col)[0], hsv(a)[0]) > 0.04 or abs(hsv(col)[2] - hsv(a)[2]) > 0.25 for a in avoid):
            return col
    return fallback

def content(icon, top_only=False):
    """The icon's inner pixels: outline and container rim eroded away (2 px), optionally only the upper part (bowl contents)."""
    icon = icon.convert('RGBA')
    if icon.height > icon.width: icon = icon.crop((0, 0, icon.width, icon.width))  # animated strip
    if icon.width != 16: icon = icon.resize((16, 16), Image.NEAREST)
    a = [[icon.getpixel((x, y))[3] > 200 for x in range(16)] for y in range(16)]
    ys = [y for y in range(16) if any(a[y])]
    cut = ys[0] + (ys[-1] - ys[0]) * 0.6 if top_only and ys else 16
    for r in (2, 1, 0):
        out = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
        n = 0
        for y in range(16):
            for x in range(16):
                if y <= cut and all(0 <= x + dx < 16 and 0 <= y + dy < 16 and a[y + dy][x + dx] for dx in range(-r, r + 1) for dy in range(-r, r + 1)):
                    out.putpixel((x, y), icon.getpixel((x, y))); n += 1
        if n >= 12: return out
    return icon

# ---------------------------------------------------------------- geometry
# Texture sheet zones (x, y, w, h): every shape paints the same fixed zones with its own materials.
ZONES = [(0, 0, 6, 6), (6, 0, 5, 6), (11, 0, 5, 6), (0, 6, 6, 5), (6, 6, 5, 5), (11, 6, 5, 5), (0, 11, 6, 5), (6, 11, 5, 5), (11, 11, 5, 5)]

def r2(v): return round(v * 2) / 2

def uv(zi, w, h, seed, top):
    zx, zy, zw, zh = ZONES[zi]
    w, h = min(w, zw), min(h, zh)
    ox = int(seed) % (int(zw - w) + 1)
    oy = int(seed // 3) % (int(zh - h) + 1) if top else 0  # side faces start at the zone's top row (layers line up)
    return [zx + ox, zy + oy, zx + ox + w, zy + oy + h]

def box(f, t, top, side=None, over=None, tex='#food', down=False):
    """A cuboid; top/side are zone indexes, over = {face: zone or None to drop the face}. Down faces only when asked."""
    side = top if side is None else side
    (x0, y0, z0), (x1, y1, z1) = f, t
    dims = {'up': (x1 - x0, z1 - z0), 'north': (x1 - x0, y1 - y0), 'south': (x1 - x0, y1 - y0), 'east': (z1 - z0, y1 - y0), 'west': (z1 - z0, y1 - y0)}
    if down: dims['down'] = dims['up']
    seed = abs(x0 * 7 + z0 * 5 + y0 * 3)
    faces = {}
    for face, (w, h) in dims.items():
        zi = (over or {}).get(face, top if face in ('up', 'down') else side)
        if zi is not None:
            faces[face] = {'uv': uv(zi, w, h, seed, face in ('up', 'down')), 'texture': tex}
    if down: faces['down']['cullface'] = 'down'
    return {'from': [r2(v) for v in f], 'to': [r2(v) for v in t], 'faces': faces}

def move(els, dx, dy, dz):
    out = []
    for e in els:
        e = json.loads(json.dumps(e))
        e['from'] = [r2(a + d) for a, d in zip(e['from'], (dx, dy, dz))]
        e['to'] = [r2(a + d) for a, d in zip(e['to'], (dx, dy, dz))]
        out.append(e)
    return out

def plate():
    return {'from': [1, 0, 1], 'to': [15, 2, 15], 'faces': {
        'up': {'uv': [1, 1, 15, 15], 'texture': '#plate'},
        'down': {'uv': [1, 1, 15, 15], 'texture': '#plate_side', 'cullface': 'down'},
        **{f: {'uv': [1, 0, 15, 2], 'texture': '#plate_side'} for f in ('north', 'south', 'east', 'west')}}}

def bowl():
    # Bottom 6x6 and four 1 px walls 3 px high, corners left open (rounded look). Shared texture: rows 0-2 outer wall,
    # rows 4-6 inner wall, row 8 rim top, 8x8..14x14 bottom.
    def wall(f, t, outer, inner):
        w = max(t[0] - f[0], t[2] - f[2])
        faces = {outer: {'uv': [1, 0, 1 + w, 3], 'texture': '#bowl'}, inner: {'uv': [1, 4, 1 + w, 7], 'texture': '#bowl'},
                 'up': {'uv': [1, 8, 1 + w, 9] if t[0] - f[0] > 1 else [1, 8, 2, 8 + w], 'texture': '#bowl'}}
        ends = ('east', 'west') if t[0] - f[0] > 1 else ('north', 'south')
        for e in ends: faces[e] = {'uv': [0, 0, 1, 3], 'texture': '#bowl'}
        return {'from': f, 'to': t, 'faces': faces}
    return [{'from': [5, 0, 5], 'to': [11, 1, 11], 'faces': {
        'up': {'uv': [8, 8, 14, 14], 'texture': '#bowl'}, 'down': {'uv': [8, 8, 14, 14], 'texture': '#bowl', 'cullface': 'down'},
        **{f: {'uv': [1, 3, 7, 4], 'texture': '#bowl'} for f in ('north', 'south', 'east', 'west')}}},
        wall([4, 1, 5], [5, 4, 11], 'west', 'east'), wall([11, 1, 5], [12, 4, 11], 'east', 'west'),
        wall([5, 1, 4], [11, 4, 5], 'north', 'south'), wall([5, 1, 11], [11, 4, 12], 'south', 'north')]

SLOTS = {1: [(8, 8)], 2: [(5, 8), (11, 8)], 3: [(5, 5.5), (11, 5.5), (8, 10.5)], 4: [(5, 5), (11, 5), (5, 11), (11, 11)]}

def arrange(piece, fw, fd, n):
    """n copies of a piece (local footprint fw x fd, origin at its north-west corner, y=0 = plate top) on the slots."""
    out = []
    for cx, cz in SLOTS[n]:
        out += move(piece, r2(cx - fw / 2), 2, r2(cz - fd / 2))
    return out

def garnish(els, mats):
    """Pads small stackable layouts to 8 elements with crumbs/berries at the plate corners (outside every slot)."""
    spots = [(11.5, 10.5), (3, 3.5), (12.5, 9), (4.5, 3), (2.5, 5)]  # beside the centred single piece only
    i = 0
    while len(els) < 8:
        x, z = spots[i]
        els.append(box((x, 2, z), (x + 1.5, 2.5 + (i % 2) * 0.5, z + 1.5), mats[i % len(mats)]))
        i += 1
    return els

def wedge(h, layered, crust):
    # Stepped triangular slice 6 x 4, tip west, flat cut face south; north/west steps are the other cut face.
    return [box((0, 0, 3), (2, h, 4), 0, layered), box((2, 0, 2), (4, h, 4), 0, layered),
            box((4, 0, 0), (6, h, 4), 0, layered, {'east': crust})]

def shape_elements(shape, n):
    P = [plate()]
    if shape == 'bowl_soup':
        return bowl() + [box((5, 1, 5), (11, 3.5, 11), 0, None, {s: None for s in ('north', 'south', 'east', 'west')}),
                         box((6, 3, 6), (7.5, 4, 7), 1, 2), box((8.5, 3, 8), (9.5, 3.75, 9.5), 1, 2),
                         box((7, 3, 9), (8, 3.75, 10), 4), box((9, 3, 6), (10, 3.75, 7), 4)]
    if shape == 'bowl_chunky':
        return bowl() + [box((5, 1, 5), (11, 3, 11), 0, None, {s: None for s in ('north', 'south', 'east', 'west')}),
                         box((5, 3, 5), (7, 4, 7), 1, 2), box((8, 3, 5), (10, 4.5, 7), 3, 4), box((5.5, 3, 8), (7.5, 4.5, 10), 3, 4),
                         box((8, 3, 8), (10.5, 4, 10.5), 1, 2), box((7, 3, 7), (9, 5, 9), 5, 7), box((7.5, 5, 7.5), (8.5, 5.5, 8.5), 6),
                         box((10, 3, 7), (11, 3.5, 8), 5, 7)]
    if shape == 'plate_meat':
        return P + [box((3, 2, 4), (8, 4, 9), 0, 1), box((3.5, 2, 9.5), (7.5, 3, 12), 2, 1, {'south': 2}),  # piece + cut slice
                    box((4, 4, 5), (7, 4.5, 8), 8), box((5, 4.5, 6), (6, 5, 7), 6),  # sauce + herb
                    box((9.5, 2, 3.5), (11.5, 3.5, 5.5), 3, 4), box((11.5, 2, 4.5), (13, 3, 6.5), 3, 4), box((10, 2, 6), (12, 3, 8), 3, 4),
                    box((9.5, 2, 9), (12, 3, 11.5), 5, 7), box((11, 2, 11), (13, 3.5, 13), 5, 7), box((10, 3, 10), (11.5, 4, 11.5), 6)]
    if shape == 'plate_pasta':
        els = P + [box((x, 2, z), (x + 5, 3, z + 5), 0, 1) for x in (3, 8) for z in (3, 8)]
        els += [box((x, 3, z), (x + 4, 4, z + 4), 0, 1) for x in (4, 8) for z in (4, 8)]
        return els + [box((6, 4, 6), (10, 5, 10), 0, 1), box((6.5, 5, 6.5), (9.5, 5.5, 9.5), 2, 3),
                      box((5, 4, 8), (6, 4.5, 10), 2, 3), box((10, 4, 6), (11, 4.5, 8), 2, 3), box((7, 4, 10), (9, 4.5, 11), 2, 3),
                      box((7.5, 5.5, 7.5), (8.5, 6, 8.5), 4), box((4.5, 4, 4.5), (6, 5, 6), 5), box((10, 4, 10), (11.5, 5, 11.5), 5)]
    if shape == 'plate_fish':
        return P + [box((2.5, 2, 5), (7.5, 2.5, 10), 8, 8), box((7.5, 2, 5.5), (10, 2.5, 10.5), 8, 8),  # sauce pool
                    box((3, 2.5, 5.5), (8, 4.5, 10), 0, 1), box((8, 2.5, 6), (11, 4, 9.5), 0, 1), box((11, 2.5, 6.5), (12.5, 3.5, 9), 0, 1),
                    box((12.5, 2.5, 6), (13.5, 3.5, 9.5), 1),  # fillet + tail
                    box((4.5, 4.5, 7), (6.5, 5, 8), 5), box((8.5, 4, 7.5), (9.5, 4.5, 8.5), 5),  # herbs
                    box((9.5, 2, 10.5), (12.5, 3, 12.5), 2, 3), box((10, 3, 11), (12, 3.5, 12), 2),  # lemon
                    box((3, 2, 11.5), (8, 3, 12.5), 4), box((3.5, 2, 12.5), (8.5, 3, 13.5), 4), box((4, 3, 12), (7, 3.5, 13), 4)]
    if shape == 'plate_flat':
        return P + [box((3, 2, 4), (8, 3, 9), 0, 1), box((8, 2, 4), (13, 3, 9), 0, 1), box((4, 2, 9), (8, 3, 12), 0, 1), box((8, 2, 9), (12, 3, 12), 0, 1),
                    box((4, 2, 3), (8, 2.5, 4), 0, 1), box((8, 2, 3), (12, 2.5, 4), 0, 1),
                    box((4, 3, 5), (7, 4, 8), 2, 3), box((9, 3, 9), (11.5, 4, 11), 2, 3), box((9, 3, 5), (12, 3.5, 7), 4),
                    box((5, 3, 9.5), (7.5, 3.5, 11), 4), box((7.5, 3.5, 7), (8.5, 4, 8), 5), box((5, 4, 6), (6, 4.5, 7), 5)]
    if shape == 'whole_roast':
        return P + [box((4, 2, 4), (8, 6, 9), 0, 1), box((8, 2, 4), (12, 6, 9), 0, 1), box((5.5, 6, 5), (10.5, 7, 8), 0, 1),
                    box((4, 2, 9), (6.5, 4.5, 12), 0, 1), box((9.5, 2, 9), (12, 4.5, 12), 0, 1),  # legs
                    box((4.5, 3, 12), (5.5, 4, 13.5), 2), box((10.5, 3, 12), (11.5, 4, 13.5), 2),  # bones
                    box((3, 3, 5), (4, 5, 8), 0, 1), box((12, 3, 5), (13, 5, 8), 0, 1),  # wings
                    box((2, 2, 2), (4, 3, 4), 3, 4), box((12, 2, 12.5), (14, 3, 14), 3, 4), box((2, 2, 12), (3.5, 3, 14), 5),
                    box((12, 2, 2), (14, 3.5, 3.5), 5), box((7, 2, 11), (9, 3, 13), 3, 4)]
    if shape == 'sandwich':
        piece = [box((0.5, 0, 0.5), (4.5, 1, 4), 0, 1), box((0, 1, 0), (5, 1.5, 4.5), 3), box((0.5, 1.5, 0.5), (4.5, 2.5, 4), 4, 2),
                 box((0.5, 2.5, 0.5), (4.5, 3.5, 4), 0, 1)]
        return garnish(P + arrange(piece, 5, 4, n), [5, 3])
    if shape == 'cake_slice':
        piece = wedge(4, 1, 2) + [box((4.5, 4, 1), (5.5, 5, 2), 3), box((2.5, 4, 2.5), (3.5, 4.5, 3.5), 4)]
        return garnish(P + arrange(piece, 6, 4, n), [3, 4])
    if shape == 'pie_slice':
        piece = [box((0, 0, 3), (2, 2, 4), 0, 1), box((2, 0, 2), (4, 2, 4), 0, 1), box((4, 0, 0), (5, 2, 4), 0, 1),
                 box((5, 0, 0), (6, 2.5, 4), 2, 2, {'west': 4}), box((2, 2, 2.5), (3, 2.5, 3.5), 3)]
        return garnish(P + arrange(piece, 6, 4, n), [3, 5])
    if shape == 'whole_pie':
        q = [box((x, 2, z), (x + 4, 4, z + 4), 0, 1) for x in (4, 8) for z in (4, 8)]
        rim = [box((5.5, 2, 3), (10.5, 4.5, 4), 2), box((5.5, 2, 12), (10.5, 4.5, 13), 2), box((3, 2, 5.5), (4, 4.5, 10.5), 2), box((12, 2, 5.5), (13, 4.5, 10.5), 2)]
        return P + q + rim + [box((7, 4, 7), (9, 5, 9), 3), box((7.5, 5, 7.5), (8.5, 5.5, 8.5), 5)]
    if shape == 'cupcake':
        piece = [box((0.5, 0, 0.5), (4.5, 2, 4.5), 5, 2), box((0, 2, 0), (5, 3, 5), 0, 1), box((1, 3, 1), (4, 4, 4), 0, 1),
                 box((2, 4, 2), (3, 5, 3), 4)]
        return garnish(P + arrange(piece, 5, 5, n), [4, 3])
    if shape == 'cookies':
        cookie = [box((0, 0, 1), (5, 1, 4), 0, 1), box((1, 0, 0), (4, 1, 5), 0, 1), box((1, 1, 1), (4, 1.5, 4), 2, 3)]
        layout = {1: [(3, 0, 5.5), (3.5, 1.5, 5), (8, 0, 6.5)], 2: [(3, 0, 3.5), (3.5, 1.5, 3), (8, 0, 4.5), (5.5, 0, 9)],
                  3: [(3, 0, 3.5), (3.5, 1.5, 3), (3, 3, 3.5), (8, 0, 4.5), (5.5, 0, 9)],
                  4: [(3, 0, 3.5), (3.5, 1.5, 3), (3, 3, 3.5), (8, 0, 4.5), (8.5, 1.5, 4), (5.5, 0, 9)]}[n]
        els = P
        for x, y, z in layout: els += move(cookie, x, 2 + y, z)
        return els
    if shape == 'pastry':
        piece = [box((1.5, 0, 0), (4.5, 2.5, 3.5), 0, 1), box((0, 0, 1), (1.5, 1.5, 4), 0, 1), box((4.5, 0, 1), (6, 1.5, 4), 0, 1),
                 box((2, 2.5, 0.5), (4, 3, 3), 2)]
        return garnish(P + arrange(piece, 6, 4, n), [2, 3])
    if shape == 'cup':
        cup = lambda f, t, ov=None: box(f, t, 0, 0, ov, tex='#cup')
        return [box((6, 0, 6), (10, 1, 10), 8, 8, tex='#cup', down=True), cup((6, 0, 5), (10, 6, 6)), cup((6, 0, 10), (10, 6, 11)),
                cup((5, 0, 6), (6, 6, 10)), cup((10, 0, 6), (11, 6, 10)),
                box((11, 4, 7.5), (12, 5, 8.5), 1, 1, tex='#cup'), box((11, 2, 7.5), (12, 3, 8.5), 1, 1, tex='#cup'), box((12, 2, 7.5), (13, 5, 8.5), 1, 1, tex='#cup'),
                box((6, 1, 6), (10, 5, 10), 0, None, {s: None for s in ('north', 'south', 'east', 'west')}),
                box((7, 5, 7), (8.5, 5.5, 8), 1), box((8, 5, 8), (9, 6, 9), 2)]
    if shape == 'skewer':
        def skewer(z, a, b):
            return [box((1.5, 3, z + 1), (3, 4, z + 2), 5), box((3, 2, z), (5.5, 5, z + 3), a, a + 1), box((5.5, 2.5, z + 0.5), (7.5, 4.5, z + 2.5), b, b + 1),
                    box((7.5, 2, z), (10, 5, z + 3), a, a + 1), box((10, 2.5, z + 0.5), (12, 4.5, z + 2.5), 4), box((12, 3, z + 1), (14, 4, z + 2), 5)]
        return P + skewer(3, 0, 2) + skewer(8, 2, 0) + [box((3, 2, 12), (6, 2.5, 14), 7), box((4, 2.5, 12.5), (5, 3, 13.5), 4)]
    if shape == 'sweets':
        piece = []
        for x, z in ((0.5, 0.5), (3.5, 1), (2, 3.5)):
            piece += [box((x, 0, z), (x + 2, 2, z + 2), 0, 1), box((x + 0.5, 2, z + 0.5), (x + 1.5, 2.5, z + 1.5), 2, 3)]
        return garnish(P + arrange(piece, 6, 6, n), [3])
    raise ValueError(shape)

# ---------------------------------------------------------------- painting

def zone_paint(im, zi, fn):
    zx, zy, zw, zh = ZONES[zi]
    for y in range(zh):
        for x in range(zw):
            im.putpixel((zx + x, zy + y), fn(x, y, zw, zh))

def noisy(c, rnd, amt=0.07):
    return shade(c, 1 + rnd.choice((-amt, 0, 0, amt * 0.8)))

def top(c, rnd, spots=None, spot_rate=0.0):
    return lambda x, y, w, h: noisy(spots, rnd, 0.05) if spots and rnd.random() < spot_rate else noisy(shade(c, 1.06), rnd)

def side(c, rnd):
    return lambda x, y, w, h: shade(c, 1.0 if y == 0 else 0.78 if y == h - 1 else 0.9) if y in (0, h - 1) else noisy(shade(c, 0.9), rnd)

def layers(rows, rnd):
    return lambda x, y, w, h: noisy(rows[min(y, len(rows) - 1)], rnd, 0.05)

def liquid(c, ring, rnd, specks):
    def f(x, y, w, h):
        if x in (0, w - 1) or y in (0, h - 1): return shade(ring, 1.0 if (x + y) % 3 else 0.92)
        if specks and rnd.random() < 0.12: return specks
        return noisy(c, rnd, 0.04)
    return f

def strands(c, rnd):  # pasta: wavy alternating light/dark strands
    return lambda x, y, w, h: shade(c, 1.12 if (x + (y // 2) * 2 + (y % 2) * (x % 3 == 0)) % 3 else 0.82)

def grill(c, rnd):  # seared top with diagonal grill marks
    return lambda x, y, w, h: shade(c, 0.55) if (x + y) % 3 == 0 else noisy(shade(c, 1.05), rnd)

def lattice(filling, crust, rnd):
    return lambda x, y, w, h: noisy(shade(crust, 1.08), rnd, 0.04) if x % 3 == 1 or y % 3 == 1 else noisy(filling, rnd, 0.05)

def stripes_v(c, rnd):
    return lambda x, y, w, h: shade(c, 1.08 if x % 2 else 0.86) if y < h - 1 else shade(c, 0.7)

def flaky(c, rnd):
    return lambda x, y, w, h: shade(c, 1.18) if (x - y) % 4 == 0 else noisy(c, rnd, 0.05)

def crust_bands(c, rnd):  # croissant / roll: golden bands with a highlight
    return lambda x, y, w, h: shade(c, 1.2) if x % 3 == 1 and y < 3 else shade(c, 0.82) if x % 3 == 0 else noisy(c, rnd, 0.05)

def lighter(c, f=1.25, desat=0.85):
    h, s, v = hsv(c); return rgb(h, s * desat, min(1, v * f + 0.05))

def paint(shape, c, seed):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    b, a, d, l, e = c['base'], c['accent'], c['dark'], c['light'], c['extra']
    Z = lambda zi, fn: zone_paint(im, zi, fn)
    if shape in ('bowl_soup', 'cup'):
        Z(0, liquid(b, lighter(b, 1.2), rnd, shade(a, 1.05)))
        Z(1, top(a, rnd)); Z(2, side(a, rnd)); Z(4, top(e, rnd)); Z(8, top(d, rnd))
    elif shape == 'bowl_chunky':
        Z(0, top(b, rnd, d, 0.15)); Z(1, top(a, rnd)); Z(2, side(a, rnd)); Z(3, top(e, rnd)); Z(4, side(e, rnd))
        Z(5, top(lighter(b, 1.15), rnd)); Z(7, side(lighter(b, 1.15), rnd)); Z(6, top(HERB, rnd))
    elif shape == 'plate_meat':
        meat = mix(pick(c, MEATY, a if GREEN(*hsv(b)) else b), (118, 70, 42, 255), 0.45)  # cooked: pulled towards brown
        greens = pick(c, GREEN, HERB)
        side_a = pick(c, lambda h, s, v: s > 0.3 and v > 0.3 and not GREEN(h, s, v), mix(meat, (240, 200, 90, 255), 0.6), (meat,))
        Z(0, grill(meat, rnd)); Z(1, side(shade(meat, 0.85), rnd)); Z(2, top(mix(lighter(meat, 1.3), (226, 120, 110, 255), 0.35), rnd))
        Z(3, top(side_a, rnd)); Z(4, side(side_a, rnd)); Z(5, top(greens, rnd)); Z(7, side(greens, rnd)); Z(6, top(lighter(greens, 1.2), rnd))
        Z(8, top(shade(d, 1.3), rnd, lighter(d, 1.6), 0.2))
    elif shape == 'plate_pasta':
        pasta = pick(c, PASTA, (236, 206, 128, 255))
        sauce = pick(c, lambda h, s, v: s > 0.3 and not GREEN(h, s, v), b, (pasta,))
        if hsv(sauce)[2] < 0.45: sauce = shade(sauce, 0.45 / max(0.05, hsv(sauce)[2]))
        Z(0, strands(pasta, rnd)); Z(1, strands(shade(pasta, 0.95), rnd)); Z(2, top(sauce, rnd, shade(sauce, 0.7), 0.2)); Z(3, side(sauce, rnd))
        Z(4, top(pick(c, GREEN, HERB), rnd)); Z(5, top(shade(sauce, 0.75), rnd, shade(sauce, 0.55), 0.3))
    elif shape == 'plate_fish':
        Z(0, flaky(lighter(b, 1.1), rnd)); Z(1, side(shade(b, 0.8), rnd)); Z(2, top(a, rnd)); Z(3, side(a, rnd))
        Z(4, top(e, rnd)); Z(5, top(HERB, rnd)); Z(8, top(l, rnd))
    elif shape == 'plate_flat':
        Z(0, top(b, rnd, shade(b, 0.72), 0.18)); Z(1, side(b, rnd)); Z(2, top(a, rnd)); Z(3, side(a, rnd)); Z(4, top(e, rnd)); Z(5, top(HERB, rnd))
    elif shape == 'whole_roast':
        skin = mix(b, (168, 108, 56, 255), 0.55)
        Z(0, top(skin, rnd, lighter(skin, 1.3), 0.15)); Z(1, side(skin, rnd)); Z(2, top(BONE, rnd)); Z(3, top(a, rnd)); Z(4, side(a, rnd)); Z(5, top(e, rnd))
    elif shape == 'sandwich':
        bread = pick(c, BREADY, (214, 160, 90, 255))
        fill = pick(c, lambda h, s, v: s > 0.3 and v > 0.25 and not GREEN(h, s, v), a, (bread,))
        leaf = pick(c, GREEN, HERB)
        Z(0, top(bread, rnd, lighter(bread, 1.25), 0.15)); Z(1, side(bread, rnd))
        Z(2, layers([fill, shade(fill, 0.8)], rnd)); Z(4, top(fill, rnd)); Z(3, top(leaf, rnd)); Z(5, top(leaf, rnd))
    elif shape == 'cake_slice':
        cream = l
        Z(0, top(cream, rnd, a, 0.12)); Z(1, layers([cream, b, lighter(b, 1.25), b, shade(b, 0.85)], rnd)); Z(2, side(cream, rnd))
        Z(3, top(a, rnd)); Z(4, top(lighter(cream, 1.05), rnd))
    elif shape in ('pie_slice', 'whole_pie'):
        crust = pick(c, BREADY, (206, 150, 80, 255))
        filling = pick(c, lambda h, s, v: s > 0.25, a, (crust,))
        Z(0, lattice(filling, crust, rnd)); Z(1, layers([shade(crust, 1.05), filling, shade(filling, 0.8), shade(crust, 0.85)], rnd))
        Z(2, top(lighter(crust, 1.1), rnd, shade(crust, 0.8), 0.2)); Z(3, top(l, rnd)); Z(4, side(shade(crust, 0.9), rnd)); Z(5, top(a, rnd))
    elif shape == 'cupcake':
        frost = l if hue_gap(hsv(l)[0], hsv(b)[0]) > 0.04 or hsv(l)[2] > 0.85 else lighter(a, 1.2)
        Z(0, top(frost, rnd, a, 0.1)); Z(1, side(frost, rnd)); Z(2, stripes_v(shade(b, 0.95), rnd)); Z(5, top(b, rnd)); Z(4, top(a, rnd))
        Z(3, top(e, rnd))
    elif shape == 'cookies':
        Z(0, top(b, rnd, d, 0.15)); Z(1, side(shade(b, 0.9), rnd)); Z(2, top(a, rnd, lighter(a, 1.3), 0.15)); Z(3, side(a, rnd))
    elif shape == 'pastry':
        dough = pick(c, BREADY, (210, 150, 80, 255))
        glaze = pick(c, lambda h, s, v: s > 0.25 and v > 0.3, lighter(dough, 1.3), (dough,))
        Z(0, crust_bands(dough, rnd)); Z(1, side(dough, rnd)); Z(2, top(glaze, rnd)); Z(3, top(lighter(glaze, 1.2), rnd))
    elif shape == 'skewer':
        Z(0, top(b, rnd, shade(b, 0.7), 0.15)); Z(1, side(b, rnd)); Z(2, top(a, rnd)); Z(3, side(a, rnd)); Z(4, top(e, rnd))
        Z(5, top(WOOD, rnd)); Z(7, top(shade(d, 1.4), rnd))
    elif shape == 'sweets':
        Z(0, top(b, rnd, lighter(b, 1.3), 0.12)); Z(1, side(b, rnd)); Z(2, top(lighter(a, 1.1), rnd)); Z(3, side(a, rnd))
    return im

def shared_textures(tex_dir, rnd):
    """Wooden tray (top/side), wooden bowl and ceramic cup, painted here in the same brown family as the pack's trays."""
    oak, rim = (132, 88, 46, 255), (96, 62, 32, 255)
    top_im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            edge = x in (1, 14) or y in (1, 14)
            frame = x in (2, 13) or y in (2, 13)
            c = rim if edge else lighter(oak, 1.12, 1) if frame else shade(oak, 0.86 if y % 4 == 3 else 1.0)
            if not edge and not frame and (x * 7 + y * 3) % 11 == 0: c = shade(oak, 0.8)
            top_im.putpixel((x, y), noisy(c, rnd, 0.04))
    side_im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            side_im.putpixel((x, y), noisy(shade(rim, 1.15 if y == 0 else 0.9), rnd, 0.04))
    bowl_c = (139, 92, 47, 255)
    bowl_im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            c = shade(bowl_c, 0.85) if y < 3 else shade(bowl_c, 0.7) if y == 3 else shade(bowl_c, 1.05) if y < 8 else lighter(bowl_c, 1.15, 1) if y == 8 else bowl_c
            bowl_im.putpixel((x, y), noisy(c, rnd, 0.05))
    cup_c = (232, 226, 214, 255)
    cup_im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            c = shade(cup_c, 1.02) if y == 0 else (96, 132, 168, 255) if y == 2 else shade(cup_c, 0.92) if y > 4 else cup_c
            cup_im.putpixel((x, y), noisy(c, rnd, 0.03))
    tex_dir.mkdir(parents=True, exist_ok=True)
    top_im.save(tex_dir / 'plate_top.png'); side_im.save(tex_dir / 'plate_side.png')
    bowl_im.save(tex_dir / 'bowl.png'); cup_im.save(tex_dir / 'cup.png')

# ---------------------------------------------------------------- generation

NEVER_OPEN = ('*ember*', '*streams*', '*interactivefoliage*', '*interactive-foliage*', '*interactive_foliage*')  # jars never opened, on top of --exclude

def index_jars(mods, exclude=()):
    """Item textures and models of every jar in mods, except the jars whose file name matches NEVER_OPEN or an exclude
    glob: those are never opened."""
    idx = {}
    for jar in sorted(Path(mods).glob('*.jar')):
        if any(fnmatch.fnmatchcase(jar.name.lower(), pat.lower()) for pat in (*NEVER_OPEN, *exclude)): continue   # any case, any OS
        try:
            for n in zipfile.ZipFile(jar).namelist():
                if n.startswith('assets/') and ('/textures/item/' in n or '/models/item/' in n): idx.setdefault(n, jar)
        except zipfile.BadZipFile:
            continue
    return idx

def find_icon(idx, item):
    ns, name = item.split(':')
    path = f'assets/{ns}/textures/item/{name}.png'
    if path not in idx:
        model = f'assets/{ns}/models/item/{name}.json'
        if model not in idx: return None
        layer0 = json.loads(zipfile.ZipFile(idx[model]).read(model)).get('textures', {}).get('layer0')
        if not layer0: return None
        lns, lpath = layer0.split(':') if ':' in layer0 else ('minecraft', layer0)
        path = f'assets/{lns}/textures/{lpath}.png'
        if path not in idx: return None
    return Image.open(io.BytesIO(zipfile.ZipFile(idx[path]).read(path))).convert('RGBA')

def is_hand_made(path):
    try: return json.loads(path.read_text(encoding='utf-8')).get('cmh_hand_made') is True
    except (OSError, ValueError): return False

def model_json(shape, n, tex):
    els = shape_elements(shape, n)
    used = {f['texture'][1:] for e in els for f in e['faces'].values()}
    shared = {'plate': 'cmh_dishes:block/plate_top', 'plate_side': 'cmh_dishes:block/plate_side', 'bowl': 'cmh_dishes:block/bowl', 'cup': 'cmh_dishes:block/cup'}
    textures = {k: v for k, v in shared.items() if k in used}
    textures['food'] = tex
    textures['particle'] = tex
    return {'parent': 'block/block', 'render_type': 'cutout', 'textures': textures, 'elements': els}

def hand_made_textures(out_dir, ns, name):
    """The texture files that the dish's hand-made models use."""
    keep = set()
    for n in range(1, 5):
        path = out_dir / f'models/block/dish/{ns}/{name}{"_%d" % n if n > 1 else ""}.json'
        if is_hand_made(path):
            for t in json.loads(path.read_text(encoding='utf-8')).get('textures', {}).values():
                if t.startswith('cmh_dishes:'): keep.add(out_dir / f'textures/{t.split(":", 1)[1]}.png')
    return keep

def write_recipe(item, shape, out_dir):
    """A dish from dishgen: each model has its own texture sheets, textures/block/dish/<ns>/<model name>_<i>.png. Old
    files are deleted, except those a hand-made model uses."""
    ns, name = item.split(':')
    tex_dir = out_dir / f'textures/block/dish/{ns}'
    keep = hand_made_textures(out_dir, ns, name)
    if not is_hand_made(out_dir / f'models/block/dish/{ns}/{name}.json') and tex_dir / f'{name}.png' not in keep:
        (tex_dir / f'{name}.png').unlink(missing_ok=True)  # the generic texture of an earlier version
    for n in range(1, 5):
        base = name + (f'_{n}' if n > 1 else '')
        path = out_dir / f'models/block/dish/{ns}/{base}.json'
        if is_hand_made(path): continue
        if tex_dir.is_dir():
            for old in tex_dir.iterdir():
                if re.fullmatch(re.escape(base) + r'_\d+\.png(\.mcmeta)?', old.name) and old.with_suffix('.png') not in keep: old.unlink()
        if n > max_portions(shape):
            path.unlink(missing_ok=True); continue
        els = dishgen.RECIPES[item](n)
        sheets, faces = engine.build(els)
        tex_dir.mkdir(parents=True, exist_ok=True)
        for i, sheet in enumerate(sheets): save_sheet(sheet, tex_dir / f'{base}_{i}.png')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(engine.model_json(els, faces, f'cmh_dishes:block/dish/{ns}/{base}'), indent=1) + '\n', encoding='utf-8', newline='\n')

def save_sheet(sheet, path):
    """A static sheet, or an animated one: its frames stacked top to bottom, and the .mcmeta that animates them."""
    if not isinstance(sheet, dict):
        sheet.save(path); return
    strip = Image.new('RGBA', (16, 16 * len(sheet['frames'])))
    for k, f in enumerate(sheet['frames']): strip.paste(f, (0, 16 * k))
    strip.save(path)
    meta = {'animation': {'frametime': sheet['frametime'], 'interpolate': sheet['interpolate']}}
    Path(f'{path}.mcmeta').write_text(json.dumps(meta) + '\n', encoding='utf-8', newline='\n')

def particle_sources(dishes, out_dir=OUT):
    """{item: [[source, ...] per portion count]} for the dishes whose recipe emits particles; a hand-made model has none.
    A source is {"particle", "from", "to"}: an area on top of an element, in model pixels, the dish facing south."""
    out = {}
    for item, shape in dishes.items():
        if item not in dishgen.RECIPES: continue
        ns, name = item.split(':')
        per_count = [[] if is_hand_made(out_dir / f'models/block/dish/{ns}/{name}{"_%d" % n if n > 1 else ""}.json') else
                     [{'particle': k, 'from': [x0, e['to'][1], z0], 'to': [x1, e['to'][1], z1]}
                      for e in dishgen.RECIPES[item](n) if 'emit' in e for k, (x0, z0, x1, z1) in [e['emit']]]
                     for n in range(1, max_portions(shape) + 1)]
        if any(per_count): out[item] = per_count
    return out

def write_particles(out_dir):
    """The particle sprites (textures/particle/) and the particle definitions that name them (particles/)."""
    (out_dir / 'textures/particle').mkdir(parents=True, exist_ok=True); (out_dir / 'particles').mkdir(parents=True, exist_ok=True)
    for name, im in effects.particle_sprites().items(): im.save(out_dir / f'textures/particle/{name}.png')
    for name, sprites in effects.PARTICLES.items():
        (out_dir / f'particles/{name}.json').write_text(json.dumps({'textures': [f'cmh_dishes:{t}' for t in sprites]}) + '\n', encoding='utf-8', newline='\n')

def generate(mods, dishes, out_dir=OUT, exclude=()):
    """Writes shared textures, then per dish its textures and models. Returns the dishes skipped (no icon found)."""
    out_dir = Path(out_dir)
    shared_textures(out_dir / 'textures/block', random.Random('cmh_dishes'))
    idx = index_jars(mods, exclude)
    parts.configure(lambda item: find_icon(idx, item), dishes)
    skipped = []
    for item, shape in dishes.items():
        icon = find_icon(idx, item)
        if icon is None:
            skipped.append(item); continue
        if item in dishgen.RECIPES:
            write_recipe(item, shape, out_dir); continue
        ns, name = item.split(':')
        # The 1-portion model owns the texture: hand-made model -> its texture is hand-painted too, never repainted.
        if not is_hand_made(out_dir / f'models/block/dish/{ns}/{name}.json'):
            c = colors(content(icon, top_only=shape.startswith('bowl_')))
            tex = out_dir / f'textures/block/dish/{ns}/{name}.png'
            tex.parent.mkdir(parents=True, exist_ok=True)
            paint(shape, c, item).save(tex)
        for n in range(1, 5):
            path = out_dir / f'models/block/dish/{ns}/{name}{"_%d" % n if n > 1 else ""}.json'
            if is_hand_made(path): continue
            if n > max_portions(shape):
                path.unlink(missing_ok=True); continue  # stale variant from a previous stackable shape
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(model_json(shape, n, model_id(item, 1)), indent=1) + '\n', encoding='utf-8', newline='\n')
    (out_dir / 'effects.json').write_text(json.dumps(particle_sources(dishes, out_dir), indent=1) + '\n', encoding='utf-8', newline='\n')
    write_particles(out_dir)
    return skipped

# ---------------------------------------------------------------- preview (orthographic three-quarter view, painter's algorithm)

def render(model, textures, scale=12, yaw=-35, pitch=32):
    import math
    from PIL import ImageDraw
    cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def proj(p):
        x, y, z = p[0] - 8, p[1], p[2] - 8
        x, z = x * cy - z * sy, x * sy + z * cy
        return (x * scale, -(y * cp - z * sp) * scale, y * sp + z * cp)  # screen x, screen y, depth (bigger = nearer)
    light = {'up': 1.0, 'north': 0.8, 'south': 0.8, 'east': 0.6, 'west': 0.6}
    normals = {'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}
    quads = []
    for e in model['elements']:
        (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
        for face, f in e['faces'].items():
            if face == 'down': continue
            nx, ny, nz = normals[face]
            if proj((8 + nx, ny, 8 + nz))[2] - proj((8, 0, 8))[2] < -1e-6 and face != 'up': continue
            tex = textures[f['texture'][1:]]
            u0, v0, u1, v1 = f['uv']
            if face == 'up': corner = lambda s, t: (x0 + (x1 - x0) * s, y1, z0 + (z1 - z0) * t); W, H = x1 - x0, z1 - z0
            elif face == 'south': corner = lambda s, t: (x0 + (x1 - x0) * s, y1 - (y1 - y0) * t, z1); W, H = x1 - x0, y1 - y0
            elif face == 'north': corner = lambda s, t: (x1 - (x1 - x0) * s, y1 - (y1 - y0) * t, z0); W, H = x1 - x0, y1 - y0
            elif face == 'east': corner = lambda s, t: (x1, y1 - (y1 - y0) * t, z1 - (z1 - z0) * s); W, H = z1 - z0, y1 - y0
            else: corner = lambda s, t: (x0, y1 - (y1 - y0) * t, z0 + (z1 - z0) * s); W, H = z1 - z0, y1 - y0
            nu, nv = max(1, round(W * 2)), max(1, round(H * 2))
            for i in range(nu):
                for j in range(nv):
                    s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                    tu = min(15, int(u0 + (u1 - u0) * (s0 + s1) / 2)); tv = min(15, int(v0 + (v1 - v0) * (t0 + t1) / 2))
                    col = tex.getpixel((tu, tv))
                    if col[3] < 128: continue
                    pts = [proj(corner(s, t)) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
                    depth = sum(p[2] for p in pts) / 4 + (0.01 if face == 'up' else 0)
                    quads.append((depth, [(p[0], p[1]) for p in pts], shade(col, light[face])))
    img = Image.new('RGBA', (int(20 * scale), int(16 * scale)), (54, 50, 46, 255))
    dr = ImageDraw.Draw(img)
    for depth, pts, col in sorted(quads, key=lambda q: q[0]):
        dr.polygon([(x + img.width / 2, y + img.height * 0.68) for x, y in pts], fill=col)
    return img

def dish_texture(out_dir, item):
    """The dish's own texture (the first sheet for a dish from dishgen), or None."""
    ns, name = item.split(':'); d = out_dir / f'textures/block/dish/{ns}'
    return next((p for p in (d / f'{name}.png', d / f'{name}_0.png') if p.exists()), None)

def preview(dishes, out_dir, preview_dir):
    from PIL import ImageDraw
    preview_dir = Path(preview_dir); preview_dir.mkdir(parents=True, exist_ok=True)
    shared = {k: Image.open(out_dir / f'textures/block/{v}.png').convert('RGBA') for k, v in
              (('plate', 'plate_top'), ('plate_side', 'plate_side'), ('bowl', 'bowl'), ('cup', 'cup'))}
    items = [(i, s) for i, s in dishes.items() if dish_texture(out_dir, i)]
    cols = 12
    sheet = Image.new('RGBA', (cols * 72, ((len(items) + cols - 1) // cols) * 84), (40, 40, 40, 255))
    d = ImageDraw.Draw(sheet)
    for k, (item, shape) in enumerate(items):
        t = Image.open(dish_texture(out_dir, item)).resize((64, 64), Image.NEAREST)
        x, y = (k % cols) * 72, (k // cols) * 84
        sheet.paste(t, (x + 4, y + 2), t); d.text((x + 2, y + 68), item.split(':')[1][:11], fill='white')
    sheet.save(preview_dir / 'dishes.png')
    # 3D: every dish at 1 portion, and stackable shapes at 2-4 portions, on two sheets.
    def model_sheet(entries, name, scale=10):
        w, h = int(20 * scale), int(16 * scale) + 12
        im = Image.new('RGBA', (cols * w, ((len(entries) + cols - 1) // cols) * h), (30, 30, 30, 255)); dd = ImageDraw.Draw(im)
        for k, (item, shape, n) in enumerate(entries):
            if item in dishgen.RECIPES:
                els = dishgen.RECIPES[item](n); sheets, faces = engine.build(els)
                view = engine.render(els, sheets, faces, scale, size=(20, 16))
            else:
                tex = dict(shared, food=Image.open(dish_texture(out_dir, item)).convert('RGBA'))
                view = render({'elements': shape_elements(shape, n)}, tex, scale)
            im.paste(view, ((k % cols) * w, (k // cols) * h))
            dd.text(((k % cols) * w + 2, (k // cols) * h + h - 12), f'{item.split(":")[1][:22]} x{n}', fill='white')
        im.save(preview_dir / name)
    model_sheet([(i, s, 1) for i, s in items], 'dishes_3d.png')
    firsts = {}
    for i, s in items: firsts.setdefault(s, i)
    model_sheet([(i, s, n) for s, i in firsts.items() for n in range(1, max_portions(s) + 1)], 'shapes_3d.png', 14)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mods', required=True)
    ap.add_argument('--exclude', action='append', default=[], help='skip the mod jars whose file name matches this glob')
    ap.add_argument('--preview')
    args = ap.parse_args()
    dishes = load_dishes()
    skipped = generate(args.mods, dishes, exclude=args.exclude)
    print(f'{len(dishes) - len(skipped)} dishes generated, {len(skipped)} skipped' + (': ' + ', '.join(skipped) if skipped else ''))
    if args.preview: preview(dishes, OUT, args.preview)
