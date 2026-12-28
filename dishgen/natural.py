"""Layouts for stacking dishes: varied spots and headings drawn from a fixed seed per dish. The spots for n
portions are the first n of 4, so an added portion never moves the others. Footprints are the convex hull of a piece's
elements. Any heading in steps of 22.5 degrees: quarter turns through the coordinates (engine.turn), the rest as the
Java model's element rotation (-45..45)."""
import math, random, zlib
from .engine import moved, turn

HEADINGS = tuple(22.5 * k for k in range(-7, 9))
OVERHANG = 1.0                              # a piece may reach this far past the edge of its ware, never past the outline

def rect(x0, z0, x1, z1): return lambda x, z, m=0: x0 - m <= x <= x1 + m and z0 - m <= z <= z1 + m
def octagon(x0, z0, x1, z1, cut):
    cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 + (z1 - z0) / 2 - cut
    return lambda x, z, m=0: x0 - m <= x <= x1 + m and z0 - m <= z <= z1 + m and abs(x - cx) + abs(z - cz) <= r + m

BOARD = rect(3, 3.5, 13, 12.5)              # bread board, skyroot board
TRAY = rect(3.25, 3.75, 12.75, 12.25)       # brass tray, inside its rim
SLATE = rect(2.5, 4.5, 13.5, 11.5)
PLATE = octagon(2.5, 2.5, 13.5, 13.5, 2)    # round plates: the floor and the inner half of the rim
LOG = octagon(2.5, 2.5, 13.5, 13.5, 2)      # Meadow's fir disc
OUTLINE = rect(1.25, 1.25, 14.75, 14.75)    # the stacking shapes' outline (1..15), less a hair

def hull(els): return hull_of([(x, z) for e in els for x in (e['from'][0], e['to'][0]) for z in (e['from'][2], e['to'][2])])

def hull_of(points):
    pts = sorted(set(points))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]

def turned(poly, x, z, rot):
    """The footprint turned by rot about its centre and set at (x, z), in the sense of engine.render and Java models."""
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    return [(x + px * c + pz * s, z - px * s + pz * c) for px, pz in poly]

def overlap(p, q, gap=0.25):
    """Convex polygons closer than gap (separating axis test)."""
    for poly in (p, q):
        for i in range(len(poly)):
            (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % len(poly)]
            nx, nz = z1 - z0, x0 - x1; L = math.hypot(nx, nz) or 1
            a = [(x * nx + z * nz) / L for x, z in p]; b = [(x * nx + z * nz) / L for x, z in q]
            if max(a) + gap <= min(b) or max(b) + gap <= min(a): return False
    return True

def inside(pt, poly):
    s = [(b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1])]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)

def snap(a): return min(HEADINGS, key=lambda v: abs(((v - a + 180) % 360) - 180))

def scaled(els, k):
    """The piece k times its size about its centre (a whole dish's pieces share one size)."""
    if k == 1: return els
    out = []
    for e in els:
        n = {**e, 'from': [c * k for c in e['from']], 'to': [c * k for c in e['to']]}
        if 'rotation' in e: n['rotation'] = {**e['rotation'], 'origin': [c * k for c in e['rotation']['origin']]}
        out.append(n)
    return out

def _put(rng, poly, h, area, out, k, pile, tries, near, rest=None, top=None):
    """One more piece: the best of `tries` candidate spots that fit, flat if it can, else resting on the pieces below."""
    best = None
    for t in range(tries):
        x, z, rot = near(rng)
        fp = turned(poly, x, z, rot)
        if not all(area(*p, OVERHANG) and OUTLINE(*p) for p in fp): continue
        under = [s for s in out if s[1] == 0 and overlap(fp, s[4], 0)]
        if k < pile and not under: y = 0
        elif under and inside((x, z), hull_of([p for s in under for p in s[4]])) and (top is None or (rest or h) + h <= top):
            y = rest or h                        # resting on them, not tipping off, under the outline
        else: continue
        if any(overlap(fp, s[4]) for s in out if s[1] == y): continue
        cx, cz = (sum(s[0] for s in out) / len(out), sum(s[2] for s in out) / len(out)) if out else (x, z)
        score = (y > 0) * 100 + math.hypot(x - cx, z - cz) + rng.uniform(0, 1.5) + 0.8 * (rot % 90 == 0)   # square headings line up in a grid
        if best is None or score < best[0]: best = (score, (x, y, z, rot, fp))
    return best and best[1]

