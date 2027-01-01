"""Group 9 of the plans: hidden places, ruins, Gamla and Arbel village."""

import math
from types import SimpleNamespace

import numpy as np
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .build import Mesh
from .catalog import DEFAULT, k_skip
from .catalog_faith import SYN, bath_before, f_mikveh, girders, hallcol
from .catalog_farm import PAINTED
from .catalog_kit import KIT, WORK, Warp, arch, cave, crags, fallen, k_low, k_rim, k_stones, leaves, mound, put, rock_of
from .catalog_water import reeds_at, sunk
from .catalog_work import FIELDSTONE, item, weeds
from .masonry import polys, prism

FIELD = dict(style="field", name="wall")
IRON = (0.1, 0.085, 0.075)


def k_upright(b, s):
    """A rough stone set on end."""
    h = s.z1
    b.boulder((s.x, s.y, h * 0.46), (-math.sin(math.radians(s.turn)), math.cos(math.radians(s.turn))), (s.w, s.d, h * 1.1), "basalt", 9)


def f_grass(b, seed):
    """Weeds grown over a ruin, on the ground and against its walls."""
    x0, y0, x1, y1 = unary_union([Polygon(s["pts"]).buffer(0) for s in b.p.shapes if s["col"] == "wall"]).bounds
    full = unary_union([Polygon(s["pts"]).buffer(0.1) for s in b.p.shapes if s["col"] in ("wall", "block", "rock", "stone", "wood")])
    r = b.rng
    n = int((x1 - x0) * (y1 - y0) / 3.2)
    S = []
    while len(S) < n:
        p = (r.uniform(x0 - 0.5, x1 + 0.5), r.uniform(y0 - 0.5, y1 + 0.5))
        if full.distance(Point(p)) > 0:
            S.append((*p, r.randint(14, 30)))
    weeds(b, *S, top=1.1)


# ------------------------------------------------------ 68 to 70. hidden places

def k_tent(b, s):
    """A cloak-cloth tent: over a rope between two posts and down to pegs on both sides."""
    f = P.frame((s.x, s.y), s.turn)
    r = b.rng
    L, W, H = s.w / 2, 1.35, 1.68
    c = r.choice(((0.2, 0.16, 0.12), (0.3, 0.25, 0.18), (0.24, 0.17, 0.12)))
    nu, nv = 14, 17
    V = []
    for d in (0.0, 0.012):
        for i in range(nu):
            for j in range(nv):
                u, v = -1 + 2 * i / (nu - 1), -1 + 2 * j / (nv - 1)
                sag = 0.07 * (1 - u * u) + 0.05 * math.sin(math.pi * abs(v)) * (1.3 - abs(u))
                V.append(f(L * u * (1 + 0.05 * math.cos(3 * v)), W * v, max(0.05, H * (1 - abs(v) ** 0.94) + 0.06 - sag) + d))
    G = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
    k = nu * nv
    b.m["fittings"].add(np.array(V), [q[::-1] for q in G] + [tuple(a + k for a in q) for q in G], "wool", c, True)
    P.bar(b.m["wood"], [f(-L - 0.5, 0, 0.05), f(-1.2, 0, H), f(0, 0, H - 0.06), f(1.2, 0, H), f(L + 0.5, 0, 0.05)], 0.011, r, (0.42, 0.34, 0.22), "palm_rope", 6)
    for u in (-0.95, 0, 0.95):
        for v in (-1, 1):
            P.bar(b.m["wood"], [f(L * u, v * (W + 0.02), 0.14), f(L * u, v * (W + 0.12), -0.1)], 0.018, r, P.WOOD, "wood", 6)
    for v in (-1, 1):
        for t0, t1, z0, z1 in ((0.72, 1.0, 0, 0.45), (0.45, 0.72, 0.42, 0.9), (0.12, 0.45, 0.88, 1.45)):
            b.hit(Polygon([f(-L, v * W * t0)[:2], f(L, v * W * t0)[:2], f(L, v * W * t1)[:2], f(-L, v * W * t1)[:2]]).buffer(0), z0, z1, "tent")


def k_bedroll(b, s):
    b.prop("bed_mat_a", s.x, s.y, 0, s.turn + 90, solid=False)
    b.prop(b.rng.choice(("blanket_a", "blanket_b", "blanket_c")), s.x, s.y, 0.05, s.turn + 90, solid=False)


def k_seatlog(b, s):
    if s.z1 > 1:                                                           # a tent pole, or a post of the donkey line
        return DEFAULT["wood"](b, s)
    f = P.frame((s.x, s.y), s.turn)
    P.bar(b.m["wood"], [f(-s.w / 2, 0, s.z1 * 0.45), f(0, 0.02, s.z1 * 0.47), f(s.w / 2, 0, s.z1 * 0.45)], [s.z1 * 0.5, s.z1 * 0.46], b.rng, (0.24, 0.18, 0.12), "bark", 13, 0.03)
    b.hit(s.q, 0, s.z1 * 0.92, "log")


