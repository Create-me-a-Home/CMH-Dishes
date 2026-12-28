"""Bakery dishes: a light bread board under baking paper. Nearly all stack: one portion is one piece, and a piece
keeps its size alone or with others."""
import sys
from .parts import *
from .natural import lay, BOARD as BOARD_AREA

BOARD = dict(top=C('#c99d63'), side=C('#9b7040'), grain=C('#b08550'), paper=C('#f1e7cc'), paper_edge=C('#ddcfaa'))
GREEN, GREEN_HI = C('#3f7d34'), C('#6fae4a')
Y = 1.25                                                            # top of the baking paper

def bread_board(c=BOARD):
    def top_p(w, h):
        im = dgrad(c['top'], 1.05, 0.95)(w, h)
        for y in range(im.height):
            for x in range(im.width):
                if y % 3 == 2 and (x * 3 + y) % 7: im.putpixel((x, y), mix(im.getpixel((x, y)), c['grain'], 0.5))
        return im
    return [el((2.5, 0, 3), (13.5, 1, 13), up=layer(top_p, edge(lit(c['top'], 1.15), 'n')), side=vgrad(c['side'], 1.0, 0.82)),
            el((7, 0, 13), (9, 1, 15), up=top_p, side=vgrad(c['side'], 1.0, 0.82)),
            el((3.5, 1, 4.5), (12.5, 1.25, 11.5), up=layer(flat(c['paper']), ring(c['paper_edge'])), side=flat(c['paper_edge']), rot=(22.5, (8, 0, 8)))]

def place(piece, n, ware=None, y0=Y, area=BOARD_AREA, seed=None, **kw):
    """n portions of a piece on its ware (natural.lay). The calling dish function gives the seed, '<module>.<function>',
    and through its item's shape the height that a stack must stay under."""
    f = sys._getframe(1); mod = sys.modules[f.f_globals['__name__']]
    item = next(i for i, make in mod.RECIPES.items() if make.__name__ == f.f_code.co_name)
    seed = seed or mod.__name__.rpartition('.')[2] + '.' + f.f_code.co_name
    return (ware or bread_board)() + lay(piece, seed, area, y0, n, top=outline_top(item) - y0, **kw)

# ------------------------------------------------------------------ slices: a wedge pointing south (the front), the cut on its sides
def wedge(h, top, cut, back, steps=((4, -2.5, -1.25), (3, -1.25, 0), (2, 0, 1.25), (1, 1.25, 2.5))):
    t = subs(top, -2, -2.5, 2, 2.5)                                  # one painting across the steps
    return [el((-w / 2, 0, z0), (w / 2, h, z1), up=t(-w / 2, z0), side=cut, north=back if k == 0 else cut) for k, (w, z0, z1) in enumerate(steps)]

def pie_slice(crust, crust_d, fill, top, extra=()):
    cut = rows([crust, fill, lit(fill, 1.1), crust_d])
    def piece():
        els = wedge(2.5, top, cut, vgrad(crust, 1.05, 0.8))
        crimp = layer(flat(lit(crust, 1.1)), stripes_v(crust_d, 2))
        return els + [el((-2.25, 2.5, -2.75), (2.25, 3, -2), up=crimp, side=crimp)] + [e for f in extra for e in f()]
    return piece

def lattice(crust, fill):
    def f(w, h):
        im = img(w, h, fill); W, H = im.size
        for y in range(H):
            for x in range(W):
                if x % 3 == 1 or y % 3 == 1: im.putpixel((x, y), crust if (x + y) % 4 else lit(crust, 1.12))
        return im
    return f

def apple_pie_slice(n):
    crust, fill = C('#c07a2a'), C('#f4da70')
    return place(pie_slice(crust, C('#8a5420'), fill, layer(lattice(crust, fill), edge(lit(crust, 1.15), 'n'))), n, arc=True)

