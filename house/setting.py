"""Stage 8: the setting round the house, kept simple (spec "Nearby setting"):
unpaved lanes on the north and west and up to the street entrance, the
shore of the lake to the east and south with rough basalt along the water,
one small stacked-stone jetty, a boat drawn up on the shore (after the
1st-century Galilee boat), a fish seller's linen awning, the lake itself
and the hills round it. Sizes and positions in params.json -> setting.

Heights: house ground is z = 0. The lake surface is setting.water.level.
"""

import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from .roofs import _Mesh, _inside, _shade
from .walls import _StoneMesh, _make_prototypes

GREY = (0.5, 0.5, 0.5)


# ------------------------------------------------------------ shoreline

class Shore:
    """The water's edge as a polyline, land on its left (walking along it).
    d(p) is the signed distance from the edge: + on land, - in the lake."""

    def __init__(self, pts):
        self.P = np.asarray(pts, float)

    def d(self, Q):
        Q = np.atleast_2d(Q)
        best = np.full(len(Q), np.inf)
        sign = np.ones(len(Q))
        for a, b in zip(self.P[:-1], self.P[1:]):
            e = b - a
            t = np.clip(((Q - a) @ e) / (e @ e), 0, 1)
            foot = a + t[:, None] * e
            dist = np.linalg.norm(Q - foot, axis=1)
            side = np.sign(e[0] * (Q[:, 1] - a[1]) - e[1] * (Q[:, 0] - a[0]))   # + left (land)
            closer = dist < best
            best = np.where(closer, dist, best)
            sign = np.where(closer, np.where(side == 0, 1, side), sign)
        return best * sign

    def point(self, s):
        """The point s metres along the edge, and the unit direction there."""
        seg = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        s = float(np.clip(s, 0, cum[-1] - 1e-6))
        i = int(np.searchsorted(cum, s, side="right") - 1)
        e = (self.P[i + 1] - self.P[i]) / seg[i]
        return self.P[i] + e * (s - cum[i]), e

    @property
    def length(self):
        return float(np.sum(np.linalg.norm(np.diff(self.P, axis=0), axis=1)))


def _wave2(rng, n, lo, hi):
    """A smooth 2D field in [-1, 1]: a few random plane waves."""
    waves = []
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        k = 2 * math.pi / rng.uniform(lo, hi)
        waves.append((k * math.cos(a), k * math.sin(a), rng.uniform(0, 2 * math.pi)))

    def f(X, Y):
        return sum(np.sin(kx * X + ky * Y + ph) for kx, ky, ph in waves) / n
    return f


class Terrain:
    """Ground height everywhere: flat at the house, gently rolling away
    from it, a beach falling to the water, and the lake bed under it."""

    def __init__(self, cfg, shore, rng):
        self.c, self.shore = cfg, shore
        self.roll = _wave2(rng, 5, 12.0, 40.0)
        (x0, y0), (x1, y1) = cfg["house_box"]
        self.box = (x0, y0, x1, y1)

    def z(self, X, Y):
        c = self.c
        X, Y = np.asarray(X, float), np.asarray(Y, float)
        x0, y0, x1, y1 = self.box
        # Distance outside the house block's box: no rolling near the house.
        dx = np.maximum(np.maximum(x0 - X, X - x1), 0)
        dy = np.maximum(np.maximum(y0 - Y, Y - y1), 0)
        away = np.clip((np.hypot(dx, dy) - c["flat_margin"]) / c["roll_ramp"], 0, 1)
        for (a0, b0), (a1, b1), margin in c.get("flat_boxes", ()):    # other houses' plots
            dx, dy = np.maximum(np.maximum(a0 - X, X - a1), 0), np.maximum(np.maximum(b0 - Y, Y - b1), 0)
            away = np.minimum(away, np.clip((np.hypot(dx, dy) - margin) / c["roll_ramp"], 0, 1))
        # ...and none at the edge of the local area, where the flat far land joins.
        (ax0, ax1), (ay0, ay1) = c["area"]["x"], c["area"]["y"]
        edge = np.minimum(np.minimum(X - ax0, ax1 - X), np.minimum(Y - ay0, ay1 - Y))
        away = away * np.clip(edge / c["edge_fade"], 0, 1)
        land = c["roll"] * self.roll(X, Y) * away - c["below"]
        d = self.shore.d(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape)
        wl = c["water_level"]
        # Beach: from the land height down to the water's edge.
        t = np.clip(d / c["beach"], 0, 1)
        t = t * t * (3 - 2 * t)
        zb = wl + c["beach_above"] + (land - wl - c["beach_above"]) * t
        # Under water: the bed shelves down to a floor.
        zw = np.maximum(wl + c["beach_above"] + d * c["bed_slope"], wl - c["bed_depth"])
        return np.where(d >= 0, zb, zw)


# ------------------------------------------------------------ pieces

def _terrain_mesh(cfg, terr, rng):
    """A grid over the local area: 'field' on land, 'lakebed' under the
    water. The staircase where they meet is covered by the shore strip."""
    (x0, x1), (y0, y1) = cfg["area"]["x"], cfg["area"]["y"]
    step = cfg["area"]["step"]
    xs, ys = np.arange(x0, x1 + 1e-6, step), np.arange(y0, y1 + 1e-6, step)
    X, Y = np.meshgrid(xs, ys)
    Z = terr.z(X, Y)
    nx, ny = len(xs), len(ys)
    m = _Mesh()
    idx = np.zeros((ny, nx), int)
    for j in range(ny):
        for i in range(nx):
            idx[j, i] = m.vert((X[j, i], Y[j, i], Z[j, i]), GREY)
    wl = cfg["water_level"]
    d = terr.shore.d(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape)
    for j in range(ny - 1):
        for i in range(nx - 1):
            m.mat = "lakebed" if d[j:j + 2, i:i + 2].mean() < 0 else "field"
            m.face((idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]), smooth=True)
    return m


