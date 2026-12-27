"""Group 5, the rest of the Buildings tab, part 1: water, harbors and fishing.

Helpers come from group1.py to group3.py. Meters, x east, y north, z from the
ground (harbor works: from their own paving). Every shape is our own design;
see ../SOURCES.md.
"""
import math, random

from . import group4 as g4

g1, Plan, base, rot, wall, posts, jars, box = g4.g1, g4.Plan, g4.base, g4.rot, g4.wall, g4.posts, g4.jars, g4.box
stairs_col = "low"


def ground(p, inset=0.0):
    x0, y0, x1, y1 = p.box
    return base(p, [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)])


def steps(p, x0, y0, x1, y1, n, z0, z1, along="y", col="low"):
    """A flight between two corners, climbing (or going down) in n steps along +x or +y."""
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / n
        a, b = i / n, (i + 1) / n
        if along == "y":
            q = [(x0, y0 + (y1 - y0) * a), (x1, y0 + (y1 - y0) * a), (x1, y0 + (y1 - y0) * b), (x0, y0 + (y1 - y0) * b)]
        else:
            q = [(x0 + (x1 - x0) * a, y0), (x0 + (x1 - x0) * b, y0), (x0 + (x1 - x0) * b, y1), (x0 + (x1 - x0) * a, y1)]
        if (q[1][0] - q[0][0]) * (q[2][1] - q[1][1]) < 0:
            q = q[::-1]
        p.poly(q, min(0, z) - (0.5 if z < 0 else 0), z, col, False)


def rack(p, x, y, w, turn=0, h=1.5, col="wood"):
    """A net or fish rack: two forked posts and a pole between them."""
    a, b = rot([(x - w / 2, y), (x + w / 2, y)], turn, (x, y))
    posts(p, [a, b], h, .05)
    p.rect(x, y, w, .07, h - .1, h, col, turn)


# ------------------------------------------------------------------ water

def cistern(key, title, sub, mouth, extra):
    p = Plan(key, title, sub, (0, 0, 9, 9))
    g = ground(p, .1)
    p.ring(4.5, 4.8, 1.95, -4.2, -.6, "hole", False, 26, 0, 1, True)           # the bell below, not seen from above
    mouth(p)
    p.fixtures.append(("cistern", dict(at=(4.5, 4.8), r=1.95, deep=4.0, mouth=.36)))
    p.label("plastered pit below:\n3.9 m across, 4 m deep", 4.5, 2.25, 7)
    extra(p, g)
    return p


def cistern_village():
    def mouth(p):
        p.ring(4.5, 4.8, 1.75, 0, .05, "pave", False, 18, .06, 3); p.ring(4.5, 4.8, .62, 0, .5, "stone", True, 18, .03, 4); p.ring(4.5, 4.8, .36, 0, .51, "hole", False, 18)
        p.ring(6.0, 6.0, .52, 0, .15, "block", True, 14, .04, 6)
    def extra(p, g):
        p.strip([(8.6, 8.1), (7.6, 7.6), (6.6, 6.7), (5.15, 5.35)], [.55, .5, .5, .45], 0, .09, "low", False)
        p.rect(7.3, 7.35, .95, .8, 0, .16, "trough", 42); p.rect(1.3, 5.2, .5, 2.0, 0, .42, "bench", 3); p.rect(4.1, 7.9, 1.9, .5, 0, .42, "trough", -2)
        p.label("channel for rain,\nwith a settling basin", 7.0, 8.55, 6.5); p.label("lid", 6.0, 5.2, 6.5); p.label("bench", 1.3, 3.9, 6.5); p.label("trough", 4.1, 8.5, 6.5)
        p.walk = ((7.8, 1.2), {"mouth": (4.5, 3.7), "far side": (4.0, 6.2), "bench": (2.0, 5.2), "trough": (4.1, 7.2), "lid": (6.9, 5.4)}, [g])
    return cistern("cistern1", "16a. Village cistern", "a stone mouth over a bell-shaped pit, fed by rain. Chorazin", mouth, extra)


def cistern_house():
    def mouth(p):
        p.rect(4.5, 4.8, 1.5, 1.4, 0, .16, "block", 4); p.ring(4.5, 4.8, .36, 0, .17, "hole", False, 16)
        p.rect(5.75, 4.3, .8, .8, 0, .12, "stone", 18)
    def extra(p, g):
        p.strip([(4.6, 8.9), (4.55, 7.2), (4.5, 5.5)], [.24] * 3, 0, .05, "low", False); jars(p, [(2.9, 5.6), (2.8, 5.0)])
        p.label("square lid", 6.0, 3.5, 6.5); p.label("clay-lined gutter\nfrom the roof", 5.9, 7.6, 6.5)
        p.walk = ((7.8, 1.2), {"mouth": (4.5, 3.7), "lid": (6.7, 4.4), "gutter": (3.8, 7.2)}, [g])
    return cistern("cistern2", "16b. House cistern", "a flat slab with a hole, under a courtyard. Hippos", mouth, extra)


