"""Group 2 of the "Build these first" list: storehouse, customs booths, boatyards, wine shops.

Helpers come from group1.py. Meters, x east, y north.
Every shape is our own design; the sources are in ../SOURCES.md.
"""
import math

from . import group1 as g1

Plan, base, rot = g1.Plan, g1.base, g1.rot


def wall(p, a, b, t, h, gaps=(), ends=(True, True), col="wall"):
    """Wall from a to b with openings given in meters from a."""
    L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    s = -t / 2 if ends[0] else 0
    for g0, g1_ in gaps:
        q = lambda w, v: (a[0] + u[0] * w - u[1] * v, a[1] + u[1] * w + u[0] * v)
        p.gaps.append(([q(g0, -t / 2), q(g1_, -t / 2), q(g1_, t / 2), q(g0, t / 2)], h, g1_ - g0))
    for g0, g1_ in list(gaps) + [(L + (t / 2 if ends[1] else 0), None)]:
        p.strip([(a[0] + u[0] * s, a[1] + u[1] * s), (a[0] + u[0] * g0, a[1] + u[1] * g0)], [t, t], 0, h, col)
        s = g1_


def posts(p, pts, h, r=0.07):
    for q in pts: p.ring(*q, r, 0, h, "wood", n=8)


def jars(p, pts, r=0.24, h=0.6):
    for q in pts: p.ring(*q, r, 0, h, "goods", n=12)


def storehouse():
    p = Plan("store", "5. Avtalion's storehouse", "walled yard with a storeroom, 12 x 15 m outside", (-0.6, -1.4, 12.6, 16)); p.cut = 1.5
    g = base(p, [(-0.6, -1.4), (12.6, -1.4), (12.6, 16), (-0.6, 16)])
    A, B, C, D = (0.35, 0.45), (11.6, 0.3), (11.75, 14.5), (0.3, 14.75)
    E, F, G, H = (0.32, 9.55), (11.7, 9.35), (7.35, 0.36), (7.5, 9.42)
    wall(p, A, B, .6, 2.4, [(2.3, 4.1)]); wall(p, B, C, .6, 2.8); wall(p, C, D, .6, 2.8, [(8.3, 9.25)]); wall(p, D, A, .6, 2.6)
    wall(p, E, F, .55, 2.8, [(3.3, 4.6)], (False, False))
    wall(p, G, H, .5, 2.8, [(2.6, 3.55), (7.15, 8.05)], (False, False))
    wall(p, (7.42, 6.5), (11.65, 6.4), .3, 2.8, (), (False, False))
    p.poly([(7.72, 6.7), (11.35, 6.6), (11.38, 9.05), (7.78, 9.12)], 0, .12, "bench", False)            # plank floor
    p.rect(9.6, 8.8, 2.8, .4, .12, 1.6, "wood", -1); p.rect(10.95, 7.4, .5, .9, .12, .7, "wood", 0); p.rect(8.8, 6.92, 1.0, .4, .12, .8, "wood", 0)
    p.label("RECORDS ROOM\nplank floor", 9.35, 7.75, 7.5); p.label("shelves of tablets and rolls", 9.55, 8.8, 6)
    for y in (1.35, 2.5, 5.2): p.rect(10.7, y, 1.3, .7, 0, .12, "cloth", 2, False)
    p.rect(8.5, 5.6, .9, .5, 0, .5, "wood", 5); p.label("MEN'S ROOM\nthree sleep here", 9.35, 4.1, 7.5)
    # storeroom
    posts(p, [(3.0, 12.0), (5.9, 12.1), (8.9, 11.9)], 2.7, .11)
    jars(p, [(1.0 + .55 * i, 14.05 - .01 * i) for i in range(4)] + [(1.0 + .55 * i, 13.5) for i in range(3)])
    for i, (x, y) in enumerate([(5.2, 13.9), (6.0, 13.95), (6.8, 13.85), (5.6, 13.3)]): p.rect(x, y, .7, .45, 0, .5, "cloth", 7 * i)
    for i in range(3): p.ring(10.8, 10.4 + .85 * i, .38, 0, .6, "goods", n=14)
    p.rect(10.6, 13.6, 1.2, .8, 0, .7, "wood", 4); p.rect(1.0, 11.0, .6, 1.8, 0, .8, "bench", 2)
    p.label("STOREROOM", 6, 11.2, 9); p.label("oil and wine", 2.0, 12.9, 6.5); p.label("grain sacks", 6.0, 12.75, 6.5); p.label("back door", 2.9, 15.35, 7)
    for i in range(13):                                         # steps to the roof
        p.poly([(.65, 5.5 + .29 * i), (1.6, 5.5 + .29 * i), (1.6, 5.79 + .29 * i), (.63, 5.79 + .29 * i)], 0, .254 * (i + 1), "low")
    p.label("steps to\nthe roof", 1.12, 7.4, 6.5, 90)
    p.rect(5.9, 1.2, 1.9, .55, 0, .5, "trough", 0); p.label("trough", 5.9, 1.2, 6.5)
    posts(p, [(5.0, 6.1), (5.0, 8.3)], 2.1, .06); p.rect(5.9, 7.2, 1.0, .7, 0, .7, "block", 5)
    p.poly([(4.8, 5.9), (7.1, 5.9), (7.15, 8.5), (4.8, 8.5)], 2.1, 2.17, "reed", False); p.label("weighing\nplace", 5.9, 6.4, 6.5)
    p.label("YARD", 3.6, 4.2, 9); p.label("gate 1.8 m", 3.5, -.6, 7.5)
    p.walk = ((3.5, -.9), {"yard": (3.6, 4), "men's room": (9, 3.2), "a man's bed": (9.7, 5.2), "records room": (9.4, 7.7), "record shelves": (9.6, 8.2), "storeroom": (4.4, 11), "far store": (9.8, 12),
              "back door": (2.95, 15.4), "foot of the steps": (1.1, 5.0), "weighing place": (4.6, 7.2), "trough": (5.9, 1.9)}, [g])
    return p


