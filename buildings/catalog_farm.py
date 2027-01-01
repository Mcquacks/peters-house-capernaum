"""Group 4: Roman post, bathhouse, tombs, lepers' camp, threshing floors, field towers, sheepfolds."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .catalog import CATALOG, DEFAULT, k_heap, k_rock
from .masonry import orient, polys, prism


# --------------------------------------------------------- 12a. Roman post

def k_cot(b, s):
    P.bed(b.m["wood"], (s.x, s.y), min(s.w, s.d), max(s.w, s.d), s.turn - 90, b.rng, s.z1, b.rng.choice(((0.3, 0.07, 0.045), (0.33, 0.24, 0.15), (0.26, 0.07, 0.05))))
    b.hit(s.q, 0, s.z1 + 0.05, "bed")


def k_rack(b, s):
    """A rail for spears, with shields leaning under it."""
    f = P.frame((s.x, s.y), s.turn)
    w = b.m["wood"]
    for x in (-0.46, 0.46):
        for y in (-0.17, 0.17):
            P.plank(w, f(x * s.w, y, 0), f(x * s.w, y, s.z1 - 0.1), 0.06, 0.06, b.rng, P.WOOD, "timber")
    for z in (0.12, s.z1 - 0.14):
        for y in (-0.17, 0.17):
            P.plank(w, f(-s.w / 2, y, z), f(s.w / 2, y, z), 0.07, 0.045, b.rng, P.WOOD, "timber")
    out = 1 if s.x > 3 else -1                                             # the room lies to the east of it
    for i in range(6):
        x = (-0.4 + 0.16 * i) * s.w
        P.spear(b.m["fittings"], f(x, 0.02, 0.02), f(x + 0.02, 0.0, 1.95 + 0.04 * (i % 2)), b.rng)
    n = f(0, out * 1.0)[:2] - f(0, 0)[:2]
    for i in range(3):
        q = f((-0.32 + 0.32 * i) * s.w, out * 0.36)
        P.shield(b.m["fittings"], (q[0], q[1], 0.01), n, 0.13, b.rng, (0.3, 0.05, 0.035) if i != 1 else (0.32, 0.06, 0.04), 0.58, 0.98)
    b.hit(s.q, 0, 2.3, "arms rack")
    b.hit(Polygon([f(x, y)[:2] for x, y in ((-s.w * 0.46, out * 0.2), (s.w * 0.46, out * 0.2), (s.w * 0.46, out * 0.52), (-s.w * 0.46, out * 0.52))]), 0, 1.0, "shields")


def k_hearth(b, s):
    P.fire(b.m["fittings"], b.mason, (s.x, s.y), s.r * 0.9, b.rng)
    b.hit(Point(s.x, s.y).buffer(s.r, 5), 0, 0.22, "fire")


def helmet(b, x, y, z, turn):
    P.turned(b.m["fittings"], [(0.115, 0.0), (0.12, 0.05), (0.112, 0.11), (0.08, 0.165), (0.03, 0.19), (0.0, 0.215)], (x, y, z), 24, "bronze", (0.5,) * 3, b.rng, 0.0, (1, 1.12))
    f = P.frame((x, y, z), turn)
    P.plank(b.m["fittings"], f(-0.11, 0.12, 0.03), f(0.11, 0.12, 0.03), 0.09, 0.004, b.rng, (0.5,) * 3, "bronze")


WHITE = ("whitewash", (0.5, 0.5, 0.5))
RED = ("plaster", (0.36, 0.1, 0.06))
LIME = [(0.6, 3.1, *WHITE)]
PAINTED = [(0.0, 0.6, *RED), (0.6, 0.66, *WHITE), (0.66, 0.69, *RED), (0.69, 1.95, *WHITE), (1.95, 2.03, *RED), (2.03, 3.0, *WHITE)]


def tall(bands, top):
    """The same coat of lime on a higher wall."""
    return [*bands[:-1], (bands[-1][0], top, *bands[-1][2:])]


def post_more(b):
    b.door((2.9, 6.5), head=2.1, beam=0.3, leaf=(0, 95))
    b.door((8.7, 6.5), head=2.1, beam=0.3, leaf=(0, 95))
    b.roof(3.0, straight=True, spouts=[((3.9, 6.25), (3.9, 5.8)), ((10.6, 6.25), (10.6, 5.8))])
    for x, y, t in ((0.4, 9.6, 90), (4.4, 10.8, 0), (8.4, 10.8, 0), (12.7, 8.4, 90), (5.2, 6.5, 0), (11.6, 6.5, 0)):
        b.roman_window(x, y, t, 0.6, 1.8, 0.9, bars=3)
    # white lime outside over a bare foot; the yard side stays bare stone; painted rooms (as at South Shields)
    b.coat(box(-1, -1, 14, 12).difference(box(0.3, 0.3, 12.8, 10.9)), LIME)
    b.coat(box(0.6, 6.7, 6.1, 10.6), PAINTED)
    b.coat(box(6.3, 6.7, 12.5, 10.6), PAINTED)
    from .catalog_town import tablet, coins
    tablet(b, 3.2, 9.75, 0.75, 4)
    helmet(b, 3.9, 9.8, 0.75, 180)
    for x, y, n, z in ((2.8, 9.7, "cup_a", 0.75), (2.75, 9.9, "jug", 0.75), (3.0, 9.15, "stool", 0), (3.9, 9.1, "stool", 0), (5.7, 10.4, "jar_a", 0), (5.2, 10.45, "jar_c", 0), (6.8, 7.2, "chest", 0), (12.1, 7.1, "chest", 0), (8.35, 10.2, "sandals", 0), (10.55, 10.2, "sandals", 0), (10.55, 9.2, "water_skin", 0),
                       (4.2, 2.9, "pot_b", 0), (4.0, 1.9, "bowl_a", 0), (9.6, 4.3, "straw_heap_low", 0), (11.9, 4.5, "bucket", 0), (1.1, 5.4, "firewood", 0), (1.0, 5.0, "jar_a", 0)):
        b.prop(n, x, y, z, 30 * x if n not in ("chest",) else 0, 1.0, solid=False if n in ("sandals", "straw_heap_low") else None)
    for i in range(3):                                                     # practice posts and spears in the yard
        P.spear(b.m["fittings"], (6.3 + 0.13 * i, 6.12, 0.02), (6.32 + 0.13 * i, 6.28, 1.9), b.rng)
    b.hit(box(6.26, 6.08, 6.62, 6.32), 0, 1.9, "spears")
    P.bar(b.m["wood"], [(3.4, 4.9, -0.3), (3.4, 4.9, 1.7)], 0.085, b.rng, P.GREYWOOD, "timber", 10)
    b.hit(Point(3.4, 4.9).buffer(0.09, 3), 0, 1.7, "practice post")


CATALOG["post"] = dict(
    more=post_more, masonry=dict(style="roman", name="wall"),
    what=[(1.1, 8.6, "rack"), *[(x, 9.55, "cot") for x in (7.2, 9.5, 11.6)], (3.4, 2.4, "hearth"), (5.3, 7.6, "lidchest"), (3.4, 9.75, "wood")],
    views=[((-3.5, -6.0, 6.6), (6.5, 5, 0.8), 24), ((6.0, 0.9, 1.7), (5.4, 6.5, 1.2), 20), ((4.9, 7.3, 1.65), (1.8, 9.4, 0.9), 17, 80), ((6.8, 7.0, 1.7), (10.4, 9.8, 0.6), 17, 80), ((7.4, 2.4, 1.6), (11, 3.0, 0.9), 22)])


# ------------------------------------------------------------ 12b. bathhouse

def k_furnace(b, s):
    """The furnace: squared stone with an arched mouth, open to the stoking place."""
    f = P.frame((s.x, s.y), 0)
    M = Polygon([(s.x + 0.0, 2.8), (12.6, 2.8), (12.6, 3.3), (s.x + 0.0, 3.3)])
    b.mason.lay(b.m["stone"], [(s.q, -0.1, s.z1)], [(M, -0.2, 0.5)], style="squared", cap=0.35)
    b.hit(s.q, 0, s.z1, "furnace")
    prism(b.m["fittings"], box(s.x + 0.0, 2.8, 12.35, 3.3), -0.03, 0.03, "ash", (0.1,) * 3)
    for i in range(7):
        P.bar(b.m["fittings"], [(11.75, 2.88 + 0.055 * i, 0.06), (12.45 + 0.1 * (i % 3), 2.9 + 0.05 * i, 0.06 + 0.03 * (i % 2))], 0.022, b.rng, (0.06, 0.045, 0.035), "bark", 6)


def k_bathpool(b, s):
    """A pool of squared stone with a thick plaster rim, so no stone shows inside."""
    H = s.q.buffer(-0.13, join_style="mitre")
    ring = s.q.difference(H)
    b.lay([(ring, 0, s.z1 - 0.2)], style="squared", cap="none", name="pool wall")
    prism(b.m["fittings"], s.q.buffer(0.02, join_style="mitre").difference(H.buffer(-0.11, join_style="mitre")), s.z1 - 0.22, s.z1, "plaster", (0.55, 0.52, 0.46), ease=0.02)
    prism(b.m["fittings"], H.buffer(0.03, join_style="mitre").difference(H.buffer(-0.1, join_style="mitre")), 0.0, s.z1 - 0.05, "plaster", (0.55, 0.52, 0.46))
    prism(b.m["water"], H.buffer(-0.02, join_style="mitre"), 0.0, s.z1 - 0.16, "liquid", (0.1, 0.15, 0.14))
    b.hit(ring, 0, s.z1, "pool wall")
    b.hit(H, 0, s.z1 - 0.16, "water")


def k_plaster(b, s):
    """A floor of lime plaster with stone tiles set in it."""
    prism(b.m["stone"], s.q.buffer(0.02), 0, s.z1 - 0.025, "plaster", (0.5, 0.45, 0.37))
    for c in b.mason.cells(s.q, 0.42):
        e = c.buffer(-0.012)
        for q in polys(e):
            prism(b.m["stone"], q, 0.0, s.z1, b.rng.choice(("limestone", "limestone", "chalkstone")), (0.5 * b.rng.uniform(0.85, 1.15),) * 3, ease=0.005, bottom=False)
    b.hit(s.q, 0, s.z1, "floor")


def bath_more(b):
    b.door((2.08, 0.4), head=2.1, beam=0.3, leaf=(0, 95))
    b.door((4.1, 4.15), head=2.1, beam=0.3)
    b.door((7.3, 2.35), head=2.1, beam=0.3)
    b.roof(3.0, straight=True, spouts=[((3.4, 0.1), (3.4, -0.35)), ((7.3, 0.1), (7.3, -0.35))])
    for x, y, t in ((5.7, 0.4, 0), (9.1, 0.4, 0), (0.4, 3.0, 90)):
        b.roman_window(x, y, t, sill=1.5 if x == 5.7 else 1.8)
    # the shutter over the low window, warped so that light and voices come through
    for i in range(3):
        x = 5.51 + 0.145 * i + (0.022 if i == 2 else 0)
        P.plank(b.m["wood"], (x, 0.06, 1.47), (x + (0.01 if i == 2 else 0), 0.06, 2.12), 0.135, 0.028, b.rng, P.WOOD, up=(0, 1, 0))
    for z in (1.6, 1.98):
        P.plank(b.m["wood"], (5.44, 0.035, z), (5.93, 0.035, z), 0.06, 0.025, b.rng, P.WOOD, up=(0, 1, 0))
    b.hit(box(5.43, 0.03, 5.94, 0.1), 1.46, 2.13, "shutter")
    # white lime outside over a bare foot of stone; the three rooms painted
    b.coat(box(-1, -1, 11.26, 7).difference(box(0.3, 0.3, 11.0, 5.6)), LIME)
    for r in (box(0.6, 0.6, 4.0, 5.3), box(4.2, 0.6, 7.2, 5.3), box(7.4, 0.6, 10.7, 5.3)):
        b.coat(r, PAINTED)
    for i, z in enumerate((0, 0, 0)):                                      # pegs and towels in the changing room
        y = 3.0 + 0.7 * i
        P.bar(b.m["wood"], [(0.68, y, 1.62), (0.86, y, 1.66)], 0.014, b.rng, P.WOOD, "wood", 6)
        b.hit(box(0.66, y - 0.03, 0.88, y + 0.03), 1.58, 1.7, "peg")
        if i != 1:
            b.prop("cloak" if i else "cloak_red", 0.81, y, 0.64, 90, (0.7, 0.8, 0.94), solid=False)
    for x, y, n, z in ((0.95, 4.6, "blanket_a", 0.45), (0.95, 3.2, "blanket_c", 0.45), (1.2, 2.3, "sandals", 0), (3.5, 1.3, "jar_a", 0), (3.55, 1.85, "jar_c", 0), (6.8, 4.9, "jar_a", 0.06), (4.8, 1.7, "bowl_wide", 0.06), (8.0, 4.8, "stone_jug_b", 0.06), (13.1, 4.0, "mattock", 0), (12.7, 2.1, "carry_basket", 0)):
        b.prop(n, x, y, z, 0, 1, solid=False if n == "sandals" else None, model={"as": "stone_jug"} if n == "stone_jug_b" else None)
    P.table(b.m["wood"], (5.5, 4.85), 1.5, 0.4, 0.44, 0, b.rng, P.WOOD)
    b.hit(Polygon(b._rect(5.5, 4.85, 1.5, 0.4)), 0, 0.44, "bench")


CATALOG["bath"] = dict(
    default=dict(plaster=k_plaster, water=lambda b, s: None), more=bath_more, masonry=dict(style="roman", name="wall"),
    what=[(5.7, 1.1, "bathpool"), (9.95, 3.0, "bathpool@stone"), (11.75, 3.05, "furnace"), (13.4, 5.6, "firewood")],
    views=[((-3.0, -6.0, 3.4), (6, 2.5, 1.2), 24), ((16.6, -2.4, 3.0), (11, 3, 0.8), 24), ((4.7, 4.9, 1.7), (6.2, 1.2, 0.7), 16, 70), ((7.8, 1.2, 1.7), (10, 3.6, 0.6), 16, 70), ((3.5, 5.0, 1.7), (1.2, 2.2, 0.9), 16, 70)])


# --------------------------------------------------------------- 13. tombs

def tomb(b, outer, chamber, slots, door, court=(), benches=(), blocker=None, white=False):
    """Rooms cut in living rock. The hill is solid; its inside is dressed with
    tool marks; the door is low, so one goes in bent double."""
    m, r = b.m["stone"], b.rng
    from .masonry import _tight
    O = Polygon(outer)
    rooms = [Polygon(c).buffer(0) for c in chamber]
    slots, D = [Polygon(s) for s in slots], [Polygon(d).buffer(0) for d in door]
    court = unary_union([Polygon(c) for c in court]) if court else Polygon()
    H, RH, SH, DH = 2.75, 1.95, 0.95, 1.12                                 # hill, room, slot and door heights (slots start 0.35 up)
    # One finely divided outline for every slab and the hilltop, so that their
    # craggy sides run on into each other without a seam.
    out = polys(O.difference(court))[0]
    cut = [Point(p) for g in polys(out.exterior.intersection(D[0].buffer(0)).buffer(1e-6)) for p in g.exterior.coords] if D else []
    if cut:                                                                # the door's two edges are corners of the outline
        s0, s1 = min(out.exterior.project(p) for p in cut), max(out.exterior.project(p) for p in cut)
        ring = sorted([(out.exterior.project(Point(p)), p) for p in out.exterior.coords[:-1]] + [(t, out.exterior.interpolate(t).coords[0]) for t in (s0, s1)])
        out = Polygon([p for _, p in ring])
    out = orient(Polygon(_tight(orient(out).exterior, b.fine)))
    b.edge = list(out.exterior.coords[:-1])
    # The hill in level slabs: each is the rock less what is cut at that height.
    low = 0.35
    bands = [(-0.2, 0.0, out), (0.0, low, out.difference(unary_union(rooms + D))), (low, DH, out.difference(unary_union(rooms + slots + D))),
             (DH, low + SH, out.difference(unary_union(rooms + slots))), (low + SH, RH, out.difference(unary_union(rooms)))]
    for i, (z0, z1, q) in enumerate(bands):
        b.rockface(m, q, z0, z1, bands[i - 1][2] if i else q, bands[i + 1][2] if i + 1 < len(bands) else out)
        if z0 >= 0:
            b.hit(q, z0, z1, "rock")
    b.crown(m, out, RH, H)
    b.hit(out, RH, H, "rock")
    b.hit(O.exterior.buffer({"tomb1": 0.21, "tomb3": 0.13}.get(b.key, 0.17)).difference(b.mouth.buffer(0.4)), 0, H, "rock")
    for q in rooms:                                                        # floors
        prism(m, q.buffer(0.02), -0.1, 0.004, "limestone", (0.42,) * 3)
    for q in D:
        prism(m, q, -0.1, 0.006, "limestone", (0.42,) * 3)
    for q in benches:
        prism(m, Polygon(q), 0, 0.4, "limestone", (0.52,) * 3, ease=0.03, wob=0.006, rng=r, step=0.3)
        b.hit(Polygon(q), 0, 0.4, "rock bench")
    return D


def rockface(b):
    """The sides of a slab of rock: rough and craggy outside, tool-marked within."""
    stuff, inside = getattr(b, "rock_mat", "limestone"), getattr(b, "inside", 0.012)      # what it is, and how rough it is within
    k = np.random.default_rng(int(sum(map(ord, b.key))))
    W = [(np.append(k.normal(0, 1, 2), k.normal(0, 0.8)) * f, k.uniform(0, 6.3), 1 / f ** 0.9) for f in (0.7, 1.6, 3.4, 7.0) for _ in range(3)]
    noise = lambda V: sum(np.sin(V @ a + p) * s for a, p, s in W) / 2.6

    def face(m, q, z0, z1, below, above):
        """Outer edges are craggy, but true where a door or a court cuts them; room walls nearly smooth."""
        from .masonry import orient, fill
        for g in polys(q):
            g = orient(g)
            for ring in (g.exterior, *g.interiors):
                shell_ring(m, ring, z0, z1)
        # what shows from below or above: ledges over doors and slots, never the
        # rim, whose crags would leave it standing out as a fin
        for ledge, z, up in ((q.difference(above.buffer(1e-4)), z1, True), (q.difference(below.buffer(1e-4)), z0, False)):
            for g in polys(ledge):
                if g.area > 1e-3:
                    V, F = fill(orient(g))
                    m.add(np.column_stack([V, np.full(len(V), z)]), F if up else [f[::-1] for f in F], stuff, (0.45,) * 3)

    def shell_ring(m, ring, z0, z1):
        from .masonry import _tight
        near = [(ring.project(Point(p)), p) for p in b.edge if ring.distance(Point(p)) < 1e-5] + [(ring.project(Point(p)), p) for p in ring.coords[:-1]]
        near.sort(key=lambda v: v[0])                                      # the same points in every slab
        near = [v for k, v in enumerate(near) if k == 0 or v[0] - near[k - 1][0] > 1e-4]
        R = _tight(Polygon([p for _, p in near]).exterior, 0.16)
        n = len(R)
        rows = max(1, round((z1 - z0) / b.fine))
        e = np.roll(R, -1, 0) - np.roll(R, 1, 0)
        e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
        N = np.column_stack([e[:, 1], -e[:, 0], np.zeros(n)])
        rim = Polygon(b.edge).exterior
        edge = np.array([rim.distance(Point(p)) for p in R])
        cut = np.array([b.mouth.distance(Point(p)) if not b.mouth.is_empty else 9.0 for p in R])
        amp = np.where(edge < 0.02, 0.15 * np.clip((cut - 0.12) / 0.6, 0.06, 1), inside)
        V = []
        for i in range(rows + 1):
            P0 = np.column_stack([R, np.full(n, z0 + (z1 - z0) * i / rows)])
            V.append(P0 + N * ((noise(P0) + 0.25) * np.where(edge < 0.02, amp, amp if 0 < i < rows else 0.0))[:, None])
        V = np.concatenate(V)
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows) for j in range(n)]
        t = 0.5 * (1 + 0.3 * noise(V * 1.6))
        m.add(V, F, stuff, np.repeat(t[:, None], 3, 1), True)

    def crown(m, q, z0, z1):
        """The top of the hill, rounded over and rising to the back."""
        from .masonry import _tight, fill, orient
        q = orient(polys(q)[0])
        R = _tight(q.exterior, 0.16)
        n = len(R)
        e = np.roll(R, -1, 0) - np.roll(R, 1, 0)
        e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
        N = np.column_stack([e[:, 1], -e[:, 0], np.zeros(n)])
        cut = np.array([b.mouth.distance(Point(p)) if not b.mouth.is_empty else 9.0 for p in R])
        amp = 0.15 * np.clip((cut - 0.12) / 0.6, 0.06, 1)
        rows = 4
        V, H = [], z1 - z0
        for i in range(rows + 1):
            P0 = np.column_stack([R, np.full(n, z0 + H * i / rows)])
            V.append(P0 + N * ((noise(P0) + 0.25) * amp - 0.10 * (i / rows) ** 2)[:, None])
        rim = V[-1]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows) for j in range(n)]
        V = np.concatenate(V)
        m.add(V, F, stuff, np.repeat((0.5 * (1 + 0.3 * noise(V * 1.6)))[:, None], 3, 1), True)
        # the lid: a grid inside the rim, sewn to it by a triangulation
        inner = Polygon(rim[:, :2]).buffer(-0.12)
        x0, y0, x1, y1 = inner.bounds
        G = [(x, y) for x in np.arange(x0, x1, 0.22) for y in np.arange(y0, y1, 0.22) if inner.contains(Point(x, y))]
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        pts = [Vector(p[:2]) for p in rim] + [Vector(p) for p in G]
        v2, _, f2, *_ = delaunay_2d_cdt(pts, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6)
        A = np.array([[p.x, p.y, z1] for p in v2])
        d = np.array([Polygon(rim[:, :2]).exterior.distance(Point(p[:2])) for p in A])
        A[:, 2] += np.clip(d, 0, 0.9) * 0.22 + noise(A) * 0.1 * np.clip(d * 3, 0, 1)
        F = []
        for f in f2:
            a, c, e2 = (A[i] for i in f[:3])
            s = (c[0] - a[0]) * (e2[1] - a[1]) - (e2[0] - a[0]) * (c[1] - a[1])
            F.append(tuple(f) if s > 0 else tuple(f[::-1]))
        m.add(A, F, stuff, np.repeat((0.5 * (1 + 0.3 * noise(A * 1.6)))[:, None], 3, 1), True)
        r = b.rng
        for _ in range(26):                                                # dry tufts on the hill
            i = r.randrange(len(A))
            for _ in range(24):
                a, l = r.uniform(0, 6.3), r.uniform(0.07, 0.2)
                P.bar(b.m["fittings"], [A[i], A[i] + [math.cos(a) * l * 0.5, math.sin(a) * l * 0.5, l]], [0.003, 0.001], r, (0.46, 0.38, 0.2), "straw", 3)

    b.rockface, b.crown = face, crown


def tomb_build(key):
    from .plans import group4 as g
    B = g.box
    if key == "tomb1":
        return dict(outer=[(.4, 2.6), (3.3, 2.45), (6.1, 2.35), (8.8, 2.7), (8.7, 6.4), (7.4, 8.7), (4.4, 9.0), (1.2, 8.3), (.3, 5.2)], chamber=[[(3.3, 3.2), (5.9, 3.15), (5.95, 6.1), (3.25, 6.15)]],
                    slots=[B(4.0 + 1.15 * i, 7.0, .55, 2.2) for i in range(2)] + [B(2.3, 4.2 + 1.05 * i, 2.1, .55) for i in range(2)] + [B(6.9, 4.2 + 1.05 * i, 2.1, .55) for i in range(2)], door=[B(4.57, 2.7, .75, 1.2)])
    if key == "tomb2":
        return dict(outer=[(.4, 1.3), (8.7, 1.2), (8.8, 5.5), (7.8, 8.6), (4.6, 9.0), (1.4, 8.5), (.3, 5.0)], chamber=[[(3.1, 4.0), (6.1, 4.0), (6.05, 6.85), (3.15, 6.9)]],
                    slots=[B(3.95 + 1.2 * i, 7.75, .55, 2.0) for i in range(2)] + [B(2.2, 5.0, 2.0, .55), B(7.0, 5.0, 2.0, .55)], door=[B(4.55, 3.55, .75, 1.2)],
                    benches=[B(3.35, 5.5, .45, 2.6), B(5.85, 5.5, .45, 2.6)], court=[B(4.6, 1.95, 3.4, 2.2, 2), [(2.9, 0.4), (6.3, 0.4), (6.3, 1.5), (2.9, 1.5)]])
    return dict(outer=[(.6, 2.0), (4.1, 1.8), (8.4, 2.1), (8.8, 5.6), (7.9, 8.5), (4.8, 9.1), (1.0, 8.4), (.4, 5.0)], chamber=[[(3.1, 2.7), (5.6, 2.65), (5.7, 4.6), (3.05, 4.7)], [(3.8, 5.3), (6.2, 5.35), (6.15, 7.9), (3.85, 7.95)]],
                slots=[B(2.95, 6.3 + 1.0 * i, 2.0, .55) for i in range(2)] + [B(7.05, 6.4, 2.0, .55)], door=[B(4.3, 2.3, .75, 1.3), B(4.35, 5.0, .75, 1.0)], benches=[B(5.35, 3.65, .5, 1.7)])


def tomb_more(b):
    spec = tomb_build(b.key)
    b.fine = 0.035 if b.key == "tomb1" else 0.07                          # the whitewash needs a fine edge
    b.hill = Polygon(spec["outer"])
    b.mouth = unary_union([Polygon(q) for q in spec["door"][:1]] + [Polygon(q) for q in spec.get("court", ())])
    if spec.get("court"):
        b.mouth = unary_union([Polygon(q) for q in spec["court"]])
    rockface(b)
    tomb(b, **spec)
    r = b.rng
    # The square stone that closes the door, pulled aside.
    x, y, t = {"tomb1": (3.45, 1.72, 6), "tomb2": (5.72, 2.42, 0), "tomb3": (3.05, 1.35, 8)}[b.key]
    f = P.frame((x, y), t)
    q = Polygon([f(u, v)[:2] for u, v in ((-0.46, -0.17), (0.46, -0.17), (0.46, 0.17), (-0.46, 0.17))])
    prism(b.m["stone"], q, 0, 1.02, "limestone", (0.58,) * 3, ease=0.05, wob=0.012, rng=r, step=0.16)
    prism(b.m["stone"], q.buffer(-0.075, join_style="mitre"), 0.05, 1.03, "limestone", (0.52,) * 3, ease=0.03)
    b.hit(q, 0, 1.03, "tomb stone")
    if b.key == "tomb1":                                                   # whitewash round the door, renewed each spring
        d = Polygon(spec["door"][0])
        for x0, x1 in ((3.3, 4.195), (4.945, 6.1)):
            wash(b, x0, x1, 0.0, 1.62)
        wash(b, 4.195, 4.945, 1.14, 1.62)
    for x, y, z, s in {"tomb1": ((5.6, 5.75, 0, 0), (3.55, 3.5, 0, 0)), "tomb2": ((3.36, 6.1, 0.4, 90), (5.85, 5.0, 0.4, 88)), "tomb3": ((5.36, 3.4, 0.4, 90), (4.2, 7.6, 0, 0), (5.7, 7.55, 0, 4))}[b.key]:
        limebox(b, x, y, z, s)
    for x, y, z, n in {"tomb1": ((3.6, 5.8, 0, "juglet"), (3.85, 5.85, 0, "bowl_small")), "tomb2": ((5.85, 5.9, 0.4, "juglet"), (3.36, 4.7, 0.4, "bowl_a")), "tomb3": ((3.4, 4.35, 0, "jug"), (5.36, 4.1, 0.4, "bowl_a"))}[b.key]:
        b.prop(n, x, y, z, 0, 1, solid=False)
    # lamp niches are only soot marks and a lamp on a ledge
    for i in range(9):
        a, k = r.uniform(0, 6.3), r.uniform(0.14, 0.42)
        x, y = r.choice(((0.6, 0.9), (7.9, 0.9), (8.5, 1.5), (1.6, 1.0)))
        x, y = x + r.uniform(-0.5, 0.5), y + r.uniform(-0.3, 0.2)
        if b.hill.buffer(k + 0.1).contains(Point(x, y)) or not b.mouth.disjoint(Point(x, y).buffer(k + 0.6)):
            continue
        b.boulder((x, y, k * 0.3), (math.cos(a), math.sin(a)), (k, k * 0.8, k * 0.8), "limestone", 15)


def limebox(b, x, y, z, t):
    """An ossuary: a small limestone box for bones, with a lid."""
    f = P.frame((x, y), t)
    R = lambda w, d: Polygon([f(u, v)[:2] for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))])
    prism(b.m["stone"], R(0.29, 0.135), z, z + 0.27, "chalkstone", (0.5,) * 3, ease=0.006)
    prism(b.m["stone"], R(0.3, 0.145), z + 0.275, z + 0.325, "chalkstone", (0.55,) * 3, ease=0.018)
    b.hit(R(0.3, 0.145), z, z + 0.325, "ossuary")


def wash(b, x0, x1, z0, z1):
    """Whitewash brushed on the rock face either side of the door."""
    b.washes = getattr(b, "washes", [])
    b.washes.append((x0, x1, z0, z1))


def tomb1_after(b):
    """Colour the rock's own faces white near the door, so the wash follows every bump."""
    m = b.m["stone"]
    V = np.concatenate(m.V)
    r = np.random.default_rng(5)
    for i, f in enumerate(m.F):
        if m.M[i] != "limestone":
            continue
        c = V[list(f)].mean(0)
        if 1.9 < c[1] < 2.78 and any(x0 - 0.02 < c[0] < x1 + 0.02 and z0 <= c[2] < z1 - 0.09 + 0.05 * math.sin(4.3 * c[0]) + 0.02 * math.sin(11 * c[0]) for x0, x1, z0, z1 in b.washes):
            m.M[i] = "whitewash"