def spring_tabgha():
    p = Plan("spring1", "17a. Spring basin", "rock behind, a low wall round a pool of 3 x 2 m. Tabgha", (0, 0, 10, 9))
    g = ground(p, .1)
    p.poly([(.6, 6.2), (2.8, 5.75), (5.2, 5.95), (7.6, 5.7), (9.3, 6.4), (9.2, 8.6), (5, 8.8), (.8, 8.5)], 0, 1.5, "rock")
    p.poly([(3.2, 3.05), (7.2, 2.95), (7.3, 5.95), (3.1, 6.0)], 0, .5, "stone"); p.poly([(3.7, 3.5), (6.75, 3.45), (6.8, 5.55), (3.65, 5.6)], -.2, .51, "water", False)
    p.strip([(7.2, 4.0), (8.3, 3.6), (9.0, 2.2), (9.6, 1.5)], [.6, .6, .55, .6], 0, .16, "low", False); p.rect(1.6, 3.4, .5, 1.9, 0, .42, "bench", -6); p.rect(5.1, 1.9, 2.2, .55, 0, .4, "trough", 2)
    p.label("spring pool", 5.2, 4.55, 8); p.label("overflow", 8.9, 4.0, 6.5); p.label("trough", 5.1, 1.2, 6.5); p.label("bench", 1.6, 2.1, 6.5); p.label("living rock", 5, 7.4, 7.5)
    p.walk = ((1, .8), {"pool": (5.2, 2.5), "bench": (2.3, 3.4), "trough": (5.1, 1.2), "overflow": (8.0, 2.6)}, [g]); return p


def spring_plain():
    p = Plan("spring2", "17b. Round spring", "a rounded pool under a rough wall, no rock. The Gennesaret plain", (0, 0, 10, 9))
    g = ground(p, .1)
    p.ring(5, 5, 2.05, 0, .42, "stone", True, 22, .035, 5); p.ring(5, 5, 1.5, -.2, .43, "water", False, 22, .03, 6)
    p.strip([(2.6, 7.3), (5.0, 7.75), (7.6, 7.2)], [.6, .65, .6], 0, 1.1, "wall"); p.strip([(5.1, 3.0), (5.4, 1.7), (5.2, .3)], [.5, .55, .6], 0, .1, "low", False)
    p.rect(8.2, 4.4, .6, 1.8, 0, .4, "trough", 6); p.ring(1.6, 5.6, .5, 0, .45, "block", n=11, wob=.1, seed=3); p.ring(1.5, 4.2, .42, 0, .4, "block", n=11, wob=.12, seed=5)
    p.label("pool", 5, 5, 8); p.label("overflow", 6.2, 1.5, 6.5); p.label("two stones\nto sit on", 1.6, 3.1, 6.5); p.label("trough", 8.3, 3.1, 6.5)
    p.walk = ((8.8, 1), {"pool": (4.2, 2.5), "stones": (2.3, 4.9), "trough": (7.6, 4.4), "behind": (6.6, 7.0)}, [g]); return p


