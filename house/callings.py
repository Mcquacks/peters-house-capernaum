"""Working things first made for the houses with two courtyards: the
potter's wheel, clay and drying pots, and what a tax farmer does business and
dines with. Built as in trades.py; importing this module adds them to
household.MODELS.

The wheel is turned with the feet, as Ben Sira 38:29 describes the potter.
The stone tables follow the two kinds found in Jerusalem's rich houses: a
high square one on one leg, a low round one on three."""

import math

import numpy as np

from . import household
from .household import _blob, _part, _plank, _rot, _turned
from .props import _box, lathe, merge, rope, tube
from .roofs import _shade
from .trades import _down, _stick


# ------------------------------------------------------------ the potter

# Outer outlines (radius, height) of the wares, from foot to rim, of size 1.
WARES = {
    "cooking": [(0, 0), (0.5, 0.02), (0.86, 0.2), (1.0, 0.45), (0.93, 0.68), (0.66, 0.86), (0.6, 0.93), (0.68, 1.0)],
    "casserole": [(0, 0), (0.55, 0.03), (0.92, 0.3), (1.0, 0.55), (0.93, 0.82), (0.98, 1.0)],
    "bowl": [(0, 0), (0.42, 0.0), (0.46, 0.08), (0.8, 0.45), (0.97, 0.82), (1.0, 1.0)],
    "jug": [(0, 0), (0.6, 0.0), (0.92, 0.2), (1.0, 0.42), (0.8, 0.66), (0.4, 0.8), (0.34, 0.92), (0.46, 1.0)],
    "jar": [(0, 0), (0.4, 0.01), (0.82, 0.14), (0.98, 0.42), (1.0, 0.68), (0.8, 0.86), (0.42, 0.92), (0.42, 0.98), (0.5, 1.0)],
}


def _ware(kind, R, H, wall=0.006, n=18):
    """One vessel, open, with an inside."""
    out = [(r * R, z * H) for r, z in WARES[kind]]
    k = max(i for i, (r, _) in enumerate(out) if r == max(q for q, _ in out))
    inner = [(max(r - wall, 0.004), z) for r, z in out[::-1][:len(out) - k]]
    deep = max(wall * 1.5, out[k][1] * 0.35)
    return lathe([*out, *inner, (inner[-1][0] * 0.7, deep), (0, deep * 0.9)], n)


def potter_wheel(c, rng):
    """A foot wheel: a heavy stone disc low down, spun by the feet, and on
    the same upright shaft a small head where the pot grows. The potter sits
    on the plank behind it (toward -y)."""
    H, R, rgb = c["height"], c["disc"], tuple(c["color"])
    parts = []
    disc = [(0, 0.09), (R * 0.93, 0.09), (R, 0.105), (R * 0.99, 0.158), (R * 0.95, 0.17), (0.05, 0.172), (0, 0.172)]
    V, F = lathe(disc, 40)
    V[:, :2] *= np.array([1 + 0.008 * math.sin(3 * math.atan2(y, x) + 1) for x, y, _ in V])[:, None]
    parts.append(_part((V, F), "basalt", (0.12, 0.12, 0.125)))
    parts.append(_part(lathe([(0, 0), (0.09, 0), (0.075, 0.055), (0.03, 0.06), (0, 0.06)], 14), "basalt", (0.1, 0.1, 0.105)))   # the stone it turns in
    parts.append(_part(lathe([(0, 0.05), (0.02, 0.055), (0.032, 0.09), (0.034, 0.3), (0.028, H - 0.03), (0, H - 0.03)], 12), "wood", _shade(rgb, 0.1, rng)))
    parts.append(_part(lathe([(0, H - 0.04), (c["head"] * 0.96, H - 0.04), (c["head"], H - 0.03), (c["head"], H - 0.006), (c["head"] * 0.97, H), (0, H)], 28), "wood", _shade(rgb, 0.1, rng)))
    W = R + 0.1
    for s in (-1, 1):                                      # the frame: two posts at each side
        for y, up in ((-R * 0.95, 0.5), (0.12, 0.65)):
            parts.append(_stick([(s * W, y, 0), (s * (W - 0.006), y, up * 0.55), (s * W, y, up)], [0.036, 0.034, 0.032], rng, _shade(rgb, 0.12, rng), 9))
        parts.append(_stick([(s * W, -R * 0.95 - 0.07, 0.49), (s * W, 0.2, 0.49)], 0.03, rng, _shade(rgb, 0.12, rng), 8))
    for y in (0.075, -0.075):                              # two bars hold the shaft upright between them
        parts.append(_stick([(-W - 0.06, y + 0.045, 0.625), (0, y * 0.72, 0.628), (W + 0.06, y + 0.045, 0.625)], 0.024, rng, _shade(rgb, 0.12, rng), 8))
    V, F = _plank(2 * W + 0.16, 0.24, 0.04, rng, 0.005)
    parts.append(_part((V + [0, -R * 0.95 + 0.02, 0.515], F), "wood", _shade(rgb, 0.12, rng)))
    clay = tuple(c["clay"])
    lump = lathe([(0, H), (0.085, H), (0.075, H + 0.012), (0.06, H + 0.02), (0, H + 0.02)], 20)
    V, F = _ware(c.get("ware", "cooking"), 0.095, 0.16, 0.009, 24)
    parts += [_part(lump, "terracotta", _shade(clay, 0.06, rng)), _part((V + [0, 0, H + 0.016], F), "terracotta", clay)]
    return parts


