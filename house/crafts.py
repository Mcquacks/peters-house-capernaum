"""More working things, first made for the L-shaped houses: the farmer's
plough, the weaver's upright loom, rolls of cloth and jars of dye, the fish
salter's trough, the stonemason's tools and stones. Built as in trades.py;
importing this module adds them to household.MODELS."""

import math

import numpy as np

from . import household, props
from .household import GREY, _part, _plank, _rot
from .props import lathe, merge, tube
from .roofs import _shade
from .trades import _blade, _down, _stick, stone_trough


# ------------------------------------------------------------ the farmer

def plough(c, rng):
    """A light scratch plough, resting on its sole: a crooked beam that runs
    forward (+x) to the yoke, a sole with an iron point, one upright handle."""
    L, H, rgb = c["length"], c["height"], tuple(c["color"])
    parts = [_stick([(x, 0.012 * math.sin(5 * x), z) for x, z in ((-0.42, 0.055), (-0.2, 0.05), (0.05, 0.05), (0.22, 0.045))], [0.045, 0.055, 0.052, 0.034], rng, _shade(rgb, 0.1, rng), 10)]
    top = 0.34
    beam = [(-0.3, 0.0, 0.06), (-0.16, 0.0, 0.2), (0.06, 0.008, top - 0.03), (0.4, 0.012, top + 0.03), (L * 0.55, 0.0, top + 0.02), (L - 0.42, -0.012, top - 0.02)]
    parts.append(_stick(beam, [0.04, 0.042, 0.04, 0.036, 0.032, 0.027], rng, _shade(rgb, 0.1, rng), 10))
    parts.append(_stick([(-0.34, 0, 0.05), (-0.42, 0.01, H * 0.45), (-0.52, 0.0, H * 0.8), (-0.56, 0.0, H)], [0.032, 0.026, 0.023, 0.021], rng, _shade(rgb, 0.1, rng), 9))
    parts.append(_stick([(-0.56, -0.11, H - 0.01), (-0.56, 0.0, H), (-0.56, 0.11, H - 0.005)], [0.016, 0.02, 0.016], rng, rgb, 8))
    V, F = lathe([(0, 0), (0.036, 0.0), (0.04, 0.05), (0.022, 0.17), (0, 0.23)], 8)
    V[:, 1] *= 0.62
    parts.append(_part((_rot(V, "y", 92) + [0.17, 0, 0.046], F), "iron"))
    for x, z, r in ((0.03, top - 0.04, 0.045), (0.09, top - 0.025, 0.044)):      # lashing where beam and brace meet
        a = np.linspace(0, 6 * math.pi, 40)
        parts.append(_part(tube([(x + 0.0016 * q, r * math.cos(q), z + r * math.sin(q)) for q in a], 0.004, 4), "twine"))
    parts.append(_stick([(0.12, 0.0, 0.06), (0.07, 0.0, top - 0.04)], [0.017, 0.015], rng, rgb, 8))
    return _down(parts)


# ------------------------------------------------------------ the weaver

