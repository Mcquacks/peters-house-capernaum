"""Entry point: builds Peter's house (Capernaum, c. AD 30) from nothing.

Run headless:
    blender --background --python build_house.py -- --stage 1 [--seed 1] [--no-render]

Every run resets Blender to an empty scene, reads params.json, builds the
stages up to --stage, renders that stage's check images into renders/ and
saves the scene as house_stageN.blend.
"""

import argparse
import os
import random
import sys

import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from house import courtyard, layout, openings, render, roofs, stairs, walls  # noqa: E402

MAX_STAGE = 5   # stages implemented so far
OUT = os.path.join(ROOT, "renders")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", type=int, default=1)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--no-render", action="store_true")
    return p.parse_args(argv)


def new_collection(scene, name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


def reset_scene():
    """Start from a truly empty file so every run is identical."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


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
    dug-through variant of room 1's roof."""
    col = new_collection(scene, "roofs")
    objs = roofs.build_roofs(params, col, seed)
    faces = sum(len(o.data.polygons) for o in objs.values())
    print(f"[stage3] {len(objs)} roof objects ({len(objs) - 1} roofs + dug variant), {faces} faces")
    st = stairs.build_stairs(params, new_collection(scene, "stairs"), random.Random(f"{seed}:stairs"))
    print(f"[stage3] {len(params['stairs'])} stair(s) to the roofs, "
          f"{sum(len(o.data.polygons) for o in st.values())} faces")
    return objs


def render_stage3(params, scene, objs, seed):
    """Aerial view, a cutaway through room 1's roof, and the dug-through roof."""
    cfg = params["render"]["stage3"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, {"site", "walls_stone", "roofs", "stairs"})
    a = cfg["aerial"]
    render.render_view(scene, render.iso_camera(scene, a), a["resolution"],
                       os.path.join(OUT, "stage3_aerial.png"), shadows=True)

    # Cutaway: room 1's roof swapped for a copy cut on the section plane.
    rid = params["roofs"]["cutaway"]["roof"]
    main_roof = objs[f"roof_{rid}"]
    cut = roofs.build_cutaway(params, bpy.data.collections["roofs"], seed)
    render.setup_eevee_preview(scene, params["render"]["preview"])
    main_roof.hide_render = True
    c = cfg["cutaway"]
    render.render_view(scene, render.look_camera(scene, "cam_cutaway", c), c["resolution"],
                       os.path.join(OUT, "stage3_cutaway.png"), shadows=True)
    bpy.data.objects.remove(cut)

    # The dug-through variant in place of room 1's roof.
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
    objs, counts = openings.build_openings(params, segs, col, random.Random(f"{seed}:openings"))
    faces = sum(len(o.data.polygons) for o in objs.values())
    print(f"[stage4] {counts}; {faces} faces")
    return objs


def render_stage4(params, scene):
    """Street entrance from outside, the courtyard toward room 1, and two
    extra checks: the entrance's bar from inside, a splayed window."""
    cfg = params["render"]["stage4"]
    render.setup_eevee_preview(scene, params["render"]["preview"])
    show_only(scene, STAGE4_SHOW)
    for name in ("street", "courtyard", "entrance_inside"):
        c = cfg[name]
        render.render_view(scene, render.look_camera(scene, f"cam_{name}", c), c["resolution"],
                           os.path.join(OUT, f"stage4_{name}.png"), shadows=True)
    roof = bpy.data.objects["roof_room1"]
    roof.hide_render = True
    c = cfg["window_inside"]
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


def main():
    args = parse_args()
    if not 1 <= args.stage <= MAX_STAGE:
        raise SystemExit(f"stage {args.stage} not implemented yet (have 1..{MAX_STAGE})")
    rng = random.Random(args.seed)   # every random choice in the build comes from here

    params = layout.load_params(ROOT)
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

    if not args.no_render:
        if args.stage == 1:
            render_stage1(params, scene, segs)
        elif args.stage == 2:
            render_stage2(params, scene)
        elif args.stage == 3:
            render_stage3(params, scene, roof_objs, args.seed)
        elif args.stage == 4:
            render_stage4(params, scene)
        else:
            render_stage5(params, scene)
    # The saved file shows the newest geometry: high-detail walls once they exist.
    show_only(scene, STAGE5_SHOW if args.stage >= 5 else STAGE4_SHOW if args.stage >= 4 else
              {"site", "walls_stone", "roofs", "stairs"} if args.stage >= 3 else
              {"site", "walls_stone"} if args.stage >= 2 else {"site", "walls_lowpoly"})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, f"house_stage{args.stage}.blend"))


if __name__ == "__main__":
    main()
