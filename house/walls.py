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
import random

import bmesh
import bpy
import numpy as np


def _add_box(bm, wall, s0, s1, z0, z1):
    """Add the part of a wall between s0..s1 along it and z0..z1 up."""
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
        return
    h = wall.thickness / 2
    # An end piece follows the wall's end, which may be cut at a slant.
    k0 = wall.skew_a if s0 == 0.0 else 0.0
    k1 = wall.skew_b if s1 == wall.length else 0.0
    corners = [wall.point(s0 - k0 * h, -h), wall.point(s1 - k1 * h, -h),
               wall.point(s1 + k1 * h, h), wall.point(s0 + k0 * h, h)]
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

def _make_prototypes(count, cfg, rng):
    """Irregular, rounded fieldstones. Each is the convex hull of a cloud of
    points on a lumpy sphere, with one side flattened a little (the face a
    builder turns outward, +y), then subdivided and smoothed so it reads as a
    water- and weather-worn basalt boulder rather than a cut block. Each fits
    the box [-0.5, 0.5]^3 exactly, so scaling by (length, depth, height) gives
    the stone's real size. Returns a list of (verts (N, 3), tris (M, 3)).

    cfg: points [min, max], lump (radial lumpiness), squareness (x, y, z)
    exponents, flat_face [min, max]
    (where the outer side is cut, 1 = not at all), smooth_cuts, smooth."""
    out = []
    for _ in range(count):
        waves = [(np.array([rng.gauss(0, 1.6) for _ in range(3)]), rng.uniform(0, 6.3))
                 for _ in range(3)]
        cap = rng.uniform(*cfg["flat_face"])
        bm = bmesh.new()
        for _ in range(rng.randint(*cfg["points"])):
            d = np.array([rng.gauss(0, 1) for _ in range(3)])
            d /= np.linalg.norm(d)
            r = 1 + cfg["lump"] * sum(math.sin(float(d @ k) + ph) for k, ph in waves) / 3
            # Superellipsoid: fuller than an egg, so the stone keeps most of
            # its outline right up to the wall face (exponent < 1 = boxier).
            v = np.sign(d) * np.abs(d) ** np.array(cfg["squareness"]) * r
            v[1] = min(v[1], cap)
            if cfg.get("flat_back"):                 # through-stones show both faces
                v[1] = max(v[1], -cap)
            bm.verts.new(v)
        bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        if cfg["smooth_cuts"]:
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cfg["smooth_cuts"],
                                      smooth=cfg["smooth"], use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.verts.index_update()
        V = np.array([v.co[:] for v in bm.verts], float)
        F = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
        bm.free()
        lo, hi = V.min(axis=0), V.max(axis=0)
        out.append(((V - (lo + hi) / 2) / (hi - lo), F))
    return out


def _outline_2d(kind, rng, jit):
    """A stone's face outline in [-1, 1]^2 (x along the wall, z up)."""
    if kind == "rect":
        c = rng.uniform(0.12, 0.3)                       # knocked-off corners
        pts = [(1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1),
               (-1, 1 - c), (-1, -1 + c), (-1 + c, -1), (1 - c, -1)]
    elif kind == "block":                                # squared by a mason: crisp corners
        c = rng.uniform(0.03, 0.09)
        pts = [(1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1),
               (-1, 1 - c), (-1, -1 + c), (-1 + c, -1), (1 - c, -1)]
    elif kind == "trapezoid":
        k = rng.uniform(0.55, 0.85)
        top, bot = (k, 1.0) if rng.random() < 0.6 else (1.0, k)
        sk = rng.uniform(-0.15, 0.15)                    # a little lopsided
        c = rng.uniform(0.1, 0.22)
        pts = [(bot, -1 + c), (top + sk, 1 - c), (top + sk - c, 1), (-top + sk + c, 1),
               (-top + sk, 1 - c), (-bot, -1 + c), (-bot + c, -1), (bot - c, -1)]
    elif kind == "polygon":
        n = rng.randint(5, 7)
        a0 = rng.uniform(0, 2 * math.pi)
        pts = []
        for i in range(n):
            a = a0 + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n
            ca, sa = math.cos(a), math.sin(a)
            r = 1 / max(abs(ca), abs(sa)) ** 0.6       # pushed out toward the box
            pts.append((ca * r, sa * r))
    else:                                                # oval
        pts = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
    return [(x + rng.uniform(-jit, jit), z + rng.uniform(-jit, jit)) for x, z in pts]


