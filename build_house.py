"""Entry point: builds a house (Peter's in Capernaum, c. AD 30, by default) from nothing.

Run headless:
    blender --background --python build_house.py -- --stage 1 [--seed 1] [--no-render]
        [--preset hanan_house]

Every run resets Blender to an empty scene, reads params.json, builds the
stages up to --stage, renders that stage's check images into renders/ and
saves the scene as house_stageN.blend.
"""

import argparse
import os
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from house import walkthrough as walk  # noqa: E402
from house import checks, columns, courtyard, crooked, export, export_checks, export_preset, hollows, home, layout, look_round, marks, materials, objects, openings, plaster, render, roof_checks, roofs, setting, shade, sheet, stairs, stone_checks, village, village_yard, walls, yard, yard_checks  # noqa: E402

MAX_STAGE = 9   # stages implemented so far
OUT = os.path.join(ROOT, "renders")
TEX = os.path.join(ROOT, "textures")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", type=int, default=1)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--preset", default=layout.DEFAULT_PRESET, choices=layout.preset_names(ROOT),
                   help="which house: peters_house is params.json; others are presets/<name>.json")
    p.add_argument("--sheet", default=None, help="the pictures of all versions of one house type (presets/sheets/NAME.json)")
    p.add_argument("--sheet-house", type=int, default=None, help="used by --sheet itself: only this house's part, in --sheet-folder")
    p.add_argument("--sheet-folder", default=None)
    p.add_argument("--village-export", default=None, help="Unreal export of many small houses (presets/exports/NAME.json): with --bake textures, "
                   "with --preset one house from its saved stage 7 file, alone: join the lists and check the folder")
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--look-round", action="store_true", help="photograph the saved house from every side, for checking")
    p.add_argument("--walkthrough", action="store_true",
                   help="build to stage 8 and render the eye-level walkthrough frames")
    p.add_argument("--frames", default=None, help="walkthrough: only frames A-B (or a list A,B,C)")
    p.add_argument("--encode", action="store_true", help="walkthrough: join rendered frames into the MP4")
    p.add_argument("--check-path", action="store_true", help="walkthrough: report frames where the eye comes too close to geometry")
    p.add_argument("--bake", default=None, help="bake only these materials (A,B,C)")
    p.add_argument("--views", type=lambda v: v.split(","), default=None, help="stage 8: only these pictures (A,B,C)")
    p.add_argument("--no-bake", action="store_true",
                   help="stage 6+: skip baking, reuse texture maps already in textures/")
    return p.parse_args(argv)


def new_collection(scene, name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


def reset_scene():
    """Start from a truly empty file so every run is identical."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.use_stamp_filename = False      # or every picture holds this computer's folder names
    return scene


def show_only(scene, visible):
    """Render only the named top-level collections."""
    for col in scene.collection.children:
        col.hide_render = col.name not in visible


# ----------------------------------------------------------------- stage 1

def build_stage1(params, scene):
    """Layout: box walls with door/window gaps, ground, courtyard outline.
    The box walls are kept in later stages as the low-poly walls."""
    segs = layout.build_layout(params)
    site = new_collection(scene, "site")
    courtyard.build_ground(params, site)
    courtyard.build_courtyard_outline(params, site)
    walls.build_box_walls(segs, new_collection(scene, "walls_lowpoly"))
    print(f"[stage1] {len(segs)} walls, {sum(len(s.openings) for s in segs)} openings")
    return segs


def render_stage1(params, scene, segs):
    """Plan (section cut at plan_cut_height, grid, labels) and SE isometric."""
    cfg = params["render"]["stage1"]
    cut = cfg["plan_cut_height"]
    # The same walls cut off at plan height, so door gaps read from above.
    walls.build_box_walls(segs, new_collection(scene, "walls_plan_cut"), cap=cut, suffix="_cut")
    overlay = new_collection(scene, "plan_overlay")
    render.build_grid(cfg, overlay)
    render.build_labels(params, segs, overlay, cut)
    render.build_north_arrow(*cfg["north_arrow_at"], overlay)

    render.setup_workbench(scene)
    show_only(scene, {"site", "walls_plan_cut", "plan_overlay"})
    render.render_view(scene, render.plan_camera(scene, cfg["plan"]), cfg["plan"]["resolution"],
                       os.path.join(OUT, "stage1_plan.png"), shadows=False, flat=True)
    show_only(scene, {"site", "walls_lowpoly"})
    render.render_view(scene, render.iso_camera(scene, cfg["iso"]), cfg["iso"]["resolution"],
                       os.path.join(OUT, "stage1_iso_se.png"), shadows=True)


def build_preset_stage1(params, scene, segs):
    """What a preset's stage 1 adds: stand-ins for the contents, the roof
    steps, the lanes, and the layout checks."""
    layout.attach(params, segs)
    ps = params["preset"]
    site = bpy.data.collections["site"]
    color = params["mark_colors"]["lane"]
    marks.build_lanes(params["lanes"], site, color)
    near = [p for p in params["setting"]["lanes"]["paths"] if p["id"] in ps["neighbour_lanes"]]
    marks.build_lanes(near, site, color, offset=ps["origin"])
    both = new_collection(scene, "marks")
    marks.build_marks(params, new_collection(scene, "marks_plan"), new_collection(scene, "marks_iso"), both)
    marks.build_steps(params, both, roofs.heights(params)["mud_top"])
    marks.build_ladders(params, both, roofs.heights(params)["mud_top"])
    if checks.report(params, segs):
        raise SystemExit("[check] the layout does not pass its own checks")


def place_in_world(scene, params):
    """Move the whole house from its own frame to its place beside Peter's."""
    for o in scene.objects:
        if o.type not in {"CAMERA", "LIGHT"}:
            o.location.x += params["preset"]["origin"][0]
            o.location.y += params["preset"]["origin"][1]


def render_preset_stage1(params, scene, segs, out):
    """A preset's plan and isometric view in its own frame, then (moved to
    its place in the world) from above beside the neighbouring house."""
    ps, cfg = params["preset"], params["render"]["stage1"]
    walls.build_box_walls(segs, new_collection(scene, "walls_plan_cut"), cap=cfg["plan_cut_height"], suffix="_cut")
    overlay = new_collection(scene, "plan_overlay")
    render.build_grid(cfg, overlay)
    render.build_labels(params, segs, overlay, cfg["plan_cut_height"])
    render.build_mark_labels(params, overlay)
    render.build_north_arrow(*cfg["north_arrow_at"], overlay)
    render.check_labels(overlay)

    render.setup_workbench(scene)
    show_only(scene, {"site", "walls_plan_cut", "plan_overlay", "marks", "marks_plan"})
    render.render_view(scene, render.plan_camera(scene, cfg["plan"]), cfg["plan"]["resolution"],
                       os.path.join(out, "stage1_plan.png"), shadows=False, flat=True)
    show_only(scene, {"site", "walls_lowpoly", "marks", "marks_iso"})
    render.render_view(scene, render.iso_camera(scene, cfg["iso"]), cfg["iso"]["resolution"],
                       os.path.join(out, "stage1_iso_se.png"), shadows=True)

    # Beside the neighbour: one camera from above, so both are at one scale.
    place_in_world(scene, params)
    other = layout.load_params(ROOT, ps["neighbour"])
    osegs = layout.build_layout(other)
    near = new_collection(scene, "neighbour")
    courtyard.build_courtyard_outline(other, near)
    walls.build_box_walls(osegs, near, cap=cfg["plan_cut_height"], suffix="_cut")
    marks.build_lanes([p for p in other["setting"]["lanes"]["paths"] if p["id"] not in ps["neighbour_lanes"]],
                      near, params["mark_colors"]["lane"])
    side = cfg["side_by_side"]
    text = new_collection(scene, "side_by_side")
    render.build_grid(side, text)
    size = {}
    for key, p, sg in (("house", params, segs), ("neighbour", other, osegs)):
        total, rooms = checks.areas(p, sg)
        size[key] = f"{total:.0f}"
        print(f"[area] {key}: {total:.0f} m2 in all; inside " +
              ", ".join(f"{k} {v:.1f}" for k, v in rooms.items()) + f"; rooms {sum(rooms.values()):.0f} m2")
        print(f"[angles] {key}: {checks.describe_angles(checks.crookedness(p, sg))}")
    for t in side["titles"]:
        render.add_text(t["text"].format(**size), *t["at"], render.LABEL_Z, t["size"], text)
    show_only(scene, {"site", "walls_plan_cut", "marks", "marks_plan", "neighbour", "side_by_side"})
    render.render_view(scene, render.plan_camera(scene, side["plan"]), side["plan"]["resolution"],
                       os.path.join(out, "stage1_side_by_side.png"), shadows=False, flat=True)


def build_preset_stage2(params, scene, segs, rng, seed, splay=False, hollow=False):
    """A preset's stone walls: crooked, in its own style, with its repairs.
    From stage 4 on, the window's sides are splayed; from stage 5 on, the
    niche and the hiding place are let into the walls."""
    sw = params["stone_walls"]
    plan = crooked.Plan(segs, params, seed)
    col = new_collection(scene, "walls_stone")
    groups, count = walls.build_stone_walls(segs, params, col, rng, splay=splay, plan=plan)
    if "seat_loose" in sw:
        print(f"[stage2] {stone_checks.seat_loose(col, **sw['seat_loose'])} loose stones made to fit; "
              f"{stone_checks.clear_beams(col, sw['lintel']['clear_gap'], sw['lintel'].get('dress_reach'))} points dressed off door beams")
    if "smear" in sw:
        village.build_smear(sw["smear"], segs, col, seed)
    if "party_walls" in params:
        print(f"[stage2] {village.flatten_party(params, col.objects)} points pressed flat against the neighbour's wall")
    cuts = hollows.cut(params, plan, col, seed) if hollow and "hollows" in params else {}
    if cuts and "seat_loose" in sw:                  # a niche can leave a chip of a stone hanging free
        print(f"[stage2] {stone_checks.seat_loose(col, sw['seat_loose']['step'], 4.0)} chips beside the niches made to fit")
    if "prop" in sw:
        crooked.build_post(params, col, seed)
    low = bpy.data.collections["walls_lowpoly"]
    if "bulge_out" in sw:
        crooked.bulged_low_poly(plan, segs, low, sw["bulge_out"]["low_poly_step"])

    def tris(objs):
        return sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    for g, objs in groups.items():
        print(f"[stage2] {g}: {tris(objs):,} triangles")
    print(f"[stage2] {count:,} stones; high-detail {tris(col.objects):,} triangles; low-poly {tris(low.objects):,}")
    if stone_checks.report(plan, col, params["checks"]["min_width"],
                           sw["mud_inset"] + 0.02):
        print("[stone] CHECKS FAILED")
    if "plaster" in sw:
        plaster.build(params, segs, col, seed)
    return cuts


def render_preset_stage2(params, scene, out):
    """The full view, then one picture for each camera in render.stage2.views."""
    cfg = params["render"]["stage2"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, {"site", "walls_stone"})
    f = cfg["full"]
    render.render_view(scene, render.iso_camera(scene, f), f["resolution"], os.path.join(out, "stage2_full.png"), shadows=True)
    sun = bpy.data.objects["preview_sun"]
    usual = sun.rotation_euler.copy()
    for name, c in cfg["views"].items():
        sun.rotation_euler = [math.radians(a) for a in c["sun_rotation_deg"]] if "sun_rotation_deg" in c else usual
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(out, f"stage2_{name}.png"), shadows=True)
    sun.rotation_euler = usual


