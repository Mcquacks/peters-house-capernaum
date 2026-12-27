"""Sheets that show all versions of one house type together: the plans at one
scale, the same houses as simple blocks, and their size beside the houses
that exist already. Settings in presets/sheets/<type>.json."""

import json
import math
import os
import subprocess
import tempfile

import bpy
import numpy as np
from mathutils import Euler, Vector, geometry

from . import checks, layout, marks, render, roofs, walls


def _title(sheet, n, p):
    """The house's title, with its number unless the sheet says "numbers": false."""
    return (f"{n}. " if sheet.get("numbers", True) else "") + p['preset']['title']


def _collection(scene, name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


def _face(name, outline, z, color, col):
    pts = [Vector((x, y, z)) for x, y in outline]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [tuple(t) for t in geometry.tessellate_polygon([pts])])
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1.0)
    col.objects.link(o)


def _put(col, before, offset):
    """Move what was added to col since `before` to its place on the sheet."""
    for o in set(col.objects) - before:
        o.location.x += offset[0]
        o.location.y += offset[1]


def _ground(col, half, at):
    (x, y), z = at, -0.01
    render._strip_mesh("sheet_ground", [(x - half, x + half, y - half, y + half)], z, (0.97, 0.96, 0.94, 1.0), col)


def _scale_bar(cfg, at, size, col):
    s = cfg["scale_bar"]
    x, y = at
    before = set(col.objects)
    render._strip_mesh("scale_bar", [(0, s["length"], 0, s["height"])], render.LABEL_Z, (*s["color"], 1.0), col)
    render.add_text(f"{s['length']} m, a man's height", s["length"] / 2 + 0.9, s["height"] + size, render.LABEL_Z, size, col)
    _put(col, before, (x, y))


def _load(root, name):
    p = layout.load_params(root, name)
    segs = layout.build_layout(p)
    layout.attach(p, segs)
    return p, segs


def _plan_base(sheet, p, segs, cut, col):
    """Floors, yards and the walls cut at plan height."""
    from .courtyard import COURTYARD_COLOR
    for r in p["roofs"]["rooms"]:
        _face(f"floor_{r['id']}", r["outline"], 0.001, sheet["floor_color"], col)
    for c in p["courtyards"]:
        _face(c["id"], c["outline"], 0.002, COURTYARD_COLOR[:3], col)
    for i, s in enumerate(p.get("sheds", [])):
        _face(f"shed_{i}", s, 0.002, sheet["floor_color"], col)
    walls.build_box_walls(segs, col, cap=cut, suffix="_cut")


def _plans(scene, sheet, houses):
    cfg = sheet["plans"]
    col = _collection(scene, "sheet_plans")
    text = _collection(scene, "sheet_plans_text")
    none = bpy.data.collections.new("unused")
    _ground(col, 60.0, cfg["center"])
    for n, ((p, segs), at) in enumerate(zip(houses, cfg["at"]), 1):
        b0, b1 = set(col.objects), set(text.objects)
        _plan_base(sheet, p, segs, cfg["cut"], col)
        marks.build_marks(p, col, none, col)
        marks.build_steps(p, col, roofs.heights(p)["mud_top"])
        marks.build_ladders(p, col, roofs.heights(p)["mud_top"])
        doors, wins = [], []
        for w in segs:
            h = w.thickness / 2
            for op in w.openings:
                z = render.LABEL_Z if op.kind == "door" else min(w.height, cfg["cut"]) + 0.01
                (doors if op.kind == "door" else wins).append(
                    [(*w.point(s, k * h), z) for s, k in ((op.lo, -1), (op.hi, -1), (op.hi, 1), (op.lo, 1))])
        render._quads_object("doors", doors, render.DOOR_MARK_COLOR, col)
        render._quads_object("windows", wins, render.WINDOW_MARK_COLOR, col)

        total, _ = checks.areas(p, segs)
        sizes = {k: f"{a:.1f} x {b:.1f} m" for k, (a, b) in checks.room_sizes(p, segs).items()}
        W, D = checks.extent(segs)
        z, s = render.MARK_LABEL_Z, cfg["label_size"]
        for lab in p["labels"]:
            o = render.add_text(lab["text"].format(**sizes), *lab["at"], z, lab.get("size", s), text)
            o.rotation_euler.z = math.radians(lab.get("rot", 0.0))
        for c in [*p["courtyards"], *p["marks"], *p["stairs"], *p["ladders"]]:
            if c.get("label"):
                render.add_text(c["label"], *c["label_at"], z, s, text)
        render.add_text(_title(sheet, n, p), *cfg["title_at"], z, cfg["title_size"], text)
        render.add_text(f"{W:.1f} x {D:.1f} m over all, {total:.0f} m²", *cfg["size_line_at"], z, cfg["size_line_size"], text)
        _put(col, b0, at)
        _put(text, b1, at)
    h, lg = cfg["heading"], cfg["legend"]
    z = render.LABEL_Z
    render.add_text(h["text"], *h["at"], z, h["size"], text)
    (x, y), (w, d) = lg["at"], lg["swatch"]
    c = houses[0][0]["mark_colors"]
    for i, (name, color) in enumerate((("door", render.DOOR_MARK_COLOR[:3]), ("window, high up", render.WINDOW_MARK_COLOR[:3]),
                                       ("later joint or blocked door", c["repair"]), ("oven", c["fire"]),
                                       ("water jar", c["water"]), ("storage jar", c["clay"]), ("hand mill", c["stone"]))):
        yy = y - i * lg["step"]
        render._strip_mesh(f"legend_{i}", [(x, x + w, yy - d / 2, yy + d / 2)], z, (*color, 1.0), text)
        render.add_text(name, x + w + 0.3, yy, z, lg["size"], text).data.align_x = "LEFT"
    render.build_north_arrow(*cfg["north_at"], text)
    _scale_bar(sheet, cfg["scale_at"], lg["size"], text)
    render.check_labels(text)
    return {"sheet_plans", "sheet_plans_text"}, render.plan_camera(scene, cfg)


