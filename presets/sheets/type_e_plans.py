"""Floor plans and hill sections of the terraced houses (types E and T), before
they are built. Metres, north (uphill) at the top.
    python presets/sheets/type_e_plans.py renders/type_e
"""
import sys
from math import hypot
from PIL import Image, ImageDraw, ImageFont

S = 46                                               # pixels per metre
STEP = 3.0                                           # from a floor to the roof you walk on, and to the next level
C = dict(paper="#fcfbf9", floor="#f3eee1", roof="#e6d9b8", wall="#bcbab5", court="#dad1c1", low="#cbb98f", door="#e27b5f", window="#5aa0e8",
         oven="#f2c49c", water="#b9dcee", jar="#e5b89c", mill="#b2b2b8", wood="#b29578", mat="#efe7b7", steps="#a9a7a2", ink="#3c3a37", earth="#9a7b58", stone="#8d8b88")


def font(m):
    return ImageFont.truetype("arial.ttf", int(m * S))


class Page:
    def __init__(self, w, h):
        self.im = Image.new("RGB", (int(w * S), int(h * S)), C["paper"])
        self.g, self.h = ImageDraw.Draw(self.im), h
        self.o = (0, 0)

    def p(self, q):
        return ((q[0] + self.o[0]) * S, (self.h - q[1] - self.o[1]) * S)

    def poly(self, pts, c, line=None):
        self.g.polygon([self.p(q) for q in pts], fill=C.get(c, c), outline=line)

    def bar(self, a, b, t, c):
        L = hypot(b[0] - a[0], b[1] - a[1])
        n = (-(b[1] - a[1]) / L * t / 2, (b[0] - a[0]) / L * t / 2)
        self.poly([(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])], c)

    def dot(self, q, r, c):
        x, y = self.p(q)
        self.g.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], fill=C.get(c, c))

    def text(self, q, s, m=0.36, anchor="mm", c="ink"):
        self.g.multiline_text(self.p(q), s, fill=C.get(c, c), font=font(m), anchor=anchor, align="center" if anchor[0] == "m" else "left", spacing=4)

    def wall(self, pts, t=0.5, c="wall"):
        for a, b in zip(pts, pts[1:]):
            self.bar(a, b, t, c)
        for q in pts:
            self.dot(q, t / 2, c)

    def gap(self, a, b, at, w, c="door", t=0.52):
        """An opening in the wall a-b, `at` metres from a."""
        L = hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        self.bar((a[0] + u[0] * (at - w / 2), a[1] + u[1] * (at - w / 2)), (a[0] + u[0] * (at + w / 2), a[1] + u[1] * (at + w / 2)), t, c)

    def steps(self, a, b, w, n):
        for i in range(n):
            q = lambda k: (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            self.bar(q(i), q(i + 1), w, "steps" if i % 2 else "#c4c2bd")

    def arrow(self, a, b):
        self.g.line([self.p(a), self.p(b)], fill=C["ink"], width=3)
        L = hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        self.poly([b, (b[0] - u[0] * .3 - u[1] * .14, b[1] - u[1] * .3 + u[0] * .14), (b[0] - u[0] * .3 + u[1] * .14, b[1] - u[1] * .3 - u[0] * .14)], "ink")


def things(g, items):
    for kind, *q in items:
        if kind == "oven":
            g.dot(q[0], .36, "oven")
        elif kind == "jars":
            for i in range(q[1]):
                g.dot((q[0][0] + i * .36, q[0][1]), .16, "jar")
        elif kind in ("water", "mill"):
            g.dot(q[0], .2, kind)
        elif kind == "mat":
            g.bar(q[0], q[1], .75, "mat")
        elif kind == "ladder":
            g.bar(q[0], q[1], .42, "wood")
        elif kind == "wood":
            g.bar(q[0], q[1], q[2], "wood")


def draw(g, d):
    """One level: floors, roofs one can walk on, walls, openings, things, words."""
    for c, pts in d["areas"]:
        g.poly(pts, c)
    things(g, d.get("things", []))
    for a, b, w, n in d.get("steps", []):
        g.steps(a, b, w, n)
        g.arrow((a[0] + (b[0] - a[0]) * .15, a[1] + (b[1] - a[1]) * .15), (a[0] + (b[0] - a[0]) * .85, a[1] + (b[1] - a[1]) * .85))
    for pts in d.get("low", []):
        g.wall(pts, .35, "low")
    for pts in d.get("court", []):
        g.wall(pts, .45, "court")
    for pts in d.get("walls", []):
        g.wall(pts)
    for a, b, at, w, *k in d.get("open", []):
        g.gap(a, b, at, w, k[0] if k else "door")
    for q, s, *m in d.get("text", []):
        g.text(q, s, *m)


def section(g, o, ground, solids, notes, w):
    """A cut from the downhill side (left) to the uphill side (right)."""
    g.o = o
    g.poly([(ground[0][0], -1.3), *ground, (ground[-1][0], -1.3)], "earth")
    for c, pts in solids:
        g.poly(pts, c)
    for q, s, *m in notes:
        g.text(q, s, *(m or [.32]))


def box(x0, x1, z, h=STEP, front=True, back=True):
    """One storey in the cut: floor, walls, roof and parapets."""
    r = [("floor", [(x0, z), (x1, z), (x1, z + h - .35), (x0, z + h - .35)]), ("wall", [(x0, z + h - .35), (x1, z + h - .35), (x1, z + h), (x0, z + h)]),
         ("wall", [(x0, z - .3), (x0 + .5, z - .3), (x0 + .5, z + h), (x0, z + h)]), ("wall", [(x1 - .5, z - .3), (x1, z - .3), (x1, z + h), (x1 - .5, z + h)])]
    if front:
        r.append(("low", [(x0, z + h), (x0 + .35, z + h), (x0 + .35, z + h + .8), (x0, z + h + .8)]))
    if back:
        r.append(("low", [(x1 - .35, z + h), (x1, z + h), (x1, z + h + .8), (x1 - .35, z + h + .8)]))
    return r


def man(g, x, z):
    g.poly([(x - .16, z), (x + .16, z), (x + .2, z + 1.4), (x - .2, z + 1.4)], "ink")
    g.dot((x, z + 1.63), .17, "ink")


# ---------------------------------------------------------------- small houses, 8 x 7 m, one level each
A, B, D_, E_ = (.3, .4), (7.6, .6), (7.75, 6.55), (.35, 6.75)
E1 = {"title": "E1. Door on the lane, with a small yard", "sub": "for rows along a lane: 17 spots in Gamla and Arbel share E1 and E2",
      "areas": [("floor", [A, B, D_, E_])],
      "walls": [[A, (4.9, .52)], [(7.68, 3.4), D_, E_, A], [(4.9, .52), (5.0, 3.45)], [(.33, 3.75), (3.7, 3.6), (5.0, 3.45), (7.68, 3.4)], [(3.7, 3.6), (3.85, 6.65)]],
      "court": [[(4.9, .52), B, (7.68, 3.4)]],
      "open": [((4.9, .52), B, 1.05, .95), ((4.9, .52), (5.0, 3.45), 1.9, .9), ((.33, 3.75), (3.7, 3.6), 1.1, .85), ((5.0, 3.45), (7.68, 3.4), 1.0, .85), (A, (4.9, .52), 2.2, .4, "window")],
      "things": [("oven", (7.0, 1.35)), ("water", (5.45, 3.0)), ("mat", (1.0, 1.1), (2.9, 1.15)), ("jars", (.85, 6.25), 4), ("mat", (4.5, 6.1), (6.4, 6.1)), ("ladder", (7.25, 1.95), (7.2, 3.1))],
      "text": [((2.6, 2.4), "ROOM\n4.1 x 2.8 m"), ((2.2, 4.9), "STORE\ndug into the hill\n3.0 x 2.5 m", .3), ((5.75, 4.75), "ROOM\n3.4 x 2.5 m"), ((6.25, 1.95), "YARD", .3), ((5.9, -.15), "door", .3)]}
E2 = {"title": "E2. Door on the lane, with a stall", "sub": "a room for the donkey or for work opens on the lane",
      "areas": [("floor", [(.3, .65), (4.0, .3), (7.65, .55), (7.8, 6.5), (.4, 6.75)])],
      "walls": [[(.3, .65), (4.0, .3), (7.65, .55), (7.72, 3.9), ], [(.3, .65), (.4, 6.75), (4.85, 6.65)], [(3.35, .36), (3.45, 3.6)], [(.35, 3.75), (3.45, 3.6), (4.75, 3.85), (7.72, 3.9)], [(4.75, 3.85), (4.85, 6.65)]],
      "court": [[(4.85, 6.65), (7.8, 6.5), (7.72, 3.9)]],
      "open": [((.3, .65), (4.0, .3), 1.55, 1.3), ((4.0, .3), (7.65, .55), .95, .95), ((3.45, 3.6), (4.75, 3.85), .62, .8), ((4.75, 3.85), (7.72, 3.9), 1.6, .85), ((4.0, .3), (7.65, .55), 2.7, .4, "window")],
      "things": [("wood", (.72, 1.3), (.76, 2.9), .34), ("mat", (5.4, 1.2), (7.1, 1.3)), ("jars", (.85, 6.25), 5), ("oven", (7.2, 6.0)), ("water", (5.3, 4.35)), ("ladder", (5.35, 6.6), (5.3, 5.2))],
      "text": [((1.95, 2.2), "STALL or\nWORKSHOP\n2.6 x 2.8 m", .3), ((5.6, 2.6), "ROOM\n3.8 x 2.9 m"), ((2.6, 5.0), "STORE\ndug into the hill\n4.0 x 2.5 m", .3), ((6.35, 5.0), "open\nlight yard", .3), ((4.95, -.2), "door", .3), ((1.85, -.05), "wide door", .3)]}
E3 = {"title": "E3. Door on the stepped lane", "sub": "for corners: 12 spots. A second door leads onto the roof of the house below",
      "areas": [("roof", [(.2, -2.0), (7.8, -1.9), (7.8, .5), (.2, .3)]), ("floor", [(.2, .3), (7.8, .5), (7.6, 6.7), (.5, 6.5)])],
      "walls": [[(.2, .3), (7.8, .5), (7.7, 4.1)], [(.2, .3), (.5, 6.5), (4.55, 6.6)], [(4.45, .4), (4.5, 4.0)], [(.35, 3.9), (4.5, 4.0), (7.7, 4.1)], [(4.5, 4.0), (4.55, 6.6)]],
      "court": [[(4.55, 6.6), (7.6, 6.7), (7.7, 4.1)]], "low": [[(.2, -.1), (.2, -2.0), (7.8, -1.9), (7.8, .1)]],
      "open": [((.2, .3), (.5, 6.5), 2.4, .95), ((.2, .3), (7.8, .5), 3.0, .85), ((4.45, .4), (4.5, 4.0), 2.6, .85), ((.35, 3.9), (4.5, 4.0), 1.2, .85), ((4.5, 4.0), (7.7, 4.1), 1.2, .85), ((.2, .3), (7.8, .5), 5.9, .4, "window")],
      "things": [("mat", (.95, 1.0), (2.3, 1.0)), ("mat", (5.2, 1.15), (7.0, 1.2)), ("jars", (1.0, 6.05), 4), ("oven", (7.05, 6.15)), ("water", (5.0, 6.15)), ("ladder", (7.2, 4.4), (7.15, 5.6)), ("mill", (6.0, -.9))],
      "text": [((2.4, 2.5), "ROOM\n3.7 x 3.1 m"), ((6.1, 2.6), "ROOM\n2.8 x 3.1 m"), ((2.4, 5.0), "STORE\n3.6 x 2.1 m", .3), ((6.0, 5.2), "open\nlight yard", .3), ((3.4, -1.15), "roof of the house below,\nused as a yard", .3), ((-.35, 2.0), "door", .3)]}
E4 = {"title": "E4. Entered from the roof", "sub": "the lane above is level with the roof. For M3 and N6 in Gamla",
      "areas": [("floor", [(.3, .35), (7.7, .5), (7.6, 6.65), (.35, 6.6)])],
      "walls": [[(3.0, .4), (7.7, .5), (7.6, 6.65), (1.95, 6.6)], [(3.0, .4), (3.05, 3.5)], [(1.95, 6.6), (1.95, 3.45), (3.05, 3.5), (4.5, 3.6), (7.65, 3.7)], [(4.5, 3.6), (4.45, 6.62)]],
      "court": [[(3.0, .4), (.3, .35), (.35, 6.6), (1.95, 6.6)]],
      "open": [((.35, 6.6), (1.95, 6.6), .8, .9), ((3.0, .4), (3.05, 3.5), 1.7, .9), ((3.05, 3.5), (4.5, 3.6), .75, .8), ((4.5, 3.6), (7.65, 3.7), 1.6, .85), ((3.0, .4), (7.7, .5), 2.6, .4, "window")],
      "steps": [((1.14, 2.9), (1.14, 6.3), 1.0, 13)],
      "things": [("oven", (.95, .95)), ("water", (2.5, 3.0)), ("mat", (3.8, 1.05), (5.0, 1.05)), ("mat", (5.2, 6.1), (7.0, 6.1)), ("jars", (2.4, 6.15), 5)],
      "text": [((5.6, 2.3), "ROOM\n4.1 x 2.7 m"), ((3.2, 4.9), "STORE\n2.0 x 2.6 m", .3), ((6.0, 4.9), "ROOM\n2.7 x 2.5 m"), ((1.85, 1.7), "COURT\n2.3 x 2.6 m", .3), ((1.0, 7.1), "street door, 3 m up", .3), ((2.6, 7.65), "lane above", .3)]}

# ---------------------------------------------------------------- family houses on two levels, for Capernaum
fa, fb, fc, fd, fe = (.6, 1.2), (6.4, .7), (8.6, .6), (13.2, .8), (18.6, 1.6)
ba, bb, bc, bd, be = (.4, 5.3), (6.6, 5.0), (8.8, 5.0), (13.4, 5.2), (18.9, 5.8)
T1L = {"areas": [("floor", [fa, fb, fc, fd, fe, be, bd, bc, bb, ba])],
       "walls": [[fa, fb, bb, ba, fa], [fc, fd, fe, be, bd, bc, fc], [fd, bd]], "court": [[fb, fc]],
       "open": [(fb, fc, 1.1, 1.1), (fb, bb, 1.0, .9), (fc, bc, 1.0, .9), (fa, fb, 3.0, 1.6, "window"), (fd, fe, 2.7, 1.4)],
       "steps": [((7.62, 2.2), (7.75, 5.85), 1.6, 13)],
       "things": [("jars", (9.4, 4.6), 9), ("wood", (18.1, 2.2), (18.35, 5.0), .4), ("wood", (1.7, 1.8), (4.9, 1.55), .4), ("jars", (1.1, 4.8), 4)],
       "text": [((3.5, 3.4), "SHOP\n5.4 x 3.7 m"), ((11.1, 2.9), "GRAIN STORE\n4.1 x 3.8 m"), ((15.9, 3.5), "STABLE\n4.8 x 3.8 m"), ((3.6, .15), "counter", .3), ((7.5, .05), "street door", .3), ((15.8, .5), "wide door", .3), ((9.5, 7.2), "solid ground behind")]}
n0, n1, n2, n3 = (.8, 18.5), (6.3, 19.5), (12.3, 19.8), (18.3, 18.8)
s0, s1, s2, s3 = (.3, 14.3), (6.0, 15.4), (12.5, 15.6), (14.5, 15.1)
T1U = {"areas": [("floor", [ba, bb, bc, bd, be, (19.1, 12), n3, n2, n1, n0, s0]), ("roof", [fa, fb, fc, fd, fe, be, bd, bc, bb, ba]), ("#8a8378", [fb, fc, bc, bb])],
       "walls": [[s0, n0, n1, n2, n3, (19.1, 13.6), (19.0, 9.3), (14.3, 8.9), s3, s2, s1, s0], [n1, s1], [n2, s2], [s3, (18.9, 14.5)]],
       "court": [[ba, (.15, 9.8), s0], [be, (19.0, 9.3)]], "low": [[ba, fa, fb, (6.55, 6.0)], [(8.95, 6.0), fc, fd, fe, be]],
       "open": [(s0, s1, 3.0, .9), (s1, s2, 2.2, .9), (s2, s3, 1.1, .85), (s3, (14.3, 8.9), 3.2, .9), (n0, n1, 2.8, .4, "window"), (n1, n2, 3.0, .4, "window"), ((14.3, 8.9), (19.0, 9.3), 2.6, .4, "window")],
       "steps": [((7.68, 3.9), (7.75, 5.85), 1.6, 7)],
       "things": [("oven", (1.1, 9.4)), ("mill", (2.3, 8.7)), ("water", (6.9, 14.6)), ("mat", (1.5, 17.7), (3.4, 18.1)), ("mat", (7.4, 18.8), (9.4, 18.9)), ("jars", (15.1, 18.3), 6), ("ladder", (13.2, 14.6), (13.3, 13.2)), ("mat", (18.3, 10.2), (18.4, 12.0))],
       "text": [((3.4, 16.4), "ROOM\n5.1 x 3.7 m"), ((9.3, 17.4), "MAIN ROOM\n5.7 x 3.8 m"), ((15.5, 16.8), "FOOD STORE\n5.0 x 3.4 m"), ((16.4, 11.8), "GUEST ROOM\n4.1 x 5.0 m"), ((7.0, 10.8), "UPPER YARD"), ((3.4, 3.2), "roof of the shop,\npart of the yard", .32), ((13.6, 3.4), "roof of the store and stable,\nfor drying grain", .32), ((7.6, 2.3), "stairwell", .28, "mm", "#ffffff")]}

T2L = {"areas": [("floor", [(.7, 1.0), (9.5, .5), (18.7, 1.1), (19.0, 6.0), (18.8, 10.4), (11.0, 10.0), (3.3, 9.8), (3.2, 9.4), (.4, 9.3), (.4, 5.5)])],
       "walls": [[(3.2, 6.0), (3.3, 9.8), (8.5, 10.0), (13.6, 10.2), (18.8, 10.4), (19.0, 6.4), (13.8, 6.3)], [(3.2, 6.0), (8.6, 6.1)], [(8.6, 6.1), (8.5, 10.0)], [(13.8, 6.3), (13.6, 10.2)], [(8.6, 6.1), (13.8, 6.3)]],
       "court": [[(3.3, 9.8), (.4, 9.6), (.35, 5.5), (.7, 1.0), (9.5, .5), (18.7, 1.1), (19.0, 6.4)]],
       "open": [((9.5, .5), (18.7, 1.1), 2.9, 1.3), ((3.2, 6.0), (8.6, 6.1), 2.7, .9), ((8.6, 6.1), (13.8, 6.3), 2.6, .9), ((13.8, 6.3), (19.0, 6.4), 2.6, 3.2)],
       "steps": [((1.75, 5.2), (1.85, 8.85), 1.5, 13)],
       "things": [("wood", (18.3, 7.2), (18.2, 9.6), .4), ("jars", (3.9, 9.4), 9), ("jars", (9.1, 9.55), 6), ("oven", (1.4, 1.7)), ("wood", (4.4, 1.2), (6.7, 1.1), .35), ("water", (17.9, 1.7))],
       "text": [((5.9, 7.9), "OIL and GRAIN\n4.8 x 3.4 m"), ((11.1, 8.0), "TOOLS\n4.6 x 3.4 m"), ((16.0, 8.4), "STALL\nopen front\n4.7 x 3.5 m"), ((9.0, 3.4), "LOWER YARD\n(animals)"), ((12.4, .15), "street door", .3), ((5.6, 1.75), "plow, yoke", .28), ((10.2, 11.6), "solid ground behind")]}
m0, m1, m2, m3 = (.9, 20.4), (7.0, 20.0), (12.9, 20.7), (18.4, 19.7)
q0, q1, q2, q3 = (.5, 16.2), (6.9, 15.7), (13.1, 16.4), (18.7, 15.5)
T2U = {"areas": [("floor", [(.4, 9.3), (18.8, 10.2), (19.0, 13), m3, m2, m1, m0, q0]), ("roof", [(3.2, 6.0), (19.0, 6.4), (18.8, 10.4), (3.3, 9.8)])],
       "walls": [[q0, m0, m1, m2, m3, q3, q2, q1, q0], [m1, q1], [m2, q2]],
       "court": [[(.4, 9.6), (.2, 12.8), q0], [(18.8, 10.4), (19.1, 13.0), q3], ], "low": [[(3.3, 9.4), (3.2, 6.0), (19.0, 6.4), (18.8, 10.4)], [(.35, 5.4), (.4, 9.6)]],
       "open": [(q0, q1, 4.4, .9), (q1, q2, 2.4, .9), (q2, q3, 2.0, .9), (m0, m1, 3.0, .4, "window"), (m1, m2, 3.0, .4, "window"), (m2, m3, 2.9, .4, "window")],
       "steps": [((1.8, 6.9), (1.85, 8.85), 1.5, 7)],
       "things": [("oven", (17.9, 11.6)), ("mill", (16.6, 12.2)), ("water", (11.0, 15.2)), ("mat", (1.6, 19.6), (3.6, 19.5)), ("mat", (7.9, 19.4), (9.9, 19.6)), ("mat", (15.6, 19.5), (17.5, 19.1)), ("ladder", (5.4, 15.4), (5.3, 13.9))],
       "text": [((3.7, 18.0), "ROOM\n5.7 x 3.7 m"), ((10.0, 17.8), "MAIN ROOM\n5.5 x 3.7 m"), ((15.8, 17.7), "ROOM\n5.0 x 3.7 m"), ((9.6, 12.7), "UPPER YARD"), ((11.0, 8.2), "roof of the lower rooms:\nwork, drying figs, sleeping in summer", .32), ((10, 3.4), "(lower yard, 3 m below)", .32), ((4.4, 12.2), "stair from below", .28)]}

T3L = {"areas": [("floor", [(.5, 1.0), (7.0, .6), (14.0, 1.1), (14.3, 7.4), (7.2, 7.1), (7.1, 5.5), (.4, 5.3)])],
       "walls": [[(.5, 1.0), (7.0, .6), (7.1, 5.5), (.4, 5.3), (.5, 1.0)], [(4.1, .78), (4.2, 5.4)]],
       "court": [[(7.0, .6), (14.0, 1.1), (14.3, 7.4), (7.2, 7.1), (7.1, 5.5)]],
       "open": [((7.0, .6), (14.0, 1.1), 1.8, 1.1), ((.5, 1.0), (7.0, .6), 1.9, 1.5, "window"), ((4.1, .78), (4.2, 5.4), 1.5, .85), ((7.0, .6), (7.1, 5.5), 3.2, .9)],
       "steps": [((13.4, 6.5), (9.8, 6.4), 1.1, 13)],
       "things": [("jars", (4.65, 4.95), 5), ("jars", (.95, 4.85), 4), ("wood", (1.2, 1.5), (3.4, 1.35), .4), ("wood", (13.55, 2.0), (13.7, 4.2), .4), ("water", (7.7, 5.0))],
       "text": [((2.3, 3.2), "SHOP\n3.1 x 3.9 m"), ((5.65, 3.3), "OIL STORE\n2.4 x 4.1 m", .3), ((10.4, 3.7), "LOWER YARD"), ((2.3, .3), "counter", .3), ((9.0, .2), "street door", .3), ((12.6, 2.6), "donkey", .28), ((7.2, 8.6), "solid ground behind")]}
k0, k1, k2, k3 = (.8, 15.4), (5.4, 16.1), (10.2, 15.6), (14.0, 16.0)
j0, j1, j2, j3 = (.4, 11.6), (5.2, 12.1), (10.3, 11.7), (14.3, 12.0)
T3U = {"areas": [("floor", [(.4, 5.3), (7.1, 5.5), (7.2, 7.1), (14.3, 7.4), (14.3, 12), k3, k2, k1, k0, j0]), ("roof", [(.5, 1.0), (7.0, .6), (7.1, 5.5), (.4, 5.3)])],
       "walls": [[j0, k0, k1, k2, k3, j3, j2, j1, j0], [k1, j1], [k2, j2]],
       "court": [[(.4, 5.3), (.1, 8.5), j0], [(14.3, 7.4), (14.5, 9.8), j3]], "low": [[(.4, 5.3), (.5, 1.0), (7.0, .6), (7.1, 5.5), (7.2, 7.1), (8.9, 7.15)], [(9.9, 7.2), (14.3, 7.4)]],
       "open": [(j0, j1, 3.3, .9), (j1, j2, 1.6, .9), (k2, j2, 2.0, .85), (k0, k1, 2.3, .4, "window"), (k1, k2, 2.6, .4, "window"), (k2, k3, 2.0, .4, "window")],
       "things": [("oven", (1.0, 7.0)), ("mill", (2.1, 6.6)), ("water", (8.6, 11.3)), ("mat", (1.6, 14.7), (3.3, 15.0)), ("mat", (6.2, 15.3), (8.1, 15.1)), ("jars", (11.0, 15.2), 6), ("ladder", (13.3, 11.6), (13.2, 10.2))],
       "text": [((2.9, 13.4), "ROOM\n4.2 x 3.3 m"), ((7.8, 13.5), "MAIN ROOM\n4.4 x 3.4 m"), ((12.2, 13.6), "STORE\n3.3 x 3.4 m"), ((7.4, 9.6), "UPPER YARD"), ((3.7, 3.2), "roof of the shop,\npart of the yard", .32), ((10.6, 4.0), "(lower yard,\n3 m below)", .32), ((10.4, 7.95), "stair from below", .28)]}


def small(out):
    g = Page(43, 27.5)
    g.text((21.5, 26.7), "Terraced homes for steep rows: four floor plans, each about 8 x 7 m", .8)
    g.text((21.5, 25.8), "Uphill is at the top. The back rooms are dug into the hill, and the flat roof is the yard of the house above.", .42)
    for i, h in enumerate((E1, E2, E3, E4)):
        g.o = (0, 0)
        x = 1.8 + i * 10.4
        g.text((x + 4, 24.6), h["title"], .46)
        g.text((x + 4, 23.95), "\n".join(wrap(h["sub"], 44)), .3, "ma")
        g.o = (x, 14.2)
        draw(g, h)
    g.o = (0, 0)
    g.text((9, 10.3), "A cut through the hill: E1 or E2 below, E3 above it", .46)
    section(g, (2.2, 2.2), [(-1.4, -.1), (0, -.1), (0, 0), (7, 0), (7, 3), (14, 3), (14, 6), (17.5, 6.6)],
            [*box(0, 7, 0), *box(7.2, 14.2, 3)], [((3.5, 1.2), "E1 or E2"), ((10.7, 4.2), "E3"), ((-.8, -.6), "lane", .32, "mm", "#ffffff"), ((3.6, 5.6), "roof below = yard above", .32), ((15.9, 5.4), "hillside", .32, "mm", "#ffffff"), ((3.5, 2.45), "3 m from floor to roof", .28)], 18)
    man(g, 4.6, 3.0); man(g, 1.6, 0); man(g, 12.4, 3); man(g, -.8, -.1)
    g.o = (0, 0)
    g.text((27.6, 10.3), "A cut through E4", .46)
    section(g, (23.4, 2.2), [(-1.6, -1.4), (0, -.5), (0, 0), (6.8, 0), (6.8, 3), (9.4, 3), (9.8, 3.8), (10.4, 4)], box(0, 6.8, 0, back=False),
            [((3.4, 1.2), "E4"), ((8.1, 2.4), "lane above", .32, "mm", "#ffffff"), ((3.4, 4.6), "you come in from the lane above\nand go down the steps", .3)], 12)
    man(g, 8.0, 3); man(g, 1.6, 0)
    legend(g, 35.6, 9.8)
    g.im.save(out + "/plans_small.png")


def wrap(s, n):
    r = [""]
    for w in s.split():
        if len(r[-1]) + len(w) > n:
            r.append("")
        r[-1] = (r[-1] + " " + w).strip()
    return r


def legend(g, x, y):
    g.o = (0, 0)
    for i, (c, s) in enumerate((("door", "door"), ("window", "window, or shop counter"), ("steps", "stone steps, arrow goes up"), ("roof", "roof you can walk on"), ("low", "roof edge, 80 cm high"), ("oven", "oven"), ("jar", "storage jars"), ("water", "water jar"), ("mill", "hand mill"), ("mat", "sleeping mat"), ("wood", "wood: ladder, bench, trough"))):
        g.poly([(x, y - i * .62), (x + .8, y - i * .62), (x + .8, y + .38 - i * .62), (x, y + .38 - i * .62)], c)
        g.text((x + 1.05, y + .19 - i * .62), s, .34, "lm")
    g.bar((x, y - 7.6), (x + 1.8, y - 7.6), .12, "ink")
    g.text((x, y - 7.2), "1.8 m, a man's height", .34, "lm")


def large(out):
    rows = [("T1. The grain dealer", "19 x 19.5 m. Shop, store and stable on the street, the family above.", T1L, T1U, 19, [0, 5.3, 14.8, 19.6]),
            ("T2. The hill farmer", "19 x 20.5 m. Animals in the lower yard, stores dug into the bank, the family above.", T2L, T2U, 19, [6.0, 10.0, 16.0, 20.4]),
            ("T3. The oil seller", "14.4 x 16 m. A smaller house for the narrower lots: shop below, the family above.", T3L, T3U, 14.4, [.6, 5.4, 11.8, 16.0])]
    g = Page(75, 78)
    g.text((38, 76.6), "Terraced homes for Capernaum: three family houses on two levels", 1.2)
    g.text((38, 75.3), "Uphill is at the top. The upper yard lies 3 m above the street and runs out over the roofs of the lower rooms.", .62)
    for (name, sub, lo, up, w, (r0, r1, u0, u1)), by in zip(rows, (50.0, 24.6, 3.2)):
        g.o = (0, 0)
        top = by + (22.6 if w > 15 else 18.4)
        g.text((1.6, top + .9), name, .85, "lm")
        g.text((13.2, top + .85), sub, .5, "lm")
        for x, d, s in ((1.6, lo, "LOWER LEVEL, at the street"), (23.6, up, "UPPER LEVEL, 3 m higher")):
            g.o = (0, 0)
            g.text((x + w / 2, top - .25), s, .46)
            g.o = (x, by)
            draw(g, d)
        g.o = (0, 0)
        g.text((58.5, top - .25), "A cut through the house and the hill", .46)
        nat = u1 * .19                                             # the natural slope of these lots, 16 to 20 %
        S0 = (47.0, by + 5)
        hill = [(-2, -.1), (0, 0), (r1, 0), (r1, STEP), (u1, STEP), (u1, max(STEP, nat)), (u1 + 3.4, nat + .75)]
        sol = [*box(r0, r1, 0, back=False), *box(u0, u1, STEP)]
        if r0 > 3:
            sol.append(("court", [(.6, -.2), (1.05, -.2), (1.05, 2.1), (.6, 2.1)]))
        section(g, S0, hill, sol, [((-1.1, -.65), "street", .36, "mm", "#ffffff"), (((r0 + r1) / 2, 1.2), "stores,\nshop" if r0 < 3 else "stores,\nstall", .36), (((u0 + u1) / 2, 4.3), "rooms", .36), (((r1 + u0) / 2, 3.45 + 1.9), "upper yard", .4), (((r1 + u0) / 2, 1.4), "3 m step", .36, "mm", "#ffffff")], 24)
        g.g.line([g.p((0, 0)), g.p((u1, nat))], fill="#ffffff", width=3)
        g.text((u1 * .62, -.5), "white line: the slope there now", .36, "mm", "#ffffff")
        man(g, r1 + 1.6, STEP); man(g, -1.1, -.05); man(g, r0 + 1.2 if r0 < 3 else 3.4, 0)
    legend(g, 63.5, 71.5)
    g.im.save(out + "/plans_two_levels.png")


if __name__ == "__main__":
    small(sys.argv[1])
    large(sys.argv[1])
