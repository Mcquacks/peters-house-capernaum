"""Group 10, the rest of the Buildings tab, part 6: the small pieces used everywhere, two or three of each.

Meters, x east, y north. Every shape is our own design; see ../SOURCES.md.
"""
import math

from . import group9 as g9

g1, g4, Plan, rot, wall, posts, jars, box, ground, steps, rocks, ruin = g9.g1, g9.g4, g9.Plan, g9.rot, g9.wall, g9.posts, g9.jars, g9.box, g9.ground, g9.steps, g9.rocks, g9.ruin


def bit(key, title, sub, w, d, f, goal=None, roman=False):
    """One small piece on its own patch; f draws it."""
    def make():
        p = Plan(key, title, sub, (0, 0, w, d)); p.cut = .3; p.roman = roman; g = ground(p, .05); f(p); p.walk = ((.35, .35), {"beside": goal or (w - .4, .4)}, [g]); return p
    make.__name__ = key; return make


def drywall(h, t, bend=0, gap=()): return lambda p: (wall(p, (.06, 2.0), (3.0, 2.0 + bend), t, h, (), (False, False)), wall(p, (3.0, 2.0 + bend), (5.94, 2.0), t, h, gap, (False, False)))
def gate(kind):
    def f(p):
        wall(p, (0, 2), (1.9, 2), .5, 1.1, (), (False, False)); wall(p, (4.1, 2), (6, 2), .5, 1.1, (), (False, False))
        if kind == 1: posts(p, [(2.05, 2), (3.95, 2)], 1.4, .09); p.rect(3.0, 2, 1.7, .1, .15, 1.15, "wood", 0)
        elif kind == 2: [p.rect(x, 2, .45, .5, 0, 1.5, "stone") for x in (1.95, 4.05)]; [p.rect(3, 2, 2.4, .1, z, z + .1, "wood", 0) for z in (.4, .75, 1.1)]
        else: posts(p, [(2.05, 2)], 1.3, .09); p.rect(2.9, 2.0, 1.8, .4, 0, .9, "thorn", 6)
    return f
def trough(L, w, col, two=False): return lambda p: (p.rect(2, 1.9, L, w, 0, .5, col, 3), p.rect(2, 1.9, L - .24, w - .22, .15, .51, "water", 3, False), p.rect(2, 1.2, .5, .4, 0, .2, "block") if two else None)
def awning(col, n, h): return lambda p: (posts(p, [(1, 1), (4, 1), (4, 3.4), (1, 3.4)][:4] if n == 4 else [(1, 1), (4, 1)], h, .06), wall(p, (.5, 3.7), (4.5, 3.7), .5, 2.7, (), (False, False)) if n == 2 else None, p.poly([(.7, .7), (4.3, .7), (4.3, 3.7), (.7, 3.7)], h, h + .1, col, False))
def rail(kind): return lambda p: (posts(p, [(1, 1.8), (4, 1.8)] + ([(2.5, 1.8)] if kind == 1 else []), 1.1, .07), p.rect(2.5, 1.8, 3.2, .1, .95, 1.05, "wood")) if kind < 3 else (wall(p, (.4, 1.9), (4.6, 1.9), .5, 1.3, (), (False, False)), p.fixtures.append(("rings", dict(line=((.8, 1.6), (4.2, 1.6)), n=3))))
def heap(col, r, h, kind, seed): return lambda p: (p.ring(2, 2, r, 0, h, col, True, 16, .1, seed), p.fixtures.append(("heap", dict(at=(2, 2), r=r, h=h, kind=kind))))
def logs(L, w, h, kind): return lambda p: (p.rect(2, 2, L, w, 0, h, "wood", 2), p.fixtures.append(("woodpile", dict(at=(2, 2), l=L, w=w, h=h, kind=kind))))
def bench(kind): return lambda p: ([p.rect(x, 1.8, .4, .42, 0, .34, "block") for x in (1.1, 2.9)], p.rect(2, 1.8, 2.3, .48, .34, .46, "stone", 1)) if kind == 1 else (p.rect(2, 1.8, 2.2, .5, 0, .44, "bench", -1) if kind == 2 else p.ring(2, 1.8, .5, 0, .45, "rock", True, 12, .1, 4))
def drain(kind): return lambda p: (p.poly([(0, 1.7), (5, 1.7), (5, 2.2), (0, 2.2)], -.3, .02, "hole", False), [p.rect(.35 + .7 * i, 1.95, .62, .85, 0, .1, "low", 0, False) for i in range(7) if kind == 2 or i in (0, 1, 5)])
def stair(n, w, side): return lambda p: (steps(p, 2 - w / 2, 1.2, 2 + w / 2, 1.2 + .32 * n, n, 0, .19 * n), wall(p, (2 - w / 2 - .25, 1.1), (2 - w / 2 - .25, 1.2 + .32 * n), .4, .19 * n + .2, (), (False, False)) if side else None)
def marker(w, d, h, t, col): return lambda p: (p.rect(1.5, 1.5, w, d, 0, h, col, t), rocks(p, (2.1, 1.7, .15), (1.0, 1.2, .13)))
def cairn(r, h, seed): return lambda p: (p.ring(1.5, 1.5, r, 0, h, "rock", True, 12, .12, seed), p.fixtures.append(("cairn", dict(at=(1.5, 1.5), r=r, h=h))))


