"""Things of the Greek homes and the two big houses at Magdala: cistern
mouths, tall shipping jars, sunk store jars, a loom-side basket set, and the
sculptor's statues, slabs and blocks. Built as in roman.py; importing this
module adds them to household.MODELS. Sources and guesses: DECISIONS.md, D258."""

import math

import numpy as np

from . import household
from .crafts import _dressed
from .household import _part, _rot
from .props import _box, lathe, merge, tube
from .roman import _curve, fish_sauce_jars
from .roofs import _shade
from .trades import _down, _stick


def _stone(c):
    return c.get("mat", "basalt_worn"), tuple(c.get("color", (0.45, 0.45, 0.46)))


def cistern_head(c, rng):
    """The mouth of a cistern: a ring cut from one stone, rope grooves worn
    into its inner edge, closed with a wooden lid that has a handle."""
    R, r, H = c["radius"], c["mouth"], c["height"]
    mat, rgb = _stone(c)
    V, F = lathe([(r, 0), (R * 1.06, 0), (R * 1.08, H * 0.12), (R, H * 0.2), (R * 0.97, H * 0.8), (R, H * 0.93), (R * 0.96, H), (r + 0.02, H), (r, H - 0.02), (r, 0)], 40)
    a = np.arctan2(V[:, 1], V[:, 0])
    rad, top = np.hypot(V[:, 0], V[:, 1]), V[:, 2] > H * 0.9
    for g in (0.6, 1.5, 3.9):
        d = np.abs((a - g + math.pi) % (2 * math.pi) - math.pi) * rad
        V[:, 2] -= np.where(top & (rad < r + 0.05), 0.018 * np.clip(1 - d / 0.05, 0, 1), 0)
    parts = [_part((V, F), mat, rgb)]
    n, lid, z = 5, r * 0.97, H - 0.055
    for k in range(n):                                    # boards cut to a round
        x0, x1 = -lid + 2 * lid * k / n + 0.002, -lid + 2 * lid * (k + 1) / n - 0.002
        X = np.linspace(x0, x1, 5)
        up, t = [(x, math.sqrt(max(lid * lid - x * x, 1e-4))) for x in X], 0.03
        P = up + [(x, -y) for x, y in up[::-1]]
        m = len(P)
        V = np.array([(x, y, z + q * t) for q in (0, 1) for x, y in P])
        F = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        parts.append(_part((V, F), "wood", _shade(tuple(c["wood"]), 0.14, rng)))
    parts.append(_part(_box(lid * 1.5, 0.055, 0.028, z0=z + 0.03), "wood", _shade(tuple(c["wood"]), 0.1, rng)))
    parts.append(_part(tube(_curve([(-0.06, 0, z + 0.055), (-0.05, 0, z + 0.095), (0.05, 0, z + 0.095), (0.06, 0, z + 0.055)]), 0.008, 8), "twine"))
    return parts


def amphora_row(c, rng):
    """Tall shipping jars standing in a rack (roman.fish_sauce_jars, other sizes)."""
    return fish_sauce_jars(c, rng)


def pithos(c, rng):
    """A big store jar sunk into the floor up to its shoulder, with a stone lid."""
    R, H, rgb = c["radius"], c["height"], tuple(c["color"])
    body = lathe([(R * 0.96, 0), (R, H * 0.16), (R * 0.9, H * 0.5), (R * 0.68, H * 0.8), (R * 0.62, H * 0.86), (R * 0.74, H * 0.92), (R * 0.76, H), (R * 0.56, H), (R * 0.54, H * 0.9), (0, H * 0.9)], 40)
    parts = [_part(body, "terracotta", rgb)]
    for z in (0.34, 0.6):
        rr = R * (0.99 if z < 0.4 else 0.875)
        parts.append(_part(tube([(rr * math.cos(a), rr * math.sin(a), H * z) for a in np.linspace(0, 2 * math.pi, 41)], 0.014, 6), "terracotta", rgb))
    if c.get("lid", True):
        mat, s = _stone(c)
        V, F = lathe([(0, H + 0.002), (R * 0.7, H + 0.002), (R * 0.72, H + 0.02), (R * 0.69, H + 0.05), (0, H + 0.056)], 22)
        V[:, 0] *= 1 + 0.03 * np.sin(3 * np.arctan2(V[:, 1], V[:, 0]))
        parts.append(_part((V, F), mat, s))
    return parts


