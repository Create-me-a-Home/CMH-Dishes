"""Model engine for the hand-designed dishes: elements with per-face painters, a 16x16 texture packer, Minecraft model
JSON, and an orthographic three-quarter renderer for previews (painter's algorithm per texel)."""
import colorsys, json, math
from PIL import Image, ImageDraw

# ------------------------------------------------------------------ colours
def C(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def hsv(c): return colorsys.rgb_to_hsv(*(v / 255 for v in c[:3]))
def rgb(h, s, v): return tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h % 1, max(0, min(1, s)), max(0, min(1, v)))) + (255,)
def sh(c, f):
    h, s, v = hsv(c); return rgb(h, s, v * f)
def lit(c, f=1.2, desat=0.9):
    h, s, v = hsv(c); return rgb(h, s * desat, min(1, v * f))
def mix(a, b, t): return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)

# ------------------------------------------------------------------ painters: f(w, h) -> Image (w x h, RGBA)
def img(w, h, c=(0, 0, 0, 0)): return Image.new('RGBA', (max(1, math.ceil(w)), max(1, math.ceil(h))), c)

def vgrad(c, top=1.06, bot=0.88):
    def f(w, h):
        im = img(w, h); H = im.height
        for y in range(H):
            t = y / (H - 1) if H > 1 else 0
            for x in range(im.width): im.putpixel((x, y), sh(c, top + (bot - top) * t))
        return im
    return f

def dgrad(c, a=1.08, b=0.92):
    """Top face: light at the north-west corner, darker to the south-east."""
    def f(w, h):
        im = img(w, h); W, H = im.size
        for y in range(H):
            for x in range(W):
                t = (x / max(1, W - 1) + y / max(1, H - 1)) / 2
                im.putpixel((x, y), sh(c, a + (b - a) * t))
        return im
    return f

def flat(c):
    return lambda w, h: img(w, h, c)

def layer(base, *ops):
    """Run a base painter, then ops(im) in order."""
    def f(w, h):
        im = base(w, h)
        for op in ops: op(im)
        return im
    return f

def edge(c, sides='n'):
    def op(im):
        W, H = im.size
        for s in sides:
            pts = {'n': [(x, 0) for x in range(W)], 's': [(x, H - 1) for x in range(W)],
                   'w': [(0, y) for y in range(H)], 'e': [(W - 1, y) for y in range(H)]}[s]
            for p in pts: im.putpixel(p, c)
    return op

def ring(c, inset=0):
    """Outline at the given inset (a line round a rim top)."""
    def op(im):
        W, H = im.size
        for x in range(inset, W - inset):
            im.putpixel((x, inset), c); im.putpixel((x, H - 1 - inset), c)
        for y in range(inset, H - inset):
            im.putpixel((inset, y), c); im.putpixel((W - 1 - inset, y), c)
    return op

def dots(c, pts):
    def op(im):
        for x, y in pts:
            if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), c)
    return op

def stripes_v(c, period=2, phase=0):
    def op(im):
        for x in range(im.width):
            if (x + phase) % period == 0:
                for y in range(im.height): im.putpixel((x, y), mix(im.getpixel((x, y)), c, 0.7))
    return op

def bottom_shade(f=0.8):
    def op(im):
        for x in range(im.width):
            y = im.height - 1; im.putpixel((x, y), sh(im.getpixel((x, y)), f))
    return op

class Sub:
    """A face that shows part of a bigger painting: painter(W, H) is painted once, the face takes the w x h window at
    (ox, oy). Lets several boxes share one continuous top (discs, domes)."""
    def __init__(self, painter, size, offset): self.painter, self.size, self.offset = painter, size, offset

def subs(painter, x0, z0, x1, z1):
    """Factory: up-face Sub for a box whose top spans (bx0, bz0)-(bx1, bz1) inside the region (x0, z0)-(x1, z1)."""
    W, H = x1 - x0, z1 - z0
    return lambda bx0, bz0: Sub(painter, (W, H), (bx0 - x0, bz0 - z0))

class Anim:
    """A face that changes with time: frame(w, h, i) paints frame i of n. Minecraft shows each frame for `frametime`
    ticks and, with interpolate, blends it into the next one. Faces with the same timing share animated sheets."""
    def __init__(self, frame, n=8, frametime=10, interpolate=True):
        self.frame, self.n, self.frametime, self.interpolate = frame, n, frametime, interpolate

