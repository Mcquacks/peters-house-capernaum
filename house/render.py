"""Check renders: cameras, plan overlays (grid, labels, markers) and output.

Overlays go in their own collection so they can be shown in the plan view
and hidden in perspective / isometric views.
"""

import math
import os

import bmesh
import bpy
from mathutils import Euler, Vector

from . import layout as L

LABEL_COLOR = (0.05, 0.05, 0.05, 1.0)
GRID_MINOR_COLOR = (0.60, 0.56, 0.49, 1.0)
GRID_MAJOR_COLOR = (0.38, 0.35, 0.30, 1.0)
DOOR_MARK_COLOR = (0.75, 0.20, 0.12, 1.0)
WINDOW_MARK_COLOR = (0.10, 0.35, 0.80, 1.0)
GRID_Z = 0.008          # above the courtyard face
LABEL_Z = 0.02


# ---------------------------------------------------------------- helpers

def _strip_mesh(name, rects, z, color, collection):
    """One object made of flat rectangles [(x0, x1, y0, y1), ...] at height z."""
    bm = bmesh.new()
    for x0, x1, y0, y1 in rects:
        v = [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
        bm.faces.new(v)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.color = color
    collection.objects.link(obj)
    return obj


def add_text(text, x, y, z, size, collection, color=LABEL_COLOR, name=None):
    """Flat text lying in the XY plane, centred on (x, y)."""
    curve = bpy.data.curves.new(name or f"label_{text[:12]}", type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    obj = bpy.data.objects.new(curve.name, curve)
    obj.location = (x, y, z)
    obj.color = color
    collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------- overlays

def build_grid(cfg, collection):
    """1 m grid with heavier lines every 5 m."""
    g = cfg["grid"]
    (x0, x1), (y0, y1) = g["x"], g["y"]
    minor, major = g["minor"], g["major"]
    mw, Mw = g["minor_width"], g["major_width"]
    minor_r, major_r = [], []

    def is_major(v):
        return abs(v / major - round(v / major)) < 1e-6

    n = int(round((x1 - x0) / minor))
    for i in range(n + 1):
        x = x0 + i * minor
        w = Mw if is_major(x) else mw
        (major_r if is_major(x) else minor_r).append((x - w / 2, x + w / 2, y0, y1))
    n = int(round((y1 - y0) / minor))
    for i in range(n + 1):
        y = y0 + i * minor
        w = Mw if is_major(y) else mw
        (major_r if is_major(y) else minor_r).append((x0, x1, y - w / 2, y + w / 2))

    _strip_mesh("grid_minor", minor_r, GRID_Z, GRID_MINOR_COLOR, collection)
    _strip_mesh("grid_major", major_r, GRID_Z + 0.001, GRID_MAJOR_COLOR, collection)

    # Coordinate numbers every major step, outside the south and west edges.
    s = cfg["coord_label_size"]
    v = math.ceil(x0 / major) * major
    while v <= x1 + 1e-6:
        add_text(f"{v:g}", v, y0 - 0.7, LABEL_Z, s, collection, name=f"coord_x{v:g}")
        v += major
    v = math.ceil(y0 / major) * major
    while v <= y1 + 1e-6:
        add_text(f"{v:g}", x0 - 0.8, v, LABEL_Z, s, collection, name=f"coord_y{v:g}")
        v += major
    add_text("metres  (x = east, y = north, 1 m grid)", (x0 + x1) / 2 - 2.0, y0 - 1.6,
             LABEL_Z, s, collection, name="axis_note")


def build_north_arrow(x, y, collection):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((x - 0.5, y - 0.8, LABEL_Z), (x + 0.5, y - 0.8, LABEL_Z),
                                    (x, y + 0.8, LABEL_Z))]
    bm.faces.new(v)
    mesh = bpy.data.meshes.new("north_arrow")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("north_arrow", mesh)
    obj.color = LABEL_COLOR
    collection.objects.link(obj)
    add_text("N", x, y + 1.6, LABEL_Z, 0.8, collection, name="north_N")


def build_labels(params, segments, collection, cut_height):
    """Room names, courtyard name, the street entrance, and markers that show
    door gaps (red, on the ground) and windows (blue, on top of the cut walls),
    since windows sit above the plan cut and cannot be seen from above."""
    size = params["render"]["stage1"]["label_size"]
    for room in params["rooms"]:
        for text, (cx, cy) in L.sub_rooms(params, room):
            add_text(text, cx, cy, LABEL_Z, size, collection, name=f"label_{room['id']}")
    c = params["courtyard"]
    add_text(c["label"], *c["label_at"], LABEL_Z, size * 1.2, collection, name="label_courtyard")

    door_r, win_r = [], []
    for seg in segments:
        (sx0, sx1), (sy0, sy1) = seg.bounds()
        for op in seg.openings:
            if seg.along == "x":
                rect = (op.lo, op.hi, sy0, sy1)
            else:
                rect = (sx0, sx1, op.lo, op.hi)
            if op.kind == "door":
                door_r.append(rect)
            else:
                win_r.append((rect, min(seg.height, cut_height)))
            if op.label:   # e.g. the street entrance: label it outside the wall
                if seg.along == "x":
                    add_text(op.label, op.center, sy1 + 0.9, LABEL_Z, size, collection,
                             name=f"label_{op.id}")
                else:
                    add_text(op.label, sx1 + 0.9, op.center, LABEL_Z, size, collection,
                             name=f"label_{op.id}")
    _strip_mesh("marks_doors", door_r, LABEL_Z, DOOR_MARK_COLOR, collection)
    # Window marks sit just above each wall top.
    bm = bmesh.new()
    for (x0, x1, y0, y1), h in win_r:
        z = h + 0.01
        v = [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
        bm.faces.new(v)
    mesh = bpy.data.meshes.new("marks_windows")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("marks_windows", mesh)
    obj.color = WINDOW_MARK_COLOR
    collection.objects.link(obj)

    # Legend, bottom right.
    lx, ly = 24.5, -1.6
    _strip_mesh("legend_door", [(lx - 0.3, lx + 0.3, ly - 0.15, ly + 0.15)], LABEL_Z,
                DOOR_MARK_COLOR, collection)
    add_text("door", lx + 1.1, ly, LABEL_Z, size, collection, name="legend_door_t")
    _strip_mesh("legend_win", [(lx - 0.3, lx + 0.3, ly - 1.0, ly - 0.7)], LABEL_Z,
                WINDOW_MARK_COLOR, collection)
    add_text("window", lx + 1.4, ly - 0.85, LABEL_Z, size, collection, name="legend_win_t")


# ---------------------------------------------------------------- scene / cameras

def setup_workbench(scene):
    """Flat, untextured look for layout checks."""
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.93, 0.93, 0.92)
    scene.render.image_settings.file_format = "PNG"


def _camera(scene, name):
    cam_data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    return cam


def plan_camera(scene, cfg):
    cam = _camera(scene, "cam_plan")
    cx, cy = cfg["center"]
    cam.location = (cx, cy, 60.0)
    cam.rotation_euler = (0.0, 0.0, 0.0)          # looks straight down, north up
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = cfg["ortho_scale"]
    cam.data.clip_end = 200.0
    return cam


def iso_camera(scene, cfg):
    """Orthographic view from the south-east, looking north-west."""
    cam = _camera(scene, "cam_iso_se")
    rot = Euler((math.radians(cfg["tilt_deg"]), 0.0, math.radians(cfg["heading_deg"])), "XYZ")
    forward = rot.to_matrix() @ Vector((0.0, 0.0, -1.0))
    cam.location = Vector(cfg["target"]) - forward * cfg["distance"]
    cam.rotation_euler = rot
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = cfg["ortho_scale"]
    cam.data.clip_end = 300.0
    return cam


def render_view(scene, cam, resolution, path, shadows, flat=False):
    """flat=True: unlit object colours (for the plan), else studio light."""
    scene.camera = cam
    sh = scene.display.shading
    sh.light = "FLAT" if flat else "STUDIO"
    sh.show_cavity = not flat
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.display.shading.show_shadows = shadows
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"[render] wrote {path}")
