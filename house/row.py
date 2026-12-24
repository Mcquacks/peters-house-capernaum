"""Pictures that need several finished houses in one scene: the street (all
versions side by side along a lane) and the sheet of new models. Both read
the houses' saved .blend files; nothing is built again."""

import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import render, sheet


def _shift_marks(mats, M):
    """Stains and grime are painted by position, so a house that has been
    moved needs its materials moved along with it."""
    loc, rot, _ = M.decompose()
    for m in mats:
        nt = m.node_tree
        for n in [n for n in nt.nodes if n.type == "NEW_GEOMETRY"] if nt else ():
            links = [k for k in nt.links if k.from_node == n and k.from_socket.name == "Position"]
            if not links:
                continue
            back = nt.nodes.new("ShaderNodeMapping")
            back.vector_type = "TEXTURE"             # the inverse of the move
            back.inputs["Location"].default_value = loc
            back.inputs["Rotation"].default_value = rot.to_euler()
            ends = [k.to_socket for k in links]
            nt.links.new(n.outputs["Position"], back.inputs["Vector"])
            for s in ends:
                nt.links.new(back.outputs["Vector"], s)


def _bring(path, want=None):
    """Append a house's visible collections. Returns (objects, new materials)."""
    before = set(bpy.data.materials)
    with bpy.data.libraries.load(path) as (src, dst):
        dst.collections = list(src.collections)
    objs = [o for c in dst.collections if c and not c.hide_render for o in c.objects if not o.hide_render]
    return objs, [m for m in bpy.data.materials if m not in before], [c for c in dst.collections if c]


def _begin(p, c):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render.setup_eevee_preview(scene, dict(p["render"]["preview"], **c.get("light", {})), keep_materials=True)
    scene.view_settings.exposure = c.get("exposure", 0.0)
    scene.render.use_stamp_filename = False
    return scene


def _flat(name, value):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (value, value, value, 1.0)
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def _dress(objs, mat):
    for me in {o.data for o in objs if o.type == "MESH"}:
        me.materials.clear()
        me.materials.append(mat)


def street(root, out, spec, c, stage, part, folder):
    """Every house at its place on the lane, then each view of it. The
    materials of five houses together fill the memory, so each house is
    photographed in its own Blender (part = 1, 2, ...) while the others stand
    there in plain grey, with a mask of where it is seen; part 0 joins them."""
    if part == 0:
        return _join_street(root, out, spec, c, folder)
    houses = {h: sheet._load(root, h)[0] for h in spec["houses"]}
    scene = _begin(next(iter(houses.values())), c)
    earth, stands = None, {}
    for h, (x, y, turn) in c["at"].items():
        objs, mats, cols = _bring(os.path.join(root, f"{houses[h]['preset']['blend']}_stage{stage}.blend"))
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        own = set(objs)
        for o in objs:
            if o.name.split(".")[0] in ("ground", "yard"):
                if earth is None and o.name.startswith("ground"):
                    earth = o.data.materials[0].copy()
                continue
            scene.collection.objects.link(o)
            stands.setdefault(h, []).append(o)
        bpy.context.view_layer.update()              # until then nothing knows where it stands
        for o in own:
            if o.parent not in own:
                o.matrix_world = M @ o.matrix_world
        _shift_marks([m for m in mats if m is not earth], M)
    x0, y0, x1, y1 = c["ground"]
    me = bpy.data.meshes.new("lane")
    me.from_pydata([(x0, y0, -0.002), (x1, y0, -0.002), (x1, y1, -0.002), (x0, y1, -0.002)], [], [(0, 1, 2, 3)])
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for v in a.data:
        v.color = (*c["ground_color"], 1.0)
    me.materials.append(earth)
    scene.collection.objects.link(bpy.data.objects.new("lane", me))
    order = list(c["at"])
    grey = bpy.data.materials.new("others")
    grey.use_nodes = True
    next(n for n in grey.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.12, 0.12, 0.12, 1.0)
    for h in order:
        if h != order[part - 1]:
            _dress(stands[h], grey)
    shots = [(i, j, v) for i, line in enumerate(c["rows"]) for j, v in enumerate(line)]
    for i, j, v in shots:
        cam = render.look_camera(scene, f"cam_{i}_{j}", v)
        scene.render.resolution_x, scene.render.resolution_y = v["resolution"]
        t = sheet._overlay(scene, cam, v["label"], (0.012, 0.97), v.get("text", 0.045), v["resolution"], True)
        render.render_view(scene, cam, v["resolution"], os.path.join(folder, f"{i}_{j}_{part}.png"), shadows=True)
        bpy.data.objects.remove(t)
    _dress([o for o in scene.objects], _flat("mask_off", 0.0))
    _dress(stands[order[part - 1]], _flat("mask_on", 1.0))
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"].default_value = 0.0
    scene.view_settings.view_transform, scene.view_settings.exposure = "Raw", 0.0
    for i, j, v in shots:
        render.render_view(scene, bpy.data.objects[f"cam_{i}_{j}"], v["resolution"], os.path.join(folder, f"{i}_{j}_{part}_mask.png"), shadows=False)