def _far_land(cfg, shore):
    """Flat land beyond the local terrain, on the land side of the shore
    (the shore line is carried on to far_ends); the local area is a hole."""
    far = cfg["far"]
    edge = [far["ends"][0]] + [list(p) for p in shore.P] + [far["ends"][1]]
    R = far["radius"]
    # Close the land polygon round the north.
    poly = edge + [[edge[-1][0], R], [edge[0][0], R]]
    (x0, x1), (y0, y1) = cfg["area"]["x"], cfg["area"]["y"]
    hole = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]       # meets the terrain's edge exactly
    n, h = len(poly), len(hole)
    edges = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % h) for i in range(h)]
    pts = poly + hole
    E = np.array(edge, float)

    def off_shore(q):                                      # distance to the carried-on shore line
        a, d = E[:-1], np.diff(E, axis=0)
        t = np.clip(((q - a) * d).sum(1) / (d * d).sum(1), 0, 1)
        return np.hypot(*(q - a - d * t[:, None]).T).min()
    rise = lambda q: 0.0
    if "beach" in far:                                     # slopes to the water, as the local ground does
        top, wl = -cfg["below"], cfg["water_level"] + cfg["beach_above"]
        u = np.diff(E, axis=0) / np.linalg.norm(np.diff(E, axis=0), axis=1)[:, None]
        N = np.stack([-u[:, 1], u[:, 0]], 1)
        N = np.vstack([N[:1], (N[:-1] + N[1:]) / (1 + (N[:-1] * N[1:]).sum(1))[:, None], N[-1:]])
        for k in range(1, far["beach"] + 1):
            line = E + N * cfg["beach"] * k / far["beach"]
            edges += [(len(pts) + i, len(pts) + i + 1) for i in range(len(line) - 1)]
            pts = pts + line.tolist()

        def rise(q):
            t = min(1.0, off_shore(q) / cfg["beach"])
            return (wl - top) * (1 - t * t * (3 - 2 * t))
    co, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 1, 1e-6)
    V = np.array([(c.x, c.y) for c in co])
    P, H = np.array(poly, float), np.array(hole, float)
    m = _Mesh()
    m.mat = "field"
    ids = [m.vert((x, y, -cfg["below"] - 0.003 + rise(np.array([x, y]))), GREY) for x, y in V]
    for f in faces:
        c = V[list(f)].mean(axis=0)[None]
        if _inside(P, c)[0] and not _inside(H, c)[0]:
            m.face([ids[i] for i in f], smooth="beach" in far)
    return m


def _shore_strip(cfg, terr, rng):
    """The gravel-and-sand band along the water: a strip following the
    shore line from under the water up the beach, its landward edge
    wavering, lying just above the ground."""
    sc = cfg["shore_strip"]
    sh = terr.shore
    (x0, x1), (y0, y1) = cfg["area"]["x"], cfg["area"]["y"]
    wob = _wave2(rng, 3, 5.0, 20.0)
    m = _Mesh()
    m.mat = "shore"
    rows = []
    for s in np.arange(0, sh.length, sc["step"]):
        p, e = sh.point(s)
        if not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1):
            if rows:
                break
            continue
        n = np.array([-e[1], e[0]])
        out = sc["land"] * (1 + sc["wobble"] * float(wob(np.array(p[0]), np.array(p[1]))))
        row = []
        for a in np.linspace(-sc["water"], out, sc["across"]):
            q = p + n * a
            z = float(terr.z(np.array([q[0]]), np.array([q[1]]))[0]) + sc["lift"] - sc.get("edge_sink", 0.0) * (a == out)
            row.append(m.vert((q[0], q[1], z), GREY))
        rows.append(row)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for i in range(len(r0) - 1):
            m.face((r0[i], r0[i + 1], r1[i + 1], r1[i]), smooth=True)
    return m


def _lanes(cfg, terr, rng):
    """Packed dirt-and-pebble lanes: strips along polylines, edges wavering,
    following the ground a little above it."""
    lc = cfg["lanes"]
    m = _Mesh()
    m.mat = "lane"
    for path in lc["paths"]:
        P = np.asarray(path["points"], float)
        # Resample the path every step metres.
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        S = np.arange(0, cum[-1] + 1e-6, lc["step"])
        C = np.stack([np.interp(S, cum, P[:, 0]), np.interp(S, cum, P[:, 1])], 1)
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        w = path["width"] / 2
        wob = [_wave2(rng, 2, 4.0, 12.0) for _ in range(2)]
        rows = []
        k = lc["across"]
        for c, n in zip(C, N):
            row = []
            for a in np.linspace(-1, 1, k):
                e = w * (1 + lc["wobble"] * (wob[0 if a < 0 else 1](*c) if abs(a) == 1 else 0))
                p = c + n * a * e
                z = float(terr.z(np.array([p[0]]), np.array([p[1]]))[0]) + lc["lift"] - lc["rut"] * (1 - a * a) * 0
                row.append(m.vert((p[0], p[1], z), GREY))
            rows.append(row)
        for r0, r1 in zip(rows[:-1], rows[1:]):
            for i in range(k - 1):
                m.face((r0[i], r0[i + 1], r1[i + 1], r1[i]), smooth=True)
    return m


def _lane_field(cfg, terr, seed):
    """The lanes as one fine height field, for a house whose player walks
    them: worn ruts, a low crown, wavering edges that sink under the
    ground so nothing shows a seam, and junctions that run together."""
    lc, q = cfg["lanes"], cfg["lanes"]["field"]
    rng = random.Random(f"{seed}:lane_field")
    h, (x0, x1), (y0, y1) = q["step"], cfg["area"]["x"], cfg["area"]["y"]
    xs, ys = np.arange(x0, x1 + 1e-6, h), np.arange(y0, y1 + 1e-6, h)
    H = np.full((len(ys), len(xs)), -np.inf)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    for path in lc["paths"]:
        P = np.asarray(path["points"], float)
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        S = np.arange(0, cum[-1], 0.1)
        C = np.stack([np.interp(S, cum, P[:, k]) for k in (0, 1)], 1)
        n = int(q["bend"] / 0.1)                           # corners walked round, not turned on the spot
        pad = np.vstack([C[0] - (C[1] - C[0]) * np.arange(n, 0, -1)[:, None], C, C[-1] + (C[-1] - C[-2]) * np.arange(1, n + 1)[:, None]])
        C = np.stack([np.convolve(pad[:, k], np.ones(2 * n + 1) / (2 * n + 1), "valid") for k in (0, 1)], 1)
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        half, edge = path["width"] / 2, q["edge"]
        reach = half * (1 + lc["wobble"]) + edge
        i0, i1 = np.searchsorted(xs, (C[:, 0].min() - reach, C[:, 0].max() + reach))
        j0, j1 = np.searchsorted(ys, (C[:, 1].min() - reach, C[:, 1].max() + reach))
        X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
        Q = np.stack([X.ravel(), Y.ravel()], 1)
        near, best = np.zeros(len(Q), int), np.full(len(Q), np.inf)
        for k in range(0, len(C), 4):
            d = np.hypot(*(Q - C[k]).T)
            up = d < best
            best[up], near[up] = d[up], k
        for off in (-3, -2, -1, 1, 2, 3):
            k = np.clip(near + off, 0, len(C) - 1)
            d = np.hypot(*(Q - C[k]).T)
            up = d < best
            best[up], near[up] = d[up], k[up]
        D = Q - C[near]
        a = -D[:, 0] * T[near, 1] + D[:, 1] * T[near, 0]
        s = S[near]
        wav = [sum(np.sin(2 * math.pi * s / rng.uniform(lo, hi) + rng.uniform(0, 6)) for _ in range(3)) / 3 for lo, hi in ((3, 9), (3, 9), (4, 12), (1.2, 3))]
        w = half * (1 + lc["wobble"] * np.where(a < 0, wav[0], wav[1])) + 0.07 * wav[3]
        inn = w - best
        z = -q["sink"] + (q["lift"] + q["sink"]) * sm((inn + edge) / (2 * edge))
        for sg in (-1, 1):
            r = a - sg * q["rut"]["offset"] - q["rut"]["wander"] * wav[2]
            z -= q["rut"]["depth"] * (0.65 + 0.35 * wav[3] * sg) * np.exp(-(r / q["rut"]["width"]) ** 2) * sm(inn / 0.4)
        z[inn < -edge] = -np.inf
        H[j0:j1, i0:i1] = np.maximum(H[j0:j1, i0:i1], z.reshape(X.shape))
    ok = np.isfinite(H)
    X, Y = np.meshgrid(xs, ys)
    # The ground as the coarse terrain grid really lies, not the ideal surface.
    g = cfg["area"]["step"]
    gx, gy = np.arange(x0, x1 + 1e-6, g), np.arange(y0, y1 + 1e-6, g)
    G = terr.z(*np.meshgrid(gx, gy))
    fx, fy = (X[ok] - x0) / g, (Y[ok] - y0) / g
    i, j = np.minimum(fx.astype(int), len(gx) - 2), np.minimum(fy.astype(int), len(gy) - 2)
    fx, fy = fx - i, fy - j
    base = (G[j, i] * (1 - fx) + G[j, i + 1] * fx) * (1 - fy) + (G[j + 1, i] * (1 - fx) + G[j + 1, i + 1] * fx) * fy
    bump = _wave2(rng, 7, 0.5, 2.2)
    Z = np.zeros_like(H)
    Z[ok] = base + H[ok] + q["rough"] * bump(X[ok], Y[ok])
    m = _Mesh()
    m.mat = q["material"]
    ids = np.full(H.shape, -1)
    for j, i in zip(*np.where(ok)):
        ids[j, i] = m.vert((X[j, i], Y[j, i], Z[j, i]), GREY)
    a, b, c, d = ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]
    good = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    for f in zip(a[good].tolist(), b[good].tolist(), c[good].tolist(), d[good].tolist()):
        m.face(f, smooth=True)
    # A few stones, trodden half into the dirt; none before a door.
    sc = q["stones"]
    protos = _make_prototypes(sc["prototypes"], cfg["boulders"]["shape"], rng)
    st = _StoneMesh()
    J, I = np.where(ok & (H > 0))
    n = 0
    for _ in range(int(len(J) * h * h * sc["per_m2"])):
        k = rng.randrange(len(J))
        p, r = np.array([X[J[k], I[k]], Y[J[k], I[k]]]), rng.uniform(*sc["radius"]) * (rng.random() ** 1.5 * 0.7 + 0.6)
        if any(math.dist(p, q_) < sc["door_clear"] for q_ in sc["doors"]):
            continue
        yaw, flat = rng.uniform(0, 2 * math.pi), rng.uniform(0.45, 0.8)
        R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
        R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])
        st.add(protos[rng.randrange(len(protos))], R @ np.diag([2 * r * rng.uniform(0.8, 1.5), 2 * r * flat, 2 * r]) @ R0,
               np.array([*p, Z[J[k], I[k]] - r * flat * rng.uniform(0.25, 0.7)]), rng.uniform(0.85, 1.3))
        n += 1
    return m, st, n