def _iso(scene, sheet, houses):
    cfg = sheet["iso"]
    col = _collection(scene, "sheet_iso")
    none = bpy.data.collections.new("unused")
    _ground(col, cfg["ground"], (0, 0))
    rot = Euler((math.radians(cfg["tilt_deg"]), 0.0, math.radians(cfg["heading_deg"])), "XYZ")
    a = math.radians(cfg["heading_deg"])
    squash = math.cos(math.radians(cfg["tilt_deg"]))      # how much the ground is shortened up the picture

    def ground(x, y):
        """The spot on the ground that appears x to the right and y up."""
        y /= squash
        return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)

    def text(body, x, y, size):
        o = render.add_text(body, *ground(x, y), 0.0, size, col)
        o.rotation_euler = rot
        o.display.show_shadows = False
        o.location -= rot.to_matrix() @ Vector((0, 0, -20.0))     # in front of everything
        return o

    for n, ((p, segs), at) in enumerate(zip(houses, cfg["at"]), 1):
        before = set(col.objects)
        for r in p["roofs"]["rooms"]:
            _face(f"floor_{r['id']}", r["outline"], 0.001, sheet["floor_color"], col)
        for c in p["courtyards"]:
            _face(c["id"], c["outline"], 0.002, (0.93, 0.88, 0.76), col)
        walls.build_box_walls(segs, col)
        marks.build_marks(p, none, col, col)
        top = roofs.heights(p)["mud_top"]
        marks.build_steps(p, col, top)
        marks.build_ladders(p, col, top)
        g = ground(*at)
        _put(col, before, (g[0] - cfg["center"][0], g[1] - cfg["center"][1]))
        text(_title(sheet, n, p), at[0], at[1] - cfg["title_drop"], cfg["title_size"])
    h = cfg["heading"]
    text(h["text"], *h["at"], h["size"])
    return {"sheet_iso"}, render.iso_camera(scene, cfg)


def _compare(scene, sheet, houses, root):
    cfg = sheet["compare"]
    col = _collection(scene, "sheet_compare")
    _ground(col, 80.0, cfg["center"])
    rows = [(p, segs, at, _title(sheet, n, p), cfg["title_at"])
            for n, ((p, segs), at) in enumerate(zip(houses, cfg["at"]), 1)]
    for o in cfg["others"]:
        p = layout.load_params(root, o["preset"])
        rows.append((p, layout.build_layout(p), o["at"], o["title"], o["title_at"]))
    for p, segs, at, title, title_at in rows:
        before = set(col.objects)
        _plan_base(sheet, p, segs, cfg["cut"], col)
        total, _ = checks.areas(p, segs)
        render.add_text(f"{title}\n{total:.0f} m²", *title_at, render.MARK_LABEL_Z, cfg["title_size"], col)
        print(f"[size] {title}: {total:.1f} m2")
        _put(col, before, at)
    _scale_bar(sheet, cfg["scale_at"], cfg["title_size"] * 0.8, col)
    render.check_labels(col)
    return {"sheet_compare"}, render.plan_camera(scene, cfg)


