"""Nether's Delight dishes: a blackstone slate and bowl, embers, crimson and warped garnish."""
from .parts import *
from .natural import SLATE
from .bakery import place
from .effects import N, emits, glow, halo, molten, warmed_from_below

TOP, SIDE, SPECK, DARK = C('#3b2e36'), C('#2a2027'), C('#55434f'), C('#1f181d')
CRIMSON, CRIMSON_HI, WARPED, WARPED_HI = C('#9a1424'), C('#d84a2a'), C('#14857a'), C('#2ec4a8')
MAGMA, MAGMA_HI = C('#e8590c'), C('#ffb020')
YS = 1
EMBER, EMBER_HI, EMBER_SIDE, EMBER_SIDE_HI, HALO = C('#c4460e'), C('#f08a1c'), C('#8a2a0a'), C('#c4460e'), C('#8a3216')

def slate():
    def top_p(w, h):
        im = dgrad(TOP, 1.06, 0.94)(w, h)
        for x, y in ((1, 2), (4, 5), (7, 1), (9, 6), (2, 6), (10, 3), (5, 3), (8, 7)):
            if x < im.width and y < im.height: im.putpixel((x, y), SPECK)
        for x, y in ((3, 1), (6, 6), (11, 5), (0, 4)):
            if x < im.width and y < im.height: im.putpixel((x, y), DARK)
        return im
    return [el((2, 0, 4), (14, 1, 12), up=layer(top_p, edge(lit(TOP, 1.3), 'n')), side=vgrad(SIDE, 1.0, 0.8))]

def blackstone_bowl(top_y=4):
    wall = layer(vgrad(SIDE, 1.1, 0.8), speckle([SPECK], [(1, 0), (4, 1), (6, 0)]), edge(lit(TOP, 1.3), 'n'))
    inner = vgrad(TOP, 0.8, 1.0); rim = layer(flat(TOP), edge(lit(TOP, 1.35), 'n'))
    els = [el((5, 0, 5), (11, 0.5, 11), side=vgrad(DARK, 1.0, 0.8)), el((4, 0.5, 4), (12, 1.5, 12), side=vgrad(SIDE, 1.0, 0.8))]
    els += [el((4, 1.5, 3), (12, top_y, 4), up=rim, north=wall, south=inner, east=wall, west=wall),
            el((4, 1.5, 12), (12, top_y, 13), up=rim, south=wall, north=inner, east=wall, west=wall),
            el((3, 1.5, 4), (4, top_y, 12), up=rim, west=wall, east=inner, north=wall, south=wall),
            el((12, 1.5, 4), (13, top_y, 12), up=rim, east=wall, west=inner, north=wall, south=wall)]
    return els

def ember(x, z, phase, y=YS):
    """An ember breathing softly; now and then a spark flies off it."""
    return [emits(el((x, y, z), (x + 0.5, y + 0.35, z + 0.5), up=glow(EMBER, EMBER_HI, phase), side=glow(EMBER_SIDE, EMBER_SIDE_HI, phase)), 'spark')]

def embers(els, *spots):
    """Embers at spots (x, z) on the slate, els[0]: their glow warms the stone round them, each at its own pace."""
    s = els[0]; assert s['from'] == [2, 0, 4] and s['to'] == [14, 1, 12], s
    phases = [(3 * k) % N for k in range(len(spots))]
    top = halo(s['faces']['up'], 2, 4, [(x + 0.25, z + 0.25, ph) for (x, z), ph in zip(spots, phases)], HALO)
    return [dict(s, faces={**s['faces'], 'up': top})] + els[1:] + [e for (x, z), ph in zip(spots, phases) for e in ember(x, z, ph)]

def fungus(x, z, y, col, hi, r=0):
    """Crimson or warped fungus garnish: a small cap on a stem."""
    o = (x + 0.75, y, z + 0.75)
    return [el((x + 0.5, y, z + 0.5), (x + 1, y + 0.75, z + 1), up=flat(C('#e8d8c0')), side=flat(C('#c8b8a0')), rot=(r, o) if r else None),
            el((x, y + 0.75, z), (x + 1.5, y + 1.25, z + 1.5), up=layer(flat(col), dots(hi, [(0, 0)])), side=vgrad(col, 1.05, 0.8), rot=(r, o) if r else None)]