def bandits_more(b):
    P.fire(b.m["fittings"], b.mason, (8.0, 6.6), 0.45, b.rng, lit=True)
    put(b, (7.0, 7.6, "pot_b"), (9.2, 7.5, "bowl_a"), (6.2, 3.2, "chest", 20), (5.0, 3.2, "sack_b"), (7.6, 1.8, "fold_red"), (2.6, 11.0, "tether"), (3.6, 11.4, "pack_saddle"), (1.6, 10.6, "straw_heap_low"), (9.6, 6.8, "water_skin"), (5.8, 4.4, "pannier", 30))
    P.bar(b.m["wood"], [(2.0, 11.3, 1.0), (2.6, 11.75, 0.94), (3.2, 12.2, 1.0)], 0.012, b.rng, (0.42, 0.34, 0.22), "palm_rope", 6)
    for x, y, q in ((10.95, 5.9, 0.1), (5.0, 5.9, -0.12)):
        P.spear(b.m["fittings"], (x, y, 0.02), (x + q, y + 0.35, 1.9), b.rng) if False else None
    weeds(b, (3.4, 5.4, 22), (12.6, 5.2, 22), (10.4, 12.8, 26), (6.2, 13.0, 22), (14.8, 10.2, 26), (1.2, 8.8, 24))


item("bandits", bandits_more, default=dict(WORK, cloth=k_tent, reed=k_bedroll, ash=k_skip, wood=k_seatlog, goods=DEFAULT["goods"]), what=[(8.0, 6.6, "skip@block")], land=dict(mat="field"),
     views=[((-2.5, -5, 4.4), (8, 8, 0.6), 25), ((9.6, 3.4, 1.7), (6.4, 10.4, 0.7), 20), ((13.2, 2.0, 4.0), (7, 9, 0.4), 20)])


def cave_before(b):
    rock_of(b)
    bath_before(b)
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] in ("rock", "water", "hole") and s["z1"] <= 0.1}


def curb(b, x, y, r=0.32, h=0.3):
    """A low ring of cut rock round a cistern mouth, with its lid leaning by."""
    q = Point(x, y).buffer(r + 0.24, 12).difference(Point(x, y).buffer(r, 12))
    prism(b.m["stone"], q, -0.02, h, "limestone", ease=0.03)
    sunk(b, Point(x, y).buffer(r, 10), 3.0, -1.4, t=0.1, wall="limestone")
    P.plank(b.m["wood"], (x - r - 0.16, y, h + 0.03), (x + r * 0.1, y, h + 0.03), 0.8, 0.05, b.rng, P.GREYWOOD, "timber", up=(0, 0, 1))
    b.hit(Point(x, y).buffer(r + 0.24, 6), 0, h + 0.05, "cistern mouth")


def caves_more(b):
    C = [[(2.6, .3), (4.4, .3), (4.6, 3.0), (7.0, 3.4), (7.2, 7.8), (4.8, 8.6), (1.6, 7.6), (1.4, 3.6), (2.6, 3.0)], [(6.8, 5.0), (10.4, 5.2), (10.4, 6.5), (6.8, 6.4)],
         [(11.3, .4), (13.0, .4), (13.2, 3.0), (15.8, 3.2), (15.9, 8.2), (10.2, 8.6), (10.0, 3.4), (11.4, 3.0)], [(12.0, 8.0), (13.2, 8.0), (13.4, 10.4), (15.4, 10.6), (15.6, 14.0), (10.4, 14.2), (10.2, 10.6), (12.0, 10.4)], [(15.6, 5.2), (19.4, 5.0), (19.4, 6.4), (15.6, 6.4)],
         [(19.0, 3.2), (24.4, 3.0), (24.6, 8.6), (19.2, 8.8)], [(21.0, 0), (22.4, 0), (22.4, 3.4), (21.0, 3.4)], [(24.2, 5.4), (27.2, 5.4), (27.2, 6.7), (24.2, 6.7)], [(26.8, 3.2), (32.4, 3.4), (32.2, 9.4), (27.0, 9.6)]]
    H = (2.35, 1.95, 2.35, 2.2, 1.95, 2.3, 2.0, 1.95, 2.35)
    q = Polygon()
    R = []
    for c, h in zip(C, H):                                                 # every room as itself less those already cut higher
        R.append((Polygon(c).buffer(0), h))
    cave(b, [(.2, 1.4), (7, .6), (14, 1.2), (21, .5), (28, 1.2), (33.8, .7), (33.8, 15.8), (.2, 15.8)], R, 5.0, "limestone", pits=[box(29.2, 5.4, 31.6, 8.8).buffer(0.6, join_style="mitre"), Point(28.0, 8.6).buffer(0.38)])
    curb(b, 28.0, 8.6)
    crags(b, (0.4, 1.5, 1.6, 2.8), (8.2, 0.7, 2.2, 1.5), (15.4, 1.1, 2.4, 2.4), (18.4, 0.8, 1.8, 1.2), (25.0, 0.8, 2.6, 1.9), (33.4, 0.9, 1.8, 3.0), (0.0, 8.5, 2.4, 3.6), (34.0, 9.0, 2.6, 3.2), (6.0, 0.5, 1.4, 0.8))
    L = Polygon([(.3, -3.4), (33.7, -3.6), (33.7, .3), (28, .8), (21, .1), (14, .8), (7, .2), (.3, 1.0)])
    prism(b.m["stone"], L.buffer(0.3), -0.3, 0.05, "limestone", (0.45,) * 3, ease=0.04)
    b.hit(L, -0.1, 0.05, "ledge")
    P.fire(b.m["fittings"], b.mason, (4.2, 5.8), 0.42, b.rng)
    put(b, (5.9, 7.2, "jar_a"), (6.4, 4.4, "pot_b"), (3.0, 7.0, "bowl_wide"), (2.0, 4.2, "quern_new"), (14.9, 4.0, "stool"), (10.9, 7.6, "jar_a"), (20.2, 5.4, "sack_big"), (20.0, 6.4, "sack_big", 40), (22.0, 3.8, "carry_basket", 0, 1.2), (27.6, 4.2, "fold_nat"))
    r = b.rng
    for k in range(4):
        P.spear(b.m["fittings"], (15.35, 6.7 + 0.22 * k, 0.02), (15.62, 6.75 + 0.22 * k, 1.98), r)
    b.hit(box(15.3, 6.6, 15.8, 7.5), 0, 1.9, "spears")


