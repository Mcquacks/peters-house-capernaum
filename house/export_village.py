"""The village houses' Unreal export: many small houses in one folder.

It builds on export_preset.py (one FBX per part in centimetres, pivots, UCX_
collision, low-poly walls with their own maps, marks as vertex colours). What
differs:

  * every house stands at its own origin, the corner of its plot, so it can be
    set down anywhere on a map;
  * a thing that several houses own is written once (SM_V_...). Only the wood
    and mud tones differ, and those are materials: each house says which of
    its own tones goes on a shared thing (material_swaps);
  * each house has a manifest: its parts, its default furniture, how one gets
    to the roof, the outline it covers and which sides may touch a neighbour;
  * the folder holds every texture it needs, so the zip works on its own.

The work is cut in three so that it can run side by side: textures() bakes the
shared and recoloured materials, house() does one house from its saved stage 7
file, and finish() joins the lists, checks them and writes the README.
What to export is listed in presets/exports/<name>.json.
"""

import copy
import hashlib
import json
import math
import os
import random
import re
import shutil
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import crooked, export, export_preset, levels, materials, openings, roofs, village_yard
from .export import CM, _co, _counts, _hulls_per_piece, _prisms, hull_points, join_mesh
from .export_checks import Walk, _gap
from .export_preset import House, _shift, ue_point, ue_turn
from .layout import _merge, attach, build_layout, load_params
from .roofs import heights as roof_heights
from .walls import build_box_walls, wall_pieces

SIDES = ("east", "north", "west", "south")


def settings(root, name):
    with open(os.path.join(root, "presets", "exports", f"{name}.json"), encoding="utf-8") as f:
        return {**json.load(f), "name": name}


def _tag(preset):
    kind, _, n = preset.partition("_")
    return {"dsmall": "DSmall"}.get(kind, kind.capitalize()) + n


def _json(path, data):
    with open(path + ".part", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, default=float)
    os.replace(path + ".part", path)


# ------------------------------------------------------------ materials

def _uncoloured(x):
    if isinstance(x, dict):
        return {k: _uncoloured(v) for k, v in x.items() if k not in ("color", "colors")}
    return [_uncoloured(v) for v in x] if isinstance(x, list) else x


def material_plan(root, ex):
    """Which house shows which version of a material: {house: {recipe: name}},
    and what has to be baked: {name: (recipe, house, only the colour)}.
    A version that several houses have is named after the first."""
    with open(os.path.join(root, "presets", "shared", f"{ex['base']}.json"), encoding="utf-8") as f:
        over = json.load(f)
    plain = _merge(load_params(root), over)["materials"]["recipes"]
    use, bake, known = {}, {}, {}
    elsewhere = {r for rs in ex["plain_from"].values() for r in rs}
    for h in ex["houses"]:
        rec = load_params(root, h)["materials"]["recipes"]
        use[h] = {}
        for r, c in rec.items():
            if c == plain.get(r):
                use[h][r] = r if r in elsewhere else f"Village_{r}"
                if r not in elsewhere:                  # plain, but in no other export yet
                    bake.setdefault(f"Village_{r}", (r, h, False))
                continue
            key = r + json.dumps(c, sort_keys=True)
            if key not in known:
                # Not among the plain materials (silver, paints): shared things take the first version.
                whole = f"Village_{r}"
                known[key] = whole if r not in plain and r not in elsewhere and whole not in bake else f"{_tag(h)}_{r}"
                bake[known[key]] = (r, h, r in plain and _uncoloured(c) == _uncoloured(plain[r]))
            use[h][r] = known[key]
    return plain, use, bake


def textures(root, name, tex, seed):
    """Bake the recoloured materials. Only their colour differs from the plain
    one, so roughness and normals are shared with it."""
    ex = settings(root, name)
    work = os.path.join(root, ex["work"], "textures")
    os.makedirs(work, exist_ok=True)
    plain, use, bake = material_plan(root, ex)
    cfg = copy.deepcopy(load_params(root, ex["houses"][0]))
    for nm, (r, h, _) in bake.items():
        cfg["materials"]["recipes"][nm] = load_params(root, h)["materials"]["recipes"][r]
    materials.bake_all(cfg, work, seed, sorted(bake))
    print(f"[village] baked {len(bake)} recoloured materials; {sum(b[2] for b in bake.values())} of them share roughness and normals with the plain one")


def _plain_map(root, ex, tex, r, label):
    """A plain material's map: the very file the other export has, so the same
    name is always the same picture."""
    for who, d in (("peter", ("export", "textures")), ("hanan", ("export", "hanan", "textures"))):
        p = os.path.join(root, *d, f"T_{r}_{label}.png")
        if r in ex["plain_from"][who] and os.path.exists(p):
            return p
    return os.path.join(tex, f"{r}_{label}.png")


def _maps(root, ex, tex, plan, name, outtex):
    """The maps of one material, copied into the export."""
    _, _, bake = plan
    src, colour_only = {}, False
    if name in bake:
        r, _, colour_only = bake[name]
        for label, *_ in materials._MAPS:
            src[label] = (r, _plain_map(root, ex, tex, r, label)) if colour_only and label != "BaseColor" else \
                (name, os.path.join(root, ex["work"], "textures", f"{name}_{label}.png"))
    else:
        src = {label: (name, _plain_map(root, ex, tex, name, label)) for label, *_ in materials._MAPS}
    out = {}
    for label, (n, p) in src.items():
        q = os.path.join(outtex, f"T_{n}_{label}.png")
        if not os.path.exists(q):
            tmp = f"{q}.{os.getpid()}"
            shutil.copyfile(p, tmp)
            try:
                os.replace(tmp, q)
            except PermissionError:                     # another house, exported at the same time, has just put it there
                os.remove(tmp)
                if not os.path.exists(q):
                    raise
        out[label] = q
    return out


# ------------------------------------------------------------ one house

