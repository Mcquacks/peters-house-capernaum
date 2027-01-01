"""Group 8 of the plans: Greek and Roman buildings, and the rule and law of the towns.

All but the toll post are built the Roman way (see DECISIONS.md): straight
walls and square corners, even courses of squared basalt, white lime outside,
red bands inside, flat roofs, high barred windows."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .catalog import DEFAULT, k_skip
from .catalog_faith import INN, girders, k_beds, k_sbench, k_whitebench
from .catalog_farm import LIME, PAINTED, tall
from .catalog_kit import WORK, arch, boards, column, entablature, gable, guard, house, k_block, k_low, k_rim, k_stones, leaves, limeblocks, merlons, pile, put, shrub, slab_roof, tiles, vault
from .catalog_work import ROMAN, item
from .masonry import polys, prism

R, W = PAINTED[0][2:], PAINTED[1][2:]


def on(z0, mat="basalt_worn", top=None, short=False):
    """The columns of a plan, standing at a height."""
    def f(b, s):
        if s.n >= 14 and s.r < 0.5 and s.z1 > 1.2 + (0 if short else 0.6):
            z = z0(s) if callable(z0) else z0
            t = (top(s) if callable(top) else top) or s.z1
            return column(b, s.x, s.y, s.r, z, t, mat, capital=t > 3)
        if s.n >= 14 and short and s.r < 0.5:
            return column(b, s.x, s.y, s.r, z0, max(s.z1, z0 + 0.5), mat, capital=False)
        k_stones(b, s)
    return f


def k_podium(b, s, mat="limestone", size=1.0):
    """One step of a base: smooth stones where it shows, laid round whatever stands on it."""
    up = [Polygon(q["pts"]).buffer(0) for q in b.p.shapes if q["col"] == s.col and q["z1"] > s.z1 + 0.01 and s.q.buffer(0.01).contains(Polygon(q["pts"]).buffer(0))]
    ring = s.q.difference(unary_union(up).buffer(-0.25, join_style="mitre")) if up else s.q
    x0, y0, x1, y1 = s.q.bounds
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    z = max(0.0, s.z1 - 0.32)
    for i in range(nx):
        for j in range(ny):
            for g in polys(box(x0 + (x1 - x0) * i / nx + 0.003, y0 + (y1 - y0) * j / ny + 0.003, x0 + (x1 - x0) * (i + 1) / nx - 0.003, y0 + (y1 - y0) * (j + 1) / ny - 0.003).intersection(ring)):
                if g.area > 0.01:
                    prism(b.m["stone"], g, z, s.z1, mat, (0.5 * b.rng.uniform(0.9, 1.08),) * 3, ease=0.015)
    if z > 0.02:
        prism(b.m["stone"], s.q.buffer(-0.03), -0.05, z, mat)
    b.hit(s.q, 0, s.z1, "base")


COURT = lambda size=0.85: (lambda b, s: DEFAULT["pave"](b, s, size=size))
CITY = dict(INN, bench=k_sbench, stone=on(0.0), pave=COURT(), low=k_podium, water=k_skip)


def limed(b, out, top, inside=None, z0=0.0):
    """White outside, painted within."""
    b.coat(out.buffer(2.5).difference(out.buffer(-0.12, join_style="mitre")), tall(LIME, top))
    b.coat(inside or out.buffer(-0.12, join_style="mitre"), tall(PAINTED, top))


# ------------------------------------------------------------ 54, 55. temples

def temple1_more(b):
    b.door((12.0, 0.3), head=2.7, beam=0.3)
    leaves(b, (10.7, 0.62), (13.3, 0.62), 2.65, 92)
    b.door((12.0, 19.6), head=4.6, beam=0.4)
    leaves(b, (11.0, 20.05), (13.0, 20.05), 4.55, 92)
    for q in (box(6.3, 13.75, 17.7, 14.65), box(6.3, 14.65, 7.25, 19.2), box(16.75, 14.65, 17.7, 19.2)):
        entablature(b, q, 7.2, 7.85)
    b.walls.append((box(6.2, 19.2, 17.8, 33.2).difference(box(7.0, 20.0, 17.0, 32.4)), 7.2, 7.85))
    gable(b, 6.2, 13.7, 17.8, 33.2, 7.95, 1.9, "y", 0.5)
    b.coat(box(5.5, 18.5, 18.5, 34).difference(box(6.75, 19.75, 17.25, 32.65)), [(1.2, 7.85, *W)])
    b.coat(box(6.75, 19.75, 17.25, 32.65), [(1.2, 2.9, *R), (2.9, 2.96, *W), (2.96, 3.0, *R), (3.0, 7.85, *W)])
    limed(b, box(0.0, 0.0, 24.0, 36.3), 3.4, box(0.12, 0.12, 23.88, 36.18).difference(box(5.5, 18.5, 18.5, 34)))
    tiles(b, box(7.05, 20.05, 16.95, 32.35), 1.215, 0.9)
    figure(b, 12, 30.6, 2.2, 1.35)
    for i in range(3):                                                     # steps between the big ones at the front
        prism(b.m["stone"], box(10.2, 11.9 + 0.3 * i, 13.8, 13.4), 0.0, 0.15 + 0.3 * i, "limestone", ease=0.012)
    b.hit(box(10.2, 11.9, 13.8, 12.2), 0, 0.15, "steps")
    P.heap(b.m["fittings"], (12, 6.6), 0.8, 0.12, "ash", (0.06,) * 3, b.rng, 60, (0.05, 0.16), squash=(1.3, 0.8), z=1.1)
    put(b, (9.2, 5.6, "jar_a"), (14.6, 5.4, "firewood"), (22.6, 2.0, "jar_a"), (22.6, 2.7, "jar_a"))


def figure(b, x, y, z, k=1.0, turn=180):
    """A robed stone figure, kept plain: our own simple shape, with no face cut."""
    f = P.frame((x, y, z), turn)
    m = b.m["stone"]
    pr = [(0, 0), (0.24, 0), (0.25, 0.05), (0.215, 0.35), (0.19, 0.75), (0.185, 1.0), (0.215, 1.2), (0.225, 1.36), (0.18, 1.46), (0.075, 1.52), (0.066, 1.58), (0.098, 1.66), (0.105, 1.74), (0.085, 1.83), (0.04, 1.875), (0, 1.88)]
    P.turned(m, [(a * k, h * k) for a, h in pr], (x, y, z), 40, "limestone", (0.52,) * 3, b.rng, 0.0, squash=(1.0, 0.72))
    for i in range(9):                                                     # the folds of the robe
        a = math.radians(200 + 17.5 * i)
        P.bar(m, [f(math.cos(a) * r * k, math.sin(a) * r * 0.72 * k, h * k) for r, h in ((0.246, 0.05), (0.213, 0.4), (0.19, 0.8), (0.19, 1.05))], 0.017 * k, b.rng, (0.52,) * 3, "limestone", 6)
    P.bar(m, [f(0.2 * k, 0, 1.36 * k), f(0.25 * k, -0.05 * k, 1.08 * k), f(0.16 * k, -0.24 * k, 1.0 * k)], [0.062 * k, 0.042 * k], b.rng, (0.52,) * 3, "limestone", 10)
    P.bar(m, [f(-0.2 * k, 0, 1.36 * k), f(-0.27 * k, -0.02 * k, 1.05 * k), f(-0.2 * k, -0.1 * k, 0.8 * k)], [0.062 * k, 0.042 * k], b.rng, (0.52,) * 3, "limestone", 10)
    P.bar(m, [f(0.2 * k, -0.02 * k, 1.42 * k), f(0.02 * k, -0.19 * k, 1.22 * k), f(-0.19 * k, -0.12 * k, 0.95 * k), f(-0.21 * k, 0.0, 0.7 * k)], 0.035 * k, b.rng, (0.52,) * 3, "limestone", 8)
    b.hit(Point(x, y).buffer(0.26 * k, 4), z, z + 1.88 * k, "statue")


item("temple1", temple1_more, default=dict(CITY, stone=on(1.2, "limestone")), roman=True, what=[(12, 6.6, "altar@stone"), (12, 30.6, "statuebase@stone")], goals={"porch": (12, 16, 1.2), "inner room": (12, 26, 1.2)},
     views=[((-13, -17, 12), (12, 18, 2.5), 24), ((12, 2.0, 1.75), (12, 20, 4.2), 20), ((9.0, 21.0, 2.9), (13.0, 31, 3.2), 15, 300), ((21.5, 34.5, 2.2), (10, 16, 5), 18)])


def k_altar(b, s):
    """A great altar of squared stone with a lip round its top."""
    b.lay([(s.q, 0, s.z1 - 0.18)], style="roman", cap="none", name="altar")
    prism(b.m["stone"], s.q.buffer(0.12, join_style="mitre"), -0.05, 0.16, "limestone", ease=0.02)
    prism(b.m["stone"], s.q.buffer(0.1, join_style="mitre"), s.z1 - 0.18, s.z1, "limestone", ease=0.03)
    b.hit(s.q.buffer(0.1), s.z1 - 0.18, s.z1, "altar")


def k_statuebase(b, s):
    for g, a, c in ((0.08, 0, 0.18), (0, 0.18, 0.85), (0.08, 0.85, 1.0)):
        h = s.z1 - s.z0
        prism(b.m["stone"], s.q.buffer(g - 0.08, join_style="mitre"), s.z0 + a * h, s.z0 + c * h, "limestone", ease=0.015)
    b.hit(s.q, s.z0, s.z1, "statue base")


def temple2_more(b):
    b.door((7.4, 3.0), head=3.0, beam=0.35)
    b.door((3.2, 3.0), head=3.2, beam=0.35)
    leaves(b, (3.62, 2.25), (3.62, 3.75), 3.15, 92)
    for x in (0.9, 19.7):
        entablature(b, box(x - 0.42, 0.7, x + 0.42, 5.3), 6.0, 6.55)
    for y in (0.05, 5.15):
        entablature(b, box(0.48, y, 2.8, y + 0.8), 6.0, 6.55)
        entablature(b, box(18.0, y, 20.12, y + 0.8), 6.0, 6.55)
    b.walls.append((box(2.8, 0.05, 18.0, 5.95).difference(box(3.6, 0.85, 17.2, 5.15)), 6.0, 6.55))
    gable(b, 0.48, 0.05, 20.12, 5.95, 6.65, 1.15, "x", 0.45)
    b.coat(box(2, -1, 18.7, 7).difference(box(3.3, 0.6, 17.5, 5.4)), [(0.6, 6.55, *W)])
    b.coat(box(3.3, 0.6, 17.5, 5.4), [(0.6, 2.2, *R), (2.2, 2.26, *W), (2.26, 2.3, *R), (2.3, 6.55, *W)])
    tiles(b, box(7.85, 0.88, 17.15, 5.12), 0.615, 0.62)
    figure(b, 16.2, 3.0, 1.5, 1.1, 90)
    put(b, (8.4, 1.3, "jar_a", 0, 1, 0.6), (3.0, -2.0, "bowl_wide", 0, 1, 0.9))


item("temple2", temple2_more, default=dict(CITY, stone=on(0.6, "limestone")), roman=True, what=[(16.2, 3, "statuebase@stone"), (3.0, -2, "smallaltar@block")], goals={"porch floor": (1.9, 3, 0.6), "main room": (12, 3, 0.6)},
     views=[((-9, -11, 5), (9, 3, 2.6), 24), ((-3.5, 3.0, 1.8), (6, 3, 3.0), 18), ((8.4, 1.6, 2.3), (15.8, 3.6, 2.4), 14, 200)])


def f_niche(b, at):
    """The hollow in the first shrine; shrine1_more cuts it."""


def k_smallaltar(b, s):
    """A waist-high altar with a hollow for the fire."""
    m = b.m["stone"]
    z0 = max(0.0, s.z0)
    h = s.z1 - z0
    prism(m, s.q.buffer(0.05, join_style="mitre"), z0 - 0.02, z0 + 0.14 * h, "limestone", ease=0.015)
    prism(m, s.q.buffer(-0.02, join_style="mitre"), z0 + 0.14 * h, z0 + 0.82 * h, "limestone", ease=0.012)
    H = Point(s.x, s.y).buffer(min(s.w, s.d) * 0.3, 8)
    prism(m, s.q.buffer(0.05, join_style="mitre").difference(H), z0 + 0.82 * h, s.z1, "limestone", ease=0.012)
    prism(b.m["fittings"], H, z0 + 0.8 * h, s.z1 - 0.06, "ash", (0.05,) * 3)
    for y in (-1, 1):                                                      # a rolled edge at either side
        f = P.frame((s.x, s.y), s.turn)
        P.bar(m, [f(y * s.w * 0.44, -s.d / 2, s.z1 + 0.02), f(y * s.w * 0.44, s.d / 2, s.z1 + 0.02)], 0.05, b.rng, (0.5,) * 3, "limestone", 12)
    b.hit(s.q.buffer(0.05), z0, s.z1, "altar")


def temple3_more(b):
    r = b.rng
    for x in (5, 8, 11):                                                   # the scaffold's inner poles and ties
        P.bar(b.m["wood"], [(x, 6.75, 0.3), (x, 6.75, 3.4)], 0.055, r, P.WOOD, "wood", 8)
        b.hit(Point(x, 6.75).buffer(0.06, 2), 0.3, 3.4, "scaffold pole")
        P.bar(b.m["wood"], [(x, 6.6, 1.76), (x, 7.6, 1.76)], 0.04, r, P.WOOD, "wood", 7)
    for y in (6.75, 7.25):
        P.bar(b.m["wood"], [(4.6, y, 1.7), (11.4, y, 1.7)], 0.04, r, P.WOOD, "wood", 7)
        P.bar(b.m["wood"], [(4.6, y, 3.2), (11.4, y, 3.2)], 0.035, r, P.WOOD, "wood", 7)
    P.ladder(b.m["wood"], (12.0, 7.5, 0), (11.3, 7.2, 2.1), 0.4, (0.4, -0.9), r)
    b.hit(LineString([(12.0, 7.5), (11.3, 7.2)]).buffer(0.15), 0, 1.9, "ladder")
    for i, (x, y) in enumerate(((20.9, 7.6), (20.7, 9.0))):
        P.turned(b.m["stone"], [(0, 0), (0.38, 0), (0.385, 0.02), (0.38, 0.68), (0.36, 0.7), (0, 0.7)], (x, y), 36, "limestone", (0.5,) * 3, r)
        b.hit(Point(x, y).buffer(0.38, 5), 0, 0.7, "column drum")
    put(b, (13.6, 8.4, "mason_square", 0, 1, 0.0), (12.8, 8.7, "mason_hammer"), (2.0, 8.4, "carry_basket", 0, 1.2), (17.6, 7.8, "stone_chips"), (0.6, 8.6, "timber_stack"), (12.4, -2.0, "rope_coil", 0, 1.4), (17.6, -2.0, "bucket"))
    for y in (2.25, 3.75):
        pass


item("temple3", temple3_more, default=dict(CITY, stone=on(0.6, "limestone", short=True)), roman=True, what=[(8, 7.25, "scaffold@wood"), (20.9, 8.2, "skip@block")],
     views=[((-9, -11, 5), (9, 3, 0.9), 24), ((22.5, 11.5, 3.4), (9, 4.6, 0.9), 22)])


def k_scaffold(b, s):
    boards(b, s.q, s.z1, along=(1, 0), t=0.045, w=0.2, rgb=P.GREYWOOD, name="scaffold")


# --------------------------------------------------------------- 56. shrines

def shrine1_more(b):
    """A pillar with a little arched niche in its face."""
    m = b.m["stone"]
    from .catalog_kit import on_wall
    q = box(1.55, 2.15, 2.45, 2.85)
    for a, z0, z1 in ((0.07, -0.05, 0.16), (0.0, 0.16, 0.85), (0.07, 1.42, 1.56), (0.0, 1.56, 1.68)):
        prism(m, q.buffer(a, join_style="mitre"), z0, z1, "limestone", ease=0.012)
    face = Polygon([(0, 0.85), (0.9, 0.85), (0.9, 1.42), (0, 1.42)])
    hole = Polygon([(0.27, 0.9), (0.63, 0.9), (0.63, 1.16), *[(0.45 + 0.18 * math.cos(t), 1.16 + 0.18 * math.sin(t)) for t in np.linspace(0.2, 2.94, 9)], (0.27, 1.16)])
    prism(on_wall(m, (1.55, 2.3), (1, 0), 0.3), face.difference(hole), 0, 0.3, "limestone")
    prism(m, box(1.55, 2.449, 2.45, 2.85), 0.85, 1.42, "limestone", (0.45,) * 3)
    b.hit(q, 0, 1.68, "shrine")
    prism(m, box(1.66, 1.84, 2.34, 2.16), 0.66, 0.74, "limestone", ease=0.012)
    prism(m, box(1.75, 1.95, 2.25, 2.16), -0.02, 0.66, "limestone", ease=0.012)
    b.hit(box(1.66, 1.84, 2.34, 2.16), 0, 0.74, "shelf")
    figure(b, 2.0, 2.33, 0.9, 0.2)
    put(b, (1.82, 1.98, "bowl_small", 0, 1, 0.74), (2.16, 1.98, "cup_a", 0, 1, 0.74))


def shrine3_more(b):
    m = b.m["stone"]
    prism(m, box(1.25, 2.02, 2.75, 3.18), 0.78, 0.86, "limestone", ease=0.015)
    for x in (1.5, 2.5):
        column(b, x, 2.22, 0.07, 0.86, 1.86, "limestone")
    prism(m, box(1.4, 2.72, 2.6, 3.05), 0.86, 1.86, "limestone")
    entablature(b, box(1.38, 2.1, 2.62, 3.08), 1.86, 2.0, out=0.05)
    q = Polygon([(1.32, 2.0), (2.68, 2.0), (2.0, 2.34)])
    from .catalog_kit import Warp
    prism(Warp(m, lambda V: np.column_stack([V[:, 0], 3.1 - V[:, 2], V[:, 1]])), q, 0, 1.06, "limestone")
    b.hit(box(1.38, 2.05, 2.62, 3.1), 0.8, 2.3, "shrine")
    figure(b, 2.0, 2.5, 0.86, 0.45)
    put(b, (1.72, 2.12, "bowl_small", 0, 1, 0.86), (2.75, 1.7, "jar_c"))


item("shrine1", shrine1_more, default=dict(CITY, stone=k_skip, low=k_skip), views=[((0.4, -1.0, 1.65), (2, 2.4, 0.9), 30), ((3.6, 0.9, 1.6), (2, 2.4, 0.95), 32)])
item("shrine2", lambda b: put(b, (3.0, 2.4, "jug"), (2.9, 2.8, "bowl_wide")), default=dict(CITY, block=k_smallaltar), views=[((0.3, -0.6, 1.65), (2, 2.3, 0.6), 30)])
item("shrine3", shrine3_more, default=dict(CITY, stone=k_skip, low=k_skip), what=[(2, 2.6, "shrinebase@stone")], views=[((0.3, -1.4, 1.65), (2, 2.6, 1.1), 28), ((4.4, 0.6, 1.8), (2, 2.6, 1.2), 28)])


def k_shrinebase(b, s):
    b.lay([(s.q, 0, s.z1 - 0.02)], style="roman", cap="none", name="shrine base")


# ------------------------------------------------------------- 57. toll post

def mudwalls(b, region):
    """Turn the walls inside a region into mud brick, on a foot of stones."""
    keep, mud = [], []
    for q, a, z in b.walls:
        (mud if q.centroid.within(region) else keep).append((q, a, z))
    b.walls = keep
    zs = sorted({0.0, 0.35, *[v for k in mud for v in k[1:]], *[v for o in b.openings for v in o[1:3]]})
    for z0, z1 in zip(zs, zs[1:]):
        z = (z0 + z1) / 2
        F = unary_union([k[0].buffer(0.003, join_style="mitre") for k in mud if k[1] < z < k[2]])
        cut = unary_union([o[0] for o in b.openings if o[1] < z < o[2]])
        F = F.difference(cut) if not cut.is_empty else F
        for g in polys(F):
            if z1 <= 0.351:
                b.lay([(g, 0, z1)], style="dry", cap=0.4, name="wall foot")
            else:
                P.mud_wall(b.m["plaster"], g, z0, z1, b.rng)
                b.hit(g, z0, z1, "wall")


def toll_more(b):
    b.door((3.85, 5.35), leaf=(0, 95))
    b.roof(2.6, rooms_in=[(1.0, 5.0), (6.9, 4.9), (6.9, 9.8), (0.9, 9.8)], spouts=[((6.7, 7.5), (7.15, 7.5))])
    b.window(6.45, 7.0, 90, 0.34, 1.5, 0.42)
    b.window(1.35, 7.2, 90, 0.34, 1.5, 0.42)
    mudwalls(b, box(0.8, 4.8, 7.1, 9.9))
    P.bar(b.m["wood"], [(8.2, 4.25, 1.0), (8.2, 0.3, 1.02)], [0.06, 0.045], b.rng, P.WOOD, "timber", 9)
    b.hit(box(8.13, 0.3, 8.27, 4.3), 0.9, 1.08, "bar")
    P.bar(b.m["wood"], [(8.2, 0.32, -0.2), (8.2, 0.32, 0.95)], 0.06, b.rng, P.WOOD, "timber", 8)
    put(b, (2.9, 4.6, "stool"), (4.6, 4.5, "table"), (5.9, 6.0, "chest", 90), (1.9, 6.4, "jar_a"), (5.2, 8.4, "bowl_a", 0, 1, 0.75), (14.4, 6.0, "straw_heap_low"), (8.8, 5.2, "firewood"))
    from .catalog_town import tablet, scales_stand
    tablet(b, 5.0, 8.35, 0.75, 10)


item("toll", toll_more, masonry=dict(style="dry", name="wall"), default=dict(WORK, earth=lambda b, s: DEFAULT["earth"](b, s) if False else road(b, s), reed=DEFAULT["reed"], cloth=k_beds), what=[(8.2, 2.1, "skip@wood")],
     views=[((-6, -8, 5), (8, 5, 0.8), 24), ((2.0, 1.2, 1.7), (8.6, 3.6, 0.9), 22), ((4.0, 5.9, 1.65), (3.6, 9.0, 0.7), 15, 60)])


def road(b, s):
    prism(b.m["fittings"], s.q, -0.02, 0.022, "lane_dirt", (0.5,) * 3)


# -------------------------------------------------------- 58. the city gates

def tower_top(b, x, y, r, z):
    c = [(x + (r - 0.24) * math.cos(a), y + (r - 0.24) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)]
    merlons(b, c, z)
    prism(b.m["stone"], Point(x, y).buffer(r + 0.1, 16), z - 0.32, z - 0.02, "basalt_worn", ease=0.03)


def gate1_more(b):
    H = 6.4
    vault(b, (-1.72, 4.3), (1.72, 4.3), 2.9, H, 3.5, ring=0.5)
    for s in (-1, 1):
        prism(b.m["stone"], box(min(s * 1.68, s * 2.5), 2.5, max(s * 1.68, s * 2.5), 6.1), -0.05, 2.9, "basalt_worn", (0.46,) * 3, ease=0.015)
        b.hit(box(min(s * 1.68, s * 2.5), 2.5, max(s * 1.68, s * 2.5), 6.1), 0, 2.9, "gate pier")
        tower_top(b, s * 5.6, 0, 3.5, 9.0)
        b.door((s * 5.8, 6.4), head=2.1, beam=0.3, leaf=(0, 92))
        q = box(min(s * 2.5, s * 8.5), 1.2, max(s * 2.5, s * 8.5), 6.0).difference(Point(s * 5.6, 0).buffer(3.5, 10))
        slab_roof(b, q.buffer(0.1), H - 0.35, H - 0.05, edge=False)
        merlons(b, [(s * 8.9, 3.0), (s * 8.9, 6.4), (s * 2.5, 6.4)], H)
        entablature(b, box(min(s * 1.9, s * 6.0), 8.68, max(s * 1.9, s * 6.0), 9.32), 4.4, 4.9)
        b.roman_window(s * 8.9, 4.6, 90, 0.4, 2.1, 0.6, bars=2)
        b.coat(box(min(s * 2.45, s * 8.55), 1.0, max(s * 2.45, s * 8.55), 6.05).difference(Point(s * 5.6, 0).buffer(3.4)), tall(PAINTED, 6.0))
    merlons(b, [(-2.4, 2.75), (2.4, 2.75)], H)
    leaves(b, (-1.68, 2.95), (1.68, 2.95), 2.85, 90, 0.1)
    put(b, (-7.4, 4.0, "table"), (-6.6, 4.1, "stool"), (-3.4, 5.5, "jar_a"), (3.6, 5.4, "chest"), (6.8, 4.3, "bed_mat_a", 90), (4.4, 11.0, "jar_a"))
    from .catalog_farm import helmet
    helmet(b, -7.4, 4.0, 0.62, 30) if False else None


GATE = dict(CITY, stone=on(0.0), wall=lambda b, s: b.done.add(-1) if s.z0 > 1 else DEFAULT["wall"](b, s), low=k_low)
item("gate1", gate1_more, default=GATE, roman=True, load="records", views=[((-9, -19, 3.0), (0.5, 2, 4.2), 24), ((0.2, -5.6, 1.75), (0, 10, 2.6), 17), ((8, 15.4, 3.6), (-2, 5, 2.6), 20), ((-3.4, 4.4, 1.7), (-8.4, 5.0, 1.0), 15, 90)])


def gate2_more(b):
    H = 6.2
    vault(b, (-1.52, 5.4), (1.52, 5.4), 2.8, H, 4.0, ring=0.48)
    for s in (-1, 1):
        q = box(min(s * 1.48, s * 1.95), 3.3, max(s * 1.48, s * 1.95), 7.5) if s > 0 else unary_union([box(-1.95, 3.3, -1.48, 5.35), box(-1.95, 6.65, -1.48, 7.5)])
        prism(b.m["stone"], q, -0.05, 2.8, "basalt_worn", (0.46,) * 3, ease=0.015) if s > 0 else [prism(b.m["stone"], g, -0.05, 2.8, "basalt_worn", (0.46,) * 3, ease=0.015) for g in polys(q)]
        b.hit(q, 0, 2.8, "gate pier")
    b.door((-1.9, 6.0), head=2.1, beam=0.3)
    c = Point(-5.8, 0)
    b.walls.append((c.buffer(4.0, 10).difference(c.buffer(2.4, 10)).intersection(Polygon([(-5.8, 0), *[(-5.8 + 6 * math.cos(math.radians(a)), 6 * math.sin(math.radians(a))) for a in (60, 73, 86)]])), 2.1, 9.0))
    prism(b.m["stone"], Polygon([(-5.8 + k * math.cos(math.radians(a)), k * math.sin(math.radians(a))) for k, a in ((2.45, 56), (3.95, 58), (3.95, 88), (2.45, 90))]), 1.85, 2.1, "basalt_worn", ease=0.012)
    b.hit(Polygon([(-5.8 + k * math.cos(math.radians(a)), k * math.sin(math.radians(a))) for k, a in ((2.45, 60), (3.95, 60), (3.95, 86), (2.45, 86))]), 1.85, 2.1, "lintel")
    q = c.buffer(2.7, 8)
    boards(b, q, 8.6, along=(1, 0), t=0.08, w=0.26, name="tower floor")
    P.beams(b.m["wood"], c.buffer(2.5, 8), 8.52, b.rng, 0.8, 0.2)
    tower_top(b, -5.8, 0, 4.0, 9.0)
    merlons(b, [(2.0, -2.2), (6.4, -2.2), (6.4, 2.2), (2.0, 2.2), (2.0, -2.2)], 8.0)
    slab_roof(b, box(-9.0, 1.2, -2.3, 7.1).difference(c.buffer(4.0, 10)).buffer(0.05), H - 0.35, H - 0.05, edge=False)
    merlons(b, [(-9.4, 2.4), (-9.4, 7.4), (1.9, 7.4)], H)
    b.roman_window(-9.4, 5.2, 90, 0.4, 2.1, 0.6, bars=2)
    b.roman_window(-5.4, 7.4, 0, 0.4, 2.1, 0.6, bars=2)
    b.coat(box(-9.05, 1.0, -2.25, 7.05).difference(c.buffer(3.9)), tall(PAINTED, 5.9))
    leaves(b, (-1.48, 3.8), (1.48, 3.8), 2.75, 90, 0.1)
    put(b, (-3.4, 6.4, "table"), (-4.0, 5.6, "stool"), (-8.4, 3.9, "jar_a"), (-6.4, -0.8, "sack_big"), (-6.9, 0.2, "jar_a"), (-5.2, -1.2, "firewood"))


item("gate2", gate2_more, default=GATE, roman=True, goals={"round tower": (-5.8, 0.3)}, views=[((8, -18, 3.0), (-1.5, 2, 4.2), 24), ((0.2, -5.0, 1.75), (0, 10, 2.6), 17), ((7, 15.5, 5), (-3, 5, 2.6), 21)])


# ----------------------------------------------- 59 to 61. jail, barracks, bank

def barred(b, a, c, h, hinge=None, deg=0):
    """A door of iron bars."""
    from .build import Mesh
    a, c = np.array(a, float), np.array(c, float)
    u, w = (c - a) / np.linalg.norm(c - a), np.linalg.norm(c - a)
    t = math.radians(deg)
    v = np.array([u[0] * math.cos(t) - u[1] * math.sin(t), u[0] * math.sin(t) + u[1] * math.cos(t)])
    m = Mesh()
    I = (0.1, 0.085, 0.075)
    n = max(4, round(w / 0.12))
    for i in range(n + 1):
        p = a + v * (0.03 + (w - 0.06) * i / n)
        P.bar(m, [(*p, 0.04), (*p, h)], 0.013 if 0 < i < n else 0.02, b.rng, I, "iron", 7)
    for z in (0.08, h * 0.5, h - 0.04):
        P.bar(m, [(*(a + v * 0.02), z), (*(a + v * (w - 0.02)), z)], 0.017, b.rng, I, "iron", 7)
    p = a + v * (w - 0.12)
    P.plank(m, (*p, h * 0.44), (*p, h * 0.56), 0.12, 0.05, b.rng, I, "iron", up=(-v[1], v[0], 0))
    b.leaves.append((m, a, deg))
    b.hit(LineString([a, a + v * w]).buffer(0.03, cap_style="flat"), 0, h, "barred door")


def jail_more(b):
    b.door((5.85, 0.35), head=2.1, beam=0.3, leaf=(0, 92))
    for x in (1.83, 4.23, 6.63):
        b.door((x, 3.6), head=2.1, beam=0.3)
    for i, x in enumerate((1.45, 3.85, 6.25)):
        barred(b, (x, 3.86), (x + 0.75, 3.86), 2.06, deg=94)
    b.roof(2.7, straight=True, spouts=[((2.0, 0.0), (2.0, -0.45)), ((7.0, 7.75), (7.0, 8.2))])
    for x in (1.55, 4.05, 6.6):
        b.roman_window(x, 7.4, 0, 0.35, 2.1, 0.3, bars=3)
    b.roman_window(2.4, 0.35, 0, 0.6, 1.8, 0.6, bars=4)
    limed(b, box(0.0, 0.0, 8.2, 7.75), 2.7, box(0.5, 0.5, 7.7, 3.5))
    for x in (1.0, 3.2, 5.8):                                              # rings and chains on the cell walls
        P.bar(b.m["fittings"], [(x + 0.07 * math.cos(t), 7.02, 0.9 + 0.07 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)], 0.011, b.rng, (0.1, 0.085, 0.075), "iron", 6)
        P.bar(b.m["fittings"], [(x, 7.0, 0.83), (x + 0.02, 6.95, 0.4), (x + 0.06, 6.85, 0.03), (x + 0.3, 6.6, 0.02)], 0.012, b.rng, (0.1, 0.085, 0.075), "iron", 5)
    from .catalog_town import tablet
    tablet(b, 1.3, 1.6, 0.75, 8)
    put(b, (2.0, 1.6, "jug", 0, 1, 0.75), (2.5, 4.3, "bucket"), (4.95, 4.3, "bucket"), (7.4, 4.3, "bucket"), (0.95, 3.1, "jar_a"), (7.3, 1.0, "chest"))


item("jail", jail_more, default=CITY, roman=True, views=[((-3.6, -6.6, 3.2), (4, 3.4, 1.0), 24), ((7.2, 2.6, 1.7), (1.6, 3.4, 1.1), 15, 90), ((4.1, 2.9, 1.6), (4.3, 6.8, 0.8), 15, 60)])


def barracks_more(b):
    H = 3.0
    b.door((12.5, 0.3), head=2.55, beam=0.3)
    leaves(b, (11.2, 0.62), (13.8, 0.62), 2.5, 92)
    for i in range(6):
        b.door((2.65 + 4.1 * i, 9.6), head=2.1, beam=0.3, leaf=(0, 92))
        b.roman_window(1.5 + 4.1 * i, 15.2, 0, 0.6, 1.8, 0.6, bars=3)
    for x in (5.2, 20.0):
        b.door((x, 3.35), head=2.1, beam=0.3)
    b.roof(H, rooms_in=[(-0.1, 9.3), (25.3, 9.3), (25.3, 15.6), (-0.1, 15.6)], straight=True, spouts=[((x, 9.35), (x, 8.9)) for x in (5.0, 12.6, 20.0)])
    for x0, x1 in ((-0.1, 5.45), (19.75, 25.3)):
        b.roof(H, rooms_in=box(x0, -0.1, x1, 6.6).exterior.coords, straight=True)
        b.roman_window((x0 + x1) / 2, 0.3, 0, 0.6, 1.8, 0.9, bars=3)
    limed(b, box(0, 0, 25.2, 15.5), H, unary_union([box(0.4, 0.4, 5.0, 6.1), box(20.2, 0.4, 24.8, 6.1), box(0.4, 9.7, 24.8, 15.1)]))
    r = b.rng
    for i in range(6):                                                     # each room's arms and kit
        x = 0.72 + 4.1 * i
        for k in range(3):
            P.spear(b.m["fittings"], (x + 0.12 * k, 10.0, 0.02), (x + 0.12 * k - 0.05, 9.9, 1.98), r)
        put(b, (3.9 + 4.1 * i, 10.5, "chest", 90), (1.4 + 4.1 * i, 11.9, "bed_mat_a", 0), (1.4 + 4.1 * i, 11.9, "blanket_b", 0, 1, 0.05), (1.0 + 4.1 * i, 13.1, "sandals", 20 * i))
    for k in range(3):
        P.shield(b.m["fittings"], (24.4, 1.2 + 0.75 * k, 0.01), (-1, 0), 0.13, r, (0.3, 0.05, 0.035), 0.58, 0.98)
        b.hit(box(24.2, 0.9 + 0.75 * k, 24.6, 1.5 + 0.75 * k), 0, 1.0, "shield")
    P.fire(b.m["fittings"], b.mason, (12.5, 5.2), 0.45, r)
    put(b, (6.2, 1.4, "jar_a"), (6.8, 1.3, "jar_a"), (18.6, 1.2, "firewood"), (18.4, 8.6, "water_trough"), (7.0, 8.6, "stone_bench"), (2.2, 5.2, "table"), (2.9, 4.6, "stool"), (22.0, 5.4, "chest"), (23.2, 5.5, "chest"))


item("barracks", barracks_more, default=dict(CITY, wood=lambda b, s: k_beds(b, s) if abs(s.z1 - .4) < .01 else WORK["wood"](b, s)), roman=True, what=[(12.5, 5.2, "skip@block")],
     views=[((-8, -13, 9), (12, 8, 0.6), 24), ((12.5, 1.8, 1.75), (10, 10, 1.4), 17), ((0.9, 10.4, 1.75), (3.6, 14.6, 0.6), 14, 80), ((20.6, 5.6, 1.7), (24.2, 1.6, 0.8), 15, 80)])


def bank_more(b):
    H = 4.4
    b.door((6.1, 0.35), head=2.7, beam=0.3)
    leaves(b, (5.25, 0.76), (6.95, 0.76), 2.65, 92)
    b.door((3.0, 9.6), head=2.1, beam=0.3, leaf=(0, 92))
    b.door((9.6, 9.6), head=2.1, beam=0.3)
    barred(b, (10.05, 9.98), (9.15, 9.98), 2.06, deg=-92)
    girders(b, [((0.6, 5.0), (11.6, 5.0))], 4.08, 0.34)
    b.roof(H, straight=True, spouts=[((0.05, 4.0), (-0.4, 4.0)), ((12.15, 4.0), (12.6, 4.0)), ((3.0, 15.2), (3.0, 15.65))])
    entablature(b, box(3.0, -1.95, 9.2, -1.25), 3.8, 4.15)
    slab_roof(b, box(2.9, -2.1, 9.3, 0.02), 4.0, 4.35)
    for x, y, t in ((0.35, 2.0, 90), (11.85, 2.0, 90), (0.35, 8.2, 90), (11.85, 8.2, 90), (2.0, 14.9, 0), (5.4, 14.9, 0)):
        b.roman_window(x, y, t, 0.6, 2.7, 0.9, bars=4)
    b.roman_window(9.6, 14.9, 0, 0.35, 3.0, 0.3, bars=3)
    limed(b, box(0, 0, 12.2, 15.25), H)
    tiles(b, box(1.6, 0.75, 10.6, 9.3), 0.012, 0.75)
    from .catalog_town import coins, scales_stand, tablet
    scales_stand(b, 5.2, 7.6, 0.85, 0)
    coins(b, 6.1, 7.5, 0.85, 40)
    coins(b, 6.5, 7.65, 0.85, 30)
    tablet(b, 7.2, 7.55, 0.85, -8)
    put(b, (5.6, 8.5, "stool"), (6.8, 8.5, "stool"), (8.4, 11.0, "chest"), (10.9, 11.9, "chest", 90, 1, 0.7), (10.6, 13.2, "small_basket", 0, 1, 0.7), (1.0, 14.2, "jar_a"), (6.9, 14.3, "table"))


item("bank", bank_more, default=dict(CITY, stone=on(0.0, top=lambda s: 4.08 if s.y > 0 else 3.8)), roman=True, load="records", what=[(8.6, 14.0, "chest")], views=[((-5, -10, 4.4), (6, 5, 1.8), 24), ((8.8, 1.6, 1.75), (4.2, 8.6, 1.1), 15, 150), ((1.0, 10.4, 1.75), (4.6, 13.4, 1.1), 14, 90), ((8.2, 10.6, 1.75), (10.6, 14.0, 0.7), 15, 70)])


# -------------------------------------------------- 62. bathhouse, 63. palace

def k_seats(b, s):
    """A stone bench with holes, over a drain: a latrine."""
    f = P.frame((s.x, s.y), s.turn)
    n = max(1, int(s.w / 0.62))
    H = []
    for i in range(n):
        x = (-0.5 + (i + 0.5) / n) * s.w
        H += [Point(*f(x, 0.0)[:2]).buffer(0.11, 6)]
    H = unary_union(H)
    prism(b.m["stone"], s.q.difference(H), s.z1 - 0.12, s.z1, "limestone", ease=0.012)
    prism(b.m["stone"], s.q.buffer(-0.02, join_style="mitre").difference(H.buffer(0.03)), 0, s.z1 - 0.12, "basalt_worn", (0.42,) * 3)
    prism(b.m["stone"], H.buffer(0.03), 0, 0.03, "ash", (0.03,) * 3)
    b.hit(s.q, 0, s.z1, "latrine seat")


def baths_more(b):
    H = 4.2
    b.door((3.1, 0.35), head=2.7, beam=0.3)
    leaves(b, (2.4, 0.76), (3.8, 0.76), 2.65, 92)
    for at in ((23.85, 12.7), (3.0, 8.2), (9.7, 8.2), (6.6, 12.1), (12.2, 10.0), (15.9, 10.0), (16.4, 5.45)):
        b.door(at, head=2.1, beam=0.3)
    b.roof(H, rooms_in=[(-0.1, 7.8), (20.0, 7.8), (20.0, 17.1), (-0.1, 17.1)], straight=True, spouts=[((x, 17.0), (x, 17.45)) for x in (3, 9.5, 16)])
    b.roof(H, rooms_in=[(16.05, -0.1), (24.3, -0.1), (24.3, 8.6), (16.05, 8.6)], straight=True)
    P_ = unary_union([box(0.6, 5.05, 14.95, 7.9), box(0.6, 1.9, 5.95, 5.1)])
    entablature(b, unary_union([box(5.3, 5.1, 14.95, 5.7), box(5.3, 1.9, 5.9, 5.7)]), 3.4, 3.75)
    slab_roof(b, unary_union([box(0.65, 5.0, 15.05, 7.9), box(0.65, 1.8, 6.0, 5.2)]), 3.6, 3.95)
    for x in (2.0, 5.0, 9.4, 14.0, 17.6):
        b.roman_window(x, 16.65, 0, 0.9, 2.4, 0.9, bars=4)
    for y in (10.4, 14.4):
        b.roman_window(0.35, y, 90, 0.6, 2.4, 0.9, bars=3)
    for x in (18.5, 21.5):
        b.roman_window(x, 0.35, 0, 0.6, 2.7, 0.6, bars=3)
    limed(b, box(0, 0, 24.2, 17.0), H)
    tiles(b, box(6.95, 8.6, 11.85, 13.1), 0.012, 0.7)
    tiles(b, box(12.55, 8.6, 15.55, 15.6), 0.012, 0.6, ((0.6, 0.57, 0.5), (0.1, 0.1, 0.11), (0.35, 0.1, 0.07), (0.1, 0.1, 0.11)))
    tiles(b, box(16.25, 8.6, 19.2, 14.1), 0.012, 0.6, ((0.6, 0.57, 0.5), (0.1, 0.1, 0.11), (0.1, 0.1, 0.11), (0.1, 0.1, 0.11)))
    P.heap(b.m["fittings"], (20.5, 12.4), 0.45, 0.25, "ash", (0.05,) * 3, b.rng, 60)
    put(b, *[(1.0, 9.6 + 0.9 * i, ("fold_nat", "fold_blue", "fold_red", "fold_gold")[i % 4], 90, 1, 0.45) for i in range(6)], (1.7, 10.6, "sandals"), (1.7, 13.0, "sandals", 40), (14.6, 15.85, "jug", 0, 1, 0.45), (17.0, 9.2, "bucket"), (9.0, 1.4, "jar_a"), (8.4, 1.4, "jar_c"), (12.2, 2.4, "stone_bench"), (22.8, 9.4, "winnowing_shovel"), (21.4, 15.8, "firewood"))


item("baths", baths_more, default=dict(CITY, stone=lambda b, s: k_rim(b, s, style="roman", rgb=(0.07, 0.12, 0.12)) if s.w > 1.2 else (P.drum(b.m["stone"], (s.x, s.y), s.r, 0, s.z1, b.rng, "limestone", hollow=0.2, lip=0.08), b.hit(s.q, 0, s.z1, "basin")) if s.z1 < 1 else on(0.0)(b, s)), roman=True,
     what=[(23.1, 4.2, "seats@bench"), (20.2, .95, "seats@bench"), (22.6, 15.4, "firewood"), (20.5, 13.4, "stokehole@fire")],
     views=[((-8, -14, 10), (12, 8, 0.8), 24), ((14.8, 2.0, 1.75), (4.0, 6.8, 1.8), 17), ((7.2, 8.9, 1.75), (10.4, 15.0, 0.8), 14, 150), ((16.4, 9.0, 1.75), (18.4, 15.8, 0.8), 14, 100), ((17.2, 7.4, 1.75), (22.8, 1.6, 0.8), 14, 100)])


def k_stokehole(b, s):
    """The mouth of the furnace that heats the pool behind the wall."""
    b.lay([(s.q.difference(box(s.x - 0.05, s.y - 0.24, s.x + 1, s.y + 0.24)), 0, 0.7), (s.q, 0.7, s.z1)], style="squared", cap=0.4, name="furnace")
    prism(b.m["fittings"], box(s.x - 0.06, s.y - 0.25, s.x + 0.3, s.y + 0.25), 0, 0.12, "ash", (0.5, 0.09, 0.02))
    b.hit(s.q, 0, s.z1, "furnace")


def palace_more(b):
    U, H, T = 1.8, 4.4, 6.4
    b.floors = (U,)
    b.door((45.0, 0.4), head=3.0, beam=0.35)
    leaves(b, (43.6, 0.86), (46.4, 0.86), 2.95, 92)
    for at in ((0.4, 20.0), (30.0, 19.6)):
        b.door(at, head=U + 2.7, beam=0.35)
    for x, y in ((4.0, 26.4), (15.4, 26.4), (26.8, 26.4), (4.4, 12.6), (12.2, 12.6), (19.6, 12.6), (26.6, 12.6)):
        b.door((x, y), head=U + 2.6, beam=0.35)
    b.roof(T, rooms_in=[(-0.1, -0.1), (30.5, -0.1), (30.5, 13.0), (-0.1, 13.0)], straight=True, spouts=[((-0.0, 6), (-0.45, 6)), ((12, 0.0), (12, -0.45)), ((24, 0.0), (24, -0.45))])
    b.roof(T, rooms_in=[(-0.1, 26.0), (30.5, 26.0), (30.5, 40.1), (-0.1, 40.1)], straight=True, spouts=[((-0.0, 33), (-0.45, 33)), ((10, 40.0), (10, 40.45)), ((20, 40.0), (20, 40.45))])
    girders(b, [((x, 26.6), (x, 39.4)) for x in (6.6, 23.6)], T - 0.4, 0.4)
    for y0, y1, e in ((12.85, 15.75, 15.4), (23.25, 26.15, 23.6)):         # covered walks along the upper court
        entablature(b, box(0.85, e - 0.33, 29.55, e + 0.33), U + 3.8, U + 4.15, "limestone")
        slab_roof(b, box(0.8, y0, 29.6, y1), U + 4.0, U + 4.35)
    G = unary_union([box(30.35, 0.7, 59.2, 6.95), box(30.35, 33.05, 59.2, 39.3), box(30.35, 6.9, 34.35, 33.1)])
    ent = unary_union([box(33.67, 6.27, 58.0, 6.93), box(33.67, 33.07, 58.0, 33.73), box(33.67, 6.27, 34.33, 33.73)])
    entablature(b, ent, 3.6, 3.95, "limestone")
    slab_roof(b, G, 3.8, 4.15)
    for x in (4, 11.5, 18.9, 26.3):
        b.roman_window(x, 0.4, 0, 0.9, U + 2.1, 1.2, bars=4)
    for x in (6, 12, 18, 24):
        b.roman_window(x, 39.6, 0, 0.9, U + 2.1, 1.2, bars=4)
    for y in (4, 9, 30, 35.6):
        b.roman_window(0.4, y, 90, 0.9, U + 2.1, 1.2, bars=4)
    for x in (34, 39, 51, 56):
        b.roman_window(x, 0.4, 0, 0.6, 2.4, 0.6, bars=3)
    out = box(0, 0, 60, 40)
    b.coat(out.buffer(2).difference(out.buffer(-0.12, join_style="mitre")), tall(LIME, T))
    b.coat(box(30.1, 0.6, 59.4, 39.4), [(0.0, 1.0, *R), (1.0, 1.06, *W), (1.06, 1.1, *R), (1.1, T, *W)])
    ochre = (PAINTED[0][2], (0.45, 0.27, 0.09))
    b.coat(box(0.6, 0.6, 29.9, 39.4), [(U, U + 0.7, *R), (U + 0.7, U + 0.76, *W), (U + 0.76, U + 0.8, *R), (U + 0.8, U + 2.2, *ochre), (U + 2.2, U + 2.26, *R), (U + 2.26, T, *W)])
    tiles(b, box(0.85, 26.8, 29.55, 39.15), U + 0.034, 1.2)
    tiles(b, box(0.85, 0.85, 7.45, 12.2), U + 0.034, 0.85)
    tiles(b, box(8.15, 0.85, 14.85, 12.2), U + 0.034, 0.85)
    r = b.rng
    # the high seat, couches for the feast, the scribes' desks
    P.plank(b.m["wood"], (15, 37.9, U + 0.5), (15, 37.9, U + 1.0), 1.0, 0.8, r, (0.3, 0.17, 0.09), "timber", up=(0, 1, 0))
    P.plank(b.m["wood"], (15, 38.35, U + 0.5), (15, 38.35, U + 2.1), 1.0, 0.09, r, (0.3, 0.17, 0.09), "timber", up=(0, 1, 0))
    P.soft(b.m["fittings"], lambda a, c, z: np.array([15 + a, 37.88 + c, z]), 0.9, 0.7, U + 1.0, 0.09, "wool", (0.3, 0.04, 0.1), r)
    b.hit(box(14.5, 37.5, 15.5, 38.4), U + 0.5, U + 2.1, "high seat")
    b.hit(box(14.5, 37.5, 15.5, 38.4), U + 0.5, U + 1.1, "high seat")
    for x, y, t in ((9.4, 6.4, 0), (13.6, 6.4, 0), (11.5, 9.4, 90), (4.0, 9.8, 90), (26.3, 4.0, 90), (28.2, 7.0, 0)):
        P.bed(b.m["wood"], (x, y), 0.95, 2.1, t, r, 0.42) if False else couch(b, x, y, U + 0.03, t)
    from .catalog_town import tablet
    for i, y in enumerate((4.0, 7.0)):
        P.table(b.m["wood"], (18.9, y, U), 1.7, 0.8, 0.75, 0, r) if False else put(b, (18.9, y, "table", 0, 1, U), (18.9, y + 0.8, "stool", 0, 1, U))
    put(b, (11.5, 6.4, "table", 0, 1, U), (11.5, 6.4, "bowl_wide", 0, 1, U + 0.62), (22.0, 2.0, "chest", 90, 1, U), (16.0, 2.0, "chest", 90, 1, U), (1.6, 1.8, "chest", 0, 1, U), (6.6, 1.6, "jar_a", 0, 1, U), (2.0, 24.6, "jar_a", 0, 1, U), (28.4, 24.8, "jar_a", 0, 1, U), (31.4, 4.8, "stone_bench"), (31.2, 2.0, "jar_a"))
    for x in (41, 53):                                                     # the garden beds
        for y in (11.6, 28.4):
            for i in range(9):
                for j in range(5):
                    shrub(b, x - 2.6 + 0.65 * i + r.uniform(-0.1, 0.1), y - 1.35 + 0.68 * j + r.uniform(-0.1, 0.1), r.uniform(0.35, 0.7), 26, r.choice(((0.09, 0.15, 0.05), (0.13, 0.18, 0.07), (0.07, 0.12, 0.06))), 0.1)


def couch(b, x, y, z, turn):
    """A dining couch with a raised head and a cushion."""
    f = P.frame((x, y, z), turn)
    r = b.rng
    for u in (-0.45, 0.45):
        for v in (-0.95, 0.95):
            P.turned(b.m["wood"], [(0, 0), (0.04, 0), (0.03, 0.1), (0.05, 0.2), (0.03, 0.3), (0.045, 0.36), (0, 0.36)], f(u * 0.92, v * 0.96), 12, "timber", (0.28, 0.16, 0.09), r)
    P.plank(b.m["wood"], f(0, -1.02, 0.4), f(0, 1.02, 0.4), 1.0, 0.09, r, (0.28, 0.16, 0.09), "timber")
    P.plank(b.m["wood"], f(0, -1.0, 0.42), f(0, -1.14, 0.85), 1.0, 0.06, r, (0.28, 0.16, 0.09), "timber")
    P.soft(b.m["fittings"], f, 0.94, 1.98, 0.445, 0.12, "wool", r.choice(((0.3, 0.05, 0.05), (0.07, 0.1, 0.22), (0.42, 0.28, 0.08))), r)
    b.hit(Polygon([f(u, v)[:2] for u, v in ((-0.5, -1.12), (0.5, -1.12), (0.5, 1.03), (-0.5, 1.03))]), z, z + 0.56, "couch")


def k_bed_earth(b, s):
    """A garden bed with a low stone edge."""
    I = s.q.buffer(-0.16, join_style="mitre")
    prism(b.m["stone"], s.q.difference(I), -0.05, 0.2, "limestone", ease=0.02)
    prism(b.m["fittings"], I, -0.02, 0.1, "field", (0.3, 0.24, 0.18))
    b.hit(s.q, 0, 0.12, "garden bed")


def k_poolup(b, s):
    """A shallow basin set in the upper court."""
    I = s.q.buffer(-0.4, join_style="mitre")
    prism(b.m["stone"], s.q.difference(I), s.z0, s.z1, "limestone", ease=0.03)
    prism(b.m["water"], I.buffer(0.02), s.z1 - 0.13, s.z1 - 0.09, "liquid", (0.06, 0.11, 0.12))
    b.hit(s.q, s.z0, s.z1, "basin")


def k_dais(b, s):
    for i in range(2):
        q = s.q.buffer(-0.35 * i, join_style="mitre")
        prism(b.m["stone"], q, s.z0, s.z0 + (s.z1 - s.z0) * (i + 1) / 2, "limestone", ease=0.02)
        b.hit(q, s.z0, s.z0 + (s.z1 - s.z0) * (i + 1) / 2, "platform")


def palace_stone(b, s):
    if s.n >= 12:
        up = s.x < 30
        return column(b, s.x, s.y, s.r, 1.8 if up else 0.0, 6.0 if up and s.y > 27 else s.z1, "limestone")
    if s.x < 30:
        return k_poolup(b, s)
    k_rim(b, s, style="roman", rgb=(0.05, 0.1, 0.11))


item("palace", palace_more, default=dict(CITY, stone=palace_stone, earth=k_bed_earth, low=lambda b, s: k_dais(b, s) if s.z0 > 1 else DEFAULT["low"](b, s), pave=COURT(1.0)), roman=True,
     goals={"upper court": (15, 17, 1.8), "great hall": (15, 32, 1.8), "dining room": (12, 11, 1.8), "scribes": (19.6, 9.6, 1.8), "high seat": (13.4, 37.6, 2.3)},
     views=[((78, -22, 24), (32, 18, 0), 26), ((57.0, 9.0, 2.0), (34, 24, 1.8), 18), ((15.0, 27.6, 3.6), (15.4, 39, 3.2), 14, 500), ((2.6, 14.2, 3.6), (26, 22, 3.0), 17), ((8.8, 11.4, 3.6), (13.0, 3.4, 2.6), 14, 200)])


# ------------------------------------------------ 64. stadium, 65. theater

def seatrow(center=None):
    """Rows of seats: smooth blocks in front, a solid core below, a wall at the back of the highest."""
    def f(b, s):
        if s.n >= 14 and s.r < 0.4:
            return column(b, s.x, s.y, s.r, 0, s.z1, "limestone", capital=s.z1 > 3, base=True)
        z0 = max(0.0, s.z1 - 0.42)
        top = max(q["z1"] for q in b.p.shapes if q["col"] == "low")
        if center:
            c = np.array(center)
            R0 = max(0.1, min(math.dist(p, c) for p in s.pts))
            R1 = max(math.dist(p, c) for p in s.pts)
            A = [math.atan2(p[1] - c[1], p[0] - c[0]) for p in s.pts]
            a0, a1 = min(A), max(A)
            n = max(1, round((a1 - a0) * R1 / 1.05))
            for i in range(n):
                a, e = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                g = 0.003 / R1
                mid = (a + e) / 2
                q = Polygon([tuple(c + r * np.array([math.cos(t), math.sin(t)])) for r, t in ((R0, a + g), (R0, mid), (R0, e - g), (R1, e - g), (R1, mid), (R1, a + g))])
                prism(b.m["stone"], q, z0, s.z1, "limestone", (0.5 * b.rng.uniform(0.9, 1.1),) * 3, ease=0.02)
        else:
            limeblocks(b, s.q, z0, s.z1, "limestone", 1.05, ease=0.02)
        if z0 > 0:
            prism(b.m["stone"], s.q.buffer(-0.01), -0.05, z0, "basalt", (0.42,) * 3)
        b.hit(s.q, 0, s.z1, "seats")
    return f


def track(b, s):
    prism(b.m["fittings"], s.q, -0.04, 0.03, "lane_dirt", (0.58, 0.5, 0.4))
    b.hit(s.q, -0.1, 0.03, "track")


def backwall(b, line, h, t=0.5):
    b.lay([(LineString(line).buffer(t / 2, cap_style="flat", join_style="mitre"), 0, h)], style="roman", cap=0.5, name="back wall")


SEATS = dict(CITY, low=seatrow(), earth=track, stone=on(0.0, "limestone"))
item("stadium1", lambda b: (backwall(b, [(0, 0.76), (20, 0.76)], 3.1), backwall(b, [(0, 22.64), (20, 22.64)], 3.1)), default=SEATS, roman=True, views=[((-7, -9, 9), (11, 12, 0.6), 24), ((1.0, 7.0, 1.75), (18, 19.4, 1.2), 18)])
item("stadium2", lambda b: backwall(b, [(10.94 * math.cos(a), 11.7 + 10.94 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 31)], 3.1), default=dict(SEATS, low=seatrow((0, 11.7))), roman=True, what=[(1.2, 11.7, "turningpost@stone")],
     views=[((-12, -5, 9), (4, 12, 0.6), 24), ((-3, 8.4, 1.75), (8, 14, 1.2), 18)])


def k_turningpost(b, s):
    """Three cones on a base: the turning mark."""
    prism(b.m["stone"], Point(s.x, s.y).buffer(0.62, 10), 0, 0.42, "limestone", ease=0.03)
    for a in (90, 210, 330):
        x, y = s.x + 0.3 * math.cos(math.radians(a)), s.y + 0.3 * math.sin(math.radians(a))
        P.turned(b.m["stone"], [(0, 0.42), (0.19, 0.42), (0.17, 0.9), (0.1, 1.5), (0.05, 1.68), (0, 1.7)], (x, y), 20, "limestone", (0.52,) * 3, b.rng, 0.01)
    b.hit(Point(s.x, s.y).buffer(0.62, 5), 0, 1.6, "turning post")


def pier(b, s):
    if s.z1 < 0.2:
        limeblocks(b, s.q, -0.1, 0.036, "limestone", 1.0, ease=0.008)
        for i in range(9):                                                 # sockets for the posts between the runners
            y = s.y - 5.6 + 1.4 * i
            prism(b.m["stone"], box(s.x - 0.05, y - 0.05, s.x + 0.05, y + 0.05), 0.03, 0.038, "ash", (0.03,) * 3)
        return
    b.lay([(s.q, 0, s.z1 - 0.3)], style="roman", cap="none", name="pier")
    prism(b.m["stone"], s.q.buffer(0.1, join_style="mitre"), s.z1 - 0.3, s.z1, "limestone", ease=0.03)
    b.hit(s.q, s.z1 - 0.3, s.z1, "pier")


def judges(b, s):
    for i in range(2):
        q = box(3.2 + 0.35 * (1 - i) * 0, s.q.bounds[1], 8.0, s.q.bounds[3])
        inner = 0.45 * i
        q = box(q.bounds[0] + inner, q.bounds[1] + (0 if s.y < 10 else inner), q.bounds[2], q.bounds[3] - (inner if s.y < 10 else 0))
        limeblocks(b, q, 0.5 * i, 0.5 * (i + 1) if i else 0.5, "limestone", 1.1)
        b.hit(q, 0, 0.5 * (i + 1), "step")
    return


item("stadium3", None, default=dict(SEATS, stone=pier, low=judges), roman=True, views=[((-9, -5, 6), (5, 12, 0.6), 24), ((1.2, 9.0, 1.75), (7, 14, 0.3), 20)])


def theater_more(b):
    r = b.rng
    Q = box(-9, -6.3, 9, -2.1)
    boards(b, Q, 1.1, along=(0, 1), t=0.06, w=0.28, name="stage")
    b.lay([(box(-9.0, -2.45, 9.0, -2.1), 0, 1.02)], style="roman", cap="none", name="stage front")
    b.lay([(box(x - 0.2, -6.3, x + 0.2, -2.45), 0, 1.02) for x in (-8.8, 8.8)], style="roman", cap="none", name="stage side")
    b.hit(box(-9, -6.3, 9, -2.1), 0, 1.04, "stage")
    for x in (-9.75, 9.35):
        for i in range(3):
            q = box(x - 0.0, -5.6 + 0.0, x + 0.4, -4.4) if False else (box(-9.0 - 0.32 * (3 - i), -5.4, -9.0, -4.2) if x < 0 else box(9.0, -5.4, 9.0 + 0.32 * (3 - i), -4.2))
            prism(b.m["stone"], q, 0 if i == 0 else 0.275 * i, 0.275 * (i + 1), "limestone", ease=0.012)
            b.hit(q, 0, 0.275 * (i + 1), "steps")
    for x in (-5.8, 0.0, 5.8):
        b.door((x, -7.2), head=1.1 + 2.3, beam=0.3)
        prism(b.m["stone"], box(x - 0.8, -7.7, x + 0.8, -6.25), 0, 1.06, "basalt_worn", ease=0.01)
        b.hit(box(x - 0.8, -7.7, x + 0.8, -6.25), 0, 1.06, "sill")
        for i in range(3):
            q = box(x - 0.8, -7.7 - 0.32 * (3 - i), x + 0.8, -7.7)
            prism(b.m["stone"], q, 0, 0.27 * (i + 1), "basalt_worn", ease=0.012)
            b.hit(q, 0, 0.27 * (i + 1), "steps")
    for x0, x1 in ((-7.95, -3.85), (3.85, 7.95)):
        entablature(b, box(x0, -6.5, x1, -5.92), 4.4, 4.75)
    b.coat(box(-10.5, -9, 10.5, -6.5), [(1.1, 2.4, *R), (2.4, 2.46, *W), (2.46, 2.5, *R), (2.5, 5.4, *W)])


def theater_low(b, s):
    seatrow((0, 0))(b, s)


def theater_steps(b, s):
    if s.y < -5:
        return column(b, s.x, s.y, s.r, 1.1, s.z1, "limestone")
    z0 = max(0, s.z1 - 0.21)
    prism(b.m["stone"], s.q, z0, s.z1, "limestone", (0.55 * b.rng.uniform(0.92, 1.05),) * 3, ease=0.012)
    if z0 > 0.02:
        prism(b.m["stone"], s.q.buffer(-0.005), 0, z0, "limestone", (0.45,) * 3)
    b.hit(s.q, 0, s.z1, "stair")


def theater_pave(b, s):
    if s.z1 < 0.1:
        r0 = 4.6
        return tiles(b, Point(0, 0).buffer(r0, 16).intersection(box(-5, 0, 5, 5)), 0.03, 0.75, border=0.35)
    prism(b.m["stone"], s.q.buffer(0.08), s.z1 - 0.3, s.z1 - 0.012, "limestone", (0.44,) * 3)
    prism(b.m["stone"], s.q, s.z1 - 0.3, s.z1, "limestone", (0.48,) * 3, ease=0.01)
    prism(b.m["stone"], s.q.buffer(-0.01), 0, s.z1 - 0.3, "basalt", (0.42,) * 3)
    b.hit(s.q, 0, s.z1, "walk")


item("theater", theater_more, default=dict(CITY, low=theater_low, stone=theater_steps, pave=theater_pave), roman=True, what=[(0, -4.2, "skip@wood")], goals={"walk between": (0.6, 11.2, 2.94), "top row": (0.6, 15.2, 5.04), "stage": (0, -4.2, 1.1)},
     views=[((-24, -22, 13), (0, 4, 1.6), 24), ((0.5, 14.4, 6.6), (0, -6, 2.0), 20), ((-3.0, 1.0, 1.7), (6, 12, 3.0), 18)])


# ---------------------------------------- 66. gymnasium, 67. the crucified

def gym_more(b):
    H = 4.0
    b.door((12.6, 0.3), head=2.7, beam=0.3)
    leaves(b, (11.5, 0.62), (13.7, 0.62), 2.65, 92)
    b.door((3.25, 19.6), head=2.1, beam=0.3)
    b.door((19.65, 19.6), head=2.1, beam=0.3)
    P.plank(b.m["wood"], (8.6, 19.6, 3.0), (16.6, 19.6, 3.0), 0.6, 0.4, b.rng, P.WOOD, "timber", ease=0.02)
    b.hit(box(8.9, 19.3, 16.3, 19.9), 2.8, 3.2, "beam")
    b.walls.append((box(8.7, 19.3, 16.5, 19.9), 3.2, H))
    for x in (11.2, 14.0):
        column(b, x, 19.6, 0.26, 0, 2.8, "limestone")
    b.roof(H, rooms_in=[(-0.1, 19.2), (25.3, 19.2), (25.3, 25.3), (-0.1, 25.3)], straight=True, spouts=[((x, 25.2), (x, 25.65)) for x in (4, 12.6, 21)])
    ring = box(0.6, 0.6, 24.6, 19.35)
    entablature(b, box(3.5, 3.5, 21.7, 16.7).difference(box(4.1, 4.1, 21.1, 16.1)), 3.5, 3.82)
    slab_roof(b, ring.difference(box(4.15, 4.15, 21.05, 16.05)), 3.68, 4.02)
    for x in (3.4, 9.6, 15.6, 21.8):
        b.roman_window(x, 24.9, 0, 0.6, 2.1, 0.9, bars=3)
    limed(b, box(0, 0, 25.2, 25.2), H)
    put(b, (2.4, 23.9, "jar_a"), (4.8, 24.0, "bowl_wide"), (5.6, 24.2, "carry_basket"), (24.2, 9.0, "fold_nat", 90, 1, 0.45), (24.2, 11.0, "fold_red", 90, 1, 0.45), (21.0, 24.2, "bucket"), (1.6, 13.6, "stone_bench"))


def k_sand(b, s):
    prism(b.m["stone"], s.q.buffer(0.18, join_style="mitre").difference(s.q), -0.05, 0.07, "limestone", ease=0.015)
    prism(b.m["fittings"], s.q, -0.02, 0.045, "shore", (0.6, 0.52, 0.4))
    b.hit(s.q.buffer(0.18, join_style="mitre"), -0.05, 0.05, "sand")


item("gym", gym_more, default=dict(CITY, stone=on(0.0, "limestone"), ash=k_sand), roman=True, views=[((-10, -14, 11), (12.6, 11, 0.6), 24), ((4.6, 4.6, 1.75), (20, 17, 1.6), 17), ((7.2, 20.4, 1.75), (15, 24.4, 1.0), 15, 120)])


def crosses_more(b):
    r = b.rng
    for x, y, h in ((4, 6.4, 2.7), (7.4, 7.6, 2.9), (11.2, 6.2, 2.6)):     # a notch in the head of each post for the crossbeam
        P.plank(b.m["wood"], (x - 0.13, y, h - 0.02), (x + 0.13, y, h - 0.02), 0.09, 0.16, r, (0.13, 0.1, 0.075), "timber")
    for i in range(4):
        P.bar(b.m["fittings"], [(8.6 + 0.4 * i, 3.1 + 0.18 * i, 0.15), (8.62 + 0.4 * i, 3.12 + 0.18 * i, 0.2)], 0.006, r, (0.13, 0.09, 0.07), "iron", 5)
    put(b, (9.9, 4.2, "rope_coil"),)
    from .catalog_work import weeds
    weeds(b, (2.0, 4.0, 24), (6.0, 9.4, 26), (12.6, 4.2, 24), (14.4, 10.0, 26), (9.4, 9.0, 20), h=0.24)


item("crosses", crosses_more, default=dict(WORK, wood=lambda b, s: k_rough(b, s)), land=dict(height=lambda x, y: -0.012 * ((x - 8) ** 2 + (y - 6) ** 2) * (((x - 8) ** 2 + (y - 6) ** 2) > 60) * 0.0, mat="field"), views=[((-3, -6, 1.7), (8, 6.4, 1.5), 25), ((16.5, 1.0, 1.7), (8, 7, 1.4), 25)])


def k_rough(b, s):
    """A rough beam, standing or lying."""
    if s.n == 8:
        P.bar(b.m["wood"], [(s.x, s.y, -0.4), (s.x + 0.01, s.y, s.z1 / 2), (s.x, s.y + 0.015, s.z1)], [0.12, 0.105], b.rng, P.GREYWOOD, "timber_grey", 7, 0.012)
        return b.hit(s.q, 0, s.z1, "post")
    f = P.frame((s.x, s.y), s.turn)
    P.plank(b.m["wood"], f(-s.w / 2, 0, 0.07), f(s.w / 2, 0, 0.075), 0.15, 0.13, b.rng, P.GREYWOOD, "timber", ease=0.02)
    b.hit(s.q, 0, 0.14, "beam")
