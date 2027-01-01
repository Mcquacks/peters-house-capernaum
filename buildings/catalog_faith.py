"""Group 7 of the plans: inns, synagogues, ritual baths and graves."""

import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .catalog import DEFAULT, k_heap, k_pave, k_skip
from .catalog_farm import LIME, PAINTED, tall
from .catalog_kit import WORK, arch, boards, cave, column, cutrock, guard, house, k_block, k_low, leaves, limeblocks, pile, put, rock_of, slab_roof
from .catalog_water import sunk
from .catalog_work import ROMAN, item, weeds
from .masonry import orient, polys, prism

FIELD = dict(style="field", name="wall")
SQUARED = dict(style="squared", name="wall")


# ---------------------------------------------------------------- 47. inns

def k_upper(b, s):
    """A yard on a higher level, held by a wall along its low side."""
    k_pave(b, s, size=0.6)
    E = [(11.25, 6.5), (11.25, 11.95), (11.25, 15.05), (11.4, 25.5)]
    for p, q in ((E[0], E[1]), (E[2], E[3])):
        b.lay([(LineString([p, q]).buffer(0.24, cap_style="flat"), 0, 2.05)], style="dry", cap=0.45, name="yard wall")


def k_beds(b, s):
    """A sleeping mat, or a low bed, with its cover."""
    P.bed(b.m["wood"], (s.x, s.y), s.d, s.w, s.turn - 90, b.rng, 0.4) if s.z1 > 0.3 else put(b, (s.x, s.y, "bed_mat_a", s.turn, 1, s.z0), (s.x, s.y, "blanket_b", s.turn, 1, s.z0 + 0.06))
    if s.z1 > 0.3:
        b.hit(s.q, 0, s.z1, "bed")


def inn1_more(b):
    U, H = 1.4, 4.2
    b.floors = (U,)
    b.lift(2.8, 2.9)
    for y in (4.7, 15.7, 17.95, 20.85, 23.55):                             # doors off the upper yard
        b.door((5.95, y), head=U + 1.95, leaf=(0, 80) if y > 15 else None)
    b.door((8.7, 6.2), head=U + 1.95)
    b.door((13.1, 6.2), leaf=(0, 90))
    b.door((18.1, 6.3), leaf=(0, 90))
    b.door((16.6, 16.3), head=2.1)
    b.door((18.3, 25.9), head=2.45, beam=0.3)
    leaves(b, (19.4, 25.75), (17.2, 25.7), 2.4, -92)
    for y in (4.4, 8.6):                                                   # arches carry the wide roof
        arch(b, (1.2, y), (5.05, y), U + 1.05, H, 0.55, rise=1.25, ring=0.34)
    b.roof(H, rooms_in=[(-0.1, -0.1), (11.65, -0.1), (11.65, 6.55), (6.25, 6.55), (6.25, 26.3), (-0.1, 26.3)], landing=([(6.15, 24.08), (6.75, 24.08), (6.75, 25.82), (6.15, 25.82)], ((6.75, 24.08), (6.75, 25.82))),
           spouts=[((0.0, 7.0), (-0.45, 7.0)), ((0.0, 18.0), (-0.45, 18.0)), ((9.0, 0.1), (9.0, -0.35))])
    b.roof(2.9, rooms_in=[(11.0, -0.1), (22.5, -0.1), (22.5, 18.72), (16.3, 18.72), (16.3, 6.6), (11.0, 6.6)], spouts=[((22.35, 4.0), (22.8, 4.0)), ((22.3, 13.0), (22.75, 13.0)), ((13.8, 6.5), (13.8, 6.95))])
    for x, y, t, z in ((0.32, 2.4, 90, U), (0.32, 6.5, 90, U), (0.33, 10.6, 90, U), (0.34, 14.7, 90, U), (0.34, 17.8, 90, U), (0.34, 20.9, 90, U), (0.34, 24.2, 90, U), (8.6, 0.35, 0, U), (13.0, 0.36, 0, 0), (18.4, 0.38, 0, 0), (22.05, 3.4, 90, 0), (22.0, 9.4, 90, 0), (22.0, 14.8, 90, 0)):
        b.window(x, y, t, 0.34, z + 1.7, 0.44)
    r = b.rng
    for i in range(4):
        y = 14.7 + 3.1 * i
        for x in (1.5, 3.3):
            put(b, (x, y - 0.6, "bed_mat_a", 90, 1, U + 0.02), (x, y - 0.6, r.choice(("blanket_a", "blanket_b", "blanket_c")), 90, 1, U + 0.07))
        put(b, (4.8, y + 0.9, "jug", 0, 1, U + 0.02), (5.2, y - 1.0, "sandals", 30, 1, U + 0.02), (0.95, y + 0.9, "oil_lamp" if False else "cup_a", 0, 1, U + 0.02))
    for x, y in ((3.1, 2.6), (3.1, 6.5), (3.1, 10.8)):
        put(b, (x, y, "eating_mat", 0, 1, U + 0.02), (x - 0.4, y, "bowl_wide", 0, 1, U + 0.03), (x + 0.3, y + 0.2, "bowl_a", 0, 1, U + 0.03), (x + 0.5, y - 0.2, "cup_a", 0, 1, U + 0.03), (x, y - 0.3, "jug", 0, 1, U + 0.03))
    put(b, (10.6, 1.0, "jar_a", 0, 1, U), (10.6, 1.6, "jar_a", 0, 1, U), (6.9, 5.4, "firewood", 0, 1, U), (9.4, 1.0, "quern_new", 0, 1, U), (7.2, 3.6, "pot_b", 0, 1, U), (15.4, 1.2, "chest"), (15.6, 3.6, "stool"), (15.2, 5.4, "table"), (18.0, 17.6, "straw_heap_low"), (17.4, 7.0, "pack_saddle"), (12.4, 19.0, "yoke"), (20.6, 24.8, "straw_heap"), (15.4, 24.8, "manger"), (12.4, 8.0, "water_trough"))


from .catalog_town import k_steps as _steps  # noqa: E402

INN = dict(WORK, reed=DEFAULT["reed"], goods=DEFAULT["goods"], pave=DEFAULT["pave"], cloth=k_beds, fire=lambda b, s: (P.oven(b.m["fittings"], (s.x, s.y, s.z0), s.r, s.z1 - s.z0, b.rng), b.hit(s.q, s.z0, s.z1, "oven")))
item("inn1", inn1_more, default=INN, masonry=FIELD, what=[(6.6, 13.2, "upper@pave")], goals={"upper yard": (8.8, 19.0, 1.4), "common room": (3.2, 6.6, 1.4), "guest room": (3.2, 17.9, 1.4), "kitchen": (8.6, 3.4, 1.4), "roof": (3.2, 18, 4.45)},
     views=[((31, 40, 13), (11, 13, 1), 24), ((18.6, 23.4, 1.8), (9.5, 11, 1.6), 18), ((3.2, 12.0, 3.0), (3.0, 3.0, 2.6), 16, 120), ((21.0, 7.0, 1.7), (18.0, 16.4, 0.8), 16, 90), ((8.6, 23.6, 3.1), (9.6, 8.4, 1.8), 18)])


