"""python -m buildings.export_walk KEY ... : walk the exported collision, read
back from the files alone and placed by the lists, to every place on the plan."""

import json
import os
import sys

import bpy
import numpy as np
from shapely.geometry import MultiPoint, Polygon

from .build import Build, settings
from .catalog import CATALOG
from .checks import TALL, Walk
from .export import LISTS, OUT
from .plans import find


def walk(key, params):
    from . import catalog_all  # noqa: F401
    if not find(key.removesuffix("_m")).walk:
        print(f"walk {key}: nowhere to walk to", flush=True)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with open(os.path.join(LISTS, key + ".json"), encoding="utf-8") as f:
        man = json.load(f)
    hulls = {}
    for p in man["parts"]:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, p["file"]))
        new = [o for o in bpy.data.objects if o not in before]
        hulls[p["name"]] = [np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in new if o.name.startswith("UCX_")]
        for o in new:
            bpy.data.objects.remove(o)
    solid = [(h, p["name"]) for p in man["parts"] if p["category"] == "building" for h in hulls[p["name"]]]
    for q in man["placements"]:
        if q["kind"] in ("door", "lid") or q["blocks_the_player"]:
            x, y, z = q["location_ue_cm"]
            M = np.array(q["matrix_world_m"]) if "matrix_world_m" in q else np.array([[1, 0, 0, x / 100], [0, 1, 0, -y / 100], [0, 0, 1, z / 100], [0, 0, 0, 1]])
            solid += [(h @ M[:3, :3].T + M[:3, 3], q["name"]) for h in hulls[q["mesh"]]]
    k = key.removesuffix("_m")
    b, spec = Build(find(k), params), CATALOG[k]
    b.mirrored = k != key
    for h, name in solid:
        q = MultiPoint(h[:, :2]).convex_hull
        if isinstance(q, Polygon):
            b.solid.append((q, h[:, 2].min(), h[:, 2].max(), name))
    w = Walk(b, b.land_height(spec.get("land", {})), spec.get("tall", TALL))
    start, goals, _ = b.p.walk
    cells = {}
    for i, j, z in w.flood(b.place(start)):
        cells.setdefault((i, j), []).append(z)
    goals, miss = {**goals, **spec.get("goals", {})}, []
    for name, p in goals.items():
        p = b.place(p)
        i, j = w.cell(p)
        lo = p[2] if len(p) > 2 else None
        if not any((lo is None or abs(z - lo) < 0.35) for a in range(-3, 4) for c in range(-3, 4) for z in cells.get((i + a, j + c), ())):
            miss.append(name)
    print(f"walk {key}: {len(solid)} shapes from the files, reached {len(goals) - len(miss)} of {len(goals)}" + (f" | MISSED {miss}" if miss else ""), flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        walk(k, settings())
