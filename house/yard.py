"""Stage 5 of a preset: a poor family's yard and salting shed. Packed earth
with a few cobbles on the busy paths, oven, hand mill, water jar, washing
place, fig tree, animals' corner and drying rack; in the shed two plastered
basins, the row of jars on their ledge and the baskets. The models are the
ones Peter's house uses (props.py, courtyard.py), smaller and plainer.
Everything that can be moved is an object of its own with its origin at the
middle of its base. Positions and sizes: params["yard"], and params["marks"]
for what the approved plan already places."""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import checks, courtyard, props
from .courtyard import _rot_axis, _rotz
from .roofs import _Mesh, _ccw, _dist, _inside, _shade, _wave, tube
from .walls import _make_prototypes, _StoneMesh
from .yard_checks import tree_of

DOWN = Vector((0, 0, -1))


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


class _Yard:
    """What everything in the yard needs: settings, ground, plan positions."""

    def __init__(self, params, segs, collection, seed):
        self.params, self.c, self.col, self.seed = params, params["yard"], collection, seed
        self.walls = {w.id: w for w in segs}
        self.segs = segs
        self.marks = {m["id"]: m for m in params["marks"]}
        self.stones = tree_of([o for o in bpy.data.collections["walls_stone"].objects])
        g = self.c["ground"]
        wave = _wave(random.Random(f"{seed}:ground"), n=4, lo=0.8, hi=3.0)
        # water runs to the street door, and in an open outer court to the street too
        low = [np.array(g[k], float) for k in ("low_at", "low_at_2") if k in g]
        self.ground = lambda p: (g["low"] + g["fall"] * min(math.dist(p[:2], q) for q in low) + g["noise"] * wave(p)
                                 - g["wear"] * float(self.worn(np.array([p[:2]], float))[0]))
        if "indoors" in g:                           # an oven, a mill or a jar can also stand in a room
            outside, rooms = self.ground, [np.array(r["outline"], float) for r in params["roofs"]["rooms"]]
            self.ground = lambda p: g["indoors"] if any(_inside(q, np.array([p[:2]], float))[0] for q in rooms) else outside(p)
        self.tile = params["materials"]["recipes"]

    def rng(self, name):
        return random.Random(f"{self.seed}:yard:{name}")

    def worn(self, P):
        """1 on the busy paths, falling to 0 beside them."""
        d = np.full(len(P), np.inf)
        for line in self.c["paths"]["lines"]:
            for a, b in zip(line, line[1:]):
                a, b = np.array(a, float), np.array(b, float)
                t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                d = np.minimum(d, np.linalg.norm(P - (a + np.outer(t, b - a)), axis=1))
        return 1 - _smooth((d - self.c["paths"]["half_width"]) / self.c["paths"]["edge"])

    def item(self, name, parts, at, R=np.eye(3), z=None, mesh=None, **facts):
        """A movable thing. parts: [(V, F, UVs or None, material, colour(s))]
        in the model's own frame. at: where the middle of its base goes (z:
        its height, else the ground). mesh: share an earlier item's mesh."""
        if mesh is None:
            allv = np.concatenate([p[0] for p in parts])
            lo, hi = allv.min(0), allv.max(0)
            off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
            m = _Mesh()
            for V, F, uv, mat, rgb in parts:
                m.mat = mat
                tile = self.tile.get(mat, {}).get("tile", 1.0)
                k = len(m.v)
                many = np.ndim(rgb) == 2
                for i, p in enumerate(V - off):
                    m.vert(p, tuple(rgb[i]) if many else rgb)
                for j, f in enumerate(F):
                    m.face([k + int(i) for i in f], smooth=True, uv=uv[j] / tile if uv is not None else None)
            o = m.to_object(name, self.col)
        else:
            o = bpy.data.objects.new(name, mesh)
            self.col.objects.link(o)
        T = Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                T[i][j] = R[i][j]
        T.translation = (*at[:2], self.ground(at) if z is None else z)
        o.matrix_world = T
        o["movable"] = True
        for k, v in facts.items():
            o[k] = v
        return o


# ------------------------------------------------------------ ground

def _ring(y, sm, protos):
    """Small stones ringed round the oven's foot, except at its mouth."""
    o, rng = y.c["oven"], y.rng("ring")
    at, mouth = np.array(y.marks["tabun"]["at"]), math.radians(o["mouth_deg"])
    a = 0.0
    while a < 2 * math.pi:
        r = rng.uniform(*o["ring_stone"])
        p = at + (o["radius"] + r * 0.75) * np.array([math.cos(a), math.sin(a)])
        off = math.atan2(math.sin(a - mouth), math.cos(a - mouth))
        if abs(off) > o["ring_open"] and courtyard._wall_clear(y.segs, p[None])[0] > r * 0.9:
            M = _rotz(a + rng.uniform(-0.3, 0.3)) @ np.diag([1.7 * r, 2 * r, 2 * r * rng.uniform(0.7, 1.0)])
            sm.add(protos[rng.randrange(len(protos))], M, np.array([*p, y.ground(p) + r * 0.45]), 1 + rng.uniform(-0.3, 0.3))
        a += 1.75 * r / o["radius"]


def _chocks(y, sm, protos, rng):
    """Stones that steady the water jar."""
    c, jar = y.c["water_jar"], np.array(y.marks["water_jar"]["at"])
    for k in range(c["chocks"]):
        t = math.radians(c["chock_from"]) + k * 2.1 + rng.uniform(-0.2, 0.2)
        p = jar + 0.13 * np.array([math.cos(t), math.sin(t)])
        sm.add(protos[k], _rotz(t) @ np.diag([0.07, 0.08, 0.06]), np.array([*p, y.ground(p) + 0.018]), 1.1)


def _ground(y):
    """The earth over the yard and the shed, and cobbles where feet wear it."""
    c, rng = y.c, y.rng("earth")
    m = _Mesh()
    m.mat = "earth"
    poly = _ccw(c["ground"]["outline"])
    courtyard._earth(m, poly, dict(c["ground"], z=0.0, noise=1.0, _rng=rng), y.ground)
    m.to_object("yard_earth", y.col)

    q, rng = c["cobbles"], y.rng("cobbles")
    protos = _make_prototypes(q["prototypes"], y.params["court"]["cobbles"]["shape"], rng)
    thin = _wave(rng, n=3, lo=0.5, hi=1.6)
    jar = np.array(y.marks["water_jar"]["at"])
    keep = [("circle", m["at"], m["r"] + 0.03) for m in (y.marks[k] for k in ("tabun", "mill", "goat", "fig_trunk"))]
    keep += [("poly", np.array(m)) for m in (y.marks["pen"]["points"], *(checks.stair_poly(s) for s in y.params["stairs"]))]
    w = c["wash"]
    keep += [("circle", w["at"], max(w["size"]) / 2 + 0.03), ("circle", w["drain"], w["drain_radius"] + 0.02),
             ("circle", jar.tolist(), y.marks["water_jar"]["r"])]

    def mask(P):
        near = np.linalg.norm(P - jar, axis=1) < q["jar_reach"]
        t = np.array([thin(p) for p in P])
        return ((y.worn(P) > 0.5) | near) & (t < q["cover"])
    sm = _StoneMesh()
    n = courtyard._cobbles(sm, poly, "yard", dict(q, earth_patch=9.0, thin_courts=[], mask=mask, ground=y.ground),
                           y.segs, keep, rng, protos)
    _ring(y, sm, protos)
    # Chocks that steady the water jar, and the soak-away's pebbles.
    rng = y.rng("pebbles")
    _chocks(y, sm, protos, rng)
    for _ in range(w["drain_pebbles"]):
        rr, t, r = w["drain_radius"] * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi), rng.uniform(*w["pebble"])
        p = np.array(w["drain"]) + rr * np.array([math.cos(t), math.sin(t)])
        sm.add(protos[rng.randrange(len(protos))], _rotz(rng.uniform(0, 3)) @ np.diag([2 * r, 2 * r, 1.5 * r]),
               np.array([*p, y.ground(p) + rng.uniform(-0.3, 0.3) * r]), rng.uniform(1.2, 2.2))
    sm.to_object("wall_stones_yard", y.params["court"]["basalt"], y.col)
    return n


