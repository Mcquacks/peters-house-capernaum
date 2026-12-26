"""Things of a Roman officer's house, first made for the centurion's: his
armor on a stand, vine staff, folding stool, silver cups, the cupboard shrine,
jars of fish sauce, and the horse's saddle, bridle and brush. Built as in
callings.py; importing this module adds them to household.MODELS.

Sizes and shapes after finds and tombstones are listed in DECISIONS.md, D247."""

import math

import numpy as np

from . import household
from .household import _part, _rot, _sheet, _turned
from .props import _box, lathe, merge, tube
from .roofs import _shade
from .trades import _down, _stick


def _oval(profile, n, ky, at=(0, 0, 0)):
    """A turned shape pressed flat across y."""
    V, F = lathe(profile, n)
    return V * [1, ky, 1] + np.array(at, float), F


def _curve(P, n=4):
    """A smooth path through the points of P."""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in [*out, P[-1]]]


def silver_cup(c, rng):
    """A two-handled drinking cup on a low foot."""
    H, R, w = c["height"], c["radius"], 0.0022
    V = lathe([(0, 0), (R * 0.5, 0), (R * 0.52, 0.004), (R * 0.3, 0.012), (R * 0.32, H * 0.2), (R * 0.72, H * 0.27), (R * 0.95, H * 0.45), (R * 0.97, H * 0.85), (R, H),
               (R - w, H), (R * 0.97 - w, H * 0.85), (R * 0.95 - w, H * 0.46), (R * 0.7, H * 0.3), (0, H * 0.27)], 32)
    parts = [_part(V, "silver")]
    for s in (-1, 1):
        parts.append(_part(tube(_curve([(s * R * 0.96, 0, H * 0.86), (s * R * 1.3, 0, H * 0.9), (s * R * 1.48, 0, H * 0.72), (s * R * 1.3, 0, H * 0.52), (s * R * 0.93, 0, H * 0.46)]), 0.0032, 7), "silver"))
        parts.append(_part(_box(R * 0.55, 0.013, 0.0028, cx=s * R * 1.22, z0=H * 0.9), "silver"))      # the thumb plate
    return parts


def bronze_jug(c, rng):
    """A round-bellied bronze jug with a high handle."""
    H, R = c["height"], c["radius"]
    parts = [_part(lathe([(0, 0), (R * 0.55, 0), (R * 0.58, 0.008), (R * 0.9, H * 0.2), (R, H * 0.38), (R * 0.82, H * 0.58), (R * 0.42, H * 0.76), (R * 0.38, H * 0.88), (R * 0.56, H), (R * 0.51, H),
                          (R * 0.33, H * 0.87), (R * 0.36, H * 0.75), (0, H * 0.72)], 30), "bronze")]
    parts.append(_part(tube(_curve([(R * 0.5, 0, H * 0.99), (R * 0.75, 0, H * 1.1), (R * 1.12, 0, H * 0.98), (R * 1.22, 0, H * 0.76), (R * 0.9, 0, H * 0.5)], 5), 0.0062, 8), "bronze"))
    return parts


def folding_stool(c, rng):
    """An iron camp stool: two crossed frames that turn on a bolt, and a
    leather seat slung between their upper bars."""
    L, W, H = c["size"]
    r, parts = 0.008, []
    for q, s in ((0, 1), (1, -1)):
        x = lambda e: e * s * L / 2
        y = W / 2 - 0.012 - 0.018 * q
        for t in (-1, 1):
            parts.append(_part(tube([(x(-1), t * y, r), (0, t * y, H / 2), (x(1), t * y, H - 0.02)], r, 8), "iron"))
        parts.append(_part(tube([(x(-1), -y, r), (x(-1), y, r)], r, 8), "iron"))
        parts.append(_part(tube([(x(1), -y, H - 0.02), (x(1), y, H - 0.02)], r, 8), "iron"))
    for t in (-1, 1):
        V, F = _turned(lathe([(0, 0), (0.017, 0), (0.017, 0.006), (0.008, 0.012), (0, 0.013)], 14), "x", -90 * t, (0, t * (W / 2 - 0.004), H / 2))
        parts.append(_part((V, F), "bronze"))
    seat = [(-L / 2 + 0.012, -0.045), (-L / 2 - 0.011, -0.022), (-L / 2 - 0.002, -0.007)]
    seat += [(u * L / 2 * 0.95, -0.007 - 0.04 * (1 - u * u)) for u in np.linspace(-1, 1, 13)]
    seat += [(L / 2 + 0.002, -0.007), (L / 2 + 0.011, -0.022), (L / 2 - 0.012, -0.045)]
    P = np.array([[(a, y, H + b) for a, b in seat] for y in np.linspace(-W / 2 + 0.05, W / 2 - 0.05, 7)])
    parts.append(_part(_sheet(P, 0.004), "leather", tuple(c["leather"])))
    return _down(parts)


