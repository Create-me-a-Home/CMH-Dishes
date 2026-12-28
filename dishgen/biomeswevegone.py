"""Oh The Biomes We've Gone dishes: a terracotta pie dish and bowl; whole pies with the first slice taken."""
from .parts import *
from .farm_and_charm import surface, ring_el

BODY, RIM, INNER = C('#a85a37'), C('#c8784c'), C('#b9693f')
GREEN, GREEN_HI = C('#3f7d34'), C('#6fae4a')

def pie_dish():
    rim_top = layer(flat(RIM), edge(lit(RIM, 1.2), 'n'))
    s = layer(vgrad(BODY, 1.0, 0.82), edge(RIM, 'n')); s_in = vgrad(INNER, 0.85, 1.0)
    els = [el((3, 0, 3), (13, 1, 13), up=dgrad(INNER, 1.02, 0.95), side=s)]
    els += [el((4, 0, 2), (12, 2, 3), up=rim_top, north=s, south=s_in, east=s, west=s),
            el((4, 0, 13), (12, 2, 14), up=rim_top, south=s, north=s_in, east=s, west=s),
            el((2, 0, 4), (3, 2, 12), up=rim_top, west=s, east=s_in, north=s, south=s),
            el((13, 0, 4), (14, 2, 12), up=rim_top, east=s, west=s_in, north=s, south=s)]
    return els + [el((x, 0, z), (x + 1, 2, z + 1), up=rim_top, side=s) for x, z in ((3, 3), (12, 3), (3, 12), (12, 12))]

def terracotta_bowl(top_y=4):
    wall = layer(vgrad(BODY, 1.05, 0.8), stripes_v(sh(BODY, 0.88), 4), edge(RIM, 'n'))
    inner = vgrad(INNER, 0.8, 1.0); rim = layer(flat(RIM), edge(lit(RIM, 1.2), 'n'))
    els = [el((5, 0, 5), (11, 0.5, 11), side=vgrad(sh(BODY, 0.8), 1.0, 0.8)), el((4, 0.5, 4), (12, 1.5, 12), side=vgrad(BODY, 0.95, 0.8))]
    els += [el((4, 1.5, 3), (12, top_y, 4), up=rim, north=wall, south=inner, east=wall, west=wall),
            el((4, 1.5, 12), (12, top_y, 13), up=rim, south=wall, north=inner, east=wall, west=wall),
            el((3, 1.5, 4), (4, top_y, 12), up=rim, west=wall, east=inner, north=wall, south=wall),
            el((12, 1.5, 4), (13, top_y, 12), up=rim, east=wall, west=inner, north=wall, south=wall)]
    return els

def whole_pie(crust, crust_d, crust_hi, fill, fill_d, fill_hi, vents):
    """Golden top crust with fruit showing through the vents, a crimped edge, the front-left slice already taken."""
    def top(w, h):
        im = dgrad(crust_hi, 1.02, 0.9)(w, h)
        for x, y, c in vents:
            if x < im.width and y < im.height: im.putpixel((x, y), (fill, fill_d, crust_d)[c])
        return im
    def cut(w, h):                                     # the cut face: top crust, fruit filling, bottom crust
        im = img(w, h); W, H = im.size
        for y in range(H):
            for x in range(W):
                im.putpixel((x, y), crust if y == 0 else crust_d if y == H - 1 else (fill_hi if (x + y) % 4 == 0 else fill if (x * 3 + y) % 5 else fill_d))
        return im
    crimp = layer(flat(crust_hi), stripes_v(crust_d, 2, 0))
    s = vgrad(crust, 1.0, 0.85)
    els = pie_dish()
    els += [el((3, 1, 3), (8, 3.5, 8), up=top, side=s, south=cut), el((8, 1, 3), (13, 3.5, 8), up=top, side=s),
            el((8, 1, 8), (13, 3.5, 13), up=top, side=s, west=cut)]
    els += [el((3, 3.5, 3), (13, 4, 4), up=crimp, side=crimp), el((12, 3.5, 4), (13, 4, 13), up=crimp, side=crimp),
            el((8, 3.5, 12), (12, 4, 13), up=crimp, side=crimp), el((3, 3.5, 4), (4, 4, 8), up=crimp, side=crimp)]
    els += [el((4, 1, 9), (6.5, 1.1, 11), up=layer(flat(fill_d), dots(fill, [(1, 1)])), side=flat(fill_d)),     # juice where the slice was
            el((5.5, 1, 11.5), (6.25, 1.75, 12.25), up=flat(fill_hi), side=vgrad(fill, 1.0, 0.75))]
    return els

VENTS = [(1, 1, 0), (3, 3, 0), (2, 1, 1), (3, 4, 1), (1, 3, 2), (0, 4, 2)]

def blueberry_pie(n):
    return whole_pie(C('#dcbc78'), C('#b8964c'), C('#ecd598'), C('#1f4fb8'), C('#0d3568'), C('#4f7fe0'), VENTS)

def green_apple_pie(n):
    return whole_pie(C('#dcbc78'), C('#b8964c'), C('#ecd598'), C('#8ab83a'), C('#5a8a22'), C('#c8e070'), VENTS)

def allium_oddion_soup(n):
    """Onion broth with allium: lilac rings and a purple flower head."""
    broth = C('#b07a5a')
    els = terracotta_bowl() + surface(broth, (scatter([lit(broth, 1.15)], 4),))
    els += ring_el(5, 5.5, 2.5, 3.25, C('#d8b0e0')) + ring_el(8.5, 8, 2.5, 3.25, C('#c898d8'))
    flower = C('#a858c8')
    els += [el((8.5, 3.25, 5), (10, 4.25, 6.5), up=layer(flat(lit(flower, 1.1)), dots(C('#e8c8f0'), [(0, 0)])), side=vgrad(flower, 1.05, 0.8)),
            el((6, 3.25, 9), (7, 3.75, 10), up=flat(flower), side=flat(sh(flower, 0.8)))]
    return els + [el((x, 3.25, z), (x + 0.5, 3.5, z + 1.25), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((5, 9.5), (10.5, 9))]

def white_puffball_stew(n):
    """Creamy white stew with whole puffballs breaking the surface."""
    cream, ball = C('#ece6da'), C('#f8f6f0')
    els = terracotta_bowl() + surface(cream, (speckle([C('#c8beb0')], [(1, 2), (5, 5), (6, 1)]),))
    for x, z, s in ((5, 5.5, 2), (8.5, 6, 2.5), (6, 9, 1.75), (9.5, 9.25, 1.5)):
        els += dome(x + s / 2, z + s / 2, s, s, s * 0.6, layer(dgrad(ball, 1.0, 0.9), speckle([C('#d8d0c0')], [(0, 1)])), vgrad(ball, 1.0, 0.85), tiers=2, y0=3, step=0.25)
    return els + [el((x, 3.25, z), (x + 0.5, 3.5, z + 0.5), up=flat(GREEN_HI), side=flat(GREEN)) for x, z in ((7.5, 4.5), (4.5, 8), (10.5, 7.5))]

RECIPES = {
    'biomeswevegone:allium_oddion_soup': allium_oddion_soup,
    'biomeswevegone:white_puffball_stew': white_puffball_stew,
    'biomeswevegone:blueberry_pie': blueberry_pie,
    'biomeswevegone:green_apple_pie': green_apple_pie,
}
