"""Assert-based checks for gen_dishes.py and dishgen/ (no pytest). Run: <venv python> -I test_gen_dishes.py"""
import json, math, re, sys, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from PIL import Image
from gen_dishes import SHAPES, OUT, max_portions, shape_elements, model_id, palette, generate, index_jars, load_dishes
from dishgen import RECIPES, effects, natural, parts
from dishgen.engine import Anim, at_tick, build, model_json, turn

def java_outlines():
    """(x0, y0, z0, x1, y1, z1) in pixels per shape, read from Shape.outline()."""
    src = (ROOT / 'src/main/java/dev/cmh/dishes/Shape.java').read_text(encoding='utf-8')
    boxes = {}
    for cases, nums in re.findall(r'(case [A-Z_, ]+|default) -> Block\.createCuboidShape\(([^)]*)\)', src[src.index('outline()'):]):
        box = tuple(float(v) for v in nums.split(','))
        for name in (['default'] if cases == 'default' else [c.strip().lower() for c in cases[5:].split(',')]): boxes[name] = box
    return {s: boxes.get(s, boxes['default']) for s in SHAPES}

OUTLINES = java_outlines()
ANGLES = {-45, -22.5, 22.5, 45}

def corners(e):
    """The element's 8 corners after its rotation (Minecraft's sense, as engine.render draws it)."""
    pts = [(x, y, z) for x in (e['from'][0], e['to'][0]) for y in (e['from'][1], e['to'][1]) for z in (e['from'][2], e['to'][2])]
    r = e.get('rotation')
    if not r: return pts
    a = math.radians(r['angle']); ca, sa = math.cos(a), math.sin(a); o = r['origin']
    i, j = {'y': (0, 2), 'x': (2, 1), 'z': (1, 0)}[r['axis']]
    out = []
    for p in pts:
        q = list(p); di, dj = p[i] - o[i], p[j] - o[j]
        q[i] = o[i] + di * ca + dj * sa; q[j] = o[j] - di * sa + dj * ca; out.append(tuple(q))
    return out

def check_outline(els, shape, what):
    """Every corner inside the shape's outline."""
    box = OUTLINES[shape]
    for e in els:
        for p in corners(e):
            assert all(box[i] - 1e-6 <= p[i] <= box[i + 3] + 1e-6 for i in range(3)), (what, shape, box, e['from'], e['to'], e.get('rotation'))

def check_format(model, what):
    """What Minecraft's model loader accepts: rotations, face rotations, uv range, defined textures."""
    assert model['elements'] and 'particle' in model['textures'], what
    for e in model['elements']:
        assert 'name' not in e, (what, e['name'])
        assert all(a < b for a, b in zip(e['from'], e['to'])), (what, e['from'], e['to'])
        assert all(-16 <= c <= 32 for c in e['from'] + e['to']), (what, e['from'], e['to'])
        r = e.get('rotation')
        assert not r or (r['angle'] in ANGLES and r['axis'] in ('x', 'y', 'z') and len(r['origin']) == 3), (what, r)
        for f, fd in e['faces'].items():
            assert f in ('up', 'down', 'north', 'south', 'east', 'west'), (what, f)
            assert fd.get('rotation', 0) in (0, 90, 180, 270), (what, f, fd)
            assert len(fd['uv']) == 4 and all(0 <= u <= 16 for u in fd['uv']), (what, f, fd['uv'])
            assert fd['texture'][1:] in model['textures'], (what, f, fd['texture'])

