"""Everything that is not stonework: poles, planks, roofs, cloth, thorn
hedges, ovens, kilns, presses, boats and furniture. Each takes the mesh to
add to, its place and size, and a random source."""

import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from house.props import lathe, rope
from house.roofs import _shade

from .masonry import fill, polys, prism

WOOD = (0.33, 0.25, 0.17)
GREYWOOD = (0.3, 0.25, 0.19)
NEWWOOD = (0.46, 0.34, 0.21)
CLOTHS = ((0.5, 0.42, 0.3), (0.36, 0.13, 0.08), (0.2, 0.2, 0.22), (0.55, 0.47, 0.35), (0.3, 0.22, 0.14))


def bar(m, P, r, rng, rgb=WOOD, mat="wood", sides=8, wob=0.0, smooth=True):
    """A round pole or rod through the points P; r: one radius or one for each point."""
    P = np.asarray(P, float)
    if wob and len(P) == 2:
        n = max(3, int(np.linalg.norm(P[1] - P[0]) / 0.5) + 1)
        P = P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
        P[1:-1] += np.array([[rng.uniform(-wob, wob) for _ in range(3)] for _ in range(n - 2)])
    R = np.broadcast_to(r, len(P)) if np.ndim(r) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    ph = rng.uniform(0, 6.3)
    V = []
    for c, t, k in zip(P, T, R):
        s = np.cross(t, up)
        s /= np.linalg.norm(s)
        q = np.cross(t, s)
        up = np.cross(s, t)
        V += [c + (s * math.cos(ph + a) + q * math.sin(ph + a)) * k * rng.uniform(0.95, 1.05) for a in np.arange(sides) * 2 * math.pi / sides]
    n = len(P)
    F = [(k * sides + j, k * sides + (j + 1) % sides, (k + 1) * sides + (j + 1) % sides, (k + 1) * sides + j) for k in range(n - 1) for j in range(sides)]
    c = _shade(rgb, 0.12, rng)
    m.add(V, F, mat, c, smooth)
    m.add(V, [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))], mat, tuple(min(1, x * 1.25) for x in c))


def frame(at, yaw=0.0):
    """Local (x, y, z) -> world, turned yaw degrees about `at`."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    at = np.array([*at, 0.0][:3], float)
    return lambda x, y, z=0.0: at + np.array([x * c - y * s, x * s + y * c, z])


def plank(m, a, b, w, t, rng, rgb=WOOD, mat="wood", up=(0, 0, 1), ease=0.006, wob=0.004):
    """A sawn board or squared timber from a to b, w wide, t thick; its flat side faces `up`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    L = np.linalg.norm(ax)
    ax /= L
    up = np.asarray(up, float)
    if abs(ax @ up) > 0.95:
        up = np.array([1.0, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1.0, 0])
    s = np.cross(up, ax)
    s /= np.linalg.norm(s)
    n = np.cross(ax, s)
    e = min(ease, w * 0.2, t * 0.3)
    sec = [(-w / 2 + e, -t / 2), (w / 2 - e, -t / 2), (w / 2, -t / 2 + e), (w / 2, t / 2 - e), (w / 2 - e, t / 2), (-w / 2 + e, t / 2), (-w / 2, t / 2 - e), (-w / 2, -t / 2 + e)]
    k = max(2, int(L / 0.6) + 1)
    V = []
    for i in range(k):
        o = [rng.uniform(-wob, wob) for _ in range(2)]
        V += [a + ax * L * i / (k - 1) + s * (x + o[0]) + n * (y + o[1]) for x, y in sec]
    F = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(k - 1) for j in range(8)]
    c = _shade(rgb, 0.14, rng)
    m.add(V, F, mat, c)
    m.add(V, [tuple(range(8))[::-1], tuple(range((k - 1) * 8, k * 8))], mat, c)


def turned(m, prof, at, seg, mat, rgb, rng, lump=0.0, squash=(1, 1), smooth=True):
    """A thing of revolution: profile [(radius, height)] stood at `at`."""
    V, F = lathe(prof, seg)
    V = np.array(V, float)
    if lump:
        ph = [rng.uniform(0, 6.3) for _ in range(4)]
        a = np.arctan2(V[:, 1], V[:, 0])
        k = 1 + lump * (np.sin(2 * a + ph[0]) + np.sin(3 * a + ph[1] + V[:, 2] * 5) + 0.6 * np.sin(7 * a + ph[2] + V[:, 2] * 9)) / 2.6
        V[:, :2] *= k[:, None]
        V[:, 2] *= 1 + lump * 0.3 * np.sin(a + ph[3])
    V[:, :2] *= squash
    m.add(V + np.array([*at, 0.0][:3]), F, mat, rgb, smooth)


# ------------------------------------------------------------------ roofs

def _runs(poly, p0, u):
    """Where the line p0 + s*u lies inside a polygon: [(a, b)]."""
    p0, u = np.asarray(p0, float), np.asarray(u, float)
    g = LineString([p0 - u * 60, p0 + u * 60]).intersection(poly)
    return [(np.array(q.coords[0]), np.array(q.coords[-1])) for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and q.length > 0.05]


def _axes(poly):
    R = np.array(poly.minimum_rotated_rectangle.exterior.coords)
    a, b = R[1] - R[0], R[2] - R[1]
    if np.linalg.norm(a) < np.linalg.norm(b):
        a, b = b, a
    return a / np.linalg.norm(a), b / np.linalg.norm(b), np.linalg.norm(a), np.linalg.norm(b)