def inn2_more(b):
    H = 5.9
    from .catalog_kit import handrail2
    F = [((8.8, 0.3), 2.6, None), ((2.65, 0.3), 2.3, None), ((6.4, 6.2), 2.1, None), ((3.9, 9.0), 2.1, (0, 90)), ((1.35, 4.8), 2.1, None), ((11.4, 3.1), 2.1, (0, 90)), ((11.4, 6.9), 2.1, (0, 90)), ((4.6, 15.5), 2.3, None)]
    for at, head, leaf in F:
        b.door(at, head=head, beam=0.3, leaf=leaf)
    leaves(b, (7.6, 0.55), (10.0, 0.55), 2.5, 92)
    b.walls.append((box(6.15, 8.75, 11.65, 9.25), 3.0, H))                 # the upper wall across the gate passage
    b.walls.append((box(6.1, 8.75, 11.7, 9.25), 2.7, 3.0))
    P.plank(b.m["wood"], (6.2, 9.0, 2.62), (11.6, 9.0, 2.62), 0.4, 0.22, b.rng, P.WOOD, "timber", ease=0.02)
    b.hit(box(6.4, 8.8, 11.4, 9.2), 2.5, 2.74, "beam")
    up = [box(12.9, 8.6, 13.8, 9.4), box(8.4, 8.6, 9.3, 9.4), box(3.0, 8.6, 3.9, 9.4), box(13.0, 4.5, 13.9, 5.1), box(2.2, 4.5, 3.1, 5.1), box(6.1, 2.0, 6.7, 2.9)]
    for q in up:                                                           # doors of the upper rooms
        x0, y0, x1, y1 = q.bounds
        b.openings.append((q, 3.0, 5.0))
        wide = q.buffer(0.22, join_style="mitre").intersection(unary_union([k[0] for k in b.walls if k[2] > 5]))
        b.openings.append((wide.buffer(0.001), 5.0, 5.2))
        long = (x1 - x0) > (y1 - y0) or x1 - x0 > 0.7
        a, c = ((x0 - 0.2, (y0 + y1) / 2), (x1 + 0.2, (y0 + y1) / 2)) if long else (((x0 + x1) / 2, y0 - 0.2), ((x0 + x1) / 2, y1 + 0.2))
        P.plank(b.m["wood"], (*a, 5.1), (*c, 5.1), 0.56, 0.18, b.rng, P.WOOD, "timber")
        b.hit(wide, 5.0, 5.2, "lintel")
    for q in (box(0.6, 0.6, 6.15, 4.55), box(0.6, 5.05, 6.15, 8.75), box(6.65, 0.6, 11.15, 9.25), box(11.65, 0.6, 15.8, 4.55), box(11.65, 5.05, 15.8, 8.75)):
        P.beams(b.m["wood"], q.buffer(0.12, join_style="mitre"), 2.92, b.rng, 0.7, 0.16)
        boards(b, q.buffer(0.02), 3.0, along=(1, 0), t=0.06, w=0.24, name="upper floor")
    gal = unary_union([box(0.6, 9.25, 15.8, 10.0), box(6.3, 9.25, 11.5, 12.6)])
    boards(b, gal, 3.0, along=(0, 1), t=0.06, w=0.24, name="gallery")
    for y in (9.6, 12.4):
        P.bar(b.m["wood"], [(6.3, y, 2.84), (11.5, y, 2.84)], 0.09, b.rng, P.WOOD, "timber", 10)
    for x in np.arange(0.9, 15.8, 1.3):
        P.bar(b.m["wood"], [(x, 9.0, 2.84), (x, 9.98, 2.84)], 0.07, b.rng, P.WOOD, "timber", 9)
    guard(b, [(0.62, 9.98), (6.32, 9.98), (6.32, 12.58), (11.48, 12.58), (11.48, 9.98), (14.75, 9.98)], 3.0)
    handrail2(b, (14.78, 15.0), (14.78, 10.0), 0.25, 3.0)
    b.roof(H, rooms_in=[(-0.1, -0.1), (16.5, -0.1), (16.5, 9.3), (-0.1, 9.3)], straight=True, spouts=[((4.0, 0.0), (4.0, -0.45)), ((12.4, 0.0), (12.4, -0.45))])
    slab_roof(b, box(0.55, 13.15, 4.9, 17.75), 3.0, 3.3)
    b.coat(box(-1, -1, 17, 19).difference(box(0.45, 0.45, 15.95, 17.85)), tall(LIME, H))
    b.coat(box(0.45, 0.45, 15.95, 9.0), [(0.0, 0.6, *PAINTED[0][2:]), (0.6, 2.8, *PAINTED[1][2:]), (3.0, 3.5, *PAINTED[0][2:]), (3.5, H, *PAINTED[1][2:])])
    b.coat(box(0.45, 9.0, 15.95, 9.4), tall(LIME, H))
    for x, y, t, z in ((3.2, 0.3, 0, 4.2), (8.8, 0.3, 0, 4.2), (13.8, 0.3, 0, 4.2), (16.1, 2.4, 90, 4.2), (16.1, 6.9, 90, 4.2), (0.3, 2.6, 90, 4.2), (0.3, 6.9, 90, 4.2), (13.8, 0.3, 0, 1.8), (16.1, 6.9, 90, 1.8), (0.3, 6.6, 90, 1.8), (0.3, 2.6, 90, 1.8)):
        b.roman_window(x, y, t, 0.6, z, 0.9, bars=3)
    for x, y in ((12.6, 2.4), (14.6, 2.4), (13.0, 7.4), (14.8, 6.6), (7.6, 3.0), (10.2, 3.0), (1.5, 2.6), (3.6, 2.6), (1.6, 7.2), (5.0, 7.0)):
        put(b, (x, y, "bed_mat_a", 90, 1, 3.0), (x, y, ("blanket_a", "blanket_b", "blanket_c")[int(x) % 3], 90, 1, 3.05))
    put(b, (3.2, 3.9, "table"), (2.2, 3.4, "stool"), (4.3, 3.6, "stool"), (5.7, 6.0, "jar_a"), (5.7, 6.7, "jar_a"), (2.4, 8.3, "firewood"), (5.4, 8.3, "kitchen_stone"), (13.0, 1.2, "chest"), (12.4, 8.2, "sack_big"), (13.2, 8.2, "sack_b"), (1.8, 17.2, "straw_heap_low"), (10.4, 17.2, "straw_heap"), (7.0, 17.0, "pack_saddle"), (7.4, 1.4, "jar_c"))