def hot_pools():
    p = Plan("hotpools", "18. Hot pools of Hammath", "three stone-edged pools in the open and a plain hall, 15.6 x 10.6 m", (-.6, -9.2, 16.6, 11.6)); p.cut = 1.6
    g = ground(p)
    A, B, C, D = (.4, .4), (15.4, .4), (15.4, 10.4), (.4, 10.4)
    wall(p, A, B, .6, 3.6, [(2.2, 3.4), (11.2, 12.4)]); wall(p, B, C, .6, 3.6); wall(p, C, D, .6, 3.6); wall(p, D, A, .6, 3.6)
    wall(p, (10.6, .4), (10.6, 10.4), .5, 3.6, [(1.3, 2.3), (7.2, 8.2)], (False, False))
    p.poly([(2.4, 3.2), (8.6, 3.2), (8.6, 8.4), (2.4, 8.4)], 0, .25, "stone", False); p.poly([(3.0, 3.8), (8.0, 3.8), (8.0, 7.8), (3.0, 7.8)], -1.2, .26, "water", False)
    steps(p, 3.0, 4.6, 4.2, 7.0, 4, 0, -.9, "x"); p.label("COVERED POOL\n5 x 4 m, 1.2 m deep", 6.1, 5.8, 8); posts(p, [(2.0, 2.8), (9.0, 2.8), (2.0, 8.8), (9.0, 8.8)], 3.5, .15)
    p.rect(.95, 5.8, .5, 7.2, 0, .45, "bench"); p.rect(5.4, 9.85, 7.8, .5, 0, .45, "bench"); p.label("benches", 5.4, 9.3, 6.5)
    p.rect(14.85, 5.4, .5, 8.4, 0, .45, "bench"); p.rect(12.6, 6.0, 1.7, .6, 0, .42, "cloth", 0); p.rect(12.6, 8.3, 1.7, .6, 0, .42, "cloth", 0); p.label("RESTING ROOM", 12.6, 4.2, 7.5)
    for cx, cy, w, d in ((3.4, -4.6, 4.2, 3.2), (9.2, -5.0, 3.6, 3.6), (14.0, -4.4, 2.6, 2.6)):
        p.rect(cx, cy, w, d, 0, .3, "stone", 2); p.rect(cx, cy, w - .9, d - .9, -.6, .31, "water", 2, False)
    p.strip([(5.5, -4.8), (7.4, -4.9)], [.4, .4], 0, .12, "low", False); p.strip([(11.0, -4.8), (12.7, -4.5)], [.4, .4], 0, .12, "low", False)
    p.label("hottest", 3.4, -4.6, 7); p.label("warm", 9.2, -5.0, 7); p.label("coolest,\nfor the sick", 14.0, -4.4, 6.5); p.rect(6.2, -8.2, 3.0, .5, 0, .42, "bench", 1); p.rect(12.4, -8.1, 2.2, .5, 0, .42, "bench", -2)
    p.walk = ((8, -8.8), {"hot pool": (3.4, -6.7), "warm pool": (9.2, -7.3), "cool pool": (14, -6.3), "hall": (5.4, 1.6), "covered pool": (5.6, 3.1), "resting room": (12.8, 2), "through the wall": (9.6, 7.9)}, [g]); return p


def farm_dam():
    p = Plan("dam", "19. Farm dam", "a bank of earth faced with stone, 15 m long and 2 m high, with a wooden gate. It can be broken", (0, 0, 19, 13))
    p.poly([(0, 7.6), (19, 7.4), (19, 13), (0, 13)], -.4, .9, "water", False); g = base(p, [(0, 0), (19, 0), (19, 7.4), (0, 7.6)])
    for i, (a, b) in enumerate(((1.7, .9), (1.25, 1.45), (.85, 2.0))):          # three tiers a player can climb
        p.poly([(.6, 6.0 - a), (8.3, 5.9 - a), (8.3, 5.9 + a), (.6, 6.0 + a)], .0, b * .92, "earth"); p.poly([(10.0, 5.9 - a), (18.4, 6.1 - a), (18.4, 6.1 + a), (10.0, 5.9 + a)], 0, b * .92, "earth")
    for x in (8.5, 9.8): p.rect(x, 5.9, .5, 3.6, 0, 2.05, "stone", 0)
    p.rect(9.15, 6.6, .8, .12, 0, 1.7, "wood", 0); posts(p, [(8.65, 6.6), (9.65, 6.6)], 2.9, .07); p.rect(9.15, 6.6, 1.3, .12, 2.75, 2.88, "wood", 0)
    p.strip([(9.15, 4.1), (9.2, 2.4), (10.2, 1.0), (10.4, .15)], [.9, .85, .8, .8], -.02, .05, "low", False)
    p.label("pond", 5, 10.4, 10); p.label("gate, lifted by hand", 9.2, 7.6, 7); p.label("channel to the fields", 11.8, 2.1, 7); p.label("weak place", 14.4, 3.7, 7)
    p.walk = ((3, 1), {"gate from below": (9.15, 3.6), "west bank": (4.5, 3.6), "east bank": (14, 3.6)}, [g]); return p


# ------------------------------------------------------- harbor works
# Harbor heights are from the paving; the lake lies 0.95 m lower.

def lakebox(p, y=0.6):
    x0, y0, x1, y1 = p.box
    p.poly([(x0, y0), (x1, y0), (x1, y), (x0, y)], -1.6, -.95, "water", False)


def jetty_wood():
    p = Plan("jetty4", "20a. Wooden jetty", "planks on posts, 2.2 m wide and 16 m long. Bethsaida", (0, -17.5, 9, 3)); lakebox(p, .8)
    p.poly([(0, .8), (9, .8), (9, 3), (0, 3)], -1.4, -.1, "earth", False)
    p.poly([(3.4, 1.6), (5.6, 1.6), (5.65, -7.5), (5.5, -16), (3.3, -16), (3.45, -7.5)], -.12, 0, "wood", False)
    for i in range(8):
        y = .6 - 2.3 * i; posts(p, [(3.3, y), (5.7, y)], .55 if i % 3 == 2 else .02, .1)
    p.label("planks", 4.5, -5, 7.5, 90); p.label("taller posts\nfor ropes", 7.2, -4.0, 6.5)
    p.walk = ((4.5, 2.6), {"middle": (4.5, -7), "end": (4.4, -15.3)}, [[(0, .8), (9, .8), (9, 3), (0, 3)], p.shapes[2]["pts"]]); return p


