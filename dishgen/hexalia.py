"""Hexalia dishes: dark wood carved with pale runes; a pie, a stew, a sandwich, cookies."""
from .parts import *
from .natural import PLATE
from .farm_and_charm import surface
from .bakery import place, sandwich, toast, cookie, GREEN, GREEN_HI
from .effects import emits, glint

DARK, RIM, GROOVE, INNER = C('#3e2c22'), C('#5a4030'), C('#a8946a'), C('#4a3628')

def runes(c=GROOVE):
    """Carved marks along a wall: short strokes and dots, never a regular stripe."""
    return speckle([c], [(1, 1), (1, 2), (3, 1), (4, 2), (6, 1), (6, 2), (7, 1), (9, 2), (10, 1), (10, 2), (12, 1)])

def herbal_bowl(top_y=4):
    wall = layer(vgrad(DARK, 1.12, 0.8), runes(), edge(lit(RIM, 1.1), 'n'))
    inner = vgrad(INNER, 0.8, 1.0); rim = layer(flat(RIM), edge(lit(RIM, 1.25), 'n'))
    els = [el((5, 0, 5), (11, 0.5, 11), side=vgrad(sh(DARK, 0.8), 1.0, 0.8)), el((4, 0.5, 4), (12, 1.5, 12), side=vgrad(DARK, 0.95, 0.78))]
    els += [el((4, 1.5, 3), (12, top_y, 4), up=rim, north=wall, south=inner, east=wall, west=wall),
            el((4, 1.5, 12), (12, top_y, 13), up=rim, south=wall, north=inner, east=wall, west=wall),
            el((3, 1.5, 4), (4, top_y, 12), up=rim, west=wall, east=inner, north=wall, south=wall),
            el((12, 1.5, 4), (13, top_y, 12), up=rim, east=wall, west=inner, north=wall, south=wall)]
    return els

def herbal_plate():
    """Round dark board, a carved ring of runes on its rim."""
    rim_top = layer(flat(RIM), speckle([GROOVE], [(1, 0), (4, 0), (6, 0), (9, 0)]))
    s = layer(vgrad(DARK, 1.05, 0.8), runes())
    els = [el((3, 0, 3), (13, 1, 13), up=dgrad(INNER, 1.06, 0.94), side=s)]
    els += [el((4, 0, 2), (12, 1.5, 3), up=rim_top, side=s), el((4, 0, 13), (12, 1.5, 14), up=rim_top, side=s),
            el((2, 0, 4), (3, 1.5, 12), up=rim_top, side=s), el((13, 0, 4), (14, 1.5, 12), up=rim_top, side=s)]
    return els + [el((x, 0, z), (x + 1, 1.5, z + 1), up=rim_top, side=s) for x, z in ((3, 3), (12, 3), (3, 12), (12, 12))]

def chillberry_pie(n):
    """An open pie: icy teal chillberry filling, frost glints, a dark crust; the first slice taken. A cold mist spills off it."""
    crust, crust_d = C('#7a5034'), C('#4a2e1c')
    fill, fill_d, frost = C('#1aa0a0'), C('#0a6a70'), C('#dff8f8')
    top = layer(dgrad(fill, 1.1, 0.9), speckle([fill_d, frost], [(1, 1), (3, 2), (0, 3, 1), (4, 0, 1), (2, 4)]))
    cut = rows([fill, fill_d, crust_d])
    s = layer(vgrad(crust, 1.05, 0.8), runes(C('#a08060')))
    els = herbal_plate()
    els += [emits(e, 'cold_mist') for e in (el((3, 1.5, 3), (8, 3.5, 8), up=subs(top, 3, 3, 13, 13)(3, 3), side=s, south=cut),
                                             el((8, 1.5, 3), (13, 3.5, 8), up=subs(top, 3, 3, 13, 13)(8, 3), side=s),
                                             el((8, 1.5, 8), (13, 3.5, 13), up=subs(top, 3, 3, 13, 13)(8, 8), side=s, west=cut))]
    crimp = layer(flat(lit(crust, 1.15)), stripes_v(crust_d, 2))
    els += [el((3, 3.5, 3), (13, 4, 4), up=crimp, side=crimp), el((12, 3.5, 4), (13, 4, 13), up=crimp, side=crimp),
            el((8, 3.5, 12), (12, 4, 13), up=crimp, side=crimp), el((3, 3.5, 4), (4, 4, 8), up=crimp, side=crimp)]
    glints = C('#f4feff')
    for k, (x, z) in enumerate(((6, 5.5), (10, 6), (10.5, 10))):                         # whole berries on top
        els += [el((x, 3.5, z), (x + 0.75, 4.25, z + 0.75), up=glint(C('#3ad0d0'), glints, 3 * k), side=vgrad(fill, 1.1, 0.8))]
    els += [el((x, 3.5, z), (x + 0.5, 3.6, z + 0.5), up=glint(fill, glints, ph)) for x, z, ph in ((4.25, 4.5, 1), (11.25, 8.75, 5))]   # frost on the filling
    return els + [el((4.5, 1.5, 9.5), (6.5, 1.6, 11.5), up=flat(fill_d), side=flat(fill_d))]

def mandrake_stew(n):
    """Orange stew, pieces of mandrake root with their leaves."""
    stew, root, root_d = C('#d0702a'), C('#d8b088'), C('#8a6040')
    els = herbal_bowl() + surface(stew, (scatter([C('#f0a040'), C('#a84a1a')], 3),))
    for x, z, r in ((5, 5.5, 22.5), (8.5, 8.5, -22.5)):
        els += [el((x, 3, z), (x + 2.5, 4, z + 1.25), up=layer(flat(root), stripes_v(root_d, 3)), side=vgrad(root, 1.0, 0.75), rot=(r, (x + 1.25, 3, z + 0.6)))]
    return els + leaf(9, 4.5, 2, 1, 3.5, GREEN, 45, GREEN_HI) + leaf(4.5, 9, 1.75, 0.75, 3.5, GREEN_HI, -22.5, GREEN)

def spicy_sandwich(n):
    top = layer(dgrad(C('#c88a3a'), 1.1, 0.9), speckle([C('#8a4a1a'), C('#d8302a')], [(1, 1), (3, 3), (0, 3, 1), (3, 0, 1), (2, 2, 1)]))   # toasted, chili flakes
    return place(sandwich(top, [(C('#6fae3a'), 0.25, 0.25), (C('#e8402a'), 0.5, 0.25), (C('#f29a2a'), 0.5, 0)]), n, herbal_plate, 1, area=PLATE)

def galeberries_cookie(n):
    """A plain golden cookie, no glaze: pale blue galeberries pressed into it."""
    dough = C('#e08a40')
    return place(cookie(lit(dough, 1.05), sh(dough, 0.8), lit(dough, 1.2), [C('#b8e4f8'), C('#e8f8ff')]), n, herbal_plate, 1, pile=3, area=PLATE)

RECIPES = {
    'hexalia:chillberry_pie': chillberry_pie,
    'hexalia:mandrake_stew': mandrake_stew,
    'hexalia:spicy_sandwich': spicy_sandwich,
    'hexalia:galeberries_cookie': galeberries_cookie,
}