def vine_staff(c, rng):
    """The centurion's stick of vine wood, knotted where shoots were cut."""
    L, P, R = c["length"], [], []
    for i, t in enumerate(np.linspace(0, 1, 25)):
        P.append((0.008 * math.sin(5.1 * t + 1), 0.007 * math.sin(7.3 * t), t * L))
        R.append((0.0105 + 0.003 * t) * (1.32 if i % 4 == 2 else 1.0))
    R[-1] = R[-2] = 0.017
    return [_stick(P, R, rng, tuple(c["color"]), 10)]


def armor_stand(c, rng):
    """A post with a crossbar wearing the officer's kit: a mail shirt, the
    harness of medals over it, the helmet with its crest set crosswise, the
    belt with the sword, and the greaves leaning at the foot. Front is +y."""
    rgb, parts = tuple(c["wood"]), []
    parts.append(_part(merge(_box(0.5, 0.075, 0.045), _box(0.075, 0.42, 0.045, z0=0.002)), "wood", _shade(rgb, 0.08, rng)))
    parts.append(_stick([(0, 0, 0.03), (0, 0, 0.8), (0, 0, 1.55)], 0.026, rng, _shade(rgb, 0.08, rng), 10))
    parts.append(_stick([(-0.14, 0, 1.33), (0, 0, 1.345), (0.14, 0, 1.33)], 0.022, rng, _shade(rgb, 0.08, rng), 9))
    ky = 0.62                                                # the mail: a body, hanging loose, and two short sleeves
    body = [(0.215, 0.62), (0.222, 0.625), (0.21, 0.8), (0.19, 0.98), (0.205, 1.15), (0.215, 1.27), (0.185, 1.37), (0.1, 1.425), (0.085, 1.43), (0.08, 1.42), (0.17, 1.35), (0.195, 1.2), (0.178, 0.98), (0.2, 0.8), (0.207, 0.62)]
    V, F = lathe(body, 48, closed=True)
    a = np.arctan2(V[:, 1], V[:, 0])
    low = np.clip((1.0 - V[:, 2]) / 0.38, 0, 1)
    V[:, :2] *= (1 + 0.05 * low * np.sin(9 * a + 1))[:, None]
    V[:, 1] *= ky
    parts.append(_part((V, F), "mail"))
    for s in (-1, 1):
        ring = lathe([(0.075, 0), (0.088, 0.0), (0.095, 0.12), (0.088, 0.2), (0.075, 0.2)], 24, closed=True)
        parts.append(_part(_turned((ring[0] * [1, 0.8, 1], ring[1]), "y", -s * 28, (s * 0.255, 0, 1.13)), "mail"))
    front = lambda x, z: ky * math.sqrt(max(0.02, np.interp(z, [0.98, 1.15, 1.27, 1.37], [0.19, 0.205, 0.215, 0.185]) ** 2 - x * x)) + 0.006
    strap = tuple(c["leather"])                              # the harness, and the medals where straps cross
    lines = [[(x, z) for z in np.linspace(1.01, 1.36, 9)] for x in (-0.11, 0.0, 0.11)] + [[(x, z) for x in np.linspace(-0.13, 0.13, 9)] for z in (1.05, 1.17, 1.29)]
    for ln in lines:
        flat = ln[0][0] == ln[-1][0]
        P = np.array([[(x + (e if flat else 0), front(x + (e if flat else 0), z + (0 if flat else e)), z + (0 if flat else e)) for e in (-0.009, 0, 0.009)] for x, z in ln])
        parts.append(_part(_sheet(P, 0.004), "leather", strap))
    for x in (-0.11, 0.0, 0.11):
        for z in (1.05, 1.17, 1.29):
            disc = lathe([(0, 0), (0.031, 0), (0.031, 0.004), (0.026, 0.006), (0.022, 0.004), (0.014, 0.005), (0.008, 0.011), (0, 0.013)], 22)
            yaw = -math.degrees(math.atan2(x * ky * ky, max(front(x, z), 0.05)))
            V = _rot(_rot(disc[0], "x", -90), "z", yaw) + [x, front(x, z) + 0.002, z]
            parts.append(_part((V, disc[1]), "silver"))
    ring = [(0.197 * math.cos(q), 0.197 * ky * math.sin(q), 0.965 + 0.004 * math.sin(3 * q)) for q in np.linspace(0, 2 * math.pi, 49)]
    P = np.array([[(x * k, y * k, z + dz) for dz, k in ((-0.02, 1.03), (0, 1.03), (0.02, 1.03))] for x, y, z in ring])
    parts.append(_part(_sheet(P, 0.005), "leather", strap))
    for q in np.radians(np.arange(35, 146, 13.7)):
        V, F = _box(0.034, 0.004, 0.032)
        parts.append(_part((_rot(V, "z", math.degrees(math.atan2(ky * math.sin(q), math.cos(q) * ky * ky)) - 90) + [0.205 * math.cos(q), 0.209 * ky * math.sin(q), 0.949], F), "bronze"))
    x, y = -0.255, 0.02                                      # the sword in its scabbard, at the left side
    parts.append(_part(merge(_box(0.052, 0.022, 0.5, cx=x, cy=y, z0=0.44), _box(0.034, 0.018, 0.045, cx=x, cy=y, z0=0.4)), "leather", strap))
    parts.append(_part(merge(_box(0.058, 0.027, 0.022, cx=x, cy=y, z0=0.9), _box(0.058, 0.027, 0.014, cx=x, cy=y, z0=0.8), _box(0.04, 0.024, 0.02, cx=x, cy=y, z0=0.395)), "bronze"))
    V, F = lathe([(0, 0), (0.03, 0.0), (0.032, 0.014), (0.015, 0.022), (0.013, 0.06), (0.015, 0.1), (0.027, 0.118), (0.027, 0.136), (0.012, 0.15), (0, 0.152)], 16)
    parts.append(_part((V * [1, 0.75, 1] + [x, y, 0.922], F), "wood", _shade(rgb, 0.1, rng)))
    parts.append(_part(tube([(x + 0.02, y, 0.86), (-0.2, 0.05, 0.95)], 0.006, 6), "leather", strap))
    z0 = 1.5                                                 # the helmet, its neck guard behind and cheek guards hanging
    parts.append(_part(_oval([(0.102, 0), (0.108, 0.002), (0.112, 0.03), (0.108, 0.08), (0.08, 0.135), (0.035, 0.16), (0, 0.164), (0, 0.158), (0.034, 0.154), (0.077, 0.13), (0.104, 0.078), (0.107, 0.03)], 36, 1.16, (0, 0, z0)), "bronze"))
    P = np.array([[(r * math.sin(q), -1.16 * 0.108 * math.cos(q) - (r - 0.108) * math.cos(q), z0 + 0.004 - (r - 0.108) * 0.45) for r in (0.106, 0.135, 0.165)] for q in np.linspace(-1.15, 1.15, 17)])
    parts.append(_part(_sheet(P, 0.0025), "bronze"))
    parts.append(_part(tube([(0.118 * math.sin(q), 1.16 * 0.118 * math.cos(q), z0 + 0.035) for q in np.linspace(-1.0, 1.0, 13)], 0.0045, 7), "bronze"))
    for s in (-1, 1):
        P = np.array([[(s * (0.107 - 0.012 * t), 0.028 + 0.035 * u * (1 - 0.35 * t) + 0.022 * t, z0 + 0.006 - 0.125 * t) for u in (-1, -0.4, 0.3, 1)] for t in np.linspace(0, 1, 7)])
        parts.append(_part(_sheet(P, 0.0025), "bronze"))
    parts.append(_part(merge(_box(0.012, 0.012, 0.03, z0=z0 + 0.15), _box(0.12, 0.022, 0.02, z0=z0 + 0.174)), "wood", _shade(rgb, 0.08, rng)))
    hair = tuple(c["crest"])                                 # the crest runs from ear to ear
    for k in range(3):
        out = [(x, z) for x, z in ((math.sin(q) * 0.1, math.cos(q) * 0.1) for q in np.linspace(-1.75, 1.75, 29))]
        P = np.array([[(x * f, (k - 1) * 0.011 + 0.002 * math.sin(40 * x + 9 * f), z0 + 0.09 + z * f + 0.004 * math.sin(60 * x + k)) for f in (1.0, 1.25, 1.5, 1.72 + 0.03 * math.sin(31 * x + 2 * k))] for x, z in out])
        parts.append(_part(_sheet(P, 0.01), "wool", _shade(hair, 0.12, rng)))
    for s in (-1, 1):                                        # greaves, set down against the foot
        P = np.array([[((0.043 + 0.014 * math.sin(math.pi * t)) * math.sin(q), (0.043 + 0.014 * math.sin(math.pi * t)) * math.cos(q) * (1.25 if abs(q) < 0.2 else 1.05), 0.41 * t) for q in np.linspace(-1.45, 1.45, 13)] for t in np.linspace(0, 1, 9)])
        V, F = _sheet(P, 0.0025)
        parts.append(_part((_rot(V, "x", 9) + [s * 0.115, 0.16, 0.05], F), "bronze"))
    return _down(parts)


