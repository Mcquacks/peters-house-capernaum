"""Checks on a preset's finished doors, yard and shed (stages 4 and 5):
the street door's swing, thresholds, clear paths past the real things,
things floating or run into each other, the tree's reach, and who can see
the man in the hiding space."""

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
    parts = [mesh_of(leaf)]
    if bar is not None:
        V, F = mesh_of(bar)
        along = V - V.mean(0)
        u = np.linalg.svd(along[:, :2], full_matrices=False)[2][0]
        d = np.array(leaf.location)[:2] - V.mean(0)[:2]
        parts.append((V + np.array([*(u * np.sign(u @ d)), 0.0]) * bar["slides"], F))
    for a in np.arange(step, abs(full) + step / 2, step):
        a = math.copysign(min(a, abs(full)), full)
        c, s, o = math.cos(math.radians(a)), math.sin(math.radians(a)), np.array(leaf.location)
        for W, G in parts:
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
    leaf, bar = objs.get("street_door"), objs.get("street_door_bar")          # an upper level has none
    deg, what, at = swing(leaf, bar, [*stones, objs["thresholds"], objs["door_chinking"], objs["chinks"], *extra], c["swing_step"]) if leaf else (180, None, None)
    say("street door", deg >= c["min_swing"], f"opens {deg:.0f} degrees" + (f", then meets {what} at {at}" if what else ", all the way"))
    if "street_door_2" in objs:
        deg, what, at = swing(objs["street_door_2"], None, [*stones, objs["thresholds"], objs["door_chinking"], objs["chinks"], *extra], c["swing_step"])
        say("street door, second leaf", deg >= c["min_swing"], f"opens {deg:.0f} degrees" + (f", then meets {what} at {at}" if what else ", all the way"))
    solid = tree_of([*stones, objs["thresholds"]])
    tops = {}
    for w in segs:
        for op in w.openings:
            if op.kind == "door" and op.sill == 0:
                zs = [solid.ray_cast(Vector((*w.point(op.s + q, d), 1.0)), DOWN)[0] for q in np.linspace(-0.35, 0.35, 9)
                      for d in np.linspace(-0.25, 0.25, 7)]
                tops[op.id] = max(z.z for z in zs if z)
    say("thresholds", max(tops.values()) <= c["threshold_max"], ", ".join(f"{k} {v * 100:.1f} cm" for k, v in tops.items()))
    # Only the rod, set into the jambs, may touch the stones.
    hits, cloth = [], objs.get("door_cloths")
    if cloth:
        V, F = mesh_of(cloth)
        names = [m.name for m in cloth.data.materials]
        F = [f for f, p in zip(F, cloth.data.polygons) if names[p.material_index] != "mat_wood"]
        hits = BVHTree.FromPolygons(V.tolist(), F).overlap(solid)
    at = sorted({tuple(float(q) for q in V[F[i][0]].round(1)) for i, _ in hits})
    say("mats", not hits, f"{len(hits)} places where a mat runs into stone" + (f", at {at[:6]}" if at else ""))
    if "shutters" in objs:
        n = len(tree_of([objs["shutters"]]).overlap(tree_of([o for o in stones if o.name.startswith("wall_stones")])))
        say("shutter", n == 0, f"{n} places where it runs into stone")
    return say.done()


def _points(objs, z0, z1, step=0.04, turn=0.0):
    """Points all over objects' edges between two heights, on the plan."""
    P = []
    for o in objs:
        V, F = mesh_of(o, turn)
        E = np.array(list({(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])}))
        a, b = V[E[:, 0]], V[E[:, 1]]
        n = np.ceil(np.linalg.norm(b - a, axis=1) / step).astype(int)
        P.append(V)
        for k in np.unique(n[n > 1]):
            m = n == k
            for t in np.arange(1, k) / k:
                P.append(a[m] + (b[m] - a[m]) * t)
    P = np.concatenate(P)
    P = P[(P[:, 2] > z0) & (P[:, 2] < z1)]
    return np.unique((P[:, :2] / 0.01).round().astype(int), axis=0) * 0.01


