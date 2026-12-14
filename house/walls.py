"""Walls. Stage 1: plain boxes with door and window gaps cut out.

Each wall is split along its length into solid stretches and opening
stretches. An opening stretch keeps the wall below the sill (windows) and
above the head (over a door or window). Walls can run at any angle.
"""

import bmesh
import bpy


def _add_box(bm, wall, s0, s1, z0, z1):
    """Add the part of a wall between s0..s1 along it and z0..z1 up."""
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
        return
    h = wall.thickness / 2
    corners = [wall.point(s0, -h), wall.point(s1, -h), wall.point(s1, h), wall.point(s0, h)]
    v = [bm.verts.new((x, y, z0)) for x, y in corners] + \
        [bm.verts.new((x, y, z1)) for x, y in corners]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def wall_pieces(wall):
    """Yield (s0, s1, z0, z1) pieces for one wall, gaps removed."""
    s = 0.0
    for op in wall.openings:
        if op.lo > s:
            yield (s, op.lo, 0.0, wall.height)                  # solid before the gap
        if op.sill > 0:
            yield (op.lo, op.hi, 0.0, op.sill)                   # below a window
        yield (op.lo, op.hi, op.sill + op.height, wall.height)  # above the gap
        s = op.hi
    if s < wall.length:
        yield (s, wall.length, 0.0, wall.height)


# Flat display colours for stage 1 (Workbench, object colour mode).
KIND_COLORS = {
    "room": (0.52, 0.50, 0.47, 1.0),
    "court": (0.70, 0.64, 0.54, 1.0),
    "stub": (0.62, 0.56, 0.46, 1.0),
    "half": (0.62, 0.56, 0.46, 1.0),
}


def build_box_walls(walls, collection, cap=None, suffix=""):
    """One mesh object per group and kind.

    With cap set, walls are cut off at that height, like the horizontal
    section of an architectural plan, so door gaps show from above."""
    groups = {}
    for w in walls:
        groups.setdefault((w.group, w.kind), []).append(w)

    objs = []
    for (group, kind), ws in groups.items():
        bm = bmesh.new()
        for w in ws:
            for s0, s1, z0, z1 in wall_pieces(w):
                if cap is not None:
                    if z0 >= cap:
                        continue
                    z1 = min(z1, cap)
                _add_box(bm, w, s0, s1, z0, z1)
        name = f"walls_{group}" + ("" if kind == "room" else f"_{kind}") + suffix
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.color = KIND_COLORS[kind]
        collection.objects.link(obj)
        objs.append(obj)
    return objs
