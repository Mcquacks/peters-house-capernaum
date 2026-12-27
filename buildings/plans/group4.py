"""Group 4 of the "Build these first" list: Roman post, bathhouse, tombs, lepers' camp, farm buildings.

Helpers come from group3.py. Meters, x east, y north. Every shape is our own design; see ../SOURCES.md.
"""
import math, random

from . import group3 as g3

g1, Plan, base, rot, wall, posts, jars = g3.g1, g3.Plan, g3.base, g3.rot, g3.wall, g3.posts, g3.jars
g1.COL.update(rock="#b8ab93", white="#f4f1e8", thorn="#8d7a55", plaster="#e3d8c2")


def carve(p, outer, holes, h, col="rock"):
    """Rock with rooms cut into it; the rooms must open to the outside."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    q = Polygon(outer).difference(unary_union([Polygon(x) for x in holes]))
    for k in getattr(q, "geoms", [q]): p.poly(list(k.exterior.coords)[:-1], 0, h, col)


def box(cx, cy, w, d, turn=0):
    return rot([(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)], turn, (cx, cy))


def ring_wall(p, cx, cy, r, gap, t, h, col="wall", wob=.05, seed=1, n=26, sq=1.0, uneven=.1):
    """Round dry stone wall, open between two angles (degrees)."""
    rnd = random.Random(seed); a0, a1 = gap[1], gap[0] + 360
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); k = r * (1 + rnd.uniform(-wob, wob)); pts.append((cx + k * math.cos(a), cy + k * sq * math.sin(a)))
    p.strip(pts, [t * (1 + rnd.uniform(-uneven, uneven)) for _ in pts], 0, h, col)
    return pts


def post():
    p = Plan("post", "12a. Roman post", "a small walled yard with two rooms, 13 x 11 m outside", (-.5, -1.4, 13.6, 11.7)); p.cut = 1.5
    g = base(p, [(-.5, -1.4), (13.6, -1.4), (13.6, 11.7), (-.5, 11.7)])
    A, B, C, D, E, F = (.4, .4), (12.7, .4), (12.7, 10.8), (.4, 10.8), (12.7, 6.25), (.4, 6.25)      # straight and square, as Roman builders aimed for
    wall(p, A, B, .6, 2.7, [(4.9, 6.9)]); wall(p, B, E, .6, 2.7, (), (True, False)); wall(p, F, A, .6, 2.7, (), (False, True))
    wall(p, E, C, .6, 3.0, (), (False, True)); wall(p, C, D, .6, 3.0); wall(p, D, F, .6, 3.0, (), (True, False))
    wall(p, (.4, 6.5), (12.7, 6.5), .5, 3.0, [(2.4, 3.35), (8.2, 9.15)], (False, False)); wall(p, (6.2, 6.5), (6.2, 10.8), .4, 3.0, (), (False, False))
    p.label("GUARDROOM", 3.3, 8.7, 8); p.label("SLEEPING ROOM\nthree beds", 9.9, 8.0, 8)
    p.rect(3.4, 9.75, 1.7, .7, 0, .75, "wood"); p.rect(1.1, 8.6, .5, 2.2, 0, 1.4, "wood"); p.label("spears, shields", 1.7, 8.6, 6.5, 90); p.rect(5.3, 7.6, .8, .5, 0, .5, "wood", 5)
    for x in (7.2, 9.5, 11.6): p.rect(x, 9.55, .85, 1.95, 0, .42, "cloth", 1)
    posts(p, [(9.0, 1.5), (9.0, 4.4)], 2.2); p.poly([(8.6, 1.0), (12.3, .9), (12.35, 4.8), (8.6, 4.8)], 2.2, 2.28, "reed", False); p.rect(12.0, 2.9, .55, 2.4, 0, .6, "trough"); p.label("horse shelter", 10.5, 3.0, 7)
    p.rect(1.1, 3.0, .5, 2.2, 0, .45, "bench"); p.label("bench", 1.65, 3.0, 6.5, 90); p.ring(3.4, 2.4, .4, 0, .25, "block", n=10); p.label("fire", 3.4, 1.7, 6.5)
    p.label("YARD", 5.8, 4.2, 9); p.label("gate 2 m", 6.2, -.6, 7.5)
    p.walk = ((6.2, -.8), {"yard": (6, 3), "guardroom": (3.2, 8.2), "arms rack": (1.8, 8.6), "sleeping room": (8.6, 7.6), "between the beds": (8.35, 9.6), "horse shelter": (10.5, 2.8), "bench": (1.8, 3)}, [g])
    return p


def bath():
    p = Plan("bath", "12b. Small bathhouse", "three rooms in a row and a furnace, 13.5 x 5.5 m", (-.5, -2.4, 15.5, 7)); p.cut = 1.5
    g = base(p, [(-.5, -2.4), (15.5, -2.4), (15.5, 7), (-.5, 7)])
    A, B, C, D = (.4, .4), (10.9, .4), (10.9, 5.5), (.4, 5.5)                # straight and square
    wall(p, A, B, .6, 3.0, [(1.2, 2.15)]); wall(p, (10.9, .1), (10.9, 5.8), .7, 3.0, (), (False, False)); wall(p, C, D, .6, 3.0); wall(p, D, A, .6, 3.0)
    wall(p, (4.1, .4), (4.1, 5.5), .5, 3.0, [(3.3, 4.2)], (False, False)); wall(p, (7.3, .4), (7.3, 5.5), .5, 3.0, [(1.5, 2.4)], (False, False))
    p.poly([(4.35, .7), (7.05, .7), (7.05, 5.25), (4.35, 5.25)], 0, .06, "plaster", False); p.poly([(7.55, .7), (10.55, .7), (10.55, 5.2), (7.55, 5.2)], 0, .06, "plaster", False)
    p.rect(.95, 3.8, .45, 2.6, 0, .45, "bench"); p.label("CHANGING\nROOM", 2.5, 3.0, 7.5); p.label("cold basin", 5.7, 1.05, 6.5); p.rect(5.7, 1.1, 2.4, .75, 0, .55, "trough"); p.label("WARM ROOM", 5.75, 3.2, 7.5)
    p.rect(9.95, 3.0, 1.1, 3.0, 0, .6, "stone"); p.rect(9.95, 3.0, .75, 2.6, .3, .61, "water", 0, False); p.label("hot\npool", 9.95, 3.0, 6.5); p.label("HOT ROOM", 8.45, 4.6, 7)
    wall(p, (11.25, 1.5), (13.6, 1.5), .4, 1.5, (), (False, True)); wall(p, (11.25, 4.6), (13.6, 4.6), .4, 1.5, (), (False, True)); p.rect(11.75, 3.05, .9, 1.1, 0, 1.0, "fire"); p.rect(12.22, 3.05, .06, .5, .05, .55, "hole", 0, False)
    p.label("furnace", 11.8, 3.05, 6.5); p.rect(13.4, 5.6, 1.6, .8, 0, .8, "wood", 3); p.label("wood", 13.4, 5.6, 6.5); p.label("stoking place", 13.4, 3.05, 6.5)
    p.label("a crack at the shutter to peek through", 5.7, -.4, 6.5)
    p.walk = ((2.1, -1.2), {"changing room": (2.2, 2), "warm room": (5.6, 3), "hot room": (8.4, 3.2), "stoking place": (12.9, 2.6), "wood": (13.3, 6.4), "under the window": (5.7, -.7)}, [g])
    return p


def tomb(key, title, sub, outer, chamber, slots, door, extra=None, benches=(), court=()):
    p = Plan(key, title, sub, (0, 0, 9, 10)); p.cut = 1.4
    g = base(p, [(0, 0), (9, 0), (9, 10), (0, 10)])
    carve(p, outer, [chamber, door, *slots, *court], 2.4)
    for b in benches: p.poly(b, 0, .4, "bench")
    if extra: extra(p)
    p.floor = g
    return p


def tomb_a():
    def more(p):
        p.poly([(3.3, 2.32), (4.15, 2.3), (4.15, 2.45), (3.3, 2.47)], 0, 1.4, "white"); p.poly([(5.0, 2.25), (6.1, 2.2), (6.1, 2.35), (5.0, 2.4)], 0, 1.4, "white")
        p.rect(3.45, 1.7, .85, .35, 0, .9, "stone", 12); p.label("square stone,\nmoved aside", 2.3, 1.2, 6.5); p.label("chamber\n2.5 x 3 m", 4.6, 4.6, 7.5); p.label("whitewash", 7.0, 2.0, 6.5); p.label("burial slots, 2 m deep", 4.6, 9.2, 7)
    s = [box(4.0 + 1.15 * i, 7.0, .55, 2.2) for i in range(2)] + [box(2.3, 4.2 + 1.05 * i, 2.1, .55) for i in range(2)] + [box(6.9, 4.2 + 1.05 * i, 2.1, .55) for i in range(2)]
    p = tomb("tomb1", "13a. Family tomb", "one chamber, six slots", [(.4, 2.6), (3.3, 2.45), (6.1, 2.35), (8.8, 2.7), (8.7, 6.4), (7.4, 8.7), (4.4, 9.0), (1.2, 8.3), (.3, 5.2)],
             [(3.3, 3.2), (5.9, 3.15), (5.95, 6.1), (3.25, 6.15)], s, box(4.57, 2.7, .75, 1.2), more)
    p.walk = ((7.5, 1), {"door": (4.6, 1.9), "chamber": (4.6, 5.2), "stone": (3.6, 1.1)}, [p.floor]); return p


def tomb_b():
    def more(p):
        p.rect(5.6, 2.45, .8, .35, 0, .9, "stone", -8); p.label("cut court, open to the sky", 4.5, 1.05, 7); p.label("chamber with\na bench", 4.6, 5.35, 7); p.label("four slots", 4.5, 9.1, 7)
    s = [box(3.95 + 1.2 * i, 7.75, .55, 2.0) for i in range(2)] + [box(2.2, 5.0, 2.0, .55), box(7.0, 5.0, 2.0, .55)]
    p = tomb("tomb2", "13b. Tomb with a court", "a bench round the chamber, four slots", [(.4, 1.3), (8.7, 1.2), (8.8, 5.5), (7.8, 8.6), (4.6, 9.0), (1.4, 8.5), (.3, 5.0)],
             [(3.1, 4.0), (6.1, 4.0), (6.05, 6.85), (3.15, 6.9)], s, box(4.55, 3.55, .75, 1.2), more, [box(3.35, 5.5, .45, 2.6), box(5.85, 5.5, .45, 2.6)], [box(4.6, 1.95, 3.4, 2.2, 2)])
    p.walk = ((4.6, .5), {"court": (4.4, 1.9), "door": (4.55, 3.4), "chamber": (4.6, 5.8)}, [p.floor]); return p


def tomb_c():
    def more(p):
        p.rect(2.9, 1.3, .85, .35, 0, .9, "stone", 10); p.label("first room\nwith a shelf", 4.3, 3.65, 6.5); p.label("inner room", 5.0, 6.6, 7)
    s = [box(2.95, 6.3 + 1.0 * i, 2.0, .55) for i in range(2)] + [box(7.05, 6.4, 2.0, .55)]
    p = tomb("tomb3", "13c. Older tomb, two rooms", "a shelf room first, slots added later", [(.6, 2.0), (4.1, 1.8), (8.4, 2.1), (8.8, 5.6), (7.9, 8.5), (4.8, 9.1), (1.0, 8.4), (.4, 5.0)],
             [(3.1, 2.7), (5.6, 2.65), (5.7, 4.6), (3.05, 4.7)], s + [[(3.8, 5.3), (6.2, 5.35), (6.15, 7.9), (3.85, 7.95)], box(4.35, 5.0, .75, 1.0)], box(4.3, 2.3, .75, 1.3), more, [box(5.35, 3.65, .5, 1.7)])
    p.walk = ((7, 1), {"door": (4.3, 1.5), "first room": (3.8, 3.8), "inner room": (4.9, 6.2)}, [p.floor]); return p


def camp():
    p = Plan("camp", "14. Lepers' camp", "seven huts of branches and cloth among the rocks, about 24 x 18 m", (0, 0, 24, 18)); rnd = random.Random(5)
    g = base(p, [(.4, .6), (12, .2), (23.6, .8), (23.7, 9), (23.3, 17.6), (11, 17.8), (.5, 17.3), (.3, 9)])
    for x, y, r, h in ((1.8, 13.2, 1.3, 1.7), (6.6, 16.4, 1.1, 1.3), (13.6, 16.5, 1.3, 2.1), (21.9, 13.7, 1.4, 1.8), (22.2, 5.6, 1.1, 1.2), (14.3, 2.0, 1.0, 1.0), (1.8, 4.0, 1.2, 1.4), (9.4, 6.6, .7, .7), (17.6, 11.0, .8, .9)):
        p.ring(x, y, r, 0, h, "rock", n=9, wob=.2, seed=int(x * 7))
    for i, (x, y, w, d, t, col) in enumerate(((4.4, 11.4, 2.7, 2.2, 20, "reed"), (9.6, 14.4, 2.5, 2.1, -8, "cloth"), (16.9, 14.6, 2.9, 2.2, 14, "reed"), (20.2, 9.6, 2.4, 2.1, 75, "cloth"), (18.0, 4.2, 2.6, 2.1, 160, "reed"), (9.9, 2.9, 2.4, 2.0, 184, "cloth"), (4.4, 6.4, 2.3, 2.0, 100, "reed"))):
        q = lambda u, v: rot([(x + u, y + v)], t, (x, y))[0]                                     # low hut: three woven sides, open front
        p.strip([q(-w / 2, -d / 2), q(-w / 2, d / 2), q(w / 2, d / 2), q(w / 2, -d / 2)], [.14] * 4, 0, 1.45, "thorn")
        p.poly([q(-w / 2 - .25, -d / 2 - .4), q(w / 2 + .2, -d / 2 - .35), q(w / 2 + .25, d / 2 + .25), q(-w / 2 - .2, d / 2 + .2)], 1.92, 2.0, col, False)
        posts(p, [q(-w / 2 + .05, -d / 2 - .25), q(w / 2 - .05, -d / 2 - .25)], 1.92, .05); p.rect(*q(-.45, .3), .75, 1.2, 0, .1, "cloth", t, False)
    p.ring(12.6, 9.2, .5, 0, .25, "block", n=9, wob=.1); p.ring(12.6, 9.2, .3, .1, .27, "ash", False); p.label("shared fire", 12.6, 8.1, 7.5)
    for a in (30, 150, 265): p.rect(12.6 + 1.9 * math.cos(math.radians(a)), 9.2 + 1.9 * math.sin(math.radians(a)), 1.5, .4, 0, .4, "wood", a + 90)
    jars(p, [(23.0, 1.7), (22.5, 1.5)], .22); p.rect(21.2, 1.8, 1.4, .8, 0, .5, "block", 4); p.label("stone where food is left", 20.4, 3.0, 7)
    p.walk = ((23, 3.2), {"fire": (13.8, 8.0), **{f"hut {i + 1}": q for i, q in enumerate(((4.9, 10.0), (9.4, 12.8), (17.3, 13.0), (21.9, 9.2), (18.6, 5.9), (9.8, 4.5), (6.0, 6.7)))}, "food stone": (20, 1.8)}, [g])
    return p


def floor_a():
    p = Plan("floor1", "15a. Threshing floor", "beaten earth, 12 m across, with a low stone edge", (0, 0, 15, 15)); g = base(p, [(.2, .3), (14.8, .1), (14.7, 14.8), (.3, 14.7)])
    p.ring(7.4, 7.6, 6.0, 0, .04, "earth", False, 30, .02, 3); ring_wall(p, 7.4, 7.6, 6.05, (250, 285), .4, .3, "stone", .02, 5, 34)
    p.ring(6.2, 8.6, 2.1, .04, .35, "reed", True, 18, .08, 2); p.label("sheaves being\nthreshed", 6.2, 8.6, 7.5); p.ring(10.6, 5.6, .9, .04, .7, "goods", n=14); p.label("grain heap", 10.6, 4.3, 7); p.rect(3.6, 5.0, 1.7, .9, .04, .14, "wood", 20, False); p.label("threshing sledge", 4.0, 3.95, 7)
    p.walk = ((7.4, .8), {"floor": (7.6, 4), "round the sheaves": (6.2, 11.4), "grain heap": (12, 6.4), "sledge": (3.6, 5)}, [g]); return p


def floor_b():
    p = Plan("floor2", "15b. Rock threshing floor", "level bedrock, half edged with boulders, with a watcher's shelter", (0, 0, 15, 15)); g = base(p, [(.3, .2), (14.7, .4), (14.8, 14.7), (.2, 14.8)]); rnd = random.Random(9)
    p.ring(7.6, 7.2, 5.9, 0, .05, "rock", False, 17, .05, 6)
    for i in range(13): a = math.radians(20 + 14.5 * i); p.ring(7.6 + 6.1 * math.cos(a), 7.2 + 6.1 * math.sin(a), rnd.uniform(.4, .65), 0, rnd.uniform(.35, .8), "block", n=8, wob=.15, seed=i)
    posts(p, [(1.0, 2.0), (3.2, 1.6), (1.4, 4.2), (3.5, 3.8)], 1.95, .05); p.poly([(.6, 1.6), (3.5, 1.2), (3.9, 4.1), (1.1, 4.6)], 1.95, 2.03, "reed", False); p.label("shelter to\nsleep by the grain", 3.0, 5.1, 6.5); p.rect(2.2, 3.0, .8, 1.7, 0, .08, "cloth", 10, False)
    p.ring(9.0, 9.2, 1.2, .05, .8, "goods", n=14, wob=.05); p.label("winnowed grain", 9.0, 7.5, 7); p.ring(5.0, 9.4, 1.4, .05, .4, "reed", True, 14, .1); p.label("straw", 5.0, 9.4, 7)
    p.walk = ((8, .8), {"floor": (7.6, 5), "grain": (9, 11), "shelter": (2.3, 2.6), "straw": (3.2, 8.4)}, [g]); return p


def tower_a():
    p = Plan("tower1", "15c. Square field tower", "4.6 x 4.4 m, store below, steps to a reed shelter on top", (0, 0, 9, 8)); g = base(p, [(0, 0), (9, 0), (9, 8), (0, 8)])
    A, B, C, D = (2.4, 1.9), (6.1, 1.8), (6.2, 5.6), (2.3, 5.5)
    wall(p, A, B, .75, 2.6, [(1.3, 2.05)]); wall(p, B, C, .75, 2.6); wall(p, C, D, .75, 2.6); wall(p, D, A, .75, 2.6)
    p.poly([(2.05, 1.5), (6.45, 1.45), (6.55, 5.95), (1.95, 5.85)], 2.6, 2.85, "earth", False)
    for i in range(11): p.poly([(6.62, 1.2 + .3 * i + .9), (7.5, 1.2 + .3 * i + .9), (7.5, 1.5 + .3 * i + .9), (6.62, 1.5 + .3 * i + .9)], 0, .259 * (i + 1), "low")
    for l in ([(6.4, 4.35), (6.32, 1.62), (2.2, 1.66), (2.1, 5.7), (6.4, 5.78), (6.38, 5.45)],): p.strip(l, [.3] * 6, 2.85, 3.63, "stone", False)     # parapet
    p.zoom = 1.3; posts(p, [(2.5, 3.2), (5.0, 3.2), (2.5, 5.4), (5.0, 5.4)], 4.6, .05); p.poly([(2.2, 2.9), (5.3, 2.9), (5.3, 5.7), (2.2, 5.7)], 4.6, 4.68, "reed", False)
    jars(p, [(3.1, 4.8), (3.65, 4.85), (5.4, 4.8)]); p.label("store", 4.3, 3.6, 8); p.label("steps", 7.05, 1.7, 7); p.label("shelter on the roof", 3.8, 6.4, 7)
    p.walk = ((1, .8), {"store": (4.2, 3.4), "foot of the steps": (7.1, 1.5), "behind": (4.2, 6.6)}, [g]); return p


def tower_b():
    p = Plan("tower2", "15d. Round field tower", "4.8 m across, a ladder to the top", (0, 0, 9, 8)); g = base(p, [(0, 0), (9, 0), (9, 8), (0, 8)])
    ring_wall(p, 4.4, 4.2, 2.05, (248, 281), .75, 2.9, "wall", .02, 4, 28); p.ring(4.4, 4.2, 2.42, 2.9, 3.1, "earth", False, 24, .02, 4)
    ring_wall(p, 4.4, 4.2, 2.25, (170, 190), .3, 3.88, "stone", .01, 4, 26); p.shapes[-1].update(z0=3.1, solid=False); p.zoom = 1.25      # parapet, open at the ladder
    posts(p, [(1.85, 3.95), (1.85, 4.45)], 3.9, .05)
    for i in range(11): p.rect(1.85, 4.2, .05, .5, .3 + .3 * i, .35 + .3 * i, "wood", 0, False)
    jars(p, [(4.0, 5.3), (4.6, 5.5), (5.2, 5.2)]); p.label("store", 4.5, 4.3, 8); p.label("ladder", 1.15, 4.2, 7)
    p.walk = ((7.6, .9), {"store": (4.4, 4.0), "ladder": (1.3, 4.2), "behind": (4.4, 7.2)}, [g]); return p


def fold_a():
    p = Plan("fold1", "15e. Sheepfold", "a rough stone ring, 11 m across, thorns on the wall", (0, 0, 14, 14)); g = base(p, [(.2, .2), (13.8, .4), (13.7, 13.8), (.3, 13.7)])
    q = ring_wall(p, 7, 7.2, 5.4, (258, 272), .7, 1.2, "wall", .04, 7, 30); p.strip(q, [.55] * len(q), 1.2, 1.65, "thorn")
    p.rect(8.9, 1.05, 1.3, .35, 0, 1.0, "thorn", 10); p.label("thorn gate, pulled aside", 9.4, .5, 6.5); p.rect(4.4, 10.0, 1.9, .5, 0, .4, "trough", 40); p.label("trough", 5.0, 9.2, 7); p.label("the shepherd sleeps\nacross the opening", 6.4, 3.4, 7)
    p.walk = ((4, .8), {"inside": (7, 6), "trough": (5.6, 9.0), "opening": (6.7, 2)}, [g]); return p


def fold_b():
    p = Plan("fold2", "15f. Hillside sheepfold", "two pens built against a rock face, with a lambing shelter", (0, 0, 14, 14)); g = base(p, [(.2, .2), (13.8, .4), (13.7, 13.8), (.3, 13.7)])
    p.poly([(.5, 10.4), (3.6, 9.9), (7.0, 10.5), (10.4, 10.0), (13.5, 10.6), (13.6, 13.6), (.4, 13.5)], 0, 2.3, "rock")
    L = [(5.9, 2.0), (2.4, 2.7), (1.1, 6.3), (1.6, 10.3)]; R = [(7.0, 1.9), (11.2, 2.8), (12.8, 6.0), (12.5, 10.4)]
    for l in (L, R): p.strip(l, [.7, .72, .68, .7], 0, 1.2, "wall"); p.strip(l, [.55, .5, .56, .52], 1.2, 1.6, "thorn")
    p.strip([(7.3, 10.2), (7.1, 7.4)], [.6, .65], 0, 1.1, "wall"); p.strip([(7.0, 6.2), (6.8, 5.4)], [.6, .62], 0, 1.1, "wall") 
    posts(p, [(9.0, 7.3), (11.7, 7.4)], 1.95, .06); p.poly([(8.6, 7.0), (12.2, 7.0), (12.3, 10.4), (8.6, 10.3)], 1.95, 2.03, "reed", False); p.zoom = 1.15; p.label("lambing shelter", 10.4, 8.6, 7); p.label("pen", 4.2, 7.0, 8)
    p.walk = ((6.4, .8), {"first pen": (4, 6), "second pen": (9.4, 5), "shelter": (10.3, 8.6)}, [g]); return p


ALL = [post, bath, tomb_a, tomb_b, tomb_c, camp, floor_a, floor_b, tower_a, tower_b, fold_a, fold_b]