def horned_saddle(c, rng):
    """A riding saddle of the cavalry: a padded leather seat along x with
    four horns that hold the rider, girth straps hanging; no stirrups."""
    L, W, H = c["size"]
    rgb, parts = tuple(c["leather"]), []
    A = np.linspace(-1, 1, 21)
    dip = lambda u: 0.035 * u * u                            # raised at both ends
    def spot(u, a, up=0.0):
        g = a * 1.2
        return np.array([u * L / 2, W / 2 * math.sin(g) / math.sin(1.2), H * (math.cos(g) - math.cos(1.2)) / (1 - math.cos(1.2)) + dip(u) + up])
    P = np.array([[spot(u, a) for a in A] for u in np.linspace(-1, 1, 15)])
    parts.append(_part(_sheet(P, 0.03), "leather", rgb))
    P = np.array([[spot(u * 0.72, a * 0.42, 0.016 + 0.018 * (1 - u ** 4) * (1 - a ** 4)) for a in A] for u in np.linspace(-1, 1, 13)])
    parts.append(_part(_sheet(P, 0.012), "leather", _shade(rgb, 0.1, rng)))
    for u, a, out, back, h in ((0.8, 0.42, 34, -14, 0.15), (0.8, -0.42, -34, -14, 0.15), (-0.8, 0.36, 7, 10, 0.17), (-0.8, -0.36, -7, 10, 0.17)):
        V, F = lathe([(0, -0.02), (0.068, -0.02), (0.062, h * 0.2), (0.052, h * 0.6), (0.046, h * 0.82), (0.03, h * 0.96), (0, h)], 18)
        V = V * [0.62, 1.0, 1.0]
        V = _rot(_rot(V, "x", -out), "y", back) + spot(u, a, 0.005)
        parts.append(_part((V, F), "leather", _shade(rgb, 0.08, rng)))
    for s in (-1, 1):
        for u in (-0.45, 0.45):
            p, q = spot(u, s * 0.8, 0.018), spot(u, s, 0.012)
            P = np.array([[(x + e, y, z) for e in (-0.014, 0, 0.014)] for x, y, z in (p, q, q + [0, s * 0.012, -0.05], q + [0.008, s * 0.006, -c["straps"]])])
            parts.append(_part(_sheet(P, 0.004), "leather", _shade(rgb, 0.12, rng)))
            V, F = lathe([(0.012, 0), (0.017, 0), (0.017, 0.004), (0.012, 0.004)], 14, closed=True)
            parts.append(_part((_rot(V, "x", 90) + q + [0, s * 0.018, -0.05], F), "bronze"))
    return _down(parts)


