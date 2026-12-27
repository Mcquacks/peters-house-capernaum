"""Stage 4: what fills the door and window openings.

The stone jambs and the lintels (timber over doors, basalt slabs over
windows) are part of the walls (Stage 2, D30, D35). This module adds:

- a basalt threshold slab in every doorway;
- plank doors on the doorways that lead outdoors, hung on wooden pivots
  (a pin at the top in the lintel and one at the foot in the threshold:
  no iron hinges), with a sliding wooden bar on the inside, and mud and
  small stones packed round the doorway for the leaf to close against;
- a curtain or a reed mat on a wooden rod inside the other doors that
  lead from a courtyard into a room;
- wooden shutters on some windows (the windows' splayed sides are cut
  into the stonework by walls._splay_windows).

Doorways between two rooms are left open. Which fitting an opening gets
is set per opening in params.json ('closure', 'shutter'); sizes are in
params.json -> fittings. Distances along a wall are 's', across it 'd'
(positive toward the inside of the opening, see layout.opening_sides).
"""

import math
import random
from dataclasses import replace

import bmesh
import bpy
import numpy as np

from . import props
from .layout import opening_sides
from .roofs import _Mesh, _prism, _shade
from .walls import _splay_box, set_point_colors


class _Frame:
    """An opening's frame: along the wall (u), across toward the inside (v), up."""

    def __init__(self, wall, sign):
        self.a = np.array(wall.a, float)
        self.u = np.array(wall.u, float)
        self.v = np.array(wall.n, float) * sign

    def p(self, s, d, z):
        q = self.a + self.u * s + self.v * d
        return np.array([q[0], q[1], z])

    @property
    def U(self):
        return np.array([*self.u, 0.0])

    @property
    def V(self):
        return np.array([*self.v, 0.0])


