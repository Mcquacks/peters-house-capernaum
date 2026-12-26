"""Carts and barrows. x forward (the way they are pulled), y to the left, z: 0
the ground, x 0 under the axle. Sizes and what they rest on: SOURCES.md."""

import math

import numpy as np

from buildings.parts import bar, cloth_roof, plank, turned, woven
from house.roofs import _shade
from shapely.geometry import Polygon

from .boats import HULL, board, cord, lashing, straw, sweep
from .kit import Craft, about, at, lean, lowest, settle

IRON = (0.12, 0.1, 0.09)
TRACK = 1.4                                                                # wheel to wheel, the usual rut


def lathe_y(m, prof, seg, mat, rgb, smooth=True):
    """Turned about the y axis: profile [(radius, y)]."""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = [(r * math.cos(q), y, r * math.sin(q)) for r, y in prof for q in a]
    n = len(prof)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
    m.add(V, F, mat, rgb, smooth)


def spoked_wheel(c, R=0.5, spokes=10, rgb=(0.4, 0.29, 0.18), name="wheel", broken=False, out=1):
    """Turned hub, spokes let into bent felloes, an iron tire. Pivot at its center; it turns about y."""
    p = c.part(name, note="turns about Y" if not broken else "a broken wheel: one felloe and three spokes gone, the tire sprung")
    m, rng = p.m, p.rng
    w, h = 0.055, 0.07                                                     # felloe
    r0 = R - 0.013 - h
    lathe_y(m, [(0.045, -0.2), (0.062, -0.2), (0.068, -0.17), (0.068, -0.12), (0.082, -0.09), (0.086, 0), (0.082, 0.09), (0.068, 0.12), (0.066, 0.17), (0.06, 0.2), (0.045, 0.2), (0.045, 0.06)], 28, HULL, rgb)
    for y in (-0.165, 0.165, -0.1, 0.1):
        lathe_y(m, [(0.066, y - 0.013), (0.0755 if abs(y) > 0.12 else 0.085, y - 0.012), (0.0755 if abs(y) > 0.12 else 0.085, y + 0.012), (0.066, y + 0.013)], 28, "iron", IRON)
    lost = (6, 7, 8) if broken else ()
    for i in range(spokes):
        a = 2 * math.pi * (i + 0.5) / spokes
        u = np.array([math.cos(a), 0, math.sin(a)])
        e = r0 + 0.02 if i not in lost else rng.uniform(0.13, 0.2)
        n = max(3, int(e / 0.06))
        bar(m, [u * q for q in np.linspace(0.07, e, n)], np.interp(np.linspace(0, 1, n), [0, 0.25, 0.7, 1], [0.024, 0.018, 0.017, 0.02]), rng, rgb, HULL, 8)
    k = spokes // 2                                                        # each felloe spans two spokes
    for i in range(k):
        if broken and i == 3:
            continue
        A = np.linspace(2 * math.pi * i / k + 0.006, 2 * math.pi * (i + 1) / k - 0.006, 13)
        sweep(m, [((r0 + h / 2) * math.cos(a), 0, (r0 + h / 2) * math.sin(a)) for a in A], (0, 1.0, 0), w, h, HULL, _shade(rgb, 0.12, rng))
    A = np.linspace(0, 2 * math.pi, 73) if not broken else np.linspace(2 * math.pi * 4 / k - 0.12, 2 * math.pi * (3 / k + 1) + 0.1, 66)
    bend = lambda a: 1.0 if not broken else 1.0 + 0.1 * max(0, 1 - (a - A[0]) / 0.5) ** 2 + 0.06 * max(0, 1 - (A[-1] - a) / 0.5) ** 2
    s = [((R - 0.0065) * bend(a) * math.cos(a), 0, (R - 0.0065) * bend(a) * math.sin(a)) for a in A]
    sweep(m, s, (0, 1.0, 0), 0.042, 0.013, "iron", IRON)
    for i in range(k * 3):
        a = 2 * math.pi * (i + 0.5) / (k * 3)
        if not broken or not (2 * math.pi * 3 / k < a < 2 * math.pi * 4 / k):
            u = np.array([math.cos(a), 0, math.sin(a)])
            bar(m, [u * (R - 0.004), u * (R + 0.003)], [0.009, 0.007], rng, IRON, "iron", 6)
    disc(p, R, 0.03)
    return p


def disc(p, R, w):
    p.lump([(R * math.cos(a), y, R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False) for y in (-w, w)], "wheel")