def bridle(c, rng):
    """Head straps, reins and an iron snaffle, hung in a loop from a peg."""
    rgb, parts = tuple(c["leather"]), []
    for k, (w, l) in enumerate(((0.075, 0.42), (0.055, 0.3), (0.1, 0.62))):
        y = 0.012 + 0.009 * k
        P = [(w * math.sin(q) * (1 - 0.35 * math.cos(q)), y + 0.004 * math.sin(3 * q + k), -l * (1 - math.cos(q)) / 2) for q in np.linspace(0, 2 * math.pi, 33)]
        parts.append(_part(tube(P, 0.0055, 6), "leather", _shade(rgb, 0.12, rng)))
    z = -0.42
    parts.append(_part(tube([(-0.062, 0.012, z), (-0.02, 0.016, z - 0.004), (0, 0.014, z + 0.003), (0.02, 0.016, z - 0.004), (0.062, 0.012, z)], 0.005, 8), "iron"))
    for s in (-1, 1):
        parts.append(_part(tube([(s * 0.066 + 0.024 * math.cos(q), 0.012, z + 0.024 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 19)], 0.0036, 7), "iron"))
    lift = max(p[0][:, 2].max() for p in parts)
    return [(p[0] - [0, 0, lift], *p[1:]) for p in parts]