def glowberry_pie_slice(n):
    crust, fill = C('#e8cc88'), C('#f69a20')
    top = layer(dgrad(lit(crust, 1.05), 1.08, 0.92), speckle([fill, C('#ffe48a')], [(1, 1), (2, 3, 1), (0, 2)]))
    return place(pie_slice(crust, C('#b8964c'), fill, top), n, arc=True)

def linzer_tart_slice(n):
    crust, jam = C('#c98a46'), C('#7a1424')
    return place(pie_slice(crust, C('#8a5424'), jam, layer(lattice(crust, jam), speckle([C('#f4ecdc')], [(0, 0), (2, 2)]))), n, arc=True)

def chocolate_tart_slice(n):
    crust, choc = C('#c98a46'), C('#4a2414')
    top = layer(dgrad(choc, 1.15, 0.9), speckle([lit(choc, 1.6, 0.6)], [(1, 0), (0, 1)]))
    return place(pie_slice(crust, C('#8a5424'), choc, top), n, arc=True)

def cake_slice(layers, top, topping=(), back=None):
    cut = rows(layers)
    def piece():
        els = wedge(4, top, cut, back or vgrad(layers[0], 1.0, 0.8))
        return els + [e for f in topping for e in f()]
    return piece

def berry(col, x=0, z=-1.75, y=4, s=1, stem=True):
    return lambda: [el((x - s / 2, y, z - s / 2), (x + s / 2, y + s, z + s / 2), up=layer(flat(lit(col, 1.1)), dots(lit(col, 1.5, 0.5), [(0, 0)])), side=vgrad(col, 1.05, 0.75))] + \
                   [el((x - 0.25, y + s, z - 0.25), (x + 0.25, y + s + 0.5, z + 0.25), up=flat(GREEN_HI), side=flat(GREEN))] * stem

def dollop(col, x=0, z=-1.5, y=4):
    return lambda: [el((x - 1, y, z - 1), (x + 1, y + 0.75, z + 1), up=flat(col), side=vgrad(col, 1.0, 0.88)),
                    el((x - 0.5, y + 0.75, z - 0.5), (x + 0.5, y + 1.25, z + 0.5), up=flat(lit(col, 1.05)), side=vgrad(col, 1.0, 0.9))]

def bundt_cake_slice(n):
    crust, crumb, glaze = C('#a8642a'), C('#f2cc6a'), C('#fbf4e4')
    top = layer(dgrad(crust, 1.12, 0.9), speckle([glaze], [(0, 0), (1, 1), (2, 1), (3, 2), (1, 3)]))
    back = layer(vgrad(crust, 1.05, 0.8), speckle([glaze], [(1, 0), (1, 1), (3, 0)]))           # glaze running down the back
    return place(cake_slice([crust, crumb, lit(crumb, 1.05), crumb, crust], top, back=back), n, arc=True)

def chocolate_cake_slice(n):
    choc, choc_d, cream = C('#6a3418'), C('#4a2010'), C('#f4ece0')
    return place(cake_slice([choc_d, choc, cream, choc, choc_d], layer(dgrad(choc_d, 1.2, 0.9), speckle([lit(choc, 1.3)], [(1, 1)])), (dollop(cream),)), n, arc=True)

def chocolate_gateau_slice(n):
    dark, cream, cherry = C('#3a1a10'), C('#f6f0e6'), C('#d0182a')
    top = layer(dgrad(dark, 1.25, 0.9), speckle([cream], [(0, 1), (2, 0), (3, 2)]))
    return place(cake_slice([dark, cream, dark, cream, dark], top, (dollop(cream), berry(cherry, y=4.75, z=-1.5, s=0.75, stem=False))), n, arc=True)

def pudding_slice(n):
    cream, base, red = C('#f4ead6'), C('#d8a860'), C('#c81e32')
    return place(cake_slice([lit(cream, 1.03), cream, sh(cream, 0.95), base], dgrad(cream, 1.04, 0.94), (berry(red, z=-1.5),)), n, arc=True)

