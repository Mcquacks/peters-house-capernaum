"""The boats' and carts' Unreal export: export/vehicles/.

    python -m vehicles.export textures [RECIPE ...]    bake the maps no other export has
    python -m vehicles.export build KEY ...            write a craft's files and read them back
    python -m vehicles.export finish                   join the lists and write the README

It works as the buildings' export does (buildings/export.py) and uses its
tools, maps and names. What differs: every part of a craft is a file with its
own pivot, and each craft's list says, for every state, where its parts stand."""

import json
import os
import sys

import bpy
import numpy as np

from buildings import build as town
from buildings import export as bx
from house import export as hx
from house import materials
from house.export_preset import check_import, ue_point, ue_turn
from house.home import Home

from .scenes import EXTRA, craft, settings, yard

ROOT = town.ROOT
OUT = os.path.join(ROOT, "export", "vehicles")
MANS = os.path.join(ROOT, "textures", "work_vehicles")                     # each run's own notes, joined by finish()
bx.TEX = os.path.join(OUT, "textures")
bx.RECIPES = {**town.RECIPES, **EXTRA}


def textures(only=None):
    os.makedirs(bx.LISTS, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for r in only or EXTRA:
        for label, path in materials.bake_all(settings(), bx.LISTS, 7, [r])[r].items():
            os.replace(path, os.path.join(bx.LISTS, f"T_Town_{r}_{label}.png"))


def tag(name):
    return "".join(w.capitalize() for w in name.split("_"))


def where(M):
    M = np.array(M)
    return {"location_ue_cm": ue_point(M[:3, 3]), "rotation_ue_deg": dict(zip(("pitch", "yaw", "roll"), ue_turn(M)))}


def build(key):
    params = settings()
    y = yard(params)
    c = craft(key)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(MANS, exist_ok=True)
    os.makedirs(bx.TEX, exist_ok=True)
    P = hx.Parts(y.scene)
    used = {n for X in c.states.values() for n, *_ in X}
    parts, made = {}, {}
    for name, q in c.parts.items():
        row = {"note": q.note, "mesh": None, "things": []}
        if q.m.V:
            mesh = f"SM_{tag(c.whose(name))}_{tag(name)}"
            me = bx.finished_mesh(q.m.object(f"{key}_{name}", y.col), params)
            P.add(mesh, me, "part", "movable", [hx.hull_points(V, 32) for V, _ in q.lumps], q.note, pivot=np.zeros(3))
            row["mesh"] = mesh
        for m, L, solid in q.props:
            if m not in made:
                o = bpy.data.objects.new(m, Home.get(y.lib, m))
                y.col.objects.link(o)
                me = bx.finished_mesh(o, params)
                P.add(f"SM_T_{m}", me, "things", "movable", [hx.hull_points(hx._co(me), 32)], "", pivot=np.zeros(3), link=False)
                made[m] = f"SM_T_{m}"
            M = np.array(L)
            V = y.lib.info[m]["V"] @ M[:3, :3].T
            row["things"].append({"mesh": made[m], "blocks_the_player": bool(solid or (solid is None and np.ptp(V[:, 2]) > 0.2)), **where(L),
                                  "scale": [round(float(np.linalg.norm(M[:3, i])), 4) for i in range(3)], "matrix_m": np.round(M, 5).tolist()})
        parts[name] = row
    rows, bad = [], []
    for p in P.list:
        p["paint"] = "tint"
        path = os.path.join(OUT, p["name"] + ".fbx")
        tmp = f"{path[:-4]}.{os.getpid()}.fbx"
        hx.write_fbx(p, tmp, colors_type="LINEAR")
        os.replace(tmp, path)
        rows.append(bx._row(p))
        rows[-1].pop("location_ue_cm")
    for p in P.list:                                                       # and back in again, against what was built
        p["ucx"].sort(key=lambda o: o.name)
        _, _, wrong = check_import(os.path.join(OUT, p["name"] + ".fbx"), p)
        if wrong:
            bad.append((p["name"], wrong))
    V = []
    first = next(iter(c.states))
    for name, *M in c.states[first]:
        if c.parts[name].m.V:
            W = np.array(M[0]) if M else np.eye(4)
            V.append(np.concatenate(c.parts[name].m.V) @ W[:3, :3].T + W[:3, 3])
    lo, hi = np.concatenate(V).min(0), np.concatenate(V).max(0)
    tris = {r["name"]: r["triangles"] for r in rows}
    man = {"craft": key, "title": c.title, "units": "cm", "up": "Z", "origin": "amidships, under the keel" if hasattr(c, "lines") else "on the ground, under the axle or the middle",
           "forward": "Unreal +X", "size_cm": [round(float(v) * 100) for v in hi - lo], "size_is_for": first,
           **({"floats_with_origin_below_water_cm": round(c.draft * 100)} if hasattr(c, "draft") else {}),
           "places_ue_cm": {n: ue_point((*p, 0.0)[:3]) for n, p in c.walk["goals"].items()},
           "parts": parts, "unused_in_states": sorted(set(c.parts) - used),
           "states": {s: [{"part": n, **where(M[0] if M else np.eye(4)), "matrix_m": np.round(np.array(M[0]) if M else np.eye(4), 5).tolist()} for n, *M in X] for s, X in c.states.items()},
           "triangles": {s: sum(tris.get(parts[n]["mesh"], 0) + sum(tris[t["mesh"]] for t in parts[n]["things"]) for n, *_ in X) for s, X in c.states.items()},
           "files": rows}
    with open(os.path.join(MANS, key + ".json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1, default=float)
    print(f"{key}: {len(rows)} files, {sum(r['collision'] for r in rows)} collision shapes, most triangles {max(man['triangles'].values()):,}, unused {man['unused_in_states']}, read back: {bad or 'the same'}", flush=True)


def keys():
    from .boats import BOATS
    from .carts import CARTS
    return [*BOATS, *CARTS]


if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "textures":
        textures(args)
    elif what == "build":
        for k in args or keys():
            build(k)
    elif what == "finish":
        from .export_readme import finish
        finish()
