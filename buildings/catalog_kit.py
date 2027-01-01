"""Pieces shared by the buildings of plans 16 to 88: water in stone rims, nets,
rails, caves, decks, tubs. KIT: what a colour on those plans stands for."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .build import Mesh, Warp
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


def cords(b, A, B, C, D, step=0.075, sag=0.05, rgb=(0.42, 0.34, 0.22), r=0.004):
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


def cave(b, outer, rooms, H, mat="limestone", inside=0.05, fine=0.1, floor="limestone", mouths=None, pits=(), skin=0.15):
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
    pits = unary_union(list(pits)) if pits else Polygon()
    bands = [(-0.3, 0.0, out.difference(pits))] + [(a, c, out.difference(unary_union([q for q, h in rooms if h > a + 1e-6]))) for a, c in zip(zs, zs[1:])]
    for i, (z0, z1, q) in enumerate(bands):
        b.rockface(m, q, z0, z1, bands[i - 1][2] if i else q, bands[i + 1][2] if i + 1 < len(bands) else out)
        if z0 >= 0:
            b.hit(q, z0, z1, "rock")
    top = zs[-1]
    b.crown(m, out, top, H)
    b.hit(out, top, H, "rock")
    b.hit(O.exterior.buffer(skin).difference(b.mouth.buffer(0.4)), 0, H, "rock")
    for g in polys(unary_union([q.buffer(0.002) for q, _ in rooms]).intersection(O.buffer(0.1)).difference(pits)):
        prism(m, g.buffer(0.03), -0.1, 0.028, floor, (0.42,) * 3)
        b.hit(g, -0.1, 0.028, "cave floor")


def crags(b, *spots, mat="limestone"):
    """Rough outcrops against a cut rock, so that it does not stand like a box: (x, y, width, height)."""
    for i, (x, y, w, h) in enumerate(spots):
        g = b.rng
        q = Polygon([(x + w / 2 * g.uniform(0.75, 1.15) * math.cos(a), y + w / 2 * g.uniform(0.6, 0.95) * math.sin(a)) for a in np.linspace(0, 6.2832, 10)[:-1]]).buffer(-0.15).buffer(0.18, quad_segs=4)
        n = len(b.m["stone"].V)
        b.mason.rock(b.m["stone"], q, -0.2, h * 0.86, mat, 0.22, seed=x * 31 + y, top=0.3, step=0.22, taper=0.34)
        b.hit_points(np.concatenate(b.m["stone"].V[n:]), "rock")


def paving_body(b, foot=-3.4, cap=True):
    """A quay or jetty: one body of dry stone on a rubble footing."""
    for i, s in enumerate(b.p.shapes):
        if s["col"] in ("pave", "stone") and s["z1"] <= 0.001 and s["z0"] < -1:
            q = Polygon(s["pts"]).buffer(0)
            prism(b.m["stone"], q.buffer(-0.12), foot, -1.4, "mud_joint", step=0.6)


KIT = dict(wood=k_woodw, stone=k_rim, low=k_low, rock=k_rocks, cloth=lambda b, s: k_net(b, s) if s.d < 0.1 else DEFAULT["cloth"](b, s), white=k_salt)


# ------------------------------------------------------- shared by groups 6 to 10

def put(b, *what):
    """Things set about: (x, y, name[, turn[, size[, height]]])."""
    for x, y, n, *k in what:
        t, s, z = (*k, *(0, 1, 0)[len(k):])
        b.prop(n, x, y, z, t, s, solid=False if n in FLAT or (z > 0.1 and z not in getattr(b, "floors", ())) else None)


FLAT = {"ladle", "tether", "sandals", "rope_coil", "net_heap_b", "oar", "eating_mat", "bed_mat_a", "bed_mat_b", "straw_heap_low", "floor_mat_small", "stirring_stick"}


def house(b, z, doors=(), wins=(), roman=False, rooms_in=None, head=1.95, spouts=(), coat=None, parapet=True, **kw):
    """Lintels, windows and a flat roof for walled rooms.
    doors: (x, y[, leaf]); wins: (x, y, turn); coat: how high the lime goes."""
    for x, y, *leaf in doors:
        b.door((x, y), head=2.1 if roman else head, beam=0.3 if roman else 0.2, leaf=leaf[0] if leaf else None)
    if z:
        b.roof(z, rooms_in=rooms_in, straight=roman and parapet, spouts=spouts, parapet=parapet, **kw)
    for x, y, t in wins:
        if roman:
            b.roman_window(x, y, t, 0.6, 1.8, 0.9, bars=3)
        else:
            b.window(x, y, t, 0.34, 1.7, 0.44)
    if coat:
        F = unary_union([w[0] for w in b.walls] + [Polygon(g[0]).buffer(0.01) for g in b.p.gaps])
        out = unary_union([Polygon(q.exterior) for q in polys(F.buffer(0.01, join_style="mitre"))])
        from .catalog_farm import LIME, PAINTED, tall
        b.coat(out.buffer(2).difference(out.buffer(-0.12, join_style="mitre")), tall(LIME, coat))
        b.coat(out.buffer(-0.12, join_style="mitre"), tall(PAINTED, coat))


def surface(m, outline, holes, z, step=0.2, mat="field", rgb=(0.5,) * 3, lines=()):
    """Ground or rock with a height for every place: z(x, y), cut out where the holes are."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    Q = Polygon(outline).buffer(0) if not hasattr(outline, "area") else outline
    H = unary_union([h if hasattr(h, "area") else Polygon(h) for h in holes]) if holes else Polygon()
    R = Q.difference(H)
    pts, edges = [], []
    for g in polys(R):
        for ring in (g.exterior, *g.interiors):
            r = ring.segmentize(step * 1.1)
            c = list(r.coords)[:-1]
            n = len(pts)
            pts += c
            edges += [(n + i, n + (i + 1) % len(c)) for i in range(len(c))]
    x0, y0, x1, y1 = R.bounds
    import shapely
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step * 0.87))
    X = X + (np.arange(len(X)) % 2)[:, None] * step / 2
    ok = shapely.contains_xy(R.buffer(-step * 0.4), X, Y)
    pts += list(zip(X[ok], Y[ok]))
    V, _, F, *_ = delaunay_2d_cdt([Vector((float(p[0]), float(p[1]))) for p in pts], edges, [], 0, 1e-5)
    V = np.array([(v.x, v.y) for v in V])
    F = np.array([f for f in F if len(f) == 3])
    C = V[F].mean(1)
    F = F[shapely.contains_xy(R, C[:, 0], C[:, 1])]
    a, c = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    flip = a[:, 0] * c[:, 1] - a[:, 1] * c[:, 0] < 0
    F[flip] = F[flip][:, ::-1]
    Z = np.array([z(x, y) for x, y in V])
    m.add(np.column_stack([V, Z]), [tuple(int(i) for i in f) for f in F], mat, rgb, True)


