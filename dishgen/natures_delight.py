"""Nature's Delight dishes: light raw wood ware; coconut and island dishes."""
from .parts import *
from .natural import PLATE
from .farm_and_charm import wood_plate, wood_bowl, surface
from .candlelight import nest
from .bakery import place, wedge, GREEN, GREEN_HI

RAW = dict(floor=C('#b48c5e'), rim=C('#d6b484'), grain=C('#9a7448'), side=C('#c09a68'), inner=C('#a8845a'))
PL = lambda: wood_plate(RAW)
BW = lambda: wood_bowl(RAW)
COCO = C('#f6f2e8')

def alfredo_pasta(n):
    cream = C('#f0e0b0')
    els = PL() + nest(cream, C('#fbf4dc'), C('#c8b080'), w=9, h=2, y0=1)
    els += [el((x, 3, z), (x + 0.5, 3.25, z + 0.5), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((6, 6.5), (8.5, 7.5), (7, 9), (9.5, 9.5))]
    return els + [el((x, 3, z), (x + 0.25, 3.25, z + 0.25), up=flat(C('#3a3530')), side=flat(C('#3a3530'))) for x, z in ((7.5, 6), (9, 8.75))]

def cocada_piece():
    """A rough mound of grated coconut, its tips toasted."""
    top = layer(dgrad(COCO, 1.02, 0.92), scatter([C('#e2c08a'), C('#fffdf6')], 2))
    side = layer(vgrad(COCO, 1.0, 0.86), speckle([C('#d8b078')], [(0, 1), (2, 0)]))
    return [el((-1.5, 0, -1.25), (1.5, 1, 1.25), up=top, side=side), el((-1.25, 0, -1.5), (1.25, 1, 1.5), up=top, side=side),
            el((-1, 1, -1), (1, 1.75, 1), up=top, side=side), el((-0.5, 1.75, -0.5), (0.5, 2.25, 0.5), up=flat(C('#e8c890')), side=flat(C('#d8a868')))]

def cocada(n): return place(cocada_piece, n, PL, 1, area=PLATE)

def coconut_bread_piece():
    crust, crumb = C('#a8682e'), C('#f2e6cc')
    top = layer(dgrad(crust, 1.1, 0.9), speckle([COCO], [(0, 0), (2, 1), (4, 0), (1, 1)]))
    return [el((-2.5, 0, -1.5), (2.5, 2, 1.5), up=top, side=vgrad(crust, 1.05, 0.8), east=layer(ringfill(crust, crumb), dots(sh(crumb, 0.9), [(1, 1)]))),
            el((-2.25, 2, -1), (2.25, 2.75, 1), up=top, side=vgrad(crust, 1.1, 0.85), east=flat(crumb))]

def coconut_bread(n): return place(coconut_bread_piece, n, PL, 1, area=PLATE)

def coconut_pancakes(n):
    cake, edge_c = C('#f4ead2'), C('#d8a860')
    els = PL()
    for k, (dx, dz) in enumerate(((0, 0), (0.25, -0.25), (-0.25, 0.25))):                 # three pancakes, a little askew
        els += disc(8 + dx, 8 + dz, 7, 7, 1 + k * 0.75, 1.75 + k * 0.75, dgrad(cake, 1.05, 0.94), layer(vgrad(edge_c, 1.05, 0.85), edge(cake, 'n')), cut=1.5)
    els += disc(8, 8, 3, 3, 3.25, 3.5, layer(flat(C('#e8b04a')), dots(C('#fff0b0'), [(0, 0)])), flat(C('#c88a2a')), cut=0.5)   # a pool of syrup
    els += [el((x, 3.25, z), (x + 0.75, 3.5, z + 0.25), up=flat(COCO), side=flat(COCO)) for x, z in ((5.5, 6.5), (10, 9), (6.5, 10), (9.5, 5.5))]
    return els

def fafaru(n):
    """Raw fish in pieces with lime and a little carrot, the marinade around."""
    fish, lime, carrot = C('#f2dcd0'), C('#8ac83a'), C('#e8802a')
    els = PL() + pool(4, 4.5, 12, 11.5, 1, C('#e8e0c0'))
    for x, z, r in ((4.5, 5, 22.5), (7, 5.5, 0), (9.5, 5, -22.5), (5.5, 8, 0), (8.25, 8.25, 22.5)):
        els += chunk(x, 1.25, z, 1.75, 1.25, 1.5, fish, r, top=layer(dgrad(fish, 1.06, 0.92), stripes_v(C('#e8b8a8'), 2)))
    els += disc(10.75, 9.5, 2.5, 2.5, 1.25, 1.75, layer(ringfill(C('#4a8a2a'), lime), dots(C('#d8f0a0'), [(1, 1)])), flat(C('#4a8a2a')), cut=0.5)
    els += chunk(4.5, 1.25, 10.5, 1, 0.75, 1, carrot, 22.5) + chunk(7.5, 1.25, 11, 1, 0.75, 1, carrot)
    return els + leaf(10.5, 4.5, 2, 1, 1.25, GREEN, -22.5, GREEN_HI)

def manakish_slice(n):
    """Flatbread with za'atar and oil: low, olive-green speckled top, a puffed rim."""
    dough = C('#d8a868')
    top = layer(dgrad(C('#c89a58'), 1.1, 0.9), speckle([C('#6a7028'), C('#4a5a20'), C('#e0b050')], [(0, 1), (1, 3, 1), (2, 2), (3, 0), (1, 0, 2), (2, 4)]))
    cut = rows([C('#8a7a34'), dough])
    def piece():
        rim = layer(flat(lit(dough, 1.08)), stripes_v(sh(dough, 0.85), 2))
        return wedge(1, top, cut, vgrad(dough, 1.05, 0.85)) + [el((-2.25, 0, -2.75), (2.25, 1.5, -2), up=rim, side=rim)]
    return place(piece, n, PL, 1, arc=True, area=PLATE)

def sweet_and_savory_saute(n):
    els = BW() + surface(C('#c8702a'))
    cols = (C('#e8862a'), C('#f2ead8'), C('#7a2a6a'), C('#e8862a'), C('#5a9a3a'), C('#f2ead8'), C('#7a2a6a'))
    for k, (x, y, z) in enumerate(((5, 3.25, 5), (7.5, 3.25, 4.75), (9.5, 3.25, 6), (5.5, 3.25, 8), (8, 3.25, 7.5), (9.75, 3.25, 9), (6.5, 4.25, 6.5))):
        els += chunk(x, y, z, 1.5, 1, 1.5, cols[k], 22.5 if k % 2 else 0)
    return els + leaf(5, 9.5, 2, 1, 4.25, GREEN, 22.5, GREEN_HI)

def turnip_tagine(n):
    stew = C('#a8582a')
    els = BW() + surface(stew, (scatter([C('#d8842a')], 3),))
    turnip, purple = C('#f2ecf0'), C('#a85aa0')
    for x, z, r in ((5, 5.5, 22.5), (8.5, 6, -22.5), (6.5, 9, 0)):                       # turnip wedges, the purple shoulder up
        els += [el((x, 3, z), (x + 1.75, 4.75, z + 1.5), up=layer(dgrad(turnip, 1.04, 0.94), dots(purple, [(0, 0)])), side=rows([purple, turnip]), rot=(r, (x + 0.875, 3, z + 0.75)))]
    els += chunk(9.5, 3.25, 9, 1.25, 0.75, 1.25, C('#d8302a'), 45) + chunk(4.5, 3.25, 9.75, 1, 0.75, 1, C('#e8a030'))
    return els + leaf(9.25, 4.25, 2.25, 1, 4, GREEN, -22.5, GREEN_HI)

RECIPES = {
    'natures_delight:alfredo_pasta': alfredo_pasta,
    'natures_delight:cocada': cocada,
    'natures_delight:coconut_bread': coconut_bread,
    'natures_delight:coconut_pancakes': coconut_pancakes,
    'natures_delight:fafaru': fafaru,
    'natures_delight:manakish_slice': manakish_slice,
    'natures_delight:sweet_and_savory_saute': sweet_and_savory_saute,
    'natures_delight:turnip_tagine': turnip_tagine,
}