def beams(m, poly, z, rng, gap=0.75, d=0.17, rgb=WOOD):
    """Round logs across the short way of a room, their tops at z."""
    u, v, L, W = _axes(poly)
    c = np.array(poly.minimum_rotated_rectangle.centroid.coords[0])
    n = max(2, round(L / gap))
    for i in range(n):
        s = (-0.5 + (i + 0.5) / n) * L + rng.uniform(-0.05, 0.05)
        for a, b in _runs(poly, c + u * s, v):
            r = d / 2 * rng.uniform(0.85, 1.1)
            bar(m, [(*a, z - r), (*b, z - r)], [r, r * 0.88], rng, rgb, "timber", 9, 0.015)


def reeds(m, poly, z, rng, along=None, gap=0.05, r=0.011, layers=1, rgb=(0.42, 0.34, 0.17)):
    """Reeds laid side by side over a roof, tops at about z."""
    u, v, L, W = _axes(poly)
    if along is not None:
        u, v = np.array([-along[1], along[0]]), np.asarray(along, float)
        P = np.array(poly.exterior.coords)
        L = np.ptp(P @ u)
        c = np.array(poly.centroid.coords[0])
        c = c + u * ((P @ u).min() + L / 2 - c @ u)
    else:
        c = np.array(poly.minimum_rotated_rectangle.centroid.coords[0])
    for k in range(layers):
        n = int(L / gap)
        for i in range(n):
            s = (-0.5 + (i + 0.5) / n) * L + rng.uniform(-0.4, 0.4) * gap
            for a, b in _runs(poly, c + u * s, v):
                e = (b - a) / max(np.linalg.norm(b - a), 1e-6)
                a, b = a - e * rng.uniform(-0.08, 0.07), b + e * rng.uniform(-0.08, 0.07)
                h = z - r - k * r * 1.5 + rng.uniform(-0.007, 0.007)
                t = rng.uniform(-0.03, 0.03)
                bar(m, [(*a, h), (*((a + b) / 2 + u * t), h - 0.006), (*b, h)], r * rng.uniform(0.7, 1.25), rng, rgb, "reed", 5)


def reed_roof(m, poly, z, tops, rng, slope=None):
    """A light shade: rails over the posts, cross poles, a bed of reeds tied on."""
    q = orient(poly)
    u, v, L, W = _axes(q)
    c = np.array(q.minimum_rotated_rectangle.centroid.coords[0])
    In = q.buffer(-0.12)
    side = [[], [], []]                                                    # what carries it: along one side, down the middle, along the other
    for t in tops:
        o = float((np.array(t) - c) @ v)
        side[0 if o < -0.15 * W else 2 if o > 0.15 * W else 1].append(np.array(t, float))
    for g, o in zip(side, (-0.4, None, 0.4)):
        if not g and o is None:
            continue
        g = sorted(g, key=lambda t: t @ u) or [c + v * o * W]
        ends = [e @ u for a, b in _runs(q, g[0], u) + _runs(q, g[-1], u) for e in (a, b)]
        lo, hi = g[0] + u * min(0, min(ends) + 0.1 - g[0] @ u), g[-1] + u * max(0, max(ends) - 0.1 - g[-1] @ u)
        bar(m, [(*p, z - 0.12) for p in (lo, *(t for t in g if (t - lo) @ u > 0.05 and (hi - t) @ u > 0.05), hi)], 0.042, rng, WOOD, "wood", 8, 0.004)
    n = max(3, int(L / 0.62))
    for i in range(n):
        s = (-0.5 + (i + 0.5) / n) * (L - 0.35)
        for a, b in _runs(In, c + u * s, v):
            bar(m, [(*a, z - 0.055), (*b, z - 0.055)], 0.025, rng, WOOD, "wood", 7, 0.01)
    reeds(m, q, z, rng, along=u, gap=0.034, r=0.013, layers=2)
    for o in np.linspace(-W * 0.38, W * 0.38, 3):                          # cords that hold the reeds down
        for a, b in _runs(In, c + v * o, u):
            bar(m, [(*a, z + 0.012), (*b, z + 0.012)], 0.007, rng, (0.4, 0.3, 0.17), "twine", 5)


def cloth_roof(m, poly, z, tops, rng, rgb=CLOTHS[3], sag=0.13):
    """Cloth stretched over an outline of four corners, hanging in the middle, its edge turned down."""
    P = np.array(orient(poly).exterior.coords)[:4]
    a, b = P[1] - P[0], P[3] - P[0]
    # how far in the posts stand, along each side: outside them the cloth lies
    # flat on its rails, between them it hangs
    at = [(((np.array(t) - P[0]) @ a) / (a @ a), ((np.array(t) - P[0]) @ b) / (b @ b)) for t in tops]
    ms, mt = [(max([min(q[k], 1 - q[k]) for q in at if min(q[k], 1 - q[k]) < 0.3] or [0.0]) + (0.02 if at else 0)) for k in (0, 1)]
    ks = np.concatenate([[0, 0.01], np.linspace(0.06, 0.94, 19), [0.99, 1]])
    n = len(ks) - 1
    G = np.zeros((n + 1, n + 1, 3))
    hang = lambda s, m: math.sin(math.pi * min(1, max(0, (s - m) / (1 - 2 * m)))) ** 0.7
    for i in range(n + 1):
        for j in range(n + 1):
            s, t = ks[i], ks[j]
            p = P[0] * (1 - s) * (1 - t) + P[1] * s * (1 - t) + P[2] * s * t + P[3] * (1 - s) * t
            edge = min(s, 1 - s, t, 1 - t) == 0
            h = hang(s, ms) * hang(t, mt)
            G[i, j] = (*p, z - sag * h + 0.02 * math.sin(9 * s + 4 * t) * (h if tops else not edge) - (0.12 + 0.012 * math.sin(14 * (s + t)) if edge else 0))
    top, bot = G.reshape(-1, 3), G.reshape(-1, 3) - [0, 0, 0.008]
    k = (n + 1) ** 2
    F = []
    for i in range(n):
        for j in range(n):
            q = (i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1)
            F += [q, tuple(x + k for x in q[::-1])]
    rim = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(n - i, n) for i in range(n)] + [(0, n - j) for j in range(n)]
    rim = [i * (n + 1) + j for i, j in rim]
    F += [(b, a, a + k, b + k) for a, b in zip(rim, rim[1:] + rim[:1])]
    m.add(np.concatenate([top, bot]), F, "sackcloth" if sum(rgb) < 0.8 else "linen_undyed", rgb, True)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):                          # light rails under the edge
        if tops:
            pa, pb = min(tops, key=lambda q: math.dist(q, P[a])), min(tops, key=lambda q: math.dist(q, P[b]))
            if math.dist(pa, pb) > 0.4:
                bar(m, [(*pa, z - 0.034), (*pb, z - 0.034)], 0.022, rng, WOOD, "wood", 7, 0.002)