item("inn2", inn2_more, default=dict(INN, wood=lambda b, s: k_skip(b, s) if s.z0 > 2 else WORK["wood"](b, s)), roman=True, what=[(2.3, 1.2, "bar@stone"), (4.6, 1.9, "bar@stone")], goals={"gallery": (8.8, 11.4, 3.0), "upper room": (13.4, 7.4, 3.0), "front room": (13.4, 1.6, 3.0), "over the gate": (8.8, 7.0, 3.0), "over the wine room": (3.0, 1.6, 3.0)},
     views=[((-7, -11, 6), (8, 7, 2.4), 24), ((9.6, 17.0, 1.7), (9, 6, 2.8), 17), ((3.4, 4.3, 1.7), (3.0, 0.9, 1.0), 15, 90), ((15.4, 16.0, 6.0), (6, 9, 2.6), 20), ((12.2, 8.3, 4.6), (15.2, 5.4, 3.4), 15, 70)])


def inn3_more(b):
    H = 3.2
    b.door((13.7, 0.3), head=2.7, beam=0.3)
    leaves(b, (12.2, 0.55), (15.2, 0.55), 2.65, 92)
    for y in (2.1, 6.5, 10.9, 15.3, 19.5, 23.5):
        b.door((5.2, y), head=2.1, beam=0.3, leaf=(0, 60))
    for y in (2.3, 7.7, 12.5, 16.7, 22.1):
        b.door((22.8, y), head=2.1, beam=0.3, leaf=(0, 88) if y not in (2.3, 22.1) else None)
    for x0, x1, s in ((-0.1, 5.48, 0.0), (22.52, 28.1, 28.0)):
        b.roof(H, rooms_in=box(x0, -0.1, x1, 26.3).exterior.coords, straight=True, spouts=[((s, y), (s + (-0.45 if s < 1 else 0.45), y)) for y in (5.6, 20.0)])
    for x, y, t in ((25.2, 0.3, 0), (27.7, 8.0, 90), (27.7, 14.0, 90), (27.7, 18.2, 90), (27.7, 23.6, 90), (25.2, 25.9, 0), (22.8, 24.2, 90)):
        b.roman_window(x, y, t, 0.6, 1.8, 0.9, bars=3)
    for y in (2.6, 6.8, 11.2, 15.6, 19.8, 24.0):
        b.roman_window(0.3, y, 90, 0.4, 2.1, 0.3, bars=2)
    b.coat(box(-1, -2, 29, 28).difference(box(0.45, 0.45, 27.55, 25.75)), tall(LIME, H))
    b.coat(box(22.8, 0.4, 27.5, 25.8), tall(PAINTED, H))
    put(b, (26.9, 3.6, "jar_a"), (26.9, 4.2, "jar_a"), (24.0, 4.9, "firewood"), (23.8, 1.0, "table"), (24.2, 6.4, "chest"), (24.6, 9.6, "table"), (25.4, 9.3, "stool"), (24.6, 13.6, "jug"), (24.8, 17.8, "chest"), (25.4, 21.0, "table"), (25.4, 23.6, "table"), (24.4, 23.2, "stool"), (26.2, 21.4, "stool"),
        (11.0, 6.0, "pannier"), (11.6, 6.8, "pannier"), (17.0, 17.0, "pack_saddle"), (20.4, 18.2, "sack_big"), (20.9, 17.6, "sack_b"), (8.0, 23.0, "straw_heap_low"), (20.2, 23.0, "straw_heap"), (6.2, 1.2, "winnowing_shovel"), (16.6, 13.2, "bucket"))
    for i in range(6):
        put(b, (3.4, 1.5 + 4.25 * i, ("jar_a", "sack_big", "wool_basket", "chest", "sack_b", "jar_a")[i]), (3.9, 3.6 + 4.2 * i, ("jar_a", "sack_b", "carry_basket", "jar_c", "sack", "jar_a")[i]))


item("inn3", inn3_more, default=INN, roman=True, views=[((-9, -13, 11), (14, 12, 0.6), 24), ((13.6, 2.0, 1.75), (15, 22, 1.4), 18), ((6.4, 24.2, 1.7), (19, 21, 1.0), 18), ((23.2, 21.0, 1.7), (27, 24.6, 0.9), 15, 90)])


def wine4_more(b):
    house(b, 3.0, [(3.6, 0.3), (5.6, 8.0, (0, 95)), (4.45, 5.2)], [(5.6, 3.8, 90), (0.3, 7.0, 90), (0.3, 3.6, 90)], True, spouts=[((1.0, 0.0), (1.0, -0.45))], coat=3.0)
    f = b.m["fittings"]
    for i, (x, y) in enumerate(((2.62, 7.5), (2.7, 7.38), (3.2, 7.2))):    # dice and their cup
        prism(f, Polygon(b._rect(x, y, 0.028, 0.028, 30 * i)), 0.7, 0.728, "chalkstone", (0.6, 0.56, 0.45), ease=0.003)
    from .catalog_town import coins
    coins(b, 3.35, 7.55, 0.7, 16)
    put(b, (3.1, 7.7, "cup_b", 0, 1, 0.7), (2.45, 7.2, "cup_a", 0, 1, 0.7), (1.0, 9.0, "jar_a"), (5.0, 5.9, "jar_c"))


item("wine4", wine4_more, roman=True, what=[(1.75, 1.35, "jarcounter@stone"), (.95, 2.7, "bar@stone"), *[(4.95, 2.6 + .55 * i, "jarstand@goods") for i in range(4)]], views=[((-3.4, -6.6, 3.0), (3, 3, 1.3), 24), ((4.6, 4.7, 1.7), (1.4, 1.4, 0.9), 15, 90), ((5.0, 8.9, 1.7), (2.2, 6.6, 0.6), 15, 70)])


# ----------------------------------------------------------- 48, 49. synagogues

def hallcol(top, mat="basalt_worn"):
    """The columns of a hall, up to the girders under its roof."""
    def f(b, s):
        if s.z1 < 2.2 or (s.n <= 16 and s.r > 0.6):
            return WORK["stone"](b, s)
        if s.n <= 4:                                                       # a square pillar
            limeblocks(b, s.q.buffer(0.07, join_style="mitre"), 0, 0.25, mat)
            for i in range(4):
                a, c = 0.25 + (top - 0.5) * i / 4, 0.25 + (top - 0.5) * (i + 1) / 4
                limeblocks(b, s.q, a, c, mat, w=2)
            return limeblocks(b, s.q.buffer(0.09, join_style="mitre"), top - 0.25, top, mat)
        if s.n > 16:                                                       # heart-shaped, at the corners
            q = orient(s.q)
            m = b.m["stone"]
            prism(m, q.buffer(0.09), -0.1, 0.16, mat, ease=0.02)
            prism(m, q.buffer(0.05), 0.16, 0.26, mat, ease=0.025)
            n = 4
            for i in range(n):
                prism(m, q.buffer(-0.012 * i), 0.26 + (top - 0.5) * i / n, 0.26 + (top - 0.5) * (i + 1) / n, mat, (0.5 * b.rng.uniform(0.93, 1.07),) * 3, ease=0.01)
            prism(m, q.buffer(0.05), top - 0.25, top - 0.12, mat, ease=0.03)
            prism(m, q.buffer(0.1), top - 0.12, top, mat, ease=0.012)
            return b.hit(q.buffer(0.06), 0, top, "column")
        column(b, s.x, s.y, s.r, 0, min(top, s.z1) if s.x > 20.5 and top < 5 else top, mat)
    return f


