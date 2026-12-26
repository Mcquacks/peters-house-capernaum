"""Group 3: olive presses, pottery yards, tannery."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box

from . import parts as P
from .catalog import CATALOG, DEFAULT, k_firewood
from .masonry import prism


def f_crusher(b, at, r):
    P.crusher(b.m["fittings"], b.mason, at, r, b.rng)
    b.hit(Point(*at).buffer(r, 6), 0, 0.64, "crushing basin")
    f = P.frame(at, 25)
    b.hit(Polygon([f(x, y)[:2] for x, y in ((0.22, -0.42), (0.6, -0.42), (0.6, 0.42), (0.22, 0.42))]), 0.6, 1.36, "crushing wheel")
    b.hit(Polygon([f(x, y)[:2] for x, y in ((0.55, -0.05), (1.75, -0.05), (1.75, 0.05), (0.55, 0.05))]), 0.9, 1.04, "pole")


def f_press(b, at, L, turn):
    P.beam_press(b.m["fittings"], b.mason, at, L, turn, b.rng)
    f = P.frame(at, turn)
    q = lambda x0, x1, y0, y1: Polygon([f(x, y)[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    b.hit(Point(*f(1.1, 0)[:2]).buffer(0.5, 5), 0, 1.0, "press bed")
    b.hit(q(-0.3, L - 0.25, -0.16, 0.16), 0.95, 1.4, "press beam")
    b.hit(q(L - 1.75, L - 0.2, -0.24, 0.24), 0, 0.62, "press weights")
    b.hit(Point(*f(1.1, -0.78)[:2]).buffer(0.33, 5), 0, 0.09, "oil vat")
    b.openings.append((q(-0.75, 0.1, -0.24, 0.24), 0.86, 1.5))             # the niche that holds the butt of the beam
    d = f(-0.55, 0)
    b.lay([(q(-0.5, -0.42, -0.24, 0.24), 0.86, 1.5)], style="squared", cap="none", hit=False)


def f_kiln(b, at, r, h, side):
    P.kiln(b.m["fittings"], b.mason, at, r, h, side, b.rng)
    b.hit(Point(*at).buffer(r, 6), 0, h, "kiln")
    f = P.frame(at, side - 90)
    w, t = max(0.2, r * 0.28), 0.24 if r > 0.6 else 0.14
    hh = 0.71 if r > 0.6 else 0.52
    b.hit(Polygon([f(x, y)[:2] for x, y in ((-w - t, r * 0.8), (w + t, r * 0.8), (w + t, r * 1.62), (-w - t, r * 1.62))]), 0, hh, "stoke hole")


def f_wheel(b, at):
    P.wheel(b.m["fittings"], b.mason, at, b.rng)
    b.hit(Point(*at).buffer(0.42, 5), 0, 0.92, "potter's wheel")
    b.prop("bowl_wide", at[0] - 0.55, at[1] + 0.5, 0, 0, 1, solid=False)


def olives(b, x, y, r, h):
    """A heap of picked olives: dark fruit, some still green."""
    P.heap(b.m["fittings"], (x, y), r, h, "produce", (0.07, 0.055, 0.06), b.rng)
    V = np.array([[0.7, 0, 0], [0.22, 0.65, 0], [-0.55, 0.4, 0], [-0.55, -0.4, 0], [0.22, -0.65, 0], [0, 0, 1.0], [0, 0, -1.0]]) * 0.011
    F = [(i, (i + 1) % 5, 5) for i in range(5)] + [((i + 1) % 5, i, 6) for i in range(5)]
    for _ in range(int(1500 * r)):
        a, q = b.rng.uniform(0, 6.3), math.sqrt(b.rng.random()) * 1.12
        z = h * max(0, 1 - q ** 1.7) + 0.012
        c = b.rng.choice(((0.05, 0.035, 0.05), (0.09, 0.05, 0.06), (0.12, 0.13, 0.04), (0.03, 0.03, 0.03)))
        b.m["fittings"].add(V * b.rng.uniform(0.9, 1.5) + [x + math.cos(a) * r * q, y + math.sin(a) * r * q, z], F, "produce", c, True)
    b.hit(Point(x, y).buffer(r * 0.85, 5), 0, h * 0.85, "olives")


def k_olives(b, s):
    olives(b, s.x, s.y, s.r, s.z1)


def k_wetheap(b, s):
    P.heap(b.m["fittings"], (s.x, s.y), s.r, s.z1, "clay_wet", (0.5,) * 3, b.rng, 160, (0.02, 0.05), bit_mat="stick")
    b.hit(Point(s.x, s.y).buffer(s.r * 0.85, 5), 0, s.z1 * 0.8, "heap")


def k_vatjar(b, s):
    b.jar(s.x, s.y, s.z1, s.r)
    P.turned(b.m["fittings"], [(s.r * 0.56, s.z1 * 0.9), (0, s.z1 * 0.9)], (s.x, s.y), 20, "oil", (0.17, 0.14, 0.03), b.rng)


# --------------------------------------------------------- 7. olive presses

def press1_more(b):
    b.lift(2.8, 3.0)
    b.wall([(0.33, 7.9), (0.3, 15.1)], 0.6, 2.6, 3.0)
    b.door((5.5, 8.1), head=1.95)
    b.door((11.4, 10.0), leaf=(0, 95))
    b.roof(3.0, rooms_in=[(-0.2, 7.6), (11.9, 7.4), (11.9, 15.4), (-0.2, 15.4)], parapet=0.8, spouts=[((2.4, 7.75), (2.4, 7.3))])
    for x, y, t in ((0.32, 10.6, 90), (3.4, 14.75, 0), (9.4, 14.7, 0), (2.6, 8.16, 0), (8.6, 8.05, 0)):
        b.window(x, y, t, 0.34, 1.8, 0.44)
    r = b.rng
    for x, y, n, z, t, k in ((4.6, 9.2, "carry_basket", 0, 0, 1.2), (1.3, 9.2, "carry_basket", 0, 30, 1.2), (2.05, 11.95 - 0.02, "ladle", 0.02, 0, 1.2), (10.6, 9.0, "jug", 0.45, 0, 1), (10.6, 9.6, "bowl_wide", 0.45, 0, 1), (10.9, 10.9, "jar_a", 0, 0, 1), (10.85, 11.5, "jar_c", 0, 0, 1), (10.6, 14.1, "jar_a", 0, 0, 1), (10.0, 14.2, "jar_b", 0, 0, 1),
                             (8.4, 4.4, "carry_basket", 0, 0, 1.2), (9.0, 6.9, "carry_basket", 0, 60, 1.2), (13.9, 1.4, "tether", 0, 0, 1), (3.0, 7.4, "broom", 0, 0, 1), (13.4, 13.2, "sack_b", 0, 0, 1), (13.0, 12.7, "sack", 0, 0, 1), (13.2, 9.2, "pannier", 0, 0, 1), (12.95, 14.0, "pannier", 0, 0, 1)):
        b.prop(n, x, y, z, t, k, solid=False if n in ("ladle", "tether") else None, tilt=(9, "X") if n == "broom" else None)


CATALOG["press1"] = dict(
    more=press1_more,
    what=[*[(7.3 + .75 * i, 13.85, "vatjar") for i in range(3)], (9.6, 5.6, "olives"), (11.7, 5.3, "olives"), (1.3, 5.0, "shelf", dict(load="frails", levels=4)), (15.6, 13.4, "wetheap"), (15.6, 9.7, "firewood"), (10.6, 9.3, "bench")],
    views=[((-4.5, -6.5, 8.0), (8, 7, 0.4), 24), ((6.6, 8.7, 1.7), (2.6, 12.4, 0.7), 18, 110), ((9.9, 12.2, 1.7), (2.6, 13.4, 0.8), 20, 110), ((6.8, 1.4, 1.7), (9.5, 8.4, 1.0), 20), ((12.2, 7.6, 1.7), (14.6, 12.4, 0.8), 20)])


def press2_more(b):
    b.door((5.7, 0.4), head=1.9, leaf=(0, 100))
    b.roof(2.6, parapet=0.78, spouts=[((3.0, -0.05), (3.0, -0.5))])
    for x, y, t in ((9.9, 3.4, 90), (0.36, 2.6, 90), (2.4, 0.35, 0)):
        b.window(x, y, t, 0.32, 1.6, 0.42)
    for x, y, n, t, k in ((9.1, 1.2, "carry_basket", 0, 1.2), (3.6, 1.1, "jar_c", 0, 1), (9.3, 5.6, "firewood", 90, 1), (6.4, 5.9, "small_basket", 0, 1), (3.4, -1.3, "carry_basket", 0, 1.2), (1.0, -0.9, "carry_basket", 0, 1.2), (9.5, -0.4, "jug", 0, 1)):
        b.prop(n, x, y, 0.0, t, k)


CATALOG["press2"] = dict(more=press2_more, what=[(2.2, -1.9, "olives")],
                         views=[((-3.0, -7.0, 2.6), (5, 2, 1.2), 24), ((4.4, 1.0, 1.65), (6.6, 4.4, 0.6), 17, 90), ((8.8, 5.6, 1.7), (2.4, 4.6, 0.8), 18, 90)])


# --------------------------------------------------------- 8. pottery yards

def k_claypit(b, s):
    """A shallow pit where clay is trodden with water."""
    q = s.q
    b.holes.append(q.buffer(-0.02))
    R = np.array(q.exterior.coords)[:-1]
    c = R.mean(0)
    n = len(R) * 5
    D = np.array([np.array(q.exterior.interpolate(i / n, normalized=True).coords[0]) for i in range(n)])
    lv = [(1.12, 0.0), (1.02, 0.07), (0.96, 0.03), (0.88, -0.14), (0.8, -0.26)]
    V = np.concatenate([np.column_stack([c + (D - c) * k * (1 + 0.012 * np.sin(np.arange(n) * 1.7 + 3 * k))[:, None], np.full(n, z)]) for k, z in lv] + [[[*c, -0.27]]])
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(lv) - 1) for i in range(n)] + [((len(lv) - 1) * n + i, (len(lv) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
    if Polygon(D).exterior.is_ccw is False:
        F = [f[::-1] for f in F]
    b.m["fittings"].add(V, F, "clay_wet", (0.5,) * 3, True)
    prism(b.m["water"], Polygon(c + (D - c) * 0.86), -0.2, -0.17, "liquid", (0.12, 0.085, 0.055))
    b.hit(q.buffer(0.1).difference(q.buffer(-0.1)), 0, 0.07, "pit rim")


def sherds(b, x, y, r, h, n=420):
    """Broken pots thrown on a heap."""
    P.heap(b.m["fittings"], (x, y), r, h, "earth", (0.5,) * 3, b.rng)
    g = b.rng
    for _ in range(n):
        a, q = g.uniform(0, 6.3), math.sqrt(g.random()) * 1.12
        z = h * max(0, 1 - q ** 1.7) + 0.02
        s, c, k = g.uniform(0.04, 0.13), g.uniform(0.5, 1.4), g.randint(4, 6)
        X = np.array([g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 0.45)])
        X /= np.linalg.norm(X)
        Y = np.cross(X, [g.gauss(0, 0.5), g.gauss(0, 0.5), 1.0])
        Y /= np.linalg.norm(Y)
        N = np.cross(X, Y)
        pts = [(math.cos(t) * s * g.uniform(0.6, 1), math.sin(t) * s * g.uniform(0.6, 1)) for t in np.arange(k) * 2 * math.pi / k]
        o = np.array([x + math.cos(a) * r * q, y + math.sin(a) * r * q, z])
        V = [o + X * u + Y * v - N * (u * u * 4 + e) for e in (0, 0.008) for u, v in pts]
        b.m["fittings"].add(V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [((i + 1) % k, i, k + i, k + (i + 1) % k) for i in range(k)], "terracotta", (0.5 * c,) * 3)
    for i in range(5):                                                     # a few that are nearly whole
        a, q = g.uniform(0, 6.3), g.uniform(0.3, 0.8)
        b.prop(("jar_b", "pot_b", "jug")[i % 3], x + math.cos(a) * r * q, y + math.sin(a) * r * q, h * (1 - q ** 1.7) - 0.02, g.uniform(0, 360), 0.9, solid=False, tilt=(g.uniform(65, 100), "X"))
    b.hit(Point(x, y).buffer(r * 0.85, 5), 0, h * 0.85, "broken pots")


def k_sherds(b, s):
    sherds(b, s.x, s.y, s.r, s.z1)


def k_packed(b, s):
    """Pots packed in straw in a wooden frame, ready for the cart."""
    f = P.frame((s.x, s.y), s.turn)
    w, d = s.w / 2, s.d / 2
    for z in (0.1, 0.26):
        for a, c in (((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d))):
            P.bar(b.m["wood"], [f(*a, z), f(*c, z)], 0.024, b.rng, P.WOOD, "wood", 6)
    for x in (-w, w):
        for y in (-d, d):
            P.bar(b.m["wood"], [f(x, y, 0), f(x, y, 0.36)], 0.028, b.rng, P.WOOD, "wood", 6)
    for i in range(4):
        for j in range(3):
            q = f((-0.5 + (i + 0.5) / 4) * s.w * 0.95, (-0.5 + (j + 0.5) / 3) * s.d * 0.95)
            b.prop(b.rng.choice(("pot_b", "jug", "jar_b", "pot_b")), q[0], q[1], 0.05, b.rng.uniform(0, 360), 0.95, solid=False)
    P.heap(b.m["fittings"], (s.x, s.y), min(w, d) * 0.98, 0.12, "straw", (0.5, 0.4, 0.2), b.rng, 700, (0.06, 0.2), (w / min(w, d), d / min(w, d)))
    b.hit(s.q, 0, 0.5, "packed pots")


def kiln1_more(b):
    r = b.rng
    for x, y, n, z, k in ((3.6, 6.9, "pot_b", 0, 1), (4.0, 6.95, "pot_b", 0, 1), (4.4, 6.9, "jug", 0, 1), (2.3, 10.45, "bowl_wide", 0.7, 1), (5.1, 4.9, "bucket", 0, 1), (9.4, 7.0, "carry_basket", 0, 1.1), (12.1, 7.2, "jar_a", 0, 1), (12.6, 7.3, "jar_b", 0, 1), (12.4, 7.75, "jar_c", 0, 1), (11.6, 3.7, "small_basket", 0, 1)):
        b.prop(n, x, y, z, r.uniform(0, 360), k)
    P.turned(b.m["fittings"], [(0, 0), (0.14, 0), (0.17, 0.06), (0.12, 0.14), (0, 0.16)], (3.05, 10.45, 0.7), 20, "clay_wet", (0.5,) * 3, r, 0.06)
    for i in range(16):                                                    # lamps set out to dry by their kiln
        b.prop("lamp_new", 11.5 + 0.13 * (i % 4), 5.75 + 0.13 * (i // 4), 0.03, r.uniform(-20, 20), 1.25, solid=False, model={"as": "oil_lamp"})
    P.plank(b.m["wood"], (11.4, 5.95, 0.015), (12.0, 5.95, 0.015), 0.6, 0.03, r, P.GREYWOOD)


CATALOG["kiln1"] = dict(
    more=kiln1_more,
    what=[(5.2, 9.0, "shelf", dict(load="pots", levels=4)), (2.7, 2.9, "claypit"), (5.5, 4.4, "vatjar@goods"), (9.0, 2.1, "sherds"), (8.0, 10.9, "firewood"), (12.6, 1.6, "packed"), (2.7, 10.45, "block")],
    views=[((-3.0, -4.0, 4.6), (7, 6, 0.6), 24), ((10.2, 4.6, 1.65), (10.9, 8.8, 0.8), 22), ((4.4, 6.0, 1.65), (3.6, 9.4, 0.8), 20), ((6.4, 0.7, 1.7), (3.0, 3.2, 0), 22), ((14.6, 10.8, 2.6), (8, 5, 0.4), 22)])


def kiln2_more(b):
    r = b.rng
    b.prop("bucket", 3.2, 9.4, 0, 0, 1)
    for x, y, n, z in ((1.35, 7.0, "carry_basket", 0), (3.9, 9.7, "jar_a", 0), (3.4, 4.6, "mattock", 0), (7.0, 7.0, "carry_basket", 0)):
        b.prop(n, x, y, z, 20 * x, 1)
    zs, f = P.shelves(b.m["wood"], (1.35, 9.75), 0.7, 0.32, 1.2, 0, r, 3)
    b.hit(Polygon(b._rect(1.35, 9.75, 0.7, 0.32)), 0, 1.2, "shelves")
    for z in zs:
        for i in range(2):
            b.prop(r.choice(("pot_b", "bowl_wide", "jug")), 1.18 + 0.33 * i, 9.75, z, 0, 0.9, solid=False)


def k_claybin(b, s):
    """A bin of planks and pegs full of clean clay."""
    f = P.frame((s.x, s.y), s.turn)
    w, d = s.w / 2, s.d / 2
    for a, c, up in (((-w, -d), (w, -d), (0, 1)), ((w, -d), (w, d), (1, 0)), ((w, d), (-w, d), (0, 1)), ((-w, d), (-w, -d), (1, 0))):
        P.plank(b.m["wood"], f(*a, 0.17), f(*c, 0.17), 0.33, 0.035, b.rng, P.GREYWOOD, up=f(*up) - f(0, 0))
    P.heap(b.m["fittings"], (s.x, s.y), d * 0.97, 0.42, "clay_wet", (0.5,) * 3, b.rng, squash=(w / d, 1))
    prism(b.m["fittings"], s.q.buffer(-0.02), 0, 0.17, "clay_wet")
    b.hit(s.q, 0, 0.36, "clay bin")


CATALOG["kiln2"] = dict(more=kiln2_more, what=[(2.0, 3.5, "claybin"), (6.2, 9.7, "firewood")],
                        views=[((-2.5, -4.0, 4.4), (6.5, 6, 0.5), 24), ((5.8, 2.0, 1.7), (8.8, 7.8, 0.8), 20), ((5.6, 5.4, 1.65), (2.4, 8.6, 0.8), 21)])


# --------------------------------------------------------------- 11. tannery

def k_tanpit(b, s):
    """A round tan pit with a stone rim, full of bark and water or lime."""
    H = Point(s.x, s.y).buffer(0.6, 8)
    b.lay([(s.q.difference(H), 0, s.z1)], style="squared", cap=0.36, name="pit rim")
    i = int(s.x + s.y * 3) % 3
    c = ((0.045, 0.022, 0.012), (0.075, 0.035, 0.018), (0.03, 0.02, 0.014))[i]
    prism(b.m["water"], H.buffer(0.04), 0.0, 0.17, "liquid", c)
    b.hit(H, 0, 0.17, "tan pit")
    r = b.rng
    for _ in range(60):
        a, q = r.uniform(0, 6.3), 0.55 * math.sqrt(r.random())
        P.bar(b.m["fittings"], [(s.x + q * math.cos(a), s.y + q * math.sin(a), 0.172), (s.x + q * math.cos(a) + r.uniform(-0.05, 0.05), s.y + q * math.sin(a) + r.uniform(-0.05, 0.05), 0.175)], 0.006, r, (0.14, 0.08, 0.05), "bark", 4)
    if i != 1:
        hide_over(b, s.x + 0.6, s.y - 0.35, -30, 0.33, 0.55)


def hide_over(b, x, y, turn, top, size):
    """A wet hide hung over an edge."""
    f = P.frame((x, y), turn)
    n, k = 11, 9
    r = b.rng
    V = []
    for j in range(k):
        t = 2 * j / (k - 1) - 1
        for i in range(n):
            u = 2 * i / (n - 1) - 1
            w = size * (0.75 + 0.2 * math.cos(2.5 * u) + 0.05 * math.sin(7 * u))
            d = t * w
            z = top + 0.012 - max(0, abs(d) - 0.17) * 0.95
            yy = math.copysign(min(abs(d), 0.17 + 0.25 * max(0, abs(d) - 0.17)), d)
            V.append(f(u * size * (0.8 + 0.08 * math.sin(5 * t)), yy, max(z, 0.015) + 0.008 * math.sin(6 * u + 3 * t)))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    c = r.choice(((0.36, 0.25, 0.16), (0.25, 0.15, 0.09), (0.45, 0.36, 0.26)))
    V = np.array(V)
    b.m["fittings"].add(V, F, "leather", c, True)
    b.m["fittings"].add(V - [0, 0, 0.006], [q[::-1] for q in F], "leather", c, True)


def k_washpit(b, s):
    H = Polygon(b._rect(s.x, s.y, 1.6, 1.0, 1))
    b.lay([(s.q.difference(H), 0, s.z1)], style="squared", cap=0.36, name="pit rim")
    lime = s.y > 4.5
    prism(b.m["water"], H.buffer(0.03), 0.0, 0.17, "liquid", (0.42, 0.4, 0.34) if lime else (0.06, 0.06, 0.05))
    b.hit(H, 0, 0.17, "washing pit")


def k_scrape(b, s):
    """The scraping beam: a half log on legs, a hide thrown over it."""
    f = P.frame((s.x, s.y), s.turn)
    a, c = f(-s.w / 2, 0, 0.3), f(s.w / 2, 0, s.z1 + 0.02)
    P.bar(b.m["wood"], [a, c], [0.15, 0.17], b.rng, P.GREYWOOD, "timber", 14, 0.004)
    for y in (-0.17, 0.17):
        P.bar(b.m["wood"], [f(s.w * 0.38, y * 1.6, 0), f(s.w * 0.36, y * 0.5, s.z1 - 0.1)], 0.045, b.rng, P.GREYWOOD, "wood", 8)
    P.bar(b.m["wood"], [f(-s.w * 0.46, -0.24, 0.14), f(-s.w * 0.46, 0.24, 0.14)], 0.1, b.rng, P.GREYWOOD, "timber", 10)
    n, k = 13, 11
    V = []
    for i in range(n):
        u = i / (n - 1)
        p = f(-0.35 + 1.05 * u, 0)
        base = 0.3 + (s.z1 - 0.28) * ((-0.35 + 1.05 * u) + s.w / 2) / s.w
        for j in range(k):
            t = (2 * j / (k - 1) - 1) * (1.75 + 0.25 * math.sin(4 * u))
            rr = 0.178
            y = rr * math.sin(max(-1.5, min(1.5, t)))
            z = base + rr * math.cos(max(-1.5, min(1.5, t))) - max(0, abs(t) - 1.5) * 0.35
            V.append(f(-0.35 + 1.05 * u, y, z))
    F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)]
    V = np.array(V)
    b.m["fittings"].add(V, F, "leather", (0.42, 0.33, 0.24), True)
    b.m["fittings"].add(V, [q[::-1] for q in F], "leather", (0.42, 0.33, 0.24), True)
    b.hit(s.q, 0, s.z1 + 0.1, "scraping beam")


def k_barkheap(b, s):
    r = b.rng
    P.heap(b.m["fittings"], (s.x, s.y), s.d * 0.55, s.z1 * 0.85, "bark", (0.4, 0.3, 0.22), r, squash=(s.w / s.d, 1))
    for _ in range(420):
        a, q = r.uniform(0, 6.3), math.sqrt(r.random())
        R = s.d * 0.56 * q
        z = s.z1 * 0.85 * max(0, 1 - q ** 1.7) + 0.02
        p = np.array([s.x + math.cos(a) * R * s.w / s.d, s.y + math.sin(a) * R, z])
        t = r.uniform(0, 6.3)
        P.plank(b.m["fittings"], p, p + np.array([math.cos(t), math.sin(t), r.uniform(-0.3, 0.3)]) * r.uniform(0.1, 0.24), r.uniform(0.03, 0.07), 0.008, r, (0.24, 0.17, 0.12), "bark", up=(r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 1))
    b.hit(s.q.buffer(-0.08), 0, s.z1 * 0.8, "bark heap")


def k_hidepile(b, s):
    """Dry hides folded in a pile."""
    f = P.frame((s.x, s.y, 0), s.turn)
    z = 0.02
    while z < s.z1 - 0.05:
        t = b.rng.uniform(0.045, 0.08)
        c = b.rng.choice(((0.42, 0.3, 0.2), (0.28, 0.18, 0.11), (0.5, 0.41, 0.3), (0.2, 0.13, 0.09)))
        o = b.rng.uniform(-0.05, 0.05)
        P.soft(b.m["fittings"], lambda x, y, zz=0: f(y + o, x + o, zz), s.d * b.rng.uniform(0.85, 1), s.w * b.rng.uniform(0.85, 1), z, t, "leather", c, b.rng)
        z += t * 0.92
    b.hit(s.q, 0, s.z1, "hides")


def tannery_before(b):
    """The stretching frames: the plan's two poles and the hide between them."""
    S = b.p.shapes
    for i, s in enumerate(S):
        if s["col"] == "cloth" and s["z0"] == 0.35:
            y = np.mean([q[1] for q in s["pts"]])
            P.hide_frame(b.m["fittings"], (1.3, y - 0.02), (3.7, y + 0.03), 1.95, b.rng)
            b.hit(box(1.22, y - 0.07, 3.78, y + 0.08), 0, 1.95, "hide frame")
            b.done.add(i)
    for i, s in enumerate(S):
        c = np.mean(s["pts"], 0)
        if s["col"] == "wood" and len(s["pts"]) == 8 and c[0] < 4 and c[1] < 8:
            b.done.add(i)


