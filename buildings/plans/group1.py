"""Group 1 of the "Build these first" list: harbor, wells, synagogue site, ovens.

Meters, x east, y north, z up from the ground (harbor: from the quay's paving).
Every shape is our own design; the sources are in ../SOURCES.md.
"""
import math, random

COL = dict(ground="#efe8da", water="#a9cbd9", pave="#cfc8ba", stone="#b9b5ae", block="#8f8c88", wall="#a5a29c",
           low="#d6cdbd", bench="#c9b48f", fire="#eebc94", wood="#b2906c", reed="#e6dd9e", cloth="#d9c3a5",
           earth="#d9c7a6", ash="#d5d3d0", trough="#9fa3a8", hole="#4d5358", future="#ffffff", goods="#d79a7c")


def rot(pts, deg, about):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(about[0] + (x - about[0]) * c - (y - about[1]) * s, about[1] + (x - about[0]) * s + (y - about[1]) * c)
            for x, y in pts]


class Plan:
    def __init__(self, key, title, sub, box):
        self.key, self.title, self.sub, self.box = key, title, sub, box
        self.shapes, self.labels, self.walk = [], [], None
        self.fixtures = []                          # things parts.py knows how to build: (kind, settings)
        self.gaps = []                              # openings in walls: (outline, wall height, width)
        self.cut, self.grade, self.zoom = None, (lambda x, y: 0), 1      # used by the block models only

    def poly(self, pts, z0, z1, col, solid=True, dash=False):
        self.shapes.append(dict(pts=[tuple(map(float, p)) for p in pts], z0=z0, z1=z1, col=col, solid=solid, dash=dash))

    def rect(self, cx, cy, w, d, z0, z1, col, turn=0, solid=True, dash=False):
        p = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
        self.poly(rot(p, turn, (cx, cy)), z0, z1, col, solid, dash)

    def ring(self, cx, cy, r, z0, z1, col, solid=True, n=20, wob=0.0, seed=1, dash=False):
        rnd = random.Random(seed)
        self.poly([(cx + r * (1 + rnd.uniform(-wob, wob)) * math.cos(2 * math.pi * i / n),
                    cy + r * (1 + rnd.uniform(-wob, wob)) * math.sin(2 * math.pi * i / n)) for i in range(n)],
                  z0, z1, col, solid, dash)

    def strip(self, line, widths, z0, z1, col, solid=True):
        if len(set(widths)) == 1:                     # a wall of one thickness: clean mitred corners
            from shapely.geometry import LineString
            q = LineString(line).buffer(widths[0] / 2, cap_style="flat", join_style="mitre")
            return self.poly(list(q.exterior.coords)[:-1], z0, z1, col, solid)
        left, right = [], []
        for i, (x, y) in enumerate(line):
            a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            n = math.hypot(dx, dy)
            w = widths[i] / 2
            left.append((x - dy / n * w, y + dx / n * w))
            right.append((x + dy / n * w, y - dx / n * w))
        self.poly(left + right[::-1], z0, z1, col, solid)

    def label(self, text, x, y, size=8, turn=0):
        self.labels.append((text, x, y, size, turn))


def stall(p, cx, cy, turn, kind):
    a = (cx, cy)
    if kind == "reed":          # four poles, reed roof, goods on mats
        p.poly(rot([(cx - 1.5, cy - 1), (cx + 1.5, cy - 1.05), (cx + 1.45, cy + 1), (cx - 1.5, cy + 0.95)], turn, a), 2.1, 2.16, "reed", False)
        for sx in (-1.4, 1.4):
            for sy in (-0.9, 0.9):
                q = rot([(cx + sx, cy + sy)], turn, a)[0]
                p.ring(*q, 0.05, 0, 2.1, "wood", n=8)
        q = rot([(cx, cy - 0.35)], turn, a)[0]
        p.rect(*q, 2.2, 0.8, 0, 0.35, "goods", turn)
    if kind == "cloth":         # two tall poles in front, two short behind, a plank counter
        p.poly(rot([(cx - 1.4, cy - 1.1), (cx + 1.5, cy - 1), (cx + 1.35, cy + 0.95), (cx - 1.35, cy + 1)], turn, a), 2.0, 2.05, "cloth", False)
        for sx in (-1.3, 1.3):
            for sy in (-0.95, 0.85):
                q = rot([(cx + sx, cy + sy)], turn, a)[0]
                p.ring(*q, 0.045, 0, 2.0, "wood", n=8)
        q = rot([(cx, cy - 0.55)], turn, a)[0]
        p.rect(*q, 2.3, 0.6, 0, 0.8, "wood", turn)
    if kind == "open":          # no roof: a stone slab on two blocks, baskets beside it
        p.rect(cx, cy, 2.0, 0.7, 0, 0.7, "block", turn)
        for k, sx in enumerate((-1.35, 1.35)):
            q = rot([(cx + sx, cy - 0.1)], turn, a)[0]
            p.ring(*q, 0.27, 0, 0.35, "goods", n=12)


