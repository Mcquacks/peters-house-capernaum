"""Stage 9 for a house from presets/: its Unreal export, beside Peter's.

It follows the conventions of export.py (one FBX per part in centimetres,
pivot at the base, UCX_ collision, low-poly walls with their own baked maps)
and writes to the preset's own folder. What differs:

  * all positions are in Peter's frame, so both exports are placed together
    without any offset;
  * things that Peter's export already holds are not written again: they are
    listed as shared, by name;
  * every loose thing is placed with its full turn, and doors, the bar and
    the loose stones say how they move;
  * marks that lie in known places (soot, salt, damp, trodden earth) are not
    in tiling maps, so they go out as vertex-colour masks. On the walls they
    are baked into the walls' own maps;
  * things painted one by one carry their colour as vertex colour instead.

What is a building part and how it collides is listed in params["export"].
"""

import json
import math
import os
import shutil

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import export, materials, objects, stairs
from .export import CM, _arr, _co, _counts, _face_points, _hull_mesh, _hulls_per_piece, _islands, _mat_faces, _prisms, hull_points, join_mesh
from .layout import load_params
from .roofs import _inside, heights as roof_heights
from .walls import wall_pieces

CHANNELS = ("soot", "salt", "damp", "trodden")


# ------------------------------------------------------------ where things are

def ue_turn(M):
    """(pitch, yaw, roll) in degrees for Unreal, of a turn given in Blender."""
    S = np.diag([1.0, -1.0, 1.0])
    R = S @ np.asarray(M, float)[:3, :3] @ S
    R = R / np.linalg.norm(R, axis=0)
    X, Y, Z = R.T
    pitch, yaw = math.atan2(X[2], math.hypot(X[0], X[1])), math.atan2(X[1], X[0])
    side = np.array([-math.sin(yaw), math.cos(yaw), 0.0])          # Unreal's Y before it rolls
    return [round(math.degrees(a), 3) + 0.0 for a in (pitch, yaw, math.atan2(Z @ side, Y @ side))]


def ue_point(p):
    return [round(float(p[0]) * CM, 2) + 0.0, round(-float(p[1]) * CM, 2) + 0.0, round(float(p[2]) * CM, 2) + 0.0]


def _shift(P, o):
    P = np.array(P, float)
    P[..., 0] += o[0]
    P[..., 1] += o[1]
    return P


# ------------------------------------------------------------ paint

