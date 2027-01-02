"""Columns that carry a porch's front beams (params["columns"]), set out as
the plan has them. Each stands on a square block, its foot bedded in the
ground, with a plain Doric head under the beam.

    {"at": [[x, y], ...], "radius": 0.19, "top": underside of the beam,
     "mat": "plaster" or a stone, "flutes": 0 or how many flat or hollow
     strips, "smooth_to": share of the height left round and plain at the
     foot, "foot": {"mat", "height", "color"}: a painted band there}
"""

import math
import random

import numpy as np

from .roofs import _Mesh, _shade

SIDES = 48


def _ring(m, c, r, z, rgb, rng, hollow=0.0, flutes=0, turn=0.0):
    out = []
    for k in range(SIDES):
        a = 2 * math.pi * k / SIDES + turn
        q = r
        if flutes and hollow:
            t = (k * flutes / SIDES) % 1.0
            q = r - hollow * math.sin(math.pi * t) ** 0.8
        out.append(m.vert((c[0] + q * math.cos(a), c[1] + q * math.sin(a), z), _shade(rgb, 0.03, rng)))
    return out


def _skin(m, rings, smooth=True):
    for p, q in zip(rings, rings[1:]):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            m.face((p[i], p[j], q[j], q[i]), smooth)


def _block(m, c, half, z0, z1, rgb, rng, ease=0.012, turn=0.0):
    """A square slab with its edges taken off."""
    R = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
    loops = []
    for h, z in ((half - ease, z0), (half, z0 + ease), (half, z1 - ease), (half - ease, z1)):
        e = ease
        P = [(-h + e, -h), (h - e, -h), (h, -h + e), (h, h - e), (h - e, h), (-h + e, h), (-h, h - e), (-h, -h + e)]
        loops.append([m.vert((*(np.array(c) + R @ (np.array(p) + rng.uniform(-0.002, 0.002))), z), _shade(rgb, 0.05, rng)) for p in P])
    for p, q in zip(loops, loops[1:]):
        for i in range(8):
            m.face((p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]))
    m.face(loops[0][::-1])
    m.face(loops[-1])


def build(params, collection, seed):
    """{name: object}, one object for each column."""
    c, out = params["columns"], {}
    r, top = c["radius"], c["top"] + 0.012                 # the beam's weight sits in the slab
    stone, rgb = c.get("base_mat", "basalt_worn"), c["color"]
    turn = math.radians(c.get("turn", 0.0))
    for n, at in enumerate(c["at"], 1):
        rng = random.Random(f"{seed}:column:{n}")
        m = _Mesh()
        m.mat = stone
        base = c.get("base_color", [0.5, 0.5, 0.5])
        _block(m, at, r * 1.38, -0.16, 0.085, base, rng, turn=turn)
        z0, z1 = 0.085, top - r * 0.78
        if c.get("square"):                                # a pillar of squared blocks, as village masons cut them
            k, z = max(3, round((top - 0.16 - z0) / 0.52)), z0
            for i in range(k):
                zz = z0 + (top - 0.16 - z0) * (i + 1) / k
                _block(m, np.array(at) + [rng.uniform(-0.006, 0.006) for _ in "xy"], r * rng.uniform(0.97, 1.02), z + 0.002, zz - 0.002,
                       _shade(base, 0.12, rng), rng, 0.014, turn + math.radians(rng.uniform(-1, 1)))
                z = zz
            _block(m, at, r * 1.25, top - 0.16, top, base, rng, 0.02, turn)
        else:
            _skin(m, [_ring(m, at, q * r, z0 - 0.005 + h * r, base, rng) for q, h in ((1.18, 0.0), (1.27, 0.08), (1.29, 0.2), (1.2, 0.3), (1.04, 0.36))])
            z0 += 0.33 * r
            m.mat = c["mat"]
            flutes, cut = c.get("flutes", 0), z0 + (z1 - z0) * c.get("smooth_to", 0.0)
            width = lambda z: r * (1 - 0.14 * max(0.0, (z - z0) / (z1 - z0)) ** 1.5)
            band = c.get("foot")
            zs = sorted({*np.linspace(z0, z1, 15).round(4), round(cut, 4), round(cut + 0.03, 4), *([round(z0 + band["height"], 4)] if band else [])})
            tone = rng.uniform(0.96, 1.03)
            prev = None
            for z in zs:
                deep = c.get("hollow", 0.012) * min(max((z - cut) / 0.03, 0), 1) * min(1, (z1 - z) / 0.04)
                painted = band and z < z0 + band["height"] - 1e-3
                ring = _ring(m, at, width(z), z, [tone * q for q in rgb], rng, deep, flutes)
                if prev:
                    if prev[2]:                             # the painted foot has its own colour, up to a clean edge
                        m.mat = band["mat"]
                        lo, hi = (_ring(m, at, width(q) + 0.002, q, band["color"], rng) for q in (prev[1], z))
                        _skin(m, [lo, hi])
                        m.mat = c["mat"]
                    else:
                        _skin(m, [prev[0], ring], True)
                prev = (ring, z, painted)
            k = width(z1)
            w = r * 0.98
            head = [_ring(m, at, q, z, [tone * x for x in rgb], rng) for q, z in
                    ((k, z1), (k * 1.05, z1 + r * 0.05), (k * 1.02, z1 + r * 0.09), (w * 1.1, z1 + r * 0.2), (w * 1.25, z1 + r * 0.33), (w * 1.27, z1 + r * 0.4), (w * 1.15, z1 + r * 0.43))]
            _skin(m, head)
            _block(m, at, r * 1.3, z1 + r * 0.41, top, [tone * x for x in rgb], rng, turn=turn)
        out[f"column_{n}"] = m.to_object(f"column_{n}", collection)
    return out
