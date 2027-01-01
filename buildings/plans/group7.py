"""Group 7, the rest of the Buildings tab, part 3: inns, synagogues, ritual baths, graves.

Helpers come from group6.py. Meters, x east, y north. Every shape is our own
design; see ../SOURCES.md.
"""
import math, random

from . import group6 as g6

g1, g4, Plan, base, rot, wall, posts, jars, box, ground, steps, rack, room = g6.g1, g6.g4, g6.Plan, g6.base, g6.rot, g6.wall, g6.posts, g6.jars, g6.box, g6.ground, g6.steps, g6.rack, g6.room
heart = g1.heart


# ------------------------------------------------------------------- inns

def inn_road():
    """The plan on the Inns tab: a west side 1.4 m higher than the east, gate in the north wall."""
    p = Plan("inn1", "47a. Inn on the Tiberias road", "22 x 26 m round a yard on two levels, as on the Inns tab", (-.8, -.8, 23.2, 28)); p.cut = 3.0; g = ground(p); U = 1.4; H = 4.2
    p.poly([(.3, .3), (11.4, .35), (11.2, 14.0), (11.4, 25.7), (.35, 25.9)], 0, U, "pave", False); steps(p, 12.9, 12.0, 11.3, 15.0, 7, 0, U, "x")
    A, B, C, D = (.3, .3), (22.1, .4), (22.0, 25.8), (.35, 25.9); wall(p, A, B, .6, H); wall(p, B, C, .6, 2.9); wall(p, C, (11.3, 25.85), .6, 2.9, [(2.7, 4.9)]); wall(p, (11.3, 25.85), D, .6, 5.25); wall(p, D, A, .6, H)
    wall(p, (6.0, .4), (5.9, 25.8), .6, H, [(4.0, 4.95), (15.2, 16.15), (17.5, 18.4), (20.4, 21.3), (22.7, 23.6)], (False, False))        # common room (two doors), four guest rooms
    for y in (13.2, 16.3, 19.4, 22.5): wall(p, (.35, y), (5.95, y + .05), .55, H, (), (False, False))
    for y in (4.4, 8.6): p.rect(.9, y, .6, .6, 0, H, "wall"); p.rect(5.35, y, .6, .6, 0, H, "wall")
    p.label("COMMON ROOM\n5 x 12.5 m, arches", 3.2, 6.6, 8); [p.label("guest room", 3.2, 14.8 + 3.1 * i, 7) for i in range(4)]
    wall(p, (6.0, 6.2), (11.3, 6.2), .6, H, [(2.2, 3.15)], (False, False)); wall(p, (11.3, .4), (11.3, 6.5), .6, H, (), (False, False)); wall(p, (11.3, 6.2), (22.0, 6.3), .6, 2.9, [(1.4, 2.3), (6.4, 7.3)], (False, False)); wall(p, (14.7, .4), (14.7, 6.2), .55, 2.9, (), (False, False))
    p.ring(7.3, 1.7, .55, U, U + .25, "block", n=12); p.label("KITCHEN", 8.7, 3.4, 8); p.label("STORE", 13.0, 3.4, 7.5); p.label("KEEPER", 18.3, 3.4, 8)
    p.poly(box(12.3, 1.3, 1.2, 1.0), 0, .6, "goods"); jars(p, [(13.4 + .0, 1.0), (13.95, 1.0), (13.95, 1.6)]); p.rect(20.2, 1.4, 1.9, .8, 0, .1, "cloth"); p.rect(17.0, 1.2, 1.9, .8, 0, .1, "cloth"); p.rect(21.2, 5.0, .6, 1.0, 0, .6, "wood")
    wall(p, (16.6, 6.3), (16.6, 18.4), .55, 2.8, [(9.2, 10.9)], (False, True)); wall(p, (16.6, 18.4), (22.0, 18.4), .55, 2.8, (), (False, False)); p.label("STABLE\neight stalls", 18.7, 14.2, 8)
    for i in range(8): p.rect(21.35, 7.4 + 1.35 * i, .5, 1.0, 0, .7, "trough", 0)
    p.ring(9.9, 8.0, .6, U, U + .95, "fire", n=20); p.ring(8.6, 11.6, .5, U, U + .12, "ash", False, 14); p.rect(8.2, 14.4, .45, 1.9, U, U + .42, "bench", 4); p.rect(9.6, 16.8, 1.9, .45, U, U + .42, "bench", -3); p.label("UPPER YARD", 8.8, 18.4, 8); p.label("LOWER YARD\nloading", 14.2, 20.6, 8)
    p.rect(14.0, 9.6, 1.5, 1.0, 0, .6, "goods", 8); steps(p, 10.2, 24.45, 6.3, 25.45, 10, U, H, "x"); p.label("roof stair", 8.4, 23.8, 6.5); p.label("gate 2.2 m", 18.3, 26.9, 7.5)
    p.walk = ((18.2, 27.3), {"lower yard": (14.2, 20), "stable": (19.2, 13), "keeper": (18.4, 3), "store": (13.0, 3), "foot of the steps": (13.6, 13.5)}, [g]); return p