def booth_town():
    p = Plan("booth1", "6a. Customs booth", "a cloth awning, 4 x 3 m, beside the imperial road. Capernaum", (0, 0, 9, 8))
    g = base(p, [(0, 0), (9, 0), (9, 8), (0, 8)])
    p.poly([(0, .3), (9, .1), (9, 3.4), (4.5, 3.6), (0, 3.45)], 0, .04, "pave", False); p.label("IMPERIAL ROAD", 2.1, 1.7, 8)
    c = (4.7, 5.5); q = lambda x, y: rot([(x, y)], 3, c)[0]
    posts(p, [q(2.85, 4.2), q(6.6, 4.15), q(2.9, 6.9), q(6.55, 6.85)], 2.2)
    p.poly([q(2.6, 3.95), q(6.85, 3.9), q(6.75, 7.1), q(2.65, 7.15)], 2.2, 2.26, "cloth", False)
    p.rect(*q(4.6, 4.75), 2.0, .7, 0, .75, "wood", 3); p.rect(*q(4.6, 5.65), 1.3, .35, 0, .42, "bench", 3)
    p.rect(*q(3.35, 6.4), .75, .45, 0, .5, "wood", 8); p.rect(*q(5.9, 6.4), .9, .4, 0, .85, "wood", 0)
    p.rect(7.8, 4.9, .9, .7, 0, .55, "block", 12); p.rect(1.2, 5.3, .45, 1.9, 0, .42, "bench", -4)
    posts(p, [(8.2, 3.75)], 1.1, .09); p.rect(8.2, 1.9, .1, 3.3, .95, 1.05, "wood", 0, False)
    p.label("table", *q(4.6, 4.75), 7); p.label("Levi's bench", 4.6, 6.15, 6.5); p.label("strongbox", 3.35, 7.35, 6.5); p.label("ledger\nshelf", 6.0, 7.45, 6.5)
    p.label("weighing\nstone", 7.8, 5.75, 6.5); p.label("bench for\nthose waiting", 1.35, 6.75, 6.5); p.label("swing pole", 7.35, 2.2, 6.5, 90)
    p.walk = ((.8, 2), {"in front of the table": (4.6, 4.05), "Levi's seat": (4.4, 6.0), "strongbox": (3.9, 6.3), "ledger shelf": (5.4, 6.0), "weighing stone": (7.2, 5.4), "waiting bench": (1.8, 5.3)}, [g])
    return p


