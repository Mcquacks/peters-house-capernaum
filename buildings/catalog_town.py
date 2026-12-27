"""Group 2: storehouse, customs booths, boatyards, wine shops."""

import math

import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box

from . import parts as P
from .catalog import CATALOG, DEFAULT, k_block, k_cloth, k_firewood, k_heap, k_pave, k_planks, k_skip, k_timber
from .masonry import prism


def k_shelf(b, s, load="jars", levels=4, face=None):
    """A rack against a wall with things on every shelf."""
    r = b.rng
    zs, f = P.shelves(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1 - s.z0, s.turn, r, levels, s.z0)
    b.hit(s.q, s.z0, s.z1, "shelves")
    sets = dict(jars=["jar_b", "jug", "bowl_wide", "juglet", "bowl_a", "small_basket"], pots=["bowl_a", "bowl_wide", "pot_b", "jug", "juglet", "bowl_b", "bowl_small"], tools=["adze", "mallet", "rope_coil", "small_basket", "chisel_b", "hank_flax"],
                none=[], frails=["press_frail"], helmets=["helmet", "small_basket", "water_skin", "jug"])
    for z in zs[:-1] if s.z1 > 1.0 else zs:
        room = (zs[1] - zs[0]) - 0.05
        if load == "records":
            x = -s.w / 2 + 0.12
            while x < s.w / 2 - 0.14:
                q = f(x, 0)
                if r.random() < 0.45:                                      # rolls, stacked ends out
                    for k, (dx, dz) in enumerate(((0, 0), (0.065, 0), (0.032, 0.056))):
                        c = f(x + dx, 0)
                        a = f(x + dx, -min(0.14, s.d / 2 - 0.03)) - c
                        P.bar(b.m["fittings"], [(c + a) + [0, 0, z + 0.031 + dz], (c - a) + [0, 0, z + 0.031 + dz]], 0.03, r, (0.56, 0.47, 0.32), "linen_undyed", 10)
                    x += 0.17
                else:                                                      # wax tablets in a pile
                    n = r.randint(2, 6)
                    for k in range(n):
                        o = r.uniform(-0.01, 0.01)
                        P.plank(b.m["wood"], f(x - 0.06, o, z + 0.012 + 0.021 * k), f(x + 0.09, o, z + 0.012 + 0.021 * k), min(0.2, s.d - 0.06), 0.018, r, (0.3, 0.2, 0.12))
                    x += 0.22
                x += r.uniform(0.02, 0.1)
            continue
        n = max(1, int(s.w / (0.36 if load != "frails" else 0.7))) if sets.get(load) else 0
        for i in range(n):
            if r.random() < 0.12:
                continue
            name = r.choice(sets[load])
            q = f((-0.5 + (i + 0.5) / n) * s.w, 0)
            k = {"jar_b": min(1, room / 0.55), "jug": min(1, room / 0.29), "rope_coil": 0.6}.get(name, 1.0)
            if name == "press_frail":
                b.prop(name, q[0], q[1], s.z0 + z, 0, 1.0, solid=False, model={"as": "floor_mat", "length": 0.6, "width": 0.6, "thickness": 0.05})
            else:
                b.prop(name, q[0], q[1], s.z0 + z, r.uniform(0, 360) if load != "tools" else s.turn, k, solid=False)


def k_lidchest(b, s):
    b.prop("chest", s.x, s.y, s.z0, s.turn, (s.w / 0.7, s.d / 0.34, (s.z1 - s.z0) / 0.36), solid=False)
    b.hit(s.q, 0, s.z1, "chest")


def k_floor(b, s):
    """A plank floor on sleepers."""
    f = P.frame((s.x, s.y), s.turn)
    n = round(s.w / 0.26)
    for i in range(n):
        x = (-0.5 + (i + 0.5) / n) * s.w
        for a, c in P._runs(s.q, f(x, 0)[:2], f(0, 1)[:2] - f(0, 0)[:2]):
            P.plank(b.m["wood"], (*a, s.z1 - 0.02), (*c, s.z1 - 0.02), s.w / n - 0.006, 0.04, b.rng, P.GREYWOOD, ease=0.003, wob=0.002)
    prism(b.m["stone"], s.q.buffer(-0.02), 0, s.z1 - 0.045, "mud_joint")
    b.hit(s.q, 0, s.z1, "floor")


def scales(b, x, y, z, turn):
    """A balance: beam and two pans hung from a hook under the shade."""
    f = P.frame((x, y, z), turn)
    g = b.m["fittings"]
    P.bar(g, [f(0, 0, 0), f(0, 0, -0.32)], 0.006, b.rng, (0.4, 0.3, 0.17), "twine", 5)
    P.bar(g, [f(-0.42, 0, -0.34), f(0, 0, -0.32), f(0.42, 0, -0.34)], 0.012, b.rng, (0.5,) * 3, "bronze", 8)
    for s in (-1, 1):
        c = f(0.41 * s, 0, 0)
        for k in range(3):
            a = 2 * math.pi * k / 3
            P.bar(g, [f(0.41 * s, 0, -0.345), (c[0] + 0.15 * math.cos(a), c[1] + 0.15 * math.sin(a), z - 0.78)], 0.003, b.rng, (0.4, 0.3, 0.17), "twine", 4)
        P.turned(g, [(0.0, 0.0), (0.09, 0.004), (0.16, 0.03), (0.155, 0.035), (0.085, 0.012), (0.0, 0.01)], (c[0], c[1], z - 0.81), 24, "bronze", (0.5,) * 3, b.rng)