for _k, _v in (("tomb1", [((8.4, -2.6, 1.8), (4.4, 2.8, 0.9), 24), ((4.6, 3.7, 1.35), (4.5, 6.4, 0.7), 14, 40), ((-1.5, -3.5, 5.5), (4.5, 5, 1), 26)]),
               ("tomb2", [((5.4, -3.2, 1.8), (4.4, 3, 0.8), 24), ((4.6, 4.35, 1.5), (4.6, 6.8, 0.5), 14, 40), ((-1.5, -3.5, 6.0), (4.5, 4, 0.6), 26)]),
               ("tomb3", [((8.0, -2.6, 1.8), (4.2, 2.6, 0.9), 24), ((3.5, 3.0, 1.45), (4.9, 4.7, 0.6), 14, 40), ((4.9, 5.7, 1.5), (4.8, 7.8, 0.4), 14, 40)])):
    CATALOG[_k] = dict(default=dict(rock=lambda b, s: None, bench=lambda b, s: None, stone=lambda b, s: None), more=tomb_more, views=_v, tall=1.05)          # bent double: that is how one went in
CATALOG["tomb1"]["after"] = tomb1_after


# --------------------------------------------------------- 14. lepers' camp

def k_hut(b, s):
    """The three woven sides of a hut, patched with cloth."""
    L = list(s.q.exterior.coords)
    line = b.hutlines.pop(0)
    P.woven(b.m["wood"], line, s.z1, b.rng)
    b.hit(LineString(line).buffer(0.08, cap_style="flat", join_style="mitre"), 0, s.z1 + 0.1, "hut wall")


