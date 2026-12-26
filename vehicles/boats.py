"""The lake's boats. x: 0 amidships, forward to the bow; y to port; z: 0 under
the keel amidships. Sizes and what they rest on: SOURCES.md."""

import math

import numpy as np

from buildings.parts import GREYWOOD, NEWWOOD, bar, plank, turned
from house.props import rope
from house.roofs import _shade

from .kit import Craft, at, lean, lowest, settle

HULL = "hull_wood"


# ------------------------------------------------------------- small shapes

def sweep(m, P, side, w, h, mat, rgb, smooth=False):
    """A squared timber along the points P. side: its sideways direction; w: width that way; h: the other way (one number or one per point)."""
    P, side = np.asarray(P, float), np.asarray(side, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    S = np.broadcast_to(side, P.shape) - T * (T @ side if side.ndim == 1 else (T * side).sum(1))[:, None]
    S = S / np.linalg.norm(S, axis=1)[:, None]
    U = np.cross(T, S)
    w, h = np.broadcast_to(w, n)[:, None] / 2, np.broadcast_to(h, n)[:, None] / 2
    e = np.minimum(0.007, np.minimum(w, h) * 0.4)
    ring = [S * (w - e) - U * h, S * w - U * (h - e), S * w + U * (h - e), S * (w - e) + U * h, -S * (w - e) + U * h, -S * w + U * (h - e), -S * w - U * (h - e), -S * (w - e) - U * h]
    V = np.stack([P + r for r in ring], 1).reshape(-1, 3)
    F = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(n - 1) for j in range(8)]
    F += [tuple(range(8))[::-1], tuple(range(n * 8 - 8, n * 8))]
    m.add(V, F, mat, rgb, smooth)


def board(m, P, z0, z1, mat, rgb):
    """A flat board of any outline (counterclockwise)."""
    P = np.asarray(P, float)
    if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0:
        P = P[::-1]
    n = len(P)
    V = np.concatenate([np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]])
    m.add(V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, rgb)


def cord(m, P, r=0.009, sag=0.0, n=12):
    """Palm rope through the points P; two points may sag between them."""
    P = np.asarray(P, float)
    if len(P) == 2:
        t = np.linspace(0, 1, n)[:, None]
        P = P[0] * (1 - t) + P[1] * t - np.array([0, 0, 1.0]) * sag * 4 * t * (1 - t)
    V, F, UV = rope([tuple(p) for p in P], r)
    m.add(V, F, "palm_rope", (0.5,) * 3, True, UV)


