"""Group 6, the rest of the Buildings tab, part 2: farms, workshops and markets.

Helpers come from group5.py. Meters, x east, y north. Every shape is our own
design; see ../SOURCES.md. Plans with p.roman are in the Greek and Roman
cities: straight walls, square corners.
"""
import math, random

from . import group5 as g5

g1, g4, Plan, base, rot, wall, posts, jars, box, ground, steps, rack = g5.g1, g5.g4, g5.Plan, g5.base, g5.rot, g5.wall, g5.posts, g5.jars, g5.box, g5.ground, g5.steps, g5.rack


def room(p, x0, y0, x1, y1, t, h, gaps=None, k=0.0, seed=1):
    """Four walls on their center lines; gaps: {side: [(from, to)]} for s, e, n, w; k: how crooked."""
    r = random.Random(f"{p.key}{seed}"); j = lambda: r.uniform(-k, k); gaps = gaps or {}
    A, B, C, D = (x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j())
    for s, a, b in (("s", A, B), ("e", B, C), ("n", C, D), ("w", D, A)): wall(p, a, b, t, h, gaps.get(s, ()))
    return A, B, C, D


# ------------------------------------------------------------- winepresses

def press(key, title, sub, rock, floor, vats, extra=None, dead=False):
    p = Plan(key, title, sub, (0, 0, 11, 10)); g = ground(p, .1)
    p.poly(rock, 0, .45, "rock", False); p.poly(floor, .2, .46, "earth" if dead else "plaster", False)
    for x, y, w, d, t in vats: p.rect(x, y, w, d, -1.05, .47, "hole", t, False)
    p.fixtures.append(("winepress", dict(floor=floor, vats=vats, dead=dead)))
    if extra: extra(p)
    p.floor = g; return p


def wine_simple():
    def e(p):
        p.label("treading floor\n4 x 4 m", 4.6, 5.6, 8); p.label("vat, 1.3 m square,\n1.5 m deep", 8.4, 1.25, 6.5); p.rect(1.2, 1.4, .9, .6, 0, .5, "goods", 10)
        p.walk = ((9.6, 8.8), {"floor": (4.6, 5.6), "vat": (6.2, 2.6), "baskets": (2.2, 1.3)}, [p.shapes[0]["pts"]])
    return press("wine_a", "30a. Winepress", "a treading floor and one vat cut in flat rock", [(1.4, 2.6), (5.6, 1.4), (9.2, 1.6), (9.6, 4.6), (8.0, 8.6), (3.2, 8.9), (1.2, 6.8)], box(4.6, 5.6, 4.0, 4.0, 4), [(7.9, 3.2, 1.3, 1.3, 4)], e)


def wine_double():
    def e(p):
        p.label("treading floor", 5.4, 6.5, 8); p.label("settling\nvat", 4.2, 1.9, 6.5); p.label("vat", 7.6, 1.5, 6.5); posts(p, [(3.0, 8.7), (7.9, 8.8), (8.2, 4.6), (2.8, 4.6)], 2.3)
        p.poly([(2.6, 4.2), (8.6, 4.2), (8.4, 9.2), (2.6, 9.1)], 2.3, 2.4, "reed", False); p.walk = ((10.2, 1), {"floor": (5.4, 6.6), "vats": (5.8, 3.8), "back": (9.6, 7)}, [p.shapes[0]["pts"]])
    return press("wine_b", "30b. Shaded winepress", "a branch roof, a small vat that catches skins, then a deep one. Gaham's, Bethsaida", [(1.6, 1.4), (9.0, 1.0), (9.2, 8.6), (5.4, 9.5), (1.8, 9.1)], box(5.4, 6.6, 4.4, 3.6, -2), [(4.2, 3.0, .8, .8, -2), (7.2, 2.7, 1.4, 1.4, -2)], e)


def wine_slope():
    def e(p):
        p.label("rounded\ntreading floor", 5.2, 6.4, 7.5); p.label("vat", 4.8, 2.6, 6.5); p.rect(8.9, 2.2, .5, 1.6, 0, .42, "bench", 8)
        p.walk = ((9.8, .8), {"floor": (5.2, 6.4), "vat": (6.2, 2.2), "bench": (8.1, 2.0)}, [p.shapes[0]["pts"]])
    return press("wine_c", "30c. Old round winepress", "a rounded floor worn smooth, one round vat", [(2.0, 2.0), (6.2, 1.2), (8.2, 4.2), (8.4, 7.6), (5.6, 9.4), (2.2, 8.4), (1.4, 5)],
                 [(5.2 + 2.1 * math.cos(math.radians(20 * i)), 6.4 + 1.9 * math.sin(math.radians(20 * i))) for i in range(18)], [(4.8, 2.8, 1.25, 1.25, 20)], e)


