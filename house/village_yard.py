"""Yards of the ordinary village houses (stage 5) and the marks that use has
left on them (stage 6). Everything stands where the approved plan's marks put
it. The oven, mill, jar and brushwood are Hanan's (yard.py)."""

import copy
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import checks, courtyard, yard
from .walls import _StoneMesh, _make_prototypes
from .roofs import _Mesh, _ccw, _dist, _inside, _shade, _wave, tube
from .shade import _loop_tie
from .village import _pole, tree


def build(params, segs, collection, seed):
    y = yard._Yard(params, segs, collection, seed)
    y.sets = [y, *(_other(y, k, s) for k, s in enumerate(y.c.get("second_households", []), 2))]
    n = _earth(y)
    for q in y.sets:
        had = set(collection.objects)
        if "tabun" in q.marks:
            yard._oven(q)
            yard._brushwood(q)
        if "mill" in q.marks:
            yard._mill(q)
        if "water_jar" in q.marks:
            yard._water_jar(q)
        if q is not y:
            for o in sorted(set(collection.objects) - had, key=lambda o: o.name):
                o.name = o.name.split(".")[0] + q.suffix
    if "net_poles" in y.c:
        _net_poles(y)
    if "rails" in y.c:
        _rails(y)
    if "straw" in y.c:
        _straw(y)
    return {"cobbles": n, "yard": y}


def _other(y, k, spec):
    """The yard as another household in it sees it: its own oven, mill, jar
    and brushwood, at the marks whose names end in _2 (_3 ...). One that has
    no oven of its own has only the things it has marks for."""
    q = copy.copy(y)
    q.suffix = f"_{k}"
    q.seed = f"{y.seed}{q.suffix}"
    q.c = {n: {**v, **spec.get(n, {})} if isinstance(v, dict) else v for n, v in y.c.items()}
    own = ("tabun", "mill", "water_jar")
    q.marks = {**{n: m for n, m in y.marks.items() if n not in own}, **{n: y.marks[n + q.suffix] for n in own if n + q.suffix in y.marks}}
    return q


def _open_edge(y, poly, step=0.3):
    """A court's outline with extra points where no wall stands on it (an
    outer court open to the street); free[i]: the piece from point i is open."""
    ring, free = [], []
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        n = max(1, int(np.linalg.norm(b - a) / step))
        Q = a + (b - a) * (np.arange(n)[:, None] / n)
        clear = courtyard._wall_clear(y.segs, Q + (b - a) / (2 * n)) > 0.05
        if clear.any():
            ring += list(Q)
            free += list(clear)
        else:
            ring.append(a)
            free.append(False)
    return np.array(ring), free


