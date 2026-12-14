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

MAX_STAGE = 1   # stages implemented so far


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


def stage1(params, scene, do_render):
    """Layout: box walls with door/window gaps, ground, courtyard outline."""
    segs = layout.build_layout(params)

    site = new_collection(scene, "site")
    courtyard.build_ground(params, site)
    courtyard.build_courtyard_outline(params, site)

    walls_col = new_collection(scene, "walls_boxes")
    walls.build_box_walls(segs, walls_col)

    # Plan section: the same walls cut off at plan_cut_height, so door gaps
    # read from above. Shown only in the plan render.
    cfg = params["render"]["stage1"]
    cut = cfg["plan_cut_height"]
    cut_col = new_collection(scene, "walls_plan_cut")
    walls.build_box_walls(segs, cut_col, cap=cut, suffix="_cut")
    cut_col.hide_viewport = True

    overlay = new_collection(scene, "plan_overlay")
    render.build_grid(cfg, overlay)
    render.build_labels(params, segs, overlay, cut)
    render.build_north_arrow(*cfg["north_arrow_at"], overlay)

    render.setup_workbench(scene)
    plan_cam = render.plan_camera(scene, cfg["plan"])
    iso_cam = render.iso_camera(scene, cfg["iso"])

    if do_render:
        out = os.path.join(ROOT, "renders")
        # Plan: section walls + overlays.
        overlay.hide_render, cut_col.hide_render, walls_col.hide_render = False, False, True
        render.render_view(scene, plan_cam, cfg["plan"]["resolution"],
                           os.path.join(out, "stage1_plan.png"), shadows=False, flat=True)
        # Isometric: full-height walls, no overlays.
        overlay.hide_render, cut_col.hide_render, walls_col.hide_render = True, True, False
        render.render_view(scene, iso_cam, cfg["iso"]["resolution"],
                           os.path.join(out, "stage1_iso_se.png"), shadows=True)
    # Leave the saved file showing the full walls.
    overlay.hide_render, cut_col.hide_render, walls_col.hide_render = False, True, False

    print(f"[stage1] {len(segs)} walls, "
          f"{sum(len(s.openings) for s in segs)} openings")


def main():
    args = parse_args()
    if not 1 <= args.stage <= MAX_STAGE:
        raise SystemExit(f"stage {args.stage} not implemented yet (have 1..{MAX_STAGE})")
    random.seed(args.seed)          # later stages draw all randomness from here

    params = layout.load_params(ROOT)
    scene = reset_scene()
    stage1(params, scene, not args.no_render)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, f"house_stage{args.stage}.blend"))


if __name__ == "__main__":
    main()