def wine_ruin():
    def e(p):
        p.label("cracked floor", 4.8, 6.9, 7.5); p.label("broken slab:\nthe cistern below", 4.0, 4.0, 6.5); p.ring(5.2, 5.2, .45, .1, .48, "hole", False, 9, .2, 4)
        p.fixtures.append(("cistern", dict(at=(5.2, 5.2), r=1.9, deep=3.6, mouth=.45, dry=True, steps=True)))
        for x, y, s in ((1.0, 2.2, .5), (9.7, 6.6, .6), (8.8, 8.6, .45), (2.0, 9.2, .4)): p.ring(x, y, s, 0, s * 1.1, "rock", True, 10, .15, int(9 * x))
        p.walk = ((10, .8), {"floor": (4.0, 6.6), "vat": (6.2, 2.2), "hole": (6.2, 5.2)}, [p.shapes[0]["pts"]])
    return press("wine_ruin", "31. Ruined winepress", "cracked and overgrown, with a cistern under the floor. The Chorazin road", [(1.6, 2.4), (5.4, 1.4), (9.0, 2.0), (9.0, 5.6), (7.6, 8.6), (3.0, 8.8), (1.3, 6.2)], box(4.8, 5.8, 4.1, 3.9, 6), [(7.7, 3.0, 1.3, 1.3, 6)], e, True)


# ------------------------------------------------------------ farm buildings

def huts():
    p = Plan("fieldhut1", "32a. Field hut", "four poles and a roof of branches, 2 x 2 m", (0, 0, 5, 5)); g = ground(p, .1)
    posts(p, [(1.4, 1.5), (3.5, 1.4), (3.6, 3.5), (1.5, 3.6)], 2.0); p.poly([(1.1, 1.1), (3.9, 1.0), (4.0, 3.9), (1.1, 4.0)], 2.0, 2.15, "reed", False); p.rect(2.4, 2.9, 1.75, .66, 0, .1, "cloth", 3); jars(p, [(3.2, 1.9)], .18, .45)
    p.walk = ((.7, .6), {"shade": (2.4, 1.9)}, [g]); return p


def hut_raised():
    p = Plan("fieldhut2", "32b. Raised hut", "a sleeping deck 1.5 m up, with a ladder, for the watchman", (0, 0, 5, 5)); g = ground(p, .1)
    posts(p, [(1.3, 1.6), (3.7, 1.5), (3.8, 3.7), (1.3, 3.8)], 3.2, .08); p.poly([(1.1, 1.4), (3.9, 1.3), (4.0, 3.9), (1.1, 4.0)], 1.45, 1.55, "wood", False); p.poly([(.9, 1.1), (4.1, 1.0), (4.2, 4.2), (.9, 4.3)], 3.2, 3.35, "reed", False)
    p.fixtures.append(("ladder", dict(a=(2.4, .55, 0), b=(2.45, 1.3, 1.6), across=(1, 0)))); p.label("ladder", 2.4, .4, 6.5); p.walk = ((.7, .6), {"ladder": (3.2, .6)}, [g]); return p


def pen_woven():
    p = Plan("pen1", "33a. Woven pen", "branches woven between stakes, 6 x 8 m. Goats", (0, 0, 10, 8)); g = ground(p, .1)
    q = [(4.3, .9), (8.6, 1.0), (9.3, 3.8), (8.8, 6.9), (4.8, 7.3), (1.2, 6.8), (.8, 3.6), (1.3, 1.1), (3.2, .9)]; p.strip(q, [.16] * len(q), 0, 1.15, "thorn"); p.fixtures.append(("woven", dict(line=q, h=1.15)))
    p.rect(3.8, .55, .1, 1.1, 0, 1.0, "wood", 72); p.rect(2.3, 6.2, 1.5, .5, 0, .4, "trough", 6); posts(p, [(6.0, 4.6), (8.0, 4.5), (6.1, 6.4), (8.0, 6.3)], 1.8); p.poly([(5.7, 4.2), (8.4, 4.1), (8.4, 6.7), (5.8, 6.8)], 1.8, 1.9, "reed", False); p.label("shade", 7, 5.4, 7); p.label("gate", 3.0, .4, 6.5)
    p.walk = ((5.2, .4), {}, [g]); p.walk = ((5, 3), {"trough": (2.4, 5.3), "shade": (7, 5)}, [g]); return p


def pen_stone():
    p = Plan("pen2", "33b. Stone pen", "a low dry wall with a corner shelter. Donkeys, the toll post, inns", (0, 0, 10, 8)); g = ground(p, .1)
    room(p, .8, .8, 9.2, 7.1, .5, 1.2, {"s": [(3.2, 4.5)]}, .15); wall(p, (6.0, 7.0), (6.1, 4.6), .45, 1.9, (), (False, True)); p.poly([(5.8, 4.4), (9.5, 4.4), (9.5, 7.4), (5.7, 7.4)], 1.9, 2.05, "reed", False); posts(p, [(8.8, 4.7)], 1.9)
    p.rect(2.6, 6.4, 2.0, .5, 0, .5, "trough", 1); p.rect(8.75, 2.6, .5, 1.6, 0, .5, "trough", 0); p.label("shelter", 7.6, 5.8, 7); p.walk = ((4.6, .3), {"inside": (4.6, 3), "trough": (2.6, 5.7), "shelter": (7.3, 5.2)}, [g]); return p


def pen_kids():
    p = Plan("pen3", "33c. Goat pen by a house", "two small pens that share a wall", (0, 0, 10, 8)); g = ground(p, .1)
    wall(p, (.7, 7.1), (9.3, 7.0), .5, 1.5); wall(p, (.7, 7.1), (.8, 1.0), .45, 1.1); wall(p, (.8, 1.0), (5.0, .9), .45, 1.1, [(1.6, 2.6)]); wall(p, (5.0, .9), (5.1, 7.0), .45, 1.1, (), (True, False)); wall(p, (5.0, 2.4), (9.2, 2.3), .45, 1.1, [(2.0, 3.0)], (False, True)); wall(p, (9.2, 2.3), (9.3, 7.0), .45, 1.1)
    p.rect(3.6, 6.4, 1.5, .5, 0, .4, "trough", 0); p.ring(7.4, 5.9, .7, 0, .5, "reed", n=16, wob=.07); p.label("milking pen", 2.8, 4, 7); p.label("kids", 7.2, 4, 7); p.walk = ((6.6, .7), {"milking pen": (2.9, 3), "kids": (7.3, 3.8)}, [g]); return p


