"""Stage 7 of a preset: beaten earth floors, the raised sleeping place, the
loose floor stone, and the household's things, each set where the preset's
list says (params["home"]). A thing is let down until it touches what is
under it and, against a wall, pushed back until it touches the wall. Every
thing is an object of its own with its origin at the middle of its base;
things made from the same model share one mesh. The models are Peter's
(objects.MODELS) and the plainer ones in household.py."""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

from . import checks, floors, hollows, household, objects, callings, crafts, greek, pool, roman, trades  # noqa: F401 (callings, crafts, greek, roman and trades add their models to household.MODELS)
from .layout import _merge
from .roofs import _Mesh, _ccw, _inside, _shade, _wave, heights, tube
from .yard_checks import _Say, _nearest, _points, mesh_of, tree_of

DOWN = Vector((0, 0, -1))
BURNS = ("wood", "wood_grey", "timber", "bark", "reed", "rush_mat", "palm_plait", "palm_rope", "linen", "wool", "sacking", "sackcloth", "twine", "flax", "leather")


def _R(axis, deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, axis))


class Home:
    """The household's models and things. get, info and place are what
    objects.object_sheet needs from a library."""

    def __init__(self, params, segs, collection, seed):
        self.params, self.c, self.col, self.seed = params, params["home"], collection, seed
        self.walls = {w.id: w for w in segs}
        self.models, self.info, self.things, self.trees, self.states = {}, {}, {}, [], []
        self.shape = {}                              # which shape of each model this house has
        self.other = None                            # a collection for things in their other state
        built = [o for n in ("walls_stone", "roofs", "stairs", "shade", "openings", "yard", "rooms") for o in bpy.data.collections[n].objects]
        self.static = tree_of([o for o in built if o.type == "MESH"])
        self.static_v = np.concatenate([mesh_of(o)[0] for o in built if o.type == "MESH"])
        self.kind = {k: tree_of([o for o in bpy.data.collections["walls_stone"].objects if o.name.startswith(f"wall_{k}_")]) for k in ("stones", "mud")}

    # ---------------------------------------------------------- models

    def get(self, name):
        if name in self.models:
            return self.models[name]
        c = dict(self.c["models"].get(name, {}))
        kind = c.pop("as", name)
        # Village houses draw each shape from a few, so that several houses can
        # share one file and yet no two rooms hold all the same shapes.
        few = self.c.get("shape_seeds")
        self.shape[name] = random.Random(f"{self.seed}:shape:{name}").choice(few) if few else self.seed
        rng = random.Random(f"{self.shape[name]}:home:{name}")
        if kind in objects.MODELS:
            path, build, _ = objects.MODELS[kind]
            q = self.params
            for k in path:
                q = q[k]
            paint = tuple(c.pop("paint", household.GREY))
            parts = [(vf[0], vf[1], vf[2] if len(vf) > 2 else None, mat, paint) for vf, mat in build(_merge(q, c), rng)]
        else:
            parts = household.MODELS[kind](c, rng)
        allv = np.concatenate([p[0] for p in parts])
        lo, hi = allv.min(0), allv.max(0)
        off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        m = _Mesh()
        for V, F, uv, mat, rgb in parts:
            m.mat = mat
            tile = self.params["materials"]["recipes"][mat].get("tile", self.params["materials"]["bake"]["tile"])
            k = len(m.v)
            many = np.ndim(rgb) == 2
            for i, p in enumerate(V - off):
                m.vert(p, tuple(rgb[i]) if many else rgb)
            for j, f in enumerate(F):
                m.face([k + int(i) for i in f], smooth=True, uv=uv[j] / tile if uv is not None else None)
        o = m.to_object(f"model_{name}", self.col)
        mesh = o.data
        bpy.data.objects.remove(o)
        V = np.array(m.v, float)
        self.models[name] = mesh
        self.info[name] = {"off": off, "V": V, "F": [tuple(f) for f in m.f], "half": (hi - lo)[:2] / 2, "height": hi[2] - lo[2], "surface": hi[2] - lo[2]}
        return mesh

    def place(self, name, M, t, collection, label, model_frame=False):
        """One instance (its base middle at t)."""
        o = bpy.data.objects.new(label, self.get(name))
        T = Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                T[i][j] = M[i][j]
        T.translation = tuple(float(x) for x in t)
        o.matrix_world = T
        o["model"], o["movable"] = name, True
        collection.objects.link(o)
        return o

    # ---------------------------------------------------------- setting down

    def _near(self, V, grow=0.05):
        lo, hi = V.min(0) - grow, V.max(0) + grow
        return [self.static] + [t for t, a, b, _ in self.trees if (a[:2] < hi[:2]).all() and (b[:2] > lo[:2]).all()]

    def gaps(self, V, way, reach=4.0):
        """How far each point can go that way before it meets something."""
        d, out, trees = Vector(way), np.full(len(V), reach), self._near(V, 0.05 if abs(way[2]) > 0.5 else 0.6)
        for i, p in enumerate(V):
            for t in trees:
                h = t.ray_cast(Vector(p), d, out[i])
                if h[0] is not None:
                    out[i] = h[3]
        return out

    @staticmethod
    def _along(V, F, step=0.01):
        """A thing's points and more along its long edges, so that a round
        shaft cannot slip past a thin peg between two of its points."""
        E = {(min(a, b), max(a, b)) for f in F for a, b in zip(f, (*f[1:], f[0]))}
        out = [V]
        for a, b in sorted(E):
            n = int(np.linalg.norm(V[b] - V[a]) / step)
            if n > 1:
                k = np.arange(1, n)[:, None] / n
                out.append(V[a] * (1 - k) + V[b] * k)
        return np.concatenate(out)

    def meet(self, V, F, way, fine=False):
        """How far a thing can move that way before it touches something: its
        own points against the rest, and the rest's points against it."""
        best = float(self.gaps(self._foremost(self._along(V, F) if fine else V, way), way).min())
        way = np.asarray(way, float)
        k = int(np.argmax(np.abs(way)))
        own = BVHTree.FromPolygons(V.tolist(), F)
        lo, hi = V.min(0) - 0.002, V.max(0) + 0.002
        reach = way * best
        lo, hi = np.minimum(lo, lo + reach), np.maximum(hi, hi + reach)
        back = Vector(-way)
        for P in [self.static_v, *(q for _, a, b, q in self.trees if (a < hi).all() and (b > lo).all())]:
            for p in P[((P > lo) & (P < hi)).all(1)]:
                h = own.ray_cast(Vector(p), back, best)
                if h[0] is not None:
                    best = h[3]
        return best

    def _half_meet(self, V, F):
        used = sorted({i for f in F for i in f})
        at = {v: k for k, v in enumerate(used)}
        return self.meet(V[used], [tuple(at[i] for i in f) for f in F], (0, 0, -1))

    @staticmethod
    def _foremost(V, way, cell=0.012):
        """The points that lead when a thing moves that way, one per cell."""
        way = np.asarray(way, float)
        s = V @ way
        side = np.cross(way, [0, 0, 1.0] if abs(way[2]) < 0.5 else [1.0, 0, 0])
        side /= np.linalg.norm(side)
        up = np.cross(side, way)
        key = np.round(np.column_stack([V @ side, V @ up]) / cell).astype(int)
        order = np.argsort(-s)
        _, first = np.unique(key[order], axis=0, return_index=True)
        return V[order[first]]

    def set(self, it):
        name, rng = it["model"], random.Random(f"{self.seed}:set:{it['id']}")
        self.get(name)
        info = self.info[name]
        k = 1 + rng.uniform(-1, 1) * it.get("jitter", self.c["scale_jitter"])
        turn, way = it.get("turn", 0.0), None
        if "wall" in it:
            fr = hollows._Frame(self.walls[it["wall"]], it["at"])
            turn += math.degrees(math.atan2(-fr.n[0], fr.n[1]))          # its front (+y) into the room
            way = np.array([*-fr.n, 0.0])
        at, high = np.array(it.get("at", (0, 0)), float), it.get("from", self.c["from"])
        if "over" in it:                             # on another thing, measured from its middle
            o = self.things[it["over"]]
            at = np.array(o.location)[:2] + (np.array(o.rotation_euler.to_matrix())[:2, :2] @ at)
            high = max(high, mesh_of(o)[0][:, 2].max() + 0.12)
            if it.get("aligned"):                    # turned as the thing it lies on is turned
                turn += math.degrees(o.rotation_euler.z)
        if "rack" in it:                             # across a pair of pegs
            g = next(p for p in self.c["pegs"] if p["id"] == it["rack"])
            fr = hollows._Frame(self.walls[g["wall"]], g["at"])
            a, b = (self.hooks[f"peg_{g['id']}_{i}"] for i in (1, 2))
            u = (b - a)[:2] / np.linalg.norm((b - a)[:2])
            at = (a + b)[:2] / 2 + fr.n * (it["d"] - g["out"] * g.get("hang", 0.75)) + u * at[1]
            turn += math.degrees(math.atan2(u[1], u[0]))
            high = max(a[2], b[2]) + it.get("above", 0.15)
        if "roller" in it:                           # tucked against the roof roller
            rc = self.params["roofs"]["roller"]
            q = math.radians(rc["angle_deg"] + 90 * it["roller"])
            u = np.array([math.cos(q), math.sin(q)])
            at, way, turn = np.array(rc["at"]) + u * (rc["diameter"] / 2 + 0.09), np.array([*-u, 0.0]), math.degrees(q)
        R = _R("Z", turn) @ _R("X", it.get("lean", 0.0)) @ _R("Y", it.get("tip", 0.0)) @ _R("X", it.get("roll", 0.0)) * k
        if "hook" in it:                             # hung by its loop
            t = self.hooks[it["hook"]] + R @ info["off"]
            V = info["V"] @ R.T + t
            out, most = self.slides.get(it["hook"], (0, 0))
            for _ in range(most):
                if not BVHTree.FromPolygons(V.tolist(), info["F"]).overlap(self.static):
                    break
                t, V = t + out, V + out
        else:
            W = info["V"] @ R.T
            t = np.array([*at, high - W[:, 2].min()], float)
            if it.get("drape"):                      # a soft thing takes the shape of what it lies on
                V = W + t
                z = np.array([self.gaps(np.array([[x, y, t[2] + 0.02]]), (0, 0, -1))[0] for x, y in V[:, :2]])
                m = self.models[name]
                low = z - z.min()
                for v, d in zip(m.vertices, low):
                    v.co.z -= d / k
                info["V"] = info["V"] - np.column_stack([np.zeros((len(low), 2)), low / k])
                W = info["V"] @ R.T
                t[2] -= z.min() - 0.021
            else:
                if it.get("settle"):                 # tipped along its length until both ends rest
                    X = info["V"][:, 0]
                    half = [[f for f in info["F"] if (X[list(f)] * s > -0.01).all()] for s in (-1, 1)]
                    for _ in range(6):
                        a = R[:2, 0] / np.linalg.norm(R[:2, 0])
                        g = [self._half_meet(W + t, F) for F in half]
                        R = np.array(Matrix.Rotation(math.atan2(g[1] - g[0], 0.8 * np.ptp(X)), 3, Vector((-a[1], a[0], 0.0)))) @ R
                        W = info["V"] @ R.T
                t[2] -= self.meet(W + t, info["F"], (0, 0, -1), "rack" in it) - 0.001
                if way is not None and it.get("push", True):
                    t[2] += 0.004
                    q = self.meet(W + t, info["F"], way)
                    if q < 0.6:
                        t[:3] += way * (q - it.get("off_wall", 0.006))
                    t[2] -= self.meet(W + t, info["F"], (0, 0, -1)) - 0.001
                    for _ in range(45 if self.c.get("back_off") and "roller" not in it else 0):
                        foot = (W + t)[W[:, 2].argmin()] + [0, 0, 0.02]
                        up = it.get("to_ground") and self.gaps(foot[None], (0, 0, -1))[0] > 0.035
                        if t[2] + W[:, 2].min() < self.c["caught"] and not up and not BVHTree.FromPolygons((W + t + [0, 0, 0.012]).tolist(), info["F"]).overlap(self.static):
                            break                    # else it caught on the wall's face: draw it out
                        t[:3] -= way * 0.01
                        t[2] = high - W[:, 2].min()
                        t[2] -= self.meet(W + t, info["F"], (0, 0, -1)) - 0.001
                if not it.get("sink"):               # edge on edge: ease it up the last hair
                    near = self._near(W + t)
                    for _ in range(12):
                        b = BVHTree.FromPolygons((W + t).tolist(), info["F"])
                        if not any(b.overlap(x) for x in near):
                            break
                        t[2] += 0.001
                t[2] -= it.get("sink", 0.0)
            V = W + t
        o = self.place(name, R, t, self.col if "state_of" not in it else self.other, it["id"])
        o["room"] = it["room"]
        if "state_of" in it:                         # the same thing in its other state, kept aside
            o["state_of"] = it["state_of"]
            self.states.append(o)
            return o
        if it.get("carries"):                        # a rod things hang from
            self.hooks[it["id"]] = np.array([t[0], t[1], t[2] + info["height"] * k / 2])
        self.things[it["id"]] = o
        self.trees.append((BVHTree.FromPolygons(V.tolist(), info["F"]), V.min(0), V.max(0), V))
        return o

    # ---------------------------------------------------------- pegs and the pole

    def _joint(self, fr, s, z, r, search, only_s=False, apart=()):
        """The roomiest mud joint near a wished place: (room, s, z, face)."""
        best = None
        for es in np.arange(-search, search + 1e-6, 0.01):
            for ez in [0.0] if only_s else np.arange(-search, search + 1e-6, 0.01):
                if any(abs(s + es - q) < 0.16 for q in apart):
                    continue
                room = []
                for a in np.arange(9) * 2 * math.pi / 8:
                    q = r * 1.25 * (a < 6.2)
                    p = Vector(fr.out([(s + es + q * math.cos(a), fr.half + 0.3, z + ez + q * math.sin(a))])[0])
                    hs, hm = (self.kind[k].ray_cast(p, Vector((*-fr.n, 0)))[3] or 9 for k in ("stones", "mud"))
                    room.append(hs - hm)
                    if room[-1] <= 0:
                        break
                k = min(room) - 0.15 * math.hypot(es, ez)
                if min(room) > 0 and (best is None or k > best[0]):
                    best = (k, s + es, z + ez, 0.3 - hm)
        return best

    def _drilled(self, fr, s, z):
        """A place on the face of the wall itself, for an iron peg in a drilled hole."""
        p = Vector(fr.out([(s, fr.half + 0.3, z)])[0])
        h = min(self.kind[k].ray_cast(p, Vector((*-fr.n, 0)))[3] or 9 for k in ("stones", "mud"))
        return (0.0, s, z, 0.3 - h) if h < 1 else None

    def pegs(self):
        """Wooden pegs driven into the mud joints, never into a stone. Those
        of one group that carry a board or pole are level with each other.
        "iron": forged pegs in drilled holes, for walls whose joints are too
        fine for wood."""
        self.hooks, self.slides, made = {}, {}, []
        for g in self.c["pegs"]:
            fr, r = hollows._Frame(self.walls[g["wall"]], g["at"]), g["radius"]
            rng = random.Random(f"{self.seed}:pegs:{g['id']}")
            along = g.get("along", [0.0])
            if g.get("iron"):
                spots = [self._drilled(fr, fr.s0 + a, g["z"]) for a in along]
            elif g.get("loose"):                     # each in the best joint near it: they needn't be level
                spots = []
                for a in along:
                    spots.append(self._joint(fr, fr.s0 + a, g["z"], r, g["search"], apart=[q[1] for q in spots if q]))
            elif len(along) > 1:
                best = None
                for ez in np.arange(-g.get("search_z", g["search"]), g.get("search_z", g["search"]) + 1e-6, 0.01):
                    J = [self._joint(fr, fr.s0 + a, g["z"] + ez, r, g["search"], True) for a in along]
                    if all(J) and (best is None or min(j[0] for j in J) - abs(ez) * 0.1 > best[0]):
                        best = (min(j[0] for j in J) - abs(ez) * 0.1, J)
                spots = best and best[1]
            else:
                spots = [self._joint(fr, fr.s0, g["z"], r, g["search"])]
            if not spots or not all(spots):
                raise ValueError(f"pegs {g['id']}: no mud joint there")
            up = math.tan(math.radians(g["rise"]))
            for i, (_, s, z, face) in enumerate(spots):
                C = fr.out([(s, fr.half + face + d, z + up * d) for d in (-g["deep"], 0.0, g["out"] * 0.5, g["out"])])
                m = _Mesh()
                m.mat = "iron" if g.get("iron") else "wood"
                m.v = []
                tube(m, C - C[1], [r * q for q in (0.8, 1.0, 1.05, 0.95)], 7, _shade(g.get("color", self.c["peg_color"]), 0.15, rng))
                name = f"peg_{g['id']}" + (f"_{i + 1}" if len(spots) > 1 else "")
                o = m.to_object(name, self.col)
                o.location = C[1]
                o["room"] = g["room"]
                made.append(o)
                d = g["out"] * g.get("hang", 0.75)
                self.hooks[name] = fr.out([(s, fr.half + face + d, z + up * d + r * 1.04)])[0]
                if g.get("loose"):                   # what hangs here may slide out until it clears the wall
                    self.slides[name] = np.array([*fr.n, up]) * 0.004, int((g["out"] - 0.012 - d) / 0.004)
        for o in made:
            V, F = mesh_of(o)
            self.trees.append((BVHTree.FromPolygons(V.tolist(), F), V.min(0), V.max(0), V))
            self.things[o.name] = o
        for p in self.c.get("poles", []):                    # let into a joint of the wall at each end
            ends = []
            for wall, at in zip(p["walls"], p["ends"]):
                fr = hollows._Frame(self.walls[wall], at)
                j = self._joint(fr, fr.s0, p["z"], p["radius"], p["search"])
                if j is None:
                    raise ValueError(f"pole {p['id']}: no mud joint in {wall}")
                ends.append(fr.out([(j[1], fr.half + j[3] - p["deep"], j[2])])[0])
            a, b = np.array(ends)
            n = 9
            C = np.array([a + (b - a) * i / (n - 1) for i in range(n)])
            C[:, 0] += p["bow"] * np.sin(np.pi * np.arange(n) / (n - 1))
            m = _Mesh()
            m.mat = "wood"
            tube(m, C - a, [p["radius"] * (1 - 0.2 * i / (n - 1)) for i in range(n)], 8, self.c["peg_color"])
            o = m.to_object(p["id"], self.col)
            o.location, o["room"] = a, p["room"]
            self.things[p["id"]] = o
            q = C[0] + (C[-1] - C[0]) * p["hang"]
            q[0] = np.interp(q[1], *(lambda y, x: (y, x))(*zip(*sorted(zip(C[:, 1], C[:, 0])))))
            self.hooks[p["id"]] = q
            self.pole_turn = math.degrees(math.atan2(*(b - a)[[1, 0]]))


