"""Ocean's Delight, Ender's Delight and Aquamirae dishes, each with its own ware: blue-green faience, end stone with
a purpur rim, frosted porcelain."""
from .parts import *
from .natural import PLATE
from .bakery import place, pie_slice
from .farm_and_charm import surface

GREEN, GREEN_HI = C('#3f7d34'), C('#6fae4a')
FAIENCE = dict(top=C('#8cc8c2'), side=C('#3a8a8a'), rim=C('#2a6a70'), shadow=C('#64aaa6'))
ENDSTONE = dict(top=C('#e2dea2'), side=C('#c8c488'), rim=C('#a070a0'), shadow=C('#c8c08a'))
FROST = dict(top=C('#eef6fa'), side=C('#dceaf2'), rim=C('#8ab0c8'), shadow=C('#c4d8e4'))

def faience_plate():
    els = porcelain_plate(FAIENCE)
    wave = C('#e8f6f4')                                                    # white glaze waves on the rim
    return els + [el((x, 1.5, z), (x + 1, 1.6, z + 0.5), up=flat(wave), side=flat(wave)) for x, z in ((5, 2.25), (8, 2.25), (10.5, 2.25), (5, 13.25), (9, 13.25))]

def endstone_plate():
    els = porcelain_plate(ENDSTONE)
    els[0] = dict(els[0], faces={**els[0]['faces'], 'up': layer(dgrad(ENDSTONE['top'], 1.04, 0.94), speckle([C('#c8c084'), C('#f2eebc')], [(1, 2), (4, 6), (7, 1), (8, 8), (2, 8, 1), (6, 4, 1)]))})
    return els

def frost_bowl():
    els = porcelain_bowl(FROST)
    sparkle = C('#ffffff')
    return els + [el((x, 4, z), (x + 0.5, 4.1, z + 0.5), up=flat(sparkle), side=flat(sparkle)) for x, z in ((5, 3.25), (9.5, 3.25), (3.25, 7), (12.25, 9))]

# ------------------------------------------------------------------ Ocean's Delight
def cabbage_wrapped_elder_guardian(n):
    """Two cabbage rolls: pale veined leaves wrapped round elder guardian meat, the pink cut at their ends."""
    leaf_c, vein, meat = C('#9ad06a'), C('#d8f0b0'), C('#e88a8a')
    wrap = layer(vgrad(leaf_c, 1.08, 0.82), stripes_v(vein, 3))
    end = layer(ringfill(leaf_c, meat), dots(C('#f6c0b0'), [(1, 1)]))
    els = faience_plate() + pool(4, 4.5, 12, 11.5, 1, C('#d8a040'))           # a mustard-yellow sauce
    for z, r in ((5, 0), (8.25, 22.5)):
        els += [el((4.5, 1.25, z), (10.5, 3.75, z + 2.75), up=layer(dgrad(leaf_c, 1.1, 0.9), stripes_v(vein, 3)), side=wrap, west=end, east=end,
                   rot=(r, (7.5, 1.25, z + 1.375)) if r else None)]
    els += [el((11, 1.25, 9.5), (12.5, 2, 11), up=flat(C('#a8e0d0')), side=flat(C('#6ab0a0')))]   # a prismarine crystal
    return els + leaf(3.5, 10.5, 2.5, 1.25, 1.25, GREEN, 22.5, GREEN_HI)

# ------------------------------------------------------------------ Ender's Delight
def mite_crust(n):
    crust, crust_d, fill = C('#4a3a5a'), C('#2a1e34'), C('#8a5aa8')
    top = layer(dgrad(crust, 1.2, 0.9), speckle([C('#b080d0'), C('#1a1224')], [(1, 1), (3, 3), (0, 3, 1), (2, 0, 1)]))
    return place(pie_slice(crust, crust_d, fill, top), n, endstone_plate, 1, arc=True, area=PLATE)

def shulker_filet(n):
    """Pale shulker flesh, seared purple at its edge, chorus fruit beside."""
    flesh, sear = C('#e6e2b0'), C('#9a6a9a')
    top = layer(dgrad(flesh, 1.06, 0.92), stripes_v(C('#d0cc98'), 2), edge(sear, 'n'), edge(sh(sear, 0.9), 'w'))
    els = endstone_plate() + [el((4.5, 1, 5.5), (10.5, 2.75, 9), up=top, side=layer(vgrad(flesh, 1.0, 0.82), stripes_v(C('#d0cc98'), 2)), rot=(-22.5, (7.5, 1, 7.25)))]
    for x, z in ((10.5, 10), (11.75, 8.75)):
        els += [el((x, 1, z), (x + 1.25, 2.25, z + 1.25), up=layer(flat(C('#b07ab0')), dots(C('#e8c8e8'), [(0, 0)])), side=vgrad(C('#8a5a8a'), 1.1, 0.8))]
    return els + [el((4.5, 1, 10.5), (6.5, 1.25, 11.25), up=flat(C('#d0a0d0')), side=flat(C('#9a6a9a')))]

