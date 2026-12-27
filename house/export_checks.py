"""Walks a player through a preset's collision shapes, as Unreal would.

The player is an upright cylinder (radius and height from params, a little
stricter than Unreal's capsule, whose ends are round). He stands on whatever
is under him, may climb a rise of up to 'step', and may not touch a shape
above that. Every shape is convex, so what stands in his way at a height is
found exactly: the slice of the shape between his shins and his head, seen
from above, must keep a radius away from his middle."""

import math
from collections import deque

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _hull2(P):
    P = np.unique(np.round(P, 6), axis=0)
    if len(P) < 3:
        return P
    P = P[np.lexsort((P[:, 1], P[:, 0]))]
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def half(pts):
        h = []
        for p in pts:
            while len(h) > 1 and cross(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(P) + half(P[::-1]))


def _gap(Q, H):
    """Distance from points Q to a convex outline H, 0 inside it."""
    if len(H) == 1:
        return np.linalg.norm(Q - H[0], axis=1)
    best, inside = np.full(len(Q), np.inf), np.ones(len(Q), bool)
    for a, b in zip(H, np.roll(H, -1, 0)):
        e = b - a
        t = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(Q - a - t[:, None] * e, axis=1))
        inside &= (e[0] * (Q[:, 1] - a[1]) - e[1] * (Q[:, 0] - a[0])) >= 0
    return np.where(inside & (len(H) > 2), 0.0, best)


class Shape:
    def __init__(self, name, me, M):
        self.name = name
        M = np.asarray(M, float)
        V = np.array([v.co[:] for v in me.vertices])
        self.V = V @ M[:3, :3].T + M[:3, 3]
        self.E = np.array([e.vertices[:] for e in me.edges])
        self.F = [tuple(p.vertices) for p in me.polygons]
        self.lo, self.hi = self.V.min(0), self.V.max(0)

    def slice(self, z0, z1):
        V, E = self.V, self.E
        out = [V[(V[:, 2] >= z0) & (V[:, 2] <= z1)][:, :2]]
        a, b = V[E[:, 0]], V[E[:, 1]]
        for z in (z0, z1):
            m = (a[:, 2] - z) * (b[:, 2] - z) < 0
            t = ((z - a[m, 2]) / (b[m, 2] - a[m, 2]))[:, None]
            out.append((a[m] + t * (b[m] - a[m]))[:, :2])
        P = np.concatenate(out)
        return _hull2(P) if len(P) else P


class Walk:
    """house: the parts and placements; opened: True with the street door open."""

    def __init__(self, house, params, opened=True):
        self.c, self.o = params["export"]["walk"], np.array(params["preset"]["origin"])
        by = {p["name"]: p for p in house.parts.list}
        self.shapes = []
        for p in house.parts.list:
            if p["category"] not in ("things", "setting"):
                for u in p["ucx"]:
                    self.shapes.append(Shape(p["name"], u.data, u.matrix_world))
        for pl in house.placements:
            if "state_of" in pl:
                continue
            M = np.array(pl["matrix_world_m"])
            swings = next((g for g in (self.c["leaves"] if "leaves" in self.c else [self.c["swings"]]) if pl["name"] in g), None)      # a leaf and what turns with it
            if opened and swings:
                t = math.radians(-next(q for q in house.placements if "hinge" in q and q["name"] == swings[0])["hinge"]["opens_yaw_ue_deg"])
                R = np.eye(4)
                R[:2, :2] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
                M = M @ R
            if pl["shared_with_peter"]:
                me = export_hull(pl["mesh"])
                self.shapes.append(Shape(pl["name"], me, M))
            else:
                for u in by[pl["mesh"]]["ucx"]:
                    self.shapes.append(Shape(pl["name"], u.data, M))
        for i, P in enumerate(self.c.get("beyond", ())):       # firm ground that is not part of this house: a higher lane or yard
            from .export import _hull_mesh
            self.shapes.append(Shape(f"beyond_{i}", _hull_mesh(f"beyond_{i}", P), np.eye(4)))
        g = [bpy.data.objects[n] for n in self.c["ground"]]
        V, F = [], []
        for o in g:
            n = len(V)
            V += [o.matrix_world @ v.co for v in o.data.vertices]
            F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
        tree = BVHTree.FromPolygons(V, F)
        x0, x1, y0, y1 = self.c["area"]
        s = self.c["grid"]
        X, Y = np.meshgrid(np.arange(x0, x1, s), np.arange(y0, y1, s), indexing="ij")
        self.shape = X.shape
        self.Q = np.column_stack([X.ravel(), Y.ravel()]) + self.o
        tops = [[] for _ in self.Q]
        for i, q in enumerate(self.Q):
            h = tree.ray_cast(Vector((*q, 50.0)), Vector((0, 0, -1)))[0]
            if h:
                tops[i].append(h.z)
        for sh in self.shapes:
            near = np.where(((self.Q > sh.lo[:2]) & (self.Q < sh.hi[:2])).all(1))[0]
            if len(near):
                t = BVHTree.FromPolygons(sh.V.tolist(), sh.F)
                for i in near:
                    h = t.ray_cast(Vector((*self.Q[i], 50.0)), Vector((0, 0, -1)))[0]
                    if h:
                        tops[i].append(h.z)
        self.nodes = [(i, z) for i, zs in enumerate(tops) for z in sorted(set(np.round(zs, 3)))]

    def reach(self, start, radius, height):
        """The standing places a player of this size can walk to: {(grid
        place, floor height)} and for the rest what is in the way."""
        c = self.c
        I, Z = np.array([n[0] for n in self.nodes]), np.array([n[1] for n in self.nodes])
        ok = np.ones(len(I), bool)
        lev = np.round(Z / 0.02).astype(int)
        for k in np.unique(lev):
            m = np.where(lev == k)[0]
            z = k * 0.02
            Q = self.Q[I[m]]
            lo, hi = Q.min(0) - radius, Q.max(0) + radius
            for sh in self.shapes:
                if sh.hi[2] <= z + c["step"] or sh.lo[2] >= z + height or (sh.hi[:2] < lo).any() or (sh.lo[:2] > hi).any():
                    continue
                near = ok[m] & ((Q > sh.lo[:2] - radius) & (Q < sh.hi[:2] + radius)).all(1)
                if near.any():
                    P = sh.slice(z + c["step"], z + height)
                    if len(P):
                        idx = m[near]
                        ok[idx[_gap(Q[near], P) < radius - 1e-4]] = False
        at = {}
        for n, (i, z) in enumerate(zip(I, Z)):
            if ok[n]:
                at.setdefault(int(i), []).append((z, n))
        self.at = at
        s = self._nearest(start)
        seen, todo = {s}, deque([s])
        nx, ny = self.shape
        while todo:
            n = todo.popleft()
            i, z = int(I[n]), Z[n]
            a, b = divmod(i, ny)
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= a + da < nx and 0 <= b + db < ny:
                    for z2, n2 in at.get((a + da) * ny + b + db, []):
                        if n2 not in seen and -c["drop"] <= z2 - z <= c["step"]:
                            seen.add(n2)
                            todo.append(n2)
        self.P = np.column_stack([self.Q[I[list(seen)]] - self.o, Z[list(seen)]])
        return self.P

    def _nearest(self, p):
        best = min(((np.linalg.norm(self.Q[i] - self.o - p[:2]) + abs(z - p[2]), n) for i, v in self.at.items() for z, n in v))
        return best[1]