def solid_wheel(c, R=0.45, t=0.075, rgb=(0.36, 0.28, 0.19), name="wheel", broken=False, square=0.0):
    """Three thick planks pegged edge to edge, held by two cross battens. square: half width of the square eye of an axle that turns with the wheel."""
    p = c.part(name, note="turns about Y" if not broken else "a broken wheel: one outer plank split away")
    m, rng = p.m, p.rng
    cuts = [-R, -R * 0.36, R * 0.4, R]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if broken and i == 2:
            continue
        a, b = a + (0.002 if i else 0), b - (0.002 if i < 2 else 0)
        X = np.linspace(a, b, 15)
        H = np.sqrt(np.maximum(0, R * R - X * X)) * (1 + np.array([rng.uniform(-0.004, 0.004) for _ in X]))
        ring = np.array([*zip(X, -H), *zip(X[::-1], H[::-1])])
        if broken and i == 1:
            ring[ring[:, 0] > b - 0.01] -= [0.0, 0]
        n = len(ring)
        in_ = ring * 0.985
        V = np.concatenate([np.c_[in_[:, 0], np.full(n, -t / 2), in_[:, 1]], np.c_[ring[:, 0], np.full(n, -t / 2 + 0.012), ring[:, 1]], np.c_[ring[:, 0], np.full(n, t / 2 - 0.012), ring[:, 1]], np.c_[in_[:, 0], np.full(n, t / 2), in_[:, 1]]])
        F = [(j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q) for j in range(3) for q in range(n)]
        F = [f[::-1] for f in F] + [tuple(range(n)), tuple(range(3 * n, 4 * n))[::-1]]
        m.add(V, F, HULL, _shade(rgb, 0.16, rng))
    for z in (-0.5, 0.5):
        e = R * 0.82 if not broken else R * 0.5
        for y in (-1, 1):
            plank(m, (-R * 0.78, y * (t / 2 + 0.014), z * R), (e, y * (t / 2 + 0.014), z * R), 0.075, 0.03, rng, rgb, HULL, up=(0, 1, 0))
            for x in np.linspace(-R * 0.68, e - 0.05, 5):
                bar(m, [(x, y * (t / 2 + 0.026), z * R), (x, y * (t / 2 + 0.034), z * R)], [0.009, 0.006], rng, IRON, "iron", 6)
    s = square or 0.0
    if s:                                                                  # raised eye round the axle
        for y in (-1, 1):
            board_y(m, [(-0.11, -0.11), (0.11, -0.11), (0.11, 0.11), (-0.11, 0.11)], y * t / 2, y * (t / 2 + 0.03), HULL, _shade(rgb, 0.1, rng))
    else:
        lathe_y(m, [(0.034, -t / 2 - 0.05), (0.07, -t / 2 - 0.05), (0.078, -t / 2), (0.078, t / 2), (0.07, t / 2 + 0.05), (0.034, t / 2 + 0.05)], 22, HULL, rgb)
    disc(p, R, t / 2)
    return p


def board_y(m, P, y0, y1, mat, rgb):
    P = np.asarray(P, float)
    n = len(P)
    a, b = min(y0, y1), max(y0, y1)
    V = np.concatenate([np.c_[P[:, 0], np.full(n, a), P[:, 1]], np.c_[P[:, 0], np.full(n, b), P[:, 1]]])
    m.add(V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(n + i, n + (i + 1) % n, (i + 1) % n, i) for i in range(n)], mat, rgb)


def bed(p, x0, x1, w, z, rgb, n=None, across=False, t=0.032):
    """The cart's floor; its top at z."""
    L = x1 - x0
    n = n or round((L if across else w) / 0.19)
    for i in range(n):
        if across:
            x = x0 + L * (i + 0.5) / n
            plank(p.m, (x, -w / 2 - p.rng.uniform(0, 0.015), z - t / 2), (x, w / 2 + p.rng.uniform(0, 0.015), z - t / 2), L / n - 0.006, t, p.rng, _shade(rgb, 0.1, p.rng), HULL)
        else:
            y = -w / 2 + w * (i + 0.5) / n
            plank(p.m, (x0, y, z - t / 2), (x1, y, z - t / 2), w / n - 0.006, t, p.rng, _shade(rgb, 0.1, p.rng), HULL)
    p.box(x0, x1, -w / 2, w / 2, z - 0.1, z, "bed")


def side_board(c, name, L, h, rgb, posts=(-0.75, 0.0, 0.75), note="lifts off; pivot at its foot"):
    """A low side of two boards on stakes that stand in sockets. Along x, foot at z 0."""
    p = c.part(name, note=note)
    for i in range(2):
        z = h * (i + 0.5) / 2
        plank(p.m, (-L / 2, 0, z), (L / 2, 0, z), h / 2 - 0.008, 0.024, p.rng, rgb, HULL, up=(0, 1, 0))
    for x in posts:
        plank(p.m, (x, -0.03, -0.1), (x, -0.03, h + 0.05), 0.045, 0.036, p.rng, rgb, HULL, up=(0, 1, 0))
        for z in (h * 0.25, h * 0.75):
            bar(p.m, [(x, 0.01, z), (x, 0.017, z)], [0.008, 0.006], p.rng, IRON, "iron", 6)
    p.box(-L / 2, L / 2, -0.05, 0.015, 0, h, "side")


def flow(P, n=6):
    """A smooth line through the points P."""
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = [P[0]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n + 1)[1:]:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def strap(m, P, w=0.045, t=0.007, side=(0, 0, 1.0), rgb=(0.3, 0.19, 0.11)):
    sweep(m, flow(P), side, w, t, "hide", rgb, True)