def clay_heap(c, rng):
    """Kneaded clay set down in a heap of lumps, a wet cloth over part of it."""
    L, W, H = c["size"]
    clay, parts = tuple(c["color"]), []
    n = 0
    for z, m, s in ((0.0, 9, 1.0), (0.3, 6, 0.72), (0.56, 3, 0.42)):
        for k in range(m):
            a = 2 * math.pi * (k + 0.5 * n) / m + rng.uniform(-0.2, 0.2)
            q = s * (0.62 if k % 3 else 0.2)
            B, G = _blob((L * 0.42 * rng.uniform(0.85, 1.1), W * 0.42 * rng.uniform(0.85, 1.1), H * 0.46 * rng.uniform(0.9, 1.1)), rng, 14, 9, 0.035)
            parts.append(_part((_rot(B, "z", rng.uniform(0, 180)) + [L / 2 * q * math.cos(a), W / 2 * q * math.sin(a), z * H], G), "terracotta", _shade(clay, 0.12, rng)))
        n += 1
    return _down(parts)


def clay_basin(c, rng):
    """A basin of rough stones plastered with clay, where dug clay is
    stirred in water and left to settle; water stands on it."""
    from .trades import stone_trough
    L, W, H = c["size"]
    parts = [(V, F, uv, "terracotta", tuple(c["rim"])) for V, F, uv, _, _ in stone_trough(c, rng)]
    n, m, z = 24, 18, H - c["deep"] * 0.45
    x1, y1 = L / 2 - c["wall"] * 1.05, W / 2 - c["wall"] * 1.05
    V, F = [], []
    for i in range(n + 1):
        for j in range(m + 1):
            x, y = 2 * i / n - 1, 2 * j / m - 1
            e = 1 / max(1.0, (abs(x) ** 7 + abs(y) ** 7) ** (1 / 7))
            V.append((x1 * x * e, y1 * y * e, z + 0.012 * math.sin(2.3 * x + 1) * math.cos(3.1 * y)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            F += [(a, a + m + 1, a + m + 2), (a, a + m + 2, a + 1)]
    parts.append(_part((np.array(V), np.array(F, np.int64)), "leather", tuple(c["slip"])))
    B = _stick([(L * 0.16, -W * 0.18, z - 0.05), (L * 0.3, W * 0.24, H + 0.12), (L * 0.42, W * 0.62, H + 0.36)], [0.017, 0.016, 0.014], rng, (0.33, 0.25, 0.16), 8)
    return _down([*parts, B])


def pot_board(c, rng):
    """A long board on three stones with rows of vessels drying on it."""
    L, W, up = c["length"], c["width"], c["up"]
    parts = []
    for x in (-L * 0.4, 0.0, L * 0.4):
        B, G = _blob((0.2, W * 0.8, up + 0.01), rng, 12, 8, 0.05)
        B[:, 2] = np.clip(B[:, 2] * 1.25 - 0.012, 0, up + 0.004)
        parts.append(_part((B + [x, 0, 0], G), "basalt", _shade((0.13, 0.13, 0.135), 0.2, rng)))
    V, F = _plank(L, W, 0.03, rng, 0.006)
    parts.append(_part((V + [0, 0, up], F), "wood", _shade(c["wood"], 0.12, rng)))
    parts += _rows(c, rng, L - 0.06, W, up + 0.029)
    return parts


def pot_rows(c, rng):
    """Vessels standing in rows on the ground, some stacked mouth down."""
    L, W = c["size"]
    return _rows(c, rng, L, W, 0.0)


def _rows(c, rng, L, W, z):
    kind, R, H = c["ware"], c["radius"], c["height"]
    gap = 2 * R * 1.07
    nx, ny = max(1, int(L / gap)), max(1, int((W + 0.02) / gap))
    parts = []
    for i in range(nx):
        for j in range(ny):
            if rng.random() < c.get("gaps", 0.08):
                continue
            k = rng.uniform(0.95, 1.03)
            x, y = (i - (nx - 1) / 2) * gap + rng.uniform(-0.01, 0.01) * R / 0.1, (j - (ny - 1) / 2) * gap + rng.uniform(-0.01, 0.01) * R / 0.1
            for t in range(rng.choice(c.get("high", [1]))):
                V, F = _ware(kind, R * k, H, c.get("wall", 0.006), 16)
                if c.get("nest"):                        # one inside the other
                    V = V + [0, 0, t * (c["nest"] - H - 0.001)]
                elif t % 2:                                # rim to rim, then foot to foot
                    V, F = V * [1, 1, -1] + [0, 0, H], F[:, ::-1]
                V = _rot(V, "z", rng.uniform(0, 360)) + [x, y, z + t * (H + 0.001)]
                parts.append(_part((V, F), "terracotta", _shade(tuple(c["color"]), c.get("variation", 0.12), rng)))
    return parts


# ------------------------------------------------------------ the tax farmer

def stone_table(c, rng):
    """A high table: a square-edged slab of soft limestone on one stout leg."""
    L, W, H, t = *c["size"], c["top"]
    rgb = tuple(c["color"])
    leg = lathe([(0, 0), (0.17, 0), (0.17, 0.05), (0.13, 0.075), (0.115, 0.12), (0.095, H * 0.5), (0.115, H - t - 0.1), (0.15, H - t - 0.06), (0.16, H - t), (0, H - t)], 24)
    top = [_box(L, W, t * 0.62, z0=H - t * 0.62), _box(L - 0.05, W - 0.05, t * 0.4, z0=H - t)]
    return [_part(leg, "chalkstone", _shade(rgb, 0.05, rng)), _part(merge(*top), "chalkstone", _shade(rgb, 0.05, rng))]


def round_table(c, rng):
    """A low round stone top on three curved wooden legs, set by a couch."""
    R, H, t = c["radius"], c["height"], c["top"]
    parts = [_part(lathe([(0, H - t), (R * 0.92, H - t), (R, H - t * 0.6), (R, H - 0.004), (R * 0.97, H), (R * 0.9, H - 0.004), (0, H - 0.004)], 36), "chalkstone", tuple(c["color"]))]
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), math.sin(a)])
        P = [(*(d * R * q), z) for q, z in ((0.92, 0.0), (0.8, H * 0.12), (0.62, H * 0.45), (0.72, H * 0.8), (0.66, H - t + 0.004))]
        parts.append(_stick(P, [0.022, 0.016, 0.017, 0.022, 0.026], rng, _shade(c["wood"], 0.08, rng), 9))
    parts.append(_part(tube([(R * 0.62 * math.cos(q), R * 0.62 * math.sin(q), H * 0.45) for q in np.linspace(0, 2 * math.pi, 25)], 0.008, 6), "wood", _shade(c["wood"], 0.08, rng)))
    return _down(parts)


