"""Group 6 of the plans: farms, workshops and markets."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .catalog import CATALOG, DEFAULT, k_block, k_dry, k_firewood, k_heap, k_oven, k_pave, k_skip, k_trough
from .catalog_kit import crags, DYES, KIT, WORK, boards, cave, column, house, k_low, k_rim, k_vat, k_woods, mound, niches, pile, put, rock_of, slab_roof, surface, wall_down, water, wobble
from .catalog_town import k_bar, k_shelf
from .masonry import polys, prism

VIEW = lambda *v: dict(views=list(v))
FIELDSTONE = dict(style="dry", name="wall")
ROMAN = dict(style="roman", name="wall")


def item(key, more=None, what=(), views=(), roman=False, **kw):
    d = dict(default=kw.pop("default", WORK), what=list(what), views=list(views), **kw)
    if more:
        d["more"] = more
    if roman:
        d.setdefault("masonry", ROMAN)
    CATALOG[key] = d


# ------------------------------------------------------ 30, 31. winepresses

def press_before(b):
    for i, s in enumerate(b.p.shapes):
        if s["col"] in ("plaster", "hole", "earth") or (s["col"] == "rock" and i < 3):
            b.done.add(i)
    b.rock = Polygon(next(s["pts"] for s in b.p.shapes if s["col"] == "rock"))


def f_winepress(b, floor, vats, dead=False):
    """A treading floor and its vats cut down into a flat outcrop of rock."""
    F = Polygon(floor).buffer(0)
    V = [Polygon(b._rect(*v)) if len(floor) < 12 else Point(v[0], v[1]).buffer(v[2] / 2, 8) for v in vats]
    rock = b.rock.buffer(-0.5).buffer(0.5, quad_segs=4)
    rock = rock.union(unary_union([F, *V]).buffer(0.32)).buffer(0.25).buffer(-0.25)
    chain = [F, *sorted(V, key=lambda q: q.distance(F))]
    cuts = []
    for a, c in zip(chain, chain[1:]):                                     # the runnel from one to the next
        p, q = np.array(a.centroid.coords[0]), np.array(c.centroid.coords[0])
        cuts.append(LineString([p, q]).buffer(0.09, cap_style="flat").difference(a).difference(c))
    w = wobble(rock.area, 0.05)
    E, H = rock.exterior, unary_union([F, *V])

    def z(x, y):
        d, h = E.distance(Point(x, y)), H.distance(Point(x, y))
        return -0.14 + 0.58 * (1 - math.exp(-d / 0.17)) + w(x, y) * min(1, h * 1.2)
    m = b.m["stone"]
    hole = unary_union([F, *V, *cuts])
    surface(m, rock, [hole], z, 0.13, "limestone" if not dead else "basalt", (0.5,) * 3)
    lining = "plaster" if not dead else "limestone"
    f = b.m["fittings"]
    wall_down(f, F, z, 0.2, lining, (0.52, 0.48, 0.4))
    prism(f, F.union(unary_union(cuts)).buffer(0.02).difference(Point(5.2, 5.2).buffer(0.45, 5) if dead else Polygon()), 0.1, 0.2, lining, (0.5, 0.45, 0.37))
    for c in cuts:
        wall_down(f, c, z, 0.15, lining, (0.48, 0.44, 0.36))
    b.hit(rock.buffer(-0.12).difference(hole), 0, 0.42, "rock")
    b.hit(F.difference(Point(5.2, 5.2).buffer(0.47, 5)) if dead else F, 0, 0.2, "treading floor")
    for c in cuts:
        b.hit(c, 0, 0.2, "runnel")
    for v in V:
        b.holes.append(v.buffer(0.05))
        wall_down(f, v, z, -1.05, lining, (0.5, 0.46, 0.38))
        prism(f, v, -1.1, -1.05, lining, (0.45, 0.4, 0.33))
        if dead:
            P.heap(f, v.centroid.coords[0], 0.62, 0.28, "earth", (0.5,) * 3, b.rng, z=-0.1, squash=(1, 1))
            prism(f, v.buffer(-0.01), -1.0, 0.0, "earth")
        else:
            prism(b.m["water"], v.buffer(0.01), 0.0, 0.05, "liquid", (0.07, 0.012, 0.03))
        b.hit(v, -1.05, 0.05, "wine vat")
    if not dead:                                                           # trodden grapes and skins on the floor
        r = b.rng
        x0, y0, x1, y1 = F.buffer(-0.35).bounds
        for _ in range(5):
            P.heap(f, (r.uniform(x0, x1), r.uniform(y0, y1)), r.uniform(0.25, 0.5), 0.035, "produce", (0.09, 0.02, 0.05), r, 120, (0.02, 0.05), bit_mat="stick", z=0.2)


def f_cistern_ruin(b, at, r, deep, mouth):
    pass


def wine_ruin_more(b):
    """The floor has broken through into an old cistern."""
    at, r = (5.2, 5.2), 1.9
    f = b.m["fittings"]
    q = Point(*at).buffer(0.47, 5)
    b.holes.append(q.buffer(0.1))
    prof = [(0.45, 0.02), (0.5, -0.35), (0.95, -0.7), (1.5, -1.1), (r, -1.8), (r * 1.02, -2.6), (r * 0.98, -3.4), (r * 0.9, -3.6), (0, -3.62)]
    P.turned(f, prof[::-1], at, 40, "limestone", (0.42, 0.39, 0.33), b.rng, 0.03)
    ring = Point(*at).buffer(r + 0.4, 8).difference(Point(*at).buffer(r - 0.05, 8))
    b.hit(ring, -3.7, -1.3, "cistern wall")
    b.hit(Point(*at).buffer(r + 0.4, 8).difference(q), -1.3, -0.7, "cistern roof")
    b.hit(Point(*at).buffer(r, 8), -3.8, -3.6, "cistern floor")
    for x, y, z, t, s in ((5.1, 5.3, -3.6, 20, 0.8), (5.6, 4.7, -3.6, 70, 0.6), (4.6, 5.0, -3.58, -20, 0.5)):
        n = len(b.m["stone"].V)
        b.mason.stone(b.m["stone"], (x, y, z + s * 0.22), (math.cos(t), math.sin(t)), (s, s * 0.8, s * 0.5), "limestone", 14, pool=b.mason.boulders)
    a, c = (4.0, 4.6, -3.55), (4.9, 5.05, 0.35)
    P.ladder(b.m["wood"], a, c, 0.4, (-0.45, 0.9), b.rng)
    b.hit(LineString([a[:2], c[:2]]).buffer(0.2), -3.6, 0.2, "ladder")
    weeds(b, (3.6, 7.4, 20), (6.2, 6.8, 24), (5.7, 5.6, 14), (3.1, 5.0, 18), (7.6, 2.8, 20), (1.6, 3.4, 26), (9.0, 6.0, 26))


def weeds(b, *spots, h=0.32, top=0.6):
    r = b.rng
    for x, y, n in spots:
        z = next((k[2] for k in b.solid[::-1] if k[0].contains(Point(x, y)) and k[2] < top), 0)
        for _ in range(n):
            a, q = r.uniform(0, 6.3), 0.2 * math.sqrt(r.random())
            p = np.array([x + q * math.cos(a), y + q * math.sin(a), z - 0.03])
            l = h * r.uniform(0.5, 1.3)
            d = np.array([math.cos(a), math.sin(a), 0]) * l * r.uniform(0.2, 0.7)
            P.bar(b.m["plants"], [p, p + d * 0.4 + [0, 0, l * 0.6], p + d + [0, 0, l * 0.9]], [0.005, 0.0015], r, r.choice(((0.2, 0.22, 0.07), (0.33, 0.3, 0.13), (0.4, 0.33, 0.17))), "leaf", 4)


PRESS = dict(WORK, rock=WORK["rock"], reed=DEFAULT["reed"], goods=DEFAULT["goods"])
item("wine_a", lambda b: put(b, (1.5, 0.9, "carry_basket", 0, 1.2), (9.6, 5.4, "jar_a"), (10.0, 5.8, "jar_c"), (9.9, 5.0, "ladle")), before=press_before, default=PRESS,
     views=[((-2.5, -3.5, 3.4), (5.4, 5, 0.2), 25), ((9.8, 0.4, 1.7), (6.6, 4.4, 0.1), 22)])
item("wine_b", lambda b: put(b, (9.9, 4.6, "jar_a"), (10.1, 5.1, "jar_a"), (1.0, 4.4, "grape_basket", 0, 1.3), (1.1, 5.2, "grape_basket", 0, 1.3)), before=press_before, default=PRESS,
     views=[((-2.0, -4.0, 2.6), (5.4, 5, 0.9), 25), ((9.6, 0.4, 1.7), (5.4, 5.4, 0.2), 20)])
item("wine_c", lambda b: put(b, (9.3, 5.2, "jar_b"), (0.9, 7.2, "grape_basket", 0, 1.3)), before=press_before, default=PRESS, views=[((-2.4, -2.8, 3.0), (5.0, 5.2, 0.2), 25), ((8.6, 0.8, 1.7), (4.8, 5.0, 0.1), 22)])


def ruin_before(b):
    press_before(b)
    b.p.fixtures = [k for k in b.p.fixtures if k[0] != "cistern"]
    for i, s in enumerate(b.p.shapes):
        if s["col"] == "rock" and len(s["pts"]) == 10:
            b.done.discard(i)
    b.done.add(next(i for i, s in enumerate(b.p.shapes) if s["col"] == "rock"))


item("wine_ruin", wine_ruin_more, before=ruin_before, default=PRESS, views=[((-2.2, -2.6, 3.2), (5.0, 5.2, 0.2), 25), ((7.6, 3.9, 1.9), (5.1, 5.3, -0.6), 22), ((6.7, 5.4, -1.9), (4.4, 5.0, -2.4), 14, 60)])


# --------------------------------------- 32. field huts, 33. pens, 34. grain

item("fieldhut1", lambda b: put(b, (1.7, 3.2, "water_skin"), (3.2, 2.9, "small_basket")), views=[((-1.6, -2.6, 1.9), (2.5, 2.6, 1.0), 26), ((5.6, 0.4, 2.6), (2.4, 2.6, 0.9), 26)])


def k_sleepdeck(b, s):
    boards(b, s.q, s.z1, along=(1, 0), t=0.05, w=0.16, rgb=P.WOOD, name="sleeping deck")
    for y in (1.75, 3.55):
        P.bar(b.m["wood"], [(1.0, y, s.z1 - 0.11), (4.0, y, s.z1 - 0.11)], 0.055, b.rng, P.WOOD, "timber", 9)


item("fieldhut2", lambda b: put(b, (2.7, 3.2, "bed_mat_a", 3, 1, 1.55), (1.6, 2.2, "water_skin", 0, 1, 1.55), (3.3, 0.8, "staff")), what=[(2.5, 2.6, "sleepdeck@wood")], views=[((-1.8, -3.0, 1.9), (2.5, 2.6, 1.6), 26), ((6.4, -0.8, 3.4), (2.4, 2.6, 1.6), 26)])


def k_fence(b, s):
    b.hit(s.q, 0, s.z1, "woven fence")


item("pen1", tall=1.7, more=lambda b: put(b, (7.4, 6.3, "straw_heap_low"), (5.0, 6.7, "bucket"), (6.6, 5.7, "salt_bowl")), default=dict(WORK, thorn=k_fence), views=[((-2.0, -4.4, 3.2), (5, 4, 0.6), 24), ((3.2, -1.2, 1.7), (6.4, 5.2, 0.8), 22)])
item("pen2", lambda b: put(b, (7.0, 6.6, "straw_heap_low"), (8.6, 6.4, "pack_saddle"), (3.8, 1.3, "tether"), (1.4, 1.6, "winnowing_shovel")), masonry=FIELDSTONE, views=[((-2.0, -4.4, 3.4), (5, 4, 0.6), 24), ((3.8, -1.0, 1.7), (6.8, 5.6, 0.9), 22)])
item("pen3", lambda b: put(b, (1.6, 6.2, "stool"), (2.1, 5.8, "bucket"), (4.4, 1.4, "straw_heap_low"), (6.0, 6.3, "salt_bowl")), masonry=FIELDSTONE, views=[((-2.0, -4.4, 3.6), (5, 4, 0.6), 24), ((7.4, 0.6, 1.7), (6.6, 5.4, 0.5), 22)])


def k_raised(b, s):
    """A floor of boards on stone sleepers, a foot off the ground."""
    boards(b, s.q, s.z1, along=(1, 0), t=0.05, w=0.24, name="raised floor")
    b.hit(s.q, 0, s.z1, "raised floor")


def k_bin(b, s):
    """A bin with clay sides, full of grain."""
    H = s.q.buffer(-0.16, join_style="mitre")
    prism(b.m["plaster"], s.q.difference(H), s.z0, s.z1, "mud_wall", (0.5,) * 3, ease=0.04, wob=0.012, rng=b.rng, step=0.25)
    c = np.array(H.centroid.coords[0])
    prism(b.m["fittings"], H.buffer(0.02), s.z0, s.z1 - 0.3, "grain", (0.55, 0.4, 0.2))
    P.heap(b.m["fittings"], (s.x, s.y), s.d / 2 - 0.18, 0.2, "grain", (0.55, 0.4, 0.2), b.rng, 160, (0.02, 0.05), squash=((s.w - 0.36) / (s.d - 0.36), 1), bit_mat="straw", z=s.z1 - 0.31)
    b.hit(s.q, s.z0, s.z1, "grain bin")
    b.hit(H, s.z0, s.z1, "grain")


def grain_more(roman):
    def more(b):
        house(b, 3.0, [(4.35, 0.4, (0, 95))], [(8.4, 3.0, 90), (0.4, 3.0, 90)], roman, spouts=[((2.0, 0.0), (2.0, -0.45)), ((6.6, 0.0), (6.6, -0.45))], coat=3.0 if roman else None)
        put(b, (1.1, 3.35, "winnowing_shovel", 0, 0.8, 0.3), (2.4, 1.6, "carry_basket", 0, 1.1, 0.3), (1.5, 1.5, "wooden_bowl", 0, 1, 0.85), (5.6, 1.3, "sack_b", 0, 1, 0.3), (6.1, 1.4, "sack", 40, 1, 0.3))
        b.hit(box(5.35, 1.05, 6.35, 1.65), 0.3, 0.85, "sacks")
    return more


def sacks_up(b, s):
    """Sacks standing in a row."""
    n = max(1, round(s.w / 0.45))
    f = P.frame((s.x, s.y), s.turn)
    for i in range(n):
        q = f((-0.5 + (i + 0.5) / n) * s.w, 0)
        b.prop(("sack_b", "sack", "sack_big")[i % 3], q[0], q[1], s.z0, b.rng.uniform(0, 360), 1.0, solid=False)
    b.hit(s.q, s.z0, max(s.z1, s.z0 + 0.6), "sacks")


def grainitem(k, roman):
    n = 3 if roman else 2
    xs = [1.9 + 2.45 * i if roman else 2.0 + 3.6 * i for i in range(n)]
    item(k, grain_more(roman), what=[(4.4, 3.05, "raised@bench"), *[(x, 4.4, "bin@low") for x in xs], *[(x, 4.4, "skip@reed") for x in xs], *([(7.3, 1.8, "sacks_up@cloth")] if roman else [])], roman=roman,
         views=[((-3.4, -6.4, 3.4), (4.4, 2.6, 1.3), 24), ((7.2, 1.15, 1.95), (2.8, 4.4, 1.0), 16, 100)])


def k_sacks_up(b, s):
    sacks_up(b, s)


grainitem("grain1", False)
grainitem("grain2", True)


# ------------------------------------------------------------ 35. dovecotes

def f_niches(b, at=None, r=None, z=None, **k):
    if at is None:
        return
    q = Point(*at).buffer(r, 8)
    niches(b, q, 0.72, z[1], w=0.19, h=0.19, skip=box(at[0] - 0.62, at[1] - 3, at[0] + 0.62, at[1] - 0.4))


def dove1_more(b):
    ring = Point(2.8, 2.6).buffer(2.1, 10)
    hole = Point(2.8, 2.6).buffer(0.55, 6)
    b.walls.append((Point(2.8, 2.6).buffer(2.09, 10).difference(Point(2.8, 2.6).buffer(1.5, 10)).intersection(Polygon([(2.8, 2.6), *[(2.8 + 3 * math.cos(math.radians(a)), 2.6 + 3 * math.sin(math.radians(a))) for a in (-113.5, -91, -68.5)]])), 1.5, 5.0))
    for a in range(3):                                                     # lintel stones over the low door
        prism(b.m["stone"], box(2.0, 0.42 + 0.24 * a, 3.6, 0.65 + 0.24 * a), 1.42, 1.62, "basalt_worn", (0.5,) * 3, ease=0.015)
    b.hit(box(2.0, 0.42, 3.6, 1.15), 1.42, 1.62, "lintel")
    for y in (1.95, 3.25):
        P.bar(b.m["wood"], [(1.0, y, 5.06), (4.6, y, 5.06)], 0.075, b.rng, P.WOOD, "timber", 9)
    P.beams(b.m["roof"], ring.buffer(-0.35), 5.24, b.rng, 0.62, 0.12)
    for g in polys(ring.difference(hole)):
        prism(b.m["roof"], g, 5.2, 5.4, "mud_roof", (0.5,) * 3, ease=0.04)
        b.hit(g, 5.0, 5.4, "roof")
    P.turned(b.m["roof"], [(0.55, 5.38), (0.56, 5.52), (0.68, 5.55), (0.74, 5.38)], (2.8, 2.6), 24, "mud_roof", (0.5,) * 3, b.rng, 0.03)
    for i in range(3):                                                     # perches
        P.bar(b.m["wood"], [(1.5, 2.2 + 0.4 * i, 3.6 + 0.35 * i), (4.1, 2.3 + 0.4 * i, 3.62 + 0.35 * i)], 0.022, b.rng, P.WOOD, "wood", 6)
    P.ladder(b.m["wood"], (3.5, 3.0, 0), (3.95, 3.35, 3.4), 0.36, (-0.6, 0.8), b.rng)
    b.hit(LineString([(3.5, 3.0), (3.95, 3.35)]).buffer(0.18), 0, 3.3, "ladder")
    put(b, (2.0, 3.0, "salt_bowl"), (2.3, 3.3, "small_basket"))


item("dove1", dove1_more, tall=1.35, masonry=dict(style="field", name="wall"), views=[((-3.4, -6.4, 2.4), (2.8, 2.6, 2.5), 24), ((2.6, 1.6, 1.5), (3.0, 4.2, 1.9), 14, 70)])


def carved(b):
    rock_of(b)


CAVE_D = box(1.8, 3.0, 6.2, 6.6)


def f_caveniches(b, room, z):
    pass


def dove2_more(b):
    outer = [(.3, 2.0), (3.0, 1.4), (5.2, 1.5), (7.7, 2.1), (7.6, 7.6), (.4, 7.7)]
    cave(b, outer, [(CAVE_D.buffer(0.01), 2.3), ([(3.4, .9), (4.6, .9), (4.6, 3.02), (3.4, 3.02)], 1.95)], 3.3, "limestone", inside=0.03, floor="limestone")
    crags(b, (0.5, 2.6, 2.2, 1.7), (7.5, 2.9, 2.0, 2.3), (0.3, 5.6, 2.6, 2.5), (7.7, 6.0, 2.6, 1.6), (2.0, 1.7, 1.3, 0.8), (6.2, 1.8, 1.5, 1.1), (3.0, 7.8, 3.0, 2.2), (6.0, 7.9, 2.4, 1.5))
    niches(b, CAVE_D, 0.55, 2.2, mat="limestone", rgb=(0.5,) * 3, skip=box(3.3, 2.5, 4.7, 3.6))
    put(b, (3.0, 5.6, "small_basket"), (5.4, 5.9, "salt_bowl"), (5.5, 1.0, "carry_basket", 0, 1.1))


item("dove2", dove2_more, before=carved, views=[((0.6, -5.0, 2.0), (4.0, 3.4, 1.3), 25), ((4.0, 3.3, 1.6), (4.2, 6.4, 1.1), 14, 70)])


# ------------------------------------------------------------ 36. bakeries

def f_donkeymill(b, at):
    """An hourglass mill: a hollow stone turning on a cone, with a beam for the donkey."""
    f, r = b.m["stone"], b.rng
    P.turned(f, [(0, 0), (0.75, 0), (0.75, 0.38), (0.72, 0.42), (0.44, 0.42), (0.42, 0.36), (0.3, 0.36), (0.1, 0.95), (0, 0.95)], at, 44, "basalt_worn", (0.5,) * 3, r, 0.012)
    P.turned(f, [(0.36, 0.44), (0.39, 0.47), (0.36, 0.6), (0.2, 0.86), (0.21, 0.92), (0.4, 1.26), (0.41, 1.32), (0.34, 1.33), (0.12, 0.98), (0, 0.97)], at, 44, "basalt_worn", (0.42,) * 3, r, 0.008)
    P.turned(b.m["fittings"], [(0, 1.2), (0.27, 1.19), (0.26, 1.21), (0, 1.25)], at, 24, "grain", (0.55, 0.4, 0.2), r, 0.02)
    P.turned(b.m["fittings"], [(0.36, 0.425), (0.56, 0.425), (0.6, 0.44), (0.4, 0.47)], at, 30, "flour", (0.7, 0.66, 0.58), r, 0.04)
    g = P.frame(at, 20)
    P.bar(b.m["wood"], [g(-0.62, 0, 0.9), g(1.55, 0, 0.92)], [0.05, 0.04], r, P.WOOD, "timber", 9, 0.008)
    for k in (-1, 1):
        P.plank(b.m["wood"], g(0.26 * k, 0, 0.72), g(0.26 * k, 0, 1.1), 0.09, 0.05, r, P.WOOD, "timber")
    b.hit(Point(*at).buffer(0.75, 6), 0, 0.44, "mill")
    b.hit(Point(*at).buffer(0.41, 5), 0.44, 1.33, "mill stone")
    b.hit(LineString([g(-0.6, 0)[:2], g(1.55, 0)[:2]]).buffer(0.06), 0.85, 0.98, "mill beam")


def f_levermill(b, at, turn=0):
    """A flat mill: the upper stone, with a slot for the grain, is pushed to and fro with a long lever."""
    f = P.frame(at, turn)
    q = Polygon([f(x, y)[:2] for x, y in ((-0.24, -0.27), (0.22, -0.27), (0.22, 0.27), (-0.24, 0.27))])
    slot = Polygon([f(x, y)[:2] for x, y in ((-0.14, -0.05), (0.14, -0.05), (0.14, 0.05), (-0.14, 0.05))])
    prism(b.m["stone"], q.difference(slot), 0.76, 0.9, "basalt_worn", (0.42,) * 3, ease=0.012)
    prism(b.m["fittings"], slot, 0.76, 0.87, "grain", (0.55, 0.4, 0.2))
    P.bar(b.m["wood"], [f(-0.95, 0.12, 0.95), f(0.7, 0.12, 0.95)], 0.03, b.rng, P.WOOD, "wood", 8)
    b.hit(q, 0.75, 0.97, "mill stone")
    b.hit(LineString([f(-0.95, 0.12)[:2], f(0.7, 0.12)[:2]]).buffer(0.04), 0.9, 1.0, "mill lever")


def loaves(b, x, y, z, nx, ny, gap=0.24, turn=0):
    """Round flat loaves in rows."""
    f = P.frame((x, y), turn)
    for i in range(nx):
        for j in range(ny):
            if b.rng.random() < 0.12:
                continue
            q = f((i - (nx - 1) / 2) * gap + b.rng.uniform(-0.02, 0.02), (j - (ny - 1) / 2) * gap)
            c = b.rng.uniform(0.85, 1.15)
            P.turned(b.m["fittings"], [(0, 0), (0.09, 0), (0.105, 0.018), (0.085, 0.045), (0, 0.055)], (q[0], q[1], z), 14, "flour", (0.42 * c, 0.24 * c, 0.1 * c), b.rng, 0.03)


def bakery1_more(b):
    house(b, 3.0, [(2.4, 0.4), (8.4, 9.0, (0, 95)), (5.9, 4.4)], [(6.2, 0.4, 0), (0.4, 7.4, 90), (0.4, 10.0, 90), (8.4, 6.4, 90), (8.4, 2.4, 90)], True, spouts=[((5.0, 0.0), (5.0, -0.45)), ((5.0, 11.95), (5.0, 12.4))], coat=3.0)
    loaves(b, 2.0, 1.4, 0.96, 6, 2)
    loaves(b, 3.0, 10.55, 0.81, 7, 2)
    put(b, (7.6, 6.0, "kneading_trough", 90, 1, 0.8), (7.6, 6.9, "bowl_wide", 0, 1, 0.8), (7.2, 5.2, "sack_big"), (7.7, 5.1, "sack_b"), (4.4, 11.0, "sack_b"), (6.0, 1.0, "carry_basket", 0, 1.1), (7.6, 1.0, "jar_a"), (4.7, 9.4, "firewood", 0), (7.8, 7.9, "jar_a"))


MILL = [(2.6, 6.9, "skip@stone"), (2.6, 6.9, "skip@block"), (2.6, 6.9, "skip@wood")]
item("bakery1", bakery1_more, what=[*MILL, (2.0, 1.4, "counter_top@block")], roman=True, views=[((-4.4, -6.6, 3.8), (4.4, 5, 1.3), 24), ((7.8, 5.0, 1.75), (3.0, 9.4, 0.9), 16, 120), ((7.4, 1.2, 1.7), (1.8, 2.4, 0.9), 16, 100)])


def k_counter_top(b, s):
    """A shop counter of stone with a smooth top, clear for the goods."""
    b.lay([(s.q, 0, s.z1 - 0.1)], style="squared", cap="none", name="counter")
    prism(b.m["stone"], s.q.buffer(0.04, join_style="mitre"), s.z1 - 0.1, s.z1, "basalt_worn", (0.55,) * 3, ease=0.02)
    b.hit(s.q.buffer(0.04), s.z1 - 0.1, s.z1, "counter")


def bakery2_more(b):
    house(b, 3.0, [(4.7, 0.4), (1.1, 3.6)], [(0.4, 6.4, 90), (6.6, 6.0, 90), (6.6, 2.0, 90)], True, spouts=[((1.6, 0.0), (1.6, -0.45))], coat=3.0)
    loaves(b, 5.35, 1.3, 0.96, 6, 2)
    loaves(b, 1.1, 6.7, 0.81, 2, 5)
    put(b, (1.1, 5.7, "bowl_wide", 0, 1, 0.8), (1.1, 8.0, "sack_big"), (2.0, 8.0, "firewood", 0), (3.2, 4.4, "sack_b"), (2.5, 4.3, "jar_a"), (2.2, 1.1, "carry_basket", 0, 1.1))


item("bakery2", bakery2_more, what=[(5.35, 1.3, "counter_top@block")], roman=True, views=[((-4.0, -6.4, 3.6), (3.6, 4, 1.3), 24), ((1.2, 4.6, 1.75), (4.9, 7.2, 0.8), 16, 100), ((1.4, 1.2, 1.7), (5.4, 2.2, 0.9), 16, 90)])


# ------------------------------------------------------------ 37. smithies

def f_smith(b, hearth, bellows, anvil):
    r, m = b.rng, b.m["fittings"]
    x, y = hearth
    prism(m, Point(x, y - 0.1).buffer(0.32, 6), 0.72, 0.78, "ash", (0.05,) * 3)
    P.heap(m, (x, y - 0.1), 0.3, 0.12, "ash", (0.03,) * 3, r, 50, (0.03, 0.07), z=0.76)
    for _ in range(26):                                                    # glowing coals
        a, q = r.uniform(0, 6.3), 0.17 * math.sqrt(r.random())
        c = np.array([x + q * math.cos(a), y - 0.1 + q * math.sin(a), 0.86 - q * 0.3])
        P.bar(m, [c, c + [r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03), 0.012]], 0.017, r, (0.9, 0.16, 0.02), "ash", 5)
    u = 1 if bellows[0] > x else -1
    bx, by = bellows
    for k in (-0.13, 0.13):                                                # two skin bags, their boards, and a clay nozzle
        g = P.frame((bx, by + k * 0.9), 0)
        P.soft(m, lambda a, c, z, g=g: g(a, c, z), 0.62, 0.22, 0.6, 0.17, "leather", (0.2, 0.12, 0.07), r)
        P.plank(b.m["wood"], g(-0.33, 0, 0.8), g(0.33, 0, 0.84), 0.2, 0.025, r, P.WOOD)
    prism(b.m["wood"], Polygon(b._rect(bx, by, 0.72, 0.52)), 0.54, 0.6, "wood", P.WOOD, ease=0.01)
    for i in (-0.3, 0.3):
        for j in (-0.2, 0.2):
            P.bar(b.m["wood"], [(bx + i, by + j, 0), (bx + i, by + j, 0.55)], 0.03, r, P.WOOD, "wood", 7)
    P.bar(m, [(bx - u * 0.3, by, 0.68), (x + u * 0.28, y - 0.02, 0.8)], [0.06, 0.035], r, (0.4, 0.22, 0.13), "clay_oven", 10)
    b.hit(Polygon(b._rect(bx, by, 0.74, 0.54)), 0, 0.86, "bellows")
    ax, ay = anvil
    prism(m, Polygon(b._rect(ax, ay, 0.24, 0.13, 12)), 0.6, 0.74, "iron", (0.09, 0.085, 0.08), ease=0.012)
    b.hit(Point(ax, ay).buffer(0.26, 5), 0, 0.74, "anvil")
    P.bar(m, [(ax - 0.02, ay + 0.02, 0.755), (ax + 0.36, ay + 0.1, 0.76)], 0.011, r, (0.1, 0.09, 0.085), "iron", 6)
    for i in range(5):                                                     # tongs, bars and blades hung on the wall
        px, zz = x + u * (1.75 + 0.2 * i), 1.75
        P.bar(m, [(px, y + 0.42, zz), (px, y + 0.4, zz - 0.35 - 0.06 * (i % 3))], 0.009, r, (0.1, 0.09, 0.085), "iron", 5)
        P.bar(m, [(px + 0.04, y + 0.42, zz), (px - 0.03, y + 0.4, zz - 0.35 - 0.06 * (i % 3))], 0.009, r, (0.1, 0.09, 0.085), "iron", 5)
    P.bar(b.m["wood"], [(x + u * 1.65, y + 0.45, 1.76), (x + u * 2.7, y + 0.45, 1.76)], 0.02, r, P.WOOD, "wood", 6)


def smithy_more(W, D, mirror, roman):
    X = lambda x: W + .8 - x if mirror else x

    def more(b):
        P.plank(b.m["wood"], (0.1, 0.35, 2.68), (W + 0.7, 0.35, 2.68), 0.26, 0.2, b.rng, P.WOOD, "timber", ease=0.02)
        b.hit(box(0.7, 0.2, W + 0.1, 0.5), 2.58, 2.8, "beam")
        b.walls.append((box(0.1, 0.06, W + 0.7, 0.64), 2.78, 2.8))
        over = box(0.1, 0.05, W + 0.7, D + 0.7)
        b.roof(2.8, spouts=[((W * 0.3, 0.05), (W * 0.3, -0.4))], straight=roman)
        t = X(0.7) if not mirror else X(0.4)
        (b.roman_window if roman else b.window)(X(0.4), D - 1.4, 90, *((0.6, 1.8, 0.9, 3) if roman else (0.34, 1.7, 0.44)))
        put(b, (X(3.8 if W > 5 else 3.6), D - 0.1, "sickle", 30, 1, 0.8), (X(3.4), D - 0.05, "mattock", 90, 1, 0.8), (X(4.1 if W > 5 else 3.9), D - 0.12, "iron_point", 0, 1, 0.8), (X(3.0), D - 2.2, "mallet"), (X(2.9), 1.0, "plough", 10), (X(1.2), D - 3.3, "carry_basket", 0, 1.1), (X(4.4), 1.4, "stool"))
        P.heap(b.m["fittings"], (X(1.15), D - 3.2 + 0.0), 0.3, 0.2, "ash", (0.03,) * 3, b.rng, 40, (0.03, 0.08))
        if roman:
            q = box(0.1, 0.0, W + 0.7, D + 0.7)
            from .catalog_farm import LIME, tall
            b.coat(q.buffer(1).difference(q.buffer(-0.12)), tall(LIME, 2.8))
    return more


for k, W, D, mir, rom in (("smithy1", 6.0, 5.2, False, False), ("smithy2", 4.6, 4.2, True, False), ("smithy3", 6.0, 5.2, True, True)):
    X = lambda x: W + .8 - x if mir else x
    item(k, smithy_more(W, D, mir, rom), roman=rom, what=[(X(2.55), D - .1, "skip@goods"), (X(1.5), D - .4, "hearthstone@stone")], load="tools",
         views=[((X(-3.0), -6.4, 2.6), (W / 2 + .4, 2.4, 1.2), 24), ((X(4.6), 0.0, 1.75), (X(1.8), D - 0.6, 0.8), 17, 60)])


def k_hearthstone(b, s):
    """A smith's raised hearth, open at the front."""
    b.lay([(s.q, 0, s.z1)], style="squared", cap="none", name="hearth")
    b.lay([(box(s.q.bounds[0], s.q.bounds[3] - 0.24, s.q.bounds[2], s.q.bounds[3]), s.z1, s.z1 + 0.5)], style="squared", cap=0.3, name="hearth back")