def _pixels(path):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def _join_street(root, out, spec, c, folder):
    rows = []
    for i, line in enumerate(c["rows"]):
        paths = []
        for j in range(len(line)):
            shots = [_pixels(os.path.join(folder, f"{i}_{j}_{n}.png")) for n in range(1, len(c["at"]) + 1)]
            masks = [_pixels(os.path.join(folder, f"{i}_{j}_{n}_mask.png"))[:, :, :1] for n in range(1, len(c["at"]) + 1)]
            rest = np.clip(1.0 - sum(masks), 0.0, 1.0)
            a = sum(s * m for s, m in zip(shots, masks)) + shots[0] * rest       # sky and lane are the same in all
            a = a / (sum(masks) + rest)
            a[:, :, 3] = 1.0
            im = bpy.data.images.new("joined", a.shape[1], a.shape[0])
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(a.astype(np.float32).ravel())
            paths.append(os.path.join(folder, f"{i}_{j}.png"))
            im.filepath_raw, im.file_format = paths[-1], "PNG"
            im.save()
        rows.append(os.path.join(folder, f"row_{i}.png"))
        sheet.join(paths, len(paths), c["gap"], rows[-1])
    sheet.stack(rows, c["gap"], os.path.join(out, spec["renders"], "street.png"))


def new_props(root, out, spec, c, stage, part, folder):
    """The models made for these houses, one per cell, with their real sizes."""
    first = sheet._load(root, spec["houses"][0])[0]
    scene = _begin(first, c)
    from .objects import _ink
    ink, found = None, {}
    for h in spec["houses"]:
        ps = sheet._load(root, h)[0]["preset"]
        objs, mats, _ = _bring(os.path.join(root, f"{ps['blend']}_stage{stage}.blend"))
        for o in objs:
            if o.get("model") in c["models"].get(h, ()):
                found.setdefault((h, o["model"]), o.data)
        _shift_marks(mats, Matrix.Translation(c["marks_away"]))   # no house stains or grime on the sheet
    lost = [(h, m) for h, L in c["models"].items() for m in L if (h, m) not in found]
    if lost:
        raise SystemExit(f"[sheet] models not found: {lost}")
    names, cw, rh, cols = [(h, m) for h, L in c["models"].items() for m in L], c["cell"], c["row"], c["columns"]
    ink = _ink()
    for i, k in enumerate(names):
        me = found[k]
        V = [v.co for v in me.vertices]
        lo, hi = [Vector([f(v[a] for v in V) for a in range(3)]) for f in (min, max)]
        size = hi - lo
        s = min(c["fit"] * cw / max(size), c["max_scale"])
        x, y = (i % cols) * cw, -(i // cols) * rh
        o = bpy.data.objects.new(f"sheet_{k[1]}", me)
        o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(c["yaw_deg"]), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
        scene.collection.objects.link(o)
        t = render.add_text(f"{c['names'].get(k[1], k[1].replace('_', ' '))}\n{size.x:.2f} x {size.y:.2f} x {size.z:.2f} m", x, y - cw * 0.47, 0.001, c["label_size"], scene.collection)
        t.data.materials.append(ink)
    rows = math.ceil(len(names) / cols)
    mid = ((cols - 1) * cw / 2, -(rows - 1) * rh / 2)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(*mid, -0.001))
    g = bpy.context.active_object
    g.scale = (cols * cw + 4, rows * rh + 4, 1)
    fl = bpy.data.materials.new("sheet_floor")
    fl.use_nodes = True
    b = next(n for n in fl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c["ground_color"], 1.0)
    b.inputs["Roughness"].default_value = 1.0
    g.data.materials.append(fl)
    render.ortho_view(scene, "cam_sheet", mid, (cols * cw, rows * rh), c["camera_tilt_deg"], c["resolution"], os.path.join(out, spec["renders"], "new_props.png"))


KINDS = {"street": street, "new_props": new_props}
PARTS = {"street": lambda c: len(c["at"])}      # how many Blenders come before the one that joins