def _box(m, o, X, Y, Z, x0, x1, y0, y1, z0, z1, rgb):
    """A box spanning [x0,x1]x[y0,y1]x[z0,z1] in the frame at o with axes X, Y, Z."""
    vs = [m.vert(o + X * x + Y * y + Z * z, rgb)
          for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([vs[i] for i in q])


def _leaf(m, o, X, Y, Z, width, height, cfg, rng, rgb, x_start=0.0):
    """A board leaf in its own frame: vertical planks side by side along X
    from x_start, their faces in Y = ±thickness/2, from Z 0 to height, with
    battens and a diagonal brace on the +Y side. Returns the batten depth."""
    th, gap = cfg["thickness"], cfg["plank_gap"]
    x, x_end = x_start, x_start + width
    pale, k = cfg.get("replaced_plank"), 0          # one newer, paler board
    while x < x_end - 1e-3:
        pw = rng.uniform(*cfg["plank_width"])
        if x_end - (x + pw) < cfg["plank_width"][0] * 0.6:
            pw = x_end - x
        col = _shade(rgb, cfg["variation"], rng)
        if pale and k == pale["plank"]:
            col = tuple(pale["color"])
        k += 1
        dz = rng.uniform(-1, 1) * cfg["plank_jitter"]
        _box(m, o, X, Y, Z, x + gap / 2, x + pw - gap / 2, -th / 2, th / 2,
             max(0.0, dz), height + min(0.0, dz), col)
        x += pw
    bw, bt = cfg["batten"]
    inset = cfg["batten_inset"]
    zs = [height * f for f in cfg["batten_at"]]
    for zc in zs:
        _box(m, o, X, Y, Z, x_start + inset, x_end - inset, th / 2, th / 2 + bt,
             zc - bw / 2, zc + bw / 2, _shade(rgb, cfg["variation"], rng))
    # The brace runs from the lower batten at the free edge up to the
    # upper batten at the hung edge, so the leaf cannot sag.
    if cfg["brace"] and len(zs) >= 2:
        p0 = np.array([x_end - inset - bw, zs[0] + bw / 2])
        p1 = np.array([x_start + inset + bw, zs[-1] - bw / 2])
        L = float(np.linalg.norm(p1 - p0))
        dx, dz = (p1 - p0) / L
        A = X * dx + Z * dz                   # along the brace
        B = Z * dx - X * dz                   # across it, in the leaf plane
        c = o + X * p0[0] + Z * p0[1]
        _box(m, c, A, Y, B, 0.0, L, th / 2, th / 2 + bt * 0.85, -bw * 0.4, bw * 0.4,
             _shade(rgb, cfg["variation"], rng))
    return th / 2 + bt


def _threshold(bm, F, op, wall, cfg, rng):
    """One or two rough basalt slabs across the doorway, sunk into the
    ground, top a little above it, standing slightly proud of both faces."""
    n = 2 if op.width > cfg["split_over"] else 1
    edges = np.linspace(op.lo + cfg["side_gap"], op.hi - cfg["side_gap"], n + 1)
    if n == 2:
        edges[1] += rng.uniform(-0.1, 0.1) * op.width
    t = wall.thickness / 2 + cfg["proud"]
    for s0, s1 in zip(edges, edges[1:]):
        whole, bm = bm, bmesh.new() if "worn" in cfg else bm
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r["verts"]
        h = cfg["height"] + rng.uniform(-1, 1) * cfg["height_jitter"]
        cs, cz = (s0 + s1) / 2, (h - cfg["sink"]) / 2
        for v in vs:
            x, y, z = v.co
            c = F.p(cs + x * (s1 - s0 - 0.006), y * 2 * t, cz + z * (h + cfg["sink"]))
            v.co = c
        geom = list({e for v in vs for e in v.link_edges})
        if cfg.get("true_size"):                 # in a mirrored frame the block is inside out and the bevel would swell it
            bmesh.ops.recalc_face_normals(bm, faces=list({f for v in vs for f in v.link_faces}))
        round_ = {"profile": 0.5} if cfg.get("true_size") else {}           # (left out, the edge is cut as a step)
        bmesh.ops.bevel(bm, geom=geom, offset=cfg["bevel"], segments=2, affect="EDGES",
                        clamp_overlap=True, **round_)
        if "worn" in cfg:
            _wear_slab(bm, F, cfg["worn"], random.Random(f"{op.id}:{s0:.3f}:worn"))
            tmp = bpy.data.meshes.new("slab")
            bm.to_mesh(tmp)
            bm.free()
            whole.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
            bm = whole
    return n


def _wear_slab(bm, F, q, rng):
    """A slab as feet and weather leave it: edges wandering, a shallow
    dip where people step. Never higher than it was cut."""
    for _ in range(3):
        edges = [e for e in bm.edges if e.calc_length() > q["step"]]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    vs = list(bm.verts)
    W = [(rng.uniform(4, 16), rng.uniform(4, 16), rng.uniform(0, 6)) for _ in range(5)]
    top = max(v.co.z for v in vs)
    P = np.array([v.co for v in vs])
    s, d = (P[:, :2] - F.a) @ F.u, (P[:, :2] - F.a) @ F.v
    mid, hw, hd = (s.max() + s.min()) / 2, np.ptp(s) / 2, np.ptp(d) / 2
    wave = sum(np.sin(a * s + b * d + c) for a, b, c in W) / 5
    dip = q["dip"] * np.clip(1 - ((s - mid) / hw) ** 2, 0, 1) * np.exp(-np.maximum(top - P[:, 2], 0) / 0.02)
    for v, dz, w, a, b in zip(vs, dip, wave, (s - mid) / hw, d / hd):
        v.co.z -= dz + q["rough"] * (0.5 + 0.5 * w) * (v.co.z > 0)
        inn = -q["edge"] * (0.5 + 0.5 * w)                 # sides only ever drawn in
        v.co.x += F.v[0] * inn * b ** 5
        v.co.y += F.v[1] * inn * b ** 5


def _ring_strip(m, pts_fn, ts, rgb):
    """A lumpy four-sided strip: pts_fn(t) gives a ring of 4 points; rings
    are joined and both ends capped."""
    rings = [[m.vert(p, rgb) for p in pts_fn(t)] for t in ts]
    for r0, r1 in zip(rings, rings[1:]):
        for q in range(4):
            q2 = (q + 1) % 4
            m.face((r0[q], r1[q], r1[q2], r0[q2]), smooth=True)
    m.face(rings[0][::-1])
    m.face(rings[-1])


def _door_chinking(m, bm, F, op, wall, dcfg, cfg, rng):
    """Mud packed with small stones round the inside of a plank doorway,
    on the outer side of the leaf: it fills the gaps between the rough
    jamb stones and the leaf's edges and top and gives the leaf something
    to close against, so a shut door seals."""
    th = dcfg["thickness"]
    d_b = wall.thickness / 2 - dcfg["inset"] - th / 2 - cfg["leaf_gap"]   # just off the leaf
    d_a = d_b - cfg["depth"]
    lap, sink, j = cfg["lap"], cfg["sink"], cfg["jitter"]
    head = op.sill + op.height
    thr = dcfg["_thr_top"]
    rgb = cfg["color"]
    jit = lambda: rng.uniform(-1, 1) * j
    # Sides: from the threshold up into the lintel.
    for side in (-1, 1):
        edge = op.lo if side < 0 else op.hi
        s_in = edge + side * sink                          # buried in the jamb
        s_out = edge - side * (dcfg["edge_gap"] + lap)     # behind the leaf's edge
        ts = list(np.arange(thr - 0.01, head + 0.01, cfg["step"])) + [head + 0.01]

        def ring(z, s_in=s_in, s_out=s_out):
            so, da = s_out - side * abs(jit()), d_a + jit()
            return [F.p(s_in, da, z), F.p(so, da, z), F.p(so, d_b, z), F.p(s_in, d_b, z)]
        _ring_strip(m, ring, ts, _shade(rgb, 0.08, rng))
    # Top, under the lintel, and a low stop on the threshold.
    for z_lo, z_hi in ((head - dcfg["top_gap"] - lap, head + 0.02),
                       (thr - 0.01, thr + dcfg["bottom_gap"] + lap)):
        ts = list(np.arange(op.lo - sink, op.hi + sink, cfg["step"])) + [op.hi + sink]
        top = z_lo > thr + 0.5

        def ring(s, z_lo=z_lo, z_hi=z_hi, top=top):
            da = d_a + jit()
            zl, zh = (z_lo - abs(jit()), z_hi) if top else (z_lo, z_hi + abs(jit()))
            return [F.p(s, da, zl), F.p(s, d_b, zl), F.p(s, d_b, zh), F.p(s, da, zh)]
        _ring_strip(m, ring, ts, _shade(rgb, 0.08, rng))
    # Small stones pressed into the mud on its outer face.
    for side in (-1, 1):
        edge = op.lo if side < 0 else op.hi
        z = thr + rng.uniform(0.02, cfg["pebble_step"])
        while z < head - 0.03:
            r = rng.uniform(*cfg["pebble_radius"])
            s_c = edge - side * rng.uniform(0.0, dcfg["edge_gap"] + lap * 0.5)
            res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
            sc = (r * rng.uniform(0.8, 1.3), r * rng.uniform(0.6, 0.9), r * rng.uniform(0.8, 1.2))
            c = F.p(s_c, d_a + r * 0.25, z)
            for v in res["verts"]:
                x, y, zz = v.co
                v.co = c + F.U * x * sc[0] + F.V * y * sc[1] + np.array([0, 0, zz * sc[2]])
            z += rng.uniform(0.6, 1.4) * cfg["pebble_step"]


def _plank_door(m, F, op, wall, cfg, wood, rng, bar=None):
    """Plank door on wooden pivots, inside the opening near its inside face,
    and a sliding wooden bar. Open doors swing into the inside. bar: a mesh
    of its own for the bar. Returns the foot of the leaf's turning axis and
    how far it turns to stand square to the wall (degrees about z)."""
    eg, r = cfg["edge_gap"] + op.closure.get("ease", 0.0), cfg["pivot_radius"]      # ease: a leaf cut narrower for a rough jamb
    thr = cfg["_thr_top"]
    hinge = op.closure.get("hinge", "lo")
    hs = 1.0 if hinge == "lo" else -1.0
    s_piv = (op.lo + eg + r) if hinge == "lo" else (op.hi - eg - r)
    d_piv = wall.thickness / 2 - cfg["inset"]
    z0, z1 = thr + cfg["bottom_gap"], op.sill + op.height - cfg["top_gap"]
    th = math.radians(op.closure.get("open_deg", 0.0))
    X0 = F.U * hs
    X = X0 * math.cos(th) + F.V * math.sin(th)
    Y = -X0 * math.sin(th) + F.V * math.cos(th)
    Z = np.array([0, 0, 1.0])
    o = F.p(s_piv, d_piv, z0)
    wl = op.width - 2 * eg                    # leaf width
    heel = cfg.get("heel", r)                 # how far the leaf reaches behind its axis
    front = _leaf(m, o, X, Y, Z, wl - r + heel, z1 - z0, cfg, rng, wood, x_start=-heel)
    # Pivot pins into the lintel and the threshold.
    pin = cfg["pin"]
    axis = F.p(s_piv, d_piv, 0)
    _prism(m, axis + Z * (thr - pin), axis + Z * (z0 + 0.02), r * 0.8, 8, wood, rng)
    _prism(m, axis + Z * (z1 - 0.02), axis + Z * (op.sill + op.height + pin), r * 0.8, 8, wood, rng)
    # The bar: through two keepers on the leaf; shut, it slides out past
    # the free edge into a socket in the jamb stone.
    b = cfg["bar"]
    x_free = wl - r
    L = b["length"] * wl
    end = x_free + (b["socket"] if th == 0 else -b["retract"])
    catch = cfg.get("catch")                  # the second of two leaves: only a keeper, for the first one's bar
    if "strip" in cfg:                        # and a lath down its outside, closing the gap between the two
        w, t = cfg["strip"]
        _box(m, o, X, Y, Z, x_free - w * 0.45, x_free + w * 0.55, -cfg["thickness"] / 2 - t, -cfg["thickness"] / 2 + 0.002, 0.02, z1 - z0 - 0.02, _shade(wood, 0.2, rng))
    zb = b["z"] - z0
    yb0 = front + b["clear"]
    bar_rgb = _shade(wood, 0.25, rng)
    if catch is None:
        _box(bar or m, o, X, Y, Z, end - L, end, yb0, yb0 + b["size"], zb - b["size"] / 2, zb + b["size"] / 2, bar_rgb)
    kw, kd, kh = b["keeper"]
    for xk in (x_free - b["retract"] - kw, x_free + b["socket"] - L + kw * 0.5) if catch is None else (x_free - catch,):
        _box(m, o, X, Y, Z, xk - kw / 2, xk + kw / 2, cfg["thickness"] / 2, yb0 + b["size"] + kd,
             zb - kh / 2, zb - b["size"] / 2 - 0.002, bar_rgb)
        _box(m, o, X, Y, Z, xk - kw / 2, xk + kw / 2, yb0 + b["size"] + 0.002, yb0 + b["size"] + kd,
             zb - b["size"] / 2 - 0.002, zb + b["size"] / 2 + 0.002, bar_rgb)
        _box(m, o, X, Y, Z, xk - kw / 2, xk + kw / 2, cfg["thickness"] / 2, yb0 + b["size"] + kd,
             zb + b["size"] / 2 + 0.002, zb + kh / 2, bar_rgb)
    return o, math.copysign(90 - math.degrees(th), X0[0] * F.V[1] - X0[1] * F.V[0])


def _rod(m, F, op, cfg, d, rgb, rng):
    """Wooden rod across the opening, its ends set into the jamb stones."""
    z = op.sill + op.height - cfg["rod_drop"]
    m.mat = "wood"
    _prism(m, F.p(op.lo - cfg["rod_sink"], d, z), F.p(op.hi + cfg["rod_sink"], d, z),
           cfg["rod_radius"], 8, rgb, rng)
    return z


def _wave_1d(rng, n=3, lo=0.15, hi=0.5):
    """A smooth random curve in [-1, 1] (sum of sines), for a soft hem."""
    ph = [(rng.uniform(0, 2 * math.pi), 2 * math.pi / rng.uniform(lo, hi)) for _ in range(n)]
    return lambda x: sum(math.sin(k * x + q) for q, k in ph) / n


def _curtain(m, F, op, wall, cfg, rng):
    """A cloth curtain hanging from the rod in soft vertical folds. 'drawn'
    (0..1) gathers it toward one side, tied back at tie_z (the fit may
    set its own tie_z, to tie the cloth up higher)."""
    c = op.closure
    d = wall.thickness / 2 - cfg["inset"]
    zr = _rod(m, F, op, cfg, d, cfg["rod_color"], rng)
    rgb = cfg["colors"][c.get("color", 0)]
    m.mat = "linen" if c.get("color", 0) == 0 else "wool"
    drawn = c.get("drawn", 0.0)
    side = op.lo if c.get("side", "lo") == "lo" else op.hi
    off = cfg.get("tie_gap", 0.0) * (1 if side == op.lo else -1)   # keeps the gathered cloth off a squared jamb
    x0, x1 = op.lo + cfg["side_gap"], op.hi - cfg["side_gap"]
    z_top, z_bot = zr - cfg["rod_radius"], cfg["_thr_top"] + cfg["hem_clear"]
    nx = max(8, int((x1 - x0) / cfg["col_step"]))
    nz = max(6, int((z_top - z_bot) / cfg["row_step"]))
    lam = rng.uniform(*cfg["fold_wave"])
    ph = rng.uniform(0, 2 * math.pi)
    hw = _wave_1d(rng)
    hem = [cfg["hem_jitter"] * hw(x0 + (x1 - x0) * i / nx) for i in range(nx + 1)]
    grid = []
    for iz in range(nz + 1):
        f = iz / nz                                       # 0 top .. 1 bottom
        z = z_top + (z_bot - z_top) * f
        zt = c.get("tie_z", cfg["tie_z"])
        # How much this row is gathered toward the side: most at the tie,
        # none at the rod, easing off a little below the tie.
        g = (z_top - z) / max(z_top - zt, 1e-6) if z > zt else 1 - 0.35 * (zt - z) / max(zt - z_bot, 1e-6)
        k = 1 - drawn * min(max(g, 0.0), 1.0) * cfg["gather"]
        row = []
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * ix / nx
            xs = side + off * (1 - k) / max(cfg["gather"] * drawn, 1e-6) + (x - side) * k if drawn else x
            amp = cfg["fold_depth"] * (1 + 2.5 * (1 - k))
            dd = d + amp * math.sin(2 * math.pi * x / lam + ph)
            zz = z + (hem[ix] if iz == nz else 0.0)
            shade = 1 - cfg["dirt"] * f ** 3
            row.append(m.vert(F.p(xs, dd, zz), tuple(ch * shade for ch in rgb)))
        grid.append(row)
    for iz in range(nz):
        for ix in range(nx):
            m.face((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]), smooth=True)
    if drawn > 0:
        # A cord tying the gathered cloth back at tie_z.
        zt = c.get("tie_z", cfg["tie_z"])
        k = 1 - drawn * cfg["gather"]
        w_ = abs((x1 - side) * k) if side == op.lo else abs((side - x0) * k)
        s0, s1 = sorted((side + off, side + off + (w_ if side == op.lo else -w_)))
        _box(m, F.p(0, 0, 0), F.U, F.V, np.array([0, 0, 1.0]), s0, s1 + 0.01,
             d - cfg["fold_depth"] * 4.5, d + cfg["fold_depth"] * 4.5, zt - 0.015, zt + 0.015,
             cfg["rod_color"])


