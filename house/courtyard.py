"""Ground and courtyard. Stage 1: a flat ground plane and the courtyard outline
as a slightly raised flat face. Paving and contents come in stage 5."""

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

GROUND_COLOR = (0.78, 0.73, 0.63, 1.0)
COURTYARD_COLOR = (0.90, 0.86, 0.76, 1.0)
COURTYARD_Z = 0.004   # just above the ground, avoids z-fighting


def build_ground(params, collection):
    (x0, x1), (y0, y1) = params["ground"]["x"], params["ground"]["y"]
    mesh = bpy.data.meshes.new("ground")
    mesh.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [], [(0, 1, 2, 3)])
    obj = bpy.data.objects.new("ground", mesh)
    obj.color = GROUND_COLOR
    collection.objects.link(obj)
    return obj


def build_courtyard_outline(params, collection):
    """Flat faces of the open courtyards. Outlines are concave, so they are
    tessellated with mathutils (handles concave polygons correctly)."""
    objs = []
    for c in params["courtyards"]:
        pts = [Vector((x, y, COURTYARD_Z)) for x, y in c["outline"]]
        tris = tessellate_polygon([pts])
        mesh = bpy.data.meshes.new(c["id"])
        mesh.from_pydata([tuple(p) for p in pts], [], [tuple(t) for t in tris])
        obj = bpy.data.objects.new(c["id"], mesh)
        obj.color = COURTYARD_COLOR
        collection.objects.link(obj)
        objs.append(obj)
    return objs
