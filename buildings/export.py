"""The buildings' Unreal export: export/buildings/.

    python -m buildings.export textures ZIP ...        take the houses' maps out of their exports
    python -m buildings.export textures [RECIPE ...]   bake the maps the houses do not have
    python -m buildings.export build KEY ...           write a building's files and read them back ("tomb1_m": the mirrored one)
    python -m buildings.export finish                  join the lists and write the README

With BUILDING_SET=rest in the environment all of this (and export_walk, export_view) is about the
162 later buildings, in export/lake_buildings.

Each step can run side by side with others of its kind. The conventions are
those of the houses (house/export.py): centimetres, one FBX for each part,
UCX_ collision in the same file, props written once and placed by a list.
What differs: every building part has its origin at the building's own origin,
stones are lighter than in the pictures (thinned by DETAIL), and every mesh
carries its colours in one vertex colour layer (see README)."""

import hashlib
import json
import os
import re
import shutil
import sys
import zipfile

import bpy
import numpy as np
import shapely
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon
from shapely.ops import unary_union

from house import export as hx
from house import materials
from house.export_preset import _own_colour, _paint, check_import, ue_point, ue_turn

from .build import RECIPES, ROOT, make, settings
from .catalog import CATALOG
from .masonry import polys
from .plans import every, find

# Two sets, each a folder that works alone: the 15 first buildings (groups 1 to 4), and the rest (5 to 10).
REST = os.environ.get("BUILDING_SET", "first") == "rest"
OUT = os.path.join(ROOT, "export", "lake_buildings" if REST else "buildings")
TEX = os.path.join(OUT, "textures")
LISTS = os.path.join(ROOT, "textures", "work_buildings")                    # each run's own notes, joined by finish()

# Built more than once in the game, so a mirrored one is worth having.
MIRRORED = ("oven2", "oven3", "wine3", "press2", "post", "tomb1", "tomb2", "tomb3", "floor2", "tower1", "tower2", "fold1", "fold2",
            "shop1", "shop2", "shop3", "shop4", "shop5", "fieldhut1", "fieldhut2", "wine_a", "wine_b", "wine_c", "oldtombs", "dove1", "cove", "cistern2", "pen1", "pen2", "pen3")
DETAIL = {"stone": 0.2}                                                    # share of the triangles kept...
MOST = 1_500_000                                                           # ...and no more triangles than this in one mesh
GROUPS = {"stone": "Stone", "wood": "Wood", "roof": "Roof", "fittings": "Fittings", "ground": "Ground", "water": "Liquid", "parapet": "Parapet", "plaster": "Plaster", "plants": "Plants"}
NOTES = {"plants": "reeds and weeds, no collision, for your own plants to replace", "stone": "walls and stonework", "wood": "beams, posts, lintels, benches", "roof": "flat roofs, reed roofs, awnings", "fittings": "things fixed in place",
         "ground": "earth floors laid by the builders", "water": "water, oil or dye standing in basins; use your own liquid material if you like",
         "parapet": "mud parapet round the roof", "plaster": "lime plaster on the walls, and the straight parapets, of the Roman post and bath"}


def keys():
    from .plans import first
    return [k for p in every() if (p.key in first()) != REST for k in ([p.key, p.key + "_m"] if p.key in MIRRORED else [p.key])]


def tag(key):
    k = key.removesuffix("_m")
    return k[0].upper() + k[1:] + ("M" if k != key else "")


# ------------------------------------------------------------ materials

def textures(source, only=None):
    """The maps of the building materials the houses do not have are baked;
    all others are the very files of the houses' exports, under the same names
    (source: folders or zips of those exports, the houses' tones first)."""
    os.makedirs(TEX, exist_ok=True)
    os.makedirs(LISTS, exist_ok=True)
    if source:
        for r in settings()["materials"]["recipes"]:
            for label, *_ in materials._MAPS:
                for src, name in ((src, name) for name in houses_names(r) for src in source):
                    with zipfile.ZipFile(src) as z:
                        inside = next((n for n in z.namelist() if n.endswith(f"/T_{name}_{label}.png")), None)
                        if inside:
                            with open(os.path.join(LISTS, f"T_{name}_{label}.png"), "wb") as f:
                                f.write(z.read(inside))
                            break
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    params = settings()
    for r in only or RECIPES:
        for label, path in materials.bake_all(params, LISTS, 7, [r])[r].items():
            os.replace(path, os.path.join(LISTS, f"T_Town_{r}_{label}.png"))