def _mat(m, F, op, wall, cfg, ccfg, rng):
    """A reed mat hanging from the rod, rolled up from the foot to 'rolled'
    of its height and held by two cords."""
    c = op.closure
    d = wall.thickness / 2 - ccfg["inset"]
    zr = _rod(m, F, op, ccfg, d, ccfg["rod_color"], rng)
    rgb = cfg["color"]
    m.mat = "rush_mat"
    tile = cfg["_tile"]
    x0, x1 = op.lo + ccfg["side_gap"], op.hi - ccfg["side_gap"]
    z_top = zr - ccfg["rod_radius"]
    full = z_top - (ccfg["_thr_top"] + ccfg["hem_clear"])
    rolled = c.get("rolled", 0.0) * full
    R = math.sqrt(rolled * cfg["thickness"] / math.pi + cfg["core_radius"] ** 2)
    z_roll = z_top - (full - rolled)
    # The sheet hangs straight down from the rod to the back of the roll.
    zc = z_roll - R                               # roll axis height
    nz = max(4, int((z_top - zc) / cfg["row_step"]))
    rows = []
    for iz in range(nz + 1):
        z = z_top + (zc - z_top) * iz / nz
        rows.append((z, [m.vert(F.p(x, d, z), rgb) for x in (x0, x1)]))
    # The wefts run across the doorway: u down the mat, v along x.
    for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
        m.face((r0[0], r0[1], r1[1], r1[0]), uv=np.array([(-z0, x0), (-z0, x1), (-z1, x1), (-z1, x0)]) / tile)
    V, Fc, UV = props.mat_roll(x1 - x0, R, cfg["thickness"], cfg["core_radius"])
    base = len(m.v)
    for x, y, z in V:
        m.vert(F.p((x0 + x1) / 2 + x, d + R + y, zc + z), rgb)
    for f, uv in zip(Fc, UV):
        m.face([base + i for i in f], smooth=True, uv=uv / tile)
    # Two cords looped over the rod, down the front and under the roll.
    m.mat = "twine"
    cr = cfg["cord_width"] / 2
    for x in (x0 + (x1 - x0) * 0.18, x1 - (x1 - x0) * 0.18):
        pts = [F.p(x, d + ccfg["rod_radius"] + cr, zr), F.p(x, d + 2 * R + cr, zc),
               F.p(x, d + R, zc - R - cr), F.p(x, d - cr, zc)]
        for p0, p1 in zip(pts, pts[1:]):
            _prism(m, p0, p1, cr, 5, cfg["cord_color"], rng)


