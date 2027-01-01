"""Group 10 of the plans: the small pieces used everywhere, two or three of each."""

import math
from types import SimpleNamespace

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .build import Mesh
from .catalog import DEFAULT, k_firewood, k_skip, k_trough
from .catalog_farm import k_thorngate
from .catalog_hidden import k_upright
from .catalog_kit import KIT, WORK, Warp, k_low, k_rim, pierced, put
from .catalog_roman import CITY, k_seats, limed
from .catalog_work import FIELDSTONE, ROMAN, item, weeds
from .masonry import polys, prism

VIEW = lambda x=2, y=2, z=0.4, k=1.0: [((x - 3.0 * k, y - 4.2 * k, 1.9 * k + 0.4), (x, y, z), 28), ((x + 3.6 * k, y - 2.6 * k, 1.7), (x, y, z), 28)]
SMALL = dict(WORK, water=k_skip, reed=DEFAULT["reed"])


# ----------------------------------------------------------- 77, 78. walls, gates

for _k in ("wall1", "wall2", "wall3"):
    item(_k, lambda b: weeds(b, (1.0, 1.5, 20), (4.4, 2.6, 22), (5.2, 1.5, 18), h=0.24), default=SMALL, masonry=FIELDSTONE, land=dict(mat="field"), views=VIEW(3, 2, 0.4, 1.2))


def k_fieldgate(b, s):
    """A light gate, hung on its post and able to swing."""
    m = Mesh()
    a, c = np.array([2.13, 2.0]), np.array([3.86, 2.0])
    r = b.rng
    for z in (0.22, 0.6, 1.02):
        P.plank(m, (*a, z), (*c, z), 0.09, 0.035, r, P.GREYWOOD, "timber_grey", up=(0, 1, 0))
    for x in (2.2, 2.62, 3.0, 3.4, 3.8):
        P.plank(m, (x, 1.965, 0.12), (x, 1.965, 1.14), 0.075, 0.03, r, P.GREYWOOD, "timber_grey", up=(0, 1, 0))
    P.plank(m, (2.2, 2.035, 0.2), (3.8, 2.035, 1.05), 0.07, 0.03, r, P.GREYWOOD, "timber_grey", up=(0, 1, 0))
    for z in (0.3, 0.95):                                                  # rope hinges round the post
        P.bar(m, [(2.05 + 0.115 * math.cos(t) + (0.05 if abs(t - math.pi) > 2.6 else 0), 2 + 0.115 * math.sin(t), z + 0.004 * t) for t in np.linspace(0, 12.5, 25)], 0.011, r, (0.42, 0.34, 0.22), "palm_rope", 6)
    b.leaves.append((m, a, 0))
    b.hit(s.q, 0.1, s.z1, "gate")


def k_slidepole(b, s):
    P.bar(b.m["wood"], [(s.x - s.w / 2 + 0.02, s.y, s.z0 + 0.05), (s.x, s.y + 0.01, s.z0 + 0.03), (s.x + s.w / 2 - 0.02, s.y, s.z0 + 0.05)], [0.05, 0.042], b.rng, P.GREYWOOD, "wood", 9, 0.012)
    b.hit(s.q, s.z0, s.z1, "bar")


def k_gatestone(b, s):
    """A stone upright with three round sockets on its inner face."""
    b.boulder((s.x, s.y, s.z1 * 0.46), (0, 1), (s.w * 0.95, s.d, s.z1 * 1.12), "basalt", 5)


item("gate_a", None, default=dict(SMALL, wood=k_fieldgate), masonry=FIELDSTONE, land=dict(mat="field"), views=VIEW(3, 2, 0.6, 1.2))
item("gate_b", None, default=dict(SMALL, wood=k_slidepole, stone=k_gatestone), masonry=FIELDSTONE, land=dict(mat="field"), views=VIEW(3, 2, 0.6, 1.2))
item("gate_c", None, default=dict(SMALL, thorn=k_thorngate), masonry=FIELDSTONE, land=dict(mat="field"), views=VIEW(3, 2, 0.6, 1.2))


# ---------------------------------------------------------- 79. troughs, 80. shade

