"""Look at a finished house from every side: outside from eight directions at
eye height and from above, straight down, along the foot of every wall, the
yard at eye height and close to the ground, every room corner with the roof
on, up at the beams, down at the floor, up the steps, over the roof, and
close to every joint, opening, thing and repair. The places follow from the
house's own plan, so one command does it for any preset:

    build_house.py -- --preset NAME --stage 7 --look-round [--views out,room,...]

The single pictures go to a folder of their own outside
the repository; numbered contact sheets are written to the house's renders."""

import json
import math
import os
import re
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import levels, render, sheet

EYE = 1.65


def _visible(scene):
    """What is hidden in pictures is hidden from the measuring rays too."""
    for c in scene.collection.children:
        c.hide_viewport = c.hide_render
    for o in scene.objects:
        o.hide_viewport = o.hide_render
    bpy.context.view_layer.update()


class _Rays:
    """One search tree over everything that shows, with whose each face is."""

    def __init__(self, scene):
        deps = bpy.context.evaluated_depsgraph_get()
        V, F, whose, self.objs, n = [], [], [], [], 0
        for o in scene.objects:
            if o.type != "MESH" or not o.visible_get():
                continue
            e = o.evaluated_get(deps)
            me = e.to_mesh()
            v, tri = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32)
            me.vertices.foreach_get("co", v)
            me.loop_triangles.foreach_get("vertices", tri)
            M = np.array(e.matrix_world)
            V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            F.append(tri.reshape(-1, 3) + n)
            whose.append(np.full(len(F[-1]), len(self.objs), np.int32))
            self.objs.append(o)
            n += len(V[-1])
            e.to_mesh_clear()
        self.whose = np.concatenate(whose)
        self.tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)

    def far(self, a, b, reach=None):
        """How far one sees from a toward b, and what is met."""
        d = Vector(b) - Vector(a)
        L = reach or d.length
        h = self.tree.ray_cast(Vector(a), d.normalized(), L)
        return (h[3], self.objs[self.whose[h[2]]]) if h[0] is not None else (L, None)

    def free(self, p, r=0.13):
        """Room for a camera here."""
        return all(self.far(p, Vector(p) + Vector(d) * r)[1] is None
                   for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)))

    def seen(self, p, V, name):
        """Share of a thing's points in plain sight."""
        n = 0
        for q in V:
            d, o = self.far(p, q)
            n += o is None or o.name == name or d > (Vector(q) - Vector(p)).length - 0.03
        return n / len(V)


def _inset(P, d):
    """An outline's corners, each moved inward along its bisector."""
    P = np.array(P, float)
    x, y = P[:, 0], P[:, 1]
    turn = 1 if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0 else -1
    out = []
    for i in range(len(P)):
        a, b = P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        n = turn * (np.array([-a[1], a[0]]) + np.array([-b[1], b[0]]))
        if np.linalg.norm(n) > 0.3:
            out.append(P[i] + n / np.linalg.norm(n) * d / max(0.45, np.linalg.norm(n) / 2))
    return out


def _bounds(objs):
    V = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in objs])
    return V.min(0), V.max(0)


def _around(rays, c, size, name=None, V=None, prefer=None):
    """The clearest place to look at a thing from close by."""
    best = None
    far = max(0.55, size * 1.9)
    for tilt in (28, 52, 8):
        for k in range(12):
            a, t = math.radians(k * 30 + 10), math.radians(tilt)
            for f in (1.0, 0.7):
                p = Vector(c) + Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))) * far * f
                if p.z < 0.12 or not rays.free(p, 0.1):
                    continue
                s = rays.seen(p, V, name) if V is not None else rays.far(p, c)[0] / (far * f)
                s += (0.1 if tilt == 28 else 0.0) + (0.06 if f == 1.0 else 0.0)
                if best is None or s > best[0]:
                    best = (s, p)
    return best[1] if best else None