def light_cart(key="cart1"):
    c = Craft(key, "Light cart")
    rgb = (0.42, 0.31, 0.2)
    R, zb, W, L = 0.5, 0.74, 1.2, 1.8
    p = c.part("body", note="bed, axle and shafts; pivot on the ground under the axle")
    m, rng = p.m, p.rng
    bed(p, -L / 2, L / 2, W, zb, rgb)
    for s in (1, -1):                                                      # each side beam runs on forward as a shaft
        P = [(-L / 2 - 0.12, s * 0.44, zb - 0.075), (0, s * 0.44, zb - 0.075), (L / 2 + 0.05, s * 0.43, zb - 0.07), (1.35, s * 0.37, zb - 0.02), (1.9, s * 0.335, zb + 0.06), (2.55, s * 0.325, zb + 0.1)]
        t = np.linspace(0, 1, 26)
        Q = np.array([np.interp(t, np.linspace(0, 1, 6), [q[i] for q in P]) for i in range(3)]).T
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        Q[0], Q[-1] = P[0], P[-1]
        r = np.linspace(0.085, 0.05, 26)
        sweep(m, Q, (0, 1.0, 0), r, r, HULL, _shade(rgb, 0.08, rng))
        for a, b in ((0, 12), (12, 18), (18, 25)):
            p.beam(Q[a], Q[b], 0.035, "shaft")
        lashing(m, Q[24], Q[25] - Q[23], 0.035, 3, 0.006)
        bar(m, [(2.42, s * 0.325, zb + 0.09), (2.42, s * 0.325, zb + 0.2)], [0.013, 0.011], rng, rgb, HULL, 7)       # the peg the harness hangs from
    for x in (-L / 2 + 0.06, L / 2 - 0.06, 1.18):                          # cross pieces
        y = 0.62 if abs(x) < 1 else 0.40
        plank(m, (x, -y, zb - 0.06), (x, y, zb - 0.06), 0.07, 0.05, rng, rgb, HULL)
        p.beam((x, -y, zb - 0.06), (x, y, zb - 0.06), 0.04, "cross piece")
    plank(m, (0, -0.52, zb - 0.165), (0, 0.52, zb - 0.165), 0.1, 0.1, rng, rgb, HULL)      # bolster and axle
    plank(m, (0, -0.5, R), (0, 0.5, R), 0.1, 0.1, rng, rgb, HULL)
    for s in (1, -1):
        bar(m, [(0, s * 0.48, R), (0, s * 0.95, R)], [0.047, 0.036], rng, rgb, HULL, 14)
        bar(m, [(0, s * 0.915, R + 0.075), (0, s * 0.915, R - 0.075)], [0.013, 0.009], rng, IRON, "iron", 7)          # linchpin
        for y in (0.3,):
            lashing(m, (0, s * y, R + 0.035), (0, 1, 0), 0.105, 4, 0.009)
    p.beam((0, -0.95, R), (0, 0.95, R), 0.05, "axle")
    spoked_wheel(c, R, rgb=(0.4, 0.29, 0.18))
    spoked_wheel(c, R, rgb=(0.4, 0.29, 0.18), name="wheel_broken", broken=True)
    side_board(c, "side_left", L - 0.04, 0.32, rgb)
    side_board(c, "side_end", W - 0.1, 0.32, rgb, posts=(-0.42, 0.42))
    q = c.part("prop", note="a forked stick that holds the shafts level when no animal is in them")
    bar(q.m, [(0, 0, 0), (0, 0, 0.72)], [0.022, 0.02], q.rng, (0.34, 0.27, 0.19), "stick", 8, 0.008)
    for s in (1, -1):
        bar(q.m, [(0, 0, 0.7), (0, s * 0.05, 0.84)], [0.019, 0.013], q.rng, (0.34, 0.27, 0.19), "stick", 7)
    q.beam((0, 0, 0), (0, 0, 0.8), 0.025, "prop")
    h = c.part("harness_donkey", note="breast strap, back pad and belly band for one donkey; pivot on the ground below the back pad; fit it to your donkey")
    zt, zw = zb + 0.09, 1.02                                               # where it meets the shafts; top of the back
    arch = [(0.0, y, z) for y, z in ((-0.325, zt), (-0.29, zt + 0.06), (-0.2, zw - 0.04), (0, zw), (0.2, zw - 0.04), (0.29, zt + 0.06), (0.325, zt))]
    strap(h.m, arch, 0.07, 0.009, (1.0, 0, 0))
    strap(h.m, [(0, y, z) for y, z in ((-0.29, zt + 0.03), (-0.26, 0.62), (-0.14, 0.5), (0, 0.47), (0.14, 0.5), (0.26, 0.62), (0.29, zt + 0.03))], 0.04, 0.006, (1.0, 0, 0))
    a = np.linspace(-math.pi / 2, math.pi / 2, 15)
    strap(h.m, [(0.0, -0.315, zt), *[(0.27 + 0.3 * math.cos(q), 0.27 * math.sin(q), zt - 0.02) for q in a], (0.0, 0.315, zt)], 0.07, 0.009)
    strap(h.m, [(0.3 + 0.13, -0.235, zt), (0.3, -0.16, zw + 0.06), (0.26, 0, zw + 0.13), (0.3, 0.16, zw + 0.06), (0.43, 0.235, zt)], 0.035, 0.006, (1.0, 0, 0))
    for y in np.linspace(-0.13, 0.13, 3):
        plank(h.m, (-0.12, y, zw + 0.012), (0.12, y, zw + 0.012), 0.1, 0.022, h.rng, (0.4, 0.32, 0.22), "sackcloth", up=(0, y * -2, 1))
    loads(c, zb, L, W, ("sacks", "jars", "fish", "bundles"))
    wheels = [("wheel", at(0, s * TRACK / 2, R, rz=0 if s > 0 else 180)) for s in (1, -1)]
    sides = [("side_left", at(0, W / 2 - 0.02, zb)), ("side_left", at(0, -W / 2 + 0.02, zb, rz=180)), ("side_end", at(L / 2 - 0.02, 0, zb, rz=-90))]
    back = ("side_end", at(-L / 2 + 0.02, 0, zb, rz=90))
    level = [("body",)] + wheels + sides
    set_ = lambda k: [(f"load_{k}",)]
    c.states = {
        "loaded": level + [back, ("harness_donkey", at(2.42, 0, 0))] + set_("sacks"),
        "jars": level + [back, ("harness_donkey", at(2.42, 0, 0))] + set_("jars"),
        "fish": level + [("prop", at(2.2, 0.33, 0))] + set_("fish"),
        "family": level + [back, ("prop", at(2.2, 0.33, 0))] + set_("bundles"),
        "parked": rest(c, level + [back], R),
        "no_sides": rest(c, [("body",)] + wheels, R),
        "tipped": tip(c, level),
        "broken_wheel": broken(c, level, R, "wheel", "wheel_broken", TRACK / 2, 30),
    }
    c.walk = dict(state="parked", start=(0, -2, 0), goals={"behind it": (-1.8, 0, 0), "left side": (0, 1.6, 0)})
    return c