def grain(key, title, sub, roman):
    p = Plan(key, title, sub, (-.8, -2, 9.4, 7)); p.cut = 1.5; p.roman = roman; g = ground(p)
    room(p, .4, .4, 8.4, 5.7, .8, 3.0, {"s": [(3.4, 4.5)]}, 0 if roman else .12)
    p.poly([(.85, .85), (7.95, .85), (7.95, 5.25), (.85, 5.25)], 0, .3, "bench", False); p.rect(4.35, -.5, 1.4, .55, 0, .15, "low", 0, False)
    for i in range(3 if roman else 2): p.rect(1.9 + 2.45 * i if roman else 2.0 + 3.6 * i, 4.4, 2.0 if roman else 2.6, 1.4, .3, 1.35, "low", 0); p.rect(1.9 + 2.45 * i if roman else 2.0 + 3.6 * i, 4.4, 1.5 if roman else 2.1, 1.0, .5, 1.36, "reed", 0, False)
    if not roman: jars(p, [(7.5, 1.4), (7.5, 2.1), (7.5, 2.8)], .3, .95)
    else: p.rect(7.3, 1.8, .7, 1.4, .3, 1.0, "cloth", 0)
    p.rect(1.5, 1.5, .9, .6, .3, .85, "wood", 5); p.label("grain bins", 4.4, 4.4, 7.5); p.label("floor raised 30 cm\nagainst mice and damp", 4.6, 2.5, 6.5); p.walk = ((4.3, -1.6), {"inside": (4.3, 2.0), "bins": (4.3, 3.2)}, [g]); return p


def grain_town(): return grain("grain1", "34a. Grain store", "thick walls, a raised floor, two bins and jars. Capernaum, Magdala", False)
def grain_city(): return grain("grain2", "34b. City grain store", "the same room built straight, three bins and sacks. Tiberias, Hippos", True)


def dove_tower():
    p = Plan("dove1", "35a. Dovecote tower", "round, 4.2 m across and 5 m high, rows of nest holes inside", (-.5, -1.4, 6, 5.6)); p.cut = 1.5; g = ground(p)
    g4.ring_wall(p, 2.8, 2.6, 1.8, (-112, -70), .6, 5.0, "wall", .01, 3, 30); p.fixtures.append(("niches", dict(at=(2.8, 2.6), r=1.5, z=(.8, 4.4)))); p.ring(2.8, 2.6, .35, 0, .3, "block", n=12); p.label("small door", 2.8, -.5, 6.5)
    p.walk = ((2.8, -1), {"inside": (2.8, 1.9)}, [g]); return p


def dove_cave():
    p = Plan("dove2", "35b. Dovecote cave", "square nest holes cut in the walls of a cave", (0, 0, 8, 8)); p.cut = 1.8; g = ground(p)
    g4.carve(p, [(.3, 2.0), (3.0, 1.4), (5.2, 1.5), (7.7, 2.1), (7.6, 7.6), (.4, 7.7)], [[(3.4, .9), (4.6, .9), (4.6, 2.9), (6.2, 3.0), (6.2, 6.6), (1.8, 6.6), (1.8, 3.0), (3.4, 2.9)]], 3.2); p.fixtures.append(("caveniches", dict(room=(1.8, 3.0, 6.2, 6.6), z=(.7, 2.0))))
    p.rect(2.3, 6.1, .7, .7, 0, .5, "goods", 5); p.label("nest holes\nall round", 4, 4.8, 7.5); p.walk = ((6.8, .7), {"inside": (4, 4), "back": (4.6, 6)}, [g]); return p


# --------------------------------------------------------------- workshops

def donkeymill(p, x, y): p.ring(x, y, .75, 0, .45, "stone", n=20); p.ring(x, y, .34, .45, 1.35, "block", n=16); p.rect(x, y, 2.3, .12, 1.15, 1.27, "wood", 20, False); p.fixtures.append(("donkeymill", dict(at=(x, y))))
def millslab(p, x, y, t=0): p.rect(x, y, .95, .6, 0, .75, "block", t); p.fixtures.append(("levermill", dict(at=(x, y), turn=t)))