def mud_roof(m, room, over, z, rng, d=0.17, crown=0.05, gap=0.75):
    """A flat roof as on the houses: logs, reeds, packed mud. room: the outline
    the logs rest on; over: the outline of the mud; z: the wall tops. Returns
    the height of its surface."""
    room, over = orient(polys(room)[0]), orient(polys(over)[0])
    beams(m, room, z + d * 0.55, rng, gap, d)
    u, v, L, W = _axes(room)
    reeds(m, room, z + d * 0.55 + 0.028, rng, along=u, gap=0.055, r=0.015)
    b, t = z + d * 0.55 + 0.02, z + d * 0.55 + 0.17
    prism(m, over, b, t, "mud_roof", ease=0.05, wob=0.02, rng=rng, step=0.2, smooth=True)
    prism(m, over.buffer(-0.06), z, b + 0.02, "mud_joint", bottom=False) if over.area < room.area * 1.02 else None
    return t


def mud_wall(m, poly, z0, z1, rng, mat="mud_wall"):
    """A thick mud parapet with a rounded top."""
    poly = poly.buffer(-0.1).buffer(0.2, quad_segs=4).buffer(-0.1, quad_segs=4)     # no sharp corners in mud
    prism(m, poly, z0, z1, mat, ease=0.09, wob=0.014, rng=rng, step=0.13, smooth=True)


# --------------------------------------------------------- branches, heaps

def thorn(m, line, widths, z0, z1, rng, density=330, rgb=(0.23, 0.17, 0.1)):
    """Cut thorn branches heaped along a line."""
    L = LineString(line)
    T = L.length
    acc = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(line, line[1:])])])
    H = z1 - z0
    for _ in range(int(T * density * max(0.3, H))):
        s = rng.uniform(0, T)
        w = float(np.interp(s, acc, widths)) if len(widths) == len(line) else widths[0]
        p, q = np.array(L.interpolate(s).coords[0]), np.array(L.interpolate(min(T, s + 0.1)).coords[0])
        u = (q - p) / max(np.linalg.norm(q - p), 1e-6)
        n = np.array([-u[1], u[0]])
        f = rng.random()
        z = z0 + H * f ** 1.2 * 0.92
        off = rng.uniform(-0.5, 0.5) * w * (1 - 0.55 * f)
        a = np.array([*(p + n * off), z])
        d = np.array([*(u * rng.gauss(0, 1) + n * rng.gauss(0, 0.55)), rng.gauss(0, 0.45)])
        d /= np.linalg.norm(d)
        l = rng.uniform(0.12, 0.34)
        b = a + d * l
        b[2] = max(b[2], z0)
        mid = (a + b) / 2 + np.array([rng.uniform(-0.04, 0.04) for _ in range(3)])
        r = rng.uniform(0.0035, 0.009)
        c = _shade(rgb, 0.4, rng)
        bar(m, [a, mid, b], [r, r * 0.8, r * 0.3], rng, c, "stick", 4)
        for k in (0.35, 0.7):                                              # spines
            o = a + (b - a) * k + (mid - (a + b) / 2) * 0.8
            e = o + np.array([rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)]) * 0.028
            bar(m, [o, e], [0.0026, 0.0005], rng, c, "stick", 3)