def tannery_more(b):
    b.lift(2.8, 3.0)
    b.wall([(0.32, 9.6), (0.3, 14.9)], 0.6, 2.6, 3.0)
    b.wall([(0.0, 14.6), (5.6, 14.68)], 0.6, 2.6, 3.0)
    b.door((5.4, 11.15), leaf=(0, 95))
    b.roof(3.0, parapet=0.8, spouts=[((2.8, 9.6), (2.8, 9.15))])
    b.window(0.31, 12.8, 90, 0.34, 1.8, 0.44)
    b.window(2.6, 9.9, 0, 0.34, 1.8, 0.44)
    for x, y, n, t, k in ((4.6, 13.2, "salt_sack", 0, 1.1), (4.7, 12.6, "salt_sack", 40, 1.1), (4.5, 10.5, "sack_big", 0, 1), (2.2, 10.35, "carry_basket", 0, 1.1), (8.1, 5.7, "bucket", 0, 1), (6.0, 7.2, "bowl_wide", 0, 1.2), (12.9, 1.75, "carry_basket", 0, 1.1), (15.9, 7.4, "bucket", 0, 1), (10.3, 13.2, "staff", 0, 1),
                          (15.9, 13.8, "jar_a", 0, 1), (16.0, 1.2, "jar_a", 0, 1), (15.5, 1.1, "jar_c", 0, 1), (8.6, 1.0, "carry_basket", 0, 1.2)):
        if n == "staff":
            P.bar(b.m["wood"], [(x, y - 0.6, 0.35), (x + 0.1, y + 1.1, 1.5)], 0.018, b.rng, P.WOOD, "wood", 7)
            for k in range(4):
                b.hit(LineString([(x + 0.025 * k, y - 0.6 + 0.425 * k), (x + 0.025 * k + 0.025, y - 0.175 + 0.425 * k)]).buffer(0.05), 0.35 + 0.2875 * k - 0.03, 0.67 + 0.2875 * k, "staff")
            continue
        b.prop(n, x, y, 0, t, k)