def upright_loom(c, rng):
    """A warp-weighted loom: two posts leaning back to the wall, the cloth
    beam in their forks with the finished cloth below it, a heddle rod on
    pegs, the threads drawn tight by rows of clay weights."""
    H, W, back = c["height"], c["width"], c["back"]
    rgb, cloth, yarn = tuple(c["color"]), tuple(c["cloth"]), tuple(c["yarn"])
    y = lambda z: back * (1 - z / H)                       # the leaning plane
    zb, parts = H - 0.09, []
    for s in (-1, 1):
        x = s * W / 2
        parts.append(_stick([(x + 0.008 * math.sin(4 * z + s), y(z), z) for z in np.linspace(0, H, 8)], np.linspace(0.043, 0.033, 8), rng, _shade(rgb, 0.1, rng), 9))
        parts.append(_stick([(x, y(zb) + 0.01, zb - 0.07), (x, y(zb) + 0.075, zb - 0.035), (x, y(zb) + 0.1, zb + 0.035)], [0.018, 0.017, 0.013], rng, rgb, 7))
        parts.append(_stick([(x, y(c["heddle"]), c["heddle"]), (x, y(c["heddle"]) + 0.15, c["heddle"] + 0.01), (x, y(c["heddle"]) + 0.17, c["heddle"] + 0.045)], [0.014, 0.013, 0.01], rng, rgb, 7))
    yb = y(zb) + 0.042
    parts.append(_stick([(x, yb, zb + 0.003) for x in np.linspace(-W / 2 - 0.13, W / 2 + 0.13, 6)], 0.032, rng, _shade(rgb, 0.1, rng), 10))
    # the finished cloth: it goes round the beam and hangs down in front
    x1, low = W / 2 - 0.1, zb - c["woven"]
    nu, prof = 13, [(yb - 0.034, zb - 0.02), (yb - 0.022, zb + 0.03), (yb + 0.02, zb + 0.034), (yb + 0.037, zb), (yb + 0.036, zb - 0.1), (yb + 0.036, (zb + low) / 2), (yb + 0.036, low)]
    P = np.array([[(-x1 + 2 * x1 * i / (nu - 1), a + (0.003 * math.sin(3.1 * i) if j > 3 else 0), z + (rng.uniform(-0.008, 0.008) if j == len(prof) - 1 else 0))
                   for j, (a, z) in enumerate(prof)] for i in range(nu)])
    V, F = household._sheet(P, 0.004)
    parts.append(_part((V, F), "wool", cloth))
    for f, col in c.get("bands", []):                       # woven stripes
        z = low + f * c["woven"]
        parts.append(_part(merge(props._box(2 * x1 - 0.004, 0.013, 0.022, 0, yb + 0.0365, z)), "wool", tuple(col)))
    yh, zh = y(c["heddle"]) + 0.155, c["heddle"] + 0.035
    parts.append(_stick([(x, yh, zh) for x in np.linspace(-W / 2 - 0.07, W / 2 + 0.07, 5)], 0.013, rng, _shade(rgb, 0.1, rng), 8))
    zs = c["shed"]
    parts.append(_stick([(x, y(zs) + 0.03, zs) for x in np.linspace(-W / 2 - 0.08, W / 2 + 0.08, 5)], 0.015, rng, rgb, 8))
    threads, clay = [], []
    q, zw = c["weight"], c["weight_z"]
    n = int(2 * x1 / c["spacing"])
    for row in (0, 1):
        for i in range(n):
            x = -x1 + 2 * x1 * (i + 0.35 + 0.3 * row) / n
            yw = (y(zs) + 0.004 if row == 0 else yh + 0.012) + rng.uniform(-0.006, 0.006)
            z = zw + rng.uniform(-0.02, 0.02) + 0.035 * row
            for k in range(c["threads"]):
                e = (k - (c["threads"] - 1) / 2) * c["spacing"] / c["threads"]
                path = [(x + e, yb + 0.036, low + 0.004)]
                path.append((x + e, yh, zh + 0.012) if row else (x + e, y(zs) + 0.012, zs))
                path.append((x + e * 0.15, yw, z + q["radius"] * 0.6))
                threads.append(tube(path, 0.0016, 3))
            V, F = props.loom_weight({"radius": q["radius"] * rng.uniform(0.92, 1.05), "hole": q["hole"], "thickness": q["thickness"]})
            V = V - (V.max(0) + V.min(0)) / 2
            clay.append((_rot(V, "z", rng.uniform(60, 120)) + [x, yw, z], F))
    parts.append(_part(merge(*threads), "wool", yarn))
    parts.append(_part(merge(*clay), "terracotta", tuple(c["clay"])))
    return parts


def cloth_roll(c, rng):
    """A length of cloth rolled up, lying along x, tied once."""
    L, r = c["length"], c["radius"]
    V, F, UV = props.mat_roll(L, r, c["pitch"], 0.012, 14)
    V = V + [0, 0, r]
    V[:, 2] = np.where(V[:, 2] < r * 0.12, r * 0.12, V[:, 2]) - r * 0.12      # it lies a little flat
    x = L * rng.uniform(-0.12, 0.12)
    ring = [(x, (r + 0.002) * math.cos(a), max(r + (r + 0.002) * math.sin(a), r * 0.12) - r * 0.12 + 0.002) for a in np.linspace(0, 2 * math.pi, 24)]
    return [(V, F, UV, c.get("mat", "wool"), tuple(c["color"])), _part(tube(ring, 0.004, 4), "twine")]


def _only(V, F):
    """Some faces of a mesh, with just the points they use."""
    used, G = np.unique(F, return_inverse=True)
    return V[used], G.reshape(F.shape)


def _parted(V, F, w, at):
    """A mesh cut in two along the line where w crosses a value, straight
    through the faces: (where w is lower, where it is higher)."""
    out = []
    for s in (-1, 1):
        P, G = [], []
        for f in F:
            d = [s * (w[i] - at) for i in f]
            ring = []
            for k in range(3):
                a, b = k, (k + 1) % 3
                if d[a] >= 0:
                    ring.append(V[f[a]])
                if d[a] * d[b] < 0:
                    ring.append(V[f[a]] + (V[f[b]] - V[f[a]]) * d[a] / (d[a] - d[b]))
            G += [(len(P), len(P) + i, len(P) + i + 1) for i in range(1, len(ring) - 1)]
            P += ring
        P, at_ = np.unique(np.round(np.array(P), 6), axis=0, return_inverse=True)
        G = at_.ravel()[np.array(G, np.int64)]
        G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 2] != G[:, 0])]
        out.append(_only(P, G))
    return out