def horse_brush(c, rng):
    """A block of wood set with bristles."""
    parts = [_part(_oval([(0, 0.028), (0.075, 0.028), (0.08, 0.036), (0.074, 0.05), (0.03, 0.058), (0, 0.058)], 26, 0.48), "wood", tuple(c["color"]))]
    tufts = []
    for i in range(23):
        for j in range(11):
            x, y = (i - 11) * 0.0066 + 0.0033 * (j % 2), (j - 5) * 0.0064
            if (x / 0.073) ** 2 + (y / 0.035) ** 2 < 1:
                tufts.append(tube([(x, y, 0.03), (x * 1.08 + rng.uniform(-0.002, 0.002), y * 1.14 + rng.uniform(-0.002, 0.002), rng.uniform(0, 0.002))], [0.0021, 0.0025], 4))
    parts.append(_part(merge(*tufts), "wool", (0.1, 0.07, 0.045)))
    return _down(parts)


def horse_hairs(c, rng):
    """A few long horse hairs on the floor."""
    parts = []
    for _ in range(c["count"]):
        x, y, a = rng.uniform(-0.09, 0.09), rng.uniform(-0.06, 0.06), rng.uniform(0, 6.3)
        P, bend = [], rng.uniform(-5, 5)
        for t in np.linspace(0, 1, 12):
            P.append((x, y, 0.001))
            x, y, a = x + 0.017 * math.cos(a), y + 0.017 * math.sin(a), a + bend * 0.07
        parts.append(_part(tube(P, 0.0009, 4), "wool", (0.055, 0.035, 0.02)))
    return _down(parts)


def plain_table(c, rng):
    """A plain wooden table: three boards on four square legs with rails."""
    L, W, H, t = *c["size"], c["top"]
    rgb, parts = tuple(c["wood"]), []
    for k in range(3):
        parts.append(_part(_box(L + rng.uniform(-0.006, 0.006), W / 3 - 0.003, t, cy=(k - 1) * W / 3, z0=H - t), "wood", _shade(rgb, 0.12, rng)))
    x, y, q = L / 2 - 0.07, W / 2 - 0.055, 0.055
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_part(_box(q, q, H - t, cx=sx * x, cy=sy * y), "wood", _shade(rgb, 0.1, rng)))
        parts.append(_part(_box(0.026, 2 * y - q, 0.08, cx=sx * x, z0=H - t - 0.08), "wood", _shade(rgb, 0.1, rng)))
        parts.append(_part(_box(2 * x - q, 0.026, 0.08, cy=sx * y, z0=H - t - 0.08), "wood", _shade(rgb, 0.1, rng)))
    parts.append(_part(_box(2 * x - q, 0.03, 0.045, cy=-y, z0=0.14), "wood", _shade(rgb, 0.1, rng)))
    return parts