def _nearest(P):
    from mathutils.kdtree import KDTree
    t = KDTree(len(P))
    for i, p in enumerate(P):
        t.insert((p[0], p[1], 0.0), i)
    t.balance()

    def f(X, Y):
        return np.array([t.find((x, y, 0.0))[2] for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape)
    return f


def report(params, segs, facts, doors, rooms, seed, more=()):
    """more: household things that stand in the yard and shed (stage 7)."""
    c, say, y = params["checks"]["yard"], _Say("yard"), facts["yard"]
    cols = bpy.data.collections
    things = [*cols["yard"].objects, *more]
    stones = list(cols["walls_stone"].objects)
    built = [*stones, *cols["roofs"].objects, *cols["stairs"].objects, *cols["shade"].objects]
    leaf, bar = doors.get("street_door"), doors.get("street_door_bar")
    trees = {o.name: tree_of([o]) for o in things}

    deg, what, at = swing(leaf, bar, things, c["swing_step"]) if leaf else (180, None, None)
    say("street door", deg >= c["min_swing"], f"opens {deg:.0f} degrees past everything in the yard" + (f", then meets {what} at {at}" if what else ""))

    leaves = [leaf] if leaf else []
    if "street_door_2" in doors:
        leaves.append(doors["street_door_2"])
        deg, what, at = swing(leaves[1], None, things, c["swing_step"])
        say("street door, second leaf", deg >= c["min_swing"], f"opens {deg:.0f} degrees past everything in the yard" + (f", then meets {what} at {at}" if what else ""))

    # Real clear widths, from shin height up to over a head: past the stones,
    # the furnishings, the tree and the open street door.
    solid = [o for o in things if o.name not in ("yard_earth", "pen_straw")]
    solid += [doors[k] for k in ("doors",) if k in doors]        # a hurdle in an inner doorway
    P = np.concatenate([_points([*solid, *stones, *cols["stairs"].objects, *cols["shade"].objects], c["shin"], c["head"]),
                        *(_points([q], c["shin"], c["head"], turn=q["opens_deg"]) for q in leaves)])
    w = checks.path_widths(params, segs, extra=_nearest(P))
    say("paths", min(w.values()) >= c["path_min"], ", ".join(f"{k} {v:.2f} m" for k, v in w.items()) + " (past the real things, street door open)")

    # Nothing hangs in the air.
    air, floors = [], [o for o in bpy.data.objects if o.name == "room_floors"]     # a mill can stand in a kitchen
    house = tree_of([*built, *floors])               # once: the whole house is far bigger than any thing in it
    for o in things:
        rest = [house, *(t for k, t in trees.items() if k != o.name)]
        V, _ = mesh_of(o)
        V = V[np.argsort(V[:, 2])[: max(40, len(V) // 12)]] if o.name not in ("pen_lashings",) else V
        gap = min((h[3] - 0.03 for v in V[:: max(1, len(V) // 1500)] for t in rest if (h := t.ray_cast(Vector(v) + Vector((0, 0, 0.03)), DOWN))[0] is not None), default=9)
        if gap > c["max_gap"] and not any(trees[o.name].overlap(t) for t in rest):
            air.append((o.name, round(gap, 3)))
    say("standing", not air, f"{len(things)} things; hanging in the air: {air}")

    # What runs into what, apart from things that are meant to touch.
    meant = [tuple(p) for p in c["touching"]]
    ok = lambda a, b: any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q in meant)
    hit = []
    big = {"walls": tree_of(stones), "roof and steps": tree_of([*cols["roofs"].objects, *cols["stairs"].objects]), **({"shade": tree_of(cols["shade"].objects)} if cols["shade"].objects else {})}
    names = list(trees)
    for i, a in enumerate(names):
        for b, t in [*((n, trees[n]) for n in names[i + 1:]), *big.items()]:
            if not ok(a, b):
                n = len(trees[a].overlap(t))
                if n:
                    hit.append((a, b, n))
    say("run into each other", not hit, f"{hit or 'nothing'}")
    if "fig_tree" not in cols["yard"].objects:   # the village houses have no tree and no one to hide
        return say.done()

    # The tree stays in the plan's circle and lifts its branches over heads.
    V, _ = mesh_of(cols["yard"].objects["fig_tree"])
    r = np.linalg.norm(V[:, :2] - y.marks["fig_trunk"]["at"], axis=1)
    low = r[V[:, 2] < c["tree_low"]].max()
    say("fig tree", r.max() <= y.marks["fig_crown_plan"]["r"] + 0.02 and low <= c["tree_low_reach"],
        f"{V[:, 2].max():.2f} m high, reaches {r.max():.2f} m from the trunk, {low:.2f} m below {c['tree_low']} m")

    # Room for the man, and who can see him.
    H = np.array(y.marks["hiding_space"]["points"], float)
    into = [o.name for o in things if o.name != "yard_earth"
            and (lambda q: (roofs._inside(H, q[:, :2]) & (q[:, 2] > 0.05)).any())(mesh_of(o)[0])]
    say("hiding space", not into, f"kept clear; in it: {into}")
    see = tree_of([*things, *built, *doors.values(), *rooms])
    bare = tree_of([o for o in [*things, *built] if o.name != "jar_sacking"])
    h, rng = params["checks"]["hiding"], random.Random(0)
    st = params["stairs"][0]
    foot, d, o_, n, rise, tread = stairs.plan(st, roofs.heights(params)["mud_top"])
    X, Y = np.meshgrid(np.arange(0.5, 11, 0.3), np.arange(0.3, 7.3, 0.3))
    G = np.column_stack([X.ravel(), Y.ravel()])
    yard, shed = np.array(params["courtyards"][0]["outline"], float), np.array(params["sheds"][0], float)
    D = np.minimum(checks.obstacle_distance(params, segs, G[:, 0], G[:, 1]), 9)
    eye, mt = params["checks"]["roof"]["eye"], roofs.heights(params)["mud_top"]
    room = np.array(next(r["outline"] for r in params["roofs"]["rooms"] if r["id"] == st["roof"]), float)
    A = np.arange(0.5, 7.5, 0.4)
    top = np.array([(a, b) for a in A for b in np.arange(7.2, 10.8, 0.4)])
    top = top[roofs._inside(room, top) & (roofs._dist(room, top) > 0.45)]
    # Spots the player may stand in the shed itself, past its open front.
    ins = np.array([(a, b) for a in np.arange(1.6, 3.3, 0.25) for b in np.arange(2.2, 3.4, 0.25)])
    ex = h["eyes"]["x"]
    spots = {"the shed's front": [(x, h["eyes"]["y"], z) for x in np.linspace(*ex, 14) for z in np.linspace(*h["eyes"]["z"], 3)],
             "the yard": [(*p, eye) for p, k in zip(G, D) if k > 0.25 and roofs._inside(yard, p[None])[0]],
             "the roof steps": [(*(foot + d * (j + 0.55) * tread + o_ * st["width"] * 0.5), rise * (j + 1) + eye) for j in range(n)],
             "the roof": [(*p, mt + eye) for p in top],
             "inside the shed": [(*p, eye) for p in ins if checks.obstacle_distance(params, segs, p[:1], p[1:])[0] > 0.2]}
    (x0, x1), (y0, y1), (z0, z1) = h["body"]
    worst = {}
    for name, E in spots.items():
        seen, seen_bare = [], []
        for e in E:
            k = kb = 0
            for _ in range(c["sight_samples"]):
                b = Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0 + 0.03, z1)))
                v = b - Vector(e)
                k += see.ray_cast(Vector(e), v.normalized(), v.length)[0] is None
                kb += bare.ray_cast(Vector(e), v.normalized(), v.length)[0] is None
            seen.append(k / c["sight_samples"])
            seen_bare.append(kb / c["sight_samples"])
        i = int(np.argmax(seen))
        worst[name] = seen[i]
        print(f"[yard] seen from {name}: {np.mean(seen):.1%} of sight lines get through, {seen[i]:.0%} from the worst spot "
              f"{np.round(E[i], 1).tolist()} (without the sacking {np.mean(seen_bare):.1%}, {max(seen_bare):.0%})")
    say("hidden", max(v for k, v in worst.items() if k != "inside the shed") <= c["seen_max"], f"worst {max(v for k, v in worst.items() if k != 'inside the shed'):.0%}")
    return say.done()
