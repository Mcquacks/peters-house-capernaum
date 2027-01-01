"""Checks on finished stonework: holes right through a wall, stones in the
way of doors, windows and lintels, stones that touch nothing, and stones
sunk too far into each other."""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _arrays(obj):
    m = obj.data
    V = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", V)
    F = [p.vertices[:] for p in m.polygons]
    return V.reshape(-1, 3).astype(float), F


def _islands(n, F):
    """Which stone every vertex belongs to (0, 1, 2, ...)."""
    F = np.asarray(F)
    lab = np.arange(n)
    while True:
        m = lab[F].min(1)
        new = lab.copy()
        for k in range(F.shape[1]):
            np.minimum.at(new, F[:, k], m)
        if (new == lab).all():
            return np.unique(lab, return_inverse=True)[1]
        lab = new


def gather(collection):
    """(stone vertices, faces, stone of each vertex; everything's BVH; mud's BVH)."""
    SV, SF, AV, AF, MV, MF, ns, na, nm = [], [], [], [], [], [], 0, 0, 0
    for o in collection.objects:
        V, F = _arrays(o)
        AV.append(V)
        AF += [tuple(i + na for i in f) for f in F]
        na += len(V)
        if o.name.startswith("wall_stones_"):
            SV.append(V)
            SF += [tuple(i + ns for i in f) for f in F]
            ns += len(V)
        elif o.name.startswith("wall_mud_"):
            MV.append(V)
            MF += [tuple(i + nm for i in f) for f in F]
            nm += len(V)
    SV = np.concatenate(SV)
    tree = lambda V, F: BVHTree.FromPolygons(np.concatenate(V).tolist(), F)
    return SV, np.array(SF), _islands(len(SV), SF), tree(AV, AF), tree(MV, MF)


def see_through(plan, tree, edge, step=0.03, top_clear=0.12, slants=(-35, 0, 35)):
    """Places where a line passes from one side of a wall to the other.
    edge: joints this close to an opening or an outer corner only notch it.
    Corners are also tried straight across, from the inside angle out."""
    holes = []
    for w in plan.walls:
        ends = [plan.ends[w.id, i] for i in (0, 1)]
        lo, hi = [e["near"] if e and e["kind"] == "butt" else edge + 0.03 for e in ends]
        for i, e in enumerate(ends):
            if not e or e["kind"] != "corner" or e["to"] < w.id:
                continue
            B = e["B"]
            P = np.array(w.point(e["near"] / 2 if i == 0 else w.length - e["near"] / 2))
            dw = np.array(w.u) * (1 if i == 0 else -1)
            db = np.array(B.u) * (1 if math.dist(P, B.a) < math.dist(P, B.b) else -1)
            d = (dw + db) / np.linalg.norm(dw + db)
            for off in np.arange(-0.24, 0.25, step):
                for z in np.arange(0.03, min(w.height, B.height) - top_clear, step):
                    q = P + np.array([-d[1], d[0]]) * off
                    if tree.ray_cast(Vector((*(q + d * 0.8), z)), Vector((*-d, 0.0)), 1.6)[0] is None:
                        holes.append((f"{w.id}/{B.id}", round(float(off), 2), round(float(z), 2), "corner"))
        reach = w.thickness / 2 + 0.12
        for deg in slants:
            k = math.tan(math.radians(deg))
            for s in np.arange(lo, w.length - hi, step):
                top = plan.warps[w.id](np.array([s]), np.zeros(1), np.array([w.height]))[2][0]   # it wavers
                for z in np.arange(0.03, top - top_clear, step):
                    if any(o.lo - edge - abs(k) * reach < s < o.hi + edge + abs(k) * reach
                           and o.sill - edge < z < o.sill + o.height + edge for o in w.openings):
                        continue
                    a = Vector((*w.point(s - k * reach, -reach), z))
                    b = Vector((*w.point(s + k * reach, reach), z))
                    d = b - a
                    if tree.ray_cast(a, d.normalized(), d.length)[0] is None:
                        holes.append((w.id, round(float(s), 2), round(float(z), 2), deg))
    return holes