# ---------------------------------------------------------------- generic shapes
assert len(SHAPES) == 17 and set(OUTLINES) == set(SHAPES)
assert all(b[0] == b[2] and b[3] == b[5] and b[0] + b[3] == 16 for b in OUTLINES.values()), OUTLINES   # fits every facing
for shape in SHAPES:
    for n in range(1, max_portions(shape) + 1):
        els = shape_elements(shape, n)
        check_outline(els, shape, f'{shape} x{n}')
        assert 8 <= len(els) <= 25, (shape, n, len(els))
        assert all(0 <= c <= 16 for e in els for c in e['from'] + e['to'])
        if shape.startswith(('plate_', 'whole_', 'cake', 'pie', 'cookies', 'cupcake', 'sweets', 'sandwich', 'pastry', 'skewer')):
            assert any(e['from'] == [1, 0, 1] and e['to'] == [15, 2, 15] for e in els)
        if shape.startswith('bowl_'):
            assert any(e['from'] == [5, 0, 5] and e['to'] == [11, 1, 11] for e in els)
        # Food is made of 1-5 px cuboids; only liquid surfaces (no side faces) may fill a 6 px bowl.
        for e in els:
            if any(f['texture'] == '#food' for f in e['faces'].values()) and 'north' in e['faces']:
                assert max(t - f for f, t in zip(e['from'], e['to'])) <= 5, (shape, n, e['from'], e['to'])
        # Every face samples inside the 16x16 sheet and names a texture the model defines.
        for e in els:
            assert all(a < b for a, b in zip(e['from'], e['to'])) or e.get('flat'), (shape, n, e)
            for f in e['faces'].values():
                assert all(0 <= c <= 16 for c in f['uv']) and f['texture'] in ('#plate', '#plate_side', '#food', '#bowl', '#cup'), (shape, f)
assert model_id('bakery:apple_cupcake', 1) == 'cmh_dishes:block/dish/bakery/apple_cupcake'
assert model_id('bakery:apple_cupcake', 3) == 'cmh_dishes:block/dish/bakery/apple_cupcake_3'

# palette: base, accent, dark are RGBA tuples; dark is darker than base.
icon = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for x in range(2, 14):
    for y in range(4, 12):
        icon.putpixel((x, y), (40, 20, 10, 255) if y == 11 else (200, 60, 40, 255) if x > 10 else (150, 100, 50, 255))
base, accent, dark = palette(icon)
assert len(base) == len(accent) == len(dark) == 4
assert sum(dark[:3]) < sum(base[:3]), (base, dark)
assert abs(base[0] - 150) < 30 and abs(accent[0] - 200) < 30, (base, accent)

# ---------------------------------------------------------------- dishes.json
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / 'dishes.json'
    f.write_text('{"a:b": "cup", "c:d": {"shape": "cookies", "replaced_by": ["othermod"]}}', encoding='utf-8')
    assert load_dishes(f) == {'a:b': 'cup', 'c:d': 'cookies'}
dishes = load_dishes()
assert len(dishes) == 114 and set(dishes.values()) <= set(SHAPES)
assert 'oceansdelight:stuffed_cod' not in dishes and 'oceansdelight:tentacle_on_a_stick' not in dishes   # raw food is not served
assert dishes['aquamirae:poseidon_breakfast'] == 'bowl_chunky' and 'aquamirae:poseidons_breakfast' not in dishes
assert dishes['candlelight:khinkali'] == 'cupcake'
assert set(RECIPES) <= set(dishes), set(RECIPES) - set(dishes)          # a dish without a recipe gets its shape's generic model

# ---------------------------------------------------------------- dishgen: quarter turns and natural layouts
box = [{'from': [-2, 0, -1], 'to': [2, 1, 1], 'faces': {'up': 'u', 'north': 'n', 'east': 'e'}}]
t1 = turn(box, 1)[0]
assert (t1['from'], t1['to']) == ([-1, 0, -2], [1, 1, 2]), t1          # (x, z) -> (z, -x): the long side now runs north-south
assert set(t1['faces']) == {'up', 'west', 'north'} and t1['faces']['west'] == 'n' and t1['uvrot']['up'] == 270
assert turn(box, 4) == box
t4 = turn(turn(box, 1), 3)[0]                                        # four quarter turns in two goes
assert (t4['from'], t4['to'], t4['faces']) == (box[0]['from'], box[0]['to'], box[0]['faces']) and t4['uvrot'] == {'up': 0}
assert natural.snap(170) == 180 and natural.snap(-170) == 180 and natural.snap(-60) == -67.5
sq = [{'from': [-2, 0, -2], 'to': [2, 1, 2], 'faces': {}}]
fp = natural.hull(sq)
assert natural.overlap(natural.turned(fp, 8, 8, 0), natural.turned(fp, 11, 8, 45))
assert not natural.overlap(natural.turned(fp, 4, 8, 0), natural.turned(fp, 12, 8, 0))
a = natural.spots('test.square', sq, natural.PLATE); natural._cache.clear(); b = natural.spots('test.square', sq, natural.PLATE)
assert a == b and a[0] == 1 and len(a[1]) == 4, (a, b)                  # same seed, same spots, pieces at full size
assert all(natural.PLATE(*p, natural.OVERHANG) and natural.OUTLINE(*p) for s in a[1] for p in natural.turned(fp, s[0], s[2], s[3]))
wedge = [{'from': [-2, 0, -2.5], 'to': [2, 1, -1], 'faces': {}}, {'from': [-0.5, 0, -1], 'to': [0.5, 1, 2.5], 'faces': {}}]
k, ring = natural.spots('test.wedge', wedge, natural.PLATE, arc=True)
assert k == 1 and len(ring) == 4 and all(s[1] == 0 for s in ring)