def inn_city():
    p = Plan("inn2", "47b. City inn", "a cart gate, a wine counter on the street, guest rooms on an upper floor, 16 x 18 m. Tiberias", (-.8, -1.8, 17.2, 19.2)); p.cut = 1.6; p.roman = True; g = ground(p); H = 5.9
    wall(p, (.3, .3), (16.1, .3), .6, H, [(1.4, 3.9), (7.6, 10.0)]); wall(p, (16.1, .3), (16.1, 18.0), .6, H); wall(p, (16.1, 18.0), (.3, 18.0), .6, 3.0); wall(p, (.3, 18.0), (.3, .3), .6, H)
    wall(p, (6.4, .3), (6.4, 9.0), .5, H, [(5.8, 6.7)], (False, True)); wall(p, (6.4, 9.0), (.3, 9.0), .5, H, [(2.0, 2.9)], (False, False)); wall(p, (.3, 4.8), (6.4, 4.8), .5, H, [(4.6, 5.5)], (False, False)); wall(p, (11.4, .3), (11.4, 9.0), .5, H, [(2.4, 3.3), (6.2, 7.1)], (False, True)); wall(p, (11.4, 4.8), (16.1, 4.8), .5, H, (), (False, False)); wall(p, (11.4, 9.0), (16.1, 9.0), .5, H, (), (False, False))
    p.rect(2.3, 1.2, 2.2, .6, 0, .95, "stone"); p.rect(4.6, 1.9, .6, 2.0, 0, .95, "stone"); p.label("WINE ROOM", 2.6, 3.0, 7.5); p.label("KITCHEN", 3.2, 6.9, 7.5); p.ring(1.3, 8.0, .5, 0, .8, "fire", n=18); p.label("keepers", 13.8, 2.6, 7.5); p.label("store", 13.8, 6.8, 7.5); jars(p, [(15.3, 5.6), (15.3, 6.2), (15.3, 6.8), (14.7, 5.6)]); p.rect(15.0, 1.4, .9, 1.9, 0, .4, "cloth")
    posts(p, [(6.6, 12.4), (11.2, 12.4)], 2.9, .13); wall(p, (4.6, 13.4), (4.6, 18.0), .5, 2.9, [(1.4, 2.8)], (True, False)); p.label("STABLE\nfive stalls", 2.7, 14.6, 7.5); [p.rect(.95, 13.2 + .98 * i, .5, .8, 0, .7, "trough") for i in range(5)]
    p.rect(14.6, 17.2, 2.0, .5, 0, .5, "trough"); steps(p, 14.8, 15.2, 15.75, 9.8, 14, 0, 3.0, "y"); p.poly([(11.2, 9.2), (15.8, 9.2), (15.8, 9.75), (11.2, 9.75)], 2.85, 3.0, "wood", False); p.label("stair to the\nupper rooms", 13.8, 12.2, 6.5); p.label("YARD", 9, 13.6, 9); p.label("cart gate", 8.8, -1.0, 7)
    p.walk = ((8.8, -1.3), {"yard": (9, 13), "wine room": (3.0, 2.5), "kitchen": (3.4, 6.6), "keepers": (13.0, 3.0), "store": (13, 7), "stable": (3.0, 15), "trough": (14.6, 16.4)}, [g]); return p