def tip(c, X):
    """Over on its right side: resting on the wheel's rim and the edge of the bed, or a side."""
    over = lambda d: [(n, at(rx=-d) @ (more[0] if more else at())) for n, *more in X]
    d = lean(lambda d: lowest(c, [q for q in over(d) if not q[0].startswith("wheel")]) - lowest(c, over(d), "wheel"), 60, 140)
    return settle(c, over(d))


def broken(c, X, R, good, bad, half, lift):
    """Down on the left, where the wheel has gone, its shafts on the ground; that wheel lies beside it."""
    def down(a):
        M = about((0, -half, 0), at(rx=-math.degrees(math.asin((R - 0.05) / (2 * half + 0.2))))) @ about((0, 0, R), at(ry=a))
        return [(n, M @ (more[0] if more else at())) for n, *more in X if not (n == good and more[0].translation.y > 0)]
    a = lean(lambda a: lowest(c, down(a), "body", lambda V: V[:, 0] > 1.5) - lowest(c, down(a), "body", lambda V: V[:, 0] < 1.0), 0, lift)
    lie = settle(c, [(bad, at(0.75, half + 0.75, 0, rx=90, rz=25))])
    return settle(c, down(a)) + lie


def rest(c, X, R, hi=30):
    """Shafts or pole let down until they touch the ground, turning about the axle."""
    dip = lambda a: [(n, about((0, 0, R), at(ry=a)) @ (more[0] if more else at())) if not n.startswith("wheel") else (n, *more) for n, *more in X]
    a = lean(lambda a: lowest(c, dip(a), "body"), 0, hi)
    return dip(a)


def loads(c, z, L, W, kinds):
    """Loads, each a part that stands on the cart's floor."""
    if "sacks" in kinds:
        p = c.part("load_sacks", note="sacks of grain")
        for i in range(4):
            for k in range(2):
                p.prop(("sack_big", "sack_b", "sack", "sack_big")[(i + k) % 4], -L / 2 + 0.27 + i * (L - 0.54) / 3, -0.27 + 0.54 * k, z, 37 * (i + 3 * k), 1.0)
    if "jars" in kinds:
        p = c.part("load_jars", note="jars bedded in straw")
        n = max(2, int(L / 0.42))
        m = max(2, int((W - 0.1) / 0.4))
        for i in range(n):
            for k in range(m):
                p.prop(("jar_a", "jar_b", "jar_c")[(i + 2 * k) % 3], -L / 2 + L * (i + 0.5) / n, -W / 2 + 0.05 + (W - 0.1) * (k + 0.5) / m, z + 0.02, 61 * (i + k), min(0.95, 2.3 * W / m) if W > 1 else 0.72)
        straw(p, -L / 2 + 0.04, L / 2 - 0.04, -W / 2 + 0.04, W / 2 - 0.04, z, 0.17)
    if "fish" in kinds:
        p = c.part("load_fish", note="baskets of fish")
        for i in range(4):
            for k in range(2):
                p.prop(("fish_basket_a", "fish_basket_b")[(i + k) % 2], -L / 2 + L * (i + 0.5) / 4, -0.28 + 0.56 * k, z, 50 * (i + 2 * k), 1.0)
    if "bundles" in kinds:
        p = c.part("load_bundles", note="a family's things: bedding, chest, jars, basket")
        for n, x, y, dz, a, k in (("chest", 0.5, 0.0, 0, 90, 1.0), ("roll_red", -0.05, -0.33, 0, 5, 1.0), ("roll_blue", -0.05, 0.02, 0, -4, 1.0), ("roll_nat", -0.08, 0.34, 0, 3, 1.0), ("sack_big", -0.62, -0.28, 0, 40, 0.95), ("carry_basket", -0.62, 0.2, 0, 0, 1.0), ("jar_b", -0.3, 0.0, 0.0, 0, 0.0)):
            if k:
                p.prop(n, x, y, z + dz, a, k)
        p.prop("jug", -0.62, 0.45, z, 0, 1.0)
    if "stone" in kinds:
        p = c.part("load_stone", note="cut basalt for a building site")
        for i, (x, y, n) in enumerate(((-0.62, -0.02, "block_a"), (0.05, 0.03, "block_b"), (0.68, -0.02, "block_a"))):
            for d in (-0.28, 0.28):
                plank(p.m, (x + 0.0 - 0.22, y + d, z + 0.03), (x + 0.22, y + d, z + 0.03), 0.07, 0.06, p.rng, (0.36, 0.28, 0.19), HULL)
            p.prop(n, x, y, z + 0.06, 90 + 2 * (i - 1), 1.0)
    if "timber" in kinds:
        p = c.part("load_timber", note="roof beams, tied down")
        for i in range(9):
            r = p.rng.uniform(0.07, 0.09)
            y, dz = ((-0.4 + 0.2 * i, 0.09) if i < 5 else (-0.3 + 0.2 * (i - 5), 0.255))
            a = p.rng.uniform(-0.1, 0.1)
            bar(p.m, [(-1.75 + a, y, z + dz), (1.5 + a, y + p.rng.uniform(-0.02, 0.02), z + dz)], [r, r * 0.85], p.rng, (0.4, 0.31, 0.21), HULL, 10, 0.012)
            p.beam((-1.75 + a, y, z + dz), (1.5 + a, y, z + dz), r * 0.8, "beam")
        for x in (-0.8, 0.8):
            cord(p.m, [(x, -0.62, z), (x, -0.52, z + 0.17), (x, -0.36, z + 0.35), (x, 0.36, z + 0.35), (x, 0.52, z + 0.17), (x, 0.62, z)], 0.011)
    if "sheaves" in kinds:
        p = c.part("load_sheaves", note="harvest: sheaves of wheat or barley")
        for lay in range(4):
            for i in range(5):
                for k in range(2):
                    x, y = -L / 2 + 0.24 + i * (L - 0.48) / 4, (-0.31 if k else 0.31)
                    sheaf(p, x + p.rng.uniform(-0.04, 0.04), y, z + 0.14 + lay * 0.23, 90 if k else -90, p.rng)
        p.box(-L / 2 + 0.05, L / 2 - 0.05, -W / 2 + 0.05, W / 2 - 0.05, z, z + 0.95, "sheaves")