def woven(m, line, h, rng, gap=0.3, rgb=(0.27, 0.2, 0.12)):
    """A hut side: stakes with branches woven through them."""
    L = LineString(line)
    n = max(2, round(L.length / gap))
    P = [np.array(L.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
    for p in P:
        bar(m, [(*p, -0.12), (*(p + [rng.uniform(-0.02, 0.02)] * 2), h + rng.uniform(0.02, 0.14))], [0.021, 0.014], rng, rgb, "stick", 6, 0.01)
    z, k = 0.04, 0
    while z < h:
        Q = []
        for i, p in enumerate(P):
            q = P[min(i + 1, n)] - P[max(i - 1, 0)]
            q = np.array([-q[1], q[0]]) / max(np.linalg.norm(q), 1e-6)
            Q.append((*(p + q * 0.026 * (1 if (i + k) % 2 else -1)), z + rng.uniform(-0.012, 0.012)))
        bar(m, Q, rng.uniform(0.008, 0.015), rng, _shade(rgb, 0.3, rng), "stick", 5)
        z += rng.uniform(0.024, 0.04)
        k += 1


def heap(m, at, r, h, mat, rgb, rng, bits=0, bit=(0.05, 0.16), squash=(1, 1), bit_mat=None, z=0.0):
    """A low mound of loose stuff, with `bits` stalks or crumbs on it."""
    n, seg = 9, 40
    prof = [(r * (1 - i / n), h * (1 - (1 - i / n) ** 1.7)) for i in range(n)] + [(0.0, h)]
    prof[0] = (r, -0.02)
    turned(m, prof, (*at, z), seg, mat, rgb, rng, 0.12, squash)
    for _ in range(bits):
        a, q = rng.uniform(0, 6.3), math.sqrt(rng.random()) * 1.05
        p = np.array([at[0] + math.cos(a) * r * q * squash[0], at[1] + math.sin(a) * r * q * squash[1], z + h * max(0, 1 - q ** 1.7) + 0.012])
        l, b = rng.uniform(*bit), rng.uniform(0, 6.3)
        d = np.array([math.cos(b), math.sin(b), rng.uniform(-0.15, 0.4)]) * l
        w = p + d
        w[2] = max(w[2], z + 0.004)
        bar(m, [p, w], rng.uniform(0.0025, 0.005), rng, _shade(rgb, 0.3, rng), bit_mat or mat, 3)


# ------------------------------------------------------- fire: ovens, kilns

def oven(m, at, r, h, rng, mouth=-90, top=True):
    """A clay bread oven: a thick beehive open at the top, with a stoking
    hole low in front, and soot about both."""
    w = 0.07
    k = 0.38                                                               # mouth of the top, share of r
    out = [(r * 1.0, 0.0), (r * 1.02, h * 0.18), (r * 0.97, h * 0.42), (r * 0.84, h * 0.66), (r * 0.66, h * 0.86), (r * k + 0.05, h * 0.97), (r * k + 0.02, h)]
    inn = [(max(0.05, x - w), z) for x, z in out][::-1]
    inn[0] = (r * k, h - 0.02)
    turned(m, out + inn[:-1] + [(r - w, 0.05), (0.0, 0.05)], at, 40, "clay_oven", (0.5,) * 3, rng, 0.025)
    a = math.radians(mouth)
    f = frame((*at, at[2] if len(at) > 2 else 0.0), mouth - 90)
    # The stoking hole: a dark arch with a clay lip.
    arch = [(-0.13, 0), (-0.13, 0.15), (-0.09, 0.235), (0, 0.27), (0.09, 0.235), (0.13, 0.15), (0.13, 0)]
    y = r * 1.03
    P = [f(x, y + 0.012, z + 0.0) for x, z in arch]
    Q = [f(x, y - 0.16, z) for x, z in arch]
    m.add(P + Q, [tuple(range(7))[::-1]], "ash", (0.03,) * 3)
    bar(m, [f(x, y + 0.012, z) for x, z in arch], 0.032, rng, (0.5,) * 3, "clay_oven", 8)
    turned(m, [(r * k - 0.005, h * 0.45), (0.0, h * 0.45)], at, 20, "ash", (0.05,) * 3, rng)


def kiln(m, mason, at, r, h, side, rng):
    """An updraft kiln: a stone-lined fire pit and clay-daubed chamber with
    an open top, and a stoke hole on one side under a stone lintel."""
    seg = 44
    z = [0, 0.2, 0.42, 0.6, 0.76, 0.9, 1.0]
    k = [1.0, 1.0, 0.97, 0.91, 0.8, 0.66, 0.5]
    out = [(r * a, h * b) for a, b in zip(k, z)]
    inn = [(max(0.06, x - 0.15), zz) for x, zz in out[::-1]]
    turned(m, out + [(r * 0.45, h + 0.01)] + inn[:-1] + [(r * 0.5, h * 0.35), (0, h * 0.35)], at, seg, "clay_oven", (0.5,) * 3, rng, 0.03)
    f = frame(at, side - 90)
    d = r * 1.62                                                           # how far the stoke passage reaches out
    w, t = max(0.2, r * 0.28), 0.24 if r > 0.6 else 0.14
    hh = 0.55 if r > 0.6 else 0.36
    P = lambda x0, x1, y0, y1: Polygon([f(x0, y0)[:2], f(x1, y0)[:2], f(x1, y1)[:2], f(x0, y1)[:2]])
    mason.lay(m, [(P(-w - t, -w, r * 0.8, d), 0, hh), (P(w, w + t, r * 0.8, d), 0, hh), (P(-w - t, w + t, r * 0.8, d - 0.05), hh, hh + 0.16)], style="field")
    m.add([f(-w, r * 0.86, 0.01), f(w, r * 0.86, 0.01), f(w, r * 0.86, hh), f(-w, r * 0.86, hh)], [(0, 1, 2, 3), (3, 2, 1, 0)], "ash", (0.02,) * 3)
    prism(m, P(-w, w, r * 0.8, d + 0.35), -0.02, 0.02, "ash", (0.1,) * 3)
    for i in range(7 if r > 0.6 else 3):
        y = rng.uniform(d - 0.15, d + 0.2)
        bar(m, [f(rng.uniform(-w, w) * 0.7, y - 0.4, 0.05), f(rng.uniform(-w, w) * 0.7, y + 0.25, 0.05 + 0.03 * i)], 0.018, rng, WOOD, "bark", 6)


def fire(m, mason, at, r, rng, lit=False):
    """An open hearth: a ring of stones round ash and burnt sticks."""
    n = max(7, int(2 * math.pi * r / 0.24))
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.08, 0.08)
        d = np.array([math.cos(a), math.sin(a)])
        s = rng.uniform(0.17, 0.25)
        mason.stone(m, (at[0] + d[0] * r, at[1] + d[1] * r, 0.07), d, (s, s * 0.75, rng.uniform(0.16, 0.24)), "basalt_worn", 14, pool=mason.boulders)
    turned(m, [(r * 0.95, 0.0), (r * 0.6, 0.05), (0.0, 0.07)], at, 24, "ash", (0.5,) * 3, rng, 0.08)
    for i in range(8):
        a = rng.uniform(0, 6.3)
        d = np.array([math.cos(a), math.sin(a)])
        bar(m, [(at[0] + d[0] * r * 0.75, at[1] + d[1] * r * 0.75, 0.05), (at[0] - d[0] * r * 0.15, at[1] - d[1] * r * 0.15, 0.13 + rng.uniform(0, 0.05))], [0.02, 0.013], rng, (0.05, 0.04, 0.035), "bark", 6)


# -------------------------------------------------------- olive press, wheel

def drum(m, at, r, z0, z1, rng, mat="basalt_worn", hollow=None, lip=0.16, seg=48, lump=0.012, ease=0.03):
    """A round worked stone; hollow: depth of a basin in its top."""
    e = ease
    prof = [(0.0, z0), (r, z0), (r, z1 - e), (r - e * 0.4, z1 - e * 0.3), (r - e, z1)]
    prof += [(r - lip, z1), (r - lip - 0.03, z1 - hollow), (0.0, z1 - hollow)] if hollow else [(0.0, z1)]
    turned(m, prof, at, seg, mat, (0.5,) * 3, rng, lump)


def crusher(m, mason, at, r, rng, turn=25):
    """The crushing basin: a round stone basin on a footing, an upright
    wheel of stone rolling in it on a pole that a donkey or a man walks round."""
    f = frame(at, turn)
    drum(m, at, r, 0.0, 0.64, rng, hollow=0.12, lip=0.15)
    turned(m, [(0.16, 0.5), (0.15, 0.66), (0.0, 0.67)], at, 20, "basalt_worn", (0.5,) * 3, rng)
    R, x = 0.41, 0.42 if r > 0.87 else 0.4
    c = f(x, 0, 0.53 + R)
    V, F = lathe([(0.0, -0.16), (R - 0.03, -0.16), (R, -0.12), (R, 0.12), (R - 0.03, 0.16), (0.0, 0.16)], 40)
    V = np.array(V)
    ax = f(1, 0) - f(0, 0)
    s = np.cross([0, 0, 1.0], ax)
    m.add(c + V[:, 2:3] * ax + V[:, 0:1] * s + V[:, 1:2] * np.array([0, 0, 1.0]), F, "basalt_worn", (0.55,) * 3, True)
    bar(m, [f(0, 0, 0.5), f(0, 0, 1.5)], 0.055, rng, WOOD, "timber", 10)
    bar(m, [f(-0.15, 0, 0.53 + R), f(1.72, 0, 0.53 + R + 0.05)], [0.045, 0.036], rng, WOOD, "wood", 9)
    heap(m, f(-0.2, 0.32)[:2], 0.24, 0.07, "produce", (0.09, 0.07, 0.06), rng, z=0.52)


def beam_press(m, mason, at, L, turn, rng, floor=0.0):
    """The lever press: a long beam with its butt in a wall niche lies over a
    stack of crushed-olive baskets on a round press bed; stone weights hang
    from its far end; the oil runs to a vat in the floor."""
    f = frame(at, turn)
    bed = f(1.1, 0)
    drum(m, bed, 0.5, 0, 0.36, rng, hollow=0.025, lip=0.06)
    spout = [f(1.1, -0.42, 0.33), f(1.1, -0.62, 0.31)]
    plank(m, *spout, 0.13, 0.05, rng, (0.5,) * 3, "basalt_worn")
    z = 0.35
    for i in range(7):                                                     # frails: flat round baskets of pulp
        h = 0.082
        turned(m, [(0.0, z), (0.31, z), (0.335, z + h * 0.5), (0.31, z + h), (0.0, z + h)], (bed[0] + rng.uniform(-0.012, 0.012), bed[1] + rng.uniform(-0.012, 0.012)), 28, "palm_rope", (0.5,) * 3, rng, 0.02)
        z += h - 0.004
    prism(m, Point(*bed[:2]).buffer(0.3), z, z + 0.08, "timber", ease=0.015)
    z += 0.08
    r = 0.15
    a, b = f(-0.38, 0, z + r + 0.04), f(L - 0.25, 0, z + r - 0.06)
    P = [a + (b - a) * t + np.array([0, 0, 0.05 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, 9)]
    P = [p - np.array([0, 0, max(0, 0)]) for p in P]
    bar(m, P, [r * 1.08, r, r * 0.86], rng, WOOD, "timber", 12)
    zz = lambda x: float(np.interp(x, [-0.38, L - 0.25], [a[2], b[2]]))
    for x in (L - 1.5, L - 0.95, L - 0.45):
        c = f(x, 0)
        hgt = rng.uniform(0.52, 0.6)
        V = [(0.0, 0.0), (0.21, 0.0), (0.235, 0.05), (0.21, hgt * 0.75), (0.15, hgt - 0.03), (0.12, hgt), (0.0, hgt)]
        turned(m, V, (c[0], c[1], 0.03), 14, "basalt_worn", (0.5 * rng.uniform(0.85, 1.15),) * 3, rng, 0.05, (0.95, 1.05))
        top = zz(x)
        for s in (-1, 1):
            bar(m, [f(x, 0.05 * s, 0.03 + hgt - 0.05), f(x + 0.01, 0.15 * s, top - 0.02), f(x, 0.0, top + 0.17)], 0.011, rng, (0.42, 0.31, 0.17), "palm_rope", 6)
    v = f(1.1, -0.78)
    turned(m, [(0.33, 0.0), (0.33, 0.07), (0.29, 0.09), (0.26, 0.06), (0.26, 0.02)], v, 28, "basalt_worn", (0.5,) * 3, rng, 0.03)
    turned(m, [(0.27, 0.035), (0.0, 0.035)], v, 24, "oil", (0.16, 0.13, 0.03), rng)


def wheel(m, mason, at, rng):
    """A potter's kick wheel with a lump of clay on it, and the potter's seat."""
    x, y = at
    drum(m, at, 0.42, 0.1, 0.2, rng, lip=0.05, seg=32)
    turned(m, [(0.13, 0.0), (0.12, 0.1), (0.0, 0.1)], at, 14, "basalt", (0.5,) * 3, rng)
    bar(m, [(x, y, 0.15), (x, y, 0.72)], 0.045, rng, WOOD, "wood", 10)
    turned(m, [(0.0, 0.7), (0.2, 0.7), (0.205, 0.73), (0.195, 0.75), (0.0, 0.75)], at, 28, "wood", WOOD, rng)
    turned(m, [(0.09, 0.75), (0.105, 0.79), (0.1, 0.87), (0.075, 0.92), (0.068, 0.92), (0.085, 0.86), (0.07, 0.78), (0.0, 0.77)], at, 24, "clay_wet", (0.5,) * 3, rng, 0.01)


# ------------------------------------------------------------------- boats

def hull_shape(L, W):
    """The lines of a boat: half width along it, keel, sheer, and points on its skin."""
    B, D = W / 2, 1.18
    full = lambda s: max(0.02, (1 - abs(s) ** 2.5) ** 0.62) * (0.96 if s < 0 else 1.0)
    keel = lambda s: 0.24 * abs(s) ** 3 + (0.35 * max(0, abs(s) - 0.9) * 10 * 0.35)
    sheer = lambda s: D + 0.3 * s * s

    def skin(s, k, off=0.0):
        """Station s (-1..1), k (0 keel .. 1 gunwale) on the starboard side."""
        w = B * full(s)
        y = w * math.sin(math.pi / 2 * min(1, k ** 0.72))
        zz = keel(s) + (sheer(s) - keel(s)) * k ** 1.45
        return np.array([s * L / 2, max(0.0, y - off * (0.3 + 0.7 * k)), zz + off * (1 - k)])

    return full, keel, sheer, skin


def hull(m, at, turn, z, L, W, rng, state="whole", rgb=(0.36, 0.27, 0.18)):
    """A Galilee boat (8 x 2.3 m; the one dug up in 1986 was about that) on
    its props. whole: with a few new planks; frames: planked only to the turn
    of the bilge, ribs standing; stripped: gaps where planks were taken."""
    f = frame((*at, z), turn)
    B, D = W / 2, 1.18
    ns = 33
    full, keel, sheer, skin = hull_shape(L, W)
    strakes = 10
    top = strakes if state != "frames" else 4
    for side in (-1, 1):
        g = lambda p: f(p[0], p[1] * side, p[2])
        for i in range(top):
            k0, k1 = i / strakes, (i + 1) / strakes - 0.006
            cuts = sorted([-1, 1] + [rng.uniform(-0.6, 0.6) for _ in range(2)])
            for a, b in zip(cuts, cuts[1:]):
                if b - a < 0.05:
                    continue
                if state == "stripped" and (i > 6 and rng.random() < 0.75 or rng.random() < 0.13 and i > 1):
                    continue
                new = state == "frames" or (state == "whole" and rng.random() < 0.13)
                c = _shade(NEWWOOD if new else rgb, 0.16, rng)
                S = np.linspace(a + 0.0012, b - 0.0012, max(3, int((b - a) * ns / 2) + 1))
                V, F, n = [], [], len(S)
                for s in S:
                    V += [g(skin(s, k0)), g(skin(s, k1)), g(skin(s, min(1.0, k1 + 0.014), 0.035)), g(skin(s, k0, 0.035))]
                for q in range(n - 1):
                    F += [(4 * q + j, 4 * q + (j + 1) % 4, 4 * q + 4 + (j + 1) % 4, 4 * q + 4 + j) for j in range(4)]
                F += [(3, 2, 1, 0), tuple(4 * (n - 1) + j for j in range(4))]
                if side < 0:
                    F = [q[::-1] for q in F]
                m.add(V, [q[::-1] for q in F], "wood", c)
        for s in np.linspace(-0.88, 0.88, 17):                             # ribs, from natural crooks
            K = np.linspace(0.02, 1.0 if state != "stripped" else rng.uniform(0.75, 1.0), 9)
            bar(m, [g(skin(s, k, 0.065)) for k in K], 0.033, rng, NEWWOOD if state == "frames" else rgb, "wood", 6)
        if state != "frames":
            S = np.linspace(-0.985, 0.985, 27)                             # gunwale
            if state == "whole":
                bar(m, [g(skin(s, 1.0) + [0, 0.012, 0.01]) for s in S], 0.036, rng, rgb, "wood", 7)
    S = np.linspace(-1, 1, 25)
    bar(m, [f(s * L / 2, 0, keel(s) - 0.035) for s in S], 0.06, rng, rgb, "timber", 7)
    for s in (-1, 1):
        bar(m, [f(s * L / 2 * 0.995, 0, keel(1) - 0.05), f(s * (L / 2 + 0.05), 0, sheer(1) * 0.75), f(s * (L / 2 + 0.03), 0, sheer(1) + 0.16)], [0.06, 0.055, 0.045], rng, rgb, "timber", 7)
    if state == "whole":
        for s in (-0.42, 0.0, 0.42):
            w = B * full(s) - 0.05
            plank(m, f(s * L / 2, -w, D - 0.16), f(s * L / 2, w, D - 0.16), 0.24, 0.045, rng, rgb)
        for s0, s1 in ((-0.95, -0.68), (0.72, 0.95)):
            for k in range(5):
                s = s0 + (s1 - s0) * (k + 0.5) / 5
                w = B * full(s) - 0.05
                plank(m, f(s * L / 2, -w, sheer(s) - 0.1), f(s * L / 2, w, sheer(s) - 0.1), (s1 - s0) * L / 10 - 0.01, 0.03, rng, rgb)
    base = z                                                               # blocks under the keel, props at the sides
    for x in (-2.3, 0.0, 2.3):
        s = x / (L / 2)
        plank(m, f(x, -0.35, (keel(s) - 0.1 - base) / 2 - 0.0), f(x, 0.35, (keel(s) - 0.1 - base) / 2), 0.26, base + keel(s) - 0.1, rng, GREYWOOD, "timber")
        for sy in (-1, 1):
            p = skin(s, 0.62)
            bar(m, [f(x, sy * (W / 2 + 0.12), -base - 0.05), f(x, sy * (p[1] + 0.05), p[2])], 0.05, rng, GREYWOOD, "wood", 8)


# --------------------------------------------------------------- furniture

def table(m, at, w, d, h, turn, rng, rgb=WOOD, boards=None, trestle=False):
    """A plank table on four legs or two trestles."""
    f = frame(at, turn)
    n = boards or max(2, round(d / 0.24))
    for i in range(n):
        y = -d / 2 + d * (i + 0.5) / n
        plank(m, f(-w / 2 + rng.uniform(-0.01, 0.01), y, h - 0.02), f(w / 2 + rng.uniform(-0.01, 0.01), y, h - 0.02), d / n - 0.008, 0.04, rng, rgb)
    x = w / 2 - min(0.18, w * 0.15)
    for sx in (-1, 1):
        plank(m, f(sx * x, -d / 2 + 0.04, h - 0.07), f(sx * x, d / 2 - 0.04, h - 0.07), 0.07, 0.06, rng, rgb)
        for sy in (-1, 1):
            y = sy * (d / 2 - 0.08)
            bar(m, [f(sx * x + (0.08 * sx if trestle else 0), y + (sy * 0.05 if trestle else 0), 0), f(sx * x, y, h - 0.05)], 0.028, rng, rgb, "wood", 7)
        if h > 0.6:
            bar(m, [f(sx * x, -d / 2 + 0.09, h * 0.3), f(sx * x, d / 2 - 0.09, h * 0.3)], 0.018, rng, rgb, "wood", 6)


def shelves(m, at, w, d, h, turn, rng, levels=4, z0=0.0, rgb=WOOD):
    """An open rack. Returns the heights of its shelves and its frame."""
    f = frame((*at, z0), turn)
    for sx in (-1, 1):
        for sy in (-1, 1):
            plank(m, f(sx * (w / 2 - 0.03), sy * (d / 2 - 0.03), 0), f(sx * (w / 2 - 0.03), sy * (d / 2 - 0.03), h), 0.05, 0.05, rng, rgb)
    zs = [0.12 + (h - 0.2) * i / (levels - 1) for i in range(levels)]
    for z in zs:
        n = max(1, round(d / 0.22))
        for i in range(n):
            y = -d / 2 + d * (i + 0.5) / n
            plank(m, f(-w / 2, y, z), f(w / 2, y, z), d / n - 0.008, 0.026, rng, rgb)
    return [z + 0.013 for z in zs], f


def ladder(m, a, b, w, across, rng):
    """A pole ladder leaning from a to b; across: the direction of its rungs."""
    a, b, u = np.asarray(a, float), np.asarray(b, float), np.array([*across, 0.0])
    for s in (-1, 1):
        bar(m, [a + u * s * w / 2, b + u * s * w / 2 * 0.9], [0.036, 0.028], rng, WOOD, "wood", 8, 0.008)
    n = int(np.linalg.norm(b - a) / 0.3)
    for i in range(1, n + 1):
        p = a + (b - a) * i / (n + 0.6)
        bar(m, [p - u * (w / 2 + 0.05), p + u * (w / 2 + 0.05)], 0.017, rng, WOOD, "wood", 7)


def lattice_door(m, a, b, h, rng, z=0.02, rgb=WOOD, thick=0.045):
    """A plank door between two points, with battens and a ring to pull."""
    a, b = np.array([*a, 0.0]), np.array([*b, 0.0])
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    n = np.array([-u[1], u[0], 0])
    k = max(3, round(L / 0.2))
    for i in range(k):
        p = a + u * L * (i + 0.5) / k
        plank(m, p + [0, 0, z], p + [0, 0, h], L / k - 0.005, thick, rng, rgb, up=n)
    for zz in (0.22, 0.52, 0.82):
        for s in (-1,):
            q = n * s * (thick / 2 + 0.018)
            plank(m, a + u * 0.04 + q + [0, 0, h * zz], b - u * 0.04 + q + [0, 0, h * zz], 0.1, 0.035, rng, rgb, up=n)


def hide_frame(m, a, b, h, rng):
    """A hide laced into a frame of poles to stretch and dry."""
    a, b = np.array([*a, 0.0]), np.array([*b, 0.0])
    u = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    n = np.array([-u[1], u[0], 0])
    for p in (a, b):
        bar(m, [p - [0, 0, 0.2], p + [0, 0, h]], 0.05, rng, WOOD, "wood", 8, 0.008)
    for z in (0.25, h - 0.12):
        bar(m, [a - u * 0.12 + n * 0.05 + [0, 0, z], b + u * 0.12 + n * 0.05 + [0, 0, z]], 0.035, rng, WOOD, "wood", 8, 0.008)
    c, H = a + u * L / 2 + [0, 0, (0.25 + h - 0.12) / 2], (h - 0.37)
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    k = 44
    ring = []
    for i in range(k):
        t = 2 * math.pi * i / k
        r = 0.8 + 0.13 * math.cos(4 * t + math.pi) + 0.035 * math.sin(3 * t + ph[0]) + 0.02 * math.sin(9 * t + ph[1])
        ring.append((math.copysign(abs(math.cos(t)) ** 0.75, math.cos(t)) * r * L * 0.45, math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t)) * r * H * 0.5))
    V = [c + u * x * s + [0, 0, z * s] + n * (0.012 * math.sin(3 * x + 4 * z)) for s in (1.0, 0.6, 0.25) for x, z in ring] + [c]
    F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(2) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, 3 * k) for i in range(k)]
    rgb = _shade(rng.choice(((0.42, 0.3, 0.2), (0.3, 0.19, 0.12), (0.5, 0.4, 0.29))), 0.1, rng)
    V = np.array(V)
    m.add(V + n * 0.004, F, "leather", rgb, True)
    m.add(V - n * 0.004, [q[::-1] for q in F], "leather", tuple(x * 1.15 for x in rgb), True)
    for i in range(0, k, 3):
        x, z = ring[i]
        p = c + u * x + [0, 0, z]
        e = [c + u * math.copysign(L / 2, x) + [0, 0, z * 1.05], c + u * x * 1.05 + [0, 0, math.copysign(H / 2, z)]]
        q = min(e, key=lambda w: np.linalg.norm(w - p))
        bar(m, [p, q], 0.004, rng, (0.4, 0.3, 0.18), "twine", 4)