def girders(b, lines, z, d=0.3):
    """Squared beams from column to column and into the walls."""
    for a, c in lines:
        P.plank(b.m["wood"], (*a, z + d / 2), (*c, z + d / 2), 0.3, d, b.rng, P.WOOD, "timber", ease=0.025)
        b.hit(LineString([a, c]).buffer(0.15, cap_style="flat"), z, z + d, "girder")


def k_sbench(b, s):
    """One of the stepped benches round a hall: long smooth stones."""
    limeblocks(b, s.q, max(0, s.z0), s.z1, "basalt_worn", 1.05)


def k_whitebench(b, s):
    limeblocks(b, s.q, max(0, s.z0), s.z1, "limestone", 1.0)


def synhall_more(b):
    b.door((19.75, 11.3), head=2.4, beam=0.35)
    leaves(b, (19.35, 10.55), (19.35, 12.05), 2.35, -93)
    b.door((6.4, 20.8), head=3.3)                                          # a back door onto the top bench, with steps outside
    g = min(b.p.gaps, key=lambda g: math.dist(np.mean(g[0], 0), (6.4, 20.8)))
    b.walls.append((Polygon(g[0]).buffer(0.02), 0, 1.26))
    b.lay([(box(5.75, 21.3 + 0.36 * i, 7.0, 21.66 + 0.36 * i), 0, 0.95 - 0.32 * i) for i in range(3)], style="squared", cap=0.4, name="steps")
    top = 4.62
    girders(b, [((4.9, y), (19.7, y + 0.1)) for y in (5.9, 9.6, 13.3, 16.9)] + [((9.2, 5.9), (9.4, 16.9)), ((16.2, 5.9), (16.4, 16.9))], top - 0.02, 0.32)
    b.roof(5.0, spouts=[((8.0, 1.9), (8.0, 1.45)), ((16.0, 2.0), (16.0, 1.6)), ((8.0, 21.2), (8.0, 21.65)), ((16.0, 21.1), (16.0, 21.5))])
    for x, y, t in ((4.68, 7.7, 90), (4.75, 11.5, 90), (4.8, 15.2, 90), (19.7, 6.2, 90), (19.8, 16.4, 90), (9.0, 2.3, 0), (15.4, 2.5, 0), (12.6, 20.75, 0), (17.0, 20.65, 0)):
        b.window(x, y, t, 0.6, 3.1, 0.75, deep=1.2)
    b.coat(box(5.0, 2.6, 19.45, 20.4), [(1.2, 5.0, *PAINTED[1][2:])])
    slab_roof(b, box(20.3, 9.4, 22.5, 13.3), 3.0, 3.34, edge=False)
    P.plank(b.m["wood"], (22.0, 9.4, 2.98), (22.15, 13.2, 2.98), 0.3, 0.24, b.rng, P.WOOD, "timber")
    put(b, (12.4, 6.6, "stool"), (6.0, 21.8, "jar_a"))
    lectern(b, 12.5, 7.6)


def lectern(b, x, y, z0=0.0, turn=0):
    """A stand for reading a scroll, with one open on it."""
    f = P.frame((x, y), turn)
    for u in (-0.36, 0.36):
        P.plank(b.m["wood"], f(u, 0, z0), f(u, 0, z0 + 0.95), 0.3, 0.05, b.rng, P.WOOD, "timber", up=f(1, 0) - f(0, 0))
    P.plank(b.m["wood"], f(-0.46, 0, z0 + 0.98), f(0.46, 0, z0 + 0.98), 0.46, 0.045, b.rng, P.WOOD, "timber")
    for u in (-0.2, 0.2):
        P.bar(b.m["fittings"], [f(u, -0.17, z0 + 1.045), f(u, 0.17, z0 + 1.045)], 0.036, b.rng, (0.55, 0.45, 0.3), "linen_undyed", 12)
        P.bar(b.m["wood"], [f(u, -0.22, z0 + 1.045), f(u, 0.22, z0 + 1.045)], 0.01, b.rng, P.WOOD, "wood", 6)
    P.plank(b.m["fittings"], f(-0.2, 0, z0 + 1.013), f(0.2, 0, z0 + 1.013), 0.3, 0.006, b.rng, (0.58, 0.48, 0.33), "linen_undyed")
    b.hit(Polygon([f(u, v)[:2] for u, v in ((-0.46, -0.23), (0.46, -0.23), (0.46, 0.23), (-0.46, 0.23))]), z0, z0 + 1.05, "reading stand")


SYN = dict(WORK, bench=k_sbench)
item("synhall", synhall_more, default=dict(SYN, stone=hallcol(4.62), low=k_low), what=[(22.0, 9.9, "porchcol@stone"), (22.1, 12.7, "porchcol@stone"), (21.4, 11.3, "platform@low")], masonry=dict(style="squared", name="wall", cap=0.7), tall=1.8,
     views=[((33, -8, 9), (13, 11, 2), 24), ((18.4, 9.6, 1.75), (7.0, 14.6, 2.1), 16, 200), ((10.8, 19.0, 2.4), (15.0, 4.0, 1.8), 15, 200), ((26, 13.5, 1.7), (20, 11, 1.6), 22)])


def k_platform(b, s):
    """A low platform of paving."""
    b.lay([(s.q, 0, s.z1 - 0.06)], style="squared", cap="none", name="platform")
    b.mason.pave(b.m["stone"], s.q.buffer(0.02), s.z1, 0.6, "basalt_worn", 0.1, 0.012, 0.012)
    b.hit(s.q, 0, s.z1, "platform")


def k_porchcol(b, s):
    column(b, s.x, s.y, s.r, 0, 2.86)


def mosaic(b, x0, y0, x1, y1, w=0.42):
    """A border of small stones: white, with black lines and a red key pattern."""
    f = b.m["fittings"]
    q = box(x0, y0, x1, y1)
    prism(f, q.difference(q.buffer(-w, join_style="mitre")), -0.03, 0.006, "chalkstone", (0.55, 0.52, 0.46))
    ln = lambda d, t, c: prism(f, q.buffer(-d, join_style="mitre").difference(q.buffer(-d - t, join_style="mitre")), -0.03, 0.008, "chalkstone", c)
    ln(0.03, 0.035, (0.05, 0.05, 0.055))
    ln(w - 0.07, 0.035, (0.05, 0.05, 0.055))
    k = 0.056                                                              # the key: seven small lines to a turn
    key = [(0, 0), (4, 0), (4, 3), (2, 3), (2, 2), (3, 2), (3, 1), (1, 1), (1, 4), (5, 4), (5, 0), (6, 0)]
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, c = np.array(a, float), np.array(c, float)
        u = (c - a) / np.linalg.norm(c - a)
        v = np.array([-u[1], u[0]])
        L = np.linalg.norm(c - a) - 2 * w
        n = int(L / (6 * k))
        s = L / (n * 6 * k)
        pts = [a + u * (w + (i * 6 + px) * k * s) + v * (0.1 + py * k) for i in range(n) for px, py in key]
        prism(f, LineString(pts).buffer(k * 0.36, cap_style="square", join_style="mitre"), -0.03, 0.009, "chalkstone", (0.3, 0.07, 0.05))