def coins(b, x, y, z, n=14):
    for i in range(n):
        q = (x + b.rng.gauss(0, 0.05), y + b.rng.gauss(0, 0.035))
        P.turned(b.m["fittings"], [(0, 0), (0.01, 0), (0.01, 0.0025), (0, 0.0025)], (*q, z + 0.0026 * (i % 3)), 10, "bronze" if i % 3 else "lead", (0.5,) * 3, b.rng)


def tablet(b, x, y, z, turn):
    f = P.frame((x, y, z), turn)
    for k in (-1, 1):
        P.plank(b.m["wood"], f(0.075 * k, -0.11, 0.008), f(0.075 * k, 0.11, 0.008), 0.14, 0.014, b.rng, (0.3, 0.2, 0.12))
        P.plank(b.m["fittings"], f(0.075 * k, -0.09, 0.0155), f(0.075 * k, 0.09, 0.0155), 0.105, 0.002, b.rng, (0.05, 0.03, 0.02), "leather")
    P.bar(b.m["fittings"], [f(0.18, -0.07, 0.006), f(0.2, 0.06, 0.006)], [0.004, 0.0015], b.rng, (0.5,) * 3, "bronze", 6)


# -------------------------------------------------- 5. Avtalion's storehouse

def store_before(b):
    b.lib.c["models"]["press_frail"] = {"as": "floor_mat", "length": 0.6, "width": 0.6, "thickness": 0.05}


def store_more(b):
    b.lift(2.8, 3.0)
    b.wall([(0.31, 9.3), (0.3, 15.0)], 0.6, 2.6, 3.0)                      # the outer walls rise to carry the roof
    b.wall([(7.1, 0.36), (11.9, 0.3)], 0.6, 2.4, 3.0)
    b.wall([(0.33, 6.6), (0.32, 8.1)], 0.6, 2.6, 3.4)
    b.wall([(0.32, 8.1), (0.32, 9.6)], 0.6, 2.6, 3.0)                      # beside the top of the steps
    b.door((8.9 - 5.8, 14.65), leaf=(1, 0))                                # back door, shut
    b.door((4.3, 9.5), head=1.95, leaf=(0, 100))
    b.door((7.4, 3.4), leaf=(0, 95))
    b.door((7.47, 8.0))
    top = b.roof(3.0, landing=(box(0.02, 8.1, 1.95, 9.4), ((0.02, 8.1), (1.95, 8.1))), spouts=[((7.2, 5.6), (6.75, 5.6)), ((12.0, 11.5), (12.4, 11.5))])
    assert abs(top - 3.27) < 0.05
    for x, y, t in ((11.62, 4.6, 90), (11.7, 11.7, 90), (0.3, 12.3, 90), (6.2, 14.6, 0), (11.68, 7.9, 90)):
        b.window(x, y, t, 0.32, 1.75, 0.42)
    b.roof_top = top
    for q in (box(1.55, 8.07, 1.93, 9.4), box(0.05, 8.07, 0.42, 9.4)):     # mud packed under the parapet's inner foot, where there is no roof
        prism(b.m["roof"], q, 2.93, top + 0.045, "mud", (0.367, 0.258, 0.16), ease=0.05, wob=0.008, rng=b.rng, step=0.15, smooth=True)
    b.dry.append((box(1.6, 8.1, 1.95, 9.3), 0, 3.0))                       # carries the parapet beside the top steps, so that nobody walks off them
    # the weighing place, the records table, the men's things
    scales(b, 5.9, 7.2, 2.0, 15)
    for i, k in enumerate((0.1, 0.075, 0.06, 0.045)):
        P.drum(b.m["fittings"], (5.55 + 0.24 * i, 6.98 + 0.03 * i), k, 0.7, 0.7 + k * 1.4, b.rng, "basalt_worn", seg=20, ease=0.012)
    tablet(b, 8.65, 6.95, 0.8, 8)
    b.prop("oil_lamp_b", 9.05, 6.98, 0.8, 200, 1.3, solid=False, model={"as": "oil_lamp"})
    b.prop("stool", 8.8, 7.45, 0.12, 0, 1.1)
    for x, y, n, z, t in ((8.35, 5.6, "bowl_a", 0.5, 0), (8.65, 5.62, "jug", 0.5, 0), (8.2, 1.0, "carry_basket", 0, 0), (11.05, 6.0, "water_skin", 0, 0), (8.15, 6.05, "jar_a", 0, 0),
                          (5.5, 2.2, "bucket", 0, 0), (2.1, 1.1, "straw_heap_low", 0, 0), (6.6, 4.4, "carry_basket", 0, 0), (6.7, 3.6, "sack_b", 0, 0)):
        b.prop(n, x, y, z, t, 1.0)
    b.prop("rope_coil", 1.0, 10.5, 0.8, 0, 1, solid=False)
    for i in range(3):
        b.prop("carry_basket", 0.98, 11.0 + 0.45 * i, 0.8, 40 * i, 0.85, solid=False)
    for x, y, h in ((8.2, 13.9, 0.62), (8.75, 13.95, 0.6), (9.3, 13.9, 0.58), (3.5, 14.0 - 0.6, 0.6)):
        b.jar(x, y, h)