def harbor():
    p = Plan("harbor", "1. Harbor and quay", "quay 44 m long and 5 to 6 m deep, three jetties of 17 to 26 m", (0, -28, 48, 10))
    top = [(2, 6.3), (12, 6.45), (24, 6.3), (36, 6.5), (46, 6.35)]
    front = [(46, 0.55), (37.5, 0.65), (33.3, 0.65), (24, 0.45), (13, 0.6), (2, 0.4)]
    p.poly([(0, -28), (48, -28), (48, 0.6), (37, 0.75), (24, 0.55), (13, 0.7), (0, 0.45)], -1.6, -0.95, "water", False)
    p.poly(top + front, -1.4, 0, "pave", False)
    p.poly([(29.2, 0.55), (33.2, 0.8), (33.0, -4.2), (29.6, -4.3)], -1.6, -0.55, "earth", False)     # boat ramp
    p.label("boat ramp", 31.2, -1.9, 7)
    # jetties: straight, long and curved, wedge
    p.strip([(7, 0.6), (7.1, -5), (7.1, -11), (7.25, -18.6)], [2.75, 2.65, 2.65, 2.5], -1.5, -0.1, "stone", False)
    p.strip([(19.5, 0.8), (19.45, -6), (19.65, -13), (20.3, -19.5), (21.2, -25)], [2.95, 2.8, 2.75, 2.7, 2.9], -1.5, -0.1, "stone", False)
    p.poly([(37.6, 1), (43.1, 0.9), (41.95, -9), (41.15, -16.2), (39.3, -16.3), (38.5, -8)], -1.5, -0.1, "stone", False)
    p.label("straight jetty\n19 m", 11.1, -11, 7.5)
    p.label("long jetty,\na gentle bend\n26 m", 15.4, -16, 7.5)
    p.label("wedge jetty\n17 m", 45, -9, 7.5)
    # steps down to the water, mooring stones
    for x, y in ((12.2, 0.55), (26.2, 0.4)):
        for i in range(4):
            p.rect(x, y - 0.3 * i, 2.2, 0.3, -1.5, -0.24 * (i + 1), "low", 0, False)
        p.label("steps", x, -1.4, 7)
    for x, y in ((4, .75), (10, .95), (15.7, .95), (23.2, .75), (28.4, .95), (35, 1.25), (45.2, 1), (7.3, -17.6), (20.9, -23.8), (40.2, -15.5), (19.3, -10)):
        p.ring(x, y, 0.2, -0.1, 0.5, "block", n=8)
    # fish pool cut into the quay's back edge
    p.rect(39.8, 5.0, 3.2, 2.1, -0.7, 0.35, "stone", 2)
    p.rect(39.8, 5.0, 2.4, 1.3, -0.6, 0.36, "water", 2, False)
    p.label("fish pool", 39.8, 7.1, 7)
    for x, y, t, k in ((4.6, 4.7, 3, "reed"), (9, 5.0, 1, "open"), (13.6, 5.1, -2, "cloth"), (18.3, 4.9, -4, "reed"),
                       (23, 4.7, 0, "open"), (27.6, 4.8, 3, "cloth"), (32.6, 5.0, 4, "reed")):
        stall(p, x, y, t, k)
    p.label("market stalls, three kinds", 18, 7.4, 8)
    p.label("LAKE", 31.5, -20, 11)
    p.label("mooring stones", 3.4, -1.1, 6.5)
    p.walk = ((1.99 + 1, 5.9), {"straight jetty": (7.4, -16.5), "curved jetty": (20.7, -22.6), "wedge jetty": (40, -14), "boat ramp": (31.2, 0.9),
              "steps west": (12.2, 0.8), "steps east": (26.2, 0.8), "pool": (37.6, 4), "far end": (45, 3)},
              [top + front, p.shapes[3]["pts"], p.shapes[4]["pts"], p.shapes[5]["pts"]])
    return p