def strawberry_cake_slice(n):
    pink, sponge, jam = C('#f2a0c0'), C('#f2d8a0'), C('#c8203a')
    top = layer(dgrad(pink, 1.06, 0.92), speckle([jam, C('#fbe8f0')], [(0, 0), (2, 1), (1, 3, 1), (3, 2)]))
    return place(cake_slice([pink, sponge, jam, sponge, C('#c8964a')], top, (berry(C('#d8303a'), z=-1.5),)), n, arc=True)

def sweetberry_cake_slice(n):
    pink, sponge, jam = C('#e87890'), C('#f2d8a0'), C('#a01430')
    top = layer(dgrad(pink, 1.06, 0.92), speckle([jam], [(0, 1), (2, 2), (1, 3)]))
    leaves = lambda: leaf(-1, -2.75, 2, 1, 4, GREEN, 22.5, GREEN_HI)
    return place(cake_slice([pink, sponge, jam, sponge, C('#c8964a')], top, (berry(C('#b0142e'), x=0.5, z=-1.75, s=0.75), berry(C('#b0142e'), x=-0.75, z=-1, s=0.75), leaves)), n, arc=True)

# ------------------------------------------------------------------ cupcakes: ribbed paper liner, a muffin top, a frosting swirl
def cupcake(frost, topper=()):
    liner, liner_d, cake = C('#e8b84a'), C('#b8862a'), C('#d89a48')
    def piece():
        els = [el((-1.5, 0, -1.5), (1.5, 1.75, 1.5), up=flat(cake), side=layer(vgrad(liner, 1.05, 0.85), stripes_v(liner_d, 2))),
               el((-2, 1.75, -2), (2, 2.5, 2), up=flat(cake), side=vgrad(cake, 1.05, 0.85)),
               el((-1.75, 2.5, -1.75), (1.75, 3.25, 1.75), up=dgrad(frost, 1.05, 0.92), side=layer(vgrad(frost, 1.05, 0.88), stripes_v(sh(frost, 0.88), 3))),
               el((-1.25, 3.25, -1.25), (1.25, 4, 1.25), up=dgrad(frost, 1.08, 0.94), side=vgrad(frost, 1.08, 0.9)),
               el((-0.5, 4, -0.5), (0.5, 4.5, 0.5), up=flat(lit(frost, 1.08)), side=vgrad(frost, 1.1, 0.92))]
        return els + [e for f in topper for e in f()]
    return piece

def apple_cupcake(n):
    apple = lambda: [el((0.25, 4, -0.75), (1.5, 4.75, 0.25), up=layer(flat(C('#f2e2a0')), edge(C('#c8302a'), 'n')), side=flat(C('#c8302a'))),
                     el((-1.5, 3.5, 0.25), (-0.5, 4, 1.25), up=flat(C('#f2d060')), side=flat(C('#d8a030')))]
    return place(cupcake(C('#f6f0e0'), (apple,)), n)

def strawberry_cupcake(n):
    return place(cupcake(C('#f2a0c0'), (berry(C('#d8303a'), z=0, y=4.25),)), n)

def sweetberry_cupcake(n):
    berries = lambda: [el((x - 0.375, 4, z - 0.375), (x + 0.375, 4.75, z + 0.375), up=flat(C('#c8203a')), side=vgrad(C('#a01430'), 1.1, 0.8)) for x, z in ((-0.75, 0.25), (0.5, -0.5))]
    return place(cupcake(C('#f6dce6'), (berries, lambda: leaf(-0.5, -1.5, 1.5, 0.75, 4.25, GREEN, 22.5, GREEN_HI))), n)