def _make_cut_prototypes(count, cfg, rng):
    """Roughly shaped fieldstones that fit together: a face outline drawn
    from a mix of kinds (rectangle, squared block, trapezoid, irregular polygon, oval, each
    with knocked-off corners), carried back into the wall and narrowing a
    little toward the back, with a slightly domed face. Subdivided and
    lightly smoothed, so every edge is rounded but the outline stays close to
    its box. Fits [-0.5, 0.5]^3; +y is the face. Returns [(verts, tris)].

    cfg: kinds {kind: weight}, jitter, face_inset, back_scale, dome,
    symmetric (both faces shaped alike, for through-stones), smooth."""
    kinds = list(cfg["kinds"].items())
    total = sum(w for _, w in kinds)
    out = []
    for _ in range(count):
        r, kind = rng.uniform(0, total), kinds[-1][0]
        for k, wgt in kinds:
            if r < wgt:
                kind = k
                break
            r -= wgt
        O = _outline_2d(kind, rng, cfg["jitter"])
        fi, bs = cfg["face_inset"], cfg["back_scale"]
        rings = [(1.0, 1 - fi), (0.6, 1.0)]
        rings += [(-0.6, 1.0), (-1.0, 1 - fi)] if cfg.get("symmetric") else [(-1.0, bs)]
        bm = bmesh.new()
        for y, k in rings:
            for x, z in O:
                bm.verts.new((x * k, y + rng.uniform(-0.04, 0.04), z * k))
        bm.verts.new((rng.uniform(-0.2, 0.2), 1 + cfg["dome"], rng.uniform(-0.2, 0.2)))
        if cfg.get("symmetric"):
            bm.verts.new((rng.uniform(-0.2, 0.2), -1 - cfg["dome"], rng.uniform(-0.2, 0.2)))
        bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1,
                                  smooth=cfg["smooth"], use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.verts.index_update()
        V = np.array([v.co[:] for v in bm.verts], float)
        F = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
        bm.free()
        lo, hi = V.min(axis=0), V.max(axis=0)
        out.append(((V - (lo + hi) / 2) / (hi - lo), F))
    return out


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
    lint = sw["lintel"]
    # Forced breaks, most important first: opening heads and lintel tops,
    # then window sills. A break closer than min_course to one already kept
    # is dropped (a window sill there gets a taller sill stone instead), so
    # no course is ever a thin sliver.
    want = []
    for op in wall.openings:
        head = op.sill + op.height
        lh = lint["window_height"] if op.sill > 0.05 else lint["door_height"]
        want += [(0, head), (0, head + lh), (1, op.sill)]
    forced = set()
    for _, f in sorted(want):
        f = round(f, 4)
        if mc * 0.5 < f < wall.height - mc * 0.5 and all(abs(f - g) >= mc for g in forced):
            forced.add(f)
    for f in forced:
        zs = [z for z in zs if abs(z - f) >= mc]
    zs = sorted(set(zs) | forced | {0.0, wall.height})
    if "max_course" in sw:           # a course left too tall by those breaks is halved
        zs = sorted(zs + [(a + b) / 2 for a, b in zip(zs, zs[1:]) if b - a > sw["max_course"]])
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
        self.verts, self.faces, self.cols = [], [], []
        self.nv = 0

    def add(self, proto, mat, center, shade):
        v, pfaces = proto
        v = v @ mat.T + center
        self.verts.append(v)
        self.faces.append(pfaces)
        self.cols.append(np.full((len(v), 1), shade))
        self.nv += len(v)

    def to_object(self, name, base_rgb, collection, sharp_deg=None):
        keep = [i for i, v in enumerate(self.verts) if v is not None]
        offs = np.cumsum([0] + [len(self.verts[i]) for i in keep])[:-1]
        V = np.concatenate([self.verts[i] for i in keep])
        F = np.concatenate([self.faces[i] + o for i, o in zip(keep, offs)])
        self.cols = [self.cols[i] for i in keep]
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
        if sharp_deg:                                    # squared blocks keep crisp edges
            mesh.set_sharp_from_angle(angle=math.radians(sharp_deg))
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