def _run_out(m, P, free, cfg, ground, reach=0.16, deep=0.07):
    """The trodden earth of an open court runs out under the street's ground
    instead of ending in a cut edge."""
    d = np.roll(P, -1, axis=0) - P
    n = np.column_stack([d[:, 1], -d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]     # outward: the outline runs left round
    out = n + np.roll(n, 1, axis=0)
    out /= np.maximum(np.linalg.norm(out, axis=1), 0.3)[:, None]
    k, ids = len(P), {}

    def pair(i):
        if i not in ids:
            q = P[i] + out[i] * reach
            shade = _shade(cfg["color"], cfg["variation"], cfg["_rng"])
            ids[i] = m.vert((*P[i], ground(P[i])), shade), m.vert((*q, ground(P[i]) - deep), shade)
        return ids[i]
    for i in range(k):
        if free[i]:
            (a, a2), (b, b2) = pair(i), pair((i + 1) % k)
            m.face([a, a2, b2, b], smooth=True)


def _earth(y):
    """Trodden earth over the yard and the outhouse, with a few flat stones
    pressed in where it is walked on most."""
    c = y.c
    m = _Mesh()
    m.mat = "earth"
    rng = y.rng("earth")
    yards = [_ccw(k["outline"]) for k in y.params["courtyards"]]
    for poly in yards:
        ring, free = _open_edge(y, poly)
        courtyard._earth(m, ring, dict(c["ground"], z=0.0, noise=1.0, _rng=rng), y.ground)
        _run_out(m, ring, free, dict(c["ground"], _rng=rng), y.ground)
    m.to_object("yard_earth", y.col)

    q, rng = c["cobbles"], y.rng("cobbles")
    protos = _make_prototypes(q["prototypes"], y.params["court"]["cobbles"]["shape"], rng)
    keep = [("circle", k["at"], k["r"] + 0.03) for k in y.marks.values() if k.get("shape") == "circle" and k.get("block")]
    keep += [("poly", np.array(checks.stair_poly(s))) for s in y.params["stairs"]]
    keep += [("poly", np.array(checks.ladder_poly(s))) for s in y.params["ladders"]]
    thin = _wave(rng, n=3, lo=0.5, hi=1.6)
    jars = [np.array(s.marks["water_jar"]["at"]) for s in y.sets if "water_jar" in s.marks] or [np.array([99.0, 99.0])]

    def mask(P):
        if q.get("paved"):                       # a paved court: stones all over
            return np.ones(len(P), bool)
        near = np.min([np.linalg.norm(P - jar, axis=1) for jar in jars], axis=0) < q["jar_reach"]
        return ((y.worn(P) > 0.5) | near) & (np.array([thin(p) for p in P]) < q["cover"])
    sm = _StoneMesh()
    n = sum(courtyard._cobbles(sm, poly, "yard", dict(q, earth_patch=9.0, thin_courts=[], mask=mask, ground=y.ground), y.segs, keep, rng, protos)
            for poly in yards)
    for s in y.sets:
        if "tabun" in s.marks:
            yard._ring(s, sm, protos)
        if "water_jar" in s.marks:
            yard._chocks(s, sm, protos, s.rng("pebbles"))
    if sm.verts:                                     # a bare terrace has none
        sm.to_object("wall_stones_yard", y.params["court"]["basalt"], y.col)
    return n


def _rails(y):
    """The goat pen's fence: a post in the ground and two rails, let into the
    wall at one end and lashed to the post at the other."""
    c, rng = y.c["rails"], y.rng("rails")
    at = np.array(c["post"]["at"], float)
    z = y.ground(at)
    m = _Mesh()
    m.mat = "wood"
    P = _pole(m, [*at, z - c["post"]["planted"]], [*at, z + c["post"]["height"]], *c["post"]["radius"], 9, _shade(c["color"], 0.12, rng), rng, 0.015)
    # The rails run on the side away from the goat; each reaches into a mud joint.
    end = np.array(c["wall_at"], float)
    u = (end - at) / np.linalg.norm(end - at)
    n = np.array([u[1], -u[0]]) * c["side"]
    for h, h2, r in c["rails"]:
        px = np.array([np.interp(z + h, P[:, 2], P[:, k]) for k in (0, 1)])
        off = c["post"]["radius"][0] + r
        a, b = np.array([*(px + n * off - u * c["past"]), z + h]), np.array([*(end + n * off), z + h2])
        w = next(q for q in y.segs if q.id == c["wall"])
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        # as deep into the wall as "deep"
        s = np.linspace(0, L + 1, 400)
        X = a + d * s[:, None]
        k = np.argmax(np.array([abs(w.project(p[:2])[1]) for p in X]) < w.thickness / 2 - c["deep"])
        _pole(m, a, X[k], r, r * 0.82, 8, _shade(c["color"], 0.15, rng), rng, 0.02)
        mid = np.array([*(px + n * off / 2), z + h + (h2 - h) * c["past"] / L])
        _loop_tie(m, mid, np.array([*u, 0.9]), (off + 0.004, off * 0.75), c["cord"], 4, _shade(c["cord_color"], 0.1, rng), rng)
    m.to_object("pen_rails", y.col)


def _net_poles(y):
    """Forked posts in the ground with long poles laid across them, lashed
    down, and nets hung over the poles to dry."""
    c, rng, Z = y.c["net_poles"], y.rng("net_poles"), np.array([0, 0, 1.0])
    P, h, r = [np.array(y.marks[k]["at"], float) for k in c["posts"]], c["height"], c["pole_radius"]
    for i, p in enumerate(P):
        m, z = _Mesh(), y.ground(p)
        m.mat = "wood"
        rgb = _shade(c["color"], 0.14, rng)
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        v = np.array([-t[1], t[0], 0]) / np.linalg.norm(t)
        lean = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), 0]) * c["lean"]
        foot, neck = np.array([*p, z - c["planted"]]) + lean, np.array([*p, h - 0.09])
        _pole(m, foot, neck, *c["post_radius"], 10, rgb, rng, 0.02)
        pr = c["post_radius"][1]
        for s in (-1, 1):
            tube(m, [neck - Z * 0.05, neck + v * s * (r + 0.024) + Z * 0.05, neck + v * s * (r + 0.036) + Z * c["fork"]],
                 [pr * 0.95, pr * 0.72, pr * 0.5], 7, rgb)
        m.to_object(f"net_post_{i + 1}", y.col)
    lines = []
    for i, (a, b) in enumerate(zip(P, P[1:])):      # each pole runs a little past its posts; the second lies on the first
        m = _Mesh()
        m.mat = "wood"
        u = (b - a) / np.linalg.norm(b - a)
        A, B = np.array([*(a - u * c["past"]), h + (2 * r + 0.004) * (i > 0)]), np.array([*(b + u * c["past"]), h])
        lines.append(_pole(m, A, B, r, r * 0.8, 9, _shade(c["color"], 0.14, rng), rng, 0.0))
        v = np.array([*u, 0.0])
        for q in (a, b) if i == 0 else (b,):
            Q = lines[-1]
            zz = float(np.interp((q - A[:2]) @ u, (Q[:, :2] - A[:2]) @ u, Q[:, 2]))
            _loop_tie(m, np.array([*q, zz - r * 0.6]), v + [0, 0, 0.8], (r * 2.0, r * 2.3), 0.004, 4, _shade(c["cord"], 0.1, rng), rng)
        m.to_object(f"net_pole_{i + 1}", y.col)
    for k, n in enumerate(c["nets"], 1):
        _hung_net(y, {**c["net"], **n}, lines[n["pole"]], r, f"net_drying_{k}", y.rng(f"net{k}"))