# ---------------------------------------------------------------- floors

def _pit(home, c):
    """Outline of the loose stone and of its opening."""
    rng = random.Random(f"{home.seed}:floor_stone")
    n, (L, W) = 9, c["size"]
    a = np.arange(n) * 2 * math.pi / n + np.array([rng.uniform(-0.12, 0.12) for _ in range(n)])
    e = (np.abs(np.cos(a)) ** 3 + np.abs(np.sin(a)) ** 3) ** (-1 / 3)
    k = e * np.array([rng.uniform(0.93, 1.05) for _ in range(n)])
    P = np.column_stack([np.cos(a) * k * L / 2, np.sin(a) * k * W / 2]) @ _R("Z", c["turn"])[:2, :2].T
    return P, P * (1 + c["gap"] / np.linalg.norm(P, axis=1))[:, None]


def _floor_stone(home, c, z):
    """The loose stone on its ledge over a small hollow lined with mud."""
    P, Q = _pit(home, c)
    at, n, rng = np.array(c["at"], float), len(P), random.Random(f"{home.seed}:floor_hollow")
    m = _Mesh()
    m.mat = "mud"
    rgb = lambda: _shade(c["mud"], 0.08, rng)
    ledge, floor = z - c["thick"] - 0.003, z - c["thick"] - c["deep"]
    rings = [(1.0, z - 0.001), (1.0, ledge), (c["inner"], ledge - 0.002), (c["inner"] * 0.93, floor + 0.02), (c["inner"] * 0.8, floor)]
    loops = [[m.vert((*(q * s), h), rgb()) for q in Q] for s, h in rings]
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]))
    m.face(loops[-1])
    o = m.to_object("floor_hollow", home.col)
    o.location, o["room"] = (*at, 0.0), "brothers"
    m = _Mesh()
    m.mat = "basalt_worn"
    T = c["thick"]
    loops = [[m.vert((*(p * s), h + (rng.uniform(-0.003, 0) if h == T else 0)), _shade((0.08, 0.08, 0.085), 0.1, rng)) for p in P]
             for s, h in ((0.92, 0), (1.0, T * 0.3), (1.0, T * 0.85), (0.96, T))]
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]), smooth=True)
    m.face(loops[0][::-1])
    m.face(loops[-1])
    s = m.to_object("loose_stone_eleazar", home.col)
    s.location, s["room"], s["movable"] = (*at, ledge + 0.001), "brothers", True
    return o, s