def openings(walls, SV):
    """{opening: (clear width, clear height, planned width, planned height)}
    left between the stones."""
    out = {}
    for w in walls:
        r = SV[:, :2] - np.array(w.a)
        S, D = r @ np.array(w.u), r @ np.array(w.n)
        for o in w.openings:
            top = o.sill + o.height
            box = (np.abs(D) < w.thickness / 2 + 0.02) & (S > o.lo) & (S < o.hi)
            sides = box & (SV[:, 2] > o.sill + 0.06) & (SV[:, 2] < top - 0.03)
            left = max([0.0, *(S[sides & (S < o.s)] - o.lo)])
            right = max([0.0, *(o.hi - S[sides & (S >= o.s)])])
            mid = box & (np.abs(S - o.s) < o.width * 0.3)
            hi = SV[mid & (SV[:, 2] > o.sill + o.height / 2) & (SV[:, 2] < top), 2]
            lo = SV[mid & (SV[:, 2] < o.sill + o.height / 2) & (SV[:, 2] > o.sill), 2]
            h = min([top, *hi]) - max([o.sill, *lo])
            out[o.id] = (o.width - left - right, float(h), o.width, o.height)
    return out


def _in_solid(tree, p):
    """Truly inside a closed shape: looking out in any direction, the first
    face met is seen from behind. (The nearest face alone can mislead beside
    an edge or a corner.)"""
    for d in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, -1, 0))):
        nrm = tree.ray_cast(p, d)[1]
        if nrm is None or nrm.dot(d) <= 0:
            return False
    return True


def in_beams(collection, SV, margin=0.004):
    """Stone vertices inside a door beam (by closest face and its normal)."""
    n = 0
    for o in collection.objects:
        if o.name.startswith("wall_lintels_"):
            V, F = _arrays(o)
            t = BVHTree.FromPolygons(V.tolist(), F)
            lo, hi = V.min(0), V.max(0)
            for p in SV[((SV > lo) & (SV < hi)).all(1)]:
                q, nrm, _, d = t.find_nearest(Vector(p))
                n += (Vector(p) - q).dot(nrm) < -margin and _in_solid(t, Vector(p))
    return n


def _alone(V, F):
    """A tree of these faces only, without the other stones' points (the
    same answers, far sooner)."""
    ids, at = np.unique(F, return_inverse=True)
    return BVHTree.FromPolygons(V[ids].tolist(), at.reshape(F.shape).tolist())


def floating(SV, SF, lab, mud):
    """Stones that touch neither the mud, the ground nor another stone."""
    n = lab.max() + 1
    stones = BVHTree.FromPolygons(SV.tolist(), SF.tolist())
    ok = np.zeros(n, bool)
    for i, _ in stones.overlap(mud):
        ok[lab[SF[i][0]]] = True
    zmin = np.full(n, np.inf)
    np.minimum.at(zmin, lab, SV[:, 2])
    ok |= zmin < 0.01
    loose = np.where(~ok)[0]
    left = []
    first = lab[SF[:, 0]]
    for k in loose:
        sub = SF[first == k]
        t = _alone(SV, sub)
        if not any(ok[lab[SF[j][0]]] for _, j in t.overlap(stones) if lab[SF[j][0]] != k):
            left.append((int(k), SV[lab == k].mean(0).round(2).tolist()))
    return len(loose), left


def seat_loose(collection, step, most):
    """A small stone cut off on every side is made a little bigger until it
    touches its neighbours, as a mason picks one that fits."""
    SV, SF, lab, _, mud = gather(collection)
    loose = floating(SV, SF, lab, mud)[1]
    if not loose:
        return 0
    stones = BVHTree.FromPolygons(SV.tolist(), SF.tolist())
    first = lab[SF[:, 0]]
    objs = [o for o in collection.objects if o.name.startswith("wall_stones_")]
    cut = np.cumsum([0] + [len(o.data.vertices) for o in objs])
    for k, _ in loose:
        me, idx = lab == k, np.where(lab == k)[0]
        F = SF[first == k]
        c, V, f = SV[me].mean(0), SV.copy(), 1.0
        while f < most:
            f *= step
            V[me] = c + (SV[me] - c) * f
            t = _alone(V, F)
            if any(lab[SF[j][0]] != k for _, j in t.overlap(stones)) or t.overlap(mud):
                break
        i = int(np.searchsorted(cut, idx[0], side="right")) - 1
        for v in idx:
            objs[i].data.vertices[int(v - cut[i])].co = V[v]
    return len(loose)


