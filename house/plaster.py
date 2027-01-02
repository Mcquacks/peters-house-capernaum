"""Lime plaster on the inner walls of a rich house's best rooms: a thin coat
that follows the stones beneath, cut clean round doors and windows. Painted
bands and a coat on the outside where the preset asks for them."""

import math
import random

import numpy as np
from mathutils import Vector

from .roofs import _Mesh, _ccw, _union_loops, _wave
from .yard_checks import tree_of


def _holes(edge, segs):
    """(lo, hi, sill, top) along the room's edge for every opening in it."""
    a, u, n, L = edge
    out = []
    for w in segs:
        for op in w.openings:
            p = np.array(w.point(op.s)) - a
            if abs(p @ n) < 0.3 and -0.1 - op.width / 2 < p @ u < L + 0.1 + op.width / 2 and abs(np.array(w.u) @ u) > 0.9:   # one that spans two edges too
                out.append((p @ u - op.width / 2, p @ u + op.width / 2, op.sill, op.sill + op.height))
    return out


def _lines(lo, hi, step, cuts):
    """Even steps from lo to hi that also pass through every cut."""
    cuts = sorted({c for c in cuts if lo + 0.03 < c < hi - 0.03})
    keep = [v for v in np.linspace(lo, hi, max(2, round((hi - lo) / step) + 1))
            if v in (lo, hi) or all(abs(v - c) > step * 0.4 for c in cuts)]
    return np.array(sorted([*keep, *cuts]))


def _reach(tree, edge, hole, half, side, deep=0.03, clear=False):
    """The hole as it really is at the wall's inner face, where a window's
    sides are splayed: feel outward from its middle for the stones.
    deep: how far behind the face to feel. clear: keep off every stone there,
    also one that stands a little into the opening (not just off most), felt
    round the middle of the wall, so that the coats of both sides meet."""
    a, u, n, L = edge
    s0, s1, z0, z1 = hole
    mid = np.array([(s0 + s1) / 2, (z0 + z1) / 2])
    face = lambda s, z, d: Vector((*(a + u * s + n * (half - d)), z))
    def feel(ds, dz, far, near):
        ray = Vector((*(u * ds), dz))
        hits = []
        for q, d in [(q, d) for q in np.linspace(-0.47, 0.47, 15) for d in (half - 0.06, half - 0.03, half, half + 0.03, half + 0.06)] if clear else [(q, deep) for q in (-0.3, 0.0, 0.3)]:
            s = mid[0] + (q * (s1 - s0) if dz else 0)
            z = mid[1] + (q * (z1 - z0) if ds else 0)
            hit = tree.ray_cast(face(s, z, d), ray, far)
            hits.append(hit[3] if hit[0] else near)
        if clear:
            return min(max(min(hits), near - (0.025 if z0 > 0.05 else 0.0)), near + side)
        return min(max(np.median(hits), near), near + side)
    w, h = (s1 - s0) / 2, (z1 - z0) / 2
    return (mid[0] - feel(-1, 0, w + side, w), mid[0] + feel(1, 0, w + side, w),
            mid[1] - feel(0, -1, h + side, h) if z0 > 0.05 else -1.0, mid[1] + feel(0, 1, h + side, h))


def _butting(edge, segs):
    """Holes in the outside coat where a yard wall stands against the house."""
    a, u, n, L = edge
    out = []
    for w in segs:
        if w.kind == "court":
            for s in (0.0, w.length):
                p = np.array(w.point(s)) - a
                if abs(p @ n) < 0.35 and -0.1 < p @ u < L + 0.1 and abs(np.array(w.u) @ u) < 0.5:
                    out.append((p @ u - w.thickness / 2, p @ u + w.thickness / 2, -1.0, w.height))
    return out


def build(params, segs, collection, seed):
    """One coat per room in stone_walls -> plaster -> rooms, and one round
    the outside (plaster -> outside: what it changes)."""
    c = params["stone_walls"]["plaster"]
    o = _coat(params, segs, collection, seed, c, None)
    if "outside" in c:
        _coat(params, segs, collection, seed, {**c, **c["outside"]}, "outside")
    return o