item("caves", caves_more, before=cave_before, default=dict(WORK, block=k_skip, cloth=k_bedroll, goods=DEFAULT["goods"]), masonry=dict(style="dry", name="wall"), goals={"cistern": (27.6, 7.6)},
     views=[((9, -19, 5.5), (17, 2, 1.6), 21), ((3.4, 1.8, 1.7), (4.6, 7.0, 0.8), 15, 110), ((11.4, 4.2, 1.7), (13.4, 12, 1.0), 15, 110), ((27.4, 4.0, 1.7), (31.0, 8.6, 0.1), 15, 110)])


def sword(m, a, d, r, l=0.62):
    """A short straight sword: a = pommel, d = the way it points."""
    a, d = np.array(a, float), np.array(d, float) / np.linalg.norm(d)
    side = np.cross(d, (0.3, 0.5, 0.81))
    side /= np.linalg.norm(side)
    P.plank(m, a + d * 0.15, a + d * (0.15 + l), 0.046, 0.007, r, (0.3, 0.29, 0.28), "iron", up=side)
    P.bar(m, [a + d * 0.02, a + d * 0.15], 0.015, r, (0.3, 0.2, 0.12), "wood", 8)
    P.plank(m, a + d * 0.14, a + d * 0.165, 0.1, 0.03, r, (0.3, 0.2, 0.12), "wood", up=side)
    P.turned(m, [(0, -0.022), (0.022, -0.01), (0.022, 0.012), (0, 0.022)], a, 10, "wood", (0.3, 0.2, 0.12), r)


def k_armrack(b, s, face=1):
    """A rail rack: spears standing, swords hung on pegs between them."""
    f = P.frame((s.x, s.y), s.turn)
    r = b.rng
    for u in (-s.w / 2 + 0.05, s.w / 2 - 0.05):
        for v in (-0.12, 0.12):
            P.plank(b.m["wood"], f(u, v, 0), f(u, v, 1.35), 0.07, 0.06, r, P.WOOD, "timber")
        P.plank(b.m["wood"], f(u, -0.17, 0.05), f(u, 0.17, 0.05), 0.08, 0.06, r, P.WOOD, "timber")
    for z in (0.35, 1.3):
        for v in (-0.12, 0.12):
            P.plank(b.m["wood"], f(-s.w / 2, v, z), f(s.w / 2, v, z), 0.05, 0.06, r, P.WOOD, "timber")
    n = int(s.w / 0.19)
    for i in range(n):
        u = -s.w / 2 + 0.2 + (s.w - 0.4) * i / (n - 1)
        if i % 3:
            P.spear(b.m["fittings"], f(u, 0.02, 0.02), f(u + r.uniform(-0.03, 0.03), -0.02, r.uniform(1.75, 1.98)), r)
        else:
            sword(b.m["fittings"], f(u, 0.17 * face, 1.22), (0, 0, -1), r)
    b.hit(s.q, 0, 1.5, "rack")


