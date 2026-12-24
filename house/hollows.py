"""Hollows let into finished stone walls: a lamp niche, and a hiding place
behind one loose stone. Only the stones and mud a hollow touches are cut;
every other stone stays exactly as it was laid. Each hollow gets a mud
lining. Positions and sizes come from params["hollows"]; the parts that
belong to the room (loose stone, lamp, pegs) are placed by build_fittings."""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .roofs import _Mesh, _shade, tube
from .stone_checks import _islands
from .walls import set_point_colors


class _Frame:
    """A wall's inner face: s along the wall, d out of it into the room
    (0 = the wall's middle), z up."""

    def __init__(self, w, at):
        self.w = w
        self.s0 = w.project(at)[0]
        self.a, self.u = np.array(w.a), np.array(w.u)
        c = np.array(w.point(self.s0))
        self.n = np.array(w.n) * (1 if (np.array(at) - c) @ np.array(w.n) > 0 else -1)
        self.half = w.thickness / 2

    def to(self, V):
        r = V[:, :2] - self.a
        return np.column_stack([r @ self.u, r @ self.n, V[:, 2]])

    def out(self, Q):
        Q = np.atleast_2d(np.asarray(Q, float))
        return np.column_stack([self.a + np.outer(Q[:, 0], self.u) + np.outer(Q[:, 1], self.n), Q[:, 2]])


def _read(o):
    m = o.data
    V = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get("co", V)
    C = np.empty(len(m.vertices) * 4, np.float32)
    m.color_attributes["Col"].data.foreach_get("color", C)
    return V.reshape(-1, 3), [tuple(p.vertices) for p in m.polygons], C.reshape(-1, 4), [p.use_smooth for p in m.polygons]


def _write(o, V, F, C, smooth):
    old = o.data
    m = bpy.data.meshes.new(old.name)
    m.from_pydata([tuple(v) for v in V], [], F)
    m.polygons.foreach_set("use_smooth", smooth)
    set_point_colors(m, C)
    o.data = m
    bpy.data.meshes.remove(old)


