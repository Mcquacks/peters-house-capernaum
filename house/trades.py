"""Working things of the village trades: the farmer's threshing sledge,
forks and trough, the carpenter's bench, tools, timber and wares, a shop's
loose shutters, the fisherman's rope. Built as in household.py: each builder
takes its sizes and a random source and returns parts (vertices, faces, UVs
or None, material, colour). Things that hang have their hook at the origin;
all others stand on z = 0, their front toward +y. Importing this module adds
them to household.MODELS, so any house can use them."""

import math

import numpy as np

from . import household
from .household import GREY, _blob, _part, _plank, _rot, _turned
from .props import _box, lathe, merge, rope, tube
from .roofs import _shade


def _down(parts):
    """Set a thing made of parts down on z = 0."""
    low = min(float(p[0][:, 2].min()) for p in parts)
    return [(V - [0, 0, low], *rest) for V, *rest in parts]


def _all(parts, axis, deg):
    return [(_rot(V, axis, deg), *rest) for V, *rest in parts]


def _stick(P, r, rng, rgb, sides=8, mat="wood"):
    """A peeled stick through the given points; r: one or a list of radii."""
    n = len(P)
    r = list(r) if np.ndim(r) else [r] * n
    return _part(tube(P, [q * rng.uniform(0.94, 1.06) for q in r], sides), mat, rgb)


def _blade(outline, thick):
    """A flat iron plate from a convex-enough outline [(x, y)], lying on z = 0."""
    n = len(outline)
    V = np.array([(x, y, z) for z in (0, thick) for x, y in outline], float)
    F = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j), (i, n + j, n + i)]
    return V, np.array(F, np.int64)


# ------------------------------------------------------------ the farmer

def threshing_sledge(c, rng):
    """A sledge of heavy boards, its front bent up, rows of sharp stones set
    into its underside; stood on its long edge, the stones showing."""
    L, W, T = c["size"]
    n, parts = c["boards"], []
    w = W / n
    lift = lambda x: c["bow"] * max(0.0, (x - L * 0.18) / (L * 0.32)) ** 1.8
    for k in range(n):
        V, F = _plank(L * rng.uniform(0.97, 1.0), w - 0.008, T, rng, 0.006)
        V[:, 2] += [lift(x) for x in V[:, 0]]
        parts.append(_part((V + [0, -W / 2 + w * (k + 0.5), 0], F), "wood", _shade(c["color"], 0.15, rng)))
    for x in (-L * 0.34, L * 0.1):              # battens across its top
        V, F = _plank(W * 0.95, 0.09, 0.045, rng, 0.004)
        parts.append(_part((_rot(V, "z", 90) + [x, 0, T + lift(x) - 0.003], F), "wood", _shade(c["color"], 0.15, rng)))
    stones = []
    nx, ny = c["teeth"]
    for i in range(nx):
        for j in range(ny):
            if rng.random() < c["lost"]:
                continue
            x = -L * 0.45 + L * 0.72 * i / (nx - 1) + rng.uniform(-0.012, 0.012)
            y = -W * 0.43 + W * 0.86 * (j + 0.5 * (i % 2)) / (ny - 0.5) + rng.uniform(-0.01, 0.01)
            r = rng.uniform(0.012, 0.018)
            V, F = lathe([(0, 0.012), (r, 0.012), (r * 0.8, -0.006), (r * 0.3, -0.017), (0, -0.02)][::-1], 6)
            V[:, 1] *= 0.6
            stones.append((_rot(V, "z", rng.uniform(-25, 25)) + [x, y, lift(x)], F))
    parts.append(_part(merge(*stones), "basalt", (0.09, 0.09, 0.095)))
    end = L * 0.44
    parts.append((*rope([(end - 0.03, s * W * 0.22, T + lift(end) + 0.006 + 0.05 * math.sin(math.pi * t)) if 0.1 < t < 0.9 else (end - 0.03, s * W * 0.22, T + lift(end) - 0.02)
                         for t, s in zip(np.linspace(0, 1, 11), np.linspace(-1, 1, 11))], 0.009, 6), "palm_rope", GREY))
    return _down(_all(parts, "x", 90))