def camp_before(b):
    from .plans.group1 import rot
    b.hutlines = []
    for x, y, w, d, t in ((4.4, 11.4, 2.7, 2.2, 20), (9.6, 14.4, 2.5, 2.1, -8), (16.9, 14.6, 2.9, 2.2, 14), (20.2, 9.6, 2.4, 2.1, 75), (18.0, 4.2, 2.6, 2.1, 160), (9.9, 2.9, 2.4, 2.0, 184), (4.4, 6.4, 2.3, 2.0, 100)):
        b.hutlines.append([rot([(x + u, y + v)], t, (x, y))[0] for u, v in ((-w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2))])


def k_hutroof(b, s):
    """Branches laid over poles, then cloth or reeds weighed down with stones."""
    r = b.rng
    tops = [q for q in b.posts if s.q.buffer(0.15).contains(Point(q))]
    R = [np.array(q) for q in s.pts]
    u, v = (R[1] - R[0]), (R[3] - R[0])
    for t in (0.06, 0.5, 0.94):                                            # poles that carry it, front to back, down onto the woven walls
        a, c = R[0] + v * t, R[1] + v * t
        P.bar(b.m["wood"], [(*a, 1.88), (*c, 1.88)], 0.03, r, P.GREYWOOD, "wood", 7, 0.012)
    for t in (0.1, 0.9):
        for w in (0.93,):
            q = R[0] + u * t + v * w
            P.bar(b.m["wood"], [(*q, -0.1), (*q, 1.9)], 0.032, r, P.GREYWOOD, "wood", 7, 0.012)
            b.hit(Point(*q).buffer(0.04, 2), 0, 1.9, "post")
    if s.col == "reed":
        P.reeds(b.m["roof"], s.q, 1.95, r, along=v / np.linalg.norm(v), gap=0.05, r=0.014, layers=2, rgb=(0.36, 0.29, 0.16))
        for _ in range(26):
            a = R[0] + u * r.random() + v * r.random()
            t = r.uniform(0, 6.3)
            e = a + np.array([math.cos(t), math.sin(t)]) * r.uniform(0.4, 0.9)
            P.bar(b.m["roof"], [(*a, 1.975), (*e, 1.99)], [0.014, 0.006], r, (0.27, 0.2, 0.12), "stick", 5, 0.02)
    else:
        for i in range(7):
            a = R[0] + u * (0.04 + 0.153 * i)
            P.bar(b.m["wood"], [(*a, 1.915), (*(a + v), 1.915)], 0.018, r, P.GREYWOOD, "wood", 6, 0.012)
        P.cloth_roof(b.m["roof"], s.q, 1.985, [], r, r.choice(((0.36, 0.29, 0.2), (0.28, 0.21, 0.14), (0.42, 0.35, 0.26))), sag=0.03)
    for t, w in ((0.15, 0.2), (0.8, 0.3), (0.45, 0.85), (0.9, 0.9)):
        q = R[0] + u * t + v * w
        b.mason.stone(b.m["stone"], (*q, 2.04), (math.cos(5 * t), math.sin(5 * t)), (0.22, 0.17, 0.11), "basalt_worn", 10, pool=b.mason.boulders)
    b.hit(s.q, 1.88, 2.0, "hut roof")