# ----------------------------------------------- 38. dye works, 39. laundry

VATS = ((0.02, 0.035, 0.1), (0.16, 0.012, 0.014), (0.2, 0.11, 0.015), (0.07, 0.015, 0.06), (0.04, 0.06, 0.02))


def f_dyes(b, vats):
    r = b.rng
    for i, (x, y) in enumerate(vats):
        c = VATS[i % 5]
        P.drum(b.m["stone"], (x, y), 0.62, 0, 0.85, r, "basalt_worn", hollow=0.4, lip=0.15, lump=0.015)
        prism(b.m["water"], Point(x, y).buffer(0.455, 12), 0.62, 0.7, "liquid", c)
        a = r.uniform(0, 6)
        P.bar(b.m["wood"], [(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 0.5), (x - 0.42 * math.cos(a), y - 0.42 * math.sin(a), 1.25)], 0.017, r, P.WOOD, "wood", 6)
        P.turned(b.m["fittings"], [(0.462, 0.72), (0.466, 0.82), (0.47, 0.72)], (x, y), 40, "wool", tuple(2 * k for k in c), r, 0.01)
        b.hit(Point(x, y).buffer(0.62, 6), 0, 0.85, "dye vat")


def wool(b, *spots):
    for i, (x, y, z) in enumerate(spots):
        put(b, (x, y, ("hank_blue", "hank_red", "hank_gold", "hank_white")[i % 4], 40 * i, 1, z))