def inn_caravan():
    p = Plan("inn3", "47c. Caravan inn", "the largest yard, for a dozen camels, with locked stores, 28 x 26 m. Hippos", (-.8, -1.8, 28.8, 27)); p.cut = 1.6; p.roman = True; g = ground(p); H = 3.2
    wall(p, (.3, .3), (27.7, .3), .6, H, [(12.2, 15.2)]); wall(p, (27.7, .3), (27.7, 25.9), .6, H); wall(p, (27.7, 25.9), (.3, 25.9), .6, H); wall(p, (.3, 25.9), (.3, .3), .6, H)
    wall(p, (5.2, .3), (5.2, 25.9), .5, H, [(1.6, 2.6), (6.0, 7.0), (10.4, 11.4), (14.8, 15.8), (19.0, 20.0), (23.0, 24.0)], (False, False)); [wall(p, (.3, y), (5.2, y), .5, H, (), (False, False)) for y in (4.6, 9.0, 13.4, 17.6, 21.8)]
    p.label("SIX LOCKED\nSTORES", 2.8, 11.2, 7.5); [p.rect(1.4, 2.2 + 4.3 * i, 1.4, 1.6, 0, .7, "goods") for i in range(6)]
    wall(p, (22.8, .3), (22.8, 25.9), .5, H, [(1.8, 2.8), (7.2, 8.2), (12.0, 13.0), (16.2, 17.2), (21.6, 22.6)], (False, False)); [wall(p, (22.8, y), (27.7, y), .5, H, (), (False, False)) for y in (5.6, 10.4, 14.6, 19.0)]
    p.label("KITCHEN", 25.2, 3.6, 7); p.ring(26.6, 1.5, .5, 0, .9, "fire", n=18); p.label("KEEPERS", 25.2, 8.2, 7); p.label("GUESTS", 25.2, 12.6, 7); p.label("GUESTS", 25.2, 16.8, 7); p.label("COMMON\nROOM", 25.2, 22.6, 7); [p.rect(26.9, y, .9, 1.9, 0, .4, "cloth") for y in (7.2, 12.2, 16.6)]
    [p.rect(8.5 + 3.4 * i, 24.9, 2.6, .6, 0, .6, "trough") for i in range(4)]; p.rect(14, 13, 3.6, 1.0, 0, .6, "trough"); p.label("drinking trough", 14, 14.2, 6.5); posts(p, [(6.4 + 3.0 * i, 21.6) for i in range(6)], 2.8, .13); p.poly([(5.9, 21.2), (22.1, 21.2), (22.1, 25.6), (5.9, 25.6)], 2.8, 3.0, "reed", False); p.label("shade for the camels", 14, 22.9, 7); p.label("YARD", 14, 8, 11); p.rect(9, 6.4, 1.8, 1.2, 0, .8, "goods", 12); p.rect(18.6, 17.6, 1.6, 1.4, 0, .7, "goods", -9)
    p.walk = ((13.7, -1.3), {"yard": (14, 7), "store 1": (3.9, 2.2), "store 6": (3.4, 23.6), "kitchen": (24.4, 2.6), "guests": (24.4, 12.6), "common room": (24.6, 22), "mangers": (12, 23.8)}, [g]); return p


def wine_hippos():
    p = Plan("wine4", "47d. Wine shop of Hippos", "a counter on the street and a gambling room behind, 6 x 9.5 m", (-.7, -2.2, 6.6, 10.4)); p.cut = 1.5; p.roman = True; g = ground(p); room(p, .3, .3, 5.6, 9.4, .6, 3.0, {"s": [(2.6, 4.6)], "e": [(7.6, 8.4)]}); wall(p, (.3, 5.2), (5.6, 5.2), .5, 3.0, [(.7, 1.6)], (False, False))
    p.rect(1.75, 1.35, 2.1, .6, 0, .95, "stone"); p.rect(.95, 2.7, .6, 2.0, 0, .95, "stone"); [p.ring(4.95, 2.6 + .55 * i, .25, 0, .7, "goods", n=12) for i in range(4)]; p.rect(1.6, -.75, 2.0, .45, 0, .42, "bench"); p.rect(2.9, 7.4, 1.5, .9, 0, .7, "wood"); [p.ring(x, y, .2, 0, .42, "wood", n=12) for x, y in ((1.7, 7.4), (4.1, 7.2), (2.9, 8.35))]
    p.label("SHOP", 3.1, 3.4, 8); p.label("dice room", 2.6, 6.2, 7.5); p.label("back way out", 5.95, 9.95, 6); p.walk = ((4, -1.6), {"counter": (3.4, 1.5), "dice room": (1.6, 6.4), "back door": (6.2, 8.3)}, [g]); return p