def jetty_city():
    p = Plan("jetty5", "20b. City jetty", "dressed blocks laid end-on, straight, 3 x 18 m. Tiberias, two of them", (0, -19.5, 10, 3)); lakebox(p, .8)
    p.poly([(0, .8), (10, .8), (10, 3), (0, 3)], -1.4, 0, "pave", False); p.poly([(3.5, .8), (6.5, .8), (6.5, -18), (3.5, -18)], -1.6, 0, "stone", False)
    for y in (-3, -8, -13): p.ring(6.2, y, .2, 0, .5, "block", n=8); p.ring(3.8, y - 2.4, .2, 0, .5, "block", n=8)
    for i in range(4): p.rect(6.65 + .3 * i, -10.6, .3, 1.8, -1.6, -.24 * (i + 1), "low", 0, False)
    p.label("steps to boats", 8.6, -9.2, 6.5); p.label("mooring stones", 8.0, -4.2, 6.5)
    p.walk = ((5, 2.4), {"middle": (5, -8), "end": (5, -17.2), "steps": (6.2, -10.6)}, [[(0, .8), (10, .8), (10, 3), (0, 3)], p.shapes[2]["pts"]]); return p


def jetty_hippos():
    p = Plan("jetty6", "20c. Harbor jetty of Hippos", "squared basalt with an elbow at the end, 3.2 m wide, 20 m long", (0, -21.5, 14, 3)); lakebox(p, .8)
    p.poly([(0, .8), (14, .8), (14, 3), (0, 3)], -1.4, 0, "pave", False); p.poly([(3, .8), (6.2, .8), (6.2, -16.2), (12.4, -16.2), (12.4, -19.4), (3, -19.4)], -1.6, 0, "stone", False)
    for x, y in ((5.9, -4), (5.9, -9.5), (3.3, -7), (3.3, -14), (9, -16.5), (12, -17.6)): p.ring(x, y, .2, 0, .5, "block", n=8)
    p.label("sheltered\nberth", 9.2, -11, 8); p.walk = ((4.6, 2.4), {"middle": (4.6, -9), "elbow": (4.6, -18), "end": (11.4, -17.9)}, [[(0, .8), (14, .8), (14, 3), (0, 3)], p.shapes[2]["pts"]]); return p


def quay(key, title, sub, extra, L=15.0):
    """Pieces of one quay, 15 m each, that join end to end."""
    p = Plan(key, title, sub, (0, -4, L, 8)); lakebox(p, 0)
    p.poly([(0, 0), (L, 0), (L, 8), (0, 8)], -1.6, 0, "pave", False); p.rect(L / 2, .3, L, .6, 0, .02, "stone", 0, False)
    extra(p); return p


def quay_plain():
    def e(p):
        for x in (2.5, 7.5, 12.5): p.rect(x, -.1, .35, .62, -.45, -.1, "block", 0)
        p.label("pierced mooring stones in the face", 7.5, -1.2, 7); p.label("PAVED EDGE, 8 m deep", 7.5, 4, 9)
        p.walk = ((1, 6), {"edge": (7.5, 1), "far end": (14, 6)}, [p.shapes[1]["pts"]])
    return quay("quay1", "21a. Quay of Magdala, plain piece", "15 m long; ten pieces make the 150 m quay", e)


def quay_steps():
    def e(p):
        for i in range(4): p.rect(7.5, -.18 - .36 * i, 4.2, .36, -1.6, -.24 * (i + 1), "low", 0, False)
        for x in (2, 13): p.ring(x, .55, .2, 0, .5, "block", n=8)
        p.label("steps down to the water", 7.5, -2.2, 7); p.walk = ((1, 6), {"steps": (7.5, .5), "far end": (14, 6)}, [p.shapes[1]["pts"]])
    return quay("quay2", "21b. Quay piece with steps", "a flight 4 m wide", e)


def quay_slip():
    def e(p):
        p.poly([(5, 0), (10, 0), (10, 4.6), (5, 4.6)], .02, .03, "earth", False); p.poly([(5, -4), (10, -4), (10, 0), (5, 0)], -1.6, -.9, "earth", False)
        for x in (4.4, 10.6): p.ring(x, .6, .2, 0, .5, "block", n=8)
        p.label("slipway:\ncobbles sloping into the lake", 7.5, 1.8, 7); p.walk = ((1, 6), {"beside the slip": (4.0, 1.4), "far end": (14, 6)}, [p.shapes[1]["pts"]])
    return quay("quay3", "21c. Quay piece with a slipway", "for hauling boats out, 5 m wide", e)


