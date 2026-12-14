"""Walls.

Stage 1 (and the low-poly set for Unreal): plain boxes with door and window
gaps cut out. Each wall is split along its length into solid stretches and
opening stretches. An opening stretch keeps the wall below the sill (windows)
and above the head (over a door or window). Walls can run at any angle.

Stage 2 (high-detail): stone-by-stone walls with a mud core; see below.
"""

import bisect
import dataclasses
import math

import bmesh
import bpy
import numpy as np


def _add_box(bm, wall, s0, s1, z0, z1):
    """Add the part of a wall between s0..s1 along it and z0..z1 up."""
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
        return
    h = wall.thickness / 2
    corners = [wall.point(s0, -h), wall.point(s1, -h), wall.point(s1, h), wall.point(s0, h)]
    v = [bm.verts.new((x, y, z0)) for x, y in corners] + \
        [bm.verts.new((x, y, z1)) for x, y in corners]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def wall_pieces(wall):
    """Yield (s0, s1, z0, z1) pieces for one wall, gaps removed."""
    s = 0.0
    for op in wall.openings:
        if op.lo > s:
            yield (s, op.lo, 0.0, wall.height)                  # solid before the gap
        if op.sill > 0:
            yield (op.lo, op.hi, 0.0, op.sill)                   # below a window
        yield (op.lo, op.hi, op.sill + op.height, wall.height)  # above the gap
        s = op.hi
    if s < wall.length:
        yield (s, wall.length, 0.0, wall.height)


# Flat display colours for stage 1 (Workbench, object colour mode).
KIND_COLORS = {
    "room": (0.52, 0.50, 0.47, 1.0),
    "court": (0.70, 0.64, 0.54, 1.0),
    "stub": (0.62, 0.56, 0.46, 1.0),
    "half": (0.62, 0.56, 0.46, 1.0),
}


def build_box_walls(walls, collection, cap=None, suffix=""):
    """One mesh object per group and kind.

    With cap set, walls are cut off at that height, like the horizontal
    section of an architectural plan, so door gaps show from above."""
    groups = {}
    for w in walls:
        groups.setdefault((w.group, w.kind), []).append(w)

    objs = []
    for (group, kind), ws in groups.items():
        bm = bmesh.new()
        for w in ws:
            for s0, s1, z0, z1 in wall_pieces(w):
                if cap is not None:
                    if z0 >= cap:
                        continue
                    z1 = min(z1, cap)
                _add_box(bm, w, s0, s1, z0, z1)
        name = f"walls_{group}" + ("" if kind == "room" else f"_{kind}") + suffix
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.color = KIND_COLORS[kind]
        collection.objects.link(obj)
        objs.append(obj)
    return objs


# =============================================================================
# Stage 2: procedural stone walls (high-detail)
#
# Each wall is laid in courses. In every course the stretch along the wall is
# split at doors and windows, then filled with basalt stones on both faces
# (two-face construction), each hammer-dressed to fit its neighbours with a
# thin joint. A mud core sits behind the stones and shows as a thin line in
# every joint. Door and window edges and free wall ends get "through-stones" that
# run the full wall thickness. At corners the two walls take turns, course by
# course, to own the corner stone, so the corner interlocks. All numbers come
# from params["stone_walls"]; all randomness from the seeded random.Random.
# =============================================================================