def _platform(home, c):
    """The raised earth the family sleeps on: level on top, its one free
    edge worn soft."""
    rng = random.Random(f"{home.seed}:platform")
    P, step = _ccw(c["points"]), c["step"]
    a, b = np.array(c["edge"][0], float), np.array(c["edge"][1], float)
    n = np.array([b[1] - a[1], -(b[0] - a[0])]) / np.linalg.norm(b - a)
    if ((P.mean(0) - a) @ n) < 0:
        n = -n
    w1, w2 = _wave(rng, n=3, lo=0.5, hi=1.6), _wave(rng, n=3, lo=0.4, hi=1.4)
    lo, hi = P.min(0), P.max(0)
    G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2)
    G = G[_inside(P, G)]
    k = len(P)
    co, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in [*P, *G]], [(i, (i + 1) % k) for i in range(k)], [list(range(k))], 1, 1e-6)
    m = _Mesh()
    m.mat, m.wound = "floor", True
    for p in co:
        q = np.array([p.x, p.y])
        d = (q - a) @ n + c["ragged"] * w1(q) - c["ragged"]
        t = min(max(d / c["soft"], 0), 1)
        t = t * t * (3 - 2 * t)
        m.vert((*q, c["base"] + (c["top"] - c["base"]) * t + c["noise"] * w2(q) * t), _shade(c["color"], 0.04, rng) if t > 0.9 else _shade(tuple(np.array(c["color"]) * 0.85), 0.04, rng))
    for f in faces:
        p, q, r = (co[i] for i in f)
        m.face(f if (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x) > 0 else f[::-1], smooth=True)
    o = m.to_object("sleeping_platform", home.col)
    o["room"] = "main"
    return o