# ---------------------------------------------------------------- dishgen recipes (icon colours fall back to their hints)
parts.configure(lambda item: None, dishes)
for item, make in RECIPES.items():
    shape = dishes[item]
    prev = None
    for n in range(1, max_portions(shape) + 1):
        els = make(n)
        sheets, faces = build(els)
        assert sheets and all(f.size == (16, 16) and f.mode == 'RGBA' for s in sheets for f in (s['frames'] if isinstance(s, dict) else [s])), (item, n)
        m = model_json(els, faces, model_id(item, n))
        check_format(m, f'{item} x{n}')
        assert len(m['textures']) == len(sheets) + 1, (item, n)
        check_outline(m['elements'], shape, f'{item} x{n}')
        coords = [(e['from'], e['to']) for e in m['elements']]
        assert coords == [(e['from'], e['to']) for e in model_json(make(n), build(make(n))[1], 'x')['elements']], (item, n)  # deterministic
        if prev: assert coords[:len(prev)] == prev, (item, n)      # an added portion never moves the others
        prev = coords

# ---------------------------------------------------------------- animated faces
ramp = Anim(lambda w, h, i: Image.new('RGBA', (w, h), (30 * i, 0, 0, 255)), n=4, frametime=10)
grey = lambda w, h: Image.new('RGBA', (w, h), (9, 9, 9, 255))
cube = lambda x: {'from': [x, 0, 0], 'to': [x + 2, 1, 2], 'faces': {'up': ramp, 'south': grey}}
sheets_a, faces_a = build([cube(0), cube(4)])
assert len(sheets_a) == 2 and not isinstance(sheets_a[0], dict), sheets_a      # static sheets first, then animated ones
assert len(sheets_a[1]['frames']) == 4 and sheets_a[1]['frametime'] == 10 and sheets_a[1]['interpolate']
assert faces_a[0]['up'] == faces_a[1]['up'] and faces_a[0]['up'][0] == 1        # the same animated painting is packed once
assert [f.getpixel((0, 0))[0] for f in sheets_a[1]['frames']] == [0, 30, 60, 90]
assert at_tick(sheets_a[1], 15).getpixel((0, 0))[0] == 45 and at_tick(sheets_a[1], 40).getpixel((0, 0))[0] == 0   # blended, looping
assert at_tick(sheets_a[0], 15) is sheets_a[0]

# ---------------------------------------------------------------- particle sources and animated dishes
NETHER_SLATES = {'nethersdelight:grilled_strider': 3, 'nethersdelight:plate_of_stuffed_hoglin_ham': 2, 'nethersdelight:plate_of_stuffed_hoglin_roast': 2,
                 'nethersdelight:plate_of_stuffed_hoglin_snout': 2, 'nethersdelight:nether_skewer': 3}          # embers on each slate
ANIMATED = set(effects.SIMMER) | set(NETHER_SLATES) | {'nethersdelight:magma_gelatin', 'hexalia:chillberry_pie'}
assert len(effects.HOT) == 15 and len(effects.SIMMER) == 11 and set(effects.SIMMER) <= set(effects.HOT) <= set(RECIPES)
assert all(dishes[i] == 'bowl_soup' for i in effects.SIMMER) and all(dishes[i] in ('bowl_soup', 'cup') for i in effects.HOT)