def _seg_dist(p, a, b):
    """Distance from point p to segment a-b."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def find_junctions(walls, tol):
    """For each wall end, the wall it runs into (if any) and how:
    'corner' (meets near the other wall's end) or 'tee' (meets its side)."""
    info = {}
    for A in walls:
        for i, E in enumerate(A.ends):
            cands = []
            for B in walls:
                if B is A:
                    continue
                d = _seg_dist(E, B.a, B.b)
                if d <= B.thickness / 2 + tol:
                    # Prefer the nearest, then the tallest partner.
                    cands.append((round(d, 2), -B.height, B.id, B))
            if not cands:
                info[(A.id, i)] = None
                continue
            B = min(cands)[3]
            corner = min(math.dist(E, e) for e in B.ends) <= max(A.thickness, B.thickness)
            info[(A.id, i)] = (B, "corner" if corner else "tee")
    return info


def _global_levels(sw, top, rng):
    """Course boundaries shared by every wall, so corners can alternate."""
    z, levels = 0.0, [0.0]
    while z < top:
        z += rng.uniform(*sw["course_height"])
        levels.append(z)
    return levels


def _wall_courses(wall, levels, sw):
    """(z0, z1, k) courses for one wall: the shared levels, cut at the wall top
    and forced to break at every window sill and opening head."""
    mc = sw["min_course"]
    zs = [z for z in levels if mc <= z <= wall.height - mc]
    forced = set()
    for op in wall.openings:
        for f in (op.sill, op.sill + op.height):
            if mc * 0.5 < f < wall.height - mc * 0.5:
                forced.add(round(f, 4))
    for f in forced:
        zs = [z for z in zs if abs(z - f) >= mc]
    zs = sorted(set(zs) | forced | {0.0, wall.height})
    out = []
    for z0, z1 in zip(zs, zs[1:]):
        k = bisect.bisect_right(levels, (z0 + z1) / 2) - 1   # shared course index
        out.append((z0, z1, k))
    return out


def _end_limit(A, end_i, k, z1, junctions):
    """Where course k of wall A stops at one end, and whether that end gets a
    through-stone ('through') or just butts against another wall ('plain')."""
    free_s = 0.0 if end_i == 0 else A.length
    j = junctions[(A.id, end_i)]
    if j is None:
        return free_s, "through"
    B, kind = j
    if B.height < z1 - 0.01:          # the other wall is lower than this course
        return free_s, "through"
    s_e = A.ext if end_i == 0 else A.length - A.ext
    inward = 1 if end_i == 0 else -1  # direction from this end into wall A
    near = s_e + inward * B.thickness / 2
    outer = min(max(s_e - inward * B.thickness / 2, 0.0), A.length)
    if kind == "tee":
        return near, "plain"
    # B only takes the corner on alternate courses if B's own end here meets
    # A. Where three walls meet at a point, B's corner is with a third wall,
    # so A's end is laid as a free end (its end stones tuck into B's corner).
    mutual = any(junctions.get((B.id, i)) and junctions[(B.id, i)][0] is A
                 for i in (0, 1))
    if not mutual:
        return free_s, "through"
    a_owns = (k + (A.id < B.id)) % 2 == 0
    return (outer, "through") if a_owns else (near, "plain")


class _StoneMesh:
    """Collects transformed stone copies for one wall group, then makes a mesh."""

    def __init__(self):
        self.verts, self.faces, self.cols, self.smooth = [], [], [], []
        self.nv = 0

    def add(self, v, tris, shade, smooth):
        """One stone: world-space verts (N, 3), triangles (M, 3) and which
        triangles are smooth-shaded (the exposed, domed faces)."""
        self.smooth.append(smooth)
        self.verts.append(v)
        self.faces.append(tris + self.nv)
        self.cols.append(np.full((len(v), 1), shade))
        self.nv += len(v)

    def to_object(self, name, base_rgb, collection):
        V = np.concatenate(self.verts)
        F = np.concatenate(self.faces)
        shade = np.concatenate(self.cols)
        mesh = bpy.data.meshes.new(name)
        mesh.vertices.add(len(V))
        mesh.vertices.foreach_set("co", V.ravel())
        mesh.loops.add(F.size)
        mesh.loops.foreach_set("vertex_index", F.ravel())
        mesh.polygons.add(len(F))
        mesh.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1]))
        mesh.update(calc_edges=True)
        # Domed faces smooth; the cut sides flat, so stone edges stay crisp.
        mesh.polygons.foreach_set("use_smooth", np.concatenate(self.smooth))
        rgba = np.concatenate([np.clip(np.array(base_rgb)[None, :] * shade, 0, 1),
                               np.ones((len(V), 1))], axis=1)
        set_point_colors(mesh, rgba)
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        return obj


def set_point_colors(mesh, rgba):
    """Store per-vertex colours (Workbench 'VERTEX' colour mode shows them)."""
    attr = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
    attr.data.foreach_set("color", np.asarray(rgba, np.float32).ravel())
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = mesh.color_attributes.active_color_index


