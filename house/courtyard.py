"""Ground and courtyard. Stage 1: a flat ground plane and the courtyard outline
as a slightly raised flat face. Paving and contents come in stage 5."""

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

GROUND_COLOR = (0.78, 0.73, 0.63, 1.0)
COURTYARD_COLOR = (0.90, 0.86, 0.76, 1.0)
COURTYARD_Z = 0.004   # just above the ground, avoids z-fighting


def build_ground(params, collection):
    (x0, x1), (y0, y1) = params["ground"]["x"], params["ground"]["y"]
    mesh = bpy.data.meshes.new("ground")
    mesh.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [], [(0, 1, 2, 3)])
    obj = bpy.data.objects.new("ground", mesh)
    obj.color = GROUND_COLOR
    collection.objects.link(obj)
    return obj


def build_courtyard_outline(params, collection):
    """Flat faces of the open courtyards. Outlines are concave, so they are
    tessellated with mathutils (handles concave polygons correctly)."""
    objs = []
    for c in params["courtyards"]:
        pts = [Vector((x, y, COURTYARD_Z)) for x, y in c["outline"]]
        tris = tessellate_polygon([pts])
        mesh = bpy.data.meshes.new(c["id"])
        mesh.from_pydata([tuple(p) for p in pts], [], [tuple(t) for t in tris])
        obj = bpy.data.objects.new(c["id"], mesh)
        obj.color = COURTYARD_COLOR
        collection.objects.link(obj)
        objs.append(obj)
    return objs


# ================================================================ stage 5
# Paving and contents of the three courtyards. Everything is placed from
# params.json -> court; models that recur (pottery, querns, loom weights,
# fish) come from props.py.

import math  # noqa: E402

import numpy as np  # noqa: E402
from mathutils import Vector as _V  # noqa: E402
from mathutils.geometry import delaunay_2d_cdt  # noqa: E402

from . import props  # noqa: E402
from .layout import _make_wall  # noqa: E402
from .openings import _Frame, _box  # noqa: E402
from .roofs import _Mesh, _ccw, _dist, _inside, _prism, _shade, _wave  # noqa: E402
from .walls import _make_prototypes, _StoneMesh, build_stone_walls  # noqa: E402


def _rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _rot_axis(axis, a):
    """Rotation by angle a about a unit axis (Rodrigues)."""
    k = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def _add(m, vf, M, t, rgb, smooth=True):
    """Add a (V, F) model to a _Mesh, transformed by matrix M and offset t."""
    V, F = vf
    base = len(m.v)
    for p in V @ M.T + t:
        m.vert(p, rgb)
    for f in F:
        m.face([base + i for i in f], smooth=smooth)


def _wave_v(f, P):
    return np.array([f(p) for p in P])


def _wall_clear(walls, P):
    """Distance from each plan point to the nearest wall face (negative inside a wall)."""
    best = np.full(len(P), np.inf)
    for w in walls:
        a, b = np.array(w.a), np.array(w.b)
        e = b - a
        t = np.clip(((P - a) @ e) / (e @ e), 0, 1)
        d = np.linalg.norm(P - (a + np.outer(t, e)), axis=1) - w.thickness / 2
        best = np.minimum(best, d)
    return best


def _stair_box(params):
    """Each roof stair's plan footprint, as a polygon."""
    out = []
    for st in params["stairs"]:
        f, d, o = (np.array(st[k], float) for k in ("foot", "dir", "out"))
        L = st["risers"] * st["tread"]
        out.append(np.array([f, f + d * L, f + d * L + o * st["width"], f + o * st["width"]]))
    return out


# ------------------------------------------------------------ ground

def _earth(m, poly, cfg, wave):
    """Packed earth over a courtyard: a gently uneven surface."""
    P = _ccw(poly)
    step = cfg["step"]
    lo, hi = P.min(axis=0), P.max(axis=0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step))
    G = np.stack([gx.ravel(), gy.ravel()], 1)
    G = G[_inside(P, G) & (_dist(P, G) > step * 0.45)]
    n = len(P)
    pts = list(P) + list(G)
    co, _, faces, *_ = delaunay_2d_cdt([_V(p) for p in pts], [(i, (i + 1) % n) for i in range(n)],
                                       [list(range(n))], 1, 1e-6)
    V = np.array([(c.x, c.y) for c in co])
    T = [f for f in faces if len(f) == 3]
    T = [f for f in T if _inside(P, V[list(f)].mean(axis=0)[None])[0]]
    idx = [m.vert((x, y, cfg["z"] + cfg["noise"] * wave((x, y))),
                  _shade(cfg["color"], cfg["variation"], cfg["_rng"])) for x, y in V]
    for f in T:
        m.face([idx[i] for i in f], smooth=True)


