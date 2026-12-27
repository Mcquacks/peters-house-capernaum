"""Group 8, the rest of the Buildings tab, part 4: Greek and Roman buildings,
and the rule and law of the towns.

These are built the Roman way, as the centurion's house is: straight walls,
square corners, even courses of squared stone, white lime with red bands, flat
roofs (no tiles in this country before AD 70) and high barred windows. Only
the toll post is village work. Meters, x east, y north; see ../SOURCES.md.
"""
import math, random

from . import group7 as g7

g1, g4, Plan, base, rot, wall, posts, jars, box, ground, steps, rack, room, column = g7.g1, g7.g4, g7.Plan, g7.base, g7.rot, g7.wall, g7.posts, g7.jars, g7.box, g7.ground, g7.steps, g7.rack, g7.room, g7.column


def new(key, title, sub, bx, cut=1.7):
    p = Plan(key, title, sub, bx); p.cut = cut; p.roman = True; p.floor = ground(p); return p


def walls(p, t, h, *runs):
    """Runs of wall: (x0, y0, x1, y1, [(from, to)...]), joined at their ends by overlapping."""
    for x0, y0, x1, y1, *g in runs: wall(p, (x0, y0), (x1, y1), t, h, g[0] if g else (), (True, True))


def cols(p, x0, y0, x1, y1, n, r=.3, h=4.0):
    for i in range(n): column(p, x0 + (x1 - x0) * i / max(1, n - 1), y0 + (y1 - y0) * i / max(1, n - 1), r, h)


# ------------------------------------------------------------- the temples

def temple_hippos():
    p = new("temple1", "54. Greek temple of Hippos", "12 x 20 m on a stepped base, four columns in front, an altar, a walled court of 24 x 36 m", (-1, -2, 25, 37)); walls(p, .6, 3.4, (.3, .3, 23.7, .3, [(10.4, 13.0)]), (23.7, .3, 23.7, 36), (23.7, 36, .3, 36), (.3, 36, .3, .3))
    p.poly([(.6, .6), (23.4, .6), (23.4, 35.7), (.6, 35.7)], 0, .04, "pave", False)
    for i, k in enumerate((.9, .6, .3)): p.poly([(6 - k, 13.4 - k), (18 + k, 13.4 - k), (18 + k, 33.4 + k), (6 - k, 33.4 + k)], 0, .3 * (i + 1), "low", False)
    p.poly([(6, 13.4), (18, 13.4), (18, 33.4), (6, 33.4)], 0, 1.2, "low", False); cols(p, 6.8, 14.2, 17.2, 14.2, 4, .42, 7.2); cols(p, 6.8, 17.2, 17.2, 17.2, 2, .42, 7.2)
    H = 7.2; wall(p, (6.6, 19.6), (17.4, 19.6), .8, H, [(4.4, 6.4)]); wall(p, (17.4, 19.6), (17.4, 32.8), .8, H); wall(p, (17.4, 32.8), (6.6, 32.8), .8, H); wall(p, (6.6, 32.8), (6.6, 19.6), .8, H)
    p.rect(12, 30.6, 1.8, 1.8, 1.2, 2.2, "stone"); p.label("statue base", 12, 28.9, 6.5); p.label("INNER ROOM", 12, 25, 8); p.label("PORCH", 12, 16, 8); p.rect(12, 6.6, 3.2, 2.0, 0, 1.1, "stone"); p.label("altar", 12, 6.6, 7); p.label("WALLED COURT", 12, 10.2, 8)
    p.rect(3.0, 8, .6, 2.8, 0, .45, "bench"); p.rect(21, 8, .6, 2.8, 0, .45, "bench"); p.walk = ((12, -1.4), {"court": (12, 3), "altar": (9.6, 6.6), "behind": (3, 34.6), "side": (21.5, 20)}, [p.floor]); return p


