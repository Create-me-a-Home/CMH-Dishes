"""Assert-based checks for gen_dishes.py (no pytest). Run: <venv python> -I test_gen_dishes.py"""
import json, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image
from gen_dishes import SHAPES, max_portions, shape_elements, model_id, palette, generate

# (x0, y0, z0, x1, y1, z1) in pixels. Keep in sync with Shape.java outline().
OUTLINES = {'bowl_soup': (4, 0, 4, 12, 4, 12), 'bowl_chunky': (4, 0, 4, 12, 6, 12), 'cup': (5, 0, 5, 13, 6, 11),
            **{s: (1, 0, 1, 15, 6, 15) for s in ('plate_pasta', 'sandwich', 'whole_pie')},
            **{s: (1, 0, 1, 15, 7, 15) for s in ('whole_roast', 'cake_slice', 'cupcake', 'cookies')},
            **{s: (1, 0, 1, 15, 5, 15) for s in ('plate_meat', 'plate_fish', 'plate_flat', 'pie_slice', 'pastry', 'skewer', 'sweets')}}
assert set(OUTLINES) == set(SHAPES)

for shape in SHAPES:
    for n in range(1, max_portions(shape) + 1):
        box_ = OUTLINES[shape]
        assert all(box_[i] <= e['from'][i] and e['to'][i] <= box_[i + 3] for e in shape_elements(shape, n) for i in range(3)), (shape, n)
        els = shape_elements(shape, n)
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
assert len(SHAPES) == 17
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

# Hand-made preservation and skip-on-missing-icon: a fake mod jar holding one icon, the other dish has none.
import zipfile
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / 'mods').mkdir()
    icon.save(tmp / 'icon.png')
    with zipfile.ZipFile(tmp / 'mods/bakery.jar', 'w') as z:
        z.write(tmp / 'icon.png', 'assets/bakery/textures/item/apple_cupcake.png')
    hand = tmp / 'out/models/block/dish/bakery/apple_cupcake.json'
    hand.parent.mkdir(parents=True)
    hand.write_text('{"cmh_hand_made": true, "elements": []}')
    before = hand.read_bytes()
    sentinel = tmp / 'out/textures/block/dish/bakery/apple_cupcake.png'
    sentinel.parent.mkdir(parents=True)
    Image.new('RGBA', (16, 16), (1, 2, 3, 255)).save(sentinel)
    sentinel_bytes = sentinel.read_bytes()
    skipped = generate(tmp / 'mods', {'bakery:apple_cupcake': 'cupcake', 'x:missing': 'cookies'}, out_dir=tmp / 'out')
    assert hand.read_bytes() == before
    assert skipped == ['x:missing'], skipped
    for n in (2, 3, 4):
        m = json.loads((tmp / f'out/models/block/dish/bakery/apple_cupcake_{n}.json').read_text())
        assert m['textures']['food'] == 'cmh_dishes:block/dish/bakery/apple_cupcake' and 'particle' in m['textures']
    assert sentinel.read_bytes() == sentinel_bytes  # hand-made dish: its texture is never repainted
    assert not list((tmp / 'out/models/block/dish').glob('x/*'))
    for t in ('plate_top', 'plate_side', 'bowl', 'cup'):
        assert (tmp / f'out/textures/block/{t}.png').exists()
print('OK')