# --- Fitted (coursed, hammer-dressed) stones ---------------------------------
#
# Each course is a row of stones whose beds are cut flat and whose ends are cut
# to match the neighbour's: the joint between two stones is ONE shared line
# (slanted and kinked at random), and each stone is drawn back from it by half
# the joint gap. So every stone fits its neighbours with a thin, even joint.
# Course beds are shared the same way: a low, gentle wave per course line.
# A stone is a prism of its face outline; its exposed face is pitched (a worn
# chamfer round the edge, a domed, faceted centre).

class _Joint:
    """A head joint at s: offsets ds at fractions fz of the course height."""

    def __init__(self, s, gap, rng=None, slant=0.0):
        self.s, self.gap = s, gap
        if rng is None or slant <= 0:
            self.fz, self.ds = (0.0, 1.0), (0.0, 0.0)
        else:
            m1 = rng.uniform(0.2, 0.45)
            self.fz = (0.0, m1, rng.uniform(m1 + 0.15, 0.85), 1.0)
            self.ds = tuple(rng.uniform(-slant, slant) for _ in range(4))

    def at(self, f):
        return self.s + float(np.interp(f, self.fz, self.ds))

    def points(self):
        """(fraction, s) along the joint, bottom to top."""
        return [(f, self.s + d) for f, d in zip(self.fz, self.ds)]


class _Bed:
    """A course line at height z: a low wave along the wall (0 = straight)."""

    def __init__(self, z, amp, rng):
        self.z, self.amp = z, amp
        self.k = rng.uniform(1.2, 3.5)
        self.ph = rng.uniform(0, 6.3)
        self.k2, self.ph2 = rng.uniform(4, 9), rng.uniform(0, 6.3)

    def at(self, s):
        return self.z + self.amp * (0.7 * math.sin(self.k * s + self.ph) +
                                    0.3 * math.sin(self.k2 * s + self.ph2))


def _outline(jl, jr, bed0, bed1, bed_gap, step, drop=0.0):
    """Face outline of one stone in (s, z), anticlockwise seen from +n.
    drop lowers the stone's top below its course line (a gap for chinking)."""
    g0, g1 = jl.gap / 2, jr.gap / 2
    z0, z1 = bed0.z, bed1.z - drop

    def zf(f):
        return z0 + f * (z1 - z0)

    left = [(s + g0, zf(f)) for f, s in jl.points()]          # bottom to top
    right = [(s - g1, zf(f)) for f, s in jr.points()]
    sb0, sb1 = left[0][0], right[0][0]
    st0, st1 = left[-1][0], right[-1][0]
    nb = max(0, min(3, int((sb1 - sb0) / step)))
    nt = max(0, min(3, int((st1 - st0) / step)))
    bottom = [sb0 + (sb1 - sb0) * i / (nb + 1) for i in range(nb + 2)]
    top = [st1 + (st0 - st1) * i / (nt + 1) for i in range(nt + 2)]
    pts = [(x, bed0.at(x) + bed_gap / 2) for x in bottom]
    pts += [(x, z) for x, z in right[1:-1]]
    pts += [(x, bed1.at(x) - bed_gap / 2 - drop) for x in top]
    pts += [(x, z) for x, z in reversed(left[1:-1])]
    return np.array(pts, float)


def _round_corners(O, rng, r_range, turn_deg=35.0):
    """Knock the sharp corners off an outline: each corner whose turn is more
    than turn_deg is replaced by two points cut back along its edges and a
    middle point eased toward the old corner. Leaves small voids where four
    stones meet, which is where chinking stones go."""
    n, out = len(O), []
    for i in range(n):
        p, a, b = O[i], O[i - 1], O[(i + 1) % n]
        e1, e2 = a - p, b - p
        l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
        if l1 < 1e-6 or l2 < 1e-6:
            continue
        cosang = float(np.dot(e1, e2) / (l1 * l2))
        if math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) > 180 - turn_deg:
            out.append(p)
            continue
        r = rng.uniform(*r_range)
        q1 = p + e1 / l1 * min(r, 0.35 * l1)
        q2 = p + e2 / l2 * min(r, 0.35 * l2)
        out += [q1, (q1 + q2) / 2 * 0.6 + p * 0.4, q2]
    return np.array(out)