def pair_jetty():
    p = Plan("pair", "1b. Zebedee's small jetty", "two lines of stones with a boat's berth between, 14 m", (0, -17, 14, 4))
    p.poly([(0, -17), (14, -17), (14, 0.2), (8, 0.5), (0, 0)], -1.6, -0.95, "water", False)
    p.poly([(0, 4), (14, 4), (14, 0.2), (8, 0.5), (0, 0)], -1.4, -0.35, "earth", False)
    p.strip([(3.4, 1.4), (3.35, -4), (3.45, -9), (3.75, -13)], [1.8, 1.65, 1.65, 1.75], -1.5, -0.2, "stone", False)
    p.strip([(9.4, 1.4), (9.5, -4), (9.4, -8), (9.15, -10.6)], [1.75, 1.6, 1.6, 1.65], -1.5, -0.2, "stone", False)
    for x, y in ((3.3, -7), (3.7, -12.3), (9.5, -6.5)):
        p.ring(x, y, 0.18, -0.2, 0.35, "block", n=8)
    p.poly([(4.9, -2.2), (5.7, -0.6), (7.2, -0.6), (7.9, -2.2), (7.9, -6), (6.6, -8.4), (6.2, -8.4), (4.95, -6)], -1.0, -0.99, "future", False, True)
    p.label("a boat of\n8 x 2.3 m\nfits here", 6.5, -4, 7)
    p.walk = ((7, 3), {"long arm": (3.6, -11.2), "short arm": (9.2, -9.4)}, [[(0, 4), (14, 4), (14, 0.2), (8, 0.5), (0, 0)], p.shapes[2]["pts"], p.shapes[3]["pts"]])
    return p


def base(p, pts):
    p.poly(pts, -0.05, 0, "ground", False)
    return pts


def well_town():
    p = Plan("well1", "2a. Town well", "round curb, 1.5 m across. Capernaum", (0, 0, 10, 10))
    g = base(p, [(0.3, 0.5), (5, 0.1), (9.8, 0.6), (9.6, 5), (9.9, 9.6), (5, 9.9), (0.2, 9.5), (0.5, 5)])
    p.ring(5.1, 5.3, 1.9, 0, 0.05, "pave", False, 18, 0.07, 3)
    p.ring(5.1, 5.3, 0.76, 0, 0.62, "stone", True, 20, 0.02, 4)
    p.ring(5.1, 5.3, 0.42, 0.3, 0.63, "hole", False, 20, 0.02, 5)
    p.rect(6.9, 6.7, 1.7, 0.55, 0, 0.42, "trough", -38)
    p.rect(1.5, 7.2, 0.5, 2.3, 0, 0.42, "bench", 6)
    p.rect(3.3, 8.8, 1.9, 0.5, 0, 0.42, "bench", -4)
    p.rect(3.3, 3.8, 0.9, 0.45, 0, 0.5, "block", 25)
    p.label("trough", 7.9, 7.6); p.label("benches", 2.9, 7.9); p.label("jar stand", 3.0, 3.1)
    p.walk = ((9, 1.5), {"well": (5.1, 4.1), "well, far side": (5.0, 6.5), "trough": (7.4, 5.9), "bench": (2.2, 7.2), "way out": (1, 1.4)}, [g])
    return p


def well_inn():
    p = Plan("well2", "2b. Road well", "square curb with a rope roller. The inn", (0, 0, 10, 10))
    g = base(p, [(0.4, 0.3), (5, 0.6), (9.6, 0.2), (9.9, 5), (9.5, 9.8), (5, 9.6), (0.3, 9.9), (0.1, 5)])
    p.rect(4.8, 5.2, 3.6, 3.3, 0, 0.05, "pave", 9, False)
    p.rect(4.8, 5.2, 1.75, 1.65, 0, 0.7, "stone", 9)
    p.rect(4.8, 5.2, 0.95, 0.9, 0.3, 0.71, "hole", 9, False)
    for sx in (-1.05, 1.05):
        q = rot([(4.8 + sx, 5.2)], 9, (4.8, 5.2))[0]
        p.ring(*q, 0.08, 0, 1.75, "wood", n=8)
    p.rect(4.8, 5.2, 2.3, 0.16, 1.62, 1.78, "wood", 9, False)
    p.rect(8.3, 6.6, 0.6, 2.8, 0, 0.5, "trough", -5)
    p.rect(3.2, 8.7, 2.6, 0.6, 0, 0.5, "trough", 4)
    p.rect(1.3, 3, 0.55, 1.6, 0, 0.45, "bench", -8)
    p.label("rope roller", 4.8, 3.2); p.label("trough for\nanimals", 7.1, 8.3); p.label("trough", 3.2, 7.95)
    p.walk = ((9, 1.2), {"well": (4.9, 3.9), "east trough": (7.4, 6.5), "north trough": (3.3, 7.8), "bench": (2, 3)}, [g])
    return p


