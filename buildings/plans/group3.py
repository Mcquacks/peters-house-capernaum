"""Group 3 of the "Build these first" list: olive presses, pottery yards, tannery.

Helpers come from group2.py. Meters, x east, y north. Every shape is our own design; see ../SOURCES.md.
"""
import math

from . import group2 as g2

g1, Plan, base, rot, wall, posts, jars = g2.g1, g2.Plan, g2.base, g2.rot, g2.wall, g2.posts, g2.jars


def crusher(p, x, y, r=.9):
    p.fixtures.append(("crusher", dict(at=(x, y), r=r)))


def beam_press(p, x, y, L=5.0, turn=0):
    """Beam with its butt in the wall at x, y, running east, press bed 1.1 m along, weights at the far end."""
    p.fixtures.append(("press", dict(at=(x, y), L=L, turn=turn)))


def press_town():
    p = Plan("press1", "7a. Benjamin's olive press", "a roofed press room and its yard, 17 x 15 m outside. Capernaum", (-.5, -1.2, 17.6, 15.6)); p.cut = 1.5
    g = base(p, [(-.5, -1.2), (17.6, -1.2), (17.6, 15.6), (-.5, 15.6)])
    A, B, C, D = (.4, .5), (16.7, .3), (16.9, 14.6), (.3, 14.8); E, F = (.35, 8.2), (11.3, 8.0); G = (11.45, 14.67)
    wall(p, A, B, .6, 2.4, [(4.0, 5.9)]); wall(p, B, C, .6, 2.4); wall(p, C, D, .6, 2.8); wall(p, D, A, .6, 2.6)
    wall(p, E, F, .6, 2.8, [(4.4, 5.9)], (False, True)); wall(p, F, G, .6, 2.8, [(1.6, 2.6)], (True, False))
    crusher(p, 3.0, 10.7); p.label("crushing basin", 3.0, 9.35, 7)
    beam_press(p, .75, 13.5, 5.2); p.label("beam 5 m, stone weights", 4.6, 12.75, 7); p.label("oil vat", 1.95, 12.25, 6.5)
    posts(p, [(5.8, 11.4), (8.6, 11.2)], 2.7, .12)
    for i in range(3): p.ring(7.3 + .75 * i, 13.85, .34, 0, .9, "goods", n=14)
    p.label("settling jars", 8.0, 13.2, 7); p.rect(10.6, 9.3, .6, 1.5, 0, .45, "bench", 0); p.label("PRESS ROOM", 8.2, 10.2, 9)
    # yard: olive heaps, basket rack, animal corner, store shed
    for x, y, r in ((9.6, 5.6, .9), (11.7, 5.3, .75)): p.ring(x, y, r, 0, .5, "low", n=16, wob=.08, seed=4)
    p.label("olives waiting", 10.6, 4.1, 7); p.rect(1.3, 5.0, .7, 2.4, 0, 1.2, "wood", 1); p.label("basket\nrack", 2.35, 5.0, 7)
    p.rect(12.6, 1.1, 2.0, .55, 0, .5, "trough", -1); p.label("donkey trough", 12.6, 1.8, 7)
    posts(p, [(12.6, 9.0), (12.6, 11.6)], 2.2, .07); p.poly([(11.9, 8.7), (16.5, 8.6), (16.5, 14.2), (11.85, 14.3)], 2.2, 2.28, "reed", False); p.label("shelter for baskets,\nwood and pressed skins", 14.4, 11.7, 7)
    p.ring(15.6, 13.4, .7, 0, .5, "earth", n=14, wob=.1); p.rect(15.6, 9.7, 1.2, 1.6, 0, .8, "wood", 0)
    p.label("YARD", 6.2, 3.2, 10); p.label("gate 1.9 m", 5.3, -.5, 7.5)
    p.walk = ((5.3, -.7), {"yard": (6, 4), "press room": (5.5, 9.6), "right round the basin": (1.55, 10.6), "north of the basin": (3, 12.1), "beam end": (6.4, 13.2), "settling jars": (8.0, 12.8),
              "side door": (12.2, 10.0), "shelter": (13.8, 11), "basket rack": (2.2, 5), "olive heaps": (10.6, 4.3), "trough": (12.6, 2.0)}, [g])
    return p