def _face(O, y0, sg, chamfer, push, rng, rough):
    """Verts and triangles (local indices) of one stone face on the outline
    O (n, 2) in plane y = y0. sg = +1/-1 is outward; push = 0 gives a flat
    face (a fan), else a pitched face: chamfered ring plus domed centre."""
    n = len(O)
    C = O.mean(axis=0)
    if push <= 0:
        V = [(s, y0, z) for s, z in O] + [(C[0], y0, C[1])]
        T = [(i, (i + 1) % n, n) for i in range(n)]
        return V, T
    d = np.linalg.norm(O - C, axis=1)
    # Two rings stepping in and out from the edge give a rounded, domed
    # boulder face; per-vertex jitter breaks it into rough facets.
    V = [(s, y0, z) for s, z in O]
    T = []
    prev = 0
    for k, (inset, lift) in enumerate(((chamfer * 0.5, 0.55), (chamfer * 1.6, 0.9))):
        shrink = np.clip(1 - inset / np.maximum(d, 1e-6), 0.12, 1.0)
        I = C + (O - C) * shrink[:, None]
        base = len(V)
        V += [(s, y0 + sg * push * lift * rng.uniform(1 - rough, 1 + rough), z) for s, z in I]
        for i in range(n):
            j = (i + 1) % n
            T += [(prev + i, prev + j, base + j), (prev + i, base + j, base + i)]
        prev = base
    jc = C + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * 0.2 * d.min()
    c = len(V)
    V += [(jc[0], y0 + sg * push * rng.uniform(1.0, 1.0 + rough), jc[1])]
    for i in range(n):
        T.append((prev + i, prev + (i + 1) % n, c))
    return V, T


def _stone(O, y_front, y_back, sg, pitched_back, sw, rng):
    """A prism stone on outline O between planes y_front (exposed, outward
    sign sg) and y_back. Returns local (s, y, z) verts and outward triangles."""
    f = sw["fitted"]
    size = min(np.ptp(O[:, 0]), np.ptp(O[:, 1]))
    ch = min(f["chamfer"], 0.22 * size)
    Vf, Tf = _face(O, y_front, sg, ch, rng.uniform(*f["pitch"]), rng, f["pitch_rough"])
    bp = rng.uniform(*f["pitch"]) if pitched_back else 0.0
    Vb, Tb = _face(O, y_back, -sg, ch, bp, rng, f["pitch_rough"])
    nf, n = len(Vf), len(O)
    V = np.array(Vf + Vb, float)
    T = list(Tf) + [(a + nf, b + nf, c + nf) for a, b, c in Tb]
    smooth = [True] * len(Tf) + [bool(pitched_back)] * len(Tb)
    for i in range(n):                                   # the cut sides
        j = (i + 1) % n
        T += [(i, j, nf + j), (i, nf + j, nf + i)]
    smooth += [False] * (len(T) - len(smooth))
    T = np.array(T, np.int64)
    # Orient every triangle outward (stones are nearly convex).
    c = V.mean(axis=0)
    a, b, cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nrm = np.cross(b - a, cc - a)
    flip = np.einsum("ij,ij->i", nrm, (a + b + cc) / 3 - c) < 0
    T[flip] = T[flip][:, ::-1]
    return V, T, np.array(smooth)