def _hung_net(y, c, line, r, name, rng):
    """A net over a pole: gathered in folds, one side longer than the other,
    floats along one edge, stone sinkers along the other."""
    a, b = line[0], line[-1]
    L = float(np.linalg.norm((b - a)[:2]))
    u = np.array([*(b - a)[:2], 0.0]) / L
    v = np.array([-u[1], u[0], 0.0]) * c.get("side", 1)
    S = (line[:, :2] - a[:2]) @ u[:2]
    s0, s1, drops = c["from"], c["to"], c["drop"]
    fold, hem = _wave(rng, n=4, lo=0.18, hi=0.5), _wave(rng, n=4, lo=0.3, hi=1.1)

    def at(s, t):                                    # t: -1 one hem, 0 on the pole, 1 the other hem
        q, front = abs(t), t > 0
        x = s0 + (s1 - s0) * s
        mid = np.array([np.interp(x, S, line[:, k]) for k in range(3)])
        out = (r + 0.012) * min(1.0, q * 9) + c["splay"] * q + c["folds"] * min(1.0, q * 5) * (1 + fold((x * 1.6, q * 0.35 + 5 * front))) / 2
        p = mid + u * c["slack"] * q * fold((s * 2 + 7, q * 0.5)) + v * out * (1 if front else -1)
        z = mid[2] + r * 0.9 - drops[front] * (1 + 0.1 * hem((s * 3, 9.0 * front))) * q
        return np.array([p[0], p[1], max(z, y.ground(p[:2]) + 0.03)])
    m = _Mesh()
    m.mat = "twine"
    nx, nt = int((s1 - s0) * c["full"] / c["mesh"]), int(sum(drops) / c["mesh"])
    f = drops[0] / sum(drops)
    T = [(j / nt - f) / (f if j / nt < f else 1 - f) for j in range(nt + 1)]
    G = [[at(i / nx, t) for t in T] for i in range(nx + 1)]
    for odd in (0, 1):                               # diamond meshes: strands that zigzag from hem to hem
        for i in range(odd, nx + 1, 2):
            for d in (-1, 1):
                tube(m, [G[min(max(i + (d if j % 2 else 0), 0), nx)][j] for j in range(nt + 1)], c["twine"], 3, _shade(c["color"], 0.06, rng))
    for j, kind in ((0, "float"), (nt, "sinker")):
        E = np.array([G[i][j] for i in range(nx + 1)])
        m.mat = "twine"
        tube(m, E, c["rope"], 5, _shade(c["color"], 0.1, rng))
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))])
        for d in np.arange(c[kind + "_step"] / 2, run[-1], c[kind + "_step"]):
            p, e = (np.array([np.interp(q, run, E[:, k]) for k in range(3)]) for q in (d, d + 0.01))
            e = (e - p) / max(np.linalg.norm(e - p), 1e-6)
            if kind == "float":
                m.mat = "wood"
                tube(m, [p - e * 0.028, p - e * 0.018, p + e * 0.018, p + e * 0.028], [0.012, 0.022, 0.022, 0.012], 8, _shade(c["float_color"], 0.15, rng))
            else:
                m.mat = "basalt"
                q = p + [0, 0, 0.012]
                tube(m, [q, q - [0, 0, 0.012], q - [0, 0, 0.03], q - [0, 0, 0.04]], [0.007, 0.018, 0.016, 0.006], 7, _shade((0.13, 0.13, 0.135), 0.2, rng))
    m.to_object(name, y.col)


