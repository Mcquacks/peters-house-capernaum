"""Household models added for Hanan's house (stage 7): the plain things a
poor fishing family owns. Like props.py each builder takes its sizes and a
random source and returns a thing in its own frame, but as a list of parts
(vertices, faces, UVs or None, material, colour or one colour per vertex),
so that one thing can be made of several materials. Any house can use them.
Things that hang have their hook at the origin; all others stand on z = 0."""

import math

import numpy as np

from . import props
from .props import _box, lathe, merge, merge_uv, rope, tube
from .roofs import _shade

GREY = (0.5, 0.5, 0.5)


def _part(vf, mat, rgb=GREY):
    V, F, *uv = vf
    return (V, F, uv[0] if uv else None, mat, rgb)


def _rot(V, axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    M = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    return np.asarray(V, float) @ np.array(M, float).T


def _turned(vf, axis, deg, at=(0, 0, 0)):
    return (_rot(vf[0], axis, deg) + np.asarray(at, float), *vf[1:])


def _sheet(P, thick):
    """A cloth from a grid of points (nu, nv, 3), `thick` thick, closed."""
    P = np.asarray(P, float)
    nu, nv = P.shape[:2]
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    V = np.concatenate([(P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3)])
    n, F = nu * nv, []
    i = lambda a, b: a * nv + b
    for a in range(nu - 1):
        for b in range(nv - 1):
            q = (i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1))
            F += [(q[0], q[1], q[2]), (q[0], q[2], q[3]), (n + q[0], n + q[2], n + q[1]), (n + q[0], n + q[3], n + q[2])]
    rim = [i(a, 0) for a in range(nu)] + [i(nu - 1, b) for b in range(1, nv)] + \
          [i(a, nv - 1) for a in range(nu - 2, -1, -1)] + [i(0, b) for b in range(nv - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        F += [(a, n + a, n + b), (a, n + b, b)]
    return V, np.array(F, np.int64)


def _blob(size, rng, seg=10, rings=6, lump=0.06):
    """A lumpy round thing standing on z = 0."""
    prof = [(math.sin(math.pi * i / rings) / 2, (1 - math.cos(math.pi * i / rings)) / 2) for i in range(rings + 1)]
    prof[0], prof[-1] = (0.0, 0.0), (0.0, 1.0)
    V, F = lathe(prof, seg)
    V *= np.array([1 + rng.uniform(-lump, lump) for _ in V])[:, None]
    V = V * np.asarray(size, float)
    V[:, 2] -= V[:, 2].min()
    return V, F


def _bent(V, axis, along, amount):
    """Bow a long thing sideways: `amount` at the middle of its length."""
    L = np.ptp(V[:, along])
    t = (V[:, along] - V[:, along].min()) / L
    V = V.copy()
    V[:, axis] += amount * np.sin(math.pi * t)
    return V


# ------------------------------------------------------------ bedding and cloth

def folded_blanket(c, rng):
    """A coarse blanket folded in layers, its folds a little out of line."""
    sx, sy, sz = c["size"]
    n, parts = c["folds"], []
    h = sz / n
    sag = [(rng.uniform(5, 13), rng.uniform(5, 13), rng.uniform(0, 6)) for _ in range(3)]
    low = lambda x, y: 0.5 * sum(math.sin(a * x + b * y + q) for a, b, q in sag) / 3
    for k in range(n):                          # layer on layer, each lying in the hollows of the last
        W, D = sx * (1 - rng.uniform(0, 0.07)), sy * (1 - rng.uniform(0, 0.08))
        r, m0 = h * 0.5, 7
        ys = np.linspace(-D / 2 + r, D / 2 - r, m0)
        arc = [(D / 2 - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi, 7)[1:-1]]
        back = [(-D / 2 + r - 0.7 * r * math.sin(a), r + r * math.cos(a)) for a in np.linspace(0, math.pi, 5)[1:-1]]
        sec = [(y, 0.0) for y in ys] + arc + [(y, h) for y in ys[::-1]] + back
        ox, oy = rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012)
        edge = [(rng.uniform(4, 9), rng.uniform(0, 6)) for _ in range(2)]
        nx, V = 18, []
        for i in range(nx + 1):
            x = -W / 2 + W * i / nx
            pinch = 1 - 0.75 * max(0.0, abs(2 * i / nx - 1) - 0.86) / 0.14        # the cut ends lie flatter
            for y, z in sec:
                g = 1 + 0.02 * math.sin(edge[int(y > 0)][0] * x * 3 + edge[int(y > 0)][1])
                lie = 0.35 * h * low(x, y) * (k + 1) ** 0.5
                V.append((x + ox + 0.006 * math.sin(9 * y + k), y * g + oy, k * h + r + (z - r) * pinch * 1.02 + lie))
        m, F = len(sec), []
        for i in range(nx):
            for j in range(m):
                a, b = i * m + j, i * m + (j + 1) % m
                F += [(a, b, b + m), (a, b + m, a + m)]
        F += [(0, j + 1, j) for j in range(1, m - 1)] + [(nx * m, nx * m + j, nx * m + j + 1) for j in range(1, m - 1)]
        parts.append((np.array(V, float), np.array(F, np.int64)))
    V, F = merge(*parts)
    V[:, 2] -= V[:, 2].min()
    return [_part((V, F), "wool", tuple(c["color"]))]


def spread_blanket(c, rng):
    """A blanket thrown over a mat, rumpled."""
    L, W, nu, nv = c["length"], c["width"], 18, 12
    f = [(rng.uniform(4, 9), rng.uniform(4, 9), rng.uniform(0, 6)) for _ in range(4)]
    P = np.zeros((nu + 1, nv + 1, 3))
    for i in range(nu + 1):
        for j in range(nv + 1):
            x, y = -L / 2 + L * i / nu, -W / 2 + W * j / nv
            z = sum(math.sin(a * x + b * y + q) for a, b, q in f) / 4
            edge = min(i, nu - i, j, nv - j) / 2
            P[i, j] = (x + 0.02 * z, y + 0.025 * math.sin(3 * x + f[0][2]), c["thickness"] / 2 + c["rumple"] * max(0.0, z) * min(1, edge))
    return [_part(_sheet(P, c["thickness"]), "wool", tuple(c["color"]))]


def _folds(rng, n, uneven=0.45):
    """Uneven folds: a curve in [-1, 1] over t = 0..1 with n folds of
    different widths and depths that shift a little on the way down (s)."""
    w = np.array([1 + rng.uniform(-uneven, uneven) for _ in range(2 * n)])
    at = np.concatenate([[0], np.cumsum(w)]) / w.sum()
    deep = [rng.uniform(1 - uneven, 1) for _ in range(2 * n + 1)]
    slip = [(rng.uniform(2, 5), rng.uniform(0, 6)) for _ in range(3)]

    def f(t, s):
        k = float(np.interp(t + 0.022 * s * sum(math.sin(q * 3 * t + p) for q, p in slip) / 3, at, np.arange(2 * n + 1)))
        i = min(int(k), 2 * n - 1)
        d = deep[i] + (deep[i + 1] - deep[i]) * (k - i)
        return d * math.sin(math.pi * (k + 0.5))
    return f


def window_cloth(c, rng):
    """A worn cloth over a small window, on a rod at the origin along x
    (hook at the origin, room side +y): hanging shut, or drawn to one end of
    the rod and tied. Mended with patches; the hem is frayed."""
    W, H, r = c["width"], c["drop"], c["rod"]
    shut = c["state"] == "closed"
    f = _folds(rng, c["folds"])
    hem = [(rng.uniform(3, 14), rng.uniform(0, 6)) for _ in range(4)]
    nu, nv = c["folds"] * 14, 20
    tie, side, g = c["tie"], c["side"], c["gathered"]

    def at(t, s):
        low = H * s + c["hem"] * s ** 3 * sum(math.sin(a * t + b) for a, b in hem) / 2
        if shut:
            x, y = (t - 0.5) * W, c["depth"] * f(t, s) * (0.35 + 0.65 * min(1, 1.6 * s))
        else:                                 # bunched at one end, narrowest at the tie
            k = 1 - 0.55 * math.exp(-((s - tie) / 0.16) ** 2) + 0.18 * max(0.0, s - tie)
            x = side * (W / 2 - g / 2) + (t - 0.5) * g * k
            y = c["deep"] * f(t, s) * (0.45 + 0.55 * min(1, 3 * s)) * (0.45 + 0.55 * k)
        swag = 0.012 * (0.5 - 0.5 * math.cos(2 * math.pi * c["loops"] * t)) * max(0.0, 1 - 6 * s)
        return np.array([x, y, -r - 0.004 - swag - low])

    def sheet(u, v, nu, nv, lift=0.0):
        P = np.array([[at(u[0] + (u[1] - u[0]) * i / nu, v[0] + (v[1] - v[0]) * j / nv) for j in range(nv + 1)] for i in range(nu + 1)])
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
        return P, P + N * lift
    P, _ = sheet((0, 1), (0, 1), nu, nv)
    V, F = _sheet(P, c["thickness"])
    rgb = np.array([np.array(c["color"]) * (1 - c["dirt"] * min(1, max(0, (-v[2] - r) / H)) ** 3) for v in V])
    parts = [_part((V, F), "wool", rgb)]
    for q in c["patches"]:                    # sewn on over a hole, with coarse stitches
        (u0, v0), (du, dv) = q["at"], q["size"]
        for face in (1, -1):
            _, B = sheet((u0, u0 + du), (v0, v0 + dv), max(6, int(nu * du * 1.5)), 10, face * (c["thickness"] / 2 + 0.0015))
            parts.append(_part(_sheet(B, 0.002), "wool", tuple(q["color"])))
            edge = [*B[0, ::2], *B[1::2, -1], *B[-1, ::2], *B[1::2, 0]]
            mid = B.mean((0, 1))
            for e in edge:
                d = (mid - e) / np.linalg.norm(mid - e)
                parts.append(_part(tube([e - d * 0.004, e + d * 0.007], 0.0011, 3), "twine"))
    lines = []
    for i in range(c["frays"]):               # loose warp ends along the hem
        k = rng.randrange(nu)
        p = P[k, -1] + (P[k + 1, -1] - P[k, -1]) * rng.random()
        L = rng.uniform(*c["fray"])
        lines.append(tube([p + [0, 0, 0.006], p + [rng.uniform(-0.002, 0.002), rng.uniform(-0.002, 0.002), -L * 0.5],
                           p + [rng.uniform(-0.006, 0.006), rng.uniform(-0.004, 0.004), -L]], 0.0008, 3))
    parts.append(_part(merge(*lines), "wool", tuple(np.array(c["color"]) * 0.8)))
    for k in range(c["loops"] + 1):           # cord loops over the rod
        top = at(min(max(k / c["loops"], 0.012), 0.988), 0.0)
        q = r + 0.004
        ring = [(top[0] + 0.002 * math.sin(a), q * math.sin(a), q * math.cos(a)) for a in np.linspace(-2.5, 2.5, 11)]
        parts.append(_part(tube([[top[0], top[1] * 0.5, top[2] - 0.01], *ring, [top[0], top[1] * 0.5, top[2] - 0.012]], 0.0026, 5), "twine"))
    if not shut:                              # the cord that holds it back
        ring = np.array([at(t, tie) for t in np.linspace(0, 1, 60)])
        lo, hi, z = ring.min(0), ring.max(0), ring[:, 2].mean()
        m, a, b = (lo + hi) / 2, (hi[0] - lo[0]) / 2 + 0.006, (hi[1] - lo[1]) / 2 + 0.006
        for dz in (0.0, 0.009):
            parts.append(_part(tube([(m[0] + a * math.cos(t), m[1] + b * math.sin(t), z + dz + 0.002 * math.sin(3 * t)) for t in np.linspace(0, 2 * math.pi, 25)], 0.003, 5), "twine"))
        for dx in (-0.008, 0.01):
            parts.append(_part(tube([(m[0], m[1] + b, z), (m[0] + dx, m[1] + b + 0.008, z - 0.03), (m[0] + dx * 2, m[1] + b + 0.004, z - 0.075)], 0.0026, 5), "twine"))
    return parts


def rod(c, rng):
    """A thin peeled stick along x, not quite straight or even."""
    L, r, n = c["length"], c["radius"], 9
    C = [(-L / 2 + L * i / n, rng.uniform(-1, 1) * c["bend"], 0) for i in range(n + 1)]
    return [_part(tube(C, r, 9), "wood", tuple(c["color"]))]


def drawn_curtain(c, rng):
    """An undyed curtain drawn aside on its pole: hangs from z = 0 at the
    pole's middle (hook at the origin). Gathered small at the rings, the
    cloth falls into fewer, wider and quite uneven folds that lean and
    overhang a little; between the rings the top edge sags."""
    W, H, n, D = c["gathered"], c["drop"], c["pleats"], c["depth"]
    nu, nv = n * 18, 26
    small, wide = _folds(rng, n, 0.5), _folds(rng, c["wide"], c["uneven"])
    hem = [(rng.uniform(3, 12), rng.uniform(0, 6)) for _ in range(3)]
    lean = [(rng.uniform(4, 11), rng.uniform(0, 6), rng.uniform(-1, 1)) for _ in range(4)]
    soft = [(rng.uniform(14, 30), rng.uniform(3, 7), rng.uniform(0, 6)) for _ in range(3)]
    P = np.zeros((nu + 1, nv + 1, 3))
    for i in range(nu + 1):
        t = i / nu
        low = c["hem"] * sum(math.sin(a * t + b) for a, b in hem) / 2
        swag = c["swag"] * abs(math.sin(math.pi * n * t)) ** 1.5
        for j in range(nv + 1):
            s = j / nv
            m = min(1.0, s / c["settle"]) ** 2 * (3 - 2 * min(1.0, s / c["settle"]))
            g = lambda q: (1 - m) * 0.45 * small(q, s) + m * wide(q, 1.5 * s)
            y = D * g(t) + c["soft"] * m * sum(math.sin(a * t + b * s + q) for a, b, q in soft) / 3
            over = (g(min(1.0, t + 0.012)) - g(max(0.0, t - 0.012))) * g(t)           # folds roll over at their crests
            x = (t - 0.5) * W * (1 + c["flare"] * s ** 1.5) - c["roll"] * m * over
            x += c["lean"] * s * sum(k * math.sin(a * t + q) for a, q, k in lean) / 2
            P[i, j] = (x, y, -c["pole"] - 0.012 - (H - 0.012) * s - low * s ** 4 - swag * max(0.0, 1 - 7 * s) + 0.25 * y * s ** 6)
    parts = [_part(_sheet(P, c["thickness"]), "linen", tuple(c["color"]))]
    r = c["pole"] + 0.007
    for k in range(n + 1):          # cord loops over the pole
        x = (k / n - 0.5) * W * 0.97
        ring = [(x + 0.004 * math.sin(a), r * math.sin(a), r * math.cos(a) - (0.012 if math.cos(a) < -0.6 else 0)) for a in np.linspace(0, 2 * math.pi, 11)]
        parts.append(_part(tube(ring, 0.004, 4), "twine"))
    return parts


def cloak(c, rng):
    """A cloak hung by its neck on a peg (hook at the origin), falling in
    folds; the wall is toward -y."""
    W, H, nu, nv = c["width"], c["length"], 84, 30
    f = _folds(rng, c["folds"], 0.6)
    side = [(rng.uniform(4, 9), rng.uniform(0, 6)) for _ in range(2)]
    hem = [(rng.uniform(2, 7), rng.uniform(0, 6)) for _ in range(3)]
    P = np.zeros((nu + 1, nv + 1, 3))
    for i in range(nu + 1):
        u = i / nu
        t = 2 * u - 1
        a, b = side[int(t > 0)]
        for j in range(nv + 1):
            s = j / nv
            # From the neck the cloth falls almost straight; its edges wander.
            w = W / 2 * (0.13 + 0.62 * min(1.0, s * 2.4) ** 0.6 + 0.2 * s) * (1 + 0.07 * math.sin(a * s + b))
            drop = 0.035 * abs(t) ** 1.5 + H * s * (1 - 0.13 * t * t + c["askew"] * t)
            drop += c["hem"] * s ** 4 * sum(math.sin(p * u + q) for p, q in hem) / 2
            y = c["depth"] * ((0.25 + 0.4 * min(1, 1.5 * s)) * f(u, 2 * s) + 0.45 * (1 - t * t) * (1 - 0.4 * s))
            P[i, j] = (t * w, y, 0.012 - drop)
    return [_part(_sheet(P, c["thickness"]), "wool", tuple(c["color"]))]


def rolled_sail(c, rng):
    """A spare sail rolled up and tied, along x."""
    L, R = c["length"], c["radius"]
    seg, n = 30, 70
    wr = [(rng.randint(2, 7), rng.uniform(3, 16), rng.uniform(0, 6)) for _ in range(5)]
    loose = [(rng.uniform(4, 11), rng.uniform(0, 6)) for _ in range(3)]

    def rad(t, a):
        """The roll's surface: drawn in at the ties, slack and creased between."""
        d = min(abs(t - q) for q in c["ties"])
        k = 1 - 0.27 * math.exp(-(d / 0.028) ** 2) + 0.05 * sum(math.sin(p * t + q) for p, q in loose) / 3
        k *= 1 + 0.035 * sum(math.sin(m * a + p * t + q) for m, p, q in wr) / 2
        return R * k * (1 + 0.05 * ((a / (2 * math.pi)) % 1))            # the free edge stands proud along one line
    slope = rng.uniform(-0.5, 0.5)
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        for j in range(seg):
            a = 2 * math.pi * j / seg
            r = rad(t, a)
            V.append((-L / 2 + L * t, r * math.cos(a + slope * t), r * math.sin(a + slope * t)))
    for i in range(n):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    lo = min(v[2] for v in V)
    parts, turns = [], c["turns"]
    for e, sg in ((0, -1), (n * seg, 1)):        # each end: the coils of cloth, sunk between them
        k0, m = len(V), 9
        for q in range(1, m + 1):
            for j in range(seg):
                a = 2 * math.pi * j / seg
                f = 1 - q / m
                y, z = V[e + j][1] * f, V[e + j][2] * f
                dip = 0.011 * (0.5 - 0.5 * math.cos(2 * math.pi * (turns * f + j / seg))) + 0.004 * q
                V.append((sg * (L / 2 - dip), y, z))
        for q in range(m):
            for j in range(seg):
                a, b = (e if q == 0 else k0 + (q - 1) * seg) + j, (e if q == 0 else k0 + (q - 1) * seg) + (j + 1) % seg
                c0, d0 = k0 + q * seg + j, k0 + q * seg + (j + 1) % seg
                F += [(a, d0, c0), (a, b, d0)] if sg > 0 else [(a, c0, d0), (a, d0, b)]
    parts.append(_part((np.array(V, float) - [0, 0, lo], np.array(F, np.int64)), "linen", tuple(c["color"])))
    for t in c["ties"]:                          # two turns of cord, knotted
        for dx in (-0.006, 0.006):
            ring = [(-L / 2 + L * t + dx, (rad(t, a) + 0.004) * math.cos(a + slope * t), (rad(t, a) + 0.004) * math.sin(a + slope * t) - lo) for a in np.linspace(0, 2 * math.pi, 31)]
            parts.append(_part(tube(ring, 0.0055, 5), "twine"))
        a = 1.9
        k = np.array([-L / 2 + L * t, (rad(t, a) + 0.007) * math.cos(a), (rad(t, a) + 0.007) * math.sin(a) - lo])
        for d in ((0.02, 0.035, -0.03), (-0.02, 0.028, -0.045)):
            parts.append(_part(tube([k, k + np.array(d) * [0.6, 0.5, 0.2], k + np.array(d) * [1, 0.55, 1]], 0.0045, 5), "twine"))
    return parts


def sack(c, rng):
    """A half-empty sack of goat hair, its mouth slumped over."""
    R, H, seg = c["radius"], c["height"], 34
    prof = [(0.0, 0.0), (0.82, 0.0), (1.0, 0.12), (1.04, 0.3), (0.92, 0.5), (0.66, 0.66), (0.5, 0.78), (0.6, 0.92), (0.66, 1.0),
            (0.6, 0.99), (0.44, 0.8), (0.3, 0.7), (0.0, 0.68)]
    V, F = lathe([(r * R, z * H) for r, z in prof], seg)
    ph = rng.uniform(0, 6)
    for v in V:
        a, s = math.atan2(v[1], v[0]), v[2] / H
        k = 1 + 0.07 * math.sin(5 * a + ph) * min(1, s * 2) + 0.05 * math.sin(2 * a + ph)
        v[:2] *= k
        lean = max(0.0, s - 0.55)
        v[0] += lean * R * 0.9
        v[2] -= lean * H * 0.35 * (1 + math.cos(a)) * 0.5
    V[:, 2] -= V[:, 2].min()
    return [_part((V, F), "sacking", tuple(c["color"]))]


# ------------------------------------------------------------ wood

def _plank(L, W, T, rng, wave=0.004):
    """A hewn board along x, its long edges not quite straight."""
    n = 8
    V = []
    e = [[rng.uniform(-wave, wave) for _ in range(n + 1)] for _ in range(2)]
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        for y, z in ((-W / 2 + e[0][i], 0), (W / 2 + e[1][i], 0), (W / 2 + e[1][i], T), (-W / 2 + e[0][i], T)):
            V.append((x, y, z))
    F = []
    for i in range(n):
        for j in range(4):
            a, b = 4 * i + j, 4 * i + (j + 1) % 4
            F += [(a, a + 4, b + 4), (a, b + 4, b)]
    F += [(0, 1, 2), (0, 2, 3), (4 * n, 4 * n + 2, 4 * n + 1), (4 * n, 4 * n + 3, 4 * n + 2)]
    return np.array(V, float), np.array(F, np.int64)


def board(c, rng):
    return [_part(_plank(*c["size"], rng, c.get("wave", 0.004)), "wood", tuple(c["color"]))]


def chest(c, rng):
    """A plain plank chest: boards pegged with dowels, a loose lid with two
    battens; no iron anywhere."""
    L, W, H, t = *c["size"], c["board"]
    ft, parts = c["foot"], []
    col = lambda: _shade(c["color"], 0.12, rng)
    n = 2
    h = (H - ft - t) / n
    for k in range(n):                       # front and back, two boards high
        for sy in (-1, 1):
            parts.append(_part(_box(L, t, h - 0.003, cy=sy * (W / 2 - t / 2), z0=ft + k * h), "wood", col()))
        for sx in (-1, 1):
            parts.append(_part(_box(t, W - 2 * t - 0.002, h - 0.003, cx=sx * (L / 2 - t * 1.6), z0=ft + k * h), "wood", col()))
    for sx in (-1, 1):                       # corner posts, which are the feet
        for sy in (-1, 1):
            parts.append(_part(_box(t * 1.4, t * 1.2, H - t - 0.004, cx=sx * (L / 2 - t * 0.7), cy=sy * (W / 2 + t * 0.55)), "wood", col()))
            for k in range(n):               # dowel ends
                parts.append(_part(_turned(lathe([(0, 0), (0.008, 0), (0.007, 0.006), (0, 0.007)], 6), "x", -90 * sy,
                                           (sx * (L / 2 - t * 0.7), sy * (W / 2 + t * 1.15), ft + (k + 0.5) * h)), "wood", tuple(np.array(c["color"]) * 0.6)))
    parts.append(_part(_box(L - 2 * t, W - 2 * t, t * 0.8, z0=ft), "wood", col()))
    for k in (-1, 1):                        # the lid, two boards
        V, F = _plank(L + 0.05, W / 2 + t - 0.002, t, rng, 0.002)
        parts.append(_part((V + [0, k * (W / 4 + t / 2), H - t], F), "wood", col()))
    return parts


def stool(c, rng):
    """A block of a seat on three splayed legs."""
    R, H, T = c["radius"], c["height"], c["top"]
    V, F = lathe([(0, H - T), (R * 0.94, H - T), (R, H - T * 0.5), (R * 0.97, H), (0, H)], 13)
    V[:, :2] *= np.array([1 + rng.uniform(-0.03, 0.03) for _ in V])[:, None]
    parts = [_part((V, F), "wood", tuple(c["color"]))]
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        u = np.array([math.cos(a), math.sin(a)])
        parts.append(_part(tube([(*(u * R * 0.92), 0.0), (*(u * R * 0.55), H - T * 0.5)], c["leg"], 7), "wood", _shade(c["color"], 0.12, rng)))
    return parts


def jar_lid(c, rng):
    """A turned-over wooden disc with a knob, over a jar's mouth."""
    R, T = c["radius"], c["thickness"]
    return [_part(lathe([(0, 0), (R, 0), (R * 1.02, T * 0.6), (R * 0.95, T), (c["knob"], T), (c["knob"] * 1.2, T + c["knob"]), (0, T + c["knob"] * 1.1)], 14),
                  "wood", tuple(c["color"]))]


def ladle(c, rng):
    """A wooden ladle, lying along x, bowl at -x."""
    r, L = c["bowl"], c["length"]
    w = 0.005
    out = [(0, 0), (r * 0.6, r * 0.12), (r, r * 0.65), (r - w, r * 0.67), (r * 0.55, r * 0.12 + w), (0, w)]
    V, F = lathe(out, 12)
    n = 7
    path = [(r * 0.9 + (L - r) * i / n, 0, r * 0.55 + c["rise"] * (i / n) ** 1.5) for i in range(n + 1)]
    return [_part(merge((V, F), tube(path, c["handle"], 6)), "wood", tuple(c["color"]))]


def scoop(c, rng):
    """A salt scoop hollowed from one piece, lying along x."""
    L, W, D = c["blade"]
    n, m, V, F = 6, 6, [], []
    for layer in (0, 1):
        for i in range(n + 1):
            t = i / n
            hw = W / 2 * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.25 + t * 0.75)))
            for j in range(m + 1):
                a = math.pi * j / m
                q = 1 - layer * 0.16
                V.append((-L * t, hw * q * math.cos(a), D - D * q * math.sin(a) * (1 - 0.7 * t ** 3) + layer * 0.001))
    k = (n + 1) * (m + 1)
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            b = a + m + 1
            F += [(a, a + 1, b + 1), (a, b + 1, b), (k + a, k + b + 1, k + a + 1), (k + a, k + b, k + b + 1)]
    rim = [i * (m + 1) for i in range(n + 1)] + [n * (m + 1) + j for j in range(1, m + 1)] + [i * (m + 1) + m for i in range(n - 1, -1, -1)] + list(range(m - 1, 0, -1))
    for a, b in zip(rim, rim[1:] + rim[:1]):
        F += [(a, b, k + b), (a, k + b, k + a)]
    back = [(0, j + 1, j) for j in range(1, m)]
    V = np.array(V, float)
    h = tube([(-0.004, 0, D * 0.45), (c["handle"] * 0.5, 0, D * 0.6), (c["handle"], 0, D * 0.62)], c["grip"], 7)
    return [_part(merge((V, np.array(F + back, np.int64)), h), "wood", tuple(c["color"]))]