def _cobbles(sm, poly, court, cfg, walls, exclude, rng, protos):
    """Irregular basalt cobbles, set close by eye: the biggest stones first,
    then smaller ones into the gaps. None inside a wall or an excluded
    area; the packed earth shows through in patches, and in the south
    courtyard the paving thins out toward its open sides."""
    P = _ccw(poly)
    area = abs(0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
    lo, hi = P.min(axis=0), P.max(axis=0)
    patch = _wave(rng, n=4, lo=1.5, hi=4.0)
    thin = _wave(rng, n=3, lo=1.0, hi=3.0)
    cell = 2 * cfg["radius"][1]
    grid, placed = {}, []
    R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])     # flat face (+y) up
    for (rlo, rhi), per_m2 in ((cfg["radius"], cfg["attempts_per_m2"]),
                               (cfg["small_radius"], cfg["small_attempts_per_m2"])):
        N = int(area * per_m2)
        C = np.column_stack([[rng.uniform(lo[0], hi[0]) for _ in range(N)],
                             [rng.uniform(lo[1], hi[1]) for _ in range(N)]])
        r = np.array([rng.uniform(rlo, rhi) for _ in range(N)])
        ok = _inside(P, C) & (_wall_clear(walls, C) > r + cfg["wall_clear"])
        for kind, *ex in exclude:
            if kind == "circle":
                ok &= np.linalg.norm(C - np.array(ex[0]), axis=1) > ex[1] + r
            else:
                ok &= ~_inside(ex[0], C) & (_dist(ex[0], C) > r * 0.5)
        ok &= _wave_v(patch, C) < cfg["earth_patch"]
        if "mask" in cfg:                     # paved only here and there
            ok &= cfg["mask"](C)
        if court in cfg["thin_courts"]:
            dw = _wall_clear(walls, C)
            ok &= dw < cfg["thin_reach"] * (1 + 0.5 * _wave_v(thin, C))
        for (x, y), rr in zip(C[ok], r[ok]):
            gx, gy = int(x // cell), int(y // cell)
            if any((x - a) ** 2 + (y - b) ** 2 < (rr + rb + cfg["gap"]) ** 2
                   for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, rb in grid.get((gx + i, gy + j), ())):
                continue
            grid.setdefault((gx, gy), []).append((x, y, rr))
            placed.append((x, y, rr))
    for x, y, rr in placed:
        h = rng.uniform(*cfg["height"])
        top = rng.uniform(*cfg["top"])
        if "ground" in cfg:                   # over sloping earth
            top += cfg["ground"]((x, y))
        M = _rotz(rng.uniform(0, 2 * math.pi)) @ np.diag(
            [2 * rr, 2 * rr * rng.uniform(0.7, 0.95), h]) @ R0
        sm.add(protos[rng.randrange(len(protos))], M, np.array([x, y, top - h / 2]),
               1 + rng.uniform(-cfg["variation"], cfg["variation"]))
    return len(placed)


# ------------------------------------------------------------ oven

def _oven(m, cfg, rng):
    """A clay bread oven (tabun): a dome open at the top, with a side
    opening at its foot for fuel and ash. A shell of clay, outer and inner
    faces, the opening's edges closed across the wall."""
    cx, cy = cfg["at"]
    R, H, w, top = cfg["radius"], cfg["height"], cfg["wall"], cfg["top_hole"]
    K, J = cfg.get("rows", 12), cfg.get("columns", 28)
    ang0 = math.atan2(cfg["opening_dir"][1], cfg["opening_dir"][0])
    half = cfg["opening"][0] / 2 / R
    hop = cfg["opening"][1]
    t_top = (1 - (top / R) ** 2) ** (1 / cfg["shape"])
    rgb = cfg["color"]
    lump = _wave(rng, n=3, lo=0.2, hi=0.6)

    def shell(off):
        rows = []
        for k in range(K + 1):
            t = t_top * k / K
            r = R * (1 - t ** cfg["shape"]) ** 0.5 - off
            z = H * t
            row = []
            for j in range(J):
                a = 2 * math.pi * j / J
                rr = r + cfg["lump"] * lump((math.cos(a) * 0.5 + z, math.sin(a) * 0.5))
                row.append(m.vert((cx + rr * math.cos(a), cy + rr * math.sin(a), z), _shade(rgb, 0.05, rng)))
            rows.append(row)
        return rows
    O, I = shell(0.0), shell(w)

    def hole(k, j):
        if k < 0 or k >= K:
            return False
        a = 2 * math.pi * (j + 0.5) / J
        d = math.atan2(math.sin(a - ang0), math.cos(a - ang0))
        z = H * t_top * (k + 0.5) / K
        return abs(d) < half and z < hop * math.sqrt(max(0.0, 1 - (d / half) ** 2))
    if cfg.get("smooth_mouth"):                 # the opening's edge follows a true arch
        for k in range(K + 1):
            for j in range(J):
                c4 = [hole(k + a, (j + b) % J) for a in (-1, 0) for b in (-1, 0)]
                if not any(c4) or all(c4) or (k == 0 and sum(c4) == 2):
                    continue
                for S_ in (O, I):
                    x, y, z = m.v[S_[k][j]]
                    d = math.atan2(y - cy, x - cx) - ang0
                    d = math.atan2(math.sin(d), math.cos(d))
                    f = math.hypot(d / half, z / hop)
                    r_ = math.hypot(x - cx, y - cy)
                    m.v[S_[k][j]] = (cx + r_ * math.cos(ang0 + d / f), cy + r_ * math.sin(ang0 + d / f), z / f)
    for k in range(K):
        for j in range(J):
            j2 = (j + 1) % J
            if hole(k, j):
                # Close the wall where the opening's edge runs.
                for nk, nj, e in ((k, j - 1, (O[k][j], O[k + 1][j], I[k + 1][j], I[k][j])),
                                  (k, j2, (O[k + 1][j2], O[k][j2], I[k][j2], I[k + 1][j2])),
                                  (k + 1, j, (O[k + 1][j], O[k + 1][j2], I[k + 1][j2], I[k + 1][j]))):
                    if not hole(nk, nj % J):
                        m.face(e, smooth=True)
                continue
            m.face((O[k][j], O[k][j2], O[k + 1][j2], O[k + 1][j]), smooth=True)
            m.face((I[k][j], I[k + 1][j], I[k + 1][j2], I[k][j2]), smooth=True)
    for j in range(J):                                         # rim at the top
        j2 = (j + 1) % J
        m.face((O[K][j], I[K][j], I[K][j2], O[K][j2]), smooth=True)


def _ash(m, cfg, rng):
    """Ash and charcoal spilled round the oven's mouth: a low, ragged spread."""
    cx, cy = cfg["at"]
    d = np.array(cfg["opening_dir"], float)
    c = np.array([cx, cy]) + d * cfg["ash_offset"]
    n = 40
    wob = _wave(rng, n=3, lo=0.3, hi=0.9)
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        u = np.array([math.cos(a), math.sin(a)])
        rr = cfg["ash_radius"] * (1 + 0.3 * wob(tuple(u * 0.6)))
        rr *= 1.25 if u @ d > 0 else 1.0
        ring.append(c + u * rr)
    z0 = cfg["_earth_z"]
    centre = m.vert((*c, z0 + cfg["ash_height"]), cfg["ash_color"])
    mid = [m.vert((*(c + (p - c) * 0.5), z0 + cfg["ash_height"] * 0.7), cfg["ash_color"]) for p in ring]
    rim = [m.vert((*p, z0 - 0.004), cfg["ash_color"]) for p in ring]
    for i in range(n):
        i2 = (i + 1) % n
        m.face((centre, mid[i], mid[i2]), smooth=True)
        m.face((mid[i], rim[i], rim[i2], mid[i2]), smooth=True)


# ------------------------------------------------------------ loom

def _loom(m, cfg, walls, courts, rng, inst):
    """A warp-weighted loom leaning against a wall: two posts, the cloth
    beam across their tops with the woven cloth below it, a heddle bar
    on pegs, and the warp threads hanging to two rows of clay weights."""
    w = next(x for x in walls if x.id == cfg["wall"])
    s_c = (np.array(cfg["at"]) - np.array(w.a)) @ np.array(w.u)
    sign = 1 if _inside(courts[cfg["court"]], np.array(w.point(s_c, 0.5))[None])[0] else -1
    F = _Frame(w, sign)
    t2 = w.thickness / 2
    H, W = cfg["height"], cfg["width"]
    wood, cloth, clay, yarn = cfg["wood"], cfg["cloth"], cfg["clay"], cfg["yarn"]

    def plane(z, extra=0.0):        # the warp plane: leaning back to the wall
        return t2 + cfg["base_off"] + (cfg["top_off"] - cfg["base_off"]) * z / H + extra
    for s in (s_c - W / 2, s_c + W / 2):
        _prism(m, F.p(s, plane(0, -0.05), -0.05), F.p(s, plane(H, -0.05), H), cfg["post_radius"], 8,
               _shade(wood, 0.1, rng), rng, wobble=0.01)
    zb = H - 0.12
    _prism(m, F.p(s_c - W / 2 - 0.12, plane(zb, 0.06), zb), F.p(s_c + W / 2 + 0.12, plane(zb, 0.06), zb),
           cfg["beam_radius"], 10, wood, rng)
    # Woven cloth hanging from the beam.
    zc0, zc1 = zb - 0.02, zb - cfg["woven"]
    x0, x1 = s_c - W / 2 + 0.1, s_c + W / 2 - 0.1
    vs = [m.vert(F.p(x, plane(z, 0.06 - (zb - z) * 0.02), z), cloth) for z in (zc0, zc1) for x in (x0, x1)]
    m.mat = "wool"
    m.face((vs[0], vs[1], vs[3], vs[2]))
    m.mat = "wood"
    _prism(m, F.p(x0 - 0.02, plane(zc1, 0.06), zc1), F.p(x1 + 0.02, plane(zc1, 0.06), zc1), 0.012, 6, wood, rng)
    # Heddle bar on pegs, in front; shed rod lower down in the plane.
    zh, zs = cfg["heddle_z"], cfg["shed_z"]
    for s in (s_c - W / 2, s_c + W / 2):
        _prism(m, F.p(s, plane(zh, -0.05), zh), F.p(s, plane(zh, cfg["heddle_out"] + 0.04), zh), 0.012, 6, wood, rng)
    _prism(m, F.p(x0 - 0.05, plane(zh, cfg["heddle_out"]), zh + 0.02),
           F.p(x1 + 0.05, plane(zh, cfg["heddle_out"]), zh + 0.02), 0.018, 8, wood, rng)
    _prism(m, F.p(x0 - 0.08, plane(zs, 0.05), zs), F.p(x1 + 0.08, plane(zs, 0.05), zs), 0.02, 8, wood, rng)
    # Warps and weights: back warps hang straight, front warps run out
    # over the heddle bar; each bundle ends at one weight.
    n = int((x1 - x0) / cfg["weight_spacing"])
    zw = cfg["weight_z"]
    for row, out in ((0, 0.04), (1, cfg["heddle_out"] + 0.03)):
        for i in range(n):
            s = x0 + (x1 - x0) * (i + 0.5 + 0.25 * row) / (n + 0.25)
            pw = F.p(s, plane(zw, out), zw)
            top_w = pw + np.array([0, 0, cfg["weight"]["radius"]])
            M = np.column_stack([F.U, F.V, [0, 0, 1.0]])
            # Each weight is an instance of the one loom-weight model.
            inst.append(("loom_weight", M @ _rotz(rng.uniform(-0.3, 0.3)), pw))
            _shade(clay, 0.12, rng)          # keeps the random stream as before
            m.mat = "wool"
            for k in range(cfg["threads"]):
                sx = s + (k - (cfg["threads"] - 1) / 2) * 0.012
                a = F.p(sx, plane(zc1, 0.06), zc1)
                path = [a, F.p(sx, plane(zh, cfg["heddle_out"] + 0.02), zh + 0.02), top_w] if row else [a, top_w]
                _add(m, props.tube(path, 0.0022, 3), np.eye(3), 0, yarn, smooth=False)


# ------------------------------------------------------------ tree

def _tree(m, cfg, rng):
    """A fig tree: a short trunk splitting low into a few spreading limbs,
    each branching twice more, with clusters of big leaves at the tips."""
    bark, leaf = cfg["bark"], cfg["leaf"]
    base = np.array([*cfg["at"], 0.0])

    def branch(p, d, L, r, depth):
        m.mat = "bark"
        d = d / np.linalg.norm(d)
        n = max(2, int(L / 0.35))
        q = p.copy()
        for i in range(n):
            q2 = q + d * L / n + np.array([rng.uniform(-1, 1) for _ in range(3)]) * 0.03
            _prism(m, q, q2, r * (1 - 0.3 * i / n), 8, _shade(bark, 0.08, rng), rng)
            q = q2
        if depth == 0:
            m.mat = "leaf"
            for _ in range(cfg["leaves_per_tip"]):
                c = q + np.array([rng.gauss(0, 1) for _ in range(3)]) * cfg["cluster"]
                c[2] = max(c[2], cfg["crown_bottom"])
                nrm = np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 1.0])
                nrm /= np.linalg.norm(nrm)
                a = np.cross(nrm, [1.0, 0, 0])
                a /= np.linalg.norm(a)
                a = _rot_axis(nrm, rng.uniform(0, 2 * math.pi)) @ a
                b = np.cross(nrm, a)
                s = rng.uniform(*cfg["leaf_size"])
                col = _shade(leaf, cfg["leaf_variation"], rng)
                # A rough lobed leaf: a fan of five points round the stem.
                pts = [c] + [c + (a * math.cos(t) + b * math.sin(t)) * s * (0.6 + 0.4 * (k % 2))
                             for k, t in enumerate(np.linspace(-0.2, math.pi + 0.2, 7))]
                ids = [m.vert(x, col) for x in pts]
                for k in range(1, len(ids) - 1):
                    m.face((ids[0], ids[k], ids[k + 1]))
            return
        for _ in range(rng.randint(*cfg["forks"])):
            ang = rng.uniform(0, 2 * math.pi)
            side = np.array([math.cos(ang), math.sin(ang), 0.0])
            nd = d * 0.55 + side * rng.uniform(0.45, 0.8) + np.array([0, 0, rng.uniform(0.15, 0.45)])
            branch(q, nd, L * rng.uniform(0.6, 0.78), r * 0.62, depth - 1)
    trunk_top = base + np.array([0, 0, cfg["fork_height"]])
    m.mat = "bark"
    _prism(m, base - np.array([0, 0, 0.1]), trunk_top, cfg["trunk_radius"], 10, bark, rng, wobble=0.02)
    for k in range(cfg["limbs"]):
        ang = 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / cfg["limbs"]
        d = np.array([math.cos(ang) * 0.75, math.sin(ang) * 0.75, 1.0])
        branch(trunk_top, d, cfg["limb_length"] * rng.uniform(0.85, 1.1), cfg["trunk_radius"] * 0.7,
               cfg["depth"])