def bakery_tiberias():
    p = Plan("bakery1", "36a. Bakery", "a shop in front, a donkey mill and oven behind, 9 x 12 m. Tiberias", (-.6, -1.6, 9.4, 12.4)); p.cut = 1.5; p.roman = True; g = ground(p)
    room(p, .4, .4, 8.4, 11.6, .6, 3.0, {"s": [(1.2, 3.6)], "e": [(8.4, 9.6)]}); wall(p, (.4, 4.4), (8.4, 4.4), .5, 3.0, [(5.4, 6.4)], (False, False))
    p.rect(2.0, 1.4, 1.7, .6, 0, .95, "block", 0); p.rect(1.0, 3.6, .5, 1.0, 0, 1.4, "wood", 0); p.rect(3.6, 3.8, 2.0, .5, 0, 1.5, "wood", 0); p.label("SHOP", 4.6, 2.2, 9); donkeymill(p, 2.6, 6.9); p.label("donkey mill", 2.6, 5.4, 6.5)
    p.ring(7.0, 10.2, 1.1, 0, 1.6, "fire", True, 24, 0); p.label("oven", 7.0, 10.2, 7); p.rect(3.0, 10.6, 2.2, .8, 0, .8, "wood", 0); p.label("kneading table", 3.0, 10.6, 6); p.rect(7.6, 6.4, .8, 1.6, 0, .8, "wood", 0); p.label("BAKEHOUSE", 5.6, 8.2, 8); jars(p, [(1.1, 9.2), (1.1, 8.6)])
    p.walk = ((2.8, -1.1), {"shop": (4.6, 2.0), "bakehouse": (5.2, 7.6), "oven": (5.4, 9.6), "table": (3.0, 9.8), "side door": (9.1, 9.4)}, [g]); return p


def bakery_hippos():
    p = Plan("bakery2", "36b. Small bakery", "a hand mill worked by a lever, two ovens, 7 x 9 m. Hippos", (-.6, -1.6, 7.6, 9.6)); p.cut = 1.5; p.roman = True; g = ground(p)
    room(p, .4, .4, 6.6, 8.6, .6, 3.0, {"s": [(3.2, 5.4)]}); wall(p, (.4, 3.6), (6.6, 3.6), .5, 3.0, [(.6, 1.6)], (False, False)); p.rect(5.35, 1.3, 1.7, .55, 0, .95, "block", 0); p.rect(1.0, 1.6, .5, 1.6, 0, 1.4, "wood", 0); p.label("SHOP", 3.0, 2.6, 8)
    p.ring(5.3, 7.4, .72, 0, 1.0, "fire", True, 22); p.ring(3.4, 7.6, .6, 0, .9, "fire", True, 22); millslab(p, 5.5, 4.8, 90); p.label("lever mill", 5.0, 5.7, 6.5); p.rect(1.1, 6.4, .7, 2.0, 0, .8, "wood", 0); p.label("table", 1.1, 6.4, 6.5, 90)
    p.walk = ((4.6, -1.1), {"shop": (2.4, 2.0), "ovens": (4.0, 6.3), "mill": (4.3, 4.8), "table": (2.0, 6.4)}, [g]); return p


def smithy(key, title, sub, roman, mirror=False, small=False):
    W, D = (4.6, 4.2) if small else (6.0, 5.2); p = Plan(key, title, sub, (-.7, -2.4, W + 1.5, D + 1.4)); p.cut = 1.5; p.roman = roman; g = ground(p); X = lambda x: W + .8 - x if mirror else x; r = random.Random(key); j = lambda: 0 if roman else r.uniform(-.1, .1)
    C, B, A, E = (.4 + j(), D + .4 + j()), (W + .4 + j(), D + .4 + j()), (.4, .3), (W + .4, .3); wall(p, A, C, .6, 2.8); wall(p, C, B, .6, 2.8); wall(p, B, E, .6, 2.8); posts(p, [(.4 + W / 2, .35)], 2.7, .11)
    p.rect(X(1.5), D - .4, 1.3, 1.1, 0, .75, "stone", 0); p.rect(X(2.55), D - .1, .7, .5, 0, .6, "goods", 0); p.ring(X(2.5), D - 1.9, .26, 0, .62, "wood", n=14); p.rect(X(3.8 if not small else 3.6), D - .1, 1.3, .55, 0, .8, "wood", 0); p.rect(X(.95), D - 2.4, .5, 1.0, 0, .5, "trough", 0)
    p.fixtures.append(("smith", dict(hearth=(X(1.5), D - .4), bellows=(X(2.55), D - .1), anvil=(X(2.5), D - 1.9)))); p.label("hearth", X(1.5), D - .4, 6.5); p.label("anvil", X(2.5), D - 2.4, 6.5); p.label("bellows", X(2.6), D + .05, 5.5); p.label("open front", W / 2, -.8, 7)
    p.walk = ((X(1.4), -1.6), {"anvil": (X(3.1), D - 1.9), "hearth": (X(1.6), D - 1.4), "water": (X(1.6), D - 2.6)}, [g]); return p


def smithy_town(): return smithy("smithy1", "37a. Smithy", "one open-fronted room, 6.6 x 5.8 m. Magdala, Gamla", False)
def smithy_small(): return smithy("smithy2", "37b. Small smithy", "5 x 4.8 m, the hearth on the other side. Capernaum", False, True, True)
def smithy_city(): return smithy("smithy3", "37c. City smithy", "squared stone, straight. Hippos", True, True)


def dyeworks(key, title, sub, vats, extra, bx):
    p = Plan(key, title, sub, bx); p.cut = 1.5; p.roman = True; g = ground(p); extra(p)
    for i, (x, y) in enumerate(vats): p.ring(x, y, .62, 0, .85, "stone", n=20); p.ring(x, y, .46, .3, .86, "water", False, 20)
    p.fixtures.append(("dyes", dict(vats=vats))); p.floor = g; return p