def well_village():
    p = Plan("well3", "2c. Village well", "one great ring stone, 1.9 m across. Magdala, Bethsaida, Hammath", (0, 0, 10, 10))
    g = base(p, [(0.2, 0.2), (5, 0.5), (9.9, 0.3), (9.5, 5), (9.8, 9.9), (5, 9.5), (0.4, 9.7), (0.3, 5)])
    p.ring(5.4, 4.8, 2.3, 0, 0.18, "pave", False, 16, 0.08, 9)
    p.ring(5.4, 4.8, 0.96, 0.1, 0.55, "block", True, 14, 0.04, 6)
    p.ring(5.4, 4.8, 0.4, 0.3, 0.56, "hole", False, 16, 0, 7)
    p.ring(3.0, 6.9, 0.62, 0, 0.22, "stone", True, 14, 0.05, 8)
    p.rect(8.2, 4, 0.55, 1.5, 0, 0.42, "trough", 10)
    p.rect(5.6, 8.7, 2.4, 0.5, 0, 0.42, "bench", 3)
    p.label("stone lid,\nlying beside it", 2.3, 8.2); p.label("trough", 8.4, 5.3); p.label("bench", 5.6, 9.3)
    p.label("worn rope grooves", 5.4, 2.0)
    p.walk = ((1.5, 1.2), {"well": (5.3, 3.4), "well, north": (5.4, 6.2), "trough": (7.4, 4), "bench": (5.6, 8)}, [g])
    return p


def oven_town():
    p = Plan("oven1", "4a. Shared oven", "one large oven behind a wind wall. Capernaum", (0, 0, 5.4, 5))
    g = base(p, [(0.1, 0.1), (5.3, 0.2), (5.2, 4.9), (0.2, 4.8)])
    p.strip([(0.9, 1.7), (0.8, 4.2), (2.7, 4.45), (4.5, 4.2)], [0.43] * 4, 0, 1.15, "wall")
    p.ring(2.1, 3.2, 0.66, 0, 1.0, "fire", True, 22, 0.02, 2)
    p.ring(2.1, 3.2, 0.24, 0.8, 1.01, "hole", False)
    p.rect(3.9, 3.5, 1.2, 0.8, 0, 0.75, "wood", -6)
    p.rect(1.55, 1.75, 0.75, 0.55, 0, 0.7, "block", 10)
    p.ring(3.4, 2.0, 0.4, 0, 0.08, "ash", False, 14, 0.15, 3)
    p.label("oven", 2.1, 2.76, 8); p.label("wood", 3.9, 3.5, 7.5); p.label("kneading\nslab", 1.6, 1.05, 7); p.label("ash", 3.4, 2.0, 7)
    p.walk = ((4.6, 0.7), {"oven": (2.4, 2.1), "slab": (2.35, 1.3), "wood": (3.9, 2.7)}, [g])
    return p


def oven_double():
    p = Plan("oven2", "4b. Two ovens", "side by side under a reed roof. Magdala", (0, 0, 5.4, 5))
    g = base(p, [(0.2, 0.2), (5.2, 0.1), (5.3, 4.8), (0.1, 4.9)])
    p.strip([(0.5, 4.3), (2.7, 4.5), (4.9, 4.25)], [0.43] * 3, 0, 1.4, "wall")
    p.ring(1.6, 3.45, 0.56, 0, 0.95, "fire", True, 22, 0.02, 2); p.ring(1.6, 3.45, 0.2, 0.8, 0.96, "hole", False)
    p.ring(3.2, 3.6, 0.48, 0, 0.8, "fire", True, 22, 0.03, 5); p.ring(3.2, 3.6, 0.18, 0.6, 0.81, "hole", False)
    p.rect(4.5, 3.3, 0.75, 1.2, 0, 0.7, "wood", 4)
    p.rect(0.75, 1.6, 0.6, 1.2, 0, 0.6, "block", 3)
    for q in ((0.6, 0.75), (4.85, 0.8)):
        p.ring(*q, 0.07, 0, 2.2, "wood", n=8)
    p.poly([(0.2, 0.55), (5.15, 0.6), (5.1, 4.6), (0.3, 4.7)], 2.2, 2.28, "reed", False)
    p.label("large oven", 1.6, 2.72, 7); p.label("small oven", 3.2, 2.95, 7); p.label("wood", 4.5, 3.3, 7); p.label("slab", 0.75, 1.6, 7)
    p.walk = ((2.8, 0.5), {"large oven": (1.7, 2.5), "small oven": (3.2, 2.7), "wood": (4.4, 2.2)}, [g])
    return p