def latrine():
    p = Plan("latrine", "88. Public latrine", "a bench of twelve seats over a running drain, 6.5 x 5 m. Tiberias", (-.8, -1.8, 7.4, 6)); p.cut = 1.5; p.roman = True; g = ground(p); wall(p, (.3, .3), (6.3, .3), .6, 3.0, [(.8, 1.7)]); wall(p, (6.3, .3), (6.3, 5.1), .6, 3.0); wall(p, (6.3, 5.1), (.3, 5.1), .6, 3.0); wall(p, (.3, 5.1), (.3, .3), .6, 3.0)
    p.rect(3.3, 4.5, 5.4, .6, 0, .45, "stone"); p.rect(5.7, 2.4, .6, 3.6, 0, .45, "stone"); [p.ring(1.1 + .62 * i, 4.5, .11, .4, .46, "hole", False, 12) for i in range(7)]; [p.ring(5.7, 1.0 + .62 * i, .11, .4, .46, "hole", False, 12) for i in range(5)]; p.poly([(.6, 3.7), (4.9, 3.7), (4.9, .6), (5.15, .6), (5.15, 3.95), (.6, 3.95)], -.08, .02, "water", False); p.rect(2.0, 2.2, .7, .7, 0, .8, "stone"); p.label("basin", 2.0, 1.5, 6.5); p.label("seats", 3.2, 4.95, 6); p.walk = ((1.5, -1.3), {"inside": (3.2, 2.4), "seats": (3, 3.4)}, [g]); return p