def bed(m, at, w, l, turn, rng, h=0.4, cover=CLOTHS[1]):
    """A soldier's cot: a frame strung with cord, a straw mattress, a blanket."""
    f = frame(at, turn)
    for sx in (-1, 1):
        plank(m, f(sx * (w / 2 - 0.03), -l / 2, h - 0.09), f(sx * (w / 2 - 0.03), l / 2, h - 0.09), 0.09, 0.05, rng, up=f(1, 0) - f(0, 0))
        for sy in (-1, 1):
            plank(m, f(sx * (w / 2 - 0.03), sy * (l / 2 - 0.04), 0), f(sx * (w / 2 - 0.03), sy * (l / 2 - 0.04), h + (0.12 if sy > 0 else 0)), 0.07, 0.07, rng)
    for sy in (-1, 1):
        plank(m, f(-w / 2, sy * (l / 2 - 0.04), h - 0.09), f(w / 2, sy * (l / 2 - 0.04), h - 0.09), 0.09, 0.05, rng, up=f(0, 1) - f(0, 0))
    soft(m, f, w - 0.08, l - 0.1, h - 0.08, 0.13, "sacking", (0.5, 0.42, 0.29), rng)
    soft(m, lambda x, y, z=0: f(x, y - l * 0.14, z), w - 0.02, l * 0.66, h + 0.03, 0.035, "wool_home", cover, rng)