def grilled_strider(n):
    """Strider meat seared on the slate, two bones rising out of it, warped roots beside."""
    meat, char, bone = C('#b0302a'), C('#5a1414'), C('#eee2c6')
    seared = layer(dgrad(meat, 1.15, 0.9), grill(char, 3))
    els = slate() + [el((4, YS, 5), (10, YS + 2, 9.5), up=seared, side=layer(vgrad(meat, 1.0, 0.72), speckle([char], [(1, 0), (4, 1)])))]
    for x, a in ((5, 22.5), (8.25, -22.5)):                                                # two bones leaning apart
        els += [el((x, YS + 1, 6.5), (x + 0.75, YS + 5, 7.25), up=flat(bone), side=vgrad(bone, 1.05, 0.8), rot=(a, (x + 0.375, YS + 1, 6.875), 'z')),
                el((x - 0.25, YS + 4.75, 6.25), (x + 1, YS + 5.5, 7.5), up=flat(bone), side=vgrad(bone, 1.0, 0.85), rot=(a, (x + 0.375, YS + 1, 6.875), 'z'))]
    for x, z, h in ((11, 6, 1.5), (11.75, 7.5, 2), (11, 9, 1.25)):                          # warped roots
        els += [el((x, YS, z), (x + 0.5, YS + h, z + 0.5), up=flat(WARPED_HI), side=vgrad(WARPED, 1.1, 0.8))]
    return embers(els, (3, 10.5), (12.5, 4.5), (9, 10.75))

def stuffed_hoglin_roast(n):
    """The hoglin roast, scored and glazed, its stuffing of crimson and warped fungi spilling at the front."""
    roast, glaze, score = C('#8a4a2a'), C('#c87a3a'), C('#5a2a18')
    top = layer(dgrad(glaze, 1.12, 0.9), hatch(score, 3))
    els = slate() + disc(8, 7.5, 7, 5.5, YS, YS + 2.5, top, layer(vgrad(roast, 1.05, 0.75), stripes_v(score, 3)), cut=1)
    els += disc(8, 7.25, 5, 3.5, YS + 2.5, YS + 3.25, layer(dgrad(lit(glaze, 1.1), 1.1, 0.9), speckle([lit(glaze, 1.4, 0.6)], [(1, 0)])), vgrad(glaze, 1.0, 0.8), cut=0.75)
    stuffing = [(5, 9.5, CRIMSON, CRIMSON_HI), (7, 10, WARPED, WARPED_HI), (9, 9.75, CRIMSON, CRIMSON_HI)]
    for x, z, c, h in stuffing:
        els += chunk(x, YS, z, 1.5, 1, 1.25, c, 0, top=layer(flat(h), dots(c, [(0, 0)])))
    return embers(els + fungus(11, 9.75, YS, WARPED, WARPED_HI, 22.5) + fungus(3.25, 5, YS, CRIMSON, CRIMSON_HI), (12.5, 5), (3.5, 10.5))

def stuffed_hoglin_ham(n):
    """A whole hoglin ham, scored and glazed, its bone knuckle out at one end, fungi stuffing at its foot."""
    ham, glaze, score, bone = C('#a0503a'), C('#d07a48'), C('#6a2a1a'), C('#eee2c6')
    top = layer(dgrad(glaze, 1.12, 0.9), hatch(score, 3))
    side = layer(vgrad(ham, 1.05, 0.72), stripes_v(score, 3))
    els = slate() + disc(7, 7.75, 7, 5.5, YS, YS + 2.75, top, side, cut=1.5)
    els += disc(7, 7.5, 5, 3.5, YS + 2.75, YS + 3.5, layer(dgrad(lit(glaze, 1.1), 1.1, 0.9), speckle([lit(glaze, 1.4, 0.6)], [(1, 0)])), vgrad(glaze, 1.0, 0.8), cut=0.75)
    els += [el((10.5, YS + 1, 7), (12.5, YS + 2.25, 8.5), up=flat(bone), side=vgrad(bone, 1.05, 0.8)),               # the shank bone
            el((12.5, YS + 0.75, 6.5), (13.5, YS + 2.5, 9), up=flat(bone), side=vgrad(bone, 1.0, 0.82))]               # its knuckle
    for x, z, c, h in ((4, 10.5, CRIMSON, CRIMSON_HI), (6, 11, WARPED, WARPED_HI), (8, 10.75, CRIMSON, CRIMSON_HI)):
        els += chunk(x, YS, z, 1.5, 0.75, 1, c, 0, top=layer(flat(h), dots(c, [(0, 0)])))
    return embers(els + fungus(10.75, 9.75, YS, WARPED, WARPED_HI, -22.5), (3, 5), (12.5, 10.75))