def build_preset_stage3(params, scene, segs, seed):
    """A preset's roofs, roof steps and shed shade, checked as they are built."""
    stones = [o for o in bpy.data.collections["walls_stone"].objects]
    col, access = new_collection(scene, "roofs"), new_collection(scene, "stairs")
    objs = roofs.build_roofs(params, col, seed, access)
    if "party_walls" in params:
        village.flatten_party(params, objs.values(), flush=True)
    st = stairs.build_stairs(params, access, random.Random(f"{seed}:stairs"))
    for c in params.get("front_beams", []):
        objs[f"front_{c['id']}"] = village.build_front(c, col, seed)
    if "columns" in params:
        objs.update(columns.build(params, col, seed))
    shaded = new_collection(scene, "shade")
    cover, facts = (shade.build(params, segs, [o for o in stones if o.name in params["shade"]["rests_on"]], shaded, seed)
                    if "shade" in params else (None, {}))
    extra = build_village_stage3(params, stones, [*objs.values(), *st.values()], col, access, seed)

    def tris(objs):
        return sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    more = [*extra.values(), *([cover] if cover else [])]
    for name, o in (*objs.items(), *st.items(), *((o.name, o) for o in more)):
        print(f"[stage3] {name}: {tris([o]):,} triangles")
    print(f"[stage3] in all {tris([*objs.values(), *st.values(), *more]):,} triangles; {facts.get('reeds', 0)} reeds in the shade")
    R, cfg = roofs.plan_roofs(params)
    for spec in cfg["rooms"]:                    # plan again, only for where the beams lie
        R[spec["id"]].spec, R[spec["id"]].seed = spec, seed
        roofs._fan_beams(roofs._Mesh(), R[spec["id"]], cfg, roofs.heights(params))
    if roof_checks.report(params, segs, R, cfg, stones, list(objs.values()), list(st.values()), cover, facts, seed):
        print("[roof] CHECKS FAILED")
    return objs


def build_village_stage3(params, stones, built, roof_col, access, seed):
    """Ladders, a roof post and a fallen roof, for the houses that have them."""
    if "village" not in params["preset"]:
        return {}
    solid, facts, out = village.tree([*stones, *built]), {}, {}
    if params["ladders"]:
        lad, facts["ladders"] = village.build_ladders(params, solid, access, seed)
        out.update(lad)
    if "roof_post" in params:
        out["roof_post"], facts["post"] = village.build_post(params, solid, access, seed)
    if "fallen_roof" in params:
        out["fallen_roof"], _ = village.build_fallen(params, village.tree(stones), roof_col, seed)
    if village.report(params, solid, facts):
        print("[village] CHECKS FAILED")
    return out