def sheaf(p, x, y, z, a, rng):
    """A tied armful of stalks lying down, ears toward the outside."""
    M = np.array(at(x, y, z, rz=a + rng.uniform(-12, 12), rx=rng.uniform(0, 360)))[:3]
    f = lambda P: np.c_[P, np.ones(len(P))] @ M.T
    X = np.linspace(-0.31, 0.27, 11)
    R = np.interp(X, [-0.31, -0.03, 0.14, 0.27], [0.12, 0.085, 0.12, 0.145])
    A = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    V = np.array([(u, r * math.cos(q) * (1 + 0.05 * math.sin(5 * q)), r * math.sin(q)) for u, r in zip(X, R) for q in A])
    p.m.add(f(V), [(i * 16 + j, i * 16 + (j + 1) % 16, i * 16 + 16 + (j + 1) % 16, i * 16 + 16 + j)[::-1] for i in range(10) for j in range(16)] + [tuple(range(16)), tuple(range(160, 176))[::-1]], "straw", (0.52, 0.41, 0.2), True)
    for _ in range(34):
        q, k = rng.uniform(0, 6.28), rng.uniform(0.75, 1.12)
        P = np.array([(u, r * k * math.cos(q), r * k * math.sin(q)) for u, r in ((-0.33, 0.13), (-0.03, 0.088), (0.15, 0.125), (0.27, 0.15), (0.32 + rng.uniform(-0.04, 0.04), 0.165))])
        bar(p.m, f(P), [0.0025, 0.0025, 0.0025, 0.007, 0.002], rng, (0.55, 0.44, 0.22), "straw", 4)
    c, d = f(np.array([(-0.05, 0, 0), (0.05, 0, 0)]))
    lashing(p.m, c, d - c, 0.09, 2, 0.006)


