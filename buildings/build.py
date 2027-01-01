"""From an approved plan to a model.

Every shape on a plan is something to build. What it is follows from its
colour on the plan unless catalog.py names it; catalog.py also adds what a
plan does not show (windows, roofs, tools, goods). Alongside, build.py keeps
the collision shapes: upright solids that a player bumps into or stands on."""

import glob
import json
import math
import os
import random
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Matrix
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import nearest_points, unary_union

import house.crafts  # noqa: F401  (they add their models to household.MODELS)
import house.trades  # noqa: F401
from house import materials
from house.home import Home
from house.layout import _merge, load_params
from house.setting import _water_material, setup_sky

from . import parts as P
from .masonry import Mason, orient, polys, prism
from .mesh import Mesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RECIPES = {
    "limestone": {"base": {"scale": 1.6, "detail": 6.0, "colors": [[0.33, 0.28, 0.2], [0.56, 0.49, 0.37]]},
                  "patches": [{"scale": 0.9, "threshold": 0.56, "soft": 0.12, "amount": 0.55, "color": [0.23, 0.2, 0.16], "rough": 0.95}],
                  "pits": [{"scale": 14.0, "share": 0.25, "radius": 0.24, "color": [0.2, 0.17, 0.12], "depth": 0.6}], "fibre": [60.0, 0.35], "rough": 0.95, "bump": 0.012},
    "whitewash": {"base": {"scale": 3.0, "colors": [[0.66, 0.63, 0.55], [0.82, 0.8, 0.73]]}, "patches": [{"scale": 2.4, "threshold": 0.66, "soft": 0.08, "amount": 0.6, "color": [0.45, 0.39, 0.29], "rough": 0.95}],
                  "fibre": [40.0, 0.2], "rough": 0.95, "bump": 0.003},
    "clay_wet": {"base": {"scale": 5.0, "colors": [[0.16, 0.1, 0.065], [0.25, 0.165, 0.11]]}, "fibre": [40.0, 0.25], "rough": 0.42, "bump": 0.003},
    "oil": {"vertex": 1.0, "base": {"scale": 2.0, "colors": [[0.1, 0.085, 0.02], [0.17, 0.14, 0.03]]}, "rough": 0.08, "bump": 0.0005},
    "liquid": {"vertex": 1.0, "base": {"scale": 2.0, "colors": [[0.05, 0.03, 0.02], [0.08, 0.05, 0.03]]}, "rough": 0.12, "bump": 0.001},
    "dung": {"base": {"scale": 9.0, "detail": 8.0, "colors": [[0.075, 0.05, 0.028], [0.17, 0.118, 0.066]]}, "fibre": [90.0, 0.85], "rough": 0.97, "bump": 0.012},
    "grain": {"vertex": 0.6, "base": {"scale": 60.0, "colors": [[0.42, 0.29, 0.13], [0.6, 0.45, 0.23]]}, "fibre": [220.0, 0.9], "rough": 0.9, "bump": 0.004},
    "straw": {"vertex": 0.5, "base": {"scale": 30.0, "colors": [[0.4, 0.31, 0.14], [0.58, 0.47, 0.24]]}, "fibre": [120.0, 0.9], "rough": 0.95, "bump": 0.008},
    "hull_wood": {"vertex": 0.82, "grain": 9.0, "base": {"scale": 6.0, "detail": 8.0, "distortion": 1.5, "colors": [[0.05, 0.036, 0.024], [0.2, 0.15, 0.1]]}, "patches": [{"scale": 2.4, "threshold": 0.56, "soft": 0.16, "amount": 0.45, "color": [0.085, 0.066, 0.048]}], "fibre": [60.0, 0.95], "rough": 0.88, "bump": 0.004},
    "pitch": {"base": {"scale": 9.0, "colors": [[0.006, 0.0055, 0.005], [0.02, 0.017, 0.014]]}, "fibre": [40.0, 0.3], "rough": 0.62, "bump": 0.004},
}


def settings():
    """The houses' own settings, with the things and materials of every house in one list."""
    p = load_params(ROOT, "d_3")
    models, recipes = dict(p["home"]["models"]), p["materials"]["recipes"]
    for f in ["hanan_house"] + sorted(os.path.basename(q)[:-5] for q in glob.glob(f"{ROOT}/presets/[abd]_?.json")):
        q = load_params(ROOT, f)
        for k, v in q["home"]["models"].items():
            models.setdefault(k, v)
        for k, v in q["materials"]["recipes"].items():
            recipes.setdefault(k, v)
    recipes.update(json.loads(json.dumps(RECIPES)))
    p["home"]["models"] = models
    m = p["materials"]
    m["grime"].update(oven_at=[9e3, 9e3], stains=[], origin=[0, 0], oven_sides=[], dirt_height=0.3, dirt_strength=0.35)
    m["grime"].setdefault("off_the_ground", []).extend(["whitewash", "liquid", "oil", "pitch", "hull_wood"])
    m.pop("wash", None)
    return p