def f_mosaic(b, rect):
    mosaic(b, *rect)


def k_carved(b, s):
    """The carved stone of Magdala: a block on four feet, with arches on its sides and a rosette on top. Our own simple version."""
    m = b.m["stone"]
    c = (0.52, 0.5, 0.45)
    f = P.frame((s.x, s.y), s.turn)
    for i in (-1, 1):
        for j in (-1, 1):
            P.turned(m, [(0, 0), (0.055, 0), (0.07, 0.05), (0.045, 0.1), (0, 0.1)], f(i * (s.w / 2 - 0.08), j * (s.d / 2 - 0.08))[:2], 14, "limestone", c, b.rng)
    prism(m, s.q, 0.09, 0.38, "limestone", c, ease=0.015)
    for side, L, o in ((0, s.w, s.d / 2), (180, s.w, s.d / 2), (90, s.d, s.w / 2), (270, s.d, s.w / 2)):
        g = P.frame((s.x, s.y), s.turn + side)
        for k in range(3):
            u = (-0.5 + (k + 0.5) / 3) * (L - 0.06)
            r = (L - 0.06) / 6 - 0.012
            P.bar(m, [g(u - r, -o - 0.006, 0.12), g(u - r, -o - 0.006, 0.25), *[g(u - r * math.cos(t), -o - 0.006, 0.25 + r * math.sin(t)) for t in np.linspace(0.3, math.pi - 0.3, 7)], g(u + r, -o - 0.006, 0.25), g(u + r, -o - 0.006, 0.12)], 0.011, b.rng, c, "limestone", 6)
    for i in range(6):
        a = i * math.pi / 3
        P.turned(m, [(0, 0.38), (0.045, 0.385), (0.03, 0.397), (0, 0.4)], (s.x + 0.075 * math.cos(a), s.y + 0.075 * math.sin(a)), 10, "limestone", c, b.rng)
    P.bar(m, [(s.x + 0.16 * math.cos(t), s.y + 0.16 * math.sin(t), 0.385) for t in np.linspace(0, 6.2832, 33)], 0.012, b.rng, c, "limestone", 6)
    b.hit(s.q, 0, 0.4, "carved stone")


def syn2_more(b):
    b.door((5.85, 0.38), head=2.2, beam=0.3)
    leaves(b, (5.2 - 0.0, 0.72), (6.5, 0.72), 2.15, 92) if False else None
    b.door((5.8, -3.4), head=2.1, beam=0.3, leaf=(0, 92))
    girders(b, [((x, 0.4), (x, 11.4)) for x in (3.6, 8.2)], 4.22, 0.32)
    b.roof(4.6, rooms_in=[(-0.1, -0.1), (12, -0.1), (12, 12), (-0.1, 12)], spouts=[((2.0, 0.0), (2.0, -0.45)), ((9.6, 11.8), (9.6, 12.25))])
    b.roof(3.2, rooms_in=[(2.6, -3.8), (9.2, -3.8), (9.2, 0.42), (2.6, 0.45)], spouts=[((8.0, -3.7), (8.0, -4.15))])
    for x, y, t in ((0.35, 3.6, 90), (0.35, 8.2, 90), (11.45, 3.6, 90), (11.45, 8.2, 90), (5.9, 11.45, 0)):
        b.window(x, y, t, 0.5, 3.0, 0.65, deep=1.1)
    b.window(8.8, -1.6, 90, 0.34, 1.7, 0.44)
    b.coat(box(0.6, 0.6, 11.2, 11.2), [(0.8, 1.5, *PAINTED[0][2:]), (1.5, 1.56, *PAINTED[1][2:]), (1.56, 1.6, *PAINTED[0][2:]), (1.6, 4.6, *PAINTED[1][2:])])
    b.coat(box(3.2, -3.2, 8.6, 0.3), tall(PAINTED, 3.2))
    put(b, (4.0, -2.6, "jar_a"), (3.6, -0.6, "sandals"), (3.9, -0.3, "sandals", 20))
    lectern(b, 5.9, 3.2)


item("syn2", syn2_more, default=dict(SYN, stone=hallcol(4.22)), what=[(5.9, 5.8, "carved@block")], masonry=SQUARED, views=[((-7, -11, 6), (6, 4, 1.8), 24), ((5.9, 1.4, 1.75), (6.2, 9.4, 1.2), 14, 130), ((9.8, 9.8, 2.6), (3.6, 3.4, 0.6), 15, 130), ((6.9, 4.9, 1.2), (5.9, 5.8, 0.25), 30, 60)])


def syn3_more(b):
    b.door((6.9, 0.35), head=2.2, beam=0.3, leaf=(0, 92))
    b.door((0.32, 3.15), head=2.0)
    girders(b, [((x, 0.4), (x, 10.3)) for x in (3.4, 7.2)], 3.86, 0.3)
    b.roof(4.2, rooms_in=[(-0.05, -0.1), (11, -0.1), (11, 11), (-0.05, 11)], spouts=[((3.0, 0.0), (3.0, -0.45)), ((8.6, 10.6), (8.6, 11.05))])
    b.roof(3.0, rooms_in=[(-3.3, 0.0), (0.35, 0.0), (0.35, 5.6), (-3.3, 5.6)], spouts=[((-1.4, 0.15), (-1.4, -0.3))])
    for x, y, t in ((0.36, 7.4, 90), (10.35, 3.2, 90), (10.35, 7.4, 90), (5.3, 10.3, 0)):
        b.window(x, y, t, 0.5, 2.7, 0.6, deep=1.0)
    b.window(-2.8, 2.8, 90, 0.34, 1.7, 0.44)
    R, W = PAINTED[0][2:], PAINTED[1][2:]
    ochre = (PAINTED[0][2], (0.5, 0.33, 0.12))
    b.coat(box(0.55, 0.6, 10.1, 10.1), [(0.42, 1.2, *ochre), (1.2, 1.26, *W), (1.26, 1.3, *R), (1.3, 4.2, *W)])
    b.coat(box(-2.6, 0.6, 0.1, 5.0), [(0.0, 0.8, *R), (0.8, 3.0, *W)])
    for i in range(5):                                                     # scrolls in their wrappers on the stone shelf
        P.bar(b.m["fittings"], [(-2.3, 1.7 + 0.5 * i, 0.96), (-2.3, 2.05 + 0.5 * i, 0.96)], 0.06, b.rng, ((0.55, 0.5, 0.42), (0.3, 0.06, 0.05), (0.06, 0.09, 0.2))[i % 3], "linen_undyed", 12)
    put(b, (-0.6, 1.2, "chest"), (-0.7, 4.6, "jar_a"), (-2.3, 1.45, "jar_c", 0, 0.7, 0.9))
    lectern(b, 5.3, 2.6)