def stuffed_hoglin_snout(n):
    """The hoglin's snout, roasted: a broad muzzle with two nostrils and two tusks, stuffed with fungi on top."""
    skin, skin_d, tusk, nostril = C('#b8705a'), C('#7a3a28'), C('#f2ead6'), C('#3a1410')
    front = layer(vgrad(skin, 1.08, 0.78), speckle([nostril], [(1, 1), (4, 1)]))
    els = slate() + [el((4.5, YS, 5), (11.5, YS + 3, 10), up=layer(dgrad(skin, 1.12, 0.9), hatch(skin_d, 4)), side=vgrad(skin, 1.0, 0.72), south=front)]
    els += [el((5, YS + 3, 5.5), (11, YS + 3.5, 9.5), up=layer(dgrad(lit(skin, 1.08), 1.1, 0.9), speckle([skin_d], [(2, 1), (4, 3)])), side=vgrad(skin, 1.05, 0.85))]
    pad = C('#d88a78')                                                                       # the nose pad and its nostrils
    els += [el((5.5, YS + 0.75, 10), (10.5, YS + 2.5, 10.75), up=flat(pad), side=vgrad(pad, 1.0, 0.8), south=layer(vgrad(pad, 1.05, 0.85), speckle([nostril], [(1, 1), (3, 1)])))]
    for x in (4.5, 10.75):                                                                   # tusks curling up from the jaw
        els += [el((x, YS + 0.5, 10), (x + 0.75, YS + 1.25, 11), up=flat(tusk), side=vgrad(tusk, 1.0, 0.82)),
                el((x, YS + 1.25, 10.5), (x + 0.75, YS + 2.75, 11.25), up=flat(tusk), side=vgrad(tusk, 1.05, 0.82))]
    for x, z, c, h in ((6, 6.25, WARPED, WARPED_HI), (7.75, 6.75, CRIMSON, CRIMSON_HI), (9, 6, WARPED, WARPED_HI)):    # the stuffing, on top
        els += chunk(x, YS + 3.5, z, 1.25, 0.75, 1.25, c, 22.5, top=layer(flat(h), dots(c, [(0, 0)])))
    return embers(els, (3, 10.5), (12.5, 4.5))

def magma_cup():
    """A small glass of magma gelatin: amber jelly over a darker, glowing magma layer, a sprig of warped root."""
    glass_f = lambda w, h: _glass(w, h)
    jel, jel_d = C('#f2a020'), C('#c8400c')
    rim = flat(C('#dcecf4'))
    g = 1.75                                                         # half the glass width
    return [el((-g, 0, -g), (g, 0.25, g), up=flat(C('#cfe3ee')), side=flat(C('#a9c6d8'))),
            el((-g + 0.25, 0.25, -g + 0.25), (g - 0.25, 1.5, g - 0.25), up=flat(jel_d), side=molten(jel_d, MAGMA_HI)),
            el((-g + 0.25, 1.5, -g + 0.25), (g - 0.25, 3, g - 0.25), up=layer(dgrad(jel, 1.1, 0.92), speckle([C('#fff0a0'), jel_d], [(0, 0), (2, 1, 1)])),
               side=warmed_from_below(vgrad(jel, 1.08, 0.9), MAGMA_HI)),
            el((-g, 0.25, -g), (g, 3.5, -g + 0.25), up=rim, side=glass_f), el((-g, 0.25, g - 0.25), (g, 3.5, g), up=rim, side=glass_f),
            el((-g, 0.25, -g + 0.25), (-g + 0.25, 3.5, g - 0.25), up=rim, side=glass_f), el((g - 0.25, 0.25, -g + 0.25), (g, 3.5, g - 0.25), up=rim, side=glass_f),
            el((-0.25, 3, -0.25), (0.25, 4, 0.25), up=flat(WARPED_HI), side=vgrad(WARPED, 1.1, 0.8))]