def covers(e, x, z, y):
    """Whether element e hides the surface point (x, y, z) from above."""
    c = corners(e)
    return (min(p[0] for p in c) < x < max(p[0] for p in c) and min(p[2] for p in c) < z < max(p[2] for p in c)
            and max(p[1] for p in c) > y + 0.01 and min(p[1] for p in c) < y + 2)

parts.configure(lambda item: None, dishes)
for item, make in RECIPES.items():
    for n in range(1, max_portions(dishes[item]) + 1):
        els = make(n)
        sources = [(e, e['emit']) for e in els if 'emit' in e]
        kinds = sorted(k for _, (k, _) in sources)
        want = (['steam'] if item in effects.HOT else []) + (['spark'] * NETHER_SLATES.get(item, 0)) \
            + (['cold_mist'] * 3 if item == 'hexalia:chillberry_pie' else [])
        assert kinds == sorted(want), (item, n, kinds)
        for e, (k, (x0, z0, x1, z1)) in sources:                                    # each area lies on its element's top
            assert e['from'][0] <= x0 < x1 <= e['to'][0] and e['from'][2] <= z0 < z1 <= e['to'][2], (item, k, e['from'], e['to'])
            assert 'rotation' not in e, (item, k)
        animated = [p for e in els for p in e['faces'].values() if isinstance(p, Anim)]
        assert bool(animated) == (item in ANIMATED), (item, n)
        if item in effects.SIMMER:                                                  # bubbles only where the broth shows
            s = effects.liquid(els); a = s['faces']['up']; assert isinstance(a, Anim), item
            w, h = s['to'][0] - s['from'][0], s['to'][2] - s['from'][2]
            frames = [a.frame(w, h, k) for k in range(a.n)]
            moving = {(px, py) for f in frames[1:] for px in range(f.width) for py in range(f.height) if f.getpixel((px, py)) != frames[0].getpixel((px, py))}
            moving |= {(px, py) for px in range(frames[0].width) for py in range(frames[0].height) if len({f.getpixel((px, py)) for f in frames}) > 1}
            assert len(moving) >= 5, (item, len(moving))                             # at least one bubble and its ring
            hidden = [(px, py) for px, py in moving if any(covers(o, s['from'][0] + px + 0.5, s['from'][2] + py + 0.5, s['to'][1]) for o in els if o is not s)]
            assert not hidden, (item, hidden)
assert not [e for e in RECIPES['hexalia:mandrake_stew'](1) if e['from'][1] >= 5], 'the steam cubes are gone: the particle replaces them'

# ---------------------------------------------------------------- shipped models: one set per listed dish, inside the outline
models = OUT / 'models/block/dish'
expected = {f'{i.split(":")[0]}/{i.split(":")[1]}{"_%d" % n if n > 1 else ""}': s for i, s in dishes.items() for n in range(1, max_portions(s) + 1)}
found = {p.relative_to(models).with_suffix('').as_posix(): p for p in models.glob('*/*.json')}
assert set(found) == set(expected), ('missing', sorted(set(expected) - set(found)), 'stale', sorted(set(found) - set(expected)))
for name, path in found.items():
    m = json.loads(path.read_text(encoding='utf-8'))
    check_format(m, name)
    check_outline(m['elements'], expected[name], name)
    for t in m['textures'].values():
        ns, tp = t.split(':')
        assert ns == 'cmh_dishes' and (OUT / f'textures/{tp}.png').exists(), (name, t)
        meta = OUT / f'textures/{tp}.png.mcmeta'
        if meta.exists():                                                          # an animated sheet: frames stacked, 16 px each
            im = Image.open(OUT / f'textures/{tp}.png'); a = json.loads(meta.read_text(encoding='utf-8'))['animation']
            assert im.width == 16 and im.height % 16 == 0 and im.height > 16 and a['frametime'] > 0 and a['interpolate'] is True, (name, t)
