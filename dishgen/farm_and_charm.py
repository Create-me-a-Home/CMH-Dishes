"""Farm & Charm dishes: turned wood (plate, bowl, carving platter) and glass mugs for the teas."""
from .parts import *
from .candlelight import nest

WOOD = dict(floor=C('#5c462c'), rim=C('#8a6638'), grain=C('#473725'), side=C('#74552f'), inner=C('#654a2b'))
GREEN, GREEN_HI = C('#3f7d34'), C('#6fae4a')

def grained(col, grain, every=3):
    """Wood top: soft light from the north-west, broken grain lines."""
    def f(w, h):
        im = dgrad(col, 1.05, 0.95)(w, h)
        for y in range(im.height):
            if y % every == 1:
                for x in range(im.width):
                    if (x + y) % 5: im.putpixel((x, y), mix(im.getpixel((x, y)), grain, 0.45))
        return im
    return f

def wood_plate(c=WOOD):
    """Turned wooden plate, round, rim 1.5 px. Food sits at y = 1."""
    rim_top = layer(flat(c['rim']), edge(lit(c['rim'], 1.2), 'n'))
    s = layer(vgrad(c['side'], 1.0, 0.8), stripes_v(sh(c['side'], 0.85), 3))
    els = [el((3, 0, 3), (13, 1, 13), up=grained(c['floor'], c['grain']), side=s)]
    els += [el((4, 0, 2), (12, 1.5, 3), up=rim_top, side=s), el((4, 0, 13), (12, 1.5, 14), up=rim_top, side=s),
            el((2, 0, 4), (3, 1.5, 12), up=rim_top, side=s), el((13, 0, 4), (14, 1.5, 12), up=rim_top, side=s)]
    els += [el((x, 0, z), (x + 1, 1.5, z + 1), up=rim_top, side=s) for x, z in ((3, 3), (12, 3), (3, 12), (12, 12))]
    return els

def wood_bowl(c=WOOD, top_y=4):
    """Turned wooden bowl. Contents from y = 1.5; rim at top_y."""
    wall_out = layer(vgrad(c['side'], 1.0, 0.78), stripes_v(sh(c['side'], 0.85), 3), edge(lit(c['rim'], 1.1), 'n'))
    wall_in = vgrad(c['inner'], 0.8, 1.0)
    rim_top = layer(flat(c['rim']), edge(lit(c['rim'], 1.2), 'n'))
    els = [el((5, 0, 5), (11, 0.5, 11), side=vgrad(sh(c['side'], 0.8), 0.95, 0.8)), el((4, 0.5, 4), (12, 1.5, 12), side=vgrad(c['side'], 0.92, 0.78))]
    els += [el((4, 1.5, 3), (12, top_y, 4), up=rim_top, north=wall_out, south=wall_in, east=wall_out, west=wall_out),
            el((4, 1.5, 12), (12, top_y, 13), up=rim_top, south=wall_out, north=wall_in, east=wall_out, west=wall_out),
            el((3, 1.5, 4), (4, top_y, 12), up=rim_top, west=wall_out, east=wall_in, north=wall_out, south=wall_out),
            el((12, 1.5, 4), (13, top_y, 12), up=rim_top, east=wall_out, west=wall_in, north=wall_out, south=wall_out)]
    return els

PL = lambda: wood_plate()
BW = lambda: wood_bowl()

def herb(x, z, y, rot=0, col=GREEN, hi=GREEN_HI):
    return leaf(x, z, 1.5, 0.75, y, col, rot, hi) + leaf(x + 0.5, z + 0.6, 1.25, 0.75, y + 0.1, hi, rot + 45 if rot <= 0 else rot - 45, col)

