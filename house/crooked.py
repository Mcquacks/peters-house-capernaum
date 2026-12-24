"""Stone walls that are not square: the plan a preset with mitred joints hands
to walls.build_stone_walls.

The masonry code lays every wall in its own straight frame (s along it, off
across it, z up). This module says where each wall's courses stop at their
ends, and gives each wall a gentle warp, put on every stone and on the mud
core alike, so nothing comes apart:
  * near an end the stones slant to follow the wall they meet;
  * courses and wall tops waver a little between corners and openings;
  * a bulge pushes the whole thickness of the wall out of line.
All numbers come from the preset's stone_walls block.
"""

import dataclasses
import math
import random

import bmesh
import bpy
import numpy as np

from .layout import _cross, _inside_poly


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


class Plan:
    """walls: the same walls laid out for masonry. At a corner each runs on to
    the other's outer face (the two take turns there); where a wall butts
    against another's side it runs on to that wall's middle, so the mud cores
    join, and its stones stop at the face."""

    def __init__(self, walls, params, seed):
        self.sw = params["stone_walls"]
        self.styles, self.ends, self.warps = {}, {}, {}
        specs = {w["id"]: w for w in params["walls"]}
        raw = {w.id: w for w in walls}
        self.walls = [self._stone_wall(w, specs, raw) for w in walls]
        by_id = {w.id: w for w in self.walls}
        for w in self.walls:
            for i in (0, 1):
                e = self.ends[w.id, i]
                if e:
                    e["B"] = by_id[e["to"]]
            rng = random.Random(f"{seed}:warp:{w.id}")
            self.warps[w.id] = self._warp(w, rng)
        self.patch = None
        if "patch" in self.sw:
            p = dict(self.sw["patch"])
            w = by_id[p["wall"]]
            # Outline given from the wall's start on the plan.
            p["outline"] = [(s + self.shift[w.id], z) for s, z in p["outline"]]
            p["fill"] = merge(self.styles[w.id]["fill"], p["fill"])
            self.patch = p

    # ------------------------------------------------------------ geometry

    def _meets(self, w, key, specs, raw):
        """(id, 'corner' or 'butt', gap) for one end; None if it is free."""
        sp = specs[w.id]
        if f"join_{key}" in sp:
            j = sp[f"join_{key}"]
            return j["to"], j["how"], j.get("gap", 0.0)
        P = sp[key]
        for o in specs.values():
            if o["id"] == w.id:
                continue
            if min(math.dist(P, o["a"]), math.dist(P, o["b"])) < 0.03:
                return o["id"], "corner", 0.0
        for o in specs.values():
            if o["id"] == w.id:
                continue
            u, r = raw[o["id"]].u, (P[0] - o["a"][0], P[1] - o["a"][1])
            if 0 < r[0] * u[0] + r[1] * u[1] < math.dist(o["a"], o["b"]) and abs(_cross(u, r)) < 0.03:
                return o["id"], "butt", 0.0
        return None

    def _stone_wall(self, w, specs, raw):
        self.shift = getattr(self, "shift", {})
        sp = specs[w.id]
        pts, new = {"a": tuple(sp["a"]), "b": tuple(sp["b"])}, {}
        for i, (key, d) in enumerate((("a", w.u), ("b", (-w.u[0], -w.u[1])))):
            m = self._meets(w, key, specs, raw)
            if m is None:
                free = sp.get("extend", 0.0)
                new[key] = (pts[key][0] - d[0] * free, pts[key][1] - d[1] * free)
                self.ends[w.id, i] = None
                continue
            B = raw[m[0]]
            reach = B.thickness / 2 / abs(_cross(d, B.u))
            out = reach if m[1] == "corner" else 0.0
            new[key] = (pts[key][0] - d[0] * out, pts[key][1] - d[1] * out)
            # Slant: metres along the wall per metre to its left, on B's line.
            self.ends[w.id, i] = {"to": m[0], "kind": m[1], "near": out + reach + m[2],
                                  "skew": -_cross(w.n, B.u) / _cross(w.u, B.u)}
        s = dataclasses.replace(w, a=new["a"], b=new["b"], ext=0.0, ext_b=0.0, skew_a=0.0, skew_b=0.0, openings=[])
        s.openings = [dataclasses.replace(o, s=s.project(w.point(o.s))[0]) for o in w.openings]
        self.shift[w.id] = s.project(pts["a"])[0]
        st = self.sw
        for name in (w.group, w.id):
            st = merge(st, self.sw.get("styles", {}).get(name, {}))
        self.styles[w.id] = st
        return s

    def _warp(self, w, rng):
        """The wall's warp, on arrays (s, off, z) in its frame."""
        st, H, L = self.styles[w.id], w.height, w.length
        wv = st["waver"]
        slants = []
        for i in (0, 1):
            e = self.ends[w.id, i]
            if e:
                stops = [o.lo if i == 0 else L - o.hi for o in w.openings]
                slants.append((i, e["skew"], e["near"], max(e["near"] + 0.02, min([e["near"] + wv["slant_reach"], *stops]))))
        quiet = [(o.lo - wv["quiet"], o.hi + wv["quiet"]) for o in w.openings]
        quiet += [(-1.0, self.ends[w.id, 0]["near"] if self.ends[w.id, 0] else -1.0),
                  (L - self.ends[w.id, 1]["near"] if self.ends[w.id, 1] else L + 1.0, L + 1.0)]
        waves = [(rng.uniform(*wv["length"]), rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.0)) for _ in range(3)]
        tops = [(rng.uniform(*wv["length"]), rng.uniform(0, 2 * math.pi)) for _ in range(2)]
        bulge = self.sw.get("bulge_out") if self.sw.get("bulge_out", {}).get("wall") == w.id else None
        shift = self.shift[w.id]

        def warp(s, off, z):
            ds = np.zeros_like(s)
            for i, k, near, stop in slants:
                x = s if i == 0 else L - s
                ds = ds + off * k * (1 - _smooth((x - near) / (stop - near)))
            calm = np.ones_like(s)
            for a, b in quiet:
                gap = np.maximum(np.maximum(a - s, s - b), 0.0)
                calm = calm * _smooth(gap / wv["fade"])
            zr = np.clip(z / H, 0.0, 1.0)
            lift = sum(a * np.sin(2 * math.pi * s / l + p + 2.0 * zr) for l, p, a in waves) / 3 * wv["course"] * np.sin(math.pi * zr)
            top = -(0.5 + 0.5 * sum(np.sin(2 * math.pi * s / l + p) for l, p in tops) / 2) * wv["top"] * zr ** 2
            do = np.zeros_like(s)
            if bulge:
                qs = np.abs(s - shift - bulge["at"][0]) / bulge["reach"][0]
                qz = np.abs(z - bulge["at"][1]) / bulge["reach"][1]
                r = np.clip(1 - np.hypot(qs, qz), 0.0, 1.0)
                do = bulge["depth"] * _smooth(r * bulge["fullness"])     # flat-topped, fading to nothing
            return s + ds, off + do, z + calm * (lift + top)

        return warp

    # ----------------------------------------------------- used by the masonry

    def limit(self, w, i, k, z1):
        """Like walls._end_limit, at true angles."""
        free = 0.0 if i == 0 else w.length
        e = self.ends[w.id, i]
        if e is None or e["B"].height < z1 - 0.01:
            return free, "through"
        near = e["near"] if i == 0 else w.length - e["near"]
        if e["kind"] == "butt":
            return near, "plain"
        return (free, "through") if (k + (w.id < e["to"])) % 2 == 0 else (near, "plain")

    def fill_end(self, w, i, z1):
        """How far the gap-filling runs at an end that meets a wall, else None."""
        e = self.ends[w.id, i]
        if e is None or e["B"].height < z1 - 0.01:
            return None
        d = e["near"] if e["kind"] == "butt" else self.styles[w.id]["mud_end_inset"]     # nothing past the mud
        return d if i == 0 else w.length - d

    def beam_margin(self, w, i):
        """Extra a door beam keeps from a wall it doesn't meet squarely."""
        e = self.ends[w.id, i]
        return abs(e["skew"]) * w.thickness / 2 + 0.01 if e else 0.0

    def face_s(self, w, S, side):
        """Where points S along the wall really lie on one face."""
        t = np.full(len(S), side * w.thickness / 2)
        return self.warps[w.id](np.asarray(S, float), t, np.full(len(S), 0.5))[0]

    def world(self, w, V):
        """Warp world points (N, 3) that belong to wall w."""
        a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
        r = V[:, :2] - a
        s, off, z = self.warps[w.id](r @ u, r @ n, V[:, 2])
        out = np.empty_like(V)
        out[:, :2] = a + np.outer(s, u) + np.outer(off, n)
        out[:, 2] = z
        return out

    def in_patch(self, w, side, s, z):
        p = self.patch
        return bool(p) and p["wall"] == w.id and p["side"] == side and _inside_poly(p["outline"], (s, z))