def armory_more(b):
    R = [([(7.6, -.4), (8.8, -.4), (9.0, 2.6), (10.6, 4.0), (10.4, 5.4), (7.8, 3.6)], 1.95), ([(9.4, 4.4), (10.6, 4.2), (10.4, 6.2), (13.8, 6.8), (14.2, 12.4), (4.4, 12.8), (4.0, 7.2), (9.2, 6.2)], 2.6),
         ([(5.6, 12.2), (6.8, 12.2), (6.8, 13.4), (5.6, 13.4)], 1.9), (box(3.8, 13.2, 7.0, 15.8), 2.2), ([(2.0, 14.0), (4.2, 14.0), (4.2, 15.2), (2.0, 15.2)], 1.9), ([(1.2, .2), (2.4, .2), (2.4, 15.2), (1.2, 15.2)], 1.9)]
    pool = box(4.35, 13.75, 6.55, 15.4)
    cave(b, [(.2, 1.0), (6, .4), (12, 1.2), (17.8, .7), (17.8, 16.8), (.2, 16.8)], R, 4.4, "basalt", floor="basalt_worn", pits=[pool.buffer(0.1, join_style="mitre")])
    sunk(b, pool, 2.6, -0.3, [(box(4.35, 13.75, 4.85, 15.4), -0.55), (box(6.05, 13.75, 6.55, 15.4), -0.55)], t=0.12, wall="basalt_worn", rgb=(0.02, 0.035, 0.035))
    crags(b, (4.6, 0.5, 2.6, 2.0), (11.4, 1.0, 2.6, 2.6), (15.6, 0.8, 2.4, 1.5), (0.2, 4.6, 1.6, 2.6), (17.9, 6.0, 2.4, 2.8), (0.1, 11.0, 1.8, 2.2), mat="basalt")
    r = b.rng
    for i in range(7):                                                     # swords laid out on the bench
        sword(b.m["fittings"], (8.0 + 0.27 * i, 8.75, 0.83), (0.12, 1, 0), r)
    for k in range(4):
        P.shield(b.m["fittings"], (5.6 + 0.75 * k, 7.35 + (-0.12) * k, 0.01), (0.1, 1), 0.13, r, (0.2, 0.1, 0.05), 0.58, 0.98)
    b.hit(Polygon([(5.2, 7.1), (8.2, 6.7), (8.2, 7.1), (5.2, 7.6)]), 0, 1.0, "shields")
    put(b, (13.3, 9.2, "chest", 90), (12.9, 7.4, "jar_a"), (10.6, 9.0, "stool"))


item("armory", armory_more, before=cave_before, default=dict(WORK, goods=DEFAULT["goods"]), what=[(12.6, 11.9, "armrack@wood", dict(face=-1)), (9.2, 12.1, "armrack@wood", dict(face=-1)), (4.6, 9.4, "armrack@wood", dict(face=-1)), (9.0, 9.0, "armtable@wood")],
     goals={"tunnel": (1.8, 7.0)}, views=[((8.0, -11, 2.8), (8.4, 3, 1.3), 22), ((12.8, 7.6, 1.8), (6.6, 11.6, 0.9), 14, 180), ((6.4, 12.2, 1.6), (5.0, 15.2, 0.2), 15, 80)])


def k_armtable(b, s):
    P.table(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1, s.turn, b.rng)
    b.table_hit(s, "table")


# ------------------------------------------------------- 71, 72. mound and gate

def mound_before(b):
    q = next(Polygon(s["pts"]) for s in b.p.shapes if s["col"] == "low")
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] in ("low", "earth")}
    mound(b, q.buffer(0.3), 1.0, 0.42, "field", rough=0.12, name="mound", steps=4)


item("mound1", None, before=mound_before, default=dict(WORK, block=k_upright), masonry=FIELDSTONE, land=dict(mat="field"), goals={"on top": (9, 8, 1.0)}, views=[((-5, -9, 5), (9, 7, 1), 25), ((9.6, 1.6, 2.2), (8, 9.4, 1.5), 22)])
item("mound2", lambda b: b.mason.pave(b.m["stone"], Polygon([(3.1, 5.9), (4.9, 5.7), (5.0, 9.9), (3.7, 10.0)]), 1.06, 0.55, "basalt_worn", 0.1, 0.015, 0.02), before=mound_before, default=dict(WORK, block=k_upright), masonry=FIELDSTONE, land=dict(mat="field"),
     goals={"on top": (9, 7.6, 1.0)}, views=[((-5, -9, 5), (9, 7, 1), 25), ((2.2, 11.6, 2.4), (8, 6.4, 1.2), 22)])


def k_stub(b, s):
    """What is left of a great tower: its outer courses and a rubble core."""
    b.lay([(s.q.difference(s.q.buffer(-1.2, join_style="mitre")), 0, s.z1), (s.q.buffer(-1.2, join_style="mitre"), 0, s.z1 - 0.45)], style="field", cap=0.55, name="old tower")


def oldgate_more(b):
    r = b.rng
    S = []
    while len(S) < 40:
        p = (r.uniform(-1, 36), r.uniform(-7, 18))
        if not any(Polygon(s["pts"]).buffer(0.15).contains(Point(p)) for s in b.p.shapes if s["col"] in ("wall", "block", "pave")):
            S.append((*p, 26))
    weeds(b, *S)
    for i in range(16):
        x, y = r.choice((r.uniform(2, 13.5), r.uniform(21, 32.6))), r.choice((3.4, 9.0, 14.0)) + r.uniform(-1.2, 1.2)
        k = r.uniform(0.25, 0.5)
        if not any(Polygon(s["pts"]).distance(Point(x, y)) < 0.5 for s in b.p.shapes if s["col"] in ("wall", "block", "pave")):
            b.boulder((x, y, k * 0.35), (1, r.uniform(-1, 1)), (k * 1.3, k, k * 0.9), "basalt", 8)


item("oldgate", oldgate_more, default=WORK, masonry=dict(style="field", name="wall", cap=0.6), what=[(11.0, -4.0, "stub@block"), (23.6, -4.0, "stub@block"), (14.0, -.5, "upright@stone")], land=dict(mat="field"),
     views=[((-9, -21, 11), (17, 6, 0.8), 22), ((17.4, -9.6, 1.75), (17.4, 9, 1.6), 20), ((23.4, 9.0, 2.0), (31, 10.4, 1.0), 18)])


