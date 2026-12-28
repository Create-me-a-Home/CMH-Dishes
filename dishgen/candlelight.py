"""Candlelight dishes: porcelain plates and bowls."""
from .parts import *
from .natural import lay, PLATE

PL = lambda: porcelain_plate(PORCELAIN)
BW = lambda: porcelain_bowl(PORCELAIN)
GREEN, GREEN_HI = C('#3f7d34'), C('#6fae4a')

def herb(x, z, y, rot=0, col=GREEN, hi=GREEN_HI):  # a small sprig: two leaflets
    return leaf(x, z, 1.5, 0.75, y, col, rot, hi) + leaf(x + 0.5, z + 0.6, 1.25, 0.75, y + 0.1, hi, rot + 45 if rot <= 0 else rot - 45, col)

# ------------------------------------------------------------------ plates
def beef_tartare(n):
    P = Pal('candlelight:beef_tartare'); red, pink, fleck = P('#a8283a'), P('#d86070'), C('#f2d2c8')
    yolk = C('#f2a81c')
    top = layer(dgrad(red, 1.08, 0.92), speckle([pink, fleck], [(0, 1), (2, 0, 1), (3, 3), (1, 4, 1), (4, 2)]))
    side = layer(vgrad(red, 1.0, 0.8), speckle([pink, fleck], [(1, 0), (3, 1, 1), (0, 2)]))
    els = PL() + disc(8, 7.5, 5, 5, 1, 3.5, top, side)                       # ring-moulded tartare
    els += disc(7.75, 7.25, 2, 2, 3.5, 4, layer(dgrad(yolk, 1.12, 0.9), speckle([lit(yolk, 1.3, 0.5)], [(0, 0)])), vgrad(yolk), cut=0)
    els += [el((x, 3.5, z), (x + 0.5, 3.75, z + 0.5), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((6.25, 6.25), (9.25, 7.5), (7, 9.25))]
    els += leaf(4.5, 10, 2.5, 1.25, 1, P('#3c7a34'), 22.5) + leaf(9, 10.25, 2.5, 1.25, 1, P('#5f9e44'), -22.5)
    return els

def beef_mushroom_wine(n):
    P = Pal('candlelight:beef_with_mushroom_in_wine_and_potatoes')
    wine, beef, potato, cap, flesh = C('#5a1a2a'), P('#6b3a28'), P('#e3b04a'), P('#8a6a4a'), C('#e6dcc6')
    els = PL() + pool(4, 4.5, 12, 11.5, 1, wine)
    for x, z, r in ((5, 5.5, 22.5), (8.5, 6.5, 0), (6.5, 8.5, -22.5)):
        els += chunk(x, 1.25, z, 2, 1.5, 2, beef, r, top=layer(dgrad(beef, 1.15, 0.9), grill(sh(beef, 0.7), 3)))
    for x, z in ((10, 8.5), (4.25, 9.25)):
        els += dome(x, z, 2.25, 2.25, 1.5, layer(dgrad(potato, 1.12, 0.9), speckle([sh(potato, 0.7)], [(0, 1), (1, 0)])), vgrad(potato, 1.0, 0.82), tiers=2, y0=1.25, step=0.5)
    for x, z in ((10.5, 5), (7.75, 10.25)):   # button mushroom halves: brown cap over pale flesh
        els += [el((x, 1.25, z), (x + 1.75, 2.25, z + 1.25), up=dgrad(cap, 1.15, 0.9), side=rows([cap, flesh, flesh, sh(flesh, 0.85)]))]
    return els

def chicken_teriyaki(n):
    P = Pal('candlelight:chicken_teriyaki')
    rice, glaze, glaze_hi, scallion = C('#f3f0e6'), P('#b2431a'), P('#e07a3a'), P('#4f9a3a')
    els = PL() + pool(4, 4.5, 12, 11.5, 1, sh(glaze, 0.6))
    for x, y, z, r in ((4.5, 1.25, 5.5, 22.5), (7.5, 1.25, 5, -22.5), (9.5, 1.25, 7, 45), (5, 1.25, 8.5, 0), (8, 1.25, 8.5, 22.5),
                       (6.5, 2.5, 6.5, -22.5), (7.5, 2.5, 8, 45)):
        els += chunk(x, y, z, 2, 1.25, 1.5, glaze, r, top=layer(dgrad(glaze_hi, 1.1, 0.85), speckle([C('#fff6e0')], [(0, 0), (1, 1)])),
                     side=vgrad(glaze, 1.05, 0.75))
    els += [el((x, y, z), (x + 0.75, y + 0.5, z + 0.75), up=layer(flat(lit(scallion, 1.2)), speckle([C('#e8f0c0')], [(0, 0)])), side=flat(scallion))
            for x, y, z in ((6.5, 3.75, 7), (8.25, 3.75, 8.75), (9.75, 2.5, 6.25), (5, 2.5, 10))]
    return els

def chicken_with_vegetables(n):
    P = Pal('candlelight:chicken_with_vegetables')
    meat, mark = C('#d9a066'), C('#8a5428')
    els = PL() + chunk(4.5, 1, 4.5, 5.5, 1.75, 3.5, meat, 22.5, top=layer(dgrad(lit(meat, 1.1), 1.08, 0.9), grill(mark, 3)), side=vgrad(meat, 1.0, 0.75))
    for (x, z), col in zip(((9.5, 8), (10.75, 9.5), (8.5, 10), (6, 10.5), (11, 6.5), (5, 9)),
                           (P('#c0302a'), P('#e07a2a'), P('#e8c040'), P('#c0302a'), P('#e8c040'), P('#e07a2a'))):
        els += chunk(x, 1, z, 1.25, 1.25, 1.25, col)
    els += dome(10.5, 11.25, 2, 1.75, 1.5, layer(dgrad(GREEN_HI, 1.1, 0.85), speckle([GREEN], [(0, 1)])), vgrad(GREEN, 1.0, 0.8), tiers=2, y0=1, step=0.5)
    return els

def fillet_steak(n):
    P = Pal('candlelight:fillet_steak')
    crust, sear, pink, edge_ = C('#5e2e20'), C('#3a1c14'), P('#d0606a'), C('#8a4030')
    tomato = P('#c0262a')
    els = PL() + disc(6.5, 7.5, 4.5, 4.5, 1, 3.5, layer(dgrad(C('#74382a'), 1.1, 0.9), hatch(sear, 3)), vgrad(crust, 1.05, 0.8))
    # the cut half lies beside it, pink inside
    els += disc(10.25, 9.25, 4, 2.25, 1, 2.25, layer(flat(pink), ringfill(edge_, pink), speckle([lit(pink, 1.2)], [(1, 1)])),
                vgrad(crust, 1.0, 0.8), cut=0.5, rot=-22.5)
    els += disc(6.5, 7.5, 1.75, 1.5, 3.5, 4, layer(flat(C('#f2dc8a')), speckle([GREEN], [(0, 0)])), flat(C('#e0c870')), cut=0)  # herb butter
    els += dome(4.5, 11, 1.75, 1.75, 1.25, dgrad(tomato, 1.15, 0.85), vgrad(tomato), tiers=2, y0=1, step=0.25)
    els += dome(6.5, 11.5, 1.75, 1.75, 1.25, dgrad(tomato, 1.15, 0.85), vgrad(tomato), tiers=2, y0=1, step=0.25)
    els += herb(10, 5, 1, 22.5)
    return els

def harvest_plate(n):
    P = Pal('candlelight:harvest_plate')
    corn, carrot, tomato, lettuce, lettuce2 = C('#f4d23a'), P('#e8742a'), P('#c0302a'), P('#7fbf3a'), P('#4f8f2a')
    els = PL()
    # leaves spill over the rim
    els += leaf(1.5, 4, 4, 2.5, 1.25, lettuce, 22.5) + leaf(10.5, 2, 4, 2.5, 1.25, lettuce2, -22.5) + leaf(11, 10.5, 3.5, 2.5, 1.25, lettuce, 45)
    kern = layer(flat(corn), hatch(C('#c89a18'), 2), speckle([C('#fff0a0')], [(0, 0), (1, 2)]))
    els += [el((4.5, 1.25, 5.5), (6.25, 3, 10), up=kern, side=kern, north=flat(C('#e8e0a0')), south=flat(C('#e8e0a0')),
               rot=(22.5, (5.4, 1.25, 7.75)))]                                     # a piece of corn cob
    for x, z, r in ((7, 4.5, -22.5), (7.5, 5.5, 22.5)):
        els += chunk(x, 1.25, z, 4, 1, 1, carrot, r, top=layer(flat(carrot), stripes_v(sh(carrot, 0.85), 2)))
        els += [el((x + 4, 1.5, z + 0.25), (x + 5.25, 1.75, z + 0.75), up=flat(GREEN_HI), side=flat(GREEN), rot=(r, (x + 2, 1.25, z + 0.5)))]
    els += dome(9.5, 9, 2.5, 2.5, 2, dgrad(tomato, 1.15, 0.85), vgrad(tomato, 1.0, 0.8), tiers=2, y0=1.25, step=0.5)
    els += [el((9.75, 3.25, 9), (10.25, 3.75, 9.5), up=flat(GREEN), side=flat(GREEN))]
    els += dome(7, 9.75, 2.5, 2.25, 1.75, layer(dgrad(C('#e6c27a'), 1.1, 0.9), speckle([C('#b88a3a')], [(0, 1)])), vgrad(C('#d8b06a')), tiers=2, y0=1.25, step=0.5)
    return els

def roastbeef_carrots(n):
    P = Pal('candlelight:roastbeef_with_glazed_carrots')
    pink, bark, carrot = P('#e07070'), C('#7a4434'), P('#e8742a')
    els = PL() + pool(8, 6, 12, 11, 1, C('#4a2416'))
    for k, (x, z, r) in enumerate(((7.25, 4.5, -22.5), (7.75, 6.25, 0), (8.25, 8, 22.5))):   # fanned slices, pink centre
        els += [el((x, 1.25 + 0.4 * k, z), (x + 4, 1.65 + 0.4 * k, z + 3.5), up=layer(flat(pink), ringfill(bark, pink), speckle([lit(pink, 1.2)], [(2, 1)])),
                   side=flat(bark), rot=(r, (x + 2, 1, z + 1.75)) if r else None)]
    for x, z, r in ((3.5, 5.5, 22.5), (4, 7.5, 0), (3.75, 9.5, -22.5)):            # glazed carrots, glossy
        els += chunk(x, 1, z, 3.5, 1, 1.25, carrot, r, top=layer(flat(lit(carrot, 1.1)), speckle([C('#fff0d0')], [(1, 0)]), stripes_v(sh(carrot, 0.85), 3)))
    els += herb(4.5, 11, 1, 22.5)
    return els

def roasted_lamb(n):
    P = Pal('candlelight:roasted_lamb_with_lettuce')
    crust, pink, bone, lettuce = P('#7a4a2e'), P('#c87a7a'), C('#efe6d2'), P('#7fbf4a')
    els = PL() + leaf(3.5, 4, 5, 3, 1, lettuce, 22.5) + leaf(7.5, 8.5, 5, 3, 1, P('#4f8f2a'), -22.5) + leaf(4, 9, 4, 2.5, 1, lettuce, 45)
    for k, x in enumerate((5, 7.25, 9.5)):   # a rack of three cutlets, bones up
        els += [el((x, 1.25, 6), (x + 2, 3.75, 9), up=layer(dgrad(crust, 1.1, 0.9), speckle([sh(crust, 0.7)], [(0, 1)])),
                   side=layer(vgrad(crust, 1.0, 0.8)), east=layer(flat(pink), ringfill(crust, pink)), rot=(-22.5, (x + 1, 1.25, 7.5), 'z')),
                el((x + 0.6, 3.25, 6.9), (x + 1.4, 6.25, 7.7), up=flat(bone), side=vgrad(bone, 1.0, 0.85), rot=(-22.5, (x + 1, 1.25, 7.5), 'z'))]
    return els

def omelet(n):
    P = Pal('candlelight:omelet')
    egg, brown, tomato = P('#f2c860'), P('#c88a30'), P('#c8302a')
    egg = C('#f6cc58'); brown = C('#c8862c')
    top = layer(dgrad(egg, 1.1, 0.92), speckle([brown], [(1, 1), (4, 0), (6, 2), (2, 3), (9, 1)]))
    side = layer(vgrad(egg, 1.0, 0.8), edge(lit(egg, 1.15), 'n'))
    # half-moon: the straight fold to the north, the rounded belly to the south (the front)
    els = PL() + [el((3.5, 1, 4.5), (12.5, 2.75, 7), up=layer(flat(lit(egg, 1.05)), edge(brown, 's')), side=side),          # fold ridge
                  el((4, 1, 7), (12, 2.5, 9.5), up=top, side=side),
                  el((5, 1, 9.5), (11, 2.25, 10.75), up=top, side=side),
                  el((6.5, 1, 10.75), (9.5, 2, 11.5), up=top, side=side)]
    for x, z in ((2.5, 9.5), (3.5, 11)):                                      # tomato wedges
        els += chunk(x, 1, z, 1.5, 1, 1, tomato, 0, top=layer(flat(tomato), speckle([C('#f2b8a0')], [(0, 0)])))
    els += [el((x, 2.5, z), (x + 0.5, 2.75, z + 1.5), up=flat(GREEN_HI), side=flat(GREEN), rot=(22.5, (x, 2.5, z))) for x, z in ((6, 7.5), (8.5, 8), (10, 7.25))]
    return els

def salmon_white_wine(n):
    P = Pal('candlelight:salmon_on_white_wine')
    salmon, fat, skin, sauce = P('#f0886a'), C('#fad8c8'), C('#5a5a60'), C('#efe6c8')
    els = PL() + pool(3.5, 5, 12.5, 12, 1, sauce, up=layer(dgrad(sauce, 1.04, 0.95), speckle([C('#c8c070')], [(2, 2), (6, 4)])))
    top = layer(dgrad(salmon, 1.1, 0.9), grill(fat, 3))
    els += [el((4.5, 1.25, 6), (11, 3, 9.5), up=top, side=rows([lit(salmon, 1.1), salmon, salmon, skin]), rot=(22.5, (7.75, 1.25, 7.75)))]
    els += disc(10.75, 10.75, 2, 2, 1.25, 1.75, layer(flat(C('#f4e05a')), ringfill(C('#e8c020'), C('#fbf2a0'))), flat(C('#e8c020')), cut=0)
    els += herb(5, 10, 1.25, -22.5, P('#3f7d34'), P('#6fae4a'))
    return els

def tropical_fish(n):
    P = Pal('candlelight:tropical_fish_supreme')
    banana, skin, flesh = P('#3f9a3a'), P('#e06030'), C('#f6eadc')
    els = PL() + leaf(2.5, 5, 9.5, 5, 1, banana, 22.5, lit(banana, 1.3))
    top = layer(dgrad(skin, 1.12, 0.88), grill(sh(skin, 0.75), 4), speckle([C('#ffd2a0')], [(1, 0), (3, 1)]))
    els += [el((6, 1.25, 6), (11.5, 2.75, 9), up=top, side=rows([skin, flesh, flesh, sh(flesh, 0.85)]), rot=(-22.5, (8.75, 1, 7.5)))]
    els += [el((11.5, 1.25, 9.5), (13, 2, 10.75), up=layer(flat(C('#8fcf3a')), ringfill(C('#3f8a24'), C('#b8e070'))), side=flat(C('#3f8a24')))]  # lime
    els += chunk(4.5, 1.25, 10, 1.25, 0.75, 2, P('#c8302a'), 22.5)                     # red chili
    return els

def khinkali_piece():
    dough, mid, pleat, hi = C('#e2c98c'), C('#c4a56c'), C('#a78045'), C('#efe7b4')
    side_lo = layer(vgrad(dough, 1.04, 0.86), stripes_v(pleat, 2, 1), bottom_shade(0.78))
    side_hi = layer(vgrad(dough, 1.08, 0.94), stripes_v(mid, 2, 0))
    top = layer(dgrad(hi, 1.0, 0.92), dots(mid, [(0, 0), (4, 0), (0, 3), (4, 3)]))
    knot = layer(vgrad(C('#b98d4c'), 1.12, 0.85), edge(lit(C('#c9a060'), 1.15), 'n'))
    return [el((-2.5, 0, -2), (2.5, 2, 2), up=top, side=side_lo),
            el((-2, 0, -2.5), (2, 2, -2), up=top, side=side_lo), el((-2, 0, 2), (2, 2, 2.5), up=top, side=side_lo),
            el((-1.5, 2, -1.5), (1.5, 3.5, 1.5), up=dgrad(hi, 1.02, 0.94), side=side_hi),
            el((-0.75, 3.5, -0.75), (0.75, 4.5, 0.75), up=knot, side=knot),
            el((-0.5, 4.5, -0.5), (0.5, 5.25, 0.5), up=knot, side=knot, rot=(45, (0, 0, 0)))]

def khinkali(n): return PL() + lay(khinkali_piece, 'candlelight.khinkali', PLATE, 1, n, pile=3, rest=0.75)   # the 4th nestles on the other three

# ------------------------------------------------------------------ bowls (contents from y = 1.5, rim at 4)
def surface(col, extra=()):
    return [el((4, 1.5, 4), (12, 3.25, 12), up=layer(dgrad(col, 1.06, 0.94), *extra))]

def mushroom_soup(n):
    P = Pal('candlelight:mushroom_soup')
    soup, cream = C('#5a3a1a'), P('#aa712e')
    els = BW() + surface(soup, (speckle([cream], [(2, 2), (3, 2), (4, 3), (4, 4), (3, 5), (2, 4), (5, 2), (6, 3)]),
                                speckle([C('#3a220e')], [(1, 6), (6, 6), (5, 1), (0, 3)])))
    flesh, skin = C('#e2d0aa'), C('#8a5a2e')
    for f, t, r in (((4.75, 3.25, 8.5), (6.75, 3.6, 9.75), 22.5), ((9.25, 3.25, 9.5), (10.75, 3.6, 10.75), 0)):
        els += [el(f, t, up=layer(dgrad(flesh, 1.05, 0.95), edge(skin, 'n')), side=flat(sh(flesh, 0.85)), north=flat(skin),
                   rot=(r, (f[0] + 1, f[1], f[2] + 0.6)) if r else None)]
    cap, cap_hi, gill = C('#b8875a'), C('#d6a878'), C('#efe2c4')    # a whole cap breaking the surface, pale under the rim
    els += [el((7, 3.25, 5.75), (9.75, 4, 8.5), up=dgrad(cap, 1.1, 0.9), side=rows([cap, gill, gill])),
            el((7.5, 4, 6.25), (9.25, 4.6, 8), up=layer(dgrad(cap_hi, 1.1, 0.9), speckle([C('#f4dcb4')], [(0, 0)])), side=vgrad(cap, 1.1, 0.95))]
    leaf_c = P('#3c713e')
    els += leaf(3.25, 5, 2.5, 1.25, 4, leaf_c, -22.5, P('#5f9e4c')) + leaf(3.5, 6.5, 2, 1, 4, P('#5f9e4c'), 22.5, leaf_c)
    return els

def tomato_soup(n):
    P = Pal('candlelight:tomato_soup')
    soup, cream = P('#c8401e'), C('#f6f0e2')
    els = BW() + surface(soup, (speckle([lit(soup, 1.2)], [(1, 1), (6, 5)]),))
    # a raised cream swirl: an open square spiral of thin strips, then the centre drop
    cr = dict(up=flat(cream), side=flat(sh(cream, 0.85)))
    for f, t in (((6, 6), (10, 6.5)), ((9.5, 6.5), (10, 10)), ((6.5, 9.5), (9.5, 10)), ((6, 7.5), (6.5, 10)), ((6.5, 7.5), (8.5, 8)), ((8, 8), (8.5, 8.75))):
        els += [el((f[0], 3.25, f[1]), (t[0], 3.5, t[1]), **cr)]
    els += leaf(7, 7.25, 2, 1, 3.25, P('#3f8a3a'), 45, P('#6fae4a'))
    for x, z in ((5, 9.5), (10, 5.5)):   # croutons
        els += chunk(x, 3.25, z, 1, 0.75, 1, C('#d8a050'))
    return els

def heap(col, hi, w=8, h=2.5, pts=()):
    """A mound rising out of the bowl (salads, ragù)."""
    return dome(8, 8, w, w, h, layer(dgrad(col, 1.08, 0.9), speckle([hi, sh(col, 0.7)], pts)), vgrad(col, 1.0, 0.8), tiers=3, y0=3, step=1)

def beetroot_salad(n):
    P = Pal('candlelight:beetroot_salad')
    beet, beet_hi, beet_d = P('#a8203a'), P('#d04a64'), P('#6a1024')
    els = BW() + surface(beet_d) + heap(beet, beet_hi, 7, 2.5, [(0, 1), (2, 3, 1), (4, 0), (5, 4), (1, 5, 1), (3, 2)])
    els += [el((5, 4, 4.5), (6, 7, 5.5), up=flat(P('#5f9e4c')), side=vgrad(P('#2f6b2a'), 1.1, 0.8), rot=(-22.5, (5.5, 4, 5), 'z')),
            el((5.5, 5.5, 5), (7.5, 6, 6), up=flat(P('#5f9e4c')), side=flat(P('#2f6b2a')), rot=(22.5, (5.5, 5.5, 5.5), 'z'))]
    return els

def salad(n):
    P = Pal('candlelight:salad')
    l1, l2, tomato, egg = P('#8fcf4a'), P('#4f8f2a'), P('#c8302a'), C('#fbf6e6')
    els = BW() + surface(l2) + heap(l1, l2, 8, 2, [(0, 0, 1), (2, 2, 1), (5, 1, 1), (3, 5, 1), (6, 4, 1), (1, 3)])
    for x, z, r in ((3.5, 6, 22.5), (9.5, 3.5, -22.5), (10, 10, 45)):
        els += leaf(x, z, 3, 1.75, 4.25, l1, r, l2)
    for x, z in ((6, 6.5), (9, 8.5)):
        els += chunk(x, 4.75, z, 1.25, 1, 1.5, tomato, 22.5)
    els += disc(7.5, 9.5, 2, 2, 4.75, 5.25, layer(flat(egg), ringfill(egg, C('#f2b62a'), 1)), flat(egg), cut=0)
    return els

def bolognese(n):
    P = Pal('candlelight:bolognese')
    ragu, meat, fat = P('#7a1420'), P('#4a0a12'), C('#c8502a')
    els = BW() + surface(ragu) + heap(ragu, fat, 7, 1.5, [(0, 0), (2, 1, 1), (4, 3, 1), (1, 4), (5, 2), (3, 5, 1), (6, 5)])
    els += leaf(4.5, 5, 2.5, 1.25, 4.5, P('#3f7d34'), -22.5, P('#6fae4a')) + leaf(5.5, 4.25, 2, 1, 4.6, P('#6fae4a'), 22.5, P('#3f7d34'))
    return els

def nest(col, light, dark, w=8, h=2, y0=3):
    """Pasta: a low rounded nest with strands, and loose strands curling over the top."""
    els = dome(8, 8, w, w, h, layer(flat(col), strands(col, light, dark)), layer(vgrad(col, 1.0, 0.85), stripes_v(dark, 2)), tiers=2, y0=y0, step=0.75)
    top = y0 + h
    for x, z, r, L in ((5, 6, 22.5, 5), (6, 8.5, -22.5, 5.5), (7.5, 5, 45, 4), (5.5, 10, 0, 4.5)):
        els += [el((x, top, z), (x + L, top + 0.5, z + 0.5), up=flat(light), side=flat(dark), rot=(r, (x + L / 2, top, z + 0.25)))]
    return els

def pasta_bolognese(n):
    P = Pal('candlelight:pasta_with_bolognese')
    pasta, sauce = P('#f0d28a'), P('#b0201c')
    els = BW() + surface(sh(pasta, 0.9)) + nest(pasta, lit(pasta, 1.1), sh(pasta, 0.82))
    els += dome(8, 7.5, 3.5, 3.5, 1.25, layer(dgrad(sauce, 1.1, 0.88), speckle([sh(sauce, 0.6)], [(0, 1), (2, 2)])), vgrad(sauce), tiers=2, y0=5.5, step=0.75)
    els += leaf(8.5, 6.5, 1.75, 0.75, 6.75, P('#3f8a34'), 22.5, P('#6fae4a'))
    els += [el((x, 5.5, z), (x + 0.5, 5.75, z + 0.5), up=flat(C('#fbf4dc')), side=flat(C('#e8dcb8'))) for x, z in ((5.5, 9), (10, 9.5), (6, 5.5))]
    return els

def pasta_lettuce(n):
    P = Pal('candlelight:pasta_with_lettuce')
    pasta, l1, l2 = P('#f0d48a'), P('#8fcf4a'), P('#4f8f2a')
    els = BW() + surface(sh(pasta, 0.9)) + nest(pasta, lit(pasta, 1.1), sh(pasta, 0.82))
    for x, z, y, r in ((5, 5, 5, 22.5), (8.5, 9, 4.75, -22.5), (9, 5.5, 5.25, 45), (5.5, 9.5, 4.5, 0)):
        els += leaf(x, z, 2.5, 1.5, y, l1 if r else l2, r, l2)
    return els

def pasta_mozzarella(n):
    P = Pal('candlelight:pasta_with_mozzarella')
    pasta = P('#f0c060')
    els = BW() + surface(sh(pasta, 0.9)) + nest(pasta, lit(pasta, 1.1), sh(pasta, 0.82))
    for x, z, y in ((6, 6.5, 5.25), (9, 7, 5.5), (7.5, 9.25, 5.25), (10, 9.5, 4.5)):   # mozzarella balls
        els += dome(x, z, 1.75, 1.75, 1.25, layer(dgrad(C('#fbfaf2'), 1.0, 0.9), speckle([C('#ffffff')], [(0, 0)])), vgrad(C('#eeece0'), 1.0, 0.85), tiers=2, y0=y, step=0.25)
    els += leaf(5, 8.5, 2, 1, 5.5, P('#3f8a34'), 22.5, P('#6fae4a'))
    return els

def chicken_alfredo(n):
    P = Pal('candlelight:chicken_alfredo')
    pasta, cream, chicken = P('#f0d890'), C('#f6f0de'), P('#d0702a')
    els = BW() + surface(cream) + nest(pasta, cream, sh(pasta, 0.85))
    for x, z, r in ((5.5, 6, 22.5), (7.5, 7.5, -22.5), (8, 5, 45)):
        els += chunk(x, 5.25, z, 3, 0.75, 1.25, chicken, r, top=layer(dgrad(lit(chicken, 1.1), 1.1, 0.9), grill(sh(chicken, 0.7), 3)))
    els += [el((x, 5.5, z), (x + 0.5, 5.75, z + 0.5), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((6, 9), (9.5, 9.5), (10, 6.5))]
    return els

def chocolate_mousse(n):
    P = Pal('candlelight:chocolate_mousse')
    mousse, cream, wafer = P('#3a1a10'), C('#fbf6ec'), P('#6a3418')
    els = BW() + surface(mousse, (speckle([lit(mousse, 1.4)], [(2, 2), (5, 4)]),))
    els += dome(8, 8, 6, 6, 1.25, layer(dgrad(mousse, 1.12, 0.9), speckle([lit(mousse, 1.5)], [(1, 1), (3, 2)])), vgrad(mousse), tiers=2, y0=3.25, step=1)
    els += dome(8.5, 8.5, 3, 3, 1.75, dgrad(cream, 1.0, 0.9), vgrad(cream, 1.0, 0.86), tiers=3, y0=4.5, step=0.5)       # cream rosette
    els += [el((6, 4.5, 6.5), (7, 8.5, 7.5), up=flat(lit(wafer, 1.2)), side=layer(vgrad(wafer, 1.1, 0.85), rows([lit(wafer, 1.2)])),
               rot=(-22.5, (6.5, 4.5, 7), 'z'))]                                                                    # a chocolate wafer stuck in
    return els

RECIPES = {
    'candlelight:beef_tartare': beef_tartare,
    'candlelight:beef_with_mushroom_in_wine_and_potatoes': beef_mushroom_wine,
    'candlelight:chicken_teriyaki': chicken_teriyaki,
    'candlelight:chicken_with_vegetables': chicken_with_vegetables,
    'candlelight:fillet_steak': fillet_steak,
    'candlelight:harvest_plate': harvest_plate,
    'candlelight:roastbeef_with_glazed_carrots': roastbeef_carrots,
    'candlelight:roasted_lamb_with_lettuce': roasted_lamb,
    'candlelight:omelet': omelet,
    'candlelight:salmon_on_white_wine': salmon_white_wine,
    'candlelight:tropical_fish_supreme': tropical_fish,
    'candlelight:khinkali': khinkali,
    'candlelight:mushroom_soup': mushroom_soup,
    'candlelight:tomato_soup': tomato_soup,
    'candlelight:beetroot_salad': beetroot_salad,
    'candlelight:salad': salad,
    'candlelight:bolognese': bolognese,
    'candlelight:pasta_with_bolognese': pasta_bolognese,
    'candlelight:pasta_with_lettuce': pasta_lettuce,
    'candlelight:pasta_with_mozzarella': pasta_mozzarella,
    'candlelight:chicken_alfredo': chicken_alfredo,
    'candlelight:chocolate_mousse': chocolate_mousse,
}