def _worn_mat(m, F, op, wall, cfg, ccfg, rng):
    """An old rush mat on the rod: its sides wavy, its hem worn ragged with
    loose rush ends hanging, and, rolled up, the roll hanging a little askew
    on its two cords."""
    c, q = op.closure, cfg["wear"]
    d = wall.thickness / 2 - ccfg["inset"]
    zr = _rod(m, F, op, ccfg, d, ccfg["rod_color"], rng)
    tile, m.mat = cfg["_tile"], "rush_mat"
    x0, x1 = op.lo + ccfg["side_gap"], op.hi - ccfg["side_gap"]
    z_top = zr - ccfg["rod_radius"] * 0.5
    full = z_top - (ccfg["_thr_top"] + ccfg["hem_clear"])
    rolled = c.get("rolled", 0.0) * full
    R = math.sqrt(rolled * cfg["thickness"] / math.pi + cfg["core_radius"] ** 2) if rolled else 0.0
    zc = z_top - (full - rolled) - R                       # the roll's axis, or the hem
    askew = q["askew"] * rng.choice((-1, 1)) if rolled else 0.0
    nx, nz = max(4, round((x1 - x0) / q["step"])), max(4, round((z_top - zc) / q["step"]))
    side = [_wave_1d(rng), _wave_1d(rng)]
    hem, belly = _wave_1d(rng, n=4, lo=0.05, hi=0.35), _wave_1d(rng, lo=0.5, hi=1.4)
    grid, uvs = [], []
    for iz in range(nz + 1):
        f, row, uvr = iz / nz, [], []
        for ix in range(nx + 1):
            g = ix / nx
            z = z_top + (zc - z_top) * f + askew * (g - 0.5) * f
            if iz == nz and not rolled:
                z += abs(hem(x0 + (x1 - x0) * g)) * q["ragged"]
            x = x0 + (x1 - x0) * g
            if ix in (0, nx):
                x += (1 if ix == 0 else -1) * abs(side[ix > 0](z)) * q["side"]
            dd = d + q["belly"] * belly(z + g * 0.4) * math.sin(math.pi * f) * (0.4 + 0.6 * math.sin(math.pi * g))
            k = 1 - q["dirt"] * (f if not rolled else 0.3 * f) ** 3
            row.append(m.vert(F.p(x, dd, z), tuple(ch * k for ch in _shade(cfg["color"], 0.05, rng))))
            uvr.append((-z / tile, x / tile))
        grid.append(row)
        uvs.append(uvr)
    for iz in range(nz):
        for ix in range(nx):
            at = [(iz, ix), (iz, ix + 1), (iz + 1, ix + 1), (iz + 1, ix)]
            m.face([grid[a][b] for a, b in at], smooth=True, uv=np.array([uvs[a][b] for a, b in at]))
    if not rolled:                                         # loose rush ends along the hem
        for _ in range(q["fringe"]):
            g = rng.uniform(0.01, 0.99)
            top = np.array(m.v[grid[nz][round(g * nx)]]) + [0, 0, 0.012]
            a = top + F.U * (g * nx - round(g * nx)) * (x1 - x0) / nx
            b = a + F.U * rng.uniform(-0.01, 0.01) + F.V * rng.uniform(-0.008, 0.008) - np.array([0, 0, rng.uniform(*q["fringe_length"])])
            b[2] = max(b[2], ccfg["_thr_top"] + 0.004)
            _prism(m, a, b, 0.0016, 4, _shade(cfg["color"], 0.2, rng), rng)
        return
    V, Fc, UV = props.mat_roll(x1 - x0, R, cfg["thickness"], cfg["core_radius"])
    base = len(m.v)
    for x, y, z in V:
        m.vert(F.p((x0 + x1) / 2 + x, d + R + y, zc + z + askew * x / (x1 - x0)), cfg["color"])
    for f, uv in zip(Fc, UV):
        m.face([base + i for i in f], smooth=True, uv=uv / tile)
    m.mat = "twine"
    cr = cfg["cord_width"] / 2
    for g in (0.18, 0.82):
        x, z = x0 + (x1 - x0) * g, zc + askew * (g - 0.5)
        pts = [F.p(x, d + ccfg["rod_radius"] + cr, zr), F.p(x, d + 2 * R + cr, z),
               F.p(x, d + R, z - R - cr), F.p(x, d - cr, z)]
        for p0, p1 in zip(pts, pts[1:]):
            _prism(m, p0, p1, cr, 5, cfg["cord_color"], rng)