_HULLS = {}


def export_hull(mesh):
    """The collision that a shared thing has in Peter's export."""
    from .export import _hull_mesh, hull_points
    from .export_preset import PETERS
    if mesh not in _HULLS:
        _HULLS[mesh] = _hull_mesh(f"hull_{mesh}", hull_points(PETERS[mesh], 32))
    return _HULLS[mesh]


def report(house, params):
    c, bad = params["export"]["walk"], []

    def say(name, ok, text):
        print(f"[walk] {name}: {text}{'' if ok else '   <-- FAILS'}")
        if not ok:
            bad.append(name)

    def visit(P, places, who):
        for t in places:
            d = np.linalg.norm((P - t["at"]) * [1, 1, 0.5], axis=1)
            k = int(np.argmin(d))
            say(f"{who}: {t['name']}", d[k] < t.get("within", c["within"]), f"gets to within {d[k] * 100:.0f} cm")
    tall = Walk(house, params)
    P = tall.reach(c["start"], c["radius"], c["height"])
    say("size", True, f"{c['radius'] * 2:.2f} m wide, {c['height']:.2f} m tall, steps up {c['step']:.2f} m; {len(tall.shapes)} shapes, {len(P)} standing places reached")
    visit(P, c["places"], "standing")
    up = Walk(house, {**params, "export": {**params["export"], "walk": {**c, "step": c["stairs_step"]}}})
    P = up.reach(c["start"], c["radius"], c["height"])
    visit(P, c["upstairs"], f"standing, step height {c['stairs_step'] * 100:.0f} cm")
    P = up.reach(c["start"], c["radius"], c["crouch"])
    onto_roof = P
    # Narrow places: a coarse grid could step right over the line one can walk.
    t = c["tight"]
    slim = Walk(house, {**params, "export": {**params["export"], "walk": {**c, "area": t["area"], "grid": t["grid"]}}})
    visit(slim.reach(t["start"], c["radius"], c["height"]), t["places"], "standing")
    visit(slim.reach(t["start"], c["radius"], c["crouch"]), t["places"], "crouched")
    P = onto_roof
    f = c["flax"]
    pl = next(q for q in house.placements if q["name"] == f["thing"])
    V = np.array([v.co[:] for v in next(p for p in house.parts.list if p["name"] == pl["mesh"])["obj"].data.vertices])
    size = np.ptp(V, axis=0)
    M = np.array(pl["matrix_world_m"])
    A = M[:3, 3] + V.mean(0) * [1, 1, 0] @ M[:3, :3].T
    clash = [s.name for s in tall.shapes if (s.lo[:2] < A[:2] + size[:2] / 2).all() and (s.hi[:2] > A[:2] - size[:2] / 2).all() and s.hi[2] > A[2] + 0.1 and s.lo[2] < A[2] + f["lying"][2]]
    near = np.linalg.norm(P - (A - [*tall.o, 0]), axis=1).min()
    say("under the flax", size[0] >= f["lying"][0] and size[1] >= f["lying"][1] and not clash and near < 0.4,
        f"the heap is {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} m without collision; a player lying down ({f['lying'][0]} x {f['lying'][1]} x {f['lying'][2]} m) goes in; in the way: {clash or 'nothing'}")
    shut = Walk(house, params, opened=False)
    P = shut.reach(c["start"], c["radius"], c["height"])
    d = np.linalg.norm(P - c["places"][0]["at"], axis=1).min()
    say("street door shut", d > c["within"] * 2, f"keeps the player out (nearest {d:.2f} m)")
    print(f"[walk] failures: {bad or 'none'}")
    return bad
