"""Rough stone steps against a wall, up to a flat roof.

Each stair in params["stairs"] is a solid flight built against a wall face,
laid the same way as the house walls (house/walls.py):
  * every step's tread is a row of large and medium cut stones across the
    stair, set top-flush, their fronts making the riser, with small stones
    chinked into the joints;
  * the open side of the flight is a rubble face under the treads: courses
    of random height (not tied to the steps), runs of large and medium cut
    stones of random length, now and then two stacked or a slot left open,
    then a fill pass that packs medium stones into the gaps, each grown to
    fit, and small stones into what is left;
  * a mud core inside.
The top step comes level with the roof's mud, and the parapet straight
ahead of it is left open, so the climber walks on without turning
(roofs.plan_roofs). A stair with a "landing" has a deeper top step instead:
the climber turns there and steps over the wall it runs along, so the
parapet is open on that side, and the flight's far end is a stone face too.
"both_faces" is for a flight beside a wall lower than itself, "end_face" for
one whose far end stands free of any wall.
A "guard" ({"margin": extra room beside the landing}) carries the roof's
parapet on round an open landing, along its outer edge and across its far
end (roofs._stations); the masonry is built out under it, so it takes
nothing from the landing.
"""

import math

import numpy as np
from mathutils.bvhtree import BVHTree

from . import crooked, roofs
from .walls import _global_levels, _make_cut_prototypes, _make_prototypes, _StoneMesh


def plan(st, mud_top):
    """Plan-view frame and sizes for one stair."""
    foot = np.asarray(st["foot"], float)
    d = np.asarray(st["dir"], float)
    d /= np.linalg.norm(d)
    o = np.asarray(st["out"], float)
    o /= np.linalg.norm(o)
    n = st["risers"]
    return foot, d, o, n, mud_top / n, st["tread"]


def run(st):
    """Length of the flight; the top step may be deeper, as a landing."""
    n, t = st["risers"], st["tread"]
    return (n - 1) * t + st["landing"] if "landing" in st else n * t


def gap_segment(st, mud_top):
    """Where the parapet must stay open: straight ahead of the top step, so
    the climber walks on without turning, across the stair's width plus
    st['parapet_gap'] = [extra on the open side, extra on the wall side]."""
    foot, d, o, n, rise, tread = plan(st, mud_top)
    g_open, g_wall = st["parapet_gap"]
    if "landing" in st:                # beside the landing: extra beyond it, extra before it
        L = run(st)
        return foot + d * (L - st["landing"] - g_wall), foot + d * (L + g_open)
    end = foot + d * n * tread
    return end - o * g_wall, end + o * (st["width"] + g_open)


def guard(st, T):
    """The guard round an open landing, in the stair's own frame: it stands
    from s0 (where the way up comes in) to s1 along the flight and w1 out
    from the wall, all at its inner face; T: how thick it is."""
    if "guard" not in st:
        return None
    g_open, g_wall = st["parapet_gap"]
    L = run(st)
    return {"s0": L - st["landing"] - g_wall, "s1": L + g_open, "w1": st["width"] + st["guard"]["margin"], "T": T}


def guard_poly(st, T, s=0.0, back=0.0):
    """Plan outline (counter-clockwise) of the block a guarded landing stands on, grown by
    s, and reaching `back` behind the wall's face."""
    g = guard(st, T)
    foot, d, o = (np.asarray(st[k], float) for k in ("foot", "dir", "out"))
    a, b, w = g["s0"] - s, g["s1"] + T + s, g["w1"] + T + s
    P = np.array([foot + d * x + o * y for x, y in ((a, -back), (b, -back), (b, w), (a, w))])
    return P if d[0] * o[1] - d[1] * o[0] > 0 else P[::-1]