def coin_handful(c, rng):
    """A handful of coins, dropped in a small heap."""
    out = []
    for k in range(c["count"]):
        r, q, d = rng.uniform(0.0085, 0.0105), 2.4 * k, 0.0115 * math.sqrt(k)
        out.append((lambda VF: (_rot(VF[0], "x", rng.uniform(-9, 9) * (k < 5)) + [d * math.cos(q), d * math.sin(q), 0.0022 * max(0, 5 - k)], VF[1]))(lathe([(0, 0), (r, 0), (r, 0.0018), (0, 0.0018)], 12)))
    return _down([_part(merge(*out), "silver")])


def fish_sauce_jars(c, rng):
    """Shipping jars with pointed feet standing in a wooden rack along x."""
    H, R, n, rgb = c["height"], c["radius"], c["count"], tuple(c["wood"])
    gap, parts = 2 * R + 0.045, []
    L, W, z = gap * n + 0.05, 2 * R + 0.09, H * 0.42
    for s in (-1, 1):
        for q in (-1, 1):
            parts.append(_part(_box(0.045, 0.045, z + 0.03, cx=s * (L / 2), cy=q * W / 2), "wood", _shade(rgb, 0.1, rng)))
        for zz in (0.09, z - 0.03):
            parts.append(_part(_box(L, 0.03, 0.05, cy=s * W / 2, z0=zz), "wood", _shade(rgb, 0.1, rng)))
            parts.append(_part(_box(0.03, W, 0.05, cx=s * L / 2, z0=zz), "wood", _shade(rgb, 0.1, rng)))
    parts.append(_part(_box(L, 0.13, 0.025, z0=0.045), "wood", _shade(rgb, 0.1, rng)))
    for k in range(n):
        clay = _shade(tuple(c["clay"]), 0.09, rng)
        x, turn = (k - (n - 1) / 2) * gap, rng.uniform(-20, 20)
        body = lathe([(0, 0), (0.024, 0), (0.028, 0.05), (0.036, H * 0.16), (R * 0.75, H * 0.28), (R, H * 0.42), (R * 0.95, H * 0.56), (R * 0.7, H * 0.68), (0.062, H * 0.77), (0.056, H * 0.92), (0.082, H * 0.965), (0.085, H), (0.05, H), (0.05, H - 0.012), (0, H - 0.012)], 28)
        jar = [_part(body, "terracotta", clay)]
        for s in (-1, 1):
            jar.append(_part(tube(_curve([(s * 0.055, 0, H * 0.92), (s * 0.11, 0, H * 0.915), (s * 0.122, 0, H * 0.84), (s * R * 0.68, 0, H * 0.67)]), 0.015, 8), "terracotta", clay))
        jar.append(_part(lathe([(0, H - 0.013), (0.05, H - 0.013), (0.047, H + 0.006), (0, H + 0.01)], 18), "plaster", (0.6, 0.56, 0.48)))
        parts += [(_rot(p[0], "z", turn) + [x, 0, 0.068], *p[1:]) for p in jar]
    return _down(parts)