def render_preset_stage3(params, scene, objs, out, seed):
    """From the south-east, then each camera in render.stage3.views. A view
    may cut a roof open ('cutaway'), add a lamp ('lamp') or show the
    neighbour's own stage 3 build ('neighbour')."""
    render_preset_views(params, scene, 3, {"site", "walls_stone", "roofs", "stairs", "shade"}, objs, out, seed)


def render_preset_views(params, scene, stage, house, objs, out, seed):
    """The aerial view, if the stage has one, then every camera in its views.
    From stage 6 on everything keeps its real materials. A view may hide
    objects ('hide': name beginnings) and lift the exposure."""
    cfg = params["render"][f"stage{stage}"]
    render.setup_eevee_preview(scene, params["render"]["preview"], keep_materials=stage >= 6)
    show_only(scene, house)
    if "aerial" in cfg:
        f = cfg["aerial"]
        render.render_view(scene, render.iso_camera(scene, f), f["resolution"], os.path.join(out, f"stage{stage}_aerial.png"), shadows=True)
    sun = bpy.data.objects["preview_sun"]
    usual = sun.rotation_euler.copy()
    for name, c in cfg["views"].items():
        extra, hidden = [], [o for o in scene.objects if o.name.startswith(tuple(c.get("hide", ()))) and not o.hide_render]
        if c.get("cutaway"):
            whole = objs[f"roof_{params['roofs']['cutaway']['roof']}"]
            extra.append(roofs.build_cutaway(params, bpy.data.collections["roofs"], seed))
            hidden.append(whole)
        if "lamp" in c:
            lamp = bpy.data.objects.new("view_lamp", bpy.data.lights.new("view_lamp", "AREA"))
            lamp.data.energy, lamp.data.size, lamp.location = c["lamp"]["power"], c["lamp"]["size"], c["lamp"]["at"]
            if not c["lamp"].get("down"):
                lamp.rotation_euler = (math.pi, 0, 0)        # shining up at the ceiling
            scene.collection.objects.link(lamp)
            extra.append(lamp)
        if c.get("neighbour"):
            extra += build_neighbour(params, scene, seed)
        pulled = [o for o in scene.objects if "pull" in o and c.get("pull")]
        for o in pulled:                                # the loose stone, drawn out a little
            o.location += Vector(o["pull"]) * c["pull"]
        if len(extra) > len([1 for k in ("lamp",) if k in c]):      # new meshes need the preview materials
            for o in [o for o in bpy.data.objects if o.name.startswith("preview_sun")]:
                bpy.data.objects.remove(o)
            render.setup_eevee_preview(scene, params["render"]["preview"], keep_materials=stage >= 6)
            sun = bpy.data.objects["preview_sun"]
        for o in hidden:
            o.hide_render = True
        show_only(scene, house | {"neighbour"})
        scene.view_settings.exposure = c.get("exposure", 0.0)
        sun.rotation_euler = [math.radians(a) for a in c["sun_rotation_deg"]] if "sun_rotation_deg" in c else usual
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(out, f"stage{stage}_{name}.png"), shadows=True)
        for o in extra:
            bpy.data.objects.remove(o)
        for o in pulled:
            o.location -= Vector(o["pull"]) * c["pull"]
        for o in hidden:
            o.hide_render = False
    scene.view_settings.exposure = 0.0
    sun.rotation_euler = usual


def build_preset_stage6(params, scene, seed):
    """A preset's materials, its mud-washed walls and its stains."""
    cfg = params["materials"]
    if "village" in params["preset"]:
        village_yard.stains(params)
    if "wash" in cfg:
        materials.write_wash([o for o in bpy.data.objects if o.name.startswith(("wall_stones_", "loose_stone_player"))],
                             params["roofs"]["rooms"], cfg["wash"], seed)
    build_stage6(params, scene, seed)


def bake_preset(params, seed, only):
    """Bake a preset's own materials: those asked for, else any not yet baked."""
    done = _maps_on_disk(params)
    names = only or [n for n in params["materials"]["recipes"] if n not in done]
    if names:
        reset_scene()
        materials.bake_all(params, TEX, seed, names)


def build_preset_stage4(params, scene, segs, seed):
    """A preset's thresholds, street door, door mats and shutter."""
    col = new_collection(scene, "openings")
    objs, counts = openings.build_openings(params, segs, col, random.Random(f"{seed}:openings"), seed)
    print(f"[stage4] {counts}; {sum(len(p.vertices) - 2 for o in objs.values() for p in o.data.polygons):,} triangles")
    if yard_checks.openings_report(params, segs, objs, list(bpy.data.collections["walls_stone"].objects)):
        print("[doors] CHECKS FAILED")
    return objs


def build_preset_stage5(params, scene, segs, seed, doors, cuts):
    """A preset's yard and shed, and what goes in its walls' hollows."""
    col = new_collection(scene, "yard")
    facts = (village_yard if "village" in params["preset"] else yard).build(params, segs, col, seed)
    rooms = new_collection(scene, "rooms")
    hollows.build_fittings(params, cuts, rooms, seed)
    print(f"[stage5] {len(col.objects)} objects in the yard, {len(rooms.objects)} in the rooms, {facts['cobbles']} cobbles, "
          f"{sum(len(p.vertices) - 2 for o in [*col.objects, *rooms.objects] for p in o.data.polygons):,} triangles")
    return facts, list(rooms.objects)


def check_preset_yard(params, segs, seed, doors, facts, fittings, household=()):
    """Measured once the house holds all it will at this stage."""
    if yard_checks.report(params, segs, facts, doors, fittings, seed, more=household):
        print("[yard] CHECKS FAILED")


def build_preset_stage7(params, scene, segs, seed, doors, facts):
    """A preset's floors and household things. Returns those in the yard and shed."""
    col = new_collection(scene, "home")
    h = home.build(params, segs, col, seed, new_collection(scene, "home_other"))
    if "village" in params["preset"]:
        print(f"[stage7] earth pressed down under the doorsteps: {village_yard.clear_steps(params['yard']['steps'])}")
    tri = lambda objs: sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[stage7] {len(h.models)} models; {len(h.things)} things; {len(col.objects)} objects, {tri(col.objects):,} triangles "
          f"({tri([bpy.data.objects['room_floors']]):,} in the floors)")
    for name in [] if "village" in params["preset"] else params["render"]["stage7"]["sheet"]["order"]:
        h.get(name)
        i = h.info[name]
        print(f"[model] {name}: {i['half'][0] * 2:.2f} x {i['half'][1] * 2:.2f} x {i['height']:.2f} m, {sum(len(f) - 2 for f in i['F']):,} triangles")
    if home.report(params, segs, h, doors, facts):
        print("[home] CHECKS FAILED")
    floored = {r["id"] for r in params["roofs"]["rooms"]}        # a shed with a roof and floor of its own is a room
    return h, [o for o in h.things.values() if o["room"] in ("yard", "shed") and o["room"] not in floored]