def _hung_object(m, name, foot, collection, **facts):
    """A mesh as its own object with its origin at foot, so it turns about it."""
    m.v = [tuple(np.array(v) - foot) for v in m.v]
    obj = m.to_object(name, collection)
    obj.location = foot
    for k, v in facts.items():
        obj[k] = v
    return obj


def _shutter(m, F, op, wall, cfg, scfg, wood, rng):
    """A small board shutter on the inside of the window's throat. Shut,
    it closes the throat on pivots into the sill and lintel; open, it lies
    back against the splayed side."""
    d0, k = _splay_box(wall, op, 1, scfg)
    state = op.closure.get("shutter")
    z0, z1 = op.sill + cfg["gap"], op.sill + op.height - cfg["gap"]
    Z = np.array([0, 0, 1.0])
    w = op.width - 2 * cfg["gap"]
    if state == "closed":
        o = F.p(op.lo + cfg["gap"], d0 + cfg["gap"] + cfg["thickness"] / 2, z0)
        _leaf(m, o, F.U, F.V, Z, w, z1 - z0, cfg, rng, wood)
        for zz0, zz1 in ((op.sill - cfg["pin"], z0 + 0.02), (z1 - 0.02, op.sill + op.height + cfg["pin"])):
            ax = F.p(op.lo + cfg["gap"] + 0.02, d0 + cfg["gap"] + cfg["thickness"] / 2, 0)
            _prism(m, ax + Z * zz0, ax + Z * zz1, 0.012, 6, wood, rng)
        return
    # Open: on the slant of the hung side (lo), its face just off the stone.
    D = np.array([-k, 1.0]) / math.hypot(k, 1.0)        # along the slant (s, d)
    N = np.array([D[1], -D[0]])                         # off it, into the opening
    X = F.U * D[0] + F.V * D[1]
    Y = F.U * N[0] + F.V * N[1]
    start = np.array([op.lo, d0]) + D * cfg["gap"] + N * (scfg["gap"] + cfg["gap"] + cfg["thickness"] / 2)
    o = F.p(start[0], start[1], z0)
    reveal = (wall.thickness / 2 - d0) * math.hypot(k, 1.0)
    _leaf(m, o, X, Y, Z, min(w, reveal - 2 * cfg["gap"]), z1 - z0, cfg, rng, wood)