def shulker_mollusk(n):
    """The mollusk served in half its own purpur shell."""
    shell, shell_d, body = C('#a87ca8'), C('#7a5280'), C('#ece6b4')
    s = layer(vgrad(shell, 1.08, 0.8), stripes_v(shell_d, 3))
    els = endstone_plate()
    els += [el((4, 1, 4.5), (12, 2, 11.5), up=flat(shell_d), side=s),
            el((4, 2, 4.5), (12, 3.5, 5.5), up=flat(lit(shell, 1.1)), side=s), el((4, 2, 10.5), (12, 3.5, 11.5), up=flat(lit(shell, 1.1)), side=s),
            el((4, 2, 5.5), (5, 3.5, 10.5), up=flat(lit(shell, 1.1)), side=s), el((11, 2, 5.5), (12, 3.5, 10.5), up=flat(lit(shell, 1.1)), side=s)]
    els += dome(8, 8, 5, 4, 2, layer(dgrad(body, 1.08, 0.9), speckle([C('#d8d098'), C('#fffbe0')], [(1, 1), (3, 2), (2, 0, 1)])), vgrad(body, 1.0, 0.82), tiers=2, y0=2, step=0.75)
    return els

# ------------------------------------------------------------------ Aquamirae
def sea_stew(n):
    """Teal broth, and the head of the spinefish rising out of it."""
    broth = C('#2ab0b8')
    els = frost_bowl() + surface(broth, (scatter([C('#8ae8e8'), C('#1a7a88')], 3),))
    fish, fish_d, eye = C('#d8b080'), C('#9a6a40'), C('#1a1a1a')
    head = layer(vgrad(fish, 1.08, 0.8), speckle([fish_d], [(2, 2)]))
    eyed = layer(vgrad(fish, 1.08, 0.8), speckle([C('#f6f0e0'), eye], [(0, 0), (1, 0, 1)]))
    els += [el((8.5, 3, 7), (11, 5, 9.25), up=flat(fish), side=head, south=eyed, west=eyed),          # the head, rising out of the broth
            el((7.25, 3, 7.5), (8.5, 4.25, 8.75), up=flat(fish), side=layer(vgrad(fish, 1.05, 0.8), edge(fish_d, 's'))),   # the snout, mouth line under it
            el((9.25, 5, 7.5), (10.5, 5.75, 8.5), up=flat(fish_d), side=flat(fish_d))]                 # a dorsal spine
    return els + [el((x, 3.25, z), (x + 1, 3.5, z + 1), up=flat(C('#f2e8d8')), side=flat(C('#d8ccb8'))) for x, z in ((5, 5.5), (6.5, 9.5))]

def sea_casserole(n):
    """A gratin of the deep: pale fish, red shrimp, a cockle shell, browned on top."""
    gratin = C('#f2d8c8')
    top = layer(dgrad(gratin, 1.06, 0.9), speckle([C('#d89a6a'), C('#c86a5a')], [(1, 1), (4, 2), (2, 5), (6, 4, 1), (3, 3, 1)]))
    els = frost_bowl() + surface(gratin) + dome(8, 8, 7, 7, 1.25, top, vgrad(gratin, 1.0, 0.82), tiers=2, y0=3.25, step=1)
    for x, z, r in ((5.5, 6, 22.5), (9, 8.5, -22.5)):
        els += [el((x, 4.25, z), (x + 2, 5, z + 1), up=layer(flat(C('#e8604a')), stripes_v(C('#f6c0a8'), 2)), side=vgrad(C('#c84a3a'), 1.05, 0.8), rot=(r, (x + 1, 4.25, z + 0.5)))]
    shell = C('#e8e0d0')
    return els + [el((8, 4.5, 5), (9.75, 5.25, 6.5), up=layer(flat(shell), stripes_v(C('#c8a890'), 2)), side=vgrad(shell, 1.0, 0.8))]

def poseidon_breakfast(n):
    """Spinefish, jellyfish jelly, void squid and the glowing esca, in a bowl (the recipe's)."""
    broth = C('#1a8a9a')
    els = frost_bowl() + surface(broth, (scatter([C('#4ac8d0')], 3),))
    els += chunk(5, 3, 5, 2, 1, 1.5, C('#e8c8a0'), 22.5, top=layer(flat(C('#f2d8b8')), stripes_v(C('#d0a878'), 2)))          # spinefish
    jelly = C('#c8a8e8')
    els += [el((x, 3, z), (x + 1.25, 4.25, z + 1.25), up=layer(flat(lit(jelly, 1.1)), dots(C('#f6eaff'), [(0, 0)])), side=vgrad(jelly, 1.05, 0.85)) for x, z in ((8.5, 5), (9.75, 6.5))]
    squid = C('#3a2a5a')                                                   # a curl of void squid
    els += [el((5, 3.25, 8.5), (8, 3.75, 9.25), up=flat(squid), side=flat(sh(squid, 0.8))), el((7.5, 3.25, 9.25), (8.25, 3.75, 10.75), up=flat(squid), side=flat(sh(squid, 0.8)))]
    glow = C('#fff6b0')                                                    # the esca on its stalk
    return els + [el((10, 3.25, 9.5), (10.5, 5, 10), up=flat(C('#6a5a3a')), side=flat(C('#6a5a3a'))),
                  el((9.75, 5, 9.25), (10.75, 6, 10.25), up=flat(glow), side=layer(flat(glow), dots(C('#ffd860'), [(0, 1)])))]

RECIPES = {
    'oceansdelight:cabbage_wrapped_elder_guardian': cabbage_wrapped_elder_guardian,
    'endersdelight:mite_crust': mite_crust,
    'endersdelight:shulker_filet': shulker_filet,
    'endersdelight:shulker_mollusk': shulker_mollusk,
    'aquamirae:sea_stew': sea_stew,
    'aquamirae:sea_casserole': sea_casserole,
    'aquamirae:poseidon_breakfast': poseidon_breakfast,
}
