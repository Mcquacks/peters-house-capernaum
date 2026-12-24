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
    """A thin round tube along a polyline (handles, cords, threads). radius:
    one number, or one for each point."""
    path = [np.asarray(p, float) for p in path]
    R = radius if isinstance(radius, (list, tuple, np.ndarray)) else [radius] * len(path)
    V, F = [], []
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
        a = np.cross(d, up)
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        V += [p + R[i] * (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides))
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


# Woven things carry their own UVs (DECISIONS D114-D116): a third part, per
# triangle the (u, v) of its corners in metres, so that the weave in the
# material follows each mat, braid and rope at its true size.

def merge_uv(*parts):
    """merge() for (V, F, UV) meshes."""
    V, F = merge(*[(v, f) for v, f, _ in parts])
    return V, F, np.concatenate([uv for _, _, uv in parts])


def _quads(Q, UQ):
    """Quads (index 4-tuples) and their corner UVs as triangles, dropping
    the ones that have collapsed."""
    F, U = [], []
    for q, u in zip(Q, UQ):
        for t in ((0, 1, 2), (0, 2, 3)):
            if len({q[k] for k in t}) == 3:
                F.append([q[k] for k in t])
                U.append([u[k] for k in t])
    return np.array(F, np.int64), np.array(U, float)


def rope(path, radius, sides=6, turn=0.25 / 9):
    """A tube with UVs: u along the rope, v round it. `turn` is the v that
    goes once round (three plies of the palm_rope pattern)."""
    V, F = tube(path, radius, sides)
    L = np.cumsum([0.0] + [float(np.linalg.norm(np.asarray(q) - p)) for p, q in zip(path, path[1:])])
    UV = []
    for i in range(len(path) - 1):
        for k in range(sides):
            v0, v1 = turn * k / sides, turn * (k + 1) / sides
            UV += [[(L[i], v0), (L[i], v1), (L[i + 1], v1)], [(L[i], v0), (L[i + 1], v1), (L[i + 1], v0)]]
    return V, F, np.array(UV, float)


def _braid(profile, cw, J):
    """One long braid of width cw wound round and round into a turned shape:
    profile [(r, z), ...] runs from the centre (r = 0) to the rim. Vertex i
    of the winding is at angle 2 pi i / J, and the next course lies on it at
    i + J, so the courses climb as a spiral with no seam. Returns
    (V, quads, UVs, rim): rim = the last ring's J vertices."""
    P = np.array(profile, float)
    S = np.cumsum([0.0] + list(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    end = S[-1]

    def at(s):
        return np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1])
    V, idx = [(0.0, 0.0, P[0, 1])], {}

    def vert(i):
        s = min(max(i * cw / J, 0.0), end)
        if s <= 0:
            return 0
        key = ("rim", i % J) if s >= end else i
        if key not in idx:
            r, z = at(s)
            a = 2 * math.pi * i / J
            idx[key] = len(V)
            V.append((r * math.cos(a), r * math.sin(a), z))
        return idx[key]
    Q, UQ, u = [], [], 0.0
    i = -J
    while i * cw / J < end:
        s0, s1 = i * cw / J, (i + 1) * cw / J
        r = at(min(max((s0 + s1 + cw) / 2, 0.0), end))[0]
        du = 2 * math.pi / J * r
        q = (vert(i), vert(i + 1), vert(i + 1 + J), vert(i + J))
        w = [min(max(s, 0.0), end) for s in (s0, s1, s1 + cw, s0 + cw)]
        Q.append(q)
        UQ.append([(u, w[0] - s0), (u + du, w[1] - s1), (u + du, w[2] - s1), (u, w[3] - s0)])
        u += du
        i += 1
    return np.array(V), Q, UQ, [vert(10 ** 6 * J + j) for j in range(J)]


def _handle(c, r0, r1, z0, z1, ang, thick, bulge):
    """A loop handle from (r0, z0) to (r1, z1) at angle ang, bowed outward."""
    u = np.array([math.cos(ang), math.sin(ang), 0.0])
    pts = []
    for i in range(9):
        t = i / 8
        r = r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t)
        pts.append(u * r + np.array([0, 0, z0 + (z1 - z0) * t]))
    return tube(pts, thick, 6)