def cupboard_shrine(c, rng):
    """The shrine of the household gods as a wooden cupboard: below, two
    plain doors; above, a little temple front with columns, a gable and
    closed leaves, so that no images show. Front is +y."""
    L, W, H = c["size"]
    rgb, parts = tuple(c["wood"]), []
    tone = lambda: _shade(rgb, 0.07, rng)
    base, step, eave = H * 0.5, 0.05, H * 0.86
    parts.append(_part(_box(L, W, base - 0.03, z0=0.0), "wood", tone()))
    parts.append(_part(_box(L + 0.05, W + 0.05, 0.03, z0=base - 0.03), "wood", tone()))
    for s in (-1, 1):
        parts.append(_part(_box(L * 0.42, 0.012, base - 0.13, cx=s * L * 0.22, cy=W / 2 + 0.004, z0=0.05), "wood", tone()))
        parts.append(_part(_box(L * 0.27, 0.01, base - 0.25, cx=s * L * 0.22, cy=W / 2 + 0.012, z0=0.11), "wood", tone()))
        parts.append(_part(lathe([(0.011, 0), (0.014, 0.003), (0.011, 0.006), (0.008, 0.003)], 16, closed=True), "bronze"))
        V = _rot(parts[-1][0], "x", -90) + [s * 0.035, W / 2 + 0.012, base * 0.5]
        parts[-1] = (V, *parts[-1][1:])
    back = W / 2 - 0.07                                      # the temple stands back behind its columns
    parts.append(_part(_box(L - 0.04, back + W / 2 - 0.01, eave - base, cy=(back - W / 2) / 2 + 0.005, z0=base), "wood", tone()))
    for s in (-1, 1):
        parts.append(_part(_box(L * 0.34, 0.012, eave - base - 0.09, cx=s * L * 0.175, cy=back + 0.002, z0=base + 0.035), "wood", tone()))
        parts.append(_part(_box(L * 0.22, 0.008, eave - base - 0.18, cx=s * L * 0.175, cy=back + 0.011, z0=base + 0.08), "wood", tone()))
        h = eave - base
        V, F = lathe([(0, 0), (0.026, 0), (0.026, 0.012), (0.019, 0.022), (0.017, 0.035), (0.0145, h * 0.84), (0.018, h * 0.86), (0.024, h * 0.94), (0.028, h * 0.955), (0.028, h), (0, h)], 18)
        parts.append(_part((V + [s * (L / 2 - 0.035), W / 2 - 0.03, base], F), "wood", tone()))
    parts.append(_part(_box(L + 0.02, W + 0.02, step, z0=eave), "wood", tone()))
    top = np.array([(-L / 2 - 0.02, eave + step), (L / 2 + 0.02, eave + step), (0, H)])
    V = np.array([(x, y, z) for y in (-W / 2, W / 2 - 0.004) for x, z in top])
    parts.append(_part((V, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), "wood", tone()))
    for s in (-1, 1):                                        # sloping cornices along the gable
        P = np.array([[(s * x, y, z + 0.004) for y in (-W / 2 - 0.012, W / 2 + 0.014)] for x, z in ((L / 2 + 0.035, eave + step - 0.006), (0, H))])
        parts.append(_part(_sheet(P, 0.018), "wood", tone()))
    return _down(parts)


def incense_bowl(c, rng):
    """A small footed clay bowl with ash and a few grains of incense."""
    parts = [_part(lathe([(0, 0), (0.032, 0), (0.034, 0.008), (0.018, 0.02), (0.02, 0.035), (0.05, 0.052), (0.062, 0.078), (0.057, 0.078), (0.045, 0.057), (0, 0.052)], 24), "terracotta", tuple(c["color"])),
             _part(lathe([(0, 0.055), (0.046, 0.06), (0.03, 0.066), (0, 0.069)], 18), "ash")]
    return parts


def roster_board(c, rng):
    """A whitened board for leaning on a table: the duty roster in ink."""
    L, H = c["size"]
    parts = [_part(_box(L, 0.012, H), "wood", tuple(c["wood"])), _part(_box(L - 0.03, 0.002, H - 0.03, cy=0.0068, z0=0.015), "plaster", (0.75, 0.72, 0.64))]
    ink = []
    for i in range(int((H - 0.08) / 0.024)):
        z, x = H - 0.05 - 0.024 * i, -L / 2 + 0.035
        for col in range(3):
            w = rng.uniform(0.045, 0.075) * L / 0.36
            ink.append(_box(w, 0.0008, 0.0045, cx=x + w / 2, cy=0.0081, z0=z))
            x += L * 0.3
    parts.append(_part(merge(*ink), "leather", (0.03, 0.024, 0.02)))
    return parts


household.MODELS.update({f.__name__: f for f in (
    silver_cup, bronze_jug, folding_stool, vine_staff, armor_stand, horned_saddle, bridle, horse_brush, horse_hairs,
    coin_handful, fish_sauce_jars, cupboard_shrine, incense_bowl, roster_board, plain_table)})