def dye_jar(c, rng):
    """A wide-mouthed clay jar with dye standing in it and stains down its side."""
    H, R, w = c["height"], c["radius"], 0.014
    zz = np.linspace(0, 0.92, 26)                        # close rings, so that the stains run down in points
    side = [(R * float(r), H * float(z)) for z, r in zip(zz, np.interp(zz, (0, 0.06, 0.18, 0.32, 0.48, 0.62, 0.76, 0.92), (0.52, 0.64, 0.82, 0.94, 1.0, 1.0, 0.95, 0.8)))]
    out = [(0, 0), *side, (R * 0.86, H * 0.97), (R * 0.87, H)]
    level = H * c["full"]
    inner = [(R * 0.8, H), (R * 0.74, H * 0.92), (R * 0.95 - w, H * 0.76)]
    n = 72
    V, F = lathe(out + inner + [(R * 0.95 - w, min(level - 0.02, H * 0.74))], n)
    clay, dye = tuple(c["clay"]), tuple(c["dye"])
    lobes = [(rng.uniform(0, 6.28), rng.uniform(0.12, 0.34), rng.uniform(0.35, 0.95)) for _ in range(5)]
    wet = np.empty(len(V))
    for i, (x, y, z) in enumerate(V):
        a, r = math.atan2(y, x), math.hypot(x, y)
        run = max([math.exp(-(math.atan2(math.sin(a - b), math.cos(a - b)) / (s * (0.35 + 0.65 * z / H))) ** 2) * min(1.0, max(0.0, (z / H - 1 + d) / 0.12)) for b, s, d in lobes])
        wet[i] = 1.0 if r < R * 0.81 and level - 0.03 < z < H * 0.999 else run
    clean, stained = _parted(V, F, wet, 0.45)
    rim = float(np.interp(level / H, (0.76, 0.92), (R * 0.95 - w, R * 0.74))) + 0.003         # just into the wall, not through it
    V2, F2 = lathe([(0, level), (rim, level)], n)
    F2 = np.array([f if np.cross(V2[f[1]] - V2[f[0]], V2[f[2]] - V2[f[0]])[2] > 0 else f[::-1] for f in F2])
    return [_part(clean, "terracotta", clay), _part(stained, "leather", tuple(1.6 * v for v in dye)), _part((V2, F2), "leather", dye)]


# ------------------------------------------------------------ the fish salter

def salt_trough(c, rng):
    """A stone trough with fish laid down in coarse salt."""
    L, W, H = c["size"]
    parts = stone_trough(c, rng)
    n, m, z = 22, 9, H - c["deep"] * 0.42
    x1, y1 = L / 2 - c["wall"] * 1.02, W / 2 - c["wall"] * 1.02
    V = [(-x1 + 2 * x1 * i / n, -y1 + 2 * y1 * j / m, z + (rng.uniform(-0.009, 0.012) if 0 < i < n and 0 < j < m else -0.012)) for i in range(n + 1) for j in range(m + 1)]
    F = []
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            F += [(a, a + m + 1, a + m + 2), (a, a + m + 2, a + 1)]
    parts.append(_part((np.array(V, float), np.array(F, np.int64)), "salt", (0.78, 0.76, 0.72)))
    k = c["fish"]
    for i in range(k):
        V, F = props.fish({"length": c["fish_length"], "flat": 0.42}, rng)
        V = _rot(V, "y", 90) - [c["fish_length"] / 2, 0, 0]
        V[:, 2], V[:, 1] = V[:, 1].copy(), V[:, 2].copy()      # laid on its side
        V = _rot(V, "z", 90 + rng.uniform(-14, 14) + 180 * (i % 2)) + [-x1 * 0.86 + 1.72 * x1 * (i + 0.5) / k, rng.uniform(-0.015, 0.015), z + 0.012]
        parts.append(_part((V, F[:, ::-1]), "fish", _shade((0.42, 0.41, 0.38), 0.15, rng)))
    return parts


# ------------------------------------------------------------ the stonemason

def _dressed(L, W, H, rng, bevel, rough, step=0.075):
    """A squared block with a pecked face: a fine box, its edges knocked.
    A row of points lies one bevel in from every edge, so the faces stay flat."""
    half = np.array([L, W, H]) / 2
    grid = [[-h, *np.linspace(-h + bevel, h - bevel, max(2, int(round(2 * h / step))) + 1), h] for h in half]
    n = [len(g) - 1 for g in grid]
    at, V, F = {}, [], []

    def vert(i):
        if i not in at:
            p = np.array([g[a] for a, g in zip(i, grid)])
            q = np.clip(p, -(half - bevel), half - bevel)
            d = p - q
            if np.count_nonzero(np.abs(d) > 1e-9) > 1:
                p = q + d / np.linalg.norm(d) * bevel * rng.uniform(0.9, 1.05)
            side = [0, 0, 0]
            for k in range(3):
                if i[k] in (0, n[k]):
                    side[k] = (1 if i[k] else -1) * rng.uniform(-rough, 0)
            if i[2] == 0:
                side[2] = 0
            at[i] = len(V)
            V.append(p + side + [0, 0, H / 2])
        return at[i]
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        for e in (0, n[k]):
            for i in range(n[a]):
                for j in range(n[b]):
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        t = [0, 0, 0]
                        t[k], t[a], t[b] = e, i + da, j + db
                        q.append(vert(tuple(t)))
                    if not e:
                        q = q[::-1]
                    F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return np.array(V, float), np.array(F, np.int64)