def temple_beth(done):
    p = new("temple2" if done else "temple3", "55b. Temple to the emperor's family, open" if done else "55a. Temple to the emperor's family, being built", "20 x 6 m, porch, two rooms and a back porch. Bethsaida, " + ("from AD 30" if done else "Act 1"), (-2.5, -3, 23, 9.4))
    p.poly([(-.6, -.6), (20.6, -.6), (20.6, 6.6), (-.6, 6.6)], 0, .3, "low", False); p.poly([(-.3, -.3), (20.3, -.3), (20.3, 6.3), (-.3, 6.3)], 0, .6, "low", False); r = random.Random(3); H = 6.0
    for a, b, g in (((3.2, .45), (17.6, .45), ()), ((17.6, 5.55), (3.2, 5.55), ()), ((7.4, .45), (7.4, 5.55), ((2.0, 3.1),)), ((3.2, .45), (3.2, 5.55), ((1.8, 3.3),)), ((17.6, .45), (17.6, 5.55), ())):
        wall(p, a, b, .8, H if done else r.choice((1.2, 1.8, 2.4)), g, (False, False) if a[0] == b[0] else (True, True))
    for x in (.9, 19.7):
        for y in (1.4, 4.6): column(p, x, y, .38, H if done else (.9 if x > 5 else 2.4))
    p.label("porch", 1.8, 3, 7, 90); p.label("ante-\nroom", 5.3, 3, 7); p.label("MAIN ROOM", 12, 3, 9); p.label("back porch", 18.9, 3, 6.5, 90); goals = {"porch": (-1.4, 3), "north side": (10, 7.6), "south side": (10, -1.8)}
    if done: p.rect(16.2, 3, 1.2, 1.6, .6, 1.5, "stone"); p.rect(3.0, -2, .7, .7, 0, .9, "block")
    else:
        for x, y, w, d, h, t in ((4, 8.4, 2.4, 1.0, .9, 3), (9.6, 8.6, 1.8, .9, .5, -6), (15, -2.1, 2.6, 1.1, .9, 4)): p.rect(x, y, w, d, 0, h, "block", t)
        p.rect(20.9, 8.2, 1.9, .75, 0, .72, "block", 80); p.label("drums", 21.9, 7, 6.5)
        for x in (5, 8, 11): posts(p, [(x, 7.25)], 3.6, .06)
        p.rect(8, 7.25, 7.0, .6, 1.8, 1.86, "wood", 0, False); p.label("scaffold", 8, 7.9, 6); goals["north side"] = (13, 7.4)
    p.walk = ((-2, -2.6), goals, [p.floor]); return p


def temple_open(): return temple_beth(True)
def temple_built(): return temple_beth(False)


def shrine(key, title, sub, f):
    p = new(key, title, sub, (0, 0, 4, 4)); f(p); p.walk = ((.7, .5), {"front": (2, 1.0)}, [p.floor]); return p


def shrine_a(): return shrine("shrine1", "56a. Shrine by the stair", "a niche in a small pillar, a shelf for gifts. Hippos", lambda p: (p.rect(2, 2.5, .9, .7, 0, 1.6, "stone"), p.rect(2, 2.05, .7, .35, 0, .7, "low"), p.fixtures.append(("niche", dict(at=(2, 2.5))))))
def shrine_b(): return shrine("shrine2", "56b. Altar at the gate", "a waist-high block with a hollow for the fire. Hippos", lambda p: (p.rect(2, 2.3, 1.1, 1.0, 0, .18, "low"), p.rect(2, 2.3, .65, .6, .18, 1.05, "block")))
def shrine_c(): return shrine("shrine3", "56c. Harbor shrine", "a little temple front on a base, a carved figure inside. Hippos", lambda p: (p.rect(2, 2.6, 1.3, 1.0, 0, .8, "stone"), p.rect(2, 2.85, 1.2, .3, .8, 1.9, "stone"), column(p, 1.5, 2.25, .08, 1.7), column(p, 2.5, 2.25, .08, 1.7), p.poly([(1.35, 2.1), (2.65, 2.1), (2.65, 3.05), (1.35, 3.05)], 1.75, 1.95, "low", False)))


# --------------------------------------------------------- rule and the law