# ------------------------------------------------------------ drying rack

def _rack(m, cfg, rng, inst, net_mesh=None):
    """A drying rack: crossed poles at each end carrying a ridge pole, a
    fishing net hung over one part to dry, split fish hung in pairs over
    the rest. net_mesh: a mesh of its own for the net."""
    frame, netm = m, net_mesh or m
    c = np.array([*cfg["at"], cfg.get("z", 0.0)])
    a = math.radians(cfg["dir_deg"])
    u, v, Z = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])
    L, h, sp = cfg["length"], cfg["height"], cfg["spread"]
    wood = cfg["wood"]
    for s in (-L / 2, L / 2):
        for side in (-1, 1):
            _prism(m, c + u * s + v * side * sp - Z * 0.05, c + u * s - v * side * sp * 0.15 + Z * (h + 0.18),
                   0.03, 7, _shade(wood, 0.1, rng), rng, wobble=0.01)
    pr = cfg["pole_radius"]
    _prism(m, c - u * (L / 2 + 0.25) + Z * (h + pr), c + u * (L / 2 + 0.25) + Z * (h + pr), pr, 8, wood, rng)
    top = h + 2 * pr
    # The net, over the pole from s0 to s1: hanging nearly straight down
    # each side, splaying a little toward the foot.
    nc = cfg["net"]
    s0, s1 = -L / 2 + 0.15, -L / 2 + 0.15 + nc["length"]
    drop = top - nc["bottom"]
    wv = _wave(rng, n=3, lo=0.4, hi=1.2)

    def P(s, t):                    # t in [-1, 1]: one foot, over the pole, the other foot
        q = abs(t)
        z = top - drop * q ** 1.15 + 0.04 * wv((s, t)) * q
        y = math.copysign(0.03 + nc["splay"] * q ** 1.6, t) + 0.03 * wv((t, s)) * q
        return c + u * s + v * y + Z * z
    ns = int(nc["length"] / nc["mesh"])
    nt = int(2 * drop / nc["mesh"])
    S = np.linspace(s0, s1, ns + 1)
    T = np.linspace(-1, 1, nt + 1)
    tw = nc["color"]
    m = netm
    m.mat = "twine"
    for t in T:
        _add(m, props.tube([P(s, t) for s in S], nc["twine"], 3), np.eye(3), 0, tw, smooth=False)
    for s in S:
        _add(m, props.tube([P(s, t) for t in T], nc["twine"], 3), np.eye(3), 0, tw, smooth=False)
    # Floats on one foot rope, sinkers on the other.
    m.mat = "wood"
    for s in np.arange(s0 + 0.1, s1, nc["float_step"]):
        _prism(m, P(s, -1) - u * 0.03, P(s, -1) + u * 0.03, 0.022, 8, nc["float_color"], rng)
    m.mat = "basalt"
    for s in np.arange(s0 + 0.08, s1, nc["sinker_step"]):
        _prism(m, P(s, 1) - Z * 0.01, P(s, 1) - Z * 0.045, 0.016, 7, nc["sinker_color"], rng)
    # Fish in pairs, tied tail to tail over the pole.
    m = frame
    fc = cfg["fish"]
    for s in np.arange(s1 + 0.15, L / 2 - 0.1, fc["step"]):
        for side in (-1, 1):
            # One fish model, instanced; each a little longer or shorter.
            k = rng.uniform(0.85, 1.15)
            Lf = fc["length"] * k * 1.02
            M = np.column_stack([u, v, Z]) @ _rotz(rng.uniform(-0.3, 0.3)) * k
            base = c + u * s + v * side * 0.035 + Z * (top - 0.04 - Lf)
            inst.append(("fish", M, base))
            _shade(fc["color"], 0.12, rng)
        path = [c + u * s - v * 0.035 + Z * (top - 0.04), c + u * s + Z * (top + 0.003),
                c + u * s + v * 0.035 + Z * (top - 0.04)]
        m.mat = "twine"
        _add(m, props.tube(path, 0.003, 4), np.eye(3), 0, nc["color"], smooth=False)