def k_logtrough(b, s):
    """A log hollowed out, on two chocks."""
    f = P.frame((s.x, s.y), s.turn)
    R = s.d / 2 + 0.02
    zc = s.z1 - 0.16
    ring = Point(0, zc).buffer(R, 12).intersection(box(-1, 0, 1, s.z1)).difference(Point(0, zc + 0.05).buffer(R - 0.06, 12).union(box(-R + 0.06, zc + 0.05, R - 0.06, 2)))
    full = Point(0, zc).buffer(R, 12).intersection(box(-1, 0, 1, s.z1))
    W = lambda o: Warp(b.m["wood"], lambda V: np.array([f(o + v[2], v[0], v[1]) for v in V]))
    prism(W(-s.w / 2 + 0.09), ring, 0, s.w - 0.18, "timber", P.GREYWOOD, step=0.3)
    for o in (-s.w / 2, s.w / 2 - 0.1):
        prism(W(o), full, 0, 0.1, "timber", P.GREYWOOD)
    prism(b.m["water"], Polygon([f(u, v)[:2] for u, v in ((-s.w / 2 + 0.08, -R + 0.07), (s.w / 2 - 0.08, -R + 0.07), (s.w / 2 - 0.08, R - 0.07), (-s.w / 2 + 0.08, R - 0.07))]), s.z1 - 0.1, s.z1 - 0.07, "liquid", (0.06, 0.09, 0.08))
    for u in (-0.6, 0.6):
        b.mason.stone(b.m["stone"], (*f(u * s.w / 1.8, 0)[:2], 0.05), (1, 0), (0.24, 0.5, 0.16), "basalt", 10, pool=b.mason.boulders)
    b.hit(s.q, 0, s.z1, "trough")


item("trough1", None, default=SMALL, what=[(2, 1.9, "trough@block")], views=VIEW(2, 1.9, 0.2, 0.8))
item("trough2", None, default=SMALL, what=[(2, 1.9, "trough@stone")], views=VIEW(2, 1.9, 0.2, 0.9))
item("trough3", None, default=SMALL, what=[(2, 1.9, "logtrough@wood")], views=VIEW(2, 1.9, 0.2, 0.8))
for _k, _t in (("shade1", ((2.0, 2.4, "eating_mat"), (3.2, 2.6, "jar_b"))), ("shade2", ((2.2, 2.4, "stool"), (3.0, 2.8, "carry_basket"))), ("shade3", ((1.4, 3.1, "jar_a"),))):
    item(_k, None, default=dict(SMALL, cloth=DEFAULT["cloth"]), masonry=dict(style="field", name="wall"), views=VIEW(2.5, 2.2, 1.1, 1.3))


# ------------------------------------------------------------- 81. hitching rails

def k_railbar(b, s):
    if s.z0 < 0.5:                                                         # its posts
        return DEFAULT["wood"](b, s)
    P.bar(b.m["wood"], [(s.x - s.w / 2, s.y, 1.04), (s.x, s.y + 0.01, 1.03), (s.x + s.w / 2, s.y, 1.045)], [0.055, 0.045], b.rng, P.GREYWOOD, "wood", 10, 0.01)
    for x in (-1.5, 1.5):
        P.bar(b.m["wood"], [(s.x + x + 0.075 * math.cos(t), s.y + 0.09 * math.sin(t) * 0.6 + 0.003 * t, 1.03 + 0.085 * math.sin(t * 1.0 + 0.8)) for t in np.linspace(0, 18, 32)], 0.009, b.rng, (0.42, 0.34, 0.22), "palm_rope", 5)
    b.hit(s.q, 0.96, 1.1, "rail")


def f_rings(b, line, n):
    (x0, y0), (x1, y1) = line
    for i in range(n):
        t = i / (n - 1)
        pierced(b, x0 + (x1 - x0) * t, y0 + 0.07, 0.78, 1.08, 0.2, 0.26, 0)


for _k in ("rail1", "rail2", "rail3"):
    item(_k, (lambda b: put(b, (3.6, 1.2, "straw_heap_low"))) if _k == "rail1" else None, default=dict(SMALL, wood=k_railbar), masonry=FIELDSTONE, views=VIEW(2.5, 1.8, 0.6, 1.0))