def ox_cart(key="oxcart"):
    c = Craft(key, "Ox cart")
    rgb = (0.35, 0.275, 0.19)
    R, zb, W, L = 0.45, 0.7, 1.3, 2.4
    p = c.part("body", note="bed and pole; pivot on the ground under the axle")
    m, rng = p.m, p.rng
    bed(p, -L / 2, L / 2, W, zb, rgb, across=True, t=0.04)
    for s in (1, -1):
        plank(m, (-L / 2 - 0.05, s * 0.42, zb - 0.09), (L / 2 + 0.05, s * 0.42, zb - 0.09), 0.1, 0.1, rng, rgb, HULL)
        plank(m, (-L / 2, s * (W / 2 - 0.05), zb + 0.02), (L / 2, s * (W / 2 - 0.05), zb + 0.02), 0.08, 0.045, rng, rgb, HULL)         # rail with the stake holes
        # wooden bearing: a block over the axle with two pegs that keep it in
        plank(m, (-0.17, s * 0.42, R + 0.1), (0.17, s * 0.42, R + 0.1), 0.1, 0.1, rng, rgb, HULL)
        for x in (-0.085, 0.085):
            bar(m, [(x, s * 0.42, R + 0.1), (x, s * 0.42, R - 0.13)], [0.025, 0.021], rng, rgb, HULL, 9)
    for x in (-L / 2 + 0.05, L / 2 - 0.05):
        plank(m, (x, -W / 2, zb - 0.09), (x, W / 2, zb - 0.09), 0.09, 0.08, rng, rgb, HULL)
    X = np.array([-0.9, 0.0, 1.2, 2.0, 2.9, 3.75])
    Z = np.array([zb - 0.1, zb - 0.1, zb - 0.08, zb + 0.06, zb + 0.28, zb + 0.42])
    t = np.linspace(-0.9, 3.75, 24)
    q = Z_smooth(X, Z, t)
    r = np.interp(t, [-0.9, 1.2, 3.75], [0.062, 0.06, 0.042])
    bar(m, np.c_[t, 0.012 * np.sin(t * 1.4), q], r, rng, rgb, HULL, 12)
    for a, b in ((-0.9, 1.3), (1.3, 2.6), (2.6, 3.75)):
        p.beam((a, 0, np.interp(a, t, q)), (b, 0, np.interp(b, t, q)), 0.05, "pole")
    bar(m, [(3.62, 0, zb + 0.32), (3.62, 0, zb + 0.55)], 0.016, rng, rgb, HULL, 8)
    a = c.part("wheels", note="both wheels and the axle in one: they turn together about Y, in the wooden bearings")
    plank(a.m, (0, -0.35, 0), (0, 0.35, 0), 0.105, 0.105, a.rng, rgb, HULL)
    bar(a.m, [(0, -TRACK / 2 - 0.12, 0), (0, TRACK / 2 + 0.12, 0)], 0.05, a.rng, rgb, HULL, 14)
    tmp = Craft(key, "")
    w = solid_wheel(tmp, R, square=0.05)
    for s in (1, -1):
        V, C = np.concatenate(w.m.V), np.concatenate(w.m.C)
        sub(a.m, w.m, V * [s, s, 1] + [0, s * TRACK / 2, 0], C)
        for P, n in w.lumps:
            a.lump(P + [0, s * TRACK / 2, 0], n)
        bar(a.m, [(0, s * (TRACK / 2 + 0.085), 0.085), (0, s * (TRACK / 2 + 0.085), -0.085)], [0.016, 0.012], a.rng, rgb, HULL, 7)
    a.beam((0, -TRACK / 2, 0), (0, TRACK / 2, 0), 0.05, "axle")
    solid_wheel(c, R, name="wheel_broken", broken=True, square=0.05)
    y = c.part("yoke", note="neck yoke for two oxen; pivot where the pole's peg goes through")
    Y = np.linspace(-0.78, 0.78, 27)
    H = 0.05 * np.cos((np.abs(Y) - 0.42) / 0.36 * math.pi).clip(-1, 1)
    bar(y.m, np.c_[0 * Y, Y, H], np.interp(np.abs(Y), [0, 0.15, 0.42, 0.7, 0.78], [0.06, 0.05, 0.042, 0.045, 0.035]), y.rng, (0.42, 0.31, 0.2), HULL, 12)
    for s in (1, -1):
        for d in (-0.17, 0.17):                                            # neck pegs, tied under the throat
            bar(y.m, [(0, s * 0.42 + d, 0.13), (0, s * 0.42 + d * 0.95, -0.42)], [0.017, 0.013], y.rng, (0.42, 0.31, 0.2), HULL, 8)
        cord(y.m, [(0, s * 0.42 - 0.162, -0.39), (0.0, s * 0.42, -0.47), (0, s * 0.42 + 0.162, -0.39)], 0.011)
    lashing(y.m, (0, 0, -0.03), (1, 0, 0), 0.085, 4, 0.01)
    y.beam((0, -0.78, 0), (0, 0.78, 0), 0.05, "yoke")
    # sides
    def stakes(name, h, rails, note):
        q = c.part(name, note=note)
        for x in np.linspace(-L / 2 + 0.12, L / 2 - 0.12, 6):
            bar(q.m, [(x, 0, -0.08), (x + q.rng.uniform(-0.02, 0.02), 0.05 * h, h + q.rng.uniform(-0.03, 0.05))], [0.022, 0.016], q.rng, (0.36, 0.28, 0.19), HULL, 8, 0.006)
        for z in rails:
            bar(q.m, [(-L / 2 + 0.02, 0.05 * z + 0.03, z), (L / 2 - 0.02, 0.05 * z + 0.03, z + 0.01)], [0.019, 0.015], q.rng, (0.36, 0.28, 0.19), HULL, 8, 0.006)
            for x in np.linspace(-L / 2 + 0.12, L / 2 - 0.12, 6):
                lashing(q.m, (x, 0.05 * z + 0.015, z), (0.3, 0, 1), 0.03, 2, 0.004)
        q.box(-L / 2, L / 2, -0.03, 0.05 * h + 0.04, 0, h, "side")
    stakes("stakes_low", 0.45, (0.34,), "low stake side; lifts out")
    stakes("stakes_tall", 1.15, (0.35, 0.72, 1.05), "tall stake side for the harvest; lifts out")
    k = c.part("wicker", note="wicker body, set on the bed for loose loads; lifts off")
    x0, y0 = L / 2 - 0.07, W / 2 - 0.09
    woven(k.m, [(-x0, -y0), (x0, -y0), (x0, y0), (-x0, y0), (-x0, -y0)], 0.55, k.rng, 0.2, (0.36, 0.27, 0.16))
    for u0, u1, v0, v1 in ((-x0, x0, -y0 - .02, -y0 + .02), (-x0, x0, y0 - .02, y0 + .02), (-x0 - .02, -x0 + .02, -y0, y0), (x0 - .02, x0 + .02, -y0, y0)):
        k.box(u0, u1, v0, v1, 0, 0.56, "wicker")
    q = c.part("prop", note="a forked post under the pole when the oxen are out")
    bar(q.m, [(0, 0, 0), (0, 0, 0.9)], [0.03, 0.026], q.rng, (0.34, 0.27, 0.19), "stick", 8, 0.008)
    for s in (1, -1):
        bar(q.m, [(0, 0, 0.87), (0, s * 0.075, 1.02)], [0.024, 0.016], q.rng, (0.34, 0.27, 0.19), "stick", 7)
    q.beam((0, 0, 0), (0, 0, 0.95), 0.03, "prop")
    loads(c, zb, L, W, ("stone", "timber", "sheaves", "sacks"))
    n = c.part("load_baskets", note="earth or fruit inside the wicker body")
    straw(n, -x0 + 0.03, x0 - 0.03, -y0 + 0.03, y0 - 0.03, zb, 0.4)
    ws = [("wheels", at(0, 0, R))]
    pair = lambda s: [(s, at(0, W / 2 - 0.05, zb)), (s, at(0, -W / 2 + 0.05, zb, rz=180))]
    yo = [("yoke", at(3.62, 0, float(np.interp(3.62, t, Z_smooth(X, Z, t))) + 0.09))]
    base = [("body",)] + ws
    c.states = {
        "stone": base + yo + pair("stakes_low") + [("load_stone",)],
        "harvest": base + yo + pair("stakes_tall") + [("load_sheaves",)],
        "timber": base + yo + [("load_timber",)],
        "wicker": base + [("prop", at(3.0, 0, 0)), ("wicker", at(z=zb)), ("load_baskets",)],
        "parked": rest(c, base + pair("stakes_low"), R) + settle(c, [("yoke", at(3.0, 0.95, 0, ry=90, rz=20))]),
        "tipped": tip(c, base + pair("stakes_low")),
    }
    c.walk = dict(state="parked", start=(0, -2, 0), goals={"behind it": (-2.0, 0, 0), "left side": (0, 1.7, 0)})
    return c