def _hung_shutter(op, F, wall, cfg, scfg, wood, rng, name, collection):
    """A board shutter that really turns: its own object, hung on wooden pins
    let into the sill and the lintel at the hinge side, just past the throat.
    Built shut, with its origin on the turning axis; opens_deg brings it round
    into the room side of the opening, where it stands square to the wall."""
    h = cfg["hung"]
    sg = 1 if op.closure.get("hinge", "lo") == "lo" else -1
    d0, _ = _splay_box(wall, op, 1, scfg)
    U, V, Z = F.U * sg, F.V, np.array([0, 0, 1.0])
    axis = F.p((op.lo if sg > 0 else op.hi) + sg * h["axis"], d0 + h["face"] + cfg["thickness"] / 2, 0.0)
    z0, z1 = op.sill + h["foot"], op.sill + op.height - h["head"]
    m = _Mesh()
    m.mat = "wood"
    heel = h["axis"] - h["side"]
    c = dict(cfg, plank_width=[w * op.width / 0.3 for w in cfg["plank_width"]])
    rgb = _shade(wood, h["tone"], rng)
    _leaf(m, axis + Z * z0, U, V, Z, op.width - 2 * h["side"], z1 - z0, c, rng, rgb, x_start=-heel)
    for a, b in ((op.sill - cfg["pin"], z0 + 0.03), (z1 - 0.03, op.sill + op.height + cfg["pin"])):
        _prism(m, axis + Z * a, axis + Z * b, h["pin_radius"], 8, rgb, rng)
    turn = math.copysign(h["opens_deg"], U[0] * V[1] - U[1] * V[0])
    shut = op.closure["shutter"] == "closed"
    o = _hung_object(m, name, axis + Z * z0, collection, opens_deg=turn, state="closed" if shut else "open",
                     window=op.id)
    o.rotation_euler.z = 0.0 if shut else math.radians(turn)
    return o


def _shutter_stops(m, op, F, wall, cfg, scfg, wood, rng):
    """Two laths wedged between sill and lintel, just outside the shut leaf.
    The stones beside a window do not all come up to its edge; the laths close
    what the leaf cannot."""
    c = cfg["hung"]["stop"]
    d0, _ = _splay_box(wall, op, 1, scfg)
    Z = np.array([0, 0, 1.0])
    for s, sg in ((op.lo, 1), (op.hi, -1)):
        x0, x1 = sorted((-c["into_wall"] * sg, c["inside"] * sg))
        _box(m, F.p(s, d0, op.sill), F.U, F.V, Z, x0, x1, *c["behind"], -0.005, op.height + 0.005,
             _shade(wood, cfg["hung"]["tone"], rng))


