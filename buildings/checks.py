"""python -m buildings.checks [KEY ...] : walk every building as a player, and
hold its collision against what can be seen.

    reach    a player 1.8 m tall and 0.6 m wide, who steps up 0.45 m at most,
             walks (a grid of 0.1 m, on every level) from the plan's start to
             every place named on the plan, and to the roof where steps lead up
    bump     what is seen but not solid: visible points between 0.5 m and 1.75 m
             above where the player can stand that reach over 0.1 m into the
             player's body
    ghost    what is solid but not seen: collision sides with nothing visible near
    fall     edges over 1 m high that can be walked off without a rail"""

import math
import sys
from collections import deque

import numpy as np
import shapely
from shapely.geometry import Point
from shapely.ops import unary_union

R, TALL, STEP, G = 0.3, 1.8, 0.45, 0.1


class Walk:
    def __init__(self, b, land=None, tall=TALL):
        self.b, self.tall = b, tall
        x0, y0, x1, y1 = b.p.box
        self.x0, self.y0 = x0 - 0.5, y0 - 0.5
        self.nx, self.ny = int((x1 - x0 + 1) / G) + 1, int((y1 - y0 + 1) / G) + 1
        X, Y = np.meshgrid(self.x0 + np.arange(self.nx) * G, self.y0 + np.arange(self.ny) * G, indexing="ij")
        self.X, self.Y = X, Y
        base = land(X, Y) if land else np.zeros_like(X)
        self.tops = [(base, np.ones_like(X, bool), "ground")]
        self.body = []
        for q, z0, z1, name in b.solid:
            near = q.buffer(R - 0.03, 6)
            a, c, d, e = near.bounds
            i0, i1 = max(0, int((a - self.x0) / G)), min(self.nx, int((d - self.x0) / G) + 2)
            j0, j1 = max(0, int((c - self.y0) / G)), min(self.ny, int((e - self.y0) / G) + 2)
            if i1 <= i0 or j1 <= j0:
                continue
            sl = (slice(i0, i1), slice(j0, j1))
            M = shapely.contains_xy(near, X[sl], Y[sl])
            T = shapely.contains_xy(q.buffer(0.1), X[sl], Y[sl])
            self.body.append((sl, M, z0, z1, name))
            self.tops.append((sl, T, z1, name))
        # levels a player could stand on at each cell, highest support first
        L = [[[] for _ in range(self.ny)] for _ in range(self.nx)]
        for i in range(self.nx):
            for j in range(self.ny):
                L[i][j].append(float(base[i, j]))
        for sl, T, z1, name in self.tops[1:]:
            for i, j in np.argwhere(T):
                L[i + sl[0].start][j + sl[1].start].append(z1)
        self.block = {}
        B = [[[] for _ in range(self.ny)] for _ in range(self.nx)]
        for sl, M, z0, z1, name in self.body:
            for i, j in np.argwhere(M):
                B[i + sl[0].start][j + sl[1].start].append((z0, z1, name))
        self.L, self.B = L, B

    def stand(self, i, j, z):
        """Can the player's body be here with its feet at z (or stepping up onto what is within a step)?"""
        for z0, z1, _ in self.B[i][j]:
            if z1 > z + STEP and z0 < z + self.tall:
                return False
        return True

    def levels(self, i, j):
        """Heights where feet can rest: the support under them, or what a step reaches."""
        return [z for z in dict.fromkeys(round(z, 3) for z in self.L[i][j]) if self.stand(i, j, z)]

    def cell(self, p):
        return round((p[0] - self.x0) / G), round((p[1] - self.y0) / G)

    def flood(self, start):
        i, j = self.cell(start)
        z = [q for q in self.levels(i, j) if q < 0.5]
        if not z:
            return {}
        s = (i, j, max(z))
        seen, Q, cache = {s: None}, deque([s]), {}
        self.falls = {}
        while Q:
            i, j, z = Q.popleft()
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + c
                if not (0 <= u < self.nx and 0 <= v < self.ny):
                    continue
                if (u, v) not in cache:
                    cache[u, v] = self.levels(u, v)
                ok = [q for q in cache[u, v] if q <= z + STEP]
                if not ok:
                    for n in range(2, 6):                                  # an edge: nothing to stand on close by, a drop just beyond
                        u, v = i + a * n, j + c * n
                        if not (0 <= u < self.nx and 0 <= v < self.ny) or not self.stand(i + a * (n - 1), j + c * (n - 1), z):
                            break
                        if (u, v) not in cache:
                            cache[u, v] = self.levels(u, v)
                        low = [q for q in cache[u, v] if q <= z + STEP]
                        if low:
                            if z - max(low) > 1.0 and self.stand(u, v, z):
                                self.falls[(i, j)] = round(z - max(low), 1)
                            break
                    continue
                q = max(ok)
                if z - q > 1.0:
                    if self.stand(u, v, z):
                        self.falls[(i, j)] = round(z - q, 1)
                    continue
                if (u, v, q) not in seen:
                    seen[u, v, q] = (i, j, z)
                    Q.append((u, v, q))
        return seen