def wooden_fork(c, rng):
    """A fork grown to shape: one branch whose twigs were trained into
    tines. Upright, tines up."""
    H, r, t = c["height"], c["radius"], c["tine"]
    rgb = tuple(c["color"])
    split = H - t
    bow = lambda z: (0.014 * math.sin(3.1 * z / H + 0.6), 0.01 * math.sin(4.4 * z / H))
    P = [(*bow(z), z) for z in np.linspace(0, split, 9)]
    parts = [_stick(P, np.linspace(r * 0.95, r * 1.12, 9), rng, rgb, 9)]
    x, y = bow(split)
    n = c["tines"]
    for k in range(n):
        q = 2 * k / (n - 1) - 1
        parts.append(_stick([(x + q * c["spread"] * s, y + 0.07 * u ** 2, split - 0.03 + (t + 0.03) * u)
                             for u, s in zip((0, 0.18, 0.45, 0.75, 1.0), (0, 0.55, 0.92, 1.0, 0.96))],
                            [r * q_ for q_ in (0.85, 0.7, 0.6, 0.48, 0.24)], rng, _shade(rgb, 0.06, rng), 7))
    return parts


def winnowing_shovel(c, rng):
    """A broad wooden shovel for throwing grain up into the wind. Blade up."""
    H, r, (bl, bw, bt) = c["height"], c["radius"], c["blade"]
    parts = [_stick([(0.008 * math.sin(3 * z), 0, z) for z in np.linspace(0, H - bl * 0.7, 8)], r, rng, tuple(c["color"]), 9)]
    n, V, F = 7, [], []
    for i in range(n + 1):
        q = i / n
        w = bw / 2 * (0.35 + 0.65 * min(1, q * 2.6)) * (1 - 0.12 * max(0, q - 0.85) / 0.15)
        z = H - bl + bl * q
        for x, d in ((-w, 0.018), (0, 0.0), (w, 0.018)):
            V += [(x, d - bt / 2, z), (x, d + bt / 2, z)]
    for i in range(n):
        a, b = 6 * i, 6 * i + 6
        for u, v in ((0, 2), (2, 4), (5, 3), (3, 1), (4, 5), (1, 0)):
            F += [(a + u, a + v, b + v), (a + u, b + v, b + u)]
    F += [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]
    e = 6 * n
    F += [(e, e + 3, e + 1), (e, e + 2, e + 3), (e + 2, e + 5, e + 3), (e + 2, e + 4, e + 5)]
    parts.append(_part((np.array(V, float), np.array(F, np.int64)), "wood", _shade(c["color"], 0.08, rng)))
    return parts


def sickle(c, rng):
    """A small iron sickle in a wooden handle, lying flat."""
    R, w, h = c["reach"], c["width"], c["handle"]
    A = np.radians(np.linspace(-80, 95, 11))
    out = [(R * math.cos(a) * 0.8, R * math.sin(a)) for a in A]
    inn = [((R - w * (1 - 0.8 * k / 10)) * math.cos(a) * 0.8, (R - w * (1 - 0.8 * k / 10)) * math.sin(a)) for k, a in enumerate(A)]
    V = np.array([(*p, z) for z in (0.0, 0.003) for q in (out, inn) for p in q], float) + [0, 0, 0.012]
    n, F = len(A), []
    for i in range(n - 1):
        a, b, d, e = i, n + i, 2 * n + i, 3 * n + i
        F += [(a, b, b + 1), (a, b + 1, a + 1), (d, d + 1, e + 1), (d, e + 1, e), (a, a + 1, d + 1), (a, d + 1, d), (b, e, e + 1), (b, e + 1, b + 1)]
    F += [(0, 2 * n, 3 * n), (0, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1), (n - 1, 4 * n - 1, 3 * n - 1)]
    p = np.array([(out[0][0] + inn[0][0]) / 2, (out[0][1] + inn[0][1]) / 2])
    d = np.array([-0.9, -0.43])
    grip = _stick([(*(p + d * h * t), 0.0135) for t in (-0.12, 0.2, 0.6, 1.0)], [0.011, 0.013, 0.0135, 0.0125], rng, tuple(c["color"]))
    return [_part((V, np.array(F, np.int64)), "iron"), grip]