def _window_bars(m, op, F, wall, cfg, scfg, rng):
    """A forged iron grille let into the stones of a window's throat: upright
    bars, and flat ones across them. The gaps vary a little, as in the
    grilles that survive (D248)."""
    d = _splay_box(wall, op, 1, scfg)[0] - cfg["behind"]
    Z = np.array([0, 0, 1.0])
    nu, na = (max(1, round(L / g) - 1) for L, g in ((op.width, cfg["gap"][0]), (op.height, cfg["gap"][1])))
    r, j, e = cfg["radius"], cfg["jitter"], cfg["into_stone"]
    for i in range(nu):
        x = op.lo + op.width * (i + 1) / (nu + 1) + rng.uniform(-j, j)
        _prism(m, F.p(x, d, op.sill - e), F.p(x, d, op.sill + op.height + e), r, 8, cfg["color"], rng)
    for i in range(na):
        z = op.sill + op.height * (i + 1) / (na + 1) + rng.uniform(-j, j)
        _box(m, F.p(op.lo, d, z), F.U, F.V, Z, -e, op.width + e, r * 0.7, r * 0.7 + cfg["flat"][1],
             -cfg["flat"][0] / 2, cfg["flat"][0] / 2, _shade(cfg["color"], 0.1, rng))


def _hurdle(m, op, wall, cfg, rng):
    """A wattle hurdle across a doorway between two courts (built as the
    pen's gate): it stands on the threshold just inside the wall face on the
    side fit.face (+1 / -1 across the wall) and swings that way."""
    from .courtyard import _gate                # courtyard builds on this module
    fit = op.closure
    F = _Frame(wall, fit.get("face", 1))
    d = wall.thickness / 2 - cfg["inset"]
    lo, hi = op.lo + cfg["side_gap"], op.hi - cfg["side_gap"]
    s0, sg = (lo, 1) if fit.get("hinge", "lo") == "lo" else (hi, -1)
    t = math.radians(fit.get("open_deg", 0))
    a, L = F.p(s0, d, 0.0), hi - lo
    b = a + (F.U * sg * math.cos(t) + F.V * math.sin(t)) * L
    _gate(m, dict(cfg, a=a[:2], b=b[:2]), rng)


