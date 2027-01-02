"""Stage 7: the room floors (DECISIONS D102-D106).

Two kinds, chosen per room in params.json -> furnish.floor.rooms:

  earth    beaten earth: gently uneven, trodden smooth and a little hollow
           along the ways in from the doors, slightly raised where nobody
           treads at the foot of the walls, with a few worn hollows and
           trodden-in pebbles and potsherds
  cobbles  local basalt fieldstones laid flat side up, close-set, their tops
           worn nearly level, dark earth in the gaps with the odd potsherd

Order of work: the furniture's plan positions come first (objects.furnish),
then the floors are made round them (earth lies flat under a mat; no cobble
where a round-based jar is set into the ground), and last seat() lowers
every item onto the finished floor. Every choice comes from --seed.
"""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

from .roofs import _Mesh, _ccw, _dist, _inside
from .walls import _make_prototypes


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _field(rng, lo, hi, n=5):
    """A smooth random field in about [-1, 1] over the plan, for (M, 2) points."""
    W = [(rng.uniform(0, 2 * math.pi), 2 * math.pi / rng.uniform(lo, hi), rng.uniform(0, 2 * math.pi)) for _ in range(n)]
    return lambda P: sum(np.sin(k * (P[:, 0] * math.cos(a) + P[:, 1] * math.sin(a)) + q) for q, k, a in W) / n * 1.4


def _seg_dist(P, a, b):
    e = b - a
    t = np.clip(((P - a) @ e) / max(e @ e, 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * e), axis=1)


