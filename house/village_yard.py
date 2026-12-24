"""Yards of the ordinary village houses (stage 5) and the marks that use has
left on them (stage 6). Everything stands where the approved plan's marks put
it. The oven, mill, jar and brushwood are Hanan's (yard.py)."""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import checks, courtyard, yard
from .walls import _StoneMesh, _make_prototypes
from .roofs import _Mesh, _ccw, _dist, _inside, _shade, _wave
from .shade import _loop_tie
from .village import _pole, tree


def build(params, segs, collection, seed):
    y = yard._Yard(params, segs, collection, seed)
    n = _earth(y)
    yard._oven(y)
    if "mill" in y.marks:
        yard._mill(y)
    if "water_jar" in y.marks:
        yard._water_jar(y)
    yard._brushwood(y)
    if "rails" in y.c:
        _rails(y)
    if "straw" in y.c:
        _straw(y)
    return {"cobbles": n, "yard": y}


def _earth(y):
    """Trodden earth over the yard and the outhouse, with a few flat stones
    pressed in where it is walked on most."""
    c = y.c
    m = _Mesh()
    m.mat = "earth"
    rng = y.rng("earth")
    yards = [_ccw(k["outline"]) for k in y.params["courtyards"]]
    for poly in yards:
        courtyard._earth(m, poly, dict(c["ground"], z=0.0, noise=1.0, _rng=rng), y.ground)
    m.to_object("yard_earth", y.col)

    q, rng = c["cobbles"], y.rng("cobbles")
    protos = _make_prototypes(q["prototypes"], y.params["court"]["cobbles"]["shape"], rng)
    keep = [("circle", k["at"], k["r"] + 0.03) for k in y.marks.values() if k.get("shape") == "circle" and k.get("block")]
    keep += [("poly", np.array(checks.stair_poly(s))) for s in y.params["stairs"]]
    keep += [("poly", np.array(checks.ladder_poly(s))) for s in y.params["ladders"]]
    thin = _wave(rng, n=3, lo=0.5, hi=1.6)
    jar = np.array(y.marks["water_jar"]["at"]) if "water_jar" in y.marks else np.array([99.0, 99.0])

    def mask(P):
        near = np.linalg.norm(P - jar, axis=1) < q["jar_reach"]
        return ((y.worn(P) > 0.5) | near) & (np.array([thin(p) for p in P]) < q["cover"])
    sm = _StoneMesh()
    n = courtyard._cobbles(sm, yards[0], "yard", dict(q, earth_patch=9.0, thin_courts=[], mask=mask, ground=y.ground), y.segs, keep, rng, protos)
    yard._ring(y, sm, protos)
    if "water_jar" in y.marks:
        yard._chocks(y, sm, protos, y.rng("pebbles"))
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


def _straw(y):
    """Old straw on the pen's floor, thicker where the animal lies."""
    c, rng = y.c["straw"], y.rng("straw")
    P = _ccw(y.marks["pen_straw"]["points"])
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

def clear_steps(c):
    """Beaten earth and room floor are pressed down under the doorsteps, so
    neither shows through a slab. Returns how far each was lowered."""
    steps = tree([bpy.data.objects["wall_stones_thresholds"]])
    e, out = c["edge"], {}
    for name in ("yard_earth", "room_floors"):
        o = bpy.data.objects[name]
        most = 0.0
        bm = bmesh.new()                             # long triangles would bridge a slab: cut them finer there first
        bm.from_mesh(o.data)
        for _ in range(6):
            long = [k for k in bm.edges if k.calc_length() > c["fine"] and any(
                steps.ray_cast(k.verts[0].co.lerp(k.verts[1].co, t) + Vector((0, 0, 0.5)), Vector((0, 0, -1)), 1.0)[0] for t in (0.1, 0.3, 0.5, 0.7, 0.9))]
            if not long:
                break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(o.data)
        bm.free()
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            tops = [steps.ray_cast(Vector((p.x + dx, p.y + dy, p.z + 0.5)), Vector((0, 0, -1)), 1.0)[0] for dx, dy in ((0, 0), (e, 0), (-e, 0), (0, e), (0, -e))]
            if None in tops:
                continue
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
    at, a = np.array(M["tabun"]["at"], float), math.radians(params["yard"]["oven"]["mouth_deg"])
    g["oven_at"] = [float(x) for x in at]
    near = min(params["walls"], key=lambda w: _wall_far(w, at))
    foot = _foot(near, at)
    out.append(dict(k["oven_wall"], at=foot))
    r = params["yard"]["oven"]["radius"]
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
    if "water_jar" in M:
        out.append(dict(k["jar"], at=M["water_jar"]["at"]))
    for line in params["yard"]["paths"]["lines"]:
        out.append(dict(k["trodden"], line=line))
    g["stains"] = out + g.get("marks", [])


def _foot(w, p):
    a, b = np.array(w["a"], float), np.array(w["b"], float)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return [float(x) for x in a + (b - a) * t]


def _wall_far(w, p):
    return float(np.linalg.norm(np.array(_foot(w, p)) - p))