def build(root, out, name, scene, show_only):
    with open(os.path.join(root, "presets", "sheets", f"{name}.json"), encoding="utf-8") as f:
        sheet = json.load(f)
    houses = [_load(root, h) for h in sheet["houses"]]
    bad = []
    for h, (p, segs) in zip(sheet["houses"], houses):
        print(f"[house] {h}: {p['preset']['title']}")
        bad += [(h, b) for b in checks.report(p, segs)]
    render.setup_workbench(scene)
    for key, made in (("plans", _plans(scene, sheet, houses)), ("iso", _iso(scene, sheet, houses)),
                      ("compare", _compare(scene, sheet, houses, root))):
        show_only(scene, made[0])
        scene.view_settings.exposure = sheet[key].get("exposure", 0.0)
        render.render_view(scene, made[1], sheet[key]["resolution"], os.path.join(out, sheet["renders"], sheet[key]["file"]),
                           shadows=key == "iso", flat=key != "iso")
    print(f"[sheet] failures: {bad or 'none'}")
    if bad:
        raise SystemExit("[sheet] a house does not pass its checks")


# ------------------------------------------------------- the built houses

def _overlay(scene, cam, body, spot, size, res, dark):
    """Text that stands just in front of the camera. spot = its place in the
    picture (0..1 from the bottom left), size = share of the picture's height."""
    f = [cam.data.view_frame(scene=scene)[i] for i in (2, 0)]        # bottom left, top right
    d = 1.0 if cam.data.type == "ORTHO" else -f[0].z
    x0, y0, x1, y1 = f[0].x, f[0].y, f[1].x, f[1].y
    o = render.add_text(body, 0, 0, 0, size * (y1 - y0), scene.collection)
    o.data.align_x, o.data.align_y = "LEFT", "TOP"
    m = bpy.data.materials.new("overlay")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e, out = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0) if dark else (1.0, 1.0, 1.0, 1.0)
    e.inputs[1].default_value = 1.0 if dark else 6.0
    m.node_tree.links.new(e.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    o.visible_shadow = False
    o.parent = cam
    o.location = (x0 + (x1 - x0) * spot[0], y0 + (y1 - y0) * spot[1], -d)
    return o


def join(paths, columns, gap, out):
    """Set pictures of one size side by side in one PNG (or JPEG)."""
    tiles = []
    for p in paths:
        im = bpy.data.images.load(p)
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        tiles.append(a.reshape(h, w, 4))
    rows = math.ceil(len(tiles) / columns)
    H, W = rows * (h + gap) - gap, columns * (w + gap) - gap
    big = np.ones((H, W, 4), np.float32)
    for i, a in enumerate(tiles):
        r, c = divmod(i, columns)
        y = H - (r + 1) * h - r * gap
        big[y:y + h, c * (w + gap):c * (w + gap) + w] = a
    im = bpy.data.images.new("sheet", W, H)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(big.ravel())
    im.filepath_raw, im.file_format = out, "JPEG" if out.endswith(".jpg") else "PNG"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(**({"quality": 82} if out.endswith(".jpg") else {}))
    print(f"[sheet] wrote {out}")


def stack(paths, gap, out):
    """Set pictures of one width under one another."""
    ims = [bpy.data.images.load(p) for p in paths]
    W, H = max(im.size[0] for im in ims), sum(im.size[1] + gap for im in ims) - gap
    big, y = np.ones((H, W, 4), np.float32), H
    for im in ims:
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        big[y - h:y, :w] = a.reshape(h, w, 4)
        y -= h + gap
    im = bpy.data.images.new("stack", W, H)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(big.ravel())
    im.filepath_raw, im.file_format = out, "PNG"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save()
    print(f"[sheet] wrote {out}")


def _apart(name, stage, view, house, folder):
    """One picture job in a Blender of its own: opening several finished
    houses one after another in one Blender can hang it."""
    cmd = [bpy.app.binary_path, "--background", "--python", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build_house.py"),
           "--", "--sheet", name, "--stage", str(stage), "--views", view, "--sheet-house", str(house), "--sheet-folder", folder]
    for _ in range(2):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        except subprocess.TimeoutExpired:
            print(f"[sheet] {view}, house {house}: no answer in 900 s, trying again", flush=True)
            continue
        if r.returncode == 0 and "Traceback" not in r.stdout + r.stderr:
            return
        print(r.stdout[-1500:] + r.stderr[-1500:], flush=True)
    raise SystemExit(f"[sheet] {view}, house {house}: no picture")


def _todo(sheet, stage, views):
    return {k: v for k, v in sheet[f"stage{stage}"].items() if not views or k in views}


def tile_house(root, out, name, stage, views, n, folder):
    """The pictures of house number n, for the sheets that show every house
    alone; n = 0, -1, -2 ...: a part of a sheet that shows all in one scene."""
    with open(os.path.join(root, "presets", "sheets", f"{name}.json"), encoding="utf-8") as f:
        sheet = json.load(f)
    todo, t = _todo(sheet, stage, views), sheet["tiles"]
    if n <= 0:
        from . import row
        for k, v in todo.items():
            row.KINDS[v["kind"]](root, out, sheet, v, stage, -n, folder)
        return
    h = sheet["houses"][n - 1]
    p, segs = _load(root, h)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root, f"{p['preset']['blend']}_stage{stage}.blend"))
    scene = bpy.context.scene
    from . import levels
    levels.bring(root, h, stage, scene)
    render.setup_eevee_preview(scene, p["render"]["preview"], keep_materials=stage >= 6)
    W, D = checks.extent(segs)
    for k, v in todo.items():
        v = dict(v, **v.get("each", {}).get(h, {}))
        c = dict(v, target=[v["target"][0] + W / 2, v["target"][1] + D / 2, v["target"][2]]) if v["kind"] == "iso" else v
        cam = render.iso_camera(scene, c) if v["kind"] == "iso" else render.look_camera(scene, f"cam_{k}", c)
        scene.render.resolution_x, scene.render.resolution_y = v["resolution"]
        gone = [o for o in scene.objects if o.name.startswith(tuple(v.get("hide", ()))) and not o.hide_render]
        if "hide_above" in v:                    # what lies on a roof that is taken off
            gone += [o for o in scene.objects if o.type == "MESH" and o not in gone and not o.hide_render
                     and min((o.matrix_world @ Vector(b)).z for b in o.bound_box) > v["hide_above"]]
        for o in gone:
            o.hide_render = True
        text = [_overlay(scene, cam, sheet.get("titles", {}).get(h) or _title(sheet, n, p), (0.02, 0.975), t["label_size"] * v.get("text", 1.0), v["resolution"], v.get("dark", True))]
        if n == 1 and v.get("heading") and len(sheet["houses"]) % t["columns"] == 0:
            print(f"[sheet] {k}: no free place for the heading")
        scene.view_settings.exposure = v.get("exposure", 0.0)
        path = os.path.join(folder, f"{k}_{n}.png")
        render.render_view(scene, cam, v["resolution"], path, shadows=True)
        for o in text:
            bpy.data.objects.remove(o)
        for o in gone:
            o.hide_render = False