def grid_box(bm, w, warp, s0, s1, z0, z1, half, step):
    """A box of wall (s0..s1, z0..z1, half thickness) cut into cells no longer
    than step and warped, so it bends with the stones."""
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
        return
    S = np.linspace(s0, s1, max(1, math.ceil((s1 - s0) / step)) + 1)
    Z = np.linspace(z0, z1, max(1, math.ceil((z1 - z0) / step)) + 1)
    ns, nz = len(S) - 1, len(Z) - 1
    vs = {}

    def v(i, o, j):
        if (i, o, j) not in vs:
            s, off, z = warp(np.array([S[i]]), np.array([half * o]), np.array([Z[j]]))
            vs[i, o, j] = bm.verts.new((*w.point(float(s[0]), float(off[0])), float(z[0])))
        return vs[i, o, j]

    for i in range(ns):
        for j in range(nz):
            bm.faces.new((v(i, -1, j), v(i + 1, -1, j), v(i + 1, -1, j + 1), v(i, -1, j + 1)))
            bm.faces.new((v(i + 1, 1, j), v(i, 1, j), v(i, 1, j + 1), v(i + 1, 1, j + 1)))
        bm.faces.new((v(i, 1, 0), v(i + 1, 1, 0), v(i + 1, -1, 0), v(i, -1, 0)))
        bm.faces.new((v(i, -1, nz), v(i + 1, -1, nz), v(i + 1, 1, nz), v(i, 1, nz)))
    for j in range(nz):
        bm.faces.new((v(0, 1, j), v(0, -1, j), v(0, -1, j + 1), v(0, 1, j + 1)))
        bm.faces.new((v(ns, -1, j), v(ns, 1, j), v(ns, 1, j + 1), v(ns, -1, j + 1)))