def dye_big():
    V = [(2.0 + 1.75 * i, 9.6) for i in range(5)] + [(2.0 + 1.75 * i, 7.4) for i in range(3)]
    def e(p):
        room(p, .4, .4, 11.6, 10.8, .6, 2.5, {"s": [(4.8, 6.4)]}); wall(p, (7.6, .4), (7.6, 4.6), .5, 2.8, [(2.6, 3.6)], (False, True)); wall(p, (7.6, 4.6), (11.6, 4.6), .5, 2.8, (), (True, False)); p.label("STORE\ndyes, wool", 9.6, 2.5, 7.5); p.rect(10.9, 2.4, .6, 2.6, 0, 1.5, "wood", 0)
        rack(p, 3.0, 4.6, 4.2, 0, 2.0); rack(p, 3.0, 2.6, 4.2, 0, 2.0); p.rect(3.0, 4.6, 3.8, .05, .5, 1.9, "cloth"); p.rect(10.6, 6.8, .9, 1.6, 0, .8, "wood", 0); p.label("round vats, 1 m across", 5.5, 8.5, 7.5); p.label("drying lines", 3.0, 3.6, 7)
        p.walk = ((6, -1.2), {"yard": (6.2, 5.4), "vats": (4.6, 8.4), "store": (9.2, 1.4), "lines": (3.0, 3.6)}, [p.shapes[0]["pts"]])
    return dyeworks("dye1", "38a. Dye works", "a walled yard with eight vats and drying lines, 12 x 11 m. Tiberias", V, e, (-.6, -1.6, 12.6, 11.8))


def dye_small():
    V = [(1.5, 2.2), (1.5, 3.9), (1.5, 5.6), (1.5, 7.3)]
    def e(p):
        room(p, .4, .4, 6.8, 9.6, .6, 2.5, {"s": [(2.8, 4.0)], "n": [(1.0, 2.2)]}); posts(p, [(3.0, 1.4), (3.0, 4.8), (3.0, 8.2)], 2.3); p.poly([(.7, .8), (3.3, .8), (3.3, 8.8), (.7, 8.8)], 2.3, 2.4, "reed", False); rack(p, 5.4, 6.8, 2.2, 90, 2.0); p.rect(5.4, 6.8, 1.9, .05, .5, 1.9, "cloth", 90); p.rect(6.1, 2.4, .6, 1.8, 0, .8, "wood")
        p.label("four vats under a shade", 4.4, 4.7, 6.5); p.walk = ((3.8, -1.2), {"vats": (2.6, 3.9), "lines": (4.3, 7), "back door": (5.0, 9.0)}, [p.shapes[0]["pts"]])
    return dyeworks("dye2", "38b. Small dye yard", "a narrow yard off a lane, 7 x 10 m. Tiberias", V, e, (-.6, -1.6, 7.8, 10.6))


def laundry(key, title, sub, four):
    p = Plan(key, title, sub, (-.6, -1.6, 11.6, 9.6)); p.cut = 1.5; p.roman = True; g = ground(p); room(p, .4, .4, 10.6, 8.6, .6, 2.6, {"s": [(6.6, 8.0)]})
    for i in range(4 if four else 3):
        x = 1.4 + 1.5 * i; p.rect(x - .72, 7.55, .16, 1.4, 0, 1.0, "stone"); p.ring(x, 7.5, .42, 0, .4, "stone", n=18); p.ring(x, 7.5, .32, .1, .41, "water", False, 18)
    x = 1.4 + 1.5 * (4 if four else 3); p.rect(x - .72, 7.55, .16, 1.4, 0, 1.0, "stone"); p.label("treading tubs between low walls", 3.4, 6.2, 6.5)
    for i in range(3): p.rect(1.9, 1.7 + 1.45 * i, 2.2, 1.45, 0, .65, "stone"); p.rect(1.9, 1.7 + 1.45 * i, 1.8, 1.05, .1, .66, "water", 0, False)
    p.strip([(3.1, 1.2), (4.2, 1.2), (4.2, -.2)], [.3] * 3, 0, .04, "low", False); p.label("three linked\nrinsing basins", 1.9, 3.1, 6.5); p.label("drain", 4.8, .95, 6)
    for i in range(2): rack(p, 8.0, 4.4 + 1.9 * i, 3.6, 0, 2.0); p.rect(8.0, 4.4 + 1.9 * i, 3.2, .05, .6, 1.9, "cloth")
    p.rect(9.8, 1.8, .7, 1.7, 0, .8, "wood"); p.label("drying lines", 8, 5.4, 7); p.walk = ((7.3, -1.2), {"tubs": (4.4, 6.5), "basins": (3.8, 3.2), "lines": (8, 5.3)}, [g]); return p


def laundry_a(): return laundry("laundry1", "39a. Laundry", "four treading tubs, three basins and drying lines, 11 x 9 m. Tiberias", True)
def laundry_b(): p = laundry("laundry2", "39b. Laundry of Hippos", "three tubs, the same basins", False); return p