def oar(c, rng):
    """An oar along x: round shaft, long narrow blade at +x."""
    L, r, bl, bw, bt = c["length"], c["shaft"], *c["blade"]
    n, seg, V, F = 14, 8, [], []
    for i in range(n + 1):
        x = L * i / n
        t = min(max((x - (L - bl)) / bl, 0), 1)
        s = t * t * (3 - 2 * t) if t < 0.5 else 0.5 + 0.5 * min(1, (t - 0.5) * 3)
        s = min(1, t * 2.4)
        grip = 0.8 if x < 0.14 else 1.0
        ry, rz = (1 - s) * r * grip + s * bw / 2, (1 - s) * r * grip + s * bt / 2
        if i == n:
            ry *= 0.8
        for j in range(seg):
            a = 2 * math.pi * (j + 0.5) / seg
            V.append((x - L / 2, ry * math.cos(a), rz * math.sin(a)))
    for i in range(n):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    F += [(0, j, j + 1) for j in range(1, seg - 1)] + [(n * seg, n * seg + j + 1, n * seg + j) for j in range(1, seg - 1)]
    V = _bent(np.array(V, float), 2, 0, rng.uniform(-0.012, 0.012))
    return [_part((V - [0, 0, V[:, 2].min()], np.array(F, np.int64)), "wood", tuple(c["color"]))]