# ------------------------------------------------------------------ the roast
def roasted_chicken(n):
    """Breast up, the legs to the south (the front): drumsticks rise off the platter and end in paper frills."""
    P = Pal('farm_and_charm:roasted_chicken')
    gold, skin, deep = C('#e0a24a'), C('#c07636'), C('#8e4a20')
    hi = C('#f6cf80')
    bone, frill = C('#eee2c6'), C('#fbf8f0')
    def breast(w, h):
        im = dgrad(gold, 1.1, 0.88)(w, h); W, H = im.size
        for x, y in ((0, H - 1), (W - 1, 0), (1, 2)): im.putpixel((x, y), skin)
        im.putpixel((1, 0), hi); return im
    side = layer(vgrad(gold, 1.0, 0.72), speckle([skin], [(1, 1), (4, 0), (2, 2)]), bottom_shade(0.7))
    els = wood_platter(WOOD) + pool(4, 4.5, 12, 12, 1, sh(deep, 0.75))                 # roasting juices
    els += disc(8, 7.5, 7, 7.5, 1, 3, layer(dgrad(skin, 1.1, 0.9)), side, cut=1.5)   # the body, an oval
    els += disc(8, 7.25, 5, 5.5, 3, 4.5, breast, vgrad(gold, 1.08, 0.82), cut=1)
    els += [el((7.5, 4.5, 5.5), (8.5, 5, 9), up=layer(flat(hi), edge(gold, 's')), side=vgrad(gold, 1.12, 0.9))]   # breastbone ridge
    for x in (4.25, 11.25):                                                           # wings tucked against the sides
        els += [el((x, 2, 5.5), (x + 0.5, 3.75, 8.5), up=flat(skin), side=layer(vgrad(skin, 1.0, 0.75), edge(deep, 's')))]
    els += [el((7.25, 1.5, 3.5), (8.75, 3, 4), up=flat(skin), side=vgrad(deep, 1.1, 0.85))]      # the tail
    leg_c, leg_hi = C('#b0602a'), C('#e09848')
    leg = dict(up=layer(dgrad(leg_c, 1.15, 0.92), speckle([leg_hi], [(0, 0), (1, 2)])), side=layer(vgrad(leg_c, 0.95, 0.66), speckle([deep], [(0, 1), (2, 2)])))
    for x, a in ((4.75, -22.5), (9.25, 22.5)):                                        # legs splayed to the south, rising in steps
        o = (x + 1, 1, 10)
        r = (a, o)
        els += [el((x, 1, 9), (x + 2, 3.25, 11.5), rot=r, **leg),                        # thigh
                el((x + 0.25, 1.75, 11.5), (x + 1.75, 3.75, 13), rot=r, **leg),          # drumstick
                el((x + 0.625, 2.75, 13), (x + 1.375, 3.5, 14), up=flat(bone), side=vgrad(bone, 1.0, 0.8), rot=r),
                el((x + 0.25, 2.5, 14), (x + 1.75, 4, 14.75), up=flat(frill), side=layer(vgrad(frill, 1.0, 0.86), stripes_v(C('#cfc6b4'), 2)), rot=r)]
    carrot = P('#e3812b')
    for x, z in ((3.75, 4.25), (4.25, 6), (11.25, 4.5)):                              # carrot coins
        els += disc(x, z, 1.5, 1.5, 1, 1.5, layer(flat(carrot), dots(sh(carrot, 0.75), [(0, 0)])), vgrad(carrot, 1.0, 0.8), cut=0)
    els += herb(3.5, 11, 1, 45) + herb(11.5, 11.25, 1, -22.5)
    return els

# ------------------------------------------------------------------ teas: a clear glass mug
def glass(w, h):
    """Glass wall: an outline frame and one highlight; the inside stays clear (cutout)."""
    im = img(w, h); W, H = im.size; frame, hl = C('#a9c9dc'), C('#f2fbff')
    for x in range(W): im.putpixel((x, 0), C('#e2f2fa')); im.putpixel((x, H - 1), frame)
    for y in range(H): im.putpixel((0, y), frame)
    return im