def ropewalk(key, title, sub, shade):
    p = Plan(key, title, sub, (0, 0, 27, 6)); g = ground(p, .1); p.roman = not shade
    wall(p, (.4, 5.5), (26.5, 5.4 if shade else 5.5), .45, 1.3); posts(p, [(1.2, 2.2), (1.2, 3.8), (25.6, 2.2), (25.6, 3.8)], 1.5, .1); p.rect(1.2, 3.0, .16, 2.0, 1.0, 1.2, "wood", 0); p.rect(25.6, 3.0, .16, 2.0, 1.0, 1.2, "wood", 0)
    for i in range(5): p.rect(5 + 4.1 * i, 3.0, .1, 1.4, 0, .95, "wood", 0)
    p.fixtures.append(("ropes", dict(x=(1.3, 25.5), y=(2.4, 3.0, 3.6), z=1.1))); p.label("twisting hooks", 1.6, 1.1, 6.5); p.label("rests that carry the strands", 13, 1.6, 7)
    if shade: posts(p, [(9.0, 4.4), (12.4, 4.3)], 2.1); p.poly([(8.6, 4.0), (12.9, 3.9), (12.9, 5.7), (8.6, 5.7)], 2.1, 2.2, "reed", False); p.rect(10.6, 4.95, 1.6, .45, 0, .4, "wood", 0)
    p.ring(19.5, 4.6, .5, 0, .5, "reed", n=16); p.ring(20.8, 4.6, .42, 0, .4, "reed", n=16, seed=3); p.label("flax and hemp", 20.1, 5.6, 6); p.walk = ((3, .7), {"along": (13, 1.0), "end": (24.5, 1.2)}, [g]); return p


def rope_a(): return ropewalk("rope1", "40a. Rope walk", "25 m along a wall, with a shade. Capernaum", True)
def rope_b(): return ropewalk("rope2", "40b. Rope walk of Hippos", "the same length, a straight wall and no shade", False)


def glassworks():
    p = Plan("glass", "41. Glass workshop", "a shop, and two small furnaces in a yard behind, 7 x 11 m. Magdala", (-.6, -1.6, 7.8, 11.6)); p.cut = 1.5; g = ground(p); room(p, .4, .4, 6.7, 10.6, .55, 2.8, {"s": [(1.4, 3.6)]}, .1); wall(p, (.4, 4.2), (6.7, 4.1), .5, 2.8, [(4.4, 5.4)], (False, False))
    p.rect(2.4, 1.4, 1.8, .55, 0, .9, "wood", 0); p.rect(1.0, 3.2, .5, 1.2, 0, 1.6, "wood", 0); p.rect(6.0, 1.8, .5, 1.8, 0, 1.6, "wood", 0); p.label("SHOP", 3.8, 2.9, 8)
    p.ring(1.9, 8.8, .6, 0, 1.1, "fire", n=20); p.ring(4.4, 9.2, .5, 0, .95, "fire", n=20); p.rect(3.1, 7.2, .5, .4, 0, .45, "wood", 10); p.ring(5.9, 7.2, .5, 0, .3, "goods", n=11, wob=.12); p.rect(1.3, 5.6, 1.1, .8, 0, .7, "wood", 0); p.label("YARD\nfurnaces", 3.2, 6.1, 7.5); p.label("broken glass", 5.6, 6.3, 6)
    p.fixtures.append(("glass", dict(at=[(1.9, 8.8), (4.4, 9.2)], heap=(5.9, 7.2)))); p.walk = ((2.7, -1.1), {"shop": (4.2, 2.0), "furnaces": (3.1, 8.2), "heap": (5.2, 6.2)}, [g]); return p


def quarry(key, title, sub, lime):
    p = Plan(key, title, sub, (0, 0, 26, 16)); g = ground(p, .1); r = random.Random(key); col = "rock"
    for k, (h, y) in enumerate(((1.2, 10.6), (2.5, 12.2), (3.9, 13.8))):
        q = [(.3, y)]; x = .3
        while x < 24: w = r.uniform(2.2, 4.4); d = r.uniform(-.6, .7); q += [(x, y + d), (min(25.7, x + w), y + d)]; x += w
        q[-1] = (25.7, q[-1][1]); q = [q[0]] + q[1:]; q = [a for i, a in enumerate(q) if i == 0 or math.dist(a, q[i - 1]) > .05]; p.poly(q + [(25.7, 15.8), (.3, 15.8)], 0, h, col)
    for x, y, w, d, h, t in ((4.0, 7.4, 2.4, 1.4, .9, 6), (8.6, 6.4, 1.8, 1.2, .5, -12), (13.2, 7.6, 3.0, 1.5, .9, 3), (20.6, 7.0, 2.0, 1.2, .5, 18)): p.rect(x, y, w, d, 0, h, "block", t)
    p.ring(17.2, 7.2, 1.2, 0, .45, "rock", n=16, wob=.08, seed=4); p.label("chips", 17.2, 5.6, 6.5); p.rect(10.2, 2.6, 1.1, 2.2, .05, .25, "wood", 80); p.label("sledge", 10.2, 1.5, 6.5)
    posts(p, [(2.0, 2.0), (5.2, 1.9), (5.3, 4.4), (2.1, 4.5)], 2.1); p.poly([(1.7, 1.6), (5.6, 1.5), (5.7, 4.8), (1.8, 4.9)], 2.1, 2.2, "reed", False); p.rect(3.6, 3.9, 1.7, .5, 0, .7, "wood", 0); p.label("masons' shade", 3.6, 2.8, 7)
    p.label("stepped face, 25 m" + ("" if lime else "\nwedge slots along each ledge"), 13, 9.1, 8); p.fixtures.append(("quarryface", dict(lime=lime))); p.walk = ((13, .9), {"face": (13, 9.3), "blocks": (6.2, 6.6), "shade": (3.6, 2.8), "sledge": (12, 2.6), "east": (23.4, 8)}, [g]); return p