def _clip(poly, n, d):
    """The part of a convex polygon where p . n <= d."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp, sq = p @ n - d, q @ n - d
        if sp <= 0:
            out.append(p)
        if (sp < 0) != (sq < 0) and abs(sp - sq) > 1e-12:
            out.append(p + (q - p) * sp / (sp - sq))
    return out


def _area(Q):
    return 0.5 * abs(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))


class RoomFloor:
    """One room's floor: its height field, then its mesh, then its walking level."""

    def __init__(self, params, spec, walls, seed):
        self.id = spec["id"]
        self.cfg = cfg = params["furnish"]["floor"]
        self.kind = cfg["rooms"].get(self.id, cfg["default"])
        if self.kind not in ("earth", "cobbles"):
            raise ValueError(f"furnish.floor.rooms.{self.id}: unknown floor '{self.kind}'")
        self.P = _ccw(spec["outline"])
        self.pits = [_ccw(p) for p in cfg.get("pits", {}).get(self.id, [])]    # openings left in the floor
        self.walls = walls
        self.rng = rng = random.Random(f"{seed}:floor:{self.id}")
        self.wave = _field(rng, *cfg["wave"])
        self.bend = [_field(rng, 0.9, 2.5) for _ in range(2)]
        self.fine = _field(rng, 0.35, 0.9)
        # A coarse sample of the open floor: where a hollow or a pebble may go.
        lo, hi = self.P.min(0), self.P.max(0)
        G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], 0.1), np.arange(lo[1], hi[1], 0.1)), -1).reshape(-1, 2)
        G = G[_inside(self.P, G)]
        c = self.clear(G)
        self.open, self.open_clear = G[c > 0.05], c[c > 0.05]
        self.area = len(self.open) * 0.01
        self.ways = self._ways(params)
        self.hollows = []
        for _ in range(round(self.area * cfg["hollows"]["per_m2"])):
            h = cfg["hollows"]
            self.hollows.append((self.open[rng.randrange(len(self.open))], rng.uniform(*h["radius"]), rng.uniform(*h["depth"])))
        self.pads, self.sunk, self.feet = [], [], []
        self.bvh, self.level = None, None

    def clear(self, P):
        """Distance to the nearest wall face; the walls' ends are square."""
        best = np.full(len(P), np.inf)
        for w in self.walls:
            a, u = np.array(w.a), np.array(w.u)
            d = P - a
            t = d @ u
            q = np.stack([np.maximum(-t, t - w.length), np.abs(d @ np.array([-u[1], u[0]])) - w.thickness / 2], 1)
            best = np.minimum(best, np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0))
        return best

    def _ways(self, params):
        """Trodden ways: from each door to the middle of the open floor, and
        from door to door."""
        heart = self.open[self.open_clear > self.open_clear.max() * 0.8].mean(0)
        doors = []
        for o in params["openings"]:
            at = np.array(o["at"], float)
            if o["kind"] == "door" and not o.get("blocked") and _dist(self.P, at[None])[0] < 0.25:
                doors.append(at)
        ways = [(d, heart) for d in doors]
        return ways + [(a, b) for i, a in enumerate(doors) for b in doors[i + 1:]]

    def trodden(self, P):
        """0 (never walked on) to 1 (the middle of a path)."""
        c = self.cfg["path"]
        Q = P + c["wobble"] * np.stack([f(P) for f in self.bend], 1)
        t = np.zeros(len(P))
        for a, b in self.ways:
            t = np.maximum(t, _smooth(1.5 * (1 - _seg_dist(Q, a, b) / c["width"])))
        return t

    def base(self, P):
        """The earth's height before anything stood on it."""
        cfg = self.cfg
        if self.kind == "cobbles":
            cb = cfg["cobbles"]
            return cb["earth_z"] + cb["earth_noise"] * self.fine(P)
        t = self.trodden(P)
        z = cfg["z"] + cfg["noise"] * (0.75 * self.wave(P) + 0.25 * (1 - t) * self.fine(P))
        z -= cfg["path"]["depth"] * t
        z += cfg["edge"]["rise"] * _smooth(1 - self.clear(P) / cfg["edge"]["width"]) * (1 - t)
        for c, r, d in self.hollows:
            z -= d * _smooth(1 - np.linalg.norm(P - c, axis=1) / r)
        return np.maximum(z, cfg["min_z"])

    def height(self, P):
        """The finished earth: flat under what stands on it, banked up a
        little round jars set into it."""
        z = self.base(P)
        fade = self.cfg["pad_fade"]
        for c, R, half, (a, bx, by) in self.pads:
            L = (P - c) @ R
            d = np.linalg.norm(np.maximum(np.abs(L) - half, 0), axis=1)
            w = _smooth(1 - d / fade)
            z = z * (1 - w) + (a + bx * (P[:, 0] - c[0]) + by * (P[:, 1] - c[1])) * w
        k = self.cfg["collar"]
        for c, r in self.sunk:
            z += k["height"] * np.exp(-((np.linalg.norm(P - c, axis=1) - r) / k["width"]) ** 2)
        return z

    # -------------------------------------------------------- furniture

    def reserve(self, items):
        """Take note of the room's furniture before the floor is laid."""
        for it in items:
            if it["surface"] != "floor":
                continue
            c, yaw, half = it["c"], it["yaw"], it["half"]
            R = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
            self.feet.append((c, R, half))
            if it["sink"]:
                self.sunk.append((c, min(half) * self.cfg["set_in"]))
            elif self.kind == "earth":
                h = half * it["foot"]
                S = c + _grid(h, 7) @ R.T
                self.pads.append((c, R, h, _plane(S, self.base(S), c, self.cfg["max_tilt_deg"])))

    def _under(self, P, grow):
        """Points under a piece of furniture."""
        u = np.zeros(len(P), bool)
        for c, R, half in self.feet:
            u |= (np.abs((P - c) @ R) < half + grow).all(1)
        return u

    # -------------------------------------------------------- mesh

    def build(self, m, sherds, pebbles):
        """Add this floor to the mesh, and keep a ray-cast copy of its surface."""
        cfg = self.cfg
        S = _Mesh()                       # the surface things stand on
        S.wound = True
        self._earth(S)
        n = {"stones": self._cobbles(S)} if self.kind == "cobbles" else {}
        self.bvh = BVHTree.FromPolygons(S.v, S.f)
        crest = self.surface(self.open)
        self.level = float(np.median(crest) if self.kind == "earth" else np.percentile(crest, 75))
        _append(m, S)
        lit = cfg["litter"]
        if self.kind == "earth":
            n["pebbles"] = self._litter(m, pebbles, "basalt", lit["pebbles"])
        n["sherds"] = self._litter(m, sherds, "terracotta", lit["gap_sherds" if self.kind == "cobbles" else "sherds"])
        return n

    def surface(self, P):
        """Height of the finished floor under each plan point."""
        out = np.empty(len(P))
        for i, (x, y) in enumerate(P):
            hit = self.bvh.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))
            out[i] = hit[0].z if hit[0] is not None else self.cfg["z"]
        return out

    def _earth(self, S):
        cfg = self.cfg
        cob = self.kind == "cobbles"
        step = cfg["cobbles"]["earth_step"] if cob else cfg["step"]
        P = self.P
        lo, hi = P.min(0), P.max(0)
        G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2)
        # Nothing under the walls but the outline itself.
        G = G[_inside(P, G) & (_dist(P, G) > step * 0.45)]
        G = G[self.clear(G) > -step]
        for q in self.pits:
            G = G[~_inside(q, G) & (_dist(q, G) > step * 0.3)]
        n = len(P)
        rims, k = [], n
        for q in self.pits:
            rims += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]
            k += len(q)
        co, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in [*P, *(p for q in self.pits for p in q), *G]], [(i, (i + 1) % n) for i in range(n)] + rims,
                                           [list(range(n))], 1, 1e-6)
        V = np.array([(c.x, c.y) for c in co])
        z = self.height(V)
        t = np.zeros(len(V)) if cob else self.trodden(V)
        edge = _smooth(1 - self.clear(V) / cfg["edge"]["width"]) * (1 - t)
        k = 1 + cfg["path"]["shade"] * t + cfg["edge"]["shade"] * edge
        k = np.full(len(V), cfg["cobbles"]["earth_shade"]) if cob else k
        k = k * np.array([1 + self.rng.uniform(-1, 1) * cfg["variation"] for _ in V])
        S.mat = "floor"
        idx = [S.vert((x, y, h), tuple(c * s for c in cfg["color"])) for (x, y), h, s in zip(V, z, k)]
        for f in faces:
            if len(f) == 3 and _inside(P, V[list(f)].mean(0)[None])[0] and \
                    not any(_inside(q, V[list(f)].mean(0)[None])[0] for q in self.pits):
                a, b, c = V[list(f)]
                f = f if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0 else f[::-1]
                S.face([idx[i] for i in f], smooth=True)

    def _cobbles(self, S):
        """Fieldstones fitted by eye: the big ones first, smaller ones into
        what is left. Each takes the ground nearest to it (a cell of the
        power diagram), less a gap, with its corners knocked off, so
        neighbours follow each other without being cut to fit."""
        cb, rng = self.cfg["cobbles"], self.rng
        lo, hi = self.P.min(0), self.P.max(0)
        sites, grid, cell = [], {}, 2 * cb["sizes"][0][1]

        def near(p, k=1):
            gx, gy = int(p[0] // cell), int(p[1] // cell)
            return [s for i in range(-k, k + 1) for j in range(-k, k + 1) for s in grid.get((gx + i, gy + j), ())]

        for r0, r1, per_m2 in cb["sizes"]:
            N = int((hi - lo).prod() * per_m2)
            C = np.array([(rng.uniform(lo[0], hi[0]), rng.uniform(lo[1], hi[1])) for _ in range(N)])
            r = np.array([rng.uniform(r0, r1) for _ in range(N)])
            ok = _inside(self.P, C) & (self.clear(C) > cb["wall_clear"] + r * 0.7)
            for c, q in self.sunk:
                ok &= np.linalg.norm(C - c, axis=1) > q + r * 0.7
            for p, rr in zip(C[ok], r[ok]):
                if all(np.linalg.norm(p - q) > (rr + rq) * cb["pack"] for q, rq in near(p)):
                    s = (p, rr)
                    sites.append(s)
                    grid.setdefault((int(p[0] // cell), int(p[1] // cell)), []).append(s)
        sites = [s for s in sites if not any(_inside(q, s[0][None])[0] for q in self.pits)]
        # Walls as rectangles: a stone stops at the face it lies in front of,
        # and at the edge of an opening in the floor.
        rects = []
        for q in self.pits:
            e = np.roll(q, -1, 0) - q
            nn = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
            rects.append([(n, a @ n) for n, a in zip(nn, q)])
        for w in self.walls:
            a, b, u = np.array(w.a), np.array(w.b), np.array(w.u)
            nn = np.array([-u[1], u[0]])
            h = w.thickness / 2 + cb["wall_clear"]
            rects.append([(u, b @ u), (-u, -(a @ u)), (nn, a @ nn + h), (-nn, -(a @ nn) + h)])
        made = 0
        T = self.trodden(np.array([s[0] for s in sites]))
        for (p, r), worn in zip(sites, T):
            R = r * cb["reach"]
            gap = rng.uniform(*cb["gap"]) / 2
            a0 = rng.uniform(0, math.pi)
            poly = [p + R * np.array([math.cos(a0 + math.pi * i / 6), math.sin(a0 + math.pi * i / 6)]) for i in range(12)]
            for q, rq in near(p, 2):
                d = q - p
                L = np.linalg.norm(d)
                if L < 1e-9 or L > R + rq * cb["reach"]:
                    continue
                n = d / L
                poly = _clip(poly, n, p @ n + (L * L + r * r - rq * rq) / (2 * L) - gap)
            for c, q in self.sunk:
                L = np.linalg.norm(c - p)
                if L < q + R:
                    n = (c - p) / L
                    poly = _clip(poly, n, p @ n + L - q)
            for rc in rects:
                n, d = max(rc, key=lambda s: p @ s[0] - s[1])
                poly = _clip(poly, -n, -d)
            if len(poly) < 3:
                continue
            Q = np.array(poly)
            Q = Q[np.linalg.norm(Q - np.roll(Q, 1, 0), axis=1) > 0.004]
            if len(Q) < 3 or _area(Q) < cb["min_area"]:
                continue
            # Knock the corners off, then even the outline out to a few points.
            f = rng.uniform(*cb["round"])
            nx = np.roll(Q, -1, 0)
            Q = np.stack([Q + (nx - Q) * f, Q + (nx - Q) * (1 - f)], 1).reshape(-1, 2)
            Q = _resample(Q, cb["sides"][0] if _area(Q) < cb["small_area"] else cb["sides"][1])
            c = Q.mean(0)
            Q = c + (Q - c) * np.array([1 - rng.uniform(0, cb["ragged"]) for _ in Q])[:, None]
            self._stone(S, c, Q, worn, rng, cb)
            made += 1
        return made

    def _stone(self, S, c, Q, worn, rng, cb):
        """One stone: sides going down into the earth, a rounded shoulder and
        a slightly domed top. No underside: it is never seen."""
        S.mat = "basalt_worn" if rng.random() < cb["worn_share"] + 0.5 * worn else "basalt"
        k = 1 + rng.uniform(-cb["variation"], cb["variation"])
        rgb = tuple(x * k for x in cb["color"])
        top = cb["top"] + rng.uniform(-1, 1) * cb["top_jitter"] - cb["path_wear"] * worn
        slope = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * cb["slope"]
        size = math.sqrt(_area(Q))
        bev = min(cb["shoulder"], size * 0.16)
        ring = []
        for inset, drop in ((-0.004, None), (0.0, bev * 0.9), (bev, cb["dome"])):
            row = []
            for q in Q:
                L = np.linalg.norm(q - c)
                p = c + (q - c) * max(1 - inset / L, 0.3)
                z = cb["earth_z"] - cb["set_depth"] if drop is None else \
                    top + (p - c) @ slope - drop * (1 + rng.uniform(-0.25, 0.25))
                row.append(S.vert((*p, z), rgb))
            ring.append(row)
        mid = S.vert((*c, top), rgb)
        n = len(Q)
        for i in range(n):
            j = (i + 1) % n
            for lo, hi in zip(ring, ring[1:]):
                S.face((lo[i], lo[j], hi[j]), smooth=True)
                S.face((lo[i], hi[j], hi[i]), smooth=True)
            S.face((ring[2][i], ring[2][j], mid), smooth=True)

    def _litter(self, m, protos, mat, c):
        """Small things trodden into the earth, just proud of it. In a cobbled
        room they lie in the gaps only."""
        rng, want, done = self.rng, round(self.area * c["per_m2"]), 0
        rgb0 = (0.5, 0.5, 0.5)
        for _ in range(want * 60):
            if done >= want:
                break
            p = self.open[rng.randrange(len(self.open))] + np.array([rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)])
            s = rng.uniform(*c["size"])
            if self.clear(p[None])[0] < s + 0.02 or self._under(p[None], s)[0]:
                continue
            z = float(self.height(p[None])[0])
            if self.kind == "cobbles":
                # All of it must lie on earth, not in or under a stone.
                ring = p + 0.42 * s * np.array([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
                if (self.surface(np.vstack([p, ring])) > z + 0.004).any():
                    continue
            V, F = protos[rng.randrange(len(protos))]
            a, tilt = rng.uniform(0, 2 * math.pi), math.radians(rng.uniform(-1, 1) * c["tilt_deg"])
            M = np.array(Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(tilt, 3, "X")) * s
            W = V @ M.T
            W = W + [*p, z + rng.uniform(*c["proud"]) - W[:, 2].max()]
            k = 1 + rng.uniform(-0.3, 0.3)
            m.mat, m.wound = mat, False
            i0 = len(m.v)
            for q in W:
                m.vert(q, tuple(x * k for x in rgb0))
            for f in F:
                m.face([i0 + int(i) for i in f], smooth=mat == "basalt")
            done += 1
        return done


def _resample(Q, n):
    """n points evenly spaced round a closed outline."""
    D = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)
    s = np.concatenate([[0], np.cumsum(D)])
    C = np.vstack([Q, Q[:1]])
    t = np.arange(n) * s[-1] / n
    return np.stack([np.interp(t, s, C[:, k]) for k in (0, 1)], 1)


def _grid(half, n):
    t = np.linspace(-1, 1, n)
    return np.stack(np.meshgrid(t, t), -1).reshape(-1, 2) * half


def _plane(P, z, c, max_tilt):
    """Best plane a + bx (x - cx) + by (y - cy), no steeper than max_tilt."""
    A = np.column_stack([np.ones(len(P)), P - c])
    a, bx, by = np.linalg.lstsq(A, z, rcond=None)[0]
    k = min(1.0, math.tan(math.radians(max_tilt)) / max(math.hypot(bx, by), 1e-9))
    return float(z.mean()) if k < 1 else float(a), float(bx * k), float(by * k)


def _append(m, S):
    b = len(m.v)
    m.v += S.v
    m.c += S.c
    m.f += [tuple(i + b for i in f) for f in S.f]
    m.smooth += S.smooth
    m.fm += S.fm
    m.fw += S.fw


def _sherds(c, rng):
    """Bits of broken pot, 1 across: curved, three- to five-cornered."""
    out = []
    for _ in range(c["prototypes"]):
        n = rng.randint(3, 5)
        a0 = rng.uniform(0, 6.3)
        P = [(0.5 * rng.uniform(0.65, 1.0) * math.cos(a0 + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n),
              0.5 * rng.uniform(0.65, 1.0) * math.sin(a0 + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n)) for i in range(n)]
        z = lambda x: -c["curve"] * x * x
        V = [(x, y, z(x)) for x, y in P] + [(x, y, z(x) - c["thick"]) for x, y in P]
        F = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)]
        F += [t for i in range(n) for t in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n))]
        out.append((np.array(V, float), F))
    return out


