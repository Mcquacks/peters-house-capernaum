"""Walkthrough video: an eye-level camera (1.5 m above the floor it walks
on) through the whole build, in shots joined by short fades.

The route is params["walkthrough"]["shots"]: each shot a list of
waypoints. A waypoint gives
  at     [x, y]           where the camera stands
  look   [x, y, z]        what it looks at (yaw always; pitch only as far
                           as 'pitch_limit' allows, so the horizon stays level)
  hold   seconds          stay here (turning to 'look' while arriving)
  floor  number | name    the floor under the camera: a height in metres,
                           or an object to drop a ray onto (terrain, stair,
                           roof); default walkthrough.floor
  inside true             indoors: the exposure opens up, as eyes adapt
Travel time between waypoints comes from the walking speed.

Rendering is in Eevee under the Stage 8 physical sky (its sun is pulled
out of the sky as a shadow-casting light). Frames are written one by one
and skipped if already on disk, so a stopped render resumes; then
encode() makes the MP4 from them.
"""

import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import render, setting


def apply_overrides(params):
    """Doorways opened for the walkthrough (a household opens its doors by
    day): walkthrough.open_doors maps opening id -> fit changes."""
    ops = {o["id"]: o for o in params["openings"]}
    for k, fit in params["walkthrough"]["open_doors"].items():
        ops[k].setdefault("fit", {}).update(fit)


def _floor_z(wp, wc):
    f = wp.get("floor", wc["floor"])
    if isinstance(f, (int, float)):
        return float(f)
    obj = bpy.data.objects[f]
    inv = obj.matrix_world.inverted()
    o = inv @ Vector((wp["at"][0], wp["at"][1], 100.0))
    d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
    hit, loc, _, _ = obj.ray_cast(o, d)
    if not hit:
        raise ValueError(f"walkthrough: no floor under {wp['at']} on {f}")
    return (obj.matrix_world @ loc).z


def _keys(wc, fps):
    """(frame, location, yaw, pitch, exposure, cut_after) for every key."""
    keys = []
    t = 0.0
    for si, shot in enumerate(wc["shots"]):
        prev = None
        yaw_prev = None
        for wi, wp in enumerate(shot["path"]):
            z = _floor_z(wp, wc) + wc["eye"]
            p = np.array([wp["at"][0], wp["at"][1], z])
            if prev is not None:
                d = float(np.linalg.norm(p[:2] - prev[:2])) + abs(p[2] - prev[2]) * 1.5
                t += max(d / wc["speed"], wc["min_step"])
            tg = np.array(wp["look"], float)
            v = tg - p
            yaw = math.atan2(v[1], v[0])
            if yaw_prev is not None:          # turn the short way round
                yaw += 2 * math.pi * round((yaw_prev - yaw) / (2 * math.pi))
            yaw_prev = yaw
            pitch = math.atan2(v[2], float(np.linalg.norm(v[:2])))
            lo, hi = wc["pitch_limit"]
            pitch = min(max(pitch, math.radians(lo)), math.radians(hi))
            ev = wc["ev_inside"] if wp.get("inside") else wc["ev_outside"]
            keys.append([t, p, yaw, pitch, ev, False, si])
            if wp.get("hold"):
                t += wp["hold"]
                keys.append([t, p, yaw, pitch, ev, False, si])
            prev = p
        keys[-1][5] = True                    # a cut follows this shot
        t += wc["cut_gap"]
    for k in keys:
        k[0] = int(round(k[0] * fps)) + 1
    return keys