def stone_trough(c, rng):
    """A feeding trough hollowed out of a rough basalt block."""
    L, W, H = c["size"]
    w, deep = c["wall"], c["deep"]
    n = 40
    A = np.arange(n) * 2 * math.pi / n
    e = (np.abs(np.cos(A)) ** 7 + np.abs(np.sin(A)) ** 7) ** (-1 / 7)
    knock = 1 + c.get("knock", 1.0) * (0.022 * np.array([math.sin(3 * a + 1) + math.sin(7 * a) for a in A]) + np.array([rng.uniform(-0.012, 0.012) for _ in A]))
    U = np.column_stack([np.cos(A) * e, np.sin(A) * e]) * knock[:, None]
    o, i_ = np.array([L / 2, W / 2]), np.array([L / 2 - w, W / 2 - w])
    rings = [(o * 0.9, 0.0), (o * 0.985, H * 0.12), (o, H * 0.55), (o * 0.985, H * 0.93), (o * 0.95, H), (i_ * 1.03, H * 0.995),
             (i_ * 0.98, H * 0.95), (i_ * 0.9, H - deep * 0.7), (i_ * 0.7, H - deep)]
    V, F = [], []
    for s, z in rings:
        for k, u in enumerate(U):
            V.append((*(u * s), z + (0 if z == 0 else rng.uniform(-0.004, 0.004) - (0.02 * math.sin(A[k] * 2 + 0.5) if z > H * 0.9 else 0))))
    for r in range(len(rings) - 1):
        for k in range(n):
            a, b = r * n + k, r * n + (k + 1) % n
            F += [(a, b, b + n), (a, b + n, a + n)]
    F += [(0, k + 1, k) for k in range(1, n - 1)]
    m = (len(rings) - 1) * n
    F += [(m, m + k, m + k + 1) for k in range(1, n - 1)]
    return [_part((np.array(V, float), np.array(F, np.int64)), "basalt", tuple(c.get("color", (0.1, 0.1, 0.105))))]