def _glass(w, h):
    im = img(w, h); W, H = im.size
    for x in range(W): im.putpixel((x, 0), C('#e2f2fa'))
    for y in range(H): im.putpixel((0, y), C('#a9c9dc'))
    return im

def magma_gelatin(n): return place(magma_cup, n, slate, YS, area=SLATE)

def nether_skewer(n):
    rod, rod_d = C('#ffc02e'), C('#c36a12')
    meat, char = C('#6c2426'), C('#3a1517')
    seared = layer(dgrad(meat, 1.1, 0.9), stripes_v(char, 2, 0))
    def skewer(zc):
        rod_up, rod_side = layer(flat(rod), edge(lit(rod, 1.1), 'n')), vgrad(rod_d, 1.15, 0.9)
        return [el((1.5, 1.75, zc - 0.5), (13.5, 2.75, zc + 0.5), up=rod_up, side=rod_side),
                el((13.5, 2, zc - 0.25), (14.5, 2.5, zc + 0.25), up=rod_up, side=rod_side),
                el((3, 1, zc - 1.125), (5.25, 3.5, zc + 1.125), up=seared, side=layer(vgrad(meat, 1.05, 0.8), dots(char, [(0, 1), (2, 2)]))),
                el((6, 1.25, zc - 1), (7.75, 3.25, zc + 1), up=layer(flat(CRIMSON_HI), dots(CRIMSON, [(0, 0), (1, 1)])), side=vgrad(CRIMSON, 1.05, 0.8)),
                el((8.5, 1, zc - 1.125), (10.75, 3.5, zc + 1.125), up=seared, side=layer(vgrad(meat, 1.05, 0.8), dots(char, [(1, 1), (2, 0)]))),
                el((11.5, 1.25, zc - 1), (13, 3.25, zc + 1), up=layer(flat(MAGMA_HI), dots(MAGMA, [(0, 1), (1, 0)])), side=vgrad(MAGMA, 1.1, 0.85))]
    els = slate()
    for zc in (6.25, 10):                                                                  # two skewers laid across the slate
        els += [dict(e, rotation={'angle': 22.5, 'axis': 'y', 'origin': [8, 0, 8]}) for e in moved(skewer(0), 0, 0, zc)]
    return embers(els, (3.5, 10.5), (12, 5), (5, 4.75))

def strider_moss_stew(n):
    stew = C('#8a2420')
    els = blackstone_bowl() + [el((4, 1.5, 4), (12, 3.25, 12), up=layer(dgrad(stew, 1.08, 0.92), scatter([CRIMSON_HI, C('#5a1010')], 3)))]
    for x, z in ((5, 5.5), (8.5, 5), (6, 8.75), (9.5, 9)):                                  # strider meat
        els += chunk(x, 3, z, 1.5, 0.75, 1.25, C('#b0302a'), 22.5, top=layer(flat(C('#c8503a')), dots(C('#5a1414'), [(0, 0)])))
    for x, z in ((7.25, 7), (4.75, 10), (10.25, 6.5)):                                      # warped moss tufts
        els += [el((x, 3.25, z), (x + 1.25, 3.75, z + 1), up=layer(flat(WARPED_HI), dots(WARPED, [(0, 0)])), side=flat(WARPED))]
    return els

RECIPES = {
    'nethersdelight:grilled_strider': grilled_strider,
    'nethersdelight:plate_of_stuffed_hoglin_ham': stuffed_hoglin_ham,
    'nethersdelight:plate_of_stuffed_hoglin_roast': stuffed_hoglin_roast,
    'nethersdelight:plate_of_stuffed_hoglin_snout': stuffed_hoglin_snout,
    'nethersdelight:magma_gelatin': magma_gelatin,
    'nethersdelight:nether_skewer': nether_skewer,
    'nethersdelight:strider_moss_stew': strider_moss_stew,
}
