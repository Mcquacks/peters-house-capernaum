"""Pictures of a building: named views, a ring of outside views, or any camera."""

import math
import os

import bpy
from mathutils import Vector


def camera(scene, at, to, lens=26):
    c = bpy.data.objects.get("eye")
    if c is None:
        c = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        scene.collection.objects.link(c)
    c.location = at
    c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    c.data.lens, c.data.clip_start, c.data.clip_end = lens, 0.03, 600
    scene.camera = c
    return c


def shoot(scene, path, at, to, lens=26, size=(960, 640), samples=16, lamp=None, exposure=0.0):
    """One picture. lamp: watts of a light carried beside the camera, for dark rooms."""
    camera(scene, at, to, lens)
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = *size, 100
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 88
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 5
    scene.cycles.transparent_max_bounces = 4
    r.use_persistent_data = True
    scene.view_settings.exposure = exposure + scene.get("exposure", 0.0)
    L = bpy.data.objects.get("lamp")
    if L is None:
        L = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "POINT"))
        L.data.shadow_soft_size = 0.25
        scene.collection.objects.link(L)
    L.hide_render = lamp is None
    L.data.energy = lamp or 0
    L.location = Vector(at) + Vector((0, 0, 0.25))
    r.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