def dye1_more(b):
    r = [(7.3, 0.0), (12.0, 0.0), (12.0, 4.95), (7.3, 4.95)]
    b.door((5.6, 0.4), head=2.1, beam=0.3)
    b.walls = [(q, a, 2.8 if z > 2.4 and q.intersects(Polygon(r).buffer(-0.3)) and False else z) for q, a, z in b.walls]
    F = box(7.35, 0.1, 11.9, 4.85)
    b.walls.append((F.difference(box(7.85, 0.7, 11.3, 4.35)).difference(box(7.2, 0.7, 7.9, 4.4)), 2.5, 2.8))
    b.door((7.6, 3.5), head=2.1, beam=0.3, leaf=(0, 95))
    b.roof(2.8, rooms_in=[(7.34, 0.0), (12.0, 0.0), (12.0, 4.86), (7.34, 4.86)], straight=True, spouts=[((9.6, 4.8), (9.6, 5.25))])
    b.roman_window(9.6, 0.4, 0, 0.6, 1.5, 0.9, bars=3)
    from .catalog_farm import LIME, tall
    out = box(0.1, 0.1, 11.9, 11.1)
    b.coat(out.buffer(1).difference(out.buffer(-0.12)), tall(LIME, 2.8))
    wool(b, *[(10.4 + 0.3 * (i % 2), 6.3 + 0.3 * i, 0.8) for i in range(5)])
    put(b, (8.6, 3.9, "wool_basket"), (9.3, 3.95, "wool_basket"), (8.4, 1.0, "sack_b"), (9.0, 1.0, "sack_big"), (7.4, 8.4, "bucket"), (1.0, 8.5, "firewood", 90), (9.6, 8.0, "jar_a"), (10.2, 8.0, "jar_a"), (6.4, 10.3, "jar_c"))