def draped_statue(c, rng):
    """A standing figure wrapped in a cloak, of the kind set up for honored
    citizens, on its own low plinth. Front +y. "rough": still in the block
    below this share of its height."""
    H, (mat, rgb) = c["height"], _stone(c)
    N, M = 56, 84
    zs = np.linspace(0, 1, M)
    wx = np.interp(zs, [0, .03, .25, .45, .56, .68, .76, .815, .835, .85], [.150, .152, .138, .150, .148, .158, .165, .118, .050, .044]) * H
    wy = np.interp(zs, [0, .03, .25, .45, .56, .68, .76, .815, .835, .85], [.108, .108, .098, .104, .100, .104, .098, .078, .046, .044]) * H
    sway = 0.012 * H * np.sin(zs * 5.2)
    f = [rng.uniform(0, 6) for _ in range(5)]
    V, F = [], []
    for j, z in enumerate(zs):
        for k in range(N):
            a = 2 * math.pi * k / N
            low = np.clip((0.56 - z) / 0.5, 0, 1)              # long upright folds below, slanting ones across the chest
            fold = 0.0105 * H * low * abs(math.sin(8.5 * a + f[0] + 0.5 * math.sin(3 * z + f[1]))) ** 0.7
            slant = 0.0085 * H * np.clip((z - 0.36) / 0.12, 0, 1) * np.clip((0.82 - z) / 0.05, 0, 1) * abs(math.sin(25 * z + 2.3 * math.cos(a - 0.5) + f[2])) ** 0.8
            r = 1 + (fold + slant - 0.006 * H) / (wx[j] + 1e-6)
            hem = 0.0
            V.append((wx[j] * r * math.cos(a) + sway[j], wy[j] * r * math.sin(a), (z - hem) * H))
    for j in range(M - 1):
        for k in range(N):
            a, b = j * N + k, j * N + (k + 1) % N
            F.append((a, b, b + N, a + N))
    F += [tuple(range(N))[::-1], tuple((M - 1) * N + k for k in range(N))]
    body = [(np.array(V), F)]
    roll = [(-.150, .055, .46), (-.06, .112, .50), (.04, .116, .58), (.115, .075, .70), (.135, .0, .775), (.09, -.07, .80)]      # the cloak's rolled edge, hip to shoulder
    body.append(tube(_curve([(x * H + 0.01 * H, y * H, z * H) for x, y, z in roll], 8), 0.02 * H, 10))
    arm = [(-.145, .0, .755), (-.172, .02, .64), (-.135, .085, .565), (-.03, .125, .60)]                                          # one arm held in the cloak
    body.append(tube(_curve([(x * H, y * H, z * H) for x, y, z in arm], 8), 0.034 * H, 14))
    hz, hr = 0.915 * H, 0.062 * H
    head = lathe([(0, -1.12), (.34, -1.08), (.62, -.82), (.78, -.45), (.84, 0), (.86, .3), (.78, .68), (.52, .95), (0, 1.06)], 36)
    HV = head[0] * [hr * 1.0, hr * 1.14, hr * 1.12]
    face = np.clip(HV[:, 1] / hr, 0, 2)
    x, z = HV[:, 0] / hr, HV[:, 2] / hr
    HV[:, 1] += hr * face * (0.22 * np.exp(-(x / .13) ** 2 - ((z + .12) / .2) ** 2) - 0.10 * np.exp(-((np.abs(x) - .33) / .17) ** 2 - ((z - .1) / .1) ** 2)
                             + 0.05 * np.exp(-(x / .25) ** 2 - ((z + .5) / .08) ** 2) + 0.08 * np.exp(-(x / .3) ** 2 - ((z + .85) / .15) ** 2))
    curl = (HV[:, 2] > hr * .42) | ((HV[:, 1] < -.05 * hr) & (HV[:, 2] > -hr * .55))
    q = np.arctan2(HV[:, 1], HV[:, 0])
    HV *= (1 + np.where(curl, 0.06 + 0.035 * np.sin(13 * q + 9 * z), 0))[:, None]
    body.append((HV + [sway[-1], 0.004 * H, hz], head[1]))
    for s in (-1, 1):                                       # toes under the hem
        foot = household._blob((0.06 * H, 0.10 * H, 0.03 * H), rng)
        body.append((foot[0] + [s * 0.055 * H, 0.10 * H, 0.014 * H], foot[1]))
    base = 0.07 * H
    parts = [_part((VV + [0, 0, base], FF), mat, rgb) for VV, FF in body]
    parts.append(_part(_dressed(0.36 * H, 0.29 * H, base + 0.004, rng, 0.008, 0.002), mat, rgb))
    if c.get("rough"):
        k = c["rough"] * H
        parts.append(_part(_dressed(0.39 * H, 0.33 * H, k, rng, 0.03, 0.016, 0.06), mat, tuple(0.93 * q for q in rgb)))
    return parts