def mug(tea, extra=()):
    tea_top = layer(dgrad(lit(tea, 1.1), 1.08, 0.92), speckle([lit(tea, 1.35, 0.7)], [(0, 0), (3, 1)]))
    rim = flat(C('#dcecf4'))
    els = [el((5, 0, 5), (11, 0.5, 11), up=flat(C('#cfe3ee')), side=flat(C('#a9c6d8'))),
           el((5.5, 0.5, 5.5), (10.5, 4.5, 10.5), up=tea_top, side=layer(vgrad(tea, 1.0, 0.78), *extra))]
    els += [el((5, 0.5, 5), (11, 6, 5.5), up=rim, side=glass), el((5, 0.5, 10.5), (11, 6, 11), up=rim, side=glass),
            el((5, 0.5, 5.5), (5.5, 6, 10.5), up=rim, side=glass), el((10.5, 0.5, 5.5), (11, 6, 10.5), up=rim, side=glass)]
    h = dict(up=rim, side=layer(flat(C('#c8e0ee')), edge(C('#f2fbff'), 'n')))
    els += [el((11, 4.5, 7.5), (12.5, 5, 8.5), **h), el((12, 1.5, 7.5), (12.5, 4.5, 8.5), **h), el((11, 1.5, 7.5), (12, 2, 8.5), **h)]
    return els

def nettle_tea(n):
    P = Pal('farm_and_charm:nettle_tea_cup'); tea = P('#8fb04a')
    return mug(tea) + leaf(7, 7.25, 2.25, 1.25, 4.5, P('#4f8a2e'), 22.5, P('#a8c860'))

def ribwort_tea(n):
    P = Pal('farm_and_charm:ribwort_tea_cup'); tea = P('#3f6a2a')
    els = mug(tea) + leaf(6.5, 8, 2.5, 1, 4.5, P('#2e5a22'), -22.5, P('#6a9a3a'))
    lav = P('#9a8ad0')                                                             # the stirring stick leaning on the rim
    els += [el((8.5, 4, 7.5), (9.25, 9, 8.25), up=flat(lit(lav, 1.2)), side=vgrad(lav, 1.15, 0.85), rot=(22.5, (8.875, 4, 7.875), 'z'))]
    return els

def strawberry_tea(n):
    P = Pal('farm_and_charm:strawberry_tea_cup'); tea = P('#c8302a')
    berry = P('#d8303a')
    els = mug(tea)
    els += [el((9, 5, 6.25), (10.75, 6.75, 7.5), up=layer(flat(berry), speckle([C('#f6e08a')], [(0, 0)])), side=layer(vgrad(berry, 1.05, 0.8), speckle([C('#f6e08a')], [(0, 0), (1, 1)]))),
            el((9.25, 6.75, 6.5), (10.5, 7.25, 7.25), up=flat(GREEN_HI), side=flat(GREEN))]    # a berry hooked on the rim
    return els

# ------------------------------------------------------------------ plates (food from y = 1)
def fried_egg(cx, cz):
    white, yolk = C('#f6f2e8'), C('#f2a81c')
    return (disc(cx, cz, 4, 3.5, 1, 1.5, layer(dgrad(white, 1.04, 0.94), speckle([C('#e6d8b8')], [(0, 2), (3, 0)])), vgrad(white, 1.0, 0.85), cut=1)
            + disc(cx - 0.25, cz - 0.25, 1.5, 1.5, 1.5, 2.25, layer(dgrad(yolk, 1.15, 0.9), speckle([lit(yolk, 1.3, 0.5)], [(0, 0)])), vgrad(yolk, 1.0, 0.8), cut=0))