def build_camera(scene, wc):
    fps = wc["fps"]
    scene.render.fps = fps
    cam = render._camera(scene, "cam_walk")
    cam.data.lens = wc["lens"]
    cam.data.clip_start = 0.05
    cam.data.clip_end = wc["clip_end"]
    scene.camera = cam
    cam.rotation_mode = "XYZ"
    keys = _keys(wc, fps)
    vs = scene.view_settings
    fade = int(round(wc["fade"] * fps))
    for f, p, yaw, pitch, ev, cut, si in keys:
        cam.location = p
        cam.rotation_euler = (math.pi / 2 + pitch, 0.0, yaw - math.pi / 2)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    # Exposure: eye adaptation between waypoints, and fades at each cut.
    ev_keys = {}
    for i, (f, p, yaw, pitch, ev, cut, si) in enumerate(keys):
        ev_keys[f] = ev
        first = i == 0 or keys[i - 1][5]
        if first:
            ev_keys[f] = wc["ev_black"]
            ev_keys[f + fade] = ev
        if cut:
            ev_keys[f - fade] = ev
            ev_keys[f] = wc["ev_black"]
    for f in sorted(ev_keys):
        vs.exposure = ev_keys[f]
        vs.keyframe_insert("exposure", frame=f)
    # No gliding across a cut: hold each key's value until the next shot starts.
    _constant_after_cuts(cam.animation_data.action, [k[0] for k in keys if k[5]])
    scene.frame_start = 1
    scene.frame_end = keys[-1][0]
    return cam, keys


def _fcurves(action):
    if hasattr(action, "fcurves") and action.fcurves:
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def _constant_after_cuts(action, cut_frames):
    cuts = set(cut_frames)
    for fc in _fcurves(action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in cuts else "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def light_lamps(scene, wc):
    """A small warm flame over every oil lamp."""
    lc = wc["lamp_light"]
    n = 0
    for o in list(scene.objects):
        if o.type == "MESH" and o.get("model") == "oil_lamp" and not o.name.startswith("asset_"):
            M = o.matrix_world
            tip = M @ Vector((lc["nozzle"], 0.0, lc["height"]))
            light = bpy.data.lights.new(f"flame_{o.name}", "POINT")
            light.energy = lc["watts"]
            light.color = lc["color"]
            light.shadow_soft_size = lc["radius"]
            lo = bpy.data.objects.new(f"flame_{o.name}", light)
            lo.location = tip
            scene.collection.objects.link(lo)
            n += 1
    return n


def setup_render(scene, params, wc):
    """Eevee under the Stage 8 physical sky."""
    sky = params["setting"]["sky"]
    setting.setup_sky(scene, sky, dict(samples=1, exposure=wc["ev_outside"]))
    scene.render.engine = render._engine_id("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE")
    ee = scene.eevee
    ee.taa_render_samples = wc["samples"]
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_fast_gi = True
    w = scene.world
    w.sun_threshold = wc["sun_threshold"]
    w.sun_angle = math.radians(wc["sun_angle_deg"])
    w.use_sun_shadow = True
    scene.render.resolution_x, scene.render.resolution_y = wc["resolution"]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_motion_blur = False


def render_frames(scene, outdir, frames=None):
    os.makedirs(outdir, exist_ok=True)
    first, last = frames or (scene.frame_start, scene.frame_end)
    done = 0
    for f in range(first, last + 1):
        path = os.path.join(outdir, f"{f:05d}.png")
        if os.path.exists(path):
            continue
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
    return done


def encode(frames_dir, out_path, fps, resolution):
    """Join the PNG frames into an H.264 MP4 with Blender's own FFmpeg."""
    scene = bpy.context.scene
    files = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    if not scene.sequence_editor:
        scene.sequence_editor_create()
    ed = scene.sequence_editor
    strips = getattr(ed, "strips", None) or ed.sequences
    s = strips.new_image("frames", os.path.join(frames_dir, files[0]), 1, 1)
    for f in files[1:]:
        s.elements.append(f)
    scene.frame_start, scene.frame_end = 1, len(files)
    scene.render.fps = fps
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    im = scene.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    ff = scene.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"
    ff.ffmpeg_preset = "GOOD"
    scene.render.use_sequencer = True
    scene.render.filepath = out_path
    bpy.ops.render.render(animation=True)
    return len(files)
