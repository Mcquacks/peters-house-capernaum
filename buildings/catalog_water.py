"""Group 5 of the plans: water, harbor works and fishing."""

import math

import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .build import Warp
from .catalog import CATALOG, DEFAULT, fish_on, k_block, k_dry, k_firewood, k_lid, k_ringstone, k_skip, k_wall
from .catalog_farm import LIME, PAINTED, tall
from .catalog_kit import KIT, WATER, boards, cave, cords, crags, inner, k_boulder, k_channel, k_rim, k_rocks, k_sacks, k_tub, k_vat, k_woodw, paving_body, pierced, pile, rock_of, water
from .catalog_town import k_shelf
from .masonry import polys, prism


def put(b, *what):
    """Things set about: (x, y, name[, turn[, size[, height]]])."""
    for x, y, n, *k in what:
        t, s, z = (*k, *(0, 1, 0)[len(k):])
        b.prop(n, x, y, z, t, s, solid=False if n in ("ladle", "tether", "sandals", "rope_coil", "net_heap_b", "oar") else None)


def f_cistern(b, at, r, deep, mouth, dry=False, steps=False):
    pass                                                                   # the shaft and its water come with the mouth stone


# ------------------------------------------------------------ 16. cisterns

def cistern1_more(b):
    put(b, (3.0, 3.6, "jar_a"), (2.6, 3.9, "jar_c"))


CATALOG["cistern1"] = dict(default=KIT, more=cistern1_more, what=[(4.5, 4.8, "ringstone@stone", dict(hole=0.36, foot=0.2)), (6.0, 6.0, "lid@block", dict(over=(4.5, 4.8, 0.5)))],
                           views=[((9.6, 0.4, 2.0), (4.6, 5.2, 0.2), 26), ((2.6, 2.6, 1.65), (5.2, 5.6, 0.2), 24)])
CATALOG["cistern2"] = dict(default=KIT, what=[(4.5, 4.8, "ringstone@block", dict(hole=0.36)), (5.75, 4.3, "block")], more=lambda b: put(b, (6.4, 6.6, "carry_basket"),),
                           views=[((8.6, 0.6, 1.9), (4.6, 5.0, 0.1), 26), ((3.0, 3.2, 1.6), (4.7, 5.0, 0.1), 26)])


# ------------------------------------------------------------- 17. springs

def reeds_at(b, *spots):
    """Tufts of living reed by the water."""
    r = b.rng
    for x, y, n, h in spots:
        for _ in range(n):
            a, q = r.uniform(0, 6.3), 0.28 * math.sqrt(r.random())
            p = np.array([x + q * math.cos(a), y + q * math.sin(a), -0.05])
            l = h * r.uniform(0.6, 1.1)
            d = np.array([math.cos(a), math.sin(a), 0]) * l * r.uniform(0.05, 0.28)
            P.bar(b.m["plants"], [p, p + d * 0.35 + [0, 0, l * 0.6], p + d + [0, 0, l]], [0.007, 0.002], r, r.choice(((0.13, 0.2, 0.05), (0.2, 0.25, 0.08), (0.33, 0.3, 0.13))), "leaf", 4)


CATALOG["spring1"] = dict(default=KIT, more=lambda b: (reeds_at(b, (7.6, 5.0, 40, 0.8), (8.9, 3.4, 26, 0.6), (3.0, 5.4, 20, 0.6)), put(b, (6.7, 2.4, "jar_a"), (4.2, 1.2, "jar_b"))),
                          views=[((9.0, -2.4, 2.2), (5, 4.8, 0.5), 26), ((3.0, 1.8, 1.65), (6, 5.2, 0.5), 22)])
CATALOG["spring2"] = dict(default=KIT, more=lambda b: (reeds_at(b, (6.9, 6.6, 40, 0.8), (3.1, 6.4, 34, 0.7), (6.1, 1.9, 20, 0.5)), put(b, (3.4, 2.7, "jar_a"),)), masonry=dict(style="dry", name="wall"),
                          what=[(1.6, 5.6, "smallrock"), (1.5, 4.2, "smallrock")], views=[((9.4, -1.6, 2.2), (5, 5, 0.4), 26), ((2.2, 2.6, 1.65), (5.6, 5.4, 0.4), 24)])


# ------------------------------------------------ 18. hot pools of Hammath

def sunk(b, q, deep, level, steps=(), wall="plaster", t=0.14, rgb=WATER, floor=None):
    """A pool cut in the ground and lined with plaster. steps: [(outline, top)], going down into it."""
    m = b.m["fittings"]
    b.holes.append(q.buffer(t * 0.6, join_style="mitre"))
    prism(m, q.buffer(t, join_style="mitre").difference(q), -deep - 0.1, 0.0, wall, (0.5, 0.47, 0.41))
    prism(m, q.buffer(0.02), -deep - 0.1, -deep, floor or wall, (0.48, 0.45, 0.39))
    b.hit(q.buffer(t, join_style="mitre").difference(q), -deep, 0, "pool side")
    b.hit(q, -deep - 0.1, -deep, "pool floor")
    for s, z in steps:
        prism(m, s, -deep, z, wall, (0.52, 0.49, 0.43), ease=0.025)
        b.hit(s, -deep, z, "pool step")
    if level is not None:
        prism(b.m["water"], q.buffer(0.02), level - 0.02, level, "liquid", rgb)


def hot_before(b):
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] == "low" and s["z1"] < 0}
    b.steps_in = [(Polygon(s["pts"]).buffer(0), s["z1"]) for s in b.p.shapes if s["col"] == "low" and s["z1"] < 0]


def k_hallpool(b, s):
    H = box(3.0, 3.8, 8.0, 7.8)
    b.lay([(s.q.difference(H), 0, s.z1)], style="roman", cap=0.5, name="pool edge")
    sunk(b, H, 1.2, -0.12, b.steps_in)