def lashing(m, c, axis, r, turns=4, thick=0.008, wide=None):
    """Rope wound round a pole at c, along `axis`."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    s = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(axis, s)
    w = wide or turns * thick * 2
    A = np.linspace(0, turns * 2 * math.pi, turns * 10 + 1)
    cord(m, [np.asarray(c) + (s * math.cos(a) + u * math.sin(a)) * (r + thick * 0.8) + axis * w * (a / A[-1] - 0.5) for a in A], thick)


# ------------------------------------------------------------------- lines

class Lines:
    """The shape of a hull: skin(s, k) with s from the stern (-1) to the bow (1), k from the keel (0) to the gunwale (1)."""

    def __init__(self, L, W, D, bow=0.25, stern=0.38, flat=2.9, bowline=(0.0, -0.3, -0.1), sternline=(0.8, 0.2, 0.0),
                 full=(3.4, 0.55, 2.3, 0.8), ends=(1.7, 1.35), rise=(0.16, 0.05), flare=0.94, blunt=(0.03, 0.03)):
        self.L, self.W, self.D = L, W, D
        self.bow, self.stern, self.flat, self.bowline, self.sternline = bow, stern, flat, bowline, sternline
        self.full, self.ends, self.rise, self.flare, self.blunt = full, ends, rise, flare, blunt

    def half(self, s):
        a, b, c, d = self.full
        w = (1 - min(1, abs(s)) ** a) ** b if s < 0 else (1 - min(1, s) ** c) ** d
        e = self.blunt[0 if s < 0 else 1]
        return self.W / 2 * max(w, 0) + e * (1 - max(w, 0))

    def keel(self, s):
        return self.rise[0 if s < 0 else 1] * abs(s) ** 5

    def sheer(self, s):
        return self.D + (self.stern if s < 0 else self.bow) * abs(s) ** 2.2

    def skin(self, s, k):
        """Points of the starboard-hand skin, y >= 0. k: one or many (equal steps are equal widths of plank)."""
        s = max(-1.0, min(1.0, s))
        k = np.asarray(k, float)
        e = 2 / (self.flat - (self.flat - self.ends[0 if s < 0 else 1]) * abs(s) ** 2.2)
        th = np.linspace(0, math.pi / 2, 49)
        y, h = np.sin(th) ** e, 1 - np.cos(th) ** e
        z0, z1, w = self.keel(s), self.sheer(s), self.half(s)
        Y, Z = w * y * (self.flare + (1 - self.flare) * h), z0 + (z1 - z0) * h
        g = np.r_[0, np.cumsum(np.hypot(np.diff(Y), np.diff(Z)))]
        g /= g[-1]
        Y, Z, H = np.interp(k, g, Y), np.interp(k, g, Z), np.interp(k, g, h)
        a, b, c = self.sternline if s < 0 else self.bowline
        off = a * (1 - H) * (1 - 2 * H) + 4 * b * H * (1 - H) + c * H * (2 * H - 1)
        X = s * self.L / 2 + off * abs(s) ** 7
        return np.stack(np.broadcast_arrays(X, Y, Z), -1)

    def inner(self, s, k, t):
        """The skin moved inward by t."""
        k = np.asarray(k, float)
        ds, dk = 0.004, 0.01
        true, s = s, max(-0.985, min(0.985, s))
        a = self.skin(s + ds, k) - self.skin(s - ds, k)
        b = self.skin(s, np.minimum(1, k + dk)) - self.skin(s, np.maximum(0, k - dk))
        N = np.cross(b, a)
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
        P = self.skin(true, k) + N * np.where(N[..., 1:2] > 0, -1, 1) * t
        P[..., 1] = np.maximum(P[..., 1], 0.0)
        return P

    def side(self, x, z, t=0.0):
        """Half the width inside the hull at x and height z, less t."""
        S = np.linspace(-0.995, 0.995, 121)
        K = np.linspace(0, 1, 41)
        Q = []
        for s in S:
            p = self.skin(s, K)
            Q.append((np.interp(z, p[:, 2], p[:, 0]), np.interp(z, p[:, 2], p[:, 1]) if z >= p[0, 2] else 0.0))
        Q = np.array(Q)
        return max(0.0, float(np.interp(x, Q[:, 0], Q[:, 1], 0, 0)) - t)

    def s_at(self, x):
        return x / (self.L / 2)


MIRROR = np.array([1.0, -1.0, 1.0])


def shell(p, ln, strakes, look, frames, t=0.03, bands=(0, 0.3, 0.55, 0.78, 1.0), gone=None, planked=None, rails=True):
    """planked: how many strakes are on, from the keel up (all of them if left out). Planks, frames, keel, posts and rails. look: rgb, mix (share of planks of another color), other (those colors), mat, top (color of the top strake), nails."""
    m, rng = p.m, p.rng
    mat = look.get("mat", HULL)
    rgb = look["rgb"]
    e = 0.05 / strakes
    for side in (1, -1):
        for i in range(planked or strakes):
            k0, k1 = i / strakes, (i + 1) / strakes
            cuts = [-1.0]
            while cuts[-1] < 1:
                c = cuts[-1] + rng.uniform(0.45, 1.0)
                cuts.append(1.0 if c > 0.75 else c)
            for a, b in zip(cuts, cuts[1:]):
                if gone and gone(side, i, (a + b) / 2, rng):
                    continue
                c = _shade(rng.choice(look["other"]) if look.get("other") and rng.random() < look.get("mix", 0) else rgb, look.get("vary", 0.14), rng)
                q = mat
                if look.get("top") and i == strakes - 1:
                    c, q = _shade(look["top"], 0.05, rng), "painted"
                d = rng.uniform(-0.002, 0.0015)
                S = np.linspace(a + (0.0006 if a > -1 else 0), b - (0.0006 if b < 1 else 0), max(3, int((b - a) * ln.L / 0.36) + 1))
                S = np.unique(np.concatenate([S, [q for q in (-0.995, -0.985, -0.965, -0.94, 0.94, 0.965, 0.985, 0.995) if a < q < b]]))
                V, n = [], len(S)
                for s in S:
                    o = ln.inner(s, [k0 + e, k1 - e], d)
                    g = ln.inner(s, [k0, k1], 0.007)
                    r = ln.inner(s, [k0, k1], t)
                    V += [o[0], o[1], g[1], r[1], r[0], g[0]]
                V = np.array(V) * (MIRROR if side < 0 else 1)
                F = [(6 * u + j, 6 * u + (j + 1) % 6, 6 * u + 6 + (j + 1) % 6, 6 * u + 6 + j) for u in range(n - 1) for j in range(6)]
                F += [(5, 4, 3, 2, 1, 0), tuple(6 * (n - 1) + j for j in range(6))]
                if side > 0:
                    F = [f[::-1] for f in F]
                wet = np.clip((V[:, 2] - look.get("wet", 0.24) - 0.05 * np.sin(V[:, 0] * 2.3 + 1) - 0.02 * np.sin(V[:, 0] * 9)) / 0.22, 0, 1)      # pitch and lake water darken it below
                m.add(V, F, q, np.array(c) * (0.42 + 0.58 * wet)[:, None] if mat == HULL else c)
    # frames: floor timbers across the keel, and between them pairs of half frames
    n = round(ln.L * 0.9 / frames)
    for q, s in enumerate(np.linspace(-0.9, 0.9, n)):
        half = q % 2
        for side in (1, -1):
            K = np.linspace(0.12 if half else 0.0, 1.0 if half or abs(s) > 0.7 else rng.uniform(0.62, 0.72), 12)
            P = ln.inner(s, K, t + 0.026)
            P[:, 0] += 0.012 * np.sin(np.linspace(rng.uniform(0, 3), rng.uniform(4, 8), 12))
            P[0, 1] = max(P[0, 1], 0.0 if half else -0.001)
            sweep(m, P * (MIRROR if side < 0 else 1), (1.0, 0, 0), rng.uniform(0.055, 0.075), 0.055, mat, _shade(look.get("ribs", rgb), 0.16, rng))
            if look.get("nails", True):
                for i in range(1, planked or strakes):
                    k = (i + 0.5) / strakes
                    if K[0] < k < K[-1]:
                        o = ln.inner(s, k, -0.003) * (MIRROR if side < 0 else 1)
                        c = ln.inner(s, k, 0.01) * (MIRROR if side < 0 else 1)
                        bar(m, [c, o], [0.008, 0.007], rng, (0.12, 0.09, 0.07), "iron", 5)
    # keel, stem and sternpost
    K = np.linspace(0, 1, 13)
    c = _shade(rgb, 0.1, rng)
    S = np.linspace(-1, 1, 25)
    P = np.array([ln.skin(s, 0.0) for s in S]) - [0, 0, 0.035]
    P[:, 1] = 0
    sweep(m, P, (0, 1.0, 0), 0.1, 0.09, mat, c)
    bow = ln.skin(1, K) * [1, 0, 1] + [0.01, 0, 0]
    foot = look.get("foot", 0.12)
    bow = np.concatenate([[bow[0] + [foot, 0, -0.03]], bow, [bow[-1] + [0.03, 0, look.get("stem", 0.16)]]])
    sweep(m, bow, (0, 1.0, 0), np.linspace(0.09, 0.075, len(bow)), np.linspace(0.13, 0.1, len(bow)), mat, c)
    st = ln.skin(-1, K) * [1, 0, 1] - [0.01, 0, 0]
    curl = look.get("curl", ((-0.03, 0.2), (0.0, 0.38), (0.12, 0.56), (0.32, 0.65), (0.5, 0.62)))
    st = np.concatenate([[st[0] - [0.05, 0, 0.03]], st, [st[-1] + [a, 0, b] for a, b in curl]])
    h = np.r_[np.full(len(st) - len(curl), 0.12), np.linspace(0.11, 0.06, len(curl))] if curl else 0.12
    sweep(m, st, (0, 1.0, 0), 0.08, h, mat, c)
    # rails
    S = [] if not rails else np.concatenate([[-0.998, -0.99, -0.975, -0.955], np.linspace(-0.93, 0.93, 39), [0.955, 0.975, 0.99, 0.998]])
    for side in (1, -1) if rails else ():
        g = MIRROR if side < 0 else np.ones(3)
        c = _shade(look.get("rail", rgb), 0.1, rng)
        sweep(m, [(ln.inner(s, 1.0, 0.018) + [0, 0, 0.016]) * g for s in S], (0, 1.0, 0), 0.085, 0.036, mat, c)
        sweep(m, [ln.inner(s, 1 - 0.9 / strakes, -0.012) * g for s in S], (0, 0, 1.0), 0.05, 0.026, mat, c)
    # collision: the shell in short pieces, none of them across the open middle
    E = np.linspace(-1, 1, max(8, round(ln.L * 1.6)) + 1)
    for a, b in zip(E, E[1:]):
        for k0, k1 in zip(bands, bands[1:]):
            Q = np.concatenate([np.concatenate([ln.skin(s, [k0, k1]), ln.inner(s, [k0, k1], 0.07)]) for s in (a, b)])
            p.lump(Q, "hull")
            p.lump(Q * MIRROR, "hull")
    for x0, z0, x1, z1 in ([(bow[-2][0], bow[-2][2] - 0.2, bow[-1][0], bow[-1][2])] + [(a[0], a[2], b[0], b[2]) for a, b in zip(st[13:], st[14:])]):
        p.beam((x0, 0, z0), (x1, 0, z1), 0.05, "post")


def bottom_boards(p, ln, x0, x1, z, rgb, n=5, gap=0.012):
    """Loose boards to stand on, laid along the boat over its frames."""
    w = min(ln.side(x, z, 0.09) for x in (x0, 0, x1))
    b = 2 * w / n
    for i in range(n):
        y = -w + b * (i + 0.5)
        xs = [x0 + p.rng.uniform(0, 0.12), *([p.rng.uniform(-0.8, 0.8)] if x1 - x0 > 3 else []), x1 - p.rng.uniform(0, 0.12)]
        for a, c in zip(xs, xs[1:]):
            plank(p.m, (a, y, z - 0.014), (c - 0.006, y, z - 0.014), b - gap, 0.028, p.rng, rgb, HULL)
    p.box(x0, x1, -w, w, z - 0.08, z, "floor")
    for x in np.linspace(x0 + 0.3, x1 - 0.3, 5):                           # bearers
        h = ln.side(x, z - 0.055, 0.05)
        plank(p.m, (x, -h, z - 0.055), (x, h, z - 0.055), 0.06, 0.05, p.rng, rgb, HULL)


def thwart(p, ln, x, z, rgb, w=0.26, t=0.045, y0=None, y1=None, mat=HULL):
    h = ln.side(x, z - t / 2, 0.035)
    a, b = -h if y0 is None else y0, h if y1 is None else y1
    plank(p.m, (x, a, z - t / 2), (x, b, z - t / 2), w, t, p.rng, rgb, mat)
    p.beam((x, a, z - t / 2), (x, b, z - t / 2), (w / 2, t / 2), "thwart")
    for y, s in ((a, -1), (b, 1)):                                         # knees that hold it to the side
        if abs(abs(y) - h) < 0.01:
            q = ln.side(x, z + 0.17, 0.05)
            sweep(p.m, [(x, y - s * 0.24, z + 0.015), (x, y - s * 0.09, z + 0.035), (x, s * q - s * 0.03, z + 0.17)], (1.0, 0, 0), 0.045, [0.03, 0.06, 0.035], mat, _shade(rgb, 0.12, p.rng))


def deck(p, ln, x0, x1, z, rgb, wide=0.17, t=0.028, name="deck", mat=HULL, beam=True):
    """Boards across from side to side, between x0 and x1."""
    n = max(1, round((x1 - x0) / wide))
    X = np.linspace(x0, x1, n + 1)
    H = [ln.side(x, z - t, 0.034) for x in X]
    for a, b, ha, hb in zip(X, X[1:], H, H[1:]):
        if max(ha, hb) < 0.05:
            continue
        o = p.rng.uniform(-0.003, 0.003)
        board(p.m, [(a + 0.004, -ha), (b - 0.004, -hb), (b - 0.004, hb), (a + 0.004, ha)], z - t + o, z + o, mat, _shade(rgb, 0.14, p.rng))
        p.lump([(x, s * h, q) for x, h in ((a, ha), (b, hb)) for s in (-1, 1) for q in (z - 0.07, z)], name)
    if beam:
        for x in np.linspace(x0, x1, max(2, round((x1 - x0) / 0.6)) + 1)[1 if x0 < 0 else 0: None if x0 < 0 else -1]:
            x += 0.03 if x0 > 0 else -0.03
            h = ln.side(x, z - t - 0.03, 0.035)
            if h > 0.1:
                plank(p.m, (x, -h, z - t - 0.032), (x, h, z - t - 0.032), 0.06, 0.06, p.rng, rgb, mat)


def tholes(p, ln, spots, rgb, mat=HULL):
    """Blocks on the rail that the oar pins stand in. Returns the pins' feet."""
    out = []
    for x, side in spots:
        s = ln.s_at(x)
        q = ln.inner(s, 1.0, 0.018) * [1, side, 1] + [0, 0, 0.034]
        d = (ln.inner(s + 0.02, 1.0, 0.018) - ln.inner(s - 0.02, 1.0, 0.018)) * [1, side, 1]
        d /= np.linalg.norm(d)
        plank(p.m, q - d * 0.17 + [0, 0, 0.018], q + d * 0.17 + [0, 0, 0.018], 0.075, 0.036, p.rng, rgb, mat)
        out.append((q + [0, 0, 0.036], side, math.degrees(math.atan2(d[1], d[0]))))
    return out