def wall_down(m, ring, z, bottom, mat, rgb=(0.5,) * 3, step=0.2, inward=True):
    """The side of a hole or an edge, from the surface down to a level."""
    r = Polygon(ring) if not hasattr(ring, "exterior") else ring
    c = np.array(orient(r).exterior.segmentize(step).coords)
    top = np.array([z(x, y) for x, y in c])
    n = len(c)
    V = np.concatenate([np.column_stack([c, top]), np.column_stack([c, np.full(n, bottom)])])
    F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    m.add(V, F if inward else [f[::-1] for f in F], mat, rgb)


def wobble(seed, size=0.05, scale=1.0):
    """Gentle uneven ground: a height for every place."""
    k = np.random.default_rng(int(abs(seed) * 1000) % 2 ** 31)
    W = [(k.uniform(0.6, 3.2) / scale, k.uniform(0, 6.3), k.uniform(0, 6.3)) for _ in range(6)]
    return lambda x, y: size / 2.4 * sum(math.sin(f * (x * math.cos(a) + y * math.sin(a)) + p) for f, a, p in W)


def mound(b, q, H, slope, mat="field", rgb=(0.5,) * 3, holes=(), step=0.25, rough=0.06, name="mound", foot=-0.06, steps=None, seed=1.0):
    """A bank or hill over an outline: rising from its edge at a slope to H. Returns its height function."""
    from shapely import distance, points
    q = Polygon(q).buffer(0) if not hasattr(q, "area") else q
    w = wobble(seed + H, rough)
    E = q.exterior

    def z(x, y):
        d = E.distance(Point(x, y)) if q.contains(Point(x, y)) else 0.0
        t = min(1.0, d * slope / H)
        return foot + (H - foot) * (t * (2 - t) if t < 1 else 1) + w(x, y) * min(1, d * 2)
    hs = [h if hasattr(h, "area") else Polygon(h) for h in holes]
    surface(b.m["fittings"], q, hs, z, step, mat, rgb)
    n = steps or max(2, round(H / 0.35))
    for i in range(n):
        lo, hi = H * i / n, H * (i + 1) / n
        t = 1 - math.sqrt(1 - (i + 0.5) / n)
        g = q.buffer(-t * H / slope)
        if hs:
            g = g.difference(unary_union(hs))
        b.hit(g, lo if i else -0.2, hi, name)
    return z


def niches(b, line, z0, z1, h=0.2, w=0.2, every=0.36, row=0.36, deep=0.2, mat="plaster", rgb=(0.46, 0.42, 0.34), skip=None):
    """A lining along the inside of a wall, full of square nest holes. line: the room's outline."""
    q = line if hasattr(line, "area") else Polygon(line)
    ring = q.buffer(0.03, join_style="mitre").difference(q.buffer(-deep, join_style="mitre"))
    if skip is not None:
        ring = ring.difference(skip)
    E = orient(q).exterior
    n = int(E.length / every)
    cut = []
    for odd in (0, 1):
        c = []
        for i in range(n):
            t = (i + 0.5 * odd + 0.25) * E.length / n
            p, a = np.array(E.interpolate(t % E.length).coords[0]), np.array(E.interpolate((t + 0.01) % E.length).coords[0])
            u = (a - p) / np.linalg.norm(a - p)
            v = np.array([-u[1], u[0]])
            c.append(Polygon([p - u * w / 2 - v * 0.0, p + u * w / 2 - v * 0.0, p + u * w / 2 + v * (deep + 0.1), p - u * w / 2 + v * (deep + 0.1)]))
        cut.append(unary_union(c))
    z, k = z0, 0
    prism(b.m["plaster"], ring, 0, z0, mat, rgb)
    while z + row <= z1:
        prism(b.m["plaster"], ring.difference(cut[k % 2]), z, z + h, mat, rgb)
        prism(b.m["plaster"], ring, z + h, z + row, mat, rgb)
        z += row
        k += 1
    b.hit(ring, 0, z, "nest holes")
    return z


def column(b, x, y, r, z0, z1, mat="basalt_worn", capital=True, base=True):
    """A column on its base, with a plain Doric head: drums set one on another."""
    f = b.m["stone"]
    c = (0.5 * b.rng.uniform(0.92, 1.08),) * 3
    zb = z0 + (r * 0.55 if base else 0)
    zt = z1 - (r * 0.75 if capital else 0)
    if base:
        prism(f, box(x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35), z0 - 0.1, z0 + r * 0.25, mat, c, ease=0.012)
        P.turned(f, [(r * 1.0, r * 0.2), (r * 1.3, r * 0.25), (r * 1.33, r * 0.38), (r * 1.2, r * 0.48), (r * 1.02, r * 0.56)], (x, y, z0), 36, mat, c, b.rng)
        b.hit(box(x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35), z0, z0 + r * 0.55, "column base")
    n = max(1, round((zt - zb) / 1.1))
    for i in range(n):
        a, d = zb + (zt - zb) * i / n, zb + (zt - zb) * (i + 1) / n
        k = lambda z: r * (1 - 0.13 * ((z - zb) / (zt - zb)) ** 1.6)
        P.turned(f, [(k(a) - 0.008, a), (k(a), a + 0.012), *[(k(a + (d - a) * t), a + (d - a) * t) for t in (0.33, 0.66)], (k(d), d - 0.012), (k(d) - 0.008, d)], (x, y), 36, mat, tuple(q * b.rng.uniform(0.95, 1.05) for q in c), b.rng)
    if capital:
        P.turned(f, [(r * 0.86, zt - 0.01), (r * 0.92, zt + r * 0.05), (r * 0.88, zt + r * 0.1), (r * 1.18, zt + r * 0.42), (r * 0.4, zt + r * 0.43)], (x, y), 36, mat, c, b.rng)
        prism(f, box(x - r * 1.25, y - r * 1.25, x + r * 1.25, y + r * 1.25), zt + r * 0.42, z1, mat, c, ease=0.01)
        b.hit(box(x - r * 1.25, y - r * 1.25, x + r * 1.25, y + r * 1.25), zt, z1, "column head")
    b.hit(Point(x, y).buffer(r, 5), z0, z1, "column")


def slab_roof(b, q, z0, z1, along=None, edge=True):
    """A flat roof carried on beams: timbers, reeds, mud, and a lime edge."""
    m = b.m["roof"]
    P.beams(m, q.buffer(-0.12, join_style="mitre"), z0 + 0.14, b.rng, 0.7, 0.16)
    P.reeds(m, q.buffer(-0.1, join_style="mitre"), z0 + 0.17, b.rng, along=P._axes(q)[0], gap=0.06, r=0.014)
    prism(m, q, z0 + 0.15, z1, "mud", (0.408, 0.287, 0.178), ease=0.02)
    if edge:
        prism(b.m["plaster"], q.buffer(0.02, join_style="mitre").difference(q.buffer(-0.1, join_style="mitre")), z0 + 0.13, z1 + 0.05, "whitewash", ease=0.012)
    b.hit(q, z0, z1, "roof")


def k_hang(b, s, rgb=None):
    """A cloth hung over a line or a pole to dry."""
    f = P.frame((s.x, s.y), s.turn)
    r = b.rng
    n = max(1, round(s.w / 1.3))
    for k in range(n):
        c = rgb or r.choice(DYES)
        u0, u1 = (-0.5 + (k + 0.04) / n) * s.w, (-0.5 + (k + 0.96) / n) * s.w
        a, h = r.uniform(0, 6), s.z1 - s.z0
        for side, drop in ((1, r.uniform(0.75, 1.0)), (-1, r.uniform(0.55, 0.95))):
            N, M = 22, 8
            V = [f(u0 + (u1 - u0) * i / N, side * (0.03 + 0.012 * j / M) + 0.02 * math.sin(14 * (u0 + (u1 - u0) * i / N) + a) * j / M, s.z1 + 0.02 - h * drop * j / M - 0.02 * math.sin(5 * i / N + a) * j / M) for j in range(M + 1) for i in range(N + 1)]
            F = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]
            b.m["fittings"].add(V, F + [q[::-1] for q in F] if False else F, "linen_undyed" if sum(c) > 1.2 else "wool", c, True)
            b.m["fittings"].add(np.array(V) + (f(0, -side * 0.004) - f(0, 0)), [q[::-1] for q in F], "linen_undyed" if sum(c) > 1.2 else "wool", c, True)
    b.hit(s.q.buffer(0.05), s.z0, s.z1, "cloth")


DYES = ((0.05, 0.09, 0.22), (0.35, 0.05, 0.04), (0.5, 0.33, 0.08), (0.55, 0.5, 0.42), (0.16, 0.05, 0.13), (0.12, 0.17, 0.07))


def k_woods(b, s, load="pots"):
    """Wood on the plans of groups 6 to 10: posts, poles, gates, shelves, benches, tables."""
    lo, hi = min(s.w, s.d), max(s.w, s.d)
    if s.n >= 12:                                                          # a stool, or a block of tree trunk
        if s.z1 < 0.5:
            return put(b, (s.x, s.y, "stool", s.x * 50))
        P.turned(b.m["wood"], [(0, 0), (s.r, 0), (s.r * 0.97, s.z1 - 0.03), (s.r * 0.93, s.z1), (0, s.z1)], (s.x, s.y), 26, "bark", (0.2, 0.15, 0.1), b.rng, 0.03)
        P.turned(b.m["wood"], [(s.r * 0.93, s.z1 + 0.002), (0, s.z1 + 0.003)], (s.x, s.y), 26, "timber", P.WOOD, b.rng, 0.03)
        return b.hit(s.q, 0, s.z1, "trunk")
    if s.n >= 8 and s.r < 0.17:
        return k_post(b, s)
    if lo < 0.17:
        f = P.frame((s.x, s.y), s.turn + (90 if s.d > s.w else 0))
        if s.z1 - s.z0 > 0.5 and s.z0 < 0.3:
            m = b.m["wood"]
            P.lattice_door(m, f(-hi / 2, 0)[:2], f(hi / 2, 0)[:2], s.z1, b.rng)
            return b.hit(s.q, 0, s.z1, "gate")
        z = (s.z0 + s.z1) / 2
        P.bar(b.m["wood"], [f(-hi / 2 - 0.08, 0, z), f(0, 0, z - 0.012), f(hi / 2 + 0.08, 0, z)], [0.045, 0.035], b.rng, P.WOOD, "wood", 8, 0.01)
        return b.hit(s.q, s.z0, s.z1, "pole")
    if s.z1 >= 1.3 and s.z0 < 0.2:
        from .catalog_town import k_shelf
        if s.d > s.w:
            s.w, s.d, s.turn = s.d, s.w, s.turn + 90
        return k_shelf(b, s, load=load, levels=4 if s.z1 > 1.35 else 3)
    if s.d > s.w:
        s.w, s.d, s.turn = s.d, s.w, s.turn + 90
    k_wood(b, s)


def k_stones(b, s):
    """Worked stone: a rim if the plan draws water in it, else a block or a low wall."""
    if any(True for _ in inner(b, s)):
        return k_rim(b, s, style="squared")
    if s.n >= 12 and s.r < 0.45 and s.z1 > 1.6:
        return column(b, s.x, s.y, s.r, 0, s.z1)
    if s.w * s.d < 0.9 or s.n >= 12:
        return k_block(b, s)
    b.lay([(s.q, max(0, s.z0), s.z1)], style="squared", cap=0.45, name="stonework")


WORK = dict(wood=k_woods, stone=k_stones, low=k_low, rock=k_rocks, cloth=lambda b, s: k_hang(b, s) if min(s.w, s.d) < 0.1 else DEFAULT["cloth"](b, s), white=k_salt,
            bench=lambda b, s: k_bench(b, s))


def f_ladder(self, a, b, across=(1, 0)):
    P.ladder(self.m["wood"], a, b, 0.42, across, self.rng)
    A, B = np.array(a, float), np.array(b, float)
    for t in (0, 0.25, 0.5, 0.75):                                         # it leans: a tier for every quarter
        p, q = A + (B - A) * t, A + (B - A) * (t + 0.25)
        self.hit(LineString([p[:2] - np.array(across) * 0.2, q[:2] - np.array(across) * 0.2, q[:2] + np.array(across) * 0.2, p[:2] + np.array(across) * 0.2]).convex_hull.buffer(0.03), p[2], q[2], "ladder")


def f_woven(b, line, h):
    P.woven(b.m["fittings"], line, h, b.rng, gap=0.34)


# ------------------------------------------------------------- arches and gates

def on_wall(m, a, u, t):
    """A mesh drawn flat, as (along the wall, height, depth), stood up on a wall."""
    a, u = np.asarray(a, float), np.asarray(u, float)
    n = np.array([u[1], -u[0]])
    return Warp(m, lambda V: np.column_stack([a + u * V[:, :1] + n * (V[:, 2:3] - t / 2), V[:, 1]]))


def courses(b, m, q, t, h=0.32, w=0.55, mat="basalt", joint=0.006):
    """Squared stones laid in level courses over an outline drawn on a wall."""
    x0, z0, x1, z1 = q.bounds
    n = max(1, round((z1 - z0) / h))
    for i in range(n):
        a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        x = x0 - b.rng.uniform(0, w)
        while x < x1:
            e = x + w * b.rng.uniform(0.75, 1.3)
            for g in polys(box(x + joint, a + joint, e - joint, c - joint).intersection(q)):
                if g.area > 0.004:
                    prism(m, g, 0, t, mat, (0.5 * b.rng.uniform(0.88, 1.14),) * 3, ease=0.012)
            x = e
    prism(m, q.buffer(-0.02), 0.03, t - 0.03, "mud_joint")


def arch(b, p0, p1, spring, top, t, rise=None, ring=0.4, mat="basalt", clear=None, name="arch"):
    """A round arch between two piers, with the wall above it built up to a level top."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    u = (p1 - p0) / L
    r = rise or L / 2
    m = on_wall(b.m["stone"], p0, u, t)
    A = np.linspace(math.pi, 0, 49)
    curve = lambda k: [(L / 2 + (L / 2 + k) * math.cos(a), spring + (r + k) * math.sin(a)) for a in A]
    n = max(7, int((L / 2 + r) * 1.57 / 0.42) | 1)
    I, O = curve(0.0), curve(ring)
    for i in range(n):
        a, c = i / n * 48, (i + 1) / n * 48
        f = lambda C, k: tuple(np.array(C[int(k)]) + (np.array(C[min(48, int(k) + 1)]) - np.array(C[int(k)])) * (k - int(k)))
        mid = [k for k in range(49) if a < k < c]
        q = Polygon([f(I, a), *[I[k] for k in mid], f(I, c), f(O, c), *[O[k] for k in mid[::-1]], f(O, a)]).buffer(-0.004)
        prism(m, q, -0.01, t + 0.01, mat, (0.5 * b.rng.uniform(0.9, 1.15),) * 3, ease=0.012)
    body = Polygon([(0, spring), *I[1:-1], (L, spring), (L, top), (0, top)]).buffer(0)
    over = body.difference(Polygon([*O, (L + ring, spring - 1), (-ring, spring - 1)]).buffer(0))
    if not over.is_empty:
        for g in polys(over):
            courses(b, m, g, t, mat=mat)
    N = 12
    for i in range(N):
        x = L * (i + 0.5) / N
        z = spring + r * math.sqrt(max(0, 1 - ((x - L / 2) / (L / 2)) ** 2))
        a, c = p0 + u * L * i / N, p0 + u * L * (i + 1) / N
        if top > z:
            b.hit(LineString([a, c]).buffer(t / 2, cap_style="flat"), z, top, name)


def leaves(b, a, c, h, open_=95, thick=0.06, inward=1):
    """Two gate leaves hung on the ends a and c of an opening."""

    a, c = np.array(a, float), np.array(c, float)
    u, w = (c - a) / np.linalg.norm(c - a), np.linalg.norm(c - a)
    for hinge, v, s in ((a + u * 0.03, u, 1), (c - u * 0.03, -u, -1)):
        r = math.radians(open_ * s * inward)
        e = np.array([v[0] * math.cos(r) - v[1] * math.sin(r), v[0] * math.sin(r) + v[1] * math.cos(r)])
        m = Mesh()
        P.lattice_door(m, hinge, hinge + e * (w / 2 - 0.05), h, b.rng, thick=thick)
        b.leaves.append((m, hinge, open_ * s * inward))
        b.hit(LineString([hinge, hinge + e * (w / 2 - 0.05)]).buffer(thick / 2 + 0.02, cap_style="flat"), 0, h, "gate leaf")


def guard(b, line, z, h=0.95):
    """A rail on posts along the edge of a deck."""
    for p, q in zip(line, line[1:]):
        for zz in (h * 0.5, h):
            P.bar(b.m["wood"], [(*p, z + zz), (*q, z + zz)], 0.032, b.rng, P.WOOD, "wood", 7)
        n = max(1, round(math.dist(p, q) / 1.3))
        for i in range(n + 1):
            x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            P.bar(b.m["wood"], [(x, y, z - 0.08), (x, y, z + h + 0.03)], 0.04, b.rng, P.WOOD, "wood", 8)
        b.hit(LineString([p, q]).buffer(0.04, cap_style="flat"), z, z + h, "rail")


def cutrock(b, outline, holes, H, mat="limestone", round_=0.17, step=0.15, rough=0.05, bottom=-0.05, soft=0.4):
    """A low shelf of living rock with open pits or rooms cut down into it."""
    q = Polygon(outline).buffer(0) if not hasattr(outline, "area") else outline
    q = q.buffer(-soft).buffer(soft, quad_segs=4)
    hs = unary_union([h if hasattr(h, "area") else Polygon(h) for h in holes]) if holes else Polygon()
    w = wobble(q.area, rough)
    E = q.exterior

    def z(x, y):
        d = E.distance(Point(x, y))
        return -0.14 + (H + 0.14) * (1 - math.exp(-d / round_)) + w(x, y) * (min(1, hs.distance(Point(x, y)) * 1.2) if holes else 1)
    m = b.m["stone"]
    surface(m, q, [hs] if holes else [], z, step, mat)
    for g in polys(hs) if holes else ():
        for k in polys(g.intersection(q)):
            wall_down(m, k, z, bottom, mat, (0.46,) * 3)
    n = max(1, round(H / 0.6))
    for i in range(n):
        b.hit(q.buffer(-0.07 - 0.12 * i).difference(hs), H * i / n if i else -0.1, H * (i + 1) / n - (0.03 if i == n - 1 else 0), "rock")
    return z


def limeblocks(b, q, z0, z1, mat="limestone", w=0.95, ease=0.018):
    """One course of big smooth blocks filling a long outline."""
    u, _, L, W = P._axes(q)
    c = np.array(q.minimum_rotated_rectangle.centroid.coords[0])
    v = np.array([-u[1], u[0]])
    n = max(1, round(L / w))
    for i in range(n):
        a, e = -L / 2 + L * i / n + 0.004, -L / 2 + L * (i + 1) / n - 0.004
        k = Polygon([c + u * x + v * y for x, y in ((a, -W), (e, -W), (e, W), (a, W))]).intersection(q)
        for g in polys(k):
            prism(b.m["stone"], g, z0, z1, mat, (0.5 * b.rng.uniform(0.92, 1.08),) * 3, ease=ease)
    b.hit(q, z0, z1, "bench")


def handrail2(b, a, c, z0, z1):
    from .catalog_water import handrail
    handrail(b, a, c, z0, z1)


# ------------------------------------------------------------ Greek and Roman

def vault(b, p0, p1, spring, top, depth, **kw):
    """A deep arch: rings of stones one behind another. p0-p1: across its middle."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    u = (p1 - p0) / np.linalg.norm(p1 - p0)
    v = np.array([-u[1], u[0]])
    n = max(1, round(depth / 0.9))
    for i in range(n):
        o = v * depth * ((i + 0.5) / n - 0.5)
        arch(b, p0 + o, p1 + o, spring, top, depth / n - 0.004, **kw)