def guard_boxes(st, T, z0, z1):
    """The guard as two plain boxes (8 corners each), for collision."""
    g = guard(st, T)
    if g is None:
        return []
    foot, d, o = (np.asarray(st[k], float) for k in ("foot", "dir", "out"))
    return [np.array([(*(foot + d * s + o * w), z) for s in ss for w in ww for z in (z0, z1)])
            for ss, ww in (((g["s0"], g["s1"] + T), (g["w1"], g["w1"] + T)), ((g["s1"], g["s1"] + T), (0.0, g["w1"] + T)))]


def _rot(roll, tilt, yaw):
    """Small rotation in a stone's own frame (x along, y out of the face, z up)."""
    cr, sr = math.cos(roll), math.sin(roll)
    ct, st = math.cos(tilt), math.sin(tilt)
    cy, sy = math.cos(yaw), math.sin(yaw)
    Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    Rx = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


def _drop_loose(sm, core):
    """Leave out the chips that touch neither the mud, the ground nor a
    stone that does."""
    trees = [BVHTree.FromPolygons(v.tolist(), f.tolist()) for v, f in zip(sm.verts, sm.faces)]
    mud = BVHTree.FromPolygons([tuple(v) for v in core.v], core.f)
    held = [bool(t.overlap(mud)) or v[:, 2].min() < 0.01 for t, v in zip(trees, sm.verts)]
    lo, hi = np.array([v.min(0) for v in sm.verts]), np.array([v.max(0) for v in sm.verts])
    for i in [i for i, h in enumerate(held) if not h]:
        near = np.where(((lo < hi[i]) & (hi > lo[i])).all(1))[0]
        if not any(held[j] and trees[i].overlap(trees[j]) for j in near):
            sm.verts[i] = None


