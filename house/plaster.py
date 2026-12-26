"""Lime plaster on the inner walls of a rich house's best rooms: a thin coat
that follows the stones beneath, cut clean round doors and windows."""

import math
import random

import numpy as np
from mathutils import Vector

from .roofs import _Mesh, _ccw, _wave
from .yard_checks import tree_of


def _holes(edge, segs):
    """(lo, hi, sill, top) along the room's edge for every opening in it."""
    a, u, n, L = edge
    out = []
    for w in segs:
        for op in w.openings:
            p = np.array(w.point(op.s)) - a
            if abs(p @ n) < 0.3 and -0.1 < p @ u < L + 0.1 and abs(np.array(w.u) @ u) > 0.9:
                out.append((p @ u - op.width / 2, p @ u + op.width / 2, op.sill, op.sill + op.height))
    return out


def _lines(lo, hi, step, cuts):
    """Even steps from lo to hi that also pass through every cut."""
    cuts = sorted({c for c in cuts if lo + 0.03 < c < hi - 0.03})
    keep = [v for v in np.linspace(lo, hi, max(2, round((hi - lo) / step) + 1))
            if v in (lo, hi) or all(abs(v - c) > step * 0.4 for c in cuts)]
    return np.array(sorted([*keep, *cuts]))


def _reach(tree, edge, hole, half, side):
    """The hole as it really is at the wall's inner face, where a window's
    sides are splayed: feel outward from its middle for the stones."""
    a, u, n, L = edge
    s0, s1, z0, z1 = hole
    mid = np.array([(s0 + s1) / 2, (z0 + z1) / 2])
    face = lambda s, z: Vector((*(a + u * s + n * (half - 0.03)), z))
    def feel(ds, dz, far, near):
        ray = Vector((*(u * ds), dz))
        hits = []
        for q in (-0.3, 0.0, 0.3):
            s = mid[0] + (q * (s1 - s0) if dz else 0)
            z = mid[1] + (q * (z1 - z0) if ds else 0)
            hit = tree.ray_cast(face(s, z), ray, far)
            hits.append(hit[3] if hit[0] else near)
        return min(max(np.median(hits), near), near + side)
    w, h = (s1 - s0) / 2, (z1 - z0) / 2
    return (mid[0] - feel(-1, 0, w + side, w), mid[0] + feel(1, 0, w + side, w),
            mid[1] - feel(0, -1, h + side, h) if z0 > 0.05 else -1.0, mid[1] + feel(0, 1, h + side, h))


def build(params, segs, collection, seed):
    """One coat per room in stone_walls -> plaster -> rooms."""
    c = params["stone_walls"]["plaster"]
    tree = tree_of([o for o in collection.objects if o.name.startswith("wall_")])
    rooms = {r["id"]: r["outline"] for r in params["roofs"]["rooms"]}
    m, step = _Mesh(), c["step"]
    m.mat, m.wound = "plaster", True
    for rid in c["rooms"]:
        P = np.array(_ccw(rooms[rid]), float)
        rng = random.Random(f"{seed}:plaster:{rid}")
        tone, wave = rng.uniform(*c["tone"]), _wave(rng, n=4, lo=0.7, hi=2.6)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            L = float(np.linalg.norm(b - a))
            u = (b - a) / L
            n = np.array([-u[1], u[0]])                        # into the room
            w = min(segs, key=lambda q: abs(q.project((a + b) / 2)[1]) + max(0, -q.project((a + b) / 2)[0], q.project((a + b) / 2)[0] - q.length))
            half, edge = w.thickness / 2, (a, u, n, L)

            def turn(p, q):                                    # where the two inner faces meet
                v = (q - p) / np.linalg.norm(q - p)
                s = v[0] * u[1] - v[1] * u[0]
                k = v @ u
                return half * (1 - k) / abs(s) if abs(s) > 0.2 else 0.0
            s0, s1 = turn(P[i - 1], a) - 0.05, L - turn(b, P[(i + 2) % len(P)]) + 0.05
            holes = [_reach(tree, edge, h, half, c["splay"]) for h in _holes(edge, segs)]
            S = _lines(s0, s1, step, [v for h in holes for v in h[:2]])
            Z = _lines(-0.03, w.height - c["below_top"], step, [v for h in holes for v in h[2:]])

            # how far each spot of the wall stands out, felt on a finer grid
            fine = [(ds, dz) for ds in (-0.05, 0, 0.05) for dz in (-0.05, 0, 0.05)]
            D = np.full((len(S), len(Z)), np.nan)
            for x, s in enumerate(S):
                for y, z in enumerate(Z):
                    best = []
                    for ds, dz in fine:
                        ps = min(max(s + ds, s0 + 0.08), s1 - 0.08)
                        hit = tree.ray_cast(Vector((*(a + u * ps + n * (half + 0.3)), z + dz)), Vector((*-n, 0)), 0.45)
                        if hit[0] is not None:
                            best.append(half + 0.3 - hit[3])
                    if best:
                        D[x, y] = max(best)
            D = np.where(np.isnan(D), half, np.maximum(D, half - 0.03))
            M = D.copy()
            for _ in range(c["smooth"]):                       # soft hollows between the stones
                Q = np.pad(M, 1, mode="edge")
                M = np.maximum(D, (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4)
            M += c["thick"]
            inside = lambda s, z: any(h[0] - 1e-6 < s < h[1] + 1e-6 and h[2] - 1e-6 < z < h[3] + 1e-6 for h in holes)
            cell = np.array([[not inside((S[x] + S[x + 1]) / 2, (Z[y] + Z[y + 1]) / 2) for y in range(len(Z) - 1)] for x in range(len(S) - 1)])
            front, back = {}, {}

            def vert(x, y, into=False):
                store = back if into else front
                if (x, y) not in store:
                    p = a + u * S[x] + n * (half - c["edge"] if into else M[x, y])
                    t = tone * (1 + c["uneven"] * wave((S[x] + 7 * i, Z[y] * 1.7)))
                    store[x, y] = m.vert((*p, Z[y]), [k * t for k in c["color"]])
                return store[x, y]
            for x in range(len(S) - 1):
                for y in range(len(Z) - 1):
                    if not cell[x, y]:
                        continue
                    m.face([vert(x + 1, y), vert(x, y), vert(x, y + 1), vert(x + 1, y + 1)], True)
                    for (dx, dy), (p, q) in {(-1, 0): ((x, y), (x, y + 1)), (1, 0): ((x + 1, y + 1), (x + 1, y)),
                                             (0, -1): ((x + 1, y), (x, y)), (0, 1): ((x, y + 1), (x + 1, y + 1))}.items():
                        X, Y = x + dx, y + dy
                        if 0 <= X < cell.shape[0] and 0 <= Y < cell.shape[1] and not cell[X, Y]:
                            m.face([vert(*q), vert(*p), vert(*p, True), vert(*q, True)])
    o = m.to_object("wall_plaster", collection)
    print(f"[plaster] {', '.join(c['rooms'])}: {len(o.data.polygons):,} faces")
    return o