def k_steps(b, s):
    b.steps = getattr(b, "steps", [])
    b.steps.append((s.q, 0, s.z1))
    b.dry.append((s.q, 0, s.z1))


CATALOG["store"] = dict(
    before=store_before, more=store_more, drystone=dict(style="squared", cap=0.5, name="steps"),
    what=[(9.6, 8.8, "shelf", dict(load="records", levels=5)), (10.95, 7.4, "lidchest"), (8.8, 6.92, "wood"), (9.55, 7.87, "floor@bench"), (8.5, 5.6, "wood"), (10.6, 13.6, "crates"), (1.0, 11.0, "bench"),
          *[(x, y, "crate") for x, y in ((5.2, 13.9), (6.0, 13.95), (6.8, 13.85), (5.6, 13.3))], (5.9, 7.2, "block")],
    views=[((-4.5, -6.5, 8.5), (6, 7, 0.6), 24), ((3.4, 1.1, 1.65), (5.2, 8.5, 1.3), 20), ((2.2, 10.6, 1.65), (8, 13, 0.7), 18, 110), ((8.1, 9.0, 1.7), (10.4, 7.4, 0.8), 18, 45), ((8.2, 1.2, 1.65), (10.6, 4.6, 0.5), 18, 70), ((-2.5, 17.5, 6.8), (7, 8, 3), 24), ((5.6, 4.6, 6.2), (1.3, 8.7, 3.0), 28)])


def k_crates(b, s):
    """Wooden boxes, one on another."""
    f = P.frame((s.x, s.y), s.turn)
    for x, z, w in ((-0.28, 0, 0.56), (0.32, 0, 0.5), (-0.1, 0.36, 0.52)):
        q = f(x, 0)
        b.prop("chest", q[0], q[1], z, s.turn + b.rng.uniform(-5, 5), (w / 0.7, s.d * 0.9 / 0.34, 0.95), solid=False)
    b.hit(s.q, 0, s.z1, "boxes")


# --------------------------------------------------------- 6. customs booths

def booth1_more(b):
    tablet(b, 4.45, 4.72, 0.75, 6)
    coins(b, 4.95, 4.7, 0.75, 22)
    scales_stand(b, 5.35, 4.8, 0.75, 3)
    b.prop("small_basket", 3.85, 4.78, 0.75, 0, 0.8, solid=False)
    b.prop("water_skin", 3.05, 6.95, 0, 0, 1, solid=True)
    # the pole that stops the carts: on a post, a stone tied to its short end
    P.bar(b.m["wood"], [(8.2, 4.25, 1.05), (8.2, 2.6, 1.07), (8.2, 0.3, 1.02)], [0.06, 0.052, 0.036], b.rng, P.NEWWOOD, "wood", 9)
    b.hit(box(8.13, 0.3, 8.27, 4.25), 0.96, 1.12, "swing pole")
    P.bar(b.m["fittings"], [(8.2, 4.12, 1.08), (8.23, 4.13, 0.85), (8.2, 4.12, 0.6)], 0.013, b.rng, (0.4, 0.3, 0.17), "palm_rope", 6)
    b.mason.stone(b.m["stone"], (8.2, 4.12, 0.5), (0, 1), (0.34, 0.3, 0.32), "basalt_worn", 8, pool=b.mason.boulders)
    b.hit(Point(8.2, 4.12).buffer(0.16, 3), 0.34, 1.1, "weight")
    for x, y, n in ((7.6, 5.95, "sack_b"), (8.15, 5.8, "sack"), (6.9, 5.7, "carry_basket")):
        b.prop(n, x, y, 0, 40 * x)


def scales_stand(b, x, y, z, turn):
    """A small coin balance on a stand."""
    f = P.frame((x, y, z), turn)
    g = b.m["fittings"]
    P.turned(g, [(0, 0), (0.05, 0), (0.045, 0.012), (0.008, 0.02), (0.007, 0.3), (0, 0.31)], (x, y, z), 14, "bronze", (0.5,) * 3, b.rng)
    P.bar(g, [f(-0.15, 0, 0.285), f(0.15, 0, 0.295)], 0.005, b.rng, (0.5,) * 3, "bronze", 6)
    for s in (-1, 1):
        c = f(0.148 * s, 0, 0)
        for k in range(3):
            a = 2 * math.pi * k / 3
            P.bar(g, [f(0.148 * s, 0, 0.29), (c[0] + 0.045 * math.cos(a), c[1] + 0.045 * math.sin(a), z + 0.13)], 0.0012, b.rng, (0.4, 0.3, 0.17), "twine", 3)
        P.turned(g, [(0, 0), (0.05, 0.012), (0.048, 0.014), (0, 0.003)], (c[0], c[1], z + 0.12), 16, "bronze", (0.5,) * 3, b.rng)