def booth_shore():
    p = Plan("booth2", "6b. Shore road booth", "a reed shelter against a low wall. Magdala", (0, 0, 9, 8))
    g = base(p, [(0, 0), (9, 0), (9, 8), (0, 8)])
    p.poly([(0, .5), (9, .2), (9, 3.0), (0, 3.4)], 0, .04, "earth", False); p.label("SHORE ROAD", 1.9, 1.8, 8)
    wall(p, (2.2, 4.1), (2.0, 7.0), .5, 1.6); wall(p, (2.0, 7.0), (6.5, 6.8), .5, 1.9, (), (False, True))
    posts(p, [(6.3, 4.1), (4.2, 4.0)], 2.1); p.poly([(1.8, 3.8), (6.6, 3.85), (6.8, 7.0), (1.75, 7.2)], 2.1, 2.2, "reed", False)
    p.rect(4.75, 5.0, 1.7, .6, 0, .72, "block", -6); p.ring(4.7, 5.85, .22, 0, .42, "wood", n=12); p.rect(2.75, 6.3, .55, .8, 0, .5, "wood", 0)
    p.rect(7.8, 5.2, .45, 1.8, 0, .42, "bench", 5); jars(p, [(7.7, 6.9), (8.25, 6.8)], .22)
    p.label("stone slab", 4.75, 5.0, 6.5); p.label("stool", 5.3, 5.95, 6.5); p.label("chest", 2.75, 6.3, 6.5); p.label("bench", 8.3, 5.2, 6.5, 90)
    p.walk = ((.8, 1.8), {"in front of the slab": (4.9, 4.35), "collector's seat": (4.0, 5.9), "chest": (3.4, 6.2), "bench": (7.2, 5.2)}, [g])
    return p


def hull(p, cx, cy, turn, z=.55, L=8.0, W=2.3, planked=True):
    """An 8 x 2.3 m boat on its props."""
    p.fixtures.append(("hull", dict(at=(cx, cy), turn=turn, z=z, L=L, W=W, state="whole" if planked else "frames")))


def beach(p, w, d, shore):
    p.poly([(0, 0), (w, 0), (w, shore + .5), (w * .6, shore - .1), (w * .3, shore + .3), (0, shore)], -.5, .02, "water", False)
    land = [(0, d), (w, d), (w, shore + .5), (w * .6, shore - .1), (w * .3, shore + .3), (0, shore)]
    p.poly(land, -.3, 0, "earth", False); p.grade = lambda x, y: .07 * max(y - shore - .3, 0) if y > shore + .6 else 0
    return land


def shed(p, x, y, w, d, gap, h=2.3, t=.45):
    """Three walls and a front (south) with a door gap; x, y is the southwest corner."""
    a, b, c, e = (x, y), (x + w, y - .1), (x + w + .1, y + d), (x - .05, y + d + .1)
    wall(p, a, b, t, h, [gap]); wall(p, b, c, t, h, (), (False, True)); wall(p, c, e, t, h, (), (False, True)); wall(p, e, a, t, h, (), (False, False))
    p.poly([(x - .3, y - .35), (x + w + .3, y - .45), (x + w + .4, y + d + .3), (x - .35, y + d + .4)], h, h + .2, "earth", False)


def pitch(p, x, y):
    p.fixtures.append(("pitch", dict(at=(x, y)))); p.label("pitch pot", x, y - .85, 6.5)


def yard_town():
    p = Plan("boat1", "9a. Tobi's boatyard", "one hull on props, a stone tool shed 4 x 3 m. Capernaum", (0, 0, 18, 14)); p.cut = None
    land = beach(p, 18, 14, 3.2)
    hull(p, 8.6, 7.7, 82); p.label("hull under\nrepair", 11.0, 7.2, 7)
    for i in range(3): p.rect(8.2 + .05 * i, 2.2 - .75 * i + 1, 2.6, .18, 0, .14, "wood", 2, False)
    p.label("rollers down to the water", 11.7, 2.6, 6.5)
    shed(p, 1.3, 9.9, 3.9, 2.9, (1.4, 2.5)); p.rect(3.2, 12.35, 2.6, .5, 0, .85, "wood", 1); p.label("tool shed", 3.2, 11.2, 7.5)
    pitch(p, 13.4, 9.6); p.rect(14.6, 12.6, 4.6, .9, 0, .5, "wood", 3); p.label("planks and curved timbers", 14.6, 12.6, 6.5)
    p.rect(3.3, 6.6, 2.5, .5, 0, .75, "wood", 12); p.label("trestle", 3.3, 5.9, 6.5); p.rect(15.9, 7.0, .5, 1.9, 0, .42, "bench", -6); p.label("bench", 16.6, 7, 6.5, 90)
    p.label("LAKE", 3, 1.4, 10)
    p.walk = ((16.8, 10.6), {"west side of the hull": (6.4, 7), "east side of the hull": (10.5, 7), "stern": (9.2, 12.2), "bow": (6.9, 4.2), "pitch pot": (13.4, 8.7), "in the shed": (3.2, 11.3), "trestle": (3.5, 7.5), "timber": (14.6, 11.6)}, [land])
    return p