def press_village():
    p = Plan("press2", "7b. Village olive press", "one low room against the hillside, 10 x 6.5 m outside. Chorazin", (-.5, -4, 11, 7.5)); p.cut = 1.5
    g = base(p, [(-.5, -4), (11, -4), (11, 7.5), (-.5, 7.5)])
    A, B, C, D = (.4, .3), (10.0, .5), (9.8, 6.5), (.3, 6.3)
    wall(p, A, B, .6, 2.6, [(4.6, 6.0)]); wall(p, B, C, .6, 2.6); wall(p, C, D, .6, 2.6); wall(p, D, A, .6, 2.6)
    crusher(p, 7.6, 3.1, .85); p.label("crushing basin", 7.6, 1.55, 7); beam_press(p, .75, 5.2, 4.8, -2); p.label("beam", 3.4, 5.65, 7)
    jars(p, [(1.05 + .6 * i, 1.0) for i in range(4)], .25, .7); p.label("oil jars", 1.95, 1.65, 7); posts(p, [(5.2, 3.3)], 2.5, .12)
    p.ring(2.2, -1.9, .85, 0, .5, "low", n=16, wob=.08); p.label("olives", 2.2, -3.1, 7); p.rect(8.2, -.35, 2.0, .45, 0, .45, "bench", 1); p.label("bench", 8.2, -1.0, 7)
    p.walk = ((5.6, -2.5), {"inside": (5.4, 1.8), "round the basin": (9.1, 3.2), "north of the basin": (7.9, 4.5), "beam": (3.2, 4.3), "oil jars": (2, 1.8), "bench": (8.2, -1.1)}, [g])
    return p


def kiln(p, x, y, r=1.0, h=1.9, side=-90):
    p.fixtures.append(("kiln", dict(at=(x, y), r=r, h=h, side=side)))


def wheel(p, x, y):
    p.fixtures.append(("wheel", dict(at=(x, y)))); p.rect(x, y + .75, .7, .35, 0, .5, "bench")


def pots_town():
    p = Plan("kiln1", "8a. Zakkai's kiln and yard", "an open yard at the edge of town, about 14 x 12 m. Capernaum", (0, 0, 14, 12))
    g = base(p, [(.2, .3), (7, .1), (13.8, .4), (13.7, 11.7), (6.5, 11.9), (.3, 11.6)])
    kiln(p, 10.7, 8.6); p.label("kiln, 2 m across", 10.7, 10.1, 7); p.label("fire mouth", 10.7, 6.55, 6.5); kiln(p, 12.9, 4.9, .4, 1.5, 180); p.label("lamp kiln", 12.7, 4.1, 6.5)
    posts(p, [(1.6, 7.0), (5.9, 7.1), (1.5, 10.6), (5.9, 10.7)], 2.2); p.poly([(1.2, 6.6), (6.3, 6.7), (6.4, 11.1), (1.2, 11.0)], 2.2, 2.28, "reed", False)
    wheel(p, 3.0, 8.6); p.label("wheel", 3.0, 7.75, 7); p.rect(5.2, 9.0, .55, 2.6, 0, 1.3, "wood", 1); p.label("drying\nshelf", 4.45, 9.0, 6.5); p.rect(2.7, 10.45, 1.6, .5, 0, .7, "block"); p.label("kneading slab", 3.0, 9.95, 6.5)
    p.poly([(1.3, 2.2), (2.6, 1.5), (4.0, 2.0), (4.1, 3.4), (2.7, 4.2), (1.4, 3.6)], -.35, .02, "earth"); p.label("clay pit", 2.7, 2.9, 7.5); p.ring(5.5, 4.4, .42, 0, .5, "goods", n=14); p.label("water jar", 5.5, 5.15, 6.5)
    p.ring(9.0, 2.1, 1.2, 0, .6, "goods", n=13, wob=.16, seed=8); p.label("broken pots", 9.0, 2.1, 7); p.rect(8.0, 10.9, 2.0, .8, 0, .9, "wood", 3); p.label("fuel", 8.0, 10.9, 7)
    p.rect(12.6, 1.6, 1.3, 1.6, 0, .5, "wood", 6); p.label("pots packed\nfor the cart", 12.0, 2.95, 6.5)
    p.walk = ((7, .9), {"kiln mouth": (10.7, 6.2), "behind the kiln": (10.7, 10.4), "lamp kiln": (11.5, 4.9), "wheel": (2.2, 8.6), "shelf": (4.6, 8.4), "clay pit": (4.5, 3), "broken pots": (7.4, 2.3), "cart load": (11.4, 1.6), "fuel": (8, 10.0)}, [g])
    return p