def render_preset_sheet(params, scene, h, out):
    """The models this stage adds, with their names and sizes."""
    sheet = new_collection(scene, "sheet")
    centre, size = objects.object_sheet(params, scene, h, sheet)
    materials.apply_scene(scene, params, 0, only=sheet.all_objects)
    for o in sheet.objects:
        if o.type == "MESH" and "model" in o:
            materials.prepare(o, params["materials"])
    show_only(scene, {"sheet"})
    s = params["render"]["stage7"]["sheet"]
    scene.view_settings.exposure = s.get("exposure", 0.0)
    render.ortho_view(scene, "cam_sheet", centre, size, s["camera_tilt_deg"], s["resolution"], os.path.join(out, "stage7_objects.png"))
    scene.view_settings.exposure = 0.0
    for o in list(sheet.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(sheet)


def build_neighbour(params, scene, seed):
    """The neighbouring house as its own stage 3 build, for one picture only,
    moved into this house's frame. Returns its objects."""
    ps = params["preset"]
    other = layout.load_params(ROOT, ps["neighbour"])
    osegs = layout.build_layout(other)
    col = new_collection(scene, "neighbour")
    walls.build_stone_walls(osegs, other, col, random.Random(seed))
    roofs.build_roofs(other, col, seed, col)
    stairs.build_stairs(other, col, random.Random(f"{seed}:stairs"))
    for o in col.objects:
        o.location.x -= ps["origin"][0]
        o.location.y -= ps["origin"][1]
    return list(col.objects)


# ----------------------------------------------------------------- stage 2

def build_stage2(params, scene, segs, rng, splay=False):
    """High-detail stone walls (stones, pebbles, mud core) beside the low-poly
    boxes. From Stage 4 on, the windows' sides are splayed."""
    col = new_collection(scene, "walls_stone")
    groups, count = walls.build_stone_walls(segs, params, col, rng, splay=splay)
    faces = sum(len(o.data.polygons) for pair in groups.values() for o in pair)
    low = sum(len(o.data.polygons) for o in bpy.data.collections["walls_lowpoly"].objects)
    verts = sum(len(o.data.vertices) for pair in groups.values() for o in pair)
    print(f"[stage2] {count} stones; high-detail {faces} faces / {verts} verts; "
          f"low-poly {low} faces")


def render_stage2(params, scene):
    """Close-up of a wall corner, the full view, and the low-poly set."""
    cfg = params["render"]["stage2"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, {"site", "walls_stone"})
    c = cfg["corner"]
    render.render_view(scene, render.look_camera(scene, "cam_corner", c), c["resolution"],
                       os.path.join(OUT, "stage2_corner.png"), shadows=True)
    f = cfg["full"]
    render.render_view(scene, render.iso_camera(scene, f), f["resolution"],
                       os.path.join(OUT, "stage2_full.png"), shadows=True)
    show_only(scene, {"site", "walls_lowpoly"})
    render.render_view(scene, scene.camera, f["resolution"],
                       os.path.join(OUT, "stage2_lowpoly.png"), shadows=True)


# ----------------------------------------------------------------- stage 3

def build_stage3(params, scene, seed):
    """Flat layered roofs, parapets, spouts, roller, and the hidden
    dug-through variant of the central room's roof."""
    col = new_collection(scene, "roofs")
    access = new_collection(scene, "stairs")     # ways up: stairs, hatch and ladder
    objs = roofs.build_roofs(params, col, seed, access)
    faces = sum(len(o.data.polygons) for o in objs.values())
    print(f"[stage3] {len(objs)} roof objects ({len(objs) - 1} roofs + dug variant), {faces} faces")
    st = stairs.build_stairs(params, access, random.Random(f"{seed}:stairs"))
    print(f"[stage3] {len(params['stairs'])} stair(s) to the roofs, "
          f"{sum(len(o.data.polygons) for o in st.values())} faces")
    return objs


def render_stage3(params, scene, objs, seed):
    """Aerial view, a cutaway through the central roof, and the dug-through roof."""
    cfg = params["render"]["stage3"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, {"site", "walls_stone", "roofs", "stairs"})
    a = cfg["aerial"]
    render.render_view(scene, render.iso_camera(scene, a), a["resolution"],
                       os.path.join(OUT, "stage3_aerial.png"), shadows=True)

    # Cutaway: the central roof swapped for a copy cut on the section plane.
    rid = params["roofs"]["cutaway"]["roof"]
    main_roof = objs[f"roof_{rid}"]
    cut = roofs.build_cutaway(params, bpy.data.collections["roofs"], seed)
    render.setup_eevee_preview(scene, params["render"]["preview"])
    main_roof.hide_render = True
    c = cfg["cutaway"]
    render.render_view(scene, render.look_camera(scene, "cam_cutaway", c), c["resolution"],
                       os.path.join(OUT, "stage3_cutaway.png"), shadows=True)
    bpy.data.objects.remove(cut)

    # The dug-through variant in place of the central roof.
    dug = objs[f"roof_{params['roofs']['dug']['roof']}_dug"]
    main_roof.hide_render, dug.hide_render = True, False
    d = cfg["dug"]
    render.render_view(scene, render.look_camera(scene, "cam_dug", d), d["resolution"],
                       os.path.join(OUT, "stage3_dug.png"), shadows=True)
    main_roof.hide_render, dug.hide_render = False, True


# ----------------------------------------------------------------- stage 4

def build_stage4(params, scene, segs, seed):
    """Thresholds, plank doors with bar locks, curtains and mats, shutters
    (the splayed window sides are cut in build_stage2)."""
    col = new_collection(scene, "openings")
    objs, counts = openings.build_openings(params, segs, col, random.Random(f"{seed}:openings"), seed)
    faces = sum(len(o.data.polygons) for o in objs.values())
    print(f"[stage4] {counts}; {faces} faces")
    return objs


def render_stage4(params, scene):
    """Street entrance from outside, the courtyard toward the east court, and two
    extra checks: the entrance's bar from inside, a splayed window."""
    cfg = params["render"]["stage4"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, STAGE4_SHOW)
    for name in ("street", "courtyard", "entrance_inside"):
        c = cfg[name]
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(OUT, f"stage4_{name}.png"), shadows=True)
    c = cfg["window_inside"]
    roof = bpy.data.objects[c["hide"]]
    roof.hide_render = True
    render.render_view(scene, render.look_camera(scene, "cam_window", c), c["resolution"],
                       os.path.join(OUT, "stage4_window_inside.png"), shadows=True)
    roof.hide_render = False


STAGE4_SHOW = {"site", "walls_stone", "roofs", "stairs", "openings"}


# ----------------------------------------------------------------- stage 5

def build_stage5(params, scene, segs, seed):
    """Courtyard paving and contents (the roof stair came with Stage 3)."""
    col = new_collection(scene, "courtyard")
    counts = courtyard.build_courtyards(params, segs, col, seed)
    faces = sum(len(o.data.polygons) for o in col.objects)
    print(f"[stage5] {counts}; {len(col.objects)} objects, {faces} faces")


def render_stage5(params, scene):
    """Eye-level courtyard views (camera 1.65 m up)."""
    cfg = params["render"]["stage5"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, STAGE5_SHOW)
    for name, c in cfg.items():
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(OUT, f"stage5_{name}.png"), shadows=True)


STAGE5_SHOW = STAGE4_SHOW | {"courtyard"}


# ----------------------------------------------------------------- stage 6