# --------------------------------------------- 82 to 84. heaps, wood, dung

def f_heap(b, at, r, h, kind):
    g, x, y = b.rng, *at
    from .catalog_trade import sherds
    if kind == "rubbish":
        P.heap(b.m["fittings"], at, r, h, "ash", (0.3, 0.28, 0.25), g, 200, (0.02, 0.09))
        sherds(b, x, y, r * 0.95, h, 240)
        for _ in range(26):                                                # bones
            a, q = g.uniform(0, 6.3), r * math.sqrt(g.random()) * 0.85
            p = np.array([x + q * math.cos(a), y + q * math.sin(a), h * (1 - (q / r) ** 1.4) + 0.03])
            d = np.array([math.cos(a * 3), math.sin(a * 3), g.uniform(-0.2, 0.2)]) * g.uniform(0.04, 0.09)
            P.bar(b.m["fittings"], [p - d, p, p + d], [0.012, 0.007, 0.012], g, (0.62, 0.56, 0.45), "plaster", 6)
    elif kind == "sherds":
        P.heap(b.m["fittings"], at, r, h * 0.85, "earth", (0.45, 0.33, 0.25), g, 40, (0.03, 0.1))
        sherds(b, x, y, r, h, 620)
        for dx, dy, t in ((0.35, -0.2, 40), (-0.3, 0.15, 200)):
            b.prop("mended_bowl", x + dx, y + dy, h * 0.75, t, 1, solid=False)
    elif kind == "dung":
        P.heap(b.m["fittings"], at, r, h, "dung", (0.2, 0.14, 0.08), g, 90, (0.04, 0.13))
        P.heap(b.m["fittings"], at, r * 0.98, h * 0.96, "dung", (0.2, 0.14, 0.08), g, 240, (0.06, 0.16), bit_mat="straw")
    else:                                                                  # dung cakes, in a round stack
        k = 0
        for lay in range(11):
            R = r * (1 - 0.055 * lay)
            for ring in (R - 0.13, R - 0.37, R - 0.6):
                if ring < 0.02:
                    continue
                n = max(1, int(2 * math.pi * ring / 0.24))
                for i in range(n):
                    a = 2 * math.pi * (i + 0.5 * (lay % 2)) / n
                    q = g.uniform(0.105, 0.125)
                    P.turned(b.m["fittings"], [(0, 0), (q * 0.85, 0), (q, 0.03), (q * 0.8, 0.058), (0, 0.066)], (x + ring * math.cos(a), y + ring * math.sin(a), 0.068 * lay), 11, "dung", tuple(c * g.uniform(0.85, 1.15) for c in (0.3, 0.22, 0.13)), g, 0.09)
                    k += 1
    b.heap_hit(x, y, r, h, kind)


HEAP = dict(SMALL, ash=k_skip, goods=k_skip, earth=k_skip)
for _k in ("rubbish1", "rubbish2", "dung1", "dung2"):
    item(_k, None, default=HEAP, views=VIEW(2, 2, 0.2, 0.75))


