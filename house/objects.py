"""Stage 7: household objects. Every object is modelled once (props.py) as
a mesh in the hidden 'assets' collection; each placement is an instance:
its own object sharing that one mesh, with its pivot at the base centre.
So in Unreal every jar is the same static mesh placed many times, and each
movable thing can be picked up on its own (D62).

Rooms are furnished from lists in params.json -> furnish. A small placer
puts each item against a wall (back to the wall, facing in), in the open
floor, in a set row, or on top of another item, never in a doorway, inside
a wall or overlapping something else. The floors are then made round them and
every item is seated on its floor (floors.py). All choices come from --seed.
"""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix

from . import floors, props
from .hatch import ladder_footprint
from .roofs import _Mesh, _ccw, _inside, _wave

GREY = (0.5, 0.5, 0.5)


# ------------------------------------------------------------ the library

def _sleeping_mat(c, rng):
    mat, edge = props.flat_mat(c, rng)
    bx, by, bz = c["blanket"]
    V, F = props.blanket(c, rng)
    V = V + [c["length"] / 2 - bx / 2 - 0.08, 0, c["thickness"]]
    return [(mat, "rush_mat"), (edge, "palm_rope"), ((V, F), "wool")]


def _floor_mat(c, rng):
    mat, edge = props.flat_mat(c, rng)
    return [(mat, "rush_mat"), (edge, "palm_rope")]


def _basket(c, rng):
    body, ropes = props.basket(c, rng)
    return [(body, "palm_plait"), (ropes, "palm_rope")]


def _rolled(c, rng):
    roll, cords = props.rolled_mat(c, rng)
    return [(roll, "rush_mat"), (cords, "twine")]


def _quern(part):
    def build(c, rng):
        return [(props.rotary_quern(c, rng)[part], "wood" if part == 2 else "basalt")]
    return build


# name: (where its sizes are in params, builder -> [((V, F), material)],
#        height of the surface things can stand on, as a share of its height)
MODELS = {
    "storage_jar": (("court", "pottery", "storage"), lambda c, r: [(props.storage_jar(c, r), "terracotta")], None),
    "cooking_pot": (("court", "pottery", "cooking"), lambda c, r: [(props.cooking_pot(c, r), "cookware")], None),
    "casserole": (("props", "casserole"), lambda c, r: [(props.casserole(c, r), "cookware")], None),
    "wine_jug": (("props", "wine_jug"), lambda c, r: [(props.wine_jug(c, r), "terracotta")], None),
    "cup": (("props", "cup"), lambda c, r: [(props.cup(c, r), "terracotta")], 0.2),
    "bowl": (("props", "bowl"), lambda c, r: [(props.bowl(c, r), "terracotta")], 0.15),
    "stone_mug": (("props", "stone_mug"), lambda c, r: [(props.stone_mug(c, r), "chalkstone")], None),
    "stone_jug": (("props", "stone_jug"), lambda c, r: [(props.stone_jug(c, r), "chalkstone")], None),
    "oil_lamp": (("props", "oil_lamp"), lambda c, r: [(props.herodian_lamp(c, r), "terracotta")], None),
    "basket": (("props", "basket"), _basket, 0.07),
    "fish_basket": (("props", "fish_basket"), _basket, None),
    "floor_mat": (("props", "floor_mat"), _floor_mat, None),
    "sleeping_mat": (("props", "sleeping_mat"), _sleeping_mat, None),
    "rolled_mat": (("props", "rolled_mat"), _rolled, None),
    "low_table": (("props", "low_table"), lambda c, r: [(props.low_table(c, r), "wood")], 1.0),
    "net_pile": (("props", "net_pile"), lambda c, r: [(props.net_pile(c, r), "twine")], None),
    "stone_sinker": (("props", "stone_sinker"), lambda c, r: [(props.stone_sinker(c, r), "basalt")], None),
    "lead_sinker": (("props", "lead_sinker"), lambda c, r: [(props.lead_sinker(c, r), "lead")], None),
    "fish_hook": (("props", "fish_hook"), lambda c, r: [(props.fish_hook(c, r), "bronze")], None),
    "stone_anchor": (("props", "stone_anchor"), lambda c, r: [(props.stone_anchor(c, r), "basalt")], None),
    "loom_weight": (("court", "loom", "weight"), lambda c, r: [(props.loom_weight(c), "terracotta")], None),
    "fish": (("court", "rack", "fish"), lambda c, r: [(props.fish(c, r), "fish")], None),
    "quern_lower": (("court", "quern", "rotary"), _quern(0), None),
    "quern_upper": (("court", "quern", "rotary"), _quern(1), None),
    "quern_peg": (("court", "quern", "rotary"), _quern(2), None),
}