def breakwater(key, title, sub, line, w, seed, bx):
    p = Plan(key, title, sub, bx); lakebox(p, bx[3]); r = random.Random(seed)
    from shapely.geometry import LineString
    L = LineString(line); n = int(L.length / 1.5)
    p.strip(line, [w] * (len(line) - 1) + [w * .99], -2.2, -.65, "stone", False)
    for i in range(n + 1):
        a, b = L.interpolate(i / n, True), L.interpolate(min(1, i / n + .01), True); d = math.hypot(b.x - a.x, b.y - a.y) or 1; u = (-(b.y - a.y) / d, (b.x - a.x) / d)
        for k in (-1, 0, 1):
            if r.random() < .82:
                s = r.uniform(.45, .8); o = k * w * .32 + r.uniform(-.25, .25); p.ring(a.x + u[0] * o + r.uniform(-.3, .3), a.y + u[1] * o, s, -1.6, r.uniform(-.5, -.1) + (.2 if k == 0 else 0), "rock", True, 9, .16, r.randrange(999))
    p.walk = None; return p


def breakwater_magdala():
    p = breakwater("mole1", "22a. Breakwater of Magdala", "loose boulders in a curve, 40 m long", [(2, 0), (9, -6), (18, -10), (28, -11), (37, -8.5)], 3.6, 3, (0, -15, 40, 2)); p.label("boats lie\non this side", 21, -4, 8); return p


def breakwater_hippos():
    p = breakwater("mole2", "22b. Breakwater of Hippos", "straighter, with a hooked end, 45 m long", [(2, 0), (4, -14), (7, -28), (13, -36), (20, -37.5)], 4.2, 8, (0, -41, 23, 2)); p.label("harbor side", 15, -17, 8); return p


# -------------------------------------------------------------- fishing

def netyard_town():
    p = Plan("nets1", "23a. Net yard", "six racks and a dye vat behind a low wall. Capernaum", (0, 0, 14, 11)); g = ground(p, .1)
    wall(p, (.5, 10.4), (13.4, 10.2), .5, 1.0); wall(p, (.5, 10.4), (.6, 3.8), .5, .9, (), (False, True))
    for i, (x, y, t) in enumerate(((3.6, 2.2, 3), (3.8, 4.7, -2), (3.7, 7.3, 2), (8.3, 2.0, -3), (8.5, 4.6, 4), (8.4, 7.2, 0))): rack(p, x, y, 3.6, t, 1.6); p.rect(x, y, 3.2, .05, .45, 1.5, "cloth", t)
    p.ring(12.0, 7.8, .62, 0, .8, "stone", n=18, wob=.02); p.ring(12.0, 7.8, .45, .3, .81, "hole", False, 18); p.rect(12.3, 5.6, 1.1, .7, 0, .6, "wood", 80); p.rect(12.1, 2.6, .5, 2.2, 0, .42, "bench", 3)
    p.label("dye vat", 12.0, 9.0, 7); p.label("nets drying on poles", 6, 9.0, 8); p.label("menders' bench", 12.9, 2.6, 6.5, 90); p.label("wood", 12.3, 5.6, 6.5)
    p.walk = ((11, .8), {"between the racks": (6.1, 3.4), "last rack": (3.6, 6.0), "dye vat": (11.2, 6.9), "bench": (11.4, 2.6), "back": (6, 8.6)}, [g]); return p


def netyard_beach():
    p = Plan("nets2", "23b. Net yard on the beach", "bent racks round a shade roof, a wooden dye tub. Bethsaida", (0, 0, 14, 11)); g = ground(p, .1)
    for x, y, t in ((2.6, 2.4, 78), (2.3, 6.8, 95), (5.8, 9.3, 4), (10.0, 9.2, -8), (12.0, 5.6, 82), (11.0, 1.8, 12)): rack(p, x, y, 3.2, t, 1.45); p.rect(x, y, 2.8, .05, .5, 1.36, "cloth", t)
    posts(p, [(5.0, 3.6), (8.4, 3.5), (8.5, 6.4), (5.1, 6.5)], 2.1); p.poly([(4.7, 3.2), (8.8, 3.1), (8.9, 6.8), (4.8, 6.9)], 2.1, 2.18, "reed", False); p.rect(6.7, 5.9, 2.2, .4, 0, .4, "wood", 0)
    p.ring(9.9, 6.6, .5, 0, .7, "wood", n=16); p.ring(9.9, 6.6, .42, .3, .71, "hole", False, 16); p.label("dye tub", 9.9, 7.5, 6.5); p.label("shade", 6.7, 4.6, 8)
    p.walk = ((7, .8), {"shade": (6.7, 4.6), "tub": (9.5, 5.6), "west racks": (3.5, 4.6), "north racks": (7.9, 8.2)}, [g]); return p