def _open_ground(hole):
    """Leave the same opening in the flat ground under the floors."""
    g = bpy.data.objects["ground"]
    V, _ = mesh_of(g)
    z, lo, hi = float(V[:, 2].mean()), V.min(0), V.max(0)
    R = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]
    n = len(hole)
    co, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in [*R, *hole]], [(i, (i + 1) % 4) for i in range(4)] + [(4 + i, 4 + (i + 1) % n) for i in range(n)],
                                       [[0, 1, 2, 3]], 1, 1e-6)
    old = g.data
    me = bpy.data.meshes.new(old.name)
    keep = [f for f in faces if not _inside(np.array(hole), np.mean([co[i] for i in f], axis=0)[None, :2])[0]]
    me.from_pydata([(p.x - g.location.x, p.y - g.location.y, z - g.location.z) for p in co], [], keep)
    for mat in old.materials:
        me.materials.append(mat)
    g.data = me


def build(params, segs, collection, seed, other=None):
    home = Home(params, segs, collection, seed)
    home.other = other or collection
    c = home.c
    # The floors first: flat under what is wide, banked round the set-in jars.
    st = c.get("floor_stone")
    cfg = params["furnish"]["floor"]
    if st:
        P, Q = _pit(home, st)
        at = np.array(st["at"], float)
        cfg["pits"] = {st["room"]: [Q + at]}
    if "pool" in params:                                 # the floor stops under the pool's kerb
        cfg.setdefault("pits", {})[params["pool"]["room"]] = [pool.grown(params["pool"], pool.KERB - 0.02)]
    plan = {}
    for it in c["items"]:
        if it.get("on_floor") and it["room"] in {r["id"] for r in params["roofs"]["rooms"]}:
            home.get(it["model"])
            info = home.info[it["model"]]
            turn = it.get("turn", 0.0)
            if "wall" in it:
                n = hollows._Frame(home.walls[it["wall"]], it["at"]).n
                turn += math.degrees(math.atan2(-n[0], n[1]))
            plan.setdefault(it["room"], []).append({"surface": "floor", "c": np.array(it["at"], float), "yaw": math.radians(turn), "half": info["half"],
                                                    "sink": it.get("sink", 0.0), "foot": np.array([1.0, 1.0])})
    if st:
        plan.setdefault(st["room"], []).insert(0, {"surface": "floor", "c": at, "yaw": 0.0, "half": np.array(st["size"]) / 2 + 0.05, "sink": 0.0, "foot": np.array([1.0, 1.0])})
    laid = floors.lay(params, segs, plan, collection, seed)
    base = [bpy.data.objects["room_floors"]]
    if "platform" in c:
        base.append(_platform(home, c["platform"]))
    if st:
        base += _floor_stone(home, st, float(laid[st["room"]].height((Q + at).copy()).mean()))
        _open_ground(Q + at)
    if "pool" in params:
        base.append(pool.build(params["pool"], collection, seed))
        _open_ground(pool.grown(params["pool"], 0.1))
    for o in base:
        V, F = mesh_of(o)
        home.trees.append((BVHTree.FromPolygons(V.tolist(), F), V.min(0), V.max(0), V))
    home.pegs()
    for it in c["items"]:
        if it.get("hook") in {p["id"] for p in c.get("poles", [])}:
            it = dict(it, turn=home.pole_turn + it.get("turn", 0.0))
        home.set(it)
    home.levels = {k: f.level for k, f in laid.items()}
    return home


