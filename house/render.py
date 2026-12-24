"""Check renders: cameras, plan overlays (grid, labels, markers) and output.

Overlays go in their own collection so they can be shown in the plan view
and hidden in perspective / isometric views.
"""

import math
import os

import bmesh
import bpy
from mathutils import Euler, Vector


LABEL_COLOR = (0.05, 0.05, 0.05, 1.0)
GRID_MINOR_COLOR = (0.60, 0.56, 0.49, 1.0)
GRID_MAJOR_COLOR = (0.38, 0.35, 0.30, 1.0)
DOOR_MARK_COLOR = (0.75, 0.20, 0.12, 1.0)
WINDOW_MARK_COLOR = (0.10, 0.35, 0.80, 1.0)
GRID_Z = 0.008          # above the courtyard face
LABEL_Z = 0.02
MARK_LABEL_Z = 5.0      # above every stand-in (plan view only)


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


def _quads_object(name, quads, color, collection):
    """One object made of flat quads, each given as four (x, y, z) corners."""
    bm = bmesh.new()
    for q in quads:
        bm.faces.new([bm.verts.new(p) for p in q])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.color = color
    collection.objects.link(obj)
    return obj


def build_labels(params, walls, collection, cut_height):
    """Room and courtyard names, the main entrance, and markers that show
    door gaps (red, on the ground) and windows (blue, on top of the cut walls),
    since windows sit above the plan cut and cannot be seen from above."""
    cfg = params["render"]["stage1"]
    size = cfg["label_size"]
    for i, lab in enumerate(params["labels"]):
        add_text(lab["text"], *lab["at"], LABEL_Z, size, collection, name=f"label_{i:02d}")
    for c in params["courtyards"]:
        add_text(c["label"], *c["label_at"], LABEL_Z, size * 1.2, collection,
                 name=f"label_{c['id']}")

    doors, wins = [], []
    for w in walls:
        h = w.thickness / 2
        for op in w.openings:
            if op.kind == "door":
                z = LABEL_Z
            else:
                z = min(w.height, cut_height) + 0.01
            quad = [(*w.point(op.lo, -h), z), (*w.point(op.hi, -h), z),
                    (*w.point(op.hi, h), z), (*w.point(op.lo, h), z)]
            (doors if op.kind == "door" else wins).append(quad)
            if op.label:   # e.g. the main entrance: label it beside the wall
                x, y = w.point(op.s, h + 1.6)   # left of a->b (outside, for the entrance)
                add_text(op.label, x, y, LABEL_Z, size, collection, name=f"label_{op.id}")
    _quads_object("marks_doors", doors, DOOR_MARK_COLOR, collection)
    _quads_object("marks_windows", wins, WINDOW_MARK_COLOR, collection)

    # Legend.
    lx, ly = cfg["legend_at"]
    _strip_mesh("legend_door", [(lx - 0.3, lx + 0.3, ly - 0.15, ly + 0.15)], LABEL_Z,
                DOOR_MARK_COLOR, collection)
    add_text("door", lx + 1.1, ly, LABEL_Z, size, collection, name="legend_door_t")
    _strip_mesh("legend_win", [(lx - 0.3, lx + 0.3, ly - 1.0, ly - 0.7)], LABEL_Z,
                WINDOW_MARK_COLOR, collection)
    add_text("window", lx + 1.4, ly - 0.85, LABEL_Z, size, collection, name="legend_win_t")


def build_mark_labels(params, collection):
    """Names of the marked things (a preset's "marks") and of the roof steps,
    above everything else in the plan view."""
    cfg = params["render"]["stage1"]
    size = cfg["label_size"]
    for m in params["marks"]:
        if m.get("label") and m.get("view") != "iso":
            add_text(m["label"], *m["label_at"], MARK_LABEL_Z, size, collection, name=f"label_{m['id']}")
    for st in params["stairs"]:
        add_text(f"{st['risers']} steps up to the roof", *cfg["stairs_label"], MARK_LABEL_Z, size,
                 collection, name=f"label_steps_{st['id']}")


def check_labels(collection):
    """Print every pair of labels that overlap in plan."""
    bpy.context.view_layer.update()
    boxes = []
    for o in collection.objects:
        if o.type == "FONT":
            P = [o.matrix_world @ Vector(c) for c in o.bound_box]
            boxes.append((o.name, min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)))
    n = 0
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]:
                print(f"[check] labels overlap: {a[0]} / {b[0]}")
                n += 1
    print(f"[check] {len(boxes)} labels, {n} overlaps")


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


def look_camera(scene, name, cfg):
    """Perspective camera at cfg['location'] aimed at cfg['target']."""
    cam = _camera(scene, name)
    cam.location = cfg["location"]
    direction = Vector(cfg["target"]) - Vector(cfg["location"])
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = cfg["lens"]
    cam.data.clip_start = 0.05
    cam.data.clip_end = 300.0
    return cam


def _engine_id(*names):
    """The first of the given render engine ids this Blender build has."""
    have = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    return next(n for n in names if n in have)