def k_log(b, s):
    """A log to sit on."""
    f = P.frame((s.x, s.y), s.turn)
    r = s.d * 0.46
    P.bar(b.m["wood"], [f(-s.w / 2, 0, r * 0.9), f(s.w / 2, 0, r * 0.9)], [r, r * 0.9], b.rng, (0.24, 0.2, 0.15), "bark", 14, 0.01)
    b.hit(s.q, 0, r * 1.9, "log")


def camp_more(b):
    P.fire(b.m["fittings"], b.mason, (12.6, 9.2), 0.5, b.rng)
    b.hit(Point(12.6, 9.2).buffer(0.55, 5), 0, 0.25, "fire")
    for x, y, n, z, k in ((13.35, 9.9, "pot_b", 0, 1.3), (11.8, 8.5, "bowl_a", 0, 1), (11.6, 9.9, "water_skin", 0, 1), (21.0, 1.75, "small_basket", 0.5, 1), (21.55, 1.85, "bowl_wide", 0.5, 1), (5.6, 12.3, "jar_a", 0, 1), (4.2, 12.0, "staff", 0, 1), (9.0, 14.9, "basket_lentils", 0, 1), (16.2, 15.1, "jar_b", 0, 1), (20.6, 9.0, "bowl_wide", 0, 1),
                          (18.5, 3.9, "jar_b", 0, 1), (10.5, 2.5, "carry_basket", 0, 0.9), (4.2, 5.8, "jug", 0, 1), (14.9, 11.6, "firewood", 0, 1.2), (15.3, 11.9, "firewood", 0, 1.1)):
        if n == "staff":
            continue
        b.prop(n, x, y, z, 40 * x, k)
    for (x, y), (x2, y2) in (((6.6, 13.2), (8.0, 13.4)),):                 # a line with rags drying
        P.bar(b.m["wood"], [(x, y, -0.2), (x, y, 1.75)], 0.03, b.rng, P.GREYWOOD, "wood", 7, 0.012)
        P.bar(b.m["wood"], [(x2, y2, -0.2), (x2, y2, 1.75)], 0.03, b.rng, P.GREYWOOD, "wood", 7, 0.012)
        P.bar(b.m["fittings"], [(x, y, 1.68), ((x + x2) / 2, (y + y2) / 2, 1.6), (x2, y2, 1.68)], 0.006, b.rng, (0.4, 0.3, 0.17), "twine", 5)
        b.prop("cloak", 7.3, 13.3, 0.72, 8, (0.9, 0.7, 0.84), solid=True)
        for q in ((x, y), (x2, y2)):
            b.hit(Point(*q).buffer(0.04, 2), 0, 1.75, "pole")