item("syn3", syn3_more, default=dict(SYN, stone=hallcol(3.86)), masonry=SQUARED, views=[((14, -9, 6), (4, 5, 1.8), 24), ((7.2, 1.2, 1.75), (4.4, 9.0, 1.3), 14, 130), ((-0.7, 0.9, 1.7), (-2.0, 3.6, 0.9), 15, 60)])


def syn4_more(b):
    b.door((5.9, 0.35), head=2.2, beam=0.3)
    leaves(b, (5.2, 0.72), (6.6, 0.74), 2.15, 92)
    for y in (3.65, 10.25):
        b.door((0.34, y), head=2.0)
    girders(b, [((x, 0.4), (x, 13.2)) for x in (3.4, 8.0)], 4.22, 0.32)
    b.roof(4.6, rooms_in=[(-0.12, -0.1), (12, -0.1), (12, 14), (-0.12, 14)], spouts=[((2.2, 0.0), (2.2, -0.45)), ((9.4, 13.6), (9.4, 14.05))])
    for y0, y1 in ((0.4, 6.0), (6.6, 13.3)):
        b.roof(3.0, rooms_in=[(-4.8, y0 - 0.35), (0.35, y0 - 0.35), (0.35, y1 + 0.35), (-4.8, y1 + 0.35)], spouts=[((-4.6, y0 + 2.4), (-5.05, y0 + 2.4))])
        b.window(-4.4, y0 + 3.6, 90, 0.34, 1.7, 0.44)
    for x, y, t in ((11.25, 4.0, 90), (11.25, 9.6, 90), (3.4, 13.3, 0), (8.0, 13.25, 0)):
        b.window(x, y, t, 0.5, 3.0, 0.65, deep=1.1)
    W = PAINTED[1][2:]
    b.coat(box(0.6, 0.6, 11.0, 13.0), [(0.8, 1.4, *PAINTED[0][2:]), (1.4, 4.6, *W)])
    b.coat(box(-4.3, 0.5, 0.1, 13.1), [(0.0, 3.0, *W)])
    put(b, (-0.8, 1.2, "jar_a"), (-0.9, 12.4, "chest"), (-0.9, 7.4, "jar_a"))
    lectern(b, 5.7, 3.8)


def flutedcol(top):
    def f(b, s):
        if s.n < 12:
            return WORK["stone"](b, s)
        n = len(b.m["stone"].V)
        column(b, s.x, s.y, s.r, 0, top, "limestone")
        for i in range(n, len(b.m["stone"].V)):                            # flutes: the skin drawn in at every second row
            V = np.array(b.m["stone"].V[i])
            d = V[:, :2] - (s.x, s.y)
            q = np.hypot(*d.T)
            if len(V) < 60 or V[:, 2].min() < 0.2 or V[:, 2].max() > top - 0.15 or q.max() > s.r * 1.05:
                continue
            a = np.arctan2(d[:, 1], d[:, 0])
            k = 1 - 0.07 * (np.cos(18 * a) > 0.2)
            V[:, :2] = (s.x, s.y) + d * k[:, None]
            b.m["stone"].V[i] = V
    return f


item("syn4", syn4_more, default=dict(SYN, stone=flutedcol(4.22)), masonry=SQUARED, views=[((17, -10, 7), (4, 6, 1.8), 24), ((5.9, 1.4, 1.75), (5.6, 11.6, 1.4), 14, 150), ((-0.6, 7.2, 1.7), (-3.6, 12.0, 0.8), 15, 80)])


def syn5_more(b):
    b.door((4.35, 0.36), head=2.1, beam=0.28, leaf=(0, 92))
    girders(b, [((4.5, 0.4), (4.55, 8.9))], 3.2, 0.32)
    b.roof(3.6, spouts=[((2.0, 0.05), (2.0, -0.4)), ((7.0, 9.3), (7.0, 9.75))])
    for x, y, t in ((0.35, 4.6, 90), (8.75, 3.0, 90), (8.75, 6.4, 90), (4.5, 8.95, 0)):
        b.window(x, y, t, 0.45, 2.3, 0.55, deep=1.0)
    b.coat(box(0.6, 0.6, 8.5, 8.7), [(0.43, 3.6, *PAINTED[1][2:])])
    put(b, (7.9, 1.6, "jar_a"),)
    lectern(b, 6.4, 2.6)


item("syn5", syn5_more, default=dict(WORK, bench=k_whitebench, stone=hallcol(3.2, "limestone")), masonry=FIELD, views=[((-6, -9, 4.6), (4.4, 4, 1.4), 24), ((6.9, 1.2, 1.7), (2.8, 7.6, 0.9), 14, 110)])


def syn6_more(b):
    for x, w in ((3.65, 1.3), (9.7, 2.0), (15.75, 1.3)):
        b.door((x, 0.5), head=2.7, beam=0.3)
        leaves(b, (x - w / 2, 0.92), (x + w / 2, 0.92), 2.65, 93)
    for x in (0.5, 19.9):
        b.door((x, 14.8), head=2.4, beam=0.3)
    top = 7.1
    girders(b, [((x, 0.6), (x, 29.9)) for x in (5.4, 15.0)], top, 0.42)
    b.roof(7.6, straight=True, spouts=[((x, y), (x + d, y)) for x, d in ((0.05, -0.45), (20.35, 0.45)) for y in (5, 15, 25)])
    slab_roof(b, box(-0.3, -4.2, 20.7, 0.1), 5.9, 6.3)
    prism(b.m["stone"], box(-0.3, -4.0, 20.7, -3.2), 5.5, 6.05, "limestone", ease=0.02)
    b.hit(box(-0.3, -4.0, 20.7, -3.2), 5.5, 6.05, "architrave")
    for y in (3.6, 7.3, 11.0, 18.4, 22.1, 25.8):
        for x in (0.5, 19.9):
            b.roman_window(x, y, 90, 0.9, 4.8, 1.2, bars=4)
    for x in (4.0, 10.2, 16.4):
        b.roman_window(x, 30, 0, 0.9, 4.8, 1.2, bars=4)
    b.coat(box(-1, -5, 22, 32).difference(box(0.7, 0.7, 19.7, 29.8)), tall(LIME, 7.6))
    R, W = PAINTED[0][2:], PAINTED[1][2:]
    b.coat(box(0.7, 0.7, 19.7, 29.8), [(0.0, 1.9, *R), (1.9, 1.96, *W), (1.96, 2.0, *R), (2.0, 7.6, *W)])
    mosaic(b, 6.3, 4.4, 14.1, 21.6)
    lectern(b, 10.2, 24.6, 0.4)
    put(b, (8.9, 24.4, "stool", 0, 1, 0.4), (11.5, 24.4, "stool", 0, 1, 0.4), (2.6, 1.6, "jar_a"), (17.6, 1.6, "jar_a"))


item("syn6", syn6_more, default=dict(SYN, bench=k_whitebench, stone=lambda b, s: column(b, s.x, s.y, s.r, 0.3 if s.y < 0 else 0.0, 5.55 if s.y < 0 else 7.1, "limestone")), roman=True, what=[(10.2, 24.2, "platform@low")],
     views=[((-15, -22, 11), (9, 10, 3), 24), ((9.8, 1.8, 1.8), (10.4, 24, 2.4), 14, 350), ((3.0, 27.0, 2.6), (14, 8, 2.4), 14, 350), ((-1.6, -7.5, 1.8), (11, -1, 2.6), 17)])