# -------------------------------------------------------------- 73. Gamla

def gsyn_more(b):
    H, top = 5.4, 5.02
    b.door((0.45, 8.3), head=2.6, beam=0.35)
    leaves(b, (0.98, 7.5), (0.98, 9.3), 2.55, 92)
    b.door((15.5, 0.5), head=2.2, beam=0.3, leaf=(0, 92))
    b.door((4.6, 8.7), head=2.6, beam=0.35)
    for y in (5.2, 11.6):
        b.door((2.5, y), head=2.0, beam=0.25)
    girders(b, [((4.8, y), (24.9, y)) for y in (4.4, 13.0)] + [((x, 4.4), (x, 13.0)) for x in (8.4, 21.4)] + [((x, 4.4), (x, 13.0)) for x in (11.7, 15.0, 18.3)], top - 0.02, 0.32)
    b.roof(H, spouts=[((x, 0.0), (x, -0.45)) for x in (6, 12, 20)] + [((x, 17.4), (x, 17.85)) for x in (6, 13, 20)])
    for x in (8.0, 11.8, 19.0, 22.6):
        b.window(x, 0.5, 0, 0.55, 3.4, 0.75, deep=1.3)
        b.window(x, 16.9, 0, 0.55, 3.4, 0.75, deep=1.3)
    for y in (4.4, 8.6, 12.8):
        b.window(25.25, y, 90, 0.55, 3.4, 0.75, deep=1.3)
    b.window(0.45, 14.2, 90, 0.4, 2.0, 0.5, deep=1.3)
    b.window(0.45, 2.8, 90, 0.4, 2.0, 0.5, deep=1.3)
    b.coat(box(4.9, 1.0, 24.9, 16.6), [(1.2, H, *PAINTED[1][2:])])
    from .catalog_faith import lectern
    lectern(b, 14.0, 7.6)
    put(b, (2.0, 15.8, "jar_a"), (3.6, 13.4, "stool"), (2.4, 13.8, "table"), (1.4, 1.6, "chest"), (3.4, 1.6, "jar_a"), (12.4, 6.6, "stool"))


item("gsyn", gsyn_more, default=dict(SYN, stone=hallcol(5.02)), masonry=dict(style="squared", name="wall", cap=0.7), views=[((-13, -14, 9), (12, 9, 2.4), 24), ((6.6, 8.6, 1.75), (20, 9.4, 1.9), 15, 260), ((23.6, 15.4, 2.6), (10, 4.6, 1.8), 15, 260), ((2.0, 12.4, 1.7), (2.8, 16.4, 0.8), 14, 60)])


def ghall_more(b):
    H = 4.6
    for x in (4.1, 8.0, 11.9):
        b.door((x, 0.45), head=2.4 if x != 8.0 else 2.7, beam=0.32)
    leaves(b, (7.1, 0.98), (8.9, 0.98), 2.65, 92)
    for x in (5.4, 10.5):
        Y = (0.86, 3.22, 3.98, 7.02, 7.78, 10.82, 11.58, 14.06)
        for a, c in zip(Y[::2], Y[1::2]):
            arch(b, (x, a), (x, c), 2.75, H, 0.62, rise=min(1.35, (c - a) / 2 - 0.02), ring=0.36)
    b.roof(H, spouts=[((x, 14.9), (x, 15.35)) for x in (4, 12)] + [((0.0, 7), (-0.45, 7)), ((15.8, 7), (16.25, 7))])
    for y in (3.6, 7.4, 11.4):
        b.window(0.45, y, 90, 0.5, 2.7, 0.7, deep=1.3)
        b.window(15.35, y, 90, 0.5, 2.7, 0.7, deep=1.3)
    b.window(8.0, 14.45, 0, 0.5, 2.7, 0.7, deep=1.3)
    put(b, (7.4, 12.6, "jug", 0, 1, 0.8), (8.6, 12.6, "bowl_a", 0, 1, 0.8), (8.0, 13.5, "stool"), (2.4, 13.4, "chest"))


item("ghall", ghall_more, default=dict(WORK, stone=hallcol(4.6)), masonry=dict(style="squared", name="wall", cap=0.7), views=[((-8, -11, 7), (8, 7, 2), 24), ((7.4, 1.8, 1.75), (9.0, 12, 1.9), 15, 220), ((13.2, 1.8, 1.75), (4, 10, 2.0), 15, 220)])


def gpress_more(H, doors, wins, things):
    def f(b):
        for at in doors:
            b.door(at, head=1.95, beam=0.25)
        b.roof(H, spouts=[((2.2, 0.05), (2.2, -0.4))])
        for w in wins:
            b.window(*w, 0.34, 1.6, 0.44)
        put(b, *things)
    return f


def press3_more(b):
    arch(b, (6.6, 0.68), (6.6, 5.02), 1.35, 3.0, 0.5, rise=1.15, ring=0.34)
    gpress_more(3.0, [(5.0, 0.35)], [(10.85, 3.0, 90), (0.35, 3.2, 90), (8.6, 5.85, 0), (2.6, 0.38, 0)], [(10.2, 1.0, "carry_basket", 0, 1.2), (9.6, 5.2, "jar_a"), (6.4, 1.2, "jar_c"), (4.0, 1.0 - 2.2, "carry_basket", 0, 1.2), (5.9, 5.0, "carry_basket", 0, 1.2)])(b)