class VillageHouse(House):
    def __init__(self, params, scene, segs, seed, preset, ex, root):
        self.preset, self.vex = preset, ex
        params["export"] = {**params["export"], **ex["export"], "tag": _tag(preset)}
        super().__init__(params, scene, segs, seed)
        self.by_id = {w.id: w for w in segs}
        self.mud_top = roof_heights(params)["mud_top"]
        # What each shared model is made from, over all houses: the same recipe, the same file.
        self.kinds = {}
        for h in ex["houses"]:
            for m, c in load_params(root, h)["home"]["models"].items():
                k = json.dumps(c, sort_keys=True)
                if k not in self.kinds.setdefault(m, []):
                    self.kinds[m].append(k)
        self.few = params["home"]["shape_seeds"]

    # -------------------------------------------------------- walls

    def _fell(self, w, s, z):
        """How far a tumbled wall top has come down at s, for a point at z."""
        out = 0.0
        for x in self.params["stone_walls"].get("slumps", []):
            if x["wall"] == w.id and z > x["from"]:
                r = min(1.0, max(0.0, 1 - abs(s - w.ext - x["at"]) / x["reach"]))
                out = max(out, x["depth"] * r * r * (3 - 2 * r) * (z - x["from"]) / (w.height - x["from"]))
        return out

    def plain_walls(self):
        """The low-poly walls anew: plain boxes, with the same bulge and the
        same broken tops as the stone walls."""
        col = bpy.data.collections["walls_lowpoly"]
        for o in list(col.objects):
            bpy.data.objects.remove(o)
        build_box_walls(self.segs, col)
        sw = self.params["stone_walls"]
        if sw.get("bulge_out"):
            crooked.bulged_low_poly(SimpleNamespace(sw=sw), self.segs, col, sw["bulge_out"]["low_poly_step"], corner=0.45)
        slumps = self.params["stone_walls"].get("slumps", [])
        for wid in sorted({x["wall"] for x in slumps}):
            w = self.by_id[wid]
            for o in bpy.data.collections["walls_lowpoly"].objects:
                if o.name != f"walls_{w.group}" and not o.name.startswith(f"walls_{w.group}_"):
                    continue
                bm = bmesh.new()
                bm.from_mesh(o.data)
                a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
                on = lambda v: abs((np.array(v.co[:2]) - a) @ n) < w.thickness / 2 + 0.02 and -0.3 < (np.array(v.co[:2]) - a) @ u < w.length + 0.3
                near = [f for f in bm.faces if all(on(v) for v in f.verts)]
                geom = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
                for s in np.arange(0.25, w.length, 0.25):
                    geom = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(*w.point(s), 0.0), plane_no=(*u, 0.0))["geom"]
                for v in {x for x in geom if isinstance(x, bmesh.types.BMVert) and x.is_valid}:
                    v.co.z -= self._fell(w, float((np.array(v.co[:2]) - a) @ u), v.co.z)
                bm.to_mesh(o.data)
                bm.free()

    def _wall_boxes(self, w, holes):
        out = super()._wall_boxes(w, holes)
        if not any(x["wall"] == w.id for x in self.params["stone_walls"].get("slumps", [])):
            return out
        done = []
        h = w.thickness / 2
        for s0, s1, z0, z1 in wall_pieces(w):            # in slices, each as high as what still stands
            k = max(1, math.ceil((s1 - s0) / 0.35))
            for i in range(k):
                a, b = s0 + (s1 - s0) * i / k, s0 + (s1 - s0) * (i + 1) / k
                top = z1 - self._fell(w, (a + b) / 2, z1)
                low = min(z0 + self.ex["door_headroom"], top - 0.05) if z0 > 0 else z0
                if top - low > 0.03:
                    done.append(np.array([(*w.point(s, o), z) for z in (low, top) for s in (a, b) for o in (-h, h)]))
        return done

    # -------------------------------------------------------- floors, roofs, the rest

    def floors(self):
        fl = bpy.data.objects["room_floors"]
        cent = np.array([tuple(p.center) for p in fl.data.polygons])[:, :2]
        for r in self.params["roofs"]["rooms"]:
            me = self.join(["room_floors"], [roofs._inside(np.array(r["outline"]), cent)])
            z = fl[f"level_{r['id']}"]
            self.add(f"Floor_{r['id']}", me, "rooms", "static", _floor_prisms(self.params, r, z - self.ex["slab_depth"], z), note="beaten earth")

    def _ladder_gaps(self):
        w = self.params["roofs"]["ladder"]["gap"]
        out = []
        for ld in self.params.get("ladders", []):
            top, u = np.array(ld["top"], float), np.array([-ld["out"][1], ld["out"][0]])
            out.append((top - u * w / 2, top + u * w / 2))
        return out

    def roofs(self):
        from . import stairs
        rc, ex = self.params["roofs"], self.ex
        h = roof_heights(self.params)
        gaps = self._ladder_gaps()
        over = []                                           # there the slab laps over the wall's outer half too
        for r in rc["rooms"]:                               # places where another level's yard or lane goes on
            P = [np.array(p, float) for p in r["outline"]]
            for i, m0, m1 in r.get("open_spans", []):
                a, b = P[i], P[(i + 1) % len(P)]
                e = (b - a) / np.linalg.norm(b - a)
                gaps.append((a + e * m0, a + e * m1))
                over.append((r["id"], a + e * m0, a + e * m1))
            over += [(r["id"], P[i], P[(i + 1) % len(P)]) for i in r.get("open_edges", [])]
        for st in self.params["stairs"]:
            if st.get("to_level"):
                continue
            a, b = stairs.gap_segment(st, h["mud_top"])
            gaps.append((a, b))
        for r in rc["rooms"]:
            obj = bpy.data.objects[f"roof_{r['id']}"]
            me = self.join([obj.name])
            guards = [b for st in self.params["stairs"] if st["roof"] == r["id"]
                      for b in stairs.guard_boxes(st, rc["parapet_thickness"], h["mud_top"] - 0.05, h["mud_top"] + rc["parapet_height"])]
            ucx = export._roof_ucx(me, r["outline"], rc, ex, h["bed"], None, gaps, guards)
            for i, a, b in over:
                if i == r["id"]:
                    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.linalg.norm(b - a) * 0.3
                    n = -n if roofs._inside(np.array(r["outline"]), ((a + b) / 2 + n)[None])[0] else n
                    ucx += _prisms([a, b, b + n, a + n], h["bed"], h["mud_top"])
            tm = obj.data.copy()
            tm.transform(obj.matrix_world)
            isl, stone = export._islands(tm), export._mat_faces(obj, "basalt")
            for k in np.unique(isl[stone]):                 # the roof roller
                P = export._face_points(tm, stone & (isl == k))
                if np.ptp(P, axis=0).max() > ex["roller_min"]:
                    ucx.append(hull_points(P, ex["ucx_max_points"]))
            bpy.data.meshes.remove(tm)
            self.add(f"Roof_{r['id']}", me, "roofs", "static", ucx)

    def _collide(self, how, names, me):
        if how == "pool":
            return _pool_hulls(self.params["pool"])
        if how == "core":                                   # the top step runs on under the roof's edge, so no slit is left between them
            H = super()._collide(how, names, me)
            from . import stairs
            for st in self.params["stairs"]:
                foot, d, _, n, _, tread = stairs.plan(st, roof_heights(self.params)["mud_top"])
                end = np.asarray(foot) + np.asarray(d) * n * tread
                top = [P for P in H if np.linalg.norm(P[:, :2].mean(0) - end) < st["width"]]
                if top:
                    P = max(top, key=lambda P: P[:, 2].max())
                    P = P[P[:, 2] > P[:, 2].max() - 0.06]
                    Q = P + [*(np.asarray(d) * 0.35), 0]
                    H.append(hull_points(np.vstack([P, Q, P - [0, 0, 0.1], Q - [0, 0, 0.1]]), self.ex["ucx_max_points"]))
            return H
        if how == "yard":
            z = float(np.median(np.array([v.co.z for v in bpy.data.objects[names[0]].data.vertices])))
            return [p for c in self.params["courtyards"] for p in _prisms(c["outline"], z - self.ex["slab_depth"], z)]
        if how == "beams":                                  # the fallen beams, not the reeds over them
            o = bpy.data.objects[names[0]]
            tm = o.data.copy()
            tm.transform(o.matrix_world)
            isl, wood = export._islands(tm), np.zeros(len(tm.polygons), bool)
            for r in ("timber_grey", "timber", "wood_grey"):
                wood |= export._mat_faces(o, r)
            out = [P for k in np.unique(isl[wood]) if np.ptp(P := export._face_points(tm, isl == k), axis=0).max() > 0.8]
            bpy.data.meshes.remove(tm)
            return [hull_points(P, self.ex["ucx_max_points"]) for P in out]
        return super()._collide(how, names, me)

    def _named(self, names):
        """The objects of these names; a name that ends in * stands for all that begin so."""
        have = sorted(o.name for o in bpy.data.objects)
        return [m for n in names for m in have if m == n or n.endswith("*") and m.startswith(n[:-1])]

    def forgotten(self):
        """What the pictures show and no part of the export is made from."""
        ex = self.ex
        used = {*self._named([n for s in ex["structure"] for n in s["from"]]), *ex["in_walls"], "room_floors", "door_cloths", "doors",
                *(f"roof_{r['id']}" for r in self.params["roofs"]["rooms"])}
        out = []
        for c in ("walls_stone", "roofs", "stairs", "shade", "openings", "rooms", "yard", "home", "home_other"):
            for o in bpy.data.collections[c].objects if c in bpy.data.collections else []:
                baked = c == "walls_stone" and o.name.startswith(("wall_stones_", "wall_mud_", "wall_lintels_")) and not o.name.startswith("wall_mud_hollow")
                if o.type == "MESH" and o.name not in used and not baked and c not in ex["things_from"]:
                    out.append(o.name)
        return sorted(out)

    def structure(self):
        for s in self.ex["structure"]:
            names = self._named(s["from"])
            if names:
                me = self.join(names)
                self.add(s["name"], me, s["group"], "static", self._collide(s["collision"], names, me), s.get("note", ""), s.get("paint"))

    def door_mats(self):
        if "door_cloths" not in bpy.data.objects:
            return
        ops = {o["id"]: np.array(o["at"], float) for o in self.params["openings"]
               if o["kind"] == "door" and not o.get("blocked") and o["fit"].get("closure") in ("mat", "curtain")}
        obj = bpy.data.objects["door_cloths"]
        isl = export._islands(obj.data)
        cent = np.array([tuple(obj.matrix_world @ p.center) for p in obj.data.polygons])[:, :2]
        owner = np.empty(len(cent), object)
        for k in np.unique(isl):
            m = isl == k
            owner[m] = min(ops, key=lambda i: np.linalg.norm(ops[i] - cent[m].mean(0)))
        kind = {o["id"]: o["fit"].get("closure") for o in self.params["openings"] if o["kind"] == "door" and "fit" in o}
        for k in sorted(ops):
            self.add(f"DoorCloth_{k}", self.join(["door_cloths"], [owner == k]), "doors", "static", (),
                     ("cloth" if kind[k] == "curtain" else "rush mat") + " on its rod; no collision, so the player walks through")

    def gates(self):
        """A pen's wattle hurdle: pivot at its hinge, built standing open."""
        if "doors" not in bpy.data.objects:
            return
        for o in self.params["openings"]:
            f = o.get("fit", {})
            if f.get("closure") != "hurdle":
                continue
            w = self.by_id[o["wall"]]
            op = next(q for q in w.openings if q.id == o["id"])
            cfg, F = self.params["fittings"]["hurdle"], openings._Frame(w, f.get("face", 1))
            lo = f.get("hinge", "lo") == "lo"
            s, sg = (op.lo + cfg["side_gap"], 1) if lo else (op.hi - cfg["side_gap"], -1)
            pivot = F.p(s, w.thickness / 2 - cfg["inset"], 0.0)
            t = math.radians(f.get("open_deg", 0))
            shut, now = F.U * sg, F.U * sg * math.cos(t) + F.V * math.sin(t)
            turn = math.degrees(math.atan2(now[0] * shut[1] - now[1] * shut[0], now[:2] @ shut[:2]))
            me = self.join(["doors"])
            me.transform(Matrix.Translation(-Vector(pivot)))
            ob = self.add(f"Gate_{o['id']}", me, "things", "movable", [hull_points(_co(me), self.ex["ucx_max_points"])],
                          "wattle hurdle, pivot at its hinge; built standing open", pivot=np.zeros(3), link=False)
            M = np.eye(4)
            M[:3, 3] = pivot
            self.placements.append(self._place(f"gate_{o['id']}", ob.name, M, "movable", "fitting", {
                "hinge": {"axis": "Z, through the pivot", "default_state": "open", "closes_yaw_ue_deg": round(-turn, 1)}}))

    # -------------------------------------------------------- things

    def _place(self, name, mesh, M, phys, kind, more):
        return {"name": name.replace(".", "_"), "mesh": mesh, "kind": kind, "physics": phys, "shared_with_peter": False,
                "location_ue_cm": ue_point(M[:3, 3]), "rotation_ue_deg": dict(zip(("pitch", "yaw", "roll"), ue_turn(M))),
                "scale": [round(float(np.linalg.norm(M[:3, i])), 4) for i in range(3)],
                "matrix_world_m": np.round(M, 5).tolist(), **more}

    def _model_name(self, model):
        """SM_V_<model>, with a number if houses make it differently, and a
        letter for which of the few shapes it is."""
        ways = self.kinds.get(model, [])
        c = json.dumps(self.params["home"]["models"].get(model, {}), sort_keys=True)
        n = "" if len(ways) < 2 else f"_{ways.index(c) + 1}"
        shape = random.Random(f"{self.seed}:shape:{model}").choice(self.few)
        return f"V_{model}{n}_{'abcdefgh'[self.few.index(shape)]}"

    def _ladder_hull(self, me):
        P = _co(me)
        return [hull_points(P[P[:, 2] < self.mud_top - 0.05], self.ex["ucx_max_points"])]

    def things(self):
        ex = self.ex
        self.placements, made, self.shared_parts = [], {}, set()
        used = set(self._named([n for s in ex["structure"] for n in s["from"]])) | set(ex["in_walls"]) | {"room_floors", "door_cloths", "doors"}
        fixed, soft = tuple(ex["fixed_things"]), tuple(ex["no_collision"])
        fitted, furnished = tuple(ex["fittings"]), ("home", "home_other", "yard")
        tag = self.tag
        for c in ex["things_from"]:
            for o in sorted(bpy.data.collections[c].objects, key=lambda o: o.name) if c in bpy.data.collections else []:
                if o.type != "MESH" or o.name in used or o.name.startswith("wall_stones_stair"):
                    continue
                phys = "static" if o.name.startswith(fixed) else "movable"
                shared = "model" in o.keys() and o.data.name == f"model_{o['model']}"
                key = (o.data.name, phys)
                if key not in made:
                    me = self._thing_mesh(o)
                    if o.name.startswith("ladder_"):
                        ucx = self._ladder_hull(me)
                    else:
                        ucx = () if o.name.startswith(soft) else [hull_points(_co(me), ex["ucx_max_points"])]
                    model, shared = shared, shared and not self.vex.get("own_things")   # a house alone: its things are its own
                    name = self._model_name(o["model"])[0 if shared else 2:] if model else ex["names"].get(o.name) or o.name.replace(".", "_")
                    self.tag = name.split("_")[0] if shared else tag
                    ob = self.add(name[2:] if shared else name, me, "things", phys, ucx, ex["notes"].get(o.name, ""), pivot=np.zeros(3), link=False)
                    self.tag = tag
                    if shared:
                        self.shared_parts.add(ob.name)
                    made[key] = ob.name
                more = {}
                if "state_of" in o.keys():
                    more = {"state_of": o["state_of"], "shown": "at night, in place of the open one"}
                kind = "fitting" if o.name.startswith(fitted) or c not in furnished else "furniture"
                self.placements.append(self._place(o.name, made[key], np.array(o.matrix_world), phys, kind, {**more, **self._moves(o)}))

    # -------------------------------------------------------- the plot

    def silhouette(self, cell=0.04):
        """The ground the house covers, roof edges, beam ends and spouts
        included: (outline in metres, a test for 'is this point outside')."""
        objs = [o for n in ("walls_stone", "roofs", "stairs", "shade", "openings") if n in bpy.data.collections
                for o in bpy.data.collections[n].objects if o.type == "MESH" and not o.name.startswith("ladder_")]
        V, F = [], []
        for o in objs:
            n = len(V)
            V += [o.matrix_world @ v.co for v in o.data.vertices]
            F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
        tree = BVHTree.FromPolygons(V, F)
        P = np.array(V)[:, :2]
        found = levels.partner(self.root, self.preset)
        up = load_params(self.root, found[0]) if found and "level" not in self.params else None
        if up:                                               # the hill between a lower level's side walls belongs to the house
            P = np.vstack([P, *(np.array(q["outline"], float) for q in [*up["courtyards"], *up["roofs"]["rooms"]])])
        lo = P.min(0) - 3 * cell
        nx, ny = (np.ceil((P.max(0) + 3 * cell - lo) / cell)).astype(int)
        full = np.zeros((nx, ny), bool)
        for i in range(nx):
            for j in range(ny):
                full[i, j] = tree.ray_cast(Vector((lo[0] + (i + 0.5) * cell, lo[1] + (j + 0.5) * cell, 50)), Vector((0, 0, -1)))[0] is not None
        if up:
            X, Y = np.meshgrid(lo[0] + (np.arange(nx) + 0.5) * cell, lo[1] + (np.arange(ny) + 0.5) * cell, indexing="ij")
            for q in [*up["courtyards"], *up["roofs"]["rooms"]]:
                full |= roofs._inside(np.array(q["outline"], float), np.column_stack([X.ravel(), Y.ravel()])).reshape(full.shape)
        out, todo = np.zeros_like(full), [(0, 0)]            # flood in from the corner: the rest is the house and its yard
        out[0, 0] = True
        while todo:
            i, j = todo.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < nx and 0 <= b < ny and not out[a, b] and not full[a, b]:
                    out[a, b] = True
                    todo.append((a, b))
        inside = ~out
        nxt = {}
        for i, j in np.argwhere(inside):                     # the edges of the filled cells, house on the left
            for (di, dj), (p, q) in {(0, -1): ((i, j), (i + 1, j)), (1, 0): ((i + 1, j), (i + 1, j + 1)),
                                     (0, 1): ((i + 1, j + 1), (i, j + 1)), (-1, 0): ((i, j + 1), (i, j))}.items():
                if not inside[i + di, j + dj]:
                    nxt.setdefault(p, []).append(q)
        loops = []
        while nxt:
            p = next(iter(nxt))
            loop = [p]
            while True:
                q = nxt[p].pop()
                if not nxt[p]:
                    del nxt[p]
                if q == loop[0]:
                    break
                loop.append(q)
                p = q
            loops.append(loop)
        L = np.array(max(loops, key=len), float) * cell + lo
        L = _simple(np.vstack([L, L[:1]]), cell * 1.6)[:-1]

        def outside(p):
            i, j = ((np.asarray(p) - lo) / cell).astype(int)
            return not (0 <= i < nx and 0 <= j < ny) or bool(out[i, j])
        return L, outside

    def sides(self, outside):
        """What is on each side of the house, and may a neighbour stand against it."""
        S = {s: {"may_touch": True, "because": [], "walls": []} for s in SIDES}

        def which(n):                                       # a slanted wall looks out on two sides
            a = math.degrees(math.atan2(n[1], n[0])) % 360 / 90
            k = int(round(a)) % 4
            return [SIDES[k]] if abs(a - round(a)) < 0.25 else [SIDES[int(a)], SIDES[(int(a) + 1) % 4]]

        def out_of(w, s):
            for k in (1, -1):
                if outside(np.array(w.point(s)) + np.array(w.n) * k * (w.thickness / 2 + 0.55)):
                    return np.array(w.n) * k
        door = None
        for w in self.segs:
            ns = [n for s in np.linspace(0.15, w.length - 0.15, 7) if (n := out_of(w, s)) is not None]
            for s in which(ns[0]) if ns else ():
                S[s]["walls"].append(w.id)
            for op in w.openings:
                n = out_of(w, (op.lo + op.hi) / 2)
                if n is not None:
                    for s in which(n):
                        S[s]["because"].append(f"{op.kind} ({op.id})")
                    if op.id == "street_door":
                        door = ("-".join(sorted(which(n), key=("north", "south", "east", "west").index)), n, w.point((op.lo + op.hi) / 2), op.sill)
        _, cfg = roofs.plan_roofs(copy.deepcopy(self.params))
        for r in cfg["rooms"]:
            P = np.array(r["outline"], float)
            for p in cfg["_spouts"][r["id"]]:
                d = [export._seg_dist(p[None], P[i], P[(i + 1) % len(P)])[0][0] for i in range(len(P))]
                i = int(np.argmin(d))
                e = P[(i + 1) % len(P)] - P[i]
                n = np.array([e[1], -e[0]]) / np.linalg.norm(e)
                if roofs._inside(P, (p + n * 0.3)[None])[0]:
                    n = -n
                if outside(p + n * 0.95):
                    for s in which(n):
                        S[s]["because"].append(f"roof spout ({r['id']})")
        for s in S.values():
            s["may_touch"] = not s["because"] and bool(s["walls"])
        return S, door