def at_tick(sheet, tick):
    """The sheet as Minecraft shows it at a game tick; a static sheet is returned as is."""
    if not isinstance(sheet, dict): return sheet
    fr, ft = sheet['frames'], sheet['frametime']
    i = (tick // ft) % len(fr)
    if not sheet['interpolate'] or tick % ft == 0: return fr[i]
    return Image.blend(fr[i], fr[(i + 1) % len(fr)], (tick % ft) / ft)

# ------------------------------------------------------------------ elements
FACES = ('up', 'down', 'north', 'south', 'east', 'west')

def el(f, t, up=None, side=None, rot=None, **faces):
    """Cuboid from f to t. up/side: painters for the top and the four sides; faces=painter overrides (None drops it).
    rot = (angle, origin) about the y axis, or (angle, origin, axis) with axis 'x', 'y' or 'z'."""
    fs = {}
    if up: fs['up'] = up
    if side:
        for k in ('north', 'south', 'east', 'west'): fs[k] = side
    for k, v in faces.items():
        if v is None: fs.pop(k, None)
        else: fs[k] = v
    e = {'from': list(f), 'to': list(t), 'faces': fs}
    if rot and rot[0]: e['rotation'] = {'angle': rot[0], 'axis': rot[2] if len(rot) > 2 else 'y', 'origin': list(rot[1])}   # a 0° rotation is dropped
    return e

def moved(els, dx, dy, dz, rot=None):
    """Copy elements moved by (dx, dy, dz); rot = angle about the copy's own centre (dx, *, dz) if given."""
    out = []
    for e in els:
        n = {'from': [e['from'][0] + dx, e['from'][1] + dy, e['from'][2] + dz],
             'to': [e['to'][0] + dx, e['to'][1] + dy, e['to'][2] + dz], 'faces': dict(e['faces'])}
        if 'rotation' in e:
            o = e['rotation']['origin']
            n['rotation'] = {**e['rotation'], 'origin': [o[0] + dx, o[1] + dy, o[2] + dz]}
        if 'uvrot' in e: n['uvrot'] = e['uvrot']
        if rot:                                   # rot = 0 or None keeps the elements' own rotations
            n['rotation'] = {'angle': rot, 'axis': 'y', 'origin': [dx, 0, dz]}
        out.append(n)
    return out

SIDE_TURN = {'north': 'west', 'east': 'north', 'south': 'east', 'west': 'south'}

def turn(els, q):
    """q quarter turns about the piece's centre (0, *, 0), in the sense of a y rotation of +90 each: through the
    coordinates and face rotations, where an element rotation stops at 45 degrees."""
    for _ in range(q % 4):
        out = []
        for e in els:
            (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
            n = {'from': [z0, y0, -x1], 'to': [z1, y1, -x0], 'faces': {SIDE_TURN.get(k, k): v for k, v in e['faces'].items()}}
            uv = {SIDE_TURN.get(k, k): d for k, d in e.get('uvrot', {}).items()}
            for k, d in (('up', 270), ('down', 90)):
                if k in n['faces']: uv[k] = (uv.get(k, 0) + d) % 360
            n['uvrot'] = uv
            if 'rotation' in e:
                r = e['rotation']; assert r['axis'] == 'y', 'turn() handles y rotations only'
                o = r['origin']; n['rotation'] = {**r, 'origin': [o[2], o[1], -o[0]]}
            out.append(n)
        els = out
    return els

def face_size(e, face):
    (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
    return {'up': (x1 - x0, z1 - z0), 'down': (x1 - x0, z1 - z0), 'north': (x1 - x0, y1 - y0), 'south': (x1 - x0, y1 - y0),
            'east': (z1 - z0, y1 - y0), 'west': (z1 - z0, y1 - y0)}[face]

# ------------------------------------------------------------------ atlas
def _pack(shelves, w, h):
    """Shelf packing in 16x16 sheets: (sheet index, x, y), adding a sheet when none has room."""
    for si, sh_list in enumerate(shelves):
        for sh_ in sh_list:
            if sh_['h'] >= h and sh_['x'] + w <= 16:
                pos = (si, sh_['x'], sh_['y']); sh_['x'] += w; return pos
        used = sum(s['h'] for s in sh_list)
        if used + h <= 16 and w <= 16:
            sh_list.append({'y': used, 'h': h, 'x': w}); return (si, 0, used)
    shelves.append([{'y': 0, 'h': h, 'x': w}]); return (len(shelves) - 1, 0, 0)

def build(els):
    """Paints every face, packs them into 16x16 sheets (identical paintings share a region). Returns (sheets, faces):
    faces[i][face] = (sheet index, [u0, v0, u1, v1]). Animated faces (Anim) go on animated sheets after the static
    ones: {'frames': [16x16 images], 'frametime': ticks, 'interpolate': bool}."""
    sheets, shelves, seen, out, painted, anim = [], [], {}, [], {}, []
    def place(pim):
        key = (pim.size, pim.tobytes())
        if key in seen: return seen[key]
        w, h = pim.size
        for si, sheet in enumerate(sheets):
            for sh_ in shelves[si]:
                if sh_['h'] >= h and sh_['x'] + w <= 16:
                    pos = (si, sh_['x'], sh_['y']); sh_['x'] += w; break
            else:
                used = sum(s['h'] for s in shelves[si])
                if used + h <= 16 and w <= 16:
                    shelves[si].append({'y': used, 'h': h, 'x': w}); pos = (si, 0, used)
                else: continue
            break
        else:
            sheets.append(Image.new('RGBA', (16, 16), (0, 0, 0, 0))); shelves.append([{'y': 0, 'h': h, 'x': w}])
            pos = (len(sheets) - 1, 0, 0)
        sheets[pos[0]].paste(pim, (pos[1], pos[2]))
        seen[key] = pos
        return pos
    for e in els:
        fm = {}
        for face, painter in e['faces'].items():
            w, h = face_size(e, face)
            if e.get('uvrot', {}).get(face, 0) % 180: w, h = h, w          # a quarter-turned face is painted unturned
            if isinstance(painter, Anim):
                anim.append((len(out), face, painter, w, h)); continue
            if isinstance(painter, Sub):
                key = (id(painter.painter), painter.size)
                if key not in painted: painted[key] = painter.painter(*painter.size)
                si, x, y = place(painted[key]); ox, oy = painter.offset
                fm[face] = (si, [x + ox, y + oy, x + ox + w, y + oy + h])
                continue
            pim = painter(w, h)
            si, x, y = place(pim)
            fm[face] = (si, [x, y, x + w, y + h])
        out.append(fm)
    groups = {}
    for i, face, p, w, h in anim:
        groups.setdefault((p.n, p.frametime, p.interpolate), []).append((i, face, p, w, h))
    for (n, ft, ip), group in groups.items():
        a_shelves, a_sheets, a_seen = [], [], {}
        for i, face, p, w, h in group:
            if (id(p), w, h) in a_seen:                                    # the same painter at the same size paints the same frames
                out[i][face] = a_seen[id(p), w, h]; continue
            frames = [p.frame(w, h, k) for k in range(n)]
            si, x, y = _pack(a_shelves, *frames[0].size)
            while len(a_sheets) <= si:
                a_sheets.append({'frames': [Image.new('RGBA', (16, 16), (0, 0, 0, 0)) for _ in range(n)], 'frametime': ft, 'interpolate': ip})
            for k, f in enumerate(frames): a_sheets[si]['frames'][k].paste(f, (x, y))
            out[i][face] = a_seen[id(p), w, h] = (len(sheets) + si, [x, y, x + w, y + h])
        sheets += a_sheets
    return sheets, out

def model_json(els, faces, tex_prefix):
    elements = []
    for e, fm in zip(els, faces):
        r4 = lambda vs: [round(v, 4) for v in vs]                     # drops float noise from the layout arithmetic
        j = {'from': r4(e['from']), 'to': r4(e['to']), 'faces': {f: {'uv': [round(v, 3) for v in uv], 'texture': f'#t{si}'} for f, (si, uv) in fm.items()}}
        for f, deg in e.get('uvrot', {}).items():
            if deg and f in j['faces']: j['faces'][f]['rotation'] = deg
        if 'rotation' in e: j['rotation'] = {**e['rotation'], 'origin': r4(e['rotation']['origin'])}
        elements.append(j)
    n = 1 + max((si for fm in faces for si, _ in fm.values()), default=0)
    tex = {f't{i}': f'{tex_prefix}_{i}' for i in range(n)}
    tex['particle'] = f'{tex_prefix}_0'
    return {'parent': 'block/block', 'render_type': 'cutout', 'textures': tex, 'elements': elements}

# ------------------------------------------------------------------ render
LIGHT = {'up': 1.0, 'down': 0.5, 'north': 0.8, 'south': 0.8, 'east': 0.6, 'west': 0.6}
NORMAL = {'up': (0, 1, 0), 'down': (0, -1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}

def render(els, sheets, faces, scale=14, yaw=-35, pitch=32, bg=(54, 50, 46, 255), size=(20, 15), tick=0, sprites=()):
    """Animated sheets are shown as at game tick `tick`. sprites: particles as Minecraft draws them, camera-facing squares
    (x, y, z, half size, RGBA image, alpha) in model units, depth-sorted with the faces and blended over them."""
    cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def proj(p):
        x, y, z = p[0] - 8, p[1], p[2] - 8
        x, z = x * cy - z * sy, x * sy + z * cy
        return (x * scale, -(y * cp - z * sp) * scale, y * sp + z * cp)
    quads = []
    for e, fm in zip(els, faces):
        (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
        r = e.get('rotation')
        if r:
            a = math.radians(r['angle']); ca, sa = math.cos(a), math.sin(a); o = r['origin']
            i, j = {'y': (0, 2), 'x': (2, 1), 'z': (1, 0)}[r['axis']]  # rotate the (i, j) plane
            def rotp(p, i=i, j=j, ca=ca, sa=sa, o=o):
                q = list(p); di, dj = p[i] - o[i], p[j] - o[j]
                q[i] = o[i] + di * ca + dj * sa; q[j] = o[j] - di * sa + dj * ca; return tuple(q)
            def rotn(n, i=i, j=j, ca=ca, sa=sa):
                q = list(n); q[i] = n[i] * ca + n[j] * sa; q[j] = -n[i] * sa + n[j] * ca; return tuple(q)
        else:
            rotp = rotn = lambda p: p
        for face, (si, (u0, v0, u1, v1)) in fm.items():
            n = rotn(NORMAL[face])
            if proj((8 + n[0], n[1], 8 + n[2]))[2] - proj((8, 0, 8))[2] < -1e-6: continue
            tex = at_tick(sheets[si], tick)
            if face == 'up': corner = lambda s, t: (x0 + (x1 - x0) * s, y1, z0 + (z1 - z0) * t); W, H = x1 - x0, z1 - z0
            elif face == 'down': corner = lambda s, t: (x0 + (x1 - x0) * s, y0, z1 - (z1 - z0) * t); W, H = x1 - x0, z1 - z0
            elif face == 'south': corner = lambda s, t: (x0 + (x1 - x0) * s, y1 - (y1 - y0) * t, z1); W, H = x1 - x0, y1 - y0
            elif face == 'north': corner = lambda s, t: (x1 - (x1 - x0) * s, y1 - (y1 - y0) * t, z0); W, H = x1 - x0, y1 - y0
            elif face == 'east': corner = lambda s, t: (x1, y1 - (y1 - y0) * t, z1 - (z1 - z0) * s); W, H = z1 - z0, y1 - y0
            else: corner = lambda s, t: (x0, y1 - (y1 - y0) * t, z0 + (z1 - z0) * s); W, H = z1 - z0, y1 - y0
            nu, nv = max(1, round(W * 2)), max(1, round(H * 2))
            for i in range(nu):
                for j in range(nv):
                    s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                    a, b = (s0 + s1) / 2, (t0 + t1) / 2
                    a, b = {0: (a, b), 90: (b, 1 - a), 180: (1 - a, 1 - b), 270: (1 - b, a)}[e.get('uvrot', {}).get(face, 0)]
                    tu = min(15, int(u0 + (u1 - u0) * a)); tv = min(15, int(v0 + (v1 - v0) * b))
                    col = tex.getpixel((tu, tv))
                    if col[3] < 26: continue                                 # Minecraft's cutout keeps alpha >= 0.1
                    pts = [proj(rotp(corner(s, t))) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
                    depth = sum(p[2] for p in pts) / 4 + (0.02 if face == 'up' else 0)
                    quads.append((depth, [(p[0], p[1]) for p in pts], sh(col, LIGHT[face])[:3] + (255,)))
    for x, y, z, half, spr, alpha in sprites:
        cx, cy_, depth = proj((x, y, z)); px = 2 * half * scale / spr.width
        for j in range(spr.height):
            for i in range(spr.width):
                c = spr.getpixel((i, j)); a = round(c[3] * alpha)
                if a < 3: continue
                l, t = cx - half * scale + i * px, cy_ - half * scale + j * px
                quads.append((depth + 0.01, [(l, t), (l + px, t), (l + px, t + px), (l, t + px)], c[:3] + (a,)))
    im = Image.new('RGBA', (int(size[0] * scale), int(size[1] * scale)), bg)
    d = ImageDraw.Draw(im)
    for depth, pts, col in sorted(quads, key=lambda q: q[0]):
        pts = [(x + im.width / 2, y + im.height * 0.7) for x, y in pts]
        if col[3] == 255: d.polygon(pts, fill=col); continue
        x0, y0 = int(min(p[0] for p in pts)), int(min(p[1] for p in pts))
        x1, y1 = int(math.ceil(max(p[0] for p in pts))), int(math.ceil(max(p[1] for p in pts)))
        if x1 <= x0 or y1 <= y0 or x1 <= 0 or y1 <= 0 or x0 >= im.width or y0 >= im.height: continue
        part = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
        ImageDraw.Draw(part).polygon([(x - x0, y - y0) for x, y in pts], fill=col)
        if x0 < 0 or y0 < 0: part = part.crop((max(0, -x0), max(0, -y0), part.width, part.height)); x0, y0 = max(0, x0), max(0, y0)
        im.alpha_composite(part, (x0, y0))
    return im