def patch_mud(bm, plan, w):
    """Fresh mud of a wall repair: a slab over the core, nearer the face."""
    p, st = plan.patch, plan.styles[w.id]
    P = p["outline"]
    d0, d1 = w.thickness / 2 - st["mud_inset"] - 0.02, w.thickness / 2 - p["mud_inset"]
    rows = []
    for d in (d0, d1):
        s, off, z = plan.warps[w.id](np.array([q[0] for q in P]), np.full(len(P), p["side"] * d), np.array([q[1] for q in P]))
        rows.append([bm.verts.new((*w.point(a, b), c)) for a, b, c in zip(s, off, z)])
    faces = [bm.faces.new(rows[1]), bm.faces.new(rows[0][::-1])]
    n = len(P)
    faces += [bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i])) for i in range(n)]
    return [v for r in rows for v in r]


def bulged_low_poly(plan, segs, collection, step):
    """Give the plain box version of the bulging wall the same bulge."""
    b = plan.sw["bulge_out"]
    w = next(x for x in segs if x.id == b["wall"])
    for o in collection.objects:
        if not o.name.startswith(f"walls_{w.group}"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
        s0 = w.ext                      # the plan's start of the wall
        near = [f for f in bm.faces if all(abs((np.array(v.co[:2]) - a) @ n) < w.thickness / 2 + 0.02
                                           and -0.4 < (np.array(v.co[:2]) - a) @ u < w.length + 0.05 for v in f.verts)]
        edges = {e for f in near for e in f.edges}
        geom = near + list(edges) + list({v for f in near for v in f.verts})
        A, Z = b["at"]
        rs, rz = b["reach"]
        cuts = [((*w.point(A + rs * k), 0.0), (*u, 0.0)) for k in np.arange(-1, 1.01, step)]
        cuts += [((0.0, 0.0, Z + rz * k), (0.0, 0.0, 1.0)) for k in np.arange(-1, 1.01, step) if 0.02 < Z + rz * k < w.height - 0.02]
        for co, no in cuts:
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
            geom = r["geom"]
        for v in {x for x in geom if isinstance(x, bmesh.types.BMVert)}:
            s = (np.array(v.co[:2]) - a) @ u - s0
            q = max(0.0, 1 - math.hypot((s - A) / rs, (v.co.z - Z) / rz))
            d = b["depth"] * float(_smooth(q * b["fullness"]))
            v.co.x += n[0] * d
            v.co.y += n[1] * d
        bm.to_mesh(o.data)
        bm.free()


def build_post(params, collection, seed):
    """The timber that props the bulge: a rough pole planted in the ground,
    its head cut where it meets the stones."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from .walls import set_point_colors
    c = params["stone_walls"]["prop"]
    A, B = Vector(c["from"]), Vector(c["to"])
    d = (B - A).normalized()
    stones = bpy.data.objects[f"wall_stones_{c['group']}"].data
    tree = BVHTree.FromPolygons([v.co[:] for v in stones.vertices], [p.vertices[:] for p in stones.polygons])
    # The pole's head stops where its middle line has gone 'bite' into a stone.
    hit = tree.ray_cast(A, d, 4.0)
    if hit[0] is None:
        raise ValueError("the prop post never reaches the wall")
    end = hit[0] + d * c["bite"]
    start = A - d * (c["planted"] / d.z)
    rng = random.Random(f"{seed}:prop")
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    rings, k, m = [], c["sides"], c["rings"]
    ph = [rng.uniform(0.92, 1.08) for _ in range(k)]
    for i in range(m + 1):
        f = i / m
        o = start.lerp(end, f) + (side * math.sin(f * 5 + 1) + up * math.sin(f * 3)) * c["bend"] * math.sin(math.pi * f)
        r = c["radius"][0] + (c["radius"][1] - c["radius"][0]) * f
        rings.append([o + (side * math.cos(a) + up * math.sin(a)) * r * ph[j] * rng.uniform(0.96, 1.04)
                      for j, a in enumerate(np.linspace(0, 2 * math.pi, k, endpoint=False))])
    V = [tuple(p) for r in rings for p in r]
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m) for j in range(k)]
    F += [tuple(range(k))[::-1], tuple(range(m * k, (m + 1) * k))]
    me = bpy.data.meshes.new("wall_prop_post")
    me.from_pydata(V, [], F)
    me.update()
    me.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in me.polygons])
    set_point_colors(me, [(*params["stone_walls"]["colors"]["timber"], 1.0)] * len(V))
    ob = bpy.data.objects.new("wall_prop_post", me)
    collection.objects.link(ob)
    return ob