item("press3", press3_more, default=DEFAULT, masonry=dict(style="squared", name="wall", cap=0.6), views=[((-4, -7, 3.6), (5.4, 2.6, 1.3), 24), ((5.2, 1.0, 1.7), (9.4, 4.0, 0.7), 15, 110), ((7.4, 1.2, 1.7), (1.4, 4.4, 0.8), 15, 110)])
item("press4", gpress_more(2.7, [(3.65, 0.35)], [(7.85, 3.0, 90), (0.35, 3.0, 90), (5.0, 5.75, 0)], [(7.0, 5.0, "jar_a"), (7.2, 1.0, "carry_basket", 0, 1.2), (6.5, 5.1, "ladle"), (2.0, -0.9, "carry_basket", 0, 1.2)]), default=DEFAULT, masonry=FIELD,
     views=[((-4, -6, 3.4), (4, 2.6, 1.2), 24), ((3.6, 1.0, 1.7), (6.0, 3.6, 0.6), 14, 90), ((7.0, 1.2, 1.7), (1.6, 4.6, 0.8), 14, 90)])


def press5_more(b):
    P.drum(b.m["stone"], (5.8, 3.2), 0.82, 0, 0.55, b.rng, "basalt_worn", hollow=0.16, lip=0.14)
    b.hit(Point(5.8, 3.2).buffer(0.8, 6), 0, 0.5, "crusher basin")
    f = Warp(b.m["stone"], lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] + 0.2 + (V[:, 0] - 4.2) * 0.3]))
    prism(f, Point(4.2, 1.7).buffer(0.52, 16).difference(Point(4.2, 1.7).buffer(0.09, 6)), 0, 0.28, "basalt_worn", ease=0.03)
    b.hit(Point(4.2, 1.7).buffer(0.5, 6), 0, 0.42, "millstone")
    P.turned(b.m["fittings"], [(0, 0), (0.12, 0), (0.2, 0.14), (0.19, 0.2), (0.13, 0.1), (0, 0.06)], (1.4, 4.6), 18, "pottery", (0.4, 0.2, 0.12), b.rng, 0.02) if False else None
    put(b, (6.9, 1.4, "mended_bowl"),)


item("press5", press5_more, default=DEFAULT, masonry=dict(style="field", name="wall", cap=0.6), what=[(5.8, 3.2, "skip@stone"), (4.2, 1.7, "skip@block"), (2.8, 4.4, "fallenbeam@wood")], views=[((-4, -6, 4.0), (4, 2.6, 0.6), 24), ((3.8, -0.4, 1.8), (4.8, 4.4, 0.4), 18)])


def k_fallenbeam(b, s):
    fallen(b, s)


def flour_more(b):
    cave(b, [(-.6, 7.3), (8.8, 7.3), (8.8, 12.4), (-.6, 12.4)], [([(3.4, 7.0), (4.6, 7.0), (4.8, 8.2), (3.4, 8.2)], 2.05), ([(3.3, 8.15), (4.8, 8.15), (6.6, 8.6), (6.6, 11.2), (2.0, 11.4), (1.8, 8.8)], 2.2)], 3.3, "basalt", floor="basalt_worn")
    b.door((3.5, 0.35), head=1.95, beam=0.25)
    b.door((4.0, 7.05), head=1.95, beam=0.25)
    b.roof(2.8, rooms_in=[(-0.2, -0.2), (8.4, -0.2), (8.4, 7.45), (-0.2, 7.45)], spouts=[((1.6, 0.05), (1.6, -0.4))])
    b.window(7.85, 5.6, 90, 0.34, 1.6, 0.44)
    b.window(0.35, 2.2, 90, 0.34, 1.6, 0.44)
    b.window(6.2, 0.38, 0, 0.34, 1.6, 0.44)
    put(b, (7.0, 1.2, "sack_b"), (6.5, 1.1, "sack_b", 40), (1.2, 1.2, "carry_basket", 0, 1.2), (2.4, 9.4, "jar_a"), (6.0, 9.2, "jar_a"), (6.0, 10.0, "jar_a"), (4.9, 6.2, "broom"))


item("flour", flour_more, before=rock_of, default=dict(WORK, goods=DEFAULT["goods"]), masonry=FIELD, views=[((-6, -8, 4.6), (4, 5, 1.3), 24), ((1.6, 1.6, 1.7), (6.2, 4.4, 0.8), 15, 110), ((4.0, 8.0, 1.65), (4.4, 10.8, 0.6), 14, 60)])