# ------------------------------------------------------------ yard things

def _stalks(m, y, spots, c, rng):
    """Loose stalks of straw: (point, height above it) each."""
    m.mat = "twine"
    for p, h in spots:
        a, L = rng.uniform(0, 2 * math.pi), rng.uniform(*c["length"]) / 2
        u = np.array([math.cos(a), math.sin(a), rng.uniform(-0.12, 0.12)])
        n = np.array([-u[1], u[0], 0.0]) * rng.uniform(*c["width"]) / 2
        q = np.array([*p, h])
        rgb = _shade(c["color"], c["variation"], rng)
        m.face([m.vert(x, rgb) for x in (q - u * L - n, q + u * L - n, q + u * L + n, q - u * L + n)])


def _mound(R, H, rng, seg=22, rings=7, oval=1.0):
    """A low heap: (V, F), base at z = 0."""
    w = _wave(rng, n=3, lo=R * 0.6, hi=R * 2)
    V, F = [(0, 0, H)], []
    for i in range(1, rings + 1):
        t = i / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            r = R * t * (1 + 0.12 * w((math.cos(a) * R, math.sin(a) * R)))
            p = (r * math.cos(a), r * math.sin(a) * oval)
            V.append((*p, max(0.0, H * (1 - t ** 1.7) * (1 + 0.16 * w(p)))))
    F += [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(rings - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            F.append((a, a + seg, b + seg, b))
    F.append(tuple(1 + (rings - 1) * seg + j for j in range(seg))[::-1])
    return np.array(V, float), F


def _oven(y):
    c, at = dict(y.c["oven"]), y.marks["tabun"]["at"]
    a, z = math.radians(c["mouth_deg"]), y.ground(at)
    c.update(at=at, opening_dir=[math.cos(a), math.sin(a)])
    m = _Mesh()
    m.mat = "clay_oven"
    courtyard._oven(m, c, y.rng("oven"))
    # Soot: black inside, round the top hole and licking up over the mouth.
    for i, (p, rgb) in enumerate(zip(m.v, m.c)):
        r, t = math.dist(p[:2], at), math.atan2(p[1] - at[1], p[0] - at[0]) - a
        t = abs(math.atan2(math.sin(t), math.cos(t)))
        full = c["radius"] * max(1e-6, 1 - (p[2] / c["height"]) ** c["shape"]) ** 0.5
        inside = r < full - c["wall"] * 0.6
        s = max(0.85 * inside, float(_smooth((p[2] / c["height"] - 0.72) / 0.2)) * 0.92,
                0.9 * float(_smooth((c["lick"] - math.hypot(t / (c["opening"][0] / 2 / c["radius"]), p[2] / c["opening"][1])) / (c["lick"] - 1))))
        m.c[i] = (*[x * (1 - s) + 0.03 * s for x in rgb[:3]], 1.0)
    m.v = [(p[0], p[1], p[2] + z - 0.012) for p in m.v]
    m.to_object("tabun", y.col)
    m = _Mesh()
    m.mat = "ash"
    courtyard._ash(m, dict(c, _earth_z=z), y.rng("ash"))
    m.to_object("tabun_ash", y.col)


def _jar_mesh(y, spec, rng):
    """One storage jar, a little off round, with a chipped rim if asked:
    (V, F) in its own frame, and its outline [(r, z)]."""
    c = dict(y.params["court"]["pottery"]["storage"], **{k: spec[k] for k in ("height", "radius", "neck") if k in spec})
    H, R, nr, w = c["height"], c["radius"], c["neck"], c["wall"]
    out = props.jar_outline(c, H, R)
    # A finer base than the shared model's, so it rests on its round foot.
    inner = [(nr + w * 0.2, H + 0.002), (nr - w * 0.2, H - 0.004), (nr - w * 0.4, H * 0.85)]
    V, F = props.lathe(inner + out[::-1], y.c["jars"]["segments"])
    a = np.arctan2(V[:, 1], V[:, 0])
    ph = rng.uniform(0, 6)
    V[:, :2] *= (1 + y.c["jars"]["oval"] * np.cos(2 * a + ph))[:, None]
    for deg, wide, deep in spec.get("chips", []):
        d = np.abs(np.arctan2(np.sin(a - math.radians(deg)), np.cos(a - math.radians(deg)))) / math.radians(wide / 2)
        rim = V[:, 2] > H * 0.94
        jag = np.array([rng.uniform(0.75, 1.0) for _ in d])
        V[rim, 2] -= (np.where(d < 1, 1 - d ** 4, 0) * deep * jag)[rim]
    parts = [(V, F)]
    for k in (0, 1):
        parts.append(props._handle(c, R * 0.82, nr * 1.25, H * 0.74, H * 0.9, math.pi * k, 0.012, 0.035))
    return props.merge(*parts), out


def _water_jar(y):
    """One jar leaning on the wall, its round base set in the earth."""
    c, rng = y.c["water_jar"], y.rng("water_jar")
    (V, F), _ = _jar_mesh(y, c, rng)
    w = y.walls[c["wall"]]
    at = np.array(y.marks["water_jar"]["at"])
    s, _ = w.project(at)
    to = np.array(w.point(s)) - at
    to /= np.linalg.norm(to)
    z = y.ground(at) - c["sink"]
    R = _rot_axis([-to[1], to[0], 0.0], math.radians(c["lean"])) @ _rotz(math.radians(c["turn"]))
    for d in np.arange(0.0, c["reach"], 0.004):          # pushed back until it rests on the stones
        p = at + to * d
        if BVHTree.FromPolygons((V @ R.T + [*p, z]).tolist(), [tuple(map(int, f)) for f in F]).overlap(y.stones):
            break
    else:
        raise ValueError("the water jar does not reach its wall")
    y.item("water_jar", [(V, F, None, "terracotta", tuple(c["color"]))], at + to * (d - 0.004), R, z)


def _mill(y):
    c, at, rng = y.c["mill"], np.array(y.marks["mill"]["at"]), y.rng("mill")
    (V, F, uv), (V2, F2, uv2) = props.flat_mat(c["mat"], rng)
    R = _rotz(math.radians(c["mat_turn"]))
    z = max(y.ground(at + R[:2, :2] @ np.array([a, b])) for a in (-0.3, 0, 0.3) for b in (-0.25, 0, 0.25))
    y.item("mill_mat", [(V, F, uv, "rush_mat", tuple(c["mat_color"])), (V2, F2, uv2, "palm_rope", tuple(c["mat_color"]))], at, R, z)
    q = y.params["court"]["quern"]["rotary"]
    z += c["mat"]["thickness"] + 0.004
    turn = _rotz(math.radians(c["peg_deg"]))
    for name, (V, F), mat, rgb in zip(("mill_lower_stone", "mill_upper_stone", "mill_peg"), props.rotary_quern(q, rng),
                                      ("basalt", "basalt", "wood"), (c["stone"], c["stone"], c["wood"])):
        lo, hi = V.min(0), V.max(0)
        off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        p = turn @ off
        y.item(name, [(V, F, None, mat, tuple(rgb))], at + p[:2], turn, z + p[2])


def _brushwood(y):
    """A small stack of thin branches for the oven, against the wall."""
    c, rng = y.c["brushwood"], y.rng("brushwood")
    m = _Mesh()
    m.mat = c.get("mat", "bark")
    a = math.radians(c["dir_deg"])
    u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    n, z, row = c["across"], 0.0, 0
    while n > 0:
        for i in range(n):
            r, L = rng.uniform(*c["radius"]), rng.uniform(*c["length"])
            o = v * (i - (n - 1) / 2) * c["pitch"] + u * rng.uniform(-0.05, 0.05) + [0, 0, z + r]
            t = np.linspace(-0.5, 0.5, 6)
            bend = rng.uniform(-1, 1) * 0.018
            skew = rng.uniform(-0.05, 0.05)
            C = np.array([o + u * L * k + v * (skew * k + bend * math.cos(math.pi * k)) + [0, 0, rng.uniform(0, 0.004)] for k in t])
            tube(m, C, r * np.linspace(1.0, 0.6, 6), 6, _shade(c["color"], 0.3, rng))
            if rng.random() < 0.5:                       # a side twig
                k = rng.randrange(2, 5)
                d = u * rng.uniform(0.5, 1) + v * rng.uniform(-0.5, 0.5) + [0, 0, rng.uniform(0.05, 0.35)]
                tube(m, [C[k], C[k] + d * 0.05, C[k] + d * rng.uniform(0.09, 0.14)], [r * 0.55, r * 0.4, r * 0.25], 5, _shade(c["color"], 0.3, rng))
        z += c["pitch"] * 0.8
        n -= c["fewer"] if row % 2 else 1
        row += 1
    y.item("brushwood", [(np.array(m.v), m.f, None, "bark", np.array(m.c)[:, :3])], np.array(c["at"], float))


def _animals(y):
    """The goat's stake, rope and feed; the lamb pen's hurdles and straw."""
    c, rng = y.c["goat"], y.rng("goat")
    at = np.array(y.marks["goat"]["at"]) + c["stake_off"]
    z = y.ground(at)
    m = _Mesh()
    m.mat = "wood"
    top = np.array([*(at + [0.02, -0.015]), z + c["stake_height"]])
    tube(m, [[*at, z - 0.12], [*at, z], top - [0, 0, 0.03], top], [0.012, 0.024, 0.022, 0.017], 8, tuple(c["wood"]))
    m.to_object("goat_stake", y.col)
    # The rope: twice round the stake, down, and in loose coils on the ground.
    r, P = c["rope_radius"], []
    for a in np.linspace(0, 4 * math.pi, 26):
        P.append([at[0] + 0.012 + (0.023 + r) * math.cos(a), at[1] - 0.009 + (0.023 + r) * math.sin(a), z + 0.13 - 0.012 * a / math.pi])
    end = np.array(c["coil_at"]) + at
    for k in np.linspace(0.12, 1, 10):
        p = np.array(P[25][:2]) + (end + [c["coil"], 0] - np.array(P[25][:2])) * k
        P.append([*p, max(y.ground(p) + r + 0.004, z + 0.085 * (1 - k) ** 2)])
    for a in np.linspace(0.3, 2 * math.pi * c["turns"], int(16 * c["turns"])):
        p = end + (c["coil"] + 0.022 * math.sin(a * 1.7)) * np.array([math.cos(a), math.sin(a) * 0.85])
        P.append([*p, y.ground(p) + r + 0.004 + 0.8 * r * a / math.pi])
    V, F, uv = props.rope(np.array(P), r, 6)
    y.item("goat_rope", [(V, F, uv, "palm_rope", tuple(c["rope_color"]))], ((V.min(0) + V.max(0)) / 2)[:2], z=V[:, 2].min())
    p = np.array(y.marks["goat"]["at"]) + c["feed_off"]
    V, F = _mound(c["feed_radius"], c["feed_height"], rng)
    m = _Mesh()
    s = y.c["pen"]["straw"]
    spots = []
    for _ in range(c["feed_stalks"]):
        rr, a = c["feed_radius"] * 1.1 * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
        h = c["feed_height"] * max(0.0, 1 - (rr / c["feed_radius"]) ** 1.7)
        spots.append(((rr * math.cos(a), rr * math.sin(a)), h + rng.uniform(0.004, 0.014)))
    _stalks(m, y, spots, dict(s, color=c["feed_color"]), rng)
    y.item("goat_feed", [(V, F, None, "twine", tuple(x * 0.75 for x in c["feed_color"])), (np.array(m.v), m.f, None, "twine", np.array(m.c)[:, :3])], p)

    q = y.c["pen"]
    for i, h in enumerate(q["hurdles"]):
        m = _Mesh()
        m.mat = "wood"
        rng = y.rng(f"hurdle{i}")
        mid = (np.array(h["a"]) + h["b"]) / 2
        z = y.ground(mid)
        g = dict(q["gate"], a=h["a"], b=h["b"], z=z, stakes=h["stakes"], height=q["height"] * rng.uniform(0.93, 1.05))
        courtyard._gate(m, g, rng)
        m.v = [tuple(np.array(v) - [*mid, z]) for v in m.v]
        o = m.to_object(f"pen_hurdle_{i + 1}", y.col)
        o.location = (*mid, z)
    m = _Mesh()
    rng = y.rng("cords")
    H_ = [(np.array(h["a"], float), np.array(h["b"], float)) for h in q["hurdles"]]
    for (a0, b0), (a1, b1) in zip(H_, H_[1:]):             # hurdles lashed end stake to end stake
        p = b0 - (b0 - a0) / np.linalg.norm(b0 - a0) * 0.04
        r = a1 + (b1 - a1) / np.linalg.norm(b1 - a1) * 0.04
        z, d = y.ground((p + r) / 2), r - p
        ang, rr = math.atan2(d[1], d[0]), q["lash"]
        loop = [p + rr * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(ang + math.pi / 2, ang + 1.5 * math.pi, 9)] + \
               [r + rr * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(ang - math.pi / 2, ang + math.pi / 2, 9)]
        for h in q["lash_at"]:                             # between two rods, pulled tight round both
            C = [(*loop[i % 18], z + h + 0.0095 * i / 18) for i in range(18 * 3 + 1)]
            m.mat = "twine"
            tube(m, C, 0.0045, 5, _shade(q["cord"], 0.1, rng))
    m.to_object("pen_lashings", y.col)
    P = _ccw(y.marks["pen"]["points"])
    m, rng, s, spots = _Mesh(), y.rng("straw"), q["straw"], []
    while len(spots) < s["count"]:
        p = np.array([rng.uniform(P[:, k].min(), P[:, k].max()) for k in (0, 1)])
        if _inside(P, p[None])[0] and courtyard._wall_clear(y.segs, p[None])[0] > s["length"][1] / 2 + 0.05 and _dist(P, p[None])[0] > 0.06:
            spots.append((p, y.ground(p) + rng.uniform(0.006, s["lift"])))
    _stalks(m, y, spots, s, rng)
    m.to_object("pen_straw", y.col)


def _curve(P, n):
    """n points along a smooth curve through the given ones."""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for t in np.linspace(0, len(P) - 1, n):
        i = min(int(t), len(P) - 2)
        a, b, c, d = Q[i:i + 4]
        u = t - i
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def _grown_tree(y):
    """The fig tree with wood that runs on: each limb starts as a strand of
    the trunk, each branch inside its limb, so nothing is joined end to end.
    Its leaves sit on the twigs. Kept inside its circle, as _tree."""
    c, at, rng = y.c["tree"], np.array(y.marks["fig_trunk"]["at"], float), y.rng("grown")
    g, m = c["grown"], _Mesh()
    H, R, bark = c["fork_height"], c["trunk_radius"], tuple(c["bark"])
    turn, bend = rng.uniform(0, 2 * math.pi), c["bend"]

    def keep(P):
        """Pulled in under the circle the tree may fill, by height."""
        d = P[:, :2] - at
        r = np.linalg.norm(d, axis=1)
        lim = c["reach_low"] + (c["reach"] - c["reach_low"]) * _smooth((P[:, 2] - c["head"]) / 0.3)
        k = np.where(P[:, 2] > H, lim * np.tanh(r / lim) / np.maximum(r, 1e-6), 1.0)
        return np.column_stack([at + d * k[:, None], P[:, 2]])

    def wood(P, r0, r1, sides, power=1.0):
        t = np.linspace(0, 1, len(P))
        q, s = rng.uniform(0, 6), rng.uniform(5, 9)
        m.mat = "bark"
        tube(m, P, (r0 + (r1 - r0) * t ** power) * (1 + 0.05 * np.sin(s * 3 * t + q)), sides, _shade(bark, 0.06, rng))

    lean = lambda z: at + bend * math.sin(math.pi * min(max(z / H, 0), 1)) * np.array([math.cos(turn), math.sin(turn)])
    core = [(*lean(z), z) for z in np.linspace(-0.1, H * 1.02, 12)]
    foot = 1 + c["flare"] * np.exp(-np.maximum(np.linspace(-0.1, H * 1.02, 12), 0) / 0.09)
    m.mat = "bark"
    tube(m, core, R * 0.9 * foot * np.linspace(1, 0.72, 12), 14, bark)
    twigs = []

    def branch(P, i, length, r0, depth, a):
        """One that leaves the path P at its point i, first along it."""
        T = P[min(i + 1, len(P) - 1)] - P[i - 1]
        T /= np.linalg.norm(T)
        out = np.array([math.cos(a), math.sin(a), 0.0])
        up = np.array([0, 0, 1.0])
        p0 = P[i] - T * 0.05
        L = length * rng.uniform(0.85, 1.15)
        way = [p0, p0 + T * L * 0.28 + out * L * 0.05, p0 + T * L * 0.45 + out * L * 0.36 + up * L * 0.14, p0 + T * L * 0.5 + out * L * 0.74 + up * L * rng.uniform(0.15, 0.5)]
        Q = keep(_curve(way, 11))
        wood(Q, r0, r0 * g["taper"], 9 if depth else 6)
        if not depth:
            twigs.append(Q)
            return
        for k in range(rng.randint(*g["twigs"])):
            branch(Q, rng.randint(5, 10), g["twig"], r0 * g["taper"] * 0.95, depth - 1, a + rng.uniform(-1.5, 1.5) + (k % 2) * 0.8)

    for k in range(c["limbs"]):
        a = turn + 2 * math.pi * (k + rng.uniform(-0.18, 0.18)) / c["limbs"]
        u, zf = np.array([math.cos(a), math.sin(a)]), H * rng.uniform(0.86, 1.0)
        zs = [-0.1, H * 0.35, zf * 0.8, zf]
        P = [(*(lean(z) + u * R * f), z) for z, f in zip(zs, (0.5, 0.36, 0.34, 0.5))]
        P += [(*(lean(zf) + u * d), zf + h) for d, h in np.array(g["limb"]) * rng.uniform(0.86, 1.08)]
        Q = keep(_curve(P, 26))
        t = np.linspace(0, 1, 26)
        m.mat = "bark"
        tube(m, Q, R * (0.74 + 0.5 * c["flare"] * np.exp(-t / 0.06)) * (1 - 0.62 * _smooth((t - 0.35) / 0.65)) * (1 + 0.05 * np.sin(17 * t + k)), 12, _shade(bark, 0.06, rng))
        twigs.append(Q[-6:])
        for b in range(rng.randint(*g["branches"])):
            branch(Q, rng.randint(17, 24), g["branch"], R * 0.33, 1, a + (b - 1) * 1.25 + rng.uniform(-0.4, 0.4))
    # Leaves: broad, three- to five-lobed, folded a little along the middle.
    outline = [(-0.16, 0.1), (-0.5, 0.2), (-0.36, 0.42), (-0.56, 0.68), (-0.22, 0.66), (0.0, 1.0), (0.22, 0.66), (0.56, 0.68), (0.36, 0.42), (0.5, 0.2), (0.16, 0.1)]
    m.mat = "leaf"
    for i in range(g["leaves"]):
        Q = twigs[i % len(twigs)]
        t = 1 - 0.75 * rng.random() ** 1.6
        q = t * (len(Q) - 1)
        p = Q[int(q)] + (Q[min(int(q) + 1, len(Q) - 1)] - Q[int(q)]) * (q % 1)
        a, s = rng.uniform(0, 2 * math.pi), rng.uniform(*c["leaf_size"])
        side = np.array([math.cos(a), math.sin(a), 0])
        way = side + [0, 0, rng.uniform(-0.55, 0.45)]
        way /= np.linalg.norm(way)
        across = np.array([-side[1], side[0], rng.uniform(-0.35, 0.35)])
        across /= np.linalg.norm(across)
        nrm = np.cross(way, across)
        nrm *= 1 if nrm[2] > 0 else -1
        stem = p + way * rng.uniform(0.02, 0.05)
        pts = [stem + way * s * 0.32] + [stem + way * s * v + across * s * h * 0.9 + nrm * s * (0.18 * abs(h) - 0.22 * v * v) for h, v in outline]
        V = np.array(pts)
        V[:, 2] += max(0.0, c["crown_bottom"] - V[:, 2].min())
        col = _shade(tuple(c["leaf"]), c["leaf_variation"], rng)
        ids = [m.vert(v, col) for v in keep(V)]
        for j in range(1, len(ids) - 1):
            m.face((ids[0], ids[j], ids[j + 1]))
        m.face((ids[0], ids[-1], ids[1]))
    m.to_object("fig_tree", y.col)


def _tree(y):
    if "grown" in y.c["tree"]:
        return _grown_tree(y)
    m = _Mesh()
    at = y.marks["fig_trunk"]["at"]
    courtyard._tree(m, dict(y.c["tree"], at=at), y.rng("tree"))
    # Kept inside its circle: spreading only above head height, the trunk a
    # little bent and thicker at the foot.
    c, rng = y.c["tree"], y.rng("trunk")
    turn, H = rng.uniform(0, 2 * math.pi), c["fork_height"]
    V = np.array(m.v)
    d = V[:, :2] - at
    r = np.linalg.norm(d, axis=1)
    lim = c["reach_low"] + (c["reach"] - c["reach_low"]) * _smooth((V[:, 2] - c["head"]) / 0.3)
    k = np.where(V[:, 2] > H, lim * np.tanh(r / lim) / np.maximum(r, 1e-6), 1 + c["flare"] * np.exp(-np.maximum(V[:, 2], 0) / 0.09))
    bend = c["bend"] * np.sin(math.pi * np.clip(V[:, 2] / H, 0, 1))
    V[:, :2] = at + d * k[:, None] + bend[:, None] * [math.cos(turn), math.sin(turn)]
    m.v = [tuple(p) for p in V]
    m.to_object("fig_tree", y.col)


def _fish_parts(y, rng):
    c = y.params["court"]["rack"]["fish"]
    V, F = props.fish(c, rng)
    return [(V, F, None, "fish", tuple(c["color"]))], V


def _rack(y):
    """The home-made rack; its net, with a patch, and each fish on their own."""
    c, mk, rng = y.c["rack"], y.marks["rack"], y.rng("rack")
    base = dict(y.params["court"]["rack"], **{k: v for k, v in c.items() if k not in ("net", "patch")})
    base["net"] = dict(y.params["court"]["rack"]["net"], **c["net"])
    z = y.ground(mk["at"])
    base.update(at=mk["at"], dir_deg=mk["rot"], z=z)
    frame, net, inst = _Mesh(), _Mesh(), []
    frame.mat = "wood"
    courtyard._rack(frame, base, rng, inst, net)
    # The patch: newer, closer meshes knotted over a tear, just outside the net.
    p = c["patch"]
    a = math.radians(mk["rot"])
    u, v, Z = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])
    o = np.array([*mk["at"], z])
    N = np.array(net.v)
    t = BVHTree.FromPolygons(N.tolist(), net.f)

    (s0, s1), (h0, h1) = p["along"], p["up"]
    # An even surface through that side of the net, found by feeling for it.
    form = lambda s, h: np.array([1, s, h, s * s, h * h, s * h])
    side = v * p["side"]
    felt = [(s, h, t.ray_cast(Vector(o + u * s + Z * h + side * 0.7), Vector(-side))[3])
            for s in np.linspace(s0 - 0.05, s1 + 0.05, 60) for h in np.linspace(h0 - 0.05, h1 + 0.05, 60)]
    felt = [(s, h, 0.7 - q) for s, h, q in felt if q and q < 0.7]
    A, D = np.array([form(s, h) for s, h, _ in felt]), np.array([q for *_, q in felt])
    near = D > np.median(D) - 0.05                       # not the far side, seen through the meshes
    fit = np.linalg.lstsq(A[near], D[near], rcond=None)[0]
    on_net = lambda s, h: o + u * s + Z * h + side * (form(s, h) @ fit + 0.005)
    ns, nh = int((s1 - s0) / p["mesh"]), int((h1 - h0) / p["mesh"])
    G = np.array([[on_net(s0 + (s1 - s0) * i / ns, h0 + (h1 - h0) * j / nh) for j in range(nh + 1)] for i in range(ns + 1)])
    net.mat = "twine"
    for line in [*G, *G.transpose(1, 0, 2)]:
        tube(net, line, p["twine"], 4, tuple(p["color"]))
    frame.to_object("drying_rack", y.col)
    mats = {}
    for f, k in zip(net.f, net.fm):
        mats.setdefault(k, []).append(f)
    V = np.array(net.v)
    lo, hi = V.min(0), V.max(0)
    foot = np.array([*((lo + hi) / 2)[:2], lo[2]])
    net.v = [tuple(q) for q in V - foot]
    n = net.to_object("rack_net", y.col)
    n.location = foot
    n["movable"] = True
    parts, V = _fish_parts(y, y.rng("fish"))
    off = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, V[:, 2].min()])
    mesh = None
    for i, (_, M, b) in enumerate(inst):
        q = np.asarray(b) + M @ off
        f = y.item(f"rack_fish_{i + 1}", parts, q, M, q[2], mesh)
        mesh = f.data
    return mesh