CATALOG["camp"] = dict(
    before=camp_before, more=camp_more, default=dict(thorn=k_hut, reed=k_hutroof, cloth=lambda b, s: k_hutroof(b, s) if s.z0 > 1 else DEFAULT["cloth"](b, s), ash=lambda b, s: None),
    what=[(12.6, 9.2, "skip@block"), *[(12.6 + 1.9 * math.cos(math.radians(a)), 9.2 + 1.9 * math.sin(math.radians(a)), "log") for a in (30, 150, 265)], (21.2, 1.8, "foodstone")],
    views=[((-4, -6, 6.5), (12, 9, 0.2), 24), ((14.6, 6.4, 1.65), (10.5, 13.4, 0.8), 22), ((5.9, 8.2, 1.65), (4.4, 11.4, 0.8), 22), ((23.8, 3.8, 1.7), (20, 2.4, 0.5), 24)])


def k_foodstone(b, s):
    b.mason.rock(b.m["stone"], s.q, -0.15, s.z1 - 0.02, "basalt", 0.06, 3, top=0.03, step=0.16)
    b.hit(s.q, 0, s.z1, "food stone")


# ----------------------------------------------------- 15. threshing floors

def k_beaten(b, s):
    """Beaten earth, polished by years of sledges, with chaff trodden in."""
    prism(b.m["fittings"], s.q, -0.05, s.z1, "mud_roof", ease=0.03)
    r = b.rng
    for _ in range(2600):
        a, q = r.uniform(0, 6.3), s.r * math.sqrt(r.random()) * 0.97
        t, l = r.uniform(0, 6.3), r.uniform(0.02, 0.09)
        p = np.array([s.x + q * math.cos(a), s.y + q * math.sin(a), s.z1 + 0.003])
        P.bar(b.m["fittings"], [p, p + [math.cos(t) * l, math.sin(t) * l, 0.002]], 0.0025, r, (0.5, 0.41, 0.22), "straw", 3)
    b.hit(s.q, 0, s.z1, "floor")


