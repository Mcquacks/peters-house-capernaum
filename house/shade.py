"""Stage 3: the reed shade over an open shed.

Not a roof: two forked poles carry a cross pole along the open front, thin
rafters run from it back onto the wall, and a loose layer of reeds lies
across them, held down by long canes and tied with cord. Gaps are left, so
spots of light come through. It falls gently toward the front. Every size
comes from params["shade"]. "walls" names the walls to its left, right and
back, as seen from the back; an open side is given as a "line" of two plan
points instead, and a back wall that bends as a "path" of plan points.
"""

import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .roofs import _Mesh, _shade, tube


def _line(w, side):
    """A wall's face as (point, direction): side = +1 / -1 along its normal."""
    n = np.array(w.n) * side * w.thickness / 2
    return np.array(w.a) + n, np.array(w.u)


def _cross(p, u, q, v):
    """Where two plan lines meet."""
    t = ((q - p)[0] * v[1] - (q - p)[1] * v[0]) / (u[0] * v[1] - u[1] * v[0])
    return p + u * t


def _loop_tie(m, c, ax, half, r, turns, rgb, rng):
    """Cord wound round something: 'turns' loops about the axis ax, half = the
    loop's two half sizes across it (sideways, up)."""
    ax = ax / np.linalg.norm(ax)
    s = np.cross(ax, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    up = np.cross(s, ax)
    a = np.linspace(0, 2 * math.pi * turns, 10 * turns + 1) + rng.uniform(0, 6)
    along = np.linspace(-1, 1, len(a)) * r * turns
    C = c + ax * along[:, None] + s * (np.cos(a) * half[0])[:, None] + up * (np.sin(a) * half[1])[:, None]
    was, m.mat = m.mat, "twine"
    tube(m, C, r, 4, rgb)
    m.mat = was


def build(params, segs, stones, collection, seed):
    """The shade as one object. stones: the finished walls, so the rafters
    lie on the real top stones. Returns (object, facts for the checks)."""
    c = params["shade"]
    rng = random.Random(f"{seed}:shade")
    by = {w.id: w for w in segs}
    mid = np.mean(params["sheds"][0], axis=0)

    def face(wid):
        if isinstance(wid, dict):
            p, q = (np.array(x, float) for x in wid["line"])
            return p, (q - p) / np.linalg.norm(q - p)
        w = by[wid]
        side = 1 if (mid - np.array(w.a)) @ np.array(w.n) > 0 else -1
        return _line(w, side)
    W, E = face(c["walls"]["left"]), face(c["walls"]["right"])
    path = np.array(c["walls"]["back"]["path"], float) if isinstance(c["walls"]["back"], dict) else None
    back = by[c["walls"]["back"]] if path is None else None
    trees = [BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in stones]

    def ground_top(p, r, u=None):
        """The highest stone under a rafter's end (running along u)."""
        z = []
        if u is not None:
            q = [p + u * k + np.array([-u[1], u[0]]) * e for k in np.linspace(-c["bearing"] / 2, c["bearing"] / 2, 5) for e in (-r, 0, r)]
            hits = [t.ray_cast(Vector((*x, 5.0)), Vector((0, 0, -1)))[0] for x in q for t in trees]
            return max(h.z for h in hits if h is not None)
        for dx in (-r, 0, r):
            for dy in np.linspace(-c["bearing"] / 2, c["bearing"] / 2, 5):
                for t in trees:
                    h = t.ray_cast(Vector((p[0] + dx, p[1] + dy, 5.0)), Vector((0, 0, -1)))
                    if h[0] is not None:
                        z.append(h[0].z)
        return max(z)

    m = _Mesh()
    col, var = params["roofs"]["colors"], params["roofs"]["colors"]["variation"]
    wood = lambda: _shade(col["timber"], var, rng)
    cord = c["cord"]
    twine = lambda: _shade(cord["color"], var, rng)

    # ------------------------------------------------- poles and cross pole
    m.mat = "timber"
    P = [np.array(p, float) for p in c["poles"]["at"]]
    f0, fu = P[0], (P[1] - P[0]) / np.linalg.norm(P[1] - P[0])
    side_gap, rc, rp = c["side_gap"], c["cross"]["radius"], c["poles"]["radius"]
    x0 = _cross(f0, fu, *W) + fu * side_gap
    x1 = _cross(f0, fu, *E) - fu * side_gap
    zf = c["front_clear"]                                   # underside of the cross pole
    k = 9
    f = np.linspace(0, 1, k)
    bend = c["cross"]["bend"] * np.sin(math.pi * f)
    X = x0 + (x1 - x0) * f[:, None]
    fn = np.array([-fu[1], fu[0]])
    Xc = np.column_stack([X + fn * bend[:, None], np.full(k, zf + rc)])
    tube(m, Xc, [rc * rng.uniform(0.9, 1.0) for _ in f], c["poles"]["sides"], wood())

    def cross_at(p, u):
        """The cross pole's middle where a plan line crosses it."""
        q = _cross(f0, fu, p, u)
        t = np.clip((q - x0) @ fu / np.linalg.norm(x1 - x0), 0, 1)
        return np.array([np.interp(t, f, Xc[:, i]) for i in range(3)])
    for p in P:
        rgb, z = wood(), np.linspace(-c["poles"]["planted"], zf + 0.01, 8)
        top = cross_at(p, fn)[:2]
        fr = np.clip(z / zf, 0, 1)[:, None]
        lean = np.sin(math.pi * fr[:, 0]) * c["poles"]["bend"] * rng.choice((-1, 1))
        C = p + (top - p) * fr + fu * lean[:, None]
        tube(m, np.column_stack([C, z]), [rp[0] + (rp[1] - rp[0]) * a for a in fr[:, 0]], c["poles"]["sides"], rgb)
        for s in (-1, 1):                                    # the fork the cross pole lies in
            a = np.array([*top, zf - c["poles"]["fork"]])
            b = np.array([*(top + fn * s * (rc + 0.018)), zf + rc])
            tube(m, [a, (a + b) / 2 + [*(fn * s * 0.022), 0], b, b + [0, 0, rc * rng.uniform(0.9, 1.5)]],
                 [0.03, 0.027, 0.022, 0.016], 7, rgb)
        _loop_tie(m, np.array([*top, zf + rc * 0.6]), np.array([*fu, 0.0]), (rc + 0.03, rc + 0.022),
                  cord["radius"], cord["turns"], twine(), rng)

    # -------------------------------------------------------------- rafters
    q = c["rafters"]
    if path is None:
        bp, bu = np.array(back.a), np.array(back.u)
        lines = ((bp, bu, q["inset"]), (f0, fu, q["inset"]))
    else:                                      # a bent wall: measured along its bend
        unit = lambda v: v / np.linalg.norm(v)
        path[0], path[-1] = (_cross(path[0], unit(path[1] - path[0]), *W), _cross(path[-1], unit(path[-1] - path[-2]), *E))
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        lines = ((f0, fu, q["inset"]),)
    n, rafters = q["count"], []
    for i in range(n):
        t = (i + (rng.uniform(-q["jitter"], q["jitter"]) if 0 < i < n - 1 else 0.0)) / (n - 1)
        r = rng.uniform(*q["radius"])
        ends = []
        if path is not None:
            d = q["inset"] + (run[-1] - 2 * q["inset"]) * t
            ends.append(np.array([np.interp(d, run, path[:, k]) for k in (0, 1)]))
        for p, u, inset in lines:
            a, b = _cross(p, u, *W), _cross(p, u, *E)
            e = (b - a) / np.linalg.norm(b - a)
            ends.append(a + e * inset + (b - a - 2 * e * inset) * t)
        u = (ends[1] - ends[0]) / np.linalg.norm(ends[1] - ends[0])
        a = ends[0] - u * c["bearing"] / 2
        L0 = np.linalg.norm(ends[1] - a)
        L = L0 + rng.uniform(*q["overhang"])
        z0 = ground_top(ends[0], r, None if path is None else u) + r - q["bite"]
        z1 = cross_at(ends[1], u)[2] + rc + r - q["bite"] / 2
        s = np.unique(np.concatenate([np.linspace(0, L, 12), [c["bearing"], L0]]))
        v = np.clip((s - c["bearing"]) / (L0 - c["bearing"]), 0, None)
        z = z0 + (z1 - z0) * v - q["sag"] * rng.uniform(0.6, 1.0) * np.sin(math.pi * np.clip(v, 0, 1))
        bow = rng.uniform(-1, 1) * q["bend"] * np.sin(math.pi * s / L)
        C = np.column_stack([a + u * s[:, None] + np.array([-u[1], u[0]]) * bow[:, None], z])
        rr = r * np.linspace(1.0, q["taper"], len(s))
        tube(m, C, rr, q["sides"], wood())
        rafters.append((C, rr, s))
        _loop_tie(m, cross_at(ends[1], u) + [0, 0, rc * 0.7], np.array([*u, 0.0]) * 0.7 + np.array([*fu, 0.0]) * 0.7,
                  (rc + 0.02, rc + r + 0.012), cord["radius"], cord["turns"], twine(), rng)

    # ---------------------------------------------------------------- reeds
    m.mat = "reed"
    c_r = c["reeds"]
    span = min(s[-1] for _, _, s in rafters)

    def bed(d):
        """Tops of the rafters a distance d along them: (k, 3) from left to right."""
        return np.array([[np.interp(d, s, C[:, i]) for i in range(3)] + np.array([0, 0, np.interp(d, s, rr)])
                         for C, rr, s in rafters])

    def lay(d, r, lift):
        """One reed across the rafters; some are short and overlap others."""
        B = bed(d)
        l, rt = np.array([*_near(W, B[0]), 0.0]), np.array([*_near(E, B[-1]), 0.0])
        ue = (B[-1] - B[0]) / np.linalg.norm(B[-1] - B[0])
        A0 = B[0] - ue * max(0.0, np.linalg.norm(l[:2] - B[0, :2]) - side_gap - rng.uniform(0, c_r["end_jitter"]))
        A1 = B[-1] + ue * max(0.0, np.linalg.norm(rt[:2] - B[-1, :2]) - side_gap - rng.uniform(0, c_r["end_jitter"]))
        A0[2] = B[0, 2] - 0.01
        A1[2] = B[-1, 2] - 0.01
        Q = np.vstack([A0, B, A1])
        if rng.random() < c_r["short_share"]:
            cut = rng.randrange(1, len(B))
            Q = Q[: cut + 2] if rng.random() < 0.5 else Q[cut:]
        off = np.array([0, 0, r + lift])
        R = []
        for a, b in zip(Q, Q[1:]):
            R += [a, (a + b) / 2 - [0, 0, c_r["sag"]]]
        R = np.array(R + [Q[-1]]) + off
        skew = rng.uniform(-1, 1) * c_r["skew"]
        R[:, 1 if path is None else 0] += np.linspace(-skew, skew, len(R))
        tube(m, R, r, c_r["sides"], _shade(col["reed"], c_r["variation"], rng))
    layers = 0
    for layer in c_r["layers"]:
        d, stop = layer["from"] * span + 0.02, layer["to"] * span - 0.02
        while d < stop:
            r = rng.uniform(*c_r["radius"])
            lay(d, r, layer["lift"])
            d += 2 * r + (rng.uniform(*c_r["hole"]) if rng.random() < layer["hole_chance"] else rng.uniform(*layer["gap"]))
            layers += 1

    # ------------------------------------- canes on top, tied to the rafters
    for i in c["canes"]["over"]:
        C, rr, s = rafters[i]
        r, lift = c["canes"]["radius"], c["canes"]["lift"]
        dd = np.linspace(c["bearing"] + 0.1, s[-1] - 0.05, 9)
        K = np.array([[np.interp(d, s, C[:, j]) for j in range(3)] for d in dd])
        two = np.interp(dd, [0, span * c_r["layers"][-1]["to"], span * c_r["layers"][-1]["to"] + 0.1, 99], [1, 1, 0, 0])
        K[:, 2] += np.interp(dd, s, rr) + lift + two * c_r["layers"][-1]["lift"] + r
        m.mat = "reed"
        tube(m, K, r, 6, _shade(col["reed"], var, rng))
        ax = K[-1] - K[0]
        for j in range(1, len(dd) - 1, c["canes"]["tie_every"]):
            low = np.array([np.interp(dd[j], s, C[:, e]) for e in range(3)])
            _loop_tie(m, (low + K[j]) / 2, ax, (np.interp(dd[j], s, rr) + 0.008, (K[j] - low)[2] / 2 + np.interp(dd[j], s, rr) + 0.006),
                      cord["radius"], cord["turns"], twine(), rng)
    obj = m.to_object("shed_shade", collection)
    return obj, {"rafters": rafters, "reeds": layers, "poles": [p.tolist() for p in P]}


def _near(line, p):
    """The point of a plan line nearest to p."""
    q, u = line
    return q + u * ((np.asarray(p[:2]) - q) @ u)