def merlons(b, line, z, t=0.45, w=0.9, gap=0.8, h=0.6, foot=0.55, mat="basalt"):
    """A parapet with teeth along a line."""
    L = LineString(line)
    b.lay([(L.buffer(t / 2, cap_style="square", join_style="mitre"), z, z + foot)], style="roman", cap=0.45, name="parapet")
    n = max(1, round(L.length / (w + gap)))
    for i in range(n):
        s = (i + 0.5) / n * L.length
        a, c = np.array(L.interpolate(s - w / 2).coords[0]), np.array(L.interpolate(s + w / 2).coords[0])
        q = LineString([a, c]).buffer(t / 2, cap_style="flat")
        prism(b.m["stone"], q, z + foot, z + foot + h, mat, (0.5 * b.rng.uniform(0.9, 1.1),) * 3, ease=0.02)
        b.hit(q, z + foot, z + foot + h, "merlon")


def gable(b, x0, y0, x1, y1, z, rise, along="y", over=0.45, mat="limestone", tympanum=True, t=0.16):
    """A low pitched roof of stone slabs on timbers, with a pediment at each end."""
    if along == "x":
        A, B, L0, L1 = y0, y1, x0, x1
        P3 = lambda s, l, h: (l, s, h)
    else:
        A, B, L0, L1 = x0, x1, y0, y1
        P3 = lambda s, l, h: (s, l, h)
    M, W = (A + B) / 2, (B - A) / 2
    m = b.m["stone"]
    k = lambda s: z + rise * (1 - abs(s - M) / (W + over))
    ny = max(2, round((L1 - L0 + 2 * over) / 0.95))
    nx = max(2, round((W + over) / 0.8))
    for side in (-1, 1):
        for i in range(ny):
            l0, l1 = [L0 - over + (L1 - L0 + 2 * over) * (i + q) / ny for q in (0, 1)]
            for j in range(nx):
                s0, s1 = [M + side * (W + over) * (j + q) / nx for q in (0, 1)]
                s1 += side * 0.05 if j < nx - 1 else 0
                up = 0.035 * (nx - j) / nx
                c = (0.5 * b.rng.uniform(0.88, 1.1),) * 3
                V = [P3(s, l, k(s) + d + up) for d in (0, t * 0.55) for s, l in ((s0, l0 + 0.004), (s1, l0 + 0.004), (s1, l1 - 0.004), (s0, l1 - 0.004))]
                F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
                flip = (side < 0) != (along == "x")
                m.add(V, [f[::-1] for f in F] if flip else F, mat, c)
    for l in np.arange(L0, L1 + 0.01, (L1 - L0) / max(2, round((L1 - L0) / 1.4))):  # rafters and ties
        for side in (-1, 1):
            P.plank(b.m["wood"], P3(M, l, k(M) - 0.08), P3(M + side * W, l, k(M + W) - 0.08), 0.16, 0.14, b.rng, P.WOOD, "timber")
        P.plank(b.m["wood"], P3(A, l, z - 0.0), P3(B, l, z - 0.0), 0.2, 0.2, b.rng, P.WOOD, "timber")
    if tympanum:
        for l, d in ((L0, 1), (L1, -1)):
            q = Polygon([(A, z - 0.1), (B, z - 0.1), (B, k(B) + 0.02), (M, k(M) + 0.0), (A, k(A) + 0.02)])
            f = Warp(m, lambda V, l=l, d=d: np.array([P3(v[0], l + d * v[2], v[1]) for v in V]))
            prism(f, q, 0.12, 0.4, mat, ease=0.0)
            for side in (-1, 1):                                           # the raking edge, standing out from it
                e = Polygon([(M, k(M) - 0.02), (M + side * (W + over), k(M + W + over) - 0.02), (M + side * (W + over), k(M + W + over) - 0.17), (M, k(M) - 0.2)]).buffer(0)
                prism(f, e, -over + 0.05, 0.3, mat, ease=0.0)
    n = 5
    for i in range(n):
        s = (W + over) * (1 - i / n)
        q = box(M - s, L0 - over, M + s, L1 + over) if along == "y" else box(L0 - over, M - s, L1 + over, M + s)
        b.hit(q, z + rise * i / n - 0.05, z + rise * (i + 1) / n + 0.1, "roof")