def by_hand(rng, out, size):
    """A candidate spot: the first off the middle, then mostly beside a piece already down, sometimes on it."""
    rot = rng.choice(HEADINGS); u = rng.random()
    if not out:                                  # off the middle, leaving room for the others
        d, a = size * rng.uniform(0.5, 1.2), rng.uniform(0, 2 * math.pi)
        return 8 + d * math.cos(a), 8 + d * math.sin(a), rot
    if u < 0.25: return rng.uniform(3, 13), rng.uniform(3, 13), rot
    s = rng.choice(out)
    d = size * (rng.uniform(1.3, 2.1) if u < 0.8 else rng.uniform(0, 0.8)); a = rng.uniform(0, 2 * math.pi)
    return s[0] + d * math.cos(a), s[2] + d * math.sin(a), rot

_cache = {}

def spots(seed, els, area, arc=False, pile=4, rest=None, top=None, n=4, tries=200, draws=40):
    """(k, [(x, y, z, heading)] * n), the same for a given seed; k is the pieces' size (1 unless they cannot fit).
    arc: slices on an arc of circle, tips toward its centre, each turned a little at random, filled from the middle.
    Otherwise the best of `draws` seeded layouts (compact, centred on the block), the most central piece first. From
    index `pile` on, or when nothing fits flat, a piece rests on the ones below it, at `rest` (default: on top of them),
    if it stays under `top` (the outline height above the ware)."""
    if seed in _cache: return _cache[seed]
    rng = random.Random(zlib.crc32(seed.encode()))
    out = None
    for k, draws in ((1, draws), (1, 4 * draws), (0.9, 4 * draws), (0.8, 4 * draws)):     # more draws before a smaller piece
        poly = hull(scaled(els, k)); h = max(e['to'][1] for e in els) * k
        size = max(math.hypot(x, z) for x, z in poly)
        if arc:
            for step, R, cz in ((st, R, cz) for st in (72, 80, 90) for R in (3, 3.5, 4, 4.5, 5) for cz in (8, 9, 7, 10)):   # the tightest arc that fits
                out = []
                for i, th0 in enumerate((-step / 2, step / 2, -1.5 * step, 1.5 * step)):
                    def near(rng, th0=th0):
                        th = math.radians(th0 + rng.uniform(-5, 5)); r = R + rng.uniform(-0.3, 0.3)
                        return 8 + r * math.sin(th), cz - r * math.cos(th), snap(-math.degrees(th) + rng.uniform(-16, 16))
                    s = _put(rng, poly, h, area, out, i, 4, tries, near)
                    if s is None or s[1]: break
                    out.append(s)
                if len(out) == n: break
        else:
            best = None
            for d in range(draws):
                out = []
                for i in range(n):
                    s = _put(rng, poly, h, area, out, i, pile, tries, lambda rng, out=out: by_hand(rng, out, size), rest, top)
                    if s is None: break
                    out.append(s)
                if len(out) < n: continue
                cx, cz = sum(s[0] for s in out) / n, sum(s[2] for s in out) / n
                lead = min(math.hypot(s[0] - 8, s[2] - 8) for s in out if not s[1])     # the piece that stands alone as 1 portion
                score = sum(s[1] > 0 for s in out[:pile]) * 100 + math.hypot(cx - 8, cz - 8) + 0.3 * sum(math.hypot(s[0] - cx, s[2] - cz) for s in out) / n + 0.5 * lead
                if best is None or score < best[0]: best = (score, out)
            out = best and sorted(best[1], key=lambda s: (s[1], math.hypot(s[0] - 8, s[2] - 8)))    # flat first, the most central leading
        if out and len(out) == n: break
    if not out or len(out) < n: raise ValueError(f'{seed}: no room for {n} pieces')
    _cache[seed] = (k, [s[:4] for s in out])
    return _cache[seed]

def lay(piece, seed, area, y0, n, **kw):
    """The first n of the dish's 4 spots, each a fresh copy of the piece, turned to its heading."""
    k, sp = spots(seed, piece(), area, **kw)
    els = []
    for x, y, z, hd in sp[:n]:
        q = round(hd / 90); r = hd - 90 * q
        els += moved(turn(scaled(piece(), k), q), x, y0 + y, z, rot=r or None)   # r = 0 keeps the piece's own rotations
    return els