def grave_slab(c, rng):
    """An upright slab with a small gable and a sunk, still empty field."""
    W, T, H = c["size"]
    mat, rgb = _stone(c)
    parts = [_part(_dressed(W, T, H * 0.84, rng, 0.006, 0.002), mat, rgb)]
    a = W * 0.56
    V = np.array([(x, y, z) for y in (-T * 0.6, T * 0.6) for x, z in ((-a, H * 0.84), (a, H * 0.84), (a, H * 0.875), (0, H), (-a, H * 0.875))])
    F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), *[(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)]]
    parts.append(_part((V, F), mat, rgb))
    for s in (-1, 1):
        parts.append(_part(_box(0.05, 0.022, H * 0.56, cx=s * (W / 2 - 0.05), cy=T / 2 + 0.008, z0=H * 0.2), mat, rgb))
    for z in (H * 0.18, H * 0.76):
        parts.append(_part(_box(W - 0.05, 0.022, 0.045, cy=T / 2 + 0.008, z0=z), mat, rgb))
    return parts


def column_head(c, rng):
    """A plain Doric head, finished and set down to wait for its cart."""
    r, (mat, rgb) = c["radius"], _stone(c)
    V, F = _dressed(r * 2.4, r * 2.4, r * .42, rng, .008, .002)
    return [_part(lathe([(0, 0), (r * .78, 0), (r * .8, .01), (r * .8, r * .3), (r * .86, r * .34), (r * 1.12, r * .7), (r * 1.1, r * .78), (0, r * .78)], 44), mat, rgb),
            _part((V + [0, 0, r * .77], F), mat, rgb)]


def small_altar(c, rng):
    """A knee-high altar for the court: a block with a base, a cap and a
    hollow on top, dark from burnt offerings."""
    W, H = c["size"]
    mat, rgb = _stone(c)
    up = lambda VF, z: (VF[0] + [0, 0, z], VF[1])
    return [_part(_dressed(W * 1.25, W * 1.25, H * .14, rng, .01, .003), mat, rgb), _part(up(_dressed(W, W, H * .68, rng, .006, .002), H * .135), mat, rgb),
            _part(up(_dressed(W * 1.22, W * 1.22, H * .14, rng, .012, .003), H * .81), mat, rgb),
            _part(up(lathe([(0, 0), (W * .36, 0), (W * .4, .025), (W * .33, .028), (0, .012)], 24), H * .945), mat, tuple(.35 * q for q in rgb)), _part(up(lathe([(0, 0), (W * .3, .004), (W * .12, .016), (0, .018)], 14), H * .958), "ash")]


def medicine_case(c, rng):
    """The physician's flat case standing open, with phials and instruments."""
    L, W, H = c["size"]
    rgb = tuple(c["wood"])
    b = 0.012
    parts = [_part(_box(L, W, b), "wood", rgb)]
    for s in (-1, 1):
        parts += [_part(_box(L, b, H, cy=s * (W - b) / 2), "wood", _shade(rgb, .08, rng)), _part(_box(b, W - 2 * b, H, cx=s * (L - b) / 2), "wood", _shade(rgb, .08, rng))]
    for k in range(4):
        x = -L / 2 + L * (k + .7) / 6.5
        parts.append(_part((lambda VF: (VF[0] + [x, W * .2, b], VF[1]))(lathe([(0, 0), (.014, 0), (.019, .02), (.016, .05), (.008, .062), (.008, .076), (.013, .08), (0, .08)], 16)), "terracotta", _shade((.5, .32, .2), .2, rng)))
    for k in range(6):
        y = -W * .36 + k * W * .085
        parts.append(_part(tube([(-L * .36, y, b + .006), (L * .1, y, b + .006), (L * (.2 + .02 * (k % 3)), y, b + .007)], .0032 + .0006 * (k % 2), 7), "bronze"))
    lid = _rot(_box(L, H * .5, W, z0=0)[0], "x", 14)
    parts.append(_part((lid + [0, -W / 2 - .02, .002], _box(L, H * .5, W, z0=0)[1]), "wood", _shade(rgb, .08, rng)))
    return _down(parts)


def drawing_board(c, rng):
    """A whitened board with the plan of a house drawn on it in ink."""
    L, H = c["size"]
    parts = [_part(_box(L, H, .014), "wood", tuple(c["wood"])), _part(_box(L - .03, H - .03, .002, z0=.0138), "plaster", (.75, .72, .64))]
    ink, w, h = [], L * .74, H * .74
    line = lambda x0, y0, x1, y1: ink.append(_box(abs(x1 - x0) + .003, abs(y1 - y0) + .003, .0008, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, z0=.0157))
    for x in (-.5, -.1, .5):
        line(x * w, -.5 * h, x * w, .5 * h)
    for y in (-.5, .1, .5):
        line(-.5 * w, y * h, .5 * w, y * h)
    for k in range(4):
        line((.02 + .12 * k) * w, -.1 * h, (.05 + .12 * k) * w, -.1 * h)
    parts.append(_part(merge(*ink), "leather", (.03, .024, .02)))
    return parts


household.MODELS.update({f.__name__: f for f in (
    cistern_head, amphora_row, pithos, draped_statue, grave_slab, column_head, small_altar, medicine_case, drawing_board)})