def Z_smooth(X, Z, t):
    q = np.interp(t, X, Z)
    for _ in range(4):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def sub(m, src, V, C):
    """Add another mesh's faces, its points moved to V."""
    m.V.append(V)
    m.C.append(C)
    m.F += [tuple(j + m.n for j in f) for f in src.F]
    m.U += src.U
    m.M += src.M
    m.S += src.S
    m.n += len(V)


def hand_cart(key="handcart"):
    c = Craft(key, "Hand cart")
    rgb = (0.4, 0.3, 0.195)
    R, zb, W, L = 0.3, 0.47, 0.8, 1.2
    p = c.part("body", note="bed, axle and handles; pivot on the ground under the axle; pushed or pulled by the handles at the back")
    m, rng = p.m, p.rng
    x0, x1 = -L / 2 - 0.1, L / 2 - 0.1                                      # the load sits a little behind the wheels
    bed(p, x0, x1, W, zb, rgb, 5, t=0.026)
    for s in (1, -1):
        P = [(x1 + 0.04, s * 0.27, zb - 0.055), (x0, s * 0.27, zb - 0.055), (x0 - 0.25, s * 0.275, zb + 0.03), (x0 - 0.6, s * 0.28, zb + 0.28), (x0 - 0.85, s * 0.28, zb + 0.38)]
        t = np.linspace(0, 1, 22)
        Q = np.array([np.interp(t, [0, 0.5, 0.63, 0.86, 1], [q[i] for q in P]) for i in range(3)]).T
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        r = np.interp(t, [0, 0.55, 0.85, 1], [0.06, 0.055, 0.04, 0.034])
        sweep(m, Q, (0, 1.0, 0), r, r, HULL, _shade(rgb, 0.08, rng))
        p.beam(Q[11], Q[15], 0.03, "handle")
        p.beam(Q[15], Q[21], 0.025, "handle")
        plank(m, (0, s * 0.27, R + 0.045), (0, s * 0.27, zb - 0.08), 0.09, 0.075, rng, rgb, HULL)
        bar(m, [(0, s * 0.3, R), (0, s * 0.475, R)], 0.03, rng, rgb, HULL, 12)
        bar(m, [(0, s * 0.468, R + 0.05), (0, s * 0.468, R - 0.05)], [0.009, 0.007], rng, rgb, HULL, 7)
    plank(m, (0, -0.33, R), (0, 0.33, R), 0.07, 0.07, rng, rgb, HULL)
    p.beam((0, -0.46, R), (0, 0.46, R), 0.035, "axle")
    for x in (x0 + 0.05, x1 - 0.05):
        plank(m, (x, -W / 2 + 0.02, zb - 0.045), (x, W / 2 - 0.02, zb - 0.045), 0.06, 0.036, rng, rgb, HULL)
    plank(m, (x0 - 0.45, -0.27, zb + 0.16), (x0 - 0.45, 0.27, zb + 0.16), 0.045, 0.03, rng, rgb, HULL)
    for s in (1, -1):                                                      # prop leg: two posts and a foot
        bar(m, [(x0 - 0.1, s * 0.25, zb - 0.04), (x0 - 0.16, s * 0.22, 0.0)], [0.023, 0.019], rng, rgb, HULL, 8)
        p.beam((x0 - 0.1, s * 0.25, zb - 0.04), (x0 - 0.16, s * 0.22, 0.0), 0.022, "leg")
    bar(m, [(x0 - 0.135, -0.24, 0.17), (x0 - 0.135, 0.24, 0.17)], 0.014, rng, rgb, HULL, 7)
    solid_wheel(c, R, 0.05)
    solid_wheel(c, R, 0.05, name="wheel_broken", broken=True)
    side_board(c, "side_left", L - 0.04, 0.2, rgb, posts=(-0.45, 0.45))
    side_board(c, "side_end", W - 0.08, 0.2, rgb, posts=(-0.27, 0.27))
    xm = (x0 + x1) / 2
    loads(c, 0, L, W, ("jars",))
    f = c.part("load_market", note="produce baskets and a sack for the market")
    for n, x, y, k in (("fish_basket_a", 0.35, 0.2, .9), ("grape_basket", 0.36, -0.2, .9), ("basket_figs", -0.02, 0.2, .9), ("sack", -0.05, -0.18, .85), ("small_basket", -0.4, 0.18, 1), ("carry_basket", -0.38, -0.17, .8)):
        f.prop(n, x, y, 0, 40 * x, k)
    b = c.part("load_mortar", note="builder's load: basalt, a basket and a mattock")
    for n, x, y, z, k in (("rough_block", 0.3, 0.1, 0, .8), ("rough_small", 0.0, -0.18, 0, .9), ("rough_small", -0.05, 0.17, 0, .85), ("carry_basket", -0.38, 0.0, 0, .9)):
        b.prop(n, x, y, z, 70 * x, k)
    wheels = [("wheel", at(0, s * 0.41, R, rz=0 if s > 0 else 180)) for s in (1, -1)]
    sides = [("side_left", at(xm, W / 2 - 0.02, zb)), ("side_left", at(xm, -W / 2 + 0.02, zb, rz=180)), ("side_end", at(x1 - 0.02, 0, zb, rz=-90))]
    back = ("side_end", at(x0 + 0.02, 0, zb, rz=90))
    base = [("body",)] + wheels
    push = about((0, 0, R), at(ry=9))
    lift = lambda X: [(n, push @ (mo[0] if mo else at())) if n != "wheel" else (n, *mo) for n, *mo in X]
    q = c.part("spill", note="Zakkai's load after the cart is knocked over: jars and shards")
    for x, y, k in ((-0.25, 0.1, 0.9), (0.3, -0.1, 0.8), (0.05, 0.4, 0.6)):
        q.prop("straw_heap_low", x, y, -0.01, 90 * x, (k, k, 0.45), solid=False)
    for _ in range(130):
        x, y, a = q.rng.gauss(0, 0.4), q.rng.gauss(0, 0.33), q.rng.uniform(0, 6.3)
        bar(q.m, [(x, y, 0.006), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.012)], 0.0028, q.rng, (0.5, 0.4, 0.2), "straw", 3)
    for n, x, y, z, a, k, tl in (("jar_a", 0.1, 0.1, 0.17, 30, .72, 88), ("jar_b", -0.35, -0.2, 0.17, 100, .72, 93), ("jar_c", 0.5, -0.25, 0.17, 200, .72, 85), ("jar_a", 0.75, 0.35, 0, 0, .72, 0)):
        q.prop(n, x, y, z, a, k, tilt=(tl, 0))
    for _ in range(26):
        x, y = q.rng.uniform(-0.8, 0.9), q.rng.uniform(-0.6, 0.6)
        a, r = q.rng.uniform(0, 6), q.rng.uniform(0.03, 0.07)
        P = [(x + r * math.cos(a + o) * q.rng.uniform(0.7, 1.1), y + r * math.sin(a + o) * q.rng.uniform(0.7, 1.1)) for o in (0, 1.4, 2.7, 4.3)]
        board(q.m, P, 0.004, 0.016, "terracotta", (0.5,) * 3)
    c.states = {
        "pots": base + sides + [back, ("load_jars", at(xm, 0, zb))],
        "market": base + sides + [("load_market", at(xm, 0, zb))],
        "builder": base + sides + [back, ("load_mortar", at(xm, 0, zb))],
        "empty": base,
        "pushed": lift(base + sides + [back, ("load_jars", at(xm, 0, zb))]),
        "knocked_over": tip(c, base + sides[:2]) + [("spill", at(0.0, -1.25, 0))],
    }
    c.walk = dict(state="empty", start=(0, -1.6, 0), goals={"at the handles": (-1.95, 0, 0), "left side": (0, 1.3, 0)})
    return c