def lay(params, walls, plan, collection, seed):
    """Build every room's floor round its furniture (plan: {room: items}).
    One object, room_floors; returns {room: RoomFloor}."""
    cfg = params["furnish"]["floor"]
    rng = random.Random(f"{seed}:floors")
    lit = cfg["litter"]
    sherds = _sherds(lit["sherd"], rng)
    pebbles = [(V[:, [0, 2, 1]] * [1, 0.85, 0.6], F) for V, F in _make_prototypes(lit["pebble"]["prototypes"], lit["pebble"]["shape"], rng)]
    m = _Mesh()
    out, tally = {}, {}
    for spec in params["roofs"]["rooms"]:
        fl = RoomFloor(params, spec, walls, seed)
        fl.reserve(plan.get(fl.id, []))
        tally[fl.id] = {"kind": fl.kind, **fl.build(m, sherds, pebbles)}
        out[fl.id] = fl
    obj = m.to_object("room_floors", collection)
    for rid, fl in out.items():
        obj[f"level_{rid}"] = fl.level        # the walking level, for collision
        obj[f"kind_{rid}"] = fl.kind
    print(f"[stage7] floors: {tally}; {len(obj.data.polygons)} faces")
    return out


def seat(items, surface, cfg):
    """Stand each item, and all that stands on it, on the finished floor
    (or shelf): turned to the lie of the ground, resting on its high points.
    Things with sink are set into the earth and stay as they lean."""
    for it in items:
        s = surface[it["surface"]]
        c, yaw = it["c"], it["yaw"]
        if it["sink"] and it["surface"] == "floor":
            a, bx, by = float(s.base(c[None])[0]) - it["sink"], 0.0, 0.0
        else:
            R = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
            h = it["half"] * it["foot"]
            P = c + _grid(h, max(7, min(25, int(h.max() / 0.03)))) @ R.T
            z = s.surface(P)
            _, bx, by = _plane(P, z, c, cfg["max_tilt_deg"])
            a = float(np.percentile(z - (P - c) @ np.array([bx, by]), cfg["rest_percentile"])) - cfg["press"]
        n = Vector((-bx, -by, 1.0)).normalized()
        T = Matrix.Translation((*c, a)) @ Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4() @ \
            Matrix.Translation((-c[0], -c[1], -it["z"]))
        for o in it["objs"]:
            o.matrix_world = T @ o.matrix_world


class Top:
    """The top of a built thing (the shelf), to stand items on."""

    def __init__(self, objs, z):
        V, F = [], []
        for o in objs:
            b = len(V)
            V += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
            F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
        self.bvh, self.z = BVHTree.FromPolygons(V, F), z

    def surface(self, P):
        hits = [self.bvh.ray_cast(Vector((x, y, self.z + 0.4)), Vector((0, 0, -1)))[0] for x, y in P]
        return np.array([h.z if h is not None else self.z for h in hits])