def oven_hut():
    p = Plan("oven3", "4c. Oven hut", "a sunk oven in a small stone hut. Bethsaida, Chorazin", (0, 0, 5.4, 5))
    g = base(p, [(0.1, 0.2), (5.3, 0.1), (5.2, 4.8), (0.2, 4.9)])
    p.strip([(1.72, 1.05), (0.62, 0.95), (0.5, 4.2), (2.8, 4.5), (4.75, 4.15), (4.6, 1.0), (2.72, 1.08)], [0.42] * 7, 0, 2.2, "wall")
    p.poly([(0.35, 0.72), (4.85, 0.78), (5.0, 4.35), (2.8, 4.75), (0.25, 4.42)], 2.2, 2.45, "earth", False)
    p.ring(2.9, 3.35, 0.85, 0, 0.12, "pave", False, 18, 0.05, 5)
    p.ring(2.9, 3.35, 0.5, 0, 0.4, "fire", True, 22, 0.02, 2); p.ring(2.9, 3.35, 0.16, 0.2, 0.41, "hole", False)
    p.rect(1.05, 3.1, 0.5, 1.7, 0, 0.4, "bench", 0)
    p.rect(4.1, 1.75, 0.55, 0.9, 0, 0.7, "wood", 0)
    p.label("sunk oven", 2.9, 2.68, 7); p.label("bench", 1.05, 3.1, 7, 90); p.label("dung,\nwood", 4.1, 1.75, 6.5); p.label("1 m doorway", 2.2, 0.55, 7)
    p.walk = ((2.2, 0.4), {"oven": (2.5, 2.4), "bench": (1.7, 3), "fuel": (3.5, 1.9)}, [g])
    return p


def heart(x, y, sx, sy, w=.72):
    """A heart-shaped corner column: a square pier with a half round on the two faces that look along its
    two rows (toward sx, sy), so the point of the heart looks out to the corner of the hall."""
    h = w / 2; P = [(-h, -h), (h, -h)]
    P += [(h + h * math.cos(a), h * math.sin(a)) for a in [math.radians(-90 + 180 * i / 10) for i in range(11)]]
    P += [(h, h)] + [(h * math.cos(a), h + h * math.sin(a)) for a in [math.radians(180 * i / 10) for i in range(11)]] + [(-h, h)]
    P = [(px * sx, py * sy) for i, (px, py) in enumerate(P) if i == 0 or math.dist((px, py), P[i - 1]) > 1e-6]
    return [(x + px, y + py) for px, py in (P if sx * sy > 0 else P[::-1])]