def places(p, segs, scene, rays, views=()):
    """[(group, label, location, target, lens, light)], from the house's plan."""
    out = []
    want = lambda g: not views or g in views
    W = np.array([q for w in segs for q in (w.a, w.b)], float)
    lo, hi = W.min(0), W.max(0)
    c, half = (lo + hi) / 2, (hi - lo) / 2
    add = lambda g, label, at, to, lens=24, lamp=False: out.append((g, label, tuple(map(float, at)), tuple(map(float, to)), lens, lamp))
    for k, d in enumerate(("east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east")):
        a = math.radians(45 * k)
        u = np.array([math.cos(a), math.sin(a)])
        r = abs(u[0]) * half[0] + abs(u[1]) * half[1]
        add("out", d, (*(c + u * (r + 4.2)), EYE), (*c, 1.3), 22)
        add("above", d, (*(c + u * (r + 5.0)), 7.5), (*c, 0.8), 26)
    add("above", "straight down", (*c, 17.0), (c[0], c[1] + 0.01, 0), 40 * 9 / (2 * max(half) + 1.5))
    t = {w.id: w.thickness / 2 for w in segs}
    for w in segs:
        for side in (-1, 1):
            for end in (0, 1) if w.length > 4 else (0,):
                s = [0.12, 0.62] if not end else [0.88, 0.38]
                a = w.point(w.length * s[0], side * (t[w.id] + 0.55))
                b = w.point(w.length * s[1], side * t[w.id])
                add("foot", f"{w.id} {'+-'[side < 0]}", (*a, 0.35), (*b, 0.12), 20, True)
                add("wall", f"{w.id} {'+-'[side < 0]}", (*w.point(w.length * s[0], side * (t[w.id] + 0.9)), 1.6), (*b, 1.3), 18, True)
    for co in p["courtyards"]:
        mid = np.array(co["outline"], float).mean(0)
        for i, q in enumerate(_inset(co["outline"], 0.75)):
            for z, to in ((EYE, 0.6), (0.5, 0.5)):
                add("yard", f"{co['id']} corner {i + 1}, {z} m", (*q, z), (*(q + (mid - q) * 1.4), to), 17)
    for r in p["roofs"]["rooms"]:
        P = np.array(r["outline"], float)
        mid = P.mean(0)
        for i, q in enumerate(_inset(P, 0.62)):
            add("room", f"{r['id']} corner {i + 1}", (*q, 1.6), (*(q + (mid - q) * 1.6), 0.7), 16, True)
            add("beams", f"{r['id']} corner {i + 1}", (*q, 1.1), (*(mid + (mid - q) * 0.2), 2.4), 16, True)
            add("floor", f"{r['id']} part {i + 1}", (*(mid + (q - mid) * 0.5), 2.0), (*(mid + (q - mid) * 0.55), 0), 15, True)
        for i, q in enumerate(_inset(P, 0.5)):
            add("roof", f"{r['id']} corner {i + 1}", (*q, 4.35), (*(q + (mid - q) * 1.5), 2.8), 18)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            n = (a + b) / 2 - mid
            add("roof", f"{r['id']} edge {i + 1}", (*((a + b) / 2 + n / np.linalg.norm(n) * 2.2), 4.0), (*((a + b) / 2), 2.7), 24)
    groups = {}
    for o in scene.objects:
        m = re.match(r"(wall_stones_stair_?\w*|ladder_[a-z_]+)", o.name)
        if m and o.type == "MESH" and not o.hide_render and "low" not in o.name:
            groups.setdefault(m[1], []).append(o)
    for g, objs in groups.items():
        a, b = _bounds(objs)
        m, s = (a + b) / 2, (b - a).max()
        for k in range(8):
            q = math.radians(45 * k + 20)
            for z in (EYE, 3.9):
                at = (m[0] + math.cos(q) * (0.9 + s * 0.45), m[1] + math.sin(q) * (0.9 + s * 0.45), z)
                add("steps", f"{g} {k + 1}, {z} m", at, (*m[:2], m[2] * 0.9), 20)
    for w in segs:
        for op in w.openings:
            z, s = op.sill + op.height / 2, (op.lo + op.hi) / 2
            for side in (-1, 1):
                for sh, dz in ((-0.55, 0.15), (0.5, -0.3)):
                    add("openings", f"{op.id} {'+-'[side < 0]}", (*w.point(s + sh, side * (t[w.id] + 1.05)), max(0.4, z + dz)), (*w.point(s, 0), z), 20, True)
                if op.sill < 0.05:
                    add("openings", f"{op.id} foot", (*w.point(s, side * (t[w.id] + 0.6)), 0.75), (*w.point(s, 0), 0.05), 22, True)
                    add("openings", f"{op.id} head", (*w.point(s, side * (t[w.id] + 0.7)), 1.2), (*w.point(s, 0), op.height), 22, True)
    ends = []
    for w in segs if want("joints") else ():              # where walls meet or end
        for q in (w.a, w.b):
            if all(math.dist(q, e) > 0.45 for e in ends):
                ends.append(tuple(q))
                for z, dz in ((0.7, -0.1), (1.9, 0.1)):
                    for k in (0, 1):
                        best = None
                        for j in range(12):
                            a = math.radians(30 * j + 15)
                            if best and k and abs((a - best_a + math.pi) % (2 * math.pi) - math.pi) < 1.8:
                                continue
                            at = (q[0] + 1.25 * math.cos(a), q[1] + 1.25 * math.sin(a), z)
                            d = rays.far(at, (*q, z + dz))[0] if rays.free(at) else 0
                            if best is None or d > best[0] + 0.05:
                                best = (d, a, at)
                        if k == 0:
                            best_a = best[1]
                            first = best
                        elif abs((best[1] - first[1] + math.pi) % (2 * math.pi) - math.pi) < 1.0:
                            continue
                        add("joints", f"at {q[0]:.1f}, {q[1]:.1f}, {z} m", best[2], (*q, z + dz), 20, True)
    sw = p["stone_walls"]
    W_ = {w.id: w for w in segs}
    fix = [(sw[k]["wall"], sw[k].get("side", 1), np.array(sw[k]["outline"]).mean(0), k) for k in ("patch", "smear") if k in sw]
    fix += [(q["wall"], sd, (sum(q["s"]) / 2, sum(q["z"]) / 2), "relaid") for q in sw.get("relaid", ()) for sd in (-1, 1)]
    for wid, sd, (s, z), k in fix:
        w = W_[wid]
        for dx in (-0.8, 0.8):
            add("repairs", f"{k} on {wid}", (*w.point(s + dx, sd * (t[wid] + 1.5)), max(0.5, z + 0.2)), (*w.point(s, sd * t[wid]), z), 22, True)
    if not want("things"):
        return out
    for o in sorted((o for o in scene.objects if o.type == "MESH" and not o.hide_render and "model" in o and not o.name.startswith("level2:") or o.name in p.get("look_round", {}).get("also", ())), key=lambda o: o.name):
        V = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        V = V[:: max(1, len(V) // 24)]
        a, b = V.min(0), V.max(0)
        at = _around(rays, (a + b) / 2, float((b - a).max()), o.name, V)
        if at is None:
            print(f"[look] no clear place to see {o.name} from")
            continue
        add("things", o.name.replace("_", " "), at, (a + b) / 2, 28, o.get("room") not in ("yard", "roof"))
    yard = bpy.data.collections.get("yard")
    for o in yard.objects if yard else ():
        a, b = _bounds([o])
        if (b - a).max() < 2.6:
            V = np.array([o.matrix_world @ v.co for v in o.data.vertices])
            at = _around(rays, (a + b) / 2, float((b - a).max()), o.name, V[:: max(1, len(V) // 24)])
            if at is not None:
                add("things", o.name.replace("_", " "), at, (a + b) / 2, 28)
    return out


def _settle(rays, at, to, room):
    """A place inside a wall or a thing moves toward what it looks at."""
    a, b = Vector(at), Vector(to)
    for k in range(12):
        q = a.lerp(b, k * 0.05)
        if rays.free(q, room):
            return q
    return None


def run(root, out, name, stage, views, show):
    p, segs = sheet._load(root, name)
    cfg = p["render"]["look_round"]
    ps = p.get("preset", {})
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root, f"{ps.get('blend', 'peters_house')}_stage{stage}.blend"))
    scene = bpy.context.scene
    levels.bring(root, name, stage, scene)
    render.setup_eevee_preview(scene, dict(p["render"]["preview"], samples=cfg["samples"]), keep_materials=stage >= 6)
    _visible(scene)
    rays = _Rays(scene)
    t0 = time.time()
    all_ = places(p, segs, scene, rays, views)
    if views:
        all_ = [q for q in all_ if q[0] in views]
    print(f"[look] {len(all_)} places found in {time.time() - t0:.0f} s", flush=True)
    folder = os.path.join(os.path.expandvars(cfg["folder"]), name)
    os.makedirs(folder, exist_ok=True)
    lamp = bpy.data.objects.new("look_lamp", bpy.data.lights.new("look_lamp", "POINT"))
    lamp.data.energy, lamp.data.shadow_soft_size = cfg["lamp"], 0.25
    scene.collection.objects.link(lamp)
    w, h = cfg["resolution"]
    scene.render.image_settings.file_format = "PNG"
    groups, shut = {}, []
    for i, (g, label, at, to, lens, lit) in enumerate(all_):
        q = _settle(rays, at, to, 0.08 if g == "things" else 0.13)
        if q is None:
            shut.append(label)
            continue
        cam = render.look_camera(scene, "cam_look", {"location": q, "target": to, "lens": lens})
        inside = lit and any(_in(r["outline"], q) for r in p["roofs"]["rooms"]) and q.z < 2.4
        lamp.hide_render = not lit
        lamp.data.energy = cfg["lamp"] * (1.0 if inside else 0.35)
        lamp.location = q + Vector((0, 0, 0.12))
        L = groups.setdefault(g, [])
        scene.view_settings.exposure = cfg["exposure"]
        text = sheet._overlay(scene, cam, f"{len(L) + 1}. {label}", (0.015, 0.97), 0.045, [w, h], True)
        if cam.data.type != "ORTHO":             # the label close to the lens, in front of everything
            k = 0.07 / -text.location.z
            text.location, text.scale = text.location * k, (k,) * 3
        path = os.path.join(folder, f"{g}_{len(L) + 1:03d}.png")
        render.render_view(scene, cam, [w, h], path, shadows=True)
        bpy.data.objects.remove(text)
        L.append((path, label, tuple(round(x, 2) for x in q)))
    print(f"[look] {name}: {sum(map(len, groups.values()))} places: " + ", ".join(f"{k} {len(v)}" for k, v in groups.items()))
    if shut:
        print(f"[look] walled in, not taken: {shut}")
    with open(os.path.join(folder, "places.json"), "w", encoding="utf-8") as f:
        json.dump({k: [(b, c) for _, b, c in v] for k, v in groups.items()}, f, indent=1)
    n = cfg["columns"] * cfg["rows"]
    for g, L in groups.items():
        for k in range(0, len(L), n):
            sheet.join([q for q, _, _ in L[k:k + n]], cfg["columns"], 6, os.path.join(out, ps.get("renders", ""), f"look_{name}_{g}_{k // n + 1}.jpg"))


def _in(P, q):
    n, P = False, [tuple(a) for a in P]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > q[1]) != (y1 > q[1]) and q[0] < (x1 - x0) * (q[1] - y0) / (y1 - y0) + x0:
            n = not n
    return n
