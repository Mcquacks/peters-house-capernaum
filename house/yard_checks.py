"""Checks on a preset's finished doors, yard and shed (stages 4 and 5):
the street door's swing, thresholds, clear paths past the real things,
things floating or run into each other, the tree's reach, and who can see
the man in the hiding space."""

import heapq  # noqa: F401  (path search lives in checks.path_widths)
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import checks, roofs, stairs

DOWN = Vector((0, 0, -1))


def mesh_of(o, turn=0.0):
    """An object's vertices in the house's frame (turned about its own
    upright axis first) and its faces."""
    m = o.data
    V = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", V)
    T = np.array(Matrix.Translation(o.location) @ Matrix.Rotation(math.radians(turn), 4, "Z") @
                 o.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*o.scale, 1.0)))
    return V.reshape(-1, 3) @ T[:3, :3].T + T[:3, 3], [tuple(p.vertices) for p in m.polygons]


def tree_of(objs):
    V, F, n = [], [], 0
    for o in objs:
        v, f = mesh_of(o)
        V.append(v)
        F += [tuple(i + n for i in q) for q in f]
        n += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), F)


class _Say:
    def __init__(self, tag):
        self.tag, self.bad = tag, []

    def __call__(self, name, ok, text):
        print(f"[{self.tag}] {name}: {text}{'' if ok else '   <-- FAILS'}")
        if not ok:
            self.bad.append(name)

    def done(self):
        print(f"[{self.tag}] failures: {self.bad or 'none'}")
        return self.bad


def swing(leaf, bar, others, step):
    """How far the street door turns before it meets something: (degrees,
    what it met). The bar rides with it, slid back out of its socket."""
    full = leaf["opens_deg"]
    trees = [(o.name, tree_of([o])) for o in others]
    V, F = mesh_of(bar)
    along = V - V.mean(0)
    u = np.linalg.svd(along[:, :2], full_matrices=False)[2][0]
    d = np.array(leaf.location)[:2] - V.mean(0)[:2]
    back = np.array([*(u * np.sign(u @ d)), 0.0]) * bar["slides"]
    for a in np.arange(step, abs(full) + step / 2, step):
        a = math.copysign(min(a, abs(full)), full)
        c, s, o = math.cos(math.radians(a)), math.sin(math.radians(a)), np.array(leaf.location)
        for W, G in (mesh_of(leaf), (V + back, F)):
            q = W - o
            q = np.column_stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]]) + o
            t = BVHTree.FromPolygons(q.tolist(), G)
            for name, x in trees:
                hit = t.overlap(x)
                if hit:
                    p = np.mean([q[i] for i in G[hit[0][0]]], axis=0)
                    # The turning pins sit in the lintel and the threshold.
                    if all(np.hypot(*(np.mean([q[i] for i in G[h[0]]], axis=0) - o)[:2]) < 0.04 for h in hit):
                        continue
                    return abs(a) - step, name, p.round(2).tolist()
    return abs(full), None, None


def openings_report(params, segs, objs, stones, extra=()):
    c = params["checks"]["yard"]
    say = _Say("doors")
    leaf, bar = objs["street_door"], objs["street_door_bar"]
    deg, what, at = swing(leaf, bar, [*stones, objs["thresholds"], objs["door_chinking"], objs["chinks"], *extra], c["swing_step"])
    say("street door", deg >= c["min_swing"], f"opens {deg:.0f} degrees" + (f", then meets {what} at {at}" if what else ", all the way"))
    solid = tree_of([*stones, objs["thresholds"]])
    tops = {}
    for w in segs:
        for op in w.openings:
            if op.kind == "door":
                zs = [solid.ray_cast(Vector((*w.point(op.s + q, d), 1.0)), DOWN)[0] for q in np.linspace(-0.35, 0.35, 9)
                      for d in np.linspace(-0.25, 0.25, 7)]
                tops[op.id] = max(z.z for z in zs if z)
    say("thresholds", max(tops.values()) <= c["threshold_max"], ", ".join(f"{k} {v * 100:.1f} cm" for k, v in tops.items()))
    # Only the rod, set into the jambs, may touch the stones.
    cloth = objs["door_cloths"]
    V, F = mesh_of(cloth)
    names = [m.name for m in cloth.data.materials]
    F = [f for f, p in zip(F, cloth.data.polygons) if names[p.material_index] != "mat_wood"]
    n = len(BVHTree.FromPolygons(V.tolist(), F).overlap(solid))
    say("mats", n == 0, f"{n} places where a mat runs into stone")
    n = len(tree_of([objs["shutters"]]).overlap(tree_of([o for o in stones if o.name.startswith("wall_stones")])))
    say("shutter", n == 0, f"{n} places where it runs into stone")
    return say.done()