def beach_racks():
    p = Plan("nets3", "23c. Beach racks", "three to scatter on every fishing beach", (0, 0, 12, 5)); g = ground(p, .1)
    rack(p, 2.2, 2.6, 3.0, 5, 1.5); p.rect(2.2, 2.6, 2.6, .05, .5, 1.4, "cloth", 5); rack(p, 6.2, 1.7, 2.4, -4, 1.3); rack(p, 6.2, 3.3, 2.4, 3, 1.3); p.poly([(5.1, 1.75), (7.3, 1.6), (7.35, 3.4), (5.05, 3.25)], 1.28, 1.32, "cloth", False)
    posts(p, [(9.6, 2.5), (11.3, 2.6), (10.4, 1.2)], 1.4, .05); p.poly([(9.6, 2.5), (11.3, 2.6), (10.4, 1.2)], 1.32, 1.4, "cloth", False)
    p.label("pole", 2.2, 1.4, 7); p.label("net spread flat", 6.2, 4.3, 7); p.label("three posts", 10.4, 3.5, 7)
    p.walk = ((4.2, .7), {"pole": (2.2, 1.6), "flat": (4.4, 2.5), "three posts": (9.2, 1.4)}, [g]); return p


def fishyard():
    p = Plan("fishyard", "24. Fish-drying yard", "five long racks and a lean-to where two men sleep. Bethsaida landing", (0, 0, 17, 13)); g = ground(p, .1); p.cut = 1.7
    for i in range(5):
        y = 1.7 + 1.75 * i
        for k in range(4): posts(p, [(2 + 3.6 * k, y - .4), (2 + 3.6 * k, y + .4)], 1.2, .045)
        p.rect(7.4, y, 11.2, .9, 1.12, 1.2, "reed", .3 * (i - 2))
    wall(p, (3.0, 12.3), (12.6, 12.4), .55, 1.9); wall(p, (3.0, 12.3), (3.1, 10.0), .55, 1.9, (), (False, True))
    posts(p, [(6.2, 10.1), (9.4, 10.1), (12.4, 10.2)], 2.2); p.poly([(2.6, 9.7), (12.9, 9.8), (12.9, 12.7), (2.7, 12.6)], 2.2, 2.3, "reed", False)
    p.rect(5.0, 11.5, 1.75, .66, 0, .1, "cloth", 2); p.rect(7.4, 11.6, 1.75, .66, 0, .1, "cloth", -3); jars(p, [(9.6, 11.8), (10.2, 11.8), (10.8, 11.8)], .24); p.rect(12.0, 11.6, .7, .9, 0, .6, "goods", 0)
    p.rect(15.4, 4.5, 1.0, 2.2, 0, .75, "wood", 90); p.label("gutting table", 15.4, 3.2, 6.5); p.rect(15.4, 7.6, 1.6, .7, 0, .5, "trough", 88); p.label("brine trough", 15.4, 9.0, 6.5); p.label("LEAN-TO", 8, 10.6, 8); p.label("split fish on reed racks", 7.4, 5.2, 7.5)
    p.walk = ((15.4, .9), {"between racks": (7.4, 2.6), "last row": (7.4, 9.5), "lean-to": (6.2, 10.7), "table": (14.4, 5.8), "trough": (14.6, 7.6)}, [g]); return p


def saltworks():
    p = Plan("saltworks", "25a. Salt works yard", "nine stone vats, brine pans and racks. Magdala, the south end", (0, 0, 22, 19)); g = ground(p, .1)
    A, B, C, D = (.5, .5), (21.5, .6), (21.4, 18.4), (.6, 18.5); wall(p, A, B, .5, 1.5, [(9.2, 11.4)]); wall(p, B, C, .5, 1.5); wall(p, C, D, .5, 1.5, [(15.5, 17.5)]); wall(p, D, A, .5, 1.5)
    for i in range(3):
        for j in range(3): x, y = 2.7 + 3.4 * i + .06 * j, 9.1 + 3.4 * j; p.rect(x, y, 2.4, 2.4, 0, .4, "stone", (i - j) * .8); p.rect(x, y, 1.75, 1.75, -1.0, .41, "water" if (i + j) % 3 else "hole", (i - j) * .8, False)
    p.strip([(1.1, 7.6), (6, 7.45), (10.8, 7.5)], [.35] * 3, 0, .06, "low", False); p.label("vats 2 x 2 m: fish and salt in layers", 6.0, 7.0, 7.5)
    for x, y in ((13.6, 3.2), (17.6, 3.1), (13.7, 6.4), (17.7, 6.3)): p.rect(x, y, 3.2, 2.4, 0, .22, "low", 1); p.rect(x, y, 2.8, 2.0, .05, .23, "white", 1, False)
    p.label("brine pans", 15.6, 4.8, 7.5); [rack(p, 16.6, 10.2 + 1.9 * i, 6.0, 1, 1.4) for i in range(4)]; p.label("drying racks", 16.6, 17.0, 7.5)
    p.ring(3.2, 3.3, .95, 0, .7, "white", n=18, wob=.06); p.ring(5.6, 3.0, .7, 0, .5, "white", n=16, wob=.07, seed=5); p.label("salt", 4.4, 4.7, 7.5)
    p.walk = ((10.8, -.0 + 1.6), {"between the vats": (4.45, 10.8), "far vats": (7.9, 14.2), "pans": (15.6, 4.7), "racks": (12.6, 11.2), "salt": (4.6, 2.0), "back gate": (4.9, 17.6)}, [g]); return p