def toll():
    p = Plan("toll", "57. Toll post", "a mud-brick hut, 5 x 4 m, with a bar across the road and a pen. The Jordan crossing", (0, -2, 16, 11)); p.cut = 1.5; g = ground(p, .1); wall(p, (1.4, 5.4), (6.4, 5.3), .5, 2.6, [(2.0, 2.95)]); wall(p, (6.4, 5.3), (6.5, 9.4), .5, 2.6); wall(p, (6.5, 9.4), (1.3, 9.5), .5, 2.6); wall(p, (1.3, 9.5), (1.4, 5.4), .5, 2.6)
    p.rect(2.3, 8.6, 1.6, .6, 0, .1, "cloth"); p.rect(5.2, 8.4, 1.1, .6, 0, .75, "wood"); p.poly([(0, .4), (16, .2), (16, 3.2), (0, 3.5)], 0, .04, "earth", False); p.label("ROAD TO THE FORD", 3, 1.9, 7.5); posts(p, [(8.2, 4.0)], 1.1, .09); p.rect(8.2, 2.1, .1, 3.6, .95, 1.05, "wood", 0, False); posts(p, [(5.2, 4.0), (2.4, 4.0)], 2.1); p.poly([(2.1, 3.8), (5.6, 3.7), (5.6, 5.1), (2.1, 5.2)], 2.1, 2.2, "reed", False)
    wall(p, (9.8, 5.2), (15.2, 5.1), .4, 1.2, [(1.8, 3.0)]); wall(p, (15.2, 5.1), (15.3, 10.2), .4, 1.2); wall(p, (15.3, 10.2), (9.7, 10.3), .4, 1.2); wall(p, (9.7, 10.3), (9.8, 5.2), .4, 1.2); p.rect(12.4, 9.7, 2.0, .5, 0, .45, "trough"); p.label("pen", 12.5, 7.6, 8); p.label("hut", 4, 7.2, 8); p.walk = ((1, 2), {"bar": (7.2, 2), "hut": (4, 7), "pen": (12, 7.4), "beyond the bar": (12, 2)}, [g]); return p


def gate_tiberias():
    p = new("gate1", "58a. South gate of Tiberias", "two round towers, 7 m across, a 3.6 m passage and a paved square behind", (-11, -7, 11, 17), 1.7); H = 9.0
    for s in (-1, 1):
        p.ring(s * 5.6, 0, 3.5, 0, H, "wall", True, 40); wall(p, (s * 2.1, 1.2), (s * 2.1, 6.4), .8, 6.4, (), (False, True)); wall(p, (s * 2.1, 6.4), (s * 8.9, 6.4), .8, 6.4, [(3.2, 4.2)], (False, True)); wall(p, (s * 8.9, 6.4), (s * 8.9, .9), .8, 6.4, (), (False, True)); column(p, s * 2.3, 9.0, .32, 4.4); column(p, s * 5.6, 9.0, .32, 4.4)
    p.poly([(-1.75, -6.6), (1.75, -6.6), (1.75, 6.8), (-1.75, 6.8)], 0, .05, "pave", False); p.poly([(-10.6, 6.9), (10.6, 6.9), (10.6, 16.6), (-10.6, 16.6)], 0, .05, "pave", False); p.poly([(-2.2, 2.4), (2.2, 2.4), (2.2, 6.6), (-2.2, 6.6)], 4.6, 6.4, "wall", False); p.rect(0, 2.5, 3.4, .5, 0, .06, "low", 0, False)
    p.label("guardroom", -5.8, 4.7, 7); p.label("guardroom", 5.8, 4.7, 7); p.label("PAVED SQUARE", 0, 13, 9); p.label("two leaves of wood\nand iron", 0, 4.4, 6); p.rect(-8.1, 4.8, .6, 1.8, 0, .45, "bench"); p.rect(8.0, 4.8, .6, 1.8, 0, 1.4, "wood")
    p.walk = ((0, -6), {"passage": (0, 4), "square": (0, 12), "west guardroom": (-5.4, 5.4), "east guardroom": (5.4, 5.4)}, [p.floor]); return p


def gate_hippos():
    p = new("gate2", "58b. East gate of Hippos", "a passage of 3.2 m, one round tower of 8 m and one square one, after the dig", (-12, -6, 9, 13), 1.7); H = 9.0; g4.ring_wall(p, -5.8, 0, 3.2, (62, 84), 1.6, H, "wall", 0, 1, 40, uneven=.012); p.rect(4.2, 0, 5.0, 5.0, 0, 8.0, "wall")
    wall(p, (1.9, 2.5), (1.9, 7.4), .8, 6.2, (), (False, True)); wall(p, (-1.9, 1.2), (-1.9, 7.4), .8, 6.2, [(4.3, 5.3)], (False, True)); wall(p, (-1.9, 7.4), (-9.4, 7.4), .8, 6.2, (), (False, True)); wall(p, (-9.4, 7.4), (-9.4, 1.6), .8, 6.2, (), (False, False)); p.poly([(-1.5, -5.6), (1.5, -5.6), (1.5, 12.6), (-1.5, 12.6)], 0, .05, "pave", False); p.poly([(-2.0, 3.2), (2.0, 3.2), (2.0, 7.7), (-2.0, 7.7)], 4.4, 6.2, "wall", False)
    p.label("round tower\n8 m across", -5.8, 0, 7); p.label("guardroom", -5.8, 5.9, 7); p.label("street", 0, 10.4, 8); p.rect(-8.6, 6.0, .6, 1.8, 0, .45, "bench"); p.walk = ((0, -5), {"passage": (0, 5), "guardroom": (-5, 5.8), "street": (0, 11.6)}, [p.floor]); return p