def build_stone_walls(walls, params, collection, rng):
    """High-detail walls: fitted stones per group, plus a mud core per group.
    Returns {group: (stone_obj, mud_obj)} and the stone count."""
    sw = params["stone_walls"]
    fit = sw["fitted"]
    junctions = find_junctions(walls, sw["junction_tolerance"])
    levels = _global_levels(sw, max(w.height for w in walls), rng)
    var = sw["colors"]["basalt_variation"]

    groups, count = {}, 0
    for w in walls:
        sm = groups.setdefault(w.group, _StoneMesh())
        P0 = np.array([*w.point(0.0, 0.0), 0.0])
        U = np.array([*w.u, 0.0])
        N = np.array([*w.n, 0.0])
        t = w.thickness
        beds = {}

        def bed(z):
            key = round(z, 4)
            if key not in beds:
                flat = z < 1e-6 or z > w.height - 1e-6
                beds[key] = _Bed(z, 0.0 if flat else fit["bed_wave"], rng)
            return beds[key]

        def gap():
            return rng.uniform(*fit["joint_gap"])

        def pebble(sc, zc, side, size):
            """A small chinking stone pushed into a void at (sc, zc)."""
            nonlocal count
            k = rng.randint(5, 7)
            r = size / 2
            ang = sorted(rng.uniform(0, 2 * math.pi) for _ in range(k))
            O = np.array([(sc + r * math.cos(a) * rng.uniform(0.7, 1.1),
                           zc + r * 0.75 * math.sin(a) * rng.uniform(0.7, 1.1)) for a in ang])
            front = side * (t / 2 - sw["pebble_recess"])
            V, T, sm_ = _stone(O, front, front - side * size * 1.2, side, False, sw, rng)
            W = P0 + V[:, :1] * U + V[:, 1:2] * N
            W[:, 2] = V[:, 2]
            sm.add(W, T, 1.2 + var * rng.uniform(-1, 1), sm_)

        def emit(jl, jr, z0, z1, side):
            """One stone between joints jl, jr in course z0..z1.
            side = -1/+1 face stone, 0 through-stone."""
            nonlocal count
            top = z1 > w.height - 1e-6
            drop = 0.0 if top else (z1 - z0) * rng.uniform(*fit["top_drop"])
            O = _outline(jl, jr, bed(z0), bed(z1), fit["bed_gap"], fit["bed_step"], drop)
            if np.ptp(O[:, 0]) < 0.03 or np.ptp(O[:, 1]) < 0.03:
                return
            O = _round_corners(O, rng, fit["corner_round"])
            # Chinking stones: in the void at the stone's upper right corner,
            # and along the top if the stone sits well below its course line.
            for sd in ((-1, 1) if side == 0 else (side,)):
                if not top and jr.gap > 0 and rng.random() < sw["pebble_chance"]:
                    pebble(jr.at(1.0), z1 - fit["bed_gap"], sd, rng.uniform(*sw["pebble_size"]))
                if drop > sw["pebble_size"][0] * 0.8:
                    for _ in range(int((jr.s - jl.s) / 0.15)):
                        if rng.random() < sw["pebble_chance"]:
                            pebble(rng.uniform(jl.s + 0.04, jr.s - 0.04), z1 - drop / 2, sd,
                                   min(rng.uniform(*sw["pebble_size"]), drop * 1.3))
            proud = rng.uniform(*fit["face_proud"])
            if side == 0:
                V, T, smf = _stone(O, t / 2 + proud, -t / 2 - rng.uniform(*fit["face_proud"]),
                              1, True, sw, rng)
            else:
                D = rng.uniform(*sw["stone_depth"])
                V, T, smf = _stone(O, side * (t / 2 + proud), side * (t / 2 - D), side,
                              False, sw, rng)
            W = P0 + V[:, :1] * U + V[:, 1:2] * N
            W[:, 2] = V[:, 2]
            sm.add(W, T, 1 + var * rng.uniform(-1, 1), smf)
            count += 1

        def partition(a, b):
            """Random stone lengths filling a..b, with no slivers."""
            cuts, pos, lmin, lmax = [a], a, sw["min_stone"], sw["stone_length"][1]
            while b - pos > 1e-3:
                rem = b - pos
                l = rng.uniform(*sw["stone_length"])
                if rem - l < lmin:
                    l = rem if rem <= lmax * 1.3 else rem / 2
                pos += l
                cuts.append(min(pos, b))
            cuts[-1] = b
            return cuts

        def joints(cuts, first, last):
            """Joints at the given cut positions; interior ones slanted, but
            never so far that a stone gets thinner than half its length."""
            js = [first]
            for i in range(1, len(cuts) - 1):
                room = min(cuts[i] - cuts[i - 1], cuts[i + 1] - cuts[i])
                js.append(_Joint(cuts[i], gap(), rng, min(fit["joint_slant"], 0.25 * room)))
            js.append(last)
            return js

        def row(jl, jr, z0, z1, side):
            cuts = partition(jl.s, jr.s)
            js = joints(cuts, jl, jr)
            for a, b in zip(js, js[1:]):
                emit(a, b, z0, z1, side)

        courses = _wall_courses(w, levels, sw)
        top_k = len(courses) - 1
        for ci, (z0, z1, k) in enumerate(courses):
            s_lo, ka = _end_limit(w, 0, k, z1, junctions)
            s_hi, kb = _end_limit(w, 1, k, z1, junctions)
            cuts = sorted((op.lo, op.hi) for op in w.openings
                          if op.sill < z1 - 1e-6 and op.sill + op.height > z0 + 1e-6)
            spans, a, kind_a = [], s_lo, ka
            for lo, hi in cuts:
                if lo > a:
                    spans.append((a, min(lo, s_hi), kind_a, "jamb"))
                a, kind_a = max(a, hi), "jamb"
            if s_hi > a:
                spans.append((a, s_hi, kind_a, kb))

            for a, b, ea, eb in spans:
                # Free ends and owned corners: the end stone stands a little
                # proud of the end so it covers the end of the mud core.
                if ea == "through":
                    a -= rng.uniform(*sw["end_overhang"])
                if eb == "through":
                    b += rng.uniform(*sw["end_overhang"])
                if b - a < sw["min_stone"] * 0.5:
                    continue
                # Span ends are cut square: against a corner stone, a wall
                # face or a door or window jamb.
                JA, JB = _Joint(a, 0.0), _Joint(b, 0.0)
                if ci == top_k and sw["top_course_through"]:
                    row(JA, JB, z0, z1, 0)               # bond course caps the wall
                    continue
                tl = sw["through_length"]
                big_a, big_b = ea in ("through", "jamb"), eb in ("through", "jamb")
                if big_a and big_b and b - a < 2 * tl[0]:
                    emit(JA, JB, z0, z1, 0)
                    continue
                ja, jb = JA, JB
                if big_a:
                    l = min(rng.uniform(*tl), (b - a) / 2)
                    ja = _Joint(a + l, gap(), rng, min(fit["joint_slant"], 0.25 * l))
                    emit(JA, ja, z0, z1, 0)
                if big_b:
                    l = min(rng.uniform(*tl), b - ja.s)
                    jb = _Joint(b - l, gap(), rng, min(fit["joint_slant"], 0.25 * l))
                    emit(jb, JB, z0, z1, 0)
                if jb.s - ja.s > 1e-3:
                    for side in (-1, 1):                 # the two independent faces
                        row(ja, jb, z0, z1, side)

    basalt = sw["colors"]["basalt"]
    mud_rgb = sw["colors"]["mud"]
    out = {}
    for group, sm in groups.items():
        stones = sm.to_object(f"wall_stones_{group}", basalt, collection)
        mud = _build_mud_core([w for w in walls if w.group == group], sw,
                              collection, f"wall_mud_{group}", mud_rgb)
        out[group] = (stones, mud)
    return out, count


def _build_mud_core(walls, sw, collection, name, rgb):
    """The rubble-and-mud core: the box wall, pulled in from both faces, from
    both ends and the top, and with every opening widened, so that it shows
    only in the joints between stones and never pokes into a door or window."""
    bm = bmesh.new()
    inset = sw["mud_inset"]
    for w in walls:
        ops = [dataclasses.replace(o, width=o.width + 2 * inset) for o in w.openings]
        core = dataclasses.replace(w, thickness=w.thickness - 2 * inset, openings=ops)
        top = w.height - sw["mud_top_inset"]
        for s0, s1, z0, z1 in wall_pieces(core):
            s0, s1, z1 = max(s0, inset), min(s1, w.length - inset), min(z1, top)
            if z1 > z0 and s1 > s0:
                _add_box(bm, core, s0, s1, z0, z1)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_point_colors(mesh, [(*rgb, 1.0)] * len(mesh.vertices))
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj
