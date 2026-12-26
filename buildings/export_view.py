"""python -m buildings.export_view KEY OUTDIR [views] [samples] [width] : the
building's main pictures again, taken from the exported files alone, put
together as the lists and the README say Unreal should."""

import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

from house import export as hx
from house.export_preset import _paint
from house.setting import setup_sky

from .build import RECIPES, ground, settings
from .catalog import CATALOG
from .export import LISTS, OUT, houses_names, material, weights
from .look import shoot
from .plans import find


def painted(recipe, weight):
    """The README's rule: mix the own colour over the texture, then multiply by twice the alpha."""
    m = material(recipe)
    nt, L = m.node_tree, m.node_tree.links.new
    if nt.nodes.get("paint"):
        return m
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.name, vc.layer_name = "paint", "Paint"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.inputs[0].default_value = "RGBA", weight
    L(bsdf.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    L(vc.outputs[0], mix.inputs[7])
    two = nt.nodes.new("ShaderNodeVectorMath")
    two.operation = "SCALE"
    dbl = nt.nodes.new("ShaderNodeMath")
    dbl.operation, dbl.inputs[1].default_value = "MULTIPLY", 2.0
    L(vc.outputs[1], dbl.inputs[0])
    L(mix.outputs[2], two.inputs[0])
    L(dbl.outputs[0], two.inputs["Scale"])
    L(two.outputs[0], bsdf.inputs["Base Color"])
    return m


def main(key, out, views=None, samples=12, width=720):
    from . import catalog_farm, catalog_town, catalog_trade  # noqa: F401
    from .build import Build
    params = settings()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with open(os.path.join(LISTS, key + ".json"), encoding="utf-8") as f:
        man = json.load(f)
    W, by_name = weights(params), {}
    for r in params["materials"]["recipes"]:
        for n in [f"Town_{r}"] if r in RECIPES else houses_names(r):
            by_name[f"M_{n}"] = r
    mesh = {}
    for p in man["parts"]:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, p["file"]), colors_type="LINEAR")
        for o in [o for o in bpy.data.objects if o not in before]:
            if not o.name.startswith("UCX_"):
                me = mesh[p["name"]] = o.data.copy()
                me.transform(o.matrix_world)
                me.color_attributes[0].name = "Paint"
                for i, n in enumerate(p["materials"]):
                    r = by_name[n]
                    me.materials[i] = painted(r, W.get(r, 0))
            bpy.data.objects.remove(o)
        if p["category"] == "building":
            scene.collection.objects.link(bpy.data.objects.new(p["name"], mesh[p["name"]]))
    for q in man["placements"]:
        o = bpy.data.objects.new(q["name"], mesh[q["mesh"]])
        x, y, z = q["location_ue_cm"]
        o.matrix_world = Matrix(q["matrix_world_m"]) if "matrix_world_m" in q else Matrix.Translation((x / 100, -y / 100, z / 100))
        scene.collection.objects.link(o)
    k = key.removesuffix("_m")
    b = Build(find(k), params)                                              # only for the land and the places of the cameras
    b.mirrored = k != key
    spec = CATALOG[k]
    from shapely.geometry import Polygon
    b.holes = [Polygon([(x / 100, -y / 100) for x, y in h]) for h in man["holes_in_the_land_ue_cm"]]
    land = ground(b, scene, spec.get("land", {}))
    hx.tile_uvs(land.data, params)
    land.data.materials.clear()
    land.data.materials.append(material("earth"))
    _paint(land.data, np.full((len(land.data.vertices), 4), 0.5))
    setup_sky(scene, dict(params["setting"]["sky"], sun_elevation_deg=42.0, sun_rotation_deg=215.0, strength=0.13), {"samples": samples, "exposure": 0.0})
    scene["exposure"] = -0.75
    os.makedirs(out, exist_ok=True)
    for i, v in enumerate(spec["views"]):
        if views and i + 1 not in views:
            continue
        lamp = v[3] if len(v) > 3 else None
        shoot(scene, f"{out}/{key}_{i + 1}.jpg", b.place(v[0]), b.place(v[1]), v[2], size=(width, width * 2 // 3), samples=samples, lamp=lamp, exposure=0.6 if lamp else 0.0)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], [int(x) for x in a[3].split(",")] if len(a) > 3 and a[3] != "all" else None, *(int(x) for x in a[4:6]))