def _maps_on_disk(params):
    """{recipe: {map: path}} for maps already baked into textures/."""
    out = {}
    for name in params["materials"]["recipes"]:
        m = {lab: os.path.join(TEX, f"{name}_{lab}.png") for lab, _, _ in materials._MAPS}
        if all(os.path.exists(p) for p in m.values()):
            out[name] = m
    return out


def bake_stage6(params, seed, swatch, only=None):
    """Bake every material to tileable maps in an otherwise empty scene,
    then (unless --no-render) render the swatch sheet there."""
    scene = reset_scene()
    maps = _maps_on_disk(params) if only else {}
    maps.update(materials.bake_all(params, TEX, seed, only))
    if swatch:
        render_swatches(params, scene, maps, seed)


def render_swatches(params, scene, maps, seed):
    cfg = params["materials"]
    render.setup_eevee_preview(scene, params["render"]["preview"], keep_materials=True)
    entries = []
    for name in cfg["recipes"]:
        tile = (materials.baked_material(name, maps[name]) if name in maps else
                materials.build_material(bpy.data.materials.new(f"tile_{name}"), name, cfg, "tile", seed))
        sphere = materials.build_material(bpy.data.materials.new(f"plain_{name}"), name, cfg, "plain", seed)
        entries.append((name.replace("_", " "), tile, sphere))
    render.swatch_sheet(scene, params["render"]["stage6"]["swatch"], entries,
                        os.path.join(OUT, "stage6_swatches.png"))


def build_stage6(params, scene, seed):
    missing = materials.apply_scene(scene, params, seed)
    print(f"[stage6] {len(params['materials']['recipes'])} materials; unassigned: {missing}")


def render_stage6(params, scene):
    """The stage 5 eye-level views again, now with materials."""
    render.setup_eevee_preview(scene, params["render"]["preview"], keep_materials=True)
    show_only(scene, STAGE5_SHOW)
    for name, c in params["render"]["stage5"].items():
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(OUT, f"stage6_{name}.png"), shadows=True)


# ----------------------------------------------------------------- stage 7

STAGE7_SHOW = STAGE5_SHOW | {"objects"}


def build_stage7(params, scene, segs, seed):
    """Room floors and the household objects, each one an instance."""
    col = new_collection(scene, "objects")
    lib, counts, missed = objects.build_objects(params, segs, col, seed, scene)
    n = sum(1 for o in bpy.data.objects if "model" in o.keys())
    print(f"[stage7] {len(lib.meshes)} models, {n} instances; per room {counts}; missed {len(missed)}")


STAGE7_VIEWS = ("interior", "floor_central", "floor_earth", "w2_store")


def render_stage7(params, scene):
    """Rooms from inside (North room middle, the two kinds of floor, the storeroom), and
    the object sheet."""
    cfg = params["render"]["stage7"]
    render.setup_eevee_preview(scene, params["render"]["preview"], keep_materials=True)
    show_only(scene, STAGE7_SHOW)
    base = scene.view_settings.exposure
    for name in STAGE7_VIEWS:
        c = cfg[name]
        hidden = [bpy.data.objects[n] for n in c.get("hide", [])]
        for o in hidden:
            o.hide_render = True
        scene.view_settings.exposure = c.get("exposure", base)
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(OUT, f"stage7_{name}.png"), shadows=True)
        for o in hidden:
            o.hide_render = False
    scene.view_settings.exposure = base
    # Mats and baskets close up, on a patch of earth of their own.
    c = cfg["weaves"]
    col = new_collection(scene, "weaves")
    lib = objects.library(params, 0, scene)
    ox, oy = c["origin"]
    for it in c["items"]:
        lib.place(it["model"], objects._rotz(math.radians(it["yaw"])), [ox + it["at"][0], oy + it["at"][1], it.get("z", 0.0)],
                  col, f"weave_{it['model']}", model_frame=False)
    bpy.ops.mesh.primitive_plane_add(size=c["ground"], location=(ox, oy, -0.002))
    g = bpy.context.active_object
    for k in list(g.users_collection):
        k.objects.unlink(g)
    col.objects.link(g)
    g.data.materials.append(bpy.data.materials["mat_earth"])
    show_only(scene, {"weaves"})
    scene.view_settings.exposure = c.get("exposure", base)
    view = dict(c, location=[ox + c["location"][0], oy + c["location"][1], c["location"][2]],
                target=[ox + c["target"][0], oy + c["target"][1], c["target"][2]])
    render.render_view(scene, render.look_camera(scene, "cam_weaves", view), c["resolution"],
                       os.path.join(OUT, "stage7_weaves.png"), shadows=True)
    scene.view_settings.exposure = base
    bpy.data.collections.remove(col)
    # The sheet: its own collection, far from the house, rendered alone.
    sheet = new_collection(scene, "sheet")
    lib = objects.library(params, 0, scene)
    centre, size = objects.object_sheet(params, scene, lib, sheet)
    materials.apply_scene(scene, params, 0, only=sheet.all_objects)
    show_only(scene, {"sheet"})
    s = cfg["sheet"]
    render.ortho_view(scene, "cam_sheet", centre, size, s["camera_tilt_deg"], s["resolution"],
                      os.path.join(OUT, "stage7_objects.png"))
    bpy.data.collections.remove(sheet)


# ----------------------------------------------------------------- stage 8

STAGE8_SHOW = STAGE7_SHOW | {"setting"}


def build_stage8(params, scene, seed):
    """Lanes, shore, jetty, boat, awning, lake and hills. The flat stage 1
    ground plane is replaced by the terrain."""
    bpy.data.objects.remove(bpy.data.objects["ground"])
    col = new_collection(scene, "setting")
    counts = setting.build_setting(params, col, seed, scene)
    print(f"[stage8] {counts}; {len(col.objects)} objects")


STAGE8_VIEWS = ("hero", "lake", "aerial", "roof_edge", "hatch", "hatch_inside", "east_court")


def render_stage8(params, scene, views=STAGE8_VIEWS):
    """Hero shot from the north-east lane, the lake side, and from the air,
    then the roof's mud edge and the hatch from above and below, in Cycles
    under the physical sky. A view may set its own exposure (indoors)."""
    cfg = params["render"]["stage8"]
    setting.setup_sky(scene, params["setting"]["sky"], cfg)
    show_only(scene, STAGE8_SHOW)
    for name in views:
        c = cfg[name]
        scene.view_settings.exposure = c.get("exposure", cfg["exposure"])
        cam = render.look_camera(scene, f"cam_{name}", c)
        cam.data.clip_end = cfg["clip_end"]
        render.render_view(scene, cam, c["resolution"], os.path.join(OUT, f"stage8_{name}.png"), shadows=True)


# ----------------------------------------------------------------- stage 9

