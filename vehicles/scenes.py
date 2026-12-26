"""python -m vehicles.scenes KEY[:STATE] OUT.jpg "[[at],[to],lens]" [samples] [width] : one picture."""

import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from buildings.build import RECIPES, ground, settings as _settings
from buildings.look import shoot
from house import materials
from house.setting import _water_material, setup_sky


from .kit import Yard, at

EXTRA = {
    "hull_wood": {"vertex": 0.82, "grain": 9.0, "base": {"scale": 6.0, "detail": 8.0, "distortion": 1.5, "colors": [[0.05, 0.036, 0.024], [0.2, 0.15, 0.1]]}, "patches": [{"scale": 2.4, "threshold": 0.56, "soft": 0.16, "amount": 0.45, "color": [0.085, 0.066, 0.048]}], "fibre": [60.0, 0.95], "rough": 0.88, "bump": 0.004},
    "hide": {"vertex": 0.85, "base": {"scale": 9.0, "colors": [[0.1, 0.06, 0.035], [0.17, 0.11, 0.06]]}, "patches": [{"scale": 6.0, "threshold": 0.6, "soft": 0.1, "amount": 0.5, "color": [0.12, 0.07, 0.04]}], "fibre": [30.0, 0.2], "rough": 0.6, "bump": 0.002},
    "pitch": {"base": {"scale": 9.0, "colors": [[0.006, 0.0055, 0.005], [0.02, 0.017, 0.014]]}, "fibre": [40.0, 0.3], "rough": 0.62, "bump": 0.004},
    "painted": {"vertex": 0.9, "grain": 10.0, "base": {"scale": 7.0, "detail": 8.0, "colors": [[0.08, 0.07, 0.06], [0.15, 0.14, 0.13]]}, "patches": [{"scale": 5.0, "threshold": 0.62, "soft": 0.06, "amount": 0.75, "color": [0.17, 0.13, 0.09]}], "fibre": [60.0, 0.6], "rough": 0.8, "bump": 0.003},
    "lake_in": {"base": {"scale": 2.0, "colors": [[0.02, 0.045, 0.045], [0.03, 0.06, 0.055]]}, "rough": 0.05, "bump": 0.002},
    "mask": {"base": {"scale": 1.0, "colors": [[0.2, 0.5, 0.8], [0.2, 0.5, 0.8]]}, "rough": 1.0, "bump": 0.0},
}


def settings():
    p = _settings()
    p["materials"]["recipes"].update(json.loads(json.dumps(EXTRA)))
    p["materials"]["grime"].setdefault("off_the_ground", []).extend(["pitch", "lake_in", "painted", "hull_wood"])
    return p


def yard(params=None, land=None, water=None, box=(-7, -5, 7, 5), hole=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    params = params or settings()
    y = Yard(params, box)
    if land is not None:
        y.land = ground(y, y.scene, land)
    if water is not None:
        me = bpy.data.meshes.new("lake")
        P = [Vector((x, y, water)) for x, y in ((-300, -300), (300, -300), (300, 300), (-300, 300))]
        loops = [P] + ([[Vector((x, y, water)) for x, y in hole]] if hole else [])
        me.from_pydata([v for q in loops for v in q], [], [t[::-1] if (P[0] - P[1]).z else t for t in tessellate_polygon(loops)])
        o = bpy.data.objects.new("lake", me)
        o.data.materials.append(_water_material(dict(params["setting"]["water"], absorb_density=1.6)))
        y.scene.collection.objects.link(o)
    return y


FLAT = dict(mat="lane")
BEACH = dict(mat="shore")
DEEP = dict(mat="shore", height=lambda x, y: 0 * x - 2.4)


def waterline(c):
    """The outline of the hull where the lake meets it, so the lake stays out of the boat."""
    X = np.linspace(-c.lines.L / 2, c.lines.L / 2, 60)
    H = [c.lines.side(x, c.draft, 0.012) for x in X]
    q = [(x, h) for x, h in zip(X, H) if h > 0.02]
    return [(x, -h) for x, h in q] + q[::-1]


def setting(key, state, c=None):
    """Where a craft stands for its picture: (land, water level, its matrix)."""
    from .boats import BOATS
    if key in BOATS and state not in ("beached", "sunk", "overturned", "swamped"):
        return DEEP, 0.0, at(z=-c.draft)
    if state == "swamped":
        return DEEP, 0.0, at(z=-c.lines.D * 0.87, rx=2)
    if key in BOATS and state != "overturned":
        return BEACH, None, at(z=0.02, rx=5)
    return (BEACH if key in BOATS else FLAT), None, at()


def dress(y, samples=16):
    materials.apply_scene(y.scene, y.params, 7)
    setup_sky(y.scene, dict(y.params["setting"]["sky"], sun_elevation_deg=42.0, sun_rotation_deg=215.0, strength=0.13), {"samples": samples, "exposure": 0.0})
    y.scene["exposure"] = -0.75


def craft(key):
    from . import boats
    if key in boats.BOATS:
        return boats.make(key)
    from . import carts
    return carts.make(key)


if __name__ == "__main__":
    a = sys.argv
    key, _, state = a[1].partition(":")
    c = craft(key)
    state = state or next(iter(c.states))
    land, water, M = setting(key, state, c)
    y = yard(land=land, water=water, hole=waterline(c) if water is not None and state != "swamped" else None)
    y.put(c, state, M)
    print(key, state, sum(len(o.data.polygons) for o in y.things), "faces", len(y.solid), "solids", flush=True)
    dress(y)
    s, w = int(a[4]) if len(a) > 4 else 12, int(a[5]) if len(a) > 5 else 720
    V = json.loads(a[3])
    for i, v in enumerate(V if isinstance(V[0][0], list) else [V]):
        shoot(y.scene, a[2].replace("%", str(i)), *v, size=(w, w * 2 // 3), samples=s)
