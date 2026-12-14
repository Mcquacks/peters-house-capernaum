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

from house import courtyard, layout, render, walls  # noqa: E402

MAX_STAGE = 2   # stages implemented so far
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

def build_stage2(params, scene, segs, rng):
    """High-detail stone walls (stones, pebbles, mud core) beside the low-poly boxes."""
    col = new_collection(scene, "walls_stone")
    groups, count = walls.build_stone_walls(segs, params, col, rng)
    faces = sum(len(o.data.polygons) for pair in groups.values() for o in pair)
    low = sum(len(o.data.polygons) for o in bpy.data.collections["walls_lowpoly"].objects)
    verts = sum(len(o.data.vertices) for pair in groups.values() for o in pair)
    print(f"[stage2] {count} stones; high-detail {faces} faces / {verts} verts; "
          f"low-poly {low} faces")


def render_stage2(params, scene):
    """Close-up of a wall corner, the full view, and the low-poly set."""
    cfg = params["render"]["stage2"]
    render.setup_workbench(scene)
    render.use_vertex_colors(scene)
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


def main():
    args = parse_args()
    if not 1 <= args.stage <= MAX_STAGE:
        raise SystemExit(f"stage {args.stage} not implemented yet (have 1..{MAX_STAGE})")
    rng = random.Random(args.seed)   # every random choice in the build comes from here

    params = layout.load_params(ROOT)
    scene = reset_scene()
    segs = build_stage1(params, scene)
    if args.stage >= 2:
        build_stage2(params, scene, segs, rng)

    if not args.no_render:
        if args.stage == 1:
            render_stage1(params, scene, segs)
        else:
            render_stage2(params, scene)
    # The saved file shows the newest geometry: high-detail walls once they exist.
    show_only(scene, {"site", "walls_stone"} if args.stage >= 2 else {"site", "walls_lowpoly"})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, f"house_stage{args.stage}.blend"))


if __name__ == "__main__":
    main()