# ---------------------------------------------------------------- checks

def report(params, segs, home, doors, facts):
    """Everything stands on something and runs into nothing; ways and floor
    are clear; nothing that burns is near a fire."""
    c, say = params["checks"]["home"], _Say("home")
    T = {k: o for k, o in home.things.items() if o.type == "MESH"}
    trees = {k: tree_of([o]) for k, o in T.items()}
    built = {"walls": tree_of(bpy.data.collections["walls_stone"].objects), "roof and steps": tree_of([*bpy.data.collections["roofs"].objects, *bpy.data.collections["stairs"].objects]),
             "doors": tree_of(list(doors.values())), "fittings": tree_of(bpy.data.collections["rooms"].objects)}
    if "platform" in home.c:
        built["platform"] = tree_of([bpy.data.objects["sleeping_platform"]])
    if bpy.data.collections["shade"].objects:
        built["shade"] = tree_of(bpy.data.collections["shade"].objects)
    ground = tree_of([bpy.data.objects[n] for n in ("room_floors", "yard_earth")])
    yard = {o.name: tree_of([o]) for o in bpy.data.collections["yard"].objects if o.name != "yard_earth"}
    ok = lambda a, b: any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q in c["touching"])
    hit, names = [], list(T)
    for i, a in enumerate(names):
        for b, t in [*((n, trees[n]) for n in names[i + 1:]), *built.items(), *yard.items()]:
            if not ok(a, b):
                n = len(trees[a].overlap(t))
                if n:
                    hit.append((a, b, n))
    say("run into each other", not hit, f"{hit or 'nothing'}")
    all_ = [*trees.values(), *built.values(), *yard.values(), ground, home.static]
    air, low = [], []
    hooks = {it["id"] for it in home.c["items"] if "hook" in it}
    for k, o in T.items():
        if k in hooks or k.startswith("peg_") or k in {p["id"] for p in home.c.get("poles", [])}:
            continue
        V, _ = mesh_of(o)
        P = home._foremost(V, (0, 0, -1))
        up = c["sunk_max"]
        g = min(((h[3] - up) for p in P[:: max(1, len(P) // 700)] for t in all_ if t is not trees[k] and (h := t.ray_cast(Vector(p) + Vector((0, 0, up)), DOWN, 1.0))[0] is not None), default=9)
        if g > c["max_gap"]:                     # (its corners may miss a thin rim that carries it)
            b = BVHTree.FromPolygons((V - [0, 0, 0.004]).tolist(), [tuple(p.vertices) for p in o.data.polygons])
            if any(b.overlap(t) for t in all_ if t is not trees[k]):
                continue
            air.append((k, round(g, 3)))
        sunk = next((it.get("sink", 0) for it in home.c["items"] if it["id"] == k), 0)
        d = min((h[3] - up for p in P for t in (ground, *([built["platform"]] if "platform" in built else [])) if (h := t.ray_cast(Vector(p) + Vector((0, 0, up)), DOWN, 1.0))[0] is not None), default=0)
        if d < -0.004 - sunk:
            low.append((k, round(d, 3)))
    say("standing", not air and not low, f"{len(T)} things; hanging in the air {air}; sunk {low}")
    if "caught" in home.c:                       # set on the ground, yet resting on a stone of the wall
        aloft = {it["id"] for it in home.c["items"] if {"hook", "rack", "over", "roller", "sill"} & set(it) or it.get("from", 0) > 3}      # or lies on a roof
        high = [(k, round(z, 2)) for k, o in T.items() if k not in aloft and not k.startswith("peg_")
                and (z := float(mesh_of(o)[0][:, 2].min())) > home.c["caught"]]
        say("on the ground", not high, f"caught on a wall or on something else: {high}")

    loose = []                                   # set on another thing, yet caught on something above it
    for it in home.c["items"]:
        if "over" in it and it["id"] in T and it["over"] in T:
            d = float(mesh_of(T[it["id"]])[0][:, 2].min() - mesh_of(T[it["over"]])[0][:, 2].max())
            if d > 0.02:
                loose.append((it["id"], it["over"], round(d, 2)))
    say("on its stand", not loose, f"hanging above the thing it should lie on: {loose}")

    fell = []                                    # a rod or board across two pegs lies on both of them
    for it in home.c["items"]:
        if "rack" in it and it["id"] in T:
            z = float(mesh_of(T[it["id"]])[0][:, 2].min())
            off = max(abs(z - float(mesh_of(T[f"peg_{it['rack']}_{i}"])[0][:, 2].max())) for i in (1, 2))
            if off > 0.08:                       # an oar or a rolled sail sags a little between them
                fell.append((it["id"], round(off, 2)))
    say("on its pegs", not fell, f"not lying on both pegs: {fell}")

    # Clear ways through each room, past everything taller than a shin.
    y = params["checks"]["yard"]
    P = _points([o for o in T.values()], y["shin"], y["head"])
    near, widths, clear = _nearest(P), {}, {}
    for r in c["ways"]:
        q = dict(params, checks=dict(params["checks"], **{"from": r["from"], "to": r["to"], "reach": r.get("reach", params["checks"]["reach"])}))
        widths.update(checks.path_widths(q, segs, extra=near, clear=clear))
    say("ways", min(widths.values()) >= y["path_min"], ", ".join(f"{k} {v:.2f} m" for k, v in widths.items()))

    # Five people round the table.
    if "sitters" in c:
        s = c["sitters"]
        low = _points([o for k, o in T.items() if k not in s["table"]], s["above"], 1.0)
        dist = _nearest(low)
        best = (0, None)
        for a0 in np.arange(0, 360, 5):
            A = np.radians(a0 + np.arange(s["people"]) * 360 / s["people"])
            X, Y = s["at"][0] + s["radius"][0] * np.cos(A), s["at"][1] + s["radius"][1] * np.sin(A)
            d = min(dist(X, Y).min(), checks.obstacle_distance(params, segs, X, Y).min())
            best = max(best, (d, a0))
        say("five at table", best[0] >= s["room"], f"each has {best[0]:.2f} m clear all round")

    # Fire.
    for f in c["fires"]:
        worst = []
        for k, o in T.items():
            if k in f.get("but", []) or o["room"] not in f["rooms"]:
                continue
            mats = [m.name[4:] for m in o.data.materials]
            burn = {i for i, m in enumerate(mats) if m in BURNS}
            V, F = mesh_of(o)
            idx = {v for p, q in zip(o.data.polygons, F) if p.material_index in burn for v in q}
            if idx:
                Q = V[list(idx)]
                Q = Q[Q[:, 2] < f["below"]]
                if len(Q):
                    worst.append((float(np.linalg.norm(Q[:, :2] - f["at"], axis=1).min() - f["r"]), k))
        worst.sort()
        say(f"away from the {f['id']}", not worst or worst[0][0] >= f["clear"], ", ".join(f"{k} {d:.2f} m" for d, k in worst[:3]))

    # The loose stones can be got at.
    heavy = []
    for q in c.get("keep_light", []):
        for k, o in T.items():
            V, _ = mesh_of(o)
            d = np.linalg.norm(V - np.array(q["at"]), axis=1).min()
            if d < q["r"] and not k.startswith(tuple(q["but"])):
                heavy.append((q["id"], k, round(float(d), 2)))
    if "keep_light" in c:
        say("loose stones", not heavy, f"free to open; in the way: {heavy}")
    print(f"[home] walking level: {', '.join(f'{k} {v * 100:.1f} cm' for k, v in home.levels.items())}")
    return say.done()