def stain_masks(P, g, origin):
    """How strongly each kind of mark lies at points P: (N, 4) in the order of
    CHANNELS. The same marks as materials._stains, without the noise."""
    q = P - np.array([*origin, 0.0])
    out = np.zeros((len(P), 4))

    def smooth(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    for s in g["stains"]:
        if "line" in s:
            d = np.min([export._seg_dist(q[:, :2], np.array(a, float), np.array(b, float))[0] for a, b in zip(s["line"], s["line"][1:])], axis=0)
        else:
            d = np.linalg.norm(q[:, :2] - s["at"], axis=1)
        if "ring" in s:
            d = np.abs(d - s["ring"])
        z0, z1 = s["z"]
        reach = s["radius"] + np.clip(q[:, 2] - z0, 0, 1) * s.get("spread", 0.0)
        m = smooth(d / reach, 1.0, s.get("core", 0.3)) * smooth(q[:, 2], z0 - 0.02, z0 + 0.01) * smooth(q[:, 2], z1, z1 - s.get("fade", 0.1))
        if "box" in s:
            x0, x1, y0, y1 = s["box"]
            m *= (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1)
        for nx, ny, c in s.get("sides", ()):
            m = m * (q[:, 0] * nx + q[:, 1] * ny > c)
        k = CHANNELS.index(s["mask"])
        out[:, k] = np.maximum(out[:, k], m)
    # The plume over the oven (materials._grime).
    d = np.linalg.norm(q[:, :2] - g["oven_at"], axis=1) / (g["soot_radius"] + q[:, 2] * g["soot_spread"])
    m = np.clip(1 - d, 0, 1) * np.clip(1 - q[:, 2] / g["soot_height"], 0, 1) * g["soot_strength"]
    for nx, ny, c in g.get("oven_sides", ()):
        m = m * (q[:, 0] * nx + q[:, 1] * ny > c)
    out[:, 0] = np.maximum(out[:, 0], m)
    return np.clip(out, 0, 1)


def _paint(me, rgba):
    """The mesh's only colour layer, one linear colour for each corner."""
    for a in [a.name for a in me.color_attributes]:
        me.color_attributes.remove(me.color_attributes[a])
    a = me.color_attributes.new("Paint", "FLOAT_COLOR", "CORNER")
    lv = _arr(me.loops, "vertex_index", len(me.loops), 1)
    a.data.foreach_set("color", np.asarray(rgba, np.float32)[lv].ravel())
    me.color_attributes.active_color = a


def _own_colour(me):
    a = me.color_attributes.get("Col")
    if a is None:
        return np.ones((len(me.vertices), 4))
    C = np.empty(len(a.data) * 4, np.float32)
    a.data.foreach_get("color", C)
    C = C.reshape(-1, 4)
    if a.domain == "CORNER":
        out = np.ones((len(me.vertices), 4))
        out[_arr(me.loops, "vertex_index", len(me.loops), 1)] = C
        return out
    return C


# ------------------------------------------------------------ building parts

class House:
    def __init__(self, params, scene, segs, seed):
        self.params, self.scene, self.segs, self.seed = params, scene, segs, seed
        self.ex, self.o = params["export"], params["preset"]["origin"]
        self.tag = self.ex["tag"]
        self.parts = export.Parts(scene)
        self.weights = {k: r.get("vertex", 0) for k, r in params["materials"]["recipes"].items()}

    def _tinted(self, me):
        return any(self.weights.get(m.name[4:], 0) > 0 for m in me.materials if m)

    def add(self, name, me, category, physics, ucx=(), note="", paint=None, **k):
        """paint: 'masks', 'tint' or None = as the materials ask."""
        paint = paint or ("tint" if self._tinted(me) else "masks")
        if paint == "tint":
            _paint(me, _own_colour(me))
        else:
            marks = np.zeros((len(me.vertices), 4)) if physics == "movable" or category == "setting" else \
                stain_masks(_co(me), self.params["materials"]["grime"], self.o)
            paint = "masks" if marks.max() > 0.01 else "clean"
            _paint(me, marks)
        obj = self.parts.add(f"SM_{self.tag}_{name}", me, category, physics, ucx, note, **k)
        self.parts.list[-1]["paint"] = paint
        return obj

    def join(self, names, masks=None):
        return join_mesh("part", [(bpy.data.objects[n], None if masks is None else masks[i]) for i, n in enumerate(names)], self.params, keep=("Col",))

    # -------------------------------------------------------- walls

    def _hollows(self):
        """The boxes let into the walls: {id: [8 corners, ...]}, in the house's frame."""
        return {h["id"]: np.array(bpy.data.objects[f"wall_mud_hollow_{h['id']}"]["cuts"]).reshape(-1, 8, 3) for h in self.params["hollows"]["items"]}

    def walls(self):
        out, holes = {}, self._hollows()
        for g, ws in sorted(export._wall_groups(self.segs).items()):
            src = [o for o in bpy.data.collections["walls_lowpoly"].objects if o.name == f"walls_{g}" or o.name.startswith(f"walls_{g}_")]
            me = join_mesh("part", [(o, None) for o in src], self.params, uv=False)
            ucx = []
            for w in ws:
                mine = [b for h in self.params["hollows"]["items"] if h["wall"] == w.id for b in holes[h["id"]]]
                ucx += self._wall_boxes(w, mine)
            bulge = self.params["stone_walls"].get("bulge_out")
            if bulge and bulge["wall"] in {w.id for w in ws}:
                ucx.append(self._bulge(me, next(w for w in ws if w.id == bulge["wall"]), abs(bulge["depth"])))
            tmp = bpy.data.objects.new("cut_walls", me)
            self.scene.collection.objects.link(tmp)
            boxes = [b for h in self.params["hollows"]["items"] if h["wall"] in {w.id for w in ws} for b in holes[h["id"]]]
            for b in boxes:
                self._open(tmp, _shift(b, self.o))
            me = tmp.data
            bpy.data.objects.remove(tmp)
            obj = self.parts.add(f"SM_{self.tag}_Walls_{g}", me, "walls", "static", ucx, note="low-poly, own baked maps; soot, salt, damp and mud wash are in the maps")
            self.parts.list[-1]["paint"] = "baked"
            out[g] = obj
        return out

    def _open(self, obj, box):
        """Take a box out of the low-poly wall."""
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in box]
        bmesh.ops.convex_hull(bm, input=vs)
        m = bpy.data.meshes.new("cutter")
        bm.to_mesh(m)
        bm.free()
        c = bpy.data.objects.new("cutter", m)
        self.scene.collection.objects.link(c)
        mod = obj.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object, mod.use_self = "DIFFERENCE", "EXACT", c, True
        bpy.context.view_layer.update()
        new = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        obj.modifiers.clear()
        obj.data = new
        bpy.data.objects.remove(c)
        bpy.data.meshes.remove(m)

    def _wall_boxes(self, w, holes):
        """Collision of one wall: a box for each run, for what is under a
        window and over a door (that one starts a little higher, so a tall
        player's capsule clears the lintel), and open at the hollows."""
        h, out = w.thickness / 2, []
        raise_ = self.ex["door_headroom"]
        over = {round(op.lo, 6): op for op in w.openings if op.kind == "door"}

        def box(s0, s1, z0, z1, a=-h, b=h):
            if min(s1 - s0, z1 - z0, b - a) < 0.004:
                return
            k0, k1 = (w.skew_a if s0 == 0.0 else 0.0), (w.skew_b if s1 == w.length else 0.0)
            c = [w.point(s0 + k0 * a, a), w.point(s1 + k1 * a, a), w.point(s1 + k1 * b, b), w.point(s0 + k0 * b, b)]
            out.append(_shift([(x, y, z) for z in (z0, z1) for x, y in c], self.o))
        cuts = []
        for b in holes:
            q = np.array([w.project(p[:2]) for p in b])
            cuts.append((q[:, 0].min(), q[:, 0].max(), b[:, 2].min(), b[:, 2].max(), q[:, 1].min(), q[:, 1].max()))
        for s0, s1, z0, z1 in wall_pieces(w):
            if z1 - z0 < 0.01:                              # a gate as high as its wall: open to the sky
                continue
            if z0 > 0 and round(s0, 6) in over:
                z0 = min(z0 + raise_, z1 - 0.05)
            mine = [c for c in cuts if c[0] > s0 and c[1] < s1 and c[2] > z0 and c[3] < z1]
            if not mine:
                box(s0, s1, z0, z1)
                continue
            a, b, c, d = min(m[0] for m in mine), max(m[1] for m in mine), min(m[2] for m in mine), max(m[3] for m in mine)
            box(s0, a, z0, z1)
            box(b, s1, z0, z1)
            box(a, b, z0, c)
            box(a, b, d, z1)
            deep = [m for m in mine]
            side = 1 if max(abs(m[5]) for m in deep) > max(abs(m[4]) for m in deep) else -1
            if side > 0:
                box(a, b, c, d, -h, min(m[4] for m in deep))
            else:
                box(a, b, c, d, max(m[5] for m in deep), h)
            for m in mine:                       # round a narrower mouth
                lo, hi = (m[4], min(m[5], h)) if side > 0 else (max(m[4], -h), m[5])
                box(a, m[0], c, d, lo, hi)
                box(m[1], b, c, d, lo, hi)
                box(m[0], m[1], c, m[2], lo, hi)
                box(m[0], m[1], m[3], d, lo, hi)
        return out

    def _bulge(self, me, w, depth):
        """The wall's swelling, past its straight box."""
        P = _shift(_co(me), [-self.o[0], -self.o[1]])
        q = np.array([w.project(p[:2]) for p in P])
        out = (np.abs(q[:, 1]) > w.thickness / 2 + 0.012) & (np.abs(q[:, 1]) < w.thickness / 2 + depth + 0.03) & (q[:, 0] > 0) & (q[:, 0] < w.length)
        base = [(*w.point(s, np.sign(o) * w.thickness / 2), z) for (s, o), z in zip(q[out], P[out][:, 2])]
        return hull_points(_shift(np.concatenate([P[out], base]), self.o), self.ex["ucx_max_points"])

    # -------------------------------------------------------- floors, roofs, the rest

    def floors(self):
        fl, ex = bpy.data.objects["room_floors"], self.ex
        cent = np.array([tuple(p.center) for p in fl.data.polygons])[:, :2]
        pit = self.params["home"]["floor_stone"]
        hv = _co(bpy.data.objects["floor_hollow"].data) + np.array([*pit["at"], 0.0])
        for r in self.params["roofs"]["rooms"]:
            me = self.join(["room_floors"], [_inside(np.array(r["outline"]), cent)])
            z = fl[f"level_{r['id']}"]
            out = _shift(r["outline"], self.o)
            if r["id"] == pit["room"]:
                # Open over the hiding place in the floor: a ledge for the stone, and a bottom.
                n = len(hv) // 5
                rings = [_shift(hv[i * n:(i + 1) * n], self.o) for i in range(5)]
                ledge, low = rings[1][:, 2].mean(), rings[4][:, 2].mean()
                ucx = _prisms(out, z - ex["slab_depth"], z, rings[0][:, :2])
                ucx += _prisms(rings[0][:, :2], low, ledge, rings[2][:, :2]) + _prisms(rings[0][:, :2], z - ex["slab_depth"], low)
            else:
                ucx = _prisms(out, z - ex["slab_depth"], z)
            self.add(f"Floor_{r['id']}", me, "rooms", "static", ucx, note="beaten earth" + ("; open over the hiding place" if r["id"] == pit["room"] else ""))

    def roofs(self):
        rc, ex = self.params["roofs"], self.ex
        h = roof_heights(self.params)
        gaps = [tuple(_shift(p, self.o) for p in stairs.gap_segment(st, h["mud_top"])) for st in self.params["stairs"]]
        for r in rc["rooms"]:
            obj = bpy.data.objects[f"roof_{r['id']}"]
            me = self.join([obj.name])
            guards = [_shift(b, self.o) for st in self.params["stairs"] if st["roof"] == r["id"]
                      for b in stairs.guard_boxes(st, rc["parapet_thickness"], h["mud_top"] - 0.05, h["mud_top"] + rc["parapet_height"])]
            ucx = export._roof_ucx(me, _shift(r["outline"], self.o), rc, ex, h["bed"], None, gaps, guards, self.o)
            stone = _mat_faces(obj, "basalt")
            tm = obj.data.copy()
            tm.transform(obj.matrix_world)
            isl = _islands(tm)
            for k in np.unique(isl[stone]):                 # the roof roller
                P = _face_points(tm, stone & (isl == k))
                if np.ptp(P, axis=0).max() > ex["roller_min"]:
                    ucx.append(hull_points(P, ex["ucx_max_points"]))
            bpy.data.meshes.remove(tm)
            self.add(f"Roof_{r['id']}", me, "roofs", "static", ucx)

    def _collide(self, how, names, me):
        P, ex = _co(me), self.ex
        if how == "none":
            return []
        if how == "hull":
            return [hull_points(P, ex["ucx_max_points"])]
        if how == "sources":
            return [hull_points(np.array([tuple(bpy.data.objects[n].matrix_world @ v.co) for v in bpy.data.objects[n].data.vertices]), ex["ucx_max_points"]) for n in names]
        if how == "pieces":
            return [hull_points(p, ex["ucx_max_points"]) for n in names for p in _hulls_per_piece(bpy.data.objects[n]) if np.ptp(p, axis=0).max() > ex["piece_min"]]
        if how == "core":
            return _hulls_per_piece(bpy.data.objects[names[-1]], ex["core_pad"])
        if how == "yard":
            z = float(np.median(np.array([v.co.z for v in bpy.data.objects[names[0]].data.vertices])))
            return _prisms(_shift(self.params["yard"]["ground"]["outline"], self.o), z - ex["slab_depth"], z)
        if how == "platform":
            c = self.params["home"]["platform"]
            return _prisms(_shift(c["points"], self.o), 0.0, c["top"])
        if how == "trunk":
            o = bpy.data.objects[names[0]]
            tm = o.data.copy()
            tm.transform(o.matrix_world)
            B = _face_points(tm, _mat_faces(o, "bark"))
            bpy.data.meshes.remove(tm)
            c, top = ex["trunk"], 0.0
            out, foot = [], np.median(B[B[:, 2] < B[:, 2].min() + 0.15], axis=0)[:2]
            for a in np.arange(0.0, c["up_to"], c["step"]):
                q = B[(B[:, 2] >= a - 0.02) & (B[:, 2] <= a + c["step"] + 0.02) & (np.linalg.norm(B[:, :2] - foot, axis=1) < c["reach"])]
                if len(q) > 3:
                    out.append(hull_points(q, ex["ucx_max_points"]))
            return out
        if how == "shade":
            o = bpy.data.objects[names[0]]
            tm = o.data.copy()
            tm.transform(o.matrix_world)
            isl, out = _islands(tm), []
            wood = _mat_faces(o, "timber_grey")
            for k in np.unique(isl[wood]):
                out.append(hull_points(_face_points(tm, isl == k), ex["ucx_max_points"]))
            out.append(hull_points(_face_points(tm, _mat_faces(o, "reed")), ex["ucx_max_points"]))
            bpy.data.meshes.remove(tm)
            return out
        raise ValueError(how)

    def structure(self):
        for s in self.ex["structure"]:
            me = self.join(s["from"])
            self.add(s["name"], me, s["group"], "static", self._collide(s["collision"], s["from"], me), s.get("note", ""), s.get("paint"))

    def door_mats(self):
        """The mats of the inside doors, one part for each doorway."""
        ops = {o["id"]: np.array(o["at"], float) + self.o for o in self.params["openings"] if o["kind"] == "door" and not o["fit"].get("own_object")}
        obj = bpy.data.objects["door_cloths"]
        isl = _islands(obj.data)
        cent = np.array([tuple(obj.matrix_world @ p.center) for p in obj.data.polygons])[:, :2]
        owner = np.empty(len(cent), object)
        for k in np.unique(isl):
            m = isl == k
            owner[m] = min(ops, key=lambda i: np.linalg.norm(ops[i] - cent[m].mean(0)))
        for k in sorted(ops):
            self.add(f"DoorMat_{k}", self.join(["door_cloths"], [owner == k]), "doors", "static", (), "rush mat on its rod; no collision, so the player walks through")

    def setting(self):
        """What lies round both houses, where this house changes it."""
        for s in self.ex["setting"]["new"]:
            me = self.join([s["from"]])
            ucx = [hull_points(np.array([tuple(bpy.data.objects[s["from"]].matrix_world @ v.co) for v in bpy.data.objects[s["from"]].data.vertices if v.co.z < s["hull_below"]]),
                               self.ex["ucx_max_points"])] if "hull_below" in s else []
            self.add(s["name"], me, "setting", "static", ucx, s.get("note", "use complex collision"))

    # -------------------------------------------------------- things

    def things(self, peters):
        """Every loose thing and small fitting: one mesh for each shape, and
        where each copy stands. Shapes that Peter's export has are shared."""
        ex = self.ex
        used = {n for s in ex["structure"] for n in s["from"]} | {"room_floors", "door_cloths", "floor_hollow", "wall_stones_door_chinks", "door_chinking"}
        objs = [o for c in ex["things_from"] for o in bpy.data.collections[c].objects if o.type == "MESH" and o.name not in used]
        fixed, soft = tuple(ex["fixed_things"]), tuple(ex["no_collision"])
        kinds, self.placements, self.shared = [], [], {}
        for o in sorted(objs, key=lambda o: o.name):
            phys = "static" if o.name.startswith(fixed) else "movable"
            V, sig = _co(o.data), _signature(o)
            hit = next(((n, f) for n, (W, s2) in peters.items() if s2 == sig and (f := _fit(V, W, ex["same_shape"])) is not None), None)
            if hit:
                mesh, T = f"SM_{hit[0]}", hit[1]
                self.shared[mesh] = self.shared.get(mesh, 0) + 1
            else:
                k = next(((n, f) for n, W, s2, p2 in kinds if s2 == sig and p2 == phys and not self._tinted(o.data) and (f := _fit(V, W, ex["same_shape"])) is not None), None)
                if k:
                    mesh, T = k
                else:
                    name = ex["names"].get(o.name) or (o["model"] if "model" in o.keys() else o.name).replace(".", "_")
                    taken = {n for n, *_ in kinds}
                    if f"SM_{self.tag}_{name}" in taken:       # the same model in another colour
                        name = o.name.replace(".", "_")
                    first, k = name, 2
                    while f"SM_{self.tag}_{name}" in taken:
                        name, k = f"{first}_{k}", k + 1
                    me = self._thing_mesh(o)
                    gentle = o.name.startswith(soft)
                    obj = self.add(name, me, "things", phys, () if gentle else [hull_points(_co(me), ex["ucx_max_points"])],
                                   ex["notes"].get(o.name, ""), pivot=np.zeros(3), link=False)
                    mesh, T = obj.name, np.eye(4)
                    kinds.append((mesh, V, sig, phys))
            M = np.array(o.matrix_world) @ T
            pl = {"name": o.name.replace(".", "_"), "mesh": mesh, "shared_with_peter": bool(hit), "physics": phys,
                  "location_ue_cm": ue_point(M[:3, 3]), "rotation_ue_deg": dict(zip(("pitch", "yaw", "roll"), ue_turn(M))),
                  "scale": [round(float(np.linalg.norm(M[:3, i])), 4) for i in range(3)],
                  "matrix_world_m": np.round(M, 5).tolist()}
            if "state_of" in o.keys():
                pl["state_of"], pl["shown"] = o["state_of"], "at night, in place of the open one"
            pl.update(self._moves(o))
            self.placements.append(pl)

    def _thing_mesh(self, o):
        """The thing's mesh about its own origin, with its own colours."""
        keep = o.matrix_world.copy()
        o.matrix_world = Matrix()
        bpy.context.view_layer.update()
        me = join_mesh("part", [(o, None)], self.params, keep=("Col",))
        o.matrix_world = keep
        bpy.context.view_layer.update()
        return me

    def _moves(self, o):
        """How a door, its bar or a loose stone moves, in Unreal's terms."""
        k = o.keys()
        if "slides" in k:
            V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
            u = np.linalg.svd((V - V.mean(0))[:, :2], full_matrices=False)[2][0]
            u = u * np.sign(u @ (np.array(o.location)[:2] - V.mean(0)[:2])) * o["slides"]
            return {"slide": {"to_unbar_ue_cm": [round(u[0] * CM, 2), round(-u[1] * CM, 2), 0.0], "then": "turn it with the leaf, about the same pivot"}}
        if "opens_deg" in k and o.name.startswith("shutter_"):      # placed as it hangs now
            now = math.degrees(o.rotation_euler.z)
            return {"hinge": {"axis": "Z, through the pivot", "opens_to": "the room side", "default_state": o["state"], "window": o["window"],
                              "closes_yaw_ue_deg": round(now, 1), "opens_yaw_ue_deg": round(now - o["opens_deg"], 1)}}
        if "opens_deg" in k:
            return {"hinge": {"axis": "Z, through the pivot", "opens_yaw_ue_deg": round(-o["opens_deg"], 1), "default_state": "closed"}}
        if "pull" in k:
            d = np.array(o["pull"])
            return {"pull": {"direction_ue": [round(float(d[0]), 4), round(-float(d[1]), 4), 0.0], "clear_after_cm": self.ex["pull_clear_cm"]}}
        if o.name in self.ex["lifts"]:
            return {"lift": {"direction_ue": [0, 0, 1], "clear_after_cm": self.ex["lifts"][o.name]}}
        return {}

    def lights(self):
        out = []
        for o in sorted(bpy.data.collections["night"].objects, key=lambda o: o.name):
            if o.type == "LIGHT":
                out.append({"name": o.name, "location_ue_cm": ue_point(o.matrix_world.translation), "color_linear": [round(c, 3) for c in o.data.color],
                            "blender_watts": round(o.data.energy, 2), "radius_cm": round(o.data.shadow_soft_size * CM, 1)})
        return out


