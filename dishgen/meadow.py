"""Meadow dishes: cheeses on a fir log slice (growth rings on top, bark round the side)."""
from .parts import *
from .natural import LOG
from .bakery import place, pie_slice, cake_slice, sandwich, toast, wedge, GREEN, GREEN_HI

FIR, RING, BARK = C('#e4c792'), C('#c49a5e'), C('#6a4a30')
YB = 1.5                                                          # top of the board

def log_board():
    def rings(w, h):
        im = img(w, h); W, H = im.size
        for y in range(H):
            for x in range(W):
                d = max(abs(x - (W - 1) / 2), abs(y - (H - 1) / 2) * W / H)
                im.putpixel((x, y), mix(sh(FIR, 1.02 - 0.01 * d), RING, 0.55) if int(d) % 3 == 2 else sh(FIR, 1.04 - 0.012 * d))
        im.putpixel((W // 2, H // 2), sh(RING, 0.9))
        return im
    bark = layer(vgrad(BARK, 1.1, 0.8), stripes_v(sh(BARK, 0.7), 2))
    return disc(8, 8, 12, 12, 0, YB, rings, bark, cut=2)

def wares(): return log_board()

def cheese_wedge(x, z, y, col, rind, w=2.5, d=2, h=1.5):
    """A wedge of alpine cheese: the cut face shows holes, a rind on the back."""
    holes = layer(dgrad(col, 1.06, 0.94), speckle([sh(col, 0.8)], [(1, 1), (0, 0)]))
    return [el((x, y, z), (x + w, y + h, z + d), up=layer(flat(col), edge(rind, 'n')), side=holes, north=vgrad(rind, 1.0, 0.85)),
            el((x + 0.5, y, z + d), (x + w - 0.5, y + h * 0.6, z + d + 0.75), up=flat(col), side=holes)]

# ------------------------------------------------------------------ stacking pieces
def cheese_roll_piece():
    """A rolled bun: golden crust, the cheese spiral at its ends, melted cheese along the top."""
    crust, cheese = C('#c8862e'), C('#f4c030')
    end = layer(ringfill(crust, cheese), dots(crust, [(1, 1)]))
    return [el((-2.5, 0, -1.25), (2.5, 2.25, 1.25), up=layer(dgrad(crust, 1.12, 0.9), stripes_v(sh(crust, 0.8), 3)), side=vgrad(crust, 1.05, 0.78), west=end, east=end),
            el((-2, 2.25, -0.5), (2, 2.5, 0.5), up=layer(flat(cheese), dots(lit(cheese, 1.2), [(1, 0)])), side=flat(sh(cheese, 0.85))),
            el((-0.75, 0.75, 1.25), (0.25, 2.25, 1.5), up=flat(cheese), side=flat(sh(cheese, 0.9)))]       # a drip down the front

def cheese_roll(n): return place(cheese_roll_piece, n, wares, YB, area=LOG)

def cheese_sandwich_piece():
    cheese = C('#f2b62a')
    toasted = layer(dgrad(C('#d8964a'), 1.1, 0.9), speckle([C('#9a5a22')], [(1, 1), (3, 0), (2, 3), (4, 2)]))
    base = sandwich(toasted, [(cheese, 0.75, 0.25)])()
    drips = [el((x, 0.25, z), (x + 0.75, 1.0, z + 0.25), up=flat(cheese), side=flat(sh(cheese, 0.88))) for x, z in ((-1.5, 2.25), (0.5, 2.25))]
    return base + drips

def cheese_sandwich(n): return place(cheese_sandwich_piece, n, wares, YB, area=LOG)

def cheese_tart_slice(n):
    crust, fill = C('#c98a46'), C('#f6d870')
    top = layer(dgrad(C('#e8a840'), 1.1, 0.9), speckle([C('#a8642a'), C('#fbe8b0')], [(1, 1), (2, 3), (0, 2, 1), (3, 0, 1)]))
    return place(pie_slice(crust, C('#8a5424'), fill, top), n, wares, YB, arc=True, area=LOG)

def cheesecake_slice(n):
    cream, gold, base = C('#f8dc90'), C('#d89a48'), C('#9a6a34')
    top = layer(dgrad(gold, 1.12, 0.9), speckle([C('#b8762e'), C('#f0c070')], [(1, 1), (2, 3, 1), (0, 2), (3, 0, 1)]))
    return place(cake_slice([gold, cream, cream, sh(cream, 0.96), base], top, back=vgrad(gold, 1.0, 0.8)), n, wares, YB, arc=True, area=LOG)

# ------------------------------------------------------------------ the board itself
def sausage_with_cheese(n):
    meat, char = C('#a8402a'), C('#6a2418')
    top = layer(dgrad(meat, 1.18, 0.9), stripes_v(char, 3, 1), speckle([lit(meat, 1.4, 0.6)], [(1, 0)]))
    side = layer(vgrad(meat, 1.05, 0.72), stripes_v(char, 3, 1))
    els = log_board()
    for k, (x, z, w, r) in enumerate(((3.5, 5.5, 4, 22.5), (7, 6.75, 4, -22.5))):            # one sausage curving in two lengths
        els += [el((x, YB, z), (x + w, YB + 1.5, z + 1.5), up=top, side=side, rot=(r, (x + w / 2, YB, z + 0.75)))]
    els += [el((10.75, YB + 0.25, 7.25), (11.5, YB + 1.25, 8.25), up=flat(meat), side=vgrad(meat, 0.95, 0.75))]
    cheese, rind = C('#f2cc58'), C('#c8902e')
    els += cheese_wedge(4, 9.5, YB, cheese, rind) + cheese_wedge(8.5, 9.75, YB, sh(cheese, 0.97), rind, w=2, d=1.75, h=1.25)
    els += [el((x, YB, z), (x + 1, YB + 1, z + 1), up=flat(lit(cheese, 1.05)), side=vgrad(cheese, 1.0, 0.85)) for x, z in ((11, 10), (7, 11.75))]
    return els + leaf(10.5, 4.5, 2, 1, YB, GREEN, -22.5, GREEN_HI)

RECIPES = {
    'meadow:cheese_roll': cheese_roll,
    'meadow:cheese_sandwich': cheese_sandwich,
    'meadow:cheese_tart_slice': cheese_tart_slice,
    'meadow:cheesecake_slice': cheesecake_slice,
    'meadow:sausage_with_cheese': sausage_with_cheese,
}