def build_tiles(root, out, name, stage, views, show_only):
    """Pictures of the houses as built so far (their saved .blend files):
    every house alone from the same camera, then all set side by side."""
    with open(os.path.join(root, "presets", "sheets", f"{name}.json"), encoding="utf-8") as f:
        sheet = json.load(f)
    from . import row
    t, todo, folder = sheet["tiles"], _todo(sheet, stage, views), tempfile.mkdtemp(prefix="sheet_")
    for k in [k for k, v in todo.items() if v["kind"] in row.KINDS]:      # all houses in one scene
        v = todo.pop(k)
        for n in range(row.PARTS.get(v["kind"], lambda c: 0)(v), -1, -1):
            _apart(name, stage, k, -n, folder)
        print(f"[sheet] {k} done", flush=True)
    if not todo:
        return
    for n in range(1, len(sheet["houses"]) + 1):
        _apart(name, stage, ",".join(todo), n, folder)
        print(f"[sheet] house {n} done", flush=True)
    paths = {k: [os.path.join(folder, f"{k}_{n}.png") for n in range(1, len(sheet["houses"]) + 1)] for k in todo}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.use_stamp_filename = False
    for k, v in todo.items():
        if len(paths[k]) % t["columns"]:                 # the last place holds the heading
            for o in list(scene.objects):
                bpy.data.objects.remove(o)
            render.setup_workbench(scene)
            w, h = v["resolution"]
            cam = render.iso_camera(scene, {"tilt_deg": 0.0, "heading_deg": 0.0, "target": [0, 0, 0], "distance": 10.0, "ortho_scale": w / h})
            render.add_text(v["heading"], 0, 0, 0, t["heading_size"] * 1.4, scene.collection)
            path = os.path.join(folder, f"{k}_heading.png")
            render.render_view(scene, cam, v["resolution"], path, shadows=False, flat=True)
            paths[k].append(path)
        join(paths[k], t["columns"], t["gap"], os.path.join(out, sheet["renders"], f"{k}.png"))