def k_bedrock(b, s):
    """A shelf of level bedrock with cracks in it."""
    for c in b.mason.cells(s.q, 1.9):
        prism(b.m["stone"], c.buffer(-0.012), -0.2, s.z1 + b.rng.uniform(-0.012, 0.012), "limestone", (0.5 * b.rng.uniform(0.88, 1.1),) * 3, ease=0.015, step=0.35, wob=0.01, rng=b.rng)
    prism(b.m["stone"], s.q.buffer(-0.05), -0.2, s.z1 - 0.03, "earth")
    b.hit(s.q, 0, s.z1, "bedrock")


def k_sheaves(b, s):
    """Cut wheat spread to be threshed: a thick mat of straw."""
    r = b.rng
    h = 0.24
    P.heap(b.m["fittings"], (s.x, s.y), s.r, h, "straw", (0.5, 0.41, 0.2), r, z=s.z0)
    for _ in range(5200):
        a, q = r.uniform(0, 6.3), math.sqrt(r.random()) * 1.03
        p = np.array([s.x + math.cos(a) * s.r * q, s.y + math.sin(a) * s.r * q, s.z0 + h * max(0, 1 - q ** 1.7) + r.uniform(0.0, 0.05)])
        t, l = a + math.pi / 2 + r.gauss(0, 0.7), r.uniform(0.15, 0.45)
        e = p + [math.cos(t) * l, math.sin(t) * l, r.uniform(-0.05, 0.07)]
        e[2] = max(e[2], s.z0 + 0.008)
        c = (0.5 + r.uniform(-0.1, 0.12), 0.4 + r.uniform(-0.08, 0.08), 0.2 + r.uniform(-0.05, 0.05))
        P.bar(b.m["fittings"], [p, e], [0.0035, 0.002], r, c, "straw", 3)
        if r.random() < 0.3:
            d = (e - p) / np.linalg.norm(e - p)
            P.bar(b.m["fittings"], [e, e + d * 0.03, e + d * 0.065], [0.004, 0.007, 0.002], r, (0.56, 0.42, 0.2), "straw", 4)
    b.hit(Point(s.x, s.y).buffer(s.r * 0.9, 6), 0, s.z0 + 0.18, "sheaves")