item("dye1", dye1_more, roman=True, default=dict(WORK, stone=k_skip, water=k_skip), what=[(3.0, 4.6, "hang@cloth"), (3.0, 2.6, "clothpole@wood")], views=[((-4.0, -7.0, 6.0), (6, 6, 0.4), 24), ((6.0, 1.2, 1.7), (4.6, 8.6, 0.7), 20), ((8.2, 1.0, 1.7), (10.9, 3.8, 0.9), 16, 70)])


def k_clothpole(b, s):
    from .catalog_kit import k_hang
    k_woods(b, s)
    s.z0, s.w = 0.6, s.w * 0.8
    k_hang(b, s)


def dye2_more(b):
    b.door((3.4, 0.4), head=2.1, beam=0.3)
    b.door((5.2, 9.6), head=2.1, beam=0.3)
    from .catalog_farm import LIME, tall
    out = box(0.1, 0.1, 7.1, 9.9)
    b.coat(out.buffer(1).difference(out.buffer(-0.12)), tall(LIME, 2.5))
    wool(b, *[(6.1, 1.8 + 0.35 * i, 0.8) for i in range(4)])
    put(b, (6.1, 4.0, "wool_basket"), (6.2, 0.95, "jar_a"), (3.6, 9.0, "firewood"), (4.0, 1.0, "bucket"))