def hot_more(b):
    for x, y in ((2.8, 0.4), (11.8, 0.4)):
        b.door((x, y), head=2.1, beam=0.3)
    for y in (1.8, 7.7):
        b.door((10.6, y), head=2.1, beam=0.3)
    for y in (2.8, 8.8):                                                   # girders on the posts carry the roof over the pool
        P.plank(b.m["wood"], (0.6, y, 3.42), (10.4, y, 3.42), 0.24, 0.26, b.rng, P.WOOD, "timber", ease=0.02)
        b.hit(box(0.6, y - 0.12, 10.4, y + 0.12), 3.3, 3.55, "girder")
    b.roof(3.6, straight=True, spouts=[((5.5, 0.1), (5.5, -0.35)), ((13, 0.1), (13, -0.35)), ((5.5, 10.7), (5.5, 11.1))])
    for x, y, t in ((5.0, 0.4, 0), (8.0, 0.4, 0), (4.0, 10.4, 0), (8.0, 10.4, 0), (0.4, 3.5, 90), (0.4, 7.3, 90), (13.4, 10.4, 0), (15.4, 3.0, 90)):
        b.roman_window(x, y, t, w=0.6, sill=2.1, h=0.9)
    b.coat(box(-2, -2, 18, 13).difference(box(0.5, 0.5, 15.3, 10.3)), tall(LIME, 3.7))
    b.coat(box(0.6, 0.6, 10.45, 10.2), tall(PAINTED, 3.7))
    b.coat(box(10.75, 0.6, 15.2, 10.2), tall(PAINTED, 3.7))
    put(b, (0.95, 4.0, "fold_nat", 90, 1, 0.45), (0.95, 7.0, "blanket_c", 90, 1, 0.45), (1.5, 8.4, "sandals"), (3.6, 9.85, "jug", 0, 1, 0.45), (6.6, 9.85, "bowl_wide", 0, 1, 0.45), (14.2, 9.5, "jar_a"), (11.4, 9.7, "jar_c"),
        (11.2, 4.6, "small_basket"), (6.0, -8.2, "fold_nat", 0, 1, 0.42), (12.4, -8.1, "blanket_a", 0, 1, 0.42), (15.7, -6.2, "staff", 0, 1))


STEAMY = (0.09, 0.13, 0.11)
CATALOG["hotpools"] = dict(default=KIT, before=hot_before, more=hot_more, masonry=dict(style="roman", name="wall"),
                           what=[(5.5, 5.8, "hallpool@stone"), *[(x, y, "rim@stone", dict(rgb=STEAMY, style="roman", cap=0.45)) for x, y in ((3.4, -4.6), (9.2, -5.0), (14.0, -4.4))]],
                           views=[((-3.5, -14.0, 4.6), (7.5, 0, 0.6), 24), ((9.8, 1.1, 1.7), (4.6, 7.6, 0.4), 16, 100), ((11.4, 1.0, 1.7), (13.6, 8.4, 0.7), 16, 80), ((17.6, -8.4, 1.8), (8, -4.2, 0.2), 24)])


# ------------------------------------------------------------- 19. farm dam