def k_grain(b, s):
    h = s.z1 - s.z0 if s.z1 > 0.4 else 0.35
    P.heap(b.m["fittings"], (s.x, s.y), s.r, h, "grain", (0.55, 0.4, 0.2), b.rng, 260, (0.02, 0.05), bit_mat="straw", z=s.z0)
    b.hit(Point(s.x, s.y).buffer(s.r * 0.85, 5), 0, h * 0.85, "grain")


def k_threshsledge(b, s):
    b.prop("threshing_sledge", s.x, s.y, s.z0 + 0.003, s.turn, (s.w / 1.62, 1, s.d / 0.98), solid=False, tilt=(-90, "X", "rest"))   # the model stands on its long edge: laid flat
    b.hit(s.q, 0, s.z0 + 0.13, "sledge")


def tools(b, *what):
    for n, x, y, z, t, tilt in what:
        b.prop(n, x, y, z, t, 1, tilt=tilt)


def floor1_more(b):
    tools(b, ("wooden_fork", 7.6, 10.6, 0.33, 60, (88, "X")), ("winnowing_shovel", 9.6, 6.4, 0.24, 120, (74, "X")), ("wooden_fork", 3.7, 8.4, 0.12, 200, (84, "X")))
    for x, y, n, k in ((11.7, 5.2, "carry_basket", 1.2), (11.4, 4.6, "sack_b", 1), (11.9, 4.4, "sack", 1), (13.9, 9.2, "jar_a", 1), (2.4, 11.6, "yoke", 1)):
        b.prop(n, x, y, 0.04 if n != "jar_a" and n != "yoke" else 0, 30 * x, k)


def floor2_more(b):
    tools(b, ("winnowing_shovel", 10.0, 8.1, 0.2, 100, (76, "X")), ("wooden_fork", 6.0, 10.6, 0.14, 210, (84, "X")))
    for x, y, n, k in ((10.4, 9.9, "carry_basket", 1.2), (7.6, 9.9, "sack_b", 1), (3.0, 3.4, "jar_b", 1), (1.75, 3.7, "water_skin", 1), (6.9, 4.4, "sickle", 1)):
        b.prop(n, x, y, 0.06 if x > 3.4 else 0, 30 * x, k)


CATALOG["floor1"] = dict(more=floor1_more, what=[(7.4, 7.6, "beaten@earth"), (6.2, 8.6, "sheaves@reed"), (10.6, 5.6, "grain"), (3.6, 5.0, "threshsledge")], drystone=dict(style="dry", cap="none", name="edge"),
                         views=[((-2.5, -4, 4.4), (7, 7.4, 0), 24), ((11.4, 3.6, 1.65), (7, 8, 0.1), 22), ((3.6, 3.4, 1.4), (4.6, 6.6, 0.2), 24)])
CATALOG["floor2"] = dict(more=floor2_more, default=dict(block=lambda b, s: k_rock(b, s, 0.24)), what=[(7.6, 7.2, "bedrock@rock"), (9.0, 9.2, "grain"), (5.0, 9.4, "sheaves@reed")],
                         views=[((13.5, -3.5, 4.4), (7, 7.4, 0), 24), ((6.4, 2.0, 1.65), (2.4, 3.2, 0.8), 24), ((9.6, 4.6, 1.65), (7, 9.4, 0.2), 22)])


# ---------------------------------------------------- 15. towers, sheepfolds

def tower_steps(b, s):
    b.dry.append((s.q, 0, s.z1))


def tower1_more(b):
    r = b.rng
    b.p.gaps.append(([(3.7, 1.49), (4.45, 1.47), (4.45, 2.24), (3.7, 2.26)], 2.6, 0.75))
    b.p.gaps = b.p.gaps[-1:]
    b.door((4.07, 1.87), head=1.86, beam=0.2)
    b.window(6.15, 3.4, 90, 0.26, 1.45, 0.34, 1.2)
    b.roof(2.6, parapet=0, spare=0.06)
    P.reed_roof(b.m["roof"], Polygon([(2.2, 2.9), (5.3, 2.9), (5.3, 5.7), (2.2, 5.7)]), 4.68, [(2.5, 3.2), (5.0, 3.2), (2.5, 5.4), (5.0, 5.4)], r)
    b.hit(Polygon([(2.2, 2.9), (5.3, 2.9), (5.3, 5.7), (2.2, 5.7)]), 4.5, 4.7, "reed roof")
    for q in ((2.5, 3.2), (5.0, 3.2), (2.5, 5.4), (5.0, 5.4)):
        P.bar(b.m["wood"], [(*q, 2.8), (*q, 4.56)], 0.05, r, P.WOOD, "wood", 9, 0.01)
        b.hit(Point(*q).buffer(0.05, 3), 2.87, 4.56, "post")
    # a parapet round the head of the steps
    b.dry += [(box(7.5, 4.2, 7.78, 5.4), 0, 3.63), (box(6.62, 5.4, 7.78, 5.68), 0, 3.63)]
    b.prop("bed_mat_b", 3.6, 4.9, 2.88, 0, 1, solid=False)
    b.prop("blanket_b", 2.95, 4.9, 2.9, 90, 0.9, solid=False)
    b.prop("jar_b", 4.6, 5.1, 2.87, 0, 1, solid=True)
    b.prop("carry_basket", 3.2, 3.2, 0, 0, 1)
    b.prop("mattock", 5.4, 3.0, 0, 40, 1)


def tower2_more(b):
    r = b.rng
    g = [(3.62, 1.7), (4.8, 1.7), (4.76, 2.7), (3.66, 2.7)]
    a0, a1 = math.radians(248), math.radians(281)
    c = np.array([4.4, 4.2])
    pt = lambda a, k: tuple(c + np.array([math.cos(a), math.sin(a)]) * k)
    gap = [pt(a0 + 0.02, 2.05 + 0.4), pt(a1 - 0.02, 2.05 + 0.4), pt(a1 - 0.02, 2.05 - 0.4), pt(a0 + 0.02, 2.05 - 0.4)]
    b.p.gaps = [(gap, 2.9, 0.95)]
    b.door(np.mean(gap, 0), head=1.86, beam=0.2)
    b.window(2.95, 5.65, 45, 0.26, 1.5, 0.34, 1.3)
    b.roof(2.9, parapet=0, spare=0.06)
    P.ladder(b.m["wood"], (1.28, 4.2, 0), (1.93, 4.2, 4.05), 0.46, (0, 1), r)
    for i in range(8):                                                     # it leans, so its collision climbs with it
        b.hit(box(1.24 + 0.08 * i, 3.95, 1.36 + 0.08 * i, 4.45), 0.5 * i, 0.5 * i + 0.5, "ladder")
    b.prop("carry_basket", 5.4, 3.5, 0, 0, 1)
    b.prop("sitting_stone", 4.6, 5.1, 3.17, 0, 1, solid=True)
    b.prop("water_skin", 4.0, 5.2, 3.17, 0, 1, solid=False)