ALL = [
    bit("wall1", "77a. Dry stone wall", "fieldstones, 1.1 m high, 6 m long", 6, 4, drywall(1.1, .55, .1), (5.6, .5)), bit("wall2", "77b. Low terrace wall", "60 cm, wider and bent", 6, 4, drywall(.6, .7, -.35), (5.6, .5)), bit("wall3", "77c. Broken wall", "with a gap where stones have fallen", 6, 4, lambda p: (ruin(p, [(0, 2.0), (2.7, 2.1)], .55, 3, .5, 1.1), ruin(p, [(3.7, 2.1), (5.95, 2.0)], .55, 4, .5, 1.1), rocks(p, (3.1, 1.3, .2), (3.4, 2.8, .17))), (5.6, 3.4)),
    bit("gate_a", "78a. Field gate", "a wooden leaf between two posts", 6, 4, gate(1), (5.6, .5)), bit("gate_b", "78b. Bar gate", "three poles slid into stone uprights", 6, 4, gate(2), (5.6, .5)), bit("gate_c", "78c. Thorn gate", "a bush dragged across", 6, 4, gate(3), (5.6, .5)),
    bit("trough1", "79a. Stone trough", "one hollowed basalt block, 1.6 m", 4, 3.4, trough(1.6, .6, "block")), bit("trough2", "79b. Long trough", "2.6 m, for a flock", 4, 3.4, trough(2.6, .6, "stone", True)), bit("trough3", "79c. Wooden trough", "a hollowed log", 4, 3.4, trough(1.8, .45, "wood")),
    bit("shade1", "80a. Cloth awning", "four poles", 5, 4.4, awning("cloth", 4, 2.2)), bit("shade2", "80b. Reed shade", "four poles, a flat reed roof", 5, 4.4, awning("reed", 4, 2.3)), bit("shade3", "80c. Awning from a wall", "two poles, tied to the wall behind", 5, 4.4, awning("cloth", 2, 2.2)),
    bit("rail1", "81a. Hitching rail", "three posts", 5, 3.4, rail(1)), bit("rail2", "81b. Short rail", "two posts", 5, 3.4, rail(2)), bit("rail3", "81c. Tying stones", "holes through stones set in a wall", 5, 3.4, rail(3)),
    bit("rubbish1", "82a. Rubbish heap", "broken pots, ash and bones", 4, 4, heap("ash", 1.3, .6, "rubbish", 2)), bit("rubbish2", "82b. Pot heap", "mostly broken jars", 4, 4, heap("goods", 1.0, .5, "sherds", 5)),
    bit("wood1", "83a. Woodpile", "split logs, stacked", 4, 3.6, logs(2.2, .7, 1.0, "split")), bit("wood2", "83b. Brushwood", "bundles of twigs for ovens", 4, 3.6, logs(1.8, 1.0, .8, "brush")), bit("wood3", "83c. Timber", "long poles on the ground", 4, 3.6, logs(3.2, .8, .4, "poles")),
    bit("dung1", "84a. Dung heap", "fresh, by a stable", 4, 4, heap("earth", 1.2, .6, "dung", 7)), bit("dung2", "84b. Dung cakes", "dried for fuel, stacked", 4, 4, heap("earth", .7, .8, "cakes", 8)),
    bit("bench1", "85a. Slab bench", "a long stone on two blocks", 4, 3.2, bench(1)), bit("bench2", "85b. Built bench", "fieldstone and mud plaster", 4, 3.2, bench(2)), bit("bench3", "85c. Sitting stone", "one flat boulder", 4, 3.2, bench(3)),
    bit("drain1", "86a. Open drain", "a street gutter with a few slabs left", 5, 3.4, drain(1), (4.6, .5)), bit("drain2", "86b. Covered drain", "slabs the whole way", 5, 3.4, drain(2), (4.6, .5)),
    bit("steps1", "86c. Four steps", "for a sloping lane, 1.6 m wide", 4, 4, stair(4, 1.6, False), (3.6, .5)), bit("steps2", "86d. Seven steps", "with a low side wall", 4, 4.4, stair(7, 1.2, True), (3.6, .5)), bit("steps3", "86e. Two wide steps", "2.6 m wide", 4, 3.4, stair(2, 2.6, False), (3.6, .5)),
    bit("mark1", "87a. Boundary stone", "a rough upright, 70 cm", 3, 3, marker(.35, .25, .7, 8, "rock")), bit("mark2", "87b. Squared marker", "a cut stone, 90 cm, by the roads of the towns", 3, 3, marker(.4, .3, .9, 0, "stone")),
    bit("cairn1", "87c. Cairn", "stones piled by travelers, 80 cm", 3, 3, cairn(.6, .8, 3)), bit("cairn2", "87d. Tall cairn", "1.4 m, seen from far off", 3, 3, cairn(.75, 1.4, 6)), latrine]