def _signature(o):
    me = o.data
    return len(me.vertices), len(me.polygons), tuple(m.name for m in me.materials if m)


def _fit(V, W, tol):
    """The scale and shift that lay shape W on V (same points in the same
    order), as a matrix; None if they are different shapes."""
    if len(V) != len(W):
        return None
    a, b = V.mean(0), W.mean(0)
    s = ((V - a) * (W - b)).sum(0) / np.maximum(((W - b) ** 2).sum(0), 1e-12)
    if (s < 0.3).any() or np.abs((W - b) * s + a - V).max() > tol:
        return None
    T = np.diag([*s, 1.0])
    T[:3, 3] = a - b * s
    return T


PETERS = {}                     # mesh name -> points, of the things in Peter's export


def peters_shapes(params, scene, root, seed):
    """Peter's props as his export holds them: {model: (points, signature)}."""
    lib = objects.Library(load_params(root), seed, scene)
    with open(os.path.join(root, "export", "manifest.json"), encoding="utf-8") as fh:
        have = {p["name"][3:] for p in json.load(fh)["parts"]}
    for name in sorted(have & set(objects.MODELS)):
        me = lib.get(name)
        PETERS[f"SM_{name}"] = _co(me)
    out = {o.name[6:].split(".")[0]: (_co(o.data), _signature(o)) for o in lib.col.objects}
    return out