def k_wbox(b, s):
    """The strongbox: a chest bound in iron."""
    k_lidchest(b, s)
    f = P.frame((s.x, s.y), s.turn)
    for x in (-0.32, 0.32):
        x *= s.w
        P.plank(b.m["fittings"], f(x, -s.d / 2 - 0.008, 0.03), f(x, -s.d / 2 - 0.008, s.z1 - 0.01), 0.045, 0.008, b.rng, (0.5,) * 3, "iron", up=f(0, 1) - f(0, 0))
        P.plank(b.m["fittings"], f(x, -s.d / 2, s.z1 + 0.004), f(x, s.d / 2, s.z1 + 0.004), 0.045, 0.008, b.rng, (0.5,) * 3, "iron")


CATALOG["booth1"] = dict(
    what=[(3.35, 6.4, "wbox"), (5.9, 6.37, "shelf", dict(load="records", levels=3)), (8.2, 1.9, "skip@wood"), (4.55, 5.65, "planks"), (4.5, 1.8, "pave@pave", dict(size=0.62))],
    more=booth1_more, views=[((0.2, 0.4, 1.75), (5.4, 5.6, 0.7), 22), ((9.2, 10.8, 2.4), (4.7, 6.0, 1.5), 26), ((3.9, 6.6, 1.6), (5.1, 4.4, 0.7), 22)])


def booth2_more(b):
    tablet(b, 4.6, 5.02, 0.72, -12)
    coins(b, 5.1, 4.92, 0.72, 16)
    b.prop("bowl_wide", 4.15, 5.1, 0.72, 0, 1, solid=False)
    b.prop("carry_basket", 2.75, 5.45, 0, 0, 1)
    b.prop("sack_b", 3.4, 6.45, 0, 0, 1)
    b.prop("jug", 2.75, 6.1, 0.5, 0, 1, solid=False)


def k_stool(b, s):
    b.prop("stool", s.x, s.y, 0, 20, (1.4, 1.4, s.z1 / 0.31), solid=True)


CATALOG["booth2"] = dict(what=[(4.75, 5.0, "block"), (4.7, 5.85, "stool"), (2.75, 6.3, "lidchest"), (4.5, 1.8, "skip@earth")], more=booth2_more,
                         views=[((0.4, 0.5, 1.75), (4.6, 5.6, 0.7), 22), ((-0.6, 10.6, 3.0), (4.2, 5.8, 1.7), 24)])


# ------------------------------------------------------------- 9. boatyards

HULLS = {                                                                  # the four boats on props: (colors, planks and rails left off)
    "repair": (dict(rgb=(0.37, 0.28, 0.19), vary=0.1, mix=0.14, other=((0.56, 0.43, 0.28),)), {}),
    "gray": (dict(rgb=(0.33, 0.315, 0.285), vary=0.12, mix=0.16, other=((0.54, 0.42, 0.28), (0.25, 0.235, 0.21))), {}),
    "frames": (dict(rgb=(0.56, 0.43, 0.28), vary=0.08, wet=-1.0, curl=((-0.03, 0.12),)), dict(planked=6, rails=False)),
    "stripped": (dict(rgb=(0.3, 0.28, 0.24), vary=0.16, curl=((-0.03, 0.12),)), dict(rails=False)),
}


def f_hull(b, at, turn, z, L, W, state):
    """The lake's fishing boat, the same as in vehicles/boats.py, on blocks and props."""
    from vehicles import boats
    from vehicles.kit import Part
    p = Part("hull", b.key)
    ln = boats.Lines(L, W, 1.2 * W / 2.3)
    look, less = HULLS[state]
    if less:
        lost = (lambda side, i, s, r: r.random() < (0.75 if i > 9 else 0.13 if i > 3 else 0)) if state == "stripped" else None
        boats.shell(p, ln, 13, look, 0.3, gone=lost, **less)
    else:                                                                  # some planks are off, and wait to be replaced
        boats.fishing_hull(p, ln, look, gone=lambda side, i, s, r: i in (6, 7) and -0.35 < s * side < 0.25)
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    move = lambda V: V @ np.array([[c, d, 0], [-d, c, 0], [0, 0, 1]]) + [*at, z]
    b.m["wood"].join(p.m, move)
    for V, name in p.lumps:
        V = move(V)
        b.hit(MultiPoint(V[:, :2]).convex_hull.buffer(0.03, 1), V[:, 2].min(), V[:, 2].max(), name)
    g = P.frame(at, turn)
    K = np.linspace(0, 1, 6)
    for e in (-1, 1):                                                      # the posts at both ends, outside the planks
        q = ln.skin(e, K) + [0.06 * e, 0, 0]
        for u, v in zip(q, q[1:]):
            b.hit(LineString([g(*u)[:2], g(*(v + [0.01, 0, 0]))[:2]]).buffer(0.1, 3), z + u[2] - 0.05, z + v[2] + 0.05, "stem post")
    b.hit(LineString([g(ln.skin(1, 0.0)[0], 0)[:2], g(ln.skin(1, 0.0)[0] + 0.12, 0)[:2]]).buffer(0.06, 3), z - 0.04, z + 0.1, "stem post")
    top = z - 0.078                                                        # under the keel
    for x in (-2.3, 0.0, 2.3):
        P.plank(b.m["wood"], g(x, -0.35, top / 2), g(x, 0.35, top / 2), 0.26, top, b.rng, P.GREYWOOD, "timber")
        b.hit(Polygon([g(x + i, y)[:2] for i, y in ((-0.14, -0.37), (0.14, -0.37), (0.14, 0.37), (-0.14, 0.37))]), 0, top, "keel block")
        q = ln.skin(x / (L / 2), 0.42 if state == "frames" else 0.66)      # it leans on the planks
        foot = q[1] + 0.3
        for s in (-1, 1):
            P.bar(b.m["wood"], [g(q[0], s * foot, -0.05), g(q[0], s * (q[1] + 0.03), z + q[2])], 0.05, b.rng, P.GREYWOOD, "wood", 8)
            b.hit(Point(*g(q[0], s * (foot + q[1]) / 2)[:2]).buffer(0.17, 3), 0, z + q[2], "prop")