def clear_beams(collection, margin, reach=None):
    """The last hair of a stone that still pokes into a door beam is dressed
    off: its points move out to the beam's nearest side. reach: only points
    truly inside move, and none farther than this; one off a beam's corner can look as if it were inside,
    and would draw its stone out into a needle."""
    n = 0
    beams = []
    for o in collection.objects:
        if o.name.startswith("wall_lintels_"):
            V, F = _arrays(o)
            beams.append((BVHTree.FromPolygons(V.tolist(), F), V.min(0), V.max(0)))
    for o in collection.objects:
        if o.name.startswith("wall_stones_"):
            V, _ = _arrays(o)
            for t, lo, hi in beams:
                for i in np.where(((V > lo) & (V < hi)).all(1))[0]:
                    q, nrm, _, d = t.find_nearest(Vector(V[i]))
                    if (Vector(V[i]) - q).dot(nrm) < 0 and (reach is None or (d < reach and _in_solid(t, Vector(V[i])))):
                        o.data.vertices[int(i)].co = q + nrm * margin
                        n += 1
    return n


def sunk(SV, SF, lab, share=0.35, sample=1500, seed=0):
    """Share of (sampled) stones with more than 'share' of their surface
    inside one other stone, and where the worst are."""
    n = lab.max() + 1
    order = np.argsort(lab, kind="stable")
    cut = np.searchsorted(lab[order], np.arange(n + 1))
    P = [SV[order[cut[i]:cut[i + 1]]] for i in range(n)]
    ford = np.argsort(lab[SF[:, 0]], kind="stable")
    fcut = np.searchsorted(lab[SF[:, 0]][ford], np.arange(n + 1))
    lo, hi = np.array([p.min(0) for p in P]), np.array([p.max(0) for p in P])
    pick = random.Random(seed).sample(range(n), min(sample, n))
    bad = []
    for i in pick:
        worst = 0.0
        for j in np.where(((lo < hi[i]) & (hi > lo[i])).all(1))[0]:
            if j == i:
                continue
            T = SV[SF[ford[fcut[j]:fcut[j + 1]]]]
            N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
            inside = ((P[i] @ N.T - (N * T[:, 0]).sum(1)) < 0.004).all(1)
            worst = max(worst, float(inside.mean()))
        if worst > share:
            bad.append((round(worst, 2), P[i].mean(0).round(2).tolist()))
    return len(bad) / len(pick), sorted(bad, reverse=True)


def dents(meshes):
    """Deepest hollow in any corner stone, in metres: how far its surface lies
    inside its own convex hull (0 = convex, no bend or crease)."""
    worst = 0.0
    for V, F in meshes:
        bm = bmesh.new()
        for v in V:
            bm.verts.new(v)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        hull = BVHTree.FromBMesh(bm)
        for p in (*V, *V[F].mean(1)):
            worst = max(worst, hull.find_nearest(Vector(p))[3])
        bm.free()
    return worst


def report(plan, collection, min_clear, edge):
    SV, SF, lab, tree, mud = gather(collection)
    bad = []
    holes = see_through(plan, tree, edge)
    print(f"[stone] holes right through a wall: {len(holes)} {holes[:8]}")
    bad += ["holes"] if holes else []
    for k, (cw, ch, pw, ph) in openings(plan.walls, SV).items():
        print(f"[stone] {k}: {cw:.2f} x {ch:.2f} m clear (planned {pw:.2f} x {ph:.2f})")
        if pw > 0.6 and cw < min_clear:
            bad.append(k)
    n = in_beams(collection, SV)
    print(f"[stone] stone vertices inside a door beam: {n}")
    bad += ["beams"] if n else []
    dry, loose = floating(SV, SF, lab, mud)
    print(f"[stone] {lab.max() + 1} stones; {dry} rest only on other stones; floating: {len(loose)} {loose[:6]}")
    bad += ["floating"] if loose else []
    d = dents(plan.quoin_meshes)
    hs = [np.ptp(V[:, 2]) for V, _ in plan.quoin_meshes]
    print(f"[stone] {len(hs)} corner stones, {min(hs):.2f} to {max(hs):.2f} m high; deepest hollow {d * 1000:.2f} mm")
    bad += ["bent corner stones"] if d > 0.001 else []
    part, worst = sunk(SV, SF, lab)
    print(f"[stone] stones more than a third sunk into another: {part:.1%} of a sample; worst {worst[:6]}")
    print(f"[stone] failures: {bad or 'none'}")
    return bad