def cut_block(c, rng):
    """A basalt building stone, squared and pecked flat."""
    V, F = _dressed(*c["size"], rng, c.get("bevel", 0.014), c.get("rough", 0.005))
    return [_part((V, F), "basalt", tuple(c.get("color", (0.12, 0.12, 0.125))))]


def rough_block(c, rng):
    """A stone the mason has begun on: one end squared, the other as it came."""
    L, W, H = c["size"]
    V, F = _dressed(L, W, H, rng, 0.02, 0.008)
    t = np.clip((V[:, 0] / L + 0.12) / 0.62, 0, 1)
    k = 1 - 0.34 * t ** 1.5
    f = [rng.uniform(0, 6) for _ in range(3)]
    V[:, 1] = V[:, 1] * k + t * 0.025 * np.sin(17 * V[:, 2] + f[0])
    V[:, 2] = V[:, 2] * (1 - 0.2 * t ** 2) + np.where(V[:, 2] > 0.02, t * 0.018 * np.sin(14 * V[:, 1] + 9 * V[:, 0] + f[1]), 0)
    return [_part((V, F), "basalt", tuple(c.get("color", (0.1, 0.1, 0.105))))]


def stone_chips(c, rng):
    """Flakes and dust round the place where stone is cut."""
    chips = []
    for _ in range(c["count"]):
        a, d = rng.uniform(0, 2 * math.pi), abs(rng.gauss(0, 0.45))
        s = rng.uniform(*c["chip"])
        n = rng.choice((4, 5, 6))
        out = [(s * rng.uniform(0.6, 1.0) * math.cos(2 * math.pi * k / n), s * 0.7 * rng.uniform(0.6, 1.0) * math.sin(2 * math.pi * k / n)) for k in range(n)]
        V, F = _blade(out, s * rng.uniform(0.16, 0.34))
        V = _rot(V, "z", rng.uniform(0, 360))
        chips.append((V + [min(d, 1) * c["reach"][0] * math.cos(a), min(d, 1) * c["reach"][1] * math.sin(a), 0.0], F))
    return [_part(merge(*chips), "basalt", tuple(c.get("color", (0.15, 0.15, 0.155))))]


def mason_hammer(c, rng):
    """A mason's hammer lying down: an iron head, blunt at one end and
    drawn out to a point at the other, on a short handle."""
    a, w = c["head"], c["thick"]
    V, F = lathe([(0, -a * 0.42), (w * 0.9, -a * 0.42), (w, -a * 0.34), (w, a * 0.1), (w * 0.55, a * 0.4), (0, a * 0.58)], 8)
    V = _rot(_rot(V, "z", 22.5), "x", 90)
    r = c["handle"]
    return _down([_part((V, F), "iron"), _stick([(-w * 1.5, 0, 0), (c["length"] * 0.5, 0, 0.002), (c["length"], 0, -w + r)], [r * 0.9, r, r * 1.12], rng, tuple(c["color"]))])


def iron_point(c, rng):
    """A pointed iron for stone, lying along x."""
    L, r = c["length"], c["radius"]
    V, F = lathe([(0, 0), (r * 1.25, 0.0), (r * 1.15, 0.012), (r, 0.02), (r, L * 0.8), (r * 0.25, L), (0, L)], 6)
    return _down([_part((_rot(V, "y", 90), F), "iron")])


def mason_square(c, rng):
    """A wooden square for trying corners, lying flat."""
    a, b, w, t = c["size"]
    P, Q = _plank(a, w, t, rng, 0.0008), _plank(b, w, t, rng, 0.0008)
    V = _rot(Q[0], "z", 90)
    return [_part((P[0] + [a / 2, w / 2, 0], P[1]), "wood", _shade(c["color"], 0.08, rng)),
            _part((V + [w / 2, w + b / 2 - 0.002, 0], Q[1]), "wood", _shade(c["color"], 0.08, rng))]


household.MODELS.update({f.__name__: f for f in (
    plough, upright_loom, cloth_roll, dye_jar, salt_trough, cut_block, rough_block, stone_chips, mason_hammer, iron_point, mason_square)})