def _minus(V, F, B):
    """A closed shape minus a box (its 8 corners), as (V, F) of triangles."""
    objs = []
    for name, v, f in (("cut_a", V, F), ("cut_b", B, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])):
        m = bpy.data.meshes.new(name)
        m.from_pydata([tuple(map(float, p)) for p in v], [], f)
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(m)
        bm.free()
        objs.append(bpy.data.objects.new(name, m))
        bpy.context.scene.collection.objects.link(objs[-1])
    mod = objs[0].modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", objs[1]
    e = objs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new()
    bm.from_mesh(e.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update()
    out = np.array([v.co[:] for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    for o in objs:
        m = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(m)
    return out


def _box(fr, s, d, z):
    return fr.out([(a, b, c) for a in s for b in d for c in z])


def _cut(o, fr, s, d, z, skip=()):
    """Take a box out of an object made of separate closed pieces. Returns
    (pieces trimmed, pieces taken out)."""
    V, F, C, S = _read(o)
    lab = _islands(len(V), F) if all(len(f) == 3 for f in F) else _labels(len(V), F)
    Q = fr.to(V)
    lo, hi = np.array([min(s), min(d), min(z)]), np.array([max(s), max(d), max(z)])
    n = lab.max() + 1
    mn, mx = np.full((n, 3), np.inf), np.full((n, 3), -np.inf)
    np.minimum.at(mn, lab, Q)
    np.maximum.at(mx, lab, Q)
    near = np.where(((mn < hi) & (mx > lo)).all(1))[0]
    drop, new, trimmed, gone = set(int(i) for i in skip), [], 0, len(skip)
    flab = [lab[f[0]] for f in F]
    for i in near:
        if i in drop:
            continue
        idx = np.where(lab == i)[0]
        at = {int(v): k for k, v in enumerate(idx)}
        fi = [k for k, l in enumerate(flab) if l == i]
        v2, f2 = _minus(V[idx], [tuple(at[v] for v in F[k]) for k in fi], _box(fr, s, d, z))
        if len(v2) == len(idx) and np.allclose(np.sort(v2, 0), np.sort(V[idx], 0), atol=1e-5):
            continue                                    # only its bounding box was near
        drop.add(int(i))
        if not len(v2) or np.ptp(fr.to(v2), axis=0).min() < 0.03:
            gone += 1
            continue
        trimmed += 1
        new.append((v2, f2, C[idx[0]], S[fi[0]]))
    keep = ~np.isin(lab, list(drop))
    where = np.cumsum(keep) - 1
    V1, C1 = [V[keep]], [C[keep]]
    F1 = [tuple(int(where[v]) for v in f) for f, l in zip(F, flab) if l not in drop]
    S1 = [x for x, l in zip(S, flab) if l not in drop]
    k = int(keep.sum())
    for v2, f2, c, sm in new:
        V1.append(v2)
        C1.append(np.tile(c, (len(v2), 1)))
        F1 += [tuple(i + k for i in f) for f in f2]
        S1 += [sm] * len(f2)
        k += len(v2)
    _write(o, np.concatenate(V1), F1, np.concatenate(C1), S1)
    return trimmed, gone


def _labels(n, F):
    """Connected pieces of a mesh with faces of any size."""
    root = list(range(n))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for f in F:
        a = find(f[0])
        for v in f[1:]:
            root[find(v)] = a
    return np.unique([find(i) for i in range(n)], return_inverse=True)[1]


def _rect(s, z, k):
    """k points along each side of a rectangle, counter-clockwise."""
    (a, b), (c, d) = s, z
    t = np.arange(k) / k
    P = [np.column_stack([a + (b - a) * t, np.full(k, c)]), np.column_stack([np.full(k, b), c + (d - c) * t]),
         np.column_stack([b - (b - a) * t, np.full(k, d)]), np.column_stack([np.full(k, a), d - (d - c) * t])]
    return np.concatenate(P)


def _outline(P, gap, k):
    """4k points round a stone's outline (s, z), `gap` clear of it, spread as
    _rect spreads them."""
    lo, hi = P.min(0), P.max(0)
    mid, out = (lo + hi) / 2, []
    for q in _rect((lo[0], hi[0]), (lo[1], hi[1]), k):
        u = (q - mid) / np.linalg.norm(q - mid)
        ang = np.arctan2(P[:, 1] - mid[1], P[:, 0] - mid[0]) - math.atan2(u[1], u[0])
        near = np.abs(np.arctan2(np.sin(ang), np.cos(ang))) < 0.16
        out.append(mid + u * ((P[near] - mid) @ u if near.any() else np.array([np.linalg.norm(q - mid)])).max() + u * gap)
    return np.array(out)


def _lining(fr, name, outer, sections, crumbs, c, collection, rng, form=None, neck=None):
    """The mud lining: a closed shell between the cut and the clear space.
    sections: [(d, s range, z range)] of the clear space, from front to back."""
    m = _Mesh()
    m.mat = "mud_wall"
    k = c["points"]
    rgb = lambda: _shade(c["color"], 0.06, rng)

    def ring(d, s, z, rough):
        P = _rect(s, z, k) if s is not None else form
        mid = np.array([sum(s) / 2, sum(z) / 2]) if s is not None else form.mean(0)
        way = (P - mid) / np.linalg.norm(P - mid, axis=1)[:, None]
        P = P + way * np.array([rng.uniform(0, rough) for _ in P])[:, None]      # only ever wider
        D = [d - rng.uniform(0, rough) for _ in P]
        return [m.vert(fr.out([(p[0], x, p[1])])[0], rgb()) for p, x in zip(P, D)]
    inner = [ring(d, s, z, c["rough"]) for d, s, z in sections]
    (os, od, oz) = outer
    front, back = ring(sections[0][0] - (0.004 if neck is None else c["lip"] + 0.001), *(neck[1:] if neck else (os, oz)), 0.0), ring(od, os, oz, 0.0)
    loops = [front, *inner]
    n = len(front)
    skin = [back, front] if not neck else [back, ring(neck[0] - 0.006, os, oz, 0.0), ring(neck[0], *neck[1:], 0.0), front]
    for p, q in [*zip(loops, loops[1:]), *zip(skin, skin[1:])]:
        for i in range(n):
            j = (i + 1) % n
            m.face((p[i], p[j], q[j], q[i]), smooth=True)
    m.face(inner[-1])
    m.face(back)
    for _ in range(crumbs):                              # crumbs of mud in the joint
        p = _rect(*[(a - 0.004, b + 0.004) for a, b in sections[0][1:]], 40)[rng.randrange(160)] if form is None else form[rng.randrange(len(form))]
        r = rng.uniform(*c["crumb"])
        o = fr.out([(p[0], sections[0][0] + r * 0.2, p[1])])[0]
        tube(m, [o - np.array([*fr.u, 0]) * r, o + [0, 0, r * 0.2], o + np.array([*fr.u, 0]) * r], [r * 0.5, r, r * 0.4], 5, rgb())
    return m.to_object(name, collection)


def cut(params, plan, collection, seed):
    """Let every hollow in params["hollows"] into the finished walls.
    Returns {id: facts} for build_fittings."""
    c, facts = params["hollows"], {}
    by = {w.id: w for w in plan.walls}
    for h in c["items"]:
        w = by[h["wall"]]
        fr, rng = _Frame(w, h["at"]), random.Random(f"{seed}:hollow:{h['id']}")
        stones, mud = (bpy.data.objects[f"wall_{k}_{w.group}"] for k in ("stones", "mud"))
        inset = plan.styles[w.id]["mud_inset"]
        lin, (W, H, D) = c["lining"], h["size"]
        skip, f, form, neck = [], {"frame": fr}, None, None
        lip = fr.half - inset + c["lip"]
        if "stone" in h:
            # One of the wall's own stones comes out, and goes back in loose.
            q = h["stone"]
            V, F, C, S = _read(stones)
            lab = _islands(len(V), F)
            Q = fr.to(V)
            n = lab.max() + 1
            mn, mx = np.full((n, 3), np.inf), np.full((n, 3), -np.inf)
            np.minimum.at(mn, lab, Q)
            np.maximum.at(mx, lab, Q)
            mid, size = (mn + mx) / 2, mx - mn
            ok = (mx[:, 1] > fr.half - 0.03) & (mx[:, 1] < fr.half + 0.08) & (mn[:, 1] > -0.1)
            for k, (lo, hi) in ((0, q["width"]), (2, q["height"])):
                ok &= (size[:, k] >= lo) & (size[:, k] <= hi)
            ok &= (mid[:, 2] > h["z"][0]) & (mid[:, 2] < h["z"][1]) & (np.abs(mid[:, 0] - fr.s0) < q["search"])
            if not ok.any():
                raise ValueError(f"{h['id']}: no stone of a fitting size there")
            i = min(np.where(ok)[0], key=lambda i: abs(mid[i, 0] - fr.s0))
            skip = [i]
            back = mx[i, 1] - q["depth"]
            idx = np.where(lab == i)[0]
            at = {int(v): k for k, v in enumerate(idx)}
            big = 1.0
            sv, sf = _minus(V[idx], [tuple(at[v] for v in t) for t in F if t[0] in at],
                            _box(fr, (mn[i, 0] - big, mx[i, 0] + big), (back - big, back), (mn[i, 2] - big, mx[i, 2] + big)))
            f.update(stone=(sv, sf, C[idx[0]][:3]), size=(size[i, 0], size[i, 2]))
            g = q["gap"]
            s, z = (mn[i, 0] - g, mx[i, 0] + g), (mn[i, 2] - 0.001, mx[i, 2] + g)
            cs, cz = sum(s) / 2, z[0]
            hs, hz = (cs - W / 2, cs + W / 2), (cz + 0.002, cz + 0.002 + H)
            end = back - D
            sections = [(lip, s, z), (back - 0.01, s, z), (back - 0.02, hs, hz), (end, hs, hz)]
            if "fit" in q:                           # the mud closes in to the stone's own outline
                form = _outline(fr.to(V[idx])[:, [0, 2]], q["fit"], c["points"])
                form[:, 1] = np.maximum(form[:, 1], z[0])
                sections[:2] = [(d, None, None) for d, *_ in sections[:2]]
            os = (min(s[0], hs[0]) - lin, max(s[1], hs[1]) + lin)
            oz = (z[0] - lin, max(z[1], hz[1]) + lin)
            if form is not None:                     # and the wall is opened no wider than that in front
                e = q["edge"]
                neck = (back - 0.006, (form[:, 0].min() - e, form[:, 0].max() + e), (form[:, 1].min() - e, form[:, 1].max() + e))
        else:
            s, z = (fr.s0 - W / 2, fr.s0 + W / 2), (h["z"], h["z"] + H)
            end = fr.half - D
            sections = [(lip, s, z), (fr.half - D / 2, s, z), (end, [s[0] + 0.01, s[1] - 0.01], [z[0], z[1] - 0.01])]
            os, oz = (s[0] - lin, s[1] + lin), (z[0] - lin, z[1] + lin)
        od = end - lin
        far = fr.half + 0.2 if neck is None else neck[0]
        a = _cut(stones, fr, os, (od, far), oz, skip)
        b = _cut(mud, fr, os, (od, far), oz)
        if neck:
            a2 = _cut(stones, fr, neck[1], (neck[0] - 0.001, fr.half + 0.2), neck[2])
            b2 = _cut(mud, fr, neck[1], (neck[0] - 0.001, fr.half + 0.2), neck[2])
            a, b = [p + q_ for p, q_ in zip(a, a2)], [p + q_ for p, q_ in zip(b, b2)]
        o = 0.004
        shell = _lining(fr, f"wall_mud_hollow_{h['id']}", ((os[0] - o, os[1] + o), od - o, (oz[0] - o, oz[1] + o)), sections,
                h.get("crumbs", 0), c, collection, rng, form,
                neck and (neck[0], (neck[1][0] - o, neck[1][1] + o), (neck[2][0] - o, neck[2][1] + o)))
        # What was opened, for the low-poly walls of the export: a box, and in
        # front of it the narrower mouth if there is one.
        deep = _box(fr, os, (od, far if neck is None else neck[0]), oz)
        shell["cuts"] = [float(x) for b in [deep] + ([_box(fr, neck[1], (neck[0] - 0.001, fr.half + 0.2), neck[2])] if neck else []) for x in b.ravel()]
        f.update(s=s, z=z, end=end)
        facts[h["id"]] = f
        print(f"[hollow] {h['id']}: {W:.2f} x {H:.2f} x {D:.2f} m, {fr.half + end:.2f} m of wall left behind it; "
              f"stones trimmed {a[0]}, taken out {a[1]}; mud pieces cut {b[0]}")
    return facts


def _own(name, m, foot, collection, **facts):
    m.v = [tuple(np.array(v) - foot) for v in m.v]
    o = m.to_object(name, collection)
    o.location = foot
    for k, v in facts.items():
        o[k] = v
    return o


def build_fittings(params, facts, collection, seed):
    """The loose stone, the lamp in its niche and the empty pegs."""
    from . import props
    c, out = params["hollows"], {}
    tree = lambda kind: BVHTree.FromPolygons(*_join([o for o in bpy.data.collections["walls_stone"].objects if o.name.startswith(f"wall_{kind}_")]))
    stones, mud = tree("stones"), tree("mud")
    for h in c["items"]:
        f, rng = facts[h["id"]], random.Random(f"{seed}:fit:{h['id']}")
        fr = f["frame"]
        if "stone" in f:
            V, F, rgb = f["stone"]
            m = _Mesh()
            m.mat = "basalt"
            for v in V:
                m.vert(v, rgb)
            for q in F:
                m.face(q, smooth=True)
            foot = np.array([*((V.min(0) + V.max(0)) / 2)[:2], V[:, 2].min()])
            out[h["id"]] = _own(f"loose_stone_{h['id']}", m, foot, collection, pull=[*map(float, fr.n), 0.0])
        if "lamp" in h:
            lc = params["props"]["oil_lamp"]
            V, F = props.herodian_lamp(lc, rng)
            a = math.atan2(fr.n[1], fr.n[0]) + math.radians(h["lamp"]["turn"])
            p = fr.out([(sum(f["s"]) / 2, fr.half - h["lamp"]["back"], 0)])[0]
            z = mud.ray_cast(Vector((*p[:2], f["z"][0] + 0.12)), Vector((0, 0, -1)))[0].z
            m = _Mesh()
            m.mat = "terracotta"
            R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
            foot = np.array([*p[:2], z])
            for v in V @ R.T + foot:
                m.vert(v, h["lamp"]["color"])
            for q in F:
                m.face(q, smooth=True)
            out["lamp"] = _own("lamp_by_door", m, foot, collection)
        for i, (ds, z) in enumerate(h.get("pegs", {}).get("near", [])):
            pc = h["pegs"]
            # Driven into a mud joint near the wished place, never into stone.
            best = None
            for es in np.arange(-pc["search"], pc["search"] + 1e-6, 0.01):
                for ez in np.arange(-pc["search"], pc["search"] + 1e-6, 0.01):
                    s, zz = fr.s0 + ds + es, z + ez
                    room = []
                    for a in np.arange(9) * 2 * math.pi / 8:
                        r = pc["radius"] * 1.3 * (a < 6.2)
                        p = Vector(fr.out([(s + r * math.cos(a), fr.half + 0.3, zz + r * math.sin(a))])[0])
                        hs, hm = (t.ray_cast(p, Vector((*-fr.n, 0)))[3] or 9 for t in (stones, mud))
                        room.append(hs - hm)
                    k = min(room) - 0.15 * math.hypot(es, ez)
                    if min(room) > 0 and (best is None or k > best[0]):
                        best = (k, s, zz, 0.3 - hm)
            if best is None:
                raise ValueError(f"{h['id']}: no mud joint for peg {i}")
            _, s, zz, face = best
            up = math.tan(math.radians(pc["rise"]))
            ds_ = np.array([-pc["deep"], 0.0, pc["out"] * 0.5, pc["out"]])
            C = fr.out([(s, fr.half + face + d, zz + up * d) for d in ds_])
            m = _Mesh()
            m.mat = "wood"
            tube(m, C, [pc["radius"] * k for k in (0.8, 1.0, 1.05, 0.9)], 7, _shade(pc["color"], 0.15, rng))
            out[f"peg_{i + 1}"] = _own(f"peg_by_door_{i + 1}", m, C[1], collection)
    return out


def _join(objs):
    V, F, n = [], [], 0
    for o in objs:
        v, f, _, _ = _read(o)
        V += v.tolist()
        F += [tuple(i + n for i in q) for q in f]
        n += len(v)
    return V, F