# -------------------------------------------------------------- synagogues

def benches(p, x0, y0, x1, y1, rows, sides="snew", d=.45, h=.42, door=None):
    """Rows of stone benches along the inside of a hall, highest at the wall."""
    for i in range(rows):
        a, z = d * i, h * (rows - i)
        for s in sides:
            q = dict(s=(x0 + a, y0 + a, x1 - a, y0 + a + d), n=(x0 + a, y1 - a - d, x1 - a, y1 - a), w=(x0 + a, y0 + a, x0 + a + d, y1 - a), e=(x1 - a - d, y0 + a, x1 - a, y1 - a))[s]
            cuts = [(q[0], q[1], q[2], q[3])]
            if door and s == door[0]:
                cuts = [(q[0], q[1], door[1], q[3]), (door[2], q[1], q[2], q[3])] if s in "sn" else [(q[0], q[1], q[2], door[1]), (q[0], door[2], q[2], q[3])]
            for u0, v0, u1, v1 in cuts: p.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0, z, "bench")


def column(p, x, y, r=.27, h=3.6, corner=None):
    p.poly(heart(x, y, *corner, w=2 * r), 0, h, "stone") if corner else p.ring(x, y, r, 0, h, "stone", n=16)


def syn_capernaum():
    p = Plan("synhall", "48a. Synagogue of Capernaum, finished", "15 x 18 m, ten columns, heart-shaped at the corners. From Act 2", (0, 0, 24, 24)); p.cut = 1.7; g = ground(p)
    A, B, C, D = (4.6, 2.2), (19.6, 2.6), (19.9, 20.6), (4.9, 20.9); wall(p, A, B, .9, 5.0); wall(p, B, C, .9, 5.0, [(8.0, 9.5)]); wall(p, C, D, .9, 5.0, [(13.0, 14.0)]); wall(p, D, A, .9, 5.0)
    benches(p, 5.5, 3.1, 19.1, 20.1, 3, "nsw")
    for x in (9.1, 12.6, 16.1):                              # the places marked out on the Act 1 site
        for y in (5.9, 9.6, 13.3, 16.9):
            if x == 12.6 and y in (9.6, 13.3): continue
            column(p, x + .02 * y, y, .32, 4.2, (1 if x < 12 else -1, 1 if y < 10 else -1) if y in (5.9, 16.9) and x != 12.6 else None)
    p.rect(21.4, 11.3, 2.0, 3.6, 0, .3, "low", 1, False); posts(p, [], 3); column(p, 22.0, 9.9, .22, 3.0); column(p, 22.1, 12.7, .22, 3.0); p.label("porch", 21.3, 11.3, 7, 90); p.label("HALL", 12.6, 11.4, 11); p.label("stepped benches", 12.6, 18.4, 7.5)
    p.walk = ((22.9, 6), {"porch": (21.2, 11.2), "hall": (12.4, 11), "north": (12.4, 18), "outside north": (5.6, 22.4)}, [g]); return p


def syn_magdala():
    p = Plan("syn2", "48b. First synagogue of Magdala", "11 x 11 m, painted walls, mosaic edge, a carved stone in the middle", (-1.4, -4.6, 13, 13)); p.cut = 1.6; g = ground(p); A, B, C, D = (.4, .4), (11.4, .3), (11.5, 11.4), (.3, 11.5)
    wall(p, A, B, .75, 4.6, [(4.8, 6.1)]); wall(p, B, C, .75, 4.6); wall(p, C, D, .75, 4.6); wall(p, D, A, .75, 4.6); benches(p, .8, .8, 11.0, 11.0, 2, "snew", .42, .4, ("s", 4.9, 6.9)); [column(p, x, y, .27, 3.7) for x in (3.6, 8.2) for y in (3.6, 5.8, 8.2)]
    p.rect(5.9, 5.8, .6, .5, 0, .4, "block"); p.label("carved stone", 5.9, 6.6, 6.5); wall(p, (3.0, .2), (3.0, -3.4), .6, 3.2, (), (False, True)); wall(p, (3.0, -3.4), (8.8, -3.4), .6, 3.2, [(2.2, 3.4)]); wall(p, (8.8, -3.4), (8.8, .2), .6, 3.2, (), (True, False)); p.label("ENTRY ROOM", 5.9, -1.6, 7.5); p.label("HALL", 5.9, 9, 9); p.fixtures.append(("mosaic", dict(rect=(2.0, 2.0, 9.8, 9.8))))
    p.walk = ((5.8, -4.2), {"entry": (5.9, -2), "hall": (5.9, 4), "back": (5.9, 9.2), "west": (2.6, 5.8)}, [g]); return p