def _straw(y):
    """Old straw on the pen's floor, thicker where the animal lies."""
    c, rng = y.c["straw"], y.rng("straw")
    P = _ccw(c["points"] if "points" in c else y.marks["pen_straw"]["points"])
    m, spots = _Mesh(), []
    lie, tries = np.array(c["lies_at"], float), 0
    while len(spots) < c["count"] and tries < 40 * c["count"]:
        tries += 1
        if rng.random() < c["bed"]:
            a, r = rng.uniform(0, 2 * math.pi), c["bed_radius"] * math.sqrt(rng.random())
            p, h = lie + r * np.array([math.cos(a), math.sin(a)]), rng.uniform(0.006, c["lift"] * (2.2 - 1.2 * r / c["bed_radius"]))
        else:
            p, h = np.array([rng.uniform(P[:, k].min(), P[:, k].max()) for k in (0, 1)]), rng.uniform(0.004, c["lift"])
        if _inside(P, p[None])[0] and courtyard._wall_clear(y.segs, p[None])[0] > c["length"][1] / 2 + 0.04 and _dist(P, p[None])[0] > 0.04:
            spots.append((p, y.ground(p) + h))
    yard._stalks(m, y, spots, c, rng)
    m.to_object("pen_straw", y.col)


# ---------------------------------------------------------------- stains

def _on_slabs(slabs, step=0.02):
    """Points in a close grid just above every doorstep, a list for each."""
    bm = bmesh.new()
    bm.from_mesh(slabs.data)
    left, out = set(bm.verts), []
    while left:
        todo = [left.pop()]
        one = []
        while todo:
            v = todo.pop()
            one.append(v.co.copy())
            for k in v.link_edges:
                w = k.other_vert(v)
                if w in left:
                    left.remove(w)
                    todo.append(w)
        lo, hi = ([f(p[k] for p in one) for k in (0, 1)] for f in (min, max))
        out.append([Vector((x, y, 1.0)) for x in np.arange(lo[0] + step / 2, hi[0], step) for y in np.arange(lo[1] + step / 2, hi[1], step)])
    bm.free()
    steps = tree([slabs])
    return [P for P in ([p for p in P if steps.ray_cast(p, Vector((0, 0, -1)), 1.5)[0]] for P in out) if P]