def hand_barrow(key="barrow"):
    c = Craft(key, "Hand barrow")
    rgb = (0.38, 0.29, 0.19)
    p = c.part("body", note="carried by two people; pivot on the ground below its middle")
    for s in (1, -1):
        bar(p.m, [(-1.15, s * 0.25, 0.2), (-0.7, s * 0.25, 0.19), (0.7, s * 0.25, 0.19), (1.15, s * 0.25, 0.2)], [0.021, 0.031, 0.031, 0.021], p.rng, rgb, HULL, 10)
        p.beam((-1.15, s * 0.25, 0.195), (1.15, s * 0.25, 0.195), 0.027, "pole")
        for x in (-0.5, 0.5):
            plank(p.m, (x, s * 0.25, 0.0), (x, s * 0.25, 0.17), 0.06, 0.05, p.rng, rgb, HULL)
            p.beam((x, s * 0.25, 0.0), (x, s * 0.25, 0.17), 0.028, "foot")
    for i in range(6):
        x = -0.5 + 0.2 * i
        plank(p.m, (x, -0.31, 0.233), (x, 0.31, 0.233), 0.17, 0.024, p.rng, rgb, HULL)
        for s in (1, -1):
            bar(p.m, [(x, s * 0.25, 0.24), (x, s * 0.25, 0.25)], [0.009, 0.007], p.rng, rgb, HULL, 6)
    p.box(-0.59, 0.59, -0.31, 0.31, 0.2, 0.245, "bed")
    a = c.part("load_stone", note="field stone")
    for n, x, y, z, k, t in (("rough_block", -0.27, 0.0, 0, .55, 10), ("rough_small", 0.2, -0.13, 0, .6, 40), ("rough_small", 0.36, 0.13, 0, .5, 100)):
        a.prop(n, x, y, z, t, k)
    b = c.part("load_fish", note="two baskets of fish off the boats")
    b.prop("fish_basket_a", -0.25, 0, 0, 0, 1.0)
    b.prop("fish_basket_b", 0.26, 0, 0, 60, 1.0)
    c.states = {
        "stone": [("body",), ("load_stone", at(z=0.245))],
        "fish": [("body",), ("load_fish", at(z=0.245))],
        "empty": [("body",)],
        "carried": [("body", at(z=0.5)), ("load_fish", at(z=0.745))],
    }
    c.walk = dict(state="empty", start=(0, -1.5, 0), goals={"far side": (0, 1.2, 0)})
    return c


CARTS = {"cart": light_cart, "oxcart": ox_cart, "handcart": hand_cart, "barrow": hand_barrow}


def make(key):
    return CARTS[key](key)