# ------------------------------------------------------------ materials

def _layers(mat, how, params):
    """Lay the vertex colours over a baked material, as Unreal should."""
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    inp = bsdf.inputs["Base Color"]
    col, rough = inp.links[0].from_socket, bsdf.inputs["Roughness"].links[0].from_socket
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Paint"

    def mix(f, a, b, kind="MIX"):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", kind
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, "node"):
                nt.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v if i == 0 else (*v, 1.0)
        return n.outputs[2]
    if how != "masks":
        nt.links.new(mix(how, col, vc.outputs[0]), inp)
        return
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vc.outputs[0], sep.inputs[0])
    for k, v in enumerate(mask_looks(params)):
        src = vc.outputs[1] if k == 3 else sep.outputs[k]
        amt = nt.nodes.new("ShaderNodeMath")
        amt.operation = "MULTIPLY"
        amt.inputs[1].default_value = v["strength"]
        nt.links.new(src, amt.inputs[0])
        col = mix(amt.outputs[0], col, v["color"]) if "color" in v else mix(amt.outputs[0], col, [v["tint"]] * 3, "MULTIPLY")
        m = nt.nodes.new("ShaderNodeMix")
        nt.links.new(amt.outputs[0], m.inputs[0])
        nt.links.new(rough, m.inputs[2])
        m.inputs[3].default_value = v["rough"]
        rough = m.outputs[0]
    nt.links.new(col, inp)
    nt.links.new(rough, bsdf.inputs["Roughness"])