def _near_part(mesh, bm, flat, spots, ring):
    """The faces round the doorsteps and their neighbours, and all the others,
    as two meshes."""
    hit = {flat.ray_cast(p + Vector((dx, dy, 0)), Vector((0, 0, -1)), 1.5)[2] for slab in spots for p in slab for dx, dy in ((0, 0), *ring[-12:])} - {None}
    near = {f.index for i in hit for v in bm.faces[i].verts for f in v.link_faces}
    bm.free()
    parts = []
    for keep in (True, False):
        b = bmesh.new()
        b.from_mesh(mesh)
        bmesh.ops.delete(b, geom=[f for f in b.faces if (f.index in near) != keep], context="FACES")
        b.faces.ensure_lookup_table()
        parts.append(b)
    return parts


def _joined(bm, rest):
    """The two parts sewn together again along their common edge."""
    me = bpy.data.meshes.new("near_part")
    bm.to_mesh(me)
    bm.free()
    rest.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(rest, verts=[v for v in rest.verts if v.is_boundary], dist=1e-6)
    return rest


def clear_steps(c):
    """Beaten earth and room floor are pressed down under the doorsteps, so
    neither shows through a slab. Close around a slab ("rim": how wide, how
    far under its edge) they stay below its upper edge, which so reads as one
    clean line. Returns how far each was lowered."""
    steps = tree([bpy.data.objects["wall_stones_thresholds"]])
    e, out = c["edge"], {}
    wide, under = c.get("rim", (0.0, 0.0))
    ring = [(wide * k * math.cos(a), wide * k * math.sin(a)) for k in (0.35, 0.7, 1.0) for a in np.arange(12) * math.pi / 6] if wide else []
    spots = _on_slabs(bpy.data.objects["wall_stones_thresholds"])
    for name in ("yard_earth", "room_floors"):
        o = bpy.data.objects[name]
        most = 0.0
        bm = bmesh.new()                             # long triangles would bridge a slab: cut them finer there first
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        flat = BVHTree.FromBMesh(bm)
        rest = None
        if len(bm.faces) > 60000:                    # every cut walks the whole mesh: lay the far part aside
            bm, rest = _near_part(o.data, bm, flat, spots, ring)
            flat = BVHTree.FromBMesh(bm)
        for slab in spots:                           # a square grid of cuts through every face under this slab
            hit = {flat.ray_cast(p + Vector((dx, dy, 0)), Vector((0, 0, -1)), 1.5)[2] for p in slab for dx, dy in ((0, 0), *ring[-12:])} - {None}
            if not hit:
                continue
            geom = {x for i in hit for x in (bm.faces[i], *bm.faces[i].edges, *bm.faces[i].verts)}
            for k in (0, 1):
                lo, hi = min(p[k] for p in slab) - e - wide, max(p[k] for p in slab) + e + wide
                for q in np.linspace(lo, hi, math.ceil((hi - lo) / c["fine"]) + 1):
                    at, n = Vector((0, 0, 0)), Vector((0, 0, 0))
                    at[k], n[k] = q, 1.0
                    geom = set(bmesh.ops.bisect_plane(bm, geom=list(geom), dist=1e-6, plane_co=at, plane_no=n)["geom"])
            bm.faces.ensure_lookup_table()
            flat = BVHTree.FromBMesh(bm)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        if rest:
            bm = _joined(bm, rest)
        bm.to_mesh(o.data)
        bm.free()
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            tops = [steps.ray_cast(Vector((p.x + dx, p.y + dy, p.z + 0.5)), Vector((0, 0, -1)), 1.0)[0] for dx, dy in ((0, 0), (e, 0), (-e, 0), (0, e), (0, -e))]
            if None in tops:                         # beside a slab, or on its very edge
                near = [q.z for dx, dy in ring if (q := steps.ray_cast(Vector((p.x + dx, p.y + dy, p.z + 0.5)), Vector((0, 0, -1)), 1.0)[0]) is not None]
                if not near:
                    continue
                low = max(near) - under
            else:
                low = min(q.z for q in tops) - c["below"]
            if p.z > low:
                most = max(most, p.z - low)
                v.co.z -= p.z - low
        out[name] = round(most, 3)
        o.data.update()
    return out