# ------------------------------------------------------------------ cookies: round, glazed, a drip over the edge
def cookie(glaze, glaze_d, glaze_hi, sprinkles=()):
    rim, rim_d = C('#d7971a'), C('#9f5c0b')
    def piece():
        side = layer(vgrad(rim, 1.1, 0.8), dots(sh(rim_d, 0.9), [(1, 0), (3, 0)]))
        gtop = layer(dgrad(glaze, 1.1, 0.92), dots(glaze_hi, [(0, 0), (1, 0), (0, 1)]), speckle(sprinkles or [glaze], [(2, 1), (1, 2, len(sprinkles) > 1)]))
        return [el((-2.5, 0, -1.5), (2.5, 1, 1.5), up=flat(rim), side=side),
                el((-1.5, 0, -2.5), (1.5, 1, -1.5), up=flat(rim), side=side), el((-1.5, 0, 1.5), (1.5, 1, 2.5), up=flat(rim), side=side),
                el((-2, 1, -1.5), (2, 1.5, 1.5), up=gtop, side=flat(glaze_d)),
                el((-1.5, 1, -2), (1.5, 1.5, -1.5), up=gtop, side=flat(glaze_d)), el((-1.5, 1, 1.5), (1.5, 1.5, 2), up=gtop, side=flat(glaze_d)),
                el((-0.5, 0.25, 2.5), (0.5, 1.5, 2.75), up=flat(glaze), side=layer(flat(glaze), dots(glaze_d, [(0, 2)])))]
    return piece

def chocolate_glazed_cookie(n):
    return place(cookie(C('#6e2d19'), C('#4f2112'), C('#8e4426')), n, pile=3)

def strawberry_glazed_cookie(n):
    return place(cookie(C('#f4a6c4'), C('#d87aa0'), C('#fcd8e6'), [C('#e02a4a'), C('#fbf4f0')]), n, pile=3)

def sweetberry_glazed_cookie(n):
    return place(cookie(C('#f08c8c'), C('#c85a64'), C('#fbc8c8'), [C('#9a1428'), C('#9a1428')]), n, pile=3)

def gingerbread():
    """Lying flat: head, body, arms, legs; white icing at the eyes, buttons, wrists and ankles, a red bow."""
    dough, dough_d, ice, bow = C('#c07a38'), C('#8a5020'), C('#fbf8f0'), C('#d0283a')
    side = vgrad(dough, 1.0, 0.75)
    def part(f, t, pts=()):
        return el(f, t, up=layer(dgrad(dough, 1.12, 0.92), speckle([ice], pts)), side=side)
    eyes = C('#4a2010')
    return [el((-1.25, 0, -3.25), (1.25, 1, -1.25), up=layer(dgrad(dough, 1.12, 0.92), speckle([eyes], [(0, 0), (2, 0)])), side=side), part((-1.25, 0, -1.25), (1.25, 1, 1.25), [(1, 2)]),
            part((-2.75, 0, -1), (-1.25, 1, 0)), part((1.25, 0, -1), (2.75, 1, 0)),
            part((-1.25, 0, 1.25), (-0.25, 1, 2.75)), part((0.25, 0, 1.25), (1.25, 1, 2.75)),
            el((-0.75, 1, -1.25), (0.75, 1.25, -0.75), up=flat(bow), side=flat(sh(bow, 0.8)))]

def misslilitu_biscuit(n):
    return place(gingerbread, n, pile=3)

# ------------------------------------------------------------------ sandwiches: square, the filling showing on every side
def sandwich(bread_top, fillings, crust=C('#b8782e'), crumb=C('#f2e2b8')):
    """4 px square, 2.25 px at most: two can lie one on the other inside the sandwich outline (6 px)."""
    def piece():
        els = [el((-2, 0, -2), (2, 0.5, 2), up=flat(crumb), side=layer(flat(crust), edge(lit(crust, 1.1), 'n')))]
        y = 0.5
        for col, h, over in fillings:
            h = max(0.25, h - 0.25)
            els += [el((-2 - over, y, -2 - over), (2 + over, y + h, 2 + over), up=flat(col),
                       side=layer(vgrad(col, 1.05, 0.85), stripes_v(sh(col, 0.85), 2) if over else (lambda im: None)))]
            y += h
        return els + [el((-2, y, -2), (2, y + 0.75, 2), up=bread_top, side=layer(vgrad(crust, 1.1, 0.88), edge(crumb, 's')))]
    return piece