def saltshed(key, title, sub, inner):
    p = Plan(key, title, sub, (-.5, -1.4, 15.7, 7)); p.cut = 1.5; g = ground(p)
    wall(p, (.4, .4), (14.8, .3), .6, 2.8, [(1.6, 3.0), (10.6, 12.0)]); wall(p, (14.8, .3), (14.9, 6.0), .6, 2.8); wall(p, (14.9, 6.0), (.3, 6.2), .6, 2.8); wall(p, (.3, 6.2), (.4, .4), .6, 2.8)
    posts(p, [(4.0, 3.2), (7.6, 3.2), (11.2, 3.15)], 2.7, .12); inner(p)
    p.walk = ((2.7, -.8), {"inside": (2.7, 2), "middle": (7.4, 2.0), "far door": (11.7, 1.6), "far end": (13.4, 3.2)}, [g]); return p


def shed_jars():
    def e(p):
        jars(p, [(1.2 + .62 * i, 5.4) for i in range(20)] + [(1.5 + .62 * i, 4.8) for i in range(14)], .25); p.rect(13.9, 3.0, .8, 2.0, 0, .75, "wood"); p.label("JARS OF SALT FISH", 7.3, 3.8, 8)
    return saltshed("shed1", "25b. Salt shed, jars", "15 x 6 m, the finished fish in jars", e)


def shed_salt():
    def e(p):
        wall(p, (8.8, .6), (8.8, 2.0), .35, 1.1, (), (False, True)); wall(p, (8.8, 4.0), (8.8, 5.8), .35, 1.1, (), (True, False)); p.ring(4.6, 4.7, 1.1, 0, .9, "white", n=20, wob=.05); p.ring(2.2, 4.6, .9, 0, .7, "white", n=18, wob=.06, seed=4)
        for i in range(5): p.rect(10.2 + .85 * i, 5.3, .7, .45, 0, .5, "cloth", 5 * i - 8)
        p.label("SALT", 3.4, 2.6, 8); p.label("sacks", 12, 4.6, 7)
    return saltshed("shed2", "25c. Salt shed, salt", "loose salt and sacks", e)


def shed_work():
    def e(p):
        for x in (3.2, 7.5, 12.6): p.rect(x, 4.6, 2.6, .9, 0, .8, "wood", 1)
        p.rect(9.9, 5.3, 1.0, .8, 0, .5, "goods", 4); p.rect(5.4, 5.45, 1.2, .55, 0, .5, "trough", 0); p.label("CUTTING TABLES", 7.4, 2.7, 8)
    return saltshed("shed3", "25d. Salt shed, workroom", "tables for gutting and packing", e)


def fishtank():
    p = Plan("fishtank", "26. Fish tank", "a plastered pool of 5 x 3 m fed by a channel. The east shore", (0, 0, 11, 9)); g = ground(p, .1)
    p.rect(5.2, 4.8, 6.0, 4.0, 0, .35, "stone", 2); p.rect(5.2, 4.8, 5.0, 3.0, -1.1, .36, "water", 2, False); p.strip([(10.9, 6.6), (9.6, 6.2), (8.1, 5.8)], [.5] * 3, 0, .14, "low", False); p.strip([(2.4, 3.6), (1.2, 2.2), (.2, 1.6)], [.45] * 3, 0, .1, "low", False)
    p.label("live fish", 5.2, 4.8, 8); p.label("fresh water in", 9.6, 7.1, 6.5); p.label("out to the lake,\npast a grate", 2.3, 1.6, 6.5); p.rect(9.4, 3.0, .5, 1.8, 0, .42, "bench", 4)
    p.walk = ((9, 1), {"edge": (5.4, 2.3), "far edge": (5, 7.4), "bench": (8.7, 3)}, [g]); return p


