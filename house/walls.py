"""Walls. Stage 1: plain boxes with door and window gaps cut out.

Each wall segment is split along its run into solid stretches and opening
stretches. An opening stretch keeps the wall below the sill (windows) and
above the head (door lintel zone / wall over a window).
"""

import bmesh
import bpy


def _add_box(bm, x0, x1, y0, y1, z0, z1):
    """Add an axis-aligned box to a bmesh."""
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return
    v = [bm.verts.new(p) for p in (
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def _segment_boxes(seg):
    """Yield (run0, run1, z0, z1) pieces for one segment, gaps removed."""
    r = seg.run[0]
    for op in seg.openings:
        if op.lo > r:
            yield (r, op.lo, 0.0, seg.height)          # solid wall before the gap
        if op.sill > 0:
            yield (op.lo, op.hi, 0.0, op.sill)          # wall below a window
        yield (op.lo, op.hi, op.sill + op.height, seg.height)  # wall above the gap
        r = op.hi
    if r < seg.run[1]:
        yield (r, seg.run[1], 0.0, seg.height)


def _add_segment(bm, seg, cap=None):
    """cap: if given, cut every piece off at this height (plan section)."""
    s0, s1 = seg.span
    for r0, r1, z0, z1 in _segment_boxes(seg):
        if cap is not None:
            if z0 >= cap:
                continue
            z1 = min(z1, cap)
        if seg.along == "x":
            _add_box(bm, r0, r1, s0, s1, z0, z1)
        else:
            _add_box(bm, s0, s1, r0, r1, z0, z1)


# Flat display colours for stage 1 (Workbench, object colour mode).
GROUP_COLORS = {
    "room": (0.52, 0.50, 0.47, 1.0),
    "inner_court": (0.62, 0.56, 0.46, 1.0),
    "enclosure": (0.70, 0.64, 0.54, 1.0),
}


def build_box_walls(segments, collection, cap=None, suffix=""):
    """One mesh object per group (each room, plus 'enclosure').

    With cap set, walls are cut off at that height, like the horizontal
    section of an architectural plan, so door gaps show from above."""
    groups = {}
    for seg in segments:
        groups.setdefault(seg.group, []).append(seg)

    objs = []
    for group, segs in groups.items():
        bm = bmesh.new()
        for seg in segs:
            _add_segment(bm, seg, cap)
        mesh = bpy.data.meshes.new(f"walls_{group}{suffix}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"walls_{group}{suffix}", mesh)
        obj.color = GROUP_COLORS[segs[0].kind]
        collection.objects.link(obj)
        objs.append(obj)
    return objs