def build_openings(params, walls, collection, rng, seed=0):
    """Thresholds, doors, curtains, mats and shutters for every opening."""
    fc = params["fittings"]
    by_id = {o["id"]: o for o in params["openings"]}
    thr = fc["threshold"]
    fc["mat"]["_tile"] = params["materials"]["recipes"]["rush_mat"]["tile"]
    wood = fc["wood_color"]
    stone_bm = bmesh.new()
    m_doors, m_cloth, m_shut, m_chink, m_stop, m_bars = (_Mesh() for _ in range(6))
    m_doors.mat, m_shut.mat, m_chink.mat = "wood", "wood", "mud_wall"
    chink_bm = bmesh.new()
    hung = {}
    counts = {"threshold": 0, "plank": 0, "curtain": 0, "mat": 0, "hurdle": 0, "shutter": 0, "open": 0}
    for w in walls:
        for op in w.openings:
            op.closure = by_id[op.id].get("fit", {})
            sign = opening_sides(params, w, op)[2]
            kind = op.closure.get("closure", "none")
            lift = op.sill if op.kind == "door" else 0.0
            if lift:                                   # built on the ground and set up afterwards
                op = replace(op, sill=0.0)
                op.closure = by_id[op.id].get("fit", {})
                stone_bm.verts.ensure_lookup_table()
                before = len(stone_bm.verts), len(chink_bm.verts), len(m_chink.v), set(hung)
            if op.kind == "door":
                F = _Frame(w, sign if sign else 1)
                sill = dict(thr, height=op.closure.get("threshold", thr["height"]))
                fc["plank_door"]["_thr_top"] = fc["curtain"]["_thr_top"] = sill["height"]
                counts["threshold"] += _threshold(stone_bm, F, op, w, sill, rng)
                if kind not in ("none", "hurdle") and not sign:
                    raise ValueError(f"{op.id}: a {kind} needs a room or courtyard on one side only")
                if kind == "plank" and op.closure.get("leaves", 1) == 2:
                    # A wide door in two leaves: the first carries the bar, the second a keeper for it.
                    q = fc["plank_door"]
                    two = q["two_leaves"]
                    for k, (hinge, more) in enumerate((("lo", {"bar": {**q["bar"], **two["bar"]}}), ("hi", {"catch": two["catch"], "strip": two["strip"]}))):
                        half = replace(op, s=op.s + (k - 0.5) * op.width / 2, width=op.width / 2)
                        half.closure = {**op.closure, "hinge": hinge}
                        leaf, bar = _Mesh(), _Mesh()
                        leaf.mat = bar.mat = "wood"
                        foot, turn = _plank_door(leaf, F, half, w, {**q, **more}, wood, rng, bar)
                        name = op.id + ("_2" if k else "")
                        hung[name] = _hung_object(leaf, f"door_{name}", foot, collection, opens_deg=turn)
                        if not k:
                            hung[f"{op.id}_bar"] = _hung_object(bar, f"door_{op.id}_bar", foot, collection, opens_deg=turn,
                                                                slides=more["bar"]["socket"] + more["bar"]["retract"])
                    _door_chinking(m_chink, chink_bm, F, op, w, q, fc["door_chinking"], rng)
                elif kind == "plank" and op.closure.get("own_object"):
                    leaf, bar = _Mesh(), _Mesh()
                    leaf.mat = bar.mat = "wood"
                    foot, turn = _plank_door(leaf, F, op, w, fc["plank_door"], wood, rng, bar)
                    _door_chinking(m_chink, chink_bm, F, op, w, fc["plank_door"], fc["door_chinking"], rng)
                    # The bar slides back into the leaf before the door can turn.
                    hung[op.id] = _hung_object(leaf, f"door_{op.id}", foot, collection, opens_deg=turn)
                    hung[f"{op.id}_bar"] = _hung_object(bar, f"door_{op.id}_bar", foot, collection, opens_deg=turn,
                                                        slides=fc["plank_door"]["bar"]["socket"] + fc["plank_door"]["bar"]["retract"])
                elif kind == "plank":
                    _plank_door(m_doors, F, op, w, fc["plank_door"], wood, rng)
                    _door_chinking(m_chink, chink_bm, F, op, w, fc["plank_door"], fc["door_chinking"], rng)
                elif kind == "curtain":
                    _curtain(m_cloth, F, op, w, fc["curtain"], rng)
                elif kind == "mat":
                    (_worn_mat if "wear" in fc["mat"] else _mat)(m_cloth, F, op, w, fc["mat"], fc["curtain"], rng)
                elif kind == "hurdle":
                    _hurdle(m_doors, op, w, fc["hurdle"], rng)
                else:
                    kind = "open"
                counts[kind] += 1
            if lift:
                for bm, n in ((stone_bm, before[0]), (chink_bm, before[1])):
                    bm.verts.ensure_lookup_table()
                    for v in list(bm.verts)[n:]:
                        v.co.z += lift
                m_chink.v[before[2]:] = [(x, y, z + lift) for x, y, z in m_chink.v[before[2]:]]
                for k in set(hung) - before[3]:
                    hung[k].location.z += lift
            if op.kind == "window" and op.closure.get("bars") and sign:
                m_bars.mat = "iron"
                _window_bars(m_bars, op, _Frame(w, sign), w, fc["window_bars"], fc["window_splay"], random.Random(f"{seed}:bars:{op.id}"))
                counts["bars"] = counts.get("bars", 0) + 1
            if op.kind == "door":
                pass
            elif op.closure.get("shutter") and sign and op.closure.get("leaves", 1) == 2:
                for k, hinge in enumerate(("lo", "hi")):
                    half = replace(op, s=op.s + (k - 0.5) * op.width / 2, width=op.width / 2)
                    half.closure = {**op.closure, "hinge": hinge}
                    name = f"shutter_{op.id}" + ("_leaf_2" if k else "")
                    hung[name] = _hung_shutter(half, _Frame(w, sign), w, fc["shutter"], fc["window_splay"], wood,
                                               random.Random(f"{seed}:shutter:{op.id}:{k}"), name, collection)
                m_stop.mat = "wood"
                _shutter_stops(m_stop, op, _Frame(w, sign), w, fc["shutter"], fc["window_splay"], wood, random.Random(f"{seed}:stops:{op.id}"))
                counts["shutter"] += 1
            elif op.closure.get("shutter") and sign and "hung" in fc["shutter"]:
                hung[f"shutter_{op.id}"] = _hung_shutter(op, _Frame(w, sign), w, fc["shutter"], fc["window_splay"], wood,
                                                         random.Random(f"{seed}:shutter:{op.id}"), f"shutter_{op.id}", collection)
                m_stop.mat = "wood"
                _shutter_stops(m_stop, op, _Frame(w, sign), w, fc["shutter"], fc["window_splay"], wood, random.Random(f"{seed}:stops:{op.id}"))
                counts["shutter"] += 1
            elif op.closure.get("had_shutter") and sign:
                # A cloth hangs here now (home.py). The board shutter it took
                # the place of is still drawn up, unused, so that the random
                # numbers, and with them the doors after it, stay the same.
                _shutter(_Mesh(), _Frame(w, sign), op, w, fc["shutter"], fc["window_splay"], wood, rng)
            elif op.closure.get("shutter") and sign:
                _shutter(m_shut, _Frame(w, sign), op, w, fc["shutter"], fc["window_splay"], wood, rng)
                counts["shutter"] += 1
    objs = dict(hung)
    mesh = bpy.data.meshes.new("wall_stones_thresholds")
    stone_bm.to_mesh(mesh)
    stone_bm.free()
    set_point_colors(mesh, [(*thr["color"], 1.0)] * len(mesh.vertices))
    objs["thresholds"] = bpy.data.objects.new("wall_stones_thresholds", mesh)
    collection.objects.link(objs["thresholds"])
    if chink_bm.verts:
        mesh = bpy.data.meshes.new("wall_stones_door_chinks")
        chink_bm.to_mesh(mesh)
        set_point_colors(mesh, [(*fc["door_chinking"]["pebble_color"], 1.0)] * len(mesh.vertices))
        objs["chinks"] = bpy.data.objects.new("wall_stones_door_chinks", mesh)
        collection.objects.link(objs["chinks"])
    chink_bm.free()
    for name, m in (("doors", m_doors), ("door_chinking", m_chink), ("door_cloths", m_cloth),
                    ("shutters", m_shut), ("window_stops", m_stop), ("window_bars", m_bars)):
        if m.f:
            objs[name] = m.to_object(name, collection)
    return objs, counts