def build_neighbourhood(params, scene, seed):
    """For stage 8 of a preset house: Peter's house over the lane, his real
    walls, roofs, doors and yard, and the lanes, shore and lake with this
    house's own settings (preset 'setting'). Built first, in his own frame
    (the world's), then kept out of the scene until the house stands."""
    other = layout.load_params(ROOT, params["preset"]["neighbour"])
    other["setting"] = params["setting"]
    osegs = build_stage1(other, scene)
    build_stage2(other, scene, osegs, random.Random(seed), splay=True)
    build_stage3(other, scene, seed)
    build_stage4(other, scene, osegs, seed)
    build_stage5(other, scene, osegs, seed)
    build_stage8(other, scene, seed)
    build_stage6(other, scene, seed)
    near, around = bpy.data.collections.new("neighbour"), bpy.data.collections["setting"]
    for col in list(scene.collection.children):
        if col is around:
            scene.collection.children.unlink(col)
            continue
        for o in list(col.all_objects):
            if col.name in STAGE8_SHOW - {"site"}:
                o.name = o.data.name = f"peters_{o.name}"
                near.objects.link(o)
            else:
                bpy.data.objects.remove(o)
        for c in [*col.children_recursive, col]:
            bpy.data.collections.remove(c)
    for o in list(scene.collection.objects):
        bpy.data.objects.remove(o)
    return [near, around]


def build_preset_stage8(params, scene, seed, around):
    """The house in its place among its neighbours, with its night lights."""
    for o in [o for o in bpy.data.collections["site"].objects if o.name.startswith(("ground", "lane_"))]:
        bpy.data.objects.remove(o)
    for col in around:
        scene.collection.children.link(col)
    bpy.context.view_layer.update()
    setting.build_night(params["setting"]["night_lights"], new_collection(scene, "night"), seed)
    print(f"[stage8] {len(around[0].objects)} objects of the neighbour's, {len(around[1].objects)} round about, "
          f"{len(bpy.data.collections['night'].objects)} for the night")