class Library:
    """One mesh per model, built on first use into the hidden 'assets'
    collection; place() makes instances of it."""

    def __init__(self, params, seed, scene):
        self.params, self.seed = params, seed
        self.col = bpy.data.collections.new("assets")
        scene.collection.children.link(self.col)
        self.col.hide_render = True
        self.col.hide_viewport = True
        self.meshes, self.info = {}, {}
        self.count = {}

    def _cfg(self, path):
        c = self.params
        for k in path:
            c = c[k]
        return c

    def define(self, name, parts, surface=None):
        """Make the asset from given parts [((V, F), material)], or
        ((V, F, UV), material) for woven things (UVs in metres). The mesh is
        moved so its pivot is the base centre; info[name]['off'] remembers
        where that was in the model's own frame."""
        V = np.concatenate([vf[0] for vf, _ in parts])
        lo, hi = V.min(axis=0), V.max(axis=0)
        off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        m = _Mesh()
        for (Vp, Fp, *uv), mat in parts:
            m.mat = mat
            tile = self.params["materials"]["recipes"][mat].get("tile", self.params["materials"]["bake"]["tile"])
            base = len(m.v)
            for p in Vp - off:
                m.vert(p, GREY)
            for j, f in enumerate(Fp):
                m.face([base + i for i in f], smooth=True, uv=uv[0][j] / tile if uv else None)
        obj = m.to_object(f"asset_{name}", self.col)
        self.meshes[name] = obj.data
        size = hi - lo
        self.info[name] = {"off": off, "half": size[:2] / 2, "height": size[2],
                           "surface": size[2] * (surface if surface is not None else 1.0)}
        return obj.data

    def get(self, name):
        if name not in self.meshes:
            path, build, surface = MODELS[name]
            rng = random.Random(f"{self.seed}:asset:{name}")
            self.define(name, build(self._cfg(path), rng), surface)
        return self.meshes[name]

    def place(self, name, M, t, collection, label=None, model_frame=True):
        """An instance of `name`. M (3x3: rotation, maybe scale) and t place
        it. model_frame=True: M, t are for the model's own frame (as the
        builders made it); else for the pivot (base centre)."""
        mesh = self.get(name)
        M = np.asarray(M, float)
        loc = np.asarray(t, float) + (M @ self.info[name]["off"] if model_frame else 0)
        k = self.count.get(label or name, 0)
        self.count[label or name] = k + 1
        obj = bpy.data.objects.new(f"{label or name}_{k:03d}", mesh)
        T = Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                T[i][j] = M[i, j]
            T[i][3] = loc[i]
        obj.matrix_world = T
        obj["model"] = name
        collection.objects.link(obj)
        return obj


_LIB = None


def library(params, seed, scene):
    """The scene's object library (made on first call in each build)."""
    global _LIB
    try:
        ok = _LIB is not None and _LIB.col.name in scene.collection.children
    except ReferenceError:
        ok = False
    if not ok:
        _LIB = Library(params, seed, scene)
    return _LIB


# ------------------------------------------------------------ placing

def _rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _rect(c, half, yaw, grow=0.0):
    """Plan corners of an item's footprint."""
    hx, hy = half + grow
    R = _rotz(yaw)[:2, :2]
    return np.array([c + R @ p for p in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])


def _overlap(A, B):
    """Separating-axis test for two convex plan polygons."""
    for P in (A, B):
        for i in range(len(P)):
            e = P[(i + 1) % len(P)] - P[i]
            n = np.array([-e[1], e[0]])
            a, b = A @ n, B @ n
            if a.max() < b.min() or b.max() < a.min():
                return False
    return True


def _samples(R):
    """Corners and edge midpoints of a footprint."""
    return np.concatenate([R, (R + np.roll(R, -1, axis=0)) / 2])


def _wall_clear(walls, P):
    best = np.full(len(P), np.inf)
    for w in walls:
        a, b = np.array(w.a), np.array(w.b)
        e = b - a
        t = np.clip(((P - a) @ e) / (e @ e), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - (a + np.outer(t, e)), axis=1) - w.thickness / 2)
    return best


class _Room:
    def __init__(self, rid, outline, walls, doors, cfg, z):
        self.id, self.P = rid, _ccw(outline)
        self.walls, self.doors, self.cfg, self.z = walls, doors, cfg, z
        self.placed = []          # (footprint, item record) on the floor
        self.items = []           # what stands on the floor or shelf, to be seated (floors.seat)
        self.tags = {}

    def ok(self, R, clear, set_by_hand=False):
        S = _samples(R)
        if not _inside(self.P, S).all():
            return False
        if (_wall_clear(self.walls, S) < clear).any():
            return False
        if len(self.doors) and not set_by_hand:
            d = np.linalg.norm(S[:, None, :] - self.doors[None], axis=2)
            if (d < self.cfg["door_clear"]).any():
                return False
        g = self.cfg["item_gap"]
        return not any(_overlap(_rect_grow(R, g), Q) for Q, _ in self.placed)


def _rect_grow(R, g):
    c = R.mean(axis=0)
    return c + (R - c) * (1 + g / max(np.linalg.norm(R[0] - c), 1e-6))


