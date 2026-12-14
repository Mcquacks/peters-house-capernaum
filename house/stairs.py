"""Rough stone steps against a wall, up to a flat roof.

Each stair in params["stairs"] is a solid flight of basalt fieldstones laid
in courses, one course per riser, built against a wall face. Every course
starts one tread further along than the one below, so the front stone of
each course is that step's tread. A mud core inside hides the joints. The
top step comes level with the roof's mud, and the parapet straight ahead of
it is left open, so the climber walks on without turning (roofs.plan_roofs).
"""

import numpy as np

from . import roofs
from .walls import _make_cut_prototypes, _StoneMesh


def plan(st, mud_top):
    """Plan-view frame and sizes for one stair."""
    foot = np.asarray(st["foot"], float)
    d = np.asarray(st["dir"], float)
    d /= np.linalg.norm(d)
    o = np.asarray(st["out"], float)
    o /= np.linalg.norm(o)
    n = st["risers"]
    return foot, d, o, n, mud_top / n, st["tread"]


def gap_segment(st, mud_top):
    """Where the parapet must stay open: straight ahead of the top step, so
    the climber walks on without turning, across the stair's width plus
    st['parapet_gap'] = [extra on the open side, extra on the wall side]."""
    foot, d, o, n, rise, tread = plan(st, mud_top)
    g_open, g_wall = st["parapet_gap"]
    end = foot + d * n * tread
    return end - o * g_wall, end + o * (st["width"] + g_open)


def build_stairs(params, collection, rng):
    """All stairs: one stone object and one mud-core object each."""
    sw = params["stone_walls"]
    cfg = params["stair_stones"]
    protos = _make_cut_prototypes(cfg["prototypes"], sw["cut_shape"], rng)
    mud_top = roofs.heights(params)["mud_top"]
    var = sw["colors"]["basalt_variation"]
    up = np.array([0.0, 0.0, 1.0])
    out = {}
    for st in params["stairs"]:
        foot, d, o, n, rise, tread = plan(st, mud_top)
        d3, o3 = np.array([*d, 0.0]), np.array([*o, 0.0])
        W, gap, sink = st["width"], cfg["gap"], cfg["sink"]
        L = n * tread
        sm = _StoneMesh()
        core = roofs._Mesh()

        def stone(s0, s1, w0, w1, z0, z1):
            c = foot + d * (s0 + s1) / 2 + o * (w0 + w1) / 2
            zc = (z0 + z1) / 2
            m = np.column_stack([d3 * (s1 - s0 - gap), o3 * (w1 - w0 - gap), up * (z1 - z0 - gap)])
            sm.add(protos[rng.randrange(len(protos))], m, np.array([*c, zc]),
                   1 + rng.uniform(-var, var))

        for j in range(n):
            z0 = j * rise - (sink if j == 0 else 0.0)
            z1 = (j + 1) * rise
            s = j * tread
            # The tread: one stone the full width, a little deeper than the step.
            first = min(tread + rng.uniform(*cfg["tread_tail"]), L - s)
            if L - s - first < cfg["min_len"]:
                first = L - s
            stone(s, s + first, 0.0, W, z0, z1)
            s += first
            # Behind it, the course is packed with two rows of smaller stones.
            split = W * rng.uniform(0.4, 0.6)
            for w0, w1 in ((0.0, split), (split, W)):
                p = s
                while p < L - 1e-6:
                    ln = rng.uniform(*cfg["length"])
                    if L - (p + ln) < cfg["min_len"]:
                        ln = L - p
                    stone(p, p + ln, w0, w1, z0, z1)
                    p += ln
            # Mud core for this course, just inside the stones.
            i = cfg["core_inset"]
            a0, a1 = j * tread + i, L - i
            if a1 > a0:
                rgb = sw["colors"]["mud"]
                ring = []
                for zz in (max(z0, 0.0), z1 - i):
                    for ss, ww in ((a0, 0.0), (a1, 0.0), (a1, W - i), (a0, W - i)):
                        p2 = foot + d * ss + o * ww
                        ring.append(core.vert((p2[0], p2[1], zz), rgb))
                b, t = ring[:4], ring[4:]
                core.face(b[::-1])
                core.face(t)
                for k in range(4):
                    k2 = (k + 1) % 4
                    core.face((b[k], b[k2], t[k2], t[k]))
        name = f"wall_stones_stair_{st['id']}"
        out[name] = sm.to_object(name, sw["colors"]["basalt"], collection)
        out[f"stair_core_{st['id']}"] = core.to_object(f"stair_core_{st['id']}", collection)
    return out
