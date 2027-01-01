"""Group 9, the rest of the Buildings tab, part 5: hidden places, ruins, Gamla, Arbel village.

Meters, x east, y north. Gamla's sizes are the excavated ones where the tab
gives them a star. Every shape is our own design; see ../SOURCES.md.
"""
import math, random

from . import group3 as g3, group8 as g8

g1, g4, Plan, base, rot, wall, posts, jars, box, ground, steps, rack, room, column = g8.g1, g8.g4, g8.Plan, g8.base, g8.rot, g8.wall, g8.posts, g8.jars, g8.box, g8.ground, g8.steps, g8.rack, g8.room, g8.column
benches, millslab = g8.g7.benches, g8.g7.g6.millslab


def rocks(p, *xs):
    for x, y, r in xs: p.ring(x, y, r, 0, r * 1.1, "rock", True, 11, .14, int(7 * x + 13 * y))


def ruin(p, pts, t, seed, lo=.2, hi=1.3, gaps=()):
    """A broken wall: short lengths of uneven height along a line, with gaps left out."""
    r = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(1, int(L / .6)); K = [r.uniform(lo, hi) for _ in range(int(n / 4) + 3)]   # the top rises and falls in long slopes
        for i in range(n):
            if (round(ax + (bx - ax) * i / n, 1), round(ay + (by - ay) * i / n, 1)) in gaps: continue
            f = lambda k: (ax + (bx - ax) * k / n, ay + (by - ay) * k / n); wall(p, f(i), f(i + 1), t * r.uniform(.96, 1.02), max(.15, K[i // 4] + (K[i // 4 + 1] - K[i // 4]) * (i % 4) / 4 + r.uniform(-.05, .05)), (), (False, False))


# --------------------------------------------------------- hidden places

def bandits():
    p = Plan("bandits", "68. Bandit camp", "three tents and a lookout rock round a hidden fire. The hills above Chorazin", (0, 0, 16, 14)); p.cut = 2; g = ground(p, .1)
    p.ring(8.0, 6.6, .5, 0, .2, "block", n=11, wob=.08); p.ring(8.0, 6.6, .32, 0, .21, "ash", False)
    for x, y, t in ((4.0, 8.8, 35), (8.4, 11.0, -4), (12.4, 8.6, -40)): posts(p, [(x + a * math.cos(math.radians(t)), y + a * math.sin(math.radians(t))) for a in (-1.2, 1.2)], 1.7, .05); p.rect(x, y, 3.0, 2.4, 1.2, 1.7, "cloth", t, False); p.rect(x, y, 1.9, .7, 0, .1, "reed", t, False)
    rocks(p, (2.6, 4.2, 1.3), (1.6, 6.6, .9), (13.6, 4.4, 1.2), (14.6, 6.4, .8), (11.4, 12.8, .9), (5.0, 12.9, 1.0)); p.rect(13.2, 1.9, 2.4, 2.0, 0, 2.6, "rock", 15); steps(p, 10.3, 1.5, 12.0, 2.4, 6, 0, 2.2, "x"); p.label("lookout rock", 13.2, .55, 6.5)
    p.rect(5.4, 5.4, 1.5, .35, 0, .4, "wood", 60); p.rect(10.4, 5.6, 1.5, .35, 0, .4, "wood", -50); p.rect(5.6, 2.2, 1.0, .7, 0, .5, "goods", 12); jars(p, [(6.6, 2.0), (7.1, 2.4)], .2, .5); p.label("stolen goods", 6.2, 1.2, 6.5); posts(p, [(2.0, 11.3), (3.2, 12.2)], 1.2, .06); p.label("donkey line", 2.2, 12.8, 6.5)
    p.walk = ((8.4, .6), {"fire": (8, 5.4), "goods": (6.0, 3.2), "west tent": (5.4, 7.6), "back tent": (8.4, 9.2), "lookout": (9.8, 2)}, [g]); return p


def rebel_caves():
    p = Plan("caves", "69. Rebel caves", "five linked caves in the cliff: living room, stores, sleeping places, a cistern and a ritual bath. Arbel", (0, -5, 34, 16)); p.cut = 2.2; g = ground(p)
    g4.carve(p, [(.2, 1.4), (7, .6), (14, 1.2), (21, .5), (28, 1.2), (33.8, .7), (33.8, 15.8), (.2, 15.8)], [[(2.6, .3), (4.4, .3), (4.6, 3.0), (7.0, 3.4), (7.2, 7.8), (4.8, 8.6), (1.6, 7.6), (1.4, 3.6), (2.6, 3.0)], [(6.8, 5.0), (10.4, 5.2), (10.4, 6.5), (6.8, 6.4)],
        [(11.3, .4), (13.0, .4), (13.2, 3.0), (15.8, 3.2), (15.9, 8.2), (10.2, 8.6), (10.0, 3.4), (11.4, 3.0)], [(12.0, 8.0), (13.2, 8.0), (13.4, 10.4), (15.4, 10.6), (15.6, 14.0), (10.4, 14.2), (10.2, 10.6), (12.0, 10.4)], [(15.6, 5.2), (19.4, 5.0), (19.4, 6.4), (15.6, 6.4)],
        [(19.0, 3.2), (24.4, 3.0), (24.6, 8.6), (19.2, 8.8)], [(21.0, 0), (22.4, 0), (22.4, 3.4), (21.0, 3.4)], [(24.2, 5.4), (27.2, 5.4), (27.2, 6.7), (24.2, 6.7)], [(26.8, 3.2), (32.4, 3.4), (32.2, 9.4), (27.0, 9.6)]], 5.0)
    p.ring(4.2, 5.8, .45, 0, .2, "block", n=11); p.rect(2.3, 6.2, .5, 2.0, 0, .45, "low", 4); [p.rect(x, y, 1.8, .7, 0, .1, "cloth", t) for x, y, t in ((11.4, 13.2, 3), (13.8, 13.3, -4), (14.4, 11.6, 90))]; jars(p, [(23.9, 7.8), (23.9, 7.2), (23.3, 8.0), (22.7, 8.1)]); p.rect(20.2, 8.0, 1.4, .8, 0, .7, "goods", 3); p.rect(20.0, 4.0, .9, .9, 0, .6, "wood", 8)
    p.rect(30.4, 7.6, 2.4, 2.6, -1.6, .02, "water", 2, False); steps(p, 29.2, 5.4, 31.6, 6.3, 3, 0, .03); p.ring(28.0, 8.6, .4, -3, .03, "hole", False); p.fixtures += [("mikveh", dict(w=2.4, d=3.4, deep=1.6, n=5, run=1.5, dry=False, at=(29.2, 5.4))), ("cistern", dict(at=(28.0, 8.6), r=1.2, deep=3.0, mouth=.4)), ("niches", dict(lines=[((1.5, 4.4), (1.6, 7.0)), ((15.8, 3.6), (15.9, 7.8))]))]
    p.poly([(.3, -3.4), (33.7, -3.6), (33.7, .3), (28, .8), (21, .1), (14, .8), (7, .2), (.3, 1.0)], 0, .06, "rock", False); steps(p, .6, -4.8, 2.0, -3.4, 5, 0, .05); p.rect(17.4, -.6, 1.6, .5, 0, 1.1, "wall", 4)
    for t, x, y in (("LIVING ROOM", 4.4, 4.4), ("GUARDS", 13.0, 5.8), ("SLEEPING", 12.9, 11.9), ("STORES", 21.8, 5.8), ("CISTERN,\nRITUAL BATH", 29.4, 4.4), ("LEDGE, cut steps down", 9, -2.2)): p.label(t, x, y, 7)
    p.walk = ((3.5, -2), {"living room": (4.4, 7.2), "guards": (13, 5.0), "sleeping": (12.7, 11.8), "stores": (21.8, 6.6), "bath": (28.2, 5.2)}, [g]); return p


def armory():
    p = Plan("armory", "70. The hidden armory", "a deep cave with racks of weapons, and a flooded cistern as the way out", (0, -3, 18, 17)); p.cut = 2.2; g = ground(p)
    g4.carve(p, [(.2, 1.0), (6, .4), (12, 1.2), (17.8, .7), (17.8, 16.8), (.2, 16.8)], [[(7.6, -.4), (8.8, -.4), (9.0, 2.6), (10.6, 4.0), (10.4, 5.4), (7.8, 3.6)], [(9.4, 4.4), (10.6, 4.2), (10.4, 6.2), (13.8, 6.8), (14.2, 12.4), (4.4, 12.8), (4.0, 7.2), (9.2, 6.2)], [(5.6, 12.2), (6.8, 12.2), (6.8, 13.4), (5.6, 13.4)], box(5.4, 14.5, 3.2, 2.6), [(2.0, 14.0), (4.2, 14.0), (4.2, 15.2), (2.0, 15.2)], [(1.2, .2), (2.4, .2), (2.4, 15.2), (1.2, 15.2)]], 4.4)
    p.rect(5.5, 14.5, 2.9, 2.4, -2.6, .02, "water", 0, False); p.rect(12.6, 11.9, 2.6, .4, 0, 1.8, "wood", -2); p.rect(9.2, 12.1, 2.8, .4, 0, 1.8, "wood", -2); p.rect(4.6, 9.4, .4, 2.6, 0, 1.6, "wood", 3); p.rect(9.0, 9.0, 2.4, .9, 0, .8, "wood", 4); p.rect(13.2, 8.0, .9, .7, 0, .6, "goods", 6); rocks(p, (6.4, -1.0, .8), (10.2, -1.2, .6)); p.fixtures.append(("cistern", dict(at=(5.4, 14.5), r=1.5, deep=2.6, mouth=1.2, dry=False)))
    p.label("ARMORY", 9.2, 10.6, 9); p.label("racks of spears and swords", 10.8, 11.35, 6.5); p.label("flooded cistern", 5.4, 14.5, 6.5); p.label("low tunnel out", 1.8, 7.4, 6.5, 90); p.label("hidden mouth", 8.3, -1.8, 6.5); p.walk = ((8.2, -1.0), {"bend": (9.6, 4.4), "armory": (9.2, 7.6), "cistern edge": (6.2, 12.5)}, [g]); return p


def mound(key, title, sub, seed, lines, stones):
    p = Plan(key, title, sub, (0, 0, 18, 14)); g = ground(p, .1); p.poly([(1, 2), (6, .8), (13, 1.2), (17, 4.4), (16.4, 10.2), (11, 13.2), (4, 12.6), (.9, 8)], 0, .5, "low", False); p.poly([(3, 3.6), (8, 2.6), (13, 3.4), (15, 6), (14, 9.6), (9.6, 11.4), (4.4, 10.8), (2.6, 7.6)], 0, 1.0, "earth", False)
    for i, l in enumerate(lines): ruin(p, l, .8, seed + i, 1.05, 1.5)
    for x, y, h, t in stones: p.rect(x, y, .8, .55, 0, 1 + h, "block", t)
    p.label("grass-covered walls", 9, 7, 7.5); p.fixtures.append(("grass", dict(seed=seed))); p.walk = ((9, .4), {"top": (9, 8), "west side": (1.2, 11.6), "east side": (16.8, 12)}, [g]); return p


def mound_a(): return mound("mound1", "71a. Ruin mound", "stubs of walls and three standing stones. Tel Kinrot", 3, [[(4.2, 4.6), (9.4, 4.0)], [(4.2, 4.6), (4.6, 9.4)], [(11.0, 9.8), (13.2, 6.4)]], [(7.0, 9.6, 1.4, 5), (8.4, 9.9, 1.0, -8), (12.4, 4.9, 1.7, 12)])
def mound_b(): return mound("mound2", "71b. Great ruin mound", "the foot of a very old round building and a paved street. Tel Bet Yerah", 9, [[(9 + 3.4 * math.cos(math.radians(a)), 7.4 + 3.0 * math.sin(math.radians(a))) for a in range(-40, 221, 26)]], [(3.8, 5.0, .9, 20), (14.0, 7.6, 1.2, -12)])


def old_gate():
    p = Plan("oldgate", "72. Old gate of Bethsaida", "four chambers of a gate 750 years older than the story, 35 x 17 m, half carried off", (-2, -9, 37, 19)); g = ground(p, .1); r = random.Random(4)
    for x0 in (0.6, 20.0):
        for i, y in enumerate((.8, 6.2, 11.6, 16.6)):
            if (x0, i) == (20.0, 3): continue
            ruin(p, [(x0, y), (x0 + 14, y)], 1.5, int(x0) + i, .8, 3.0)
        ruin(p, [((.6 if x0 < 5 else 34.0), .8), ((.6 if x0 < 5 else 34.0), 16.6)], 1.5, 40 + int(x0), .8, 2.8)
    for x in (11.0, 23.6): p.rect(x, -4.0, 6.0, 5.6, 0, 1.6 if x < 15 else .8, "block", 1)
    p.poly([(15.4, -8), (19.4, -8), (19.4, 18), (15.4, 18)], 0, .04, "pave", False); [p.rect(x, y, a, b, 0, h, "block", t) for x, y, a, b, h, t in ((8.4, 3.6, 1.5, 1.0, .8, 20), (26, 9.2, 1.6, .9, .7, -30), (29.6, 14.6, 1.3, .9, .6, 12), (31.4, 3.4, 1.4, 1.0, .8, 50), (4, 9.4, 1.2, .8, .6, -12))]
    p.rect(14.0, -.5, .7, .35, 0, 1.15, "stone", 4); p.label("standing stone", 13.0, -7.6, 6.5); [p.label("chamber", x, y, 8) for x in (6.4, 27) for y in (3.5, 9.0)]; p.label("ROAD THROUGH", 17.4, 8.4, 8, 90); p.walk = ((17.4, -7), {"through": (17.4, 16.6), "west chamber": (12.4, 3.6), "east chamber": (24, 3.6), "north chamber": (13, 9)}, [g]); return p


# ----------------------------------------------------------------- Gamla

def gamla_syn():
    p = Plan("gsyn", "73a. Synagogue of Gamla", "25.5 x 17 m, stepped benches all round, columns heart-shaped at the corners, a study room", (-1, -2.4, 27, 19)); p.cut = 1.8; g = ground(p); A, B, C, D = (.5, .6), (25.2, .4), (25.3, 16.8), (.4, 17.0); wall(p, A, B, .95, 5.4, [(15.0, 16.0)]); wall(p, B, C, .95, 5.4); wall(p, C, D, .95, 5.4); wall(p, D, A, .95, 5.4, [(7.4, 9.2)])
    wall(p, (4.6, .6), (4.6, 16.9), .8, 5.4, [(7.2, 9.0)], (False, False)); wall(p, (.5, 5.2), (4.6, 5.2), .6, 5.4, [(1.6, 2.5)], (False, False)); wall(p, (.5, 11.6), (4.6, 11.6), .6, 5.4, [(1.6, 2.5)], (False, False)); benches(p, 5.0, 1.05, 24.75, 16.35, 3, "ne", .45, .4)
    for i in range(3): a, z = .45 * i, .4 * (3 - i); p.poly([(5.0 + a, 1.05 + a), (15.0, 1.05 + a), (15.0, 1.5 + a), (5.0 + a, 1.5 + a)], 0, z, "bench"); p.poly([(16.8, 1.05 + a), (24.75 - a, 1.05 + a), (24.75 - a, 1.5 + a), (16.8, 1.5 + a)], 0, z, "bench"); [p.poly([(5.0 + a, y0), (5.45 + a, y0), (5.45 + a, y1), (5.0 + a, y1)], 0, z, "bench") for y0, y1 in ((1.05 + a, 7.4), (9.9, 16.35 - a))]
    X, Y = (8.4, 11.7, 15.0, 18.3, 21.4), (4.4, 8.7, 13.0)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            if j == 1 and i < 4 : continue
            column(p, x, y, .32, 4.4, (1 if i == 0 else -1, 1 if j == 0 else -1) if i in (0, 4) and j != 1 else None)
    p.label("HALL", 14.6, 8.7, 12); p.label("study\nroom", 2.6, 14.2, 7); p.label("store", 2.6, 2.9, 7); p.label("entry", 2.6, 8.4, 7); p.walk = ((-.6, 8.7), {"entry": (2.6, 9.4), "hall": (13, 8.7), "study": (2.2, 13), "store": (2.6, 3.8), "side door": (16.0, -.8)}, [g]); return p


def gamla_hall():
    p = Plan("ghall", "73b. Public hall of Gamla", "16 x 15 m, three aisles divided by pillars and arches", (-.8, -1.8, 16.8, 16)); p.cut = 1.7; g = ground(p); wall(p, (.5, .4), (15.4, .5), .9, 4.6, [(3.0, 4.2), (6.6, 8.4), (10.8, 12.0)]); wall(p, (15.4, .5), (15.3, 14.4), .9, 4.6); wall(p, (15.3, 14.4), (.4, 14.5), .9, 4.6); wall(p, (.4, 14.5), (.5, .4), .9, 4.6)
    [p.rect(x, y, .75, .75, 0, 4.2, "stone", 1) for x in (5.4, 10.5) for y in (3.6, 7.4, 11.2)]; p.rect(1.3, 8, .5, 9, 0, .45, "bench"); p.rect(14.5, 8, .5, 9, 0, .45, "bench"); p.rect(8, 12.6, 2.6, .9, 0, .8, "wood", 1); jars(p, [(12.0, 13.5), (12.7, 13.4), (13.4, 13.5)], .28, .85); p.label("MIDDLE AISLE", 8, 8, 8); p.label("oil for sale", 12.6, 12.6, 6.5)
    p.walk = ((8, -1.3), {"middle": (8, 6), "west aisle": (3, 8), "east aisle": (12.6, 8), "table": (8, 11.5)}, [g]); return p


def gamla_press_big():
    p = Plan("press3", "73c. Large olive press of Gamla", "11 x 5.5 m, a crusher and two beams, a roof on stone arches", (-.8, -2.2, 12, 6.8)); p.cut = 1.5; g = ground(p); wall(p, (.4, .4), (10.8, .3), .7, 3.0, [(4.6, 6.0)]); wall(p, (10.8, .3), (10.9, 5.8), .7, 3.0); wall(p, (10.9, 5.8), (.3, 5.9), .7, 3.0); wall(p, (.3, 5.9), (.4, .4), .7, 3.0)
    g3.crusher(p, 8.8, 3.0, .85); g3.beam_press(p, .8, 5.0, 4.6); g3.beam_press(p, .8, 1.5, 3.4); p.rect(6.6, 5.25, .5, .5, 0, 2.7, "wall"); p.label("crusher", 8.8, 1.7, 6.5); p.label("beam", 3.6, 4.45, 6.5); p.label("beam", 2.8, 2.1, 6.5); jars(p, [(10.2, 5.2)], .26)
    p.walk = ((5.6, -1.6), {"inside": (5.6, 2.2), "between the beams": (3.4, 3.2), "round the crusher": (7.2, 4.4)}, [g]); return p


def small_press(dead):
    p = Plan("press5" if dead else "press4", "73e. Dead olive press" if dead else "73d. Small olive press of Gamla", ("roof gone, beam broken, walls half fallen, 8 x 5.5 m. The empty quarter" if dead else "one crusher and one beam, 8 x 5.5 m"), (-.8, -2, 9, 6.8)); p.cut = 1.5; g = ground(p)
    q = [(.4, .3), (7.8, .4), (7.9, 5.7), (.3, 5.8)]
    if dead: ruin(p, [q[0], (3.0, .33)], .65, 5, .6, 1.6); ruin(p, [(4.6, .36), q[1], q[2], q[3], q[0]], .65, 6, .7, 2.0); p.ring(5.8, 3.2, .8, 0, .55, "stone", n=24); p.ring(4.2, 1.7, .55, 0, .3, "block", n=20); p.rect(2.8, 4.4, 3.4, .3, 0, .3, "wood", 14); rocks(p, (1.4, 2.0, .3), (6.9, 5.0, .35)); p.fixtures.append(("grass", dict(seed=5)))
    else: wall(p, q[0], q[1], .65, 2.7, [(2.6, 3.9)]); wall(p, q[1], q[2], .65, 2.7); wall(p, q[2], q[3], .65, 2.7); wall(p, q[3], q[0], .65, 2.7); g3.crusher(p, 6.0, 2.6, .8); g3.beam_press(p, .8, 4.9, 4.2); jars(p, [(1.05, 1.0), (1.6, 1.0)], .24, .7); p.label("crusher", 6, 1.35, 6.5); p.label("beam", 3.2, 4.35, 6.5)
    p.walk = ((3.8, -1.4), {"inside": (3.6, 2.6)}, [g]); return p


def press_small(): return small_press(False)
def press_dead(): return small_press(True)


def flour_mill():
    p = Plan("flour", "73f. Flour mill of Gamla", "8 x 7 m, a donkey mill and two lever mills, a storage cave behind", (-.8, -1.8, 9, 12.6)); p.cut = 1.5; g = ground(p); g4.carve(p, [(-.6, 7.3), (8.8, 7.3), (8.8, 12.4), (-.6, 12.4)], [[(3.4, 7.0), (4.6, 7.0), (4.8, 8.2), (6.6, 8.6), (6.6, 11.2), (2.0, 11.4), (1.8, 8.8), (3.4, 8.2)]], 3.2)
    wall(p, (.4, .3), (7.9, .4), .65, 2.8, [(2.8, 4.2)]); wall(p, (7.9, .4), (7.8, 7.0), .65, 2.8); wall(p, (7.8, 7.0), (.3, 7.1), .65, 2.8, [(3.3, 4.3)]); wall(p, (.3, 7.1), (.4, .3), .65, 2.8); g8.g7.g6.donkeymill(p, 5.9, 3.7); millslab(p, 1.4, 5.7, 3); millslab(p, 1.35, 3.6, -4); p.label("donkey mill", 5.9, 5.3, 6.5); p.label("lever mills", 1.6, 4.65, 6.5)
    [p.ring(2.6 + .75 * i, 10.8, .33, 0, .7, "goods", n=12) for i in range(4)]; p.label("STORAGE CAVE", 4.2, 9.7, 7); p.walk = ((3.8, -1.2), {"inside": (3.4, 3), "cave": (4.2, 9.2), "lever mills": (2.6, 4.6), "beside the mill": (4.0, 5.6)}, [g]); return p


def gamla_tower():
    p = Plan("gtower", "73g. Round tower of Gamla", "8.5 m across, 10 m high, basalt, a stair inside", (-6, -6.4, 6, 6)); p.cut = 1.6; g = ground(p); g4.ring_wall(p, 0, 0, 3.45, (-103, -77), 1.6, 10.0, "wall", .003, 2, 40, uneven=.012); p.fixtures.append(("towerstair", dict(at=(0, 0), r=1.85, w=1.1, z=8.8))); p.ring(-1.2, 1.2, .3, 0, .6, "goods"); p.label("one room, 5.3 m,\nstair along the wall", 0, .2, 6.5); p.walk = ((0, -5.6), {"inside": (0, -1.2)}, [g]); return p


def gamla_square():
    p = Plan("gsquare", "73h. Square of Gamla", "paved, 14 x 7 m, on a built terrace", (0, 0, 16, 9.6)); g = ground(p); p.poly([(1, 1.2), (15, 1.0), (15.1, 8.2), (.9, 8.3)], 0, .06, "pave", False); wall(p, (.8, .9), (15.2, .7), .6, .8, [(6.2, 8.4)]); p.rect(5, 7.7, 4.2, .5, 0, .45, "bench", 0); g1.stall(p, 3.4, 4.2, 4, "cloth"); g1.stall(p, 12.2, 4.4, -5, "open"); p.ring(8.2, 6.2, .35, 0, .8, "stone", n=14); p.label("SQUARE", 8, 4.4, 10); p.label("low wall on the drop side", 11.0, 1.6, 6.5); p.walk = ((7.8, .4), {"middle": (8, 3.4), "bench": (5, 6.9), "back": (12, 7.4)}, [g]); return p


def empty_house(n):
    r = random.Random(20 + n); p = Plan(f"empty{n}", f"73{'ijkl'[n - 1]}. Empty house {n}", "roofless, 7.5 x 7 m. The empty quarter of Gamla", (-1, -1.8, 9, 8.8)); p.cut = .5; g = ground(p); q = [(.4 + r.uniform(-.2, .2), .4), (7.4, .4 + r.uniform(-.25, .25)), (7.5, 6.9 + r.uniform(-.2, .3)), (.3, 7.0)]; d = (1.6, 4.4, 3.0, 5.0)[n - 1]
    ruin(p, [q[0], (d, .4)], .65, n, .7, 2.2); ruin(p, [(d + 1.1, .4), q[1], q[2], q[3], q[0]], .65, n + 9, (.5, .9, .4, .8)[n - 1], (2.3, 2.6, 1.5, 2.4)[n - 1])
    if n != 3: x = (4.4, 3.0, 0, 3.8)[n - 1]; ruin(p, [(x, 6.8), (x + .1, 3.4)], .55, n + 30, .6, 2.0)
    rocks(p, *[(r.uniform(1.2, 6.6), r.uniform(1.4, 2.6) if i else 7.9, r.uniform(.2, .34)) for i in range(4)]); p.fixtures.append(("grass", dict(seed=n)))
    if n == 2: p.rect(5.8, 5.6, 2.6, .22, 0, .25, "wood", 32)
    if n == 4: p.ring(5.9, 5.4, .5, 0, .35, "reed", n=12); p.label("goats sleep here", 5.9, 4.4, 6.5)
    p.walk = ((d + .55, -1.2), {"inside": (d + .55, 3.0)}, [g]); return p


def empty_a(): return empty_house(1)
def empty_b(): return empty_house(2)
def empty_c(): return empty_house(3)
def empty_d(): return empty_house(4)


def gamla_spring():
    p = Plan("gspring", "73m. Spring pool of Gamla", "a stone-lined pool under the hill with steps down", (0, 0, 9, 8)); g = ground(p, .1); p.poly(box(4.6, 5.0, 3.6, 2.8), -.8, .02, "water", False); wall(p, (2.6, 6.6), (6.7, 6.6), .5, 1.5); wall(p, (6.7, 6.6), (6.6, 3.4), .45, .6); wall(p, (2.6, 6.6), (2.55, 3.4), .45, .6); steps(p, 3.2, 2.9, 6.0, 3.6, 3, 0, .03); p.rect(4.6, 6.3, .5, .3, .5, .8, "hole", 0, False); p.rect(1.2, 4.2, .5, 1.8, 0, .42, "bench"); p.strip([(6.8, 4.6), (7.8, 3.4), (8.6, 1.6)], [.4] * 3, 0, .04, "water", False)
    rocks(p, (1.2, 7.0, .6), (8.0, 6.6, .8)); p.label("pool", 4.6, 5.0, 9); p.walk = ((4.4, .7), {"steps": (4.6, 2.4), "bench": (1.9, 3.6)}, [g]); return p


def dolmen(n):
    p = Plan(f"dolmen{n}", f"74{'abc'[n - 1]}. Dolmen {('', 'with a fallen cap', 'half buried')[n - 1]}".strip(), ("two uprights and a capstone, 1.8 m high. Near Gamla, thousands of years old", "the capstone slid off one side", "a low heap of stones round it")[n - 1], (0, 0, 6, 6)); g = ground(p, .1); H = (1.45, 1.15, .95)[n - 1]
    p.rect(2.2, 3.1, .5, 2.2, 0, H, "rock", 3); p.rect(3.9, 3.0, .45, 2.0, 0, H * (1 if n != 2 else .6), "rock", -4)
    p.poly([(1.5, 1.7), (4.3, 1.5), (4.8, 3.2), (4.2, 4.5), (1.8, 4.6), (1.3, 3.0)] if n != 2 else [(3.7, 1.9), (5.4, 1.8), (5.6, 3.6), (5.1, 4.4), (3.9, 4.3)], H if n != 2 else .3, H + .4 if n != 2 else .8, "block", False)
    if n == 3: rocks(p, *[(3 + 2.2 * math.cos(math.radians(a)), 3.1 + 2.0 * math.sin(math.radians(a)), .36) for a in (20, 60, 100, 140, 180, 215, 335)])
    p.walk = ((3, .4), {"front": (3, 1.2)}, [g]); return p


def dolmen_a(): return dolmen(1)
def dolmen_b(): return dolmen(2)
def dolmen_c(): return dolmen(3)


# --------------------------------------------------------- Arbel village

def flaxyard():
    p = Plan("flax", "75. Flax yard of Arbel village", "two soaking pools of 3 x 4 m, drying racks and a beating stone, 15 x 12 m", (0, 0, 16, 13)); g = ground(p, .1); room(p, .7, .8, 15.2, 12.2, .5, 1.2, {"s": [(6.4, 8.2)]}, .2, 2)
    for x in (3.4, 7.4): p.rect(x, 9.4, 3.5, 4.4, 0, .4, "stone", 1); p.rect(x, 9.4, 2.9, 3.8, -.7, .41, "water", 1, False)
    for y in (2.4, 4.3, 6.2): rack(p, 12.4, y, 3.6, 0)
    rack(p, 12.2, 9.4, 3.6, 90) if False else None; p.rect(4.0, 3.6, .9, .7, 0, .5, "block", 12); p.rect(2.3, 3.4, 1.6, .5, 0, .45, "bench", 85); [p.ring(x, y, .4, 0, 1.3, "reed", n=12) for x, y in ((12.0, 10.8), (12.9, 11.0), (13.8, 10.8), (12.5, 10.0))]; p.rect(3.4, 5.6, .5, .4, 0, .5, "goods")
    p.label("soaking pools", 5.4, 6.65, 7); p.label("drying racks", 12.4, 7.2, 7); p.label("flax bundles", 13, 9.2, 6.5); p.label("beating stone", 4.4, 2.6, 6.5); p.walk = ((7.4, .3), {"yard": (7.6, 4), "pools": (5.4, 6.2), "racks": (9.6, 4.6), "bundles": (11.0, 10), "stone": (5.2, 4.2)}, [g]); return p


def arbel_spring():
    p = Plan("aspring", "76. Spring basin of Arbel village", "a square basin with steps the whole way round", (0, 0, 8, 7.5)); g = ground(p, .1)
    for i in range(3): p.rect(4, 3.8, 4.4 - .7 * i, 3.8 - .7 * i, -.2 * i, .03 + .004 * i, "low", 2, False)
    p.rect(4, 3.8, 2.3, 1.7, -.9, .05, "water", 2, False); wall(p, (1.6, 6.3), (6.5, 6.2), .5, 1.1); p.rect(7.0, 3.6, .5, 1.8, 0, .42, "trough", 3); p.label("basin", 4, 3.8, 8); p.label("trough", 7.0, 2.4, 6.5); p.fixtures.append(("basinsteps", dict(at=(4, 3.8), w=4.4, d=3.8, n=3))); p.walk = ((4, .6), {"edge": (4, 1.4), "trough": (6.6, 1.9)}, [g]); return p


ALL = [bandits, rebel_caves, armory, mound_a, mound_b, old_gate, gamla_syn, gamla_hall, gamla_press_big, press_small, press_dead, flour_mill, gamla_tower, gamla_square, empty_a, empty_b, empty_c, empty_d, gamla_spring, dolmen_a, dolmen_b, dolmen_c, flaxyard, arbel_spring]
