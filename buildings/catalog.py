"""What the shapes on the plans are, and what the plans leave out.

DEFAULT: what a colour on a plan stands for. CATALOG: for each plan, "what"
names single shapes by where they lie, "more" adds roofs, windows, tools and
goods, "land" is the ground it stands on (for pictures and checks)."""

import math
from types import SimpleNamespace

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import parts as P
from .masonry import orient, polys, prism
from .build import Warp
from .mesh import Mesh


def sub(b, *names):
    return [b.m[n] for n in names]


def end(s, sign=1):
    """The two ways along a shape's long side, as a unit vector."""
    a = math.radians(s.turn)
    return np.array([math.cos(a), math.sin(a)]) * sign


# ------------------------------------------------------ what a colour means

def k_skip(b, s):
    pass


def k_wall(b, s):
    b.walls.append((s.q, s.z0, s.z1))


def k_dry(b, s):
    b.dry.append((s.q, s.z0, s.z1))


def k_post(b, s, r=None):
    r = r or s.r
    z = s.z1 - 0.06
    for q in b.p.shapes:                                                   # a post ends in the rail of the roof it carries
        if b.key != "camp" and q["z0"] > 1.5 and q["col"] in ("reed", "cloth") and Polygon(q["pts"]).buffer(0.15).contains(Point(s.x, s.y)):
            z = q["z1"] - (0.04 if q["col"] == "cloth" else 0.12)
    P.bar(b.m["wood"], [(s.x, s.y, s.z0 - 0.25), (s.x, s.y, z)], [r * 1.08, r * 0.9], b.rng, P.WOOD, "timber" if r > 0.09 else "wood", 10, 0.012)
    b.hit(Point(s.x, s.y).buffer(r * 1.05, 3), s.z0, s.z1, "post")


def k_wood(b, s):
    if s.n == 8 and s.r < 0.15:
        return k_post(b, s)
    P.table(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1, s.turn, b.rng)
    b.table_hit(s, "table")


def k_bench(b, s):
    b.lay([(s.q, s.z0, s.z1)], style="squared", cap=0.42, name="bench")


def k_planks(b, s):
    """A plank bench on short legs."""
    P.table(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1, s.turn, b.rng, P.GREYWOOD, boards=max(1, round(s.d / 0.3)))
    b.table_hit(s, "bench")