def dam_more(b):
    """The bank: earth thrown up between stone cheeks, its foot and face pitched with fieldstones."""
    r = b.rng
    prof = np.array([(-1.78, -0.12), (-1.62, 0.45), (-1.32, 0.9), (-1.05, 1.24), (-0.8, 1.6), (-0.45, 1.83), (0, 1.88), (0.45, 1.83), (0.8, 1.6), (1.05, 1.24), (1.32, 0.9), (1.62, 0.45), (1.78, -0.12)])
    mid = lambda x: 6.0 - (x - 0.6) * 0.1 / 7.7 if x < 9 else 5.9 + (x - 10.0) * 0.2 / 8.4
    for x0, x1 in ((-0.4, 8.27), (10.03, 19.4)):
        X = np.linspace(x0, x1, int((x1 - x0) / 0.22) + 1)
        k = len(prof)
        V = np.array([(x, mid(x) + p[0] * (1 + 0.03 * math.sin(2.1 * x + j)), p[1] + (0.05 * math.sin(1.7 * x + 0.8 * j) - 0.04 if 0 < j < k - 1 else 0)) for x in X for j, p in enumerate(prof)])
        F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(X) - 1) for j in range(k - 1)]
        F += [tuple(range(k)), tuple(range(len(V) - 1, len(V) - k - 1, -1))]      # the two ends
        b.m["fittings"].add(V, F, "field", (0.5,) * 3, True)
        zs = np.arange(0.12, 1.62, 0.3)                                    # rows of pitching, each stone over the joint below
        for side in (-1, 1):
            face = prof[len(prof) // 2:] if side > 0 else prof[len(prof) // 2::-1]
            for n, z in enumerate(zs):
                x = x0 + 0.1 + 0.2 * (n % 2)
                while x < x1 - 0.1:
                    w, h = r.uniform(0.34, 0.56), r.uniform(0.3, 0.37)
                    v = np.interp(-z, -face[:, 1], np.abs(face[:, 0]))
                    if r.random() > 0.04:
                        b.mason.stone(b.m["stone"], (x + w / 2, mid(x) + side * (v - 0.02), z + r.uniform(-0.03, 0.03)), (0, side), (w * 1.02, 0.24, h), "basalt", 7, pool=b.mason.boulders)
                    x += w
        for w, z in ((1.74, 0.83), (1.36, 1.33), (0.95, 1.84)):
            n = 6
            for a, c in zip(np.linspace(x0, x1, n + 1), np.linspace(x0, x1, n + 1)[1:]):
                b.hit(Polygon([(a, mid(a) - w), (c, mid(c) - w), (c, mid(c) + w), (a, mid(a) + w)]), 0, z, "bank")
    q = Polygon(b.p.shapes[0]["pts"])
    pond = q.union(box(0, 6, 19, 8)).difference(box(8.2, 4, 10.1, 6.6))
    prism(b.m["water"], pond, 0.8, 0.86, "liquid", (0.055, 0.075, 0.05))
    reeds_at(b, (1.4, 8.6, 60, 1.6), (2.2, 9.6, 50, 1.7), (17.4, 9.2, 60, 1.6), (16.6, 11.4, 50, 1.8), (6.0, 12.4, 60, 1.7), (12.6, 12.5, 50, 1.6))
    put(b, (7.6, 3.4, "mattock"), (11.6, 3.4, "carry_basket", 0, 1.2))


def k_gatebeam(b, s):
    f = P.frame((s.x, s.y), s.turn)
    P.bar(b.m["wood"], [f(-s.w / 2 - 0.1, 0, s.z1 - 0.06), f(s.w / 2 + 0.1, 0, s.z1 - 0.06)], 0.06, b.rng, P.WOOD, "timber", 9)
    P.bar(b.m["fittings"], [f(0, 0, 1.72), f(0, 0, s.z1 - 0.06)], 0.014, b.rng, (0.4, 0.3, 0.17), "palm_rope", 6)
    P.bar(b.m["fittings"], [f(0.075 * math.cos(a), 0.075 * math.sin(a), 0) + [0, 0, s.z1 - 0.06 + 0.0 * a] for a in np.linspace(0, 6.28, 16)], 0.014, b.rng, (0.4, 0.3, 0.17), "palm_rope", 6)
    b.hit(s.q, s.z0, s.z1, "gate beam")


valley = lambda x, y: np.maximum(0, np.abs(x - 9.5) - 9.0) * np.where(y > 4, 0.42, 0.16) + np.maximum(0, y - 10.3) * 0.36
CATALOG["dam"] = dict(default=dict(KIT, earth=k_skip, stone=k_dry), more=dam_more, what=[(9.15, 6.6, "gatebeam@wood"), (9.15, 6.6, "board@wood")], drystone=dict(style="dry", cap=0.45),
                      land=dict(height=valley, mat="field"), views=[((3.0, -5.0, 2.6), (9.6, 6, 0.9), 24), ((12.6, 1.4, 1.65), (8.6, 6.4, 0.9), 24), ((16.0, 15.0, 5.0), (8, 6, 0.8), 26)])


# ------------------------------------------- 20. jetties, 21. quay pieces

def k_deck(b, s):
    """Planks laid across two long beams."""
    q = s.q
    y0, y1 = q.bounds[1], q.bounds[3]
    boards(b, q, s.z1, along=(1, 0), t=0.055, w=0.21, rgb=P.GREYWOOD, name="deck")
    for x in (3.62, 5.32):
        P.plank(b.m["wood"], (x, y0 + 0.05, s.z1 - 0.13), (x, y1 - 0.05, s.z1 - 0.13), 0.14, 0.15, b.rng, P.GREYWOOD, "timber")


def k_pilepost(b, s):
    if s.n < 8 or s.r > 0.2:
        return k_deck(b, s)
    pile(b, s.x, s.y, -3.2, max(0.03, s.z1), s.r)


def jetty4_more(b):
    for i in range(3, 8):                                                  # cross beams between the pairs of posts
        y = 0.6 - 2.3 * i
        P.bar(b.m["wood"], [(3.1, y, -0.26), (5.9, y, -0.26)], 0.06, b.rng, P.GREYWOOD, "timber", 8)
    put(b, (3.9, -15.2, "net_heap", 0, 1.1), (5.0, -9.8, "fish_basket_a"), (3.9, -4.4, "rope_coil"), (5.1, 1.0, "fish_basket_b"))


beach = lambda x, y: np.where(y > 1.3, -0.1, np.maximum(-2.4, -0.1 - 0.3 * (1.3 - y)))
CATALOG["jetty4"] = dict(default=dict(KIT, wood=k_pilepost, earth=k_skip), more=jetty4_more, land=dict(water=-0.95, height=beach, mat="shore"),
                         views=[((-5, -12, 3.0), (4.5, -6, -0.4), 24), ((4.5, 4.6, 1.5), (4.5, -9, -0.4), 24), ((11, -20, 1.2), (4.5, -8, -0.4), 24)])
cut = dict(style="squared", cap=0.55, foot=0)
wharf = lambda x, y: np.where(y > 2.7, -0.02, np.maximum(-2.4, -0.5 - 0.3 * (2.7 - y)))
quayland = lambda x, y: np.where(y > 7.9, -0.02, np.maximum(-2.6, -0.5 - 0.34 * (7.9 - y)))


def works(b):
    paving_body(b)


CATALOG["jetty5"] = dict(default=dict(KIT, pave=k_dry, stone=k_dry, low=k_dry), drystone=cut, land=dict(water=-0.95, height=wharf, mat="shore"),
                         more=lambda b: (works(b), put(b, (4.0, -16.8, "rope_coil", 0, 1.2), (6.0, -6.0, "jar_a"), (5.9, -6.6, "jar_c"), (4.1, -12.0, "sack_b"), (4.2, -0.4, "carry_basket", 0, 1.2))),
                         views=[((-6, -13, 3.4), (5, -7, -0.4), 24), ((11.5, -14.5, 1.4), (5.5, -8, -0.4), 24), ((5, 4.4, 1.6), (5, -9, -0.4), 24)])
CATALOG["jetty6"] = dict(default=dict(KIT, pave=k_dry, stone=k_dry), drystone=cut, land=dict(water=-0.95, height=wharf, mat="shore"),
                         more=lambda b: (works(b), put(b, (10.6, -18.4, "fish_basket_a"), (10.0, -18.8, "fish_basket_b"), (3.7, -11.0, "net_heap", 0, 1.3), (5.6, -1.0, "jar_a"), (5.5, -1.6, "jar_b"))),
                         views=[((-7, -13, 4.6), (6, -9, -0.4), 24), ((16, -11, 2.0), (6, -14, -0.4), 24), ((4.6, 4.6, 1.6), (5.4, -10, -0.4), 24)])


def quay_goods(b, *what):
    works(b)
    put(b, *what)


def quay1_more(b):
    quay_goods(b, (3.0, 4.6, "jar_a"), (3.5, 4.9, "jar_c"), (3.1, 5.3, "jar_a"), (9.8, 3.6, "net_heap", 0, 1.4), (11.4, 6.6, "sack_b"), (11.9, 6.5, "sack"), (6.0, 1.4, "rope_coil", 0, 1.2))
    for x in (2.5, 7.5, 12.5):
        pierced(b, x, 0, -0.45, -0.1, 0.35, 0.36)


def slip_before(b):
    """The slipway cuts through the paved body."""
    s = next(s for s in b.p.shapes if s["col"] == "pave")
    s["pts"] = [(0, 0), (5, 0), (5, 4.6), (10, 4.6), (10, 0), (15, 0), (15, 8), (0, 8)]


def quay3_more(b):
    quay_goods(b, (11.8, 4.4, "fish_basket_a"), (12.4, 4.0, "fish_basket_b"), (2.4, 4.8, "net_heap", 0, 1.4), (3.4, 2.4, "roller_wedge"))
    q = box(5.02, -4.6, 9.98, 4.62)
    f = lambda V: V + np.column_stack([np.zeros((len(V), 2)), np.minimum(0, (V[:, 1] - 4.6) * 0.21)])
    m = Warp(b.m["stone"], f)
    b.mason.pave(m, q, 0.0, 0.3, "basalt_worn", 0.16, 0.015, 0.012)
    prism(m, q, -1.6, -0.03, "mud_joint", step=0.4)
    for i in range(23):
        a, c = 4.6 - 0.4 * i, 4.2 - 0.4 * i
        b.hit(box(5, c, 10, a), -3.4, (c - 4.4) * 0.21, "slipway")
    for i in range(4):                                                     # greased timbers across it, for the keels
        y = 3.4 - 1.7 * i
        z = (y - 4.6) * 0.21
        P.bar(b.m["wood"], [(5.5, y, z + 0.035), (9.5, y, z + 0.035)], 0.06, b.rng, P.GREYWOOD, "timber", 8)


for k, more, v in (("quay1", quay1_more, [((-5, -9, 3.4), (7, 1.6, -0.4), 24), ((5.6, -3.6, 0.2), (8.4, 0.4, -0.35), 26), ((0.8, 1.2, 1.65), (10, 4, 0.2), 22)]),
                   ("quay2", lambda b: quay_goods(b, (11.4, 4.4, "jar_a"), (11.9, 4.2, "jar_a"), (3.0, 5.0, "sack_b"), (3.6, 5.2, "sack"), (12.6, 1.6, "rope_coil", 0, 1.2)), [((-4, -9, 3.4), (7, 1.0, -0.4), 24), ((11.6, -5, 1.0), (7.4, 0.4, -0.4), 26)]),
                   ("quay3", quay3_more, [((-4, -10, 4.2), (7.4, 1.4, -0.4), 24), ((4.0, 6.6, 1.7), (8.4, -1, -0.6), 24)])):
    CATALOG[k] = dict(default=dict(KIT, pave=k_dry, stone=k_skip, low=k_dry, earth=k_skip), more=more, drystone=cut, land=dict(water=-0.95, height=quayland, mat="shore"), views=v)
CATALOG["quay1"]["default"]["block"] = k_skip
CATALOG["quay3"]["before"] = slip_before


# --------------------------------------------------------- 22. breakwaters

def k_core(b, s):
    prism(b.m["stone"], s.q.buffer(-0.35), -3.0, -0.85, "basalt", (0.2,) * 3, step=0.5)
    r = b.rng
    L = s.q.buffer(-0.3)
    x0, y0, x1, y1 = L.bounds
    n = 0
    while n < s.q.area * 1.6:                                              # smaller stones fill between the great ones
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if not s.q.contains(Point(x, y)):
            continue
        n += 1
        k, a = r.uniform(0.35, 0.75), r.uniform(0, 6.3)
        d = s.q.exterior.distance(Point(x, y))
        b.mason.stone(b.m["stone"], (x, y, -1.15 + min(d, 1.2) * 0.42 + r.uniform(-0.1, 0.1)), (math.cos(a), math.sin(a)), (k * 1.2, k, k * 0.8), "basalt", 25, pool=b.mason.boulders)
    b.hit(s.q.buffer(-0.2), -2.2, -0.75, "breakwater")


for k, v in (("mole1", [((-4, -22, 5), (18, -7, -0.8), 26), ((8, 1.6, 1.2), (24, -10, -0.6), 26)]), ("mole2", [((32, -36, 7), (8, -20, -0.8), 26), ((0, 5, 1.6), (6, -22, -0.6), 26)])):
    CATALOG[k] = dict(default=dict(KIT, rock=k_boulder, stone=k_core), land=dict(water=-0.95, height=lambda x, y: np.maximum(-2.6, -0.4 - 0.4 * np.maximum(0, 2 - y)), mat="shore"), views=v)


# ------------------------------------------- 23. net yards, 24. fish yard

def hang_nets(b):
    """Nets on every other rack of the beach."""
    n = 0
    for s in b.p.shapes:
        q = Polygon(s["pts"])
        R = np.array(q.minimum_rotated_rectangle.exterior.coords)
        a, c = sorted((R[1] - R[0], R[2] - R[1]), key=np.linalg.norm)
        if s["col"] == "wood" and len(R) == 5 and np.linalg.norm(a) < 0.1 and np.linalg.norm(c) > 1.5 and 1 < s["z1"] < 1.8:
            n += 1
            if n % 3 == 0:
                continue
            m, u = np.array(q.centroid.coords[0]), c / 2 * 0.92
            p = lambda k, z, o=0.0: np.array([*(m + u * k + a / np.linalg.norm(a) * o), z])
            cords(b, p(-1, s["z1"] + 0.03), p(1, s["z1"] + 0.03), p(0.95, 0.16, 0.05), p(-0.93, 0.1, 0.04))
            b.hit(LineString([m - u, m + u]).buffer(0.06, cap_style="flat"), 0.1, s["z1"], "net")


CATALOG["nets1"] = dict(default=KIT, what=[(12.0, 7.8, "vat@stone"), (12.3, 5.6, "firewood")], masonry=dict(style="dry", name="wall"),
                        more=lambda b: put(b, (12.9, 3.6, "netting_needle", 0, 1, 0), (12.1, 3.2, "small_basket", 0, 1, 0.42), (10.9, 8.6, "net_heap", 0, 1.4), (1.6, 9.4, "net_heap", 40, 1.3), (10.6, 4.0, "sorting_board"), (13.2, 9.0, "jar_b"), (12.0, 6.9, "stirring_stick", 90)),
                        views=[((16, -3, 3.2), (7, 5, 0.8), 24), ((10.6, 1.0, 1.65), (3.4, 6.4, 0.9), 22), ((10.2, 9.4, 1.7), (12.4, 5.4, 0.5), 22)])
CATALOG["nets2"] = dict(default=KIT, after=hang_nets, what=[(9.9, 6.6, "tub@wood")],
                        more=lambda b: put(b, (6.0, 4.2, "mending_net", 0, 1.2), (7.6, 4.8, "net_heap", 0, 1.3), (5.7, 5.2, "small_basket"), (9.2, 7.5, "net_heap_b", 0, 1.2), (11.0, 7.0, "firewood", 80), (3.8, 1.2, "oar", 20, 1.3)),
                        views=[((15, -4, 3.4), (7, 5, 0.8), 24), ((3.4, 3.6, 1.65), (8, 6.4, 0.7), 22)], land=dict(mat="shore"))
CATALOG["nets3"] = dict(default=KIT, after=hang_nets, what=[(6.2, 2.5, "netflat@cloth"), (10.43, 2.1, "netflat@cloth")], more=lambda b: put(b, (3.4, 1.4, "net_heap", 0, 1.2), (8.2, 3.6, "fish_basket_a"),), land=dict(mat="shore"),
                        views=[((3, -5, 2.4), (6, 2.6, 0.6), 24), ((11.6, -0.6, 1.6), (5.6, 2.6, 0.8), 24)])


def k_fishrack(b, s):
    """Reeds laid over poles, covered with split fish."""
    f = P.frame((s.x, s.y), s.turn)
    for y in (-0.38, 0.38):
        P.bar(b.m["wood"], [f(-s.w / 2, y, 1.12), f(0, y, 1.1), f(s.w / 2, y, 1.12)], 0.028, b.rng, P.WOOD, "wood", 7, 0.008)
    P.reeds(b.m["roof"], s.q, 1.16, b.rng, along=tuple(np.array([-math.sin(math.radians(s.turn)), math.cos(math.radians(s.turn))])), gap=0.045, r=0.009)
    b.hit(s.q, 1.08, 1.2, "fish rack")
    b.lib.c["models"]["market_fish"] = {"as": "fish"}
    n = int(s.w / 0.2)
    for i in range(n):
        for y in (-0.27, 0.0, 0.27):
            if b.rng.random() < 0.22:
                continue
            q = f(-s.w / 2 + 0.12 + (i + 0.1 * b.rng.random()) * (s.w - 0.24) / n, y + b.rng.uniform(-0.03, 0.03))
            b.prop("market_fish", q[0], q[1], 1.185, s.turn + 90 + b.rng.uniform(-14, 14), b.rng.uniform(0.85, 1.1), solid=False, tilt=(90, "X"))


def fishyard_more(b):
    fish_on(b, 15.4, 4.5, 0.75, 1.0, 2.0, 90, 8)
    put(b, (15.35, 4.2, "gutting_knife", 0, 1, 0.75), (14.4, 3.4, "fish_basket_a"), (16.4, 6.2, "fish_basket_b"), (3.9, 11.7, "water_skin"), (8.6, 12.0, "jug"), (13.8, 9.4, "salt_sack"), (14.4, 9.6, "salt_sack", 60), (3.8, 10.8, "carry_basket", 0, 1.2))


CATALOG["fishyard"] = dict(default=dict(KIT, reed=lambda b, s: k_fishrack(b, s) if s.z0 < 1.5 else DEFAULT["reed"](b, s)), more=fishyard_more, masonry=dict(style="dry", name="wall"), land=dict(mat="shore"),
                           what=[(12.0, 11.6, "sacks@goods")], views=[((19, -4.5, 4.2), (8, 6, 0.8), 24), ((13.6, 2.4, 1.65), (7, 5.4, 1.1), 22), ((13.6, 9.2, 1.65), (6, 11.8, 0.6), 22)])


# ------------------------------------------------------ 25. the salt works

def fill_fish(b, H, z):
    """Fish laid down in salt, layer on layer: the top one shows."""
    prism(b.m["fittings"], H.buffer(0.02), 0, z - 0.02, "salt", (0.7, 0.68, 0.62))
    b.lib.c["models"]["market_fish"] = {"as": "fish"}
    c, r = H.centroid, b.rng
    w = math.sqrt(H.area) / 2 - 0.12
    for i in range(7):
        for j in range(5):
            if r.random() < 0.15:
                continue
            b.prop("market_fish", c.x - w + (i + 0.5) * w / 3.5 + r.uniform(-0.03, 0.03), c.y - w + (j + 0.5) * w / 2.5 + r.uniform(-0.04, 0.04), z - 0.015, r.uniform(-20, 20) + 90 * (j % 2), r.uniform(0.95, 1.25), solid=False, tilt=(90, "X"))


def fill_salt(b, H, z):
    prism(b.m["fittings"], H.buffer(0.02), 0, z - 0.05, "salt", (0.8, 0.78, 0.72))
    c, r = H.centroid, b.rng
    x0, y0, x1, y1 = H.bounds
    for _ in range(3):
        P.heap(b.m["fittings"], (r.uniform(x0 + 0.5, x1 - 0.5), r.uniform(y0 + 0.5, y1 - 0.5)), r.uniform(0.25, 0.45), 0.09, "salt", (0.8, 0.78, 0.72), r, 40, (0.01, 0.03), z=z - 0.06)
    if x0 + y0 < 18.5:                                                     # this one still has its brine
        prism(b.m["water"], H, z - 0.05, z - 0.03, "liquid", (0.2, 0.24, 0.23))


def salt_more(b):
    r = b.rng
    b.lib.c["models"]["market_fish"] = {"as": "fish"}
    for i in range(4):                                                     # fish hung by the tail in pairs
        y = 10.2 + 1.9 * i
        for k in range(15):
            if r.random() < 0.2:
                continue
            x = 13.9 + 0.38 * k + r.uniform(-0.05, 0.05)
            z = 1.32 - 0.02
            b.prop("market_fish", x, y + (x - 16.6) * 0.0175, z - 0.17, r.uniform(-20, 20), 1.0, solid=False, tilt=(90, "Y"))
            P.bar(b.m["fittings"], [(x, y + (x - 16.6) * 0.0175, z + 0.05), (x, y + (x - 16.6) * 0.0175, z - 0.05)], 0.004, r, (0.4, 0.3, 0.17), "twine", 4)
    put(b, (4.4, 1.6, "salt_sack"), (4.9, 1.4, "salt_sack", 40), (6.6, 4.2, "salt_scoop", 0, 1.3), (1.6, 4.8, "carry_basket", 0, 1.2), (11.4, 9.2, "fish_basket_a"), (11.6, 9.8, "fish_basket_b"), (11.2, 13.0, "fish_basket_a"), (20.6, 16.2, "jar_a"), (20.6, 15.6, "jar_a"), (20.5, 15.0, "jar_c"), (12.2, 1.6, "winnowing_shovel", 0))


CATALOG["saltworks"] = dict(
    default=KIT, more=salt_more, masonry=dict(style="field", name="wall"),
    what=[*[(2.7 + 3.4 * i + .06 * j, 9.1 + 3.4 * j, "rim@stone", dict(fill=fill_fish) if (i + j) % 3 == 0 else dict(rgb=(0.1, 0.105, 0.09))) for i in range(3) for j in range(3)],
          *[(x, y, "rim@low", dict(fill=fill_salt, down=0.03, cap=0.3)) for x, y in ((13.6, 3.2), (17.6, 3.1), (13.7, 6.4), (17.7, 6.3))], *[(x, y, "skip@white") for x, y in ((13.6, 3.2), (17.6, 3.1), (13.7, 6.4), (17.7, 6.3))]],
    views=[((-5, -8, 9), (11, 9, 0), 24), ((4.4, 7.0, 1.65), (6.4, 13, 0.2), 22), ((11.9, 9.0, 1.7), (17.5, 13, 0.9), 22), ((9.6, 1.6, 1.7), (17, 5, 0.1), 22)])


def shed_more(extra=()):
    def more(b):
        for x in (2.3, 11.3):
            b.door((x, 0.4), head=2.0, leaf=(0, 100) if x < 5 else None)
        for x0, x1 in ((0.6, 14.7),):                                      # the ridge beam on its posts
            P.bar(b.m["wood"], [(x0, 3.2, 2.72), (7.6, 3.18, 2.7), (x1, 3.15, 2.72)], 0.09, b.rng, P.WOOD, "timber", 10)
        b.roof(2.8, spouts=[((4.6, 0.0), (4.6, -0.45)), ((9.0, 0.0), (9.0, -0.45))])
        for x, y, t in ((6.4, 0.38, 0), (4.0, 6.17, 0), (10.0, 6.07, 0), (14.85, 3.2, 90), (0.35, 3.2, 90)):
            b.window(x, y, t, 0.34, 1.7, 0.44)
        put(b, *extra)
    return more


for k, extra, what in (("shed1", ((13.9, 2.6, "jar_lid", 0, 1, 0.75), (13.9, 3.4, "small_basket", 0, 1, 0.75), (5.0, 1.0, "carry_basket", 0, 1.2), (9.6, 0.95, "rope_coil"), (13.8, 5.2, "salt_sack")), []),
                       ("shed2", ((3.4, 3.4, "winnowing_shovel", 30), (6.6, 5.4, "salt_scoop", 0, 1.3), (6.4, 1.0, "carry_basket", 0, 1.2), (13.6, 1.4, "carry_basket", 0, 1.2)), [(10.2 + .85 * i, 5.3, "sacks@cloth") for i in range(5)]),
                       ("shed3", ((3.0, 4.6, "gutting_board", 0, 1, 0.8), (3.8, 4.7, "gutting_knife", 0, 1, 0.8), (7.2, 4.6, "fish_basket_a", 0, 1, 0.8), (12.4, 4.6, "salt_bowl", 0, 1, 0.8), (13.4, 4.5, "bowl_wide", 0, 1, 0.8), (1.2, 5.2, "fish_basket_b"), (14.0, 1.4, "jar_a"), (14.1, 2.0, "jar_a")), [(9.9, 5.3, "sacks@goods")])):
    CATALOG[k] = dict(default=KIT, more=shed_more(extra), what=what, views=[((-3.5, -7, 4.6), (7, 3, 1), 24), ((3.4, 1.4, 1.65), (9.6, 4.8, 0.7), 17, 110), ((13.8, 1.2, 1.65), (5, 4.6, 0.8), 17, 110)])


CATALOG["fishtank"] = dict(default=KIT, more=lambda b: (reeds_at(b, (10.0, 7.2, 40, 0.9), (1.2, 3.0, 30, 0.7)), put(b, (8.7, 1.6, "fish_basket_a"), (8.0, 7.6, "net_heap", 0, 1.1), (9.4, 3.4, "small_basket", 0, 1, 0.42))),
                           what=[(5.2, 4.8, "rim@stone", dict(rgb=(0.05, 0.085, 0.07)))], views=[((12, -2.5, 3), (5.4, 4.6, 0.2), 25), ((2.0, 1.6, 1.65), (6, 5.2, 0.2), 24)])


# ------------------------------------------------- 27. harbor watchtower

def tower_flight(b, a, c, w, z0, z1, n, inward):
    """Treads of thick plank on two beams along a wall, from a to c (their middle line)."""
    a, c = np.array(a, float), np.array(c, float)
    L = np.linalg.norm(c - a)
    u = (c - a) / L
    v = np.array([-u[1], u[0]])
    for s in (-1, 1):
        o = v * s * (w / 2 - 0.07)
        P.plank(b.m["wood"], (*(a + o), z0 - 0.02), (*(c + o), z1 - 0.12), 0.09, 0.2, b.rng, P.WOOD, "timber")
    for i in range(n):
        p, q = a + u * L * i / n, a + u * L * (i + 1.15) / n
        z = z0 + (z1 - z0) * (i + 1) / n
        P.plank(b.m["wood"], (*((p + q) / 2 - v * w / 2), z - 0.025), (*((p + q) / 2 + v * w / 2), z - 0.025), np.linalg.norm(q - p), 0.05, b.rng, P.WOOD, "wood")
        b.hit(Polygon([p - v * w / 2, q - v * w / 2, q + v * w / 2, p + v * w / 2]), z - 0.18, z, "stair")


def handrail(b, a, c, z0, z1):
    """A rail up the open side of a stair, on posts."""
    n = max(2, int(math.dist(a, c) / 0.9) + 1)
    P.bar(b.m["wood"], [(*a, z0 + 0.95), (*c, z1 + 0.95)], 0.028, b.rng, P.WOOD, "wood", 7)
    for t in np.linspace(0, 1, n):
        x, y, z = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, z0 + (z1 - z0) * t
        P.bar(b.m["wood"], [(x, y, z - 0.12), (x, y, z + 0.98)], 0.032, b.rng, P.WOOD, "wood", 8)
    for t, u in zip(np.linspace(0, 1, 9), np.linspace(0, 1, 9)[1:]):
        p, q = [(a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k) for k in (t, u)]
        b.hit(LineString([p, q]).buffer(0.035, cap_style="flat"), z0 + (z1 - z0) * t, z0 + (z1 - z0) * u + 0.95, "rail")


def round_stair(b, at, r, w, top, start=-52, rise=0.22):
    """Stone steps let into the wall of a round tower, up to a wooden floor with a way through."""
    c, n = np.array(at, float), round(top / rise)
    R0, R1 = r - w / 2 + 0.25, r + w / 2 + 0.25
    d = math.degrees(0.33 / ((R0 + R1) / 2))
    P2 = lambda a, k: tuple(c + k * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
    for i in range(n):
        a, z = start + d * i, top * (i + 1) / n
        q = Polygon([P2(a - 1, R0), P2(a - 1, R1 + 0.12), P2(a + d + 1, R1 + 0.12), P2(a + d + 1, R0)])
        prism(b.m["stone"], q, max(0, z - 0.27), z, "basalt_worn", (0.5 * b.rng.uniform(0.9, 1.1),) * 3, ease=0.015)
        b.hit(q, max(0, z - 0.27), z, "step")
    rail = [(*P2(start + d * i, R0 + 0.06), top * (i + 1) / n) for i in range(3, n)]
    for h in (0.5, 0.95):
        P.bar(b.m["wood"], [(x, y, z + h) for x, y, z in rail], 0.028, b.rng, P.WOOD, "wood", 7)
    for i, (x, y, z) in enumerate(rail):
        if i % 4 == 0 or i == len(rail) - 1:
            P.bar(b.m["wood"], [(x, y, z - 0.1), (x, y, z + 1.0)], 0.032, b.rng, P.WOOD, "wood", 7)
        if i:
            b.hit(LineString([rail[i - 1][:2], (x, y)]).buffer(0.03, cap_style="flat"), z, z + 1.0, "rail")
    e = start + d * n
    A = np.linspace(e - 88, e, 14)
    hole = Polygon([P2(a, R0 - 0.02) for a in A] + [P2(a, R1 + 0.3) for a in A[::-1]])
    floor = Point(*c).buffer(R1 + 0.05, 16).difference(hole)
    for t in np.arange(-R1 + 0.3, R1, 0.62):
        g = LineString([c + (-R1 - 0.2, t), c + (R1 + 0.2, t)]).difference(hole.buffer(0.02))
        for k in getattr(g, "geoms", [g]):
            if k.length > 0.4:
                P.bar(b.m["wood"], [(*k.coords[0], top - 0.15), (*k.coords[-1], top - 0.15)], 0.085, b.rng, P.WOOD, "timber", 9)
    for g in polys(floor):
        boards(b, g, top, along=(0, 1), t=0.06, w=0.26, name="floor")
    edge = [P2(a, R0 - 0.06) for a in A[::-1]][1:] + [P2(A[0] - 1, R1)]
    from .catalog_kit import guard
    guard(b, edge, top)


def f_towerstair(b, x0=None, y0=None, x1=None, y1=None, w=0.95, z=(), at=None, r=None):
    """Stairs round the inside of a square tower, storey by storey, and the floors they come up through."""
    if at is not None:
        return round_stair(b, at, r, w, z)
    e, rise = w / 2, z[0]
    room = box(x0, y0, x1, y1)
    k = 2.2 / 3.4
    for i, top in enumerate(z):
        lo = z[i - 1] if i else 0.0
        mid = lo + (top - lo) * k
        even = i % 2 == 0
        if even:
            A, B, C, D = (x1 - e, y0 + 0.5), (x1 - e, y1 - w), (x1 - w, y1 - e), (x0 + 2.1, y1 - e)
            land, hole = box(x1 - w, y1 - w, x1, y1), box(x1 - w, y0 + 0.5, x1, y1).union(box(x0 + 2.1, y1 - w, x1, y1))
        else:
            A, B, C, D = (x0 + e, y1 - 0.5), (x0 + e, y0 + w), (x0 + w, y0 + e), (x1 - 2.1, y0 + e)
            land, hole = box(x0, y0, x0 + w, y0 + w), box(x0, y0, x0 + w, y1 - 0.5).union(box(x0, y0, x1 - 2.1, y0 + w))
        if i:                                                              # the first flight is stone, and on the plan
            tower_flight(b, A, B, w, lo, mid, 9, 1)
            boards(b, land, mid, along=(1, 0), rgb=P.WOOD, name="landing")
            tower_flight(b, C, D, w, mid, top, 5, 1)
            handrail(b, (A[0] + (-e if even else e), A[1] + (0.5 if even else -0.5)), (B[0] + (-e if even else e), B[1]), lo + 0.35, mid)
            handrail(b, (C[0], C[1] + (-e if even else e)), (D[0], D[1] + (-e if even else e)), mid, top)
        else:
            handrail(b, (A[0] - e, A[1] + 1.3), (B[0] - e, B[1]), 0.95, mid)
            handrail(b, (C[0], C[1] - e), (D[0], D[1] - e), mid, top)
        floor = room.difference(hole)
        for g in polys(floor):
            boards(b, g, top, along=(0, 1), t=0.06, w=0.26, name="floor")
        for t in np.arange(y0 + 0.35, y1, 0.72):                           # joists under it, cut back from the stairs
            c = LineString([(x0 - 0.2, t), (x1 + 0.2, t)]).difference(hole.buffer(0.02))
            for g in getattr(c, "geoms", [c]):
                if g.length > 0.5:
                    P.bar(b.m["wood"], [(*g.coords[0], top - 0.15), (*g.coords[-1], top - 0.15)], 0.08, b.rng, P.WOOD, "timber", 9)
        h = hole.exterior.intersection(floor.buffer(0.01))                 # a rail round the opening
        end = Point(D)
        for g in getattr(h, "geoms", [h]):
            C2 = list(g.coords) if g.geom_type == "LineString" else []
            for p, q in zip(C2, C2[1:]):
                if math.dist(p, q) < 0.3 or LineString([p, q]).distance(end) < 0.1:
                    continue
                for zz in (0.5, 0.95):
                    P.bar(b.m["wood"], [(*p, top + zz), (*q, top + zz)], 0.028, b.rng, P.WOOD, "wood", 7)
                for t in np.linspace(0, 1, max(2, int(math.dist(p, q) / 1.2) + 1)):
                    P.bar(b.m["wood"], [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, top - 0.05), (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, top + 1.0)], 0.035, b.rng, P.WOOD, "wood", 8)
                b.hit(LineString([p, q]).buffer(0.04, cap_style="flat"), top, top + 1.0, "rail")


def harbortower_more(b):
    b.door((2.7, 0.45), head=2.1, beam=0.3, leaf=(0, 95))
    for z in (4.6, 8.0):
        for x, y, t in ((3.1, 0.45, 0), (3.1, 5.75, 0), (0.45, 3.1, 90), (5.75, 3.1, 90)):
            b.roman_window(x, y, t, w=0.35, sill=round(z / 0.3) * 0.3, h=0.9)
    ring = box(0, 0, 6.2, 6.2).difference(box(0.9, 0.9, 5.3, 5.3))
    b.walls.append((ring, 10.5, 11.1))
    for i in range(4):                                                     # merlons
        for j in (0, 1, 2):
            c = 0.5 + 2.6 * j
            q = [box(c - 0.45, 0, c + 0.45, 0.45), box(c - 0.45, 5.75, c + 0.45, 6.2), box(0, c - 0.45, 0.45, c + 0.45), box(5.75, c - 0.45, 6.2, c + 0.45)][i]
            b.walls.append((q.intersection(box(0, 0, 6.2, 6.2)), 11.1, 11.7))
    put(b, (1.4, 4.6, "jar_a"), (3.0, 3.0, "stool", 0, 1, 3.4), (1.6, 4.0, "jug", 0, 1, 6.8), (2.6, 2.6, "firewood", 0, 1, 10.2))


CATALOG["harbortower"] = dict(default=KIT, more=harbortower_more, masonry=dict(style="squared", name="wall"), drystone=dict(style="squared", cap=0.4, name="steps"),
                              goals={"first floor": (3.0, 2.6, 3.4), "second floor": (3.2, 3.4, 6.8), "roof": (2.6, 2.6, 10.2)},
                              views=[((-9, -14, 3.0), (3.1, 3, 5.4), 26), ((3.6, 1.3, 1.65), (3.6, 5.0, 1.9), 14, 90), ((3.9, 3.6, 5.05), (1.2, 2.2, 4.6), 14, 90), ((12, -9, 16), (3.1, 3.1, 10.0), 26)])


# ---------------------------------------------- 28. net store, 29. the cove

def netstore_more(b):
    b.door((4.1, 0.4), head=1.9, leaf=(0, 95))
    b.roof(2.7, spouts=[((1.6, 0.1), (1.6, -0.4))])
    b.window(5.42, 4.2, 90, 0.34, 1.6, 0.44)
    put(b, (3.0, 3.6, "netting_needle", 20, 1, 0.7), (2.6, 3.7, "small_basket", 0, 1, 0.7), (4.9, 3.0, "float_string", 0, 1, 0.6), (2.2, 1.2, "oar", 88, 1.4), (4.6, 1.4, "rope_coil", 0, 1.2), (1.1, 1.3, "net_heap", 0, 1.2), (4.9, 5.6, "sinker_a"), (4.7, 5.4, "sinker_b"))
    for i, z in enumerate((0.13, 0.52, 0.93, 1.45)):
        for y in (2.5, 3.6, 4.7):
            b.prop("net_heap_b" if (i + int(y)) % 2 else "rolled_sail", 0.95, y, z, 90, (0.75, 0.6, 0.7) if (i + int(y)) % 2 else 0.5, solid=False)


CATALOG["netstore"] = dict(default=KIT, more=netstore_more, what=[(.95, 3.6, "shelf@wood", dict(load="none")), (3.3, 5.6, "shelf@wood", dict(load="tools"))],
                           views=[((-3, -6, 3.4), (3, 3, 1.1), 24), ((3.3, 1.3, 1.65), (2.4, 4.8, 0.8), 14, 90)])


def cove_before(b):
    rock_of(b)


def cove_more(b):
    from .plans import group5
    outer = [(.2, 2.6), (2.6, 1.6), (5.0, 1.9), (8.6, 1.7), (11.6, 2.4), (13.8, 1.5), (13.8, 10.8), (.2, 10.8)]
    room = [(5.6, 1.0), (7.6, 1.0), (7.9, 3.6), (9.7, 4.6), (10.1, 6.6), (8.6, 7.9), (5.6, 8.1), (4.0, 6.8), (4.2, 4.8), (5.4, 3.6)]
    cave(b, outer, [(room, 2.6)], 4.4, "basalt", inside=0.06, floor="shore")
    for x, y, z, w, d, h in ((5.35, 1.5, 0.35, 0.9, 0.8, 0.9), (5.3, 1.6, 1.25, 0.75, 0.8, 1.0), (5.6, 1.5, 2.25, 1.0, 0.9, 0.8), (7.9, 1.5, 0.45, 0.9, 0.8, 1.1), (7.95, 1.5, 1.5, 0.8, 0.8, 1.2), (7.5, 1.45, 2.4, 1.1, 0.9, 0.7), (6.6, 1.5, 2.62, 1.3, 0.8, 0.6)):
        n = len(b.m["stone"].V)                                            # fallen and hanging rock breaks the line of the mouth
        b.mason.stone(b.m["stone"], (x, y, z), (0.15 * (x - 6.6), -1), (w, d, h), "basalt", 22, pool=b.mason.boulders)
        b.hit(MultiPoint(np.concatenate(b.m["stone"].V[n:])[:, :2]).convex_hull.buffer(-0.08), max(0, z - h * 0.42), z + h * 0.42, "rock")
    crags(b, (0.6, 3.0, 2.6, 2.6), (3.3, 1.9, 2.2, 1.7), (10.4, 2.2, 2.4, 2.3), (13.4, 2.0, 2.4, 3.2), (0.2, 6.6, 2.2, 3.4), (0.5, 10.4, 3.0, 2.4), (13.8, 6.2, 2.2, 2.6), (13.4, 10.4, 3.0, 3.4), (5.0, 11.0, 3.2, 2.8), (9.4, 10.9, 2.6, 2.0), mat="basalt")
    put(b, (5.9, 5.0, "rope_coil", 0, 1.2), (8.0, 7.2, "sack_b"), (4.7, 5.4, "jar_c"), (9.2, 5.9, "small_basket"))


CATALOG["cove"] = dict(default=KIT, before=cove_before, more=cove_more, what=[(8.9, 6.6, "boxw@wood"), (8.9, 5.4, "sacks@cloth")], land=dict(water=-0.35, height=lambda x, y: np.where(y > -1, 0.0, 0.0 + (y + 1) * 0.16), mat="shore"),
                       views=[((3, -9, 2.2), (7, 3, 1.4), 24), ((6.7, 2.4, 1.6), (7.4, 7, 0.6), 15, 90), ((16, -7, 5), (6.8, 4, 1.6), 26)])
