"""A stepped pool sunk into a room's floor: Shealtiel's ritual bath
(params["pool"]). After the one found in a house at Magdala: nearly square,
2 m deep, seven steps over its whole width, unplastered stone (D255).

    {"room": id, "corners": four plan points (the steps come down from the
     side between the first two), "depth", "steps", "bottom": how long the
     level floor is, "water": how far its surface lies below the room's floor}
"""

import math
import random

import numpy as np

from .roofs import _Mesh, _shade


KERB = 0.24                                             # how wide the stones round the edge are


def outline(c):
    return np.array(c["corners"], float)


def grown(c, by):
    """The pool's outline with every side moved out by so much."""
    P = outline(c)
    mid, L = P.mean(0), []
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = np.array([b[1] - a[1], a[0] - b[0]]) / np.linalg.norm(b - a)
        n = n if (a - mid) @ n > 0 else -n
        L.append((n, a @ n + by))
    return np.array([np.linalg.solve([L[i - 1][0], L[i][0]], [L[i - 1][1], L[i][1]]) for i in range(len(L))])


def build(c, collection, seed):
    rng = random.Random(f"{seed}:pool")
    A, B, C, D = outline(c)
    at = lambda u, v: (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v
    wide, long = np.linalg.norm(B - A), np.linalg.norm(D - A)
    m, stone, deep, n = _Mesh(), c.get("color", (0.33, 0.33, 0.34)), c["depth"], c["steps"]
    m.mat = "basalt_worn"
    rim, run = 0.04, (long - c["bottom"]) / n

    def block(P, Q, out, z0, z1, proud=0.0):
        """One squared stone in a wall face from P to Q; `out` looks into the pool."""
        e, g = 0.012, 0.004
        u = (Q - P) / np.linalg.norm(Q - P)
        P, Q = P + u * g, Q - u * g
        z0, z1 = z0 + g, z1 - g
        rgb = _shade(stone, 0.2, rng)
        back = [(P - out * 0.05, z0), (Q - out * 0.05, z0), (Q - out * 0.05, z1), (P - out * 0.05, z1)]
        mid = [(P, z0), (Q, z0), (Q, z1), (P, z1)]
        front = [(P + u * e, z0 + e), (Q - u * e, z0 + e), (Q - u * e, z1 - e), (P + u * e, z1 - e)]
        rings = [[m.vert((*(p + out * o), z), _shade(rgb, 0.04, rng)) for p, z in R] for R, o in ((back, 0), (mid, proud - 0.008), (front, proud + 0.002))]
        for a, b in zip(rings, rings[1:]):
            for i in range(4):
                m.face((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        m.face(rings[-1])

    def bedding(P, Q, out):
        """The mud behind a face: past its ends and up behind the kerb, so no light comes in at the joints."""
        u = (Q - P) / np.linalg.norm(Q - P) * 0.06
        k = [m.vert((*(p - out * 0.03), z), (0.14, 0.13, 0.11)) for p, z in ((P - u, 0.02), (Q + u, 0.02), (Q + u, -deep - 0.1), (P - u, -deep - 0.1))]
        m.mat, m.wound = "mud", True
        m.face(k if u[0] * out[1] - u[1] * out[0] > 0 else k[::-1])
        m.mat, m.wound = "basalt_worn", False

    def wall(P, Q, lows):
        """A face in courses; lows(t): how deep it goes at the share t along it."""
        L, u = np.linalg.norm(Q - P), (Q - P) / np.linalg.norm(Q - P)
        mid = (A + B + C + D) / 4
        out = np.array([-u[1], u[0]])
        out = out if (mid - P) @ out > 0 else -out
        bedding(P, Q, out)
        z, top = -0.0, rim
        while z > -deep + 0.02:
            h = min(rng.uniform(0.24, 0.32), z + deep)
            if z - h < -deep + 0.12:
                h = z + deep
            s = 0.0
            while s < L - 1e-6:
                w = rng.uniform(0.35, 0.72)
                if L - s - w < 0.25:
                    w = L - s
                if min(lows(s / L), lows((s + w) / L)) < z + 0.01:
                    block(P + u * s, P + u * (s + w), out, z - h, z, rng.uniform(-0.002, 0.006))
                s += w
            z -= h
    down = lambda v: -deep * min(1.0, (math.floor(v * long / run) + 1) / n)          # the steps' own level
    wall(A, D, down)
    wall(B, C, down)
    wall(D, C, lambda t: -deep)
    bedding(A, B, (D - A) / long)

    def slab(u0, u1, v0, v1, z0, z1, rgb, wear=0.0):
        """A tread stone with an eased and trodden front edge."""
        e, g = 0.014, 0.003
        du, dv = g / wide, g / long
        u0, u1 = u0 + du, u1 - du
        X = np.linspace(u0, u1, 5)
        V = [v0, v1 - e / long, v1]
        dip = lambda u, v: wear * math.exp(-((u - 0.5) / 0.2) ** 2) * (0.4 + 0.6 * (v - v0) / (v1 - v0))
        top = [[m.vert((*at(u, v), z1 - (e * 0.8 if j == 2 else 0) - dip(u, v)), _shade(rgb, 0.04, rng)) for u in X] for j, v in enumerate(V)]
        foot = [m.vert((*at(u, v1), z0), rgb) for u in X]
        for a, b in zip(top, top[1:]):
            for i in range(4):
                m.face((a[i], a[i + 1], b[i + 1], b[i]), True)
        for i in range(4):
            m.face((top[2][i], top[2][i + 1], foot[i + 1], foot[i]))
        for i in (0, -1):
            m.face((top[0][i], top[1][i], top[2][i], foot[i]))
    for k in range(n):                                     # the last step is the pool's floor
        z1, z0 = -deep * (k + 1) / n, -deep * (k + 2) / n if k < n - 1 else -deep - 0.1
        v0, v1 = k * run / long, (k + 1) * run / long if k < n - 1 else 1.0
        cuts = [0.0]
        while cuts[-1] < 1:
            w = rng.uniform(0.24, 0.42)
            cuts.append(1.0 if 1 - cuts[-1] - w < 0.18 else cuts[-1] + w)
        for a, b in zip(cuts, cuts[1:]):
            slab(a, b, max(0, v0 - 0.01), v1, z0, z1, _shade(stone, 0.2, rng), c.get("wear", 0.012) if k < n - 1 else 0.0)
    w = [m.vert((*at(t / 6, 0.0), -0.0), stone) for t in range(7)]                    # the face of the first step
    f = [m.vert((*at(t / 6, 0.0), -deep / n), stone) for t in range(7)]
    for i in range(6):
        m.face((w[i], w[i + 1], f[i + 1], f[i]))

    def rim_stone(p, q, out):
        u = (q - p) / np.linalg.norm(q - p)
        p, q, rgb, e = p + u * 0.003, q - u * 0.003, _shade(stone, 0.2, rng), 0.012
        W = KERB
        loops = []
        for o0, o1, z, s in ((0.0, W, -0.05, 0.0), (0.0, W, rim - e, 0.0), (e, W - e, rim, e)):
            loops.append([m.vert((*x, z), _shade(rgb, 0.04, rng)) for x in (p + u * s + out * o0, q - u * s + out * o0, q - u * s + out * o1, p + u * s + out * o1)])
        for a, b in zip(loops, loops[1:]):
            for i in range(4):
                m.face((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        m.face(loops[-1])
    for P, Q in ((A, B), (B, C), (C, D), (D, A)):
        L, u = np.linalg.norm(Q - P), (Q - P) / np.linalg.norm(Q - P)
        out = np.array([u[1], -u[0]])
        out = out if (P - (A + C) / 2) @ out > 0 else -out
        P0, L0 = P, L + KERB                               # each side runs on past its end, round the corner
        k = max(2, round(L0 / 0.55))
        for i in range(k):
            rim_stone(P0 + u * L0 * i / k, P0 + u * L0 * (i + 1) / k, out)
    o = m.to_object("pool_stone", collection)
    o["room"] = c["room"]
    w = _Mesh()
    w.mat, w.wound = "water", True
    G = 10
    z = -c["water"]
    v0 = (math.floor(c["water"] / (deep / n))) * run / long
    e, f = B - A, D - A
    up = (lambda q: q) if e[0] * f[1] - e[1] * f[0] > 0 else (lambda q: q[::-1])          # a mirrored pool runs the other way round
    ids = [[w.vert((*at(i / G, v0 + (1 - v0) * j / G), z), (0.05, 0.09, 0.09)) for i in range(G + 1)] for j in range(G + 1)]
    for j in range(G):
        for i in range(G):
            w.face(up((ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])), True)
    w.to_object("pool_water", collection)["room"] = c["room"]
    return o