def _simple(P, tol):
    """The same line with fewer points (Douglas and Peucker)."""
    if len(P) < 3:
        return P
    a, b = P[0], P[-1]
    if np.allclose(a, b):
        k = int(np.argmax(np.linalg.norm(P - a, axis=1)))
        return np.vstack([_simple(P[:k + 1], tol)[:-1], _simple(P[k:], tol)])
    d = export._seg_dist(P, a, b)[0]
    k = int(np.argmax(d))
    if d[k] <= tol:
        return np.array([a, b])
    return np.vstack([_simple(P[:k + 1], tol)[:-1], _simple(P[k:], tol)])


def _digest(p):
    me = p["obj"].data
    h = hashlib.sha256(np.round(_co(me), 5).tobytes())
    h.update(json.dumps([m.name for m in me.materials if m]).encode())
    return h.hexdigest()[:16]


def _swap(h, root, ex, tex, plan, outtex):
    """mat_<recipe> -> M_<name>. A house's own parts get its own tones; shared
    things keep the plain ones. Returns {plain name: the house's own}."""
    made, swaps, use = {}, {}, plan[1][h.preset]
    for p in h.parts.list:
        me = p["obj"].data
        for i, m in enumerate(me.materials):
            if m is None or not m.name.startswith("mat_"):
                continue
            r = re.sub(r"\.\d+$", "", m.name[4:])
            whole = r if f"Village_{r}" not in plan[2] else f"Village_{r}"
            name = whole if p["name"] in h.shared_parts else use[r]
            if name != use[r]:
                swaps[f"M_{whole}"] = f"M_{use[r]}"
            if name not in made:
                maps = _maps(root, ex, tex, plan, name, outtex)
                made[name] = materials.baked_material(name, maps)
                made[name].name = f"M_{name}"
            me.materials[i] = made[name]
    for a, b in swaps.items():                       # the tone's maps must be there too
        _maps(root, ex, tex, plan, b[2:], outtex)
    return swaps