def houses_names(recipe):
    """What the houses' exports call a material; the buildings wear the tones of house D3."""
    return f"D3_{recipe}", recipe, f"Village_{recipe}"


def maps(recipe):
    """{map: its file}, copied into the export."""
    out = {}
    for label, *_ in materials._MAPS:
        names = [f"Town_{recipe}"] if recipe in RECIPES else houses_names(recipe)
        f = next(f for f in (f"T_{n}_{label}.png" for n in names) if os.path.exists(os.path.join(LISTS, f)))
        out[label] = os.path.join(TEX, f)
        if not os.path.exists(out[label]):
            tmp = f"{out[label]}.{os.getpid()}"
            shutil.copyfile(os.path.join(LISTS, f), tmp)
            os.replace(tmp, out[label])
    return out


def material(recipe):
    m = next((m for m in bpy.data.materials if m.get("town") == recipe), None)
    if m is None:
        files = maps(recipe)
        m = materials.baked_material(recipe, files)
        m.name, m["town"] = "M_" + os.path.basename(files["BaseColor"])[2:-len("_BaseColor.png")], recipe
    return m


def weights(params):
    return {r: c["vertex"] for r, c in params["materials"]["recipes"].items() if c.get("vertex")}


def thin(o, share):
    """Fewer triangles, the same outline: the pictures' stones are far finer than a game needs."""
    mod = o.modifiers.new("thin", "DECIMATE")
    mod.ratio = share
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me


def unroll(me, rings, tile):
    """UVs for a parapet as if its mud were peeled off: along the wall, and up
    the outside, over the top and down the inside. The boxes of tile_uvs change
    sides wherever such a wavy surface leans, which shows as hard patches."""
    pidx, lv = hx._loop_poly(me)
    P, N = hx._co(me)[lv], hx._arr(me.polygons, "normal", len(me.polygons), 3)
    C = np.array([tuple(p.center) for p in me.polygons])
    best = np.full(len(C), np.inf)
    U, V = np.zeros(len(P)), np.zeros(len(P))
    for ring, top, thick in rings:
        along = 0.0
        for a, b in zip(ring, ring[1:]):                                   # counterclockwise, so the outside is on the right
            L = np.linalg.norm(b - a)
            e = (b - a) / L
            out = np.array([e[1], -e[0]])
            d = hx._seg_dist(C[:, :2], a + out * -thick / 2, b + out * -thick / 2)[0]
            here = d < best - 1e-9
            best[here] = d[here]
            f = here[pidx]
            q, side = P[f][:, :2] - a, N[pidx[f]]
            o = side[:, :2] @ out
            depth, z = -(q @ out), P[f][:, 2]
            flat = side[:, 2] > np.abs(o)
            U[f] = along + q @ e
            V[f] = np.where(flat, top + depth, np.where(o > 0, z, 2 * top + thick - z))
            along += L
    me.uv_layers["UVMap"].data.foreach_set("uv", (np.stack([U, V], 1) / tile).astype(np.float32).ravel())