# ---------------------------------------------------------- movable parts

def thole_pin(c, rgb):
    p = c.part("oar_pin", note="wooden pin and rope ring that hold an oar; can snap")
    bar(p.m, [(0, 0, -0.05), (0, 0, 0.17)], [0.017, 0.014], p.rng, rgb, HULL, 8)
    a = np.linspace(0, 2 * math.pi, 15)
    cord(p.m, [(0.028 * math.cos(q) - 0.012, 0.028 * math.sin(q), 0.03 + 0.012 * math.sin(2 * q)) for q in a], 0.007)


def oar(c, L=3.3, inboard=0.95, rgb=(0.4, 0.31, 0.21), name="oar", rags=False):
    """Pivot where it lies on the rail; the blade is along +y."""
    p = c.part(name, note="pivot where it rests against its pin; blade along +Y")
    a, b = -inboard, L - inboard
    P = [(0, a, 0), (0, a + 0.02, 0), (0, a + 0.3, 0), (0, a + 0.33, 0), (0, b - 0.85, 0)]
    for q, r in ((P[:3], [0.016, 0.018, 0.018]), ([P[2], P[4]], [0.028, 0.024])):
        bar(p.m, q, r, p.rng, rgb, HULL, 10)
    y = np.linspace(b - 0.95, b, 12)
    w = np.interp(y, [b - 0.95, b - 0.6, b - 0.12, b], [0.04, 0.125, 0.15, 0.13])
    sweep(p.m, [(0, v, 0) for v in y], (1.0, 0, 0), w, np.linspace(0.04, 0.016, 12), HULL, rgb)
    lashing(p.m, (0, 0, 0), (0, 1, 0), 0.026, 6, 0.006)                    # a wrapping where it rubs
    if rags:
        bar(p.m, [(0, v, 0) for v in np.linspace(-0.17, 0.2, 9)], [0.034, 0.05, 0.043, 0.054, 0.046, 0.055, 0.045, 0.05, 0.033], p.rng, (0.2, 0.17, 0.13), "sackcloth", 12)
        for v in (-0.1, 0.02, 0.13):
            lashing(p.m, (0, v, 0), (0, 1, 0), 0.05, 2, 0.004)
    p.beam((0, a, 0), (0, b, 0), 0.03, "oar")


def steering_oar(c, L=3.1, rgb=(0.36, 0.28, 0.19)):
    """Pivot where it is lashed to the beam; the blade is down (-z)."""
    p = c.part("steering_oar", note="pivot at its lashing; turns about its own length (Z)")
    up, down = 1.05, L - 1.05
    bar(p.m, [(0, 0, up), (0, 0, -down + 0.6)], [0.032, 0.04], p.rng, rgb, HULL, 10)
    z = np.linspace(-down + 0.95, -down, 12)
    sweep(p.m, [(0, 0, v) for v in z], (1.0, 0, 0), np.interp(z, [-down, -down + 0.12, -down + 0.6, -down + 0.95], [0.27, 0.33, 0.27, 0.07]), np.linspace(0.05, 0.02, 12), HULL, rgb)
    bar(p.m, [(0, -0.03, up - 0.1), (0.05, 0.42, up - 0.06)], [0.02, 0.015], p.rng, rgb, HULL, 8)
    lashing(p.m, (0, 0, 0), (0, 0, 1), 0.04, 7, 0.009)
    p.beam((0, 0, up), (0, 0, -down), 0.05, "steering oar")


def mast(c, H, r=0.07, rgb=(0.38, 0.3, 0.21)):
    p = c.part("mast", note="pivot at its foot, on the keel")
    bar(p.m, [(0, 0, 0), (0, 0, H * 0.5), (0, 0, H)], [r, r * 0.95, r * 0.6], p.rng, rgb, HULL, 14, 0.0)
    for z in (H - 0.32, H - 0.2):
        lashing(p.m, (0, 0, z), (0, 0, 1), r * 0.64, 4, 0.009)
    plank(p.m, (0, -0.1, H - 0.42), (0, 0.1, H - 0.42), 0.05, 0.05, p.rng, rgb, HULL)          # cleat for the halyard
    p.beam((0, 0, 0), (0, 0, H), r * 0.8, "mast")


def yard_pole(p, w, rgb):
    for s in (-1, 1):                                                      # two poles lashed in the middle
        bar(p.m, [(0.015 * s, -s * 0.35, 0), (0.015 * s, s * w / 2, 0.02)], [0.036, 0.022], p.rng, rgb, HULL, 9)
    for y in (-0.24, 0.0, 0.24):
        lashing(p.m, (0, y, 0), (0, 1, 0), 0.045, 4, 0.007)


def sail(c, w, h, rgb=(0.62, 0.56, 0.45), wood=(0.38, 0.3, 0.21), patches=0, stripe=None):
    """The yard with its square sail set. Pivot at the middle of the yard; the wind blows it forward (+x)."""
    p = c.part("sail_set", note="yard and sail; pivot at the middle of the yard")
    yard_pole(p, w + 0.5, wood)
    nu, nv = 48, 36
    U, T = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")
    belly = 0.62 * (np.maximum(0, 1 - U ** 2) ** 0.7 * 0.75 + 0.25) * np.sin(np.pi * np.clip(T * 0.82 + 0.02, 0, 1)) ** 0.9
    fold = 0.022 * np.sin(U * 26 + 2 * np.sin(T * 3)) * (1 - T) ** 3 + 0.012 * np.sin(U * 9 + T * 7)
    X = 0.05 + belly + fold
    Y = U * w / 2 * (1 - 0.05 * np.sin(np.pi * T))
    Z = -0.075 - T * h + 0.16 * (1 - U ** 2) * T ** 3 + 0.03 * np.abs(np.sin(U * np.pi * 7)) * (1 - T) ** 8
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    n = nv + 1
    col = np.zeros((len(V), 3)) + rgb
    k = 1 + 0.05 * np.sin(U * 5.1 + 1) * np.cos(T * 6) - 0.1 * T ** 4
    col = col * k.reshape(-1, 1)
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(nu) for j in range(nv)]
    m2 = len(V)
    B = V - [0.006, 0, 0]
    F += [tuple(v + m2 for v in f[::-1]) for f in F]
    p.m.add(np.concatenate([V, B]), F, "linen_undyed", np.concatenate([col, col * 0.96]), True)
    on = lambda u, t, o=0.0: np.array([np.interp(t, T[0], X[round((u + 1) / 2 * nu)]) + o, np.interp(t, T[0], Y[round((u + 1) / 2 * nu)]), np.interp(t, T[0], Z[round((u + 1) / 2 * nu)])])
    ts = np.linspace(0, 1, 30)
    for u in np.linspace(-1, 1, 9):                                        # bands sewn down the cloth, with the brailing lines through their rings
        cord(p.m, [on(u, t, 0.012) for t in ts], 0.006)
        q = on(u, 0.0)
        if abs(u) < 0.99:
            for t in np.linspace(0.12, 0.95, 7):
                o = on(u, t, 0.014)
                bar(p.m, [o - [0, 0.012, 0], o + [0, 0.012, 0]], 0.013, p.rng, (0.2, 0.17, 0.12), HULL, 7)
    for v in (0.33, 0.66):                                                 # cross bands
        P = np.array([on(-1 + 2 * i / nu, v, 0.004) for i in range(nu + 1)])
        sweep(p.m, P, (0, 0, 1.0), 0.05, 0.006, "linen_undyed", tuple(0.82 * x for x in rgb), True)
    for _ in range(patches):
        u0, t0 = p.rng.uniform(-0.8, 0.6), p.rng.uniform(0.2, 0.8)
        a, b = p.rng.randint(3, 6), p.rng.uniform(0.07, 0.13)
        i0 = round((u0 + 1) / 2 * nu)
        G = [on(-1 + 2 * min(nu, i) / nu, min(1, t0 + b * j / 4), 0.006) for i in range(i0, i0 + a + 1) for j in range(5)]
        Q = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(a) for j in range(4)]
        p.m.add(G, Q + [f[::-1] for f in Q], "sackcloth", p.rng.choice([(0.4, 0.33, 0.23), (0.3, 0.24, 0.18), (0.48, 0.4, 0.28)]), True)
    for u in np.linspace(-0.97, 0.97, 22):                                 # tied to the yard
        lashing(p.m, (0, u * w / 2, -0.01), (0, 1, 0), 0.047, 1, 0.005, 0.03)
    c.sail_corners = [on(-1, 1.0), on(1, 1.0)]


def sail_rolled(c, w, rgb=(0.55, 0.49, 0.39), wood=(0.38, 0.3, 0.21)):
    p = c.part("sail_rolled", note="yard with the sail rolled on it; pivot at the middle of the yard")
    yard_pole(p, w + 0.5, wood)
    Y = np.linspace(-w / 2, w / 2, 70)
    ties = np.linspace(-w / 2 + 0.2, w / 2 - 0.2, 9)
    r = np.array([0.085 - 0.03 * math.exp(-(min(abs(y - t) for t in ties) / 0.05) ** 2) + 0.008 * math.sin(y * 21) + 0.005 * math.sin(y * 37 + 1) for y in Y])
    a = np.linspace(0, 2 * math.pi, 21)[:-1]
    V = [(math.cos(q) * R * (1 + 0.1 * math.sin(3 * q + y * 6)) * 0.95, y, -0.065 - 0.012 * math.sin(y * 5) + math.sin(q) * R * (1 + 0.08 * math.sin(5 * q + y * 9)))
         for y, R in zip(Y, r) for q in a]
    F = [(i * 20 + j, (i + 1) * 20 + j, (i + 1) * 20 + (j + 1) % 20, i * 20 + (j + 1) % 20) for i in range(69) for j in range(20)]
    p.m.add(V, F + [tuple(range(20)), tuple(range(69 * 20, 1400))[::-1]], "linen_undyed", rgb, True)
    for t in ties:
        lashing(p.m, (0, t, -0.045), (0, 1, 0), 0.078, 2, 0.007)
    p.beam((0, -w / 2, -0.03), (0, w / 2, -0.03), 0.09, "yard")


def rigging(c, ln, x, H, z0, name="rigging"):
    """Forestay, backstay, two shrouds a side, and the halyard."""
    p = c.part(name, note="stays and halyard, for the mast standing")
    top = np.array([x, 0, z0 + H - 0.26])
    cord(p.m, [top, ln.skin(1, 1.0) + [-0.05, 0, 0.12]], 0.011, 0.05, 20)
    cord(p.m, [top, ln.skin(-0.97, 1.0) * [1, 0, 1] + [0.05, 0, 0.2]], 0.011, 0.08, 20)
    for side in (1, -1):
        for d in (-0.75, -0.25):
            q = ln.inner(ln.s_at(x + d), 1.0, 0.018) * [1, side, 1] + [0, 0, 0.03]
            cord(p.m, [top, q], 0.01, 0.03, 16)
            lashing(p.m, q - [0, 0, 0.015], (1, 0, 0), 0.05, 3, 0.007)
    cord(p.m, [top + [0.07, 0, 0.05], (x + 0.085, 0.05, z0 + 1.0)], 0.01, 0.0, 16)


def sheets(c, ln, x, z_yard):
    """Lines from the set sail's lower corners and the yard's ends to the stern."""
    p = c.part("sheets", note="lines of the set sail")
    for side, q in zip((-1, 1), c.sail_corners):
        end = ln.inner(-0.42, 1.0, 0.02) * [1, side, 1] + [0, 0, 0.03]
        cord(p.m, [q + [x + 0.09, 0, z_yard], end], 0.009, 0.1, 18)
        lashing(p.m, end - [0, 0, 0.015], (1, 0, 0), 0.05, 3, 0.007)


