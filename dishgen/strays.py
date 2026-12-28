"""Dishes of single mods: Create, a brass tray and a glass mug; Clutter, a terracotta pie dish with a lattice; Spawn,
porcelain; Brewery, the bread board; The Aether, a pale skyroot board; Farmer's Delight, a dark wooden bowl."""
from .parts import *
from .natural import PLATE, TRAY
from .bakery import place, bread_board, sandwich, lattice, GREEN, GREEN_HI
from .farm_and_charm import mug, wood_bowl
from .biomeswevegone import pie_dish
from .candlelight import PL as porcelain

BRASS, BRASS_D, BRASS_HI = C('#d8a838'), C('#a87420'), C('#f6d878')

def brass_tray():
    rim = layer(flat(BRASS), edge(BRASS_HI, 'n'))
    s = vgrad(BRASS_D, 1.1, 0.85)
    els = [el((2.5, 0, 3), (13.5, 0.75, 13), up=layer(dgrad(BRASS, 1.08, 0.92), dots(BRASS_HI, [(1, 1)]), dots(BRASS_D, [(0, 0), (10, 0), (0, 9), (10, 9)])), side=s)]
    return els + [el((2.5, 0.75, 3), (13.5, 1.25, 3.5), up=rim, side=s), el((2.5, 0.75, 12.5), (13.5, 1.25, 13), up=rim, side=s),
                  el((2.5, 0.75, 3.5), (3, 1.25, 12.5), up=rim, side=s), el((13, 0.75, 3.5), (13.5, 1.25, 12.5), up=rim, side=s)]