# ------------------------------------------------------------ pen gate

def _gate(m, cfg, rng):
    """A wattle hurdle closing the pen's gap: upright stakes with withies
    woven in and out between them. cfg z: what it stands on; foot: how far
    the stakes go in."""
    z0, foot = cfg.get("z", 0.0), cfg.get("foot", 0.05)
    a, b = np.array([*cfg["a"], 0.0]), np.array([*cfg["b"], 0.0])
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0], 0])
    L = np.linalg.norm(b - a)
    Z = np.array([0, 0, 1.0])
    k = cfg["stakes"]
    xs = np.linspace(0.04, L - 0.04, k)
    for x in xs:
        _prism(m, a + u * x + Z * (z0 - foot), a + u * x + Z * (z0 + cfg["height"]), 0.02, 6, cfg["wood"], rng)
    for j, z in enumerate(np.arange(0.12, cfg["height"] - 0.04, cfg["withy_step"])):
        path = [a + u * x + n * 0.025 * (1 if (i + j) % 2 else -1) + Z * (z0 + z)
                for i, x in enumerate(np.linspace(0.0, L, 2 * k - 1))]
        if "bend" in cfg:                       # rods that bend smoothly round the stakes
            sg, (w0, w1) = 1 if j % 2 else -1, (rng.uniform(0, 6), rng.uniform(3, 7))
            path = [a + u * (0.04 + (L - 0.08) * q / (k - 1)) + n * 0.031 * sg * math.cos(math.pi * q) +
                    Z * (z0 + z + 0.007 * math.sin(w1 * q + w0)) for q in np.linspace(-cfg["tail"], k - 1 + cfg["tail"], cfg["bend"] * (k - 1) + 1)]
        _add(m, props.tube(path, 0.011, 5), np.eye(3), 0, _shade(cfg["withy"], 0.1, rng))