def mask_looks(params):
    """What each mask stands for: the look of its strongest stain."""
    st = params["materials"]["grime"]["stains"]
    out = []
    for c in CHANNELS:
        s = max((s for s in st if s["mask"] == c), key=lambda s: s["strength"])
        out.append({k: s[k] for k in ("color", "tint", "rough", "strength") if k in s})
    return out


def swap_materials(house, tex, texdir, peters):
    """mat_<recipe> -> M_<recipe>. Maps that Peter's export has stay there."""
    made, ours, shared = {}, [], []
    for p in house.parts.list:
        me = p["obj"].data
        for i, m in enumerate(me.materials):
            if m is None or not m.name.startswith("mat_"):
                continue
            r = m.name[4:]
            how = house.weights.get(r, 0) if p["paint"] == "tint" else "masks"
            if p["paint"] == "tint" and not how:
                how = 0
            key = (r, how)
            if key not in made:
                maps = {}
                for label, _, _ in materials._MAPS:
                    src = os.path.join(tex, f"{r}_{label}.png")
                    if r not in peters:
                        src = shutil.copyfile(src, os.path.join(texdir, f"T_{r}_{label}.png"))
                    maps[label] = src
                (shared if r in peters else ours).append(r)
                mm = materials.baked_material(r, maps)
                mm.name = f"M_{r}"
                if how:
                    _layers(mm, how, house.params)
                made[key] = mm
            me.materials[i] = made[key]
    return sorted(set(ours)), sorted(set(shared))