LETTUCE, TOMATO, CHEESE = C('#6fae3a'), C('#d0302a'), C('#f2c83a')

def plain_sandwich(n):
    top = layer(dgrad(C('#8a5a2a'), 1.12, 0.9), speckle([C('#b8905a')], [(1, 1), (3, 2), (0, 3)]))      # a seeded brown loaf
    return place(sandwich(top, [(LETTUCE, 0.25, 0.25), (TOMATO, 0.5, 0), (CHEESE, 0.25, 0.25), (C('#8a4a2a'), 0.5, 0)], crust=C('#7a4a22')), n)

def vegetable_sandwich(n):
    top = layer(dgrad(C('#f2e2b0'), 1.06, 0.92), edge(C('#c8964a'), 'n'))
    return place(sandwich(top, [(LETTUCE, 0.25, 0.25), (TOMATO, 0.5, 0), (C('#8fc84a'), 0.25, 0.25)]), n)

def toast(col):
    """Toasted top with two grill bars."""
    def bars(im):
        for y in (1, 3):
            for x in range(im.width):
                if y < im.height: im.putpixel((x, y), sh(col, 0.6))
    return layer(dgrad(col, 1.1, 0.9), bars)

def grilled_bacon_sandwich(n):
    return place(sandwich(toast(C('#d8964a')), [(LETTUCE, 0.25, 0.25), (C('#c04a3a'), 0.5, 0.25), (C('#f2c4a8'), 0.25, 0)]), n)

def grilled_salmon_sandwich(n):
    return place(sandwich(toast(C('#d8964a')), [(LETTUCE, 0.25, 0.25), (C('#e8804a'), 0.75, 0), (C('#f6d8c0'), 0.25, 0)]), n)

# ------------------------------------------------------------------ pastries
def bread_jam():
    crust, crumb, jam = C('#c07a34'), C('#f2deb0'), C('#b0142e')
    return [el((-2.5, 0, -1.75), (2.5, 1, 1.75), up=ringfill(crust, crumb), side=vgrad(crust, 1.05, 0.8)),
            el((-1.5, 1, -1), (1.5, 1.25, 1), up=layer(dgrad(jam, 1.2, 0.9), dots(lit(jam, 1.6, 0.5), [(0, 0)])), side=flat(sh(jam, 0.8)))]

def croissant_piece():
    """Crescent of rolled ridges: a fat middle, each ridge lower and set back, the horns curling to the north."""
    golds = (C('#c8782a'), C('#dc9440'))
    els = []
    for sx in (-1, 1):
        for k, ((x0, x1), (z0, z1), h) in enumerate((((0, 1.25), (-1, 1.5), 1.75), ((1.25, 2.5), (-1, 1.25), 1.5),
                                                       ((2.5, 3.5), (-2, 0.25), 1.0), ((3.5, 4), (-3, -1.25), 0.75))):
            c = golds[k % 2]
            a_, b_ = sorted((sx * x0, sx * x1))
            els += [el((a_, 0, z0), (b_, h, z1), up=layer(dgrad(c, 1.15, 0.9), edge(lit(c, 1.2), 'n')), side=layer(vgrad(c, 1.08, 0.75), edge(C('#7a4016'), 's')))]
    return els

def jam_roll_piece():
    dough, jam, sugar = C('#e0a050'), C('#c01a2a'), C('#fbf6ec')
    end = layer(ringfill(dough, jam), dots(dough, [(2, 1)]))
    return [el((-2.5, 0, -1.25), (2.5, 2.5, 1.25), up=layer(dgrad(dough, 1.1, 0.9), speckle([sugar], [(1, 0), (4, 1), (7, 3), (2, 4)])),
               side=layer(vgrad(dough, 1.05, 0.8), stripes_v(sh(dough, 0.85), 3)), west=end, east=end),
            el((-2.75, 0, -0.5), (-2.5, 0.5, 0.75), up=flat(jam), side=flat(sh(jam, 0.85)))]

