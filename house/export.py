"""Stage 9: export to Unreal.

Every part of the house is rebuilt as its own clean mesh in an "export"
collection, then written to export/<name>.fbx with its collision:

  walls      one low-poly mesh per building block (the stage 1 boxes), with
             colour, roughness and normal maps baked from the high-detail
             stone walls (selected-to-active in Cycles)
  rooms      each room's floor, and the storeroom's stone shelf
  roofs      one per roof, plus the central room's dug-through variant, and the
             roof hatch's frame, lid and ladder
  doors      the closures of each doorway (plank door, curtain, mat), and
             each window's board shutter on its own, turning on its hinge
  courtyard  the paving, oven, loom, drying rack, fig tree, pen and stairs
  setting    terrain, lanes, shore, boulders, jetty, boat and awning
  props      each Stage 7 model once; where each copy stands is in the
             manifest (export/manifest.json)

Every mesh has its pivot at the centre of its base, no object transform,
and is written in centimetres (FBX unit = 1 cm, vertices in cm), Z up.
Collision shapes are convex meshes named UCX_<mesh>_NN in the same file,
which Unreal's FBX importer turns into simple collision. Every part also
carries a custom property 'physics' = 'movable' or 'static' (DECISIONS D62).

UVs: everything except the low-poly walls uses the tileable maps baked in
Stage 6, so its UVs are world-aligned box projections scaled to the maps'
tile size; wood faces have V along the grain (the piece's long axis).
Sizes and choices come from params["export"].
"""

import json
import math
import os
import re
import shutil

import bmesh
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.geometry import tessellate_polygon

from . import hatch, materials, stairs
from .roofs import _inside, _subtract, heights as roof_heights
from .walls import _add_box, wall_pieces

CM = 100.0


# ------------------------------------------------------------ mesh helpers

def _arr(seq, attr, n, k):
    a = np.empty(n * k, np.float64 if attr in ("co", "normal", "vector", "uv") else np.int64)
    seq.foreach_get(attr, a)
    return a.reshape(n, k) if k > 1 else a


def _co(me):
    return _arr(me.vertices, "co", len(me.vertices), 3)


def _loop_poly(me):
    """Polygon index of every loop, and each loop's vertex."""
    P = len(me.polygons)
    start = _arr(me.polygons, "loop_start", P, 1)
    tot = _arr(me.polygons, "loop_total", P, 1)
    order = np.argsort(start)
    pidx = np.repeat(order, tot[order])
    lv = _arr(me.loops, "vertex_index", len(me.loops), 1)
    return pidx, lv


def tile_uvs(me, params):
    """World-aligned box-projected UVs in units of each material's bake
    tile, so the Stage 6 tileable maps land at their true size. Faces of
    grained materials (wood, timber) get V along the 'grain' attribute,
    which is how their baked tiles run."""
    if not me.polygons:
        return
    cfg = params["materials"]
    rec, t0 = cfg["recipes"], cfg["bake"]["tile"]
    names = [m.name[4:] if m and m.name.startswith("mat_") else "" for m in me.materials] or [""]
    tiles = np.array([rec.get(n, {}).get("tile", t0) for n in names], float)
    grained = np.array([bool(rec.get(n, {}).get("grain")) for n in names])
    pidx, lv = _loop_poly(me)
    P = _co(me)[lv]
    n = _arr(me.polygons, "normal", len(me.polygons), 3)[pidx]
    mi = _arr(me.polygons, "material_index", len(me.polygons), 1)[pidx].clip(0, len(names) - 1)
    ax = np.argmax(np.abs(n), 1)
    U, V = np.zeros_like(P), np.zeros_like(P)
    U[ax == 2], V[ax == 2] = (1, 0, 0), (0, 1, 0)
    U[ax == 0], V[ax == 0] = (0, 1, 0), (0, 0, 1)
    U[ax == 1], V[ax == 1] = (1, 0, 0), (0, 0, 1)
    ga = me.attributes.get("grain")
    if ga is not None and grained.any():
        g = _arr(ga.data, "vector", len(me.vertices), 3)[lv]
        g = g - n * np.sum(g * n, 1)[:, None]
        L = np.linalg.norm(g, axis=1)
        ok = grained[mi] & (L > 0.3)
        V[ok] = g[ok] / L[ok, None]
        U[ok] = np.cross(n[ok], V[ok])
    t = tiles[mi]
    uv = np.stack([np.sum(P * U, 1) / t, np.sum(P * V, 1) / t], 1)
    layer = me.uv_layers.get("UVMap")
    if layer is None:
        layer = me.uv_layers.new(name="UVMap")
    else:                              # woven things brought their own
        own = np.array([bool(rec.get(n, {}).get("weave")) for n in names])[mi]
        uv[own] = _arr(layer.data, "uv", len(me.loops), 2)[own]
    layer.data.foreach_set("uv", uv.astype(np.float32).ravel())