def bucket(c, rng):
    """A wooden bucket hollowed from a log, with a rope handle and its rope
    coiled beside it (no staves, no hoops)."""
    R, H, t = c["radius"], c["height"], c["wall"]
    V, F = lathe([(0, 0), (R * 0.9, 0), (R, H * 0.5), (R * 0.97, H), (R * 0.97 - t, H), (R * 0.95 - t, t * 1.5), (0, t * 1.5)], 26)
    a = np.arctan2(V[:, 1], V[:, 0])
    V[:, :2] *= (1 + 0.02 * np.sin(2 * a + rng.uniform(0, 6)) + 0.012 * np.sin(5 * a + rng.uniform(0, 6)))[:, None]
    V[:, 2] += (V[:, 2] > H * 0.9) * 0.004 * np.sin(3 * a + 1)
    dark = 1 - 0.45 * np.clip(1 - V[:, 2] / (H * 0.4), 0, 1)          # wet-stained toward the foot
    parts = [_part((V, F), "wood", np.outer(dark, c["color"]))]
    r = R * 0.97 - t / 2
    arch = [(r * math.cos(a) * 0.98, 0.35 * r * math.sin(a) * math.sin(a), H - 0.03 + (c["handle"] + 0.03) * math.sin(a) ** 0.8) for a in np.linspace(0, math.pi, 13)]
    ropes = [rope(arch, c["rope"], 6)]
    cx, k = R + c["coil"] + 0.03, []
    for i in range(int(c["turns"] * 14) + 1):
        a = 2 * math.pi * i / 14
        q = c["coil"] * (1 - 0.05 * (i // 14)) * (1 + 0.04 * math.sin(3 * a + i // 14))
        k.append((cx + q * math.cos(a), q * math.sin(a), c["rope"] + 0.9 * c["rope"] * 2 * (i / 14)))
    ropes.append(rope(k, c["rope"], 6))
    V, F, uv = merge_uv(*ropes)
    parts.append((V, F, uv, "palm_rope", GREY))
    return parts


def trough(c, rng):
    """A shallow wooden kneading trough hollowed from a half log."""
    L, W, H, t = *c["size"], c["wall"]
    n, seg = 10, 9
    V, F = [], []
    for layer in (0, 1):
        for i in range(n + 1):
            x = 2 * i / n - 1
            e = (1 - 0.35 * x ** 6)
            for j in range(seg + 1):
                a = math.pi * j / seg
                hw = (W / 2 - layer * t) * e
                dep = (H - layer * t * 1.4) * (1 - 0.12 * x ** 6)
                y, z = hw * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), H - dep * math.sin(a) ** 0.55
                V.append((x * (L / 2 - layer * t * 1.6), y, z))
    k = (n + 1) * (seg + 1)
    for i in range(n):
        for j in range(seg):
            a, b = i * (seg + 1) + j, (i + 1) * (seg + 1) + j
            F += [(a, a + 1, b + 1), (a, b + 1, b), (k + a, k + b + 1, k + a + 1), (k + a, k + b, k + b + 1)]
    for lay, base, flip in ((0, 0, 1), (0, n * (seg + 1), -1), (1, k, -1), (1, k + n * (seg + 1), 1)):
        f = [(base, base + j, base + j + 1) for j in range(1, seg)]
        F += f if flip < 0 else [q[::-1] for q in f]
    rim = [i * (seg + 1) for i in range(n + 1)] + [i * (seg + 1) + seg for i in range(n, -1, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        F += [(a, b, k + b), (a, k + b, k + a)]
    V = np.array(V, float)
    V[:, 2] -= V[:, 2].min()
    parts = [_part((V, np.array(F, np.int64)), "wood", tuple(c["color"]))]
    if "dough" in c:
        B, G = _blob(c["dough"], rng, 12, 6, 0.04)
        parts.append(_part((B + [L * 0.12, 0, t * 1.4 + 0.004], G), "produce", (0.66, 0.57, 0.42)))
    return parts


def firewood(c, rng):
    """A few sticks, laid in a heap along x."""
    parts, r1 = [], max(c["radius"])
    rows = c["rows"]
    z = 0.0
    for k, n in enumerate(rows):
        for i in range(n):
            L, r = rng.uniform(*c["length"]), rng.uniform(*c["radius"])
            y = (i - (n - 1) / 2) * r1 * 2.05 + rng.uniform(-0.003, 0.003)
            sk = rng.uniform(-0.008, 0.008)
            path = [(-L / 2, y - sk, r), (-L * 0.1, y + 0.004, r + 0.003), (L / 2, y + sk, r)]
            fat = r
            if "crook" in c:                         # a branch: bent, thicker at one end, broken off short
                w = [rng.uniform(-1, 1) * c["crook"] for _ in range(7)]
                path = [(L * (k / 6 - 0.5), y + w[k], r + abs(w[-k - 1]) * 0.4) for k in range(7)]
                fat = [r * (1.12 - 0.07 * k) * rng.uniform(0.9, 1.08) for k in range(7)]
            parts.append(_part(tuple(q if i_ else q + [rng.uniform(-0.03, 0.03), 0, z] for i_, q in enumerate(tube(path, fat, 8 if "crook" in c else 6))), c.get("mat", "bark"), _shade(c["color"], 0.2, rng)))
        z += r1 * 1.75
    return parts


def broom(c, rng):
    """A bundle of twigs bound to a stick: upright, twigs down."""
    H, B, R = c["height"], c["brush"], c["spread"]
    parts = [_part(tube([(0, 0, B * 0.6), (0.006, 0, H * 0.6), (0, 0.004, H)], c["stick"], 7), "wood", tuple(c["color"]))]
    tw = []
    for i in range(c["twigs"]):
        a, q = 2.399963 * i, math.sqrt((i + 0.5) / c["twigs"])
        u = np.array([math.cos(a), math.sin(a)])
        top = u * q * 0.022 + u * c["stick"] * 0.8
        tw.append(tube([(*(u * q * R * rng.uniform(0.8, 1.05)), rng.uniform(0, 0.025)), (*(top * 1.2), B * 0.72), (*top, B)], 0.0028, 3))
    parts.append(_part(merge(*tw), "reed", (0.42, 0.33, 0.19)))
    for z in (B * 0.75, B * 0.88):
        parts.append(_part(tube([(0.038 * math.cos(a), 0.038 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 11)], 0.005, 4), "twine"))
    return parts


def wedge(c, rng):
    L, W, H = c["size"]
    V = np.array([(0, -W / 2, 0), (L, -W / 2, 0), (L, W / 2, 0), (0, W / 2, 0), (L, -W / 2, H), (L, W / 2, H)], float)
    F = [(0, 2, 1), (0, 3, 2), (1, 2, 5), (1, 5, 4), (0, 1, 4), (2, 3, 5), (0, 4, 5), (0, 5, 3)]
    return [_part((V, np.array(F, np.int64)), "wood", tuple(c["color"]))]


# ------------------------------------------------------------ food, clay, stone

def filled_basket(c, rng):
    """A small palm basket heaped with lentils or dried figs."""
    q = c["basket"]
    (V, F, uv), (V2, F2, uv2) = props.basket(q, rng)
    parts = [(V, F, uv, "palm_plait", GREY), (V2, F2, uv2, "palm_rope", GREY)]
    z = q["height"] * c["full"]
    r = q["base"] - q["wall"] + (q["radius"] - q["base"]) * c["full"] - 0.003
    n, seg = 5, 20
    top = lathe([(r * i / n, z + c["heap"] * (1 - (i / n) ** 2)) for i in range(n, 0, -1)] + [(0, z + c["heap"])], seg)
    parts.append(_part(top, "produce", tuple(c["color"])))
    for i in range(c["pieces"]):
        q_ = math.sqrt((i + 0.5) / c["pieces"]) * 0.93
        a = 2.399963 * i + rng.uniform(-0.1, 0.1)
        s = np.array(c["piece"]) * rng.uniform(0.85, 1.1)
        B, G = _blob(s, rng, 7, 4, 0.08)
        B = _rot(_rot(B, "x", rng.uniform(-25, 25)), "z", rng.uniform(0, 360))
        parts.append(_part((B + [r * q_ * math.cos(a), r * q_ * math.sin(a), z + c["heap"] * (1 - q_ * q_) - s[2] * 0.35], G), "produce", _shade(c["color"], 0.25, rng)))
    return parts


def onions(c, rng):
    """A plaited string of onions, hung by a loop (hook at the origin)."""
    L, parts = c["length"], []
    line = [(0, 0.008 * math.sin(k), -L * k / 8) for k in range(9)]
    parts.append(_part(tube([(-0.0, 0, 0.012), (0.014, 0, 0.0), (0.004, 0, -0.03)], 0.004, 4), "twine"))
    parts.append(_part(tube(line, 0.009, 5), "reed", (0.45, 0.36, 0.2)))
    n = c["count"]
    for i in range(n):
        d = rng.uniform(*c["bulb"])
        a = 2.399963 * i
        V, F = lathe([(0, 0), (0.3, 0.05), (0.5, 0.4), (0.42, 0.72), (0.12, 0.95), (0.05, 1.2), (0, 1.22)], 9)
        V = _rot(V * d, "y", 55)
        V = _rot(V, "z", math.degrees(a))
        u = np.array([math.cos(a), math.sin(a), 0])
        lean = V.mean(0)
        parts.append(_part((V - lean + u * d * 0.52 * np.array([1, 0.8, 0]) + [0, 0, -0.09 - (L - 0.09) * i / (n - 1)], F), "produce", _shade(c["color"], 0.2, rng)))
    return parts


def salt_bowl(c, rng):
    V, F = props.bowl(c, rng)
    r = c["radius"] * 0.8
    top = lathe([(r, c["height"] * 0.55), (r * 0.6, c["height"] * 0.72), (0, c["height"] * 0.85)], c["segments"])
    top[0][:, 2] += [rng.uniform(-0.003, 0.003) for _ in top[0]]
    return [_part((V, F), "terracotta"), _part(top, "salt")]


def mended_bowl(c, rng):
    """A bowl with a bite out of its rim and an old crack filled with pitch."""
    V, F = props.bowl(c, rng)
    H, R = c["height"], c["radius"]
    a0, w = math.radians(c["chip"]["deg"]), math.radians(c["chip"]["width_deg"])
    a = np.abs((np.arctan2(V[:, 1], V[:, 0]) - a0 + math.pi) % (2 * math.pi) - math.pi)
    k = np.clip(1 - a / w, 0, 1) * (V[:, 2] > H * 0.7)
    V[:, 2] -= k * c["chip"]["deep"]
    b = a0 + math.radians(c["crack_deg"])
    crack = [(r * R * math.cos(b + s), r * R * math.sin(b + s), z * H) for r, z, s in
             ((0.985, 1.0, 0.0), (1.012, 0.8, 0.06), (0.93, 0.62, -0.03), (0.86, 0.46, 0.05), (0.7, 0.26, 0.0))]
    return [_part((V, F), "terracotta"), _part(tube(crack, 0.0028, 4), "produce", (0.05, 0.035, 0.025))]


def clay_doll(c, rng):
    """A child's doll pinched from clay: a peg of a body with stubs for arms
    and a plain knob for a head. No face."""
    H, W = c["height"], c["width"]
    body = lathe([(0, 0), (W * 0.42, 0), (W * 0.45, H * 0.1), (W * 0.27, H * 0.45), (W * 0.33, H * 0.62), (W * 0.15, H * 0.74),
                  (W * 0.2, H * 0.84), (W * 0.19, H * 0.94), (0, H)], 9)
    body[0][:, :2] *= np.array([1 + rng.uniform(-0.06, 0.06) for _ in body[0]])[:, None]
    parts = [body]
    for s in (-1, 1):
        parts.append(tube([(s * W * 0.18, 0, H * 0.6), (s * W * 0.42, 0.002, H * 0.56), (s * W * 0.52, 0.004, H * 0.5)], W * 0.09, 6))
    V, F = merge(*parts)
    V = V * [1, 0.75, 1]
    V = _rot(V, "x", -90)                  # lying on its back
    V[:, 2] -= V[:, 2].min()
    return [_part((V, F), "clay_oven", tuple(c["color"]))]


def field_block(c, rng):
    """A flat-topped fieldstone to sit on."""
    L, W, H = c["size"]
    n = 11
    out = []
    for k, (s, z) in enumerate(((0.9, 0), (1.0, 0.25), (1.0, 0.7), (0.93, 0.93), (0.78, 1.0))):
        out.append([(s, z)] * n)
    jit = [1 + rng.uniform(-0.1, 0.1) for _ in range(n)]
    V = []
    for ring in out:
        for j, (s, z) in enumerate(ring):
            a = 2 * math.pi * j / n
            e = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -0.25
            V.append((L / 2 * s * jit[j] * e * math.cos(a), W / 2 * s * jit[j] * e * math.sin(a), H * z + (rng.uniform(-0.006, 0.006) if z else 0)))
    F = []
    for i in range(len(out) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F += [(a, b, b + n), (a, b + n, a + n)]
    last = (len(out) - 1) * n
    F += [(0, j + 1, j) for j in range(1, n - 1)] + [(last, last + j, last + j + 1) for j in range(1, n - 1)]
    return [_part((np.array(V, float), np.array(F, np.int64)), c.get("mat", "basalt"))]


def hearth_stones(c, rng):
    """Three stones round a fire: each a rough block, turned to the middle."""
    parts = []
    for k in range(3):
        q = dict(c, size=[s * rng.uniform(0.9, 1.1) for s in c["stone"][:2]] + [c["stone"][2]])
        (V, F, _, mat, rgb), = field_block(q, rng)
        a = 90 + 120 * k + rng.uniform(-8, 8)
        V = _rot(V, "z", a + 90)
        parts.append((V + [c["ring"] * math.cos(math.radians(a)), c["ring"] * math.sin(math.radians(a)), 0], F, None, mat, rgb))
    parts.append(_part(_blob(c["ash"], rng, 16, 6, 0.1), "ash"))
    for k in range(c["sticks"]):             # half-burnt ends, pushed in between the stones
        a = math.radians(150 + 120 * k + rng.uniform(-12, 12))
        u = np.array([math.cos(a), math.sin(a), 0])
        parts.append(_part(tube([u * 0.03 + [0, 0, 0.045], u * c["ring"] * 0.8 + [0, 0, 0.04]], 0.012, 6), "bark", (0.05, 0.045, 0.04)))
    return parts


def dust(c, rng):
    """A spill of flour: thin, with a ragged edge."""
    n, V, F = 16, [(0, 0, c["height"])], []
    for i, (r, z) in enumerate(((0.35, 0.8), (0.7, 0.35), (1.0, 0.0))):
        for j in range(n):
            a = 2 * math.pi * j / n
            k = r * c["radius"] * (1 + 0.22 * math.sin(3 * a + 1) + rng.uniform(-0.12, 0.12) * r)
            V.append((k * math.cos(a), k * math.sin(a) * 0.75, z * c["height"]))
    F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(2):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            F += [(a, a + n, b + n), (a, b + n, b)]
    return [_part((np.array(V, float), np.array(F, np.int64)), "flour")]


# ------------------------------------------------------------ fishing, tools

def float_string(c, rng):
    """Wooden net floats threaded on a cord, in a loose loop."""
    n, R = c["count"], c["loop"]
    parts, path = [], []
    for i in range(n * 3 + 1):
        a = 2 * math.pi * i / (n * 3)
        path.append((R * math.cos(a) * 1.25, R * math.sin(a) * (1 + 0.15 * math.sin(2 * a)), c["float"][1] / 2))
    parts.append(_part(tube(path, 0.003, 4), "twine"))
    for i in range(n):
        p = np.array(path[i * 3])
        d = np.array(path[i * 3 + 1]) - path[i * 3 - 1 if i else -2]
        L, D = c["float"]
        V, F = lathe([(0, -L / 2), (D * 0.36, -L / 2), (D / 2, -L * 0.2), (D / 2, L * 0.2), (D * 0.36, L / 2), (0, L / 2)], 9)
        V = _rot(V * rng.uniform(0.93, 1.0), "y", 90)
        V = _rot(V, "z", math.degrees(math.atan2(d[1], d[0])) + rng.uniform(-8, 8))
        V[:, 2] -= V[:, 2].min()
        parts.append(_part((V + [p[0], p[1], 0], F), "wood", _shade(c["color"], 0.15, rng)))
    return parts


def netting_needle(c, rng):
    """A flat wooden netting needle wound with twine, along x."""
    L, W, T = c["size"]
    V, F = _plank(L, W, T, rng, 0.0)
    V[:, 1] *= np.where(V[:, 0] > L * 0.3, 0.45, 1.0)
    w = [(x, W * 0.56 * math.copysign(1, math.sin(i * math.pi + 0.5)), T * (0.5 + 0.9 * math.cos(i * math.pi))) for i, x in enumerate(np.linspace(-L * 0.3, L * 0.15, 12))]
    return [_part((V + [0, 0, 0.004], F), "wood", tuple(c["color"])), _part(tube([(x, y, max(z, 0.002) + 0.004) for x, y, z in w], 0.002, 3), "twine")]


def _net_mound(c, rng):
    """A net thrown down in a heap: folds lying over folds, with its meshes
    showing all over it and slack loops round the foot."""
    R, H, seg, rings = c["radius"], c["height"], 44, 18
    lob = [(rng.randint(2, 6), rng.uniform(0, 6), rng.uniform(0.5, 1)) for _ in range(4)]
    rol = [(rng.randint(2, 5), rng.uniform(5, 11), rng.uniform(0, 6)) for _ in range(4)]

    def at(t, a):                               # t: 0 at the top, 1 at the foot
        edge = 1 + 0.13 * sum(k * math.sin(m * a + q) for m, q, k in lob) / 2
        r = R * edge * math.sin(min(1, t * 1.02) * math.pi / 2) ** 0.85
        z = H * max(0.0, 1 - t ** 2.2) * (1 + 0.32 * sum(math.sin(m * a + p * t + q) for m, p, q in rol) / 3 * min(1, 3 * t))
        return np.array([1.25 * r * math.cos(a), r * math.sin(a), max(z, 0.0)])
    V = [at(0, 0)] + [at((i + 1) / rings, 2 * math.pi * j / seg) for i in range(rings) for j in range(seg)]
    F = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(rings - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    last = 1 + (rings - 1) * seg
    F += [(last, last + (j + 1) % seg, last + j) for j in range(1, seg - 1)]
    parts = [_part((np.array(V), np.array(F, np.int64)), "twine", (0.36, 0.34, 0.31))]
    lines, m = [], c.get("strands", 26)
    for sg in (-1, 1):                          # the net's own diamonds, over the heap
        for k in range(m):
            off, wob = (2 * (k + 0.5 + rng.uniform(-0.25, 0.25)) / m - 1) * 1.2, (rng.uniform(3, 6), rng.uniform(0, 6))
            run = []
            for q in np.linspace(-1.3, 1.3, 40):
                e = off + 0.09 * math.sin(wob[0] * q + wob[1])
                x, y = R * 1.25 * (q * 0.8 - sg * e * 0.6), R * (sg * q * 0.6 + e * 0.8)
                a = math.atan2(y, x / 1.25)
                f = (math.hypot(x / 1.25, y) / math.hypot(*(at(1.0, a)[:2] / [1.25, 1]))) ** (1 / 0.85)
                if f < 1:
                    run.append(at(math.asin(f) * 2 / math.pi / 1.02, a) + [0, 0, 0.0025])
                elif run:
                    break
            if len(run) > 2:
                lines.append(tube(run, 0.0022, 3))
    for k in range(c.get("loops", 9)):          # slack meshes round the foot
        a0, w = rng.uniform(0, 2 * math.pi), rng.uniform(0.12, 0.3)
        out = rng.uniform(1.04, 1.16)
        P = []
        for q in np.linspace(0, 1, 9):
            p = at(1.0, a0 + (q - 0.5) * w)
            p[:2] *= 0.97 + (out - 0.97) * math.sin(math.pi * q)
            p[2] = 0.004
            P.append(p)
        lines.append(tube(P, 0.0028, 4))
    parts.append(_part(merge(*lines), "twine", (0.62, 0.6, 0.55)))
    return parts


def net_heap(c, rng):
    return _net_mound(c, rng)


def mending_net(c, rng):
    """A net pulled half out of its heap to be mended: a low heap with a flap
    of open meshes lying in front of it."""
    parts = _net_mound({"radius": c["radius"], "height": c["height"], "strands": 18, "loops": 5}, rng)
    L, W, n, m = *c["flap"], *c["meshes"]
    knots = {}
    for i in range(n + 1):
        for j in range(m + 1):
            if (i + j) % 2 == 0:
                x = c["radius"] * 0.75 + L * i / n
                y = -W / 2 + W * j / m + rng.uniform(-0.006, 0.006)
                drop = c["height"] * 0.55 * max(0.0, 1 - i / (n * 0.35))
                knots[i, j] = (x + rng.uniform(-0.006, 0.006), y, 0.004 + drop)
    lines = []
    for (i, j), p in knots.items():
        for q in ((i + 1, j + 1), (i + 1, j - 1)):
            if q in knots and not (c["tear"][0] <= i <= c["tear"][1] and c["tear"][2] <= j <= c["tear"][3]):
                lines.append(tube([p, knots[q]], 0.0022, 3))
    parts.append(_part(merge(*lines), "twine"))
    return parts


def gutting_knife(c, rng):
    """A short iron blade in a bone handle, lying on its side, along x."""
    L, W = c["blade"]
    V = np.array([(0, -W / 2, 0), (0, W / 2, 0), (L * 0.7, W / 2, 0), (L, -W * 0.3, 0), (L * 0.6, -W / 2, 0)], float)
    V = np.concatenate([V, V + [0, 0, 0.0025]])
    F = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (5, 6, 7), (5, 7, 8), (5, 8, 9)] + \
        [t for i in range(5) for t in ((i, (i + 1) % 5, (i + 1) % 5 + 5), (i, (i + 1) % 5 + 5, i + 5))]
    V += [0, 0, c["handle"][1] * 0.45]
    r = c["handle"][1] / 2
    h = lathe([(0, 0), (r * 0.9, 0), (r, c["handle"][0] * 0.5), (r * 1.15, c["handle"][0] * 0.95), (0, c["handle"][0])], 8)
    H = _rot(h[0], "y", -90)
    H[:, 2] = H[:, 2] * 0.8 + r * 0.8
    return [_part((V, np.array(F, np.int64)), "iron"), _part((H, h[1]), "produce", (0.62, 0.56, 0.44))]


def water_skin(c, rng):
    """A goatskin for water, hung by a cord (hook at the origin)."""
    L, W, D = c["size"]
    prof = [(0.0, 0.0), (0.32, 0.03), (0.5, 0.22), (0.48, 0.48), (0.3, 0.74), (0.13, 0.86), (0.09, 0.93), (0.12, 1.0), (0, 1.0)]
    fine = np.linspace(0, 1, 27)
    keys = np.linspace(0, 1, len(prof))
    curve = [(float(np.interp(k, keys, [p[0] for p in prof])), float(np.interp(k, keys, [p[1] for p in prof]))) for k in fine]
    for _ in range(2):                          # the corners of the outline rounded off
        curve = [curve[0], *[tuple((np.array(a) + 2 * np.array(b) + c_) / 4) for a, b, c_ in zip(curve, curve[1:], curve[2:])], curve[-1]]
    V, F = lathe(curve, 28)
    V = V * [W, D, L]
    V[:, 0] += 0.12 * W * np.sin(V[:, 2] / L * 3)
    top = np.array([0, 0, -c["cord"]])
    neck = V[V[:, 2] > L * 0.92].mean(0)
    V = V - neck + top
    parts = [_part((V, F), "leather", tuple(c["color"]))]
    for s in (-1, 1):                       # tied-off legs
        a = np.array([s * W * 0.38, 0, -c["cord"] - L * 0.72])
        parts.append(_part(tube([a, a + [s * W * 0.12, 0, -0.035], a + [s * W * 0.17, 0, -0.07]], 0.013, 6), "leather", tuple(c["color"])))
    r = W * 0.1
    parts.append(_part(tube([top + [r * math.cos(a), r * math.sin(a), -0.005] for a in np.linspace(0, 2 * math.pi, 9)], 0.004, 4), "twine"))
    parts.append(_part(tube([top + [0.01, 0, 0], (0.012, 0, 0.0), (0, 0, 0.012), (-0.012, 0, 0.0), top + [-0.01, 0, 0]], 0.0035, 4), "twine"))
    return parts


def flax(c, rng):
    """Flax laid out to dry on a mat, in a thick bed of stalks along x."""
    L, W, H = c["size"]
    mat, edge = props.flat_mat({"length": L, "width": W, "thickness": c["mat"], "binding": 0.0015}, rng)
    parts = [(*mat, "rush_mat", GREY), (*edge, "palm_rope", GREY)]
    l, w = L - 2 * c["margin"], W - 2 * c["margin"]
    nx, ny = 14, 12
    f = [(rng.uniform(2, 5), rng.uniform(3, 8), rng.uniform(0, 6)) for _ in range(3)]
    top = lambda x, y: c["mat"] + (H - c["mat"]) * (max(0.0, 1 - abs(2 * y / w) ** 3.2) ** 0.8) * (max(0.0, 1 - abs(2 * x / l) ** 8) ** 0.7) * \
        (0.93 + 0.07 * sum(math.sin(a * x + b * y + q) for a, b, q in f) / 3)
    V = [(-l / 2 + l * i / nx, -w / 2 + w * j / ny, 0) for i in range(nx + 1) for j in range(ny + 1)]
    V = [(x, y, top(x, y) - 0.012 if 0 < i < nx and 0 < j < ny else c["mat"] - 0.004)
         for (x, y, _), (i, j) in zip(V, [(i, j) for i in range(nx + 1) for j in range(ny + 1)])]
    F = [t for i in range(nx) for j in range(ny) for t in
         ((i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1), (i * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1))]
    parts.append(_part((np.array(V, float), np.array(F, np.int64)), "flax", (0.33, 0.29, 0.16)))
    for i in range(c["stalks"]):
        y = rng.uniform(-0.5, 0.5) * w * 0.98
        s = rng.uniform(*c["stalk"])
        x = rng.choice((-1, 1, 0)) * (l - s) / 2 + rng.uniform(-0.12, 0.05) if i % 4 else rng.uniform(-(l - s) / 2, (l - s) / 2)
        if i % 5 == 1:                      # ends that hang down over the short sides
            x = math.copysign((l - s) / 2 + rng.uniform(0.0, 0.05), x or 1)
        if i % 9 == 2:                      # and the long sides kept as thick as the middle
            y = math.copysign(rng.uniform(0.4, 0.5) * w * 0.99, y)
        t = rng.uniform(-0.1, 0.1)
        P = []
        for k in range(6):
            q = -s / 2 + s * k / 5
            px, py = x + q * math.cos(t), y + q * math.sin(t)
            P.append((px, py, max(top(max(-l / 2, min(l / 2, px)), max(-w / 2, min(w / 2, py))), c["mat"] + 0.004) + rng.uniform(-0.004, 0.01)))
        rgb = _shade((0.5, 0.45, 0.25), 0.22, rng)
        parts.append(_part(tube(P, 0.0034, 3), "flax", rgb))
        if i % 3 == 0:                      # seed heads at one end
            B, G = _blob((0.012, 0.012, 0.014), rng, 5, 3)
            parts.append(_part((B + P[-1], G), "flax", _shade((0.36, 0.26, 0.13), 0.2, rng)))
    return parts


# ------------------------------------------------ the small village houses

def staff(c, rng):
    """A walking staff: a peeled branch with a knob where the hand rests."""
    H, r = c["height"], c["radius"]
    z = np.linspace(0, H, 12)
    ph = rng.uniform(0, 6)
    P = [(c["bend"] * math.sin(3.1 * t / H + ph), c["bend"] * 0.7 * math.sin(4.3 * t / H), t) for t in z]
    R = [r * rng.uniform(0.92, 1.06) * (0.85 + 0.2 * k / 11) for k in range(12)]
    parts = [_part(tube(P, R, 8), "wood", tuple(c["color"]))]
    B, G = _blob((r * 3.6, r * 3.2, r * 3.6), rng, 9, 6, 0.08)
    parts.append(_part((B + [P[-1][0], P[-1][1], H - r * 1.8], G), "wood", tuple(c["color"])))
    return parts


def spindle(c, rng):
    """A drop spindle lying along x: stick, round whorl, the spun yarn wound
    on above it, and a tail of thread."""
    L, w, r = c["length"], c["whorl"], c["stick"]
    q = w[0]                                            # the whorl's rim lies on the ground
    tilt = math.degrees(math.asin(min(0.9, (q - r) / (L * 0.8))))
    stick = lathe([(0, 0), (r * 0.8, 0), (r, L * 0.3), (r * 0.6, L), (0, L)], 7)
    disc = lathe([(r, -w[1] / 2), (q * 0.9, -w[1] / 2), (q, 0), (q * 0.9, w[1] / 2), (r, w[1] / 2)], 14, closed=True)
    cop = lathe([(r, 0), (c["cop"] * 0.8, 0.012), (c["cop"], 0.035), (c["cop"] * 0.55, 0.085), (r, 0.115)], 12)
    out = []
    for vf, mat, rgb, z in ((stick, "wood", c["color"], 0), (disc, c["whorl_mat"], c["whorl_color"], L * 0.2), (cop, "wool", c["yarn"], L * 0.2 + w[1] / 2 + 0.001)):
        V = _rot(vf[0] + [0, 0, z - L * 0.2], "y", 90 + tilt) + [0, 0, q * math.cos(math.radians(tilt))]
        out.append(_part((V, vf[1]), mat, tuple(rgb)))
    low = min(p[0][:, 2].min() for p in out)
    out = [(V - [0, 0, low], *rest) for V, *rest in out]
    a = np.linspace(0, 1, 16)
    tail = [(0.02 + 0.13 * t, 0.03 + 0.09 * t + 0.02 * math.sin(9 * t), 0.0018) for t in a]
    out.append(_part(tube(tail, 0.0014, 4), "wool", tuple(c["yarn"])))
    return out


def yarn_hank(c, rng):
    """A hank of spun yarn hung over a peg (hook at the origin), its strands
    gathered in a twist near the foot."""
    L, W, parts = c["length"], c["width"], []
    for i in range(c["strands"]):
        k = (i + 0.5) / c["strands"] - 0.5
        ph, dx = rng.uniform(0, 6), rng.uniform(-0.006, 0.006)
        P = []
        for a in np.linspace(0, 2 * math.pi, 26):
            z = -L / 2 * (1 - math.cos(a)) * (1 + 0.02 * math.sin(ph))
            wide = W / 2 * (0.35 + 0.65 * math.sin(math.pi * min(1, -z / L + 0.12)) ** 0.7) * (1 - 0.6 * math.exp(-((z + 0.72 * L) / (0.05)) ** 2))
            P.append((wide * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)) + dx, k * c["deep"] * (1 - 0.5 * math.exp(-((z + 0.72 * L) / 0.05) ** 2)) + 0.002 * math.sin(3 * a + ph), z))
        parts.append(tube(P, c["thread"] * rng.uniform(0.85, 1.15), 5))
    z = -0.72 * L
    tie = [((W * 0.27) * math.cos(a), (c["deep"] * 0.5) * math.sin(a), z + 0.004 * a / 6) for a in np.linspace(0, 4 * math.pi, 25)]
    return [_part(merge(*parts), "wool", tuple(c["color"])), _part(tube(tie, 0.0028, 4), "twine")]


def wool_basket(c, rng):
    """A small basket heaped with carded wool: soft rolls lying anyhow."""
    q = c["basket"]
    (V, F, uv), (V2, F2, uv2) = props.basket(q, rng)
    parts = [(V, F, uv, "palm_plait", GREY), (V2, F2, uv2, "palm_rope", GREY)]
    r = q["base"] - q["wall"] + (q["radius"] - q["base"]) * c["full"] - 0.012
    z = q["height"] * c["full"]
    B, G = _blob((2 * r, 2 * r, q["height"] * 0.5), rng, 16, 8, 0.1)
    parts.append(_part((B + [0, 0, z - q["height"] * 0.3], G), "wool", tuple(c["colors"][0])))
    for i in range(c["rolls"]):
        a, k = 2.399963 * i, math.sqrt((i + 0.5) / c["rolls"]) * 0.62
        s = rng.uniform(0.8, 1.15)
        B, G = _blob((c["roll"][0] * s, c["roll"][1] * s, c["roll"][1] * 0.85 * s), rng, 10, 6, 0.12)
        B = _rot(_rot(B, "y", rng.uniform(-14, 14)), "z", rng.uniform(0, 360))
        parts.append(_part((B + [r * k * math.cos(a), r * k * math.sin(a), z + q["height"] * 0.14 * (1 - k * k) - 0.01], G), "wool", _shade(c["colors"][i % len(c["colors"])], 0.06, rng)))
    return parts


def loom_weights(c, rng):
    """Clay loom weights, ring-shaped, taken off the warp: strung on a cord
    and laid down, each leaning on the one before."""
    n, R, t = c["count"], c["radius"], c["thickness"]
    lean, parts = math.radians(c["lean"]), []
    pitch = t / math.sin(lean) * 1.06
    for i in range(n):
        V, F = props.loom_weight({"radius": R * rng.uniform(0.94, 1.0), "hole": c["hole"], "thickness": t})
        V = _rot(V[:, [1, 0, 2]] * [1, -1, 1], "y", 90 - c["lean"])       # its axis along x, then leant over
        V[:, 2] -= V[:, 2].min()
        parts.append(_part((V + [i * pitch, 0.006 * math.sin(2.1 * i), 0], F), "terracotta", _shade(c["color"], 0.14, rng)))
    V, F = props.loom_weight({"radius": R, "hole": c["hole"], "thickness": t})
    end = (n - 1) * pitch
    mid = [np.mean(p[0], axis=0) for p in parts]                          # through every hole, both ends loose on the floor
    cord = [(-R - 0.05 - 0.09 * k, 0.05 * math.sin(5 * k), 0.003) for k in np.linspace(1, 0, 7)] + [tuple(q) for q in mid] + [
        (end + R + 0.05 + 0.1 * k, -0.04 * math.sin(4 * k), 0.003) for k in np.linspace(0, 1, 7)]
    return parts + [_part(tube(cord, 0.0028, 4), "twine")]


def mattock(c, rng):
    """A mattock standing head down: an iron head with a broad blade and a
    short pick, wedged on an ash handle."""
    H, r, (bl, bw), pick = c["length"], c["handle"], c["blade"], c["pick"]
    P = [(0.006 * math.sin(3 * t), 0, bw * 0.5 + t * H) for t in np.linspace(-0.09, 1, 8)]
    parts = [_part(tube(P, [r * (1.12 - 0.2 * k / 7) for k in range(8)], 9), "wood", tuple(c["color"]))]
    z = bw * 0.5
    ring = lathe([(r * 1.1, -0.026), (r * 1.9, -0.024), (r * 1.9, 0.024), (r * 1.1, 0.026)], 12, closed=True)
    parts.append(_part((ring[0] + [0, 0, z], ring[1]), "iron"))
    for sg, L, w0, w1, h0, h1 in ((1, bl, 0.034, bw, 0.022, 0.005), (-1, pick, 0.034, 0.012, 0.024, 0.006)):
        V, n = [], 7
        for i in range(n):
            k = i / (n - 1)
            x, w, h = sg * (r * 1.5 + L * k), w0 + (w1 - w0) * k ** 1.3, h0 + (h1 - h0) * k
            dr = -0.05 * k * k                                   # drooping toward the edge
            # blade across the handle's swing: broad along y, thin in z
            V += [(x, -w / 2, z + dr - h / 2), (x, w / 2, z + dr - h / 2), (x, w / 2, z + dr + h / 2), (x, -w / 2, z + dr + h / 2)]
        F = [(3, 2, 1, 0), tuple(4 * (n - 1) + j for j in range(4))]
        for i in range(n - 1):
            for j in range(4):
                F.append((4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j))
        F = [f if sg > 0 else f[::-1] for f in F]
        T = [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]
        parts.append(_part((np.array(V, float), np.array(T, np.int64)), "iron"))
    low = min(p[0][:, 2].min() for p in parts)
    return [(V - [0, 0, low], *rest) for V, *rest in parts]


def barley_heap(c, rng):
    """Ears of barley gleaned from the field's edge, heaped on the floor."""
    R, H = c["radius"], c["height"]
    n, seg = 6, 24
    ph = [rng.uniform(0, 6) for _ in range(3)]
    rim = lambda a: 1 + 0.09 * math.sin(2 * a + ph[0]) + 0.06 * math.sin(5 * a + ph[1])
    V = [(0, 0, H * 0.9)] + [(R * 0.93 * i / n * rim(a) * math.cos(a), R * 0.93 * i / n * rim(a) * math.sin(a), H * 0.9 * (1 - (i / n) ** 1.8))
                             for i in range(1, n + 1) for a in np.arange(seg) * 2 * math.pi / seg]
    F = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(n - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            F += [(a, a + seg, b + seg), (a, b + seg, b)]
    parts = [_part((np.array(V, float), np.array(F, np.int64)), "flax", tuple(np.array(c["color"]) * 0.6))]
    ears, awns = [], []
    for i in range(c["ears"]):
        a, q = 2.399963 * i + rng.uniform(-0.2, 0.2), math.sqrt((i + 0.5) / c["ears"])
        rr = R * q * rim(a)
        z = H * 0.9 * max(0.0, 1 - q ** 1.8)
        L = rng.uniform(*c["ear"])
        B, G = _blob((L, 0.013, 0.012), rng, 6, 4, 0.12)
        yaw, slope = rng.uniform(0, 360), rng.uniform(-10, 14)
        at = np.array([rr * math.cos(a), rr * math.sin(a), z + 0.001])
        ears.append((_rot(_rot(B, "y", -slope * min(1, z / 0.03)), "z", yaw) + at, G))
        if i % 2 == 0:
            for d in (-7, 7):
                p = [(-L * 0.55 - c["straw"] * (d < 0) * rng.uniform(0.5, 1), 0, 0.006), (L * 0.4, 0, 0.007), (L * 0.5 + 0.07, 0.07 * math.sin(math.radians(d)), 0.011)]
                awns.append((_rot(tube(p, [0.0014, 0.0012, 0.0005], 3)[0], "z", yaw) + at, tube(p, 0.001, 3)[1]))
    parts.append(_part(merge(*ears), "flax", tuple(c["color"])))
    parts.append(_part(merge(*awns), "flax", tuple(np.array(c["color"]) * 1.15)))
    for V_, *_ in parts:
        V_[:, 2] = np.maximum(V_[:, 2], 0.0)
    return parts


def rag_ball(c, rng):
    """A child's ball of rags wound with cord."""
    r = c["radius"]
    B, G = _blob((2 * r, 2 * r, 1.9 * r), rng, 14, 9, 0.05)
    parts = [_part((B, G), "wool", tuple(c["color"]))]
    for ax, dg in (("x", 90), ("y", 90), ("x", 35)):
        ring = np.array([(1.0 * r * math.cos(a), 1.0 * r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 21)])
        parts.append(_part(tube(np.maximum(_rot(ring, ax, dg) * [1, 1, 0.95] + [0, 0, 0.95 * r], [-9, -9, 0.0024]), 0.0024, 4), "twine"))
    return parts


def buzz_disc(c, rng):
    """A toy: a disc rounded from a potsherd, on a doubled cord that makes it
    hum when it is pulled."""
    R, t = c["radius"], c["thickness"]
    V, F = lathe([(0, 0), (R * 0.94, 0), (R, t * 0.5), (R * 0.95, t), (0, t)], 15)
    parts = [_part((V * [1, 0.96, 1], F), "terracotta", tuple(c["color"]))]
    for s in (1, -1):
        P = [(s * (0.004 + c["cord"] * k) , 0.016 * math.sin(3.1 * k * 2) * s, t + 0.0015 if k * c["cord"] < R else 0.0015 + max(0.0, t * (1 - (k * c["cord"] - R) / 0.02))) for k in np.linspace(0, 1, 24)]
        Q = [(x, y + 0.008 + 0.01 * math.sin(4 * i / 23), z) for i, (x, y, z) in enumerate(P)]
        parts.append(_part(merge(tube(P, 0.0014, 4), tube(Q, 0.0014, 4)), "twine"))
    return parts


def cradle(c, rng):
    """A cradle: a hollowed half log on two bent rockers, lined with a small
    folded cloth."""
    L, W, H = c["size"]
    body = trough({"size": [L, W, H], "wall": c["wall"], "color": c["color"]}, rng)
    up = c["rocker"][1]
    parts = [(V + [0, 0, up - 0.004], *r) for V, *r in body]
    w, t = W * 1.12, c["rocker"][0]
    for x in (-L * 0.32, L * 0.32):
        n, V, F = 12, [], []
        for i in range(n + 1):
            y = -w / 2 + w * i / n
            bow = 0.035 * (2 * y / w) ** 2
            top = max(bow + 0.022, up + H - H * math.sqrt(max(0.0, 1 - min(1, abs(2 * y / W)) ** 2.4)) - 0.001 if abs(2 * y / W) < 0.8 else bow + 0.022)
            top = min(top, up + 0.03 + bow)
            V += [(x - t / 2, y, bow), (x + t / 2, y, bow), (x + t / 2, y, top), (x - t / 2, y, top)]
        for i in range(n):
            for j in range(4):
                a, b = 4 * i + j, 4 * i + (j + 1) % 4
                F += [(a, b, b + 4), (a, b + 4, a + 4)]
        F += [(3, 2, 1), (3, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2), (4 * n, 4 * n + 2, 4 * n + 3)]
        parts.append(_part((np.array(V, float), np.array(F, np.int64)[:, ::-1]), "wood", _shade(c["color"], 0.08, rng)))
    cloth = folded_blanket({"size": [L * 0.62, W * 0.5, 0.05], "folds": 2, "color": c["cloth"]}, rng)
    for V, *r in cloth:
        parts.append((V + [0, 0, up + c["wall"] * 1.4 + 0.012], *r))
    return parts


def patched_mat(c, rng):
    """An old rush mat with pieces of other matting sewn over its holes."""
    (V, F, uv), (V2, F2, uv2) = props.flat_mat({k: c[k] for k in ("length", "width", "thickness", "binding")}, rng)
    parts = [(V, F, uv, "rush_mat", GREY), (V2, F2, uv2, "palm_rope", GREY)]
    for q in c["patches"]:
        (P, G, w), _ = props.flat_mat({"length": q["size"][0], "width": q["size"][1], "thickness": 0.006, "binding": 0.0}, rng)
        P = _rot(P, "z", q["turn"]) + [*q["at"], c["thickness"] + 0.002]
        parts.append((P, G, w, q["mat"], GREY))
        a, b = q["size"][0] / 2 - 0.012, q["size"][1] / 2 - 0.012
        st = []
        for (x0, y0), (x1, y1) in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))):
            n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 0.04))
            for i in range(n):
                k = (i + 0.5) / n
                x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
                d = 0.013 / math.hypot(x, y)
                st.append(tube([(x * (1 - d), y * (1 - d), 0.0065), (x, y, 0.0095), (x * (1 + 1.8 * d), y * (1 + 1.8 * d), 0.002)], 0.0016, 4))
        S, G = merge(*st)
        parts.append(_part((_rot(S, "z", q["turn"]) + [*q["at"], c["thickness"] + 0.002], G), "twine"))
    return parts


