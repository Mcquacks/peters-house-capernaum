"""Pieces shared by the buildings of plans 16 to 88: water in stone rims, nets,
rails, caves, decks, tubs. KIT: what a colour on those plans stands for."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .build import Warp
from .catalog import DEFAULT, k_bench, k_block, k_dry, k_firewood, k_heap, k_post, k_skip, k_trough, k_wood
from .catalog_farm import rockface
from .masonry import _tight, orient, polys, prism

WATER, DARK = (0.045, 0.075, 0.07), (0.02, 0.028, 0.026)


def inner(b, s, cols=("water", "hole", "white")):
    """What the plan draws inside a shape."""
    return [(Polygon(q["pts"]).buffer(0), q) for q in b.p.shapes if q["col"] in cols and s.q.buffer(0.01).contains(Polygon(q["pts"]).buffer(0).centroid) and Polygon(q["pts"]).buffer(0).area < s.q.area]


def water(b, q, z, rgb=WATER, solid=True, low=0.0):
    """A sheet of water; solid: too deep to wade, or too shallow to matter."""
    prism(b.m["water"], q, z - 0.05, z, "liquid", rgb)
    if solid:
        b.hit(q, low, z, "water")


def k_rim(b, s, style="squared", rgb=WATER, fill=None, down=0.1, cap=0.42):
    """Stonework round whatever the plan draws inside it: a pool, a vat, a pan."""
    ins = inner(b, s)
    if not ins:
        return k_dry(b, s)
    H = unary_union([q for q, _ in ins])
    b.lay([(s.q.difference(H), max(0, s.z0), s.z1)], style=style, cap=cap, name="pool rim")
    z = s.z1 - down
    if fill:
        fill(b, H, z)
        b.hit(H, 0, z, "vat")
    else:
        water(b, H.buffer(0.04), z, rgb)
        b.hit(H, 0, z, "water")


def k_channel(b, s, wet=True):
    """A runnel between two rows of edge stones, open at both ends."""
    n = len(s.pts) // 2
    if len(s.pts) == 4 or len(s.pts) % 2:
        return k_dry(b, s)
    mid = np.array([(np.array(s.pts[i]) + s.pts[-1 - i]) / 2 for i in range(n)])
    w = np.linalg.norm(np.array(s.pts[0]) - s.pts[-1])
    a, c = mid[0] - mid[1], mid[-1] - mid[-2]
    line = LineString([mid[0] + a * 0.2, *mid[1:-1], mid[-1] + c * 0.2])
    cut = line.buffer(w * 0.24, cap_style="flat", join_style="mitre")
    b.lay([(s.q.difference(cut), 0, max(0.1, s.z1))], style="dry", cap=0.3, name="channel")
    bed = cut.intersection(s.q)
    prism(b.m["stone"], bed, -0.06, 0.012, "mud_joint")
    if wet:
        prism(b.m["water"], bed.buffer(-0.01), 0.0, 0.04, "liquid", WATER)


def k_low(b, s):
    """Low stonework: a runnel if it is long and bent, else dry stone."""
    return k_channel(b, s) if s.z1 < 0.2 and len(s.pts) >= 6 and s.n < 12 else k_dry(b, s)


def k_woodw(b, s):
    """Posts, poles between posts, boards on edge, or a table."""
    if s.n >= 8 and s.r < 0.17:
        return k_post(b, s)
    if s.d < 0.16:
        if s.z1 - s.z0 > 0.5:
            return k_board(b, s)
        f = P.frame((s.x, s.y), s.turn)
        z = (s.z0 + s.z1) / 2
        P.bar(b.m["wood"], [f(-s.w / 2 - 0.12, 0, z), f(0, 0, z - 0.012), f(s.w / 2 + 0.12, 0, z)], [0.036, 0.028], b.rng, P.WOOD, "wood", 8, 0.01)
        return b.hit(s.q, s.z0, s.z1, "pole")
    k_wood(b, s)


def k_board(b, s, rgb=P.WOOD):
    """Boards standing on edge, held by two battens."""
    f = P.frame((s.x, s.y), s.turn)
    n = max(1, round(s.w / 0.22))
    for i in range(n):
        x = (-0.5 + (i + 0.5) / n) * s.w
        P.plank(b.m["wood"], f(x, 0, s.z0), f(x, 0, s.z1 - b.rng.uniform(0, 0.02)), s.w / n - 0.007, 0.045, b.rng, rgb, up=f(0, 1) - f(0, 0))
    for z in (s.z0 + (s.z1 - s.z0) * 0.25, s.z0 + (s.z1 - s.z0) * 0.78):
        P.plank(b.m["wood"], f(-s.w / 2 + 0.03, -0.045, z), f(s.w / 2 - 0.03, -0.045, z), 0.08, 0.035, b.rng, rgb, up=f(0, 1) - f(0, 0))
    b.hit(s.q, s.z0, s.z1, "boards")


def cords(b, A, B, C, D, step=0.075, sag=0.05, rgb=(0.42, 0.34, 0.22), r=0.0026):
    """A net between four corners: A-B along its top, D-C along its foot."""
    A, B, C, D = (np.asarray(p, float) for p in (A, B, C, D))
    w, h = np.linalg.norm(B - A), np.linalg.norm(D - A)
    ph = b.rng.uniform(0, 6)
    n = np.cross(B - A, D - A)
    n /= np.linalg.norm(n)

    def at(u, v):
        p = (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v
        dip = sag * math.sin(math.pi * u) * (0.4 + v)
        return p + n * 0.035 * math.sin(9 * u + ph + 2 * v) * (0.3 + v) - np.array([0, 0, dip])

    for i in range(int(w / step) + 1):
        u = min(1, i * step / w)
        P.bar(b.m["fittings"], [at(min(1, max(0, u + 0.012 * math.sin(5 * v + i))), v) for v in np.linspace(0, 1, 7)], r, b.rng, rgb, "twine", 3)
    for j in range(int(h / step) + 1):
        v = min(1, j * step / h)
        P.bar(b.m["fittings"], [at(u, v) for u in np.linspace(0, 1, max(4, int(w / 0.22)))], r * (2.2 if j == 0 else 1), b.rng, rgb, "twine", 3)


def k_net(b, s):
    """A net hung from its pole."""
    f = P.frame((s.x, s.y), s.turn)
    w = s.w / 2
    cords(b, f(-w, 0, s.z1 + 0.02), f(w, 0, s.z1 + 0.02), f(w * 0.96, 0.05, s.z0), f(-w * 0.95, 0.03, s.z0 + 0.06), rgb=b.rng.choice(((0.42, 0.34, 0.22), (0.3, 0.2, 0.12), (0.36, 0.3, 0.2))))
    b.hit(s.q.buffer(0.04), s.z0, s.z1, "net")


def k_netflat(b, s):
    """A net spread flat over its frame."""
    R = [np.array([*p, s.z1]) for p in s.pts]
    R = R if len(R) == 4 else [R[0], R[1], R[2], R[2] + (R[0] - R[1]) * 0.02]
    cords(b, *R, sag=0.09)
    for p, q in zip(s.pts, s.pts[1:] + s.pts[:1]):
        P.bar(b.m["wood"], [(*p, s.z1), (*q, s.z1)], 0.022, b.rng, P.WOOD, "wood", 7, 0.01)
    b.hit(s.q, s.z0, s.z1, "net frame")


def k_tub(b, s, rgb=(0.05, 0.03, 0.02), hoops=True):
    """A tub of staves held by twisted hoops."""
    r, h, g = s.r, s.z1, b.rng
    n = max(12, round(2 * math.pi * r / 0.13))
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c, d = np.array([math.cos(a), math.sin(a)]), 2 * r * math.tan(math.pi / n) - 0.003
        P.plank(b.m["wood"], (s.x + c[0] * (r * 0.93 - 0.02), s.y + c[1] * (r * 0.93 - 0.02), 0), (s.x + c[0] * (r - 0.02), s.y + c[1] * (r - 0.02), h - g.uniform(0, 0.012)), d, 0.034, g, P.WOOD, up=(*c, 0))
    for z in (0.18, 0.72):
        k = r * (0.93 + 0.07 * z) + 0.012
        P.bar(b.m["wood"], [(s.x + k * math.cos(a), s.y + k * math.sin(a), h * z) for a in np.linspace(0, 6.2832, 41)], 0.013, g, (0.2, 0.15, 0.09), "bark", 6)
    q = Point(s.x, s.y).buffer(r - 0.03, 10)
    prism(b.m["water"], q, h - 0.17, h - 0.13, "liquid", rgb)
    b.hit(s.q, 0, h, "tub")


def k_vat(b, s, rgb=(0.05, 0.028, 0.018), over=None):
    """A vat of one great stone, hollowed out, with something in it."""
    P.drum(b.m["stone"], (s.x, s.y), s.r, 0, s.z1, b.rng, "basalt_worn", hollow=min(0.4, s.z1 * 0.6), lip=max(0.1, s.r * 0.22), lump=0.02)
    prism(b.m["water"], Point(s.x, s.y).buffer(s.r - max(0.1, s.r * 0.22) - 0.01, 12), s.z1 - 0.2, s.z1 - 0.12, "liquid", rgb)
    b.hit(s.q, 0, s.z1, "vat")


def k_salt(b, s):
    """A heap of coarse salt."""
    P.heap(b.m["fittings"], (s.x, s.y), s.r, s.z1, "salt", (0.75, 0.73, 0.68), b.rng, 260, (0.015, 0.05))
    b.heap_hit(s.x, s.y, s.r, s.z1, "salt")


def k_boulder(b, s):
    """One stone of a loose heap, wherever it lies."""
    g = b.rng
    a = g.uniform(0, 6.3)
    n = len(b.m["stone"].V)
    b.mason.stone(b.m["stone"], (s.x, s.y, (s.z0 + s.z1) / 2), (math.cos(a), math.sin(a)), (s.w * 1.06, s.d * 1.02, (s.z1 - s.z0) * 1.04), "basalt", 14, pool=b.mason.boulders)
    b.hit(s.q.buffer(-0.06), s.z0, s.z1 - 0.06, "boulder")


def k_smallrock(b, s):
    """A stone lying about, or a flat one to sit on."""
    g = b.rng
    a = math.radians(s.turn)
    b.boulder((s.x, s.y, s.z1 * 0.42), (-math.sin(a), math.cos(a)), (s.w, s.d, s.z1 * 1.1), "basalt", 8)


def k_rocks(b, s):
    from .catalog import k_rock
    return k_smallrock(b, s) if s.r < 0.65 else k_rock(b, s)


def k_sacks(b, s, name="sack_b", z=0.0):
    b.prop("sack_big" if s.z1 > 0.55 else name, s.x, s.y, s.z0, s.turn + b.rng.uniform(-20, 20), (s.w / 0.46, s.d / 0.42, s.z1 / (0.66 if s.z1 > 0.55 else 0.46)), solid=False)
    b.hit(s.q, 0, s.z1, "sack")


def k_boxw(b, s):
    """A plain wooden box with a lid."""
    b.prop("chest", s.x, s.y, 0, s.turn, (s.w / 0.7, s.d / 0.34, s.z1 / 0.36), solid=False)
    b.hit(s.q, s.z0, s.z1, "chest")


def pierced(b, x, y, z0, z1, w, out, turn=0):
    """A mooring stone set in the face of a quay, sticking out, with a hole for the rope."""
    f = P.frame((x, y), turn)
    d, h = out, z1 - z0
    q = Polygon([(-0.55, 0), (d - 0.05, 0), (d, 0.05), (d, h - 0.06), (d - 0.06, h), (-0.55, h)]).difference(Point(d - 0.17, h * 0.52).buffer(0.062, 10))
    m = Warp(b.m["stone"], lambda V: np.array([f(-(v[2] - w / 2), -v[0], z0 + v[1]) for v in V]))
    prism(m, q, 0, w, "basalt_worn", (0.55,) * 3)
    b.hit(Polygon([f(u, v)[:2] for u, v in ((-w / 2, -d), (w / 2, -d), (w / 2, 0.1), (-w / 2, 0.1))]), z0, z1, "mooring stone")


def boards(b, q, z, along=(1, 0), t=0.05, w=0.24, under=True, rgb=P.WOOD, name="boards"):
    """A floor of planks over an outline; along: the way the planks run."""
    u = np.array(along, float)
    u /= np.linalg.norm(u)
    v = np.array([-u[1], u[0]])
    C = np.array(q.exterior.coords)
    lo, hi = (C @ v).min(), (C @ v).max()
    n = max(1, round((hi - lo) / w))
    for i in range(n):
        o = lo + (hi - lo) * (i + 0.5) / n
        cut = LineString([v * o - u * 200, v * o + u * 200]).intersection(q)
        for g in getattr(cut, "geoms", [cut]):
            if g.is_empty or g.length < 0.1:
                continue
            a, c = map(np.array, g.coords)
            e = [b.rng.uniform(-0.012, 0.012) for _ in range(2)]
            P.plank(b.m["wood"], (*(a + u * e[0]), z - t / 2), (*(c + u * e[1]), z - t / 2), (hi - lo) / n - 0.008, t, b.rng, rgb, "timber" if t > 0.04 else "wood")
    b.hit(q, z - t, z, name)


def pile(b, x, y, z0, z1, r=0.1):
    P.bar(b.m["wood"], [(x, y, z0), (x + b.rng.uniform(-0.03, 0.03), y + b.rng.uniform(-0.03, 0.03), z1)], [r * 1.05, r * 0.92], b.rng, P.GREYWOOD, "timber", 10, 0.008)
    b.hit(Point(x, y).buffer(r, 3), max(z0, -1.2), z1, "post")


def fallen(b, s):
    """A bar or beam lying where it fell."""
    f = P.frame((s.x, s.y), s.turn)
    P.plank(b.m["wood"], f(-s.w / 2, 0, max(s.z0, 0) + (s.z1 - max(s.z0, 0)) / 2), f(s.w / 2, 0, max(s.z0, 0) + (s.z1 - max(s.z0, 0)) / 2 + 0.01), s.d, s.z1 - max(s.z0, 0), b.rng, P.GREYWOOD, "timber", ease=0.02)
    b.hit(s.q, max(0, s.z0), s.z1, "beam")


def rock_of(b):
    """The rock the plan shows, whole again: its outline and the rooms cut in it."""
    out = [Polygon(s["pts"]).buffer(0) for s in b.p.shapes if s["col"] in ("rock", "white") and len(s["pts"]) > 8 and s["z1"] > 1.9]
    for i, s in enumerate(b.p.shapes):
        if s["col"] in ("rock", "white") and len(s["pts"]) > 8 and s["z1"] > 1.9:
            b.done.add(i)
    return out


def cave(b, outer, rooms, H, mat="limestone", inside=0.05, fine=0.1, floor="limestone", mouths=None):
    """Rooms cut or worn in rock. rooms: [(outline, how high)], open to the
    outside wherever they cross the outer line."""
    m = b.m["stone"]
    b.rock_mat, b.inside, b.fine = mat, inside, fine
    O = Polygon(outer).buffer(0)
    rooms = [(Polygon(q).buffer(0) if not hasattr(q, "area") else q, h) for q, h in rooms]
    b.hill = O
    b.mouth = unary_union([q for q, _ in rooms if not O.contains(q)])
    ring = {}
    for q, _ in rooms:                                                     # the edges of every mouth are corners of the outline
        g = O.exterior.intersection(q.exterior)
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Point":
                ring[O.exterior.project(p)] = p.coords[0]
    for p in O.exterior.coords[:-1]:
        ring[O.exterior.project(Point(p))] = p
    out = Polygon([ring[k] for k in sorted(ring)])
    out = orient(Polygon(_tight(orient(out).exterior, max(fine, 0.12))))
    b.edge = list(out.exterior.coords[:-1])
    rockface(b)
    zs = sorted({0.0, *[h for _, h in rooms]})
    bands = [(-0.3, 0.0, out)] + [(a, c, out.difference(unary_union([q for q, h in rooms if h > a + 1e-6]))) for a, c in zip(zs, zs[1:])]
    for i, (z0, z1, q) in enumerate(bands):
        b.rockface(m, q, z0, z1, bands[i - 1][2] if i else q, bands[i + 1][2] if i + 1 < len(bands) else out)
        if z0 >= 0:
            b.hit(q, z0, z1, "rock")
    top = zs[-1]
    b.crown(m, out, top, H)
    b.hit(out, top, H, "rock")
    b.hit(O.exterior.buffer(0.15).difference(b.mouth.buffer(0.4)), 0, H, "rock")
    for q, _ in rooms:
        for g in polys(q.intersection(O.buffer(0.1))):
            prism(m, g.buffer(0.03), -0.1, 0.004, floor, (0.42,) * 3)


def paving_body(b, foot=-3.4, cap=True):
    """A quay or jetty: one body of dry stone on a rubble footing."""
    for i, s in enumerate(b.p.shapes):
        if s["col"] in ("pave", "stone") and s["z1"] <= 0.001 and s["z0"] < -1:
            q = Polygon(s["pts"]).buffer(0)
            prism(b.m["stone"], q.buffer(-0.12), foot, -1.4, "mud_joint", step=0.6)


KIT = dict(wood=k_woodw, stone=k_rim, low=k_low, rock=k_rocks, cloth=lambda b, s: k_net(b, s) if s.d < 0.1 else DEFAULT["cloth"](b, s), white=k_salt)