class Warp:
    """A mesh seen through a change of its points (a slope, a bend)."""

    def __init__(self, m, f):
        self.m, self.f = m, f

    def add(self, V, *a, **k):
        self.m.add(self.f(np.asarray(V, float)), *a, **k)

    def add_tris(self, V, *a, **k):
        self.add(V, *a, **k)


class Build:
    def __init__(self, plan, params, seed=7):
        self.p, self.params, self.key = plan, params, plan.key
        self.rng = random.Random(f"{seed}:{plan.key}")
        self.mason = Mason(params, f"{seed}:{plan.key}")
        self.m = {k: Mesh() for k in ("stone", "wood", "roof", "fittings", "ground", "water", "plaster", "plants")}
        self.solid = []                                                    # collision: (outline, z0, z1, name)
        self.of_things = set()                                             # which of them belong to the houses' things
        self.walls, self.openings = [], []                                 # mud-built walls, laid together at the end
        self.dry = []                                                      # dry-built stonework, laid together too
        self.holes = []                                                    # cut through the ground
        self.things, self.inst, self.extra = [], [], []                    # extra: (name, mesh) made by the houses' own code
        self.lib = SimpleNamespace(params=params, c=params["home"], models={}, info={}, shape={}, seed=7, col=None)
        self.leaves = []                                                   # doors: (mesh, hinge, degrees it stands open)
        self.lids = []                                                     # lids of wells: (mesh, its place, the mouth's, state)
        self.mirrored = False
        self.rings = []                                                    # parapets: (outer line, height of the top, thickness)
        self.shades = []                                                   # reed roofs: (outline, top)
        self.base = Polygon()
        self.done = set()

    # ------------------------------------------------------------ collision

    def hit(self, poly, z0, z1, name):
        if not isinstance(poly, Polygon):
            poly = Polygon(poly) if not hasattr(poly, "geoms") else poly
        for q in polys(poly):
            self.solid.append((q, float(z0), float(z1), name))

    def hit_points(self, V, name, band=0.5):
        """Collision that follows a lump of any shape: the outline of its points, band by band."""
        V = np.asarray(V)
        V = V[V[:, 2] > -0.05]
        z0, z1 = max(0.0, V[:, 2].min()), V[:, 2].max()
        zs = np.linspace(z0, z1, max(1, int((z1 - z0) / band)) + 1)        # tiers too high to climb like stairs
        for a, c in zip(zs, zs[1:]):
            q = V[(V[:, 2] > a - 0.14) & (V[:, 2] < c + 0.14)] if len(zs) > 2 else V
            q = MultiPoint(q[:, :2]).convex_hull
            if isinstance(q, Polygon):
                self.hit(q.simplify(0.02), a, c, name)

    def boulder(self, *a, **k):
        """A loose stone with its collision."""
        n = len(self.m["stone"].V)
        self.mason.stone(self.m["stone"], *a, **dict(dict(pool=self.mason.boulders), **k))
        self.hit_points(np.concatenate(self.m["stone"].V[n:]), "boulder")

    def table_hit(self, s, name, splay=0.0, over=0.0):
        """A top on four legs, open between them."""
        f = P.frame((s.x, s.y), s.turn)
        R = lambda x, y, w, d: Polygon([f(x + i * w / 2, y + j * d / 2)[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        self.hit(R(0, 0, s.w + over, s.d), s.z1 - 0.1, s.z1, name)
        for i in (-1, 1):
            for j in (-1, 1):
                self.hit(R(i * (s.w / 2 - min(0.18, s.w * 0.15) + splay / 2), j * (s.d / 2 - 0.08 + splay / 4), 0.08 + splay, 0.08 + splay / 2), 0, s.z1 - 0.1, name + " leg")

    def heap_hit(self, x, y, r, h, name, z=0.0):
        """A mound in three tiers."""
        for a, c, k in ((0, 0.4, 0.97), (0.4, 0.7, 0.74), (0.7, 0.97, 0.49)) if h > 0.35 else ((0, 0.85, 0.85),):
            self.hit(Point(x, y).buffer(r * k, 6), z + a * h, z + c * h, name)

    # --------------------------------------------------------------- things

    def prop(self, name, x, y, z=0.0, yaw=0.0, scale=1.0, solid=None, tilt=None, model=None):
        """One of the houses' things, its base middle at x, y, z."""
        if model:
            self.lib.c["models"][name] = model
        s = np.broadcast_to(scale, 3).astype(float)
        self.inst.append((name, x, y, z, yaw, s, tilt, solid))

    def jar(self, x, y, h=0.6, r=None, z=0.0, solid=True):
        """A storage jar on its base, or a big standing vat for the taller ones."""
        rng = self.rng
        if h > 0.72:
            r = r or 0.3
            pr = [(0, 0), (r * .5, 0), (r * .62, h * .06), (r * .95, h * .38), (r, h * .56), (r * .9, h * .76), (r * .66, h * .9), (r * .6, h * .95), (r * .7, h), (r * .58, h), (r * .5, h * .94), (r * .6, h * .87), (r * .8, h * .74), (r * .85, h * .5), (0, h * .4)]
            P.turned(self.m["fittings"], pr, (x, y, z), 32, "terracotta", tuple(0.5 * k for k in [rng.uniform(0.85, 1.15)] * 3), rng, 0.012)
            self.hit(Point(x, y).buffer(r, 8), z, z + h, "jar")
        else:
            self.prop(rng.choice(("jar_a", "jar_b", "jar_c")), x, y, z, rng.uniform(0, 360), h / 0.6 * rng.uniform(0.92, 1.05), solid=solid)

    # ------------------------------------------------------------ stonework

    def lay(self, parts, openings=(), group="stone", hit=True, name="stone", foot=0.14, **kw):
        """Masonry with its collision. Parts that stand on the ground are founded a little under it."""
        parts = [(q if isinstance(q, Polygon) or hasattr(q, "geoms") else Polygon(q).buffer(0), a, b) for q, a, b in parts]
        self.mason.lay(self.m[group], [(q, a - (kw.get("style") == "roman" and 0.3 or foot if a == 0 else 0), b) for q, a, b in parts], openings, **kw)
        if hit:
            for q, a, b in parts:
                self.masses(q, a, b, openings, name)

    def masses(self, q, a, b, openings, name):
        zs = sorted({a, b, *[min(max(z, a), b) for o in openings if o[0].intersects(q) for z in o[1:3]]})
        for z0, z1 in zip(zs, zs[1:]):
            cut = [o[0] for o in openings if o[1] < (z0 + z1) / 2 < o[2] and o[0].intersects(q)]
            self.hit(q.difference(unary_union(cut)) if cut else q, z0, z1, name)

    def door(self, near, head=1.86, beam=0.2, leaf=None):
        """A lintel over one of the plan's wall gaps, and the wall above it.
        leaf: None, or (hinge side 0/1, degrees open)."""
        pts, h, w = min(self.p.gaps, key=lambda g: math.dist(np.mean(g[0], 0), near))
        a, b, c, d = map(np.array, pts)
        u = (b - a) / np.linalg.norm(b - a)
        grown = Polygon([a - u * 0.03, b + u * 0.03, c + u * 0.03, d - u * 0.03])
        self.walls.append((grown, head, h))
        e = 0.24
        self.openings.append((Polygon([a - u * e, b + u * e, c + u * e, d - u * e]), head, head + beam))
        t = np.linalg.norm(d - a)
        k = max(2, round(t / 0.2))
        n = (d - a) / t
        for i in range(k):
            o = n * t * (i + 0.5) / k
            P.plank(self.m["wood"], (*(a + o - u * (e - 0.01)), head + beam / 2), (*(b + o + u * (e - 0.01)), head + beam / 2), t / k - 0.012, beam - 0.012, self.rng, P.WOOD, "timber", ease=0.02)
        self.hit(Polygon([a - u * e, b + u * e, c + u * e, d - u * e]), head, head + beam, "lintel")
        if leaf is not None:
            side, deg = leaf
            inner = (c + d) / 2 if side >= 0 else (a + b) / 2
            hinge = (d + u * 0.03, u) if side in (0, -1) else (c - u * 0.03, -u)
            r = math.radians(deg if side in (0,) else -deg)
            v = hinge[1]
            v = np.array([v[0] * math.cos(r) - v[1] * math.sin(r), v[0] * math.sin(r) + v[1] * math.cos(r)])
            q = hinge[0] + v * (w - 0.08)
            m = Mesh()                                                     # a thing of its own, so that it can swing
            P.lattice_door(m, hinge[0], q, head - 0.03, self.rng)
            self.leaves.append((m, hinge[0], deg if side == 0 else -deg))
            self.hit(LineString([hinge[0], q]).buffer(0.05, cap_style="flat"), 0, head - 0.03, "door leaf")
        return a, b, c, d

    def lift(self, was, now):
        """Raise every wall of one height, so that its roof meets the steps."""
        self.walls = [(q, a, now if abs(z - was) < 0.01 else z) for q, a, z in self.walls]
        self.p.gaps = [(q, now if abs(z - was) < 0.01 else z, w) for q, z, w in self.p.gaps]

    def wall(self, line, t, z0, z1):
        """A piece of wall the plan does not show, or more height on one it does."""
        q = LineString(line).buffer(t / 2, cap_style="flat", join_style="mitre")
        self.walls.append((q, z0, z1))

    def window(self, x, y, turn, w=0.34, sill=1.55, h=0.46, deep=1.0):
        """A small window with squared stones for its sides, sill and head."""
        e = 0.13
        wall = unary_union([k[0] for k in self.walls if k[2] > sill + h])
        q = Polygon(self._rect(x, y, w + 2 * e, deep, turn))
        self.openings.append((q, sill - 0.09, sill + h))
        f = P.frame((x, y), turn)
        for u0, u1, z0, z1 in ((-w / 2 - e, -w / 2, sill, sill + h), (w / 2, w / 2 + e, sill, sill + h), (-w / 2 - e, w / 2 + e, sill - 0.09, sill)):
            for g in polys(Polygon([f(u, v)[:2] for u, v in ((u0, -deep), (u1, -deep), (u1, deep), (u0, deep))]).intersection(wall)):
                prism(self.m["stone"], g.buffer(-0.002), z0, z1, "basalt", (0.5 * self.rng.uniform(0.85, 1.2),) * 3, ease=0.012)
                self.hit(g, z0, z1, "window stone")
        self.openings.append((Polygon(self._rect(x, y, w + 0.46, deep, turn)), sill + h, sill + h + 0.13))
        t = wall.intersection(Polygon(self._rect(x, y, w + 0.44, deep, turn)))
        for g in polys(t):
            prism(self.m["stone"], g.buffer(0.004), sill + h, sill + h + 0.125, "basalt", (0.55,) * 3, ease=0.014)

    @staticmethod
    def _rect(cx, cy, w, d, turn=0):
        f = P.frame((cx, cy), turn)
        return [tuple(f(x, y)[:2]) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]

    def roman_window(self, x, y, turn, w=0.4, sill=1.5, h=0.6, bars=0):
        """A window on the lines of the courses: one long stone for the sill, one for the head.
        bars: how many upright iron bars stand in it."""
        f = P.frame((x, y), turn)
        for i in range(bars):
            u = w * ((i + 1) / (bars + 1) - 0.5)
            P.bar(self.m["fittings"], [f(u, 0, sill - 0.05), f(u, 0, sill + h + 0.05)], 0.011, self.rng, (0.09, 0.07, 0.06), "iron", 8)
        if bars:
            P.bar(self.m["fittings"], [f(-w / 2 - 0.05, 0.02, sill + h / 2), f(w / 2 + 0.05, 0.02, sill + h / 2)], 0.011, self.rng, (0.09, 0.07, 0.06), "iron", 8)
            self.hit(Polygon(self._rect(x, y, w, 0.04, turn)), sill, sill + h, "window bars")
        wall = unary_union([k[0] for k in self.walls if k[2] > sill + h])
        for z0, z1, wide in ((sill - 0.3, sill, w + 0.5), (sill, sill + h, w), (sill + h, sill + h + 0.3, w + 0.5)):
            q = Polygon(self._rect(x, y, wide, 1.0, turn))
            self.openings.append((q, z0, z1))
            if wide > w:
                for g in polys(q.intersection(wall)):
                    prism(self.m["stone"], g.buffer(-0.004, join_style="mitre"), z0 + 0.004, z1 - 0.004, "basalt", (0.5 * self.rng.uniform(0.9, 1.15),) * 3, ease=0.012)
                    self.hit(g, z0, z1, "window stone")

    def coat(self, region, bands, t=0.022):
        """Lime plaster on the faces of the walls that lie in a region.
        bands: [(bottom, top, material, colour)]. Beams, window stones and doorways stay bare."""
        cuts = sorted({round(z, 3) for w in (*self.walls, *self.openings) for z in w[1:3]} | {z for k in bands for z in k[:2]})
        gaps = [Polygon(g[0]).buffer(0.03, join_style="mitre") for g in self.p.gaps]
        for z0, z1 in zip(cuts, cuts[1:]):
            z = (z0 + z1) / 2
            band = next((k for k in bands if k[0] < z < k[1]), None)
            F = unary_union([w[0].buffer(0.002, join_style="mitre") for w in self.walls if w[1] < z < w[2]])
            if band is None or F.is_empty:
                continue
            bare = unary_union([o[0].buffer(0.05, join_style="mitre") for o in self.openings if o[1] < z < o[2]] + [g for g, k in zip(gaps, self.p.gaps) if z < 2.1])
            for q in polys(F.buffer(t, join_style="mitre").difference(F.buffer(-0.03, join_style="mitre")).difference(bare).intersection(region)):
                prism(self.m["plaster"], q, z0, z1, band[2], band[3])

    def straight_parapet(self, outer, z, top, spouts=()):
        """A Roman parapet: straight, plastered, level on top."""
        T, up = 0.35, top + self.params["roofs"]["parapet_height"]
        ring = outer.buffer(0.022, join_style="mitre").difference(outer.buffer(-T, join_style="mitre"))
        prism(self.m["plaster"], ring, z, up, "whitewash", ease=0.015)
        self.hit(ring, z, up, "parapet")
        for a, b in spouts:
            a, b = np.array(a), np.array(b)
            u = (b - a) / np.linalg.norm(b - a)
            q = LineString([a - u * 0.1, b]).buffer(0.09, cap_style="flat")
            prism(self.m["stone"], q, top - 0.02, top + 0.09, "basalt", (0.5,) * 3, ease=0.012)
            self.hit(q, top - 0.02, top + 0.09, "spout")

    def roof(self, z, rooms_in=None, over=None, parapet=True, landing=None, spare=0.1, spouts=(), straight=False):
        """A flat mud roof over walled rooms. rooms_in: an outline holding the rooms
        (else all the walls enclose); landing: see parapet()."""
        F = unary_union([Polygon(q).buffer(0.01, join_style="mitre") for q in [g[0] for g in self.p.gaps if g[1] > z - 0.05]] + [w[0].buffer(0.01, join_style="mitre") for w in self.walls if w[2] > z - 0.05])
        if rooms_in is not None:
            F = F.intersection(Polygon(rooms_in))
        F = F.buffer(-0.01, join_style="mitre")
        outer = unary_union([Polygon(q.exterior) for q in polys(F)])
        rooms = [Polygon(r) for q in polys(F) for r in q.interiors if Polygon(r).area > 1.2]
        m = self.m["roof"]
        cover = Polygon(over) if over is not None else outer.buffer(-0.07 if parapet else spare, join_style="mitre")
        if not parapet:
            cover = cover.buffer(-0.12).buffer(0.12, quad_segs=4)
        for r in rooms:
            r = r.buffer(0.2, join_style="mitre")
            P.beams(m, r, z + 0.1, self.rng, 0.7, 0.17)
            u, v, L, W = P._axes(r)
            P.reeds(m, r, z + 0.13, self.rng, along=u, gap=0.05, r=0.014)
        prism(m, outer.buffer(-0.08), z - 0.03, z + 0.13, "mud_joint")
        top = z + 0.27
        prism(m, cover, z + 0.11, top, "mud" if parapet else "mud_roof", (0.408, 0.287, 0.178) if parapet else (0.5,) * 3, ease=0.0 if parapet else 0.05, wob=0.0 if parapet else 0.02, rng=self.rng, step=0.22, smooth=True)
        self.hit(cover, z - 0.07, top, "roof")
        if straight:
            self.straight_parapet(outer, z, top, spouts)
        elif parapet:
            self.parapet(outer, z, top, landing, spouts)
        return top

    def parapet(self, outer, z, top, landing=None, spouts=()):
        """The houses' own parapet (house/roofs.py), so that it has the same
        hand: one piece of mud from a ragged hem over the top stones to a
        wavy rounded top, with slumps, mended patches and spouts through it.
        landing: (outline, an edge of it): the head of the steps; the parapet
        runs on round it and leaves only that edge open."""
        from house import roofs as R
        cfg = json.loads(json.dumps(self.params["roofs"]))
        around = unary_union([outer.buffer(0.01, join_style="mitre"), Polygon(landing[0])]).buffer(-0.01, join_style="mitre") if landing else outer
        cfg["_t"], cfg["_parapet_gaps"], cfg["_guards"] = 0.6, [], []
        hm = R._Mesh()
        hm.mat = "mud"
        for n, g in enumerate(polys(around)):
            g = orient(g.simplify(0.06))
            ring = np.array(g.exterior.coords)[:-1]
            k = max(range(len(ring)), key=lambda i: math.dist(ring[i - 1], ring[i]))
            ring = np.roll(ring, -k, 0)
            c = dict(cfg, _par_loops=[(ring, ["r"] * len(ring))])
            c["_spouts"] = {"r": [np.array(g.exterior.interpolate(g.exterior.project(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))).coords[0]) for a, b in spouts if g.exterior.distance(Point(a)) < 1]}
            open_ = None
            if landing:
                a, b = map(np.array, landing[1])
                e = [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
                p, q = min(e, key=lambda e: np.linalg.norm((e[0] + e[1]) / 2 - (a + b) / 2))
                T = cfg["parapet_thickness"]
                c["_par_stations"] = R._loop_stations(c, c["_par_loops"], [], [(p, q, np.array([99.0, 99.0]))])
                open_ = LineString([p, q]).buffer(T, cap_style="flat").difference(unary_union([Point(p).buffer(T), Point(q).buffer(T)]))
            R._parapet(hm, SimpleNamespace(id="r"), c, {"wall_top": z, "bed": z - cfg["mud_bed_drop"], "mud_top": top}, f"{self.key}:{n}")
            self.rings.append((np.array(g.exterior.coords), top + cfg["parapet_height"], cfg["parapet_thickness"]))
            wall = g.difference(g.buffer(-cfg["parapet_thickness"], join_style="mitre"))
            if open_ is not None:
                wall = wall.difference(open_)
            self.hit(wall, z, top + cfg["parapet_height"], "parapet")
        self.extra.append(("parapet", hm))

    def carry_shades(self):
        """Reed roofs, each held up at every corner: by one of the plan's posts,
        by a wall as high as itself, or else by a short post stood on the wall
        below (or a long one on the ground)."""
        stand = self.walls + self.dry + [s[:3] for s in self.solid if s[3] == "rock face"]
        for q, z in self.shades:
            r = random.Random(f"{self.key}:{q.centroid.x:.2f}")
            tops = [t for t in self.posts if q.buffer(0.15).contains(Point(t))]
            for x, y in list(q.buffer(-0.2, join_style="mitre").exterior.coords)[:-1]:
                p = Point(x, y)
                if any(p.distance(Point(t)) < 0.75 for t in tops):
                    continue
                near = [w for w in stand if w[0].distance(p) < 0.45]
                if any(w[1] < z - 0.2 < w[2] for w in near):
                    tops.append((x, y))
                    continue
                low = max((w for w in near if w[2] < z), key=lambda w: w[2], default=None)
                base = 0.0
                spots = [w for w in (low[0].buffer(-k).intersection(q.buffer(-0.07)) for k in (0.12, 0.05)) if not w.is_empty] if low else []
                if spots:                                                  # on the wall, but still under the roof
                    base, p = low[2], nearest_points(spots[0], p)[0]
                P.bar(self.m["wood"], [(p.x, p.y, base - 0.25), (p.x, p.y, z - 0.12)], [0.055, 0.048], r, P.WOOD, "wood", 10, 0.008)
                self.hit(p.buffer(0.055, 3), base, z - 0.1, "post")
                tops.append((p.x, p.y))
            P.reed_roof(self.m["roof"], q, z, tops, r)

    # -------------------------------------------------------------- finish

    def run(self):
        from .catalog import CATALOG, DEFAULT, kinds
        spec = CATALOG.get(self.key, {})
        S = self.p.shapes
        named = {}
        for x, y, kind, *kw in spec.get("what", ()):
            kind, _, col = kind.partition("@")                             # "curb@stone": the stone-coloured shape there
            best = min((i for i in range(len(S)) if i not in named and S[i]["col"] != "ground" and (S[i]["col"] == col if col else S[i]["z0"] < 1.7)),
                       key=lambda i: math.dist(np.mean(S[i]["pts"], 0), (x, y)))
            d = math.dist(np.mean(S[best]["pts"], 0), (x, y))
            if d > 0.45:
                raise ValueError(f"{self.key}: nothing near {x, y} for {kind} (nearest {d:.2f} m, {S[best]['col']})")
            named[best] = (kind, kw[0] if kw else {})
        self.posts = [tuple(np.mean(s["pts"], 0)) for s in S if s["col"] == "wood" and s["z0"] < 0.1 and len(s["pts"]) == 8]
        self.before = spec.get("before")
        if self.before:
            self.before(self)
        for i, s in enumerate(S):
            kind, kw = named.get(i, (None, {}))
            if kind == "none" or i in self.done:
                continue
            q = Polygon(s["pts"]).buffer(0)
            R = np.array(q.minimum_rotated_rectangle.exterior.coords)
            a, b = R[1] - R[0], R[2] - R[1]
            if np.linalg.norm(a) < np.linalg.norm(b):
                a, b = b, a
            c = np.array(q.centroid.coords[0])
            t = math.degrees(math.atan2(a[1], a[0])) % 180
            info = SimpleNamespace(q=q, c=c, x=c[0], y=c[1], w=np.linalg.norm(a), d=np.linalg.norm(b), turn=t, z0=s["z0"], z1=s["z1"], r=math.sqrt(q.area / math.pi), col=s["col"], n=len(s["pts"]), solid=s["solid"], pts=s["pts"])
            f = kinds(kind) if kind else spec.get("default", DEFAULT).get(s["col"], DEFAULT[s["col"]])
            f(self, info, **kw)
        for kind, kw in self.p.fixtures:
            kinds(kind, "f_")(self, **kw)
        if spec.get("more"):
            spec["more"](self)
        self.carry_shades()
        if self.walls:
            kw = dict(style="field", name="wall")
            kw.update(spec.get("masonry", {}))
            self.lay(self.walls, self.openings, **kw)
        if self.dry:
            self.lay(self.dry, (), **dict(dict(style="dry", name="stone"), **spec.get("drystone", {})))
        if spec.get("after"):
            spec["after"](self)
        return self

    def place_things(self, col):
        """The houses' things as instances sharing meshes, with their collision."""
        self.lib.col = col
        for i, (name, x, y, z, yaw, s, tilt, solid) in enumerate(self.inst):
            me = Home.get(self.lib, name)
            o = bpy.data.objects.new(f"{self.key}_{name}_{i:03d}", me)
            M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            if tilt:
                M = M @ Matrix.Rotation(math.radians(tilt[0]), 4, tilt[1])
            o.matrix_world = M @ Matrix.Diagonal((*s, 1.0))
            o["model"] = name
            col.objects.link(o)
            self.things.append(o)
            V = np.array([o.matrix_world @ Matrix.Translation((0, 0, 0)).translation]) + (np.c_[self.lib.info[name]["V"] * s] @ np.array((M.to_3x3()).transposed()))
            lo, hi = V[:, 2].min(), V[:, 2].max()
            if tilt and len(tilt) > 2:                                     # "rest": lying on its place, whatever its own origin
                d = np.array([x, y, z]) - [*(V[:, :2].min(0) + V[:, :2].max(0)) / 2, lo]
                o.matrix_world = Matrix.Translation(d) @ o.matrix_world
                V, lo, hi = V + d, lo + d[2], hi + d[2]
            if solid or (solid is None and hi > 0.3 and hi - lo > (0.22 if lo < 0.3 else 0.08)):
                n = len(self.solid)
                self.hit(MultiPoint(V[:, :2]).convex_hull.simplify(0.01), lo, hi, name)
                self.of_things.update(range(n, len(self.solid)))
                o["solid"] = True

    def objects(self, scene, split=None):
        col = bpy.data.collections.new(self.key)
        scene.collection.children.link(col)
        for k, m in self.m.items():
            if m.V and split and len(m.F) > split:                         # too much for one mesh to be thinned in one go
                self.things += [p.object(f"{self.key}_{k}~{i}", col) for i, p in enumerate(m.split(split))]
            elif m.V:
                self.things.append(m.object(f"{self.key}_{k}", col))
        for k, m in self.extra:
            self.things.append(m.to_object(f"{self.key}_{k}", col))
        for n, (m, hinge, deg) in enumerate(self.leaves, 1):
            o = m.object(f"{self.key}_door_{n}", col)
            o["hinge"], o["open_deg"] = [float(v) for v in hinge], float(deg)
            self.things.append(o)
        for n, (m, at, over, state) in enumerate(self.lids, 1):
            o = m.object(f"{self.key}_lid_{n}", col)
            o["pivot"], o["closed_at"], o["state"] = [float(v) for v in at], [float(v) for v in over], state
            self.things.append(o)
        self.place_things(col)
        return col

    def mirror(self):
        """Change left and right over in the finished building. It was laid with
        its own seed, so its stones are not a reflection of the first one's.
        The houses' things are not reflected, only their places and turns."""
        W = self.p.box[0] + self.p.box[2]
        S, T = Matrix.Scale(-1, 4, (1, 0, 0)), Matrix.Translation((W, 0, 0))
        for o in self.things:
            if "model" in o:
                o.matrix_world = T @ S @ o.matrix_world @ S
            else:
                o.data.transform(T @ S)
                o.data.flip_normals()
            if "hinge" in o:
                o["hinge"], o["open_deg"] = [W - o["hinge"][0], o["hinge"][1]], -o["open_deg"]
        flip = lambda q: affinity.affine_transform(q, [-1, 0, 0, 1, W, 0])
        self.solid = [(flip(q), *more) for q, *more in self.solid]
        self.holes = [flip(q) for q in self.holes]
        self.rings = [(np.column_stack([W - P[:, 0], P[:, 1]])[::-1], *more) for P, *more in self.rings]
        self.mirrored = True

    def place(self, p):
        """A point of the plan as this building has it."""
        return (self.p.box[0] + self.p.box[2] - p[0], *p[1:]) if self.mirrored else tuple(p)

    def land_height(self, spec):
        f = spec.get("height")
        W = self.p.box[0] + self.p.box[2]
        return (lambda x, y: f(W - x, y)) if f and self.mirrored else f


def ground(b, scene, spec):
    """Bare earth round the building, for the pictures and the checks only: the
    game's own land takes its place. spec: catalog's "land"."""
    x0, y0, x1, y1 = b.p.box
    c, R = ((x0 + x1) / 2, (y0 + y1) / 2), 60
    m = Mesh()
    f = b.land_height(spec) or (lambda x, y: 0.0 * x)
    xs = np.unique(np.concatenate([np.arange(x0 - 6, x1 + 6, 0.3), np.linspace(x0 - R, x1 + R, 40)]))
    ys = np.unique(np.concatenate([np.arange(y0 - 6, y1 + 6, 0.3), np.linspace(y0 - R, y1 + R, 40)]))
    for h in b.holes:                                                      # a fine edge round pits and shafts
        u0, v0, u1, v1 = h.bounds
        xs, ys = np.unique(np.concatenate([xs, np.arange(u0 - 0.1, u1 + 0.1, 0.05)])), np.unique(np.concatenate([ys, np.arange(v0 - 0.1, v1 + 0.1, 0.05)]))
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    k = np.random.default_rng(3).uniform(0, 6.3, 8)
    bump = 0.012 * (np.sin(1.3 * X + k[0]) + np.sin(1.1 * Y + k[1]) + np.sin(2.9 * X + 1.7 * Y + k[2]) + np.sin(3.7 * Y - 2.3 * X + k[3])) - 0.022
    Z = f(X, Y) + bump
    n = len(ys)
    V = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    keep = np.ones(X[:-1, :-1].shape, bool)
    if b.holes:
        import shapely
        H = unary_union(b.holes)
        keep = ~shapely.contains_xy(H, (X[:-1, :-1] + X[1:, 1:]) / 2, (Y[:-1, :-1] + Y[1:, 1:]) / 2)
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i, j in np.argwhere(keep)]
    m.add(V, F, spec.get("mat", "lane"), smooth=True)
    return m.object("land", scene.collection)


def make(plan, params, seed=7, with_land=True, mirror=False, split=None):
    """Build one plan into an empty scene. Returns the Build."""
    from .catalog import CATALOG
    from . import catalog_faith, catalog_farm, catalog_hidden, catalog_kit, catalog_roman, catalog_small, catalog_town, catalog_trade, catalog_water, catalog_work  # noqa: F401
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    b = Build(plan, params, seed + 1 if mirror else seed).run()
    b.objects(scene, split)
    if mirror:
        b.mirror()
    spec = CATALOG.get(plan.key, {})
    if with_land:
        b.land = ground(b, scene, spec.get("land", {}))
    if spec.get("land", {}).get("water") is not None:
        z = spec["land"]["water"]
        me = bpy.data.meshes.new("lake")
        me.from_pydata([(-200, -200, z), (200, -200, z), (200, 200, z), (-200, 200, z)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("lake", me)
        o.data.materials.append(_water_material(dict(params["setting"]["water"], absorb_density=1.6)))
        scene.collection.objects.link(o)
    return b, scene


def dress(b, scene, samples=24):
    """Materials and daylight."""
    cfg = b.params["materials"]
    lake = scene.objects.get("lake")
    materials.apply_scene(scene, b.params, 7)
    sky = dict(b.params["setting"]["sky"], sun_elevation_deg=42.0, sun_rotation_deg=215.0, strength=0.13)
    setup_sky(scene, sky, {"samples": samples, "exposure": 0.0})
    scene["exposure"] = -0.75
    return cfg, lake