def sandals(c, rng):
    """A pair of leather sandals set down side by side."""
    L, W, t = c["length"], c["width"], c["sole"]
    parts = []
    for s in (-1, 1):
        n, ring = 26, []
        for i in range(n):
            a = 2 * math.pi * i / n
            x = L / 2 * math.cos(a)
            w = W / 2 * (0.86 + 0.16 * math.cos(a) - 0.16 * math.exp(-((x + 0.01) / 0.035) ** 2))
            ring.append((x, w * math.sin(a) + s * 0.006 * math.cos(a)))
        V = [(x * k, y * k, z) for z, k in ((0, 0.97), (t, 1.0)) for x, y in ring]
        F = [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)]
        F += [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        yaw, at = s * c["splay"] + rng.uniform(-5, 5), [rng.uniform(-0.02, 0.02), s * (W / 2 + 0.018), 0]
        parts.append(_part(_turned((np.array(V, float), np.array(F, np.int64)), "z", yaw, at), "leather", tuple(c["color"])))
        for x0, x1, h in ((L * 0.2, L * 0.12, 0.045), (-L * 0.3, -L * 0.18, 0.05)):        # straps over instep and heel
            P = [(x0 + (x1 - x0) * math.sin(b), W * 0.43 * math.cos(b), t * 0.6 + h * math.sin(b) ** 0.8) for b in np.linspace(0, math.pi, 11)]
            V, F = tube(P, 0.0035, 6)
            parts.append(_part(_turned((V, F), "z", yaw, at), "leather", tuple(np.array(c["color"]) * 0.75)))
    return parts


def rubbing_stone(c, rng):
    """An old saddle quern: a basalt slab worn hollow, and the stone that is
    pushed to and fro on it."""
    L, W, H = c["size"]
    n, m, V, F = 14, 9, [], []
    f = [(rng.uniform(5, 14), rng.uniform(5, 14), rng.uniform(0, 6)) for _ in range(3)]
    w = lambda x, y: sum(math.sin(a * x + b * y + q) for a, b, q in f) / 3
    prof = [(0.72, 0.0), (0.95, 0.35), (1.0, 0.75), (0.93, 1.0)]
    seg = 28
    out = lambda a: (abs(math.cos(a)) ** 3.2 + abs(math.sin(a)) ** 3.2) ** (-1 / 3.2)
    dish = lambda x, y: H * (1 - c["dish"] * max(0.0, 1 - (2 * x / L) ** 2) * max(0.0, 1 - (1.7 * y / W) ** 4))
    for k, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            x, y = L / 2 * k * out(a) * math.cos(a), W / 2 * k * out(a) * math.sin(a)
            V.append((x + 0.006 * w(x, y), y + 0.006 * w(y, x), dish(x, y) if z == 1.0 else z * H * 0.92))
    for ring in range(len(prof) - 1):
        for i in range(seg):
            a, b = ring * seg + i, ring * seg + (i + 1) % seg
            F += [(a, b, b + seg), (a, b + seg, a + seg)]
    base = (len(prof) - 1) * seg
    for k in (0.75, 0.5, 0.25):
        for i in range(seg):
            x, y = V[base + i][0] * k, V[base + i][1] * k
            V.append((x, y, dish(x, y) + 0.002 * w(x, y)))
    for r in range(3):
        for i in range(seg):
            a, b = base + r * seg + i, base + r * seg + (i + 1) % seg
            F += [(a, b, b + seg), (a, b + seg, a + seg)]
    V.append((0, 0, dish(0, 0)))
    last = len(V) - 1
    F += [(last - seg + i, last - seg + (i + 1) % seg, last) for i in range(seg)] + [(0, i + 1, i) for i in range(1, seg - 1)]
    parts = [_part((np.array(V, float), np.array(F, np.int64)), "basalt", (0.085, 0.085, 0.09))]
    r = c["rubber"]
    B, G = _blob(r, rng, 14, 8, 0.04)
    B = _rot(B, "z", 90 + rng.uniform(-14, 14))
    top = max(dish(x + L * 0.08, y) - (z - B[:, 2].min()) for x, y, z in B if z < r[2] * 0.4 and abs(y) < W * 0.47)
    parts.append(_part((B + [L * 0.08, 0, top + 0.002], G), "basalt", (0.12, 0.12, 0.125)))
    return parts


def tether(c, rng):
    """A goat's tether: rope in loose coils with its neck loop laid out."""
    r, R, P = c["rope"], c["coil"], []
    for a in np.linspace(0, 2 * math.pi * c["turns"], int(16 * c["turns"])):
        q = R * (1 - 0.06 * a / 6.28 + 0.03 * math.sin(2.3 * a))
        P.append((q * math.cos(a), 0.9 * q * math.sin(a), r + 0.9 * r * 2 * a / 6.28))
    x, y, z = P[-1]
    ang = 2 * math.pi * c["turns"]
    d = np.array([-math.sin(ang), math.cos(ang)])
    for k in np.linspace(0.1, 1, 10):
        p = np.array([x, y]) + d * k * (R + 0.2)
        P.append((*p, max(r, z * (1 - k * 1.6) + (0.02 if np.hypot(*p) < R * 1.15 else 0))))
    x, y = P[-1][:2]
    n = np.array([-d[1], d[0]])
    for a in np.linspace(0.2, 2 * math.pi, 18):
        p = np.array([x, y]) + d * c["loop"] * math.sin(a) + n * c["loop"] * (1 - math.cos(a))
        P.append((*p, r + (2 * r if a > 6 else 0)))
    V, F, uv = rope(P, r, 6)
    return [(V, F, uv, "palm_rope", GREY)]


MODELS = {f.__name__: f for f in (folded_blanket, spread_blanket, window_cloth, rod, drawn_curtain, cloak, rolled_sail, sack, board, chest, stool, jar_lid, ladle, scoop,
                                  oar, bucket, trough, firewood, broom, wedge, filled_basket, onions, salt_bowl, mended_bowl, clay_doll, field_block,
                                  hearth_stones, dust, float_string, netting_needle, net_heap, mending_net, gutting_knife, water_skin, flax,
                                  staff, spindle, yarn_hank, wool_basket, loom_weights, mattock, barley_heap, rag_ball, buzz_disc, cradle,
                                  patched_mat, sandals, rubbing_stone, tether)}