def house(root, name, preset, tex, seed, only_walk=False):
    """Export one house from its saved stage 7 file, and walk through it.
    only_walk: write nothing, just the walk."""
    ex = settings(root, name)
    params = load_params(root, preset)
    seed += params["preset"]["seed"]
    segs = build_layout(params)
    attach(params, segs)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root, f"{params['preset']['blend']}_stage7.blend"))
    scene = bpy.context.scene
    village_yard.stains(params)
    for s in params["materials"]["grime"]["stains"]:         # no salt is kept here: that channel holds sun-bleached patches
        s["mask"] = "salt" if s["mask"] == "pale" else s["mask"]
    outdir = os.path.join(root, ex["dir"])
    outtex, work = os.path.join(outdir, "textures"), os.path.join(root, ex["work"])
    os.makedirs(outtex, exist_ok=True)
    os.makedirs(work, exist_ok=True)
    plan = material_plan(root, ex)
    h = VillageHouse(params, scene, segs, seed, preset, ex, root)
    h.root = root
    L, outside = h.silhouette()
    sides, door = h.sides(outside)
    h.plain_walls()
    walls = h.walls()
    h.floors()
    h.roofs()
    h.door_mats()
    h.structure()
    h.things()
    h.gates()
    lost = h.forgotten()
    print(f"[village] {preset}: seen in the pictures but not exported: {lost or 'nothing'}{'   <-- FAILS' if lost else ''}")
    if only_walk:
        print(f"[sides] {preset}: {json.dumps({'street_door': door and door[0], 'may_touch': [s for s in SIDES if sides[s]['may_touch']]})} {({s: v['because'] for s, v in sides.items() if v['because']})}")
        return walk(h, params, ex, door, roof_way(h))
    sizes = export.bake_walls(scene, walls, params, outtex, f"{h.tag}_")
    swaps = _swap(h, root, ex, tex, plan, outtex)
    rows, bad = [], [f"not exported: {n}" for n in lost]
    for p in h.parts.list:
        p["faces"], p["tris"] = _counts(p["obj"].data)
        mats = [re.sub(r"\.\d+$", "", m.name) for m in p["obj"].data.materials if m]
        path = os.path.join(outdir, f"{p['name']}.fbx")
        tmp = os.path.join(outdir, f"{p['name']}.{os.getpid()}.fbx")
        export.write_fbx(p, tmp, colors_type="LINEAR")
        os.replace(tmp, path)
        shared = p["name"] in h.shared_parts
        rows.append({"name": p["name"], "file": f"{p['name']}.fbx", "category": p["category"], "shared": shared, "physics": p["physics"],
                     "triangles": p["tris"], "materials": mats, "collision": [u.name for u in p["ucx"]],
                     "vertex_colour": {"masks": "masks", "tint": "own colour", "clean": "masks, all zero", "baked": "none (own maps)"}[p["paint"]],
                     **({} if p["category"] == "things" else {"location_ue_cm": ue_point(np.array(p["obj"].location))}),
                     "note": p["note"], "digest": _digest(p)})
    keep = ex["check_import"]
    for p in h.parts.list:
        if any(p["name"].endswith(k) or k in p["name"] for k in keep):
            size, n, wrong = export_preset.check_import(os.path.join(outdir, f"{p['name']}.fbx"), p)
            print(f"[village] {preset}: re-import {p['name']}: {np.round(size, 3).tolist()} m, {n} UCX; differs in: {wrong or 'nothing'}{'   <-- FAILS' if wrong else ''}")
            bad += [p["name"]] if wrong else []
    way = roof_way(h)
    bad += walk(h, params, ex, door, way)
    W = params["preset"]["plot"]
    said = params.get("plot_sides")
    now = {"street_door": door and door[0], "may_touch": [s for s in SIDES if sides[s]["may_touch"]]}
    if said != now:
        print(f"[village] {preset}: the preset says {said}, the house has {json.dumps(now)}   <-- FAILS")
        bad.append("plot sides")
    man = {"house": preset, "title": params["preset"]["title"], "type": ex["type"], "household": ex["households"][preset.rstrip("m")],
           "mirror_of": preset[:-1] if preset.endswith("m") else None, **_level(root, preset), "units": "cm", "up": "Z",
           "origin": "the south-west corner of its plot, at street level; Unreal X = east, Y = south",
           "plot_cm": [W[0] * CM, W[1] * CM], "outline_ue_cm": [ue_point([*p, 0])[:2] for p in L],
           "covers_ue_cm": {"min": [round(L[:, 0].min() * CM, 1), round(-L[:, 1].max() * CM, 1)], "max": [round(L[:, 0].max() * CM, 1), round(-L[:, 1].min() * CM, 1)]},
           "sides": sides, "street_door": door and {"side": door[0], "at_ue_cm": ue_point([*door[2], door[3]]), "faces_yaw_ue_deg": round(-math.degrees(math.atan2(door[1][1], door[1][0])), 1), "part": f"SM_{h.tag}_StreetDoor_leaf"},
           "way_to_the_roof": way, "material_swaps": dict(sorted(swaps.items())), "furniture_set": f"{preset} (default)",
           "wall_maps": {g: {"pixels": s, "area_m2": round(a, 1)} for g, (s, a) in sizes.items()}, "parts": rows,
           "placements": [{k: v for k, v in p.items() if k != "shared_with_peter"} for p in h.placements]}
    man["triangles"] = {"building": sum(r["triangles"] for r in rows if r["category"] != "things"),
                        "things": sum(next(r["triangles"] for r in rows if r["name"] == p["mesh"]) for p in h.placements if "state_of" not in p)}
    _json(os.path.join(outdir, f"{preset}.json"), man)
    print(f"[village] {preset}: {len(rows)} files ({len(h.shared_parts)} of shared things), {len(h.placements)} placements, triangles {man['triangles']}, "
          f"covers {man['covers_ue_cm']}, touch {now['may_touch']}, because {({s: v['because'] for s, v in sides.items() if v['because']})}")
    print(f"[village] {preset}: failures: {bad or 'none'}")
    return man