def _straw(m, pen, court, walls, z, rng):
    """A little loose straw: single flat stalks lying in the pen and strewn
    thinly outside its gate."""
    c = pen["straw"]
    inner = _ccw(pen["interior"])
    lo, hi = inner.min(axis=0), inner.max(axis=0)
    spots = []
    while len(spots) < c["in_pen"] + c["strewn"]:
        inside = len(spots) < c["in_pen"]
        p = np.array([rng.uniform(lo[0], hi[0]), rng.uniform(lo[1], hi[1])] if inside else
                     [rng.gauss(c["at"][k], c["spread"] / 2) for k in (0, 1)])
        if _inside(inner if inside else court, p[None])[0] and \
                _wall_clear(walls, p[None])[0] > c["wall_clear"] + c["length"][1] / 2:
            spots.append((p, inside))
    for p, inside in spots:
        a = rng.uniform(0, 2 * math.pi)
        u = np.array([math.cos(a), math.sin(a), 0.0])
        n = np.array([-u[1], u[0], 0.0]) * rng.uniform(*c["width"]) / 2
        h = rng.uniform(*c["length"]) / 2
        # On the earth in the pen; outside, over the tops of the cobbles.
        o = np.array([*p, (z if inside else pen["_cobble_top"]) + rng.uniform(0.3, 1.0) * c["lift"]])
        tilt = np.array([0, 0, rng.uniform(-0.25, 0.25) * c["lift"]])
        rgb = _shade(c["color"], c["variation"], rng)
        m.face([m.vert(q, rgb) for q in (o - u * h - n - tilt, o + u * h - n + tilt, o + u * h + n + tilt, o - u * h + n - tilt)])