def jail():
    p = new("jail", "59. Jail", "three cells of 2 x 3 m behind a guard's room, beside the south gate. Tiberias", (-.8, -1.8, 9, 8.6), 1.5); walls(p, .7, 2.7, (.35, .35, 7.85, .35, [(5.0, 6.0)]), (7.85, .35, 7.85, 7.4), (7.85, 7.4, .35, 7.4), (.35, 7.4, .35, .35)); wall(p, (.35, 3.6), (7.85, 3.6), .5, 2.7, [(1.1, 1.85), (3.5, 4.25), (5.9, 6.65)], (False, False)); wall(p, (2.75, 3.6), (2.75, 7.4), .45, 2.7, (), (False, False)); wall(p, (5.3, 3.6), (5.3, 7.4), .45, 2.7, (), (False, False))
    p.rect(1.6, 1.6, 1.5, .7, 0, .75, "wood"); p.rect(3.0, 1.5, .35, .9, 0, .42, "wood"); [p.rect(x, 6.6, 1.7, .55, 0, .1, "cloth") for x in (1.75, 4.05, 6.4)]; p.label("guard", 3.6, 2.2, 8); [p.label("cell", x, 5.4, 7.5) for x in (1.7, 4.0, 6.5)]; p.walk = ((5.8, -1.3), {"guard": (3.6, 2.3), "cell 1": (1.8, 5), "cell 2": (4.1, 5), "cell 3": (6.6, 5)}, [p.floor]); return p


def barracks():
    p = new("barracks", "60. Barracks", "six rooms for eight men each round a yard, 25 x 15 m. Tiberias", (-.8, -1.8, 26, 16.6), 1.5); H = 3.0; walls(p, .6, H, (.3, .3, 24.9, .3, [(11.2, 13.8)]), (24.9, .3, 24.9, 15.2), (24.9, 15.2, .3, 15.2), (.3, 15.2, .3, .3))
    wall(p, (.3, 9.6), (24.9, 9.6), .5, H, [(1.9 + 4.1 * i, 2.8 + 4.1 * i) for i in range(6)], (False, False)); [wall(p, (.3 + 4.1 * i, 9.6), (.3 + 4.1 * i, 15.2), .45, H, (), (False, False)) for i in range(1, 6)]
    for i in range(6): p.rect(1.6 + 4.1 * i, 14.2, 1.8, 1.0, 0, .4, "wood"); p.rect(3.5 + 4.1 * i, 13.2, .8, 1.9, 0, .4, "cloth")
    for x0, x1, xw in ((.3, 5.2, 5.2), (24.9, 20.0, 20.0)): wall(p, (xw, .3), (xw, 6.3), .45, H, [(2.6, 3.5)], (False, False)); wall(p, (x0, 6.3), (xw, 6.3), .45, H, (), (False, True)); p.rect((x0 + x1) / 2, 1.6, 2.0, .9, 0, .4, "cloth")
    p.ring(12.5, 5.2, .5, 0, .3, "block", n=12); posts(p, [(9.2, 5.6), (15.8, 5.4)], 1.7, .09); p.label("ROOMS OF EIGHT", 12.6, 11.4, 8); p.label("officer", 2.6, 4.2, 7); p.label("arms", 22.6, 4.2, 7); p.label("YARD, practice posts", 12.5, 7.4, 8); p.walk = ((12.8, -1.3), {"yard": (12.5, 3.4), "first room": (2.6, 11), "last room": (23.0, 11), "officer": (3.6, 3.4), "arms": (21.4, 3.4)}, [p.floor]); return p