def _level(root, preset):
    """A house on two levels is two models: how the other one stands to this."""
    found = levels.partner(root, preset)
    if not found:
        return {}
    return {"other_level": {"_": "set the other level's origin at the same x and y as this one's, this much higher (or lower)", "house": found[0], "higher_by_cm": round(found[1] * CM, 1)}}


# ------------------------------------------------------------ up to the roof

def roof_way(h, ladder=False):
    """How one gets up. A house may have steps and, to roofs apart, ladders."""
    p = h.params
    if p.get("ladders") and p["stairs"] and not ladder:
        more = [roof_way(h, ld) for ld in p["ladders"][1:]]
        return {**roof_way_steps(h), "ladder": roof_way(h, True), **({"more_ladders": more} if more else {})}
    if p.get("ladders"):
        ld = ladder if isinstance(ladder, dict) else p["ladders"][0]
        o = bpy.data.objects[f"ladder_{ld['id']}"]
        P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        out = np.array([*ld["out"], 0.0])
        lo, hi = (P[m].mean(0) for m in (P[:, 2] < P[:, 2].min() + 0.1, P[:, 2] > P[:, 2].max() - 0.2))
        at = lambda z: lo + (hi - lo) * (z - lo[2]) / (hi[2] - lo[2])
        foot, top = at(0.0), at(h.mud_top)
        d = (top - foot) / np.linalg.norm(top - foot)
        step_off = np.array([*(np.array(ld["top"]) - out[:2] * 0.75), h.mud_top])
        part = h.ex["names"].get(f"ladder_{ld['id']}", "Ladder")
        return {"kind": "ladder", "part": f"SM_{h.tag}_{part}", "climb": {
            "_": "make this a climbing volume: the player goes from 'foot' to 'top' in front of the ladder and steps off at 'step_off', on the roof",
            "foot_ue_cm": ue_point(foot + out * 0.38), "top_ue_cm": ue_point(top + out * 0.38), "step_off_ue_cm": ue_point(step_off),
            "faces_yaw_ue_deg": round(-math.degrees(math.atan2(-out[1], -out[0])), 1), "width_cm": 60.0, "depth_cm": 70.0,
            "leans_deg": round(math.degrees(math.asin(d[2])), 1)}, "_m": {"foot": foot + out * 0.38, "top": top + out * 0.38, "off": step_off}}
    return roof_way_steps(h)