def watchtower():
    p = Plan("harbortower", "27. Harbor watchtower", "squared basalt, 6 x 6 m and 10.5 m high, stairs inside. Magdala", (-1, -2.4, 7.4, 7.4)); p.cut = 1.6; g = ground(p)
    A, B, C, D = (.45, .45), (5.75, .45), (5.75, 5.75), (.45, 5.75); wall(p, A, B, .9, 10.5, [(2.2, 3.2)]); wall(p, B, C, .9, 10.5); wall(p, C, D, .9, 10.5); wall(p, D, A, .9, 10.5)
    p.fixtures.append(("towerstair", dict(x0=.9, y0=.9, x1=5.3, y1=5.3, w=.95, z=(3.4, 6.8, 10.2)))); steps(p, 4.35, 1.4, 5.3, 4.35, 9, 0, 2.2); p.rect(4.82, 4.82, .95, .95, 0, 2.2, "low"); steps(p, 4.35, 4.35, 3.0, 5.3, 5, 2.2, 3.4, "x")
    p.label("stair climbs\nround the walls", 3.0, 3.2, 7); p.label("door 1 m", 3.15, -.7, 7); p.rect(1.2, 2.2, .5, 1.8, 0, .42, "bench")
    p.walk = ((3.1, -1.8), {"inside": (3.1, 2.2), "bench": (1.9, 2.4)}, [g]); return p


def netstore():
    p = Plan("netstore", "28. Net and rope store", "one crowded room, 5.6 x 6.6 m outside. Bethsaida landing", (-.8, -1.6, 6.6, 7.4)); p.cut = 1.5; g = ground(p)
    wall(p, (.4, .5), (5.3, .3), .55, 2.7, [(3.2, 4.15)]); wall(p, (5.3, .3), (5.5, 6.1), .55, 2.7); wall(p, (5.5, 6.1), (.3, 6.3), .55, 2.7); wall(p, (.3, 6.3), (.4, .5), .55, 2.7)
    p.rect(.95, 3.6, .6, 3.4, 0, 1.6, "wood", 0); p.rect(3.3, 5.6, 2.6, .6, 0, 1.6, "wood", -2); p.rect(4.9, 3.0, .6, 1.5, 0, .6, "goods", 2); p.rect(2.9, 3.6, 1.1, .7, 0, .7, "wood", 8); p.ring(4.6, 4.8, .3, 0, .4, "goods", n=14)
    p.label("nets", .95, 3.6, 6.5, 90); p.label("ropes, corks, weights", 3.3, 5.6, 6); p.label("table", 2.9, 3.6, 6.5); p.label("floats", 4.9, 3.0, 6.5, 90)
    p.walk = ((4, -1), {"door": (3.9, .9), "nets": (1.7, 2.6), "back": (2.8, 4.75)}, [g]); return p


def cove():
    p = Plan("cove", "29. Smugglers' cove", "a dry cave 6 m deep above a pebble beach. Below Hippos", (0, -5, 14, 11)); p.cut = 2.0
    g = base(p, [(0, -5), (14, -5), (14, 11), (0, 11)]); p.poly([(0, -5), (14, -5), (14, -3.6), (8, -3.1), (0, -3.9)], -.6, .02, "water", False)
    g4.carve(p, [(.2, 2.6), (2.6, 1.6), (5.0, 1.9), (8.6, 1.7), (11.6, 2.4), (13.8, 1.5), (13.8, 10.8), (.2, 10.8)], [[(5.6, 1.0), (7.6, 1.0), (7.9, 3.6), (9.7, 4.6), (10.1, 6.6), (8.6, 7.9), (5.6, 8.1), (4.0, 6.8), (4.2, 4.8), (5.4, 3.6)]], 4.6)
    jars(p, [(5.0, 6.6), (5.5, 7.2), (6.1, 7.4)], .24); p.rect(8.9, 6.6, .8, .55, 0, .5, "wood", 40); p.rect(8.9, 5.4, .7, .5, 0, .45, "cloth", 15); p.ring(7.0, 5.4, .3, 0, .08, "ash", False)
    p.rect(2.2, -1.2, 1.6, 1.3, 0, 1.2, "rock", 20); p.rect(11.6, -.6, 1.4, 1.2, 0, .9, "rock", -15); p.rect(4.2, .4, 1.1, .9, 0, 1.4, "rock", 8); p.label("rocks hide the mouth", 3.0, .9, 6.5); p.label("cave", 7.0, 6.4, 9); p.label("pebble beach", 8, -1.8, 8)
    p.walk = ((7, -2.4), {"mouth": (6.8, 1.4), "cave": (7, 4.6), "goods": (6.6, 6.7), "chest": (8.2, 6.0)}, [g]); return p


ALL = [cistern_village, cistern_house, spring_tabgha, spring_plain, hot_pools, farm_dam, jetty_wood, jetty_city, jetty_hippos, quay_plain, quay_steps, quay_slip, breakwater_magdala, breakwater_hippos,
       netyard_town, netyard_beach, beach_racks, fishyard, saltworks, shed_jars, shed_salt, shed_work, fishtank, watchtower, netstore, cove]