item("dye2", dye2_more, roman=True, default=dict(WORK, stone=k_skip, water=k_skip), what=[(5.4, 6.8, "hang@cloth")], views=[((-4.0, -6.0, 5.4), (4, 5, 0.6), 24), ((5.8, 1.2, 1.7), (2.0, 6.4, 0.9), 19)])


def laundry_more(n):
    def more(b):
        b.door((7.3, 0.4), head=2.1, beam=0.3)
        from .catalog_farm import LIME, tall
        out = box(0.1, 0.1, 10.9, 8.9)
        b.coat(out.buffer(1).difference(out.buffer(-0.12)), tall(LIME, 2.6))
        for i in range(n):
            x = 1.4 + 1.5 * i
            for dx in (-0.05, 0.07):
                b.prop("cloth_rod", x, 7.2, 0.0, 0, 1, solid=False) if False else None
            P.soft(b.m["fittings"], lambda a, c, z, x=x: np.array([x + a, 7.5 + c, z]), 0.5, 0.44, 0.33, 0.09, "linen_undyed", b.rng.choice(((0.6, 0.55, 0.47), (0.3, 0.2, 0.14), (0.45, 0.34, 0.2))), b.rng)
        put(b, (9.8, 1.4, "fold_nat", 90, 1, 0.8), (9.8, 2.1, "fold_blue", 90, 1, 0.8), (5.0 if n == 3 else 9.6, 8.0, "jar_a"), (9.8, 3.4, "wool_basket"), (4.0, 5.2, "bucket"), (6.2, 0.95, "jar_b"), (3.6, 4.9, "carry_basket", 0, 1.1))
    return more


def k_tubring(b, s):
    """A shallow basin of stone set in the floor, for treading clothes."""
    P.drum(b.m["stone"], (s.x, s.y), s.r, 0, s.z1, b.rng, "basalt_worn", hollow=0.24, lip=0.09, lump=0.012)
    prism(b.m["water"], Point(s.x, s.y).buffer(s.r - 0.1, 12), s.z1 - 0.1, s.z1 - 0.06, "liquid", (0.3, 0.3, 0.27))
    b.hit(s.q, 0, s.z1, "tub")


for k, n in (("laundry1", 4), ("laundry2", 3)):
    item(k, laundry_more(n), roman=True, what=[*[(1.4 + 1.5 * i, 7.5, "tubring@stone") for i in range(n)], *[(1.4 + 1.5 * i, 7.5, "skip@water") for i in range(n)], *[(8.0, 4.4 + 1.9 * i, "hang@cloth") for i in range(2)]],
         views=[((-4.0, -6.4, 5.4), (5.4, 4.6, 0.5), 24), ((6.6, 1.2, 1.7), (3.0, 6.8, 0.6), 19), ((9.6, 7.6, 1.8), (2.4, 2.8, 0.5), 20)])


# ------------------------------------------------- 40. rope walks, 41. glass

def f_ropes(b, x, y, z):
    r, m = b.rng, b.m["fittings"]
    if not hasattr(y, "__len__"):
        return
    X = np.linspace(x[0], x[1], 41)
    rest = [5 + 4.1 * i for i in range(5)]
    for k, yy in enumerate(y):                                             # three strands, sagging a little between their rests
        P.bar(m, [(q, yy + 0.02 * math.sin(q), z - 0.10 * min(1, min(abs(q - t) for t in (*rest, *x)) / 2.0)) for q in X], 0.013, r, (0.45, 0.36, 0.2), "palm_rope", 6)
    for e in x:
        for yy in y:
            P.bar(b.m["wood"], [(e - 0.16, yy, z), (e + 0.16, yy, z)], 0.02, r, P.WOOD, "wood", 7)
    b.hit(box(x[0], min(y) - 0.04, x[1], max(y) + 0.04), z - 0.14, z + 0.04, "strands")


def k_rest(b, s):
    """A trestle with pegs that keeps the strands apart."""
    f = P.frame((s.x, s.y), s.turn)
    for u in (-0.62, 0.62):
        P.bar(b.m["wood"], [f(u, 0, -0.1), f(u, 0, 1.0)], 0.04, b.rng, P.WOOD, "wood", 8)
    P.plank(b.m["wood"], f(-0.72, 0, 1.0), f(0.72, 0, 1.0), 0.07, 0.07, b.rng, P.WOOD, "timber")
    for u in (-0.7, -0.3, 0.3, 0.7):
        P.bar(b.m["wood"], [f(u, 0, 1.0), f(u, 0, 1.2)], 0.014, b.rng, P.WOOD, "wood", 6)
    b.hit(box(s.x - 0.05, s.y - 0.72, s.x + 0.05, s.y + 0.72), 0.9, 1.2, "rope rest")
    for v in (-0.62, 0.62):
        b.hit(Point(s.x, s.y + v).buffer(0.05, 2), 0, 0.9, "rope rest")


def rope_more(b):
    put(b, (19.5, 3.9, "flax_sheaf"), (21.6, 4.8, "flax_comb"), (3.0, 4.9, "rope_coil", 0, 1.3), (3.7, 4.9, "rope_coil", 40, 1.4), (4.4, 4.9, "rope_coil", 0, 1.1), (24.0, 4.9, "tow_basket"), (22.6, 4.9, "tow_basket"), (0.9, 4.7, "jar_a"), (14.6, 4.9, "hank_flax"), (2.2, 1.8, "stool"))


for k, sh in (("rope1", True), ("rope2", False)):
    item(k, rope_more, roman=not sh, masonry=FIELDSTONE if sh else ROMAN, what=[(5 + 4.1 * i, 3.0, "rest@wood") for i in range(5)],
         default=dict(WORK, reed=lambda b, s: k_heap(b, s, "flax", (0.5, 0.42, 0.26)) if s.z0 < 1.5 else DEFAULT["reed"](b, s)), views=[((-2.4, -5.0, 3.6), (12, 3.4, 0.6), 24), ((3.0, 1.0, 1.7), (16, 4.2, 0.7), 22), ((23.8, 0.8, 1.7), (19, 5.0, 0.6), 22)])

GLASS = ((0.1, 0.25, 0.22), (0.05, 0.16, 0.25), (0.2, 0.28, 0.14), (0.3, 0.36, 0.33), (0.2, 0.1, 0.03))


