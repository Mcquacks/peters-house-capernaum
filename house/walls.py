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
# Each wall is laid in rough courses. In every course the stretch along the
# wall is split at doors and windows, then filled with irregular basalt
# fieldstones on both faces (two-face construction), with small pebbles packed
# into the joints. A mud core sits behind the stones, so mud shows in every
# joint. Door and window edges and free wall ends get "through-stones" that
# run the full wall thickness. At corners the two walls take turns, course by
# course, to own the corner stone, so the corner interlocks. All numbers come
# from params["stone_walls"]; all randomness from the seeded random.Random.
# =============================================================================

def _cube_grid(cuts):
    """Vertices and outward-facing quads of the cube [-1, 1]^3, each edge cut
    into cuts + 1 segments."""
    m = cuts + 1
    g = [-1 + 2 * i / m for i in range(m + 1)]
    index, verts, faces = {}, [], []

    def vid(p):
        key = tuple(round(c, 6) for c in p)
        if key not in index:
            index[key] = len(verts)
            verts.append(p)
        return index[key]

    for axis in range(3):
        a1, a2 = [i for i in range(3) if i != axis]
        # cross(e_a1, e_a2) points +x, -y, +z for axis 0, 1, 2.
        base_sign = -1 if axis == 1 else 1
        for sign in (-1, 1):
            for i in range(m):
                for j in range(m):
                    quad = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0.0, 0.0, 0.0]
                        p[axis], p[a1], p[a2] = sign, g[i + di], g[j + dj]
                        quad.append(vid(tuple(p)))
                    if sign * base_sign < 0:
                        quad.reverse()
                    faces.append(quad)
    return np.array(verts, float), np.array(faces, np.int64)


def _make_prototypes(count, cuts, roundness, jitter, rng):
    """Rounded, lumpy unit stones. Each fits the box [-0.5, 0.5]^3 exactly, so
    scaling by (length, depth, height) gives the stone's real size."""
    base, faces = _cube_grid(cuts)
    dirs = base / np.linalg.norm(base, axis=1)[:, None]
    protos = []
    for _ in range(count):
        v = base * (1 - roundness) + dirs * roundness
        # Low-frequency lumps: a few random waves over the surface direction.
        lump = np.zeros(len(v))
        for _ in range(4):
            w = np.array([rng.uniform(-3, 3) for _ in range(3)])
            lump += np.sin(dirs @ w + rng.uniform(0, 6.3))
        v = v * (1 + jitter * lump / 4)[:, None]
        # Fieldstones often have one flatter side: squash a random half a bit.
        ax = rng.randrange(3)
        sgn = rng.choice((-1, 1))
        side = v[:, ax] * sgn > 0
        v[side, ax] *= rng.uniform(0.75, 0.95)
        lo, hi = v.min(axis=0), v.max(axis=0)
        protos.append((v - (lo + hi) / 2) / (hi - lo))
    return protos, faces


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
    a_owns = (k + (A.id < B.id)) % 2 == 0
    return (outer, "through") if a_owns else (near, "plain")


class _StoneMesh:
    """Collects transformed stone copies for one wall group, then makes a mesh."""

    def __init__(self):
        self.verts, self.faces, self.cols = [], [], []
        self.nv = 0

    def add(self, proto, pfaces, mat, center, shade):
        v = proto @ mat.T + center
        self.verts.append(v)
        self.faces.append(pfaces + self.nv)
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
        mesh.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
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