def _islands(me, faces=None):
    """Connected pieces: a piece id for every face (union-find on verts)."""
    parent = list(range(len(me.vertices)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for f in me.polygons:
        vs = f.vertices
        r0 = find(vs[0])
        for v in vs[1:]:
            r = find(v)
            if r != r0:
                parent[r] = r0
    return np.array([find(f.vertices[0]) for f in me.polygons])


def _face_points(me, mask):
    """World points of the faces where mask is true (mesh already in world space)."""
    co = _co(me)
    idx = sorted({v for f, k in zip(me.polygons, mask) if k for v in f.vertices})
    return co[idx]


def join_mesh(name, sources, params, uv=True, keep=()):
    """One mesh in world space from (object, face mask or None) sources,
    with material slots merged by material and tile UVs made per source
    (before joining, while each source's grain attribute is to hand).
    Of the paint attributes only those named in keep stay."""
    bm = bmesh.new()
    mats = []
    for obj, mask in sources:
        me = obj.data.copy()
        me.transform(obj.matrix_world)
        if mask is not None:
            tb = bmesh.new()
            tb.from_mesh(me)
            tb.faces.ensure_lookup_table()
            bmesh.ops.delete(tb, geom=[f for f in tb.faces if not mask[f.index]], context="FACES")
            tb.to_mesh(me)
            tb.free()
        if uv:
            tile_uvs(me, params)
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        if remap and me.polygons:
            mi = _arr(me.polygons, "material_index", len(me.polygons), 1)
            me.polygons.foreach_set("material_index", np.array(remap)[mi.clip(0, len(remap) - 1)])
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    for a in [a.name for a in out.attributes if a.name in ("var", "grain", "Col") and a.name not in keep]:
        out.attributes.remove(out.attributes[a])
    return out


def hull_points(pts, max_points=None):
    """Points of a convex hull (optionally thinned to max_points by
    farthest-point sampling over the hull's own vertices)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    keep = np.array([tuple(v.co) for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bm.free()
    if max_points and len(keep) > max_points:
        chosen = [int(np.argmin(keep[:, 2]))]
        d = np.linalg.norm(keep - keep[chosen[0]], axis=1)
        while len(chosen) < max_points:
            i = int(np.argmax(d))
            chosen.append(i)
            d = np.minimum(d, np.linalg.norm(keep - keep[i], axis=1))
        keep = keep[chosen]
    return keep


def _hull_mesh(name, pts):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    dead = [g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=list(set(dead)), context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def _prisms(outline, z0, z1, hole=None):
    """Convex triangular prisms filling a (possibly concave) outline,
    leaving out a hole if there is one."""
    from mathutils import Vector
    loops = [list(outline)] + ([list(hole)] if hole is not None else [])
    tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in lp] for lp in loops])
    pts = [p for lp in loops for p in lp]
    out = []
    for t in tris:
        tri = [pts[i] for i in t]
        out.append(np.array([(x, y, z) for z in (z0, z1) for x, y in tri]))
    return out


def _seg_dist(Q, a, b):
    e = b - a
    t = np.clip(((Q - a) @ e) / (e @ e), 0, 1)
    return np.linalg.norm(Q - (a + t[:, None] * e), axis=1), t


# ------------------------------------------------------------ parts

class Parts:
    """The export set: render meshes (pivot at base) and their collision."""

    def __init__(self, scene):
        self.col = bpy.data.collections.new("export")
        scene.collection.children.link(self.col)
        self.ucx_col = bpy.data.collections.new("export_ucx")
        scene.collection.children.link(self.ucx_col)
        self.list = []

    def add(self, name, mesh, category, physics, ucx=(), note="", pivot=None, link=True):
        co = _co(mesh) if mesh.vertices else np.zeros((1, 3))
        if pivot is None:
            lo, hi = co.min(0), co.max(0)
            pivot = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        mesh.transform(Matrix.Translation(-pivot))
        obj = bpy.data.objects.new(name, mesh)
        obj.location = pivot
        obj["physics"] = physics
        (self.col if link else self.hidden()).objects.link(obj)
        uobjs = []
        for k, pts in enumerate(ucx):
            um = _hull_mesh(f"UCX_{name}_{k:02d}", np.asarray(pts) - pivot)
            uo = bpy.data.objects.new(f"UCX_{name}_{k:02d}", um)
            uo.location = pivot
            self.ucx_col.objects.link(uo)
            uobjs.append(uo)
        self.list.append({"name": name, "obj": obj, "ucx": uobjs, "category": category,
                          "physics": physics, "note": note})
        return obj

    def hidden(self):
        c = bpy.data.collections.get("export_props")
        if c is None:
            c = bpy.data.collections.new("export_props")
            self.col.children.link(c)
            c.hide_render = True
        return c


# ------------------------------------------------------------ walls

def _wall_groups(segs):
    groups = {}
    for w in segs:
        groups.setdefault(w.group, []).append(w)
    return groups


def build_walls(parts, segs, params):
    """Low-poly walls per building block: the stage 1 boxes, unwrapped.
    Collision: one box per wall piece (solid run, above a door, below a window)."""
    out = {}
    for g, ws in sorted(_wall_groups(segs).items()):
        bm = bmesh.new()
        ucx = []
        for w in ws:
            for s0, s1, z0, z1 in wall_pieces(w):
                n0 = len(bm.verts)
                _add_box(bm, w, s0, s1, z0, z1)
                bm.verts.ensure_lookup_table()
                if len(bm.verts) > n0:
                    ucx.append(np.array([tuple(v.co) for v in bm.verts[n0:]]))
        me = bpy.data.meshes.new(f"SM_Walls_{g}")
        bm.to_mesh(me)
        bm.free()
        obj = parts.add(f"SM_Walls_{g}", me, "walls", "static", ucx,
                        note="low-poly, own baked maps")
        out[g] = obj
    return out


def _unwrap(obj, margin):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_walls(scene, wall_objs, params, texdir, tag=""):
    """Bake each low-poly wall block from its high-detail stones, mud core
    and lintels (and the door chinking): base colour (with the Stage 6
    grime), roughness and a DirectX tangent-space normal map."""
    ex = params["export"]["walls"]
    scene.render.engine = "CYCLES"
    materials._gpu(scene)
    scene.cycles.samples = ex["bake_samples"]
    b = scene.render.bake
    b.use_selected_to_active = True
    b.cage_extrusion = ex["cage"]
    b.max_ray_distance = ex["ray"]
    b.margin = ex["margin"]
    b.use_clear = True
    b.normal_space = "TANGENT"
    b.normal_g = "NEG_Y"
    for c in ("walls_stone", "openings"):
        bpy.data.collections[c].hide_render = False
    sizes = {}
    for g, low in wall_objs.items():
        area = sum(p.area for p in low.data.polygons)
        size = 2 ** math.ceil(math.log2(math.sqrt(area / ex["uv_fill"]) * ex["px_per_m"]))
        size = int(min(max(size, ex["min_size"]), ex["max_size"]))
        sizes[g] = (size, area)
        _unwrap(low, ex["margin"] / size)
        highs = [o for o in bpy.data.objects if o.type == "MESH" and
                 (o.name in (f"wall_stones_{g}", f"wall_mud_{g}", f"wall_lintels_{g}") or
                  o.name in ("door_chinking", "wall_stones_door_chinks"))]
        mat = bpy.data.materials.new(f"bake_walls_{g}")
        if hasattr(mat, "use_nodes") and not mat.use_nodes:
            mat.use_nodes = True
        low.data.materials.clear()
        low.data.materials.append(mat)
        maps = {}
        for label, kind, space in materials._MAPS:
            img = bpy.data.images.new(f"T_{tag}Walls_{g}_{label}", size, size, alpha=False)
            img.colorspace_settings.name = space
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = img
            mat.node_tree.nodes.active = node
            for o in bpy.context.view_layer.objects:
                o.select_set(False)
            for o in highs:
                o.hide_render = False
                o.select_set(True)
            low.select_set(True)
            bpy.context.view_layer.objects.active = low
            kw = {"pass_filter": {"COLOR"}} if kind == "DIFFUSE" else {}
            bpy.ops.object.bake(type=kind, **kw)
            path = os.path.join(texdir, f"T_{tag}Walls_{g}_{label}.png")
            img.filepath_raw = path
            img.file_format = "PNG"
            img.save()
            mat.node_tree.nodes.remove(node)
            maps[label] = path
        low.data.materials.clear()
        m = materials.baked_material(f"{tag}Walls_{g}", maps)
        m.name = f"M_{tag}Walls_{g}"
        low.data.materials.append(m)
        print(f"[stage9] baked walls {g}: {size} px over {area:.0f} m2")
    return sizes


# ------------------------------------------------------------ building parts

FLOOR_NOTE = {"earth": "beaten earth", "cobbles": "basalt fieldstones set in earth"}


def build_rooms(parts, params):
    """Each room's floor and any stone shelf; collision: prisms under the
    room's outline up to its walking level."""
    fl = bpy.data.objects["room_floors"]
    ex = params["export"]
    cent = np.array([tuple(p.center) for p in fl.data.polygons])[:, :2]
    for r in params["roofs"]["rooms"]:
        mask = _inside(np.array(r["outline"]), cent)
        me = join_mesh(f"SM_Room_{r['id']}_Floor", [(fl, mask)], params)
        ztop = fl[f"level_{r['id']}"]          # the floor's own walking level
        parts.add(f"SM_Room_{r['id']}_Floor", me, "rooms", "static",
                  _prisms(r["outline"], ztop - ex["slab_depth"], ztop), note=FLOOR_NOTE[fl[f"kind_{r['id']}"]])
    for sh in params["furnish"]["shelves"]:
        me = join_mesh(f"SM_{sh['id']}", [(_obj(f"wall_stones_{sh['id']}"), None), (_obj(f"wall_mud_{sh['id']}"), None)], params)
        parts.add(f"SM_{sh['id']}", me, "rooms", "static", _hulls_per_piece(_obj(f"wall_mud_{sh['id']}"), ex["core_pad"]),
                  note=f"low fieldstone shelf in {sh['room']}")


def _roof_ucx(me, outline, rc, ex, z_bot, hole=None, gaps=(), guards=(), shift=0.0):
    """A slab from the wall top to the walking surface over the room's
    outline (prisms, open at the hatch), plus a box along each edge that has a parapet, left open where a stair
    arrives (gaps: pairs of plan points). guards: boxes round a stair's
    landing, added as they are; shift: how far outline is moved from params."""
    co = _co(me)
    P = np.array(outline, float)
    inside = _inside(P, co[:, :2])
    edges = [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
    dist = np.min([_seg_dist(co[:, :2], a, b)[0] for a, b in edges], axis=0)
    inner = co[inside & (dist > ex["roof_inner"])]
    if not len(inner):                                     # a strip beside a stairwell, narrower than that
        inner = co[inside & (dist > dist[inside].max() * 0.6)]
    cell = np.floor(inner[:, :2] / ex["roof_cell"]).astype(int)
    tops = {}
    for (i, j), z in zip(map(tuple, cell), inner[:, 2]):
        tops[(i, j)] = max(tops.get((i, j), -1e9), z)
    z_top = float(np.median(list(tops.values())))
    out = _prisms(outline, z_bot, z_top, hole)
    rooms = [np.array(r["outline"], float) + shift for r in rc["rooms"]]
    for a, b in edges:
        # Where this roof meets the next one there is no parapet.
        if sum(any(np.linalg.norm(q - a) < 0.02 for q in R) and any(np.linalg.norm(q - b) < 0.02 for q in R) for R in rooms) > 1:
            continue
        d, t = _seg_dist(co[:, :2], a, b)
        near = (d < rc["parapet_thickness"]) & (t > 0.1) & (t < 0.9) & (co[:, 2] > z_top + ex["parapet_min"])
        if near.sum() < 3:
            continue
        e = (b - a) / np.linalg.norm(b - a)
        n = np.array([-e[1], e[0]])
        off = float(np.mean((co[near, :2] - a) @ n))
        h = rc["parapet_thickness"] / 2
        z1 = float(co[near, 2].max())
        L = float(np.linalg.norm(b - a))
        cuts = []
        for p, q in gaps:
            tp, tq = sorted(float((np.asarray(r) - a) @ e) / L for r in (p, q))
            if max(abs((np.asarray(r) - a) @ n) for r in (p, q)) < rc["parapet_thickness"] * 2 and tq > 0 and tp < 1:
                cuts.append((max(tp, 0.0), min(tq, 1.0)))
                # The slab stops at the wall's middle: carry it to the top step.
                ends = [np.asarray(r, float) for r in (p, q)]
                out.append(np.array([(*x, z) for r in ends for x in (r, a + e * ((r - a) @ e)) for z in (z_bot, z_top)]))
        for v in rc.get("necks", {}).get("at", []):   # the inside of this corner is cut round: so is its box
            v = np.asarray(v, float) + shift
            for end, away in ((a, e), (b, -e)):
                if np.linalg.norm(end - v) < 0.02:
                    s = off + h                      # square corner, both parapets alike
                    r_ = rc["necks"]["round"]
                    k0 = min(0.45, (r_ - s) / L)
                    cuts.append((0.0, k0) if end is a else (1 - k0, 1.0))
                    mid = v - away * s + n * s + (away - n) * r_ * (1 - math.sqrt(0.5))
                    q = [end + away * k0 * L + n * (off - h), end + away * k0 * L + n * s, end - away * (off - h) + n * (off - h), mid]
                    out.append(np.array([(*x, z) for x in q for z in (z_top - 0.05, z1)]))
        for t0, t1 in _subtract([(0.0, 1.0)], sorted(cuts)):
            out.append(np.array([(*(a + (b - a) * t + n * (off + s * h)), z) for t in (t0, t1) for s in (-1, 1)
                                 for z in (z_top - 0.05, z1)]))
    return out + list(guards)


def build_roofs(parts, params, seed):
    rc, ex = params["roofs"], params["export"]
    z_bot = roof_heights(params)["bed"]
    H = hatch.placement(params, seed)
    gaps = [stairs.gap_segment(st, roof_heights(params)["mud_top"]) for st in params.get("stairs", [])]
    outlines = {r["id"]: r["outline"] for r in rc["rooms"]}
    for obj in sorted((o for o in bpy.data.collections["roofs"].objects), key=lambda o: o.name):
        rid = obj.name[len("roof_"):]
        base = rid[:-4] if rid.endswith("_dug") else rid
        me = join_mesh(f"SM_Roof_{rid}", [(obj, None)], params)
        note = "dug-through variant (collision as the whole roof)" if rid.endswith("_dug") else ""
        parts.add(f"SM_Roof_{rid}", me, "roofs", "static", _roof_ucx(me, outlines[base], rc, ex, z_bot,
                            H["hole"] if H and H["roof"] == rid else None, gaps), note)
    if H:
        # The frame gets one box per board; the lid can be lifted off; the
        # ladder is one leaning slab to climb.
        rid = H["roof"]
        for part, tag, note in (("frame", "static", "hatch frame"), ("lid", "movable", "hatch lid, lying open beside the hatch"),
                                ("ladder", "static", "ladder up to the hatch")):
            obj = bpy.data.objects[f"hatch_{part}_{rid}"]
            me = join_mesh(f"SM_Hatch_{part}_{rid}", [(obj, None)], params)
            ucx = _hulls_per_piece(obj) if part == "frame" else [hull_points(_co(me), ex["ucx_max_points"])]
            parts.add(f"SM_Hatch_{part}_{rid}", me, "roofs", tag, ucx, note)


def build_doors(parts, params):
    """The closures of each doorway, split by nearest opening. Plank doors
    and hurdles get a hull; curtains and mats get none (they don't stop you)."""
    ops = {o["id"]: o for o in params["openings"] if (o.get("fit") or {}).get("closure")}
    at = {k: np.array(o["at"], float) for k, o in ops.items()}
    groups = {}
    for name in ("doors", "door_cloths"):
        obj = bpy.data.objects[name]
        isl = _islands(obj.data)
        cent = np.array([tuple(obj.matrix_world @ p.center) for p in obj.data.polygons])[:, :2]
        for piece in np.unique(isl):
            m = isl == piece
            c = cent[m].mean(0)
            k = min(at, key=lambda k: np.linalg.norm(at[k] - c))
            groups.setdefault(k, []).append((obj, m))
    for k in sorted(groups):
        srcs = []
        for obj, m in groups[k]:
            for i, (o2, m2) in enumerate(srcs):
                if o2 is obj:
                    srcs[i] = (obj, m2 | m)
                    break
            else:
                srcs.append((obj, m))
        me = join_mesh(f"SM_Door_{k}", srcs, params)
        kind = ops[k]["fit"]["closure"]
        ucx = [hull_points(_co(me))] if kind in ("plank", "hurdle") else []
        parts.add(f"SM_Door_{k}", me, "doors", "static", ucx, note=kind)


def build_shutters(parts, params):
    """Each board shutter on its own, shut, with its pivot on its hinge pins
    at the foot. The manifest says how it turns and how it hangs by default."""
    for obj in sorted((o for o in bpy.data.collections["openings"].objects if o.name.startswith("shutter_")), key=lambda o: o.name):
        name, foot = "SM_Shutter_" + obj.name[len("shutter_"):], np.array(obj.location)
        now = obj.rotation_euler.z
        obj.rotation_euler.z = 0.0
        bpy.context.view_layer.update()
        me = join_mesh(name, [(obj, None)], params)
        obj.rotation_euler.z = now
        bpy.context.view_layer.update()
        p = parts.add(name, me, "doors", "movable", [hull_points(_co(me), params["export"]["ucx_max_points"])], pivot=foot,
                      note=f"board shutter, built shut; {obj['state']} by default")
        # A turn seen from above is mirrored in Unreal, where Y runs the other way.
        parts.list[-1]["hinge"] = {"axis": "Z, through the pivot", "opens_yaw_ue_deg": round(-obj["opens_deg"], 1),
                                   "opens_to": "the room side", "default_state": obj["state"], "window": obj["window"],
                                   "default_yaw_ue_deg": round(-math.degrees(now), 1)}
        p["opens_yaw_ue_deg"] = round(-obj["opens_deg"], 1)


def build_shutter_stops(parts, params):
    """The laths the shutters close against, all windows in one part."""
    o = bpy.data.objects.get("window_stops")
    if o:
        parts.add("SM_ShutterStops", join_mesh("SM_ShutterStops", [(o, None)], params), "doors", "static", [],
                  note="the laths behind the shutters' sides, all six windows; no collision")


def _obj(name):
    return bpy.data.objects[name]


def _hulls_per_piece(obj, pad=0.0):
    me = obj.data.copy()
    me.transform(obj.matrix_world)
    isl = _islands(me)
    out = []
    for piece in np.unique(isl):
        pts = _face_points(me, isl == piece)
        if len(pts) >= 4:
            c = pts.mean(0)
            out.append(pts + (pts - c) * pad)
    bpy.data.meshes.remove(me)
    return out


def _mat_faces(obj, recipe):
    idx = [i for i, m in enumerate(obj.data.materials) if m and m.name == f"mat_{recipe}"]
    mi = _arr(obj.data.polygons, "material_index", len(obj.data.polygons), 1)
    return np.isin(mi, idx)


def build_courtyard(parts, params):
    ex = params["export"]
    ztop = params["court"]["earth"]["z"] + ex["paving_top"]
    ucx = []
    for c in params["courtyards"]:
        ucx += _prisms(c["outline"], ztop - ex["slab_depth"], ztop)
    me = join_mesh("SM_Courtyard_Paving", [(_obj("court_earth"), None), (_obj("wall_stones_court"), None)], params)
    parts.add("SM_Courtyard_Paving", me, "courtyard", "static", ucx, note="earth and cobbles")

    def single(name, srcs, ucx, note=""):
        me = join_mesh(name, [(_obj(s), None) for s in srcs], params)
        parts.add(name, me, "courtyard", "static", ucx, note)

    oven = _obj("oven")
    single("SM_Oven", ["oven", "oven_ash"], [hull_points(np.array([tuple(oven.matrix_world @ v.co) for v in oven.data.vertices]),
                                                          ex["ucx_max_points"])])
    for name, src in (("SM_Loom", "loom"), ("SM_DryingRack", "drying_rack"), ("SM_PenGate", "pen_gate")):
        o = _obj(src)
        single(name, [src], [hull_points(np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]))])
    single("SM_YardStraw", ["yard_straw"], [], "loose straw in the animal yard; flat stalks, two-sided material")
    tree = _obj("fig_tree")
    tm = tree.data.copy()
    tm.transform(tree.matrix_world)
    trunk = hull_points(_face_points(tm, _mat_faces(tree, "bark")), ex["ucx_max_points"])
    bpy.data.meshes.remove(tm)
    single("SM_FigTree", ["fig_tree"], [trunk], "collision: trunk and branches' hull")
    single("SM_PenWalls", ["wall_stones_pen", "wall_mud_pen"], _hulls_per_piece(_obj("wall_mud_pen"), ex["core_pad"]))
    single("SM_Stairs_room1_west", ["wall_stones_stair_room1_west", "stair_core_room1_west"],
           _hulls_per_piece(_obj("stair_core_room1_west"), ex["core_pad"]))
    single("SM_Thresholds", ["wall_stones_thresholds"], [], "flush with the floors; floor collision covers them")


def build_setting(parts, params):
    """The surroundings, for a level: big Nanite meshes with complex
    collision (no UCX), except the boat and awning."""
    for name, srcs in (("SM_Terrain", ["terrain"]), ("SM_Lanes", ["lanes"]), ("SM_Shore", ["shore"]),
                       ("SM_ShoreBoulders", ["wall_stones_shore"]), ("SM_Jetty", ["wall_stones_jetty"])):
        me = join_mesh(name, [(_obj(s), None) for s in srcs], params)
        parts.add(name, me, "setting", "static", [], "use complex collision")
    boat = _obj("boat")
    me = join_mesh("SM_Boat", [(boat, None)], params)
    bm_ = boat.data.copy()
    bm_.transform(boat.matrix_world)
    hull = hull_points(_face_points(bm_, _mat_faces(boat, "timber")), params["export"]["ucx_max_points"])
    bpy.data.meshes.remove(bm_)
    parts.add("SM_Boat", me, "setting", "static", [hull], "old design: use the boats export (`export/vehicles`, `fish3`, state `beached`) here instead")
    aw = _obj("fish_awning")
    me = join_mesh("SM_FishAwning", [(aw, None)], params)
    am = aw.data.copy()
    am.transform(aw.matrix_world)
    wood = _mat_faces(aw, "wood")
    isl = _islands(am)
    ucx = [_face_points(am, wood & (isl == p)) for p in np.unique(isl[wood])]
    bpy.data.meshes.remove(am)
    parts.add("SM_FishAwning", me, "setting", "static", [u for u in ucx if len(u) >= 4], "collision: poles and board")


def build_props(parts, params, lib):
    """Each model once, as its own mesh; the copies are listed as placements."""
    ex = params["export"]
    static = set(ex["static_props"])
    for name in sorted(lib.info):
        src = bpy.data.objects[f"asset_{name}"]
        me = join_mesh(f"SM_{name}", [(src, None)], params)
        pts = hull_points(_co(me), ex["ucx_max_points"])
        parts.add(f"SM_{name}", me, "props", "static" if name in static else "movable", [pts],
                  pivot=np.zeros(3), link=False)
    placements = []
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if "model" in o.keys() and not o.name.startswith(("asset_", "SM_")) and o.type == "MESH":
            M = np.array(o.matrix_world)
            yaw = math.degrees(math.atan2(M[1, 0], M[0, 0]))
            placements.append({"name": o.name, "model": o["model"], "mesh": f"SM_{o['model']}",
                               "physics": "static" if o["model"] in static else "movable",
                               "matrix_world_m": np.round(M, 5).tolist(),
                               "location_ue_cm": [round(M[0, 3] * CM, 2), round(-M[1, 3] * CM, 2), round(M[2, 3] * CM, 2)],
                               "yaw_ue_deg": round(-yaw, 3),
                               "scale": [round(float(np.linalg.norm(M[:3, i])), 4) for i in range(3)]})
    return placements


# ------------------------------------------------------------ materials and files

def export_materials(parts, params, texdir):
    """Swap every mat_<recipe> slot for M_<recipe>, which shows the Stage 6
    baked maps (copied into export/textures as T_<recipe>_<Map>.png)."""
    made = {}
    for p in parts.list:
        me = p["obj"].data
        for i, m in enumerate(me.materials):
            if m is None or not m.name.startswith("mat_"):
                continue
            r = m.name[4:]
            if r not in made:
                maps = {}
                for label, _, _ in materials._MAPS:
                    dst = os.path.join(texdir, f"T_{r}_{label}.png")
                    shutil.copyfile(os.path.join(params["_tex"], f"{r}_{label}.png"), dst)
                    maps[label] = dst
                mm = materials.baked_material(r, maps)
                mm.name = f"M_{r}"
                made[r] = mm
            me.materials[i] = made[r]
    return made


def _counts(me):
    tot = _arr(me.polygons, "loop_total", len(me.polygons), 1)
    return int(len(tot)), int(np.sum(tot - 2))


# A folder in front of a texture's name, up to the export's own textures/.
_FOLDER = re.compile(rb'(?:[A-Za-z]:|\.\.)[\\/][^\x00-\x1f"<>|]*?[\\/](?=(?:textures[\\/])?[\w-]+\.png|[\w-]+\.blend)')


def strip_folders(path):
    """Blender writes each texture's full path on this computer into the FBX,
    and that of the saved scene it was exported from.
    Put the same number of characters of "this folder" (.\\.\\) in its place, so
    only textures\\<name> is left and nothing else in the file moves."""
    def here(m):
        n = len(m.group())
        return b".\\" * (n // 2) if n % 2 == 0 else b".\\" * ((n - 3) // 2) + b".\\\\"
    with open(path, "rb") as f:
        data = f.read()
    with open(path, "wb") as f:
        f.write(_FOLDER.sub(here, data))


def write_fbx(part, path, **how):
    """Write one part and its UCX shapes, moved to the origin so the pivot
    (the base centre) is the file's origin. Blender's own unit handling
    (apply unit scale, 'All Local') writes vertices in centimetres with the
    FBX unit set to centimetres; bake_space_transform puts the axis change
    into the vertices, so no object carries a transform."""
    objs = [part["obj"]] + part["ucx"]
    keep = [tuple(o.location) for o in objs]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.location = (0.0, 0.0, 0.0)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, global_scale=1.0, apply_scale_options="FBX_SCALE_NONE",
                             bake_space_transform=True, axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=False, use_custom_props=True,
                             path_mode="RELATIVE", embed_textures=False, add_leaf_bones=False, bake_anim=False, **how)
    strip_folders(path)
    for o, loc in zip(objs, keep):
        o.location = loc
        o.select_set(False)


def check_import(path, part):
    """Re-import one file with Blender's default FBX import: the mesh must
    come back at its built size (world space, metres) and upright, with its
    UCX shapes beside it."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    mesh = next(o for o in new if not o.name.startswith("UCX_"))
    w = np.array([tuple(mesh.matrix_world @ v.co) for v in mesh.data.vertices])
    got = np.ptp(w, axis=0)
    want = np.ptp(_co(part["obj"].data), axis=0)
    ucx = sorted(o.name.split(".")[0] for o in new if o.name.startswith("UCX_"))
    phys = mesh.get("physics")
    for o in new:
        d = o.data
        bpy.data.objects.remove(o)
        if d and d.users == 0:
            bpy.data.meshes.remove(d)
    return got, want, ucx, phys


# ------------------------------------------------------------ README

def write_readme(path, parts, sizes, placements, textures, params):
    ex = params["export"]
    cat_title = {"walls": "Walls (low-poly, baked)", "rooms": "Rooms (floors and shelf)", "roofs": "Roofs and roof hatch",
                 "doors": "Doors and shutters", "courtyard": "Courtyard", "setting": "Setting", "props": "Props (one mesh per model)"}
    L = ["# Peter's House: Unreal export", "",
         "Generated by `blender --background --python build_house.py -- --stage 9` (seed 1). "
         "Do not edit by hand: rebuild instead.", "",
         f"The finished files are here: <{ex['release']}>", "",
         "**Not yet tested in Unreal.** The files were made and checked in Blender only.", "",
         "## Conventions", "",
         "- **Units:** centimetres. FBX unit = 1 cm and vertices are in cm, so Unreal imports at true size with Import Uniform Scale 1.0.",
         "- **Axes:** Z up. Files are written with Blender's default FBX axes (forward −Z, up Y, baked into the vertices), which Unreal converts on import. "
         "A point at Blender (x, y, z) metres should land at Unreal (100x, −100y, 100z): Unreal mirrors Blender's Y. "
         "The `location_ue_cm` values in `manifest.json` use this; check it once against one part on first import.",
         "- **Pivots:** every mesh's pivot is the centre of its base; no object carries a transform.",
         "- **Collision:** convex shapes named `UCX_<mesh>_NN` sit in the same file. Unreal's FBX importer uses them as simple collision. "
         "Meshes listed with \"complex\" have none and should use *Use Complex Collision As Simple*.",
         "- **Physics tag:** every mesh has the custom property `physics` (`movable` or `static`); it is also in the tables below and in `manifest.json`. "
         "Set *Simulate Physics* on the movable props.",
         "- **Floors:** each room's floor has flat collision at its usual walking height. The mesh itself rises and dips up to about 2 cm round that, "
         "and storage jars are set about 4 cm into it, so start the props asleep (or use the floor's complex collision) if they should not shift when physics begins.",
         "- **Names:** files with `room1` in their name (walls, stair, north doorway) belong to the open east courtyard; it was a roofed \"Room 1\" in earlier exports. "
         "The hidden dug-through roof is now `SM_Roof_central_dug`.",
         "- **Nanite:** the big static meshes (roofs, cobbled floors, paving, terrain, boulders, jetty, stairs, pen walls) are plain triangulatable meshes with no modifiers, suitable for Nanite; enable it on import. "
         "The low-poly walls are tiny and need not use it. Wall pieces are separate boxes that touch, so a few faces between them are hidden.",
         "- **Normal maps:** DirectX convention (green down), as Unreal expects.",
         "- **Placement:** each building part's world position is in `manifest.json` (`location_ue_cm`). Props are exported once per model; "
         "`manifest.json` → `placements` lists every copy with its location (cm, Unreal axes), yaw and scale, plus its full Blender matrix.",
         "- **Shutters:** each `SM_Shutter_<window>` is movable and is built shut, with its pivot on the hinge line at its foot. Place it at its `location_ue_cm`, "
         "then turn it about Z: `hinge.default_yaw_ue_deg` in the manifest is how it hangs in the house (0 = shut), `hinge.opens_yaw_ue_deg` is fully open. "
         "It always swings into the room:",
         "",
         "| Shutter | Fully open (Unreal yaw) | Swings (seen from above) | As placed |", "|---|---:|---|---|",
         *(f"| `{p['name']}` | {p['hinge']['opens_yaw_ue_deg']:+.0f}° | {'clockwise' if p['hinge']['opens_yaw_ue_deg'] > 0 else 'anticlockwise'} into the room | {p['hinge']['default_state']} |"
           for p in parts if "hinge" in p),
         "",
         "## Textures", "",
         f"All in `textures/` (PNG). Materials named `M_<recipe>` use the tileable maps baked in Stage 6 (2048 px, one tile = "
         f"{params['materials']['bake']['tile']} m" + "".join(
             f", or {t} m for {', '.join(sorted(k for k, r in params['materials']['recipes'].items() if r.get('tile') == t))}"
             for t in sorted({r['tile'] for r in params['materials']['recipes'].values() if 'tile' in r}))
         + "); their UVs are world-aligned at that scale, wood along its grain. "
         "The woven ones (`M_rush_mat`, `M_palm_plait`, `M_palm_rope`) use UVs that follow each mat, basket and rope instead. "
         "Each wall block has its own maps `T_Walls_<block>_*`, baked from the high-detail stone walls onto the low-poly boxes:", ""]
    L += ["| Wall block | Map size | Wall area |", "|---|---|---|"]
    for g, (s, a) in sorted(sizes.items()):
        L.append(f"| {g} | {s} px | {a:.0f} m² |")
    L += ["", f"Texture files: {len(textures)} ({', '.join(sorted({t.split('_', 1)[1].rsplit('_', 1)[0] for t in textures}))}).", ""]
    total_f = total_t = 0
    for cat in ("walls", "rooms", "roofs", "doors", "courtyard", "setting", "props"):
        rows = [p for p in parts if p["category"] == cat]
        if not rows:
            continue
        L += [f"## {cat_title[cat]}", "", "| File | Polygons | Triangles | Materials | Collision | Physics | Note |",
              "|---|---:|---:|---|---|---|---|"]
        for p in rows:
            f, t = p["faces"], p["tris"]
            total_f += f
            total_t += t
            col = f"{len(p['ucx'])} UCX" if p["ucx"] else "complex" if p["category"] == "setting" else "none"
            L.append(f"| `{p['name']}.fbx` | {f:,} | {t:,} | {', '.join(p['materials'])} | {col} | {p['physics']} | {p['note']} |")
        L.append("")
    counts = {}
    for pl in placements:
        counts[pl["model"]] = counts.get(pl["model"], 0) + 1
    L += ["## Totals", "",
          f"- {len(parts)} files, {total_f:,} polygons ({total_t:,} triangles) counting each prop model once.",
          f"- {len(placements)} prop placements: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ".", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))


# ------------------------------------------------------------ run

def export_all(params, scene, segs, lib, root, tex, seed):
    ex = params["export"]
    outdir = os.path.join(root, ex["dir"])
    texdir = os.path.join(outdir, "textures")
    os.makedirs(texdir, exist_ok=True)
    params["_tex"] = tex
    parts = Parts(scene)
    walls = build_walls(parts, segs, params)
    build_rooms(parts, params)
    build_roofs(parts, params, seed)
    build_doors(parts, params)
    build_shutters(parts, params)
    build_shutter_stops(parts, params)
    build_courtyard(parts, params)
    build_setting(parts, params)
    placements = build_props(parts, params, lib)
    sizes = bake_walls(scene, walls, params, texdir)
    export_materials(parts, params, texdir)
    rows = []
    for p in parts.list:
        p["faces"], p["tris"] = _counts(p["obj"].data)
        p["materials"] = [m.name for m in p["obj"].data.materials if m]
        write_fbx(p, os.path.join(outdir, f"{p['name']}.fbx"))
        loc = np.array(p["obj"].location)
        rows.append({"name": p["name"], "file": f"{p['name']}.fbx", "category": p["category"],
                     "physics": p["physics"], "polygons": p["faces"], "triangles": p["tris"],
                     "materials": p["materials"], "collision": [u.name for u in p["ucx"]],
                     "location_m": np.round(loc, 4).tolist(),
                     "location_ue_cm": [round(loc[0] * CM, 2), round(-loc[1] * CM, 2), round(loc[2] * CM, 2)],
                     "note": p["note"]} | ({"hinge": p["hinge"]} if "hinge" in p else {}))
    textures = sorted(f for f in os.listdir(texdir) if f.endswith(".png"))
    with open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"units": "cm", "up": "Z", "seed_note": "regenerate with build_house.py --stage 9",
                   "parts": rows, "placements": placements, "textures": textures}, fh, indent=1, default=float)
    write_readme(os.path.join(outdir, "README.md"), parts.list, sizes, placements, textures, params)
    checks = [check_import(os.path.join(outdir, f"{p['name']}.fbx"), p)
              for p in parts.list if p["name"] in ex["check_import"]]
    del params["_tex"]
    return parts, sizes, placements, checks