def cornet_piece():
    """Cream horn: a flaky cone lying down, cream at its mouth."""
    gold, deep, cream = C('#d89040'), C('#9a5a1a'), C('#fbf6ea')
    s = layer(vgrad(gold, 1.1, 0.8), stripes_v(deep, 2))
    t = layer(dgrad(gold, 1.12, 0.9), stripes_v(deep, 2))
    return [el((-2, 0, -1.25), (-0.5, 2.5, 1.25), up=t, side=s), el((-0.5, 0.25, -1), (1, 2.25, 1), up=t, side=s),
            el((1, 0.5, -0.75), (2.25, 2, 0.75), up=t, side=s), el((2.25, 0.75, -0.5), (3, 1.75, 0.5), up=t, side=s),
            el((-2.75, 0.25, -1), (-2, 2.25, 1), up=flat(cream), side=vgrad(cream, 1.0, 0.88)),
            el((-3.25, 0.75, -0.5), (-2.75, 1.75, 0.5), up=flat(cream), side=vgrad(cream, 1.0, 0.9))]

def bread_with_jam(n): return place(bread_jam, n)
def croissant(n): return place(croissant_piece, n)
def jam_roll(n): return place(jam_roll_piece, n)
def cornet(n): return place(cornet_piece, n)

def truffle():
    paper, choc, cocoa = C('#7a4a2a'), C('#4a2414'), C('#7a4630')
    return [el((-1.25, 0, -1.25), (1.25, 0.75, 1.25), up=flat(paper), side=layer(flat(paper), stripes_v(sh(paper, 0.75), 2))),
            el((-1, 0.5, -1), (1, 2.25, 1), up=layer(dgrad(choc, 1.2, 0.9), speckle([cocoa], [(0, 1)])), side=layer(vgrad(choc, 1.1, 0.8), speckle([cocoa], [(1, 0)]))),
            el((-0.75, 2.25, -0.75), (0.75, 2.5, 0.75), up=layer(flat(lit(choc, 1.25)), dots(lit(choc, 1.8, 0.5), [(0, 0)])), side=flat(choc))]

def chocolate_truffle(n): return place(truffle, n)

RECIPES = {
    'bakery:apple_pie_slice': apple_pie_slice,
    'bakery:glowberry_pie_slice': glowberry_pie_slice,
    'bakery:linzer_tart_slice': linzer_tart_slice,
    'bakery:chocolate_tart_slice': chocolate_tart_slice,
    'bakery:bundt_cake_slice': bundt_cake_slice,
    'bakery:chocolate_cake_slice': chocolate_cake_slice,
    'bakery:chocolate_gateau_slice': chocolate_gateau_slice,
    'bakery:pudding_slice': pudding_slice,
    'bakery:strawberry_cake_slice': strawberry_cake_slice,
    'bakery:sweetberry_cake_slice': sweetberry_cake_slice,
    'bakery:apple_cupcake': apple_cupcake,
    'bakery:strawberry_cupcake': strawberry_cupcake,
    'bakery:sweetberry_cupcake': sweetberry_cupcake,
    'bakery:chocolate_glazed_cookie': chocolate_glazed_cookie,
    'bakery:strawberry_glazed_cookie': strawberry_glazed_cookie,
    'bakery:sweetberry_glazed_cookie': sweetberry_glazed_cookie,
    'bakery:misslilitu_biscuit': misslilitu_biscuit,
    'bakery:sandwich': plain_sandwich,
    'bakery:vegetable_sandwich': vegetable_sandwich,
    'bakery:grilled_bacon_sandwich': grilled_bacon_sandwich,
    'bakery:grilled_salmon_sandwich': grilled_salmon_sandwich,
    'bakery:bread_with_jam': bread_with_jam,
    'bakery:croissant': croissant,
    'bakery:jam_roll': jam_roll,
    'bakery:cornet': cornet,
    'bakery:chocolate_truffle': chocolate_truffle,
}