# ------------------------------------------------- 50. ritual baths, 51 graves

def bath_before(b):
    b.done |= {i for i, s in enumerate(b.p.shapes) if s["z0"] < -1 or (s["col"] in ("plaster", "low") and s["z1"] <= 0.03)}


def f_mikveh(b, w, d, deep, n, run, dry=False, at=(0, 0)):
    q = box(at[0], at[1], at[0] + w, at[1] + d)
    st = [(box(at[0], at[1] + run * i / n, at[0] + w, at[1] + run * (i + 1) / n), -deep * (i + 1) / (n + 1)) for i in range(n)]
    sunk(b, q, deep, None if dry else -0.62, st, t=0.16, rgb=(0.05, 0.08, 0.07))
    rim = q.buffer(0.62, join_style="mitre").difference(q.buffer(0.02, join_style="mitre"))
    if b.p.gaps:
        rim = rim.intersection(box(at[0] - 0.05, at[1] - 0.85, at[0] + w + 0.05, at[1] + d + 0.05))
    if not rim.is_empty:
        b.mason.pave(b.m["stone"], rim, 0.03, 0.42, "basalt_worn", 0.1, 0.012, 0.012, bed="mud_joint")
        b.hit(rim, -0.1, 0.03, "paving")
    if dry:
        P.heap(b.m["fittings"], (at[0] + w * 0.55, at[1] + d * 0.72), 1.25, 0.75, "earth", (0.5,) * 3, b.rng, 60, (0.05, 0.15), z=-deep + 0.02)
        b.heap_hit(at[0] + w * 0.55, at[1] + d * 0.72, 1.2, 0.7, "earth", -deep)
        for i in range(9):                                                 # cracks
            x, y = at[0] + b.rng.uniform(0.3, w - 0.3), at[1] + b.rng.uniform(0.1, run)
        weeds(b, (w * 0.4, d * 0.8, 24), (-0.4, 1.0, 20), (w + 0.4, 3.0, 24), (w * 0.7, d + 0.3, 20))


def mik_more(W, extra=()):
    def more(b):
        if b.p.gaps:
            b.door((W / 2 + 0.3, -1.1), leaf=(0, 92))
            b.roof(2.7, spouts=[((W + 0.4, 2.0), (W + 0.85, 2.0))])
            b.window(W / 2, b.p.gaps[0][0][0][1] * 0 + {3.0: 4.5, 3.2: 4.7}[W], 0, 0.34, 1.8, 0.4)
            b.coat(box(-0.15, -0.9, W + 0.15, 4.6), [(0.0, 2.7, *PAINTED[1][2:])])
        put(b, *extra)
    return more


BATH = dict(WORK)
item("mikveh1", mik_more(3.0, ((0.25, -0.5, "fold_nat"),)), before=bath_before, default=BATH, masonry=FIELD, views=[((-3.4, -6, 2.8), (1.5, 1.6, 0.8), 24), ((0.5, -0.6, 1.7), (1.8, 3.4, -0.7), 13, 60)])
item("mikveh2", mik_more(3.2, ((4.9, 1.6, "fold_nat", 90, 1, 0.42), (4.9, 2.6, "fold_blue", 90, 1, 0.42), (4.4, 2.2, "sandals"))), before=bath_before, default=BATH, masonry=FIELD, what=[(1.56, 0.95, "divider@plaster")], views=[((8, -5.6, 2.8), (1.8, 1.6, 0.8), 24), ((0.6, -0.6, 1.7), (1.8, 3.4, -0.7), 13, 60)])
item("mikveh3", mik_more(2.5, ((-0.6, 1.2, "fold_nat", 90, 1, 0.42),)), before=bath_before, default=BATH, masonry=dict(style="dry", name="wall"), views=[((-3.4, -4, 2.8), (1.6, 2, 0), 24), ((3.4, -1.4, 1.8), (1.0, 2.8, -0.8), 20)])
item("mikveh4", mik_more(4.5, ((-0.9, 0.6, "sandals"),)), before=bath_before, default=BATH, views=[((-3.4, -4, 3.0), (2.4, 2, 0), 24), ((5.6, -1.2, 1.8), (2.0, 2.8, -0.8), 20)])
item("mikveh5", None, before=bath_before, default=BATH, views=[((-3.4, -4, 2.8), (1.6, 2, 0), 24), ((3.6, -1.0, 1.8), (1.0, 2.8, -0.8), 20)])


def k_divider(b, s):
    """A low plastered ridge down the middle of the steps."""
    prism(b.m["fittings"], s.q, -2.0, 0.09, "plaster", (0.52, 0.49, 0.43), ease=0.03)
    b.hit(s.q, -2.0, 0.09, "divider")


def f_grave(b, at, turn, w, l, head):
    r = b.rng
    P.heap(b.m["fittings"], at, w / 2, 0.17, "field", (0.5,) * 3, r, 26, (0.02, 0.06), squash=(1, l / w)) if abs(turn) < 0.1 else None
    f = P.frame(at, turn)
    n, k = 9, 13                                                           # a low mound
    V = [f(w / 2 * u * math.sqrt(max(0, 1 - 0.35 * v * v)), l / 2 * v, 0.2 * max(0, (1 - u * u)) ** 0.7 * max(0, 1 - abs(v) ** 5) ** 0.5 - 0.02 + 0.012 * math.sin(7 * v + 5 * u)) for v in np.linspace(-1, 1, k) for u in np.linspace(-1, 1, n)]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    b.m["fittings"].add(V, F, "field", (0.52, 0.48, 0.42), True)
    per = 2 * (w + l)
    t = 0.0
    while t < per:                                                         # fieldstones set round it
        s = r.uniform(0.16, 0.3)
        d = t + s / 2
        u, v = (d - w / 2, -l / 2) if d < w else (w / 2, d - w - l / 2) if d < w + l else (w / 2 - (d - w - l), l / 2) if d < 2 * w + l else (-w / 2, l / 2 - (d - 2 * w - l))
        q = f(u + r.uniform(-0.02, 0.02), v)
        if r.random() > 0.1:
            b.mason.stone(b.m["stone"], (q[0], q[1], 0.05), (math.cos(t * 3), math.sin(t * 3)), (s, s * 0.8, s * 0.75), "basalt", 14, pool=b.mason.boulders)
        t += s + 0.02
    if head:
        q = f(0, -l / 2 - 0.02)
        b.mason.stone(b.m["stone"], (q[0], q[1], 0.2), (f(0, -1) - f(0, 0))[:2], (0.34, 0.2, 0.62), "basalt", 7, pool=b.mason.boulders)
    b.hit(Polygon([f(u, v)[:2] for u, v in ((-w / 2 - 0.05, -l / 2 - 0.05), (w / 2 + 0.05, -l / 2 - 0.05), (w / 2 + 0.05, l / 2 + 0.05), (-w / 2 - 0.05, l / 2 + 0.05))]), 0, 0.17, "grave")
    if head:
        b.hit(Point(*f(0, -l / 2 - 0.02)[:2]).buffer(0.17, 3), 0, 0.48, "headstone")


