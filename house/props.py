"""Reusable object models: each is built once as (verts (N, 3), tris (M, 3))
in its own frame (z up, base at z = 0) and placed as a transformed copy.
Stage 5 uses the pottery, querns, loom weights and fish; Stage 7 adds the
rest of the household objects. Sizes come from params.json -> props."""

import math

import numpy as np


def lathe(profile, segments, closed=False):
    """Turn a profile [(r, z), ...] about the z axis. A point with r = 0 is
    a pole (one vertex). closed: also join the last profile point to the
    first (a ring section, e.g. a quern stone with a hole)."""
    V, rows = [], []
    for r, z in profile:
        if r < 1e-9:
            rows.append([len(V)] * segments)
            V.append((0.0, 0.0, z))
        else:
            rows.append(list(range(len(V), len(V) + segments)))
            V += [(r * math.cos(2 * math.pi * j / segments), r * math.sin(2 * math.pi * j / segments), z)
                  for j in range(segments)]
    F = []
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
    for a, b in pairs:
        for j in range(segments):
            j2 = (j + 1) % segments
            q = (a[j], a[j2], b[j2], b[j])
            tri = [t for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if len(set(t)) == 3]
            F += tri
    return np.array(V, float), np.array(F, np.int64)


def tube(path, radius, sides=6):
    """A thin round tube along a polyline (handles, cords, threads)."""
    path = [np.asarray(p, float) for p in path]
    V, F = [], []
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
        a = np.cross(d, up)
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        V += [p + radius * (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides))
              for k in range(sides)]
    for i in range(len(path) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            a0, a1, b0, b1 = i * sides + k, i * sides + k2, (i + 1) * sides + k, (i + 1) * sides + k2
            F += [(a0, a1, b1), (a0, b1, b0)]
    return np.array(V, float), np.array(F, np.int64)


def merge(*parts):
    """Join several (V, F) meshes into one."""
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def _handle(c, r0, r1, z0, z1, ang, thick, bulge):
    """A loop handle from (r0, z0) to (r1, z1) at angle ang, bowed outward."""
    u = np.array([math.cos(ang), math.sin(ang), 0.0])
    pts = []
    for i in range(9):
        t = i / 8
        r = r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t)
        pts.append(u * r + np.array([0, 0, z0 + (z1 - z0) * t]))
    return tube(pts, thick, 6)


def storage_jar(c, rng):
    """A bag-shaped Galilean storage jar: rounded base, wide body, short
    neck with a thickened rim, two small loop handles on the shoulder."""
    H, R, nr = c["height"] * rng.uniform(0.94, 1.06), c["radius"] * rng.uniform(0.94, 1.06), c["neck"]
    w = c["wall"]
    out = [(0.0, 0.0), (R * 0.45, 0.012), (R * 0.85, H * 0.1), (R, H * 0.32), (R * 0.97, H * 0.58),
           (R * 0.78, H * 0.8), (nr * 1.25, H * 0.92), (nr, H * 0.95), (nr * 1.05, H - 0.012),
           (nr + w * 1.6, H - 0.006), (nr + w * 1.5, H)]
    inner = [(nr + w * 0.2, H + 0.002), (nr - w * 0.2, H - 0.004), (nr - w * 0.4, H * 0.85)]
    V, F = lathe(inner + out[::-1], c["segments"])
    parts = [(V, F)]
    for k in (0, 1):
        parts.append(_handle(c, R * 0.82, nr * 1.25, H * 0.74, H * 0.9, math.pi * k, 0.012, 0.035))
    return merge(*parts)


def cooking_pot(c, rng):
    """A globular cooking pot: round base, wide mouth with an everted rim,
    two strap handles from rim to shoulder."""
    H, R, m = c["height"] * rng.uniform(0.94, 1.06), c["radius"] * rng.uniform(0.94, 1.06), c["mouth"]
    w = c["wall"]
    out = [(0.0, 0.0), (R * 0.6, H * 0.06), (R * 0.95, H * 0.3), (R, H * 0.5), (R * 0.88, H * 0.76),
           (m, H * 0.9), (m * 1.06, H), (m * 1.12, H + 0.004)]
    inner = [(m * 1.08, H + 0.006), (m - w * 0.5, H * 0.95), (m - w * 0.8, H * 0.8)]
    V, F = lathe(inner + out[::-1], c["segments"])
    parts = [(V, F)]
    for k in (0, 1):
        parts.append(_handle(c, m * 1.08, R * 0.92, H * 0.98, H * 0.7, math.pi * k + 0.4, 0.01, 0.03))
    return merge(*parts)


def rotary_quern(c, rng):
    """A rotary hand mill of basalt: a fixed lower stone with a low cone
    on top and an upper stone with a feed hole, turned by a wooden peg.
    Returns (stone parts, wooden peg) as two (V, F)."""
    R, l, u, h = c["radius"], c["lower"], c["upper"], c["hole"]
    cone = c["cone"]
    zt = lambda r: l + cone * (1 - r / R)          # top of the lower stone
    lower = lathe([(0.0, zt(0) + 0.0), (R * 0.97, zt(R)), (R, zt(R) - 0.02), (R * 0.98, 0.0), (0.0, 0.0)],
                  c["segments"])
    g = 0.004
    upper = lathe([(h, zt(h) + g), (R, zt(R) + g), (R * 1.0, zt(R) + g + u),
                   (R * 0.92, zt(R) + g + u + 0.01), (h * 1.8, zt(0) + u * 0.85), (h, zt(0) + u * 0.75)],
                  c["segments"], closed=True)
    stone = merge(lower, upper)
    ang = rng.uniform(0, 2 * math.pi)
    p = np.array([math.cos(ang), math.sin(ang), 0.0]) * R * 0.78
    peg = tube([p + [0, 0, zt(R) + u * 0.6], p + [0, 0, zt(R) + u + c["peg"]]], c["peg_radius"], 7)
    return stone, peg


def loom_weight(c):
    """A clay loom weight: a flattened ring, hole up so threads pass through."""
    R, r, t = c["radius"], c["hole"], c["thickness"]
    V, F = lathe([(r, -t * 0.3), (R * 0.85, -t / 2), (R, 0.0), (R * 0.85, t / 2), (r, t * 0.3)], 10,
                 closed=True)
    # The ring stands upright: its axis along y.
    return V[:, [0, 2, 1]] * np.array([1, 1, 1]), F


def fish(c, rng):
    """A fish split and dried: a body flattened side to side, tail fin.
    Length along +z (hung by the tail), base at the snout."""
    L = c["length"] * rng.uniform(0.85, 1.15)
    prof = [(0.0, 0.0), (0.18, 0.06), (0.3, 0.2), (0.32, 0.45), (0.24, 0.7), (0.1, 0.86), (0.05, 0.9)]
    V, F = lathe([(r * L * 0.5, z * L) for r, z in prof], 8)
    V[:, 1] *= c["flat"]
    zt = 0.9 * L
    tail = np.array([(0, 0, zt), (L * 0.16, 0, L * 1.02), (0, 0, L * 0.96), (-L * 0.16, 0, L * 1.02)])
    TF = np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]) + len(V)
    return np.concatenate([V, tail]), np.concatenate([F, TF])