def f_woodpile(b, at, l, w, h, kind):
    g = b.rng
    f = P.frame(at, 2)
    if kind == "split":
        return k_firewood(b, SimpleNamespace(x=at[0], y=at[1], w=l, d=w, z1=h, turn=2, q=Polygon([f(u, v)[:2] for u, v in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))])))
    if kind == "brush":
        for lay, n in ((0, 3), (1, 2), (2, 1)):
            for i in range(n):
                u, z = (i - (n - 1) / 2) * 0.58, 0.24 + 0.27 * lay
                for _ in range(80):
                    a, q = g.uniform(0, 6.3), math.sqrt(g.random())
                    e = [(u + q * k * math.cos(a) + g.uniform(-0.03, 0.03), s, max(0.01, z + q * k * 0.85 * math.sin(a) + g.uniform(-0.03, 0.03))) for s, k in ((-w / 2 * g.uniform(0.9, 1.2), 0.32), (0, 0.17), (w / 2 * g.uniform(0.9, 1.3), 0.36))]
                    P.bar(b.m["fittings"], [f(*p) for p in e], [0.009, 0.004], g, g.choice(((0.22, 0.16, 0.1), (0.3, 0.23, 0.15), (0.17, 0.13, 0.09))), "stick", 5)
                P.bar(b.m["fittings"], [f(u + 0.185 * math.cos(t), 0, z + 0.165 * math.sin(t)) for t in np.linspace(0, 6.2832, 15)], 0.012, g, (0.42, 0.34, 0.22), "palm_rope", 6)
    else:
        for lay, n in ((0, 6), (1, 4), (2, 2)):
            for i in range(n):
                v, z = (i - (n - 1) / 2) * 0.135, 0.07 + 0.115 * lay
                o = g.uniform(-0.18, 0.18)
                P.bar(b.m["wood"], [f(-l / 2 + o, v, z), f(o, v + g.uniform(-0.015, 0.015), z + 0.005), f(l / 2 + o, v + g.uniform(-0.02, 0.02), z)], [0.066, 0.045], g, g.choice((P.WOOD, P.GREYWOOD, (0.24, 0.18, 0.12))), "bark" if g.random() < 0.6 else "timber", 10, 0.01)
    b.hit(Polygon([f(u, v)[:2] for u, v in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))]), 0, h * 0.9, "wood")


for _k in ("wood1", "wood2", "wood3"):
    item(_k, None, default=dict(SMALL, wood=k_skip), views=VIEW(2, 2, 0.3, 0.8))


# ------------------------------------------- 85, 86. benches, drains, steps

def k_slabseat(b, s):
    prism(b.m["stone"], s.q, s.z0, s.z1, "basalt_worn", (0.5,) * 3, ease=0.035, step=0.25, wob=0.012, rng=b.rng)
    b.hit(s.q, s.z0, s.z1, "bench")


item("bench1", None, default=dict(SMALL, stone=k_slabseat), views=VIEW(2, 1.8, 0.2, 0.75))
item("bench2", None, default=SMALL, views=VIEW(2, 1.8, 0.2, 0.75))
item("bench3", None, default=SMALL, views=VIEW(2, 1.8, 0.2, 0.7))


def drain_before(b):
    q = box(0, 1.7, 5, 2.2)
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] == "hole"}
    b.holes.append(q.buffer(0.1, join_style="mitre").intersection(box(0, 0, 5, 9)))
    for y0, y1 in ((1.42, 1.7), (2.2, 2.48)):
        n = 11
        for i in range(n):
            g = box(5 * i / n + 0.006, y0, 5 * (i + 1) / n - 0.006, y1)
            prism(b.m["stone"], g, -0.34, 0.03, "basalt_worn", (0.5 * b.rng.uniform(0.85, 1.12),) * 3, ease=0.025, wob=0.006, rng=b.rng, step=0.2)
        b.hit(box(0, y0, 5, y1), -0.34, 0.03, "curb")
    prism(b.m["stone"], q.buffer(0.02), -0.45, -0.3, "basalt_worn", (0.36,) * 3)
    b.hit(q, -0.45, -0.3, "drain floor")
    prism(b.m["water"], q, -0.3, -0.275, "liquid", (0.07, 0.07, 0.05))


def k_drainslab(b, s):
    q = s.q.buffer(-0.02).buffer(0.012, join_style="mitre")
    prism(b.m["stone"], q, 0.025, s.z1, "basalt_worn", (0.5 * b.rng.uniform(0.85, 1.12),) * 3, ease=0.025, wob=0.012, rng=b.rng, step=0.2)
    b.hit(q, 0.0, s.z1, "slab")


for _k in ("drain1", "drain2"):
    item(_k, None, before=drain_before, default=dict(SMALL, low=k_drainslab), views=VIEW(2.5, 1.9, 0, 0.9))
for _k in ("steps1", "steps2", "steps3"):
    item(_k, None, default=SMALL, masonry=FIELDSTONE, views=VIEW(2, 2, 0.3, 0.9))


# ------------------------------------------------- 87. markers, 88. latrine