# ------------------------------------------------------------------ Create
def sweet_roll_piece():
    """A cinnamon swirl: golden coil, white icing spiralling over it."""
    dough, cinn, ice = C('#d89a48'), C('#8a4a1a'), C('#fbf6ea')
    def swirl(w, h):
        im = img(w, h, dough); W, H = im.size
        for x, y in ((1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (1, 2)):           # the icing spiral
            if x < W and y < H: im.putpixel((x, y), ice)
        for x, y in ((0, 1), (0, 2), (1, 1), (2, 1), (2, 2)):                     # cinnamon between the turns
            if x < W and y < H: im.putpixel((x, y), cinn)
        return im
    side = layer(vgrad(dough, 1.08, 0.78), stripes_v(cinn, 3))
    return disc(0, 0, 4, 4, 0, 1.75, swirl, side, cut=0.75)

def sweet_roll(n): return place(sweet_roll_piece, n, brass_tray, 1.25, area=TRAY)

def glazed_berries_piece():
    """Three berries dipped in chocolate on a green stalk, their red tips left bare."""
    choc, red = C('#4a2414'), C('#c8203a')
    els = [el((-0.25, 0, -2), (0.25, 0.5, 2), up=flat(GREEN_HI), side=flat(GREEN))]
    for x, z in ((-1, -1.25), (0.75, 0), (-0.75, 1.25)):
        els += [el((x - 0.6, 0, z - 0.6), (x + 0.6, 1.25, z + 0.6), up=layer(flat(choc), dots(lit(choc, 1.8, 0.5), [(0, 0)])), side=rows([choc, choc, red])),
                el((x - 0.4, 1.25, z - 0.4), (x + 0.4, 1.5, z + 0.4), up=flat(sh(choc, 0.9)), side=flat(choc))]
    return els + leaf(0.5, -2.75, 1.5, 0.75, 0.25, GREEN, 22.5, GREEN_HI)

def chocolate_glazed_berries(n): return place(glazed_berries_piece, n, brass_tray, 1.25, area=TRAY)

def builders_tea(n):
    return mug(C('#b8604a')) + leaf(7, 7.25, 2.25, 1.25, 4.5, GREEN, 22.5, GREEN_HI)


# ------------------------------------------------------------------ Clutter: whole pies with a lattice, the first slice served
def lattice_pie(fill, fill_d, fill_hi, crust=C('#dcae68'), crust_d=C('#a8763a'), seeds=None):
    top = lattice(crust, fill)
    def cut(w, h):
        im = img(w, h); W, H = im.size
        for y in range(H):
            for x in range(W):
                im.putpixel((x, y), crust if y == 0 else crust_d if y == H - 1 else (fill_hi if (x + y) % 4 == 0 else fill if (x * 3 + y) % 5 else fill_d))
        if seeds:
            for x in range(1, W, 3): im.putpixel((x, H // 2), seeds)
        return im
    t = subs(top, 3, 3, 13, 13)
    crimp = layer(flat(lit(crust, 1.1)), stripes_v(crust_d, 2))
    s = vgrad(crust, 1.0, 0.85)
    els = pie_dish()
    els += [el((3, 1, 3), (8, 3.5, 8), up=t(3, 3), side=s, south=cut), el((8, 1, 3), (13, 3.5, 8), up=t(8, 3), side=s),
            el((8, 1, 8), (13, 3.5, 13), up=t(8, 8), side=s, west=cut)]
    els += [el((3, 3.5, 3), (13, 4, 4), up=crimp, side=crimp), el((12, 3.5, 4), (13, 4, 13), up=crimp, side=crimp),
            el((8, 3.5, 12), (12, 4, 13), up=crimp, side=crimp), el((3, 3.5, 4), (4, 4, 8), up=crimp, side=crimp)]
    return els + [el((4, 1, 9), (6.5, 1.1, 11), up=layer(flat(fill_d), dots(fill, [(1, 1)])), side=flat(fill_d))]

def cherry_pie(n): return lattice_pie(C('#a8142a'), C('#6a0a1a'), C('#e04a5a'))
def kiwi_pie(n): return lattice_pie(C('#7ab83a'), C('#4a8a22'), C('#b8e070'), seeds=C('#1a1a10'))

# ------------------------------------------------------------------ Spawn: on Candlelight porcelain
def escargot(n):
    """Six snails in their shells, green herb butter in each mouth."""
    shell, shell_d, butter = C('#a8703a'), C('#6a4020'), C('#8ac84a')
    def spiral(w, h):
        im = img(w, h, shell); W, H = im.size
        for x, y in ((0, 0), (1, 0), (W - 1, 0), (W - 1, H - 1), (0, H - 1), (1, 1)):
            if x < W and y < H: im.putpixel((x, y), shell_d)
        return im
    els = porcelain()
    for x, z in ((5, 5), (8, 4.5), (11, 5.5), (5, 9), (8, 9.5), (11, 9.5)):
        els += disc(x, z, 2.5, 2.5, 1, 2.75, spiral, layer(vgrad(shell, 1.1, 0.8), stripes_v(shell_d, 2)), cut=0.5)
        els += [el((x - 0.5, 1, z + 1.25), (x + 0.5, 1.75, z + 1.5), up=flat(butter), side=flat(sh(butter, 0.85)))]
    return els

def tuna_sandwich(n):
    top = layer(dgrad(C('#b8823a'), 1.12, 0.9), speckle([C('#8a5a22')], [(1, 1), (3, 3)]))
    return place(sandwich(top, [(C('#6fae3a'), 0.25, 0.25), (C('#e8b0a0'), 0.75, 0.25), (C('#f2e8d0'), 0.25, 0)]), n, porcelain, 1, area=PLATE)

# ------------------------------------------------------------------ Brewery: a pretzel on the bread board
def pretzel_piece():
    """The knot: a loop of glossy brown dough crossing over itself, coarse salt on top."""
    dough, salt = C('#8a3e14'), C('#e8e4dc')
    top = layer(dgrad(lit(dough, 1.2), 1.15, 0.9), speckle([salt], [(3, 0)]))
    s = vgrad(dough, 1.05, 0.75)
    bar = lambda f, t: el(f, t, up=top, side=s)
    return [bar((-2.5, 0, -2), (2.5, 1, -1.25)), bar((-2.5, 0, -1.25), (-1.75, 1, 1)), bar((1.75, 0, -1.25), (2.5, 1, 1)),
            bar((-1.75, 0, 0.25), (-0.5, 1, 1)), bar((0.5, 0, 0.25), (1.75, 1, 1)),
            bar((-0.75, 0, -1.25), (0.75, 1.25, 0.5)),                          # the twist in the middle
            bar((-1.5, 0, 1), (-0.75, 1, 2.25)), bar((0.75, 0, 1), (1.5, 1, 2.25))]

def pretzel(n): return place(pretzel_piece, n, lambda: bread_board()[:2], 1)

# ------------------------------------------------------------------ The Aether: a skyroot board
SKY, SKY_GRAIN, SKY_SIDE = C('#d8d4bc'), C('#bcb89c'), C('#a8a48a')

def skyroot_board():
    def top_p(w, h):
        im = dgrad(SKY, 1.05, 0.95)(w, h)
        for y in range(im.height):
            for x in range(im.width):
                if y % 3 == 2 and (x * 3 + y) % 7: im.putpixel((x, y), SKY_GRAIN)
        return im
    return [el((2.5, 0, 3), (13.5, 1, 13), up=layer(top_p, edge(lit(SKY, 1.08), 'n')), side=vgrad(SKY_SIDE, 1.0, 0.82))]

def aether_gingerbread():
    """The Aether's gingerbread man: icing smile and buttons, white piping at wrists and ankles, a mint collar."""
    dough, ice, mint = C('#c88a48'), C('#fbf8f0'), C('#a8e0c8')
    side = vgrad(dough, 1.0, 0.75)
    def part(f, t, pts=()):
        return el(f, t, up=layer(dgrad(dough, 1.12, 0.92), speckle([ice], pts)), side=side)
    return [el((-1.25, 0, -3.25), (1.25, 1, -1.25), up=layer(dgrad(dough, 1.12, 0.92), speckle([C('#4a2010'), ice], [(0, 0), (2, 0), (1, 1, 1)])), side=side),
            part((-1.25, 0, -1.25), (1.25, 1, 1.25), [(1, 1), (1, 3)]),
            part((-2.75, 0, -1), (-1.25, 1, 0), [(0, 0)]), part((1.25, 0, -1), (2.75, 1, 0), [(1, 0)]),
            part((-1.25, 0, 1.25), (-0.25, 1, 2.75), [(0, 2)]), part((0.25, 0, 1.25), (1.25, 1, 2.75), [(0, 2)]),
            el((-1, 1, -1.5), (1, 1.25, -1), up=flat(mint), side=flat(sh(mint, 0.8)))]

def gingerbread_man(n): return place(aether_gingerbread, n, skyroot_board, 1, pile=3)

# ------------------------------------------------------------------ Farmer's Delight: a dark wooden bowl
def nether_salad(n):
    crimson, crimson_hi, warped, warped_hi = C('#9a1424'), C('#d84a2a'), C('#14857a'), C('#2ec4a8')
    els = wood_bowl() + [el((4, 1.5, 4), (12, 3.25, 12), up=layer(dgrad(C('#5a1a20'), 1.08, 0.92), scatter([crimson, warped], 3)))]
    for k, (x, z) in enumerate(((5, 5), (8.5, 4.75), (6, 8.5), (9.25, 8.75), (7.25, 6.5))):
        c, h = (crimson, crimson_hi) if k % 2 == 0 else (warped, warped_hi)
        y = 3.25 + (0.75 if k == 4 else 0)
        els += [el((x + 0.5, y, z + 0.5), (x + 1, y + 0.75, z + 1), up=flat(C('#e8d8c0')), side=flat(C('#c8b8a0'))),
                el((x, y + 0.75, z), (x + 1.75, y + 1.5, z + 1.75), up=layer(flat(h), dots(c, [(0, 0), (1, 1)])), side=vgrad(c, 1.05, 0.8))]
    return els + [el((x, 3.25, z), (x + 0.25, 4.5, z + 0.25), up=flat(warped_hi), side=flat(warped)) for x, z in ((4.75, 10.5), (10.5, 6.25), (10.75, 10.5))]

RECIPES = {
    'create:sweet_roll': sweet_roll,
    'create:chocolate_glazed_berries': chocolate_glazed_berries,
    'create:builders_tea': builders_tea,
    'clutter:cherry_pie': cherry_pie,
    'clutter:kiwi_pie': kiwi_pie,
    'spawn:escargot': escargot,
    'spawn:tuna_sandwich': tuna_sandwich,
    'brewery:pretzel': pretzel,
    'aether:gingerbread_man': gingerbread_man,
    'farmersdelight:nether_salad': nether_salad,
}