def yard_magdala():
    p = Plan("boat2", "9b. Old Jarib's boatyard", "a new boat half planked and an old one being stripped. Magdala", (0, 0, 18, 14))
    land = beach(p, 18, 14, 1.8)
    hull(p, 4.9, 6.5, 78, planked=False); p.label("new boat", 2.4, 7.4, 7)
    # the old hull: lower and shorter, planks taken off for reuse
    hull(p, 11.8, 6.2, 101, .25, 7.4, 2.1); p.fixtures[-1][1]["state"] = "stripped"; p.label("old hull,\nstripped for wood", 14.6, 6.0, 7)
    posts(p, [(7.3, 11.0), (11.6, 11.1), (7.2, 13.3), (11.6, 13.4)], 2.2, .08); p.poly([(7.0, 10.7), (11.9, 10.8), (11.9, 13.7), (6.9, 13.6)], 2.2, 2.28, "reed", False)
    p.rect(9.5, 12.9, 2.8, .6, 0, .8, "wood", 2); p.label("open work shelter", 9.4, 11.8, 7)
    pitch(p, 14.6, 10.0); p.rect(2.2, 12.6, 3.0, 1.0, 0, .55, "wood", -4); p.label("timber", 2.2, 12.6, 6.5); p.rect(15.6, 12.9, 2.2, .6, 0, .4, "wood", 6); p.label("old planks", 15.6, 12.1, 6.5)
    p.label("LAKE", 15.5, 1.3, 10)
    p.walk = ((16.9, 8.4), {"new boat, west": (2.9, 6.6), "new boat, east": (7.0, 6.4), "old hull, east": (13.5, 5.2), "work bench": (9.5, 12.1), "pitch pot": (14.6, 9.1), "timber": (2.3, 11.5)}, [land])
    return p


def yard_bethsaida():
    p = Plan("boat3", "9c. Hothir's boatyard", "a small yard with a lean-to on a boulder wall. Bethsaida", (0, 0, 15, 12))
    land = beach(p, 15, 12, 2.8)
    hull(p, 7.4, 6.0, 12, .5); p.label("hull under repair", 7.5, 8.1, 7)
    wall(p, (1.0, 10.9), (6.4, 11.2), .6, 1.7); posts(p, [(1.2, 8.9), (3.8, 8.9), (6.3, 9.1)], 2.0, .06); p.poly([(.8, 8.6), (6.6, 8.8), (6.6, 11.4), (.8, 11.1)], 2.0, 2.1, "reed", False)
    p.rect(3.4, 10.3, 2.4, .5, 0, .8, "wood", 3); p.label("lean-to", 3.6, 9.5, 7); pitch(p, 12.6, 8.9)
    p.rect(10.0, 10.9, 3.0, .8, 0, .5, "wood", -3); p.label("timber", 10.0, 10.9, 6.5); p.ring(13.2, 5.4, .75, 0, .7, "block", n=9, wob=.15, seed=3); p.label("boulder", 13.2, 5.4, 6.5)
    p.label("LAKE", 3, 1.2, 10)
    p.walk = ((14, 10.4), {"north side": (8.2, 8.1), "south side": (7.6, 4.2), "work bench": (3.4, 9.5), "pitch pot": (12.6, 8.0), "bow": (12.0, 6.6)}, [land])
    return p


def shop_town():
    p = Plan("wine1", "10a. Gaddiel's wine shop", "one room, 4 x 5 m inside, with a bench by the door. Capernaum", (0, 0, 9, 9)); p.cut = 1.5
    g = base(p, [(0, 0), (9, 0), (9, 9), (0, 9)])
    A, B, C, D = (2.0, 2.3), (6.75, 2.15), (6.6, 7.9), (2.15, 8.05)
    wall(p, A, B, .6, 2.8, [(2.7, 3.9)]); wall(p, B, C, .6, 2.8); wall(p, C, D, .6, 2.8); wall(p, D, A, .6, 2.8)
    p.rect(3.7, 5.55, 2.0, .6, 0, .95, "block", 0); jars(p, [(2.75 + .52 * i, 7.35) for i in range(6)], .23, .95)
    p.label("counter", 3.7, 5.55, 7); p.label("wine jars in a stand", 4.05, 6.75, 6.5)
    p.rect(3.0, 3.45, .45, 1.6, 0, .42, "bench", 0); p.rect(3.7, 3.55, .5, 1.1, 0, .62, "wood", 0); p.rect(6.05, 4.3, .4, 2.0, 0, .42, "bench", 0)
    p.label("benches", 5.55, 4.4, 6.5, 90); p.label("table", 3.7, 3.55, 6, 90)
    p.rect(3.1, 1.65, 2.2, .45, 0, .45, "bench", -2); p.label("bench where Jakim sits", 3.1, 1.1, 7); p.label("STREET", 7.6, .6, 8)
    p.walk = ((7.5, 1.0), {"inside": (5.0, 3.3), "at the counter": (4.2, 4.9), "Gaddiel's place": (4.1, 6.3), "table": (4.4, 3.4), "bench inside": (5.45, 4.4), "bench outside": (3.0, .9)}, [g])
    return p