def gtower_more(b):
    c = np.array([0.0, 0.0])
    pt = lambda a, k: tuple(k * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
    gap = [pt(-103, 4.25), pt(-77, 4.25), pt(-77, 2.65), pt(-103, 2.65)]
    q = Polygon([pt(a, 4.25) for a in (-108, -103, -96, -90, -84, -77, -72)] + [pt(a, 2.66) for a in (-72, -77, -84, -90, -96, -103, -108)])
    b.p.gaps = [([(-0.75, -4.25), (0.75, -4.25), (0.62, -2.5), (-0.62, -2.5)], 2.5, 1.4)]
    b.door((0, -3.4), head=2.0, beam=0.3)
    b.walls.append((q, 2.3, 10.0))
    leaves(b, (-0.62, -2.5), (0.62, -2.5), 1.95, 80)
    for a, z in ((180, 3.2), (75, 5.6), (150, 6.4)):
        x, y = pt(a, 3.45)
        b.window(x, y, a + 90, 0.3, z, 0.6, deep=1.5)
    put(b, (0.5, 1.0, "sack_big"), (0.9, 0.4, "jar_a"), (-0.6, 0.2, "stool"))


item("gtower", gtower_more, default=WORK, masonry=dict(style="squared", name="wall", cap=0.6), goals={"top": (0.2, 0.4, 8.8)}, views=[((-9, -17, 5.6), (0, 0, 4.8), 26), ((-0.6, -1.7, 1.75), (1.2, 1.8, 2.8), 13, 120), ((-1.0, -0.8, 10.6), (1.0, 1.2, 8.9), 14)])
item("gsquare", lambda b: put(b, (9.4, 6.4, "jar_a"), (2.0, 7.4, "carry_basket", 0, 1.2), (13.8, 7.2, "sack_b")), default=WORK, masonry=FIELDSTONE, what=[(8.2, 6.2, "drumstone@stone")], views=[((-5, -7, 5), (8, 4.6, 0.6), 24), ((7.4, 2.2, 1.7), (11, 7.4, 0.9), 20)])


def k_drumstone(b, s):
    """A drum of basalt to stand things on."""
    P.drum(b.m["stone"], (s.x, s.y), s.r, 0, s.z1, b.rng, "basalt_worn")
    b.hit(s.q, 0, s.z1, "stone drum")


def k_goatbed(b, s):
    b.prop("straw_heap_low", s.x, s.y, 0, 0, 1.2, solid=False)


for _n, _what in ((1, []), (2, [(5.8, 5.6, "fallenbeam@wood")]), (3, []), (4, [(5.9, 5.4, "goatbed@reed")])):
    item(f"empty{_n}", None, default=WORK, masonry=dict(style="field", name="wall", cap=0.6), what=_what, land=dict(mat="field"), views=[((-4.5, -7, 4.6), (4, 3.6, 0.7), 24), ((3.4, -1.6, 1.75), (4.6, 5.0, 0.9), 20)])


def gspring_before(b):
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["col"] in ("water", "hole") or (s["col"] == "low" and s["z1"] <= 0.03)}
    q = box(2.86, 3.62, 6.42, 6.36)
    sunk(b, q, 0.8, -0.22, [(box(2.86, 3.62, 6.42, 3.62 + 0.36 * (3 - i)), -0.8 + 0.2 * (i + 1)) for i in range(3)], wall="basalt_worn", t=0.2, floor="basalt_worn", rgb=(0.05, 0.1, 0.1))
    b.mason.pave(b.m["stone"], box(2.5, 2.7, 6.7, 3.6), 0.03, 0.5, "basalt_worn", 0.1, 0.012, 0.012)
    from shapely.geometry import LineString as L
    prism(b.m["fittings"], L([(6.9, 4.6), (7.8, 3.4), (8.7, 1.4)]).buffer(0.34), -0.03, 0.012, "earth", (0.25, 0.2, 0.15))
    prism(b.m["water"], L([(6.6, 4.8), (7.8, 3.4), (8.7, 1.4)]).buffer(0.2), 0, 0.02, "liquid", (0.06, 0.1, 0.1))


def gspring_more(b):
    prism(Warp(b.m["stone"], lambda V: np.column_stack([V[:, 0], 6.34 - V[:, 2], V[:, 1]])), Polygon([(4.3, 0.42), (4.9, 0.42), (4.9, 0.52), (4.3, 0.52)]), 0, 0.34, "basalt_worn")
    P.bar(b.m["water"], [(4.6, 6.2, 0.54), (4.6, 5.98, 0.53), (4.6, 5.9, 0.2), (4.6, 5.88, -0.24)], [0.05, 0.035], b.rng, (0.2, 0.26, 0.26), "liquid", 8)
    reeds_at(b, (7.6, 4.4, 30, 0.7), (8.4, 2.8, 26, 0.6), (2.0, 6.6, 26, 0.6))
    put(b, (5.6, 2.2, "jar_a"), (1.9, 5.4, "jar_b"))


item("gspring", gspring_more, before=gspring_before, default=WORK, masonry=FIELD, land=dict(mat="field"), views=[((-2.4, -4.4, 3.0), (4.8, 4.8, 0.3), 25), ((3.2, 1.4, 1.7), (5.2, 6, 0.1), 22)])


# ---------------------------------------------------------- 74. dolmens

def k_capstone(b, s):
    """One great slab, rough on every side."""
    m, z0 = b.m["stone"], s.z0
    n = len(m.V)
    if z0 < 0.5:                                                           # slid off, one edge on the ground
        m = Warp(b.m["stone"], lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] - 0.36 * (V[:, 0] - 3.7)]))
        z0 = 0.52
    b.mason.rock(m, s.q.buffer(-0.12).buffer(0.14, quad_segs=3), z0 - 0.06, z0 + 0.4, "basalt", 0.09, seed=s.x * 7, top=0.06, step=0.16, taper=0.04)
    prism(m, s.q.buffer(-0.12), z0 - 0.05, z0 + 0.1, "basalt")
    b.hit_points(np.concatenate(b.m["stone"].V[n:]), "capstone") if z0 < 0.6 else b.hit(s.q, z0 - 0.05, z0 + 0.4, "capstone")