def syn_magdala2():
    p = Plan("syn3", "48c. Second synagogue of Magdala", "10 x 10 m, white and colored plaster, a side room with a shelf for scrolls", (-3.8, -1.6, 11.6, 11.4)); p.cut = 1.6; g = ground(p); wall(p, (.3, .4), (10.3, .3), .7, 4.2, [(6.0, 7.2)]); wall(p, (10.3, .3), (10.4, 10.2), .7, 4.2); wall(p, (10.4, 10.2), (.4, 10.4), .7, 4.2); wall(p, (.4, 10.4), (.3, .4), .7, 4.2, [(6.8, 7.7)])
    benches(p, .7, .7, 10.0, 9.95, 1, "snew", .5, .42, None); p.shapes = [s for s in p.shapes if s["col"] != "bench"]; benches(p, .7, .7, 9.98, 9.95, 1, "ne", .5, .42); p.poly([(.7, 4.0), (1.2, 4.0), (1.2, 9.4), (.7, 9.4)], 0, .42, "bench"); p.poly([(1.2, .7), (6.0, .7), (6.0, 1.2), (1.2, 1.2)], 0, .42, "bench"); [column(p, x, y, .27, 3.4) for x in (3.4, 7.2) for y in (3.2, 5.3, 7.4)]
    wall(p, (-2.8, 5.2), (.3, 5.2), .5, 3.0, (), (True, False)); wall(p, (-2.8, 5.2), (-2.8, .4), .5, 3.0); wall(p, (-2.8, .4), (.3, .4), .5, 3.0, (), (False, False)); p.rect(-2.3, 2.8, .45, 3.2, 0, .9, "low"); p.label("scroll room", -1.1, 3.0, 6.5, 90); p.label("HALL", 5.3, 8.6, 9)
    p.walk = ((7, -1.2), {"hall": (5.3, 4), "scroll room": (-1.4, 3), "back": (5.3, 8.6)}, [g]); return p


def syn_arbel():
    p = Plan("syn4", "48d. Synagogue of Arbel village", "11 x 13 m, fluted columns, plastered walls, two side rooms with benches", (-5.2, -1.8, 12.4, 14.4)); p.cut = 1.6; g = ground(p); wall(p, (.4, .3), (11.3, .4), .8, 4.6, [(4.8, 6.2)]); wall(p, (11.3, .4), (11.2, 13.2), .8, 4.6); wall(p, (11.2, 13.2), (.3, 13.3), .8, 4.6); wall(p, (.3, 13.3), (.4, .3), .8, 4.6, [(2.6, 3.5), (9.2, 10.1)])
    benches(p, .8, .8, 10.85, 12.85, 2, "ne", .42, .4); p.poly([(1.2, .8), (4.9, .8), (4.9, 1.25), (1.2, 1.25)], 0, .4, "bench"); p.poly([(7.0, .8), (9.9, .8), (9.9, 1.25), (7.0, 1.25)], 0, .4, "bench"); [column(p, x, y, .3, 3.7) for x in (3.4, 8.0) for y in (3.4, 6.1, 8.8, 10.9)]
    for y0, y1 in ((.4, 6.0), (6.6, 13.3)): wall(p, (-4.4, y0), (-4.4, y1), .5, 3.0); wall(p, (-4.4, y0), (.3, y0), .5, 3.0, (), (False, False)); wall(p, (-4.4, y1), (.3, y1), .5, 3.0, (), (False, False)); p.poly([(-4.1, y0 + .3), (-3.65, y0 + .3), (-3.65, y1 - .3), (-4.1, y1 - .3)], 0, .42, "bench"); p.label("side room", -1.9, (y0 + y1) / 2, 7)
    p.label("HALL", 5.7, 7.4, 10); p.walk = ((5.8, -1.4), {"hall": (5.7, 5), "side room": (-2, 10.2), "second side room": (-2, 3.4), "back": (5.7, 11.4)}, [g]); return p


