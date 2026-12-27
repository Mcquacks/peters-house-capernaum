"""Houses built into a slope, on two levels.

Each level is a preset of its own, built and checked by itself with its own
floor at z = 0. The upper one says where it stands:

    "level": {"over": "t_1"}      (its floor is level with that house's roofs)

Both use the same plan coordinates, so the two fit when the upper one is
lifted by lift(). In the lower preset

    a roof's "open_edges": [n, ...]   have no parapet: the upper yard goes on there
    a stair's "to_level": true        ends on the upper yard, not on a roof
"""

import os

import bpy

from . import layout, roofs


def partner(root, name):
    """(the other level's preset, how much higher it stands), or None."""
    p = layout.load_params(root, name)
    if "level" in p:
        low = p["level"]["over"]
        return low, -lift(layout.load_params(root, low))
    up = f"{name}u" if not name.endswith("m") else f"{name[:-1]}um"
    if os.path.exists(os.path.join(root, "presets", f"{up}.json")):
        return up, lift(p)
    return None


def lift(lower):
    return roofs.heights(lower)["mud_top"]


def bring(root, name, stage, scene):
    """Set the other level's finished house into this scene, at its height.
    Its objects are named "level2:..." and only stand there to be seen."""
    found = partner(root, name)
    if not found:
        return []
    other, dz = found
    path = os.path.join(root, f"{layout.load_params(root, other)['preset']['blend']}_stage{stage}.blend")
    if not os.path.exists(path):
        print(f"[levels] {other} is not built to stage {stage} yet: shown alone")
        return []
    with bpy.data.libraries.load(path) as (src, dst):
        dst.collections = [c for c in src.collections if c in SHOWN]
    col = bpy.data.collections.new("level2")
    scene.collection.children.link(col)
    out = []
    for c in dst.collections:
        for o in c.objects:
            if o.type == "MESH" and not o.hide_render and "low" not in o.name:
                col.objects.link(o)
                o.name = f"level2:{o.name}"
                out.append(o)
    for o in out:
        if o.parent not in out:
            o.location.z += dz
    for c in list(dst.collections):
        bpy.data.collections.remove(c)
    bpy.context.view_layer.update()
    print(f"[levels] {other} stands {dz:+.3f} m from {name}: {len(out)} objects")
    return out


SHOWN = ("walls_stone", "roofs", "stairs", "shade", "openings", "yard", "rooms", "home")