def k_trough(b, s, water=True):
    """A trough cut from one block, or two for a long one."""
    n = 2 if s.w > 2.2 else 1
    f = P.frame((s.x, s.y), s.turn)
    for i in range(n):
        L = s.w / n - 0.02
        x = (-0.5 + (i + 0.5) / n) * s.w
        q = f(x, 0)
        b.prop(f"trough_{b.key}_{s.x:.0f}_{i}", q[0], q[1], 0, s.turn, solid=False, model={"as": "stone_trough", "size": [L, s.d, s.z1], "wall": 0.075, "deep": s.z1 * 0.5, "knock": 0.5})
        if water:
            c = [f(x + a * (L / 2 - 0.09), v * (s.d / 2 - 0.09), s.z1 - 0.11) for a, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            b.m["water"].add(c, [(0, 1, 2, 3)], "liquid", (0.05, 0.055, 0.045))
    b.hit(s.q, 0, s.z1, "trough")


def k_block(b, s):
    if s.n <= 8 and s.r < 0.25 and s.w < 0.6 and s.n == 8:
        return k_mooring(b, s)
    if s.w * s.d > 1.15 and s.z1 > 0.5:
        return k_pile(b, s)
    b.prop(f"slab_{b.key}_{s.x:.1f}_{s.y:.1f}", s.x, s.y, s.z0, s.turn, solid=False, model={"as": "cut_block", "size": [s.w, s.d, s.z1 - s.z0]})
    b.hit(s.q, s.z0, s.z1, "stone block")


def k_mooring(b, s):
    """A mooring stone: an upright basalt block, waisted by years of rope."""
    r, h = s.r, s.z1
    P.turned(b.m["stone"], [(0, s.z0 - 0.1), (r * 1.05, s.z0 - 0.1), (r * 1.0, s.z0 + h * 0.45), (r * 0.82, h * 0.62), (r * 0.84, h * 0.72), (r * 0.98, h * 0.86), (r * 0.8, h * 0.98), (0, h)], (s.x, s.y), 16, "basalt_worn", (0.5 * b.rng.uniform(0.85, 1.2),) * 3, b.rng, 0.07)
    b.hit(Point(s.x, s.y).buffer(r, 4), s.z0, h, "mooring stone")
    if b.rng.random() < 0.6:
        a = b.rng.uniform(0, 6.3)
        T = np.linspace(0, 4 * math.pi, 40)
        b_ = [(s.x + math.cos(a + t) * r * 0.98, s.y + math.sin(a + t) * r * 0.98, h * 0.67 + 0.012 * t / 6 - 0.02) for t in T]
        q = np.array([math.cos(a), math.sin(a)])
        tail = [(s.x + q[0] * (r + d) + 0.1 * math.sin(d * 5) * q[1], s.y + q[1] * (r + d) - 0.1 * math.sin(d * 5) * q[0], max(s.z0 + 0.012, h * 0.67 - d * 1.6)) for d in np.linspace(0.05, 0.8, 9)]
        P.bar(b.m["fittings"], b_ + tail, 0.013, b.rng, (0.4, 0.3, 0.17), "palm_rope", 6)


def k_pile(b, s):
    """A stack of dressed or rough blocks waiting to be laid."""
    r = b.rng
    f = P.frame((s.x, s.y), s.turn)
    rows = max(1, round(s.z1 / 0.42))
    h = s.z1 / rows
    for k in range(rows):
        nx, ny = max(1, round((s.w - 0.12 * k) / 0.82)), max(1, round(s.d / 0.55))
        for i in range(nx):
            for j in range(ny):
                if k == rows - 1 and k and r.random() < 0.4:
                    continue
                x, y = (-0.5 + (i + 0.5) / nx) * (s.w - 0.2 * k), (-0.5 + (j + 0.5) / ny) * (s.d - 0.1 * k)
                q = f(x + r.uniform(-0.02, 0.02), y + r.uniform(-0.02, 0.02))
                sx, sy = s.w / nx - 0.05, s.d / ny - 0.04
                v = r.randrange(3)
                b.prop(f"rough_{v}" if r.random() < 0.45 else f"cut_{v}", q[0], q[1], k * h, s.turn + r.uniform(-3, 3) + 180 * r.randrange(2), (sx / 0.8, sy / 0.5, h / 0.42), solid=False)
    b.hit(s.q, 0, s.z1, "block pile")


def k_pave(b, s, size=0.45, rise=None):
    shafts = unary_union([Polygon(h["pts"]).buffer(0.05) for h in b.p.shapes if h["col"] == "hole"])
    q = s.q.difference(shafts)                                             # a well's shaft goes down through its paving
    b.mason.pave(b.m["stone"], q, s.z1 + (rise or 0.02), size, "basalt_worn", 0.14, 0.012, 0.014, bed="mud_joint")
    if s.z1 > 0.06:
        prism(b.m["stone"], q.buffer(-0.05), 0, s.z1 - 0.08, "mud_joint")
    b.hit(s.q, 0, s.z1 + 0.02, "paving")


def k_goods(b, s, kind=None):
    if s.n >= 12:
        return b.jar(s.x, s.y, s.z1 - s.z0, s.r if s.z1 - s.z0 > 0.72 else None, s.z0)
    wares(b, s, kind)


def wares(b, s, kind=None):
    """Mats set out with baskets of goods."""
    r = b.rng
    f = P.frame((s.x, s.y), s.turn)
    b.prop("eating_mat", s.x, s.y, 0.008, s.turn, (s.w / 1.8, s.d / 1.1, 1), solid=False)
    for i in range(4):
        x = (-0.5 + (i + 0.5) / 4) * s.w
        q = f(x, r.uniform(-0.12, 0.12))
        n = r.choice(kind or ("basket_figs", "basket_lentils", "grape_basket", "fish_basket_a", "jar_b", "onions", "small_basket"))
        b.prop(n, q[0], q[1], 0.02, r.uniform(0, 360), 1.0 if n in ("jar_b", "onions", "fish_basket_a") else 1.25)
    b.hit(s.q, 0, 0.35, "wares")


def k_heap(b, s, mat="straw", rgb=(0.5, 0.4, 0.2), bits=500, bit=(0.05, 0.2), bit_mat=None, h=None):
    P.heap(b.m["fittings"], (s.x, s.y), s.r, h or s.z1, mat, rgb, b.rng, bits, bit, bit_mat=bit_mat, z=max(0.0, s.z0))
    b.heap_hit(s.x, s.y, s.r, h or s.z1, "heap", max(0.0, s.z0))


def k_ash(b, s):
    P.heap(b.m["fittings"], (s.x, s.y), s.r, 0.07, "ash", (0.5,) * 3, b.rng, 14, (0.03, 0.08), bit_mat="bark")


def k_oven(b, s, mouth=-90):
    P.oven(b.m["fittings"], (s.x, s.y), s.r, s.z1, b.rng, mouth)
    b.hit(Point(s.x, s.y).buffer(s.r, 5), 0, s.z1, "oven")


def k_reed(b, s):
    if s.z0 < 1.5:
        return k_heap(b, s)
    b.shades.append((s.q, s.z1))                                          # built once the walls are known: they may carry it
    b.hit(s.q, s.z0 - 0.02, s.z1, "reed roof")


def k_cloth(b, s, rgb=None):
    if s.z0 < 1.5:
        return k_mat(b, s)
    tops = [q for q in b.posts if s.q.buffer(0.15).contains(Point(q))]
    P.cloth_roof(b.m["roof"], s.q, s.z1, tops, b.rng, rgb or b.rng.choice((P.CLOTHS[3], P.CLOTHS[0], P.CLOTHS[4])))
    b.hit(s.q, s.z0 - 0.02, s.z1, "awning")


def k_mat(b, s):
    """A sleeping mat with a blanket."""
    t = s.turn
    b.prop(b.rng.choice(("bed_mat_a", "bed_mat_b", "patched_mat")), s.x, s.y, 0.004, t, (s.w / 1.75, min(1.1, s.d / 0.66), 1), solid=False)
    f = P.frame((s.x, s.y), t)
    q = f(s.w * 0.33, 0)
    b.prop(b.rng.choice(("blanket_a", "blanket_b", "blanket_c")), q[0], q[1], 0.022, t + 90, 0.85, solid=False)


def k_earth(b, s):
    if s.z0 > 1.5 or s.z1 <= 0 and s.w > 10:                               # a roof, or the ground itself
        return
    P.heap(b.m["fittings"], (s.x, s.y), s.r, s.z1, "mud_joint", (0.5,) * 3, b.rng, 30, (0.02, 0.05))


def k_firewood(b, s, long=None):
    """Split branches stacked in a pile."""
    r = b.rng
    f = P.frame((s.x, s.y), s.turn)
    n = max(3, int(s.w / 0.085))
    rows = max(2, int(s.z1 / 0.07))
    for k in range(rows):
        for i in range(n - k // 2):
            x = (-0.5 + (i + 0.5 + 0.25 * (k % 2)) / n) * s.w * (1 - 0.05 * k / rows)
            l = s.d * r.uniform(0.82, 1.08)
            z = 0.045 + k * s.z1 / rows
            o = r.uniform(-0.05, 0.05)
            P.bar(b.m["wood"], [f(x, o - l / 2, z), f(x + r.uniform(-0.03, 0.03), o, z + r.uniform(-0.01, 0.015)), f(x + r.uniform(-0.03, 0.03), o + l / 2, z)], r.uniform(0.024, 0.046), r, r.choice(((0.24, 0.18, 0.12), (0.32, 0.24, 0.16), (0.18, 0.14, 0.1))), "bark", 6)
    b.hit(s.q, 0, s.z1, "wood pile")


def k_timber(b, s, curved=0, rgb=P.NEWWOOD):
    """Sawn planks and logs stacked with sticks between, some curved for ribs."""
    r = b.rng
    f = P.frame((s.x, s.y), s.turn)
    for x in (-0.36, 0, 0.36):
        P.plank(b.m["wood"], f(x * s.w, -s.d / 2, 0.045), f(x * s.w, s.d / 2, 0.045), 0.1, 0.09, r, P.GREYWOOD, "timber")
    z, k = 0.09, 0
    while z < s.z1 - 0.04:
        t = r.choice((0.045, 0.06, 0.1))
        n = max(2, int(s.d / 0.24)) - (k > 1)
        for i in range(n):
            y = (-0.5 + (i + 0.5) / n) * s.d * 0.96
            e = [r.uniform(0, 0.12) * s.w for _ in range(2)]
            P.plank(b.m["wood"], f(-s.w / 2 + e[0], y, z + t / 2), f(s.w / 2 - e[1], y + r.uniform(-0.02, 0.02), z + t / 2), s.d / n * 0.86, t - 0.004, r, rgb)
        z += t
        k += 1
        if z < s.z1 - 0.08:
            for x in (-0.36, 0, 0.36):
                P.plank(b.m["wood"], f(x * s.w, -s.d / 2 * 0.95, z + 0.012), f(x * s.w, s.d / 2 * 0.95, z + 0.012), 0.05, 0.024, r, P.GREYWOOD)
            z += 0.024
    for i in range(curved):
        x = (-0.35 + 0.7 * i / max(1, curved - 1)) * s.w
        A = np.linspace(-0.2, 1.7, 9)
        P.bar(b.m["wood"], [f(x + 0.55 * math.cos(a), -s.d * 0.3 + 0.55 * math.sin(a), z + 0.05 + 0.045 * (i % 2)) for a in A], [0.05, 0.035], r, P.GREYWOOD, "timber", 7)
    b.hit(s.q, 0, s.z1, "timber")


def k_chest(b, s):
    b.prop("chest", s.x, s.y, 0, s.turn, (s.w / 0.7, s.d / 0.34, s.z1 / 0.36), solid=False)
    b.hit(s.q, s.z0, s.z1, "chest")


def k_rock(b, s, rough=0.2, mat="basalt"):
    k = min(s.w, s.d) * 0.28
    q = s.q.buffer(-k).buffer(k * 1.12, quad_segs=5)                       # weathered: no sharp corners
    big = s.z1 > 0.6
    k = min(1.0, min(s.w, s.d, 1.6 * s.z1) / 0.9)                          # small stones have small crags
    n = len(b.m["stone"].V)
    b.mason.rock(b.m["stone"], q, -0.15, s.z1 * (0.82 if big else 0.92), mat, rough * k * (1.4 if big else 1), seed=s.x * 31 + s.y, top=0.18 * k + 0.2 * big, step=0.2 * k, taper=0.3 if big else 0.14)
    b.hit_points(np.concatenate(b.m["stone"].V[n:]), "rock")


def k_crate(b, s, z=0.0):
    """Sacks set close together."""
    b.prop("sack_big" if s.z1 > 0.55 else "sack_b", s.x, s.y, s.z0, b.rng.uniform(0, 360), (s.w / 0.44, s.w / 0.44, s.z1 / (0.66 if s.z1 > 0.55 else 0.46)), solid=False)
    b.hit(s.q, 0, s.z1, "sack")


DEFAULT = dict(ground=k_skip, water=k_skip, pave=k_pave, stone=k_dry, block=k_block, wall=k_wall, low=k_dry, bench=k_bench, fire=k_oven, wood=k_wood, reed=k_reed,
               cloth=k_cloth, earth=k_earth, ash=k_ash, trough=k_trough, hole=k_skip, future=k_skip, goods=k_goods, rock=k_rock, white=k_skip, thorn=k_skip, plaster=k_skip)
CATALOG = {}


def kinds(name, prefix="k_"):
    """The builder for a named shape (k_) or a fixture (f_), from any group."""
    from . import catalog_farm, catalog_town, catalog_trade
    for m in (globals(), vars(catalog_town), vars(catalog_trade), vars(catalog_farm)):
        if prefix + name in m:
            return m[prefix + name]
    raise KeyError(name)

BLOCKS = {**{f"cut_{i}": {"as": "cut_block", "size": [0.8, 0.5, 0.42], "bevel": 0.02 + 0.004 * i} for i in range(3)}, **{f"rough_{i}": {"as": "rough_block", "size": [0.8 + 0.001 * i, 0.5, 0.42]} for i in range(3)}}


# ------------------------------------------------------ 1. harbor and quay

def k_ramp(b, s):
    """The boat ramp: cobbles sloping from the quay down under the water."""
    y0, y1 = 0.75, -4.3
    f = lambda V: V + np.column_stack([np.zeros((len(V), 2)), np.minimum(0, (V[:, 1] - 0.4) * 0.29)])
    m = Warp(b.m["stone"], f)
    b.mason.pave(m, s.q, 0.0, 0.3, "basalt_worn", 0.16, 0.015, 0.012)
    prism(m, s.q, -2.2, -0.03, "mud_joint", step=0.4)          # solid down to the lake bed
    for i in range(16):
        a, c = 0.4 - 0.3 * i, 0.1 - 0.3 * i
        b.hit(s.q.intersection(box(0, c, 60, a)), -1.6, (c - 0.4) * 0.29 + 0.04, "ramp")


def k_pool(b, s):
    """The fish pool: squared stones round water that comes in from the lake."""
    b.lay([(s.q.difference(Polygon(b._rect(39.8, 5.0, 2.4, 1.3, 2))), 0, s.z1)], style="squared", cap=0.4, name="pool rim")
    q = Polygon(b._rect(39.8, 5.0, 2.42, 1.32, 2))
    prism(b.m["water"], q, 0.0, 0.17, "liquid", (0.035, 0.055, 0.05))
    b.hit(q, 0, 0.17, "pool")


def k_counter(b, s):
    """A stall's plank counter on trestles, with goods on it."""
    P.table(b.m["wood"], (s.x, s.y), s.w, s.d, s.z1, s.turn, b.rng, P.GREYWOOD, trestle=True)
    b.table_hit(s, "counter", 0.08)
    f = P.frame((s.x, s.y), s.turn)
    for i, n in enumerate(b.rng.sample(["small_basket", "basket_figs", "bowl_wide", "jug", "basket_lentils", "bowl_a", "jar_b"], 5)):
        q = f(-0.42 * s.w + 0.21 * s.w * i, b.rng.uniform(-0.05, 0.05))
        b.prop(n, q[0], q[1], s.z1, b.rng.uniform(0, 360), 0.8 if n == "jar_b" else 1.0, solid=False)


def k_fishslab(b, s):
    """The open stall: a basalt slab on two blocks with the catch laid out."""
    f = P.frame((s.x, s.y), s.turn)
    b.prop("stall_slab", s.x, s.y, s.z1 - 0.14, s.turn, (s.w / 2, s.d / 0.7, 1), solid=False, model={"as": "cut_block", "size": [2.0, 0.7, 0.14], "bevel": 0.02})
    for x in (-0.33, 0.33):
        q = f(x * s.w, 0)
        b.prop("stall_foot", q[0], q[1], 0, s.turn + 90, 1.0, solid=False, model={"as": "rough_block", "size": [0.56, 0.36, s.z1 - 0.14]})
    b.hit(s.q, 0, s.z1, "stall")
    b.fish_on(s.x, s.y, s.z1, s.w, s.d, s.turn, 26)


def fish_on(b, x, y, z, w, d, turn, n):
    f = P.frame((x, y), turn)
    for i in range(n):
        c = i % (n // 2)
        q = f((-0.45 + 0.9 * (c + 0.5) / (n // 2)) * w, (-0.2 if i < n // 2 else 0.2) * d + b.rng.uniform(-0.02, 0.02))
        b.prop("market_fish", q[0], q[1], z + 0.002, turn + b.rng.uniform(-9, 9), b.rng.uniform(0.85, 1.15), solid=False, tilt=(90, "X"))


def harbor_before(b):
    b.fish_on = lambda *a: fish_on(b, *a)
    b.lib.c["models"]["market_fish"] = {"as": "fish"}


def harbor_more(b):
    r = b.rng
    # Quay and jetties are one body of dry stone, the steps cut into its front.
    for i, s in enumerate(b.p.shapes):
        if s["col"] == "pave":
            q = Polygon(s["pts"])
            pool = Polygon(b._rect(39.8, 5.0, 2.3, 1.2, 2))
            b.dry.append((q, s["z0"], 0.0))
        if s["col"] in ("pave", "stone") and s["z1"] <= 0:                 # its rubble footing goes on down into the lake bed
            prism(b.m["stone"], Polygon(s["pts"]).buffer(0).buffer(-0.12), -3.4, -1.4, "mud_joint", step=0.6)
    # Nets, baskets and gear along the quay and on the jetties.
    for x, y, n, k, t in ((5.8, 2.0, "net_heap", 1.4, 0), (15.0, 2.3, "fish_basket_a", 1.1, 0), (15.6, 2.0, "fish_basket_b", 1.1, 40), (14.6, 1.8, "net_heap_b", 1.2, 80), (22.0, 1.9, "rope_coil", 1.2, 0),
                          (35.6, 3.1, "salt_sack", 1.1, 0), (36.0, 3.5, "sack_b", 1.1, 60), (35.4, 3.7, "sack_b", 1.0, 20), (43.6, 2.2, "net_heap", 1.5, 30), (44.4, 3.4, "carry_basket", 1.1, 0), (28.2, 2.4, "carry_basket", 1.1, 15)):
        b.prop(n, x, y, 0.0, t, k)
    for x, y, n, k, t in ((7.9, -12.0, "fish_basket_a", 1.0, 0), (6.5, -6.2, "net_heap_b", 1.0, 0), (20.4, -15.6, "rope_coil", 1.1, 0), (18.7, -8.0, "carry_basket", 1.0, 0), (39.5, -7.2, "net_heap", 1.2, 0), (41.3, -4.0, "fish_basket_b", 1.0, 0)):
        b.prop(n, x, y, -0.1, t, k)
    for x, y, n, t in ((3.4, 3.0, "stone_anchor", 20), (26.0, 2.7, "stone_anchor", 75), (24.6, 2.4, "jar_a", 0), (25.0, 2.9, "jar_c", 0)):
        b.prop(n, x, y, 0, t)


def shore(level, foot, slope=0.32, line=None):
    """Land that falls away under the water south of a shore line."""
    g = line or (lambda x: 0 * x)
    return lambda x, y: foot + np.minimum(0, np.maximum(-2.2, (y - g(x)) * slope))


CATALOG["harbor"] = dict(
    default=dict(pave=k_skip), before=harbor_before, more=harbor_more, drystone=dict(style="dry", cap=0.62, foot=0),
    what=[(31.2, -1.8, "ramp"), (39.8, 5.0, "pool"), *[(x, y, "counter") for x, y in ((13.6, 4.55), (27.6, 4.25))], *[(x, y, "fishslab") for x, y in ((9, 5.0), (23, 4.7))]],
    land=dict(water=-0.95, height=lambda x, y: np.where(y > 6.3, -0.02, np.maximum(-0.02 - 0.4 * (6.3 - y) / 3.3 - 0.2 - 0.28 * np.clip(3 - y, 0, 99), -2.2 - 0.02 * np.clip(-y, 0, 40))), mat="shore"),
    views=[((-6, -14, 5.5), (16, 0, 0), 24), ((24, -40, 14), (24, 0, 0), 26), ((26, -2.6, 0.9), (12, 4, 0.6), 22), ((45.5, 1.8, 1.65), (28, 4.6, 0.8), 24), ((21.0, -24, 1.55), (18, 2, 0.4), 26), ((15.8, 1.6, 1.65), (9, 5.2, 0.7), 24)])


def pair_more(b):
    for x, y, n, k, t in ((3.5, -10.4, "rope_coil", 1.1, 0), (3.1, -4.8, "net_heap_b", 1.0, 0), (9.6, -8.9, "fish_basket_a", 1, 0), (3.6, -2.2, "oar", 1.0, 84)):
        b.prop(n, x, y, -0.2, t, k, solid=None if n != "oar" else False)
    b.prop("net_heap", 6.5, 2.2, -0.36, 0, 1.4)


CATALOG["pair"] = dict(
    what=[(7.2, 1.74, "skip@earth")],
    more=pair_more, drystone=dict(style="dry", cap=0.5, foot=0),
    land=dict(water=-0.95, height=lambda x, y: np.where(y > 0.9, -0.35, np.maximum(-2.0, -0.35 - 0.36 * (0.9 - y))), mat="shore"),
    views=[((-3, -13, 3.5), (6.5, -4, -0.4), 24), ((15, -15, 5), (6, -4, -0.4), 26), ((6.5, 4.4, 1.3), (6.4, -8, -0.4), 24)])


# ----------------------------------------------------------------- 2. wells

def k_curb(b, s, hole=0.42, square=False, style="squared", cap=0.36):
    """A well curb with its shaft; the shaft is lined and has water in it."""
    c = (s.x, s.y)
    H = Polygon(b._rect(*c, *hole, s.turn)) if square else Point(*c).buffer(hole, 8)
    q = s.q.difference(H)
    b.lay([(q, 0, s.z1)], style=style, cap=cap, name="well curb")
    ring = H.buffer(0.3, join_style="mitre").difference(H)
    b.lay([(ring, -3.0, 0.0)], style="field", cap="none", hit=False)
    b.holes.append(H.buffer(0.15))
    prism(b.m["water"], H.buffer(0.1), -2.6, -2.5, "liquid", (0.02, 0.028, 0.026))
    b.hit(H, 0, s.z1, "well mouth")


def bucket_on(b, x, y, z, rope_to=None):
    b.prop("bucket", x, y, z, b.rng.uniform(0, 360), 1.15, solid=True)


def well1_more(b):
    k_lid(b, SimpleNamespace(x=5.4, y=5.62, r=0.42), 0.62, 0.08, (5.1, 5.3, 0.62), "half open")
    b.prop("bucket", 4.63, 4.95, 0.62, 40, 1.0, solid=True)
    b.prop("rope_coil", 6.35, 5.15, 0.06, 0, 0.9)
    for x, y, z in ((3.05, 3.74, 0.5), (3.55, 3.95, 0.5)):
        b.prop("jar_a", x, y, z, 30, 0.82, solid=True)
    b.prop("jar_c", 2.55, 3.4, 0.0, 0, 1.0)


def well2_more(b):
    k_lid(b, SimpleNamespace(x=4.8, y=5.2, r=0.37), 0.7, 0.09, (4.8, 5.2, 0.7), "closed")
    b.prop("bucket", 5.75, 4.15, 0.05, 20, 1.15, solid=False)
    b.prop("rope_coil", 5.35, 4.05, 0.05, 0, 0.9)
    b.prop("jar_a", 2.7, 4.0, 0, 0, 1.0)


def k_ringstone(b, s, hole=0.4, foot=0.0):
    """One great stone with a hole through it, its rim grooved by ropes: the
    collar stone of a well. foot: height of the low wall it lies on."""
    n = 96
    r = b.rng
    edge = s.q.exterior
    R = np.array([edge.interpolate(t, True).coords[0] for t in np.linspace(0, 1, 480, endpoint=False)]) - s.c
    if foot:
        b.lay([(s.q.buffer(-0.03).difference(Point(s.x, s.y).buffer(hole + 0.03, 8)), 0, foot)], style="field", name="well wall")
    A = np.linspace(0, 2 * math.pi, n, endpoint=False)
    out = np.interp(A, np.sort(np.arctan2(R[:, 1], R[:, 0]) % (2 * math.pi)), np.linalg.norm(R, axis=1)[np.argsort(np.arctan2(R[:, 1], R[:, 0]) % (2 * math.pi))], period=2 * math.pi)
    out = (out + np.roll(out, 1) + np.roll(out, -1)) / 3
    grooves = [r.uniform(0, 6.3) for _ in range(9)]
    g = sum(np.exp(-((((A - q + math.pi) % (2 * math.pi)) - math.pi) / 0.035) ** 2) for q in grooves)
    top = s.z1
    rows = [(out - 0.02, foot, 0), (out * 1.01, foot + (0.05 if foot else 0.2), 0), (out * 0.99, top - 0.06, 0), (out - 0.05, top, 0), (np.full(n, hole + 0.09), top - 0.005, 0.25), (np.full(n, hole + 0.02) + 0.045 * g, top - 0.05, 1.0), (np.full(n, hole) + 0.03 * g, top - 0.16, 0), (np.full(n, hole), foot - 0.02 if foot else -0.2, 0)]
    V = np.concatenate([np.column_stack([s.x + np.cos(A) * q, s.y + np.sin(A) * q, np.full(n, z) - 0.03 * k * g]) for q, z, k in rows])
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)]
    b.m["stone"].add(V, F, "basalt_worn", (0.5,) * 3, True)
    H = Point(s.x, s.y).buffer(hole, 8)
    b.lay([(H.buffer(0.3).difference(H), -3.0, -0.02)], style="field", cap="none", hit=False)
    b.holes.append(H.buffer(0.15))
    prism(b.m["water"], H.buffer(0.1), -2.6, -2.5, "liquid", (0.02, 0.028, 0.026))
    b.hit(s.q, 0, top, "well stone")


def k_lid(b, s, z=0.0, thick=0.0, over=None, state="open"):
    """A well's stone lid, a thing of its own. over: the middle of the mouth it closes."""
    m = Mesh()
    P.drum(m, (s.x, s.y), s.r, z, z + (thick or s.z1), b.rng, "basalt_worn", seg=40, lump=0.03)
    b.lids.append((m, (s.x, s.y, z), over, state))
    b.hit(Point(s.x, s.y).buffer(s.r, 6), z, z + (thick or s.z1), "stone lid")


def well3_more(b):
    bucket_on(b, 5.95, 4.35, 0.56)
    b.prop("jar_a", 7.2, 7.6, 0, 0, 1.0)
    b.prop("jar_b", 4.2, 8.68, 0.42 * 0, 0, 1.0)


CATALOG["well1"] = dict(what=[(5.1, 5.3, "ringstone@stone", dict(hole=0.32, foot=0.32)), (3.3, 3.8, "block")], more=well1_more, views=[((9.6, 1.0, 1.9), (4.6, 5.6, 0.3), 26), ((3.4, 6.6, 1.65), (5.2, 5.2, 0.3), 24)])
CATALOG["well2"] = dict(what=[(4.8, 5.2, "ringstone@stone", dict(hole=0.28, foot=0.44))], more=well2_more,
                        views=[((9.4, 0.6, 1.9), (4.8, 5.6, 0.6), 26), ((3.0, 3.4, 1.65), (5, 5.3, 0.7), 24)])
CATALOG["well3"] = dict(what=[(5.4, 4.8, "ringstone@block"), (3.0, 6.9, "lid", dict(over=(5.4, 4.8, 0.55)))], more=well3_more, views=[((9.6, 0.8, 1.9), (4.8, 5.4, 0.2), 26), ((4.2, 3.7, 1.6), (5.4, 4.8, 0.4), 28)])


# --------------------------------------------------------------- 4. ovens

def dough(b, x, y, z, w, d, t):
    f = P.frame((x, y), t)
    for i in range(4):
        q = f((-0.3 + 0.2 * i) * w, 0.12 * d * (-1) ** i)
        P.turned(b.m["fittings"], [(0.0, 0.0), (0.075, 0.0), (0.085, 0.02), (0.06, 0.045), (0.0, 0.05)], (q[0], q[1], z), 18, "linen", (0.6, 0.5, 0.36), b.rng, 0.05)


def oven1_more(b):
    dough(b, 1.55, 1.75, 0.7, 0.75, 0.55, 10)
    b.prop("kneading_trough", 2.35, 1.0, 0, 15, 1.0, solid=False)
    b.prop("broom", 2.95, 3.96, 0, 0, 1.0, tilt=(-9, "X"), solid=False)
    b.prop("jar_b", 0.75, 1.15, 0, 0, 1.0)
    b.prop("carry_basket", 4.7, 2.5, 0, 0, 1.0)


def oven2_more(b):
    dough(b, 0.75, 1.6, 0.6, 0.6, 1.2, 93)
    b.prop("jar_a", 0.65, 2.65, 0, 0, 1.0)
    b.prop("broom", 2.4, 4.12, 0, 0, 1.0, tilt=(-8, "X"), solid=False)
    b.prop("carry_basket", 4.6, 1.75, 0, 0, 1.0)


def k_sunkoven(b, s):
    """An oven sunk in the floor to half its height, a stone kerb round it."""
    P.oven(b.m["fittings"], (s.x, s.y, 0.0), s.r, s.z1, b.rng, -90)
    b.hit(Point(s.x, s.y).buffer(s.r, 5), 0, s.z1, "oven")


def oven3_more(b):
    b.p.gaps.append(([(1.72, 0.84), (2.72, 0.87), (2.72, 1.29), (1.72, 1.26)], 2.2, 1.0))
    b.door((2.22, 1.07), head=1.86)
    b.roof(2.2, parapet=0, spare=0.16)
    b.window(4.68, 2.6, 90, 0.3, 1.5, 0.36)
    b.prop("carry_basket", 1.05, 2.55, 0.4, 0, 0.9)
    b.prop("bowl_wide", 1.05, 3.4, 0.4, 0, 1, solid=True)
    b.prop("firewood", 4.1, 2.6, 0, 80, 1.0, solid=False)


CATALOG["oven1"] = dict(what=[(1.55, 1.75, "block"), (3.9, 3.5, "firewood")], more=oven1_more, views=[((5.6, -0.6, 1.8), (2.4, 3.0, 0.4), 28), ((3.2, 1.2, 1.6), (2.0, 3.3, 0.6), 24)])
CATALOG["oven2"] = dict(what=[(4.5, 3.3, "firewood")], more=oven2_more, views=[((5.9, -1.4, 1.8), (2.4, 3.0, 0.8), 26), ((2.6, 1.2, 1.6), (2.4, 3.6, 0.6), 22)])
CATALOG["oven3"] = dict(what=[(2.9, 3.35, "sunkoven@fire"), (4.1, 1.75, "firewood")], more=oven3_more,
                        views=[((5.8, -3.2, 1.9), (2.5, 2.6, 1.0), 26), ((2.2, 1.6, 1.55), (3.0, 3.6, 0.4), 18, 60), ((-2.5, -2.5, 4.6), (2.6, 2.6, 1.0), 28)])


# ---------------------------------------------------- 3. synagogue building site

def k_future(b, s):
    """A column place marked out with pegs and a cord."""
    R = np.array(s.q.exterior.coords)[:-1]
    k = max(1, len(R) // 8)
    R = R[::k]
    for p in R:
        P.bar(b.m["wood"], [(*p, -0.1), (*p, 0.16)], [0.014, 0.018], b.rng, P.NEWWOOD, "wood", 6)
    P.bar(b.m["fittings"], [(*p, 0.12) for p in (*R, R[0])], 0.004, b.rng, (0.6, 0.55, 0.42), "twine", 4)


def k_base(b, s):
    """The first course of a column: a base stone with a rounded foot and a drum begun on it.
    The four at the corners are heart-shaped, as at Gamla."""
    q = orient(s.q)
    prism(b.m["stone"], q.buffer(0.07), -0.1, 0.12, "basalt", (0.5,) * 3, ease=0.02)
    if s.n > 6:
        prism(b.m["stone"], q, 0.12, s.z1 + 0.35, "basalt", (0.56,) * 3, ease=0.02)
        h = s.z1 + 0.35
    else:
        P.turned(b.m["stone"], [(0.4, 0.12), (0.425, 0.16), (0.4, 0.205), (0.345, 0.22), (0.345, s.z1 + 0.3), (0.33, s.z1 + 0.32), (0.0, s.z1 + 0.32)], (s.x, s.y), 40, "basalt", (0.56,) * 3, b.rng)
        h = s.z1 + 0.32
    b.hit(s.q.buffer(0.05), 0, h, "column base")


def k_drum(b, s):
    """A column shaft lying on wooden rollers."""
    u = end(s)
    r = 0.31
    c = s.c
    a, e = c - u * s.w / 2, c + u * s.w / 2
    P.bar(b.m["stone"], [(*a, 0.12 + r), (*(a + u * 0.02), 0.12 + r), (*(e - u * 0.02), 0.12 + r), (*e, 0.12 + r)], [r * 0.95, r, r, r * 0.95], b.rng, (0.56,) * 3, "basalt", 36)
    n = np.array([-u[1], u[0]])
    for t in (-0.7, -0.1, 0.55, 1.35):
        q = c + u * t
        P.bar(b.m["wood"], [(*(q - n * 0.55), 0.06), (*(q + n * 0.55), 0.06)], 0.058, b.rng, P.GREYWOOD, "timber", 10)
    b.hit(s.q, 0, 0.74, "column shaft")


def k_porch(b, s):
    b.lay([(s.q, 0, s.z1)], style="block", cap=0.6, name="porch footing")


def k_tiers(b, s):
    b.tiers.append((s.q, 0, s.z1))


def k_sledge(b, s):
    """A stone sledge: two runners, cross pieces, a block lashed on it, a drag rope."""
    f = P.frame((s.x, s.y), s.turn)
    for y in (-0.4, 0.4):
        P.plank(b.m["wood"], f(-1.05, y, 0.075), f(0.85, y, 0.075), 0.13, 0.15, b.rng, P.GREYWOOD, "timber")
        P.plank(b.m["wood"], f(0.84, y, 0.075), f(1.12, y, 0.2), 0.12, 0.13, b.rng, P.GREYWOOD, "timber")
    for x in (-0.8, -0.35, 0.1, 0.6):
        P.plank(b.m["wood"], f(x, -0.52, 0.185), f(x, 0.52, 0.185), 0.14, 0.07, b.rng, P.GREYWOOD)
    q = f(-0.15, 0)
    b.prop("cut_1", q[0], q[1], 0.22, s.turn, (1.15, 1.2, 1.1), solid=False)
    P.bar(b.m["fittings"], [f(1.05, -0.4, 0.2), f(1.3, -0.1, 0.03), f(1.6, 0.2, 0.02), f(2.0, 0.0, 0.02), f(2.4, 0.25, 0.02)], 0.014, b.rng, (0.4, 0.3, 0.17), "palm_rope", 6)
    b.hit(s.q, 0, 0.68, "sledge")


def k_mudpit(b, s):
    """A ring of earth with wet mud mixed in it, straw beside."""
    P.turned(b.m["fittings"], [(s.r * 1.12, -0.03), (s.r * 1.0, 0.13), (s.r * 0.86, 0.16), (s.r * 0.74, 0.08), (0.0, 0.07)], (s.x, s.y), 40, "mud_joint", (0.5,) * 3, b.rng, 0.05)
    P.turned(b.m["fittings"], [(s.r * 0.77, 0.075), (s.r * 0.3, 0.1), (0.0, 0.085)], (s.x, s.y), 40, "clay_wet", (0.5,) * 3, b.rng, 0.08)
    b.hit(s.q, 0, 0.15, "mud pit")


def syn_before(b):
    b.lib.c["models"].update(BLOCKS)
    b.tiers = []


def syn_more(b):
    r = b.rng
    step = 0.35                                                            # every wall stops at a full course
    b.walls = [(q, a, max(1, round(z / step)) * step) for q, a, z in b.walls]
    # benches, half laid
    zs = sorted({q[2] for q in b.tiers})
    b.lay(b.tiers, style="squared", cap=0.5, name="benches")
    # the hauling ramp: one long slope of packed earth along the south wall
    q = Polygon([(6, 0.5), (15, 0.5), (15, 1.92), (6, 1.76)])
    f = lambda V: np.column_stack([V[:, :2] + 0, np.where(V[:, 2] > 0, V[:, 2] * np.clip((V[:, 0] - 5.9) / 8.9, 0.02, 1), V[:, 2])])
    prism(Warp(b.m["fittings"], f), q, -0.1, 1.38, "mud_joint", ease=0.06, wob=0.05, rng=r, step=0.3, smooth=False)
    prism(Warp(b.m["fittings"], lambda V: f(V) + [0, 0, 0.012]), q.buffer(-0.12), 1.2, 1.385, "earth", step=0.4)
    for i in range(30):
        b.hit(box(6 + 0.3 * i, 0.5, 6.3 + 0.3 * i, 1.9), 0, 1.38 * (0.3 * i + 0.25) / 8.9, "ramp")
    # tools and work about the site
    for x, y, n, t, k in ((8.6, 21.9, "stone_chips", 0, 1.6), (13.0, 22.4, "stone_chips", 60, 1.4), (11.0, 22.7, "mason_square", 30, 1), (9.7, 22.3, "mason_hammer", 80, 1), (10.0, 22.2, "iron_point", 10, 1), (4.2, 14.9, "rope_coil", 0, 1.3),
                          (1.2, 7.6, "straw_heap", 0, 0.8), (3.9, 7.4, "mattock", 50, 1), (4.3, 4.2, "jar_a", 0, 1.1), (3.9, 3.9, "jar_c", 0, 1.1), (13.5, 7.2, "stone_chips", 0, 1.5), (16.9, 14.2, "bucket", 0, 1.1), (3.6, 13.0, "carry_basket", 0, 1.2)):
        b.prop(n, x, y, 0, t, k)
    b.prop("water_skin", 1.75, 23.4, 0.7, 0, 1, solid=False)
    b.prop("cubit_rod", 2.7, 23.45, 0.71, 88, 1, solid=False)
    b.prop("mallet", 2.95, 23.4, 0.7, 40, 1, solid=False)
    b.prop("stool", 2.4, 22.8, 0, 0, 1.1)
    # a pole scaffold where the north wall is being raised
    for x in (12.4, 14.4, 16.4, 18.4):
        P.bar(b.m["wood"], [(x, 22.35, -0.3), (x, 22.35, 3.0)], [0.055, 0.045], r, P.GREYWOOD, "wood", 8, 0.012)
        P.bar(b.m["wood"], [(x, 22.45, 1.28), (x, 21.25, 1.28)], 0.04, r, P.GREYWOOD, "wood", 8)
        b.hit(Point(x, 22.35).buffer(0.06, 3), 0, 3.0, "scaffold pole")
    P.bar(b.m["wood"], [(12.1, 22.28, 1.22), (18.7, 22.28, 1.22)], 0.04, r, P.GREYWOOD, "wood", 8, 0.01)
    b.hit(box(12.1, 22.2, 18.7, 22.5), 1.16, 1.34, "scaffold")
    b.hit(box(12.1, 22.22, 18.7, 22.34), 2.24, 2.35, "scaffold")
    P.bar(b.m["wood"], [(12.1, 22.28, 2.3), (18.7, 22.28, 2.3)], 0.035, r, P.GREYWOOD, "wood", 8, 0.01)
    for y in (21.45, 21.68, 21.91, 22.14):
        P.plank(b.m["wood"], (12.15, y, 1.34), (18.65, y + 0.02, 1.34), 0.21, 0.045, r, P.GREYWOOD)
    b.hit(box(12.15, 21.34, 18.65, 22.25), 1.24, 1.37, "scaffold")
    b.prop("bucket", 13.3, 21.9, 1.365, 0, 1.1, solid=False)
    b.prop("cut_0", 17.2, 21.8, 1.365, 90, (0.8, 0.8, 0.8), solid=False)
    P.ladder(b.m["wood"], (11.35, 21.95, 0), (12.2, 21.95, 1.75), 0.42, (0, 1), r)
    b.hit(box(11.3, 21.7, 12.1, 22.2), 0, 1.2, "ladder")


CATALOG["synagogue"] = dict(
    before=syn_before, more=syn_more, masonry=dict(style="block", name="wall", cap=0.7),
    what=[*[(9.1 + .02 * y, y, "future") for y in (5.9, 9.6)], (12.6 + .02 * 5.9, 5.9, "future"), (16.1 + .02 * 5.9, 5.9, "future"), (16.1 + .02 * 9.6, 9.6, "future"),
          *[(x + .02 * y, y, "base") for x, y in ((9.1, 13.3), (9.1, 16.9), (12.6, 16.9), (16.1, 13.3), (16.1, 16.9))], (14.0, 13.9, "drum"), (2.6, 11.4, "sledge"), (2.6, 5.9, "mudpit"), (18.6, 23.7, "timber"),
          (21.45, 8.3, "porch"), (21.5, 12.6, "porch"), *[(12.8, 20.05 - .45 * i, "tiers") for i in range(3)], (5.95, 16.75, "tiers"), *[(6.56 + 1.12 * i, 1.16, "skip") for i in range(8)]],
    land=dict(mat="lane"),
    views=[((-5, -9, 9.5), (12, 13, 0), 26), ((23.0, 9.6, 1.75), (8, 13, 0.6), 22), ((12.9, 6.4, 1.65), (12.4, 18, 0.6), 22), ((8.0, 18.4, 1.5), (9.6, 16.6, 0.3), 24), ((3.5, 24.6, 1.75), (14, 22, 0.9), 24)])