def quarry_basalt(): return quarry("quarry1", "42a. Basalt quarry and yard", "a stepped face 25 m long, half-cut blocks, a sledge. Chorazin", False)
def quarry_lime(): return quarry("quarry2", "42b. Limestone quarry", "pale rock with square channels round the blocks. Near Tiberias", True)


def limekiln():
    p = Plan("limekiln", "43. Lime kiln", "a stone-lined pit, 3 m across, in a slope. Outside Tiberias", (0, 0, 10, 11)); p.cut = 9; g = ground(p, .1)
    p.poly([(.4, 4.4), (3.6, 3.8), (4.2, 3.8), (4.2, 5.4), (5.4, 5.4), (5.4, 3.8), (6.2, 3.8), (9.6, 4.5), (9.7, 10.8), (.3, 10.8)], 0, 2.4, "earth"); p.ring(4.8, 7.2, 2.0, 0, 2.9, "stone", True, 26, .02); p.ring(4.8, 7.2, 1.5, .5, 2.91, "ash", False, 26)
    p.rect(8.0, 1.6, 2.2, 1.2, 0, .8, "wood", 5); p.ring(2.0, 1.8, .9, 0, .6, "white", n=16, wob=.08); p.label("stoke hole", 4.8, 4.5, 6.5); p.label("brushwood", 8.0, 2.7, 6.5); p.label("burnt lime", 2.0, 3.0, 6.5); p.label("fire pit, 3 m deep", 4.8, 7.2, 7.5)
    p.fixtures.append(("limekiln", dict(at=(4.8, 7.2), r=1.5))); p.walk = ((5, .7), {"stoke hole": (4.8, 3.4), "wood": (6.6, 2.2), "lime": (3.2, 1.2)}, [g]); return p


def cupcave():
    p = Plan("cupcave", "44. Stone cup workshop", "a cave cut in white chalk, full of cores. The road to Sepphoris", (0, 0, 12, 12)); p.cut = 2; g = ground(p)
    g4.carve(p, [(.3, 3.2), (4.0, 2.4), (8.0, 2.6), (11.7, 3.4), (11.6, 11.7), (.4, 11.7)], [[(4.9, 1.8), (7.2, 1.8), (7.3, 4.0), (9.8, 4.2), (10.2, 7.4), (8.0, 8.0), (7.8, 10.4), (4.6, 10.6), (4.4, 8.4), (1.9, 8.2), (1.8, 5.0), (4.8, 4.2)]], 3.4, "white")
    p.rect(9.1, 5.6, 1.4, .6, 0, .75, "wood", 88); p.ring(3.0, 7.2, .8, 0, .45, "white", n=14, wob=.1); p.ring(6.2, 9.7, .6, 0, .35, "white", n=14, wob=.1, seed=6); p.rect(2.6, 5.4, 1.1, .45, 0, .4, "wood", 80); p.ring(2.4, 1.4, 1.0, 0, .5, "white", n=16, wob=.1, seed=9)
    p.label("lathe", 9.7, 6.8, 6.5); p.label("cores", 3.0, 8.0, 6.5); p.label("waste heap", 2.4, .3 + .1, 6.5); p.fixtures.append(("cups", dict(lathe=(9.1, 5.6), heaps=[(3.0, 7.2), (6.2, 9.7), (2.4, 1.4)]))); p.walk = ((6, .8), {"cave": (6, 6), "lathe": (8.2, 5.6), "cores": (4.1, 6.4), "back": (6, 8.6)}, [g]); return p


# ------------------------------------------------------ shops and markets

def shop(key, title, sub, roman, goods):
    """One room of a row; the rooms stand side by side and share their walls."""
    p = Plan(key, title, sub, (-.6, -1.8, 4.6, 5.8)); p.cut = 1.5; p.roman = roman; g = ground(p); k = 0 if roman else .07; r = random.Random(key); j = lambda: r.uniform(-k, k)
    A, B, C, D = (.25, .3), (3.75, .3), (3.75 + j(), 4.9 + j()), (.25 + j(), 4.9 + j()); wall(p, A, B, .5, 3.0, [(.5, 3.0)]); wall(p, B, C, .5, 3.0); wall(p, C, D, .5, 3.0); wall(p, D, A, .5, 3.0); goods(p); p.label("shutters by day\nstand inside", 2, -.9, 6)
    p.walk = ((2.9, -1.3), {"counter": (2.9, .3), "inside": (2.4, 2.6)}, [g]); return p


def shop_cloth(): return shop("shop1", "45a. Cloth shop", "one room, 3.5 x 4.6 m, for rows. Magdala", False, lambda p: (p.rect(1.35, .9, 1.4, .5, 0, .85, "wood"), p.rect(.85, 3.0, .5, 2.6, 0, 1.7, "wood"), p.rect(2.6, 4.3, 1.4, .5, 0, .8, "cloth")))
def shop_pots(): return shop("shop2", "45b. Pot shop", "shelves and floor full of pots. Magdala", False, lambda p: (p.rect(1.3, .95, 1.3, .55, 0, .8, "block"), p.rect(2.0, 4.35, 2.6, .45, 0, 1.7, "wood"), jars(p, [(.85, 2.2), (.85, 2.8), (.85, 3.4), (3.2, 3.5)])))
def shop_food(): return shop("shop3", "45c. Food shop", "a stone counter with jars set in it. Tiberias, Hippos", True, lambda p: (p.rect(1.35, .95, 1.4, .6, 0, .95, "stone"), p.rect(.9, 2.4, .6, 1.8, 0, .95, "stone"), p.ring(3.0, 4.2, .4, 0, .9, "fire", n=18)))
def shop_craft(): return shop("shop4", "45d. Craft shop", "a workbench by the door, tools on the wall. Tiberias, Hippos", True, lambda p: (p.rect(1.4, 1.1, 1.5, .7, 0, .8, "wood"), p.ring(1.4, 1.95, .2, 0, .42, "wood", n=12), p.rect(2.0, 4.35, 2.6, .45, 0, 1.6, "wood"), p.rect(.85, 3.2, .5, .9, 0, .5, "wood")))
def shop_empty(): return shop("shop5", "45e. Shut shop", "empty, for rent or closed for the Sabbath", False, lambda p: (p.rect(3.1, 4.2, .7, .5, 0, .45, "wood", 12), jars(p, [(.9, 4.2)])))