def bake_stone(house, name, texdir):
    """A loose stone gets its own small maps from its own material, so that it
    still matches the washed wall it sits in."""
    ex = house.ex["loose_stone"]
    p = next(p for p in house.parts.list if p["name"] == f"SM_{house.tag}_{name}")
    low = p["obj"]
    house.scene.collection.objects.link(low)
    low.matrix_world = bpy.data.objects[ex["object"]].matrix_world
    bpy.context.view_layer.update()
    src = bpy.data.objects[ex["object"]].data.attributes.get("wash")
    if src is not None:
        W = np.empty(len(src.data), np.float32)
        src.data.foreach_get("value", W)
        (low.data.attributes.get("wash") or low.data.attributes.new("wash", "FLOAT", "POINT")).data.foreach_set("value", W)
    export._unwrap(low, 4 / ex["size"])
    mat = low.data.materials[0].copy()
    low.data.materials[0] = mat
    b = house.scene.render.bake
    b.use_selected_to_active, maps = False, {}
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for label, kind, space in materials._MAPS:
        img = bpy.data.images.new(f"T_{house.tag}_{name}_{label}", ex["size"], ex["size"], alpha=False)
        img.colorspace_settings.name = space
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        mat.node_tree.nodes.active = node
        bpy.ops.object.bake(type=kind, **({"pass_filter": {"COLOR"}} if kind == "DIFFUSE" else {}))
        path = os.path.join(texdir, f"T_{house.tag}_{name}_{label}.png")
        img.filepath_raw, img.file_format = path, "PNG"
        img.save()
        mat.node_tree.nodes.remove(node)
        maps[label] = path
    m = materials.baked_material(f"{house.tag}_{name}", maps)
    m.name = f"M_{house.tag}_{name}"
    low.data.materials[0] = m
    house.scene.collection.objects.unlink(low)
    low.matrix_world = Matrix()
    p["paint"] = "baked"


