"""Parts for the hand-designed dishes: ware, round shapes with continuous tops, food parts, texture patterns, and
colours read from each dish's item icon."""
import math
from collections import Counter
from .engine import *

# ------------------------------------------------------------------ icon colours
_icons, _lookup, _shapes = {}, [lambda item: None], {}

def configure(lookup, shapes):
    """lookup(item) -> the item icon (PIL image) or None; None makes every colour fall back to its hint.
    shapes: {item: shape} from dishes.json, for the height a stack must stay under."""
    _icons.clear(); _lookup[0] = lookup; _shapes.clear(); _shapes.update(shapes)

TOPS = {**{k: 6 for k in ('plate_pasta', 'sandwich', 'whole_pie', 'bowl_chunky', 'cup')}, **{k: 7 for k in ('whole_roast', 'cake_slice', 'cupcake', 'cookies')}}
def outline_top(item):
    """Height a stack of the item must stay under: 4 for soup bowls, else 5, 6 or 7 (at or under Shape.java's outlines)."""
    shape = _shapes[item]
    return 4 if shape == 'bowl_soup' else TOPS.get(shape, 5)

def icon(item):
    if item not in _icons:
        im = _lookup[0](item)
        if im is not None and im.height > im.width: im = im.crop((0, 0, im.width, im.width))   # animated strip
        _icons[item] = im
    return _icons[item]