def f_pitch(b, at):
    """A bronze cauldron of pitch over a ring of hearth stones."""
    P.fire(b.m["fittings"], b.mason, at, 0.42, b.rng)
    P.turned(b.m["fittings"], [(0, 0.2), (0.14, 0.22), (0.25, 0.32), (0.28, 0.44), (0.25, 0.56), (0.27, 0.6), (0.245, 0.6), (0.225, 0.55), (0.25, 0.44), (0.24, 0.4)], at, 28, "cookware", (0.5,) * 3, b.rng, 0.01)
    P.turned(b.m["fittings"], [(0.252, 0.47), (0, 0.475)], at, 24, "liquid", (0.012, 0.01, 0.008), b.rng)
    for k in range(3):
        a = 2.1 * k + 0.5
        b.mason.stone(b.m["stone"], (at[0] + 0.24 * math.cos(a), at[1] + 0.24 * math.sin(a), 0.13), (math.cos(a), math.sin(a)), (0.17, 0.15, 0.27), "basalt", 5, pool=b.mason.boulders)
    P.bar(b.m["wood"], [(at[0] + 0.08, at[1], 0.45), (at[0] + 0.42, at[1] + 0.2, 0.98)], [0.016, 0.014], b.rng, (0.12, 0.09, 0.06), "wood", 7)
    b.hit(Point(*at).buffer(0.5, 4), 0, 0.62, "pitch pot")


def k_roller(b, s):
    f = P.frame((s.x, s.y), s.turn)
    P.bar(b.m["wood"], [f(-s.w / 2, 0, 0.075), f(s.w / 2, 0, 0.075)], 0.075, b.rng, P.GREYWOOD, "timber", 12, 0.004)