def anchor(c, name="anchor", size=0.21):
    p = c.part(name, note="basalt anchor stone with its rope; about 25 kg")
    nu, nv = 40, 18
    ph = [p.rng.uniform(0, 6) for _ in range(4)]
    V = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        R = size * (1 + 0.16 * math.cos(a + math.pi / 2 + math.pi) + 0.05 * math.sin(3 * a + ph[0]) + 0.03 * math.sin(5 * a + ph[1]))
        o, h = np.array([math.cos(a) * R * 0.86, math.sin(a) * R]), np.array([math.cos(a) * 0.032, math.sin(a) * 0.032 + size * 0.45])
        for j in range(nv):
            b = 2 * math.pi * j / nv
            t = 0.5 + 0.5 * math.cos(b)
            q = h + (o - h) * t
            V.append((*q, 0.075 + 0.075 * math.copysign(abs(math.sin(b)) ** 0.5, math.sin(b)) * (1 + 0.07 * math.sin(4 * a + ph[2] + 3 * b))))
    F = [(i * nv + j, (i + 1) % nu * nv + j, (i + 1) % nu * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
    p.m.add(V, F, "basalt", (0.5,) * 3, True)
    e = size * 0.45
    a = np.linspace(0, 2 * math.pi, 17)
    cord(p.m, [(0.0, e + 0.075 + 0.085 * math.cos(q), 0.075 + 0.1 * math.sin(q)) for q in a], 0.012)
    pts = [(0.0, e + 0.16, 0.085), (0.02, size + 0.1, 0.02)]
    for k in range(75):                                                    # its rope, coiled down beside it
        q = k * 0.42
        pts.append((0.02 + (0.15 - 0.0012 * k) * math.sin(q), size + 0.27 - (0.15 - 0.0012 * k) * math.cos(q), 0.014 + 0.021 * (q // (2 * math.pi)) + 0.003 * math.sin(3 * q)))
    cord(p.m, pts, 0.011)
    p.lump([(math.cos(q) * size * 0.9, math.sin(q) * size * 1.05, z) for q in a[::2] for z in (0, 0.15)], "anchor")


def bailer(c):
    p = c.part("bailer", note="wooden scoop for bailing")
    turned(p.m, [(0, 0), (0.06, 0.0), (0.085, 0.03), (0.095, 0.09), (0.086, 0.09), (0.075, 0.035), (0.0, 0.014)], (0, 0), 22, HULL, (0.36, 0.27, 0.17), p.rng, 0.02, (1.25, 0.9))
    bar(p.m, [(0.1, 0, 0.06), (0.2, 0, 0.1), (0.33, 0, 0.115)], [0.02, 0.014, 0.016], p.rng, (0.36, 0.27, 0.17), HULL, 8)


def boat_hook(c, L=2.6):
    p = c.part("boat_hook", note="pole with an iron hook")
    bar(p.m, [(-L / 2, 0, 0.02), (L / 2, 0, 0.02)], [0.02, 0.017], p.rng, (0.38, 0.3, 0.2), HULL, 9, 0.004)
    a = np.linspace(-0.4, 3.4, 10)
    bar(p.m, [(L / 2 - 0.08, 0, 0.02), (L / 2 + 0.02, 0, 0.02), *[(L / 2 + 0.05 + 0.035 * math.sin(q), 0.045 - 0.045 * math.cos(q), 0.02) for q in a]], [0.018, 0.01, 0.009, 0.009, 0.008, 0.008, 0.007, 0.006, 0.005, 0.003], p.rng, (0.12, 0.1, 0.09), "iron", 7)


def pole(c, L=3.6):
    p = c.part("pole", note="mooring and poling pole")
    bar(p.m, [(-L / 2, 0, 0.028), (L / 2, 0, 0.028)], [0.028, 0.02], p.rng, (0.3, 0.25, 0.18), HULL, 9, 0.01)


def bow_lamp(c):
    """A clay lamp in an open iron cradle on a pole. Pivot at the foot of the pole."""
    p = c.part("bow_lamp", note="lamp on a pole; put the flame at the spout, 1.52 m up")
    bar(p.m, [(0, 0, 0), (0, 0, 1.4)], [0.025, 0.018], p.rng, (0.33, 0.26, 0.18), HULL, 9, 0.004)
    a = np.linspace(0, 2 * math.pi, 17)
    for z, r in ((1.42, 0.05), (1.5, 0.085)):
        bar(p.m, [(r * math.cos(q), r * math.sin(q), z) for q in a], 0.005, p.rng, (0.12, 0.1, 0.09), "iron", 5)
    for q in a[:-1:4]:
        bar(p.m, [(0.0, 0.0, 1.38), (0.05 * math.cos(q), 0.05 * math.sin(q), 1.42), (0.085 * math.cos(q), 0.085 * math.sin(q), 1.5)], 0.005, p.rng, (0.12, 0.1, 0.09), "iron", 5)
    turned(p.m, [(0, 1.425), (0.045, 1.425), (0.066, 1.45), (0.06, 1.475), (0.02, 1.485), (0.018, 1.47), (0, 1.465)], (0, 0), 20, "terracotta", (0.5,) * 3, p.rng, 0.01)
    bar(p.m, [(0.05, 0, 1.452), (0.1, 0, 1.468), (0.115, 0, 1.478)], [0.022, 0.016, 0.013], p.rng, (0.5,) * 3, "terracotta", 9)
    p.beam((0, 0, 0), (0, 0, 1.5), 0.04, "lamp pole")


def water_inside(c, ln, z):
    """The water in a swamped boat."""
    p = c.part("water_inside", note="water surface inside the swamped boat")
    X = np.linspace(-ln.L / 2 + 0.2, ln.L / 2 - 0.35, 40)
    H = [ln.side(x, z, 0.02) for x in X]
    n = len(X)
    V = [(x, -h, z) for x, h in zip(X, H)] + [(x, h, z) for x, h in zip(X, H)]
    p.m.add(V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], "lake_in", (0.5,) * 3)


def water_mask(c, ln):
    """A closed lump filling the inside of the hull, to keep the lake out of it in the game."""
    p = c.part("water_mask", note="not to be drawn: the inside of the boat, where the lake must not show")
    S, K = np.linspace(-0.97, 0.97, 30), np.linspace(0, 1, 9)
    V, n = [], 0
    for s in S:
        q = ln.inner(s, K, 0.02)
        V += [*(q[::-1] * MIRROR), *q[1:]]
    n = 17
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(S) - 1) for j in range(n - 1)]
    F += [(i * n, (i + 1) * n, (i + 1) * n + n - 1, i * n + n - 1) for i in range(len(S) - 1)] + [tuple(range(n))[::-1], tuple(range((len(S) - 1) * n, len(S) * n))]
    p.m.add(V, F, "mask", (0.5,) * 3)


# -------------------------------------------------------------- the boats

def everyday(c, ln, pins, gear, inside):
    """States shared by every boat. gear: parts lying in it; inside: where the oars are stowed."""
    out = [("oar_pin", at(*q, rz=a)) for q, side, a in pins]
    row = [("oar", at(q[0] - 0.035, q[1], q[2] + 0.035, rz=0 if side > 0 else 180) @ at(rx=-14)) for q, side, a in pins]
    stow = [("oar", M) for M in inside]
    c.sets = dict(pins=out, row=row, stow=stow, gear=gear)
    return out, row, stow


FISHERS = {
    "fish1": ("Hanan's patched family boat", dict(rgb=(0.36, 0.3, 0.23), mix=0.42, other=((0.52, 0.4, 0.26), (0.25, 0.21, 0.17), (0.43, 0.31, 0.2), (0.33, 0.31, 0.28), (0.5, 0.44, 0.34)), vary=0.12), dict(patches=9, sail=(0.52, 0.45, 0.34), sew=9)),
    "fish2": ("Zebedee's well-kept boat", dict(rgb=(0.47, 0.34, 0.21), vary=0.07, rail=(0.4, 0.28, 0.17)), dict(sail=(0.66, 0.6, 0.48))),
    "fish3": ("Plain working boat", dict(rgb=(0.37, 0.28, 0.19), vary=0.13, mix=0.06, other=((0.48, 0.37, 0.24),)), dict(patches=2, sail=(0.58, 0.51, 0.4), sew=2)),
    "fish4": ("Old gray boat", dict(rgb=(0.33, 0.315, 0.285), vary=0.12, mix=0.08, other=((0.25, 0.235, 0.21),)), dict(patches=4, sail=(0.46, 0.42, 0.35), sew=5)),
    "fish5": ("Avtalion's boat, with the red strake all of his carry", dict(rgb=(0.4, 0.29, 0.185), vary=0.07, top=(0.36, 0.085, 0.05)), dict(sail=(0.63, 0.56, 0.44))),
}


def patch_boards(p, ln, n):
    """Pieces nailed over old damage on the outside, with pitch round them."""
    done = []
    while len(done) < n:
        s, k, side = p.rng.uniform(-0.65, 0.7), p.rng.uniform(0.42, 0.88), p.rng.choice((1, -1))
        if any(q == side and abs(a - s) < 0.22 and abs(b - k) < 0.14 for a, b, q in done):
            continue
        done.append((s, k, side))
        g = MIRROR if side < 0 else np.ones(3)
        l, h = p.rng.uniform(0.035, 0.085), p.rng.uniform(0.028, 0.045)
        for grow, off, mat, rgb in ((0.35, -0.003, "pitch", (0.5,) * 3), (0.0, -0.02, HULL, p.rng.choice([(0.54, 0.41, 0.26), (0.3, 0.24, 0.18), (0.46, 0.36, 0.25)]))):
            S, K = np.linspace(s - l * (1 + grow), s + l * (1 + grow), 7), np.linspace(k - h * (1 + grow), k + h * (1 + grow), 4)
            V = np.array([ln.inner(a, K, off) for a in S] + [ln.inner(a, K, 0.004) for a in S]).reshape(-1, 3) * g
            q = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(6) for j in range(3)]
            rim = [j for j in range(4)] + [i * 4 + 3 for i in range(1, 7)] + [24 + j for j in (2, 1, 0)] + [i * 4 for i in range(5, 0, -1)]
            q += [(a, b, b + 28, a + 28) for a, b in zip(rim, rim[1:] + rim[:1])]
            if side < 0:
                q = [f[::-1] for f in q]
            p.m.add(V, q, mat, _shade(rgb, 0.1, p.rng))
        for a in (S[0] * 0.9 + S[-1] * 0.1, S[3], S[0] * 0.1 + S[-1] * 0.9):
            for b in (K[0] * 0.8 + K[-1] * 0.2, K[0] * 0.2 + K[-1] * 0.8):
                bar(p.m, [ln.inner(a, b, 0.0) * g, ln.inner(a, b, -0.024) * g], 0.008, p.rng, (0.12, 0.09, 0.07), "iron", 5)


def fishing_hull(p, ln, look, patches=0, gone=None):
    """The whole hull of the lake's fishing boat (the boatyards' boats use it too). Returns where the oar pins stand."""
    rgb = look["rgb"]
    shell(p, ln, 13, look, 0.3, gone=gone)
    inner = look.get("ribs", rgb)
    bottom_boards(p, ln, -2.35, 2.75, 0.3, inner)
    for x in (2.05, 0.1, -0.85):
        thwart(p, ln, x, 0.74, inner)
    thwart(p, ln, 1.05, 0.74, inner, w=0.36, t=0.07)                       # the mast goes through this one
    thwart(p, ln, -1.98, 0.74, inner, w=0.3, y0=0.25)                      # the step up to the stern deck
    plank(p.m, (0.75, 0, 0.16), (1.35, 0, 0.16), 0.2, 0.16, p.rng, inner, HULL)
    deck(p, ln, -4.02, -2.15, 1.14, inner)
    deck(p, ln, 2.95, 3.95, 1.08, inner)
    S = np.linspace(-0.5, 0.62, 16)
    for side in (1, -1):                                                   # the stringer the benches rest on
        sweep(p.m, [(x, side * ln.side(x, 0.66, 0.055), 0.665) for x in S * ln.L / 2], (0, 0, 1.0), 0.07, 0.035, HULL, _shade(inner, 0.1, p.rng))
    b = steering_beam(ln)                                                  # the beam the steering oar is lashed to
    plank(p.m, (-2.62, -b, 1.34), (-2.62, b, 1.34), 0.1, 0.1, p.rng, inner, HULL)
    p.beam((-2.62, -b, 1.34), (-2.62, b, 1.34), 0.05, "beam")
    patch_boards(p, ln, patches)
    return tholes(p, ln, [(1.68, 1), (0.68, -1), (-0.27, 1), (-1.22, -1)], inner)


def steering_beam(ln):
    """Half the length of the beam across the stern."""
    return ln.side(-2.62, 1.3) + 0.24


def fishing_boat(key):
    title, look, more = FISHERS[key]
    c = Craft(key, title, "fish", ("hull", "sail_set", "sail_rolled"))
    c.draft = 0.42
    ln = c.lines = Lines(8.2, 2.3, 1.2)
    p = c.part("hull", note="planked shell with decks, benches and floor boards")
    pins = fishing_hull(p, ln, look, more.get("patches", 0))
    b = steering_beam(ln)
    thole_pin(c, (0.42, 0.33, 0.22))
    oar(c)
    steering_oar(c)
    H, x = 5.3, 1.05
    mast(c, H)
    sail(c, 4.3, 3.35, more["sail"], patches=more.get("sew", 0))
    sail_rolled(c, 4.3, tuple(0.92 * v for v in more["sail"]))
    zm, zy = 0.24, 4.72
    rigging(c, ln, x, H, zm)
    sheets(c, ln, x, zy)
    anchor(c)
    bailer(c)
    boat_hook(c)
    water_inside(c, ln, 1.02)
    water_mask(c, ln)
    n = c.part("nets", note="nets heaped on the stern deck")
    n.prop("net_heap", -3.0, 0.15, 0, 20, 1.45)
    n.prop("net_heap_b", -2.6, -0.4, 0, 80, 0.95)
    g = c.part("catch", note="baskets, water jar and cloak; loose things")
    g.prop("fish_basket_a", -1.35, -0.55, 0, 20)
    g.prop("fish_basket_b", -1.32, 0.0, 0, 70)
    g.prop("jar_b", 2.5, 0.35, 0, 0, 0.75)
    pins_, row, stow = everyday(c, ln, pins, [], [at(-0.5, s * 0.6 + o, 0.785 + abs(o) * 0.12, rz=-90 - s) for s in (1, -1) for o in (0, 0.11 * s)])
    steer = lambda a=22: ("steering_oar", at(-2.7, -(b - 0.08), 1.34) @ at(ry=a) @ at(rx=-4))
    gear = [("anchor", at(3.42, 0.0, 1.08, rz=90)), ("bailer", at(-1.6, 0.55, 0.3, rz=40)), ("boat_hook", at(0.2, 0.86, 0.75, rz=-1)), ("nets", at(z=1.14)), ("catch", at(z=0.3))]
    up = [("mast", at(x, 0, zm)), ("rigging",)]
    hull_ = [("hull",)] + pins_
    c.states = {
        "sail_up": hull_ + up + gear + stow + [steer(), ("sail_set", at(x + 0.1, 0, zy)), ("sheets",)],
        "rowing": hull_ + up + gear + row + [steer(), ("sail_rolled", at(x + 0.12, 0, zy, rx=3))],
        "beached": hull_ + up + gear + stow + [("sail_rolled", at(x + 0.12, 0, zy, rx=3)), ("steering_oar", at(-0.9, -0.42, 0.83) @ at(rz=180) @ at(ry=-90) @ at(rz=90))],
        "mast_down": hull_ + gear + stow + [("mast", at(-2.2, 0.72, 0.86) @ at(rz=-7) @ at(ry=88.5)), ("sail_rolled", at(0.3, 0.33, 0.87, rz=83)), steer()],
        "swamped": hull_ + [("water_inside",), ("mast", at(x, 0, zm))],
        "overturned": [("hull", at(rx=180, z=1.45))],
    }
    c.walk = dict(start=(0, -3, 0), goals={"floor": (-0.4, 0.0, 0.3), "bow deck": (3.3, 0, 1.08), "stern deck": (-3.0, 0, 1.14), "under the bow bench": (2.5, 0, 0.3)})
    return c


def wreck(key):
    """Malluch's boat on the lake bed: planks sprung and lost, mast snapped, no gear."""
    c = Craft(key, "Malluch's sunken boat")
    ln = c.lines = Lines(8.2, 2.3, 1.2)
    p = c.part("hull", note="for the lake bed only; not a boat that floats")
    look = dict(rgb=(0.25, 0.235, 0.19), vary=0.2, mix=0.2, other=((0.18, 0.18, 0.14), (0.3, 0.27, 0.22)), curl=((-0.03, 0.12),))
    holed = lambda side, i, s, rng: (side > 0 and 5 <= i <= 8 and 0.0 < s < 0.75) or (i > 9 and rng.random() < 0.35) or (i > 3 and rng.random() < 0.08)
    shell(p, ln, 13, look, 0.3, gone=holed)
    bottom_boards(p, ln, -2.2, 0.4, 0.3, look["rgb"], n=3)
    for x in (0.1, -0.85):
        thwart(p, ln, x, 0.74, look["rgb"])
    thwart(p, ln, 1.05, 0.74, look["rgb"], w=0.36, t=0.07)
    deck(p, ln, -3.95, -2.9, 1.14, look["rgb"])
    bar(p.m, [(1.05, 0, 0.24), (1.05, 0, 1.0), (1.07, 0.01, 1.55)], [0.07, 0.068, 0.03], p.rng, look["rgb"], HULL, 9)
    q = c.part("fallen_mast", note="the broken length of mast, lying beside the wreck")
    bar(q.m, [(0, 0, 0.07), (0.12, 0, 0.07), (3.7, 0, 0.05)], [0.03, 0.068, 0.043], q.rng, look["rgb"], HULL, 11)
    q.beam((0, 0, 0.06), (3.7, 0, 0.06), 0.06, "mast")
    c.states = {"sunk": [("hull", at(rx=-11, ry=2)), ("fallen_mast", at(-0.6, -2.0, 0, rz=17))]}
    c.walk = dict(start=(0, -4, 0), goals={})
    return c


def skiff(key):
    look = {"skiff1": dict(rgb=(0.4, 0.3, 0.2), vary=0.12, mix=0.1, other=((0.5, 0.39, 0.25),)), "skiff2": dict(rgb=(0.32, 0.3, 0.265), vary=0.14, mix=0.15, other=((0.42, 0.32, 0.21), (0.25, 0.23, 0.2)))}[key]
    c = Craft(key, "Skiff" if key == "skiff1" else "Old skiff", "skiff", ("hull",))
    ln = c.lines = Lines(4.5, 1.5, 0.62, bow=0.17, stern=0.12, flat=3.0, bowline=(-0.32, -0.12, 0.0), sternline=(0.3, 0.1, 0.0), rise=(0.09, 0.07), full=(3.6, 0.5, 2.2, 0.72))
    p = c.part("hull", note="open boat, no mast")
    shell(p, ln, 8, dict(look, foot=0.0, stem=0.08, curl=((-0.01, 0.07),)), 0.34, t=0.024, bands=(0, 0.45, 0.75, 1.0))
    rgb = look["rgb"]
    bottom_boards(p, ln, -1.2, 1.35, 0.17, rgb, 4)
    for x in (1.2, 0.05, -1.25):
        thwart(p, ln, x, 0.45, rgb, w=0.25, t=0.036)
    pins = tholes(p, ln, [(-0.32, 1), (-0.32, -1)], rgb)
    thole_pin(c, (0.42, 0.33, 0.22))
    oar(c, 2.5, 0.68)
    pole(c, 3.4)
    anchor(c, size=0.13)
    bailer(c)
    water_inside(c, ln, 0.52)
    water_mask(c, ln)
    pins_, row, stow = everyday(c, ln, pins, [], [at(-0.5, s * 0.4, 0.485, rz=-90 - 4 * s) for s in (1, -1)])
    gear = [("anchor", at(1.68, 0, 0.21, rz=90)), ("bailer", at(-0.65, 0.25, 0.17, rz=20))]
    c.states = {
        "beached": [("hull",)] + pins_ + gear + stow,
        "rowing": [("hull",)] + pins_ + gear + row,
        "swamped": [("hull",)] + pins_ + [("water_inside",)],
        "overturned": [("hull", at(rx=180, z=0.72))],
    }
    c.draft = 0.2
    c.walk = dict(start=(0, -2.5, 0), goals={"floor": (-0.5, 0.0, 0.17)})
    return c


def smugglers(key):
    c = Craft(key, "Smugglers' boat")
    ln = c.lines = Lines(6.6, 1.75, 0.6, bow=0.13, stern=0.1, flat=5.5, bowline=(-0.75, -0.3, 0.0), sternline=(0.7, 0.28, 0.0), rise=(0.16, 0.18), full=(3.0, 0.6, 2.4, 0.7), ends=(3.2, 2.6), flare=0.86)
    p = c.part("hull", note="flat bottom, tarred black, no mast")
    look = dict(rgb=(0.5,) * 3, vary=0.12, mat="pitch", nails=False, foot=0.0, stem=0.05, curl=((-0.01, 0.05),))
    shell(p, ln, 8, look, 0.42, t=0.026, bands=(0, 0.35, 0.7, 1.0))
    dark = (0.2, 0.17, 0.135)
    bottom_boards(p, ln, -1.9, 2.0, 0.16, dark, 5)
    for x in (1.75, 0.55, -0.75, -2.1):
        thwart(p, ln, x, 0.44, dark, w=0.24, t=0.036)
    pins = tholes(p, ln, [(0.18, 1), (0.18, -1), (-1.12, 1), (-1.12, -1)], dark)
    thole_pin(c, dark)
    oar(c, 2.8, 0.75, dark, rags=True)
    pole(c, 3.8)
    water_mask(c, ln)
    g = c.part("load_smuggled", note="sacks and jars under a dark cloth")
    for i, (x, y, n, k) in enumerate(((1.0, 0.3, "sack_big", .8), (1.25, -0.2, "sack", .9), (1.02, -0.38, "sack_b", .9), (1.4, 0.24, "jar_b", .8), (1.38, -0.55, "jar_a", .72))):
        g.prop(n, x, y, 0.16, 70 * i, k)
    pins_, row, stow = everyday(c, ln, pins, [], [at(-0.6, s * 0.55 + o, 0.475 + abs(o) * 0.1, rz=-90 - s) for s in (1, -1) for o in (0, 0.1 * -s)])
    c.states = {
        "beached": [("hull",)] + pins_ + stow + [("load_smuggled",)],
        "rowing": [("hull",)] + pins_ + row + [("load_smuggled",)],
        "empty": [("hull",)] + pins_ + stow,
        "overturned": [("hull", at(rx=180, z=0.68))],
    }
    c.draft = 0.2
    c.walk = dict(start=(0, -3, 0), goals={"floor": (-0.1, 0.0, 0.16)})
    return c


def patrol(key):
    """Our own design for Antipas' men: no record of such a boat is known."""
    c = Craft(key, "Patrol boat")
    ln = c.lines = Lines(9.0, 2.0, 1.0, bow=0.22, stern=0.42, flat=2.7, bowline=(0.0, -0.36, -0.16), rise=(0.18, 0.05), full=(3.0, 0.6, 2.1, 0.85))
    p = c.part("hull", note="narrow hull for six oars")
    rgb = (0.42, 0.31, 0.2)
    look = dict(rgb=rgb, vary=0.06, top=(0.33, 0.1, 0.05), foot=0.3)
    shell(p, ln, 11, look, 0.3)
    bottom_boards(p, ln, -2.6, 2.9, 0.26, rgb, 4)
    X = (2.0, 0.95, -0.1, -1.15)
    for x in X[:1] + X[2:]:
        thwart(p, ln, x, 0.66, rgb)
    thwart(p, ln, X[1], 0.66, rgb, w=0.36, t=0.07)
    thwart(p, ln, -2.25, 0.66, rgb, w=0.3, y0=0.2)
    plank(p.m, (0.65, 0, 0.14), (1.25, 0, 0.14), 0.2, 0.15, p.rng, rgb, HULL)
    deck(p, ln, -4.35, -2.42, 1.02, rgb)
    deck(p, ln, 3.05, 4.2, 0.98, rgb)
    b = ln.side(-2.9, 1.12) + 0.24
    plank(p.m, (-2.9, -b, 1.17), (-2.9, b, 1.17), 0.1, 0.1, p.rng, rgb, HULL)
    p.beam((-2.9, -b, 1.17), (-2.9, b, 1.17), 0.05, "beam")
    pins = tholes(p, ln, [(x, s) for x in (1.6, -0.5, -1.55) for s in (1, -1)], rgb)
    thole_pin(c, (0.42, 0.33, 0.22))
    oar(c, 3.4, 0.86)
    steering_oar(c)
    H, x, zm, zy = 4.4, X[1], 0.21, 3.95
    mast(c, H, 0.06)
    sail(c, 3.0, 2.55, (0.62, 0.56, 0.45))
    sail_rolled(c, 3.0)
    rigging(c, ln, x, H, zm)
    sheets(c, ln, x, zy)
    bow_lamp(c)
    anchor(c)
    boat_hook(c)
    bailer(c)
    water_mask(c, ln)
    q = c.part("shields", note="the crew's shields hung outside the rail")
    for px in (2.35, 0.55, 0.05, -2.2):
        for s in (1, -1):
            hang_shield(q, ln, px, s)
    pins_, row, stow = everyday(c, ln, pins, [], [at(-0.6, s * 0.42 + o, 0.70 + abs(o) * 0.1, rz=-90 - s) for s in (1, -1) for o in (0, 0.1 * s, 0.2 * s)])
    base = [("hull",)] + pins_ + [("mast", at(x, 0, zm)), ("rigging",), ("shields",), ("bow_lamp", at(3.75, 0, 0.98)), ("anchor", at(3.4, 0.05, 0.98, rz=90)), ("boat_hook", at(0.4, 0.75, 0.67)), ("steering_oar", at(-2.98, -(b - 0.08), 1.17) @ at(ry=22) @ at(rx=-4))]
    c.states = {
        "rowing": base + row + [("sail_rolled", at(x + 0.1, 0, zy, rx=2))],
        "sail_up": base + stow + [("sail_set", at(x + 0.09, 0, zy)), ("sheets",)],
        "beached": [q for q in base if q[0] != "steering_oar"] + stow + [("sail_rolled", at(x + 0.1, 0, zy, rx=2)), ("steering_oar", at(-0.9, -0.62, 0.8) @ at(rz=180) @ at(ry=-90) @ at(rz=90))],
    }
    c.draft = 0.38
    c.walk = dict(start=(0, -3, 0), goals={"floor": (-0.6, 0.0, 0.26), "bow deck": (3.3, 0, 0.98), "stern deck": (-3.2, 0, 1.02)})
    return c


def hang_shield(p, ln, x, side):
    """An oval shield of leather over wood, tied by its grip to the rail."""
    s = ln.s_at(x)
    c = ln.inner(s, 0.86, -0.075) * [1, side, 1]
    up = (ln.inner(s, 1.0, 0) - ln.inner(s, 0.7, 0)) * [1, side, 1]
    up /= np.linalg.norm(up)
    al = (ln.inner(s + 0.03, 0.86, 0) - ln.inner(s - 0.03, 0.86, 0)) * [1, side, 1]
    al /= np.linalg.norm(al)
    out = np.cross(al, up)
    out *= 1 if out[1] * side > 0 else -1
    nr, na = 7, 28
    red = p.rng.choice([(0.3, 0.07, 0.04), (0.26, 0.1, 0.05), (0.28, 0.17, 0.08)])
    V, F = [], []
    for sgn in (1, -1):
        for i in range(nr):
            r = i / (nr - 1)
            for a in np.linspace(0, 2 * math.pi, na, endpoint=False):
                V.append(c + al * 0.27 * r * math.cos(a) + up * 0.45 * r * math.sin(a) + out * (0.075 * (1 - r * r) + 0.007 * sgn))
    for sgn in (0, 1):
        o = sgn * nr * na
        q = [(o + i * na + j, o + i * na + (j + 1) % na, o + (i + 1) * na + (j + 1) % na, o + (i + 1) * na + j) for i in range(nr - 1) for j in range(na)]
        F += [f if (side < 0) != bool(sgn) else f[::-1] for f in q]
    p.m.add(V, F, "hide", red, True)
    a = np.linspace(0, 2 * math.pi, 33)
    bar(p.m, [c + al * 0.27 * math.cos(q) + up * 0.45 * math.sin(q) for q in a], 0.011, p.rng, (0.3, 0.2, 0.1), "bronze", 6)
    B = [(0.0, 0.055), (0.03, 0.05), (0.055, 0.032), (0.07, 0.0)]
    t = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    V = [c + out * (0.075 + h) + (al * math.cos(q) + up * math.sin(q)) * (r + 1e-4) for r, h in B for q in t]
    F = [(i * 16 + j, i * 16 + (j + 1) % 16, i * 16 + 16 + (j + 1) % 16, i * 16 + 16 + j) for i in range(3) for j in range(16)]
    p.m.add(V, [f if side < 0 else f[::-1] for f in F], "bronze", (0.5,) * 3, True)
    p.lump([c + al * a * 0.24 + up * b * 0.4 + out * d for a in (-1, 1) for b in (-1, 1) for d in (0, 0.09)], "shield")


def cargo(key):
    """After the sailing ship on the Magdala mosaic as Raban reads it: mast well forward, a spar over the bow, low wide bow and high stern."""
    c = Craft(key, "Cargo boat")
    ln = c.lines = Lines(10.0, 3.0, 1.65, bow=0.3, stern=0.6, flat=3.0, bowline=(0.0, -0.34, -0.1), sternline=(1.0, 0.26, 0.0), rise=(0.22, 0.06), full=(3.4, 0.52, 2.7, 0.66))
    p = c.part("hull", note="deep hull with an open hold amidships")
    rgb = (0.38, 0.28, 0.18)
    look = dict(rgb=rgb, vary=0.11, mix=0.05, other=((0.47, 0.36, 0.23),), curl=((-0.04, 0.24), (0.0, 0.5), (0.14, 0.74), (0.4, 0.87), (0.64, 0.82)))
    shell(p, ln, 17, look, 0.33, t=0.036, bands=(0, 0.25, 0.45, 0.65, 0.83, 1.0))
    bottom_boards(p, ln, -2.6, 3.0, 0.34, rgb, 7)
    for x in (1.95, -2.1):                                                 # cross beams at the ends of the hold
        thwart(p, ln, x, 1.17, rgb, w=0.3, t=0.09)
    thwart(p, ln, 1.6, 0.76, rgb, w=0.4, y0=0.4)                        # steps out of the hold
    thwart(p, ln, -1.75, 0.76, rgb, w=0.4, y0=0.4)
    plank(p.m, (1.6, 0, 0.18), (2.35, 0, 0.18), 0.24, 0.2, p.rng, rgb, HULL)
    deck(p, ln, -4.85, -2.25, 1.55, rgb)
    deck(p, ln, 2.35, 4.75, 1.5, rgb)
    for s in (1, -1):                                                      # side benches for the rowers, along the hold
        X = np.linspace(-2.1, 2.3, 9)
        O = [ln.side(x, 1.16, 0.034) for x in X]
        for i in range(8):
            board(p.m, [(X[i] + 0.002, s * (O[i] - 0.42)), (X[i + 1] - 0.002, s * (O[i + 1] - 0.42)), (X[i + 1] - 0.002, s * O[i + 1]), (X[i] + 0.002, s * O[i])], 1.13, 1.17, HULL, _shade(rgb, 0.12, p.rng))
            p.lump([(X[i + a], s * (O[i + a] - b), z) for a in (0, 1) for b in (0, 0.42) for z in (1.1, 1.17)], "side bench")
            plank(p.m, (X[i] + 0.27, s * (O[i] - 0.4), 1.11), (X[i] + 0.27, s * ln.side(X[i] + 0.27, 0.85, 0.05), 0.85), 0.05, 0.05, p.rng, rgb, HULL)
    b = ln.side(-3.2, 1.75) + 0.26
    plank(p.m, (-3.2, -b, 1.9), (-3.2, b, 1.9), 0.12, 0.12, p.rng, rgb, HULL)
    p.beam((-3.2, -b, 1.9), (-3.2, b, 1.9), 0.06, "beam")
    e = ln.skin(1, 1.0)
    bar(p.m, [(2.9, 0.12, 1.62), (e[0] - 0.2, 0.12, e[2] + 0.14), (e[0] + 1.1, 0.1, e[2] + 0.62)], [0.06, 0.055, 0.04], p.rng, rgb, HULL, 10)     # the spar over the bow
    p.beam((e[0], 0.12, e[2] + 0.2), (e[0] + 1.1, 0.1, e[2] + 0.62), 0.06, "spar")
    pins = tholes(p, ln, [(0.9, 1), (0.9, -1), (-1.0, 1), (-1.0, -1)], rgb)
    thole_pin(c, (0.42, 0.33, 0.22))
    oar(c, 4.2, 1.15)
    steering_oar(c, 3.7)
    H, x, zm, zy = 6.6, 1.95, 0.28, 6.0
    mast(c, H, 0.095)
    sail(c, 5.6, 4.0, (0.6, 0.53, 0.42), patches=2)
    sail_rolled(c, 5.6)
    rigging(c, ln, x, H, zm)
    cord(c.parts["rigging"].m, [(e[0] + 1.02, 0.1, e[2] + 0.62), (x, 0, zm + H - 0.3)], 0.012, 0.08, 20)
    sheets(c, ln, x, zy)
    anchor(c, size=0.26)
    boat_hook(c, 3.0)
    pole(c, 4.2)
    bailer(c)
    water_mask(c, ln)
    a = c.part("awning", note="cloth over poles for passengers; lifts off")
    from buildings.parts import cloth_roof
    from shapely.geometry import Polygon
    top = 1.62 + 1.55
    q = [(-1.9, -1.2), (1.3, -1.25), (1.3, 1.25), (-1.9, 1.2)]
    posts = [(-1.8, -1.12), (1.2, -1.16), (1.2, 1.16), (-1.8, 1.12)]
    cloth_roof(a.m, Polygon(q), top, posts, a.rng, (0.5, 0.42, 0.3), sag=0.1)
    for u, v in posts:
        bar(a.m, [(u, v, 1.17), (u, v, top - 0.01)], [0.03, 0.024], a.rng, rgb, HULL, 8, 0.003)
        a.beam((u, v, 1.17), (u, v, top), 0.035, "awning pole")
    z = 0.34
    j = c.part("load_jars", note="jars of fish sauce and oil, bedded in straw")
    for i in range(6):
        for k in range(4):
            j.prop(("jar_a", "jar_b", "jar_c")[(i + 2 * k) % 3], -1.5 + 0.5 * i + 0.04 * (k % 2), -0.66 + 0.44 * k, z + 0.03, 57 * (i + k), 0.95)
    straw(j, -1.8, 1.35, -0.92, 0.92, z, 0.22)
    j = c.part("load_grain", note="sacks of grain, two high")
    for i in range(6):
        for k in range(3):
            j.prop(("sack_big", "sack", "sack_b")[(i + k) % 3], -1.5 + 0.52 * i, -0.58 + 0.56 * k, z, 41 * (i + 3 * k), 1.0)
    j = c.part("load_stone", note="cut basalt blocks on bearers")
    for i in range(3):
        plank(j.m, (-1.35 + 1.15 * i - 0.28, -0.8, z + 0.04), (-1.35 + 1.15 * i - 0.28, 0.8, z + 0.04), 0.1, 0.08, j.rng, rgb, "timber")
        plank(j.m, (-1.35 + 1.15 * i + 0.28, -0.8, z + 0.04), (-1.35 + 1.15 * i + 0.28, 0.8, z + 0.04), 0.1, 0.08, j.rng, rgb, "timber")
        for k in range(2):
            j.prop(("block_a", "block_b")[(i + k) % 2], -1.35 + 1.15 * i, -0.4 + 0.8 * k, z + 0.08, 2 * (i - k), 1.0)
    j = c.part("load_animals", note="straw underfoot, a trough and a hurdle; the animals are yours to add")
    straw(j, -1.9, 1.5, -0.95, 0.95, z, 0.05)
    j.prop("goat_trough", -1.55, -0.3, z + 0.02, 90, 1.0)
    from buildings.parts import woven
    woven(j.m, [(1.3, -0.9), (1.3, 0.4)], z + 0.95, j.rng, 0.22, (0.3, 0.23, 0.14))
    j.box(1.27, 1.33, -0.9, 0.4, z, z + 0.95, "hurdle")
    pins_, row, stow = everyday(c, ln, pins, [], [at(-0.5, s * 1.18 + o, 1.21, rz=-90 - s) for s in (1, -1) for o in (0, 0.13 * -s)])
    base = [("hull",)] + pins_ + [("mast", at(x, 0, zm)), ("rigging",), ("anchor", at(4.0, -0.35, 1.5, rz=70)), ("boat_hook", at(-3.4, 0.72, 1.55, rz=8)), ("bailer", at(-2.35 + 4.4, 0.75, 0.76, rz=30))]
    steer = [("steering_oar", at(-3.3, -(b - 0.09), 1.9) @ at(ry=20) @ at(rx=-4))]
    furl = [("sail_rolled", at(x + 0.14, 0, zy, rx=2))]
    c.states = {
        "sail_up": base + steer + stow + [("sail_set", at(x + 0.13, 0, zy)), ("sheets",), ("load_jars",)],
        "rowing": base + steer + row + furl + [("load_grain",)],
        "passengers": base + steer + stow + furl + [("awning",)],
        "stone": base + steer + stow + furl + [("load_stone",)],
        "animals": base + steer + stow + furl + [("load_animals",)],
        "empty": base + steer + stow + furl,
    }
    c.draft = 0.6
    c.walk = dict(state="empty", start=(-0.5, 0, 0.34), goals={"hold": (0.8, 0.0, 0.34), "bow deck": (3.3, 0, 1.5), "stern deck": (-3.4, 0, 1.55)})
    return c


def straw(p, x0, x1, y0, y1, z, h):
    """Loose straw over a floor."""
    nx, ny = 26, 16
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij")
    e = np.minimum(1, np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / 0.15)
    Z = z + 0.004 + h * e ** 0.6 * (0.85 + 0.15 * np.sin(X * 9 + 2 * np.sin(Y * 7)) * np.cos(Y * 8))
    p.m.add(np.stack([X, Y, Z], -1).reshape(-1, 3), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], "straw", (0.5, 0.4, 0.2), True)
    for _ in range(int(260 * (x1 - x0) * (y1 - y0))):
        x, y, a, l = p.rng.uniform(x0, x1), p.rng.uniform(y0, y1), p.rng.uniform(0, 6.3), p.rng.uniform(0.06, 0.16)
        i, j = min(nx - 1, round((x - x0) / (x1 - x0) * (nx - 1))), min(ny - 1, round((y - y0) / (y1 - y0) * (ny - 1)))
        q = np.array([x, y, Z[i, j] + 0.008])
        d = np.array([math.cos(a), math.sin(a), p.rng.uniform(-0.15, 0.3)]) * l / 2
        bar(p.m, [q - d, q + d], 0.0028, p.rng, (0.5, 0.4, 0.2), "straw", 3)


BUILD = {**{k: fishing_boat for k in FISHERS}, "wreck": wreck, "skiff1": skiff, "skiff2": skiff, "patrol": patrol, "cargo": cargo, "smuggler": smugglers}
BOATS = tuple(BUILD)


def make(key):
    c = BUILD[key](key)
    if "overturned" in c.states:
        def roll(d):                                                       # on its two ends and one rail
            lie = lambda a: [("hull", at(ry=a) @ at(rx=d))]
            return lie(lean(lambda a: lowest(c, lie(a), where=lambda V: V[:, 0] < 0) - lowest(c, lie(a), where=lambda V: V[:, 0] > 0), 15, -15))
        d = lean(lambda d: lowest(c, roll(d), where=lambda V: abs(V[:, 0]) < 0.8) - lowest(c, roll(d)) - 0.02, 175, 115)
        c.states["overturned"] = settle(c, roll(d))
    return c
