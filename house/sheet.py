"""Sheets that show all versions of one house type together: the plans at one
scale, the same houses as simple blocks, and their size beside the houses
that exist already. Settings in presets/sheets/<type>.json."""

import json
import math
import os

import bpy
from mathutils import Euler, Vector, geometry

from . import checks, layout, marks, render, roofs, walls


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
        render.add_text(f"{n}. {p['preset']['title']}", *cfg["title_at"], z, cfg["title_size"], text)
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
        text(f"{n}. {p['preset']['title']}", at[0], at[1] - cfg["title_drop"], cfg["title_size"])
    h = cfg["heading"]
    text(h["text"], *h["at"], h["size"])
    return {"sheet_iso"}, render.iso_camera(scene, cfg)


def _compare(scene, sheet, houses, root):
    cfg = sheet["compare"]
    col = _collection(scene, "sheet_compare")
    _ground(col, 80.0, cfg["center"])
    rows = [(p, segs, at, f"{n}. {p['preset']['title']}", cfg["title_at"])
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