def soft(m, f, w, l, z, t, mat, rgb, rng):
    """A mattress, folded cloth or bedding: a cushion shape."""
    n, k = 9, 13
    G = []
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    for j in range(k):
        for i in range(n):
            a, b = 2 * i / (n - 1) - 1, 2 * j / (k - 1) - 1
            e = (1 - abs(a) ** 8) * (1 - abs(b) ** 10)
            G.append((a * w / 2 * (1 - 0.02 * abs(b)), b * l / 2, z + t * (0.25 + 0.75 * e ** 0.5) + 0.007 * math.sin(4 * a + ph[0] + 5 * b) * e))
    T = [f(*p) for p in G]
    B = [f(p[0], p[1], z) for p in G]
    N = n * k
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    rim = [i for i in range(n)] + [j * n + n - 1 for j in range(1, k)] + [(k - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(k - 2, 0, -1)]
    m.add(T + B, F + [(b, a, a + N, b + N) for a, b in zip(rim, rim[1:] + rim[:1])] + [tuple(x + N for x in q[::-1]) for q in F], mat, rgb, True)


def spear(m, a, b, rng):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    bar(m, [a, b], [0.014, 0.012], rng, WOOD, "wood", 7)
    bar(m, [b, b + d * 0.09, b + d * 0.17, b + d * 0.34], [0.013, 0.012, 0.022, 0.001], rng, (0.5,) * 3, "iron", 6)


def shield(m, c, face, tilt, rng, rgb=(0.33, 0.06, 0.04), w=0.62, h=1.02):
    """A long curved shield leaning back; c: its foot, face: the way it looks."""
    face = np.array([*face, 0.0]) / np.linalg.norm(face)
    s = np.array([-face[1], face[0], 0])
    up = np.array([0, 0, 1.0]) * math.cos(tilt) - face * math.sin(tilt)
    n, k = 11, 9
    P = lambda i, j, o: np.asarray(c, float) + s * w / 2 * (2 * i / (n - 1) - 1) + up * h * j / (k - 1) + face * (o + 0.13 * (1 - (2 * i / (n - 1) - 1) ** 2))
    V = [P(i, j, o) for o in (0.0, -0.014) for j in range(k) for i in range(n)]
    N = n * k
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(k - 1) for i in range(n - 1)]
    m.add(V, F + [tuple(x + N for x in q[::-1]) for q in F], "leather", rgb, True)
    E = [P(i, 0, -0.007) for i in range(n)] + [P(n - 1, j, -0.007) for j in range(1, k)] + [P(i, k - 1, -0.007) for i in range(n - 2, -1, -1)] + [P(0, j, -0.007) for j in range(k - 2, -1, -1)]
    bar(m, E, 0.012, rng, (0.5,) * 3, "bronze", 6)
    q = np.asarray(c, float) + up * h / 2 + face * 0.13
    V, F = lathe([(0.1, 0.0), (0.075, 0.045), (0.0, 0.065)], 16)
    V = np.array(V)
    m.add(q + V[:, :1] * s + V[:, 1:2] * up + V[:, 2:] * np.cross(s, up) * (1 if np.cross(s, up) @ face > 0 else -1), F, "bronze", (0.5,) * 3, True)