def build_stone_walls(walls, params, collection, rng):
    """High-detail walls: stones + pebbles per group, plus a mud core per group.
    Returns {group: (stone_obj, mud_obj)} and the stone count."""
    sw = params["stone_walls"]
    protos, pfaces = _make_prototypes(sw["prototypes"], sw["prototype_subdiv"],
                                      sw["roundness"], sw["shape_jitter"], rng)
    pebbles, pebfaces = _make_prototypes(max(4, sw["prototypes"] // 4), sw["pebble_subdiv"],
                                         sw["pebble_roundness"], sw["shape_jitter"], rng)
    junctions = find_junctions(walls, sw["junction_tolerance"])
    levels = _global_levels(sw, max(w.height for w in walls), rng)
    var = sw["colors"]["basalt_variation"]
    rad = math.radians

    def rot(roll, tilt, yaw):
        """Small random rotation in the stone's own frame (x along, y across, z up)."""
        cr, sr = math.cos(roll), math.sin(roll)
        ct, st = math.cos(tilt), math.sin(tilt)
        cy, sy = math.cos(yaw), math.sin(yaw)
        Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])   # roll in the wall face
        Rx = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])   # tilt out of the face
        Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])   # yaw
        return Rz @ Rx @ Ry

    groups, count = {}, 0
    for w in walls:
        sm = groups.setdefault(w.group, _StoneMesh())
        ux, uy = w.u
        nx, ny = w.n
        frame = np.array([[ux, nx, 0.0], [uy, ny, 0.0], [0.0, 0.0, 1.0]])
        t = w.thickness

        def place(s0, s1, z0, z1, side, pebble=True, top=False):
            """One stone filling s0..s1, z0..z1. side = -1/+1 face, 0 through-stone.
            top=True seats the stone flush with the wall top."""
            nonlocal count
            gap = rng.uniform(*sw["joint_gap"])
            L = max(s1 - s0 - gap, 0.04)
            H = max((z1 - z0) * (1 - rng.uniform(*sw["height_shrink"])) - gap, 0.04)
            bulge = rng.uniform(*sw["bulge"])
            if side == 0:
                D = t + 2 * max(bulge, 0.0)
                off = rng.uniform(-0.01, 0.01)
            else:
                D = rng.uniform(*sw["stone_depth"])
                off = side * (t / 2 - D / 2 + bulge)
            if top:
                zc = w.height - H / 2               # bond course: flush with the top
            else:
                zc = (z0 + z1) / 2 + rng.uniform(-sw["z_jitter"], sw["z_jitter"])
                zc = min(zc, w.height - H / 2)      # never poke above the wall top
            R = rot(rad(rng.uniform(-sw["roll_deg"], sw["roll_deg"])),
                    rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"])),
                    rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"])))
            mat = frame @ R @ np.diag([L, D, H])
            sc = (s0 + s1) / 2
            center = np.array([*w.point(sc, off), zc])
            sm.add(protos[rng.randrange(len(protos))], pfaces, mat, center,
                   1 + var * rng.uniform(-1, 1))
            count += 1
            # Pack a pebble into the joint at the stone's far end, sitting just
            # behind the face so it fills the joint instead of sticking out.
            if pebble and side != 0 and rng.random() < sw["pebble_chance"]:
                ps = rng.uniform(*sw["pebble_size"])
                pz = rng.uniform(z0 + ps / 2, max(z0 + ps / 2, z1 - ps / 2))
                pc = np.array([*w.point(s1, side * (t / 2 - ps / 2 - sw["pebble_recess"])), pz])
                # Chinking stones are flat-ish, pushed in edge-first between stones.
                pm = frame @ rot(rad(rng.uniform(-40, 40)), 0, 0) @ \
                    np.diag([ps, ps * sw["pebble_flatten"], ps * rng.uniform(0.6, 1.0)])
                sm.add(pebbles[rng.randrange(len(pebbles))], pebfaces, pm, pc,
                       1.25 + var * rng.uniform(-1, 1))

        def run(a, b, z0, z1, side, top=False):
            """Fill a..b with stones of random length on one side (or through)."""
            pos, lmin, lmax = a, sw["min_stone"], sw["stone_length"][1]
            while b - pos > 1e-3:
                rem = b - pos
                l = rng.uniform(*sw["stone_length"])
                if rem - l < lmin:                   # don't leave a sliver
                    l = rem if rem <= lmax * 1.3 else rem / 2
                place(pos, pos + l, z0, z1, side, top=top)
                pos += l

        courses = _wall_courses(w, levels, sw)
        top_k = len(courses) - 1
        for ci, (z0, z1, k) in enumerate(courses):
            s_lo, ka = _end_limit(w, 0, k, z1, junctions)
            s_hi, kb = _end_limit(w, 1, k, z1, junctions)
            # Split the course at openings that cut through it.
            cuts = sorted((op.lo, op.hi) for op in w.openings
                          if op.sill < z1 - 1e-6 and op.sill + op.height > z0 + 1e-6)
            # 'jamb' ends get through-stones like free ends, but sit flush
            # with the opening instead of overhanging into it.
            spans, a, kind_a = [], s_lo, ka
            for lo, hi in cuts:
                if lo > a:
                    spans.append((a, min(lo, s_hi), kind_a, "jamb"))
                a, kind_a = max(a, hi), "jamb"
            if s_hi > a:
                spans.append((a, s_hi, kind_a, kb))

            for a, b, ea, eb in spans:
                # Stones at a free end, an owned corner or a jamb stick out a
                # little past it, so they cover the end of the mud core.
                if ea == "through":
                    a -= rng.uniform(*sw["end_overhang"])
                if eb == "through":
                    b += rng.uniform(*sw["end_overhang"])
                span = b - a
                if span < sw["min_stone"] * 0.5:
                    continue
                if ci == top_k and sw["top_course_through"]:
                    run(a, b, z0, z1, 0, top=True)   # bond course caps the wall top
                    continue
                tl = sw["through_length"]
                big_a, big_b = ea in ("through", "jamb"), eb in ("through", "jamb")
                if big_a and big_b and span < 2 * tl[0]:
                    place(a, b, z0, z1, 0)
                    continue
                if big_a:
                    l = min(rng.uniform(*tl), span / 2)
                    place(a, a + l, z0, z1, 0)
                    a += l
                if big_b:
                    l = min(rng.uniform(*tl), b - a)
                    place(b - l, b, z0, z1, 0, pebble=False)
                    b -= l
                if b - a > 1e-3:
                    for side in (-1, 1):             # the two independent faces
                        run(a, b, z0, z1, side)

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