def _floor_prisms(params, room, z0, z1):
    """A room's floor as convex prisms, open where steps come up through it or
    a bath is sunk into it."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    holes = [np.array(q, float) for q in params.get("furnish", {}).get("floor", {}).get("pits", {}).get(room["id"], [])]
    if (params.get("pool") or {}).get("room") == room["id"]:
        holes = [np.array(params["pool"]["corners"], float)]
    if not holes:
        return _prisms(room["outline"], z0, z1)
    P, E = [], []
    for L in [room["outline"], *holes]:
        E += [(len(P) + i, len(P) + (i + 1) % len(L)) for i in range(len(L))]
        P += [Vector(p) for p in L]
    co, _, faces, *_ = delaunay_2d_cdt(P, E, [], 0, 1e-6)
    out, O = [], np.array(room["outline"], float)
    for f in faces:
        T = np.array([co[i][:] for i in f])
        m = T.mean(0)[None]
        if roofs._inside(O, m)[0] and not any(roofs._inside(q, m)[0] for q in holes):
            out.append(np.array([(*p, z) for z in (z0, z1) for p in T]))
    return out


def _pool_hulls(c):
    """A sunken bath: a block for every step (the last one is its floor) and
    one for each of the four sides, so that nobody slips behind the stones."""
    A, B, C, D = (np.array(p, float) for p in c["corners"])
    n, long = c["steps"], np.linalg.norm(D - A)
    run, low = (long - c["bottom"]) / n / long, -c["depth"] - 0.25
    box = lambda P, z0, z1: np.array([(*p, z) for z in (z0, z1) for p in P])
    at = lambda u, v: (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v
    out = []
    for k in range(n):
        v0, v1 = k * run, (k + 1) * run if k < n - 1 else 1.0
        out.append(box([at(0, v0), at(1, v0), at(1, v1), at(0, v1)], low, -c["depth"] * (k + 1) / n))
    mid = (A + B + C + D) / 4
    for P, Q in ((A, B), (B, C), (C, D), (D, A)):
        o = np.array([P[1] - Q[1], Q[0] - P[0]]) / np.linalg.norm(Q - P)
        o = o if (P - mid) @ o > 0 else -o
        out.append(box([P, Q, Q + o * 0.2, P + o * 0.2], low, 0.04))
    return out


def roof_way_steps(h):
    st = h.params["stairs"][0]
    return {"kind": "level_above" if st.get("to_level") else "steps", "part": f"SM_{h.tag}_Steps", "steps": st["risers"], "rise_cm": round(h.mud_top / st["risers"] * CM, 1), "tread_cm": round(st["tread"] * CM, 1)}


# ------------------------------------------------------------ walking through

def walk(h, params, ex, door, way):
    """A player-sized shape goes from the street through every room, over the
    yard and up to every roof; and with the door shut it stays outside."""
    c = {**ex["walk"], "leaves": [[q["name"], q["name"] + "_bar"] for q in h.placements if "hinge" in q and q["name"].startswith("door_")]}
    W = params["preset"]["plot"]
    c["area"] = [-2.013, W[0] + 2.0, -2.017, W[1] + 2.0]      # off the round numbers: a probe down a seam between two slabs falls through
    if door:
        start = np.array([*(np.array(door[2]) + door[1] * 1.0), door[3]])
    else:                                                     # the upper level: one comes up the steps into its yard
        start = np.array([*params["checks"]["from"], 0.0])
    high, found = bool(door) and door[3] > 0, levels.partner(h.root, h.preset)
    if high:                                                  # the lane is up there
        y0 = door[2][1] + 0.12
        c["beyond"] = [np.array([(x, y, z) for x in c["area"][:2] for y in (y0, c["area"][3]) for z in (door[3] - 0.3, door[3])])]
    elif found and "level" not in params:                     # the upper level's yard, at the head of the steps
        above = load_params(h.root, found[0])
        c["beyond"] = [p for q in [*above["courtyards"], *(r for r in above["roofs"]["rooms"] if "eaves" in r)] for p in _floor_prisms(above, q, found[1] - 0.1, found[1])]
    P_ = {**params, "export": {**params["export"], "walk": c}}
    bad, preset = [], h.preset

    def say(name, ok, text):
        print(f"[walk] {preset}: {name}: {text}{'' if ok else '   <-- FAILS'}")
        if not ok:
            bad.append(name)

    def near(P, p, z=None):
        q = P if z is None else P[np.abs(P[:, 2] - z) < 0.25]
        return np.linalg.norm(q[:, :2] - np.asarray(p)[:2], axis=1).min() if len(q) else 99.0
    w = Walk(h, P_)
    if high:                                                  # down the steps to begin with
        w = Walk(h, {**P_, "export": {**P_["export"], "walk": {**c, "step": c["stairs_step"]}}})
    P = w.reach(start, c["radius"], c["height"])
    say("size", True, f"{c['radius'] * 2:.2f} m wide, {c['height']:.2f} m tall; {len(w.shapes)} shapes, {len(P)} standing places reached")
    for name, p in params["checks"]["to"].items():
        if name in ("ladder", "roof steps"):
            continue
        d = near(P, p, 0.0)
        say(name, d < c["within"], f"gets to within {d * 100:.0f} cm")
    up = Walk(h, {**P_, "export": {**P_["export"], "walk": {**c, "step": c["stairs_step"]}}})
    lad, R = way if way["kind"] == "ladder" else way.get("ladder"), np.empty((0, 3))
    if way["kind"] in ("steps", "level_above"):
        R = up.reach(start, c["radius"], c["height"])
    if "pool" in params:                                      # down into the bath, and out of it again
        q, k = np.array(params["pool"]["corners"], float), params["pool"]
        low = [*(q[2:].mean(0) * 0.85 + q[:2].mean(0) * 0.15), -k["depth"]]
        # as on a stair (see "_walk" in the export settings): past the edge of the second step behind, and the kerb (4 cm)
        wet = Walk(h, {**P_, "export": {**P_["export"], "walk": {**c, "step": 2 * k["depth"] / k["steps"] + 0.06}}})
        say("steps of the bath", k["depth"] / k["steps"] < 0.45, f"{k['depth'] / k['steps'] * 100:.0f} cm each")
        d = near(wet.reach(start, c["radius"], c["height"]), low, low[2])
        say("down into the bath", d < c["within"], f"gets to within {d * 100:.0f} cm of its floor")
        d = near(wet.reach(np.array(low), c["radius"], c["height"]), start, start[2])
        say("out of the bath", d < 0.5, f"gets back to within {d * 100:.0f} cm of the street door")
    if "beyond" in c and not high:
        d = near(R, above["checks"]["from"], found[1])
        say("up into the yard above", d < c["within"], f"gets to within {d * 100:.0f} cm of its entrance")
    for lad in [q for q in (lad, *way.get("more_ladders", [])) if q]:
        k = lad.pop("_m")
        d = near(P, k["foot"], 0.0)
        say(f"foot of the ladder {lad['part']}", d < 0.3, f"gets to within {d * 100:.0f} cm")
        hits = set()
        for t in np.linspace(0.05, 1, 40):                  # up in front of the ladder
            q = k["foot"] + (k["top"] - k["foot"]) * t
            for s in up.shapes:
                if "Ladder" in s.name or s.name.startswith("ladder"):
                    continue
                if s.hi[2] > q[2] + 0.1 and s.lo[2] < q[2] + c["height"] and ((s.lo[:2] < q[:2] + 0.25) & (s.hi[:2] > q[:2] - 0.25)).all():
                    H = s.slice(q[2] + 0.1, q[2] + c["height"])
                    if len(H) and _gap(q[None, :2], H)[0] < 0.25:
                        hits.add(s.name)
        say("climbing the ladder", not hits, f"in the way: {sorted(hits) or 'nothing'}")
        R2 = up.reach(k["off"], c["radius"], c["height"])
        R = np.vstack([R, R2[R2[:, 2] > h.mud_top - 0.4]])
    for r in params["roofs"]["rooms"]:
        O = np.array(r["outline"])
        m = O.mean(0)
        d = near(R, m, h.mud_top)
        say(f"roof of {r['id']}", d < 0.45, f"gets to within {d * 100:.0f} cm of its middle")
    if not door:
        return bad
    shut = Walk(h, P_, opened=False)
    P = shut.reach(start, c["radius"], c["height"])
    first = next(iter(params["checks"]["to"].values()))
    d = near(P, first, 0.0 if high else None)
    say("street door shut", d > 0.5, f"keeps the player out (nearest {d:.2f} m)")
    if way["kind"] in ("steps", "level_above") and bad:                       # what is in the way on the steps?
        from . import stairs
        foot, d, o, n, rise, tread = stairs.plan(params["stairs"][0], h.mud_top)
        for i in range(n + 3):
            z = min(i, n) * rise - 0.05
            Q = [np.asarray(foot) + np.asarray(d) * (i - e) * tread + np.asarray(o) * k for e in (0.9, 0.5, 0.1) for k in (0.31, 0.4, 0.5, 0.6)]
            hit = [(s.name, s.lo.round(2).tolist(), s.hi.round(2).tolist()) for s in up.shapes if s.hi[2] > z + c["stairs_step"] and s.lo[2] < z + c["height"]
                   and len(H := s.slice(z + c["stairs_step"], z + c["height"])) and _gap(np.array(Q)[:, :2], H).min() < c["radius"]]
            tops = sorted({round(float(x), 2) for k, x in up.nodes if np.linalg.norm(up.Q[k] - Q[5]) < 0.06})
            print(f"[walk] {preset}: on step {i}, z {z:.2f}, at {Q[5][:2].round(2).tolist()}, reached {near(R, Q[5], z):.2f} m; floors there {tops}: {hit}")
    return bad


# ------------------------------------------------------------ the folder as a whole

def finish(root, name):
    """Join the houses' lists, check that the folder is whole, write the README."""
    ex = settings(root, name)
    out = os.path.join(root, ex["dir"])
    men = []
    for h in ex["houses"]:
        with open(os.path.join(out, f"{h}.json"), encoding="utf-8") as f:
            men.append(json.load(f))
    bad, shared, need, tex = [], {}, set(), set()
    for m in men:
        for r in m["parts"]:
            need.add(r["file"])
            if r["shared"]:
                q = shared.setdefault(r["name"], {**{k: v for k, v in r.items() if k != "shared"}, "in_houses": []})
                q["in_houses"].append(m["house"])
                if q["digest"] != r["digest"]:
                    bad.append(f"{r['name']} differs in {m['house']}")
        have = {r["name"] for r in m["parts"]}
        bad += [f"{m['house']}: {p['name']} has no part" for p in m["placements"] if p["mesh"] not in have]
        mats = {x for r in m["parts"] for x in r["materials"]} | set(m["material_swaps"].values())
        tex |= {f"T_{x[2:]}" for x in mats}
    files = {f for f in os.listdir(out) if f.endswith(".fbx")}
    bad += [f"missing {f}" for f in sorted(need - files)] + [f"left over {f}" for f in sorted(files - need)]
    maps, mat_maps = set(os.listdir(os.path.join(out, "textures"))), {}
    plan = material_plan(root, ex)
    for t in sorted(tex):
        n = t[2:]
        r, colour = (plan[2][n][0], plan[2][n][2]) if n in plan[2] else (n, False)
        mat_maps[f"M_{n}"] = {lab: f"T_{r if colour and lab != 'BaseColor' else n}_{lab}.png" for lab, *_ in materials._MAPS}
        bad += [f"missing {f}" for f in mat_maps[f"M_{n}"].values() if f not in maps]
    bad += [f"unused {f}" for f in sorted(maps - {f for q in mat_maps.values() for f in q.values()})]
    for who, d in (("peter", ("export", "textures")), ("hanan", ("export", "hanan", "textures"))):      # the same name must be the same file
        for r in ex["plain_from"][who]:
            for lab, *_ in materials._MAPS:
                a, b = os.path.join(root, *d, f"T_{r}_{lab}.png"), os.path.join(out, "textures", f"T_{r}_{lab}.png")
                if os.path.exists(b):
                    if not os.path.exists(a):
                        bad.append(f"{who}'s export has no T_{r}_{lab}")
                    elif open(a, "rb").read() != open(b, "rb").read():
                        bad.append(f"T_{r}_{lab} is not the one in {who}'s export")
    rec = {k: v for h in reversed(ex["houses"]) for k, v in load_params(root, h)["materials"]["recipes"].items()} | plan[0]
    t0 = load_params(root, ex["houses"][0])["materials"]["bake"]["tile"]
    man = {"type": ex["type"], "units": "cm", "up": "Z", "houses": [{k: m[k] for k in ("house", "title", "household", "mirror_of", "plot_cm", "covers_ue_cm", "triangles")} |
                                                                  {"manifest": f"{m['house']}.json", "street_door": m["street_door"] and m["street_door"]["side"], **({"other_level": m["other_level"]} if "other_level" in m else {}), "may_touch": [s for s in SIDES if m["sides"][s]["may_touch"]],
                                                                   "way_to_the_roof": m["way_to_the_roof"]["kind"]} for m in men],
           "shared_things": [shared[k] for k in sorted(shared)], "materials": mat_maps,
           "tile_m": {f"M_{n}": rec[plan[2][n][0] if n in plan[2] else n].get("tile", t0) for n in (t[2:] for t in sorted(tex)) if (plan[2][n][0] if n in plan[2] else n) in rec}}
    _json(os.path.join(out, "village.json"), man)
    from . import export_village_readme
    export_village_readme.write(os.path.join(out, "README.md"), ex, men, man, load_params(root, ex["houses"][0]),
                                [s for h in ex["houses"] for s in load_params(root, h)["materials"]["grime"].get("marks", [])])
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print(f"[village] {len(need)} FBX files, {len(shared)} of them shared things (used {sum(len(q['in_houses']) for q in shared.values())} times), {len(maps)} textures, {size / 1e6:.0f} MB")
    print(f"[village] whole folder: failures: {bad or 'none'}")
    return bad