def syn_small():
    p = Plan("syn5", "48e. Small synagogue", "9 x 9 m, one row of white stone benches, two pillars, after Tel Rekhesh. Bethsaida", (-.8, -1.8, 9.8, 10)); p.cut = 1.6; g = ground(p); wall(p, (.4, .4), (8.7, .3), .65, 3.6, [(3.4, 4.5)]); wall(p, (8.7, .3), (8.8, 8.9), .65, 3.6); wall(p, (8.8, 8.9), (.3, 9.0), .65, 3.6); wall(p, (.3, 9.0), (.4, .4), .65, 3.6)
    benches(p, .75, .75, 8.4, 8.6, 1, "new", .48, .43); p.poly([(1.25, .75), (3.7, .75), (3.7, 1.2), (1.25, 1.2)], 0, .43, "bench"); p.poly([(5.1, .75), (7.9, .75), (7.9, 1.2), (5.1, 1.2)], 0, .43, "bench"); p.rect(4.5, 3.2, .6, .6, 0, 3.0, "stone", 1); p.rect(4.55, 6.2, .6, .6, 0, 3.0, "stone", 1); p.label("HALL", 6.3, 4.7, 9)
    p.walk = ((4.3, -1.4), {"hall": (6.4, 4.4), "back": (4.5, 7.4), "west": (2.4, 5)}, [g]); return p


def prayer_house():
    p = Plan("syn6", "49. Great prayer house of Tiberias", "20 x 30 m, two rows of tall columns, a gallery of benches, a porch of six columns", (-1.6, -6, 22, 32)); p.cut = 1.7; p.roman = True; g = ground(p); wall(p, (.5, .5), (19.9, .5), .9, 7.6, [(3.0, 4.3), (8.7, 10.7), (15.1, 16.4)]); wall(p, (19.9, .5), (19.9, 30), .9, 7.6, [(14, 15.2)]); wall(p, (19.9, 30), (.5, 30), .9, 7.6); wall(p, (.5, 30), (.5, .5), .9, 7.6, [(14.3, 15.5)])
    for i in range(3): a, z = .5 * i, .42 * (3 - i); p.poly([(.95 + a, 29.55 - a - .5), (19.45 - a, 29.55 - a - .5), (19.45 - a, 29.55 - a), (.95 + a, 29.55 - a)], 0, z, "bench")
    for s0, s1 in ((1.0, 13.8), (16.6, 28.0)):
        for i in range(2): a, z = .5 * i, .42 * (2 - i); p.poly([(.95 + a, s0), (1.45 + a, s0), (1.45 + a, s1), (.95 + a, s1)], 0, z, "bench"); p.poly([(18.95 - a, s0), (19.45 - a, s0), (19.45 - a, s1), (18.95 - a, s1)], 0, z, "bench")
    [column(p, x, 3.6 + 3.7 * i, .38, 5.6) for x in (5.4, 15.0) for i in range(7)]; p.rect(10.2, 24.2, 3.6, 2.4, 0, .4, "low", 0, False); p.label("platform", 10.2, 24.2, 7); p.poly([(-.2, -4.4), (20.6, -4.4), (20.6, .05), (-.2, .05)], 0, .3, "pave", False); [column(p, 1.2 + 3.6 * i, -3.6, .38, 5.6) for i in range(6)]; steps(p, -.2, -5.0, 20.6, -4.4, 2, 0, .2); p.label("PORCH", 10.2, -2, 8); p.label("HALL", 10.2, 14, 12)
    p.walk = ((10, -5.6), {"porch": (10.2, -2), "hall": (10.2, 12), "platform": (10.2, 22.4), "aisle": (3.6, 14.9), "side door": (20.9, 15)}, [g]); return p


# ------------------------------------------------------------ ritual baths