# ------------------------------------------------------------ files

def check_import(path, part):
    """Bring one file back in with Blender's plain FBX import and compare it
    with what was built: (name, [what differs])."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, colors_type="LINEAR")
    new = [o for o in bpy.data.objects if o not in before]
    pts = lambda o: np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    bad = []
    mesh = next(o for o in new if not o.name.startswith("UCX_"))
    got, want = pts(mesh), _co(part["obj"].data)
    if len(got) != len(want) or np.abs(got - want).max() > 1e-4:
        bad.append("points")
    if mesh.matrix_world.translation.length > 1e-6:
        bad.append("pivot")
    if mesh.get("physics") != part["physics"]:
        bad.append("physics tag")
    ucx = sorted((o for o in new if o.name.startswith("UCX_")), key=lambda o: o.name)
    if len(ucx) != len(part["ucx"]):
        bad.append("number of collision shapes")
    for a, b in zip(ucx, part["ucx"]):
        A, B = pts(a), _co(b.data)
        if np.abs(A.min(0) - B.min(0)).max() > 1e-4 or np.abs(A.max(0) - B.max(0)).max() > 1e-4:
            bad.append(a.name)
    if part["paint"] in ("masks", "tint"):
        def paint(me):
            a = me.color_attributes[0]
            C = np.empty(len(a.data) * 4, np.float32)
            a.data.foreach_get("color", C)
            return C.reshape(-1, 4)
        A, B = paint(mesh.data), paint(part["obj"].data)
        if A.shape != B.shape or np.abs(A - B).max() > 0.01:
            bad.append("vertex colours")
    size = np.ptp(got, axis=0)
    n = len(ucx)
    for o in new:
        d = o.data
        bpy.data.objects.remove(o)
        if d and d.users == 0:
            bpy.data.meshes.remove(d)
    return size, n, bad


def export_all(params, scene, segs, root, tex, seed):
    ex = params["export"]
    outdir = os.path.join(root, ex["dir"])
    texdir = os.path.join(outdir, "textures")
    os.makedirs(texdir, exist_ok=True)
    peters = load_params(root)["materials"]["recipes"]
    lights = None
    h = House(params, scene, segs, seed)
    walls = h.walls()
    h.floors()
    h.roofs()
    h.door_mats()
    h.structure()
    h.setting()
    h.things(peters_shapes(params, scene, root, seed))
    lights = h.lights()
    sizes = export.bake_walls(scene, walls, params, texdir, f"{h.tag}_")
    bake_stone(h, ex["loose_stone"]["part"], texdir)
    ours, shared = swap_materials(h, tex, texdir, peters)
    rows = []
    for p in h.parts.list:
        p["faces"], p["tris"] = _counts(p["obj"].data)
        p["materials"] = [m.name.split(".")[0] for m in p["obj"].data.materials if m]
        export.write_fbx(p, os.path.join(outdir, f"{p['name']}.fbx"), colors_type="LINEAR")
        loc = np.array(p["obj"].location)
        rows.append({"name": p["name"], "file": f"{p['name']}.fbx", "category": p["category"], "physics": p["physics"],
                     "polygons": p["faces"], "triangles": p["tris"], "materials": p["materials"],
                     "vertex_colour": {"masks": "masks", "tint": "own colour", "clean": "masks, all zero", "baked": "none (own maps)"}[p["paint"]],
                     "collision": [u.name for u in p["ucx"]],
                     **({} if p["category"] == "things" else {"location_ue_cm": ue_point(loc)}), "note": p["note"]})
    textures = sorted(f for f in os.listdir(texdir) if f.endswith(".png"))
    man = {"units": "cm", "up": "Z", "seed_note": f"regenerate with build_house.py --preset {ex['preset']} --stage 9",
           "house_origin_ue_cm": ue_point([*params["preset"]["origin"], 0.0]), "house_yaw_ue_deg": 0.0,
           "frame": "every location is in the same frame as export/manifest.json",
           "replaces_in_peters_export": ex["setting"]["replaces"], "shared_with_peters_export": {
               "setting": ex["setting"]["shared"], "props": dict(sorted(h.shared.items())), "materials": [f"M_{r}" for r in shared]},
           "parts": rows, "placements": h.placements, "lights": lights, "textures": textures}
    with open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(man, fh, indent=1, default=float)
    from . import export_preset_readme
    export_preset_readme.write(os.path.join(outdir, "README.md"), h, man, sizes, ours, shared, mask_looks(params))
    checks = {p["name"]: check_import(os.path.join(outdir, f"{p['name']}.fbx"), p)
              for p in h.parts.list if p["name"] in ex["check_import"]}
    return h, man, checks