def bank():
    p = new("bank", "61. Bank and archive", "a hall with two columns, a barred strongroom and shelves of scrolls, 12 x 15 m. Tiberias", (-.8, -3.4, 13, 16.4), 1.6); H = 4.4; walls(p, .7, H, (.35, .35, 11.85, .35, [(4.9, 6.6)]), (11.85, .35, 11.85, 14.9), (11.85, 14.9, .35, 14.9), (.35, 14.9, .35, .35)); wall(p, (.35, 9.6), (11.85, 9.6), .7, H, [(2.2, 3.1), (8.8, 9.7)], (False, False)); wall(p, (7.4, 9.6), (7.4, 14.9), .7, H, (), (False, False))
    cols(p, 3.6, 5.0, 8.6, 5.0, 2, .34, 4.2); cols(p, 3.8, -1.6, 8.4, -1.6, 2, .32, 3.8); p.poly([(2.8, -2.4), (9.4, -2.4), (9.4, 0), (2.8, 0)], 0, .16, "low", False); p.rect(6.1, 7.6, 3.2, .8, 0, .85, "wood"); p.rect(1.2, 5, .6, 3.6, 0, 2.2, "wood"); p.rect(11.0, 5, .6, 3.6, 0, 2.2, "wood"); [p.rect(3.9, 11.2 + 1.5 * i, 3.4, .45, 0, 2.2, "wood") for i in range(3)]; p.rect(10.7, 12.6, 1.1, 2.6, 0, .7, "wood"); p.rect(8.6, 14.0, 1.0, .7, 0, .6, "wood")
    p.label("HALL", 6.1, 3.0, 9); p.label("changers' table", 6.1, 7.6, 6); p.label("SCROLLS", 1.7, 13.4, 6.5, 90); p.label("STRONGROOM", 9.4, 11.2, 7); p.walk = ((6.1, -3), {"hall": (6.1, 3), "behind the table": (6.1, 8.7), "scrolls": (1.4, 11.8), "strongroom": (9.0, 11.4)}, [p.floor]); return p


def baths():
    p = new("baths", "62. Bathhouse of Tiberias", "the full set of rooms, 24 x 17 m, with an exercise yard", (-.8, -1.8, 25, 18), 1.6); H = 4.2; walls(p, .7, H, (.35, .35, 23.85, .35, [(2.4, 3.8)]), (23.85, .35, 23.85, 16.65, [(12.2, 13.2)]), (23.85, 16.65, .35, 16.65), (.35, 16.65, .35, .35)); wall(p, (.35, 8.2), (23.85, 8.2), .7, H, [(2.4, 3.6), (9.2, 10.2)], (False, False))
    wall(p, (6.6, 8.2), (6.6, 16.65), .6, H, [(3.4, 4.4)], (False, False)); wall(p, (12.2, 8.2), (12.2, 16.65), .6, H, [(1.3, 2.3)], (False, False)); wall(p, (15.9, 8.2), (15.9, 16.65), .6, H, [(1.3, 2.3)], (False, False)); wall(p, (19.6, 8.2), (19.6, 16.65), .7, H, (), (False, False)); wall(p, (16.4, .35), (16.4, 8.2), .6, H, [(4.6, 5.6)], (False, False)); cols(p, 5.6, 5.4, 14.6, 5.4, 4, .28, 3.4); cols(p, 5.6, 2.2, 5.6, 5.4, 2, .28, 3.4)
    p.label("CHANGING ROOM", 3.5, 12.4, 7); p.rect(1.0, 12.4, .55, 7.0, 0, .45, "bench"); p.label("COLD ROOM", 9.4, 10.2, 7); p.rect(9.4, 14.6, 4.4, 2.8, 0, .4, "stone"); p.rect(9.4, 14.6, 3.6, 2.0, -.9, .41, "water", 0, False); p.label("WARM", 14.0, 12.4, 7.5); p.rect(14.0, 15.9, 2.8, .5, 0, .45, "bench"); p.label("HOT", 17.7, 12.0, 7.5); p.rect(17.7, 15.2, 3.0, 2.0, 0, .6, "stone"); p.rect(17.7, 15.2, 2.4, 1.4, .1, .61, "water", 0, False); p.ring(18.4, 9.6, .5, 0, .85, "stone", n=22); p.rect(20.5, 13.4, 1.0, 1.4, 0, 1.2, "fire"); p.label("furnace\nand wood", 21.9, 10.6, 6.5); p.rect(22.6, 15.4, 1.4, 1.6, 0, .9, "wood")
    p.label("EXERCISE YARD", 10.4, 3.4, 8); p.label("LATRINE", 20, 5.8, 7); p.rect(23.1, 4.2, .6, 6.2, 0, .45, "bench"); p.rect(20.2, .95, 5.0, .5, 0, .45, "bench"); p.walk = ((3.4, -1.3), {"yard": (9, 4), "changing room": (3.6, 11), "cold room": (9.4, 11.4), "warm room": (14, 12.8), "hot room": (17.6, 12.8), "latrine": (19.4, 4.4), "furnace yard": (22, 12.4)}, [p.floor]); return p