def k_marker(b, s):
    m = b.m["stone"]
    prism(m, s.q.buffer(0.07, join_style="mitre"), -0.05, 0.12, "basalt_worn", ease=0.02)
    prism(m, s.q, 0.12, s.z1 - 0.07, "basalt_worn", ease=0.015)
    prism(m, s.q.buffer(-0.02, join_style="mitre"), s.z1 - 0.07, s.z1, "basalt_worn", ease=0.05)
    b.hit(s.q, 0, s.z1, "marker")


item("mark1", lambda b: weeds(b, (1.2, 1.9, 22), (1.9, 1.2, 18), h=0.22), default=dict(SMALL, rock=lambda b, s: k_upright(b, s) if s.z1 > 0.4 else WORK["rock"](b, s)), land=dict(mat="field"), views=VIEW(1.5, 1.5, 0.3, 0.55))
item("mark2", lambda b: weeds(b, (1.1, 1.9, 22), (2.0, 1.2, 18), h=0.22), default=dict(SMALL, stone=k_marker), land=dict(mat="field"), views=VIEW(1.5, 1.5, 0.4, 0.55))


def f_cairn(b, at, r, h):
    g = b.rng
    n = max(4, round(h / 0.15))
    for k in range(n):
        z, R = h * (k + 0.45) / n, r * (1 - 0.82 * (k / (n - 1)) ** 1.15)
        for ring in (R - 0.1, R - 0.32, R - 0.54):
            if ring < 0 and ring < R - 0.2:
                continue
            c = max(1, int(2 * math.pi * max(ring, 0) / 0.25))
            for i in range(c):
                a = 2 * math.pi * (i + g.uniform(-0.2, 0.2) + 0.5 * (k % 2)) / c
                s = g.uniform(0.24, 0.34)
                b.mason.stone(b.m["stone"], (at[0] + max(ring, 0) * math.cos(a), at[1] + max(ring, 0) * math.sin(a), z), (math.cos(a + g.uniform(-0.5, 0.5)), math.sin(a)), (s, s * g.uniform(0.75, 1), h / n * g.uniform(1.25, 1.5)), "basalt", 14, pool=b.mason.boulders)
    for i in range(3):
        b.hit(Point(at).buffer(r * (1 - 0.27 * i), 5), h * i / 3, h * (i + 1) / 3, "cairn")


for _k, _z in (("cairn1", 0.3), ("cairn2", 0.6)):
    item(_k, lambda b: weeds(b, (0.7, 1.0, 20), (2.3, 2.1, 20), h=0.22), default=dict(SMALL, rock=k_skip), land=dict(mat="field"), views=VIEW(1.5, 1.5, _z, 0.6 + _z / 3))


def latrine_more(b):
    H = 3.0
    b.door((1.55, 0.3), head=2.1, beam=0.3, leaf=(0, 92))
    b.roof(H, straight=True, spouts=[((6.6, 2.4), (7.05, 2.4))])
    for x, y, t in ((3.6, 0.3, 0), (5.2, 0.3, 0), (2.2, 5.1, 0), (4.4, 5.1, 0), (0.3, 2.6, 90)):
        b.roman_window(x, y, t, 0.6, 2.0, 0.55, bars=3)
    limed(b, box(0, 0, 6.6, 5.4), H)
    ch = Polygon([(.6, 3.7), (4.9, 3.7), (4.9, .6), (5.15, .6), (5.15, 3.95), (.6, 3.95)])
    for g in polys(ch.buffer(0.09, join_style="mitre").difference(ch).intersection(box(0.6, 0.6, 5.39, 4.19))):
        prism(b.m["stone"], g, -0.1, 0.045, "limestone", ease=0.012)
    prism(b.m["water"], ch, 0.0, 0.02, "liquid", (0.08, 0.12, 0.12))
    b.hit(ch.buffer(0.09, join_style="mitre"), 0, 0.045, "water channel")
    put(b, (0.95, 1.2, "bucket"),)


item("latrine", latrine_more, default=dict(CITY, stone=lambda b, s: k_seats(b, s) if s.w > 2 else k_rim(b, s, style="roman"), hole=k_skip, water=k_skip), roman=True, views=[((-4, -6, 3.2), (3.3, 2.7, 1.2), 24), ((2.9, 1.0, 1.75), (4.2, 4.4, 0.6), 13, 90)])