def jar_outline(c, H, R):
    """Outer outline of a storage jar H high and R wide: [(r, z), ...] from the base up."""
    nr, w = c["neck"], c["wall"]
    return [(0.0, 0.0), (R * 0.45, 0.012), (R * 0.85, H * 0.1), (R, H * 0.32), (R * 0.97, H * 0.58),
            (R * 0.78, H * 0.8), (nr * 1.25, H * 0.92), (nr, H * 0.95), (nr * 1.05, H - 0.012),
            (nr + w * 1.6, H - 0.006), (nr + w * 1.5, H)]


def storage_jar(c, rng):
    """A bag-shaped Galilean storage jar: rounded base, wide body, short
    neck with a thickened rim, two small loop handles on the shoulder."""
    H, R, nr = c["height"] * rng.uniform(0.94, 1.06), c["radius"] * rng.uniform(0.94, 1.06), c["neck"]
    w = c["wall"]
    out = jar_outline(c, H, R)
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
    Returns (lower stone, upper stone, wooden peg), each (V, F), all in
    the quern's frame (peg on +x; turn the instances to set it)."""
    R, l, u, h = c["radius"], c["lower"], c["upper"], c["hole"]
    cone = c["cone"]
    zt = lambda r: l + cone * (1 - r / R)          # top of the lower stone
    lower = lathe([(0.0, zt(0) + 0.0), (R * 0.97, zt(R)), (R, zt(R) - 0.02), (R * 0.98, 0.0), (0.0, 0.0)],
                  c["segments"])
    g = 0.004
    upper = lathe([(h, zt(h) + g), (R, zt(R) + g), (R * 1.0, zt(R) + g + u),
                   (R * 0.92, zt(R) + g + u + 0.01), (h * 1.8, zt(0) + u * 0.85), (h, zt(0) + u * 0.75)],
                  c["segments"], closed=True)
    p = np.array([1.0, 0.0, 0.0]) * R * 0.78
    peg = tube([p + [0, 0, zt(R) + u * 0.6], p + [0, 0, zt(R) + u + c["peg"]]], c["peg_radius"], 7)
    return lower, upper, peg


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


# ------------------------------------------------------------ stage 7 models
# Each returns (V, F) in its own frame: z up, base at z = 0, centred on the
# z axis, front (for wall-standing things) toward +y.

def _box(sx, sy, sz, cx=0.0, cy=0.0, z0=0.0):
    """An axis-aligned box: sizes, centre (cx, cy), bottom at z0."""
    x0, x1, y0, y1, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z0 + sz
    V = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)
    Q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return V, np.array([t for q in Q for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))], np.int64)


def casserole(c, rng):
    """A wide, low cooking casserole: rounded base, sharp shoulder
    (carination), short upright rim, two small horizontal handles."""
    H, R, m, w = c["height"], c["radius"], c["mouth"], c["wall"]
    out = [(0.0, 0.0), (R * 0.6, H * 0.08), (R * 0.95, H * 0.45), (R, H * 0.62), (m, H * 0.8),
           (m, H), (m + w, H)]
    inner = [(m - w * 0.2, H), (m - w, H * 0.78), (R * 0.9, H * 0.55), (R * 0.55, H * 0.15), (0.0, H * 0.12)]
    V, F = lathe(inner + out[::-1], c["segments"])
    parts = [(V, F)]
    for k in (0, 1):
        u = np.array([math.cos(math.pi * k), math.sin(math.pi * k), 0.0])
        v = np.array([-u[1], u[0], 0.0])
        z = H * 0.62
        pts = [u * R * 0.98 + v * 0.03 + [0, 0, z], u * (R + 0.025) + v * 0.02 + [0, 0, z + 0.008],
               u * (R + 0.03) + [0, 0, z + 0.01], u * (R + 0.025) - v * 0.02 + [0, 0, z + 0.008],
               u * R * 0.98 - v * 0.03 + [0, 0, z]]
        parts.append(tube(pts, 0.007, 6))
    return merge(*parts)


def wine_jug(c, rng):
    """A jug: ring base, round body, narrow neck with a flared rim and one
    handle from the rim to the shoulder (at the back, -y)."""
    H, R, n, w = c["height"], c["radius"], c["neck"], c["wall"]
    out = [(0.0, 0.0), (R * 0.45, 0.0), (R * 0.42, 0.012), (R * 0.85, H * 0.15), (R, H * 0.38),
           (R * 0.85, H * 0.6), (n * 1.1, H * 0.75), (n, H * 0.9), (n * 1.35, H), (n * 1.4, H)]
    inner = [(n * 1.3, H + 0.002), (n - w, H * 0.9), (n - w, H * 0.75)]
    V, F = lathe(inner + out[::-1], c["segments"])
    ang = -math.pi / 2
    return merge((V, F), _handle(c, n * 1.2, R * 0.85, H * 0.95, H * 0.58, ang, 0.009, 0.05))