def colonnade(p, x0, y0, x1, y1, step, d, h, col="limestone", posts_="stone"):
    """A covered walk along a wall: columns from one point to the other, a roof d deep behind them."""
    L = math.dist((x0, y0), (x1, y1)); n = max(1, round(L / step))
    for i in range(n + 1): p.ring(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, .28, 0, h, posts_, n=16)


def market_magdala():
    p = Plan("market1", "46a. Market square of Magdala", "paved, 45 x 35 m, stalls in rows. The shop rows stand round it", (0, 0, 45, 35)); g = ground(p); p.poly([(.2, .2), (44.8, .3), (44.7, 34.7), (.3, 34.8)], 0, .04, "pave", False); r = random.Random(4); kinds = ("reed", "cloth", "open")
    for j, y in enumerate((8, 16, 24.5)):
        for i in range(6): g1.stall(p, 6.4 + 6.4 * i + r.uniform(-.4, .4), y + r.uniform(-.3, .3), r.uniform(-5, 5) + 180 * (j % 2), kinds[(i + 2 * j) % 3])
    p.rect(22.5, 31.2, 3.6, 1.2, 0, .45, "low", 0); p.rect(8, 32, 3.0, .6, 0, .5, "trough", 1); p.rect(38, 32, 2.6, .5, 0, .42, "bench", -2); p.label("hiring step", 22.5, 32.5, 7); p.walk = ((2, 2), {"middle": (22, 12), "north": (22, 28.5), "far corner": (43, 33)}, [g]); return p


def market_city(key, title, sub, W, D, seed):
    p = Plan(key, title, sub, (0, 0, W, D)); p.roman = True; g = ground(p); p.rect(W / 2, D / 2, W - .4, D - .4, 0, .04, "pave", 0, False); r = random.Random(seed)
    colonnade(p, 3.2, D - 3.6, W - 3.2, D - 3.6, 3.0, 3.2, 3.6); p.rect(W / 2, D - .6, W - .8, .6, 0, 4.0, "wall"); p.poly([(1.6, D - 4.0), (W - 1.6, D - 4.0), (W - 1.6, D - .4), (1.6, D - .4)], 4.0, 4.3, "earth", False); p.label("covered walk", W / 2, D - 2.2, 7.5)
    for i in range(int((W - 6) / 5.4)): g1.stall(p, 5.6 + 5.4 * i, D * .38 + r.uniform(-.3, .3), r.uniform(-3, 3), ("cloth", "open", "reed")[i % 3])
    p.rect(W - 2.0, D * .45, .6, 2.6, 0, .5, "bench"); p.walk = ((1, 1), {"square": (W / 2, D * .62), "walk": (W / 2, D - 2.2), "bench": (W - 3, D * .45)}, [g]); return p


def market_tiberias(): return market_city("market2", "46b. Market square of Tiberias", "basalt paving and a covered walk along one side, 30 x 22 m", 30, 22, 2)
def market_hippos(): return market_city("market3", "46c. Market square of Hippos", "25 x 13 m, as much as was dug of the later square", 25, 14, 5)
def market_town():
    p = Plan("market4", "46d. Earth market", "stalls round a trodden open space, no paving. Capernaum, villages", (0, 0, 20, 16)); g = ground(p, .1)
    for x, y, t, k in ((4, 12.6, 5, "reed"), (9.4, 13.2, -4, "open"), (15.2, 12.4, 3, "cloth"), (16.8, 6.4, 92, "reed"), (3.4, 6.2, 85, "open")): g1.stall(p, x, y, t, k)
    p.rect(10, 7.4, 2.0, .5, 0, .42, "bench", 12); p.ring(8.0, 4.0, .5, 0, .45, "block", n=11, wob=.1); p.walk = ((10, 1), {"middle": (10, 5), "back": (6.6, 11), "side": (14.6, 8)}, [g]); return p


ALL = [wine_simple, wine_double, wine_slope, wine_ruin, huts, hut_raised, pen_woven, pen_stone, pen_kids, grain_town, grain_city, dove_tower, dove_cave, bakery_tiberias, bakery_hippos, smithy_town, smithy_small, smithy_city, dye_big, dye_small,
       laundry_a, laundry_b, rope_a, rope_b, glassworks, quarry_basalt, quarry_lime, limekiln, cupcave, shop_cloth, shop_pots, shop_food, shop_craft, shop_empty, market_magdala, market_tiberias, market_hippos, market_town]