def palace():
    p = new("palace", "63. Palace of Antipas", "60 x 40 m on two terraces, a columned court, a great hall, and a garden toward the lake. Tiberias", (-1, -3, 61, 41), 5.6); U = 1.8; H = 4.4; T = U + 4.6
    p.poly([(.4, .4), (30.4, .4), (30.4, 39.6), (.4, 39.6)], 0, U, "pave", False); walls(p, .8, T, (.4, .4, 30, .4), (30, 39.6, .4, 39.6), (.4, 39.6, .4, .4, [(18.2, 21.0)])); walls(p, .8, H, (30, .4, 59.6, .4, [(13.6, 16.4)]), (59.6, 39.6, 30, 39.6)); wall(p, (30, .4), (30, 39.6), .8, T, [(18.2, 21.0)], (False, False)); steps(p, 32.2, 18.2, 30.4, 21.0, 6, 0, U, "x")
    # upper terrace: great hall north, rooms south, a small columned court between
    wall(p, (.4, 26.4), (30, 26.4), .7, T, [(3.0, 4.2), (13.8, 16.2), (25.8, 27.0)], (False, False)); wall(p, (.4, 12.6), (30, 12.6), .7, T, [(3.4, 4.6), (11.2, 12.4), (18.6, 19.8), (25.6, 26.8)], (False, False)); [wall(p, (x, .4), (x, 12.6), .6, T, (), (False, False)) for x in (7.8, 15.2, 22.6)]
    for y in (15.4, 23.6): cols(p, 5.2, y, 25.2, y, 6, .32, U + 3.8)
    cols(p, 5.2, 19.5, 25.2, 19.5, 2, .32, U + 3.8); [cols(p, x, 29.4, x, 37.0, 3, .36, U + 4.2) for x in (6.6, 23.6)]; p.rect(15, 37.6, 4.4, 2.4, U, U + .5, "low", 0, False); p.rect(15.0, 19.5, 5.0, 2.4, U, U + .35, "stone"); p.rect(15.0, 19.5, 4.2, 1.6, U, U + .36, "water", 0, False)
    p.label("GREAT HALL\ncolored marble floor", 15, 32, 9); p.label("COLUMNED COURT", 15, 17.4, 7.5); [p.label(t, x, 6.4, 7) for t, x in (("Antipas's\nroom", 4), ("dining room", 11.5), ("scribes", 18.9), ("guests", 26.3))]; p.label("UPPER TERRACE, 1.8 m up", 15, 24.9, 6.5)
    # lower terrace: garden court open to the lake on the east
    for y in (6.6, 33.4): cols(p, 34, y, 57.6, y, 8, .32, 3.6)
    cols(p, 34, 11.0, 34, 29.0, 5, .32, 3.6); wall(p, (59.6, .4), (59.6, 39.6), .8, 1.1, (), (True, True)); p.rect(47, 20, 13, 7, 0, .4, "stone"); p.rect(47, 20, 12, 6, -.8, .41, "water", 0, False); [p.rect(x, y, 6.0, 3.6, 0, .12, "earth", 0, False) for x in (41, 53) for y in (11.6, 28.4)]
    p.label("GARDEN COURT", 47, 14.8, 9); p.label("pool", 47, 20, 8); p.label("gate", 45, -1.4, 7); p.label("low wall, view of the lake", 58.4, 20, 6.5, 90); p.label("guards", 33, 3.6, 6.5); p.rect(38, 1.4, 3.0, .6, 0, .45, "bench"); p.rect(52, 1.4, 3.0, .6, 0, .45, "bench")
    p.walk = ((45, -2), {"garden": (36.6, 14), "pool": (47, 15.8), "north walk": (46, 36), "foot of the steps": (33.2, 19.6), "lake wall": (58.2, 20)}, [p.floor]); return p