def cup(c, rng):
    """A small drinking cup / juglet-cup: flat base, rounded wall."""
    H, R, w = c["height"], c["radius"], c["wall"]
    out = [(0.0, 0.0), (R * 0.55, 0.0), (R * 0.85, H * 0.3), (R, H * 0.75), (R, H)]
    inner = [(R - w, H), (R - w, H * 0.75), (R * 0.8 - w, H * 0.3), (0.0, w * 1.5)]
    return lathe(inner + out[::-1], c["segments"])


def bowl(c, rng):
    """An open bowl on a low ring base, with a slightly incurved rim."""
    H, R, w = c["height"], c["radius"], c["wall"]
    out = [(0.0, H * 0.06), (R * 0.4, H * 0.06), (R * 0.42, 0.0), (R * 0.5, 0.0), (R * 0.85, H * 0.45),
           (R, H * 0.85), (R * 0.97, H)]
    inner = [(R * 0.97 - w, H), (R - w * 1.2, H * 0.82), (R * 0.82 - w, H * 0.45), (0.0, H * 0.12)]
    return lathe(inner + out[::-1], c["segments"])


def stone_mug(c, rng):
    """A chalkstone mug ('measuring cup'): cut with a knife, so its sides
    are flat facets; thick walls; one squared handle."""
    H, R, w, f = c["height"], c["radius"], c["wall"], c["facets"]
    out = [(0.0, 0.0), (R * 0.92, 0.0), (R, H * 0.08), (R * 1.05, H), (R * 1.05 - w * 0.3, H)]
    inner = [(R * 1.05 - w, H), (R - w, H * 0.2), (0.0, w)]
    V, F = lathe(inner + out[::-1], f)
    hx = R * 1.05 + c["handle"] / 2 - 0.004
    a = _box(c["handle"], c["handle"] * 0.7, H * 0.7, cx=hx, z0=H * 0.15)
    hole = c["handle"] * 0.45
    # Two bars and the grip leave a square hole, like the carved originals.
    top = _box(c["handle"], c["handle"] * 0.7, H * 0.16, cx=hx, z0=H * 0.69)
    bot = _box(c["handle"], c["handle"] * 0.7, H * 0.16, cx=hx, z0=H * 0.15)
    grip = _box(c["handle"] - hole, c["handle"] * 0.7, H * 0.7, cx=hx + hole / 2, z0=H * 0.15)
    return merge((V, F), top, bot, grip)


def stone_jug(c, rng):
    """A lathe-turned chalkstone jug: pedestal foot, turned grooves on the
    body, short neck and one carved handle."""
    H, R, n, w = c["height"], c["radius"], c["neck"], c["wall"]
    out = [(0.0, 0.0), (R * 0.55, 0.0), (R * 0.55, H * 0.05), (R * 0.4, H * 0.1), (R * 0.85, H * 0.2),
           (R, H * 0.4), (R * 0.985, H * 0.42), (R, H * 0.44), (R * 0.93, H * 0.62), (R * 0.915, H * 0.64),
           (R * 0.9, H * 0.66), (n * 1.1, H * 0.85), (n, H * 0.92), (n * 1.25, H), (n * 1.3, H)]
    inner = [(n * 1.2, H), (n - w * 0.6, H * 0.92), (n - w * 0.6, H * 0.8)]
    V, F = lathe(inner + out[::-1], c["segments"])
    return merge((V, F), _handle(c, n * 1.1, R * 0.92, H * 0.94, H * 0.6, -math.pi / 2, 0.016, 0.055))