def finished_mesh(o, params, share=1.0, rings=()):
    """The object's mesh about its own origin, with tile UVs, the exported
    materials and the colour layer: RGB the piece's own colour, A its
    brightness (0.5 = as the texture is, 1 = twice as bright)."""
    if share < 1:
        thin(o, share)
    cfg = params["materials"]
    for r in cfg["recipes"]:
        if f"mat_{r}" not in bpy.data.materials:
            bpy.data.materials.new(f"mat_{r}")
    materials.prepare(o, cfg)
    hx.tile_uvs(o.data, params)
    if rings:
        unroll(o.data, rings, cfg["bake"]["tile"])
    keep = o.matrix_world.copy()
    o.matrix_world = Matrix()
    bpy.context.view_layer.update()
    me = hx.join_mesh("part", [(o, None)], params, uv=False, keep=("Col", "var"))
    o.matrix_world = keep
    names = [m.name[4:] for m in me.materials]
    rgba = np.array(_own_colour(me), np.float32)
    var = np.empty(len(me.vertices), np.float32)
    me.attributes["var"].data.foreach_get("value", var)
    pidx, lv = hx._loop_poly(me)
    full = np.array([cfg["recipes"][n].get("vertex", 0) > 0.5 for n in names])
    own = np.zeros(len(me.vertices), bool)
    own[lv] = full[hx._arr(me.polygons, "material_index", len(me.polygons), 1)[pidx]]
    rgba[:, 3] = np.where(own, 0.5, np.clip(var, 0.55, 1.6) / 2)
    _paint(me, np.clip(rgba, 0, 1))
    for a in ("var", "Col", "grain"):
        if a in me.attributes:
            me.attributes.remove(me.attributes[a])
    for i, n in enumerate(names):
        me.materials[i] = material(n)
    me["two_sided"] = bool(me.validate()) and not o.get("thinned")                                  # drops the back of what was given two faces
    return me


# ------------------------------------------------------------ collision

def convex(q, slack=0.004):
    """A flat shape cut into few convex pieces: triangles, joined again as long
    as the joined piece bulges by next to nothing."""
    q = q.simplify(0.012)
    if q.convex_hull.area - q.area < slack:
        return [q.convex_hull]
    loops = [list(r.coords)[:-1] for r in (q.exterior, *q.interiors)]
    pts = [p for r in loops for p in r]
    T = [Polygon([pts[i] for i in t]) for t in tessellate_polygon([[Vector((*p, 0)) for p in r] for r in loops])]
    T = [t for t in T if t.area > 1e-6]
    while True:
        best = None
        for i in range(len(T)):
            for j in range(i + 1, len(T)):
                if T[i].distance(T[j]) > 1e-6 or T[i].intersection(T[j]).length < 0.01:
                    continue
                h = shapely.union(T[i], T[j]).convex_hull
                if h.difference(q).area < slack and h.area - T[i].area - T[j].area < slack and (best is None or h.area > best[0]):
                    best = (h.area, i, j, h)
        if best is None:
            return T
        _, i, j, h = best
        T = [t for k, t in enumerate(T) if k not in (i, j)] + [h]


def shapes(b, parts):
    """Every collision solid of the building as convex pieces, each given to
    the part that is seen there. parts: {name: points in the building}."""
    out = {n: [] for n in parts}
    if not parts:                                                          # a trough: nothing but a placed thing
        return out
    main = max(parts, key=lambda n: len(parts[n]))
    for i, (q, z0, z1, _) in enumerate(b.solid):
        if i in b.of_things or z1 - z0 < 0.005 or q.area < 1e-5:
            continue
        x0, y0, x1, y1 = q.bounds
        n = {}
        for name, P in parts.items():
            near = P[(P[:, 0] > x0 - 0.05) & (P[:, 0] < x1 + 0.05) & (P[:, 1] > y0 - 0.05) & (P[:, 1] < y1 + 0.05) & (P[:, 2] > z0 - 0.05) & (P[:, 2] < z1 + 0.05)]
            n[name] = int(shapely.contains_xy(q.buffer(0.04), near[:, 0], near[:, 1]).sum())
        # The densest mesh would always win on points: a small part that is there at all goes first.
        best = max(n, key=lambda k: n[k] / len(parts[k]) ** 0.5) if any(n.values()) else main
        for piece in convex(q):
            xy = list(piece.exterior.coords)[:-1]
            out[best].append(np.array([(x, y, z) for z in (z0, z1) for x, y in xy]))
    return out


# ------------------------------------------------------------ one building

def _digest(me, mats):
    return hashlib.sha256(np.round(hx._co(me), 4).tobytes() + json.dumps(mats).encode()).hexdigest()[:12]