def build_stairs(params, collection, rng):
    """All stairs: one stone object and one mud-core object each."""
    sw = params["stone_walls"]
    f = sw["fill"]
    cfg = params["stair_stones"]
    protos = _make_cut_prototypes(sw["prototypes"], sw["cut_shape"], rng)
    mediums = _make_cut_prototypes(sw["prototypes"], f["medium_shape"], rng)
    pebbles = _make_prototypes(sw["pebble_prototypes"], sw["pebble_shape"], rng)
    fillers = _make_prototypes(sw["prototypes"] // 2, f["shape"], rng)
    mud_top, wall_top = (roofs.heights(params)[k] for k in ("mud_top", "wall_top"))
    var = sw["colors"]["basalt_variation"]
    rad = math.radians
    up = np.array([0.0, 0.0, 1.0])
    out = {}
    for st in params["stairs"]:
        foot, d, o, n, rise, tread = plan(st, mud_top)
        d3, o3 = np.array([*d, 0.0]), np.array([*o, 0.0])
        W, L, sink = st["width"], run(st), cfg["sink"]
        G = guard(st, params["roofs"]["parapet_thickness"])
        sm = _StoneMesh()

        def pt(s, w, z):
            p = foot + d * s + o * w
            return np.array([p[0], p[1], z])

        def shade(k=1.0):
            return k + var * rng.uniform(-1, 1)

        # ---------------------------------------------------------- treads
        # Frame for tread stones: x across the stair (o), y out of the riser
        # (-d, the stone's best face), z up.
        TF = np.column_stack([o3, -d3, up])
        body_top = []            # per step: bottom of its outermost tread stone
        bed_top = []             # per step: highest bottom of any of its tread stones

        def tread_chink(s, w, z, ps, axis):
            """A small stone in a tread joint (axis 'top' lies flat in the
            tread, 'front' sits in the riser face)."""
            if axis == "top":
                c = pt(s, w, z - ps * 0.3)
                m = TF @ _rot(0, rad(90), rad(rng.uniform(-40, 40))) @ \
                    np.diag([ps, ps * sw["pebble_flatten"], ps * rng.uniform(0.6, 1.0)])
            else:
                c = pt(s + ps * 0.5 - sw["pebble_recess"], w, z)
                m = TF @ _rot(rad(rng.uniform(-40, 40)), 0, 0) @ \
                    np.diag([ps, ps * sw["pebble_flatten"], ps * rng.uniform(0.6, 1.0)])
            sm.add(pebbles[rng.randrange(len(pebbles))], m, c, shade(1.25))

        for j in range(n):
            zt = (j + 1) * rise
            s0 = j * tread - rng.uniform(*cfg["nosing"])
            s1 = (j + 1) * tread
            outer_bottom, bed = None, -1e9
            rows = [(s0, s1)]
            if j == n - 1 and "landing" in st:
                s1 = G["s1"] + 0.05 if G else L          # bedded under the guard's foot
                cuts = np.linspace(s0, s1, max(1, round((s1 - s0) / cfg["landing_row"])) + 1)
                rows = list(zip(cuts, cuts[1:]))
            wide = W
            if G and j == n - 1:
                W = G["w1"] + 0.05
            for r0, r1 in rows:
                w = 0.0
                while W - w > 1e-3:
                    big = rng.random() < cfg["large_share"]
                    wd = rng.uniform(*(cfg["tread_large"] if big else cfg["tread_medium"]))
                    if W - (w + wd) < cfg["tread_medium"][0]:
                        wd = W - w
                    gap = rng.uniform(*sw["joint_gap"])
                    h = rise * rng.uniform(*cfg["tread_height"]) + (sink if j == 0 else 0.0)
                    ztop = zt + rng.uniform(*cfg.get("tread_uneven", (-0.004, 0.008)))
                    R = _rot(rad(rng.uniform(-2, 2)), rad(rng.uniform(-2, 2)), rad(rng.uniform(-3, 3)))
                    m = TF @ R @ np.diag([wd - gap, r1 - r0 - gap, h - gap])
                    sm.add((protos if big else mediums)[rng.randrange(len(protos))], m,
                           pt((r0 + r1) / 2, w + wd / 2, ztop - h / 2), shade())
                    bed = max(bed, ztop - h)
                    if w + wd >= W - 1e-6:
                        outer_bottom = ztop - h if outer_bottom is None else min(outer_bottom, ztop - h)
                    w += wd
                    if w < W - 1e-3:
                        # Small stones packed into the joint, on top and in the riser.
                        if rng.random() < cfg["joint_chink"]:
                            tread_chink(rng.uniform(r0 + 0.04, r1 - 0.04), w, zt,
                                        rng.uniform(*sw["pebble_size"]), "top")
                        if r0 == s0 and rng.random() < cfg["joint_chink"]:
                            tread_chink(s0, w, rng.uniform(zt - rise * 0.8, zt - 0.03),
                                        rng.uniform(*sw["pebble_size"]), "front")
                    # A stone a little shorter than the step leaves a seam under
                    # it in the riser: chink it.
                    if r0 == s0 and h < rise * 0.93 and j > 0 and rng.random() < sw["void_fill_chance"]:
                        ps = min(rng.uniform(*sw["pebble_size"]), (zt - h - j * rise) * 1.6 + 0.02)
                        tread_chink(s0, w - wd / 2, j * rise + (zt - h - j * rise) / 2, ps, "front")
            W = wide
            body_top.append(outer_bottom)
            bed_top.append(bed)

        def face(pt, SF, W, L, n, tread, body_top, marks, limits):
            """Lay one upright rubble face. SF: x along it, y out of it, z up;
            pt(s, w, z) with the face at w = W. It reaches up to body_top[j]
            over each tread-long stretch j. marks: stones already standing in
            it; limits(z0, z1): the stretch still free between two heights."""
            laid = list(marks)

            def top_at(s):
                j = min(int(s / tread), n - 1)
                return body_top[j]

            def chink(sc, zc, ps):
                c = pt(sc, W - ps / 2 - sw["pebble_recess"], zc)
                m = SF @ _rot(rad(rng.uniform(-40, 40)), 0, 0) @ \
                    np.diag([ps, ps * sw["pebble_flatten"], ps * rng.uniform(0.6, 1.0)])
                sm.add(pebbles[rng.randrange(len(pebbles))], m, c, shade(1.25))
                laid.append((sc, zc, ps / 2, ps * 0.4))

            def place(s0, s1, z0, z1):
                gap = rng.uniform(*sw["joint_gap"])
                Ls = max(s1 - s0 - gap, 0.04)
                H = max((z1 - z0) * (1 - rng.uniform(*sw["height_shrink"])) - gap, 0.04)
                D = rng.uniform(*sw["stone_depth"])
                off = W - D / 2 + rng.uniform(*sw["bulge"])
                slack = max(0.0, (z1 - z0) - H - gap)
                zc = z0 + gap / 2 + H / 2 + rng.uniform(0, slack)
                zc += rng.uniform(-sw["z_jitter"], sw["z_jitter"])
                zc = min(zc, z1 - H / 2)
                R = _rot(rad(rng.uniform(-sw["roll_deg"], sw["roll_deg"])),
                         rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"])),
                         rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"])))
                sc = (s0 + s1) / 2
                sm.add(protos[rng.randrange(len(protos))], SF @ R @ np.diag([Ls, D, H]),
                       pt(sc, off, zc), shade())
                laid.append((sc, zc, Ls / 2, H / 2))
                if rng.random() < sw["pebble_chance"]:
                    ps = rng.uniform(*sw["pebble_size"])
                    chink(s1, rng.uniform(z0 + ps / 2, max(z0 + ps / 2, z1 - ps / 2)), ps)
                void = z1 - (zc + H / 2)
                if void > sw["pebble_size"][0] * 0.7:
                    for _ in range(max(1, int(Ls / 0.14))):
                        if rng.random() < sw["void_fill_chance"]:
                            ps = min(rng.uniform(*sw["pebble_size"]), void * 1.15)
                            chink(rng.uniform(s0 + ps / 2, max(s0 + ps / 2, s1 - ps / 2)),
                                  z1 - void / 2, ps)

            def lay(a, b, z0, z1, lengths=None):
                lengths = lengths or sw["stone_length"]
                pos, lmin, lmax = a, sw["min_stone"] * 0.7, lengths[1]
                while b - pos > 1e-3:
                    rem = b - pos
                    l = rng.uniform(*lengths)
                    if rem - l < lmin:
                        l = rem if rem <= lmax * 1.3 else rem / 2
                    h = z1 - z0
                    if lengths is sw["stone_length"] and h >= sw["stack_min_course"] \
                            and rng.random() < sw["stack_chance"]:
                        zm = z0 + h * rng.uniform(0.38, 0.62)
                        lay(pos, pos + l, z0, zm, sw["stack_length"])
                        lay(pos, pos + l, zm, z1, sw["stack_length"])
                    elif rng.random() < sw["skip_chance"]:
                        pass                        # left open for the fill pass
                    else:
                        place(pos, pos + l, z0, z1)
                    pos += l

            levels = _global_levels(sw, max(body_top), rng)
            for z0, z1 in zip(levels, levels[1:]):
                z0 = -sink if z0 == 0.0 else z0
                # Walk the steps: where the treads stand above the whole course,
                # one run; under a step that cuts into the course, a shorter
                # run up to the tread (if there is room); else leave it to fill.
                a, lim = None, limits(z0, z1)
                for j in range(n + 1):
                    full = j < n and body_top[j] >= z1 - 1e-6
                    if full and a is None:
                        a = max(j * tread, lim[0])
                    if not full and a is not None:
                        lay(a, min(j * tread if j < n else L, lim[1]), z0, z1)
                        a = None
                    if j < n and not full and body_top[j] - z0 >= sw["min_course"]:
                        lay(max(j * tread, lim[0]), min((j + 1) * tread if j < n - 1 else L, lim[1]), z0, body_top[j])
                if sw["quoins"].get("pack"):        # flat stones in the notches beside shorter corner stones
                    cuts = sorted({z0, z1, *(z for _, zc, _, hh in marks for z in (zc - hh, zc + hh) if z0 < z < z1)})
                    for q0, q1 in zip(cuts, cuts[1:]):
                        near = [m for m in marks if min(m[1] + m[3], q1) - max(m[1] - m[3], q0) > 0.01]
                        lo = max([sc + hl for sc, _, hl, _ in near if sc - hl < 0.05], default=0.0)
                        hi = min([sc - hl for sc, _, hl, _ in near if sc + hl > L - 0.05], default=L)
                        for c0, c1 in ((lo, lim[0]), (lim[1], hi)):
                            if c1 - c0 > 0.08 and q1 - q0 > 0.03 and q1 <= top_at((c0 + c1) / 2) + 1e-6:
                                place(c0, c1, q0, q1)

            # Fill pass: pack the face still showing mud, as on the walls.
            res, g = f["cell"], f["gap"]
            S = np.arange(0.0, L + res, res)
            Z = np.arange(-sink, max(body_top) + res, res)
            ns, nz = len(S), len(Z)
            tops = np.array([top_at(min(s, L - 1e-6)) for s in S])
            free = Z[None, :] < tops[:, None] - g
            p = f["outline_power"]
            for sc, zc, hl, hh in laid:
                hl, hh = hl * f["outline_scale"] + g, hh * f["outline_scale"] + g
                i0, i1 = np.searchsorted(S, sc - hl), np.searchsorted(S, sc + hl, "right")
                j0, j1 = np.searchsorted(Z, zc - hh), np.searchsorted(Z, zc + hh, "right")
                if i1 <= i0 or j1 <= j0:
                    continue
                ds = np.abs(S[i0:i1, None] - sc) / hl
                dz = np.abs(Z[None, j0:j1] - zc) / hh
                free[i0:i1, j0:j1] &= ds ** p + dz ** p > 1
            nrng = np.random.default_rng(rng.randrange(2 ** 31))

            def fits(rx, rz):
                kx, kz = int(round(rx / res)), int(round(rz / res))
                if 2 * kx + 1 > ns or 2 * kz + 1 > nz:
                    return np.zeros_like(free)
                T = np.zeros((ns + 1, nz + 1))
                T[1:, 1:] = np.cumsum(np.cumsum(~free, 0), 1)
                ok = np.zeros_like(free)
                box = (T[2 * kx + 1:, 2 * kz + 1:] - T[:-2 * kx - 1, 2 * kz + 1:]
                       - T[2 * kx + 1:, :-2 * kz - 1] + T[:-2 * kx - 1, :-2 * kz - 1])
                ok[kx:ns - kx, kz:nz - kz] = box == 0
                return ok

            def grow(i0, i1, j0, j1, lim_s, lim_z):
                ki, kj = int(lim_s / res), int(lim_z / res)
                for _ in range(64):
                    moved = False
                    if i0 > 0 and i1 - i0 < ki and free[i0 - 1, j0:j1].all():
                        i0 -= 1; moved = True
                    if i1 < ns and i1 - i0 < ki and free[i1, j0:j1].all():
                        i1 += 1; moved = True
                    if j0 > 0 and j1 - j0 < kj and free[i0:i1, j0 - 1].all():
                        j0 -= 1; moved = True
                    if j1 < nz and j1 - j0 < kj and free[i0:i1, j1].all():
                        j1 += 1; moved = True
                    if not moved:
                        break
                return i0, i1, j0, j1

            def set_stone(i0, i1, j0, j1, pool, shd, proud, small=False):
                gc = int(math.ceil(g / res))
                hl = max((i1 - i0) * res / 2 - g, 0.015) * f["grow"]
                hh = max((j1 - j0) * res / 2 - g, 0.015) * f["grow"]
                sc = S[0] + (i0 + i1 - 1) * res / 2
                zc = Z[0] + (j0 + j1 - 1) * res / 2
                D = (2 * max(hl, hh) if small else max(2 * min(hl, hh) * 1.6, f["min_depth"])) \
                    * rng.uniform(1.0, 1.3)
                R = _rot(rad(rng.uniform(-f["roll_deg"], f["roll_deg"])),
                         rad(rng.uniform(-4, 4)), rad(rng.uniform(-4, 4)))
                sm.add(pool[rng.randrange(len(pool))], SF @ R @ np.diag([2 * hl, D, 2 * hh]),
                       pt(sc, W - D / 2 + rng.uniform(*proud), zc), shd)
                free[max(0, i0 - gc):i1 + gc, max(0, j0 - gc):j1 + gc] = False

            for rx, rz in f["sizes"]:
                cand = np.argwhere(fits(rx + g, rz + g))
                kx, kz = int(round(rx / res)), int(round(rz / res))
                for ci in nrng.permutation(len(cand)):
                    i, j = cand[ci]
                    i0, i1, j0, j1 = i - kx, i + kx + 1, j - kz, j + kz + 1
                    if i0 < 0 or j0 < 0 or i1 > ns or j1 > nz or not free[i0:i1, j0:j1].all():
                        continue
                    i0, i1, j0, j1 = grow(i0, i1, j0, j1, *f["max_size"])
                    set_stone(i0, i1, j0, j1, mediums, shade(), f["proud"])
            tx, tz = f["small_size"]
            cand = np.argwhere(fits(tx + g, tz + g))
            kx, kz = int(round(tx / res)), int(round(tz / res))
            for ci in nrng.permutation(len(cand)):
                i, j = cand[ci]
                i0, i1, j0, j1 = i - kx, i + kx + 1, j - kz, j + kz + 1
                if i0 < 0 or j0 < 0 or i1 > ns or j1 > nz or not free[i0:i1, j0:j1].all():
                    continue
                if rng.random() > f["small_chance"]:
                    free[i, j] = False
                    continue
                set_stone(i0, i1, j0, j1, fillers, shade(1.15), f["small_proud"], small=True)

        # --------------------------------------------------- the open side
        # Face frame: x along the stair (d), y out of the face (o), z up. The
        # face is the region under the treads, a staircase in (s, z).
        SF = np.column_stack([d3, o3, up])
        if "landing" not in st and not st.get("end_face"):
            face(pt, SF, W, L, n, tread, body_top, [], lambda z0, z1: (0.0, L))
        elif G:
            # The flight's open side up to the landing, and a block of masonry
            # under the landing and its guard, standing out from it: large
            # corner stones by turns at both free corners (the near ones are
            # as deep as the block stands out), then the two long faces.
            q, s0, T = sw["quoins"], G["s0"], G["T"]
            Lb, Wb, deep = G["s1"] + T, G["w1"] + T, G["w1"] + T - W + 0.06
            face(pt, SF, W, s0, n - 1, tread, body_top[:-1], [], lambda z0, z1: (0.0, s0))
            stacks = []
            for near in (False, True):
                stack, z = [], -sink
                while wall_top - z > 1e-3:
                    left = wall_top - z
                    h = rng.uniform(*q["height"])
                    h = left if left < q["height"][1] else min(h, left - q["height"][0]) if left < 2 * q["height"][0] + 0.1 else h
                    legs = rng.uniform(*q["long"]), rng.uniform(*q["short"])
                    ls, lw = legs if len(stack) % 2 else legs[::-1]
                    stack.append((z, z + h, *((ls * 0.7, deep) if near else (ls, lw))))
                    z += h
                for shape, (z0, z1, ls, lw) in zip(crooked.quoin_shapes(len(stack), q, rng), stack):
                    ps, pw, gap = rng.uniform(*q["proud"]), rng.uniform(*q["proud"]), rng.uniform(*q["gap"])
                    M = SF @ _rot(0, 0, rad(rng.uniform(-q["turn_deg"], q["turn_deg"]))) @ \
                        np.diag([ls + ps, lw + pw, z1 - z0 - gap])
                    sc = s0 + ls / 2 - ps / 2 if near else Lb - ls / 2 + ps / 2
                    sm.add(shape, M, pt(sc, Wb - lw / 2 + pw / 2, (z0 + z1) / 2), shade())
                stacks.append(stack)

            # Beside the last step the guard's end stands on stones up to the
            # landing, tucked in under its mud.
            lip, k = mud_top - 0.03, max(1, round((mud_top - 0.03 - wall_top) / 0.2))
            for shape, z0, z1 in zip(crooked.quoin_shapes(k, q, rng), np.linspace(wall_top, lip, k + 1), np.linspace(wall_top, lip, k + 1)[1:]):
                ls, lw = rng.uniform(0.2, 0.3), G["w1"] + 0.14 - W + 0.05
                sm.add(shape, SF @ _rot(0, 0, rad(rng.uniform(-q["turn_deg"], q["turn_deg"]))) @ np.diag([ls, lw, z1 - z0 - rng.uniform(*q["gap"])]),
                       pt(s0 + ls / 2 - rng.uniform(0.0, 0.02), W - 0.05 + lw / 2, (z0 + z1) / 2), shade())

            def reach(stack, k, z0, z1):
                return max(s[k] for s in stack if min(s[1], z1) - max(s[0], z0) > 0.03 or s is stack[-1])
            far, near = stacks
            Lo = Lb - s0
            face(lambda s, w, z: pt(s0 + s, w, z), SF, Wb, Lo, 1, Lo, [wall_top],
                 [(Lo - ls / 2, (z0 + z1) / 2, ls / 2, (z1 - z0) / 2) for z0, z1, ls, _ in far] +
                 [(ls / 2, (z0 + z1) / 2, ls / 2, (z1 - z0) / 2) for z0, z1, ls, _ in near],
                 lambda z0, z1: (reach(near, 2, z0, z1), Lo - reach(far, 2, z0, z1)))
            face(lambda s, w, z: pt(w, Wb - s, z), np.column_stack([-o3, d3, up]), Lb, Wb, 1, Wb, [wall_top],
                 [(lw / 2, (z0 + z1) / 2, lw / 2, (z1 - z0) / 2) for z0, z1, _, lw in far],
                 lambda z0, z1: (reach(far, 3, z0, z1), Wb))
        else:
            # Blocky stones up the free corner, long side by turns, then the
            # open side and the far end up to them.
            q = sw["quoins"]
            stack, z = [], -sink
            while body_top[-1] - z > 1e-3:
                left = body_top[-1] - z
                h = rng.uniform(*q["height"])
                h = left if left < q["height"][1] else min(h, left - q["height"][0]) if left < 2 * q["height"][0] + 0.1 else h
                legs = rng.uniform(*q["long"]), rng.uniform(*q["short"])
                stack.append((z, z + h, *(legs if len(stack) % 2 else legs[::-1])))
                z += h
            for shape, (z0, z1, ls, lw) in zip(crooked.quoin_shapes(len(stack), q, rng), stack):
                ps, pw, gap = rng.uniform(*q["proud"]), rng.uniform(*q["proud"]), rng.uniform(*q["gap"])
                M = SF @ _rot(0, 0, rad(rng.uniform(-q["turn_deg"], q["turn_deg"]))) @ \
                    np.diag([ls + ps, lw + pw, z1 - z0 - gap])
                sm.add(shape, M, pt(L - ls / 2 + ps / 2, W - lw / 2 + pw / 2, (z0 + z1) / 2), shade())

            def reach(k, z0, z1):
                return max(s[k] for s in stack if min(s[1], z1) - max(s[0], z0) > 0.03 or s is stack[-1])
            face(pt, SF, W, L, n, tread, body_top,
                 [(L - ls / 2, (z0 + z1) / 2, ls / 2, (z1 - z0) / 2) for z0, z1, ls, _ in stack],
                 lambda z0, z1: (0.0, L - reach(2, z0, z1)))
            face(lambda s, w, z: pt(w, W - s, z), np.column_stack([-o3, d3, up]), L, W, 1, W, body_top[-1:],
                 [(lw / 2, (z0 + z1) / 2, lw / 2, (z1 - z0) / 2) for z0, z1, _, lw in stack],
                 lambda z0, z1: (reach(3, z0, z1), W))

        if st.get("both_faces"):        # the wall beside it is low: stones on that side too
            face(lambda s, w, z: pt(s, W - w, z), np.column_stack([-d3, -o3, up]), W, L, n, tread, body_top, [], lambda z0, z1: (0.0, L))

        # ------------------------------------------------------- mud core
        # One slab per step, from just behind the front of its tread
        # (riser_inset, so the stones' fronts make the riser) to the top of
        # the flight. It rises to just under the tread's top (joint_mud below
        # it): every tread stone is bedded in mud, and the joints between
        # the stones are packed with mud, as on the walls, so the chinking
        # pebbles sit in mud and none hangs in an open joint.
        core = roofs._Mesh()
        i = cfg["core_inset"]
        w0 = i if st.get("both_faces") else 0.0
        bed = cfg["core_bed"]
        rgb = sw["colors"]["mud"]
        tops = [max((j + 1) * rise - cfg["joint_mud"], bed_top[j] + bed) for j in range(n)]
        for j in range(n):
            a0, a1 = j * tread + cfg["riser_inset"], L - i
            z0, z1 = (tops[j - 1] if j else -sink), tops[j]
            if a1 <= a0 or z1 <= z0:
                continue
            ring = []
            for zz in (z0, z1):
                for ss, ww in ((a0, w0), (a1, w0), (a1, W - i), (a0, W - i)):
                    ring.append(core.vert(tuple(pt(ss, ww, zz)), rgb))
            b, t = ring[:4], ring[4:]
            core.face(b[::-1])
            core.face(t)
            for k in range(4):
                k2 = (k + 1) % 4
                core.face((b[k], b[k2], t[k2], t[k]))
        if G:                            # the block's core, and the bed under the guard's foot
            s0, s1, w1 = G["s0"], G["s1"], G["w1"]
            for (a0, a1), (b0, b1), (z0, z1) in (((s0 + i, s1 + G["T"] - i), (0.0, w1 + G["T"] - i), (-sink, wall_top)),
                                                 ((s0 + 0.12, s1 + 0.17), (0.0, w1 + 0.17), (wall_top - 0.02, tops[-1])),
                                                 ((s0 + 0.06, s1 + 0.17), (w1 - 0.03, w1 + 0.17), (wall_top - 0.02, mud_top - 0.015)),
                                                 ((s0 + 0.06, s0 + 0.2), (W - 0.1, w1 + 0.17), (wall_top - 0.02, mud_top - 0.05)),
                                                 ((s1 - 0.03, s1 + 0.17), (0.0, w1 + 0.17), (wall_top - 0.02, mud_top - 0.015))):
                v = [core.vert(tuple(pt(ss, ww, zz)), rgb) for zz in (z0, z1) for ss, ww in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
                core.face(v[3::-1])
                core.face(v[4:])
                for k in range(4):
                    k2 = (k + 1) % 4
                    core.face((v[k], v[k2], v[4 + k2], v[4 + k]))
        if "landing" in st or cfg.get("drop_loose"):
            _drop_loose(sm, core)
        name = f"wall_stones_stair_{st['id']}"
        out[name] = sm.to_object(name, sw["colors"]["basalt"], collection)
        out[f"stair_core_{st['id']}"] = core.to_object(f"stair_core_{st['id']}", collection)
    return out