def pots_magdala():
    p = Plan("kiln2", "8b. Pottery behind a shop", "a small walled yard with the kiln in the corner. Magdala", (0, 0, 12, 11))
    g = base(p, [(0, 0), (12, 0), (12, 11), (0, 11)])
    wall(p, (.7, 1.0), (11.2, .8), .5, 1.5, [(4.4, 5.9)]); wall(p, (11.2, .8), (11.4, 10.2), .5, 1.5); wall(p, (11.4, 10.2), (.8, 10.4), .5, 1.5); wall(p, (.8, 10.4), (.7, 1.0), .5, 1.5)
    kiln(p, 9.4, 8.3, 1.05, 2.0, 180); p.label("kiln", 9.4, 6.9, 7.5); wheel(p, 2.2, 8.4); p.label("wheel", 2.2, 7.6, 7)
    posts(p, [(4.4, 7.0), (4.4, 9.9)], 2.2); p.poly([(1.1, 6.7), (4.8, 6.8), (4.8, 10.1), (1.1, 10.1)], 2.2, 2.28, "reed", False)
    for k in range(3):
        for i in range(3): p.ring(8.4 + .62 * i, 2.0 + .62 * k, .26, 0, .7, "goods", n=12)
    p.label("salting jars, all one shape", 9.0, 4.0, 7); p.rect(2.0, 3.5, 1.6, 1.3, 0, .35, "earth", 4); p.label("clay bin", 2.0, 3.5, 7); p.rect(6.2, 9.7, 1.5, .6, 0, .8, "wood"); p.label("fuel", 6.2, 9.7, 7)
    p.label("door from the shop", 5.8, .35, 7)
    p.walk = ((5.8, .3), {"yard": (5.8, 4), "kiln mouth": (7.4, 8.3), "wheel": (3.0, 8.4), "jars": (7.6, 2.6), "clay bin": (3.3, 3.5), "fuel": (6.2, 8.9)}, [g])
    return p


def tannery():
    p = Plan("tannery", "11. Judah's tannery", "a walled yard, 17 x 15 m outside, door to the shore road. Capernaum", (-.5, -1.2, 17.6, 15.6)); p.cut = 1.5
    g = base(p, [(-.5, -1.2), (17.6, -1.2), (17.6, 15.6), (-.5, 15.6)])
    A, B, C, D = (.4, .3), (16.8, .5), (16.6, 14.8), (.3, 14.6)
    wall(p, A, B, .6, 2.4, [(6.2, 7.9)]); wall(p, B, C, .6, 2.4); wall(p, C, D, .6, 2.6); wall(p, D, A, .6, 2.6)
    wall(p, (5.3, 14.7), (5.45, 10.0), .5, 2.8, [(3.1, 4.0)], (False, True)); wall(p, (5.45, 10.0), (.35, 9.8), .5, 2.8, (), (True, False)); p.label("STORE\nhides, salt, bark", 2.8, 12.6, 7.5)
    p.rect(1.2, 12.0, .8, 3.0, 0, 1.1, "wood", 0); p.rect(3.6, 14.0, 1.8, .6, 0, .7, "cloth", 0)
    for i, (x, y) in enumerate([(9.0, 11.9), (11.5, 12.1), (14.0, 11.8), (9.1, 9.3), (11.6, 9.4), (14.1, 9.2)]):   # tan pits, stone rims
        p.ring(x, y, .82, 0, .32, "stone", n=16, wob=.03, seed=i); p.ring(x, y, .6, .1, .33, "hole" if i % 3 else "earth", False, 16)
    p.label("six round pits: bark and water", 11.5, 10.7, 7.5)
    for x, y in ((14.9, 5.9), (14.9, 3.3)): p.rect(x, y, 2.0, 1.4, 0, .3, "stone", 1); p.rect(x, y, 1.6, 1.0, .1, .31, "trough", 1, False)
    p.label("lime and washing pits", 14.7, 4.65, 7)
    for i in range(4):                                   # stretching frames
        y = 2.3 + 1.7 * i
        posts(p, [(1.3, y), (3.7, y + .05)], 1.9, .06); p.rect(2.5, y + .02, 2.3, .05, .35, 1.8, "cloth", 1)
    p.label("stretching frames", 2.5, 8.3, 7)
    p.rect(7.0, 6.5, 1.9, .45, 0, .8, "wood", 25); p.label("scraping beam", 7.0, 5.6, 7); p.rect(10.5, 2.0, 1.8, 1.0, 0, .9, "wood", 0); p.label("bark heap", 10.5, 2.0, 7); p.ring(12.3, 1.7, .4, 0, .5, "low", n=12)
    p.label("YARD", 9.3, 4.4, 10); p.label("door 1.7 m, to the shore road", 7.4, -.6, 7.5)
    p.walk = ((7.4, -.8), {"yard": (9, 4), "store": (3.4, 11.4), "between the pits": (10.3, 10.6), "last pit": (15.2, 10.6), "north pits": (11.5, 13.3), "washing pits": (13.5, 4.6), "scraping beam": (7.4, 7.3), "frames": (4.4, 4), "behind a frame": (2.5, 3.2), "bark heap": (9.3, 2)}, [g])
    return p


ALL = [press_town, press_village, pots_town, pots_magdala, tannery]