for _n in (1, 2, 3):
    item(f"dolmen{_n}", lambda b: weeds(b, (1.2, 2.0, 24), (4.9, 1.8, 22), (3.0, 5.2, 26), (4.8, 4.8, 20), (0.9, 4.4, 24)), default=dict(WORK, block=k_capstone, rock=lambda b, s: k_upright(b, s) if s.n <= 4 else WORK["rock"](b, s)), land=dict(mat="field"), views=[((-1.0, -2.6, 1.8), (3.1, 3.0, 0.8), 28), ((6.8, 0.2, 1.7), (3.2, 3.1, 0.7), 28)])


# --------------------------------------------------------- 75, 76. Arbel village

def k_flaxstook(b, s):
    """A bundle of flax stood on end to dry."""
    r = b.rng
    for _ in range(150):
        a, q = r.uniform(0, 6.3), math.sqrt(r.random())
        d = np.array([math.cos(a), math.sin(a), 0])
        p = np.array([s.x, s.y, 0])
        P.bar(b.m["fittings"], [p + d * q * s.r * 0.9, p + d * q * s.r * 0.32 + [0, 0, s.z1 * 0.62], p + d * q * s.r * 0.75 + [0, 0, s.z1 * r.uniform(0.92, 1.08)]], [0.005, 0.003], r, r.choice(((0.45, 0.38, 0.2), (0.5, 0.44, 0.26), (0.38, 0.34, 0.17))), "straw", 4)
    P.bar(b.m["fittings"], [(s.x + s.r * 0.36 * math.cos(t), s.y + s.r * 0.36 * math.sin(t), s.z1 * 0.62) for t in np.linspace(0, 6.2832, 15)], 0.012, r, (0.4, 0.32, 0.18), "palm_rope", 5)
    b.hit(s.q.buffer(-0.08), 0, s.z1 * 0.95, "flax")


def flax_more(b):
    r = b.rng
    for y in (2.4, 4.3, 6.2):                                              # flax hung over the racks
        for i in range(150):
            x = 10.75 + 3.3 * i / 149
            o = r.uniform(-0.03, 0.03)
            z = 1.62
            P.bar(b.m["fittings"], [(x, y - 0.1 + o, z - r.uniform(0.4, 0.62)), (x + 0.01, y - 0.045, z - 0.05), (x, y, z + 0.035), (x, y + 0.045, z - 0.05), (x + o, y + 0.1, z - r.uniform(0.4, 0.62))], 0.0045, r, r.choice(((0.45, 0.38, 0.2), (0.5, 0.44, 0.26))), "straw", 4)
    put(b, (4.4, 3.5, "mallet", 0, 1.2, 0.5), (2.9, 4.4, "straw_heap_low"), (9.0, 11.2, "carry_basket", 0, 1.3), (8.8, 1.7, "bucket"))


item("flax", flax_more, default=dict(WORK, stone=lambda b, s: k_rim(b, s, rgb=(0.06, 0.08, 0.05)) if s.w > 2 else k_stones(b, s), reed=k_flaxstook, goods=DEFAULT["goods"], water=k_skip), masonry=FIELDSTONE, views=[((-5, -7, 5.4), (8, 6, 0.5), 24), ((9.4, 1.8, 1.7), (12.6, 6, 1.0), 20), ((7.2, 5.6, 1.7), (4.2, 10, 0.3), 20)])


def f_basinsteps(b, at, w, d, n):
    c = box(at[0] - w / 2, at[1] - d / 2, at[0] + w / 2, at[1] + d / 2)
    Q = [rotate(c.buffer(-0.36 * i, join_style="mitre"), 2, origin=at) for i in range(n + 1)]
    sunk(b, Q[0], 0.9, -0.34, [(Q[i].difference(Q[i + 1]), -0.2 * (i + 1)) for i in range(n)], wall="limestone", t=0.2, floor="limestone", rgb=(0.05, 0.1, 0.1))
    b.mason.pave(b.m["stone"], Q[0].buffer(0.7, join_style="mitre").difference(Q[0].buffer(0.02)).difference(box(0, 6.0, 9, 9)), 0.03, 0.5, "limestone", 0.1, 0.012, 0.012)


item("aspring", lambda b: (reeds_at(b, (1.0, 5.6, 24, 0.6), (7.2, 5.4, 26, 0.6)), put(b, (2.0, 1.0, "jar_a"), (5.9, 1.1, "jar_b"))), before=lambda b: b.done.update(i for i, s in enumerate(b.p.shapes) if s["col"] in ("low", "water")), default=dict(WORK, water=k_skip), masonry=FIELD, views=[((-2.4, -4.4, 3.2), (4, 3.8, 0.1), 25), ((6.6, 0.8, 1.7), (3.4, 4.6, 0), 22)])