def ritual(key, title, sub, W, D, depth, n, extra=None, roofed=True, bx=None, roman=False, dry=False):
    """A pool cut in the ground: steps the full width going down north to deep water."""
    p = Plan(key, title, sub, bx or (-1.2, -2.4, W + 1.8, D + 1.8)); p.cut = 1.4; p.roman = roman; g = ground(p); t = .3; q = [(0, 0), (W, 0), (W, D), (0, D)]
    run = min(D - 1.0, .3 * n); p.poly(q, -depth, .01, "earth" if dry else "water", False)
    for i in range(n): a = run * i / n; b = run * (i + 1) / n; p.poly([(0, a), (W, a), (W, b), (0, b)], -depth, -depth * (i + 1) / n + .02 * i + .02, "plaster", False); p.poly([(.02, a), (W - .02, a), (W - .02, a + .02), (.02, a + .02)], 0, .02, "low", False)
    p.fixtures.append(("mikveh", dict(w=W, d=D, deep=depth, n=n, run=run, dry=dry))); p.label("steps down,\nfull width", W / 2, run * .45, 6.5); p.label("pool" + (", dry" if dry else ""), W / 2, run + (D - run) / 2, 7)
    if roofed: wall(p, (-.3, -.9), (-.3, D + .3), .55, 2.7); wall(p, (-.3, D + .3), (W + .3, D + .3), .55, 2.7); wall(p, (W + .3, D + .3), (W + .3, -.9), .55, 2.7); wall(p, (-.3, -1.1), (W + .3, -1.1), .55, 2.7, [(W / 2 - .15, W / 2 + .75)])
    if extra: extra(p)
    p.walk = ((W / 2, -2.0) if roofed else (W / 2, -1.6), {"top of the steps": (W / 2, -.5)}, [g]); return p


def ritual_magdala(): return ritual("mikveh1", "50a. Ritual bath", "3 x 4 m and 2 m deep, seven steps, filled by ground water. Magdala", 3.0, 4.2, 2.0, 7)
def ritual_magdala2():
    def e(p): p.poly([(1.5, 0), (1.62, 0), (1.62, 1.9), (1.5, 1.9)], -2, .05, "plaster", False); p.rect(4.9, 2.2, .5, 2.4, 0, .42, "bench"); p.label("low divider:\ndown one side, up the other", 1.6, -1.9, 6)
    return ritual("mikveh2", "50b. Ritual bath with a divider", "a changing bench beside it. Magdala", 3.2, 4.4, 2.0, 7, e, bx=(-1.2, -2.6, 6.2, 6.2))
def ritual_village():
    def e(p): p.strip([(5.6, 5.0), (4.2, 3.4), (2.75, 2.9)], [.35] * 3, 0, .06, "low", False); p.label("rain channel", 4.9, 5.0, 6.5); wall(p, (-.5, 4.6), (3.2, 4.7), .5, 1.0); p.rect(-.6, 1.6, .4, 1.6, 0, .42, "bench")
    return ritual("mikveh3", "50c. Open ritual bath", "smaller, unroofed, fed by rain. Chorazin", 2.5, 3.8, 1.9, 6, e, False, (-1.4, -2.0, 6, 5.6))
def ritual_gamla():
    def e(p): p.strip([(6.6, 5.4), (5.4, 4.6), (4.6, 3.6)], [.35] * 3, 0, .06, "low", False); p.label("channel from the synagogue", 5.2, 5.75, 6)
    return ritual("mikveh4", "50d. Ritual bath of Gamla", "4.5 x 4 m, beside the synagogue", 4.5, 4.0, 2.0, 6, e, False, (-1.4, -2.0, 7.4, 6.2))
def ritual_dry(): return ritual("mikveh5", "50e. Dry ritual bath", "cracked, half full of earth. The empty quarter of Gamla", 3.0, 3.8, 1.6, 5, lambda p: [p.ring(x, y, .3, 0, .3, "rock", True, 9, .15, 2) for x, y in ((3.8, 1.2), (-.8, 3.2))], False, (-1.4, -2.0, 4.8, 5), dry=True)


# ------------------------------------------------------------------ graves

def graves(key, title, sub, n, seed, box_):
    p = Plan(key, title, sub, box_); g = ground(p, .1); r = random.Random(seed); W, D = box_[2], box_[3]; k = 0
    for j in range(int((D - 1.4) / 3.1)):
        for i in range(int((W - .8) / 1.75)):
            if r.random() < .16: continue
            s = r.choice((1, 1, 1, .62)); x, y = 1.2 + 1.75 * i + r.uniform(-.15, .15), 2.0 + 3.1 * j + r.uniform(-.2, .2); t = r.uniform(-7, 7); p.rect(x, y, .75 * s ** .4, 2.0 * s, 0, .22, "earth", t, False); p.fixtures.append(("grave", dict(at=(x, y), turn=t, w=.75 * s ** .4, l=2.0 * s, head=r.random() < .5))); k += 1
    p.label("plain graves, head to the south", W / 2, D - .35, 7); p.walk = ((.35, .6), {"between the rows": (W / 2, 3.5)}, [g]); return p