def vial(b, x, y, z, k=1.0):
    r = b.rng
    pr = r.choice(([(0, 0), (0.03, 0), (0.042, 0.03), (0.035, 0.07), (0.012, 0.1), (0.011, 0.15), (0.02, 0.16)], [(0, 0), (0.025, 0), (0.05, 0.05), (0.055, 0.09), (0.05, 0.095), (0.02, 0.01)], [(0, 0), (0.045, 0), (0.05, 0.09), (0.02, 0.12), (0.018, 0.17), (0.03, 0.18)]))
    P.turned(b.m["fittings"], [(a * k, h * k) for a, h in pr], (x, y, z), 16, "liquid", r.choice(GLASS), r)


def f_glass(b, at, heap):
    r = b.rng
    P.heap(b.m["fittings"], heap, 0.5, 0.26, "earth", (0.4,) * 3, r)
    for _ in range(420):
        a, q = r.uniform(0, 6.3), math.sqrt(r.random()) * 1.1
        c = np.array([heap[0] + 0.5 * q * math.cos(a), heap[1] + 0.5 * q * math.sin(a), 0.27 * max(0, 1 - q ** 1.7) + 0.02])
        D = [np.array([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.5)]) * 0.022 for _ in range(3)]
        b.m["fittings"].add([c + d for d in D] + [c - D[0] * 0.8 + [0, 0, 0.01]], [(0, 1, 2), (2, 1, 0), (0, 2, 3), (3, 2, 0)], "liquid", r.choice(GLASS))
    b.hit(Point(*heap).buffer(0.46, 5), 0, 0.24, "broken glass")
    for x, y in at:                                                        # a glowing mouth
        P.bar(b.m["fittings"], [(x - 0.09, y - (0.6 if x < 3 else 0.5) - 0.012, 0.09), (x + 0.09, y - (0.6 if x < 3 else 0.5) - 0.012, 0.09)], 0.05, r, (0.95, 0.2, 0.03), "ash", 8)
    for i in range(3):                                                     # blowing pipes
        P.bar(b.m["fittings"], [(2.7 + 0.09 * i, 6.7 + 0.06 * i, 0.02), (3.7 + 0.12 * i, 7.45, 0.02)], 0.009, r, (0.1, 0.09, 0.085), "iron", 6)


def glass_more(b):
    house(b, 2.8, [(2.9, 0.4), (5.3, 4.15, (0, 95))], [(6.7, 3.2, 90), (0.4, 2.0, 90)], rooms_in=[(0, 0), (7.1, 0), (7.1, 4.45), (0, 4.5)], spouts=[((5.6, 0.1), (5.6, -0.4))])
    for i in range(9):
        vial(b, 1.65 + 0.19 * i, 1.38 + 0.1 * (i % 2), 0.9)
    r = b.rng
    for x, y, along in ((1.0, 3.2, 1.0), (6.0, 1.8, 1.6)):
        for z in (0.08, 0.56, 1.04):
            for i in range(int(along / 0.17)):
                if r.random() > 0.15:
                    vial(b, x + r.uniform(-0.05, 0.05), y - along / 2 + 0.1 + 0.17 * i, z, r.uniform(0.9, 1.5))
    for i in range(5):
        vial(b, 1.0 + 0.16 * i, 5.6, 0.7)
    put(b, (6.1, 9.6, "firewood", 90), (2.8, 9.9, "bucket"), (6.0, 5.4, "sack_b"), (0.95, 7.2, "jar_a"))


item("glass", glass_more, what=[(1.0, 3.2, "shelf@wood", dict(load="none")), (6.0, 1.8, "shelf@wood", dict(load="none"))], masonry=dict(style="field", name="wall"), views=[((-3.8, -6.0, 4.2), (3.6, 4.6, 0.9), 24), ((5.0, 1.0, 1.65), (1.4, 3.0, 0.9), 16, 70), ((5.6, 5.0, 1.7), (3.0, 9.2, 0.6), 19)])


# ------------------------------- 42. quarries, 43. lime kiln, 44. cup cave

def f_quarryface(b, lime):
    r = b.rng
    if lime:                                                               # blocks still in the bed, with a channel cut round each
        for i in range(6):
            x = 6.4 + 2.1 * i
            q = Polygon(b._rect(x, 9.35 + 0.06 * (i % 2), 1.75, 0.95, r.uniform(-1, 1)))
            prism(b.m["stone"], q, -0.2, 0.42 if i not in (2, 5) else 0.12, "limestone", (0.5,) * 3, ease=0.03, wob=0.012, rng=r, step=0.25)
            b.hit(q, 0, 0.42 if i not in (2, 5) else 0.12, "half-cut block")
    for x, y, w, h, t in ((4.0, 7.4, 2.4, .9, 6), (13.2, 7.6, 3.0, .9, 3)):  # a row of wedges driven in
        f = P.frame((x, y), t)
        for i in range(int(w / 0.28) - 1):
            q = f(-w / 2 + 0.28 * (i + 1), 0)
            P.plank(b.m["fittings"], (q[0], q[1], h - 0.06), (q[0], q[1], h + 0.045), 0.045, 0.022, r, (0.1, 0.09, 0.085), "iron")
    put(b, (6.0, 7.2, "mason_hammer", 20), (3.2, 3.9, "mason_square", 0, 1, 0.7), (3.9, 3.9, "chisel", 30, 1, 0.7), (4.3, 3.85, "mallet", 0, 1, 0.7), (2.6, 2.8, "water_skin"), (15.4, 7.0, "stone_chips"), (11.0, 7.0, "stone_chips"), (4.8, 2.6, "sitting_stone"), (18.8, 7.6, "carry_basket", 0, 1.2))


def k_face(mat):
    def f(b, s):
        """One step of the quarry: a straight-cut face, square ledges, rough on the far side."""
        n = len(b.m["stone"].V)
        r = b.rng
        q = s.q.buffer(0.001)
        z = max(-0.15, s.z1 - 1.75)
        prism(b.m["stone"], q, z, s.z1, mat, (0.5 * r.uniform(0.9, 1.08),) * 3, ease=0.07, wob=0.05, rng=r, step=0.38)
        x0, y0, x1, y1 = q.bounds
        X = x0 + 0.4                                                       # tool-cut joints: the ghosts of blocks taken out
        while X < x1 - 1:
            w = r.uniform(1.0, 2.2)
            cut = q.intersection(box(X, y0 - 1, X + w, y1)).exterior if False else None
            X += w
        b.hit(q, 0, s.z1, "quarry face")
    return f


def k_lsblock(b, s):
    prism(b.m["stone"], s.q, -0.05, s.z1, "limestone", (0.5 * b.rng.uniform(0.92, 1.08),) * 3, ease=0.035, wob=0.012, rng=b.rng, step=0.3)
    b.hit(s.q, 0, s.z1, "block")


def k_quarrysledge(b, s):
    f = P.frame((s.x, s.y), s.turn)
    for v in (-0.38, 0.38):
        P.plank(b.m["wood"], f(-s.w / 2, v, 0.08), f(s.w / 2, v, 0.08), 0.13, 0.16, b.rng, P.WOOD, "timber", ease=0.02)
    for u in (-0.8, -0.25, 0.3, 0.85):
        P.plank(b.m["wood"], f(u, -0.52, 0.2), f(u, 0.52, 0.2), 0.16, 0.07, b.rng, P.WOOD, "timber", ease=0.012)
    P.bar(b.m["fittings"], [f(s.w / 2, -0.38, 0.12), f(s.w / 2 + 0.9, 0, 0.03), f(s.w / 2 + 1.9, 0.2, 0.02)], 0.017, b.rng, (0.42, 0.33, 0.2), "palm_rope", 6)
    b.hit(s.q, 0, 0.24, "sledge")


for k, mat, lime in (("quarry1", "basalt", False), ("quarry2", "limestone", True)):
    d = dict(WORK, rock=lambda b, s, f=k_face(mat), mat=mat: f(b, s) if s.w > 5 else (P.heap(b.m["stone"], (s.x, s.y), s.r, s.z1, mat, (0.5,) * 3, b.rng, 420, (0.05, 0.16)), b.heap_hit(s.x, s.y, s.r, s.z1, "chips")))
    if lime:
        d["block"] = k_lsblock
    item(k, None, default=d, what=[(10.2, 2.6, "quarrysledge@wood")], views=[((-4.0, -8.0, 6.0), (12, 8, 1.0), 24), ((10.0, 3.6, 1.7), (15.6, 11, 1.4), 22), ((22.0, 4.4, 1.7), (12.6, 9.6, 1.0), 22)])


def kiln_before(b):
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] in ("earth", "stone", "ash")}