# ------------------------------------------------------------ assembly

def pen_walls(params):
    """The animal pen's low stone walls, as Wall segments."""
    return [_make_wall(params, w) for w in params["court"]["pen"]["walls"]]


def build_courtyards(params, walls, collection, seed):
    from .objects import library
    lib = library(params, seed, bpy.context.scene)
    inst = []
    """Stage 5: cobbles and packed earth in the courtyards, the oven,
    querns, jars and pots, loom, animal pen, fig tree and drying rack.
    The stone steps to a roof were built with the roofs (D45)."""
    import random
    cc = params["court"]
    rng = random.Random(f"{seed}:court")
    courts = {c["id"]: _ccw(c["outline"]) for c in params["courtyards"]}
    counts = {}

    # The pen's walls are laid stone by stone like the house walls.
    pen = pen_walls(params)
    build_stone_walls(pen, params, collection, random.Random(f"{seed}:pen"))
    all_walls = walls + pen

    # Areas kept clear of cobbles: earth there, or something stands there.
    ov = cc["oven"]
    exclude = [("circle", ov["at"], ov["radius"] + 0.05),
               ("circle", list(np.array(ov["at"]) + np.array(ov["opening_dir"]) * ov["ash_offset"]),
                ov["ash_radius"] * 1.1),
               ("circle", cc["tree"]["at"], cc["tree"]["earth"])]
    exclude += [("poly", p) for p in _stair_box(params)]
    pw = np.array([w for w in cc["pen"]["interior"]])
    exclude.append(("poly", pw))
    for j in cc["jars"]:
        exclude.append(("circle", j["at"], cc["pottery"][j["kind"]]["radius"] + 0.04))
    for q in cc["querns"]:
        exclude.append(("circle", q["at"], 0.3))

    # Ground: earth surface, then cobbles.
    em = _Mesh()
    em.mat = "earth"
    ec = dict(cc["earth"], _rng=rng)
    ew = _wave(rng, n=4, lo=0.8, hi=3.0)
    for poly in courts.values():
        _earth(em, poly, ec, ew)
    em.to_object("court_earth", collection)
    cb = cc["cobbles"]
    protos = _make_prototypes(cb["prototypes"], cb["shape"], rng)
    sm = _StoneMesh()
    counts["cobbles"] = sum(_cobbles(sm, poly, cid, dict(cb, **cb["per_court"].get(cid, {})), all_walls, exclude, rng, protos)
                            for cid, poly in courts.items())

    # Basalt things go with the cobbles (stone material).
    for q in cc["querns"]:
        qc = cc["quern"][q["type"]]
        M = _rotz(math.radians(q.get("rot", 0)))
        t = np.array([*q["at"], cc["earth"]["z"]])
        # Quern parts are instances (D62): the stones that move can be
        # picked up on their own.
        if q["type"] == "rotary":
            Mp = M @ _rotz(rng.uniform(0, 2 * math.pi))     # where the peg stands
            for part in ("quern_lower", "quern_upper", "quern_peg"):
                inst.append((part, M if part == "quern_lower" else Mp, t))
        else:
            slab = _make_prototypes(1, cb["shape"], rng)[0]
            V = slab[0].copy()
            # Hollowed along its length by grinding.
            V[:, 1] -= qc["dish"] * (1 - (2 * V[:, 0]) ** 2) * (V[:, 1] > 0)
            R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])
            rub = _make_prototypes(1, cb["shape"], rng)[0]
            if "saddle_quern" not in lib.meshes:
                lib.define("saddle_quern", [((V @ (np.diag(qc["size"]) @ R0).T, slab[1]), "basalt")])
                lib.define("rubbing_stone", [((rub[0] @ (np.diag(qc["rubber"]) @ R0).T, rub[1]), "basalt")])
            inst.append(("saddle_quern", M, t + [0, 0, qc["size"][2] / 2 - 0.02]))
            inst.append(("rubbing_stone", M @ _rotz(0.3),
                         t + M @ np.array([0.05, 0, qc["size"][2] - qc["dish"] * qc["size"][2] + qc["rubber"][2] / 2])))
    counts["querns"] = len(cc["querns"])
    sm.to_object("wall_stones_court", cc["basalt"], collection)

    # Oven and ash.
    m = _Mesh()
    m.mat = "clay_oven"
    _oven(m, ov, rng)
    m.to_object("oven", collection)
    m = _Mesh()
    m.mat = "ash"
    _ash(m, dict(ov, _earth_z=cc["earth"]["z"]), rng)
    m.to_object("oven_ash", collection)

    # Pottery: instances of the one storage-jar and cooking-pot models,
    # each a little taller or wider than the model.
    for j in cc["jars"]:
        pc = cc["pottery"][j["kind"]]
        kh, kr = rng.uniform(0.94, 1.06), rng.uniform(0.94, 1.06)    # height, width
        tilt = j.get("lean", [0.0, 0.0])
        M = _rotz(rng.uniform(0, 2 * math.pi))
        if tilt[0]:
            M = _rot_axis([-tilt[1], tilt[0], 0.0], math.radians(np.hypot(*tilt))) @ M
        _shade(pc["color"], 0.1, rng)
        inst.append(("storage_jar" if j["kind"] == "storage" else "cooking_pot", M @ np.diag([kr, kr, kh]),
                     np.array([*j["at"], cc["earth"]["z"] - pc["sink"]])))
    counts["pots"] = len(cc["jars"])

    m = _Mesh()
    m.mat = "twine"
    _straw(m, dict(cc["pen"], _cobble_top=cb["top"][1]), courts[cc["pen"]["straw"]["court"]], all_walls, cc["earth"]["z"],
           random.Random(f"{seed}:straw"))
    m.to_object("yard_straw", collection)

    # Loom, tree, rack, pen gate.
    for name, fn in (("loom", lambda m: _loom(m, cc["loom"], walls, courts, rng, inst)),
                     ("fig_tree", lambda m: _tree(m, cc["tree"], rng)),
                     ("drying_rack", lambda m: _rack(m, cc["rack"], rng, inst)),
                     ("pen_gate", lambda m: _gate(m, cc["pen"]["gate"], rng))):
        m = _Mesh()
        m.mat = "wood"
        fn(m)
        m.to_object(name, collection)
    for name, M, t in inst:
        lib.place(name, M, t, collection, f"court_{name}")
    counts["instances"] = len(inst)
    return counts