def _boulders(sm, cfg, terr, rng, protos):
    """Rough basalt along the water's edge, partly sunk in sand and water,
    kept out of the beached boat's footprint (its length and beam, plus
    boulders.boat_clear)."""
    bc = cfg["boulders"]
    sh = terr.shore
    boats = [cfg["boat"]] + ([dict(cfg["boat"], **cfg["family_boat"])] if "family_boat" in cfg else [])

    def under_boat(q, r):
        for bt in boats:
            ba = math.radians(bt["dir_deg"])
            bu, bv = np.array([math.cos(ba), math.sin(ba)]), np.array([-math.sin(ba), math.cos(ba)])
            d = q - np.array(bt["at"])
            if (abs(d @ bu) < bt["length"] / 2 + r + bc["boat_clear"]
                    and abs(d @ bv) < bt["beam"] / 2 + r + bc["boat_clear"]):
                return True
        return False
    s = 0.0
    n = 0
    while s < sh.length:
        p, e = sh.point(s)
        nrm = np.array([-e[1], e[0]])
        q = p + nrm * rng.uniform(*bc["band"])
        r = rng.uniform(*bc["radius"]) * (1.6 if rng.random() < bc["big_share"] else 1.0)
        z = float(terr.z(np.array([q[0]]), np.array([q[1]]))[0])
        sx, sy, sz = r * rng.uniform(0.8, 1.2), r * rng.uniform(0.8, 1.2), r * rng.uniform(0.5, 0.8)
        a = rng.uniform(0, 2 * math.pi)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])      # flat face down
        k = rng.randrange(len(protos))
        shd = rng.uniform(0.85, 1.15)
        s += rng.uniform(*bc["spacing"])
        if under_boat(q, max(sx, sy)):
            continue
        sm.add(protos[k], R @ np.diag([2 * sx, 2 * sz, 2 * sy]) @ R0,
               np.array([q[0], q[1], z + sz * (1 - 2 * bc["sink"])]), shd)
        n += 1
    return n


def _jetty(sm, cfg, terr, rng, protos):
    """One small jetty of stacked basalt: a rubble mound running out from
    the shore, wider at its foot, with flatter stones laid on top."""
    jc = cfg["jetty"]
    root = np.asarray(jc["root"], float)
    a = math.radians(jc["dir_deg"])
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-u[1], u[0]])
    L = jc["length"]
    top = jc["top"]
    n = 0
    layers = jc["layers"]
    for k in range(layers):
        f = k / max(layers - 1, 1)
        half = jc["base_width"] / 2 + (jc["top_width"] - jc["base_width"]) / 2 * f
        z = cfg["water_level"] - jc["below"] + (top - cfg["water_level"] + jc["below"]) * f
        placed = []
        tries = int(L * half * 2 * jc["attempts_per_m2"])
        for _ in range(tries):
            s, w = rng.uniform(0, L + 0.3 * (1 - f)), rng.uniform(-half, half)
            r = rng.uniform(*jc["radius"])
            c = root + u * s + v * w
            if any(np.hypot(*(c - c2)) < (r + r2) * jc["pack"] for c2, r2 in placed):
                continue
            ground = float(terr.z(np.array([c[0]]), np.array([c[1]]))[0])
            if z + r * 0.4 < ground - 0.1:
                continue          # buried under the beach: skip
            placed.append((c, r))
            flat = 0.45 if k == layers - 1 else 0.7
            yaw = rng.uniform(0, 2 * math.pi)
            R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
            R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])
            sm.add(protos[rng.randrange(len(protos))],
                   R @ np.diag([2 * r * rng.uniform(0.9, 1.3), 2 * r * flat, 2 * r]) @ R0,
                   np.array([c[0], c[1], z + (r * flat if k == layers - 1 else 0) - r * flat * 0.6]),
                   rng.uniform(0.85, 1.15))
            n += 1
    return n


# ------------------------------------------------------------ the boat