def _within(p, P):
    """Is p inside the outline P?"""
    hit = False
    for (x0, y0), (x1, y1) in zip(P, [*P[1:], P[0]]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _wall_of(a, b, u, segs, outside):
    """The wall on an edge of a room's outline."""
    c = (a + b) / 2
    return min((q for q in segs if q.kind != "court" and abs(np.array(q.u) @ u) > 0.9) if outside else segs,
               key=lambda q: abs(q.project(c)[1]) + max(0, -q.project(c)[0], q.project(c)[0] - q.length))


def _coat(params, segs, collection, seed, c, outside):
    tree = tree_of([o for o in collection.objects if o.name.startswith("wall_") and not o.name.startswith("wall_plaster")])    # the stones, not the other side's coat
    rooms = {r["id"]: r["outline"] for r in params["roofs"]["rooms"]}
    m, step = _Mesh(), c["step"]
    m.mat, m.wound = "plaster", True
    if outside:                                    # the other way round: the free side is out
        loops = _union_loops({k: np.array(_ccw(P), float) for k, P in rooms.items()}, 0.12)
        polys = {f"outside_{k}": V[::-1] for k, (V, _) in enumerate(loops)}
    else:
        polys = {k: rooms[k] for k in c["rooms"]}
    coated = [rooms[k] for k in params["stone_walls"]["plaster"]["rooms"]]
    own = tree_of([o for o in collection.objects if o.name.startswith("wall_stones") and "yard" not in o.name])

    def past(p, u, n, w):
        """How far the stones of a house wall stand out past its end p (along
        u) beside an open side; 0 where a wall of the house carries on."""
        for q in segs:
            if q.kind != "court":
                for d in (u, n, -n):
                    t, off = q.project(p + d * 0.5)[:2]
                    if abs(off) < 0.1 and 0 < t < q.length:
                        return 0.0
        e = 0.0
        while e < 0.4 and own.ray_cast(Vector((*(p + u * (e + 0.02) + n * (w.thickness / 2 + 0.3)), w.height - 0.15)), Vector((*-n, 0)), 0.4)[0]:
            e += 0.02
        if e <= 0.05:
            return 0.0
        for off in np.linspace(-0.9, 0.9, 7) * w.thickness / 2:    # the stone of the end that stands out most
            for z in np.arange(0.1, w.height, 0.05):
                hit = own.ray_cast(Vector((*(p + u * (e + 0.15) + n * off), z)), Vector((*-u, 0)), 0.3)
                if hit[0] is not None:
                    e = max(e, e + 0.15 - hit[3])
        return e + 0.012

    # A stair's narrow shaft stays bare (skip: the courtyards without a coat), a little past its outline.
    leave = []
    for y in params.get("courtyards", []):
        if y["id"] in c.get("skip", ()):
            Q = np.array(y["outline"], float)
            mid = (Q.min(0) + Q.max(0)) / 2
            leave.append(Q + np.sign(Q - mid) * 0.3)

    def open_side(a, b):                           # a porch's open side: no wall
        v = (b - a) / np.linalg.norm(b - a)
        return "front_beams" in params and abs(_wall_of(a, b, v, segs, outside).project((a + b) / 2)[1]) > 0.06

    for rid, P in polys.items():
        P = np.array(P if outside else _ccw(P), float)
        bands = [b for b in c.get("bands", []) if rid in b["rooms"]]
        stripe = lambda z: next((k for k, b in enumerate(bands) if b["z"][0] < z < b["z"][1]), None)
        rng = random.Random(f"{seed}:plaster:{rid}")
        tone, wave = rng.uniform(*c["tone"]), _wave(rng, n=4, lo=0.7, hi=2.6)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            L = float(np.linalg.norm(b - a))
            u = (b - a) / L
            n = np.array([-u[1], u[0]])                        # into the room
            w = _wall_of(a, b, u, segs, outside)
            if open_side(a, b):
                continue
            half, edge = w.thickness / 2, (a, u, n, L)

            def turn(p, q):                                    # where the two inner faces meet
                v = (q - p) / np.linalg.norm(q - p)
                s = v[0] * u[1] - v[1] * u[0]
                k = v @ u
                if outside:                                    # signed: a corner of the house sticks out
                    return (half + c["corner"]) * (1 - k) / s if abs(s) > 0.2 else 0.0
                return half * (1 - k) / abs(s) if abs(s) > 0.2 else 0.0
            def far(p, q):                                     # hers and mine turn the same way
                v = (q - p) / np.linalg.norm(q - p)
                s = u[0] * v[1] - u[1] * v[0]
                return (half + c["corner"]) * (1 - v @ u) / s if abs(s) > 0.2 else 0.0
            s0, s1 = ((turn(P[i - 1], a), L - far(b, P[(i + 2) % len(P)])) if outside else
                      (turn(P[i - 1], a) - 0.05, L - turn(b, P[(i + 2) % len(P)]) + 0.05))
            # Past an open side the wall runs straight on, or ends: then the coat covers its end.
            ends = [past(a, -u, n, w) if open_side(P[i - 1], a) else False, past(b, u, n, w) if open_side(b, P[(i + 2) % len(P)]) else False]
            s0 = s0 if ends[0] is False else -ends[0]
            s1 = s1 if ends[1] is False else L + ends[1]
            real = _holes(edge, segs)
            # where the far side is coated too, the two coats meet in the middle of the jamb
            across = [a + u * (h[0] + h[1]) / 2 - n * (half + 0.15) for h in real]
            depth = [half if any(_within(p, R) for R in coated) or
                     (not outside and "outside" in c and not any(_within(p, R) for R in rooms.values())) else c["edge"] for p in across]
            holes = [_reach(tree, edge, h, half, c["splay"]) for h in real]
            backs = [_reach(tree, edge, h, half, params["stone_walls"]["plaster"]["splay"] if e == half else c["splay"], e - 0.03, e == half) for h, e in zip(real, depth)]    # both coats feel equally far
            if "reveal" in c:                                  # the coat turns the corner over the jamb stones
                r = c["reveal"]
                holes, backs = ([(h[0] + r, h[1] - r, h[2] + r if h[2] > 0 else h[2], h[3] - r) for h in H] for H in (holes, backs))
            deep = list(zip(holes, backs, depth))
            if outside:
                holes += _butting(edge, segs)
            S = _lines(s0, s1, step, [v for h in holes for v in h[:2]])
            Z = _lines(c.get("foot", -0.03), w.height - c["below_top"], step,
                       [v for h in holes for v in h[2:]] + [v for b in bands for v in b["z"]])

            # how far each spot of the wall stands out, felt on a finer grid
            fine = [(ds, dz) for ds in (-0.05, 0, 0.05) for dz in (-0.05, 0, 0.05)]
            D = np.full((len(S), len(Z)), np.nan)
            for x, s in enumerate(S):
                for y, z in enumerate(Z):
                    best = []
                    for ds, dz in fine:
                        ps = min(max(s + ds, s0 + 0.08), s1 - 0.08)
                        hit = tree.ray_cast(Vector((*(a + u * ps + n * (half + 0.3)), z + dz)), Vector((*-n, 0)), 0.45)
                        if hit[0] is not None and not (outside and hit[3] < 0.24):    # a yard wall in front is not this wall
                            best.append(half + 0.3 - hit[3])
                    if best:
                        D[x, y] = max(best)
            D = np.where(np.isnan(D), half, np.maximum(D, half - 0.03))
            M = D.copy()
            for _ in range(c["smooth"]):                       # soft hollows between the stones
                Q = np.pad(M, 1, mode="edge")
                M = np.maximum(D, (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4)
            M += c["thick"]
            if outside:                                        # both faces meet on the corner
                for k, off in ((0, abs(s0)), (-1, abs(s1 - L))):    # where the wall runs straight on, the coat is even
                    M[k] = half + (c["corner"] if off > 1e-3 else c["thick"] + 0.008)
            inside = lambda s, z: any(h[0] - 1e-6 < s < h[1] + 1e-6 and h[2] - 1e-6 < z < h[3] + 1e-6 for h in holes)
            bare = lambda s: outside and any(_within(a + u * s + n * (half + 0.15), Q) for Q in leave)
            cell = np.array([[not inside((S[x] + S[x + 1]) / 2, (Z[y] + Z[y + 1]) / 2) and not bare((S[x] + S[x + 1]) / 2) for y in range(len(Z) - 1)] for x in range(len(S) - 1)])
            front, back = {}, {}

            def splayed(s, z):                                 # the same spot at the back of a splayed opening
                for h, d, e in deep:
                    if h[0] - 1e-6 < s < h[1] + 1e-6 and h[2] - 1e-6 < z < h[3] + 1e-6:
                        return np.interp(s, h[:2], d[:2]), np.interp(z, h[2:], d[2:]), e
                return s, z, c["edge"]

            def vert(x, y, into=False, band=None):
                store, key = back if into else front, (x, y, band)
                if key not in store:
                    s, z, e = splayed(S[x], Z[y]) if into and "reveal" in c else (S[x], Z[y], c["edge"])
                    p = a + u * s + n * (half - e if into else M[x, y])
                    t = tone * (1 + c["uneven"] * wave((S[x] + 7 * i, Z[y] * 1.7)))
                    store[key] = m.vert((*p, z), [k * t for k in (c["color"] if band is None else bands[band]["color"])])
                return store[key]
            for x, end in ((0, ends[0]), (len(S) - 1, ends[1])):
                end = end and not bare(S[x])
                for y in range(len(Z) - 1) if end else ():     # the end of the wall, to its middle
                    m.mat = "plaster"
                    f, g = ([m.vert((*(a + u * S[x] + n * o), Z[j]), [k * tone for k in c["color"]]) for j in (y, y + 1)] for o in (M[x, y], 0.0))
                    m.face([f[0], f[1], g[1], g[0]] if x else [g[0], g[1], f[1], f[0]])
            for x in range(len(S) - 1):
                for y in range(len(Z) - 1):
                    if not cell[x, y]:
                        continue
                    band = stripe((Z[y] + Z[y + 1]) / 2)
                    m.mat = "plaster" if band is None else bands[band]["mat"]
                    m.face([vert(*q, band=band) for q in ((x + 1, y), (x, y), (x, y + 1), (x + 1, y + 1))], True)
                    if outside and y == 0:                     # the coat's lower edge, over the bare stones
                        m.face([vert(x, y), vert(x + 1, y), vert(x + 1, y, True), vert(x, y, True)])
                    if outside and y == len(Z) - 2:            # and its top, seen where a stair or a ladder comes up
                        m.face([vert(x + 1, y + 1), vert(x, y + 1), vert(x, y + 1, True), vert(x + 1, y + 1, True)])
                    if band is not None and bands[band]["z"][0] > 0 and bands[band]["z"][1] - bands[band]["z"][0] < 0.2:    # thin lines stop at the edge of an opening
                        band = None
                        m.mat = "plaster"
                    for (dx, dy), (p, q) in {(-1, 0): ((x, y), (x, y + 1)), (1, 0): ((x + 1, y + 1), (x + 1, y)),
                                             (0, -1): ((x + 1, y), (x, y)), (0, 1): ((x, y + 1), (x + 1, y + 1))}.items():
                        X, Y = x + dx, y + dy
                        if 0 <= X < cell.shape[0] and 0 <= Y < cell.shape[1] and not cell[X, Y]:
                            m.face([vert(*q, band=band), vert(*p, band=band), vert(*p, True, band), vert(*q, True, band)])
    o = m.to_object("wall_plaster_outside" if outside else "wall_plaster", collection)
    print(f"[plaster] {outside or ', '.join(c['rooms'])}: {len(o.data.polygons):,} faces")
    return o