GRAVE = dict(WORK, earth=k_skip)
item("graves1", lambda b: weeds(b, (2.1, 3.6, 24), (5.4, 6.8, 24), (8.6, 4.0, 20), (3.8, 9.6, 24), (7.2, 9.8, 20)), default=GRAVE, land=dict(mat="field"), views=[((-2.6, -4.0, 2.6), (5, 5, 0), 24), ((9.6, 0.8, 1.7), (3.4, 6, 0), 22)])
item("graves2", lambda b: weeds(b, (2.1, 3.6, 24), (5.4, 3.9, 24), (8.0, 1.4, 20)), default=GRAVE, land=dict(mat="field"), views=[((-1.6, -4.0, 2.4), (4.4, 2.4, 0), 24)])


# ---------------------------------------- 52. old tombs, 53. Philip's tomb

def k_coffin(b, s):
    """A stone coffin, cut from one block."""
    H = s.q.buffer(-0.13, join_style="mitre")
    prism(b.m["stone"], s.q.difference(H), -0.05, s.z1, "limestone", ease=0.015)
    prism(b.m["stone"], H.buffer(0.01), 0.0, 0.14, "limestone", (0.4,) * 3)
    prism(b.m["stone"], s.q.buffer(0.03, join_style="mitre"), -0.05, 0.08, "limestone", ease=0.015)
    b.hit(s.q, 0, s.z1, "stone coffin")


def k_cofflid(b, s):
    """Its gabled lid, lying where it was thrown."""
    f = P.frame((s.x, s.y), s.turn)
    m = b.m["stone"]
    w, d = s.w / 2, s.d / 2
    V = [f(x, y, z) for x in (-w, w) for y, z in ((-d, 0), (d, 0), (d, 0.09), (0, 0.27), (-d, 0.09))]
    m.add(V, [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], "limestone")
    for x in (-1, 1):
        for y in (-1, 1):
            prism(m, Polygon([f(x * w * a, y * d * c)[:2] for a, c in ((0.8, 0.6), (1, 0.6), (1, 1), (0.8, 1))]), 0.05, 0.24, "limestone", ease=0.015)
    b.hit(s.q, 0, 0.2, "coffin lid")


def oldtombs_more(b):
    A = [(.4, 6.0), (6.0, 5.2), (6.4, 11.4), (.5, 11.6)]
    cave(b, A, [(box(2.75, 4.6, 3.65, 6.85), 1.45), (box(1.9, 6.7, 4.5, 9.9), 1.7)], 2.3, "limestone", inside=0.03, floor="limestone", skin=0.05)
    B = [(11.6, 5.0), (17.5, 5.6), (17.4, 11.6), (11.4, 11.5)]
    cutrock(b, B, [box(13.85, 4.5, 14.75, 7.0), box(13.2, 6.9, 15.6, 9.5)], 1.2, bottom=-0.02)
    r = b.rng
    for x, y, s, z in ((13.7, 7.4, 0.5, 0.15), (15.1, 9.0, 0.65, 0.2), (13.8, 9.0, 0.4, 0.12), (15.2, 7.5, 0.35, 0.1), (4.0, 5.0, 0.4, 0.12), (2.3, 5.2, 0.5, 0.15), (9.6, 9.2, 0.4, 0.12), (11.0, 7.6, 0.45, 0.14), (7.4, 4.6, 0.35, 0.1)):
        a = r.uniform(0, 6)
        b.boulder((x, y, z), (math.cos(a), math.sin(a)), (s * 1.2, s, s * 0.75), "limestone", 16)
    weeds(b, (9.0, 10.4, 26), (12.4, 4.4, 24), (6.8, 5.6, 24), (14.9, 9.2, 16), (1.6, 4.6, 24))


item("oldtombs", oldtombs_more, before=lambda b: b.done.update(i for i, s in enumerate(b.p.shapes) if s["col"] == "rock"), tall=1.4, what=[(8.8, 7.4, "coffin@stone"), (10.2, 5.4, "cofflid@block"), (8.8, 7.4, "skip@hole")], default=dict(WORK, ), masonry=FIELD, views=[((-3, -6, 4), (9, 6, 0.6), 24), ((9.8, 3.2, 1.7), (9.2, 7.8, 0.3), 24), ((14.4, 3.2, 2.2), (14.4, 8.4, 0.2), 22), ((3.2, 6.9, 1.35), (3.4, 9.8, 0.7), 14, 50)])


def philip_more(b):
    outer = [(.5, 1.0), (12.5, 1.0), (12.6, 11.6), (.4, 11.6)]
    R = lambda x, y, w, d: box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)
    porch = box(3.2, 0.5, 9.8, 3.4)
    cave(b, outer, [(porch, 3.9), (R(6.5, 3.95, 1.0, 1.4), 2.0), (R(6.5, 6.2, 3.6, 3.4), 2.3), (R(6.5, 8.75, 1.1, 2.2), 1.3), (R(3.95, 6.2, 2.2, 1.0), 1.3), (R(9.05, 6.2, 2.2, 1.0), 1.3)], 5.2, "limestone", inside=0.01, floor="limestone")
    for x in (3.45, 9.55):                                                 # flat piers against the ends of the porch
        prism(b.m["stone"], box(x - 0.25, 1.05, x + 0.25, 1.6), 0, 3.9, "limestone", ease=0.015)
        b.hit(box(x - 0.25, 1.05, x + 0.25, 1.6), 0, 3.9, "pier")
    prism(b.m["stone"], box(3.0, 0.86, 10.0, 1.3), 3.9, 4.35, "limestone", ease=0.02)
    prism(b.m["stone"], box(2.9, 0.76, 10.1, 1.3), 4.35, 4.55, "limestone", ease=0.03)
    for x0, y0, x1, y1 in ((5.95, 7.9, 7.05, 9.8), (2.9, 5.7, 4.7, 6.7), (8.3, 5.7, 10.1, 6.7)):   # benches in the burial places
        q = box(x0, y0, x1, y1).buffer(-0.02)
        prism(b.m["stone"], q, 0, 0.5, "limestone", ease=0.02)
        b.hit(q, 0, 0.5, "burial bench")
    from .catalog_farm import limebox
    limebox(b, 5.2, 7.4, 0, 0)
    put(b, (7.9, 7.4, "juglet"), (7.7, 7.5, "bowl_small"))


item("philip", philip_more, before=rock_of, default=dict(WORK, stone=lambda b, s: column(b, s.x, s.y, s.r, 0, 3.9, "limestone") if s.n > 12 else k_block(b, s)), views=[((-3, -9, 2.6), (6.6, 2, 2.0), 25), ((9.0, -0.6, 1.7), (6.2, 3.6, 1.6), 20), ((6.5, 4.9, 1.65), (6.0, 8.6, 0.8), 14, 60)])