def synagogue():
    p = Plan("synagogue", "3. Synagogue building site, Act 1", "hall 15.2 x 18.3 m outside, walls 1 to 2 m high, with a working yard round it", (0, 0, 24, 26))
    g = base(p, [(0.4, 0.8), (12, 0.3), (23.6, 0.9), (23.3, 13), (23.7, 25.4), (12, 25.8), (0.3, 25.2), (0.6, 13)])
    A, B, C, D = (5.0, 2.2), (20.0, 2.6), (20.3, 20.6), (5.3, 20.9)                    # wall center lines: not quite square
    t = 0.9
    def along(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    def wall(a, b, u0, u1, h): p.strip([along(a, b, u0), along(a, b, u1)], [t, t], 0, h, "wall")
    p.strip([(4.55, 2.18), along(A, B, .5)], [t, t], 0, 1.4, "wall"); wall(A, B, .5, 1.03, 1.05)
    wall(B, C, 0, .40, 1.3); wall(B, C, .48, 1.025, 1.7)              # east wall, 1.45 m door gap to the main street
    wall(C, D, 0, .45, 2.0); wall(C, D, .45, 1.03, 1.5)
    wall(D, A, 0, .42, 1.9); wall(D, A, .56, 1, 1.2)                  # west wall: 2.5 m gap left open to haul stone in
    # porch footing outside the east door
    p.poly([(20.5, 8.1), (22.3, 8.0), (22.4, 8.5), (20.5, 8.6)], 0, 0.5, "low"); p.poly([(20.6, 12.4), (22.4, 12.3), (22.5, 12.8), (20.6, 12.9)], 0, 0.5, "low")
    p.label("porch, begun", 22.9, 10.6, 7, 90)
    # benches: north side three rows laid, west side one row, the rest not started
    for i in range(3):
        p.poly([(6.0 + .45 * i, 20.4 - .45 * i), (19.6 - .45 * i, 20.15 - .45 * i), (19.6 - .45 * i, 19.7 - .45 * i), (6.0 + .45 * i, 19.95 - .45 * i)], 0, 1.2 - .4 * i, "bench")
    p.poly([(5.7, 13.6), (6.15, 13.6), (6.2, 19.9), (5.75, 19.9)], 0, 0.4, "bench")
    p.label("bench rows, half laid", 12.8, 18.2, 8)
    for x in (9.1, 12.6, 16.1):                                       # column places: 3 x 4 less the middle ones = 10
        for y in (5.9, 9.6, 13.3, 16.9):
            if x == 12.6 and y in (9.6, 13.3): continue
            laid = y > 13 and x < 16.5
            if y in (5.9, 16.9) and x != 12.6:                        # the four corners are heart-shaped, as at Gamla
                p.poly(heart(x + .02 * y, y, 1 if x < 12 else -1, 1 if y < 10 else -1), 0, .3 if laid else .02, "stone" if laid else "future", laid, not laid); continue
            p.rect(x + .02 * y, y, .75, .75, 0, .3 if laid else .02, "stone" if laid else "future", 1, laid, not laid)
    p.rect(14.0, 13.9, 0.62, 2.2, 0.12, 0.74, "block", 70)            # a column drum shaft lying on rollers
    p.label("10 column places,\nthe four corners heart-shaped", 12.7, 11.4, 8)
    # ramp for hauling, over the south wall
    for i in range(8):                                                # rises 1.4 m in 9 m, about 9 degrees
        p.poly([(6 + 1.12 * i, .55), (7.12 + 1.12 * i, .55), (7.12 + 1.12 * i, 1.78 + .02 * i), (6 + 1.12 * i, 1.76 + .02 * i)], 0, .17 * (i + 1), "earth", False)
    p.label("earth ramp, rising along the wall", 10.6, 1.15, 7.5)
    # yard: block piles, sledge, mortar pit, shelter, timber
    for k, (x, y, w, d, h, r) in enumerate(((1.9, 17.6, 2.2, 1.5, .9, 8), (2.2, 14.6, 1.6, 1.3, .6, -12), (8.5, 23.6, 3.0, 1.6, 1.0, 4), (13.2, 23.9, 1.8, 1.4, .55, -7), (17.0, 4.7, 1.9, 1.2, .55, 14))):
        p.rect(x, y, w, d, 0, h, "block", r)
    p.label("basalt blocks", 8.5, 22.4, 7.5); p.label("blocks", 2.1, 18.8, 7.5)
    p.rect(2.6, 11.4, 1.1, 2.2, 0.05, .25, "wood", 5); p.label("sledge", 2.6, 9.9, 7.5)
    p.ring(2.6, 5.9, .95, 0, .15, "earth", True, 16, .08, 4); p.label("mud pit", 2.6, 4.5, 7.5)
    p.rect(18.6, 23.7, 3.4, .7, 0, .35, "wood", -3); p.label("timber", 18.6, 24.5, 7.5)
    # foreman's shelter
    for q in ((1.0, 21.3), (4.0, 21.2), (1.0, 24.0), (4.1, 23.9)):
        p.ring(*q, .06, 0, 2.2, "wood", n=8)
    p.poly([(.8, 21.1), (4.3, 21), (4.3, 24.1), (.8, 24.2)], 2.2, 2.27, "reed", False); p.rect(2.4, 23.4, 1.6, .6, 0, .7, "wood", 2)
    p.label("foreman's\nshelter", 2.5, 22.2, 7.5)
    p.label("MAIN STREET THIS SIDE", 23.85, 18.5, 7, 90)
    p.walk = ((22.8, 1.8), {"through the east door": (18.6, 10.8), "middle of the hall": (12.7, 8), "west gap": (3.9, 12.3), "sledge": (3.6, 10.2), "shelter": (2.5, 21.6),
              "mud pit": (4.0, 6), "north yard": (11, 22.2), "benches": (12, 17.9), "timber": (18, 22.6)}, [g])
    return p


ALL = [harbor, pair_jetty, synagogue, well_town, well_inn, well_village, oven_town, oven_double, oven_hut]