def bacon_strip(x, z, bacon, fat, r=0, L=8):
    """A crisp rasher in waves: segments alternate low and high."""
    top = rows([lit(bacon, 1.1), fat, bacon]); side = vgrad(bacon, 1.0, 0.75)
    o = (x + L / 2, 1, z + 0.75)
    return [el((x + k * 2, 1 + 0.5 * (k % 2), z), (x + k * 2 + 2, 1.75 + 0.5 * (k % 2), z + 1.5), up=top, side=side, rot=(r, o) if r else None)
            for k in range(int(L // 2))]

def bacon_with_eggs(n):
    P = Pal('farm_and_charm:bacon_with_eggs'); bacon, fat = P('#b83a2a'), C('#f2c4a8')
    els = PL() + fried_egg(6, 9.75) + fried_egg(10.25, 8.75)
    els += bacon_strip(4, 4, bacon, fat) + bacon_strip(4, 5.75, sh(bacon, 0.9), fat, r=-22.5)
    return els + herb(11, 11.25, 1, 22.5)

def patty(cx, cz, w, d, col, crumbs, y0=1, h=1, rot=None):
    top = layer(dgrad(col, 1.12, 0.9), scatter(crumbs, 3), edge(lit(col, 1.2), 'n'))
    return disc(cx, cz, w, d, y0, y0 + h, top, layer(vgrad(sh(col, 0.9), 1.0, 0.75), speckle(crumbs, [(1, 0), (3, 1)])), cut=0.75, rot=rot)

def potato(x, z, col, y0=1):
    return dome(x, z, 2.25, 2, 1.5, layer(dgrad(col, 1.12, 0.9), speckle([sh(col, 0.7)], [(0, 1), (1, 0)])), vgrad(col, 1.0, 0.8), tiers=2, y0=y0, step=0.5)

def barley_patties(n):
    P = Pal('farm_and_charm:barley_patties_with_potatoes'); gold, pot = C('#c4842e'), P('#e8c060')
    els = PL() + patty(6, 6.25, 3.5, 3.5, gold, [C('#f0dca0'), sh(gold, 0.75)]) + patty(9.75, 6, 3.5, 3.5, gold, [C('#f0dca0'), sh(gold, 0.75)])
    els += patty(7.75, 9.5, 3.5, 3.5, sh(gold, 0.95), [C('#f0dca0'), sh(gold, 0.75)])
    els += potato(11, 9.75, pot) + potato(4.5, 10, pot)
    return els + herb(3.75, 4, 1, -22.5) + herb(11, 3.75, 1, 22.5)

def beef_patty(n):
    P = Pal('farm_and_charm:beef_patty_with_vegetables'); beef = C('#7a4026')
    els = PL() + disc(7.5, 6.5, 5.5, 5, 1, 2.75, layer(dgrad(beef, 1.15, 0.9), grill(sh(beef, 0.65), 4), edge(lit(beef, 1.25), 'n')), vgrad(beef, 1.0, 0.72), cut=1.5)
    veg = [P('#c0302a'), P('#4f9a3a'), C('#e8c030'), P('#e8742a')]
    for k, (x, z) in enumerate(((4, 10), (5.5, 11), (7, 10.25), (8.5, 11.25), (10, 10), (11, 8.5), (11.5, 6.5), (4, 8.5), (9.75, 11.5), (6, 12))):
        c = veg[k % 4]
        els += chunk(x, 1, z, 1, 1, 1, c, 22.5 if k % 3 == 0 else 0, top=layer(flat(lit(c, 1.1)), dots(lit(c, 1.35, 0.6), [(0, 0)])))
    return els

def lamb_with_corn(n):
    P = Pal('farm_and_charm:lamb_with_corn'); pink, bark, corn = C('#cf8478'), C('#6e3e2a'), C('#f4d23a')
    els = PL()
    for x, z, r in ((4, 4.5, -22.5), (4.5, 6.5, 0), (5, 8.5, 22.5)):                  # three slices fanned, a pink heart in a roasted rim
        els += [el((x, 1, z), (x + 4.5, 1.75, z + 2), up=layer(dgrad(pink, 1.1, 0.9), edge(bark, 'n'), speckle([lit(pink, 1.2)], [(2, 1)])), side=vgrad(bark, 1.1, 0.85), rot=(r, (x + 2.25, 1, z + 1)))]
    kern = layer(flat(corn), hatch(C('#c89a18'), 2), speckle([C('#fff0a0')], [(0, 0), (1, 2)]))
    els += [el((8.5, 1, 9.5), (12.5, 2.75, 11.25), up=kern, side=kern, east=flat(C('#e8e0a0')), west=flat(C('#e8e0a0')), rot=(-22.5, (10.5, 1, 10.25))),
            el((12.5, 1.25, 9.75), (13, 2.5, 11), up=flat(C('#d8c890')), side=flat(C('#b8a870')), rot=(-22.5, (10.5, 1, 10.25)))]
    carrot = P('#e8742a')
    for x, z in ((10.5, 5), (11.75, 6.5)):
        els += disc(x, z, 1.5, 1.5, 1, 1.5, layer(flat(carrot), dots(sh(carrot, 0.75), [(0, 0)])), vgrad(carrot, 1.0, 0.8), cut=0)
    return els

def sausage(x, z, col, r=0):
    o = (x + 2.5, 1, z + 0.625); rr = (r, o) if r else None
    top = layer(dgrad(col, 1.2, 0.9), stripes_v(sh(col, 0.6), 3, 1), speckle([lit(col, 1.4, 0.6)], [(1, 0)]))
    side = layer(vgrad(col, 1.05, 0.72), stripes_v(sh(col, 0.6), 3, 1))
    return [el((x, 1, z), (x + 5, 2.5, z + 1.5), up=top, side=side, rot=rr),
            el((x - 0.5, 1.25, z + 0.25), (x, 2.25, z + 1.25), up=flat(col), side=vgrad(col, 0.95, 0.75), rot=rr),
            el((x + 5, 1.25, z + 0.25), (x + 5.5, 2.25, z + 1.25), up=flat(col), side=vgrad(col, 0.95, 0.75), rot=rr)]

def sausage_oat(n):
    P = Pal('farm_and_charm:sausage_with_oat_patty'); meat, oat = P('#8a3a26'), P('#d8a040')
    els = PL() + sausage(4.5, 4.5, meat, 22.5) + sausage(4.5, 6.75, sh(meat, 0.92), 22.5)
    els += patty(9.75, 9.5, 4, 3.5, oat, [C('#f4e4b8'), sh(oat, 0.7)])
    return els + herb(4, 10, 1, -22.5) + herb(5.5, 11.25, 1, 22.5)

def chicken_bacon_roll(n):
    P = Pal('farm_and_charm:chicken_wrapped_in_bacon'); bacon, fat, chick = C('#9a4430'), C('#f0c0a0'), C('#f4e0c6')
    wrap = layer(vgrad(bacon, 1.1, 0.78), stripes_v(fat, 3, 1))
    def cut(w, h):                                     # a round: bacon rim, chicken heart with its spiral line
        im = ringfill(bacon, chick)(w, h); W, H = im.size
        if W > 3 and H > 3: im.putpixel((W // 2, H // 2), C('#d8b490'))
        return im
    els = PL() + [el((5, 1, 4.25), (11, 4, 8), up=layer(dgrad(bacon, 1.15, 0.9), stripes_v(fat, 3, 1)), side=wrap, west=cut, east=cut)]
    for x, z in ((4, 9.25), (7.25, 9.75), (10.25, 9.25)):
        els += [el((x, 1, z), (x + 3.5, 1.75, z + 3.5), up=cut, side=vgrad(bacon, 1.0, 0.8))]
    return els + herb(11.5, 4, 1, 22.5)

def pasta_onion(n):
    P = Pal('farm_and_charm:pasta_with_onion_sauce'); col = P('#e0a040')
    els = PL() + nest(col, lit(col, 1.2), sh(col, 0.75), w=9, h=2, y0=1)
    onion = C('#f2ead0')
    for x, z in ((6, 6.5), (9, 7.5), (7.5, 9.25)):
        els += [el((x, 3, z), (x + 1.25, 3.5, z + 0.5), up=flat(onion), side=flat(sh(onion, 0.85)), rot=(22.5, (x, 3, z)))]
    return els + herb(7, 7, 3.25, 45)

def lemon(x, z, r=0):
    y = C('#f2d83a')
    return chunk(x, 1, z, 2, 1, 1, y, r, top=layer(flat(y), edge(C('#fff4b0'), 's')))

def cooked_cod(n):
    P = Pal('farm_and_charm:cooked_cod'); flesh, sear = C('#f2ecdc'), C('#e2b866')
    top = layer(dgrad(sear, 1.1, 0.9), stripes_v(lit(sear, 1.15), 2), speckle([sh(sear, 0.75)], [(1, 1), (5, 2), (9, 0)]))
    els = PL() + [el((4.5, 1, 5), (11, 2.5, 8.75), up=top, side=layer(vgrad(flesh, 1.0, 0.82), stripes_v(C('#ddd2b8'), 2)), rot=(-22.5, (7.75, 1, 7)))]
    els += potato(5, 10.5, P('#e8c060')) + potato(7.5, 11, P('#e8c060')) + lemon(10, 10, 22.5)
    return els + herb(11.5, 5, 1, 22.5) + herb(9.5, 11.75, 1, -22.5)

def cooked_salmon(n):
    P = Pal('farm_and_charm:cooked_salmon'); salmon, kale = P('#e07a50'), P('#3f6a4a')
    top = layer(dgrad(salmon, 1.1, 0.92), stripes_v(C('#f6c8a8'), 3), edge(lit(salmon, 1.2), 'n'))
    els = PL() + [el((5, 1, 5.5), (11.5, 2.75, 8.75), up=top, side=layer(vgrad(salmon, 1.0, 0.8), edge(C('#5a4440'), 's')), rot=(22.5, (8.25, 1, 7)))]
    for x, z, r in ((3.75, 9.5, 22.5), (5.75, 10.75, -22.5), (8, 10, 45)):
        els += leaf(x, z, 3, 1.75, 1, kale, r, lit(kale, 1.3, 0.7), thick=0.5)
    return els + lemon(10.5, 10.5, -22.5)

# ------------------------------------------------------------------ bowls (contents from y = 1.5, rim at 4)
def surface(col, extra=()):
    return [el((4, 1.5, 4), (12, 3.25, 12), up=layer(dgrad(col, 1.06, 0.94), *extra))]

def ring_el(x, z, s, y, col):
    """An open ring of thin strips (onion ring, s px across)."""
    k = dict(up=flat(col), side=flat(sh(col, 0.85)))
    return [el((x, y, z), (x + s, y + 0.5, z + 0.5), **k), el((x, y, z + s - 0.5), (x + s, y + 0.5, z + s), **k),
            el((x, y, z + 0.5), (x + 0.5, y + 0.5, z + s - 0.5), **k), el((x + s - 0.5, y, z + 0.5), (x + s, y + 0.5, z + s - 0.5), **k)]

def barley_soup(n):
    P = Pal('farm_and_charm:barley_soup'); soup, kale = P('#b8b060'), P('#4f8a2e')
    els = BW() + surface(soup, (scatter([C('#f0e6b0'), C('#d8cc80')], 3),))
    els += leaf(4.5, 5, 3, 1.5, 3.25, kale, 22.5, lit(kale, 1.3, 0.7)) + leaf(4.75, 8.5, 2.5, 1.25, 3.25, sh(kale, 0.85), -22.5, kale)
    white, yolk = C('#f6f2e8'), C('#f2a81c')                                           # half a boiled egg
    els += [el((8.5, 3.25, 6.5), (11, 4, 9), up=flat(white), side=vgrad(white, 1.0, 0.85)),
            el((9.25, 4, 7.25), (10.25, 4.25, 8.25), up=flat(yolk), side=flat(sh(yolk, 0.85)))]
    return els

def onion_soup(n):
    P = Pal('farm_and_charm:onion_soup'); broth, onion = P('#c88a2a'), C('#f2e6c0')
    els = BW() + surface(broth, (speckle([lit(broth, 1.25)], [(1, 1), (6, 2), (2, 6)]),))
    els += ring_el(5, 5.5, 2.5, 3.25, onion) + ring_el(8.5, 8, 2.5, 3.25, onion) + ring_el(8, 4.75, 2, 3.25, sh(onion, 0.95))
    return els + [el((x, 3.25, z), (x + 0.5, 3.5, z + 0.5), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((6, 9.5), (7, 10.25), (10.5, 6.5))]

def potato_soup(n):
    P = Pal('farm_and_charm:potato_soup'); cream, pot = P('#ece0a0'), C('#f2d888')
    els = BW() + surface(cream, (speckle([GREEN, C('#8a8270')], [(1, 2), (5, 1), (2, 6, 1), (6, 5), (4, 4)]),))
    for x, z in ((5, 5.5), (8.5, 6.5), (6.5, 9), (9.75, 9.5)):
        els += chunk(x, 3, z, 1.25, 0.75, 1.25, pot, 22.5 if x > 7 else 0)
    return els

def simple_tomato_soup(n):
    P = Pal('farm_and_charm:simple_tomato_soup'); soup = P('#d0461e')
    els = BW() + surface(soup, (scatter([lit(soup, 1.2), sh(soup, 0.8)], 3),))
    for x, z, c in ((5, 6, C('#a8281a')), (8.5, 5, C('#a8281a')), (9.5, 9, C('#e86a3a')), (6, 9.5, C('#a8281a'))):
        els += chunk(x, 3, z, 1.25, 0.75, 1.25, c, 22.5)
    return els

def corn_grits(n):
    P = Pal('farm_and_charm:corn_grits'); grits = P('#e8c050')
    top = layer(dgrad(grits, 1.1, 0.9), scatter([lit(grits, 1.25), sh(grits, 0.8)], 3))
    els = BW() + surface(grits) + dome(8, 8, 7, 7, 1, top, vgrad(grits, 1.0, 0.85), tiers=2, y0=3.25, step=1)
    butter = C('#f8eaa8')
    els += [el((7.25, 4.25, 7.25), (8.75, 5, 8.75), up=layer(flat(butter), edge(C('#fff8d8'), 'n')), side=vgrad(butter, 1.0, 0.85), rot=(22.5, (8, 4.25, 8)))]
    return els

def farmer_salad(n):
    P = Pal('farm_and_charm:farmer_salad'); lett, dark, tom = P('#7fbf3a'), P('#3f7d2a'), P('#d03040')
    els = BW() + surface(dark) + dome(8, 8, 7, 7, 1.5, layer(dgrad(lett, 1.1, 0.9), speckle([dark], [(1, 1), (4, 3)])), vgrad(lett, 1.0, 0.8), tiers=2, y0=3.25, step=1)
    for x, z, r, c in ((4, 5, 22.5, lett), (9.5, 4.5, -22.5, dark), (4.5, 9.5, -45, dark), (10, 9.5, 45, lett)):
        els += leaf(x, z, 3, 1.75, 4, c, r, lit(c, 1.3, 0.7), axis='y')
    for x, z in ((6.5, 6), (9, 7.5), (6.5, 9.25)):
        els += chunk(x, 4.75, z, 1.25, 1, 1.25, tom, 22.5, top=layer(flat(lit(tom, 1.1)), dots(C('#f6c0a0'), [(0, 0)])))
    return els

def goulash(n):
    P = Pal('farm_and_charm:goulash'); stew, meat = P('#6a2a18'), P('#7a3a22')
    els = BW() + surface(stew, (scatter([C('#a83a1a')], 4),))
    for x, z, c in ((5, 5.5, meat), (8.5, 6, meat), (6.5, 8.5, sh(meat, 0.9)), (9.5, 9.25, meat)):
        els += chunk(x, 2.75, z, 1.5, 1.25, 1.5, c, 22.5, top=layer(dgrad(c, 1.2, 0.9), edge(lit(c, 1.3), 'n')))
    for x, z, c in ((7.5, 5, C('#c0302a')), (5, 10, C('#e8b030')), (10.5, 7, C('#e8742a')), (7.5, 10.5, C('#c0302a'))):
        els += chunk(x, 3, z, 1, 0.5, 1, c, 45)
    return els

def oatmeal_strawberries(n):
    P = Pal('farm_and_charm:oatmeal_with_strawberries'); oat, berry = C('#efe6d2'), C('#d02a34')
    top = layer(dgrad(oat, 1.04, 0.9), scatter([C('#d8ccb0'), C('#fbf8f2')], 3))
    els = BW() + surface(oat) + dome(8, 8, 7, 7, 1, top, vgrad(oat, 1.0, 0.85), tiers=2, y0=3.25, step=1)
    for x, z, r in ((6, 6, 22.5), (8.5, 6.5, -22.5), (7.25, 8.5, 0)):                  # strawberry halves, seeds and calyx
        o = (x + 0.875, 4.25, z + 0.75)
        els += [el((x, 4.25, z), (x + 1.75, 5.25, z + 1.5), up=layer(dgrad(lit(berry, 1.1), 1.1, 0.9), dots(C('#f6e08a'), [(0, 1)])),
                   side=vgrad(berry, 1.05, 0.78), rot=(r, o)),
                el((x + 0.25, 4.25, z + 0.25), (x + 1.5, 5.75, z + 1.25), up=flat(berry), side=vgrad(berry, 1.0, 0.8), rot=(r, o)),
                el((x + 0.5, 5.75, z + 0.5), (x + 1.25, 6, z + 1), up=flat(GREEN_HI), side=flat(GREEN), rot=(r, o))]
    drip = dict(up=flat(oat), side=vgrad(oat, 1.0, 0.85))                              # porridge spilling over the rim
    els += [el((9, 3.75, 11.5), (11, 4.25, 13.25), **drip), el((9.5, 2, 13), (10.5, 4, 13.25), **drip), el((10.5, 3, 13), (11, 4, 13.25), **drip)]
    return els

RECIPES = {
    'farm_and_charm:bacon_with_eggs': bacon_with_eggs,
    'farm_and_charm:barley_patties_with_potatoes': barley_patties,
    'farm_and_charm:beef_patty_with_vegetables': beef_patty,
    'farm_and_charm:lamb_with_corn': lamb_with_corn,
    'farm_and_charm:sausage_with_oat_patty': sausage_oat,
    'farm_and_charm:chicken_wrapped_in_bacon': chicken_bacon_roll,
    'farm_and_charm:pasta_with_onion_sauce': pasta_onion,
    'farm_and_charm:cooked_cod': cooked_cod,
    'farm_and_charm:cooked_salmon': cooked_salmon,
    'farm_and_charm:barley_soup': barley_soup,
    'farm_and_charm:onion_soup': onion_soup,
    'farm_and_charm:potato_soup': potato_soup,
    'farm_and_charm:simple_tomato_soup': simple_tomato_soup,
    'farm_and_charm:corn_grits': corn_grits,
    'farm_and_charm:farmer_salad': farmer_salad,
    'farm_and_charm:goulash': goulash,
    'farm_and_charm:oatmeal_with_strawberries': oatmeal_strawberries,
    'farm_and_charm:roasted_chicken': roasted_chicken,
    'farm_and_charm:nettle_tea_cup': nettle_tea,
    'farm_and_charm:ribwort_tea_cup': ribwort_tea,
    'farm_and_charm:strawberry_tea_cup': strawberry_tea,
}