class Pal:
    """Colours of an icon. P('#hex') returns the icon colour nearest to the hint, or the hint itself when the icon has
    nothing close (then the colour is ours, chosen for the dish)."""
    def __init__(self, item, limit=70):
        im = icon(item); self.limit = limit; self.clusters = []
        if im is not None:
            px = [p for p in im.get_flattened_data() if p[3] > 200]
            q = Counter((p[0] // 16, p[1] // 16, p[2] // 16) for p in px)
            for k, n in q.most_common():
                if n >= 2:
                    sel = [p for p in px if (p[0] // 16, p[1] // 16, p[2] // 16) == k]
                    self.clusters.append(tuple(sum(p[i] for p in sel) // len(sel) for i in range(3)) + (255,))
    def __call__(self, hint, limit=None):
        c = C(hint) if isinstance(hint, str) else hint
        best = min(self.clusters, key=lambda k: sum((k[i] - c[i]) ** 2 for i in range(3)), default=None)
        if best is None or math.dist(best[:3], c[:3]) > (limit or self.limit): return c
        return best

# ------------------------------------------------------------------ patterns (painter ops)
def dual(factory):
    """Pattern usable as a layer op (im) or as a whole painter (w, h) on a blank image."""
    def make(*a, **k):
        op = factory(*a, **k)
        def f(*args):
            if len(args) == 1: return op(args[0])
            im = img(*args); op(im); return im
        return f
    return make

@dual
def speckle(cols, pts):
    """Hand-placed pixels; pts as (x, y) or (x, y, colour index)."""
    def op(im):
        for p in pts:
            x, y = p[0], p[1]; c = cols[p[2]] if len(p) > 2 else cols[0]
            if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), c)
    return op

@dual
def scatter(cols, every=5, seed=1):
    """Deterministic sparse pixels (grains, flecks, crumbs): roughly one in `every`."""
    def op(im):
        for y in range(im.height):
            for x in range(im.width):
                h = (x * 73 + y * 151 + seed * 37) % (every * 7)
                if h < 7 and h % 7 == 0: im.putpixel((x, y), cols[(x + y + seed) % len(cols)])
    return op

@dual
def grill(c, period=3, phase=0):
    def op(im):
        for y in range(im.height):
            for x in range(im.width):
                if (x + y + phase) % period == 0: im.putpixel((x, y), c)
    return op

@dual
def hatch(c, period=3):
    def op(im):
        for y in range(im.height):
            for x in range(im.width):
                if (x + y) % period == 0 or (x - y) % period == 0: im.putpixel((x, y), c)
    return op

@dual
def strands(c, light, dark):
    """Pasta: wavy alternating strands."""
    def op(im):
        for y in range(im.height):
            for x in range(im.width):
                k = (x + (y // 2) + (y % 2) * (x % 3 == 0)) % 3
                im.putpixel((x, y), light if k == 0 else c if k == 1 else dark)
    return op

@dual
def rows(cols):
    """Horizontal layers (a cut face): cols from top row down, last colour repeated."""
    def op(im):
        for y in range(im.height):
            for x in range(im.width): im.putpixel((x, y), cols[min(y, len(cols) - 1)])
    return op

@dual
def ringfill(outer, inner, width=1):
    """Slice top: an outer band (crust, bark, skin) round an inner colour."""
    def op(im):
        W, H = im.size
        for y in range(H):
            for x in range(W):
                im.putpixel((x, y), outer if min(x, y, W - 1 - x, H - 1 - y) < width else inner)
    return op

# ------------------------------------------------------------------ round shapes
def disc(cx, cz, w, d, y0, y1, up, side, cut=1, rot=None):
    """Rounded slab (octagon): 3 boxes sharing one continuous top painting."""
    x0, z0, x1, z1 = cx - w / 2, cz - d / 2, cx + w / 2, cz + d / 2
    top = subs(up, x0, z0, x1, z1)
    r = (rot, (cx, y0, cz)) if isinstance(rot, (int, float)) and rot else rot or None
    els = [el((x0, y0, z0 + cut), (x1, y1, z1 - cut), up=top(x0, z0 + cut), side=side, rot=r)]
    if cut:
        els += [el((x0 + cut, y0, z0), (x1 - cut, y1, z0 + cut), up=top(x0 + cut, z0), side=side, rot=r),
                el((x0 + cut, y0, z1 - cut), (x1 - cut, y1, z1), up=top(x0 + cut, z1 - cut), side=side, rot=r)]
    return els

def dome(cx, cz, w, d, h, up, side, tiers=3, y0=0, step=1.0, rot=None):
    """Stepped dome: tiers shrink by `step` px on each side and share heights evenly."""
    els, th = [], h / tiers
    for t in range(tiers):
        ww, dd = w - 2 * step * t, d - 2 * step * t
        if ww <= 0 or dd <= 0: break
        cut = 1 if min(ww, dd) >= 4 else 0.5 if min(ww, dd) >= 2 else 0
        els += disc(cx, cz, ww, dd, y0 + th * t, y0 + th * (t + 1), up, side, cut, rot=rot)
    return els

def leaf(x, z, w, d, y, col, rot=0, vein=None, thick=0.25, axis='y'):
    vein = vein or lit(col, 1.25)
    def up(W, H):
        im = dgrad(col, 1.06, 0.92)(W, H)
        for xx in range(im.width): im.putpixel((xx, im.height // 2), vein)
        return im
    return [el((x, y, z), (x + w, y + thick, z + d), up=up, side=flat(sh(col, 0.8)), rot=(rot, (x + w / 2, y, z + d / 2), axis) if rot else None)]

def chunk(x, y, z, w, h, d, col, rot=0, top=None, side=None, axis='y'):
    top = top or layer(dgrad(col, 1.12, 0.94), edge(lit(col, 1.18), 'n'))
    side = side or vgrad(col, 1.0, 0.78)
    return [el((x, y, z), (x + w, y + h, z + d), up=top, side=side, rot=(rot, (x + w / 2, y, z + d / 2), axis) if rot else None)]

def pool(x0, z0, x1, z1, y, col, up=None, h=0.25):
    """A thin flat layer (sauce, juice, broth seen from above): top only."""
    return [el((x0, y, z0), (x1, y + h, z1), up=up or layer(dgrad(col, 1.08, 0.94), speckle([lit(col, 1.3)], [(1, 1)])),
               side=flat(sh(col, 0.85)))]

# ------------------------------------------------------------------ ware
def porcelain_plate(c):
    """Round porcelain plate, 12 px, rim 0.5 px high with a coloured line. Food sits at y = 1."""
    well = layer(dgrad(c['top'], 1.04, 0.97), edge(c['shadow'], 'nw'))
    rim_top = layer(flat(c['rim']), edge(lit(c['rim'], 1.25), 'n'))
    s = layer(vgrad(c['side'], 1.0, 0.86), edge(c['rim'], 'n'))
    els = [el((3, 0, 3), (13, 1, 13), up=well, side=s)]
    els += [el((4, 0, 2), (12, 1.5, 3), up=rim_top, side=s), el((4, 0, 13), (12, 1.5, 14), up=rim_top, side=s),
            el((2, 0, 4), (3, 1.5, 12), up=rim_top, side=s), el((13, 0, 4), (14, 1.5, 12), up=rim_top, side=s)]
    els += [el((x, 0, z), (x + 1, 1.5, z + 1), up=rim_top, side=s) for x, z in ((3, 3), (12, 3), (3, 12), (12, 12))]
    return els

def porcelain_bowl(c, top_y=4):
    """Deep porcelain bowl. Contents from y = 1.5; rim at top_y."""
    wall_out = layer(vgrad(c['side'], 1.0, 0.84), edge(c['rim'], 'n'))
    wall_in = vgrad(c['top'], 0.86, 1.0)
    rim_top = layer(flat(c['rim']), edge(lit(c['rim'], 1.2), 'n'))
    els = [el((5, 0, 5), (11, 0.5, 11), side=vgrad(c['shadow'], 0.95, 0.8)), el((4, 0.5, 4), (12, 1.5, 12), side=vgrad(c['side'], 0.92, 0.8))]
    els += [el((4, 1.5, 3), (12, top_y, 4), up=rim_top, north=wall_out, south=wall_in, east=wall_out, west=wall_out),
            el((4, 1.5, 12), (12, top_y, 13), up=rim_top, south=wall_out, north=wall_in, east=wall_out, west=wall_out),
            el((3, 1.5, 4), (4, top_y, 12), up=rim_top, west=wall_out, east=wall_in, north=wall_out, south=wall_out),
            el((12, 1.5, 4), (13, top_y, 12), up=rim_top, east=wall_out, west=wall_in, north=wall_out, south=wall_out)]
    return els

PORCELAIN = dict(top=C('#f4f4f2'), side=C('#e6e7e8'), rim=C('#8b9caa'), shadow=C('#cfd2d6'))

def wood_platter(c):
    """Wooden carving platter, oval, with a raised edge. Food sits at y = 1."""
    def floor_p(w, h):
        im = dgrad(c['floor'], 1.05, 0.95)(w, h)
        for y in range(im.height):
            if y % 3 == 1:
                for x in range(im.width):
                    if (x + y) % 5: im.putpixel((x, y), mix(im.getpixel((x, y)), c['grain'], 0.45))
        return im
    rim_top = layer(flat(c['rim']), edge(lit(c['rim'], 1.2), 'n'))
    s = vgrad(sh(c['rim'], 0.85), 1.0, 0.8)
    els = [el((3, 0, 3.5), (13, 1, 12.5), up=floor_p, side=s)]
    els += [el((3, 0, 2.5), (13, 1.5, 3.5), up=rim_top, side=s), el((3, 0, 12.5), (13, 1.5, 13.5), up=rim_top, side=s),
            el((2, 0, 3.5), (3, 1.5, 12.5), up=rim_top, side=s), el((13, 0, 3.5), (14, 1.5, 12.5), up=rim_top, side=s)]
    return els