def f_limekiln(b, at, r):
    """A pit lined with stone in the side of a bank, with a stoke hole at its foot."""
    x, y = at
    pit, ring = Point(x, y).buffer(r, 8), Point(x, y).buffer(r + 0.5, 8)
    lane = box(4.2, 3.0, 5.4, 5.45)
    hill = Polygon([(.4, 4.4), (3.6, 3.8), (6.2, 3.8), (9.6, 4.5), (9.7, 10.8), (.3, 10.8)])
    w = wobble(3.3, 0.08)
    full = hill.exterior

    def z(px, py):
        d = full.distance(Point(px, py))
        t = min(1, d / 2.6)
        return -0.08 + 2.5 * (t * (2 - t)) + w(px, py) * min(1, d)
    cheeks = [box(3.75, 3.7, 4.2, 5.7), box(5.4, 3.7, 5.85, 5.7)]
    surface(b.m["fittings"], hill, [ring.buffer(-0.1), lane, *cheeks], z, 0.22, "field")
    n = 7
    for i in range(n):
        lo, hi = 2.42 * i / n, 2.42 * (i + 1) / n
        g = hill.buffer(-2.6 * (1 - math.sqrt(1 - (i + 0.45) / n))).difference(unary_union([ring, lane, *cheeks]))
        b.hit(g, lo, hi, "bank")
    for c in cheeks:                                                       # stone cheeks hold the bank beside the stoke hole
        x0, _, x1, _ = c.bounds
        b.lay([(box(x0, 3.7, x1, 4.4), 0, 1.35), (box(x0, 4.4, x1, 5.0), 0, 1.95), (box(x0, 5.0, x1, 5.75).difference(ring), 0, 2.5)], style="dry", cap=0.4, name="cheek wall")
    hole = box(4.45, 5.0, 5.15, 6.4)
    b.lay([(ring.difference(pit), 0, 2.95)], [(hole, 0, 0.95), (box(4.15, 5.0, 5.45, 5.95), 0.95, 1.2)], style="squared", cap=0.45, name="kiln")
    prism(b.m["stone"], box(4.15, 5.12, 5.45, 5.85), 0.95, 1.2, "basalt_worn", (0.45,) * 3, ease=0.02)
    prism(b.m["fittings"], pit.buffer(0.05), -0.1, 0.03, "ash", (0.2,) * 3)
    prism(b.m["fittings"], pit.buffer(0.05), 1.3, 1.9, "limestone", (0.35,) * 3)
    k = b.rng
    for _ in range(150):                                                   # limestone stacked over the fire
        a, q = k.uniform(0, 6.3), r * 0.93 * math.sqrt(k.random())
        s = k.uniform(0.2, 0.42)
        b.mason.stone(b.m["stone"], (x + q * math.cos(a), y + q * math.sin(a), 1.9 + 0.55 * (1 - (q / r) ** 2) + k.uniform(-0.06, 0.06)), (math.cos(3 * a), math.sin(3 * a)), (s * 1.2, s, s * 0.8), "limestone", 25, pool=b.mason.boulders)
    b.hit(pit, 1.3, 2.5, "limestone")
    P.heap(b.m["fittings"], (4.8, 6.5), 0.75, 0.45, "ash", (0.04,) * 3, k, 160, (0.05, 0.2), bit_mat="bark")
    b.hit(hole, 0, 0.5, "embers")
    put(b, (6.4, 1.4, "wooden_fork", 20), (3.2, 2.2, "carry_basket", 0, 1.2), (2.9, 1.4, "winnowing_shovel", 10))


def k_quicklime(b, s):
    P.heap(b.m["fittings"], (s.x, s.y), s.r, s.z1, "limestone", (0.6, 0.6, 0.58), b.rng, 260, (0.05, 0.14))
    b.heap_hit(s.x, s.y, s.r, s.z1, "burnt lime")


item("limekiln", None, before=kiln_before, what=[(8.0, 1.6, "firewood"), (2.0, 1.8, "quicklime@white")], views=[((-3.0, -5.4, 3.0), (5, 6, 1.0), 25), ((4.9, 1.2, 1.7), (4.8, 6.4, 0.9), 24), ((10.6, 3.0, 5.4), (4.8, 7.2, 2.0), 24)])


def f_cups(b, lathe, heaps):
    """Stone cups and jars turned on a lathe: chalk cores, chips and finished ware."""
    r, m = b.rng, b.m["fittings"]
    for x, y in heaps:
        for _ in range(70):
            a, q = r.uniform(0, 6.3), 0.7 * math.sqrt(r.random())
            h, k = r.uniform(0.05, 0.1), r.uniform(0.028, 0.05)
            c = np.array([x + q * math.cos(a), y + q * math.sin(a), 0.42 * max(0, 1 - (q / 0.8) ** 1.7) + 0.03])
            d = np.array([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.4)])
            d *= h / 2 / np.linalg.norm(d)
            P.bar(m, [c - d, c + d], [k, k * 0.8], r, (0.62, 0.59, 0.52), "chalkstone", 9)
    x, y = lathe
    for v in (-0.52, 0.5):                                                 # head and tail posts, the spindle, the bow
        P.plank(b.m["wood"], (x, y + v, 0.75), (x, y + v, 1.2), 0.12, 0.09, r, P.WOOD, "timber", up=(1, 0, 0))
    P.bar(b.m["wood"], [(x, y - 0.56, 1.05), (x, y + 0.1, 1.05)], 0.03, r, P.NEWWOOD, "wood", 10)
    P.bar(m, [(x, y + 0.1, 1.05), (x, y + 0.3, 1.05)], [0.06, 0.055], r, (0.62, 0.59, 0.52), "chalkstone", 16)
    P.bar(m, [(x, y + 0.3, 1.05), (x, y + 0.5, 1.05)], 0.012, r, (0.1, 0.09, 0.085), "iron", 6)
    b.hit(box(x - 0.1, y - 0.6, x + 0.1, y + 0.6), 0.75, 1.2, "lathe")
    for i in range(11):
        px, py, z = (2.6 + 0.05 * (i % 2), 4.95 + 0.17 * (i % 6), 0.4) if i < 6 else (5.0 + 0.24 * (i - 6), 10.2, 0)
        mug(b, px, py, z, 1.0 if i < 6 else 1.7)
    put(b, (9.0, 6.7, "bow_drill"), (8.6, 5.0, "chisel"), (8.3, 6.6, "stool"), (2.4, 7.9, "carry_basket"))


def mug(b, x, y, z, k=1.0):
    c = b.rng.uniform(0.56, 0.66)
    P.turned(b.m["fittings"], [(0, 0), (0.045 * k, 0), (0.05 * k, 0.01 * k), (0.052 * k, 0.11 * k), (0.044 * k, 0.112 * k), (0.041 * k, 0.02 * k), (0, 0.018 * k)], (x, y, z), 14, "chalkstone", (c, c * 0.95, c * 0.85), b.rng)


def cup_more(b):
    outer = [(.3, 3.2), (4.0, 2.4), (8.0, 2.6), (11.7, 3.4), (11.6, 11.7), (.4, 11.7)]
    room = [(4.9, 1.8), (7.2, 1.8), (7.3, 4.0), (9.8, 4.2), (10.2, 7.4), (8.0, 8.0), (7.8, 10.4), (4.6, 10.6), (4.4, 8.4), (1.9, 8.2), (1.8, 5.0), (4.8, 4.2)]
    cave(b, outer, [(room, 2.4)], 3.7, "chalkstone", inside=0.05, floor="chalkstone")
    m = b.m["fittings"]
    crags(b, (0.7, 3.2, 2.4, 2.0), (3.4, 2.7, 1.8, 1.1), (9.4, 2.9, 2.2, 1.8), (11.6, 3.8, 2.2, 2.7), (0.4, 7.2, 2.0, 2.7), (11.7, 7.8, 2.0, 1.9), (0.8, 11.4, 2.6, 2.1), (6.4, 11.7, 3.0, 2.5), (11.2, 11.4, 2.6, 2.9), mat="chalkstone")
    P.turned(m, [(0.05, 0), (0.06, 0.02), (0.05, 0.035), (0, 0.035)], (9.3, 7.3, 0.0), 12, "terracotta", (0.5,) * 3, b.rng)


item("cupcave", cup_more, before=carved, what=[(3.0, 7.2, "chalk@white"), (6.2, 9.7, "chalk@white"), (2.4, 1.4, "chalk@white")], views=[((1.0, -5.0, 2.4), (6.2, 4, 1.2), 25), ((6.0, 3.6, 1.65), (9.0, 6.4, 0.7), 15, 90), ((6.6, 6.0, 1.65), (3.0, 7.0, 0.4), 15, 90)])


def k_chalk(b, s):
    P.heap(b.m["fittings"], (s.x, s.y), s.r, s.z1, "chalkstone", (0.58, 0.55, 0.48), b.rng, 240, (0.02, 0.07))
    b.heap_hit(s.x, s.y, s.r, s.z1, "chalk waste")


# ---------------------------------------------------- 45. shops, 46. markets