def k_trestle(b, s):
    """A long plank set up on trestles to be shaped."""
    f = P.frame((s.x, s.y), s.turn)
    for x in (-0.32, 0.32):
        x *= s.w
        P.bar(b.m["wood"], [f(x, -0.3, s.z1 - 0.1), f(x, 0.3, s.z1 - 0.1)], 0.05, b.rng, P.GREYWOOD, "timber", 8)
        for y in (-0.22, 0.22):
            for k in (-1, 1):
                P.bar(b.m["wood"], [f(x + 0.17 * k, y * 1.35, 0), f(x + 0.02 * k, y, s.z1 - 0.09)], 0.03, b.rng, P.GREYWOOD, "wood", 7)
    P.plank(b.m["wood"], f(-s.w / 2 - 0.2, 0, s.z1 - 0.025), f(s.w / 2 + 0.2, 0.02, s.z1 - 0.025), 0.27, 0.05, b.rng, P.NEWWOOD)
    q = f(0.2, 0)
    b.prop("adze", q[0], q[1], s.z1 + 0.003, s.turn + 25, 1, solid=False)
    b.prop("shavings", s.x, s.y - 0.1, 0, 0, 1.4, solid=False)
    R = lambda x, w, d: Polygon([f(x + i * w / 2, j * d / 2)[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    b.hit(R(0, s.w + 0.4, 0.3), s.z1 - 0.08, s.z1, "trestle")
    for x in (-0.32, 0.32):
        b.hit(R(x * s.w, 0.2, 0.64), 0, s.z1 - 0.08, "trestle legs")
        b.hit(R(x * s.w, 0.42, 0.66), 0, s.z1 * 0.5, "trestle legs")


def k_bench2(b, s):
    """A carpenter's bench with tools on it."""
    P.table(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1, s.turn, b.rng, P.GREYWOOD, trestle=True)
    b.table_hit(s, "bench", 0.08)
    f = P.frame((s.x, s.y), s.turn)
    for x, n, t in ((-0.38, "adze", 20), (-0.2, "mallet", 75), (0.0, "chisel", 5), (0.08, "chisel_b", 14), (0.3, "bow_drill", 0)):
        q = f(x * s.w, 0)
        b.prop(n, q[0], q[1], s.z1 + 0.002, s.turn + t, 1, solid=False)


def boat_ground(shoreline):
    return lambda x, y: np.where(y > shoreline(x) + 0.3, 0.0, np.maximum(-2.0, (y - shoreline(x) - 0.3) * 0.17))


def boat1_more(b):
    b.door((3.25, 9.85), head=1.86, leaf=(0, 105))
    b.roof(2.3, parapet=0, spare=0.14)
    b.window(5.22, 11.4, 90, 0.3, 1.35, 0.36)
    for x, y, n, z, t in ((1.85, 10.5, "rope_coil", 0, 0), (4.7, 10.6, "bucket", 0, 0), (4.6, 11.5, "frame_saw", 0, 90), (6.0, 9.2, "shavings", 0, 0), (12.3, 10.6, "firewood", 0, 20), (12.7, 11.0, "jar_a", 0, 0), (6.1, 5.4, "roller_wedge", 0, 0), (10.6, 9.0, "carry_basket", 0, 0)):
        b.prop(n, x, y, z, t, 1.2 if n == "shavings" else 1.0, solid=False if n in ("frame_saw", "roller_wedge") else None)
    b.prop("leaning_boards", 5.62, 11.3, 0, -90, 1.0, solid=True)


BOAT_VIEW = lambda x, y: [((x - 7.5, y - 6.5, 3.6), (x + 1, y + 0.8, 0.9), 24), ((x + 5.6, y - 3.2, 1.7), (x - 0.4, y + 0.6, 1.0), 22), ((x + 3, y + 8.5, 4.2), (x, y, 0.7), 24)]
CATALOG["boat1"] = dict(
    what=[*[(8.2 + .05 * i, 3.2 - .75 * i, "roller") for i in range(3)], (3.2, 12.35, "shelf", dict(load="tools", levels=3)), (14.6, 12.6, "timber", dict(curved=4)), (3.3, 6.6, "trestle"), (15.9, 7.0, "bench"), (3.25, 11.4, "skip@earth")],
    more=boat1_more, land=dict(water=-0.42, mat="shore", height=boat_ground(lambda x: 3.2)), views=BOAT_VIEW(8.6, 7.7))


def boat2_more(b):
    r = b.rng
    for x, y, n, t, k in ((10.2, 8.6, "shavings", 0, 1.6), (3.4, 9.2, "shavings", 0, 1.4), (6.8, 9.2, "rope_coil", 0, 1.2), (8.0, 11.9, "bucket", 0, 1), (14.0, 11.0, "firewood", 20, 1.2), (15.5, 10.9, "jar_a", 0, 1), (11.0, 11.9, "carry_basket", 0, 1), (6.5, 3.3, "roller_wedge", 0, 1)):
        b.prop(n, x, y, 0, t, k, solid=False if n in ("roller_wedge", "shavings") else None)
    for i in range(7):                                                     # planks off the old boat
        x, y, t = 13.7 + r.uniform(-0.3, 0.6), 7.6 + r.uniform(-0.5, 0.5), r.uniform(60, 120)
        f = P.frame((x, y), t)
        P.plank(b.m["wood"], f(-0.8, 0, 0.025 + 0.028 * i), f(0.8, 0, 0.025 + 0.028 * i), 0.16, 0.028, r, P.GREYWOOD)


CATALOG["boat2"] = dict(
    what=[(9.5, 12.9, "bench2"), (2.2, 12.6, "timber", dict(curved=5)), (15.6, 12.9, "timber", dict(rgb=P.GREYWOOD))],
    more=boat2_more, land=dict(water=-0.42, mat="shore", height=boat_ground(lambda x: 1.8)), views=[*BOAT_VIEW(8.4, 6.6), ((9.4, 10.2, 1.65), (9.6, 13.4, 0.8), 22)])


def boat3_more(b):
    for x, y, n, t, k in ((5.5, 10.2, "rope_coil", 0, 1.2), (1.4, 10.1, "jar_a", 0, 1), (4.0, 7.7, "shavings", 0, 1.4), (13.5, 9.9, "firewood", 30, 1.1), (5.9, 9.8, "bucket", 0, 1), (9.4, 8.7, "carry_basket", 0, 1)):
        b.prop(n, x, y, 0, t, k, solid=False if n == "shavings" else None)


CATALOG["boat3"] = dict(
    what=[(3.4, 10.3, "bench2"), (10.0, 10.9, "timber", dict(curved=2)), (13.2, 5.4, "rock")],
    more=boat3_more, land=dict(water=-0.42, mat="shore", height=boat_ground(lambda x: 2.8)), views=BOAT_VIEW(7.4, 6.0))


# ----------------------------------------------------------- 10. wine shops

def k_bar(b, s, mat="stone"):
    """A serving counter: masonry with a smooth slab top and cups on it."""
    b.lay([(s.q, 0, s.z1 - 0.1)], style="squared", cap="none", name="counter")
    f = P.frame((s.x, s.y), s.turn)
    prism(b.m["stone"], s.q.buffer(0.04, join_style="mitre"), s.z1 - 0.1, s.z1, "basalt_worn", (0.55,) * 3, ease=0.02)
    b.hit(s.q.buffer(0.04), s.z1 - 0.1, s.z1, "counter")
    names = ["cup_a", "cup_b", "jug", "cup_a", "bowl_a", "juglet", "cup_b"]
    for i, n in enumerate(names):
        q = f((-0.42 + 0.14 * i) * s.w, b.rng.uniform(-0.1, 0.1))
        b.prop(n, q[0], q[1], s.z1, b.rng.uniform(0, 360), 1, solid=False)


def k_jarstand(b, s):
    """A wine jar in a wooden stand."""
    h = s.z1
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = np.array([math.cos(a), math.sin(a)]) * s.r * 0.95
        P.bar(b.m["wood"], [(s.x + d[0], s.y + d[1], 0), (s.x + d[0], s.y + d[1], 0.38)], 0.018, b.rng, P.WOOD, "wood", 6)
    for z in (0.16, 0.36):
        for k in range(4):
            a, c = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
            P.bar(b.m["wood"], [(s.x + math.cos(t) * s.r * 0.95, s.y + math.sin(t) * s.r * 0.95, z) for t in (a, c)], 0.014, b.rng, P.WOOD, "wood", 6)
    z0 = h - 0.68
    r = min(0.2, s.r * 0.95)
    P.turned(b.m["fittings"], [(0, z0), (0.05, z0), (0.13, z0 + 0.12), (r, z0 + 0.34), (r * 0.94, z0 + 0.47), (0.075, z0 + 0.56), (0.066, z0 + 0.63), (0.085, z0 + 0.68), (0.055, z0 + 0.68), (0.045, z0 + 0.6)], (s.x, s.y), 26, "terracotta", (0.5 * b.rng.uniform(0.85, 1.15),) * 3, b.rng, 0.008)
    P.turned(b.m["fittings"], [(0.08, z0 + 0.68), (0.07, z0 + 0.7), (0, z0 + 0.705)], (s.x, s.y), 16, "clay_oven", (0.5,) * 3, b.rng, 0.02)
    b.hit(Point(s.x, s.y).buffer(s.r, 4), 0, h, "wine jar")


def cups(b, x, y, z, n=3):
    for i in range(n):
        b.prop(("cup_a", "cup_b", "jug")[i % 3], x + b.rng.uniform(-0.14, 0.14), y - 0.25 + 0.5 * i / max(1, n - 1), z, 60 * i, 1, solid=False)


def wine1_more(b):
    b.door((5.3, 2.2), head=1.9, leaf=(1, 100))
    b.roof(2.8, spouts=[((7.0, 6.2), (7.45, 6.2))])
    for x, y, t in ((2.08, 5.2, 90), (6.67, 5.6, 90), (4.4, 7.97, 0)):
        b.window(x, y, t, 0.34, 1.75, 0.42)
    cups(b, 3.7, 3.55, 0.62, 4)
    for x, y, n in ((6.05, 7.3, "jar_a"), (5.75, 6.75, "carry_basket"), (2.9, 3.6, "stool")):
        b.prop(n, x, y, 0, 0, 1)
    P.bar(b.m["wood"], [(5.45, 1.72, 2.22), (5.45, 1.2, 2.22)], 0.022, b.rng, P.WOOD, "wood", 7)      # the bush that marks a wine seller
    for i in range(46):
        a, l = b.rng.uniform(0, 6.3), b.rng.uniform(0.1, 0.24)
        c = np.array([5.45, 1.28, 2.14])
        e = c + [math.cos(a) * l * 0.7, math.sin(a) * l * 0.7, -b.rng.uniform(0.0, 0.32)]
        P.bar(b.m["fittings"], [c, (c + e) / 2 + [0, 0, 0.03], e], 0.0035, b.rng, P.WOOD, "stick", 4)
        for k in (0.5, 0.75, 1.0):
            q = c + (e - c) * k
            u = np.array([math.cos(a + k * 3), math.sin(a + k * 3), -0.4]) * 0.055
            v = np.array([-math.sin(a + k * 3), math.cos(a + k * 3), 0.2]) * 0.018
            b.m["fittings"].add([q, q + u * 0.5 + v, q + u, q + u * 0.5 - v], [(0, 1, 2, 3), (3, 2, 1, 0)], "leaf")


def wine2_more(b):
    b.door((4.0, 2.5), head=2.08, beam=0.27)
    b.roof(2.8, spouts=[((1.2, 5.4), (0.75, 5.4))])
    for x, y, t in ((7.28, 5.2, 90), (2.6, 7.35, 0)):
        b.window(x, y, t, 0.34, 1.75, 0.42)
    cups(b, 3.7, 5.2, 0.6, 4)
    for i, x in enumerate((3.0, 3.5, 4.0, 4.5)):                           # aprons of the salters on their pegs
        P.bar(b.m["wood"], [(x, 7.12, 1.62), (x, 6.95, 1.66)], 0.013, b.rng, P.WOOD, "wood", 6)
        b.hit(box(x - 0.03, 6.93, x + 0.03, 7.12), 1.58, 1.7, "peg")
        if i != 2:
            b.prop("cloak", x, 6.985, 1.62 - 0.88, 180, (0.62, 0.7, 0.84), solid=False)
    # the boards that shut the front at night, stacked beside it
    b.prop("leaning_boards", 1.05, 2.0, 0, 180, (0.9, 0.9, 0.95), solid=True)


def k_vine(b, s):
    """A trellis with a grape vine grown over it."""
    r = b.rng
    tops = [q for q in b.posts if s.q.buffer(0.15).contains(Point(q))]
    u, v, L, W = P._axes(s.q)
    c = np.array(s.q.centroid.coords[0])
    for o in np.linspace(-0.44, 0.44, 7):
        for a, e in P._runs(s.q, c + u * o * L, v):
            P.bar(b.m["wood"], [(*a, 2.24), (*e, 2.24)], 0.022, r, P.GREYWOOD, "wood", 6, 0.01)
    for o in (-0.42, 0.0, 0.42):
        for a, e in P._runs(s.q, c + v * o * W, u):
            P.bar(b.m["wood"], [(*a, 2.19), (*e, 2.19)], 0.034, r, P.GREYWOOD, "wood", 7, 0.01)
    root = np.array([7.25, 1.9])
    trunk = [(*root, -0.05), (7.32, 1.86, 0.5), (7.2, 1.95, 1.1), (7.24, 1.9, 1.7), (7.05, 2.0, 2.26)]
    P.bar(b.m["wood"], trunk, [0.055, 0.045, 0.04, 0.034, 0.03], r, (0.24, 0.18, 0.13), "bark", 8)
    b.hit(Point(7.25, 1.9).buffer(0.1, 3), 0, 2.2, "vine")
    arms = []
    for k in range(9):
        t = np.array([7.05, 2.0, 2.27])
        a = math.radians(150 + 10 * k)
        path = [t]
        for i in range(9):
            a += r.uniform(-0.35, 0.35)
            q = path[-1] + [0.55 * math.cos(a), 0.32 * math.sin(a) + 0.16 * (k / 4 - 1) * -1, 0]
            q[2] = 2.28 + r.uniform(-0.01, 0.05)
            if not s.q.contains(Point(q[:2])):
                a += 1.6
                continue
            path.append(q)
        if len(path) > 2:
            P.bar(b.m["wood"], path, [0.018, 0.005], r, (0.24, 0.18, 0.13), "bark", 5)
            arms += path
    A = np.array(arms)
    for _ in range(1500):
        q = A[r.randrange(len(A))] + [r.gauss(0, 0.2), r.gauss(0, 0.2), 0]
        if not s.q.buffer(0.15).contains(Point(q[:2])):
            continue
        q[2] = 2.3 + r.uniform(-0.09, 0.07)
        a, k, t = r.uniform(0, 6.3), r.uniform(0.05, 0.085), r.uniform(-0.5, 0.5)
        X = np.array([math.cos(a), math.sin(a), t]) * k
        Y = np.array([-math.sin(a), math.cos(a), r.uniform(-0.4, 0.2)]) * k
        V = [q - X, q - X * 0.2 - Y * 0.95, q + X * 0.35 - Y * 0.55, q + X, q + X * 0.35 + Y * 0.55, q - X * 0.2 + Y * 0.95]
        g = r.uniform(0.35, 0.6)
        b.m["fittings"].add(V, [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], "leaf", (g, g, g))
    b.hit(s.q, 2.15, 2.32, "trellis")


def wine3_more(b):
    b.door((3.85, 4.55), head=1.82, leaf=(0, 100))
    b.roof(2.6, spouts=[((7.05, 7.4), (7.5, 7.4))])
    b.window(5.9, 4.65, 0, 0.32, 1.6, 0.4)
    b.window(2.52, 6.0, 90, 0.3, 1.65, 0.38)
    cups(b, 5.5, 3.27, 0.55, 3)
    b.prop("jar_a", 3.05, 8.0 - 0.25, 0, 0, 0.9)
    b.prop("stool", 4.05, 7.5, 0, 0, 1)


CATALOG["wine1"] = dict(what=[(3.7, 5.55, "bar"), *[(2.75 + .52 * i, 7.35, "jarstand") for i in range(6)], (3.7, 3.55, "wood")], more=wine1_more,
                        views=[((8.6, -2.2, 1.9), (4.0, 4.2, 1.3), 24), ((5.6, 2.9, 1.65), (3.4, 6.4, 0.8), 18, 70), ((-2.6, -1.8, 6.8), (4.6, 5, 1.6), 26)])
CATALOG["wine2"] = dict(what=[(3.0, 2.55, "bar"), (5.7, 5.55, "bar"), *[(x, 6.8, "jarstand") for x in (6.7, 6.15, 5.6)], (2.15, 5.0, "planks"), (3.9, 6.75, "planks"), (3.7, 5.2, "wood")], more=wine2_more,
                        views=[((8.0, -2.4, 1.9), (4.0, 4.2, 1.2), 24), ((4.9, 3.1, 1.65), (3.7, 6.4, 0.9), 18, 70), ((-2.2, -1.6, 6.6), (4.4, 5, 1.6), 26)])
CATALOG["wine3"] = dict(what=[(5.2, 6.65, "bar"), *[(x, y, "jarstand") for x, y in ((6.2, 7.75), (6.2, 7.2), (5.65, 7.85), (6.25, 6.65))], (4.7, 2.75, "vine@reed"), (3.0, 6.8, "planks"), (5.6, 3.27, "wood")], more=wine3_more,
                        views=[((0.2, -1.6, 1.8), (5.0, 4.4, 1.2), 22), ((3.6, 5.2, 1.6), (5.6, 7.4, 0.8), 18, 60), ((10.6, -1.2, 6.2), (4.8, 5, 1.4), 26)])
