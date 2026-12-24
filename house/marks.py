"""Stage 1 stand-ins: simple shapes for what will go where (params "marks"),
the roof steps as plain blocks, and lanes as flat strips. Only presets that
have a "marks" list use this."""

import math

import bpy
import numpy as np

from .checks import stair_run

LANE_Z = 0.002
CIRCLE = 40
RING = 0.05        # drawn width of a ring


def _mesh(name, V, F, color, collection):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1.0)
    collection.objects.link(o)
    return o


def _prism(P, z0, z1):
    """Upright prism over a convex anticlockwise plan outline."""
    n = len(P)
    V = [(*p, z0) for p in P] + [(*p, z1) for p in P]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    F += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return V, F


def _rect(cx, cy, w, h, rot=0.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + x * c - y * s, cy + x * s + y * c)
            for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def _circle(cx, cy, r):
    a = np.linspace(0, 2 * math.pi, CIRCLE, endpoint=False)
    return [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in a]


def _ring(cx, cy, r, z):
    A, B = _circle(cx, cy, r - RING), _circle(cx, cy, r)
    V = [(*p, z) for p in A + B]
    return V, [(i, CIRCLE + i, CIRCLE + (i + 1) % CIRCLE, (i + 1) % CIRCLE) for i in range(CIRCLE)]


def _strut(a, b, r):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < 0.99 else np.array([1.0, 0, 0])
    s /= np.linalg.norm(s)
    t = np.cross(s, d)
    n = 10
    ring = [r * (math.cos(2 * math.pi * i / n) * s + math.sin(2 * math.pi * i / n) * t) for i in range(n)]
    V = [a + q for q in ring] + [b + q for q in ring]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    return V, F + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]


def _ball(cx, cy, cz, r, rows=8, cols=16):
    V = [(cx + r * math.sin(math.pi * i / rows) * math.cos(2 * math.pi * j / cols),
          cy + r * math.sin(math.pi * i / rows) * math.sin(2 * math.pi * j / cols),
          cz + r * math.cos(math.pi * i / rows)) for i in range(rows + 1) for j in range(cols)]
    F = [(i * cols + j, (i + 1) * cols + j, (i + 1) * cols + (j + 1) % cols, i * cols + (j + 1) % cols)
         for i in range(rows) for j in range(cols)]
    return V, F


def build_marks(params, plan_col, iso_col, both_col):
    colors = params["mark_colors"]
    for m in params["marks"]:
        if m["shape"] == "none":
            continue
        z = m.get("z", 0.005)
        top = z + m.get("h", 0.0)
        if m["shape"] == "rect":
            V, F = _prism(_rect(*m["at"], *m["size"], m.get("rot", 0.0)), z, top)
        elif m["shape"] == "poly":
            V, F = _prism([tuple(p) for p in m["points"]], z, top)
        elif m["shape"] == "circle":
            V, F = _prism(_circle(*m["at"], m["r"]), z, top)
        elif m["shape"] == "ring":
            V, F = _ring(*m["at"], m["r"], top)
        elif m["shape"] == "ball":
            V, F = _ball(*m["at"], z, m["r"])
        elif m["shape"] == "strut":
            V, F = _strut(m["from"], m["to"], m["r"])
        else:
            raise ValueError(f"mark {m['id']}: unknown shape {m['shape']}")
        col = {"plan": plan_col, "iso": iso_col}.get(m.get("view"), both_col)
        _mesh(f"mark_{m['id']}", V, F, colors[m["color"]], col)


def build_steps(params, collection, mud_top):
    """Each roof stair as solid blocks, the top one deep enough to turn on."""
    for st in params["stairs"]:
        f, d, o = (np.array(st[k], float) for k in ("foot", "dir", "out"))
        run, rise = stair_run(st), mud_top / st["risers"]
        base = params["mark_colors"]["steps"]
        for i in range(st["risers"]):
            a, b = i * st["tread"], run if i == st["risers"] - 1 else (i + 1) * st["tread"]
            C = [f + d * a, f + d * b, f + d * b + o * st["width"], f + d * a + o * st["width"]]
            if np.cross([*(C[1] - C[0]), 0], [*(C[2] - C[1]), 0])[2] < 0:
                C = C[::-1]
            V, F = _prism([tuple(p) for p in C], 0.0, rise * (i + 1))
            # Alternate shades so single steps can be counted from above.
            _mesh(f"steps_{st['id']}_{i:02d}", V, F, [c * (1.0 if i % 2 else 0.88) for c in base], collection)


def build_ladders(params, collection, mud_top):
    """Each ladder: two rails and rungs, standing "past" above the roof."""
    for ld in params.get("ladders", []):
        foot, o = np.array([*ld["foot"], 0.0]), np.array([*ld["out"], 0.0])
        lean = np.array([*ld["top"], mud_top]) - foot
        end = foot + lean * (1 + ld["past"] / mud_top)
        side = np.array([-o[1], o[0], 0.0]) * ld["width"] / 2
        color = params["mark_colors"]["wood"]
        for k in (-1, 1):
            V, F = _strut(foot + side * k, end + side * k, 0.035)
            _mesh(f"ladder_{ld['id']}_rail_{k}", V, F, color, collection)
        n = round(np.linalg.norm(end - foot) / 0.3)
        for i in range(1, n):
            c = foot + (end - foot) * i / n
            V, F = _strut(c - side, c + side, 0.02)
            _mesh(f"ladder_{ld['id']}_rung_{i:02d}", V, F, color, collection)


def build_lanes(paths, collection, color, offset=(0.0, 0.0)):
    """Lanes as flat strips along their centre lines, corners mitred."""
    for p in paths:
        C = np.array(p["points"], float) - np.array(offset)
        T = np.diff(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        N = np.array([N[0]] + [(a + b) / (1 + a @ b) for a, b in zip(N, N[1:])] + [N[-1]])
        w = p["width"] / 2
        V = [(*q, LANE_Z) for q in np.concatenate([C - N * w, C + N * w])]
        n = len(C)
        _mesh(f"lane_{p['id']}", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], color, collection)