def entablature(b, q, z0, z1, mat="limestone", out=0.12):
    """The beam of stone that lies on a row of columns, with a lip along its top."""
    h = z1 - z0
    prism(b.m["stone"], q, z0, z0 + h * 0.72, mat, ease=0.015)
    prism(b.m["stone"], q.buffer(out, join_style="mitre"), z0 + h * 0.72, z1, mat, ease=0.02)
    b.hit(q, z0, z1, "architrave")


def tiles(b, q, z, size=0.6, colors=None, mat="chalkstone", border=0.5):
    """A floor of cut colored stone: squares set cornerwise, inside a dark border."""
    from shapely.affinity import rotate
    colors = colors or ((0.62, 0.58, 0.5), (0.3, 0.08, 0.06), (0.5, 0.35, 0.16), (0.11, 0.17, 0.13))
    f = b.m["fittings"]
    prism(f, q, z - 0.04, z - 0.004, mat, (0.3, 0.27, 0.23))
    I = q.buffer(-border, join_style="mitre")
    ring = q.difference(I.buffer(0.02, join_style="mitre"))
    for g in polys(ring):
        prism(f, g, z - 0.03, z, mat, (0.1, 0.1, 0.11))
    x0, y0, x1, y1 = I.bounds
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            c = box(x0 + sx * i, y0 + sy * j, x0 + sx * (i + 1), y0 + sy * (j + 1)).buffer(-0.004, join_style="mitre")
            if not I.buffer(0.01).contains(c):
                continue
            k = lambda v: tuple(q * b.rng.uniform(0.88, 1.12) for q in v)
            m = c.centroid
            d = Polygon([(m.x - sx / 2 + 0.008, m.y), (m.x, m.y - sy / 2 + 0.008), (m.x + sx / 2 - 0.008, m.y), (m.x, m.y + sy / 2 - 0.008)])
            prism(f, d, z - 0.03, z, mat, k(colors[1 + (i + j) % 3]))
            for g in polys(c.difference(d.buffer(0.004, join_style="mitre"))):
                prism(f, g, z - 0.03, z, mat, k(colors[0]))


def shrub(b, x, y, h=0.6, n=70, green=(0.09, 0.15, 0.05), z=0.0):
    """A garden bush: leaves on short stems."""
    r = b.rng
    for _ in range(n):
        a, e = r.uniform(0, 6.3), r.uniform(0.15, 1.35)
        d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]) * h * r.uniform(0.6, 1.0)
        p = np.array([x, y, z])
        P.bar(b.m["plants"], [p + d * 0.1, p + d * 0.6, p + d], [0.004, 0.002], r, (0.2, 0.15, 0.08), "stick", 4)
        for t in (0.55, 0.75, 0.95):
            c = p + d * t
            u = np.array([r.gauss(0, 1) for _ in range(3)])
            u *= 0.055 / np.linalg.norm(u)
            v = np.cross(u, [r.gauss(0, 1) for _ in range(3)])
            v *= 0.024 / max(np.linalg.norm(v), 1e-6)
            g = r.uniform(0.7, 1.4)
            b.m["plants"].add([c - u, c + v, c + u, c - v], [(0, 1, 2, 3), (3, 2, 1, 0)], "leaf", tuple(q * g for q in green))
