"""Pictures that need several finished houses in one scene: the street (all
versions side by side along a lane) and the sheet of new models. Both read
the houses' saved .blend files; nothing is built again."""

import math
import os
import tempfile

import bpy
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


def street(root, out, spec, c, stage):
    """Every house at its place on the lane, then each view of it."""
    houses = {h: sheet._load(root, h)[0] for h in spec["houses"]}
    scene = _begin(next(iter(houses.values())), c)
    earth = None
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
    folder, rows = tempfile.mkdtemp(prefix="street_"), []
    for i, line in enumerate(c["rows"]):
        paths = []
        for j, v in enumerate(line):
            cam = render.look_camera(scene, f"cam_{i}_{j}", v)
            scene.render.resolution_x, scene.render.resolution_y = v["resolution"]
            t = [sheet._overlay(scene, cam, v["label"], (0.012, 0.97), v.get("text", 0.045), v["resolution"], True)]
            for body, at in v.get("names", ()):
                t.append(sheet._overlay(scene, cam, body, at, v.get("text", 0.045), v["resolution"], True))
            paths.append(os.path.join(folder, f"{i}_{j}.png"))
            render.render_view(scene, cam, v["resolution"], paths[-1], shadows=True)
            for o in t:
                bpy.data.objects.remove(o)
        rows.append(os.path.join(folder, f"row_{i}.png"))
        sheet.join(paths, len(paths), c["gap"], rows[-1])
    sheet.stack(rows, c["gap"], os.path.join(out, spec["renders"], "street.png"))


def new_props(root, out, spec, c, stage):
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