def shutters(b, x, y, n=4, turn=0):
    """The boards that close the shop at night, stood against the wall."""
    f = P.frame((x, y), turn)
    for i in range(n):
        P.plank(b.m["wood"], f(0.1 + 0.06 * i, 0.02 * i, 0), f(0.18 + 0.06 * i, 0.12, 2.1), 0.42, 0.035, b.rng, P.GREYWOOD, up=f(1, 0) - f(0, 0))
    b.hit(Polygon([f(a, c)[:2] for a, c in ((0.02, -0.22), (0.5, -0.22), (0.5, 0.34), (0.02, 0.34))]), 0, 2.1, "shutters")


def shop_more(roman, extra, shut=False):
    def more(b):
        house(b, 3.0, [(2.0, 0.3)], [(2.0, 4.9, 0)], roman, spouts=[((3.4, 0.0), (3.4, -0.4))], coat=3.0 if roman else None)
        if shut:
            for i in range(9):
                P.plank(b.m["wood"], (0.9 + 0.275 * i, 0.3, 0.02), (0.9 + 0.275 * i, 0.3, 1.9), 0.262, 0.04, b.rng, P.GREYWOOD, up=(0, 1, 0))
        else:
            shutters(b, 3.0, 0.92, 4)
        extra(b)
    return more


def cloth_goods(b):
    r = b.rng
    names = ["roll_a", "roll_b", "roll_blue", "roll_gold", "roll_red", "roll_nat", "fold_blue", "fold_red", "fold_gold", "fold_nat"]
    for z in (0.1, 0.55, 1.0):
        for i in range(6):
            n = r.choice(names[6:])
            b.prop(n, 0.85, 1.95 + 0.42 * i, z, 90, 0.9, solid=False)
    put(b, (1.05, 0.9, "fold_red", 0, 1, 0.85), (1.6, 0.9, "fold_blue", 0, 1, 0.85), (2.4, 4.3, "fold_gold", 0, 1, 0.8), (2.9, 4.3, "fold_nat", 0, 1, 0.8), (3.2, 2.0, "wool_basket"))
    for i, c in enumerate(DYES[:3]):
        from types import SimpleNamespace as NS
        from .catalog_kit import k_hang
        q = box(3.42, 2.6 + 0.62 * i, 3.5, 3.14 + 0.62 * i)
        k_hang(b, NS(x=3.44, y=2.87 + 0.6 * i, w=0.54, d=0.05, turn=90, z0=1.0, z1=2.0, q=q), c)
    P.bar(b.m["wood"], [(3.44, 2.4, 2.01), (3.44, 4.5, 2.01)], 0.022, r, P.WOOD, "wood", 7)


SHOP = lambda *w: [((-2.8, -5.0, 2.2), (2.0, 1.4, 1.3), 25), ((3.0, 0.5, 1.65), (1.5, 4.0, 0.9), 15, 60)]
item("shop1", shop_more(False, cloth_goods), what=[(.85, 3.0, "shelf@wood", dict(load="none")), (2.6, 4.3, "tableish@cloth")], masonry=dict(style="field", name="wall"), views=SHOP())


def k_tableish(b, s):
    from .catalog import k_wood
    k_wood(b, s)


item("shop2", shop_more(False, lambda b: put(b, (1.0, 0.95, "pot_b", 0, 1, 0.8), (1.4, 0.9, "jug", 0, 1, 0.8), (1.7, 1.0, "bowl_wide", 0, 1, 0.8), (3.2, 2.8, "jar_a"), (3.2, 2.2, "pot_b"), (1.5, 2.6, "pot_b"), (1.45, 3.1, "bowl_wide"), (0.4 + 0.5, -0.6, "jar_b"), (0.5, -0.5, "jar_a"))), what=[(1.3, .95, "counter_top@block")], masonry=dict(style="field", name="wall"), views=SHOP())


def food(b):
    P.heap(b.m["fittings"], (3.0, 4.2), 0.2, 0.1, "ash", (0.04,) * 3, b.rng)
    put(b, (3.0, 4.2, "pot_b", 0, 1, 0.86), (3.2, 2.2, "jar_a"), (3.2, 2.8, "jar_a"), (3.25, 3.3, "firewood", 90, 0.8), (1.7, 0.95, "bowl_a", 0, 1, 0.95), (1.45, 1.1, "cup_a", 0, 1, 0.95))


def k_jarcounter(b, s):
    """A stone counter with big jars sunk in it, their mouths in the top."""
    n = max(2, int(s.w / 0.48))
    f = P.frame((s.x, s.y), s.turn)
    C = [f((-0.5 + (i + 0.5) / n) * s.w, 0)[:2] for i in range(n)]
    H = unary_union([Point(*c).buffer(0.15, 8) for c in C])
    b.lay([(s.q, 0, s.z1 - 0.1)], style="squared", cap="none", name="counter")
    prism(b.m["stone"], s.q.buffer(0.04, join_style="mitre").difference(H), s.z1 - 0.1, s.z1, "basalt_worn", (0.55,) * 3, ease=0.02)
    b.hit(s.q.buffer(0.04), s.z1 - 0.1, s.z1, "counter")
    for i, c in enumerate(C):
        P.turned(b.m["fittings"], [(0.15, s.z1 - 0.08), (0.17, s.z1 + 0.015), (0.145, s.z1 + 0.02), (0.125, s.z1 - 0.09), (0, s.z1 - 0.092)], (*c, 0), 22, "terracotta", (0.5,) * 3, b.rng)
        P.turned(b.m["fittings"], [(0.13, s.z1 - 0.05), (0, s.z1 - 0.045)], (*c, 0), 18, ("produce", "grain", "oil", "liquid")[i % 4], ((0.07, 0.05, 0.05), (0.5, 0.36, 0.18), (0.17, 0.14, 0.03), (0.12, 0.02, 0.03))[i % 4], b.rng)


item("shop3", shop_more(True, food), roman=True, what=[(1.35, .95, "jarcounter@stone"), (.9, 2.4, "jarcounter@stone")], views=SHOP())
item("shop4", shop_more(True, lambda b: put(b, (1.1, 1.1, "adze", 20, 1, 0.8), (1.7, 1.15, "mallet", 0, 1, 0.8), (1.4, 0.95, "chisel_b", 0, 1, 0.8), (1.5, 2.6, "shavings"), (3.1, 2.4, "leaning_boards"), (3.0, 3.6, "stool_new"))), roman=True, load="tools", what=[(2.0, 4.35, "shelf@wood", dict(load="tools"))], views=SHOP())
item("shop5", shop_more(False, lambda b: put(b, (2.4, 3.0, "broom"), (1.6, 4.0, "mended_bowl"))), masonry=dict(style="field", name="wall"), views=SHOP())
for k in ("shop1", "shop2", "shop3", "shop4", "shop5"):
    CATALOG[k].pop("load", None)


def big_pave(size=0.72):
    return lambda b, s: k_pave(b, s, size=size)


STALL = dict(WORK, wood=DEFAULT["wood"], cloth=DEFAULT["cloth"], pave=big_pave())
item("market1", lambda b: put(b, (6.0, 31.0, "jar_a"), (40.0, 31.0, "sack_b"), (2.0, 30.0, "carry_basket", 0, 1.2)), default=STALL, views=[((-6, -9, 10), (18, 14, 0.4), 24), ((21, 11.6, 1.7), (30, 19, 1.0), 22), ((22.4, 34, 2.4), (20, 16, 0.6), 22)])


def market_more(W, D):
    def more(b):
        prism(b.m["stone"], box(1.6, D - 3.95, W - 1.6, D - 3.25), 3.6, 4.0, "basalt_worn", (0.5,) * 3, ease=0.015)
        b.hit(box(1.6, D - 3.95, W - 1.6, D - 3.25), 3.6, 4.0, "architrave")
        slab_roof(b, box(1.6, D - 4.0, W - 1.6, D - 0.3), 4.0, 4.34)
        from .catalog_farm import PAINTED, tall
        b.coat(box(0, D - 3, W, D - 0.6), tall(PAINTED, 3.95))
        put(b, (4.4, D - 1.4, "jar_a"), (4.9, D - 1.3, "jar_a"), (W - 6, D - 1.5, "sack_b"), (W - 2.6, D * 0.45 + 1.8, "water_skin"))
    return more


for k, W, D in (("market2", 30, 22), ("market3", 25, 14)):
    item(k, market_more(W, D), roman=True, default=dict(STALL, earth=k_skip), what=[(W - 2.0, D * .45, "bench@bench")], views=[((-5, -8, 7), (W / 2, D * .6, 0.8), 24), ((2.0, D - 2.2, 1.7), (W, D - 2.4, 1.8), 18), ((W - 5, D * .6, 1.7), (W * .3, D - 1.6, 1.6), 20)])
item("market4", lambda b: put(b, (12.6, 9.0, "carry_basket", 0, 1.2), (7.2, 8.4, "sack_b"), (13.0, 3.4, "jar_a")), default=STALL, views=[((-4, -7, 5), (10, 9, 0.6), 24), ((10, 1.4, 1.7), (12, 11, 1.0), 22)])