def render_timed_views(params, scene, cfg, out, only=None):
    """Pictures in Cycles, each at its own time of day; one with 'strip' is
    several views set side by side. Positions are in the house's own frame."""
    import tempfile
    dx, dy = params.get("preset", {}).get("origin", (0.0, 0.0))
    preset = "preset" in params
    show = PRESET_SHOW | {"setting", "neighbour"} if preset else STAGE8_SHOW
    for name, pic in cfg["views"].items():
        if only and name not in only:
            continue
        shots, W, H = [], *pic["resolution"]
        for i, c in enumerate(pic.get("strip", [pic])):
            night = setting.set_time(scene, params, c.get("time", pic.get("time", "midday")), cfg)
            show_only(scene, show | ({"night", "home_other"} if night else set()))
            scene.view_settings.exposure += c.get("exposure", 0.0)
            turned = [(bpy.data.objects[k], bpy.data.objects[k].rotation_euler.z) for k in c.get("turn", {})]
            for o, _ in turned:                            # a shutter swung to an angle for the picture
                o.rotation_euler.z = math.radians(c["turn"][o.name])
            cam = render.look_camera(scene, f"cam_{name}_{i}", dict(c, location=[c["location"][0] + dx, c["location"][1] + dy, c["location"][2]],
                                                                   target=[c["target"][0] + dx, c["target"][1] + dy, c["target"][2]]))
            cam.data.clip_end, cam.data.clip_start = cfg["clip_end"], 0.02
            fill = None
            if "fill" in c:                                # a soft lamp for this picture only
                fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
                fill.data.energy, fill.data.size, fill.data.color = c["fill"]["power"], c["fill"]["size"], c["fill"]["color"]
                fill.location = (c["fill"]["at"][0] + dx, c["fill"]["at"][1] + dy, c["fill"]["at"][2])
                fill.rotation_euler = (Vector((c["target"][0] + dx, c["target"][1] + dy, c["target"][2])) - fill.location).to_track_quat("-Z", "Y").to_euler()
                scene.collection.objects.link(fill)
            path = os.path.join(tempfile.gettempdir() if "strip" in pic else out, f"{pic.get('file', 'stage8_' + name)}{f'_{i}' if 'strip' in pic else ''}.png")
            render.render_view(scene, cam, [W, H], path, shadows=True)
            for o, z in turned:
                o.rotation_euler.z = z
            if fill:
                bpy.data.objects.remove(fill)
            if "strip" in pic:
                img = bpy.data.images.load(path)
                img.colorspace_settings.name = "Non-Color"
                px = np.empty(W * H * 4, np.float32)
                img.pixels.foreach_get(px)
                shots.append(px.reshape(H, W, 4))
                bpy.data.images.remove(img)
                os.remove(path)
        if shots:
            n, gap = pic.get("columns", len(shots)), 12
            rows = -(-len(shots) // n)
            sheet = np.ones((rows * H + (rows - 1) * gap, n * W + (n - 1) * gap, 4), np.float32)
            for i, px in enumerate(shots):
                y, x = (rows - 1 - i // n) * (H + gap), (i % n) * (W + gap)
                sheet[y:y + H, x:x + W] = px
            img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
            img.colorspace_settings.name = "Non-Color"
            img.pixels.foreach_set(sheet.ravel())
            img.filepath_raw, img.file_format = os.path.join(out, f"{pic['file']}.png"), "PNG"
            img.save()
            bpy.data.images.remove(img)


# ----------------------------------------------------------------- stage 9

def build_stage9(params, scene, segs, seed):
    """Export every part to export/ as FBX (cm, pivot at base, UCX_ collision),
    with baked low-poly walls, a manifest and the README."""
    lib = objects.library(params, seed, scene)
    parts, sizes, placements, checks = export.export_all(params, scene, segs, lib, ROOT, TEX, seed)
    for p in parts.list:
        print(f"[stage9] {p['name']:32s} {p['faces']:9,d} polys {p['tris']:9,d} tris  "
              f"{len(p['ucx']):3d} UCX  {p['physics']}")
    print(f"[stage9] {len(parts.list)} files, {sum(p['tris'] for p in parts.list):,} tris, "
          f"{len(placements)} placements")
    for got, want, ucx, phys in checks:
        print(f"[stage9] re-import: size {np.round(got, 3).tolist()} m (built {np.round(want, 3).tolist()}), "
              f"{len(ucx)} UCX e.g. {ucx[:2]}, physics={phys}")
    return parts, placements


def build_preset_stage9(params, scene, segs, seed):
    """Export a preset's house to its own folder, walk a player through its
    collision, and bring some files back in to compare them."""
    h, man, checks_ = export_preset.export_all(params, scene, segs, ROOT, TEX, seed)
    for p in h.parts.list:
        print(f"[stage9] {p['name']:40s} {p['tris']:9,d} tris  {len(p['ucx']):3d} UCX  {p['physics']:8s} {p['paint']}")
    print(f"[stage9] {len(h.parts.list)} files, {sum(p['tris'] for p in h.parts.list):,} tris, {len(h.placements)} placements, "
          f"{sum(h.shared.values())} with Peter's meshes: {h.shared}")
    for name, (size, n, bad) in checks_.items():
        print(f"[stage9] re-import {name}: {np.round(size, 3).tolist()} m, {n} UCX; differs in: {bad or 'nothing'}{'   <-- FAILS' if bad else ''}")
    export_checks.report(h, params)
    return h


def render_preset_stage9(params, scene, h, out):
    """The exported set as Unreal should show it: baked maps, vertex colours,
    each thing at its placement; and its collision shapes."""
    placed = bpy.data.collections.new("export_placed")
    bpy.data.collections["export"].children.link(placed)
    for pl in h.placements:
        if "state_of" not in pl:
            src = bpy.data.objects[pl["mesh"] if not pl["shared_with_peter"] else f"asset_{pl['mesh'][3:]}"]
            o = bpy.data.objects.new(f"placed_{pl['name']}", src.data)
            o.matrix_world = Matrix(pl["matrix_world_m"]) @ (src.matrix_world if pl["shared_with_peter"] else Matrix())
            placed.objects.link(o)
    ctx = bpy.data.collections.new("context")
    scene.collection.children.link(ctx)
    for name in ("water", "lake_bed", "far_land", "hills"):
        ctx.objects.link(bpy.data.objects[name])
    cfg = params["render"]["stage9"]
    setting.set_time(scene, params, "midday", dict(params["render"]["stage8"], samples=cfg["samples"]))
    show_only(scene, {"export", "context", "neighbour"})
    cam = render.look_camera(scene, "cam_lowpoly", cfg["lowpoly"])
    cam.data.clip_end = params["render"]["stage8"]["clip_end"]
    render.render_view(scene, cam, cfg["lowpoly"]["resolution"], os.path.join(out, "stage9_lowpoly.png"), shadows=True)
    scene.view_settings.exposure = 0.0
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    palette = [(0.85, 0.35, 0.25, 1), (0.25, 0.6, 0.85, 1), (0.95, 0.75, 0.2, 1), (0.4, 0.75, 0.35, 1), (0.7, 0.45, 0.85, 1)]
    for i, o in enumerate(sorted(bpy.data.collections["export_ucx"].objects, key=lambda o: o.name)):
        o.color = palette[i % len(palette)]
    show_only(scene, {"export_ucx"})
    render.render_view(scene, cam, cfg["lowpoly"]["resolution"], os.path.join(out, "stage9_collision.png"), shadows=True)


def render_stage9(params, scene, parts, placements):
    """The low-poly export set as it will look in Unreal (baked maps, no
    high-detail stones), and its collision shapes."""
    cfg = params["render"]["stage9"]
    sky_cfg = dict(params["render"]["stage8"], samples=cfg["samples"], exposure=cfg["exposure"])
    setting.setup_sky(scene, params["setting"]["sky"], sky_cfg)
    placed = bpy.data.collections.new("export_placed")
    bpy.data.collections["export"].children.link(placed)
    for pl in placements:
        o = bpy.data.objects.new(f"placed_{pl['name']}", bpy.data.objects[pl["mesh"]].data)
        o.matrix_world = Matrix(pl["matrix_world_m"])
        placed.objects.link(o)
    # The lake, lake bed, far land and hills are not exported (Unreal has its
    # own water and sky) but are shown here for context.
    ctx = bpy.data.collections.new("context")
    scene.collection.children.link(ctx)
    for name in ("water", "lake_bed", "far_land", "hills"):
        ctx.objects.link(bpy.data.objects[name])
    show_only(scene, {"export", "context"})
    cam = render.look_camera(scene, "cam_lowpoly", cfg["lowpoly"])
    cam.data.clip_end = params["render"]["stage8"]["clip_end"]
    render.render_view(scene, cam, cfg["lowpoly"]["resolution"], os.path.join(OUT, "stage9_lowpoly.png"), shadows=True)
    # Collision: the UCX shapes in flat colours over the low-poly walls, Workbench.
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    palette = [(0.85, 0.35, 0.25, 1), (0.25, 0.6, 0.85, 1), (0.95, 0.75, 0.2, 1), (0.4, 0.75, 0.35, 1), (0.7, 0.45, 0.85, 1)]
    for i, o in enumerate(sorted(bpy.data.collections["export_ucx"].objects, key=lambda o: o.name)):
        o.color = palette[i % len(palette)]
    show_only(scene, {"export_ucx"})
    render.render_view(scene, cam, cfg["lowpoly"]["resolution"], os.path.join(OUT, "stage9_collision.png"), shadows=True)


# ----------------------------------------------------------------- walkthrough

WALK_FRAMES = os.path.join(OUT, "walkthrough", "frames")


def walk_clearance(scene, cam, wc):
    """Step along the camera path and report every frame where the eye comes
    closer to geometry than walkthrough.clearance (8 rays round the eye, one
    up and one down to head height)."""
    dg = bpy.context.evaluated_depsgraph_get()
    lim = wc["clearance"]
    dirs = [Vector((math.cos(a), math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    bad = []
    for f in range(scene.frame_start, scene.frame_end + 1, 4):
        scene.frame_set(f)
        p = cam.matrix_world.translation.copy()
        near = None
        for d in dirs + [Vector((0, 0, 1))]:
            hit, loc, n, i, ob, _ = scene.ray_cast(dg, p, d, distance=lim)
            if hit and (near is None or (loc - p).length < near[0]):
                near = ((loc - p).length, ob.name)
        if near:
            bad.append((f, tuple(round(v, 2) for v in p), near))
    for f, p, (d, n) in bad:
        print(f"[clear] frame {f} at {p}: {n} {d:.2f} m")
    print(f"[clear] {len(bad)} close frames (limit {lim} m)")


def run_walkthrough(params, scene, frames, check_path=False):
    wc = params["walkthrough"]
    walk.setup_render(scene, params, wc)
    show_only(scene, STAGE8_SHOW)
    cam, keys = walk.build_camera(scene, wc)
    starts = {}
    for k in keys:
        starts.setdefault(k[6], int(k[0]))
    print("[walk] shot starts: " + ", ".join(f"{i + 1}@{f}" for i, f in sorted(starts.items())))
    if check_path:
        walk_clearance(scene, cam, wc)
        return
    lamps = walk.light_lamps(scene, wc)
    probes = walk.add_probes(scene, params, wc)
    print(f"[walk] light probes baked in {probes} rooms")
    print(f"[walk] {len(wc['shots'])} shots, {len(keys)} keys, frames 1-{scene.frame_end} "
          f"({scene.frame_end / wc['fps']:.0f} s), {lamps} lamps lit")
    if frames and "-" not in frames:          # a list of test frames
        for f in frames.split(","):
            walk.render_frames(scene, os.path.join(OUT, "walkthrough", "test"), (int(f), int(f)))
        return
    rng = tuple(int(x) for x in frames.split("-")) if frames else None
    n = walk.render_frames(scene, WALK_FRAMES, rng)
    print(f"[walk] rendered {n} frames")


PRESET_SHOW = {"site", "walls_stone", "roofs", "stairs", "shade", "openings", "yard", "rooms", "home"}


def build_preset(args, params):
    """Build a house from presets/. Its files get their own names, and it stops
    at the last stage its layout is ready for."""
    ps = params["preset"]
    if args.stage > ps["max_stage"] or args.walkthrough or args.encode:
        raise SystemExit(f"{args.preset} is only ready for stages 1..{ps['max_stage']} so far "
                         "(later stages and the walkthrough still use Peter's contents)")
    if args.stage >= 6 and not args.no_bake and "village" not in ps:
        bake_preset(params, args.seed, args.bake.split(",") if args.bake else None)
    scene = reset_scene()
    around = build_neighbourhood(params, scene, args.seed) if args.stage >= 8 else []
    segs = build_stage1(params, scene)
    build_preset_stage1(params, scene, segs)
    out = os.path.join(OUT, ps["renders"])
    if args.stage >= 2:
        cuts = build_preset_stage2(params, scene, segs, random.Random(args.seed), args.seed, splay=args.stage >= 4, hollow=args.stage >= 5)
    if args.stage >= 3:
        roof_objs = build_preset_stage3(params, scene, segs, args.seed)
    if args.stage >= 4:
        doors = build_preset_stage4(params, scene, segs, args.seed)
    if args.stage >= 5:
        facts, fittings = build_preset_stage5(params, scene, segs, args.seed, doors, cuts)
    things = []
    if args.stage >= 7:
        h, things = build_preset_stage7(params, scene, segs, args.seed, doors, facts)
        fittings = [*fittings, *(o for o in h.things.values() if o not in things)]
    if args.stage >= 5:
        check_preset_yard(params, segs, args.seed, doors, facts, fittings, things)
    if args.stage >= 6:
        build_preset_stage6(params, scene, args.seed)
    if args.stage == 1 and "neighbour" not in ps:
        print(f"[render] the pictures of this type are made together: --sheet {ps['renders']}")
    elif args.stage == 1 and not args.no_render:
        render_preset_stage1(params, scene, segs, out)      # ends with the house in its place
    else:
        if "neighbour" not in ps:
            print(f"[render] the pictures of this type are made together: --sheet {ps['renders']} --stage {args.stage}")
        elif not args.no_render and args.stage == 2:
            render_preset_stage2(params, scene, out)
        elif not args.no_render and args.stage == 3:
            render_preset_stage3(params, scene, roof_objs, out, args.seed)
        elif not args.no_render and 4 <= args.stage <= 7:
            render_preset_views(params, scene, args.stage, PRESET_SHOW, roof_objs, out, args.seed)
            if args.stage == 7:
                render_preset_sheet(params, scene, h, out)
        place_in_world(scene, params)
        if args.stage >= 6:          # the stains stay with the house
            params["materials"]["grime"]["origin"] = params["preset"]["origin"]
            for name in params["materials"]["recipes"]:
                materials.build_material(bpy.data.materials[f"mat_{name}"], name, params["materials"], "scene", args.seed)
    if args.stage >= 8:
        build_preset_stage8(params, scene, args.seed, around)
        if not args.no_render and args.stage == 8:
            render_timed_views(params, scene, params["render"]["stage8"], out, args.views)
        setting.set_time(scene, params, "midday", params["render"]["stage8"])
    if args.stage >= 9:
        done = build_preset_stage9(params, scene, segs, args.seed)
        if not args.no_render:
            render_preset_stage9(params, scene, done, out)
    show_only(scene, {"export"} if args.stage >= 9 else PRESET_SHOW | {"setting", "neighbour"} if args.stage >= 8 else PRESET_SHOW if args.stage >= 2 else {"site", "walls_lowpoly", "marks", "marks_iso"})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, f"{ps['blend']}_stage{args.stage}.blend"))


def main():
    args = parse_args()
    if not 1 <= args.stage <= MAX_STAGE:
        raise SystemExit(f"stage {args.stage} not implemented yet (have 1..{MAX_STAGE})")
    rng = random.Random(args.seed)   # every random choice in the build comes from here

    if args.sheet:                   # all versions of one house type, together
        if args.stage >= 2:
            if args.sheet_house is not None:
                return sheet.tile_house(ROOT, OUT, args.sheet, args.stage, args.views, args.sheet_house, args.sheet_folder)
            return sheet.build_tiles(ROOT, OUT, args.sheet, args.stage, args.views, show_only)
        return sheet.build(ROOT, OUT, args.sheet, reset_scene(), show_only)
    if args.village_export:
        from house import export_village
        if args.bake == "textures":
            reset_scene()
            return export_village.textures(ROOT, args.village_export, TEX, args.seed)
        if args.preset != layout.DEFAULT_PRESET:
            return export_village.house(ROOT, args.village_export, args.preset, TEX, args.seed, args.no_bake)
        return export_village.finish(ROOT, args.village_export)
    if args.look_round:
        return look_round.run(ROOT, OUT, args.preset, args.stage, args.views, show_only)
    params = layout.load_params(ROOT, args.preset)
    if "preset" in params:           # any house but Peter's
        args.seed += params["preset"].get("seed", 0)      # no two village houses are laid alike
        return build_preset(args, params)
    if args.encode:
        wc = params["walkthrough"]
        reset_scene()
        n = walk.encode(WALK_FRAMES, os.path.join(OUT, "walkthrough", "peters_house_walkthrough.mp4"),
                        wc["fps"], wc["resolution"])
        print(f"[walk] encoded {n} frames")
        return
    if args.walkthrough:
        walk.apply_overrides(params)
        args.stage, args.no_bake, args.no_render = 8, True, True
    if args.stage >= 6 and not args.no_bake:
        bake_stage6(params, args.seed, swatch=not args.no_render, only=args.bake.split(",") if args.bake else None)
    scene = reset_scene()
    segs = build_stage1(params, scene)
    if args.stage >= 2:
        build_stage2(params, scene, segs, rng, splay=args.stage >= 4)
    if args.stage >= 3:
        roof_objs = build_stage3(params, scene, args.seed)
    if args.stage >= 4:
        build_stage4(params, scene, segs, args.seed)
    if args.stage >= 5:
        build_stage5(params, scene, segs, args.seed)
    if args.stage >= 7:
        build_stage7(params, scene, segs, args.seed)
    if args.stage >= 8:
        build_stage8(params, scene, args.seed)
    if args.stage >= 6:
        build_stage6(params, scene, args.seed)
    if args.stage >= 9:
        parts9, placements9 = build_stage9(params, scene, segs, args.seed)

    if not args.no_render:
        if args.stage == 1:
            render_stage1(params, scene, segs)
        elif args.stage == 2:
            render_stage2(params, scene)
        elif args.stage == 3:
            render_stage3(params, scene, roof_objs, args.seed)
        elif args.stage == 4:
            render_stage4(params, scene)
        elif args.stage == 5:
            render_stage5(params, scene)
        elif args.stage == 6:
            render_stage6(params, scene)
        elif args.stage == 7:
            render_stage7(params, scene)
        elif args.stage == 8:
            if not args.views:
                render_stage8(params, scene)
            render_timed_views(params, scene, params["render"]["shutters"], OUT, args.views)
        else:
            render_stage9(params, scene, parts9, placements9)
    if args.walkthrough:
        run_walkthrough(params, scene, args.frames, args.check_path)
        return
    # The saved file shows the newest geometry: high-detail walls once they exist.
    show_only(scene, {"export"} if args.stage >= 9 else STAGE8_SHOW if args.stage >= 8 else STAGE7_SHOW if args.stage >= 7 else STAGE5_SHOW if args.stage >= 5 else STAGE4_SHOW if args.stage >= 4 else
              {"site", "walls_stone", "roofs", "stairs"} if args.stage >= 3 else
              {"site", "walls_stone"} if args.stage >= 2 else {"site", "walls_lowpoly"})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, f"house_stage{args.stage}.blend"))


if __name__ == "__main__":
    main()