def _hull(m, bc):
    """The hull of a Galilee-type boat: a rounded shell with rising ends,
    planked over a keel; outside and inside skins joined at the gunwale.
    Built along +x (stern at x = -L/2, bow at +L/2), keel at z = 0."""
    L, B, D, t = bc["length"], bc["beam"], bc["depth"], bc["thickness"]
    ns, nk = bc["stations"], bc["section"]

    def station(i, inner):
        f = i / (ns - 1)
        x = -L / 2 + L * f
        c = 2 * f - 1
        half = B / 2 * max((1 - abs(c) ** bc["fullness"]) ** 0.55, 0.012)
        keel = bc["rocker"] * c * c
        sheer = D + bc["sheer"] * c * c
        pts = []
        for k in range(nk):
            ph = -math.pi / 2 + math.pi * k / (nk - 1)
            y = half * math.sin(ph)
            z = keel + (sheer - keel) * (1 - math.cos(ph)) ** 0.75
            if inner:
                sc = max(half - t, 0.0) / max(half, 1e-6)
                y *= sc
                z = max(z, keel + t) if abs(ph) < 1.3 else z
            pts.append((x, y, z))
        return pts

    rows_o = [[m.vert(p, GREY) for p in station(i, False)] for i in range(ns)]
    rows_i = [[m.vert(p, GREY) for p in station(i, True)] for i in range(ns)]
    for R, flip in ((rows_o, False), (rows_i, True)):
        for a, b in zip(R[:-1], R[1:]):
            for k in range(nk - 1):
                q = (a[k], b[k], b[k + 1], a[k + 1])
                m.face(q[::-1] if flip else q, smooth=True)
    # Gunwales and the two end faces join the skins.
    for k in (0, nk - 1):
        for i in range(ns - 1):
            q = (rows_o[i][k], rows_i[i][k], rows_i[i + 1][k], rows_o[i + 1][k])
            m.face(q if k == 0 else q[::-1])
    for i, flip in ((0, False), (ns - 1, True)):
        for k in range(nk - 1):
            q = (rows_o[i][k], rows_o[i][k + 1], rows_i[i][k + 1], rows_i[i][k])
            m.face(q[::-1] if flip else q)