def herodian_lamp(c, rng):
    """A 'Herodian' oil lamp: wheel-made round body with a filling hole in
    a sunken top, and a separate nozzle pared with a knife: flat top,
    concave sides, splayed spade-shaped end with the wick hole. Nozzle
    toward +x."""
    R, H, L = c["radius"], c["height"], c["nozzle"]
    body = lathe([(c["hole"], H * 0.78), (R * 0.55, H * 0.85), (R * 0.75, H), (R * 0.95, H * 0.8),
                  (R, H * 0.5), (R * 0.8, H * 0.1), (R * 0.45, 0.0), (0.0, 0.0)], c["segments"])
    # The nozzle: a loft of rounded-rectangle sections from the body out.
    secs = []
    # Narrow at the waist, then splayed into a spade: the knife-pared
    # concave sides of the Herodian nozzle.
    for t, half_w, top, bot in ((0.0, R * 0.42, H * 0.72, H * 0.12), (0.4, R * 0.24, H * 0.62, H * 0.15),
                                (0.8, R * 0.42, H * 0.58, H * 0.15), (1.0, R * 0.5, H * 0.56, H * 0.17)):
        x = R * 0.8 + L * t
        secs.append([(x, -half_w, bot), (x, half_w, bot), (x, half_w * 1.05, (bot + top) / 2),
                     (x, half_w, top), (x, -half_w, top), (x, -half_w * 1.05, (bot + top) / 2)])
    n = 6
    V = [p for s in secs for p in s]
    F = []
    for i in range(len(secs) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            F += [(a, b, b + n), (a, b + n, a + n)]
    e = (len(secs) - 1) * n
    F += [(e, e + 2, e + 1), (e, e + 3, e + 2), (e, e + 5, e + 3), (e + 5, e + 4, e + 3)]
    return merge(body, (np.array(V, float), np.array(F, np.int64)))


def basket(c, rng):
    """A palm-leaf basket: one plaited braid wound in courses, inside and
    out, with a rope along the rim and, if c has 'handles', two arched rope
    handles. Returns (body, ropes); the plait itself is in the material."""
    H, R, rb, w = c["height"], c["radius"], c["base"], c["wall"]
    belly = [(R * c["belly"], H * 0.55)] if "belly" in c else []
    out = [(0.0, 0.0), (rb, 0.0), (rb + 0.01, 0.012), *belly, (R, H)]
    inner = [(0.0, w * 1.2), (rb - w, w * 1.2), *[(r - w, z) for r, z in belly], (R - w, H)]
    J, cw = c["segments"], c["course"]
    V0, Q0, U0, r0 = _braid(out, cw, J)
    V1, Q1, U1, r1 = _braid(inner, cw, J)
    k = len(V0)
    lip = [(r0[j], r0[(j + 1) % J], k + r1[(j + 1) % J], k + r1[j]) for j in range(J)]
    F, UV = _quads(Q0 + [tuple(k + i for i in q) for q in Q1] + lip, U0 + U1 + [[(0, 0), (0.03, 0), (0.03, w), (0, w)]] * J)
    body = (np.concatenate([V0, V1]), F, UV)
    ring = [(R * math.cos(2 * math.pi * k / 24) - 0.0, R * math.sin(2 * math.pi * k / 24), H)
            for k in range(25)]
    ropes = [rope([np.array(p) - [w / 2 * math.cos(2 * math.pi * k / 24), w / 2 * math.sin(2 * math.pi * k / 24), 0]
                for k, p in enumerate(ring)], w * 0.9, 5)]
    h = c.get("handles")
    if h:
        half, rm = math.radians(h["spread_deg"] / 2), R - w / 2
        for side in (0.0, math.pi):
            path = []
            for i in range(h["steps"] + 1):
                t = i / h["steps"]
                a = side + half * math.cos(math.pi * t)
                # Up from the wall below the rim, over, and back down into it.
                up = math.sin(math.pi * t) ** 0.8
                path.append((rm * math.cos(a), rm * math.sin(a), H - h["set_in"] + (h["rise"] + h["set_in"]) * up))
            ropes.append(rope(path, h["thickness"] / 2, 6))
    return body, merge_uv(*ropes)


def flat_mat(c, rng):
    """A woven rush mat lying flat: a thin slab, its edges a little wavy,
    bound with a cord all round. Returns (mat, binding)."""
    T = c["thickness"]
    rb = T / 2 + c["binding"]
    L, W = c["length"] - 2 * rb, c["width"] - 2 * rb
    nx, ny = 12, 6
    V, F = [], []
    for k, z in enumerate((0.0, T)):
        for i in range(nx + 1):
            for j in range(ny + 1):
                x = -L / 2 + L * i / nx
                y = -W / 2 + W * j / ny
                if i in (0, nx) or j in (0, ny):
                    x += rng.uniform(-0.01, 0.01)
                    y += rng.uniform(-0.01, 0.01)
                V.append((x, y, z + (0.003 * math.sin(i * 1.3 + j) if k else 0.0)))
    idx = lambda k, i, j: k * (nx + 1) * (ny + 1) + i * (ny + 1) + j
    for i in range(nx):
        for j in range(ny):
            F += [(idx(1, i, j), idx(1, i + 1, j), idx(1, i + 1, j + 1)), (idx(1, i, j), idx(1, i + 1, j + 1), idx(1, i, j + 1))]
            F += [(idx(0, i, j), idx(0, i + 1, j + 1), idx(0, i + 1, j)), (idx(0, i, j), idx(0, i, j + 1), idx(0, i + 1, j + 1))]
    edge = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + \
           [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        F += [(idx(0, *a), idx(0, *b), idx(1, *b)), (idx(0, *a), idx(1, *b), idx(1, *a))]
    V, F = np.array(V, float), np.array(F, np.int64)
    # The warps run along the mat, the wefts across it.
    UV = V[F][:, :, :2] + V[F][:, :, 2:]
    path = [(V[idx(0, *e)] + V[idx(1, *e)]) / 2 * [1, 1, 0] + [0, 0, T / 2] for e in edge + edge[:1]]
    return (V, F, UV), rope(path, rb, 6)


def mat_roll(width, radius, pitch, core, seg=16):
    """A mat rolled up: a sheet wound in a spiral about the x axis, so its
    ends show the turns. The wefts run along the roll. The outer end of the
    sheet is at the bottom, going away toward +y."""
    turns = max(1.0, (radius - core) / pitch)
    n = int(round(turns * seg))
    t = pitch * 0.8
    V, arc = [], [0.0]
    for i in range(n + 1):
        r = radius - pitch * (n - i) / seg if turns > 1 else radius
        a = -math.pi / 2 - 2 * math.pi * (n - i) / seg
        for rr in (r, max(r - t, 0.002)):
            for x in (-width / 2, width / 2):
                V.append((x, rr * math.cos(a), rr * math.sin(a)))
        if i:
            arc.append(arc[-1] + 2 * math.pi / seg * r)
    Q, UQ = [], []
    w = width
    for i in range(n):
        a, b, u0, u1 = 4 * i, 4 * (i + 1), arc[i], arc[i + 1]
        Q += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
        UQ += [[(u0, 0), (u1, 0), (u1, w), (u0, w)], [(u0, 0), (u0, w), (u1, w), (u1, 0)],
               [(u0, 0), (u0, t), (u1, t), (u1, 0)], [(u0, 0), (u1, 0), (u1, t), (u0, t)]]
    for a, q in ((0, (0, 1, 3, 2)), (4 * n, (0, 2, 3, 1))):
        Q.append(tuple(a + k for k in q))
        UQ.append([(0, 0), (0, w), (t, w), (t, 0)] if a == 0 else [(0, 0), (t, 0), (t, w), (0, w)])
    F, UV = _quads(Q, UQ)
    return np.array(V, float), F, UV


def blanket(c, rng):
    """A folded wool blanket: a soft slab with rounded long edges."""
    sx, sy, sz = c["blanket"]
    V, F = [], []
    # An extruded rounded section along x.
    sec = [(-sy / 2 + 0.01, 0.0), (sy / 2 - 0.01, 0.0), (sy / 2, sz * 0.5), (sy / 2 - 0.01, sz),
           (-sy / 2 + 0.01, sz), (-sy / 2, sz * 0.5)]
    n = len(sec)
    for x in (-sx / 2, sx / 2):
        V += [(x, y, z) for y, z in sec]
    for k in range(n):
        a, b = k, (k + 1) % n
        F += [(a, b, b + n), (a, b + n, a + n)]
    F += [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)]
    F += [(n, n + 1, n + 2), (n, n + 2, n + 3), (n, n + 3, n + 4), (n, n + 4, n + 5)]
    return np.array(V, float), np.array(F, np.int64)


def rolled_mat(c, rng):
    """A sleeping mat rolled up for the day, lying along x, and (second
    part) two cords round it."""
    L, r = c["length"], c["radius"]
    V, F, UV = mat_roll(L, r, c["pitch"], c["core"])
    V = V + [0, 0, r]
    cords = []
    for x in (-L * 0.3, L * 0.3):
        # Snug on the outer turn, whose radius shrinks by one pitch round it.
        pts = []
        for k in range(21):
            a, rr = -math.pi / 2 - 2 * math.pi * (k % 20) / 20, r - c["pitch"] * (k % 20) / 20 + 0.002
            pts.append((x, rr * math.cos(a), r + rr * math.sin(a)))
        cords.append(tube(pts, 0.004, 4))
    return (V, F, UV), merge(*cords)


def low_table(c, rng):
    """A low wooden table: a plank top on four square legs. Each leg and
    the top are separate pieces, so the wood grain runs along each."""
    L, W, H, t, lg = c["length"], c["width"], c["height"], c["top"], c["leg"]
    parts = [_box(L, W, t, z0=H - t)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_box(lg, lg, H - t + 0.002, cx=sx * (L / 2 - lg * 1.5), cy=sy * (W / 2 - lg * 1.5)))
    # Two stretchers along the length, under the top.
    for sy in (-1, 1):
        parts.append(_box(L - lg * 3, lg * 0.7, lg * 0.8, cy=sy * (W / 2 - lg * 1.5), z0=H * 0.35))
    return merge(*parts)


def net_pile(c, rng):
    """A fishing net heaped in a pile: a lumpy low mound."""
    R, H = c["radius"], c["height"]
    seg, rings = 16, 6
    V = [(0.0, 0.0, H * 0.95)]
    for i in range(1, rings + 1):
        t = i / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            rr = R * math.sin(t * math.pi / 2) * (1 + rng.uniform(-0.12, 0.12)) * (1.15 if j % 5 == 0 else 1)
            V.append((rr * math.cos(a) * 1.3, rr * math.sin(a), max(0.0, H * math.cos(t * math.pi / 2) *
                                                                    (1 + rng.uniform(-0.15, 0.15)))))
    F = []
    for j in range(seg):
        F.append((0, 1 + j, 1 + (j + 1) % seg))
    for i in range(rings - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    last = 1 + (rings - 1) * seg
    c0 = len(V)
    V.append((0.0, 0.0, 0.0))
    for j in range(seg):
        F.append((c0, last + (j + 1) % seg, last + j))
    return np.array(V, float), np.array(F, np.int64)


def stone_sinker(c, rng):
    """A net sinker: a flattish oval pebble with a groove round its waist
    for the cord."""
    L, W, T = c["size"]
    prof = [(0.0, 0.0), (0.55, 0.06), (0.9, 0.2), (1.0, 0.42), (0.86, 0.5), (1.0, 0.58), (0.9, 0.8),
            (0.55, 0.94), (0.0, 1.0)]
    V, F = lathe([(r * W / 2, z * L) for r, z in prof], 10)
    V[:, 1] *= T / W
    # Lie it down: long axis along x, flat side down.
    return V[:, [2, 0, 1]] - [L / 2, 0, 0] + [0, 0, T / 2], F


def lead_sinker(c, rng):
    """A lead net weight: a sheet of lead rolled into a short tube."""
    L, r = c["length"], c["radius"]
    out = lathe([(r * 0.45, -L / 2), (r, -L / 2), (r, L / 2), (r * 0.45, L / 2)], 8, closed=True)
    V, F = out
    return V[:, [2, 0, 1]] + [0, 0, r], F


def fish_hook(c, rng):
    """A bronze fish hook: shank with an eye, bend and barbless point,
    lying on its side."""
    L, r = c["length"], c["wire"]
    pts = [(0.0, 0.0, L)]
    for k in range(1, 9):
        pts.append((0.0, 0.0, L - L * 0.7 * k / 8))
    for k in range(1, 10):
        a = math.pi * k / 9
        pts.append((L * 0.18 * (1 - math.cos(a)), 0.0, L * 0.3 - L * 0.18 * math.sin(a)))
    pts.append((L * 0.36, 0.0, L * 0.48))
    V, F = tube(pts, r, 5)
    return V[:, [2, 0, 1]] * [1, 1, 1] + [-L / 2, 0, r], F


def stone_anchor(c, rng):
    """A stone anchor: a rough basalt slab pierced with one hole for the
    rope, lying flat."""
    R, h, T = c["radius"], c["hole"], c["thickness"]
    seg = 14
    prof = [(h, -T * 0.4), (R * 0.85, -T / 2), (R, 0.0), (R * 0.85, T / 2), (h, T * 0.4)]
    V, F = lathe(prof, seg, closed=True)
    V[:, 0] *= c["oval"]
    V = V * (1 + np.array([rng.uniform(-0.04, 0.04) for _ in range(len(V))]))[:, None]
    return V + [0, 0, T / 2], F