def _preview_material(name, rough, bump=None):
    """Matte material coloured by the mesh's 'Col' attribute, with an optional
    fine noise bump so stone faces don't look polished."""
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or \
            nodes.new("ShaderNodeOutputMaterial")
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if bump:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump["scale"]
        noise.inputs["Detail"].default_value = bump["detail"]
        bmp = nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump["strength"]
        bmp.inputs["Distance"].default_value = bump["distance"]
        links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def setup_eevee_preview(scene, cfg, keep_materials=False):
    """Eevee with one sun, a plain sky colour and matte preview materials:
    enough to judge shapes, without the plastic look of Workbench.
    keep_materials=True (stage 6 on): light only, keep the real materials."""
    import numpy as np
    from .walls import set_point_colors
    scene.render.engine = _engine_id("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE")
    scene.eevee.taa_render_samples = cfg["samples"]
    scene.view_settings.view_transform = "AgX" if "AgX" in [
        i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items
    ] else "Filmic"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    w = scene.world
    if hasattr(w, "use_nodes") and not w.use_nodes:
        w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*cfg["world_color"], 1.0)
    bg.inputs["Strength"].default_value = cfg["world_strength"]

    sun = bpy.data.objects.new("preview_sun", bpy.data.lights.new("preview_sun", "SUN"))
    sun.data.energy = cfg["sun_strength"]
    sun.data.angle = math.radians(cfg["sun_angle_deg"])
    sun.rotation_euler = [math.radians(a) for a in cfg["sun_rotation_deg"]]
    scene.collection.objects.link(sun)

    if keep_materials:
        return
    stone = _preview_material("preview_stone", cfg["stone_roughness"], cfg["stone_bump"])
    plain = _preview_material("preview_plain", cfg["plain_roughness"])
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        if not obj.data.color_attributes:
            set_point_colors(obj.data, np.tile(np.array(obj.color), (len(obj.data.vertices), 1)))
        obj.data.materials.clear()
        obj.data.materials.append(stone if obj.name.startswith("wall_stones_") else plain)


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


def swatch_sheet(scene, cfg, entries, path):
    """Material swatch sheet: for each material a flat square showing its
    baked maps and, beside it, a sphere with the live procedural material.
    entries = [(label, tile_material, sphere_material)]."""
    cols = cfg["columns"]
    cw, ch = cfg["cell"]
    rows = math.ceil(len(entries) / cols)
    W, H = cols * cw, rows * ch
    ink = bpy.data.materials.new("swatch_ink")
    ink.diffuse_color = (0.02, 0.02, 0.02, 1.0)
    if hasattr(ink, "use_nodes") and not ink.use_nodes:
        ink.use_nodes = True
    bsdf = next(n for n in ink.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)
    floor = bpy.data.materials.new("swatch_floor")
    if hasattr(floor, "use_nodes") and not floor.use_nodes:
        floor.use_nodes = True
    fb = next(n for n in floor.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fb.inputs["Base Color"].default_value = (*cfg["ground_color"], 1.0)
    fb.inputs["Roughness"].default_value = 1.0

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(W / 2, -H / 2, -0.002))
    g = bpy.context.active_object
    g.scale = (W + 2, H + 2, 1)
    g.data.materials.append(floor)
    t = cfg["tile"]
    for i, (label, tmat, smat) in enumerate(entries):
        cx, cy = (i % cols) * cw + 0.3, -(i // cols) * ch - 0.3
        bpy.ops.mesh.primitive_plane_add(size=t, location=(cx + t / 2, cy - t / 2, 0))
        bpy.context.active_object.data.materials.append(tmat)
        r = cfg["sphere_radius"]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24,
                                             location=(cx + t + 0.12 + r, cy - t / 2, r))
        sp = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        sp.data.materials.append(smat)
        txt = add_text(label, cx + t / 2 + 0.3, cy - t - 0.22, 0.001, cfg["label_size"],
                       scene.collection, name=f"swatch_label_{label}")
        txt.data.materials.append(ink)

    cam = _camera(scene, "cam_swatch")
    cam.data.type = "ORTHO"
    tilt = math.radians(cfg["camera_tilt_deg"])
    cam.rotation_euler = (tilt, 0, 0)
    cy = -H / 2 - 0.15
    cam.location = (W / 2, cy - 30 * math.sin(tilt), z + 30 * math.cos(tilt))
    rx, ry = cfg["resolution"]
    cam.data.ortho_scale = max(W + 0.3, (H * math.cos(tilt) + 0.6) * rx / ry)
    cam.data.clip_end = 100
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = rx, ry
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"[render] wrote {path}")


def ortho_view(scene, name, centre, size, tilt_deg, resolution, path, z=0.0):
    """A tilted orthographic view looking north onto a flat sheet laid out
    round centre (x, y) with extent size (w, h)."""
    cam = _camera(scene, name)
    cam.data.type = "ORTHO"
    tilt = math.radians(tilt_deg)
    cam.rotation_euler = (tilt, 0, 0)
    W, H = size
    cam.location = (centre[0], centre[1] - 30 * math.sin(tilt), 30 * math.cos(tilt))
    rx, ry = resolution
    cam.data.ortho_scale = max(W + 0.3, (H * math.cos(tilt) + 0.6) * rx / ry)
    cam.data.clip_end = 100
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = rx, ry
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"[render] wrote {path}")