def _beam(m, a, b, r, sides=6):
    """A round spar from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = (b - a) / np.linalg.norm(b - a)
    up = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    s1 = np.cross(ax, up)
    s1 /= np.linalg.norm(s1)
    s2 = np.cross(ax, s1)
    ring = lambda c: [m.vert(c + r * (s1 * math.cos(2 * math.pi * k / sides) + s2 * math.sin(2 * math.pi * k / sides)), GREY)
                      for k in range(sides)]
    A, Bv = ring(a), ring(b)
    for k in range(sides):
        k2 = (k + 1) % sides
        m.face((A[k], A[k2], Bv[k2], Bv[k]), smooth=True)
    m.face(A[::-1])
    m.face(Bv)


def _plank(m, c, size, yaw=0.0):
    """A squared timber: centre c, size (x, y, z), turned yaw about z."""
    sx, sy, sz = np.asarray(size) / 2
    R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
    P = [np.asarray(c) + R @ np.array(p) for p in
         [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
          (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]]
    v = [m.vert(p, GREY) for p in P]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        m.face([v[i] for i in q])


def build_boat(bc, rng):
    """The whole boat in its own frame: hull (timber), thwarts, decks,
    mast, yard and steering oars (wood), the square sail (linen)
    hanging slack from the yard to dry."""
    m = _Mesh()
    m.mat = "timber"
    _hull(m, bc)
    L, B, D = bc["length"], bc["beam"], bc["depth"]
    m.mat = "wood"
    for f in bc["thwarts"]:
        x = -L / 2 + L * f
        half = B / 2 * (1 - abs(2 * f - 1) ** bc["fullness"]) ** 0.55
        _plank(m, (x, 0, D - 0.22), (0.22, 2 * half - 0.12, 0.05))
    for f0, f1 in bc["decks"]:
        x0, x1 = -L / 2 + L * f0, -L / 2 + L * f1
        fm = (f0 + f1) / 2
        half = B / 2 * (1 - abs(2 * fm - 1) ** bc["fullness"]) ** 0.55
        _plank(m, ((x0 + x1) / 2, 0, D + bc["sheer"] * (2 * fm - 1) ** 2 - 0.12),
               (x1 - x0, 2 * half - 0.1, 0.04))
    xm = -L / 2 + L * bc["mast_at"]
    _beam(m, (xm, 0, 0.12), (xm, 0, bc["mast_height"]), bc["mast_radius"], 8)
    zy = bc["mast_height"] - 0.35
    yard = bc["yard"]
    _beam(m, (xm + 0.09, -yard / 2, zy), (xm + 0.09, yard / 2, zy), 0.05, 6)
    for side in (-1, 1):
        xs = -L / 2 + 0.7
        _beam(m, (xs, side * (B / 2 - 0.15), D + bc["sheer"] + 0.35),
              (xs - 1.2, side * (B / 2 + 0.35), -0.25), 0.04, 6)
        _plank(m, (xs - 1.25, side * (B / 2 + 0.38), -0.2), (0.6, 0.03, 0.22), yaw=0.0)
    # The square sail, furled along the yard while the boat is drawn up:
    # a bundle thickest in the middle, in short sections, tied at each joint.
    m.mat = "linen"
    sw, r = bc["sail"][0], bc["furl_radius"]
    k = 8
    for i in range(k):
        y0, y1 = -sw / 2 + sw * i / k, -sw / 2 + sw * (i + 1) / k
        f = 1 - abs((i + 0.5) / k * 2 - 1) * 0.55
        _beam(m, (xm + 0.09, y0, zy - r * f - 0.03), (xm + 0.09, y1, zy - r * f - 0.03), r * f, 8)
    return m


def _family_boat(bc, seed):
    """The family's own boat: the same Galilee type, older and mended:
    grey timbers, planks let over the worst places, a patched sail."""
    rng = random.Random(f"{seed}:family_boat")
    m = build_boat(bc, rng)
    grey = {"timber": "timber_grey", "wood": "wood_grey", "linen": "linen_undyed"}
    for f, k in zip(m.f, m.fm):                             # spars, oars and thwarts weathered too
        if k == "wood":
            for i in f:
                m.c[i] = (*bc["spar_color"], 1.0)
    m.fm = [grey[k] for k in m.fm]
    L, B, D = bc["length"], bc["beam"], bc["depth"]

    def skin(f, ph):                                        # the outside of the hull, as _hull shapes it
        c = 2 * f - 1
        half = B / 2 * max((1 - abs(c) ** bc["fullness"]) ** 0.55, 0.012)
        keel = bc["rocker"] * c * c
        return np.array([-L / 2 + L * f, half * math.sin(ph), keel + (D + bc["sheer"] * c * c - keel) * (1 - math.cos(ph)) ** 0.75])
    def out_of(f, ph, off):
        a, b, c = skin(f, ph), skin(f + 0.004, ph), skin(f, ph + 0.01)
        n = np.cross(b - a, c - a)
        n /= max(np.linalg.norm(n), 1e-9)
        return a + (n if n @ (a - [a[0], 0, D]) > 0 else -n) * off
    # Its strakes: planks laid edge to edge from stem to stern, each run in
    # two or three lengths, with the seams showing.
    m.mat, q, half_turn = "boat_wood", bc["strakes"], math.pi / 2
    pitch, wave = np.array(bc["pitch"]["color"]), [(rng.uniform(1.5, 9), rng.uniform(0, 6)) for _ in range(5)]
    wander = lambda x: sum(math.sin(a * x + b) for a, b in wave) / 3

    def weathered(p, rgb, seam):
        """The plank's own colour, black with pitch at its seams and, wavering,
        below the waterline; bleached toward the gunwale."""
        w = bc["pitch"]["waterline"] + bc["pitch"]["waver"] * wander(p[0] + 3 * (p[1] > 0))
        k = max(seam, bc["pitch"]["cover"] * min(1.0, max(0.0, (w - p[2]) / bc["pitch"]["soft"])))
        up = min(1.0, max(0.0, p[2] / (D + bc["sheer"])))
        return tuple((np.array(rgb) * (0.78 + 0.34 * up)) * (1 - k) + pitch * k)
    for side in (-1, 1):
        for k in range(q["count"]):
            lo, hi = half_turn * k / q["count"], half_turn * (k + 1) / q["count"]
            cuts = [0.012, *sorted(rng.uniform(0.25, 0.75) for _ in range(rng.randint(1, 2))), 0.988]
            if len(cuts) == 4 and cuts[2] - cuts[1] < 0.12:
                del cuts[2]
            for f0, f1 in zip(cuts, cuts[1:]):
                rgb = _shade(tuple(q["color"]), q["variation"], rng)
                n, prev = max(4, int((f1 - f0) * 44)), None
                butt = 0.012 / L                             # plank ends turn in sharply, not over a whole station
                along = [f0 + 0.0006, *np.linspace(f0 + 0.0006 + butt, f1 - 0.0006 - butt, n), f1 - 0.0006]
                for f in along:
                    end = f in (along[0], along[-1])
                    row, s = [], q["seam"] * (1 + 0.6 * wander(2.3 * f * L + k))
                    for t in (0.0, 0.05, 0.05 + s, 0.35, 0.65, 0.95 - s, 0.95, 1.0):
                        p = out_of(f, side * (lo + (hi - lo) * t), -0.004 if end or t in (0.0, 1.0) else q["thick"])
                        row.append(m.vert(p, weathered(p, rgb, 0.95 if end or t in (0.0, 0.05, 0.95, 1.0) else 0.0)))
                    if prev:
                        for i in range(7):
                            m.face((prev[i], row[i], row[i + 1], prev[i + 1]), True)
                    prev = row
    posts = len(m.v)
    for end in (0.012, 0.988):                              # stem and stern posts close the plank ends
        rgb = _shade(tuple(q["color"]), 0.1, rng)
        P = [skin(end, t) for t in np.linspace(half_turn, 0, 9)]
        for a, b in zip(P, P[1:]):
            a, b = (np.array([p[0] + math.copysign(0.02, end - 0.5), 0, p[2]]) for p in (a, b))
            if np.linalg.norm(b - a) > 1e-3:
                _beam(m, a, b, q["post"], 8)
    for i in range(posts, len(m.v)):
        m.c[i] = (*weathered(m.v[i], bc["spar_color"], 0.0), 1.0)
    rows_done = []
    for p in bc["patches"]:                                 # [along 0..1, up the side in degrees (- = right), length, width]
        f0, ph0, ln, wd = p[0], math.radians(p[1]), p[2] / L, p[3] / (B / 2 + D)
        m.mat = "boat_wood"
        rows, nx, ny = [], 9, 4
        skew, tone = rng.uniform(-0.12, 0.12), _shade(tuple(bc["patch_woods"][len(rows_done) % len(bc["patch_woods"])]), 0.15, rng)
        rows_done.append(p)
        for i in range(nx):
            row = []
            for j in range(ny):
                f, ph = f0 + ln * (i / (nx - 1) - 0.5), ph0 + wd * ((j / (ny - 1) - 0.5) * (1 + skew * (i / (nx - 1) - 0.5)) + skew * (i / (nx - 1) - 0.5))
                a, b, c = skin(f, ph), skin(f + 0.004, ph), skin(f, ph + 0.01)
                n = np.cross(b - a, c - a)
                n /= np.linalg.norm(n)
                n = n if n @ (a - [a[0], 0, D]) > 0 else -n
                row.append((m.vert(a + n * bc["patch_thick"], tone), m.vert(a - n * 0.02, tone)))
            rows.append(row)
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(ny - 1):
                m.face((r0[j][0], r1[j][0], r1[j + 1][0], r0[j + 1][0]), True)
            for j in (0, ny - 1):
                m.face((r0[j][0], r1[j][0], r1[j][1], r0[j][1]))
        for r in (rows[0], rows[-1]):
            for j in range(ny - 1):
                m.face((r[j][0], r[j + 1][0], r[j + 1][1], r[j][1]))
        m.mat = "iron"                                      # its nails
        for i in range(0, nx, 2):
            for j in (0, ny - 1):
                c0, c1 = np.array(m.v[rows[i][j][0]]), np.array(m.v[rows[i][1 if j == 0 else ny - 2][0]])
                q = c0 + (c1 - c0) * 0.35
                n = q - np.array(m.v[rows[i][j][1]])
                n /= np.linalg.norm(n)
                _beam(m, q - n * 0.004, q + n * 0.004, 0.007, 6)
    # The furled sail: turns of cloth, not a round pole, with patches and ties.
    xm, zy = -L / 2 + L * bc["mast_at"] + 0.09, bc["mast_height"] - 0.35
    keep = [i for i, k in enumerate(m.fm) if k != "linen_undyed"]
    m.f, m.smooth, m.fm, m.fw = ([v[i] for i in keep] for v in (m.f, m.smooth, m.fm, m.fw))
    sw, r, ns, nk = bc["sail"][0], bc["furl_radius"], 96, 30
    wr = [(rng.randint(2, 6), rng.uniform(2, 9), rng.uniform(0, 6)) for _ in range(5)]
    ties = np.linspace(0.06, 0.94, bc["ties"])

    def cloth(t, a, up=0.0):
        d = np.abs(ties - t).min()
        R = r * (1 - 0.5 * abs(2 * t - 1) ** 1.5) * (1 - 0.35 * math.exp(-(d / 0.012) ** 2)) + up
        fold = bc["sail_folds"]
        R *= 1 + 0.07 * sum(math.sin(k * a + q * t * 4 + s) for k, q, s in wr) / 3
        # Layers of cloth lying along the yard: creases that wander and run out.
        c = fold["count"] * (a + 0.35 * math.sin(3.1 * t + 1) + 0.12 * math.sin(17 * t)) + 1.3 * math.sin(6 * t)
        R *= 1 - fold["deep"] * (1 - abs(math.sin(c / 2))) ** 2.5 * (0.6 + 0.4 * math.sin(9 * t + 2 * a))
        sag = fold["sag"] * math.sin(math.pi * min(1, d / 0.1)) * (0.6 + 0.4 * math.sin(11 * t + 1))
        return (xm + R * math.cos(a), -sw / 2 + sw * t, zy - r * 0.9 - 0.02 - sag + R * 1.15 * math.sin(a))
    m.mat = "linen_undyed"
    rows = [[m.vert(cloth(i / ns, 2 * math.pi * k / nk), bc["sail_color"]) for k in range(nk)] for i in range(ns + 1)]
    for a, b in zip(rows, rows[1:]):
        for k in range(nk):
            m.face((a[k], a[(k + 1) % nk], b[(k + 1) % nk], b[k]), True)
    m.face(rows[0])
    m.face(rows[-1][::-1])
    # Its loose lower edge, hanging out of the furl between the ties.
    fold, wv = bc["sail_folds"], [(rng.uniform(5, 40), rng.uniform(0, 6)) for _ in range(7)]
    prev = None
    for i in range(ns + 1):
        t = ties[0] + (ties[-1] - ties[0]) * i / ns
        d, x = math.sin(math.pi / 2 * min(1.0, np.abs(ties - t).min() / 0.063)), sum(math.sin(a * t + b) for a, b in wv) / 4
        top = np.array(cloth(t, -math.pi * 0.62, -0.012))
        drop = fold["edge"][0] + (fold["edge"][1] - fold["edge"][0]) * d * (0.55 + 0.45 * math.sin(7 * t + wv[0][1]))
        row = []
        for j in range(5):
            s = j / 4
            row.append((m.vert(top + [0.05 * x * s + 0.03 * s * s + 0.002, 0.02 * s * x, -drop * s], bc["sail_color"]),
                        m.vert(top + [0.05 * x * s + 0.03 * s * s - 0.002, 0.02 * s * x, -drop * s], bc["sail_color"])))
        if prev:
            for j in range(4):
                m.face((prev[j][0], row[j][0], row[j + 1][0], prev[j + 1][0]), True)
                m.face((prev[j][1], prev[j + 1][1], row[j + 1][1], row[j][1]), True)
            m.face((prev[4][0], row[4][0], row[4][1], prev[4][1]))
        prev = row
    for t, a0, dt, da, rgb in bc["sail_patches"]:
        g = [[m.vert(cloth(t + dt * (i / 5 - 0.5), a0 + da * (j / 5 - 0.5), 0.004), rgb) for j in range(6)] for i in range(6)]
        for a, b in zip(g, g[1:]):
            for j in range(5):
                m.face((a[j], a[j + 1], b[j + 1], b[j]), True)
    m.mat = "twine"
    for t in ties:
        ring = [np.array(cloth(t, a, 0.006)) for a in np.linspace(0, 2 * math.pi, 13)]
        ring[3] = ring[3] + [0, 0, 0.1]                     # over the yard
        for p, q in zip(ring, ring[1:]):
            _beam(m, p, q, 0.008, 5)
    return m


# ------------------------------------------------------------ the awning

def _awning(m, ac, terr, rng):
    """A fish seller's awning: four poles, a linen cloth sagging between
    them and tied down; under it a board on two stones."""
    c = np.asarray(ac["at"], float)
    a = math.radians(ac["dir_deg"])
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-u[1], u[0]])
    lx, ly = ac["size"]
    gz = lambda p: float(terr.z(np.array([p[0]]), np.array([p[1]]))[0])
    corners = [c + u * sx * lx / 2 + v * sy * ly / 2 for sx in (-1, 1) for sy in (-1, 1)]
    m.mat = "wood"
    tops = []
    for k, p in enumerate(corners):
        h = ac["height"] - (0.25 if (k % 2) == 0 else 0.0)     # slopes toward the back
        z0 = gz(p)
        _beam(m, (p[0], p[1], z0 - 0.2), (p[0], p[1], z0 + h), 0.035, 6)
        tops.append(np.array([p[0], p[1], z0 + h]))
    # The cloth: a grid between the four pole tops, sagging in the middle.
    m.mat = "linen"
    n = 8
    g = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            s, t = i / n, j / n
            p = (tops[0] * (1 - s) * (1 - t) + tops[2] * s * (1 - t) + tops[1] * (1 - s) * t + tops[3] * s * t)
            p = p + [0, 0, -ac["sag"] * math.sin(math.pi * s) * math.sin(math.pi * t) + 0.03]
            row.append(m.vert(p, GREY))
        g.append(row)
    for j in range(n):
        for i in range(n):
            m.face((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]), smooth=True)
    # The selling board.
    m.mat = "wood"
    bz = gz(c) + ac["board_height"]
    _plank(m, (c[0], c[1], bz), (ac["board"][0], ac["board"][1], 0.05), yaw=a)
    for s in (-1, 1):            # two trestle posts under it
        p = c + u * s * ac["board"][0] * 0.35
        _plank(m, (p[0], p[1], (gz(p) - 0.1 + bz - 0.025) / 2), (0.06, ac["board"][1] * 0.8, bz - 0.025 - gz(p) + 0.1),
               yaw=a)
    return bz + 0.025, c, u, v


# ------------------------------------------------------------ materials

def _water_material(wc):
    """Lake water: clear, slightly green-blue, with small wind ripples."""
    mat = bpy.data.materials.new("water")
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*wc["color"], 1.0)
    bsdf.inputs["Roughness"].default_value = wc["roughness"]
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = wc["ripple_scale"]
    tex.inputs["Detail"].default_value = 4.0
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeVectorMath")
    sep.operation = "MULTIPLY"
    sep.inputs[1].default_value = (1.0, wc["stretch"], 1.0)
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs[0], tex.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = wc["ripple_strength"]
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*wc["absorb_color"], 1.0)
    vol.inputs["Density"].default_value = wc["absorb_density"]
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return mat


def _hills_material(hc):
    """Distant hills: dry grass and scrub, fading into the haze with
    distance from the camera (the air between is not modelled)."""
    mat = bpy.data.materials.new("hills")
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = hc["noise_scale"]
    tex.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*hc["colors"][0], 1.0)
    ramp.color_ramp.elements[1].color = (*hc["colors"][1], 1.0)
    L(tex.outputs["Fac"], ramp.inputs["Fac"])
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = hc["haze"][0]
    mr.inputs[2].default_value = hc["haze"][1]
    mr.inputs[3].default_value = hc["haze_min"]
    mr.inputs[4].default_value = hc["haze_max"]
    L(cam.outputs["View Distance"], mr.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L(mr.outputs[0], next(s for s in mix.inputs if s.identifier == "Factor_Float"))
    L(ramp.outputs["Color"], next(s for s in mix.inputs if s.identifier == "A_Color"))
    next(s for s in mix.inputs if s.identifier == "B_Color").default_value = (*hc["haze_color"], 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(next(s for s in mix.outputs if s.identifier == "Result_Color"), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    # The haze also glows a little (scattered sky light).
    L(next(s for s in mix.outputs if s.identifier == "Result_Color"), bsdf.inputs["Emission Color"])
    L(mr.outputs[0], bsdf.inputs["Emission Strength"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L(bsdf.outputs[0], out.inputs["Surface"])
    return mat


def _hills(cfg, rng):
    """A ring of hills round the lake: near behind the town to the north,
    far across the water to the south and east."""
    hc = cfg["hills"]
    seg, rings = hc["segments"], 6
    wv = _wave2(rng, 6, 0.6, 2.5)     # along the angle, in radians
    m = _Mesh()
    rows = []
    for j in range(rings + 1):
        t = j / rings
        row = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            # Distance to the hills' foot: interpolated round the compass.
            near = np.interp(math.degrees(th) % 360, [a for a, _, _ in hc["foot"]] + [360 + hc["foot"][0][0]],
                             [r for _, r, _ in hc["foot"]] + [hc["foot"][0][1]])
            height = np.interp(math.degrees(th) % 360, [a for a, _, _ in hc["foot"]] + [360 + hc["foot"][0][0]],
                               [h for _, _, h in hc["foot"]] + [hc["foot"][0][2]])
            r = near + hc["depth"] * t
            h = height * math.sin(math.pi * min(t * 1.4, 1.0) / 2) ** 1.3 * \
                (1 + hc["rough"] * float(wv(np.array(th * 3.0), np.array(t * 2.0))))
            row.append(m.vert((r * math.cos(th), r * math.sin(th), cfg["water_level"] + max(h, 0.0) - 2.0), GREY))
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]):
        for i in range(seg):
            i2 = (i + 1) % seg
            m.face((a[i], a[i2], b[i2], b[i]), smooth=True)
    return m


# ------------------------------------------------------------ build

def _ground_z(at, z, names):
    """The highest of z and the named ground meshes under the point at."""
    from mathutils import Vector
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        inv = ob.matrix_world.inverted()
        hit, loc, _, _ = ob.ray_cast(inv @ Vector((at[0], at[1], 100.0)),
                                     (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
        if hit:
            z = max(z, (ob.matrix_world @ loc).z)
    return z


def build_setting(params, collection, seed, scene):
    from .objects import library
    cfg = params["setting"]
    rng = random.Random(f"{seed}:setting")
    shore = Shore(cfg["shore"])
    terr = Terrain(dict(cfg["terrain"], water_level=cfg["water"]["level"], area=cfg["area"]), shore, rng)
    tc = dict(cfg["terrain"], water_level=cfg["water"]["level"], area=cfg["area"])
    counts = {}

    _terrain_mesh(tc, terr, rng).to_object("terrain", collection)
    _far_land(dict(tc, far=cfg["far"]), shore).to_object("far_land", collection)
    _shore_strip(dict(cfg, area=cfg["area"]), terr, rng).to_object("shore", collection)
    strips = _lanes(cfg, terr, rng)
    if "field" in cfg["lanes"]:
        m, st, counts["lane_stones"] = _lane_field(cfg, terr, seed)
        m.to_object("lanes", collection)
        st.to_object("wall_stones_lane", params["court"]["basalt"], collection)
    else:
        strips.to_object("lanes", collection)

    protos = _make_prototypes(cfg["boulders"]["prototypes"], cfg["boulders"]["shape"], rng)
    sm = _StoneMesh()
    counts["boulders"] = _boulders(sm, dict(cfg, water_level=cfg["water"]["level"]), terr, rng, protos)
    sm.to_object("wall_stones_shore", params["court"]["basalt"], collection)
    sm = _StoneMesh()
    counts["jetty"] = _jetty(sm, dict(cfg, water_level=cfg["water"]["level"]), terr, rng, protos)
    sm.to_object("wall_stones_jetty", params["court"]["basalt"], collection)

    # The boat, drawn up: bow on the beach, heeled over a little.
    bc = cfg["boat"]
    boat = build_boat(bc, rng).to_object("boat", collection)
    a = math.radians(bc["dir_deg"])
    boat.location = (bc["at"][0], bc["at"][1], bc["z"])
    boat.rotation_euler = (math.radians(bc["heel_deg"]), math.radians(-bc["trim_deg"]), a)

    if "family_boat" in cfg:
        fb = dict(bc, **cfg["family_boat"])
        boat = _family_boat(fb, seed).to_object("family_boat", collection)
        boat.location = (*fb["at"], fb["z"])
        boat.rotation_euler = (math.radians(fb["heel_deg"]), math.radians(-fb["trim_deg"]), math.radians(fb["dir_deg"]))

    # Water and the lake bed beyond the local area.
    wc = cfg["water"]
    W = wc["size"]
    mesh = bpy.data.meshes.new("water")
    mesh.from_pydata([(-W, -W, wc["level"]), (W, -W, wc["level"]), (W, W, wc["level"]), (-W, W, wc["level"])],
                     [], [(0, 1, 2, 3)])
    mesh.materials.append(_water_material(wc))
    obj = bpy.data.objects.new("water", mesh)
    collection.objects.link(obj)
    mb = _Mesh()
    mb.mat = "lakebed"
    ids = [mb.vert((x, y, wc["level"] - cfg["terrain"]["bed_depth"] - 0.05), GREY)
           for x, y in ((-W, -W), (W, -W), (W, W), (-W, W))]
    mb.face(ids)
    mb.to_object("lake_bed", collection)

    hm = _hills(dict(cfg, water_level=wc["level"]), rng).to_object("hills", collection)
    hm.data.materials.clear()
    hm.data.materials.append(_hills_material(cfg["hills"]))

    # The fish seller's awning, and what is for sale under it.
    m = _Mesh()
    board_z, c, u, v = _awning(m, cfg["awning"], terr, rng)
    m.to_object("fish_awning", collection)
    lib = library(params, seed, scene)
    ac = cfg["awning"]
    lay = np.column_stack([[*v, 0], [0, 0, 1.0], [*u, 0]])     # fish lying on its side, along u
    for i in range(ac["fish"]):
        s = (i - (ac["fish"] - 1) / 2) * 0.09
        k = rng.uniform(0.85, 1.15)
        p = c + v * s + u * rng.uniform(-0.25, 0.25)
        lib.place("fish", lay * k, [p[0] - u[0] * 0.13, p[1] - u[1] * 0.13, board_z + 0.012], collection, "shore_fish")
    for name, off in ac["things"]:
        p = c + u * off[0] + v * off[1]
        z = float(terr.z(np.array([p[0]]), np.array([p[1]]))[0])
        yaw = rng.uniform(0, 2 * math.pi)
        R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
        lib.place(name, R, [p[0], p[1], z - 0.02], collection, f"shore_{name}", model_frame=False)
    # Nets drying near the boat.
    for name, at in cfg.get("shore_things", []):
        z = _ground_z(at, float(terr.z(np.array([at[0]]), np.array([at[1]]))[0]),
                      ("terrain", "lanes", "shore"))
        yaw = rng.uniform(0, 2 * math.pi)
        R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
        ob = lib.place(name, R, [at[0], at[1], z - 0.03], collection, f"shore_{name}", model_frame=False)
        # The ground slopes under the pile: lift it to the highest ground
        # under its footprint (corners and edge midpoints), not just its centre.
        from mathutils import Vector
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        xs, ys = [v.x for v in bb], [v.y for v in bb]
        top = z
        for fx in (0.0, 0.5, 1.0):
            for fy in (0.0, 0.5, 1.0):
                p = (min(xs) + fx * (max(xs) - min(xs)), min(ys) + fy * (max(ys) - min(ys)))
                top = _ground_z(p, top, ("lanes", "shore"))
        ob.location.z += top - z
    return counts


# ------------------------------------------------------------ light

def setup_sky(scene, cfg, rcfg):
    """Cycles, lit by a physical sky (Blender 5 calls the Nishita model
    'Single Scattering') with the late-afternoon sun low in the west."""
    from .materials import _gpu
    scene.render.engine = "CYCLES"
    _gpu(scene)
    scene.cycles.samples = rcfg["samples"]
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX" if "AgX" in [
        i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = rcfg["exposure"]
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    w = scene.world
    if hasattr(w, "use_nodes") and not w.use_nodes:
        w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(cfg["sun_elevation_deg"])
    # Blender's sun_rotation: 0 = sun in +y (north), increasing toward -x?
    sky.sun_rotation = math.radians(cfg["sun_rotation_deg"])
    sky.altitude = cfg["altitude"]
    sky.air_density = cfg["air"]
    sky.aerosol_density = cfg["dust"]
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = cfg["strength"]
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


# ------------------------------------------------------------ night

def _glow(name, color, strength):
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1.0), strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return mat


def build_night(cfg, collection, seed):
    """What gives light after dark: a flame on each lamp's nozzle, live coals
    in the hearth, and the moon. Hidden by day (collection 'night')."""
    rng = random.Random(f"{seed}:night")
    flame, coal = _glow("flame", cfg["flame"]["color"], cfg["flame"]["glow"]), _glow("coals", cfg["coals"]["color"], cfg["coals"]["glow"])

    def light(name, at, q):
        li = bpy.data.lights.new(name, "POINT")
        li.energy, li.color, li.shadow_soft_size = q["watts"], q["light"], q["size"]
        o = bpy.data.objects.new(name, li)
        o.location = at
        collection.objects.link(o)
    for name in cfg["lamps"]:
        o = bpy.data.objects[name]
        V = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        c = (V.max(0) + V.min(0)) / 2
        d = np.linalg.norm(V[:, :2] - c[:2], axis=1)
        tip = V[d > d.max() - 0.006]                       # the nozzle reaches out furthest
        u = tip.mean(0)[:2] - c[:2]
        p = np.array([*(tip.mean(0)[:2] - u / np.linalg.norm(u) * 0.012), tip[:, 2].max()])
        m, H, prev = _Mesh(), cfg["flame"]["height"], None
        lean = np.array([rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)])
        for t in np.linspace(0, 1, 9):
            r = max(0.0004, cfg["flame"]["width"] / 2 * math.sin(math.pi * min(1, t * 0.86 + 0.14)) ** 1.1 * (1.15 - 0.5 * t))
            ring = [m.vert((r * math.cos(a) + lean[0] * H * t * t, r * math.sin(a) + lean[1] * H * t * t, H * t), GREY) for a in np.arange(10) * math.pi / 5]
            if prev:
                for k in range(10):
                    m.face((prev[k], prev[(k + 1) % 10], ring[(k + 1) % 10], ring[k]), True)
            prev = ring
        f = m.to_object(f"flame_{name}", collection)
        f.location = p
        f.data.materials.clear()
        f.data.materials.append(flame)
        f.visible_shadow = False
        light(f"light_{name}", p + [0, 0, H * 0.6], cfg["flame"])
    # Coals: embers between the ashes, brightest in the middle.
    h, q = bpy.data.objects[cfg["coals"]["in"]], cfg["coals"]
    V = np.array([h.matrix_world @ v.co for v in h.data.vertices])
    c = (V.max(0) + V.min(0)) / 2
    m = _Mesh()
    for _ in range(q["count"]):
        a, rr = rng.uniform(0, 2 * math.pi), q["radius"] * math.sqrt(rng.random())
        x, y, s = c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), rng.uniform(*q["lump"])
        hit = h.ray_cast(h.matrix_world.inverted() @ Vector((x, y, 2.0)), Vector((0, 0, -1)))
        z = (h.matrix_world @ hit[1]).z if hit[0] else c[2]
        pts = [np.array([math.sin(t) * math.cos(b), math.sin(t) * math.sin(b), math.cos(t) * 0.7]) * s * rng.uniform(0.75, 1.2) for t in (0.9, 2.1) for b in np.arange(6) * math.pi / 3]
        ids = [m.vert(np.array([x, y, z + s * 0.2]) + p, GREY) for p in pts]
        for k in range(6):
            m.face((ids[k], ids[(k + 1) % 6], ids[6 + (k + 1) % 6], ids[6 + k]))
        m.face(ids[:6][::-1])
        m.face(ids[6:])
    o = m.to_object("coals", collection)
    o.data.materials.clear()
    o.data.materials.append(coal)
    o.visible_shadow = False
    light("light_coals", (c[0], c[1], V[:, 2].max() + q["above"]), q)


def set_time(scene, params, time, rcfg):
    """Dress the scene for a time of day: sky or night, lamps, window cloths."""
    t = params["setting"]["times"][time]
    setup_sky(scene, dict(params["setting"]["sky"], **t.get("sky", {})), dict(rcfg, exposure=t["exposure"]))
    old = bpy.data.objects.get("moon")
    if old:
        bpy.data.objects.remove(old)
    if "haze" in t:                                        # the far hills: how bright the air before them is
        nt = bpy.data.materials["hills"].node_tree
        node = lambda k: next(n for n in nt.nodes if n.type == k)
        next(s for s in node("MIX").inputs if s.identifier == "B_Color").default_value = (*t["haze"]["color"], 1.0)
        glow = nt.nodes.get("haze_glow")
        if glow is None:
            glow = nt.nodes.new("ShaderNodeMath")
            glow.name, glow.operation = "haze_glow", "MULTIPLY"
            nt.links.new(node("MAP_RANGE").outputs[0], glow.inputs[0])
            nt.links.new(glow.outputs[0], node("BSDF_PRINCIPLED").inputs["Emission Strength"])
        glow.inputs[1].default_value = t["haze"]["glow"]
    night = "night" in t
    if night:
        q, nt = t["night"], scene.world.node_tree
        bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
        for l in list(bg.inputs["Color"].links):
            nt.links.remove(l)
        bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (*q["sky_color"], 1.0), q["sky_strength"]
        li = bpy.data.lights.new("moon", "SUN")
        li.energy, li.color, li.angle = q["moon"]["strength"], q["moon"]["color"], math.radians(0.6)
        o = bpy.data.objects.new("moon", li)
        el, az = math.radians(q["moon"]["elevation_deg"]), math.radians(q["moon"]["azimuth_deg"])
        o.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler()
        scene.collection.objects.link(o)
    for o in bpy.data.objects:
        if "state_of" in o:                                 # closed cloths hang at night, open ones by day
            o.hide_render = not night
            bpy.data.objects[o["state_of"]].hide_render = night
    return night