def seen_points(b, step=1):
    """Points on everything visible (corners and the middles of its faces)."""
    import bpy
    out = []
    for o in b.things:
        if o.name.endswith(("_ground", "_water", "_plants")):
            continue
        me = o.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        C = np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get("center", C)
        V, C = V.reshape(-1, 3), C.reshape(-1, 3)
        E = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", E)
        A, B = V[E[::2]], V[E[1::2]]
        l = np.linalg.norm(B - A, axis=1)                                  # long edges: points all along them
        more = [A[l > 0.2] + (B - A)[l > 0.2] * t for t in np.linspace(0.05, 0.95, 24)]
        V = np.concatenate([V, C, *more])
        M = np.array(o.matrix_world)
        out.append((V @ M[:3, :3].T + M[:3, 3], o.name))
    return out


def check(key, params, verbose=True):
    import bpy
    from .build import make
    from .catalog import CATALOG
    from .plans import find
    label, key = key, key.removesuffix("_m")                               # "_m": the mirrored one
    b, scene = make(find(key), params, with_land=False, mirror=label != key)
    spec = CATALOG[key]
    w = Walk(b, b.land_height(spec.get("land", {})), spec.get("tall", TALL))
    if not b.p.walk:                                                       # a breakwater: nobody walks there
        print(f"{label:10s} OK  no walk on this plan")
        return [], {}, {}, {}
    start, goals, _ = b.p.walk
    start = b.place(start)
    seen = w.flood(start)
    cells = {}
    for i, j, z in seen:
        cells.setdefault((i, j), []).append(z)
    miss = []
    for goal, p in {**goals, **spec.get("goals", {})}.items():
        p = b.place(p)
        i, j = w.cell(p)
        lo = p[2] if len(p) > 2 else None
        if not any((lo is None or abs(z - lo) < 0.35) for a in range(-3, 4) for c in range(-3, 4) for z in cells.get((i + a, j + c), ())):
            miss.append(goal)
    n = len(goals) + len(spec.get("goals", {}))
    # what is seen inside the player's body
    occ = np.full((w.nx, w.ny, 2), np.nan)
    for (i, j), z in cells.items():
        occ[i, j] = min(z), max(z) if max(z) > 2.0 else np.nan            # on the ground, and on a roof
    head = occ.copy()
    for k in (0, 1):                                                       # a cell further out: a body is 0.3 m deep, not a point
        o = np.pad(occ[:, :, k], 1, constant_values=np.nan)
        near = np.stack([o[1 + a:w.nx + 1 + a, 1 + c:w.ny + 1 + c] for a in (-1, 0, 1) for c in (-1, 0, 1)])
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore")
            occ[:, :, k], head[:, :, k] = np.nanmax(near, 0), np.nanmin(near, 0)
    bump = {}
    for P, name in seen_points(b):
        I, J = np.round((P[:, 0] - w.x0) / G).astype(int), np.round((P[:, 1] - w.y0) / G).astype(int)
        ok = (I >= 0) & (J >= 0) & (I < w.nx) & (J < w.ny)
        P, I, J = P[ok], I[ok], J[ok]
        for k in (0, 1):
            f = occ[I, J, k]
            hit = (P[:, 2] > f + 0.47) & (P[:, 2] < head[I, J, k] + w.tall - 0.05)
            if hit.any():
                for x, y, z in P[hit][:: max(1, hit.sum() // 4000)]:
                    bump.setdefault((round(x * 2) / 2, round(y * 2) / 2), [name.replace(key + "_", ""), 0, z])[1] += 1
    # collision with nothing to see: sample the sides of every solid
    grid = set()
    for p, _ in seen_points(b):
        c = np.floor(p / 0.25).astype(np.int64) + 1000
        c = np.unique(c[:, 0] * 10 ** 8 + c[:, 1] * 10 ** 4 + c[:, 2])
        grid.update(zip((c // 10 ** 8 - 1000).tolist(), (c // 10 ** 4 % 10 ** 4 - 1000).tolist(), (c % 10 ** 4 - 1000).tolist()))
    ghost, spots = {}, {}
    for q, z0, z1, name in b.solid:
        if z1 - z0 < 0.1 or z0 > 2.2:
            continue
        L = q.exterior.length
        bad = tot = 0
        others = [s for s in b.solid if s[0] is not q and s[0].distance(q) < 0.01]
        for t in np.arange(0.1, L, 0.3):
            p = q.exterior.interpolate(t)
            cover = [o for o in others if o[0].buffer(0.02).contains(p)]   # inside another solid: not a side at all
            for z in np.arange(max(z0, 0.05) + 0.05, min(z1, 2.2), 0.3):
                if any(o[1] - 0.02 <= z <= o[2] + 0.02 for o in cover):
                    continue
                c = np.floor(np.array([p.x, p.y, z]) / 0.25).astype(int)
                tot += 1
                if not any((c[0] + a, c[1] + e, c[2] + f) in grid for a in (-1, 0, 1) for e in (-1, 0, 1) for f in (-1, 0, 1)):
                    bad += 1
                    spots.setdefault(name, []).append((round(p.x, 1), round(p.y, 1), round(float(z), 1)))
        if bad:
            ghost[name] = ghost.get(name, 0) + bad
    falls = {}
    for (i, j), d in w.falls.items():
        falls.setdefault((round(w.x0 + i * G), round(w.y0 + j * G)), []).append(d)
    fine = not miss and not bump and not ghost and not falls
    print(f"{label:10s} {'OK ' if fine else '   '} reached {n - len(miss)} of {n}" + (f" | MISSED {', '.join(miss)}" if miss else ""), flush=True)
    if verbose:
        big = sorted(((v[1], k, v[0], round(float(v[2]), 2)) for k, v in bump.items() if v[1] >= 3), reverse=True)
        if big:
            print("     bump:", "; ".join(f"{k[0]},{k[1]} {nm} ({c}, z {z})" for c, k, nm, z in big[:14]), f"... {len(big)} spots" if len(big) > 14 else "")
        if ghost:
            print("     ghost:", ", ".join(f"{k} {v} at {spots[k][:: max(1, v // 4)][:5]}" for k, v in ghost.items()))
        if falls:
            print("     fall:", "; ".join(f"{k[0]},{k[1]} {max(v)} m x{len(v)}" for k, v in sorted(falls.items())[:14]))
    return miss, bump, ghost, falls


if __name__ == "__main__":
    from .build import settings
    from .plans import every
    for k in sys.argv[1:] or [p.key for p in every()]:
        check(k, settings())