def shop_magdala():
    p = Plan("wine2", "10b. Hashum's wine shop", "an open front closed with boards at night, rough benches. Magdala", (0, 0, 9, 9)); p.cut = 1.5
    g = base(p, [(0, 0), (9, 0), (9, 9), (0, 9)])
    A, B, C, D = (1.6, 2.6), (7.2, 2.35), (7.35, 7.45), (1.5, 7.3)
    wall(p, A, B, .6, 2.8, [(.9, 3.9)]); wall(p, B, C, .6, 2.8); wall(p, C, D, .6, 2.8); wall(p, D, A, .6, 2.8)
    p.rect(3.0, 2.55, 1.0, .55, 0, .9, "block", -2); p.rect(5.7, 5.55, .55, 1.7, 0, .9, "block", 2)
    jars(p, [(6.7, 6.8), (6.15, 6.8), (5.6, 6.8)], .23, .9); p.label("serving slab", 3.0, 3.15, 6.5); p.label("counter", 5.7, 5.55, 6.5, 90)
    p.rect(2.15, 5.0, .4, 2.6, 0, .42, "bench", 1); p.rect(3.9, 6.75, 2.3, .4, 0, .42, "bench", 1); p.rect(3.7, 5.2, .9, .8, 0, .6, "wood", 20)
    p.label("pegs for the\nsalters' aprons", 3.55, 6.1, 6.5); p.label("bench", 2.15, 5.0, 6.5, 90); p.label("open front 3 m", 4.4, 1.7, 7); p.label("STREET", 1.3, .7, 8)
    p.walk = ((7.8, 1.1), {"inside": (4.8, 4), "at the counter": (5.0, 5.0), "behind the counter": (6.45, 5.4), "west bench": (2.75, 4.6), "table": (4.6, 5.3)}, [g])
    return p


def shop_village():
    p = Plan("wine3", "10c. Village wine shop", "a small room with a vine shade in front. Bethsaida, Chorazin", (0, 0, 9, 9)); p.cut = 1.5
    g = base(p, [(0, 0), (9, 0), (9, 9), (0, 9)])
    A, B, C, D = (2.6, 4.5), (6.9, 4.7), (6.8, 8.4), (2.45, 8.3)
    wall(p, A, B, .55, 2.6, [(.8, 1.75)]); wall(p, B, C, .55, 2.6); wall(p, C, D, .55, 2.6); wall(p, D, A, .55, 2.6)
    p.rect(5.2, 6.65, .5, 1.5, 0, .9, "block", 3); jars(p, [(6.2, 7.75), (6.2, 7.2), (5.65, 7.85), (6.25, 6.65)], .22, .8); p.label("counter", 5.2, 6.65, 6.5, 90)
    p.rect(3.0, 6.8, .4, 1.7, 0, .42, "bench", 0); p.label("bench", 3.0, 6.8, 6.5, 90)
    posts(p, [(2.3, 1.5), (4.8, 1.35), (7.1, 1.6)], 2.2, .06); p.poly([(2.0, 1.2), (7.4, 1.25), (7.2, 4.4), (2.3, 4.2)], 2.2, 2.26, "reed", False)
    p.rect(5.6, 3.95, 1.8, .4, 0, .42, "bench", 3); p.rect(5.6, 2.6, 1.5, .4, 0, .42, "bench", -4); p.rect(5.6, 3.27, 1.0, .5, 0, .55, "wood", 2)
    p.label("vine shade", 3.4, 2.6, 7.5); p.label("STREET", 1.3, .6, 8)
    p.walk = ((1, 1.5), {"vine shade": (3.6, 2.6), "table outside": (6.55, 3.27), "inside": (3.8, 5.6), "at the counter": (4.65, 6.3), "behind the counter": (5.9, 5.6)}, [g])
    return p


ALL = [storehouse, booth_town, booth_shore, yard_town, yard_magdala, yard_bethsaida, shop_town, shop_magdala, shop_village]