def built(key, params):
    whole, key = key, key.removesuffix("_m")
    return make(find(key), params, with_land=False, mirror=whole != key, split=1_500_000)


def parts_of(b, scene, key, params):
    """(the export's parts, the list of placed things)."""
    P = hx.Parts(scene)
    static, placed, made = [], [], {}
    plain = settings()["home"]["models"]
    for g in sorted({o.name.split("~")[0] for o in b.things if "~" in o.name}):
        some = [o for o in b.things if o.name.startswith(g + "~")]
        share = min(DETAIL.get(g.removeprefix(b.key + "_"), 1.0), MOST / 2 / sum(len(o.data.polygons) for o in some))
        for o in some:
            full = o.data
            thin(o, share)
            bpy.data.meshes.remove(full)
        with bpy.context.temp_override(active_object=some[0], object=some[0], selected_objects=some, selected_editable_objects=some):
            bpy.ops.object.join()
        b.things = [o for o in b.things if o not in some[1:]]
        some[0].name, some[0]["thinned"] = g, True
    for o in b.things:
        if "model" in o:
            continue
        g, _, again = o.name.removeprefix(b.key + "_").partition(".")      # "parapet.001": the parapet of a second roof
        g += str(int(again) + 1) if again else ""
        me = finished_mesh(o, params, DETAIL.get(g, 1.0) if len(o.data.polygons) > 20000 and not o.get("thinned") else 1.0, b.rings if g.startswith("parapet") else ())
        static.append((o, g, me))
    pts = {g: hx._co(me) for o, g, me in static}
    ucx = {"water": [], **shapes(b, {g: P for g, P in pts.items() if g != "water"})}
    for o, g, me in static:
        door, lid = "hinge" in o, "closed_at" in o
        at = np.array([*o["hinge"], 0.0] if door else o["pivot"] if lid else (0.0, 0.0, 0.0))
        name = f"SM_{tag(key)}_{GROUPS.get(g) or g[0].upper() + g[1:]}"
        P.add(name, me, "door" if door else "lid" if lid else "building", "movable" if door or lid else "static", ucx[g],
              "door leaf, pivot at its hinge; built standing open" if door else "stone lid of the well" if lid else NOTES[g.rstrip("0123456789")], pivot=at)
        P.list[-1]["paint"] = "tint"
        if lid:
            placed.append({"name": g, "mesh": name, "kind": "lid", "physics": "movable", "location_ue_cm": ue_point(at), "rotation_ue_deg": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0}, "scale": [1.0, 1.0, 1.0],
                           "lid": {"default_state": o["state"], "closed_location_ue_cm": ue_point(o["closed_at"])}})
        if door:
            placed.append({"name": g, "mesh": name, "kind": "door", "physics": "movable", "location_ue_cm": ue_point(at), "rotation_ue_deg": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0}, "scale": [1.0, 1.0, 1.0],
                           "hinge": {"axis": "Z, through the pivot", "default_state": "open" if abs(o["open_deg"]) > 1 else "closed", "closes_yaw_ue_deg": round(o["open_deg"], 1)}})
    solid = {o["model"] for o in b.things if "model" in o and o.get("solid")}
    for o in b.things:
        if "model" not in o:
            continue
        m = o["model"]
        if m not in made:
            c = b.lib.c["models"].get(m, {})
            me = finished_mesh(o, params)
            own = "" if c == plain.get(m, {}) else "_" + hashlib.sha256((m + json.dumps(c, sort_keys=True)).encode()).hexdigest()[:4]
            if own:                                                        # made for one place: not named after its coordinates
                m2 = re.sub(r"_[a-z0-9]*_[-\d._]+$", "", m)
            else:
                m2 = m
            name = f"SM_T_{m2}{own}"
            P.add(name, me, "things", "movable", [hx.hull_points(hx._co(me), 32)], "", pivot=np.zeros(3), link=False)
            P.list[-1]["paint"] = "tint"
            made[m] = name
        M = np.array(o.matrix_world)
        placed.append({"name": o.name.removeprefix(b.key + "_"), "mesh": made[m], "kind": "thing", "physics": "movable", "blocks_the_player": bool(o.get("solid")),
                       "location_ue_cm": ue_point(M[:3, 3]), "rotation_ue_deg": dict(zip(("pitch", "yaw", "roll"), ue_turn(M))),
                       "scale": [round(float(np.linalg.norm(M[:3, i])), 4) for i in range(3)], "matrix_world_m": np.round(M, 5).tolist()})
    return P, placed, solid