# ------------------------------------------------------- crowds and games

def seats(p, line_f, rows, h=.42, d=.7, z0=.0, col="low"):
    for i in range(rows): p.poly(line_f(i * d, rows * d), z0, z0 + h * (i + 1), col)


def stadium_side():
    p = new("stadium1", "64a. Stadium, straight piece", "20 m long, a track 13 m wide, six rows of seats on both sides; five pieces make the length", (0, 0, 20, 23.4), 9); p.rect(10, 11.7, 20, 13, 0, .03, "earth", 0, False)
    for i in range(6): p.poly([(0, 5.2 - .7 * (i + 1)), (20, 5.2 - .7 * (i + 1)), (20, 5.2 - .7 * i), (0, 5.2 - .7 * i)], 0, .42 * (i + 1), "low"); p.poly([(0, 18.2 + .7 * i), (20, 18.2 + .7 * i), (20, 18.2 + .7 * (i + 1)), (0, 18.2 + .7 * (i + 1))], 0, .42 * (i + 1), "low")
    p.label("TRACK", 10, 11.7, 12); p.label("six rows of seats", 10, 2.9, 7.5); p.walk = ((1, 11), {"far end": (19, 11), "by the seats": (10, 5.7)}, [p.floor]); return p


def stadium_end():
    p = new("stadium2", "64b. Stadium, round end", "the seats turn in a half circle", (0, 0, 12.4, 23.4), 9); c = (0, 11.7); arc = lambda r, k=1: [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in range(-90, 91, 6)][::k]
    p.poly(arc(6.5), 0, .03, "earth", False)
    for i in range(6): p.poly(arc(6.5 + .7 * (i + 1)) + arc(6.5 + .7 * i, -1), 0, .42 * (i + 1), "low")
    p.label("turning post", 2.4, 9.6, 6.5); p.ring(1.2, 11.7, .3, 0, 1.6, "stone", n=14); p.walk = ((.5, 7), {"behind the post": (3, 11.7), "north": (.6, 16.6)}, [p.floor]); return p


def stadium_start():
    p = new("stadium3", "64c. Stadium, starting end", "an open end with a stone starting line and two piers", (0, 0, 8, 23.4), 9); p.rect(4, 11.7, 8, 13, 0, .03, "earth", 0, False); p.rect(6, 11.7, .5, 12.4, 0, .05, "stone", 0, False); [p.rect(1.2, y, 1.6, 1.8, 0, 3.4, "stone") for y in (4.2, 19.2)]; [p.rect(5.6, y, 4.8, 3.0, 0, 1.0, "low") for y in (2.6, 20.8)]
    p.label("starting line", 6.7, 11.7, 6.5, 90); p.label("judges' step", 5.6, 20.8, 6.5); p.walk = ((.5, 11), {"line": (5.2, 11), "north": (4, 17)}, [p.floor]); return p


def theater():
    p = new("theater", "65. Theater of Tiberias", "30 m across, half the size of the first real one, two blocks of seats against the hill", (-16.4, -10, 16.4, 16.6), 9); arc = lambda r, a0, a1: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / 12)), r * math.sin(math.radians(a0 + (a1 - a0) * i / 12))) for i in range(13)]
    p.poly(arc(4.6, 0, 180), 0, .04, "pave", False); A = [(0, 41), (47, 87), (93, 133), (139, 180)]
    for i in range(12):
        r0 = 5.2 + .78 * i + (1.0 if i > 6 else 0)
        for a0, a1 in A: p.poly(arc(r0 + .78, a0, a1) + arc(r0, a1, a0), 0, .42 * (i + 1), "low")
    for a in (44, 90, 136):
        for i in range(24):
            r0 = 5.2 + .39 * i + (1.0 if i > 13 else 0); p.poly(arc(r0 + .39, a - 3, a + 3) + arc(r0, a + 3, a - 3), 0, .21 * (i + 1), "stone", False)
    p.poly(arc(11.66, 0, 180) + arc(10.66, 180, 0), 0, .42 * 7, "pave", False); g = arc(16.1, 0, 180) + arc(15.56, 180, 0); p.poly(g, 0, 6.2, "wall"); p.rect(0, -4.2, 18, 4.2, 0, 1.1, "wood", 0); wall(p, (-9.6, -7.2), (9.6, -7.2), .8, 5.4, [(3.2, 4.4), (8.9, 10.3), (14.8, 16.0)]); [column(p, x, -6.2, .24, 4.4) for x in (-7.6, -4.2, 4.2, 7.6)]
    p.label("ORCHESTRA", 0, 2, 7.5); p.label("STAGE", 0, -4.2, 9); p.label("two blocks of seats\nwith a walk between", 0, 8.4, 7.5); p.walk = ((-12.6, -3.4), {"orchestra": (0, 1.4), "foot of the seats": (3, 3.4), "behind the stage": (0, -8.8)}, [p.floor]); return p