def _edges(P):
    E = [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
    L = np.array([np.linalg.norm(b - a) for a, b in E])
    return E, L


def furnish(params, walls, collection, seed, lib, shelves):
    """Place every room's objects in plan (params.json -> furnish.rooms).
    Returns {room: number placed}, the items that found no room (also
    printed), and {room: items} for the floors and the seating."""
    cfg = params["furnish"]
    outlines = {r["id"]: r["outline"] for r in params["roofs"]["rooms"]}
    doors = np.array([o["at"] for o in params["openings"] if o["kind"] == "door"], float)
    z = cfg["floor"]["z"]
    counts, missed, plan = {}, [], {}
    ladders = ladder_footprint(params, seed)       # kept clear, with room to climb
    for rid, items in cfg["rooms"].items():
        rng = random.Random(f"{seed}:furnish:{rid}")
        room = _Room(rid, outlines[rid], walls, doors, cfg, z)
        if rid in ladders:
            room.placed.append((ladders[rid], None))
        for sh in shelves.values():
            if sh["room"] == rid:
                room.placed.append((_rect(sh["c"], sh["half"], sh["yaw"]), None))
                room.tags[sh["id"]] = (sh["c"], sh["yaw"], sh["half"], sh["top"], [], None, None)
        E, L = _edges(room.P)
        long_dir = math.atan2(*(lambda e: (e[1][1] - e[0][1], e[1][0] - e[0][0]))(E[int(np.argmax(L))]))
        n_here = 0
        for it in items:
            for i in range(it.get("n", 1)):
                if _place_one(room, it, lib, collection, rng, E, L, long_dir, i):
                    n_here += 1
                else:
                    missed.append(f"{rid}:{it['model']}")
        counts[rid] = n_here
        plan[rid] = room.items
    if missed:
        print(f"[stage7] no room for: {missed}")
    return counts, missed, plan


def _record(room, name, obj, c, yaw, half, z, surface="floor", sink=0.0):
    """Note an item for the floor (what it presses flat) and for seating."""
    feet = room.cfg["feet"]
    room.items.append({"model": name, "objs": [obj], "c": np.asarray(c, float), "yaw": yaw, "half": half, "z": z,
                       "surface": surface, "sink": sink, "foot": np.array(feet.get(name, feet["default"]))})
    return room.items[-1]


def _place_one(room, it, lib, collection, rng, E, L, long_dir, i_of=0):
    cfg = room.cfg
    name = it["model"]
    lib.get(name)
    info = lib.info[name]
    k = 1 + rng.uniform(-cfg["scale_jitter"], cfg["scale_jitter"])
    half = info["half"] * k
    where = it.get("at", "wall")
    label = f"prop_{room.id}_{name}"

    if where.startswith("on:"):
        sup = room.tags.get(where[3:])
        if sup is None:
            return False
        sc, syaw, shalf, sz, kids, smodel, root = sup
        # Inside a container (its model sets floor_share: the floor's radius
        # as a share of the rim's), things lie on the floor disk, clear of a
        # flaring wall; on anything else, anywhere on the top.
        share = lib._cfg(MODELS[smodel][0]).get("floor_share") if smodel else None
        for _ in range(cfg["attempts"]):
            yaw = rng.uniform(0, 2 * math.pi)
            if share:
                rad_left = max(shalf[:2].min() * share - half[:2].max() - 0.005, 0.0) * it.get("spread", 1.0)
                u, t = rng.uniform(0, 1), rng.uniform(0, 2 * math.pi)
                off = np.array([math.cos(t), math.sin(t)]) * rad_left * math.sqrt(u)
            else:
                room_left = np.maximum(shalf - half.max() - 0.01, 0.0)
                off = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * room_left * it.get("spread", 1.0)
            c = sc + _rotz(syaw)[:2, :2] @ off
            r = half.max()
            if all(np.linalg.norm(c - c2) > r + r2 + 0.005 for c2, r2 in kids):
                kids.append((c, r))
                M = _rotz(yaw) * k
                obj = lib.place(name, M, [c[0], c[1], sz], collection, label, model_frame=False)
                if root is None:          # on a shelf: seated on it by itself
                    rec = _record(room, name, obj, c, yaw, half, sz, surface=where[3:])
                else:                     # moves with what it stands on
                    rec = root
                    rec["objs"].append(obj)
                if "tag" in it:
                    room.tags[it["tag"]] = (c, yaw, half, sz + info["surface"] * k, [], name, rec)
                return True
        return False

    for _ in range(cfg["attempts"]):
        if where == "row":     # a set line: from, to, facing (degrees, the item's front)
            a, b = np.array(it["from"], float), np.array(it["to"], float)
            c = a + (b - a) * (i_of / max(it.get("n", 1) - 1, 1)) + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * it.get("stray", 0.0)
            yaw = math.radians(it["facing"] - 90 + rng.uniform(-1, 1) * it.get("jitter", 4))
            R = _rect(c, half, yaw)
            if not room.ok(R, 0.0, set_by_hand=True):
                continue
        elif where == "wall":
            i = int(rng.choices(range(len(E)), weights=L)[0])
            a, b = E[i]
            e = (b - a) / L[i]
            n = np.array([-e[1], e[0]])          # into the room (outline is ccw)
            p = a + e * L[i] * rng.uniform(0.05, 0.95)
            yaw = math.atan2(n[1], n[0]) - math.pi / 2 + math.radians(rng.uniform(-1, 1) * it.get("jitter", 4))
            base = None
            for extra in (0.0, 0.04, 0.08, 0.12):
                c = p + n * (cfg["half_wall"] + cfg["wall_gap"] + half[1] + extra)
                R = _rect(c, half, yaw)
                if room.ok(R, cfg["wall_gap"] * 0.5):
                    base = c
                    break
            if base is None:
                continue
        else:   # open floor
            lo, hi = room.P.min(axis=0), room.P.max(axis=0)
            c = np.array([rng.uniform(lo[0], hi[0]), rng.uniform(lo[1], hi[1])])
            if it.get("align"):
                yaw = long_dir + (math.pi / 2 if it.get("across") else 0) + math.radians(rng.uniform(-6, 6))
            else:
                yaw = rng.uniform(0, 2 * math.pi)
            R = _rect(c, half, yaw)
            if not room.ok(R, cfg["center_clear"]):
                continue
        M = _rotz(yaw) @ (_rotx(-math.radians(it["lean"])) if it.get("lean") else np.eye(3)) * k
        obj = lib.place(name, M, [c[0], c[1], room.z], collection, label, model_frame=False)
        rec = _record(room, name, obj, c, yaw, half, room.z, sink=it.get("sink", 0.0))
        if not it.get("flat"):          # mats lie flat: other things may stand on them
            room.placed.append((R, it))
        if "tag" in it:
            room.tags[it["tag"]] = (c, yaw, half, room.z + info["surface"] * k, [], name, rec)
        return True
    return False


def build_shelves(params, collection, seed):
    """Low, rough shelves of dry fieldstone against a wall (params.json ->
    furnish.shelves), laid like the house walls with their own random seed.
    Returns {id: plan, top and mesh}."""
    from .layout import _make_wall
    from .walls import build_stone_walls
    out = {}
    for sh in params["furnish"]["shelves"]:
        w = _make_wall(params, dict(sh, group=sh["id"], kind="stub", extend=0.0))
        groups, _ = build_stone_walls([w], params, collection, random.Random(f"{seed}:{sh['id']}"))
        a, b = np.array(w.a), np.array(w.b)
        out[sh["id"]] = {"id": sh["id"], "room": sh["room"], "c": (a + b) / 2, "yaw": math.atan2(b[1] - a[1], b[0] - a[0]),
                         "half": np.array([np.linalg.norm(b - a) / 2, w.thickness / 2]), "top": w.height,
                         "surface": floors.Top(groups[sh["id"]], w.height)}
    return out


def build_objects(params, walls, collection, seed, scene):
    """Furniture in plan, floors laid round it, then everything seated."""
    lib = library(params, seed, scene)
    shelves = build_shelves(params, collection, seed)
    counts, missed, plan = furnish(params, walls, collection, seed, lib, shelves)
    laid = floors.lay(params, walls, plan, collection, seed)
    tops = {k: s["surface"] for k, s in shelves.items()}
    for rid, items in plan.items():
        floors.seat(items, {"floor": laid[rid], **tops}, params["furnish"]["floor"])
    return lib, counts, missed


# ------------------------------------------------------------ object sheet

def object_sheet(params, scene, lib, collection):
    """Every model in the library, one per cell, each scaled to fit its
    cell; the label gives its real size. Returns the cell centres."""
    from .render import add_text
    cfg = params["render"]["stage7"]["sheet"]
    names = cfg["order"]
    for n in names:
        lib.get(n)
    cols = cfg["columns"]
    cw = cfg["cell"]
    ox, oy = cfg["origin"]
    for i, n in enumerate(names):
        info = lib.info[n]
        size = max(info["half"].max() * 2, info["height"])
        s = min(cfg["fit"] * cw / size, cfg["max_scale"])
        cx, cy = ox + (i % cols) * cw, oy - (i // cols) * cfg["row"]
        yaw = math.radians(cfg["yaw_deg"])
        lib.place(n, _rotz(yaw) * s, [cx, cy, 0.0], collection, f"sheet_{n}", model_frame=False)
        dims = f"{info['half'][0] * 2:.2f} x {info['half'][1] * 2:.2f} x {info['height']:.2f} m"
        t = add_text(f"{n.replace('_', ' ')}\n{dims}", cx, cy - cw * 0.45, 0.001, cfg["label_size"],
                     collection, name=f"sheet_label_{n}")
        t.data.materials.append(bpy.data.materials.get("swatch_ink") or _ink())
    rows = math.ceil(len(names) / cols)
    rh = cfg["row"]
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(ox + (cols - 1) * cw / 2, oy - (rows - 1) * rh / 2, -0.001))
    g = bpy.context.active_object
    g.scale = (cols * cw + 1, rows * rh + 1, 1)
    for c in list(g.users_collection):
        c.objects.unlink(g)
    collection.objects.link(g)
    fl = bpy.data.materials.new("sheet_floor")
    if hasattr(fl, "use_nodes") and not fl.use_nodes:
        fl.use_nodes = True
    b = next(n for n in fl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*cfg["ground_color"], 1.0)
    b.inputs["Roughness"].default_value = 1.0
    g.data.materials.append(fl)
    return (ox + (cols - 1) * cw / 2, oy - (rows - 1) * rh / 2 + 0.2), (cols * cw, rows * rh)


def _ink():
    ink = bpy.data.materials.new("swatch_ink")
    if hasattr(ink, "use_nodes") and not ink.use_nodes:
        ink.use_nodes = True
    b = next(n for n in ink.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)
    return ink