def _row(p):
    p["faces"], p["tris"] = hx._counts(p["obj"].data)
    mats = [m.name for m in p["obj"].data.materials]
    two = {"two_sided": True} if p["obj"].data.get("two_sided") else {}
    return {"name": p["name"], "file": p["name"] + ".fbx", "category": p["category"], "physics": p["physics"], "triangles": p["tris"], "materials": mats,
            "collision": len(p["ucx"]), "location_ue_cm": ue_point(np.array(p["obj"].location)), "note": p["note"], **two, "digest": _digest(p["obj"].data, mats)}


def build(key):
    params = settings()
    b, scene = built(key, params)
    P, placed, _ = parts_of(b, scene, key, params)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LISTS, exist_ok=True)
    rows = []
    for p in P.list:
        path = os.path.join(OUT, p["name"] + ".fbx")
        tmp = f"{path[:-4]}.{os.getpid()}.fbx"
        hx.write_fbx(p, tmp, colors_type="LINEAR")
        os.replace(tmp, path)
        rows.append(_row(p))
    bad = []
    for p in P.list:
        p["ucx"].sort(key=lambda o: o.name)
    for p in P.list:                                                       # and back in again, against what was built
        size, n, wrong = check_import(os.path.join(OUT, p["name"] + ".fbx"), p)
        if wrong:
            bad.append((p["name"], wrong))
    k = key.removesuffix("_m")
    spec, V = CATALOG[k], np.concatenate([hx._co(p["obj"].data) + np.array(p["obj"].location) for p in P.list if p["category"] != "things"] or
                                              [hx._co(o.data) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3] for o in b.things])
    start, goals, _ = b.p.walk or (None, {}, None)                         # nobody walks on loose boulders
    at = lambda p: ue_point((*b.place(p)[:2], p[2] if len(p) > 2 else 0.0))
    lo, hi = V.min(0), V.max(0)
    man = {"building": key, "title": b.p.title.split(". ", 1)[1] + (", mirrored" if k != key else ""), "about": b.p.sub, "mirror_of": k if k != key else None, "units": "cm", "up": "Z",
           "origin": "the same point for every part, at ground level; Unreal X = east, Y = south",
           "covers_ue_cm": {"min": [round(lo[0] * 100, 1), round(-hi[1] * 100, 1), round(lo[2] * 100, 1)], "max": [round(hi[0] * 100, 1), round(-lo[1] * 100, 1), round(hi[2] * 100, 1)]},
           "places_ue_cm": {**({"way in": at(start)} if start else {}), **{n: at(p) for n, p in {**goals, **spec.get("goals", {})}.items()}},
           "holes_in_the_land_ue_cm": [[ue_point((*p, 0))[:2] for p in list(q.simplify(0.02).exterior.coords)[:-1]] for h in b.holes for q in polys(h)],
           "triangles": {"building": sum(r["triangles"] for r in rows if r["category"] != "things"), "things": sum(r["triangles"] for r in rows if r["category"] == "things")},
           "parts": rows, "placements": placed}
    with open(os.path.join(LISTS, key + ".json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1, default=float)
    print(f"{key}: {len(rows)} files, {man['triangles']}, {sum(r['collision'] for r in rows)} collision shapes, read back: {bad or 'the same'}", flush=True)


if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "textures":
        zips = [a for a in args if a.endswith(".zip")]
        textures(zips, [a for a in args if a not in zips])
    elif what == "build":
        for k in args or keys():
            build(k)
    elif what == "finish":
        from .export_readme import finish
        finish()