CATALOG["tannery"] = dict(
    before=tannery_before, more=tannery_more,
    what=[*[(x, y, "tanpit@stone") for x, y in ((9.0, 11.9), (11.5, 12.1), (14.0, 11.8), (9.1, 9.3), (11.6, 9.4), (14.1, 9.2))], *[(x, y, "skip@earth") for x, y in ((9.0, 11.9), (9.1, 9.3))],
          (14.9, 5.9, "washpit@stone"), (14.9, 3.3, "washpit@stone"), (14.9, 5.9, "skip@trough"), (14.9, 3.3, "skip@trough"), (7.0, 6.5, "scrape"), (10.5, 2.0, "barkheap"), (12.3, 1.7, "mortar"), (1.2, 12.0, "shelf", dict(load="tools", levels=3)), (3.6, 14.0, "hidepile")],
    views=[((-4.0, -6.0, 8.0), (8.5, 7, 0.2), 24), ((7.4, 1.0, 1.7), (12, 9.4, 0.4), 20), ((5.4, 5.2, 1.65), (2.2, 4.6, 0.9), 20), ((16.0, 13.6, 2.2), (10, 9, 0.2), 20), ((4.9, 10.6, 1.65), (2.0, 13.4, 0.6), 17, 80)])


def k_mortar(b, s):
    """A stone mortar where bark is pounded."""
    P.drum(b.m["fittings"], (s.x, s.y), s.r * 0.85, 0, s.z1, b.rng, hollow=0.2, lip=0.09, seg=28, lump=0.02)
    P.bar(b.m["wood"], [(s.x - 0.05, s.y, 0.34), (s.x + 0.2, s.y + 0.1, 1.25)], [0.05, 0.032], b.rng, P.WOOD, "wood", 9)
    b.hit(s.q, 0, s.z1, "mortar")
    b.hit(Point(s.x + 0.12, s.y + 0.06).buffer(0.13, 3), s.z1, 1.26, "pestle")