def parapet1(b, s):
    """Stone parapets on the towers, dry laid."""
    b.dry.append((s.q, s.z0 - 0.08, s.z1 + 0.02))


CATALOG["tower1"] = dict(more=tower1_more, default=dict(stone=parapet1, earth=lambda b, s: None), masonry=dict(style="dry", name="wall"), drystone=dict(style="dry", cap=0.4, foot=0.12, name="steps"),
                         what=[*[(x, y, "skip@wood") for x, y in ((2.5, 3.2), (5.0, 3.2), (2.5, 5.4), (5.0, 5.4))], (3.75, 4.3, "skip@reed")],
                         views=[((-1.5, -4.5, 2.4), (4.6, 3.6, 1.8), 24), ((11.6, -1.4, 5.6), (4.8, 3.8, 2.4), 26), ((4.1, 2.7, 1.5), (4.3, 5.0, 0.6), 16, 50), ((6.0, 2.0, 4.5), (3.4, 5.0, 3.0), 18)])
CATALOG["tower2"] = dict(goals={"ladder": (0.8, 4.2)}, more=tower2_more, default=dict(stone=parapet1, earth=lambda b, s: None), masonry=dict(style="dry", name="wall"), drystone=dict(style="dry", cap=0.4, foot=0.12, name="parapet"),
                         what=[(1.85, 3.95, "skip@wood"), (1.85, 4.45, "skip@wood"), *[(1.85, 4.2, "skip@wood") for _ in range(11)]],
                         views=[((-2.0, -3.6, 2.4), (4.2, 4, 1.9), 24), ((10.6, -2.4, 6.0), (4.4, 4.2, 2.4), 26), ((4.2, 2.9, 1.5), (4.6, 5.3, 0.5), 15, 50)])


def k_thornwall(b, s):
    """Thorns heaped on the wall top, over the line of the plan's strip."""
    n = len(s.pts) // 2
    A, B = np.array(s.pts[:n]), np.array(s.pts[::-1][:n])
    line = [tuple(q) for q in (A + B) / 2]
    k = len(b.m["fittings"].V)
    P.thorn(b.m["fittings"], line, list(np.linalg.norm(A - B, axis=1) * 0.95), s.z0 - 0.04, s.z1, b.rng, density=420)
    thorn_hit(b, line, np.concatenate(b.m["fittings"].V[k:]), "thorns")


def thorn_hit(b, line, V, name):
    """Collision as wide and as high as the heap really is, half a metre at a time."""
    import shapely
    L = LineString(line)
    n = max(1, round(L.length / 0.5))
    t = shapely.line_locate_point(L, shapely.points(V[:, :2]))
    for i in range(n):
        a, c = (np.array(L.interpolate(k / n, normalized=True).coords[0]) for k in (i, i + 1))
        u = (c - a) / np.linalg.norm(c - a)
        v = np.array([-u[1], u[0]])
        W = V[(t >= L.length * i / n) & (t <= L.length * (i + 1) / n)]
        z0, z1 = W[:, 2].min(), np.percentile(W[:, 2], 98)
        s = (W[:, :2] - a) @ u                                             # at the ends twigs reach past the line
        a, c = a + u * min(0, np.percentile(s, 1)) * (i == 0), c + u * max(0, np.percentile(s, 99) - np.linalg.norm(c - a)) * (i == n - 1)
        for lo, hi in ((z0, (z0 + z1) / 2), ((z0 + z1) / 2, z1)):
            o = (W[(W[:, 2] >= lo) & (W[:, 2] <= hi)][:, :2] - a) @ v
            o0, o1 = np.percentile(o, 0.6), np.percentile(o, 99.4)
            b.hit(Polygon([a + v * o0, c + v * o0, c + v * o1, a + v * o1]), lo, hi, name)


def k_thorngate(b, s):
    f = P.frame((s.x, s.y), s.turn)
    k, line = len(b.m["fittings"].V), [tuple(f(-s.w / 2, 0)[:2]), tuple(f(s.w / 2, 0)[:2])]
    P.thorn(b.m["fittings"], line, [s.d], 0.02, s.z1, b.rng, density=520)
    thorn_hit(b, line, np.concatenate(b.m["fittings"].V[k:]), "thorn gate")
    for x in (-0.45, 0.05, 0.45):
        P.bar(b.m["wood"], [f(x * s.w, -0.03, 0), f(x * s.w, 0.03, s.z1)], 0.022, b.rng, P.GREYWOOD, "wood", 6, 0.012)


def fold1_more(b):
    for x, y, n, z, k in ((6.3, 2.9, "bed_mat_b", 0.01, 1), (7.1, 2.8, "blanket_b", 0.01, 1), (5.5, 3.1, "water_skin", 0, 1), (9.4, 10.4, "straw_heap_low", 0, 1.2), (8.0, 11.0, "straw_heap_low", 0, 1.1)):
        b.prop(n, x, y, z, 0, k, solid=False)
    b.p.gaps = []


def fold2_more(b):
    for x, y, n, z, k in ((10.4, 9.2, "straw_heap_low", 0, 1.5), (11.4, 9.3, "jar_b", 0, 1), (9.3, 8.6, "carry_basket", 0, 1), (3.0, 8.6, "straw_heap_low", 0, 1.3)):
        b.prop(n, x, y, z, 0, k, solid=False if n[0] == "s" else None)
    b.prop("goat_trough", 2.7, 6.0, 0, 80, 1.6)
    b.prop("goat_trough", 11.3, 5.0, 0, 70, 1.6)


def k_cliff(b, s):
    b.mason.rock(b.m["stone"], s.q, -0.2, s.z1, "limestone", 0.3, 11, top=0.5, step=0.3)
    R = b.mason.last                                                       # its rows of points, from the foot up
    for lo, hi in zip(R, R[1:]):
        b.hit(Polygon((lo[:, :2] + hi[:, :2]) / 2).buffer(0).simplify(0.02), max(0, lo[0, 2]), hi[0, 2], "rock face")


CATALOG["fold1"] = dict(more=fold1_more, default=dict(thorn=k_thornwall), what=[(8.9, 1.05, "thorngate")], masonry=dict(style="dry", name="wall"),
                        views=[((-1.5, -4.0, 3.8), (7, 7, 0.3), 24), ((6.6, 3.6, 1.65), (5.6, 10.4, 0.6), 20), ((10.6, -0.9, 1.7), (7.2, 3.0, 0.7), 24)])
CATALOG["fold2"] = dict(more=fold2_more, default=dict(thorn=k_thornwall, rock=k_cliff), masonry=dict(style="dry", name="wall"),
                        views=[((-1.5, -4.0, 4.4), (7, 6.6, 0.3), 24), ((6.4, 2.6, 1.65), (9.6, 9.0, 0.7), 20), ((4.6, 4.0, 1.65), (3.0, 10, 0.9), 20)])