shipped = json.loads((OUT / 'effects.json').read_text(encoding='utf-8'))
assert set(shipped) == set(effects.HOT) | set(NETHER_SLATES) | {'hexalia:chillberry_pie'}, sorted(shipped)
for item, per_count in shipped.items():
    assert len(per_count) == max_portions(dishes[item]), item
    for sources in per_count:
        assert sources and all(s['particle'] in ('steam', 'spark', 'cold_mist') and s['from'][1] == s['to'][1] for s in sources), item
for name in ('steam', 'cold_mist', 'spark'):
    for t in json.loads((OUT / f'particles/{name}.json').read_text(encoding='utf-8'))['textures']:
        assert t.startswith('cmh_dishes:') and (OUT / f'textures/particle/{t.split(":")[1]}.png').exists(), (name, t)

# ---------------------------------------------------------------- generate() on fake jars
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / 'mods').mkdir()
    icon.save(tmp / 'icon.png')
    with zipfile.ZipFile(tmp / 'mods/fakemod.jar', 'w') as z:                # a dish without a recipe: generic shape
        z.write(tmp / 'icon.png', 'assets/fakemod/textures/item/apple_cupcake.png')
    with zipfile.ZipFile(tmp / 'mods/candlelight.jar', 'w') as z:
        z.write(tmp / 'icon.png', 'assets/candlelight/textures/item/khinkali.png')
        z.write(tmp / 'icon.png', 'assets/candlelight/textures/item/omelet.png')
        z.write(tmp / 'icon.png', 'assets/candlelight/textures/item/tomato_soup.png')
    with zipfile.ZipFile(tmp / 'mods/skipme.jar', 'w') as z:
        z.write(tmp / 'icon.png', 'assets/skipme/textures/item/cake.png')
    assert 'assets/skipme/textures/item/cake.png' not in index_jars(tmp / 'mods', exclude=['skip*'])
    assert 'assets/skipme/textures/item/cake.png' in index_jars(tmp / 'mods')
    for jar in ('embersatlas-fabric-1.0.jar', 'StreamsReflowing-3.0.jar', 'mc2_interactivefoliage-2.3.jar', 'fabric-ember-lib-1.0.jar',
                'better-streams-2.jar', 'interactive-foliage-1.jar', 'Interactive_Foliage-1.jar'):   # never opened
        with zipfile.ZipFile(tmp / 'mods' / jar, 'w') as z: z.write(tmp / 'icon.png', f'assets/{jar[:6]}/textures/item/never.png')
    assert not [n for n in index_jars(tmp / 'mods') if n.endswith('/never.png')]
    out = tmp / 'out'
    hand = out / 'models/block/dish/fakemod/apple_cupcake.json'
    hand.parent.mkdir(parents=True)
    hand.write_text('{"cmh_hand_made": true, "elements": []}')
    before = hand.read_bytes()
    sentinel = out / 'textures/block/dish/fakemod/apple_cupcake.png'
    sentinel.parent.mkdir(parents=True)
    Image.new('RGBA', (16, 16), (1, 2, 3, 255)).save(sentinel)
    sentinel_bytes = sentinel.read_bytes()
    cl_tex = out / 'textures/block/dish/candlelight'; cl_tex.mkdir(parents=True)
    for old in ('khinkali.png', 'khinkali_7.png', 'khinkali_8.png', 'khinkali_2_5.png'):   # an older generic texture and stale sheets
        Image.new('RGBA', (16, 16)).save(cl_tex / old)
    (cl_tex / 'khinkali_8.png.mcmeta').write_text('{"animation": {}}')                       # and a stale animation
    kh_hand = out / 'models/block/dish/candlelight/khinkali_3.json'
    kh_hand.parent.mkdir(parents=True)
    kh_text = '{"cmh_hand_made": true, "textures": {"t0": "cmh_dishes:block/dish/candlelight/khinkali_7"}, "elements": []}'
    kh_hand.write_text(kh_text)
    Image.new('RGBA', (16, 16)).save(cl_tex / 'khinkali_3_0.png')
    skipped = generate(tmp / 'mods', {'fakemod:apple_cupcake': 'cupcake', 'x:missing': 'cookies', 'candlelight:khinkali': 'cupcake',
                                      'candlelight:omelet': 'plate_flat', 'candlelight:tomato_soup': 'bowl_soup', 'skipme:cake': 'cake_slice'},
                       out_dir=out, exclude=['skip*'])
    assert hand.read_bytes() == before
    assert skipped == ['x:missing', 'skipme:cake'], skipped
    for n in (2, 3, 4):
        m = json.loads((out / f'models/block/dish/fakemod/apple_cupcake_{n}.json').read_text())
        assert m['textures']['food'] == 'cmh_dishes:block/dish/fakemod/apple_cupcake' and 'particle' in m['textures']
    assert sentinel.read_bytes() == sentinel_bytes  # hand-made dish: its texture is never repainted
    assert not list((out / 'models/block/dish').glob('x/*'))
    for t in ('plate_top', 'plate_side', 'bowl', 'cup'):
        assert (out / f'textures/block/{t}.png').exists()
    # Dishes from dishgen: own sheets per model, the generic texture and stale sheets gone, hand-made models kept.
    assert not [f for f in ('khinkali.png', 'khinkali_8.png', 'khinkali_8.png.mcmeta', 'khinkali_2_5.png') if (cl_tex / f).exists()]
    soup = json.loads((out / 'models/block/dish/candlelight/tomato_soup.json').read_text())
    metas = [out / f'textures/{t.split(":")[1]}.png.mcmeta' for t in soup['textures'].values()]
    assert [m.name for m in metas if m.exists()] and json.loads(next(m for m in metas if m.exists()).read_text()) == {'animation': {'frametime': 10, 'interpolate': True}}
    fx = json.loads((out / 'effects.json').read_text())
    assert list(fx) == ['candlelight:tomato_soup'] and [s['particle'] for s in fx['candlelight:tomato_soup'][0]] == ['steam'], fx
    assert json.loads((out / 'particles/steam.json').read_text())['textures'] == [f'cmh_dishes:steam_{i}' for i in range(5)]
    assert Image.open(out / 'textures/particle/steam_0.png').size == (8, 8) and (out / 'textures/particle/spark.png').exists()
    assert kh_hand.read_text() == kh_text and (cl_tex / 'khinkali_3_0.png').exists()
    assert (cl_tex / 'khinkali_7.png').exists()                            # a texture a hand-made model uses is never deleted
    for name in ('khinkali', 'khinkali_2', 'khinkali_4', 'omelet'):
        m = json.loads((out / f'models/block/dish/candlelight/{name}.json').read_text())
        check_format(m, name)
        assert all((out / f'textures/{t.split(":")[1]}.png').exists() for t in m['textures'].values()), name
        assert m['textures']['particle'] == f'cmh_dishes:block/dish/candlelight/{name}_0', m['textures']
    assert not (out / 'models/block/dish/candlelight/omelet_2.json').exists()
    # A hand-made portion model still using the older generic texture keeps it.
    out2 = tmp / 'out2'; tex2 = out2 / 'textures/block/dish/candlelight'; tex2.mkdir(parents=True)
    Image.new('RGBA', (16, 16)).save(tex2 / 'khinkali.png')
    hand2 = out2 / 'models/block/dish/candlelight/khinkali_2.json'; hand2.parent.mkdir(parents=True)
    hand2.write_text('{"cmh_hand_made": true, "textures": {"food": "cmh_dishes:block/dish/candlelight/khinkali"}, "elements": []}')
    soup2 = out2 / 'models/block/dish/candlelight/tomato_soup.json'; soup2.write_text('{"cmh_hand_made": true, "elements": []}')
    generate(tmp / 'mods', {'candlelight:khinkali': 'cupcake', 'candlelight:tomato_soup': 'bowl_soup'}, out_dir=out2)
    assert (tex2 / 'khinkali.png').exists() and (tex2 / 'khinkali_0.png').exists()
    assert json.loads((out2 / 'effects.json').read_text()) == {}, 'a hand-made model has no sources from the recipe'
print('OK')