def gymnasium():
    p = new("gym", "66. Gymnasium of Hippos", "a walled court 25 m square with columns all round, rooms on the north side", (-.8, -1.8, 26, 26), 1.6); H = 4.0; walls(p, .6, H, (.3, .3, 24.9, .3, [(11.2, 13.4)]), (24.9, .3, 24.9, 24.9), (24.9, 24.9, .3, 24.9), (.3, 24.9, .3, .3)); wall(p, (.3, 19.6), (24.9, 19.6), .6, H, [(2.4, 3.5), (8.6, 16.0), (18.8, 19.9)], (False, False)); [wall(p, (x, 19.6), (x, 24.9), .5, H, (), (False, False)) for x in (6.6, 18.6)]
    for a in (cols,): a(p, 3.8, 3.8, 21.4, 3.8, 7, .28, 3.5); a(p, 3.8, 16.4, 21.4, 16.4, 7, .28, 3.5); a(p, 3.8, 6.9, 3.8, 13.3, 3, .28, 3.5); a(p, 21.4, 6.9, 21.4, 13.3, 3, .28, 3.5)
    p.rect(12.6, 10.1, 10, 7, 0, .05, "ash", 0, False); p.label("SAND FOR WRESTLING", 12.6, 10.1, 8); p.label("oil and\ndust", 3.4, 22.2, 7); p.label("HALL WITH BENCHES", 12.6, 22, 7.5); p.label("washing", 21.8, 22.6, 7); p.rect(12.6, 24.3, 10.6, .5, 0, .45, "bench"); p.rect(22.6, 24.2, 3.0, .6, 0, .8, "trough"); jars(p, [(1.1, 24.1), (1.7, 24.1)], .24); p.rect(.95, 10, .5, 6.0, 0, .45, "bench"); p.rect(24.2, 10, .5, 6.0, 0, .45, "bench")
    p.walk = ((12.6, -1.3), {"court": (12.6, 9), "hall": (12.6, 21.6), "oil room": (3.6, 21), "washing": (20.4, 22), "covered walk": (2.4, 14)}, [p.floor]); return p


def crosses():
    p = Plan("crosses", "67. Hill of the crucified", "a bare hilltop with standing posts. The Tiberias road", (0, 0, 16, 12)); g = ground(p, .1)
    for x, y, h in ((4, 6.4, 2.7), (7.4, 7.6, 2.9), (11.2, 6.2, 2.6), (13.4, 8.8, 1.1)): posts(p, [(x, y)], h, .11); [p.ring(x + a, y + c, .2, 0, .25, "rock", True, 8, .1, int(9 * x)) for a, c in ((.3, .1), (-.25, .2), (0, -.32))]
    p.rect(9.2, 3.4, 1.9, .16, 0, .14, "wood", 24, False); p.rect(2.4, 9.4, 1.4, 1.0, 0, .7, "rock", 15); p.label("a crossbeam on the ground", 9.2, 2.6, 6.5); p.label("one broken off", 13.4, 9.9, 6.5); p.walk = ((8, .8), {"posts": (6, 6), "behind": (9, 9.6)}, [g]); return p


ALL = [temple_hippos, temple_built, temple_open, shrine_a, shrine_b, shrine_c, toll, gate_tiberias, gate_hippos, jail, barracks, bank, baths, palace, stadium_side, stadium_end, stadium_start, theater, gymnasium, crosses]
