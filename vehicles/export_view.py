"""The exported files, put together as the lists and the README say Unreal should.

    python -m vehicles.export_view look KEY:STATE OUT.jpg "[[at],[to],lens]" [samples] [width]
    python -m vehicles.export_view walk KEY ...      the walk test on the exported collision"""

import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

from buildings import export as bx
from buildings.export_view import painted
from buildings.look import shoot
from house.setting import setup_sky

from .export import MANS, OUT
from .kit import slices
from .scenes import craft, setting, settings, waterline, yard


class Files:
    def __init__(self, key, params):
        with open(os.path.join(MANS, key + ".json"), encoding="utf-8") as f:
            self.man = json.load(f)
        self.params, self.mesh, self.ucx = params, {}, {}
        self.weight, self.recipe = bx.weights(params), {}
        for r in params["materials"]["recipes"]:
            for n in [f"Town_{r}"] if r in bx.RECIPES else bx.houses_names(r):
                self.recipe[f"M_{n}"] = r

    def load(self, name):
        if name in self.mesh:
            return
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), colors_type="LINEAR")
        new = [o for o in bpy.data.objects if o not in before]
        o = next(o for o in new if not o.name.startswith("UCX_"))
        at = lambda q: np.array([tuple(q.matrix_world @ v.co) for v in q.data.vertices])
        self.ucx[name] = [at(q) for q in new if q.name.startswith("UCX_")]
        o.data.transform(o.matrix_world)
        self.mesh[name] = o.data
        for i, m in enumerate(o.data.materials):
            r = self.recipe[m.name.split(".")[0]]
            o.data.materials[i] = painted(r, self.weight.get(r, 0))
        for q in new:
            bpy.data.objects.remove(q)

    def fill(self, y, c, state, M=None):
        M = M or Matrix()
        for e in self.man["states"][state]:
            p, W = self.man["parts"][e["part"]], M @ Matrix(e["matrix_m"])
            for mesh, L, block, what in [(p["mesh"], W, True, e["part"])] * bool(p["mesh"]) + [(t["mesh"], W @ Matrix(t["matrix_m"]), t["blocks_the_player"], e["part"]) for t in p["things"]]:
                self.load(mesh)
                o = bpy.data.objects.new(f"{y.key}_{what}", self.mesh[mesh])
                o.matrix_world = L
                y.col.objects.link(o)
                y.things.append(o)
                if block:
                    for P in self.ucx[mesh]:
                        y.solid += slices(np.c_[P, np.ones(len(P))] @ np.array(L).T[:, :3], what)


def look(what, out, views, samples=12, width=720):
    key, _, state = what.partition(":")
    c, params = craft(key), settings()
    land, water, M = setting(key, state, c)
    y = yard(params, land=land, water=water, hole=waterline(c) if water is not None and state != "swamped" else None)
    Files(key, params).fill(y, c, state, M)
    from house import materials
    for m in ("lane", "shore"):                                            # the ground is only for the picture
        materials.build_material(bpy.data.materials.get(f"mat_{m}") or bpy.data.materials.new(f"mat_{m}"), m, params["materials"], "scene", 7)
    setup_sky(y.scene, dict(params["setting"]["sky"], sun_elevation_deg=42.0, sun_rotation_deg=215.0, strength=0.13), {"samples": samples, "exposure": 0.0})
    y.scene["exposure"] = -0.75
    V = json.loads(views)
    for i, v in enumerate(V if isinstance(V[0][0], list) else [V]):
        shoot(y.scene, out.replace("%", str(i)), *v, size=(width, width * 2 // 3), samples=samples)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "look":
        look(a[2], a[3], a[4], *(int(x) for x in a[5:7]))
    else:
        from .checks import check
        p = settings()
        for k in a[2:]:
            check(k, p, None, lambda y, c, s, k=k: Files(k, p).fill(y, c, s))
