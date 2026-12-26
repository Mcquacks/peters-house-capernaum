"""Parts and how they go together.

A Part is one mesh with its pivot at its own origin, the houses' things that
belong to it, and its collision as convex lumps (point lists). A Craft holds
named parts, and states: which parts stand where (part, matrix) in the craft's
own space: x forward, y to the left, z up, meters."""

import math
import random
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import MultiPoint, Polygon

from buildings.mesh import Mesh
from house.home import Home


def turn(x=0.0, y=0.0, z=0.0):
    """A turn in degrees about x, then y, then z."""
    r = lambda a, k: Matrix.Rotation(math.radians(a), 4, k)
    return r(z, "Z") @ r(y, "Y") @ r(x, "X")


def at(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Translation((x, y, z)) @ turn(rx, ry, rz)


def about(p, M):
    """The turn M made about the point p."""
    return Matrix.Translation(p) @ M @ Matrix.Translation([-v for v in p])


TONE = {"hull_wood": (0.47, 1.65), "painted": (0.8, 1.6), "hide": (0.8, 1.6), "linen_undyed": (0.8, 1.1), "sackcloth": (0.8, 1.2)}     # (factor, power)


class Paint(Mesh):
    """Colors are given as they look in daylight; these materials take them as they are, so they are brought down here."""

    def add(self, V, F, mat, rgb=(0.5, 0.5, 0.5), smooth=False, uv=None):
        k, e = TONE.get(mat, (1.0, 1.0))
        super().add(V, F, mat, k * np.asarray(rgb, float) ** e, smooth, uv)


class Part:
    def __init__(self, name, seed=1, note=""):
        self.name, self.note = name, note
        self.m, self.props, self.lumps = Paint(), [], []
        self.rng = random.Random(f"{seed}:{name}")

    def prop(self, name, x, y, z=0.0, yaw=0.0, scale=1.0, tilt=(0, 0), solid=None):
        s = np.broadcast_to(scale, 3).astype(float)
        self.props.append((name, at(x, y, z, tilt[0], tilt[1], yaw) @ Matrix.Diagonal((*s, 1.0)), solid))

    def lump(self, P, name="part"):
        self.lumps.append((np.asarray(P, float), name))

    def box(self, x0, x1, y0, y1, z0, z1, name="part"):
        self.lump([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], name)

    def beam(self, a, b, r, name="part"):
        """Collision along a pole or a board: r is half its width, or (half width, half height)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = (b - a) / np.linalg.norm(b - a)
        s = np.cross(t, (0, 0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        u = np.cross(s, t)
        w, h = (r, r) if np.ndim(r) == 0 else r
        self.lump([p + s * i * w + u * j * h for p in (a, b) for i in (-1, 1) for j in (-1, 1)], name)


class Craft:
    def __init__(self, key, title, family=None, own=()):
        """family: a name for parts that several crafts share, all but those named in `own`."""
        self.key, self.title, self.family, self.own = key, title, family or key, own
        self.parts, self.states, self.walk = {}, {}, {}

    def part(self, name, **k):
        return self.parts.setdefault(name, Part(name, seed=self.whose(name), **k))

    def whose(self, name):
        return self.key if name in self.own else self.family


def lowest(craft, entries, only=None, where=None):
    """The lowest point of parts standing as `entries` say. where: which of their own points count."""
    z = []
    for name, *more in entries:
        if only and not name.startswith(only):
            continue
        q, W = craft.parts[name], np.array(more[0] if more else Matrix())
        if q.m.V:
            V = np.concatenate(q.m.V)
            V = V[where(V)] if where else V
            z.append((V @ W[2, :3]).min() + W[2, 3])
    return min(z)


def settle(craft, entries):
    """The same parts let down (or up) until they rest on the ground."""
    d = lowest(craft, entries)
    return [(n, Matrix.Translation((0, 0, -d)) @ (more[0] if more else Matrix())) for n, *more in entries]


def lean(f, lo, hi):
    """The turn at which f, which falls from positive to negative, is nought."""
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def slices(P, name, band=0.12):
    """A convex lump as upright solids for the walk test: (outline, z0, z1, name)."""
    z0, z1 = P[:, 2].min(), P[:, 2].max()
    n = max(1, int(math.ceil((z1 - z0) / band)))
    i, j = np.triu_indices(len(P), 1)
    out = []
    for a, c in zip(np.linspace(z0, z1, n + 1), np.linspace(z0, z1, n + 1)[1:]):
        q = [P[(P[:, 2] >= a - 1e-6) & (P[:, 2] <= c + 1e-6)]]
        for z in (a, c):
            d = P[j, 2] - P[i, 2]
            ok = np.abs(d) > 1e-9
            t = (z - P[i[ok], 2]) / d[ok]
            k = (t >= 0) & (t <= 1)
            q.append(P[i[ok][k]] + (P[j[ok][k]] - P[i[ok][k]]) * t[k][:, None])
        h = MultiPoint(np.concatenate(q)[:, :2]).convex_hull
        if isinstance(h, Polygon) and h.area > 1e-5:
            out.append((h, float(a), float(c), name))
    return out


class Yard:
    """A scene that crafts are put into. It answers to what the buildings'
    pictures and walk test ask of a building."""

    def __init__(self, params, box=(-7, -5, 7, 5), key="yard"):
        self.params, self.key = params, key
        self.p = SimpleNamespace(box=box, key=key)
        self.scene = bpy.context.scene
        self.col = bpy.data.collections.new(key)
        self.scene.collection.children.link(self.col)
        self.lib = SimpleNamespace(params=params, c=params["home"], models={}, info={}, shape={}, seed=7, col=self.col)
        self.things, self.solid, self.holes = [], [], []
        self.mirrored = False
        self.mesh = {}

    def place(self, p):
        return tuple(p)

    def land_height(self, spec):
        return spec.get("height")

    def put(self, craft, state="ready", M=None, skip=()):
        M = M or Matrix()
        n = len(self.things)
        for name, *more in craft.states[state]:
            if name in skip:
                continue
            q, W = craft.parts[name], M @ (more[0] if more else Matrix())
            tag = f"{craft.key}_{name}"
            if q.m.V:
                if tag not in self.mesh:
                    o = q.m.object(tag, self.col)
                    self.mesh[tag] = o.data
                else:
                    o = bpy.data.objects.new(tag, self.mesh[tag])
                    self.col.objects.link(o)
                o.matrix_world = W
                self.things.append(o)
            self._props(q, W, tag)
            for P, what in q.lumps:
                self.solid += slices(np.c_[P, np.ones(len(P))] @ np.array(W).T[:, :3], f"{name} {what}")
        return self.things[n:]

    def _props(self, q, W, tag):
        for i, (name, L, solid) in enumerate(q.props):
            o = bpy.data.objects.new(f"{tag}_{name}_{i}", Home.get(self.lib, name))
            o.matrix_world = W @ L
            self.col.objects.link(o)
            self.things.append(o)
            if solid is not False:
                V = np.c_[self.lib.info[name]["V"], np.ones(len(self.lib.info[name]["V"]))] @ np.array(o.matrix_world).T[:, :3]
                if solid or V[:, 2].max() - V[:, 2].min() > 0.2:
                    self.solid.append((MultiPoint(V[:, :2]).convex_hull.simplify(0.01), float(V[:, 2].min()), float(V[:, 2].max()), name))