def couch(c, rng):
    """A dining couch along x: turned legs, a corded frame, a mattress and
    a cushion at the +x end to lean on."""
    L, W, H = c["size"]
    rgb, parts = tuple(c["wood"]), []
    turn = [(0, 0), (0.022, 0), (0.03, 0.03), (0.02, 0.06), (0.034, 0.1), (0.038, 0.15), (0.022, 0.19), (0.036, 0.23), (0.036, H), (0, H)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            V, F = lathe(turn, 14)
            parts.append(_part((V + [sx * (L / 2 - 0.045), sy * (W / 2 - 0.045), 0], F), "wood", _shade(rgb, 0.08, rng)))
    for s in (-1, 1):
        parts.append(_part(_box(L - 0.16, 0.045, 0.07, cy=s * (W / 2 - 0.045), z0=H - 0.085), "wood", _shade(rgb, 0.08, rng)))
        parts.append(_part(_box(0.045, W - 0.16, 0.07, cx=s * (L / 2 - 0.045), z0=H - 0.085), "wood", _shade(rgb, 0.08, rng)))

    def pad(l, w, h, n=20, m=10):
        """A stuffed cushion: a soft-edged box."""
        V, F = lathe([(0, 0), (0.7, 0.0), (0.93, 0.16), (1.0, 0.5), (0.93, 0.84), (0.7, 0.98), (0.35, 1.0), (0, 1.0)], 40)
        a = np.arctan2(V[:, 1], V[:, 0])
        e = (np.abs(np.cos(a)) ** 8 + np.abs(np.sin(a)) ** 8) ** (-1 / 8)
        V[:, 0] *= e * l / 2
        V[:, 1] *= e * w / 2
        V[:, 2] = V[:, 2] * h * (1 + 0.05 * np.sin(5 * V[:, 0] / l * 3 + 1) * (V[:, 2] > 0.5))
        return V, F
    V, F = pad(L - 0.02, W - 0.02, 0.11)
    parts.append(_part((V + [0, 0, H - 0.02], F), "linen", _shade(tuple(c["cloth"]), 0.05, rng)))
    V, F = pad(0.24, W * 0.78, 0.17)
    parts.append(_part((_rot(V, "y", -14) + [L / 2 - 0.19, 0, H + 0.075], F), "wool", _shade(tuple(c["cushion"]), 0.05, rng)))
    n = 14                                                   # a cover folded over the foot
    P = np.array([[(-L * 0.3 + x, y * (W / 2 + 0.012), H + 0.102 - (0.2 * max(0, abs(y) - 0.93) / 0.07) + 0.004 * math.sin(20 * x + 3 * y)) for y in (-1.0, -0.975, -0.93, -0.5, 0, 0.5, 0.93, 0.975, 1.0)]
                  for x in np.linspace(-0.22, 0.22, n)])
    parts.append(_part(household._sheet(P, 0.012), "wool", tuple(c["cover"])))
    return parts


def writing_things(c, rng):
    """On a table: a pair of waxed tablets laid open, a stylus, a reed pen
    in its ink pot, a roll of papyrus and slips for receipts."""
    rgb, parts = tuple(c["wood"]), []
    for s in (-1, 1):
        x = -0.12 + s * 0.077
        parts.append(_part(merge(_box(0.15, 0.2, 0.007, cx=x), _box(0.15, 0.016, 0.004, cx=x, cy=0.092, z0=0.007), _box(0.15, 0.016, 0.004, cx=x, cy=-0.092, z0=0.007),
                                 _box(0.014, 0.168, 0.004, cx=x - 0.068, z0=0.007), _box(0.014, 0.168, 0.004, cx=x + 0.068, z0=0.007)), "wood", _shade(rgb, 0.08, rng)))
        parts.append(_part(_box(0.122, 0.168, 0.002, cx=x, z0=0.0068), "leather", (0.045, 0.03, 0.022)))
    for y in (-0.05, 0.05):
        parts.append(_part(tube([(-0.12 + 0.009 * math.cos(q), y, 0.006 + 0.008 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 11)], 0.0014, 4), "twine"))
    parts.append(_part(tube([(-0.09, -0.125, 0.004), (-0.02, -0.118, 0.004), (0.02, -0.114, 0.004)], [0.0015, 0.0032, 0.0036], 6), "bronze"))
    V, F = lathe([(0, 0), (0.024, 0), (0.028, 0.02), (0.024, 0.04), (0.013, 0.044), (0.011, 0.04), (0.011, 0.02), (0, 0.02)], 16)
    parts.append(_part((V + [0.13, 0.08, 0], F), "terracotta", (0.36, 0.24, 0.17)))
    parts.append(_part(tube([(0.128, 0.081, 0.022), (0.15, 0.1, 0.09), (0.17, 0.117, 0.15)], [0.002, 0.003, 0.0032], 6), "reed", (0.5, 0.42, 0.26)))
    papyrus = (0.62, 0.54, 0.38)
    a = np.linspace(0, 7 * math.pi, 64)                      # the roll, wound; its loose end lies flat
    r = 0.006 + 0.012 * a / a[-1]
    sec = [(ri * math.cos(q), 0.0185 + ri * math.sin(q)) for ri, q in zip(r, a)]
    P = np.array([[(0.14 + (0.0), y, 0.0) for _ in sec] for y in np.linspace(-0.13, 0.05, 4)], float)
    P[:, :, 0] = 0.15 + np.array([q[0] for q in sec])
    P[:, :, 2] = np.array([q[1] for q in sec]) + 0.001
    parts.append(_part(household._sheet(P, 0.0011), "reed", papyrus))
    for k in range(4):
        V, F = _box(0.05, 0.075, 0.0012)
        parts.append(_part((_rot(V, "z", rng.uniform(-14, 14)) + [0.06 + 0.004 * k, -0.02 + 0.003 * k, 0.0013 * k], F), "reed", _shade(papyrus, 0.08, rng)))
    return _down(parts)


def balance(c, rng):
    """Scales on a wooden stand: a bronze beam with two hanging pans, lead
    weights beside them and coins in one pan."""
    H, L, rgb = c["height"], c["beam"], tuple(c["wood"])
    parts = [_part(_plank(0.2, 0.13, 0.024, rng, 0.001), "wood", _shade(rgb, 0.08, rng)),
             _stick([(0, 0.045, 0.02), (0, 0.045, H * 0.7), (0, 0.04, H + 0.03), (0, 0.0, H + 0.045), (0, -0.012, H + 0.03)], [0.012, 0.01, 0.009, 0.007, 0.005], rng, _shade(rgb, 0.08, rng), 8)]
    tip = c["tip"]
    end = lambda s: np.array([s * L / 2, -0.012, H - s * tip])
    parts.append(_part(tube([end(-1), (0, -0.012, H + 0.004), end(1)], [0.0026, 0.0048, 0.0026], 7), "bronze"))
    parts.append(_part(tube([(0, -0.012, H + 0.036), (0, -0.012, H)], 0.002, 5), "bronze"))
    for s in (-1, 1):
        e, R, dz = end(s), c["pan"], H * 0.62
        V, F = lathe([(0, 0), (R * 0.6, 0.004), (R, 0.018), (R * 0.985, 0.0195), (R * 0.58, 0.0065), (0, 0.003)], 24)
        z = e[2] - dz
        parts.append(_part((V + [e[0], e[1], z], F), "bronze"))
        for k in range(3):
            a = math.radians(90 + 120 * k)
            parts.append(_part(tube([e, (e[0] + R * 0.97 * math.cos(a), e[1] + R * 0.97 * math.sin(a), z + 0.018)], 0.0009, 4), "twine"))
        for k in range(5 if s > 0 else 1):
            V, F = lathe([(0, 0), (0.0095, 0), (0.0095, 0.002), (0, 0.002)], 12) if s > 0 else _box(0.026, 0.026, 0.012)
            a, q = 2.4 * k, 0.011 * (k > 0)
            parts.append(_part((V + [e[0] + q * math.cos(a), e[1] + q * math.sin(a), z + 0.0045 + 0.0019 * k], F), "bronze" if s > 0 else "lead"))
    for k, q in enumerate((0.034, 0.028, 0.022)):
        parts.append(_part((lambda VF: (VF[0] + [-0.055 + 0.045 * k, -0.04, 0.0238], VF[1]))(_box(q, q, q * 0.42)), "lead"))
    return parts


def coin_box(c, rng):
    """A small open wooden box, half full of coins, with a few beside it."""
    L, W, H, t, rgb = *c["size"], 0.009, tuple(c["wood"])
    walls = [_box(L, W, t), _box(L, t, H, cy=W / 2 - t / 2), _box(L, t, H, cy=-W / 2 + t / 2), _box(t, W - 2 * t, H, cx=L / 2 - t / 2), _box(t, W - 2 * t, H, cx=-L / 2 + t / 2)]
    parts = [_part(merge(*walls), "wood", rgb)]
    fill = []
    for k in range(c["coins"]):
        r = rng.uniform(0.007, 0.011)
        V, F = lathe([(0, 0), (r, 0), (r, 0.0018), (0, 0.0018)], 9)
        V = _rot(_rot(V, "x", rng.uniform(-28, 28)), "z", rng.uniform(0, 360))
        fill.append((V + [rng.uniform(-1, 1) * (L / 2 - t - 0.013), rng.uniform(-1, 1) * (W / 2 - t - 0.013), t + 0.004 + H * 0.5 * (k / c["coins"])], F))
    parts.append(_part(_box(L - 2 * t, W - 2 * t, H * 0.46, z0=t), "bronze"))
    parts.append(_part(merge(*fill), "bronze"))
    loose = [(lambda VF: (VF[0] + [L / 2 + 0.025 + 0.02 * (k % 3), -0.02 + 0.021 * (k // 3), 0], VF[1]))(lathe([(0, 0), (0.009, 0), (0.009, 0.0018), (0, 0.0018)], 10)) for k in range(5)]
    parts.append(_part(merge(*loose), "bronze"))
    return parts


def strongbox(c, rng):
    """A chest of thick boards bound with iron straps, a hasp in front (+y)."""
    L, W, H, rgb = *c["size"], tuple(c["wood"])
    t, parts = 0.03, []
    for k in range(3):
        h = (H - 0.05) / 3
        parts.append(_part(_box(L, W, h - 0.002, z0=0.02 + k * h), "wood", _shade(rgb, 0.1, rng)))
    parts.append(_part(_box(L + 0.03, W + 0.03, 0.035, z0=H - 0.032), "wood", _shade(rgb, 0.1, rng)))
    for sx in (-1, 1):
        parts.append(_part(_box(0.07, W, 0.022, cx=sx * (L / 2 - 0.05)), "wood", _shade(rgb, 0.1, rng)))
    for x in (-L * 0.33, 0.0, L * 0.33):
        parts.append(_part(merge(_box(0.035, 0.004, H - 0.05, cx=x, cy=W / 2 + 0.002, z0=0.02), _box(0.035, W + 0.036, 0.004, cx=x, z0=H + 0.002),
                                 _box(0.035, 0.004, 0.05, cx=x, cy=W / 2 + 0.0165, z0=H - 0.046)), "iron"))
        for z in np.linspace(0.06, H - 0.09, 4):
            V, F = lathe([(0, 0), (0.008, 0), (0.005, 0.005), (0, 0.006)], 7)
            parts.append(_part((_rot(V, "x", -90) + [x, W / 2 + 0.004, z], F), "iron"))
    parts.append(_part(_box(0.075, 0.008, 0.085, cy=W / 2 + 0.006, z0=H - 0.15), "iron"))
    return parts


def bale(c, rng):
    """Goods sewn up in sacking and corded for the road."""
    L, W, H = c["size"]
    V, F = lathe([(0, 0), (0.75, 0.0), (0.95, 0.1), (1.0, 0.5), (0.95, 0.9), (0.75, 0.99), (0.4, 1.0), (0, 1.0)], 44)
    a = np.arctan2(V[:, 1], V[:, 0])
    e = (np.abs(np.cos(a)) ** 7 + np.abs(np.sin(a)) ** 7) ** (-1 / 7)
    x, y, z = V[:, 0] * e * L / 2, V[:, 1] * e * W / 2, V[:, 2] * H
    ph = rng.uniform(0, 6)
    swell = 1 + 0.03 * np.sin(6 * x / L * 3 + ph) + 0.02 * np.sin(9 * y / W * 2 + 2 * ph)
    parts = [_part((np.column_stack([x * swell, y * swell, z]), F), "sacking", _shade(tuple(c["color"]), 0.1, rng))]
    for k in (-0.28, 0.28):                                  # cords round it both ways
        q = L * k
        parts.append((*rope([(q, yy * W, zz * H) for yy, zz in ((-0.5, 0.0), (-0.518, 0.14), (-0.528, 0.5), (-0.53, 0.86), (-0.44, 1.005), (0, 1.02), (0.44, 1.005), (0.53, 0.86), (0.528, 0.5), (0.518, 0.14), (0.5, 0.0))], 0.0065, 5), "palm_rope", household.GREY))
    parts.append((*rope([(xx * L, 0.02, zz * H) for xx, zz in ((-0.5, 0.0), (-0.518, 0.14), (-0.528, 0.5), (-0.53, 0.86), (-0.44, 1.01), (0, 1.03), (0.44, 1.01), (0.53, 0.86), (0.528, 0.5), (0.518, 0.14), (0.5, 0.0))], 0.0065, 5), "palm_rope", household.GREY))
    return _down(parts)


def lampstand(c, rng):
    """A slender wooden stand on three feet with a clay lamp on its plate."""
    H, rgb = c["height"], tuple(c["wood"])
    parts = [_part(lathe([(0, 0.1), (0.02, 0.1), (0.028, 0.14), (0.016, 0.2), (0.013, H * 0.5), (0.02, H * 0.55), (0.012, H * 0.62), (0.013, H - 0.06), (0.03, H - 0.03), (0.085, H - 0.014), (0.088, H), (0, H - 0.003)], 16), "wood", rgb)]
    for k in range(3):
        a = math.radians(30 + 120 * k)
        parts.append(_stick([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.125), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.1), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.0)], [0.014, 0.013, 0.012], rng, rgb, 8))
    V, F = lathe([(0, 0), (0.026, 0), (0.037, 0.013), (0.034, 0.024), (0.012, 0.028), (0.009, 0.024), (0, 0.022)], 18)
    B, G = _turned(lathe([(0, 0), (0.012, 0.0), (0.0105, 0.03), (0.006, 0.031), (0, 0.026)], 10), "y", 82, (0.026, 0, 0.0135))
    parts += [_part((V + [0, 0, H - 0.003], F), "terracotta", (0.5, 0.34, 0.22)), _part((B + [0, 0, H - 0.003], G), "terracotta", (0.42, 0.28, 0.18))]
    return _down(parts)


def scroll_basket(c, rng):
    """A tall round basket with papyrus rolls standing in it."""
    from . import props
    q = c["basket"]
    (V, F, uv), (V2, F2, uv2) = props.basket(q, rng)
    parts = [(V, F, uv, "palm_plait", household.GREY), (V2, F2, uv2, "palm_rope", household.GREY)]
    for k in range(c["rolls"]):
        s, a = math.sqrt((k + 0.5) / c["rolls"]) * 0.78, 2.399963 * k
        r, h = rng.uniform(0.015, 0.022), rng.uniform(0.24, 0.3)
        V, F = lathe([(0, 0), (r, 0), (r, h), (r * 0.72, h - 0.001), (r * 0.7, h - 0.008), (r * 0.42, h - 0.001), (r * 0.3, h - 0.01), (0, h - 0.01)], 14)
        lean = 7 * s
        V = _rot(_rot(V, "y", lean), "z", math.degrees(a)) + [q["base"] * s * math.cos(a) * 0.86, q["base"] * s * math.sin(a) * 0.86, q["wall"] + 0.004]
        parts.append(_part((V, F), "reed", _shade((0.6, 0.52, 0.37), 0.12, rng)))
    return parts


household.MODELS.update({f.__name__: f for f in (potter_wheel, clay_heap, clay_basin, pot_board, pot_rows, stone_table, round_table, couch, writing_things, balance,
                                                 coin_box, strongbox, bale, lampstand, scroll_basket)})