def graves_town(): return graves("graves1", "51a. Poor people's graves", "low mounds edged with fieldstones", 14, 5, (0, 0, 10.4, 10.8))
def graves_small(): return graves("graves2", "51b. Village graves", "one short row, with a few small ones", 6, 9, (0, 0, 9, 4.8))


def old_tombs():
    p = Plan("oldtombs", "52. Old graves of Tiberias", "three broken tombs among building rubble; mirrored for six", (0, 0, 18, 12)); p.cut = 1.4; g = ground(p, .1); g4.carve(p, [(.4, 6.0), (6.0, 5.2), (6.4, 11.4), (.5, 11.6)], [box(3.2, 5.9, .9, 1.8), box(3.2, 8.3, 2.6, 3.2)], 2.0); g4.carve(p, [(11.6, 5.0), (17.5, 5.6), (17.4, 11.6), (11.4, 11.5)], [box(14.3, 6.0, .9, 2.2), box(14.4, 8.2, 2.4, 2.6)], 1.2)
    p.rect(8.8, 7.4, 1.0, 2.2, 0, .6, "stone", 12); p.rect(8.8, 7.4, .7, 1.9, .1, .61, "hole", 12, False); p.rect(10.2, 5.4, 2.0, .9, 0, .15, "block", 50); p.rect(4.9, 3.8, .9, .35, 0, .8, "stone", 30); [p.rect(x, y, w, d, 0, h, "block", t) for x, y, w, d, h, t in ((2.2, 1.8, 1.8, 1.0, .5, 10), (15.2, 2.0, 2.0, 1.1, .6, -14))]; wall(p, (8.0, 1.0), (11.8, 1.0), .6, .9)
    p.label("open, roof fallen", 14.4, 8.2, 6.5); p.label("stone coffin,\nlid thrown off", 8.8, 9.4, 6.5); p.label("broken in", 3.2, 8.2, 6.5); p.label("new wall begun,\nstone waiting", 10, 2.1, 6.5); p.walk = ((6.6, .6), {"west tomb": (3.2, 8.0), "east tomb": (14.4, 8), "coffin": (7.6, 6.6)}, [g]); return p


def philip_tomb():
    p = Plan("philip", "53. Philip's tomb", "a cut rock front 9 m wide with two columns and a plain door. Bethsaida", (0, -3, 13, 12)); p.cut = 1.8; p.roman = True; g = ground(p); g4.carve(p, [(.5, 1.0), (12.5, 1.0), (12.6, 11.6), (.4, 11.6)], [[(3.2, .5), (9.8, .5), (9.8, 3.4), (3.2, 3.4)], box(6.5, 3.9, 1.0, 1.4), box(6.5, 6.2, 3.6, 3.4), box(6.5, 8.8, 1.1, 2.2), box(3.9, 6.2, 2.2, 1.0), box(9.1, 6.2, 2.2, 1.0)], 5.0)
    [column(p, x, 1.4, .34, 3.6) for x in (5.1, 7.9)]; steps(p, 3.2, -.4, 9.8, .5, 3, 0, .04); p.rect(8.6, 3.0, 1.1, .45, 0, 1.5, "stone", 0); p.label("porch", 6.5, 2.4, 7.5); p.label("chamber, three\nburial places", 6.5, 6.2, 7); p.label("door slab", 8.9, 2.5, 6); p.walk = ((6.5, -2.4), {"porch": (6.5, 2.2), "chamber": (6.5, 6)}, [g]); return p


ALL = [inn_road, inn_city, inn_caravan, wine_hippos, syn_capernaum, syn_magdala, syn_magdala2, syn_arbel, syn_small, prayer_house, ritual_magdala, ritual_magdala2, ritual_village, ritual_gamla, ritual_dry, graves_town, graves_small, old_tombs, philip_tomb]