def _wash(y):
    """A dished slab beside the water jar, falling to a pebble soak-away,
    with a clay basin and a stone cup on it."""
    c, rng = y.c["wash"], y.rng("wash")
    at, (L, W) = np.array(c["at"], float), c["size"]
    d = np.array(c["drain"]) - at
    d /= np.linalg.norm(d)
    turn = _rotz(math.radians(c["turn"]))
    wob = _wave(rng, n=3, lo=0.2, hi=0.6)
    M, V, F = 40, [], []
    top = lambda p: y.ground(at) + c["top"] - c["fall"] * float((p - at) @ d)

    def ring(k, dz):
        for i in range(M):
            a = 2 * math.pi * i / M
            e = np.array([math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)) * L / 2, math.copysign(abs(math.sin(a)) ** 0.55, math.sin(a)) * W / 2])
            p = at + turn[:2, :2] @ (e * k * (1 + 0.05 * wob(e)))
            V.append((*p, top(p) + dz(p) if callable(dz) else top(p) + dz))
    for k, dz in ((0.93, -c["top"] - 0.05), (1.0, -0.05), (0.99, -0.012), (0.95, 0.0), (0.86, -0.003), (0.72, -c["dish"] * 0.6), (0.45, -c["dish"]), (0.2, -c["dish"])):
        ring(k, dz)
    n = len(V) // M
    F = [(i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j) for i in range(n - 1) for j in range(M)]
    F += [tuple(range((n - 1) * M, n * M)), tuple(range(M))[::-1]]
    m = _Mesh()
    m.mat = "basalt_worn"
    for v in V:
        m.vert(v, _shade(c["stone"], 0.12, rng))
    for f in F:
        m.face(f, smooth=True)
    slab = m.to_object("wash_slab", y.col)
    t = tree_of([slab])
    tilt = _rot_axis([-d[1], d[0], 0.0], math.atan(c["fall"]))
    for name, (VV, FF), mat, q in (("wash_basin", props.bowl(c["basin"], rng), "terracotta", c["basin"]),
                                   ("wash_cup", props.stone_mug(y.params["props"]["stone_mug"], rng), "chalkstone", c["cup"])):
        p = at + turn[:2, :2] @ np.array(q["off"])
        R = tilt @ _rotz(math.radians(q.get("turn", 0)))
        W_ = VV @ R.T
        low = W_[VV[:, 2] < VV[:, 2].min() + 0.002]
        mid = np.array([(VV[:, 0].min() + VV[:, 0].max()) / 2, (VV[:, 1].min() + VV[:, 1].max()) / 2, VV[:, 2].min()])
        o = np.array([*p, 1.0]) - R @ mid
        z = min((o + v)[2] - t.ray_cast(Vector((*(o + v)[:2], 1.0)), DOWN)[0].z for v in low)
        y.item(name, [(VV, FF, None, mat, tuple(q["color"]))], p, R, 1.0 - z - 0.0005)


# ------------------------------------------------------------ the shed

def _basin(y, k):
    """A small plastered basin built against the wall: rounded, chipped at
    the rim so the stone and mud show, with a crust of salt."""
    c, mk = y.c["basins"], y.marks[f"basin_{k + 1}"]
    q, rng = c["each"][k], y.rng(f"basin{k}")
    at, rot, (L, W), H = np.array(mk["at"]), _rotz(math.radians(mk["rot"])), mk["size"], mk["h"]
    w = y.walls[mk["wall"]]
    s, _ = w.project(at)
    wall = rot[:2, :2].T @ (np.array(w.point(s)) - at)
    side = math.copysign(1, wall[1])                       # which way (local y) the wall is
    M, t, z0 = c["points"], c["wall"], y.ground(at)
    lump = _wave(rng, n=4, lo=0.12, hi=0.5)
    m = _Mesh()
    white, core = np.array(c["plaster"]), np.array(c["core"])
    inner = lambda a: (L / 2 - t, W / 2 - t)
    #        shrink, height, chips, crust
    rows = [(-0.02, -0.03, 0, 0), (-0.012, H * 0.35, 0, 0), (-0.004, H * 0.7, 0.2, 0), (0.0, H - 0.05, 0.6, 0.1), (0.006, H - 0.018, 1, 0.4),
            (0.022, H, 1, 0.8), (t * 0.5, H + 0.004, 0.9, 1), (t - 0.016, H, 0.8, 1), (t, H - 0.02, 0.6, 0.9), (t + 0.006, H - 0.07, 0.2, 0.7),
            (t + 0.014, H * 0.55, 0, 0.35), (t + 0.022, H * 0.32, 0, 0.5), (t + 0.05, c["floor"] + 0.01, 0, 0.7), (t + 0.1, c["floor"], 0, 0.7)]
    V, C = [], []
    for sh, z, chip, crust in rows:
        for i in range(M):
            a = 2 * math.pi * i / M
            e = [math.copysign(abs(math.cos(a)) ** c["square"], math.cos(a)), math.copysign(abs(math.sin(a)) ** c["square"], math.sin(a))]
            p = np.array([e[0] * (L / 2 - sh), e[1] * (W / 2 - sh)])
            n_ = p / np.linalg.norm(p)
            f = c["lump"] * lump((p[0] + z, p[1] - z))
            cut = 0.0
            for deg, wide, deep in q["chips"]:
                g = math.radians(deg)
                x = abs(math.atan2(math.sin(a - g), math.cos(a - g))) / math.radians(wide / 2)
                cut = max(cut, (1 - x ** 3) * deep * rng.uniform(0.8, 1.0) if x < 1 else 0.0)
            cut *= chip
            p = p + n_ * f
            if p[1] * side > W * 0.3 and sh < 0.02 and z < H - 0.01:     # the back is built into the wall
                p[1] += side * (mk.get("gap", 0) + c["into_wall"])
            zz = z - cut + 0.4 * f * (z > 0)
            rgb = core if cut > 0.006 else white
            sc = crust * float(_smooth(0.5 + 1.6 * lump((p[0] * 2 + 3, p[1] * 2 + z))))
            rgb = rgb * (1 - 0.35 * (z < H * 0.4 and sh < 0.01)) * (1 - sc) + np.array(c["salt"]) * sc
            V.append((*(at + rot[:2, :2] @ p), z0 + zz))
            C.append(rgb)
    n = len(rows)
    m.mat = "plaster"
    for v, r in zip(V, C):
        m.vert(v, tuple(np.clip(np.array(r) * rng.uniform(0.96, 1.04), 0, 1)))
    for i in range(n - 1):
        for j in range(M):
            m.face((i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j), smooth=True)
    m.face(tuple(range((n - 1) * M, n * M)))
    m.face(tuple(range(M))[::-1])
    # Crusted lumps of salt along the rim and the inside.
    t_ = BVHTree.FromPolygons(m.v, m.f)
    m.mat = "salt"
    for _ in range(c["lumps"]):
        a, sh = rng.uniform(0, 2 * math.pi), rng.choice((t * 0.6, t * 0.9, t * 0.35, t + 0.1))
        e = np.array([math.copysign(abs(math.cos(a)) ** c["square"], math.cos(a)) * (L / 2 - sh), math.copysign(abs(math.sin(a)) ** c["square"], math.sin(a)) * (W / 2 - sh)])
        p = at + rot[:2, :2] @ e
        hit = t_.ray_cast(Vector((*p, z0 + 1)), DOWN)[0]
        r = rng.uniform(*c["lump_size"])
        o = np.array([*p, hit.z + r * 0.1])
        g = np.array([math.cos(a * 7), math.sin(a * 7), 0]) * r
        tube(m, [o - g, o + [0, 0, r * 0.25], o + g], [r * 0.45, r * 0.8, r * 0.4], 6, _shade(c["salt"], 0.05, rng))
    if q.get("salt_bed"):
        # A damp bed of salt left in the bottom.
        VV, FF = _mound(min(L, W) / 2 - t - 0.012, q["salt_bed"], rng, seg=28, rings=8, oval=1.0)
        k0 = len(m.v)
        for v in VV:
            m.vert((*(at + rot[:2, :2] @ v[:2]), z0 + c["floor"] + v[2] * 0.5 + q["salt_bed"] * 0.35), _shade(c["salt"], 0.05, rng))
        for f in FF:
            m.face([k0 + i for i in f], smooth=True)
    m.to_object(f"basin_{k + 1}", y.col)


def _ledge(y):
    """The six jars standing on the ledge, and the old sacking stuffed
    between their round bases, hanging over the ledge's front, and folded
    over its free end, where it hangs almost to the floor as a flap."""
    c, led = y.c["jars"], y.walls["jar_ledge"]
    A, u, n = np.array(led.a), np.array(led.u), np.array(led.n)
    top = {}

    def height(p):
        key = (round(p[0], 3), round(p[1], 3))
        if key not in top:
            h = y.stones.ray_cast(Vector((*p, led.height + 0.3)), DOWN)[0]
            top[key] = h.z if h is not None and h.z > led.height - 0.25 else led.height - 0.06
        return top[key]
    jars = []
    for i, spec in enumerate(c["each"]):
        rng = y.rng(f"jar{i}")
        mk = y.marks[f"jar_{i + 1}"]
        (V, F), out = _jar_mesh(y, spec, rng)
        R = _rot_axis([math.cos(spec["lean"][1]), math.sin(spec["lean"][1]), 0], math.radians(spec["lean"][0])) @ _rotz(math.radians(spec["turn"]))
        W = V @ R.T
        low = W[W[:, 2] < 0.04]
        z = max(height(np.array(mk["at"]) + v[:2]) - v[2] for v in low) - c["bite"]
        y.item(f"jar_{i + 1}", [(V, F, None, "terracotta", _shade(c["color"], c["variation"], rng))], mk["at"], R, z)
        jars.append((np.array(mk["at"]), z, np.array(out), R))

    q, rng = c["sacking"], y.rng("sacking")
    P = np.array([j[0] for j in jars])
    off_c = np.mean([(p - A) @ n for p in P])
    s_of = np.array([(p - A) @ u for p in P])
    front = led.thickness / 2
    face = {}

    def wall_front(s, z):
        """How far the ledge's stones stand out near there."""
        k = (round(s / 0.03), round(z / 0.04))
        if k not in face:
            p = A + u * (k[0] * 0.03) + n * (front + 0.4)
            h = y.stones.ray_cast(Vector((*p, k[1] * 0.04)), Vector((*-n, 0)), 0.7)
            face[k] = front + 0.4 - h[3] if h[0] is not None else front - 0.05
        return face[k]
    H = [rng.uniform(*q["stuffed"]) for _ in range(len(jars) + 1)]
    wr, fold, hem = _wave(rng, n=4, lo=0.05, hi=0.2), _wave(rng, n=3, lo=0.12, hi=0.4), _wave(rng, n=4, lo=0.06, hi=0.5)
    ends = {}

    def wall_end(t, z):
        """How far the ledge's stones reach at its free end, near there."""
        k = (round(t / 0.03), round(z / 0.04))
        if k not in ends:
            p = A + u * (led.length + 0.4) + n * (k[0] * 0.03)
            hit = y.stones.ray_cast(Vector((*p, k[1] * 0.04)), Vector((*-u, 0)), 0.7)
            ends[k] = led.length + 0.4 - hit[3] if hit[0] is not None else 0.0
        return ends[k]
    # The bend lies a little inside the last stones' reach, on something solid,
    # but past the low-poly ledge's own corner.
    s1 = max(max(wall_end(t, led.height - 0.08) for t in np.arange(-0.15, 0.16, 0.03)) - q["bend"], led.length + 0.005)
    S = np.linspace(q["from"], s1, int(round((s1 - q["from"]) / q["step"])) + 1)
    T = np.arange(q["back"], front + 0.012, q["step"])
    D = np.linspace(0.0, 1.0, q["hang_rows"])
    V, C = [], []
    for s in S:
        gap = int(np.searchsorted(s_of, s))
        for t in T:
            p = A + u * s + n * t
            base = max(height(p + u * a + n * b) for a in (-0.02, 0, 0.02) for b in (-0.02, 0, 0.02) if abs(t + b) < front) if abs(t) < front - 0.01 else led.height
            w = 1 - float(_smooth((abs(t - off_c) - 0.05) / 0.11))
            end = float(_smooth((s - S[0]) / 0.08)) * float(_smooth((S[-1] - s) / 0.08))
            z = base + q["thick"] + (H[gap] * end + 0.018 * wr((s, t))) * w + 0.004 * wr((t, s))
            for at, zj, out, _ in jars:                     # never into a jar: it follows the swelling base
                d = np.linalg.norm(p - at) / (1 + y.c["jars"]["oval"]) - q["clear"]
                k = int(np.argmax(out[:, 0]))
                if d < out[k, 0]:
                    lim = zj + np.interp(d, out[: k + 1, 0], out[: k + 1, 1]) - q["clear"]
                    z = min(z, lim)
            # Rumpled along the front edge, and never lower than the ledge's plain
            # top: the low-poly walls are a box of that height.
            z += q["rumple"] * (1 + hem((s * 0.7, 2.0))) * float(_smooth((t - front + 0.06) / 0.07))
            V.append((*p, max(z, led.height + 0.005)))
        z_top = V[-1][2]
        drop = q["hang"] * (1 + 0.45 * hem((s, 0.3)))
        drop += (q["flap"] - drop) * float(_smooth((s - S[-1] + 0.1) / 0.25))
        for f in D[1:]:
            z = z_top - drop * f
            o = max(wall_front(s + a, z + b) for a in (-0.03, 0, 0.03) for b in (-0.04, 0, 0.04))
            o = max(o, T[-1]) + q["thick"] + q["fold"] * (1 + fold((s, z * 0.3))) * f
            V.append((*(A + u * s + n * o), z))
    k = len(T) + len(D) - 1
    # Evened out along and down, so it hangs as cloth and not as the stones' cast.
    G = np.array(V).reshape(len(S), k, 3)
    h = len(T) - 1
    for _ in range(3):
        off = (G[:, h:, :2] - A) @ n
        sm = off.copy()
        sm[1:-1] = np.maximum(off[1:-1], (off[:-2] + off[2:]) / 2)
        sm[:, 1:-1] = np.maximum(sm[:, 1:-1], (sm[:, :-2] + sm[:, 2:]) / 2)
        G[:, h:, :2] += (sm - off)[..., None] * n
    off = (G[:, h + 1:, :2] - A) @ n                         # and the sharpest creases eased
    sm = off.copy()
    sm[1:-1] = off[:-2] * 0.25 + off[1:-1] * 0.5 + off[2:] * 0.25
    G[:, h + 1:, :2] += (sm - off)[..., None] * n
    # Round the corner and down the end: the same rows go on, first fanning out
    # from the corner of the top, then hanging from its end edge.
    cols = []
    rows, corner = len(D), G[-1, h]
    fan, back = np.linspace(0, math.pi / 2, q["fan"] + 2)[1:-1], T[::-1]
    pleat = _wave(rng, n=3, lo=0.1, hi=0.3)
    for i, ph in enumerate([*fan, *[math.pi / 2] * len(back)]):
        t = back[max(0, i - len(fan))]
        top_v = corner if i < len(fan) else G[-1, len(T) - 1 - (i - len(fan))]
        along = 0.12 * min(1.0, (i + 1) / (len(fan) + 1)) + (T[-1] - t)
        drop = corner[2] - G[-1, -1, 2]
        drop += (q["flap"] - drop) * float(_smooth((along + 0.1) / 0.25) - _smooth(0.4)) / (1 - float(_smooth(0.4)))
        drop *= 1 + 0.05 * hem((along * 0.5, 0.9)) * min(1, along / 0.12)
        col = [top_v]
        for f in D[1:]:
            z = top_v[2] - drop * f
            o = max(wall_end(t + a_, max(z + b_, 0.05)) for a_ in (-0.03, 0, 0.03) for b_ in (-0.04, 0, 0.04))
            o = max(o, S[-1] + 0.01) + q["thick"]
            fr = np.interp(z, G[-1, h:, 2][::-1], ((G[-1, h:, :2] - A) @ n)[::-1])
            col.append((*(A + u * (S[-1] + math.sin(ph) * (o - S[-1])) + n * (t + math.cos(ph) * (fr - t))), z))
        cols.append(col)
    F_ = np.array(cols)
    for _ in range(3):                                       # evened out like the front
        off = (F_[len(fan):, 1:, :2] - A) @ u
        sm = off.copy()
        sm[1:-1] = np.maximum(off[1:-1], (off[:-2] + off[2:]) / 2)
        sm[:, 1:-1] = np.maximum(sm[:, 1:-1], (sm[:, :-2] + sm[:, 2:]) / 2)
        F_[len(fan):, 1:, :2] += (sm - off)[..., None] * u
    for i in range(len(F_)):                                 # then the folds, deeper towards the hem
        ph = fan[i] if i < len(fan) else math.pi / 2
        along = 0.12 * min(1.0, (i + 1) / (len(fan) + 1)) + max(0, i - len(fan)) * q["step"]
        for j in range(1, rows):
            out = q["pleat"] * (1 + 1.4 * pleat((along, F_[i, j, 2] * 0.15))) * D[j] ** 0.7 * math.sin(ph)
            F_[i, j, :2] += max(out, 0.0) * (u * math.sin(ph) + n * math.cos(ph))
    m = _Mesh()
    m.mat = "sackcloth"
    # UVs in metres of cloth, along and across, so the weave keeps its scale.
    run = lambda P: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    uv = []
    for i, s in enumerate(S):
        d = run(G[i])
        d = d - d[h]                                         # measured from the bend, so the threads line up
        for j in range(k):
            dirt = 1 - 0.3 * max(0, j - h) / (k - h)
            m.vert(G[i, j], tuple(x * dirt for x in _shade(q["color"], 0.07, rng)))
            uv.append((s, d[j]))
    for i in range(len(S) - 1):
        for j in range(k - 1):
            m.face((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1), smooth=True)
    first = (len(S) - 1) * k                                 # the last column of the front, whose rows go on
    ids = [[first + h + j for j in range(rows)]]
    fuv = {}
    wide = run(F_[:, rows // 2])
    for i, col in enumerate(F_):
        d = run(col)
        row = [first + h if i < len(fan) else first + len(T) - 1 - (i - len(fan))]
        for j in range(1, rows):
            row.append(m.vert(col[j], tuple(x * (1 - 0.3 * j / rows) for x in _shade(q["color"], 0.07, rng))))
        for j in range(rows):
            fuv[i, j] = (S[-1] + 0.02 + wide[i], uv[first + h][1] + d[j])
        ids.append(row)
    face_uv = [[uv[v] for v in f] for f in m.f]
    for i in range(len(F_)):
        for j in range(rows - 1):
            at = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            f = [ids[a_][b_] for a_, b_ in at]
            w = [fuv[a_ - 1, b_] if a_ else uv[f[c_]] for c_, (a_, b_) in enumerate(at)]
            if len(set(f)) < 4:
                w = [w[c_] for c_ in range(4) if f[c_] not in f[:c_]]
                f = [v for c_, v in enumerate(f) if v not in f[:c_]]
            m.face(f, smooth=True)
            face_uv.append(w)
    V = np.array(m.v)
    y.item("jar_sacking", [(V, m.f, [np.array(w) for w in face_uv], "sackcloth", np.array(m.c)[:, :3])], ((V.min(0) + V.max(0)) / 2)[:2], z=V[:, 2].min())


def _baskets(y, fish_mesh):
    c = y.c["baskets"]
    for b in c["each"]:
        rng = y.rng(b["id"])
        q = dict(y.params["props"]["basket"], **b.get("size", {}))
        (V, F, uv), (V2, F2, uv2) = props.basket(q, rng)
        parts = [(V, F, uv, "palm_plait", tuple(c["color"])), (V2, F2, uv2, "palm_rope", tuple(c["color"]))]
        R, H = q["radius"] - q["wall"], q["height"]
        rb = q["base"] - q["wall"]
        zf = H * b["full"]
        rf = rb + (R - rb) * b["full"] - 0.004
        VV, FF = _mound(rf, b["heap"], rng, seg=26, rings=8)
        VV[:, 2] += zf
        edge = np.linalg.norm(VV[:, :2], axis=1) > rf * 0.99
        VV[edge, :2] *= (rf / np.linalg.norm(VV[edge, :2], axis=1))[:, None]
        parts.append((VV, FF, None, b["mat"], np.array([_shade(b["color"], 0.06, rng) for _ in VV])))
        y.item(b["id"], parts, np.array(b["at"], float), _rotz(math.radians(b["turn"])))
        if b.get("fish"):
            # Split fish laid over the heap, each on its own.
            z0 = y.ground(b["at"])
            parts, V = _fish_parts(y, y.rng("fish"))
            for i in range(b["fish"]):
                a = 2 * math.pi * i / b["fish"] + rng.uniform(-0.4, 0.4)
                Rm = _rotz(a) @ np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]]) * rng.uniform(0.72, 0.86)
                W = (V - [0, 0, V[:, 2].mean()]) @ Rm.T
                p = np.array(b["at"]) + 0.045 * np.array([math.cos(a + 1.5), math.sin(a + 1.5)])
                off = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, V[:, 2].min()])
                d = Rm @ (off - [0, 0, V[:, 2].mean()])
                z = z0 + zf + b["heap"] + 0.012 + 0.011 * i - W[:, 2].min() * 0.6
                y.item(f"basket_fish_{i + 1}", parts, p + d[:2], Rm, z + d[2], fish_mesh)


def build(params, segs, collection, seed):
    y = _Yard(params, segs, collection, seed)
    cobbles = _ground(y)
    _oven(y)
    _mill(y)
    _water_jar(y)
    _wash(y)
    _brushwood(y)
    _animals(y)
    _tree(y)
    fish = _rack(y)
    for k in (0, 1):
        _basin(y, k)
    _ledge(y)
    _baskets(y, fish)
    return {"cobbles": cobbles, "yard": y}