def stains(params):
    """Soot, damp and trodden ways, each from the thing that made it: the
    oven, the hearth, the lamp in its niche, the water jar, the paths. The
    house's own extra marks (grime.marks) come on top."""
    g, k = params["materials"]["grime"], params["materials"]["grime"]["make"]
    M = {m["id"]: m for m in params["marks"]}
    out = []
    others = list(enumerate(params["yard"].get("second_households", []), 2))
    if "tabun" not in M:                             # a level without an oven
        g["oven_at"], g["oven_sides"] = [999.0, 999.0], []
    for name, o in [*([("tabun", params["yard"]["oven"])] if "tabun" in M else []), *((f"tabun_{i}", {**params["yard"]["oven"], **s.get("oven", {})}) for i, s in others if f"tabun_{i}" in M)]:
        at, a = np.array(M[name]["at"], float), math.radians(o["mouth_deg"])
        if name == "tabun":
            g["oven_at"] = [float(x) for x in at]
        near = min(params["walls"], key=lambda w: _wall_far(w, at))
        out.append(dict(k["oven_wall"], at=_foot(near, at)))
        if k.get("soot_stays_in"):                   # soot does not come through a wall to its other face
            out[-1]["sides"] = _sides(params["walls"], at, k["soot_stays_in"])
            if name == "tabun":
                g["oven_sides"] = out[-1]["sides"]
        r = o["radius"]
        out.append(dict(k["oven_mouth"], at=[float(at[0] + r * math.cos(a)), float(at[1] + r * math.sin(a))]))
    rooms = {q["id"]: np.array(q["outline"], float) for q in params["roofs"]["rooms"]}
    box = lambda P: [float(P[:, 0].min()), float(P[:, 0].max()), float(P[:, 1].min()), float(P[:, 1].max())]
    for it in params["home"]["items"] if "home" in params else ():
        if it["model"] == "hearth":
            out.append(dict(k["hearth"], at=it["at"], box=box(rooms[it["room"]])))
    for h in params["hollows"]["items"]:
        if "lamp" in h:
            w = next(q for q in params["walls"] if q["id"] == h["wall"])
            s = _foot(w, np.array(h["at"], float))
            n = np.array(h["at"], float) - s
            n /= np.linalg.norm(n)
            p = [float(x) for x in np.array(s) + n * (params["walls_default"]["thickness"] / 2 - 0.03)]
            out.append(dict(k["lamp"], at=p, z=[h["z"] + h["size"][1] * 0.6, h["z"] + 1.0], box=[p[0] - 0.6, p[0] + 0.6, p[1] - 0.6, p[1] + 0.6]))
    for name in ["water_jar", *(f"water_jar_{i}" for i, _ in others)]:
        if name in M:
            out.append(dict(k["jar"], at=M[name]["at"]))
    for line in params["yard"]["paths"]["lines"]:
        out.append(dict(k["trodden"], line=line))
    g["stains"] = out + g.get("marks", [])


def _sides(walls, p, near):
    """For each wall closer than 'near' to p: [nx, ny, c], so that a point q
    is on p's side of the wall's middle line where nx*x + ny*y > c."""
    out = []
    for w in walls:
        f = np.array(_foot(w, p))
        if 0 < np.linalg.norm(p - f) < near:
            a, b = np.array(w["a"], float), np.array(w["b"], float)
            n = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
            n = n if (p - a) @ n > 0 else -n
            out.append([float(n[0]), float(n[1]), float(a @ n)])
    return out


def _foot(w, p):
    a, b = np.array(w["a"], float), np.array(w["b"], float)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return [float(x) for x in a + (b - a) * t]


def _wall_far(w, p):
    return float(np.linalg.norm(np.array(_foot(w, p)) - p))