def build_stone_walls(walls, params, collection, rng, splay=False, plan=None):
    """High-detail walls: stones + pebbles per group, plus a mud core per group.
    With splay (Stage 4 on), window sides widen toward the room (see
    _splay_windows). plan (crooked.Plan): the walls as laid out for masonry
    when they don't meet squarely, with their styles, slants and repairs.
    Returns {group: (stone_obj, mud_obj)} and the stone count."""
    sw = params["stone_walls"]
    if plan:
        walls = plan.walls
    protos = _make_cut_prototypes(sw["prototypes"], sw["cut_shape"], rng)
    pebbles = _make_prototypes(sw["pebble_prototypes"], sw["pebble_shape"], rng)
    # Corner, end and jamb stones span the wall: bigger, blockier stones,
    # flattened on both faces.
    bigs = _make_cut_prototypes(sw["prototypes"] // 2,
                                dict(sw["cut_shape"], symmetric=True), rng)
    # Door and window jambs and sills: squared blocks, edges just softened.
    dressed = _make_cut_prototypes(sw["prototypes"] // 3, sw["dressed_shape"], rng)
    # Medium fill stones: the same rough shapes, plus the odd oval (big
    # stones are never oval). Tiny stones stay round.
    mediums = _make_cut_prototypes(sw["prototypes"], sw["fill"]["medium_shape"], rng)
    fillers = _make_prototypes(sw["prototypes"] // 2, sw["fill"]["shape"], rng)
    # Face stones on the -n side are turned 180 degrees about z, so their
    # flatter (+y) side faces out of the wall on that side too.
    flip = np.diag([-1.0, -1.0, 1.0])
    if plan:                 # each part of the house has its own course heights
        junctions = plan.ends
        group_levels = {g: _global_levels(sw, max(w.height for w in walls), rng)
                        for g in dict.fromkeys(w.group for w in walls)}
        plan.levels = group_levels
    else:
        junctions = find_junctions(walls, sw["junction_tolerance"])
        shared_levels = _global_levels(sw, max(w.height for w in walls), rng)
    house_sw = sw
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
    # Every big stone laid, per group, as (x, y, z, ux, uy, half-length,
    # half-depth, half-height, wall id): lets the fill pass on one wall see the
    # corner stones of the wall it meets.
    boxes = {}
    timbers = []             # door lintel beams: (wall, s0, s1, z0, z1)
    by_group = {}
    for w in walls:
        by_group.setdefault(w.group, []).append(w)

    if plan:                 # the corner stones first: walls stop against them
        for g, shape, mat, center, shade, box in plan.lay_quoins(rng):
            groups.setdefault(g, _StoneMesh()).add(shape, mat, center, shade)
            boxes.setdefault(g, []).append(box)
            count += 1

    def build_wall(w):
        nonlocal count
        sw = plan.styles[w.id] if plan else house_sw
        levels = group_levels[w.group] if plan else shared_levels
        var = sw["colors"]["basalt_variation"]
        sm = groups.setdefault(w.group, _StoneMesh())

        def lay(proto, mat, center, shade):
            """Add a stone, bent along with its wall."""
            sm.add(proto, mat, center, shade)
            if plan:
                sm.verts[-1] = plan.world(w, sm.verts[-1])

        ux, uy = w.u
        nx, ny = w.n
        frame = np.array([[ux, nx, 0.0], [uy, ny, 0.0], [0.0, 0.0, 1.0]])
        t = w.thickness
        # What each face shows, for the gap-filling pass: stone outlines
        # (s, z, half-length, half-height) and the areas to fill.
        laid = {-1: [], 1: []}
        if plan:
            for sd, *mark in plan.corner_marks(w):
                laid[sd].append(tuple(mark))
        # Solids other stones must sit on: door beams, and sill stones that
        # stand taller than their course. (s0, s1, z0, top)
        wall_beams = []
        areas = []

        # Stretches of this wall laid again later, with stones of their own.
        again = [q for q in sw.get("relaid", ()) if q["wall"] == w.id]

        def newer(s, z):
            return next((q for q in again if q["s"][0] < s < q["s"][1] and q["z"][0] < z < q["z"][1]), None)

        def place(s0, s1, z0, z1, side, pebble=True, top=False, dressed_block=False):
            """One stone filling s0..s1, z0..z1. side = -1/+1 face, 0 through-stone.
            top=True seats the stone flush with the wall top. dressed_block:
            a squared jamb or sill block, square to the opening and full height."""
            nonlocal count
            if plan and side and plan.in_patch(w, side, (s0 + s1) / 2, (z0 + z1) / 2):
                return                          # left for the repair's own stones
            # A stone over a door beam sits on the beam: its slot starts at
            # the beam top. Too little room left: leave it to the stones
            # around it (they stretch down to the beam).
            on_beam = False
            for b0, b1, bz0, bz1 in wall_beams:
                if s0 < b1 and s1 > b0 and z0 < bz1 + 0.12 and z1 > bz0:
                    z0 = max(z0, bz1 + sw["lintel"]["clear_gap"])
                    on_beam = True
                    if z1 - z0 < sw["min_course"] * 0.5:
                        return
            gap = rng.uniform(*sw["joint_gap"])
            L = max(s1 - s0 - gap, 0.04)
            shrink = 0.0 if dressed_block or on_beam else rng.uniform(*sw["height_shrink"])
            H = max((z1 - z0) * (1 - shrink) - gap, 0.04)
            bulge = 0.0 if dressed_block else rng.uniform(*sw["bulge"])
            if side == 0:
                D = t + 2 * max(bulge, 0.0)
                off = rng.uniform(-0.01, 0.01)
            else:
                D = rng.uniform(*sw["stone_depth"])
                off = side * (t / 2 - D / 2 + bulge)
            if top:
                zc = w.height - H / 2               # bond course: flush with the top
            else:
                # Seat the stone anywhere in its slot (low, high or middle),
                # so courses don't read as neat rows.
                slack = max(0.0, (z1 - z0) - H - gap)
                zc = z0 + gap / 2 + H / 2 + rng.uniform(0, slack)
                zc += rng.uniform(-sw["z_jitter"], sw["z_jitter"])
                zc = min(zc, w.height - H / 2)      # never poke above the wall top
            jr = sw.get("jamb_turn", 0.15) if dressed_block else 1.0
            R = rot(rad(rng.uniform(-sw["roll_deg"], sw["roll_deg"]) * jr),
                    rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"]) * jr),
                    rad(rng.uniform(-sw["tilt_deg"], sw["tilt_deg"]) * jr))
            turn = flip if side < 0 else np.eye(3)
            mat = frame @ R @ turn @ np.diag([L, D, H])
            sc = (s0 + s1) / 2
            if dressed_block:
                zc = (z0 + z1) / 2
            elif on_beam:
                # Bedded right down on the beam, and a little bigger to fill
                # the course.
                H = (z1 - z0) - gap
                zc = z0 + H / 2
            center = np.array([*w.point(sc, off), zc])
            pool = dressed if dressed_block else (bigs if side == 0 else protos)
            fresh = newer(sc, zc) if again else None
            lay(pool[rng.randrange(len(pool))], mat, center,
                (1 + var * rng.uniform(-1, 1)) * (fresh["tone"] if fresh else 1.0))
            if plan:
                center = plan.world(w, center[None, :])[0]
            count += 1
            for sd in ((-1, 1) if side == 0 else (side,)):
                laid[sd].append((sc, zc, L / 2, H / 2))
            boxes.setdefault(w.group, []).append(
                (center[0], center[1], zc, ux, uy, L / 2, D / 2, H / 2, w.id))
            if not pebble:
                return
            for sd in ((-1, 1) if side == 0 else (side,)):
                # Pack a chinking stone into the joint at the stone's far end.
                if rng.random() < sw["pebble_chance"]:
                    ps = rng.uniform(*sw["pebble_size"])
                    chink(s1, rng.uniform(z0 + ps / 2, max(z0 + ps / 2, z1 - ps / 2)), sd, ps)
                # A stone lower than its course leaves a void above it: fill
                # it with small stones, as in the excavated walls.
                void = z1 - (zc + H / 2)
                if not top and void > sw["pebble_size"][0] * 0.7:
                    for _ in range(max(1, int(L / 0.14))):
                        if rng.random() < sw["void_fill_chance"]:
                            ps = min(rng.uniform(*sw["pebble_size"]), void * 1.15)
                            chink(rng.uniform(s0 + ps / 2, max(s0 + ps / 2, s1 - ps / 2)),
                                  z1 - void / 2, sd, ps)

        def chink(sc, zc, side, ps):
            """A small stone pushed into a joint or void, just behind the face."""
            pc = np.array([*w.point(sc, side * (t / 2 - ps / 2 - sw["pebble_recess"])), zc])
            pm = frame @ rot(rad(rng.uniform(-40, 40)), 0, 0) @ \
                np.diag([ps, ps * sw["pebble_flatten"], ps * rng.uniform(0.6, 1.0)])
            lay(pebbles[rng.randrange(len(pebbles))], pm, pc,
                1.25 + var * rng.uniform(-1, 1))
            laid[side].append((sc, zc, ps / 2, ps * 0.4))

        def fill(side, repair=None):
            """Pack the mud still showing on one face with stones of many
            sizes, biggest gaps first: map the face on a grid, then for each
            size (large to small) find every spot where a stone that size
            fits clear of its neighbours and set one there. repair: fill only
            a wall repair, with its own sizes and shade."""
            nonlocal count
            f = repair["fill"] if repair else sw["fill"]
            tone = repair["tone"] if repair else 1.0
            res, g = f["cell"], f["gap"]
            if repair and "over" in repair:
                areas.append(repair["over"])
            if not areas:
                return
            s_min = min(a for a, _, _, _ in areas)
            s_max = max(b for _, b, _, _ in areas)
            ns = int(math.ceil((s_max - s_min) / res)) + 1
            nz = int(math.ceil(w.height / res)) + 1
            S = s_min + np.arange(ns) * res
            Z = np.arange(nz) * res
            free = np.zeros((ns, nz), bool)
            for a, b, z0, z1 in areas:
                i0, i1 = np.searchsorted(S, a), np.searchsorted(S, b, "right")
                j0, j1 = np.searchsorted(Z, z0), np.searchsorted(Z, z1, "right")
                free[i0:i1, j0:j1] = True
            p = f["outline_power"]
            for sc, zc, hl, hh in laid[side]:
                hl, hh = hl * f["outline_scale"] + g, hh * f["outline_scale"] + g
                i0, i1 = np.searchsorted(S, sc - hl), np.searchsorted(S, sc + hl, "right")
                j0, j1 = np.searchsorted(Z, zc - hh), np.searchsorted(Z, zc + hh, "right")
                if i1 <= i0 or j1 <= j0:
                    continue
                ds = np.abs(S[i0:i1, None] - sc) / hl
                dz = np.abs(Z[None, j0:j1] - zc) / hh
                free[i0:i1, j0:j1] &= ds ** p + dz ** p > 1
            for b0, b1, bz0, bz1 in wall_beams:          # door beams are solid
                i0, i1 = np.searchsorted(S, b0 - g), np.searchsorted(S, b1 + g, "right")
                j0, j1 = np.searchsorted(Z, bz0 - g), np.searchsorted(Z, bz1 + g, "right")
                free[i0:i1, j0:j1] = False
            # The other walls of this house: their stones that reach this face
            # (corner stones) are taken, and no filler may sit inside them.
            P0 = np.array(w.point(0.0, side * t / 2))
            U, N = np.array(w.u), np.array(w.n)
            S_true = plan.face_s(w, S, side) if plan else S
            cells = P0[None, None, :] + S_true[:, None, None] * U[None, None, :]
            for B in walls if plan else by_group[w.group]:
                if B is w:
                    continue
                Ub, Nb = np.array(B.u), np.array(B.n)
                rel = cells - np.array(B.a)[None, None, :]
                along, across = rel @ Ub, rel @ Nb
                m = f["corner_margin"]
                inside = (np.abs(across) < B.thickness / 2 - m) & \
                         (along > m) & (along < B.length - m)
                free &= ~(inside[:, :1] & (Z[None, :] < B.height))
            k_out = f["outline_scale"]
            near_boxes = [b for bs in boxes.values() for b in bs] if plan else boxes.get(w.group, [])
            for x, y, zc, bux, buy, hl, hd, hh, wid in near_boxes:
                if wid == w.id:
                    continue
                hl, hd, hh = hl * k_out, hd * k_out, hh * k_out   # rounded, not a box
                cu, cn = np.array([bux, buy]), np.array([-buy, bux])
                corners = np.array([[x, y]]) + np.array(
                    [a * hl * cu + b * hd * cn for a in (-1, 1) for b in (-1, 1)])
                ss = (corners - P0) @ U
                nn = (corners - P0) @ N * side          # >0: in front of the face
                if nn.max() < -0.12 or nn.min() > 0.05:
                    continue                             # doesn't reach this face
                i0, i1 = np.searchsorted(S_true, ss.min() - g), np.searchsorted(S_true, ss.max() + g, "right")
                j0, j1 = np.searchsorted(Z, zc - hh - g), np.searchsorted(Z, zc + hh + g, "right")
                free[i0:i1, j0:j1] = False
            if repair:
                from .layout import _inside_poly
                free &= np.array([[_inside_poly(repair["outline"], (s, z)) for z in Z] for s in S])
            nrng = np.random.default_rng(rng.randrange(2 ** 31))

            def fits(rx, rz):
                """Cells where a rectangle of half-size (rx, rz) is clear,
                via a summed-area table of the taken cells."""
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
                """Push each side of the cell box [i0, i1) x [j0, j1) out while
                the strip beyond it is clear, so the stone fills its gap."""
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

            def set_stone(i0, i1, j0, j1, pool, shade, proud, small=False):
                nonlocal count
                gc = int(math.ceil(g / res))
                # Keep a joint on every side, and shrink the box by it.
                hl = max((i1 - i0) * res / 2 - g, 0.015)
                hh = max((j1 - j0) * res / 2 - g, 0.015)
                sc = S[0] + (i0 + i1 - 1) * res / 2
                zc = (j0 + j1 - 1) * res / 2
                hl *= f["grow"]
                hh *= f["grow"]
                D = (2 * max(hl, hh) if small else max(2 * min(hl, hh) * 1.6, f["min_depth"])) \
                    * rng.uniform(1.0, 1.3)
                off = side * (t / 2 - D / 2 + rng.uniform(*proud))
                R = rot(rad(rng.uniform(-f["roll_deg"], f["roll_deg"])),
                        rad(rng.uniform(-4, 4)), rad(rng.uniform(-4, 4)))
                turn = flip if side < 0 else np.eye(3)
                mat = frame @ R @ turn @ np.diag([2 * hl, D, 2 * hh])
                lay(pool[rng.randrange(len(pool))], mat,
                    np.array([*w.point(sc, off), zc]), shade * tone)
                laid[side].append((sc, zc, hl, hh))
                count += 1
                free[max(0, i0 - gc):i1 + gc, max(0, j0 - gc):j1 + gc] = False

            # Medium stones: largest first, each set in a clear spot and then
            # grown until it nearly touches its neighbours, so it fits its gap.
            for rx, rz in f["sizes"]:
                ok = fits(rx + g, rz + g)
                cand = np.argwhere(ok)
                if not len(cand):
                    continue
                kx, kz = int(round(rx / res)), int(round(rz / res))
                for ci in nrng.permutation(len(cand)):
                    i, j = cand[ci]
                    i0, i1, j0, j1 = i - kx, i + kx + 1, j - kz, j + kz + 1
                    if i0 < 0 or j0 < 0 or i1 > ns or j1 > nz or not free[i0:i1, j0:j1].all():
                        continue
                    i0, i1, j0, j1 = grow(i0, i1, j0, j1, *f["max_size"])
                    pool = mediums
                    set_stone(i0, i1, j0, j1, pool, 1 + var * rng.uniform(-1, 1), f["proud"])
            # Then just the odd small stone, in gaps that are still open.
            tx, tz = f["small_size"]
            ok = fits(tx + g, tz + g)
            cand = np.argwhere(ok)
            kx, kz = int(round(tx / res)), int(round(tz / res))
            for ci in nrng.permutation(len(cand)):
                i, j = cand[ci]
                i0, i1, j0, j1 = i - kx, i + kx + 1, j - kz, j + kz + 1
                if i0 < 0 or j0 < 0 or i1 > ns or j1 > nz or not free[i0:i1, j0:j1].all():
                    continue
                if rng.random() > f["small_chance"]:
                    free[i, j] = False
                    continue
                set_stone(i0, i1, j0, j1, fillers, 1.15 + var * rng.uniform(-1, 1),
                          f["small_proud"], small=True)

        def run(a, b, z0, z1, side, top=False, lengths=None):
            """Fill a..b with stones of random length on one side (or through).
            Now and then a slot holds two smaller stones, one on the other."""
            lengths = lengths or sw["stone_length"]
            pos, lmin, lmax = a, sw["min_stone"] * 0.7, lengths[1]
            while b - pos > 1e-3:
                rem = b - pos
                fresh = newer(pos + 0.05, (z0 + z1) / 2) if again else None
                if fresh and "length" in fresh:
                    l = min(rem, rng.uniform(*fresh["length"]))
                    l = rem if rem - l < lmin else l
                    place(pos, pos + l, z0, z1, side, top=top)
                    pos += l
                    continue
                l = rng.uniform(*lengths)
                if rem - l < lmin:                   # don't leave a sliver
                    l = rem if rem <= lmax * 1.3 else rem / 2
                h = z1 - z0
                if (not top and side != 0 and lengths is sw["stone_length"]
                        and h >= sw["stack_min_course"] and rng.random() < sw["stack_chance"]):
                    zm = z0 + h * rng.uniform(0.38, 0.62)
                    run(pos, pos + l, z0, zm, side, lengths=sw["stack_length"])
                    run(pos, pos + l, zm, z1, side, lengths=sw["stack_length"])
                elif side != 0 and not top and rng.random() < sw["skip_chance"]:
                    pass        # left open: the fill pass sets medium stones here
                else:
                    place(pos, pos + l, z0, z1, side, top=top)
                pos += l

        courses = _wall_courses(w, levels, sw)
        top_k = len(courses) - 1
        for ci, (z0, z1, k) in enumerate(courses):
            if plan:
                (s_lo, ka), (s_hi, kb) = plan.limit(w, 0, k, z1), plan.limit(w, 1, k, z1)
            else:
                s_lo, ka = _end_limit(w, 0, k, z1, junctions)
                s_hi, kb = _end_limit(w, 1, k, z1, junctions)
            # Split the course at openings that cut through it.
            cuts = [(op.lo, op.hi, "jamb") for op in w.openings
                    if op.sill < z1 - 1e-6 and op.sill + op.height > z0 + 1e-6]
            # A window sits on one solid sill stone, a little wider than the
            # window, in the course just below it.
            se = sw["sill_extend"]
            for op in w.openings:
                # The course that ends at the sill, or just under it when
                # that break was dropped: then the sill stone stands taller
                # than its course, and the stones above sit on it.
                if op.sill > 0.05 and -1e-4 < op.sill - z1 < sw["min_course"]:
                    lo, hi = max(op.lo - se, s_lo), min(op.hi + se, s_hi)
                    if op.beam:                 # a wide one stands on several
                        n_ = math.ceil((hi - lo) / 0.75)
                        for i_ in range(n_):
                            place(lo + (hi - lo) * i_ / n_ + 0.006, lo + (hi - lo) * (i_ + 1) / n_ - 0.006, z0, max(z1, op.sill), 0,
                                  pebble=False, dressed_block=True)
                    else:
                        place(lo, hi, z0, max(z1, op.sill), 0, pebble=False, dressed_block=True)
                    if op.sill > z1 + 1e-4:
                        wall_beams.append((lo, hi, z1, op.sill))
                    cuts.append((lo, hi, "plain"))
            # Over every opening, in the course that starts at its head: a
            # basalt slab (windows) or a timber beam (doors) bearing on the
            # jambs at both sides. The stones of that course butt against it.
            lint = sw["lintel"]
            for op in w.openings:
                if abs(op.sill + op.height - z0) < 1e-4:
                    bl, br = rng.uniform(*lint["bearing"]), rng.uniform(*lint["bearing"])
                    if op.rest is not None:
                        bl = br = op.rest
                    m0, m1 = (plan.beam_margin(w, 0), plan.beam_margin(w, 1)) if plan else (0.0, 0.0)
                    lo, hi = max(op.lo - bl, s_lo + m0), min(op.hi + br, s_hi - m1)
                    if op.sill > 0.05 and not op.beam:
                        # Seated a touch low so its eased edges still cover
                        # the head of the opening.
                        place(lo, hi, z0 - lint["slab_seat"], z1, 0, pebble=False,
                              dressed_block=True)
                    else:
                        timbers.append((w, lo, hi, z0, z1))
                        bb = _beam_box(w, lo, hi, z0, z1, lint)
                        wall_beams.append((bb[0], bb[1], bb[3], bb[4]))
                        # If the course is taller than the beam, lay stones
                        # on the beam to fill the rest of the course.
                        bt = z0 + lint["door_height"]
                        if z1 - bt > lint["over_beam_min"]:
                            for sd in (-1, 1):
                                run(lo, hi, bt, z1, sd)
                            areas.append((lo, hi, bt, min(z1, w.height - sw["mud_top_inset"])))
                    cuts.append((lo, hi, "plain"))
            cuts.sort()
            # 'jamb' ends get squared blocks, flush with the opening.
            spans, a, kind_a = [], s_lo, ka
            for lo, hi, kind in cuts:
                if lo > a:
                    spans.append((a, min(lo, s_hi), kind_a, kind))
                a, kind_a = max(a, hi), kind
            if s_hi > a:
                spans.append((a, s_hi, kind_a, kb))

            for a, b, ea, eb in spans:
                a0, b0 = a, b
                # Stones at a free end, an owned corner or a jamb stick out a
                # little past it, so they cover the end of the mud core.
                # Rounded stones would leave the end of the mud core bare, so
                # end stones stand a little past free ends and owned corners,
                # and a little into door and window openings.
                over = {"through": 1.0, "jamb": sw["jamb_overhang_scale"]}
                if ea in over:
                    a -= rng.uniform(*sw["end_overhang"]) * over[ea]
                if eb in over:
                    b += rng.uniform(*sw["end_overhang"]) * over[eb]
                span = b - a
                if span < sw["min_stone"] * 0.5:
                    continue
                # Fill over the mud core, which stops short of free ends and
                # openings; at a wall junction it runs on to the corner edge
                # (the other wall's stones and body are masked off in fill).
                ins = sw["mud_inset"]

                def fill_end(i, pos, kind, at_wall_end):
                    # Against a lintel or sill stone: stop right at it.
                    if not at_wall_end and kind == "plain":
                        return pos
                    if at_wall_end and kind != "jamb" and plan:
                        e = plan.fill_end(w, i, z1)
                        if e is not None:
                            return e
                    elif at_wall_end and kind != "jamb":
                        j = junctions[(w.id, i)]
                        if j and j[0].height >= z1 - 0.01:
                            return 0.0 if i == 0 else w.length
                    return pos + ins * 0.5 if i == 0 else pos - ins * 0.5

                a_end = abs(a0 - s_lo) < 1e-6
                b_end = abs(b0 - s_hi) < 1e-6
                fa = fill_end(0, (max(a, ins) if a_end else a) if ea != "jamb" else a, ea, a_end)
                fb = fill_end(1, (min(b, w.length - ins) if b_end else b) if eb != "jamb" else b,
                              eb, b_end)
                areas.append((fa, fb, z0, min(z1, w.height - sw["mud_top_inset"])))
                # Where each face starts and stops: the corner stones' ends.
                stop = {sd: [a, b] for sd in (-1, 1)}
                cap_a, cap_b = a, b
                if plan:
                    legs_a = {sd: plan.leg(w, 0, sd, z0, z1) for sd in stop} if a_end else {}
                    legs_b = {sd: plan.leg(w, 1, sd, z0, z1) for sd in stop} if b_end else {}
                    legs_a = {sd: l for sd, l in legs_a.items() if l is not None}
                    legs_b = {sd: l for sd, l in legs_b.items() if l is not None}
                    for sd, l in legs_a.items():
                        stop[sd][0] = l
                    for sd, l in legs_b.items():
                        stop[sd][1] = w.length - l
                    cap_a = max(legs_a.values(), default=a)
                    cap_b = w.length - max(legs_b.values()) if legs_b else b
                if plan and plan.styles[w.id]["quoins"].get("pack"):
                    # Corner stones and courses out of step: a flat stone
                    # fills the notch over or under the shorter corner stone.
                    for i, legs in ((0, legs_a), (1, legs_b)):
                        for sd, far in legs.items():
                            for q0, q1, l in plan.corner[w.id, i][sd]:
                                n0, n1 = max(q0, z0), min(q1, z1)
                                if far - l > 0.08 and n1 - n0 > 0.03:
                                    ends = (l, far) if i == 0 else (w.length - far, w.length - l)
                                    place(*ends, n0, n1, sd, pebble=False)
                if ci == top_k and sw["top_course_through"]:
                    # Bond course: caps the wall top.
                    run(cap_a, cap_b, z0, z1, 0, top=True)
                    continue
                tl = sw["through_length"]
                big_a, big_b = ea in ("through", "jamb"), eb in ("through", "jamb")
                # Jambs: long and short blocks in turn, course by course.
                long_short = sw["jamb_long"], sw["jamb_short"]

                def end_len(kind, parity, at_end=None):
                    if kind == "jamb":
                        fresh = again and next((q for q in again if "jamb" in q and q["jamb"] == at_end), None)
                        return rng.uniform(*(fresh["jamb_length"] if fresh else long_short)[parity % 2])
                    return rng.uniform(*tl)

                if big_a and big_b and span < 2 * tl[0]:
                    place(a, b, z0, z1, 0, dressed_block="jamb" in (ea, eb))
                    continue
                if big_a:
                    l = min(end_len(ea, ci, "right"), span if plan and b_end else span / 2)
                    place(a, a + l, z0, z1, 0, dressed_block=ea == "jamb")
                    a += l
                if big_b:
                    l = min(end_len(eb, ci + 1, "left"), b - a)
                    place(b - l, b, z0, z1, 0, pebble=False, dressed_block=eb == "jamb")
                    b -= l
                for side in (-1, 1):                 # the two independent faces
                    lo = a if big_a else stop[side][0]
                    hi = b if big_b else stop[side][1]
                    if hi - lo > (0.05 if plan else 1e-3):
                        run(lo, hi, z0, z1, side)

        def let_in(op):
            """Let a window into the finished wall: the stones in its way
            come out, those at the edge are dressed back, a sill, squared
            jambs and a lintel go in, and the gaps round them are filled.
            Every other stone stays where it was."""
            q = sw["late_window"]
            w.openings.append(op)
            w.openings.sort(key=lambda o: o.lo)
            plan.settle(w)
            s0, s1, z0, z1 = op.lo, op.hi, op.sill, op.sill + op.height
            e = [rng.uniform(*q["bearing"]) for _ in range(4)]
            blocks = [(s0 - e[0], s1 + e[1], z0 - rng.uniform(*q["sill"]), z0),
                      (s0 - e[2], s1 + e[3], z1 - q["seat"], min(z1 + rng.uniform(*q["lintel"]), w.height - 0.02))]
            for k, d in enumerate((-1, 1)):
                m = z0 + op.height * rng.uniform(0.4, 0.6)
                for i, (a, b) in enumerate(((z0, m), (m, z1))):
                    l = rng.uniform(*(q["long"] if (i + k) % 2 else q["short"]))
                    edge = (s0 if d < 0 else s1) - d * rng.uniform(*sw["end_overhang"]) * sw["jamb_overhang_scale"]
                    blocks.append((*sorted((edge, edge + d * l)), a, b))
            gone = [*blocks, (s0, s1, z0, z1)]
            g, a0, u, n = q["gap"], np.array(w.a), np.array(w.u), np.array(w.n)
            for i, V in enumerate(sm.verts):
                if V is None:
                    continue
                r = V[:, :2] - a0
                S, D, Z = r @ u, r @ n, V[:, 2]
                if np.abs(D).min() > t / 2 or np.abs(D).max() > t / 2 + 0.15 or S.max() < s0 - 1 or S.min() > s1 + 1:
                    continue
                size = np.array([np.ptp(S), np.ptp(Z)])
                for b0, b1, c0, c1 in gone:
                    into = (S > b0 - g) & (S < b1 + g) & (Z > c0 - g) & (Z < c1 + g)
                    if not into.any():
                        continue
                    way = [S.max() - b0 + g, b1 + g - S.min(), Z.max() - c0 + g, c1 + g - Z.min()]
                    k = int(np.argmin(way))              # the side it sticks in from: made that much smaller
                    X = S if k < 2 else Z
                    lo, hi = X.min(), X.max()
                    f = max(0.0, 1 - way[k] / max(hi - lo, 1e-6))
                    X = lo + (X - lo) * f if k % 2 == 0 else hi - (hi - X) * f
                    S, Z = (X, Z) if k < 2 else (S, X)
                if min(np.ptp(S) / size[0], np.ptp(Z) / size[1]) < q["keep"] or min(np.ptp(S), np.ptp(Z)) < q["min"]:
                    sm.verts[i] = None
                    continue
                V = V.copy()
                V[:, :2] += np.outer(S - r @ u, u)
                V[:, 2] = Z
                sm.verts[i] = V
            for sd in laid:
                laid[sd] = [x for x in laid[sd] if not any(b0 < x[0] < b1 and c0 < x[1] < c1 for b0, b1, c0, c1 in gone)]
            for b in blocks:
                place(*b, 0, pebble=False, dressed_block=True)
            r = q["fill_reach"]
            areas[:] = [(s0 - r, s0, z0 - r, z1 + r), (s1, s1 + r, z0 - r, z1 + r), (s0, s1, z0 - r, z0), (s0, s1, z1, z1 + r)]
            areas[:] = [(a, b, c, min(d, w.height - sw["mud_top_inset"])) for a, b, c, d in areas]
            for sd in (-1, 1):
                fill(sd)

        fill.let_in = let_in
        return fill

    fills = [build_wall(w) for w in walls]       # lay every wall first,
    if plan and plan.patch:                      # (a repair gets its own stones)
        fills[[w.id for w in walls].index(plan.patch["wall"])](plan.patch["side"], plan.patch)
    if plan:                                     # old doorways are walled up with small stones
        for w, fill in zip(walls, fills):
            for op in [o for o in w.openings if o.blocked]:
                w.openings.remove(op)
                b = plan.styles[w.id]["blocked"]
                g = b["joint"]
                outline = [(op.lo + g, 0.0), (op.hi - g, 0.0), (op.hi - g, op.height - g), (op.lo + g, op.height - g)]
                for side in (-1, 1):
                    fill(side, dict(b, outline=outline, over=(op.lo, op.hi, 0.0, op.height)))
    for fill in fills:                           # then fill all the gaps
        for side in (-1, 1):
            fill(side)
    if plan:                                     # windows added later, each with its own rng
        first = rng
        for w, fill in zip(walls, fills):
            for op in plan.late[w.id]:
                rng = random.Random(f"{plan.seed}:late:{op.id}")
                fill.let_in(op)
        rng = first

    for group, sm in groups.items():
        beams = [b for b in timbers if b[0].group == group]
        if beams:
            _clear_beams(sm, beams, sw)
    splays = {}
    if splay:
        splays = window_splays(walls, params)
        for group, sm in groups.items():
            _splay_windows(sm, [x for x in splays.values() if x[0].group == group],
                           params["fittings"]["window_splay"])

    basalt = sw["colors"]["basalt"]
    mud_rgb = sw["colors"]["mud"]
    out = {}
    for group, sm in groups.items():
        stones = sm.to_object(f"wall_stones_{group}", basalt, collection, house_sw.get("sharp_deg"))
        mud = _build_mud_core([w for w in walls if w.group == group], sw,
                              collection, f"wall_mud_{group}", mud_rgb,
                              splays, params.get("fittings", {}).get("window_splay"), plan)
        parts = [stones, mud]
        beams = [b for b in timbers if b[0].group == group]
        if beams:
            parts.append(_build_lintel_beams(beams, sw, collection,
                                             f"wall_lintels_{group}", rng))
        out[group] = tuple(parts)
    return out, count


def _beam_box(w, s0, s1, z0, z1, lint):
    """The door beam's extent in its wall's frame: s range, half thickness,
    z range (matches _build_lintel_beams). The beam is always its full depth,
    even where the course it starts in is shallower; _clear_beams makes room."""
    g = lint["timber_gap"]
    return (s0 + g, s1 - g, w.thickness / 2 + lint["timber_proud"],
            z0 + g * 0.5, z0 + lint["door_height"] - g)


def _clear_beams(sm, beams, sw):
    """Make room for the door lintel beams. A stone sitting inside a beam is
    removed. A stone resting on a beam has its underside trimmed flat on the
    beam, and, if that leaves a gap, is stretched down a little to close it.
    A stone beside a beam end, below its top, has its top trimmed flat under
    the beam."""
    lint = sw["lintel"]
    g = lint["clear_gap"]
    for w, s0, s1, z0, z1 in beams:
        a, u = np.array(w.a), np.array(w.u)
        n = np.array(w.n)
        bs0, bs1, bt, bz0, bz1 = _beam_box(w, s0, s1, z0, z1, lint)
        for k, V in enumerate(sm.verts):
            if V is None:
                continue
            rel = V[:, :2] - a
            S, N, Z = rel @ u, rel @ n, V[:, 2]
            over = (S > bs0 - g) & (S < bs1 + g) & (np.abs(N) < bt + g)
            if not over.any() or Z.max() < bz0 - g or Z.min() > bz1 + g:
                continue
            zc = Z.mean()
            if bz0 <= zc <= bz1:
                sm.verts[k] = None                       # inside the beam
                continue
            V = V.copy()
            if zc > bz1:                                 # rests on the beam
                floor = bz1 + g
                bot = Z[over].min()
                if bot < floor:
                    V[over, 2] = np.maximum(Z[over], floor)
                elif bot - floor < lint["stretch_max"]:
                    # A gap over the beam: stretch the stone down to it,
                    # about its own top.
                    top = Z.max()
                    k_ = (top - floor) / max(top - Z.min(), 1e-6)
                    V[:, 2] = top - (top - Z) * k_
            else:                                        # beside / below the beam
                ceil = bz0 - g
                V[over, 2] = np.minimum(Z[over], ceil)
            # Trimmed down to a sliver: take the stone out instead.
            h0, h1 = Z.max() - Z.min(), V[:, 2].max() - V[:, 2].min()
            if h1 < max(lint["min_trimmed"], 0.5 * h0):
                sm.verts[k] = None
                continue
            sm.verts[k] = V


def _build_lintel_beams(beams, sw, collection, name, rng):
    """Door lintels: one squared timber beam per door, the full wall
    thickness, with its edges eased. Stage 4 dresses them further."""
    lint = sw["lintel"]
    bm = bmesh.new()
    for w, s0, s1, z0, z1 in beams:
        bs0, bs1, bt, bz0, bz1 = _beam_box(w, s0, s1, z0, z1, lint)
        beam = dataclasses.replace(w, thickness=2 * bt)
        _add_box(bm, beam, bs0, bs1, bz0, bz1)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=lint["timber_bevel"], segments=2,
                    affect="EDGES", clamp_overlap=True)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_point_colors(mesh, [(*sw["colors"]["timber"], 1.0)] * len(mesh.vertices))
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def window_splays(walls, params):
    """{window id: (wall, opening, inside sign)} for every window with a
    room on one side: its sides widen toward that side."""
    from .layout import opening_sides
    out = {}
    for w in walls:
        for op in w.openings:
            if op.kind == "window" and not op.beam:
                sign = opening_sides(params, w, op)[2]
                if sign:
                    out[op.id] = (w, op, sign)
    return out


def _splay_box(w, op, sign, cfg):
    """A window's splay in its wall's frame: depth of the throat (from the
    wall centre, positive toward the room side) and the widening per metre
    of depth past it."""
    d0 = -w.thickness / 2 + cfg["throat"]
    return d0, cfg["splay"] / (w.thickness / 2 - d0)


def _splay_windows(sm, splays, cfg):
    """Splayed windows: past the throat (cfg['throat'] in from the outer
    face) each side of the window slants out, cfg['splay'] wider at the
    inner face, so more light spreads into the room. Stones are cut back
    flat on the slant, as a mason dresses a reveal; a stone almost wholly
    in the way, or cut down to a sliver, is taken out. Only this wall's own
    stones are touched: none deeper than its inner face (plus face_reach
    for stones bulging out of it), so a parallel wall across the room is
    left alone."""
    g = cfg["gap"]
    for w, op, sign in splays:
        a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
        d0, k = _splay_box(w, op, sign, cfg)
        z0, z1 = op.sill + 1e-3, op.sill + op.height - 1e-3
        reach = cfg["splay"] * 2 + 0.1
        for i, V in enumerate(sm.verts):
            if V is None:
                continue
            rel = V[:, :2] - a
            S, D, Z = rel @ u, sign * (rel @ n), V[:, 2]
            d_in = w.thickness / 2 + cfg["face_reach"]
            if S.max() < op.lo - reach or S.min() > op.hi + reach or Z.max() < z0 or Z.min() > z1 \
                    or D.min() > d_in:
                continue
            w_ = k * np.clip(D - d0, 0.0, w.thickness / 2 - d0)
            lo_b, hi_b = op.lo - w_ - g, op.hi + w_ + g
            inv = (D > d0) & (D < d_in) & (S > lo_b) & (S < hi_b) & (Z > z0) & (Z < z1)
            if not inv.any():
                continue
            if inv.mean() > cfg["remove_share"]:
                sm.verts[i] = None
                continue
            left = S < op.s
            newS = np.where(left, lo_b, hi_b)
            V = V.copy()
            V[inv, :2] += np.outer(newS[inv] - S[inv], u)
            S2 = (V[:, :2] - a) @ u
            if S2.max() - S2.min() < cfg["min_keep"]:
                sm.verts[i] = None
                continue
            sm.verts[i] = V


def _build_mud_core(walls, sw, collection, name, rgb, splays=None, scfg=None, plan=None):
    """The rubble-and-mud core: the box wall, pulled in from both faces, from
    both ends and the top, and with every opening widened, so that it shows
    only in the joints between stones and never pokes into a door or window.
    A splayed window's core follows the slant of its sides."""
    bm = bmesh.new()
    inset = sw["mud_inset"]
    splays = splays or {}
    fresh = []
    for w in walls:
        if plan:
            inset = plan.styles[w.id]["mud_inset"]
            if plan.patch and plan.patch["wall"] == w.id:
                from .crooked import patch_mud
                fresh = patch_mud(bm, plan, w)
        sp = scfg["splay"] if scfg else 0.0
        ops = [dataclasses.replace(o, width=o.width + 2 * inset + (2 * sp if o.id in splays else 0.0))
               for o in w.openings]
        core = dataclasses.replace(w, thickness=w.thickness - 2 * inset, openings=ops)
        top = w.height - sw["mud_top_inset"]
        for s0, s1, z0, z1 in wall_pieces(core):
            if plan:
                from .crooked import mud_piece
                if min(z1, top) > z0 and s1 > s0:
                    mud_piece(bm, plan, w, core, s0, s1, z0, min(z1, top), [o for o in ops if o.sill < 0.05])
                continue
            s0, s1, z1 = max(s0, inset), min(s1, w.length - inset), min(z1, top)
            if z1 > z0 and s1 > s0:
                _add_box(bm, core, s0, s1, z0, z1)
        # Wedges that bring the core back out to the slanted window sides.
        tc = w.thickness / 2 - inset
        for op in w.openings:
            if op.id not in splays:
                continue
            sign = splays[op.id][2]
            d0, k = _splay_box(w, op, sign, scfg)
            for side in (-1, 1):
                edge = op.lo - inset if side < 0 else op.hi + inset
                e_out = edge + side * scfg["splay"]
                poly = [(e_out, -tc), (edge, -tc)]
                if -tc < d0 < tc:
                    poly.append((edge, d0))
                poly += [(edge + side * k * (tc - d0), tc), (e_out, tc)]
                if side > 0:
                    poly.reverse()
                vs = []
                for zz in (op.sill, op.sill + op.height):
                    vs.append([bm.verts.new((*w.point(S, sign * D), zz)) for S, D in poly])
                bm.faces.new(vs[0][::-1])
                bm.faces.new(vs[1])
                for i in range(len(poly)):
                    j = (i + 1) % len(poly)
                    bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
    if plan:
        from .crooked import corner_mud
        corner_mud(bm, plan, walls[0].group)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    fresh = {v.index for v in fresh}
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_point_colors(mesh, [(*(plan.patch["mud"] if i in fresh else rgb), 1.0) for i in range(len(mesh.vertices))])
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj
