"""What the ordinary village houses have and the two big houses do not:
ladders to the roof, a post under a sagging roof, and an outhouse whose roof
has fallen in. Positions and sizes come from the preset (ladders, roof_post,
fallen_roof); the walls and roofs they touch are measured, so everything
rests on what is really there."""

import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import roofs
from .roofs import _Mesh, _shade, tube
from .shade import _loop_tie
from .stone_checks import _arrays

UP, DOWN = Vector((0, 0, 1)), Vector((0, 0, -1))


def tree(objs):
    V, F, n = [], [], 0
    for o in objs:
        v, f = _arrays(o)
        V.append(v)
        F += [tuple(i + n for i in q) for q in f]
        n += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), F)


def _own(m):
    return BVHTree.FromPolygons([tuple(p) for p in m.v], m.f)


def _pole(m, a, b, r0, r1, sides, rgb, rng, wobble, rings=None):
    """A barked pole from a to b, never quite straight or even. Returns its
    middle line."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = rings or max(4, int(np.linalg.norm(b - a) / 0.35) + 1)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
    s /= np.linalg.norm(s)
    t = np.linspace(0, 1, n)
    ph = rng.uniform(0, 6)
    C = a + (b - a) * t[:, None] + s * (np.sin(math.pi * t) * np.sin(3 * t + ph) * wobble)[:, None]
    tube(m, C, [(r0 + (r1 - r0) * x) * rng.uniform(0.95, 1.05) for x in t], sides, rgb)
    return C


def _splinter(m, end, d, r, rgb, rng, length):
    """The torn end of a snapped beam: a few long splinters."""
    d = d / np.linalg.norm(d)
    s = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    for k in range(6):
        a = k * math.pi / 3 + rng.uniform(-0.3, 0.3)
        p = end + (s * math.cos(a) + u * math.sin(a)) * r * 0.55
        tube(m, [p - d * 0.05, p + d * 0.02, p + d * rng.uniform(*length) + (s * math.cos(a) + u * math.sin(a)) * r * 0.2],
             [r * 0.42, r * 0.36, 0.003], 5, _shade(tuple(min(1, x * 1.5) for x in rgb), 0.12, rng))


# ----------------------------------------------- a side against a neighbour

def flatten_party(params, objs, flush=False):
    """Where a house stands wall to wall with its neighbour, nothing passes
    the line between them: it was built up against the other wall. All that
    lies within 'soft' of the line, or up to 'past' beyond it, is pressed into
    the 'soft' strip on the house's own side. (line = two plan points, the
    house on the left of the way from the first to the second.) flush: only
    what is past the line is moved, right up to it, so roof mud still covers
    the stones."""
    moved = 0
    for c in params.get("party_walls", []):
        a, b = (np.array(p, float) for p in c["line"])
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        for o in objs:
            me = o.data
            P = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", P)
            P = P.reshape(-1, 3)
            Q = P[:, :2] + np.array(o.matrix_world.translation)[:2]
            d, s = (Q - a) @ n, (Q - a) @ u
            m = (d < c["soft"]) & (s > 0) & (s < np.linalg.norm(b - a))
            new = np.maximum(d, 0.0) if flush else np.maximum(d + c["past"], 0.0) * c["soft"] / (c["soft"] + c["past"])
            P[m, :2] += ((new - d)[m, None]) * n
            me.vertices.foreach_set("co", P.ravel())
            me.update()
            moved += int(m.sum())
    return moved


# --------------------------------------------------------------- ladders

def build_ladders(params, solid, collection, seed):
    """Two poles and rungs lashed on with cord (no nails). Each ladder is
    leant in from its foot until it touches the wall or the roof's edge."""
    c, z = params["ladder_make"], roofs.heights(params)["mud_top"]
    out, facts = {}, {}
    for ld in params["ladders"]:
        foot, o = np.array([*ld["foot"], 0.0]), np.array([*ld["out"], 0.0])
        side = np.array([-o[1], o[0], 0.0])

        def make(back):
            """back = how far from the wall face the ladder passes the roof's edge."""
            rng = random.Random(f"{seed}:ladder:{ld['id']}")
            m = _Mesh()
            m.mat = "wood"
            top = np.array([*ld["top"], z]) + o * back
            d = (top - foot) / (z + 0.0)
            end = z + ld["past"]
            at = lambda h: foot + d * h
            W = [ld["width"] / 2 * k for k in c["taper"]]
            poles = []
            for k in (-1, 1):
                a, b = at(-c["planted"]) + side * k * W[0], at(end + rng.uniform(*c["end_jitter"])) + side * k * W[1]
                poles.append(_pole(m, a, b, *c["pole_radius"], c["sides"], _shade(c["color"], 0.15, rng), rng, c["wobble"]))
            rungs, h = [], c["first"]
            axis = d / np.linalg.norm(d)
            front = np.cross(side, axis)
            front *= np.sign(front @ o)
            while h < end - c["top_clear"]:
                r = rng.uniform(*c["rung_radius"])
                ends = []
                for P in poles:
                    i = np.array([np.interp(h, P[:, 2], P[:, j]) for j in range(3)])
                    ends.append(i + front * (c["pole_radius"][0] * 0.95 + r * 0.8) + [0, 0, rng.uniform(-1, 1) * c["askew"]])
                e = (ends[1] - ends[0]) / np.linalg.norm(ends[1] - ends[0])
                tube(m, [ends[0] - e * rng.uniform(*c["proud"]), (ends[0] + ends[1]) / 2, ends[1] + e * rng.uniform(*c["proud"])],
                     [r, r * 1.05, r * 0.95], 7, _shade(c["color"], 0.2, rng))
                for p in ends:
                    mid = p - front * (c["pole_radius"][0] * 0.95 + r * 0.8) / 2
                    x = axis * 0.75 + side * 0.65 * rng.choice((-1, 1))
                    _loop_tie(m, mid, x, (c["pole_radius"][0] + r + 0.006, c["pole_radius"][0] * 1.25 + 0.006), c["cord"]["radius"], c["cord"]["turns"],
                              _shade(c["cord"]["color"], 0.15, rng), rng)
                rungs.append(h)
                h += c["step"] * rng.uniform(0.95, 1.05)
            return m, rungs
        back = c["from"]
        while back > 0:
            m, rungs = make(back - 0.01)
            if _own(m).overlap(solid):
                break
            back -= 0.01
        m, rungs = make(back)
        ob = m.to_object(f"ladder_{ld['id']}", collection)
        ob["movable"] = True
        out[ob.name] = ob
        facts[ld["id"]] = {"rungs": rungs, "back": back, "above": ld["past"], "touches": bool(_own(make(back - 0.012)[0]).overlap(solid)),
                           "angle": math.degrees(math.atan2(z, ld["lean"] - back))}
    return out, facts


# ------------------------------------------------- a beam over an open front

def build_front(c, collection, seed):
    """A room open to the yard: where its front wall would be, two hewn
    beams lie side by side from wall to wall and carry the roof's edge."""
    rng = random.Random(f"{seed}:front:{c['id']}")
    a, b = np.array(c["a"], float), np.array(c["b"], float)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    a, b = a - u * c["into"], b + u * c["into"]
    m, (z0, z1), w = _Mesh(), c["z"], (c["thickness"] - 0.09) / 2
    m.mat = "timber"
    for s in (-1, 1):
        rgb, L, k = _shade(c["color"], 0.12, rng), np.linalg.norm(b - a), 14
        ph = [rng.uniform(0, 6) for _ in range(4)]
        rings = []
        for t in np.linspace(0, 1, k):
            mid = a + (b - a) * t + n * (s * (w / 2 + 0.003) + 0.008 * math.sin(5 * t + ph[0]))
            low = z0 - c["sag"] * math.sin(math.pi * t) + 0.008 * math.sin(7 * t + ph[1])
            hw, e = w / 2 - 0.004 * (1 + math.sin(9 * t + ph[2])), c["edge"]
            sec = [(-hw + e, low), (hw - e, low), (hw, low + e), (hw, z1 - e), (hw - e, z1), (-hw + e, z1), (-hw, z1 - e), (-hw, low + e)]
            rings.append([m.vert((*(mid + n * x), z + rng.uniform(-1, 1) * 0.003), _shade(rgb, 0.05, rng)) for x, z in sec])
        for p, q in zip(rings, rings[1:]):
            for i in range(8):
                m.face((p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]))
        m.face(rings[0][::-1])
        m.face(rings[-1])
    return m.to_object(f"front_beam_{c['id']}", collection)


# ------------------------------------------------------------- mud smear

def _evened(D, c, step):
    """The face as a hand of mud leaves it, and the lowest spots round each
    point, where the rim ends."""
    A = D.copy()
    Q = np.pad(D, 1, mode="edge")
    low = np.min([Q[1 + a:Q.shape[0] - 1 + a, 1 + b:Q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
    for _ in range(round(c.get("cover", 0.0) / step)):      # "cover": laid on thick enough to hide the stones whole
        Q = np.pad(A, 1, mode="edge")
        A = np.max([Q[1:-1, 1:-1], Q[:-2, 1:-1], Q[2:, 1:-1], Q[1:-1, :-2], Q[1:-1, 2:]], axis=0)
    for _ in range(c["smooth"]):
        Q = np.pad(A, 1, mode="edge")
        A = (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:] + 2 * A) / 6
    return A, low


def _whose(objects):
    """A ray tree of the wall that also knows whose each face is: a stone's
    own number, or -1 for mud."""
    V, F, who, n = [], [], [], 0
    for o in objects:
        if o.type != "MESH":
            continue
        me, k = o.data, len(V)
        V += [o.matrix_world @ v.co for v in me.vertices]
        up = list(range(len(me.vertices)))

        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for e in me.edges:
            a, b = (root(i) for i in e.vertices)
            up[a] = b
        stone = "stones" in o.name
        for f in me.polygons:
            F.append([i + k for i in f.vertices])
            who.append(n + root(f.vertices[0]) if stone else -1)
        n += len(up)
    return BVHTree.FromPolygons(V, F), who


def _whole_stones(D, K, W, step):
    """The patch's edge led along the joints: a stone that lies mostly under
    the mud is covered whole, any other is left whole. Returns the depths
    without the stones left out, and the distance in from the new edge."""
    M, out = K > 0, np.zeros(K.shape, bool)
    for i in set(W[W >= 0].ravel()):
        mine = W == i
        if (K[mine] > 0).mean() >= 0.5:
            M |= mine
            for _ in range(2):                          # and over its rim into the joint
                q = np.pad(mine, 1)
                mine = mine | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
            M |= mine
        else:
            out |= mine
    M &= ~out
    D = np.where(out, np.median(D[W < 0]), D)
    G = np.argwhere(np.ones(K.shape, bool)).astype(float)
    far = lambda T: np.min([np.linalg.norm(G - p, axis=1) for p in np.argwhere(T)], axis=0).reshape(K.shape) * step
    return D, np.where(M, far(~M), -far(M))


def build_smear(c, walls, collection, seed):
    """Mud smeared by hand over a weathered stretch of wall: thick over the
    joints, thin over the stones, whose noses still show through."""
    w = next(q for q in walls if q.id == c["wall"])
    solid, rng = tree(collection.objects), random.Random(f"{seed}:smear")
    P, step, side = np.array(c["outline"], float), c["step"], c["side"]
    lo, hi = P.min(0) - 0.1, P.max(0) + 0.1
    S, Z = np.arange(lo[0], hi[0], step), np.arange(max(0.0, lo[1]), hi[1], step)
    n = np.array([*w.n, 0.0]) * side
    D = np.full((len(S), len(Z)), np.nan)
    for i, s in enumerate(S):
        for j, z in enumerate(Z):
            o = Vector((*w.point(s, side * (w.thickness / 2 + 0.5)), z))
            h = solid.ray_cast(o, Vector(-n), 1.0)
            D[i, j] = 0.5 - h[3] if h[0] is not None else 0.0
    # The hand evens out what lies under it: a smoothed copy of the face.
    A, low = _evened(D, c, step)
    wave, ragged = roofs._wave(rng, n=4, lo=0.12, hi=0.6), roofs._wave(rng, n=4, lo=0.15, hi=0.7)
    m = _Mesh()
    m.mat, m.wound = "mud", True
    idx = {}
    G = np.array([(s, z) for s in S for z in Z])
    if c.get("whole"):
        K = (np.where(roofs._inside(P, G), 1, -1) * roofs._dist(P, G) + c["ragged"] * np.array([ragged(p) for p in G])).reshape(D.shape)
        faces, who = _whose(collection.objects)
        W = np.full(D.shape, -1)
        for i, s in enumerate(S):
            for j, z in enumerate(Z):
                h = faces.ray_cast(Vector((*w.point(s, side * (w.thickness / 2 + 0.5)), z)), Vector(-n), 1.0)
                W[i, j] = who[h[2]] if h[0] is not None else -1
        D, K = _whole_stones(D, K, W, step)
        A, low = _evened(D, c, step)
    inside = np.where(roofs._inside(P, G), 1, -1) * roofs._dist(P, G) + c["ragged"] * np.array([ragged(p) for p in G])
    if not c.get("whole"):
        K = inside.reshape(len(S), len(Z))
    for i, s in enumerate(S):
        for j, z in enumerate(Z):
            if K[i, j] > -step * 1.5:
                k = min(1.0, max(0.0, K[i, j] / c["feather"]))
                if "cover" in c:                 # a real repair: its rim rounds off and dives in between the stones
                    e = min(1.0, max(0.0, (K[i, j] + step) / c["feather"]))
                    e = math.sin(e * math.pi / 2)
                    d = (1 - e) * (low[i, j] - 0.012) + e * (A[i, j] + c["thick"] * (1 + c.get("wavy", 0.5) * wave((s, z))))
                else:
                    d = A[i, j] + c["thick"] * (k * (1 + 0.5 * wave((s, z))) - 1.2 * (1 - k)) - (c["thick"] if K[i, j] < 0 else 0.0)
                p = np.array([*w.point(s, side * w.thickness / 2), z]) + n * d
                idx[i, j] = m.vert(tuple(p), _shade(c["color"], 0.05, rng))
    for (i, j) in idx:
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if all(k in idx for k in q):
            f = [idx[k] for k in q]
            a, b, d = (np.array(m.v[k]) for k in f[:3])
            m.face(f if np.cross(b - a, d - a) @ n > 0 else f[::-1], smooth=True)
    return m.to_object("wall_mud_smear", collection)


# -------------------------------------------------------------- roof post

def build_post(params, solid, collection, seed):
    """A forked post stood under the middle of an old roof, with a short
    timber on its head that takes several beams."""
    c, z = params["roof_post"], roofs.heights(params)
    rng = random.Random(f"{seed}:roof_post")
    at, a = np.array(c["at"], float), math.radians(c["along_deg"])
    u = np.array([math.cos(a), math.sin(a), 0.0])
    # The head goes up until it meets the beams.
    def make(under):
        rng = random.Random(f"{seed}:roof_post")
        m = _Mesh()
        m.mat = "timber"
        rgb = _shade(c["color"], 0.1, rng)
        r = c["head"]["radius"]
        top = np.array([*at, under - r])
        _pole(m, top - u * c["head"]["length"] / 2, top + u * c["head"]["length"] / 2, r, r * 0.92, 10, _shade(c["color"], 0.1, rng), rng, 0.008)
        _pole(m, [*at, -c["planted"]], [*at, under - 2 * r + 0.012], *c["radius"], 12, rgb, rng, c["bend"], 9)
        n = np.array([-u[1], u[0], 0.0])
        for s in (-1, 1):
            b = np.array([*at, under - 2 * r - c["fork"]])
            tube(m, [b, b + n * s * (r + 0.03) + [0, 0, c["fork"]], b + n * s * (r + 0.035) + [0, 0, c["fork"] + r * 1.3]], [0.05, 0.036, 0.025], 7, rgb)
        return m
    under = z["wall_top"] - 0.15
    while not _own(make(under + 0.004)).overlap(solid) and under < z["beam_top"]:
        under += 0.004
    ob = make(under).to_object("roof_post", collection)
    return ob, {"under": under, "touches": bool(_own(make(under + 0.006)).overlap(solid))}


# ------------------------------------------------------------ fallen roof

def build_fallen(params, walls, collection, seed):
    """What is left of the outhouse roof: snapped beams, one still leaning
    on the wall, others on the ground, reeds and lumps of its mud."""
    c, col = params["fallen_roof"], params["roofs"]["colors"]
    rng = random.Random(f"{seed}:fallen")
    m = _Mesh()
    m.mat = "mud"
    ground = BVHTree.FromPolygons([(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [(0, 1, 2, 3)])
    area = np.array(c["heap"]["outline"], float)
    lo, hi = area.min(0), area.max(0)

    def spot(inset):
        while True:
            p = np.array([rng.uniform(lo[k], hi[k]) for k in (0, 1)])
            if roofs._inside(area, p[None])[0] and roofs._dist(area, p[None])[0] > inset:
                return p
    # Lumps of roof mud, half sunk in what is already trodden earth.
    h = c["heap"]
    for i in range(h["lumps"]):
        size = rng.uniform(*h["lump_size"])
        p, turn = spot(size * 0.5), rng.uniform(0, math.pi)
        rgb = _shade(col["mud"], 0.18, rng)
        flat, n, rows = rng.uniform(0.35, 0.6), 9, 4
        k = [rng.uniform(0.75, 1.15) for _ in range(n)]
        ang = np.arange(n) * 2 * math.pi / n
        rings = []
        for j in range(rows):
            f = j / (rows - 1)
            w = [1.0, 1.0, 0.82, 0.45][j]
            x, y = np.cos(ang) * k * size / 2 * w, np.sin(ang) * k * size / 2 * w * rng.uniform(0.6, 0.75)
            q = np.column_stack([x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)]) + p
            rings.append([m.vert((*xy, (-0.3 + 1.0 * f) * size * flat * rng.uniform(0.9, 1.1)), _shade(rgb, 0.05, rng)) for xy in q])
        for a, b in zip(rings, rings[1:]):
            for t in range(n):
                m.face((a[t], a[(t + 1) % n], b[(t + 1) % n], b[t]), smooth=True)
        m.face(rings[0][::-1])
        m.face(rings[-1], smooth=True)

    def rest(a, b, r, make):
        """Lower the far end of a beam until it lies on the walls."""
        z = b[2] + 1.2
        while z > r:
            t = _Mesh()
            make(t, a, np.array([b[0], b[1], z - 0.01]))
            if _own(t).overlap(walls) or z - 0.01 <= r:
                break
            z -= 0.01
        return np.array([b[0], b[1], z])
    m.mat = "timber"
    beams = []
    for i, b in enumerate(c["beams"]):
        r, rgb = b["r"], _shade(col["timber"], 0.15, rng)
        A, B = np.array(b["from"], float), np.array(b["to"], float)

        def make(t, p, q, s=i):
            _pole(t, p, q, r, r * 0.88, 10, rgb, random.Random(f"{seed}:fallen:{s}"), 0.03)
        if b.get("leans"):
            B = rest(A, B, r, make)
        make(m, A, B)
        beams.append((A, B, r))
        for end, on in ((A, "from"), (B, "to")):
            if on in b.get("snapped", ()):
                _splinter(m, end, (A - B) if on == "from" else (B - A), r, rgb, rng, c["splinter"])
    # Reeds, each lying on whatever is under it.
    m.mat = "reed"
    base = BVHTree.FromPolygons([tuple(v) for v in m.v], m.f)
    down = lambda x, y: max([g[0].z for g in (t.ray_cast(Vector((x, y, 4.0)), DOWN) for t in (ground, base, walls)) if g[0] is not None])
    lay = math.radians(h["reeds_deg"])
    for _ in range(h["reeds"]):
        L, r = rng.uniform(*h["reed_length"]), rng.uniform(*params["roofs"]["reed_radius"])
        a = lay + rng.gauss(0, math.radians(h["reeds_spread"]))
        p, d = spot(0.05), np.array([math.cos(a), math.sin(a)])
        S = np.linspace(-L / 2, L / 2, 9)
        Q = p + d * S[:, None]
        if not (roofs._inside(area, Q).all()):
            continue
        z = np.array([down(*q) for q in Q])
        if z.max() > 0.9:
            continue
        # A stiff straw: the line that lies on the two highest supports.
        k = (z[-1] - z[0]) / L if rng.random() < 0.6 else 0.0
        line = z[0] + k * (S - S[0])
        line += (z - line).max() + r + rng.uniform(0, h["pile"])* 0
        tube(m, np.column_stack([Q[[0, 4, 8]], line[[0, 4, 8]]]), r, 5, _shade(col["reed"], 0.3, rng))
    ob = m.to_object("fallen_roof", collection)
    return ob, beams


def report(params, solid, facts):
    bad = []
    for k, f in facts.get("ladders", {}).items():
        gaps = np.diff([0.0, *f["rungs"]])
        ok = f["touches"] and gaps.max() < 0.36 and 65 <= f["angle"] <= 82
        print(f"[village] ladder {k}: {len(f['rungs'])} rungs {gaps.min():.2f} to {gaps.max():.2f} m apart, leans at {f['angle']:.0f} degrees, "
              f"stands {f['above']:.2f} m over the roof, touches the edge: {f['touches']}{'' if ok else '   <-- FAILS'}")
        bad += [] if ok else [k]
    if "post" in facts:
        f = facts["post"]
        print(f"[village] roof post: {f['under']:.2f} m to the beams it carries; touches them: {f['touches']}")
        bad += [] if f["touches"] else ["post"]
    print(f"[village] failures: {bad or 'none'}")
    return bad