def straw_heap(c, rng):
    """Chopped straw thrown in a heap, loose stalks all over it."""
    (R, Q), H = c["reach"], c["height"]
    ph = [rng.uniform(0, 6) for _ in range(4)]
    rim = lambda a: 1 + 0.08 * math.sin(2 * a + ph[0]) + 0.06 * math.sin(3 * a + ph[1])
    lump = lambda x, y: 1 + 0.2 * math.sin(9 * x + ph[2]) * math.sin(11 * y + ph[3])

    def top(x, y):
        a = math.atan2(y / Q, x / R)
        t = math.hypot(x / R, y / Q) / rim(a)
        return H * max(0.0, 1 - t ** 1.7) * lump(x, y)
    n, seg = 9, 32
    V = [(0, 0, top(0, 0))]
    for i in range(1, n + 1):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, y = R * rim(a) * i / n * math.cos(a), Q * rim(a) * i / n * math.sin(a)
            V.append((x, y, top(x, y) if i < n else 0.0))
    F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for i in range(n - 1):
        for k in range(seg):
            a, b = 1 + i * seg + k, 1 + i * seg + (k + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    parts = [_part((np.array(V, float), np.array(F, np.int64)), "twine", tuple(np.array(c["color"]) * 0.7))]
    V, F, C = [], [], []
    for _ in range(c["stalks"]):
        a, q = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 1.1
        p = np.array([R * rim(a) * q * math.cos(a), Q * rim(a) * q * math.sin(a)])
        L, b, up = rng.uniform(*c["length"]) / 2, rng.uniform(0, math.pi), rng.uniform(-0.35, 0.35)
        u = np.array([math.cos(b), math.sin(b)])
        w = np.array([-u[1], u[0]]) * rng.uniform(0.002, 0.0035)
        z0, z1 = max(0.003, top(*(p - u * L))), max(0.003, top(*(p + u * L)))
        zm = max(top(*p), 0.0) + 0.004
        z0, z1 = max(z0, zm - up * L), max(z1, zm + up * L)
        k = len(V)
        V += [(*(p - u * L - w), z0 + 0.003), (*(p + u * L - w), z1 + 0.003), (*(p + u * L + w), z1 + 0.004), (*(p - u * L + w), z0 + 0.004)]
        F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        C += [_shade(c["color"], 0.3, rng)[:3]] * 4
    parts.append((np.array(V, float), np.array(F, np.int64), None, "twine", np.array(C)))
    return parts


# --------------------------------------------------------- the carpenter

def work_bench(c, rng):
    """A thick split plank on four splayed legs, a wooden stop at one end
    and old axe marks along its edge."""
    L, W, H, T = c["size"]
    V, F = _plank(L, W, T, rng, 0.012)
    parts = [_part((V + [0, 0, H - T], F), "wood", tuple(c["color"]))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_stick([(sx * L * 0.44, sy * W * 0.62, 0), (sx * L * 0.39, sy * W * 0.3, H - T * 0.4)], [c["leg"] * 0.85, c["leg"]], rng, _shade(c["color"], 0.15, rng), 8))
            parts.append(_part(tuple(q if i else q + [sx * L * 0.388, sy * W * 0.295, H - 0.004] for i, q in enumerate(lathe([(0, 0), (c["leg"] * 0.8, 0), (c["leg"] * 0.75, 0.006), (0, 0.007)], 9))),
                               "wood", tuple(np.array(c["color"]) * 0.65)))
    parts.append(_part(_box(0.05, 0.06, 0.1, cx=L * 0.43, z0=H - 0.03), "wood", _shade(c["color"], 0.2, rng)))
    return parts


def frame_saw(c, rng):
    """A frame saw: an iron blade held straight between two arms by a
    twisted cord. Hung by its middle bar."""
    L, H = c["size"]
    rgb = tuple(c["color"])
    parts = [_stick([(s * L / 2, 0, -H * 0.62), (s * (L / 2 + 0.012), 0, -H * 0.2), (s * L * 0.48, 0, H * 0.36)], [0.014, 0.016, 0.011], rng, rgb) for s in (-1, 1)]
    parts.append(_stick([(-L / 2, 0, -0.012), (0, 0, -0.013), (L / 2, 0, -0.012)], 0.012, rng, _shade(rgb, 0.1, rng)))
    n, w = 60, c["blade"]
    V = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        V += [(x, -0.0012, -H * 0.56), (x, 0.0012, -H * 0.56), (x, 0.0012, -H * 0.56 - w + 0.007 * (i % 2)), (x, -0.0012, -H * 0.56 - w + 0.007 * (i % 2))]
    F = [(0, 1, 2), (0, 2, 3), (4 * n, 4 * n + 2, 4 * n + 1), (4 * n, 4 * n + 3, 4 * n + 2)]
    for i in range(n):
        for j in range(4):
            a, b = 4 * i + j, 4 * i + (j + 1) % 4
            F += [(a, a + 4, b + 4), (a, b + 4, b)]
    parts.append(_part((np.array(V, float), np.array(F, np.int64)), "iron"))
    for q in (0, math.pi):
        parts.append(_part(tube([(-L * 0.48 + L * 0.96 * t, 0.006 * math.cos(16 * t + q), H * 0.33 + 0.006 * math.sin(16 * t + q)) for t in np.linspace(0, 1, 28)], 0.0032, 4), "twine"))
    parts.append(_stick([(0.0, 0.014, H * 0.33 + 0.02), (0.01, 0.014, H * 0.15), (0.012, 0.014, -0.02)], 0.006, rng, rgb, 6))
    return parts


def adze(c, rng):
    """A carpenter's adze lying on its side: an iron blade set square across
    a short curved handle."""
    L, r, (bl, bw) = c["length"], c["handle"], c["blade"]
    P = [(L * t, 0.05 * math.sin(2.6 * t), r) for t in np.linspace(0, 1, 8)]
    parts = [_stick(P, [r * q for q in (1.2, 1.1, 1, 0.95, 0.95, 1, 1.05, 1.1)], rng, tuple(c["color"]))]
    V, n = [], 6
    for i in range(n):
        q = i / (n - 1)
        x, y = 0.012 + 0.05 * q ** 2, -0.035 - bl * q + 0.05
        w, t = 0.02 + (bw - 0.02) * q ** 1.4, 0.016 - 0.013 * q
        V += [(x - t / 2, y, r - w / 2), (x + t / 2, y, r - w / 2), (x + t / 2, y, r + w / 2), (x - t / 2, y, r + w / 2)]
    F = [(0, 1, 2), (0, 2, 3), (4 * n - 4, 4 * n - 2, 4 * n - 3), (4 * n - 4, 4 * n - 1, 4 * n - 2)]
    for i in range(n - 1):
        for j in range(4):
            a, b = 4 * i + j, 4 * i + (j + 1) % 4
            F += [(a, a + 4, b + 4), (a, b + 4, b)]
    parts.append(_part((np.array(V, float), np.array(F, np.int64)), "iron"))
    parts.append(_part(tuple(q if i else q + [0.012, 0.014, r] for i, q in enumerate(_turned(lathe([(r * 1.05, -0.018), (r * 1.6, -0.018), (r * 1.6, 0.018), (r * 1.05, 0.018)], 10, closed=True), "y", 90))), "iron"))
    return _down(parts)


def mallet(c, rng):
    """A round wooden mallet, lying down."""
    (R, h), L = c["head"], c["length"]
    V, F = lathe([(0, -h / 2), (R * 0.9, -h / 2), (R, -h * 0.35), (R * 0.96, 0), (R, h * 0.35), (R * 0.9, h / 2), (0, h / 2)], 12)
    V[:, :2] *= np.array([1 + rng.uniform(-0.02, 0.02) for _ in V])[:, None]
    head = (_rot(V, "x", 90) + [0, 0, R], F)
    end = c["handle"]
    return _down([_part(head, "wood", tuple(np.array(c["color"]) * 0.8)), _stick([(0, 0, R), (L * 0.5, 0, (R + end) * 0.55), (L, 0, end)], [end * 0.9, end * 0.95, end * 1.1], rng, tuple(c["color"]))])


def chisel(c, rng):
    """An iron chisel in a wooden handle, lying along x."""
    L, w = c["blade"]
    r = 0.012
    V, F = _blade([(0, -0.005), (L * 0.6, -w * 0.4), (L, -w / 2), (L, w / 2), (L * 0.6, w * 0.4), (0, 0.005)], 0.004)
    H = lathe([(0, 0), (r * 0.8, 0), (r * 1.1, c["handle"] * 0.4), (r, c["handle"] * 0.92), (r * 0.5, c["handle"]), (0, c["handle"])], 9)
    return [_part((V + [0, 0, r - 0.002], F), "iron"), _part((_rot(H[0], "y", -90) + [0.004, 0, r * 1.1], H[1]), "wood", tuple(c["color"]))]


def bow_drill(c, rng):
    """A drill and the bow that spins it, lying side by side."""
    rgb, L = tuple(c["color"]), c["length"]
    bow = [(L * t, 0.09 * math.sin(math.pi * t), 0.009) for t in np.linspace(0, 1, 9)]
    parts = [_stick(bow, 0.008, rng, rgb, 7), _part(tube([(0.004, 0, 0.012), (L / 2, -0.008, 0.004), (L - 0.004, 0, 0.012)], 0.0022, 4), "twine")]
    x = 0.05
    V, F = lathe([(0, 0), (0.004, 0.0), (0.0045, 0.07), (0.012, 0.075), (0.021, 0.12), (0.0125, 0.15), (0.0125, 0.27), (0.02, 0.28), (0.018, 0.31), (0, 0.315)], 10)
    iron = V[:, 2] < 0.072
    V = _rot(V, "y", 90) + [x, -0.055, 0.021]
    col = np.where(iron[:, None], (0.1, 0.095, 0.09), rgb)
    return parts + [(V, F, None, "wood", col)]


def shavings(c, rng):
    """Curled shavings and chips under the bench."""
    parts = []
    for i in range(c["count"]):
        a, q = rng.uniform(0, 2 * math.pi), rng.random() ** 0.7
        p = np.array([c["reach"][0] * q * math.cos(a), c["reach"][1] * q * math.sin(a), 0.0])
        rgb = _shade(c["color"], 0.18, rng)
        w = rng.uniform(0.008, 0.02)
        if i % 3 == 0:                          # a chip off the adze
            V, F = _blade([(-0.02, -w / 2), (0.012, -w * 0.6), (0.03, 0.0), (0.008, w * 0.5), (-0.022, w * 0.4)], 0.003)
            V, V[:, 2] = V, V[:, 2] + 0.0
        else:                                   # a curl off the edge
            r, k = rng.uniform(0.007, 0.014), rng.randint(8, 13)
            t = np.linspace(0, rng.uniform(1.2, 3.2) * math.pi, k)
            C = np.column_stack([r * (1 - 0.1 * t / math.pi) * np.cos(t) + 0.004 * t, np.zeros(k), r + r * (1 - 0.1 * t / math.pi) * np.sin(t)])
            V = np.concatenate([C + [0, -w / 2, 0], C + [0, w / 2, 0]])
            F = [f for j in range(k - 1) for f in ((j, j + 1, k + j + 1), (j, k + j + 1, k + j), (j, k + j + 1, j + 1), (j, k + j, k + j + 1))]
            F = np.array(F, np.int64)
            V[:, 2] -= V[:, 2].min()
        parts.append(_part((_rot(V, "z", rng.uniform(0, 360)) + p, F), "flax", rgb))
    return parts


def timber_stack(c, rng):
    """Boards and squared logs seasoning on two cross pieces, along x."""
    L, W = c["size"]
    parts = []
    r = c["sleeper"]
    for x in (-L * 0.32, L * 0.33):
        parts.append(_stick([(x, -W / 2, r), (x + 0.01, 0, r), (x, W / 2, r)], r, rng, _shade(c["color"], 0.2, rng), 9))
    z = 2 * r - 0.004
    for layer in c["layers"]:
        w = W * 0.96 / layer["count"]
        for i in range(layer["count"]):
            l = L * rng.uniform(*layer["length"])
            V, F = _plank(l, w - 0.012, layer["thick"], rng, 0.007)
            V = _rot(V, "z", rng.uniform(-0.8, 0.8)) + [rng.uniform(-1, 1) * (L - l) / 2.4, -W * 0.48 + w * (i + 0.5), z]
            parts.append(_part((V, F), "wood", _shade(c["color"], 0.28, rng)))
        z += layer["thick"] + 0.001
    return parts


def leaning_boards(c, rng):
    """Boards stood on end against a wall, each a little in front of the last."""
    parts, x = [], 0.0
    for i, h in enumerate(c["heights"]):
        w = rng.uniform(*c["width"])
        V, F = _plank(h, w, 0.026, rng, 0.006)
        V = _rot(_rot(V, "y", -90), "z", 90)
        parts.append(_part((V + [x, 0.034 * (i % 2), h / 2], F), "wood", _shade(c["color"], 0.25, rng)))
        x += w * 0.72
    return _down(parts)


def yoke(c, rng):
    """An ox yoke: a beam shaped for two necks, with the pegs that go down
    either side of each."""
    L, r = c["length"], c["radius"]
    n = 25
    P, R = [], []
    for i in range(n):
        x = L * (i / (n - 1) - 0.5)
        arch = sum(math.exp(-((x - s * L * 0.27) / 0.085) ** 2) for s in (-1, 1))
        P.append((x, 0, 0.055 * arch))
        R.append(r * (1 - 0.22 * arch) * (0.75 if abs(x) > L * 0.47 else 1))
    parts = [_part(tube(P, R, 10), "wood", tuple(c["color"]))]
    for s in (-1, 1):
        for q in (-1, 1):
            x = s * L * 0.27 + q * 0.115
            parts.append(_stick([(x, 0, r * 1.5), (x, 0, -0.05), (x - q * 0.012, 0, -c["peg"])], [0.012, 0.0115, 0.009], rng, _shade(c["color"], 0.15, rng), 7))
    parts.append(_part(tube([(0.0, r * 1.05 * math.cos(a), r * 1.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], 0.006, 5), "leather"))
    if c.get("lying"):
        parts = _all(parts, "x", 90)
    return _down(parts)


def wooden_bowl(c, rng):
    """A bowl turned from one block, its wall thick."""
    R, H, w = c["radius"], c["height"], c["wall"]
    out = [(0, 0), (R * 0.45, 0), (R * 0.5, H * 0.08), (R * 0.85, H * 0.45), (R, H * 0.95), (R - w * 0.4, H), (R - w, H * 0.95), (R * 0.85 - w, H * 0.47), (R * 0.4, H * 0.16 + w * 0.3), (0, H * 0.13 + w * 0.3)]
    V, F = lathe(out, 24)
    V[:, 0] *= 1 + rng.uniform(-0.015, 0.015)
    return [_part((V, F), "wood", tuple(c["color"]))]


# -------------------------------------------------------- the shop front

def _leaf(L, W, T, color, rng):
    parts = []
    for k in (-1, 1):
        V, F = _plank(L * rng.uniform(0.992, 1.0), W / 2 - 0.004, T, rng, 0.003)
        parts.append(_part((V + [0, k * W / 4, 0.03], F), "wood", _shade(color, 0.14, rng)))
    for x in (-L * 0.33, L * 0.34):
        parts.append(_part(_box(0.07, W * 0.86, 0.031, cx=x), "wood", _shade(color, 0.14, rng)))
    return parts


def shutter_leaf(c, rng):
    """One of a shop's loose shutters: two boards on two battens, laid flat."""
    return _leaf(*c["size"], c["color"], rng)


def shutter_leaf_up(c, rng):
    """The same shutter stood on its long edge, battens to the back."""
    return _down(_all(_leaf(*c["size"], c["color"], rng), "x", 90 if c.get("back") else -90))


def shop_shut(c, rng):
    """Both shutters in place, one over the other, with the bar that holds
    them from inside."""
    L, W, T = c["size"]
    parts = []
    for k in (0, 1):
        leaf = _down(_all(_leaf(L, W, T, c["color"], rng), "x", -90))
        parts += [(V + [0, 0, k * (W + 0.004)], *rest) for V, *rest in leaf]
    y = max(p[0][:, 1].max() for p in parts)
    parts.append(_part(_box(L + 0.1, 0.05, 0.06, cy=y + 0.027, z0=W - 0.03), "wood", _shade(c["color"], 0.2, rng)))
    return parts


# --------------------------------------------------------- the fisherman

def rope_coil(c, rng):
    """A boat's rope, coiled down."""
    r, R, P = c["rope"], c["radius"], []
    for i in range(int(c["turns"] * 18) + 1):
        a = 2 * math.pi * i / 18
        k = i // 18
        q = R * (1 - 0.13 * (k % 3)) * (1 + 0.035 * math.sin(2 * a + k) + 0.02 * math.sin(5 * a))
        P.append((q * math.cos(a), q * math.sin(a), r + 2 * r * (k // 3) + 0.4 * r * (k % 3)))
    x, y, _ = P[-1]
    for t in np.linspace(0.1, 1, 8):
        P.append((x * (1 + 0.5 * t) + 0.14 * t, y * (1 + 0.5 * t) + 0.2 * t, max(r, P[-1][2] - 0.4 * r)))
    V, F, uv = rope(P, r, 7)
    return [(V, F, uv, "palm_rope", GREY)]


household.MODELS.update({f.__name__: f for f in (
    threshing_sledge, wooden_fork, winnowing_shovel, sickle, stone_trough, straw_heap, work_bench, frame_saw, adze, mallet, chisel, bow_drill,
    shavings, timber_stack, leaning_boards, yoke, wooden_bowl, shutter_leaf, shutter_leaf_up, shop_shut, rope_coil)})
