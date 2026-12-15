"""Stage 3: flat layered roofs (Mark 2:4).

Each roofed room gets one object, built bottom-up the way the evidence says:
  1. rough round log beams across the room's short direction, resting on the
     wall tops, their ends showing at the outer wall face;
  2. a layer of reeds laid across the beams;
  3. a rolled mud slab 0.2-0.3 m thick that also beds down onto the wall
     tops, crowned very slightly so rain runs off, with a slight sag;
  4. a low packed-mud parapet (Deut 22:8) on every edge that does not meet
     another roof, with a few basalt or clay spouts through it.
Room 1 also gets a hidden variant with a ragged hole dug through reeds and
mud (beams intact), and one roof carries a basalt roof roller.

Rooms are given in params as wall-centreline outlines. An edge that another
room's outline also has is a shared wall: the roofs meet over its centreline
and it gets no parapet. Every size comes from params["roofs"].
"""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from .walls import set_point_colors


# ------------------------------------------------------------ 2D helpers

def _ccw(P):
    """The outline as an (N, 2) array, counter-clockwise."""
    P = np.asarray(P, float)
    x, y = P[:, 0], P[:, 1]
    area = 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
    return P if area > 0 else P[::-1].copy()


def _shared_flags(outlines, tol):
    """For each outline, a flag per edge i (P[i] -> P[i+1]): True where
    another outline has the same edge (the two rooms share that wall)."""
    flags = {}
    for rid, P in outlines.items():
        f = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            hit = False
            for oid, Q in outlines.items():
                if oid == rid:
                    continue
                for j in range(len(Q)):
                    c, d = Q[j], Q[(j + 1) % len(Q)]
                    if (np.linalg.norm(a - d) < tol and np.linalg.norm(b - c) < tol) or \
                            (np.linalg.norm(a - c) < tol and np.linalg.norm(b - d) < tol):
                        hit = True
            f.append(hit)
        flags[rid] = f
    return flags


def _offset_pairs(P, d):
    """Offset each edge i outward by d[i]. Returns, per vertex, the pair
    (end of offset edge i-1, start of offset edge i); the two are the same
    point unless the edges are parallel with different offsets."""
    n = len(P)
    out = []
    for i in range(n):
        a0, a1 = P[i - 1], P[i]
        b0, b1 = P[i], P[(i + 1) % n]
        ua = (a1 - a0) / np.linalg.norm(a1 - a0)
        ub = (b1 - b0) / np.linalg.norm(b1 - b0)
        na, nb = np.array([ua[1], -ua[0]]), np.array([ub[1], -ub[0]])
        pa, pb = a1 + na * d[i - 1], b0 + nb * d[i]
        cr = ua[0] * ub[1] - ua[1] * ub[0]
        # (Nearly) in line: the offset lines would meet far away, so step
        # from one to the other at the vertex instead.
        if abs(cr) < 1e-6:
            out.append((pa, pb))
            continue
        t = ((pb - pa)[0] * ub[1] - (pb - pa)[1] * ub[0]) / cr
        x = pa + ua * t
        if np.linalg.norm(x - a1) > 4 * max(abs(d[i - 1]), abs(d[i]), 1e-3):
            out.append((pa, pb))
        else:
            out.append((x, x))
    return out


def _loop(pairs):
    """Closed polygon from offset pairs, with repeated points dropped."""
    pts = []
    for p, q in pairs:
        for r in (p, q):
            if not pts or np.linalg.norm(r - pts[-1]) > 1e-6:
                pts.append(r)
    if np.linalg.norm(pts[0] - pts[-1]) < 1e-6:
        pts.pop()
    return np.array(pts)


def _inside(poly, pts):
    """Even-odd point-in-polygon for an (M, 2) array of points."""
    pts = np.atleast_2d(pts)
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        cond = (y0 > y) != (y1 > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        res ^= cond & (x < xi)
    return res


def _dist(poly, pts):
    """Distance from each point to the polygon's boundary."""
    pts = np.atleast_2d(pts)
    best = np.full(len(pts), np.inf)
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ab = b - a
        t = np.clip(((pts - a) @ ab) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(pts - (a + t[:, None] * ab), axis=1))
    return best


def _seg_dist(segs, pts):
    """Distance from each point to the nearest of a list of (a, b) segments."""
    pts = np.atleast_2d(pts)
    best = np.full(len(pts), np.inf)
    for a, b in segs:
        ab = b - a
        t = np.clip(((pts - a) @ ab) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(pts - (a + t[:, None] * ab), axis=1))
    return best


def _centroid(poly):
    """Area centroid of a simple polygon."""
    x, y = poly[:, 0], poly[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    c = x * y1 - x1 * y
    a = c.sum() / 2
    return np.array([((x + x1) * c).sum(), ((y + y1) * c).sum()]) / (6 * a)


def crown_rise(cfg, pts):
    """How far the mud top rises above its edge level at each point: zero
    at the foot of every parapet, climbing gently to cfg['crown_height']
    about cfg['crown_reach'] in. It is measured from the parapets of the
    whole house, so two roofs that meet over a shared wall agree there."""
    d = _seg_dist(cfg["_crown_segs"], pts)
    t = np.clip(d / cfg["crown_reach"], 0, 1)
    return cfg["crown_height"] * (1 - (1 - t) ** 2)


def _clip_line(poly, p0, u):
    """Intervals [t0, t1] of the line p0 + t*u that lie inside the polygon."""
    ts = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        e = b - a
        den = u[0] * e[1] - u[1] * e[0]
        if abs(den) < 1e-12:
            continue
        w = a - p0
        t = (w[0] * e[1] - w[1] * e[0]) / den
        s = (w[0] * u[1] - w[1] * u[0]) / den
        if 0 <= s < 1:
            ts.append(t)
    ts.sort()
    return [(ts[k], ts[k + 1]) for k in range(0, len(ts) - 1, 2)]


def _subtract(intervals, holes):
    """intervals minus holes (both lists of (t0, t1))."""
    out = list(intervals)
    for h0, h1 in holes:
        nxt = []
        for a, b in out:
            if h1 <= a or h0 >= b:
                nxt.append((a, b))
                continue
            if h0 > a:
                nxt.append((a, h0))
            if h1 < b:
                nxt.append((h1, b))
        out = nxt
    return out


def _resample(poly, step):
    """Points along a closed polygon, no more than step apart."""
    pts = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        k = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        for j in range(k):
            pts.append(a + (b - a) * j / k)
    return np.array(pts)


def _clip_half(poly, plane):
    """Sutherland-Hodgman: keep the part with (p - origin) . normal >= 0."""
    o, nrm = np.asarray(plane[0], float), np.asarray(plane[1], float)
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        da, db = (a - o) @ nrm, (b - o) @ nrm
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            out.append(a + (b - a) * da / (da - db))
    return np.array(out)


# ----------------------------------------------------------- mesh builder

class _Mesh:
    """Collects vertices, faces and per-vertex colours for one object."""

    def __init__(self):
        self.v, self.f, self.c, self.smooth = [], [], [], []
        self.mat, self.fm = None, []     # material name per face (see materials.py)

    def vert(self, co, rgb):
        self.v.append(tuple(co))
        self.c.append((*rgb, 1.0))
        return len(self.v) - 1

    def face(self, idx, smooth=False):
        self.f.append(tuple(idx))
        self.smooth.append(smooth)
        self.fm.append(self.mat)

    def to_object(self, name, collection):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        set_point_colors(mesh, self.c)
        # One material slot per tagged part; materials.py fills them in.
        names = sorted({n for n in self.fm if n})
        if names:
            for n in names:
                mat = bpy.data.materials.get(f"mat_{n}") or bpy.data.materials.new(f"mat_{n}")
                mesh.materials.append(mat)
            idx = {n: i for i, n in enumerate(names)}
            mesh.polygons.foreach_set("material_index", [idx.get(n, 0) for n in self.fm])
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        return obj


def _shade(rgb, var, rng):
    k = 1 + rng.uniform(-var, var)
    return tuple(min(1.0, x * k) for x in rgb)


def _prism(m, a, b, r, sides, rgb, rng, wobble=0.0, rjit=0.0, rings=2, smooth=True):
    """A rough round log or reed from a to b (3D): rings of `sides` points,
    each ring's radius and centre jittered a little; both ends capped."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    L = np.linalg.norm(ax)
    ax /= L
    up = np.array([0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    s1 = np.cross(ax, up)
    s1 /= np.linalg.norm(s1)
    s2 = np.cross(ax, s1)
    ph = rng.uniform(0, 2 * math.pi)
    loops = []
    for k in range(rings):
        t = k / (rings - 1)
        cen = a + ax * L * t
        if 0 < k < rings - 1:
            cen = cen + s1 * rng.uniform(-wobble, wobble) + s2 * rng.uniform(-wobble, wobble)
        rr = r * (1 + rng.uniform(-rjit, rjit))
        loop = []
        for j in range(sides):
            ang = ph + 2 * math.pi * j / sides
            p = cen + (s1 * math.cos(ang) + s2 * math.sin(ang)) * rr
            loop.append(m.vert(p, rgb))
        loops.append(loop)
    for k in range(rings - 1):
        for j in range(sides):
            j2 = (j + 1) % sides
            m.face((loops[k][j], loops[k][j2], loops[k + 1][j2], loops[k + 1][j]), smooth)
    m.face(loops[0][::-1])
    m.face(loops[-1])


# ------------------------------------------------------------- the roof

class Roof:
    """Geometry plan for one room's roof (all 2D work in world x, y)."""

    def __init__(self, rid, P, shared, cfg, t):
        self.id, self.P, self.shared, self.cfg = rid, P, shared, cfg
        n = len(P)
        half = t / 2
        self.d_out = [0.0 if shared[i] else half for i in range(n)]
        self.outer_pairs = _offset_pairs(P, self.d_out)
        self.outer = _loop(self.outer_pairs)
        self.inner = _loop(_offset_pairs(P, [-half] * n))
        pt = cfg["parapet_thickness"]
        self.par_pairs = _offset_pairs(P, [half - pt if not s else 0.0 for s in shared])
        self.buried = 0                       # beam ends bedded in a slanted wall

    def edge_on_shared(self, p, tol=0.06):
        """Is the 2D point on (near) a shared wall's centreline?"""
        P, n = self.P, len(self.P)
        for i in range(n):
            if self.shared[i] and _dist(np.array([P[i], P[(i + 1) % n]]), p[None])[0] < tol:
                return True
        return False

    def beam_axes(self):
        """(u, nrm): beams run along nrm (the room's short direction) and are
        spaced along u."""
        Q = self.inner
        best = None
        for i in range(len(Q)):
            e = Q[(i + 1) % len(Q)] - Q[i]
            if np.linalg.norm(e) < 0.3:
                continue
            u = e / np.linalg.norm(e)
            nrm = np.array([-u[1], u[0]])
            w = np.ptp(Q @ nrm)
            if best is None or w < best[0]:
                best = (w, u, nrm)
        return best[1], best[2]


def _mud_slab(m, R, cfg, z, rng, hole=None, clip=None):
    """The rolled mud layer, one closed solid: a top surface over the whole
    roof (sagging a little inside the room), its underside resting on the
    reeds inside the room and bedded down onto the wall tops around it."""
    step = cfg["mud_grid"]
    outer, inner = R.outer, R.inner
    if clip is not None:
        outer, inner = _clip_half(outer, clip), _clip_half(inner, clip)
    loops = [outer, inner] + ([hole] if hole is not None else [])
    pts, edges = [], []
    for lp in loops:
        rs = _resample(lp, step)
        base = len(pts)
        pts.extend(rs)
        edges += [(base + k, base + (k + 1) % len(rs)) for k in range(len(rs))]
    outer_idx = list(range(len(_resample(outer, step))))
    # Interior points on a jittered grid, kept clear of every boundary.
    lo, hi = outer.min(axis=0), outer.max(axis=0)
    gx = np.arange(lo[0] + step / 2, hi[0], step)
    gy = np.arange(lo[1] + step / 2, hi[1], step)
    G = np.array([(x + rng.uniform(-0.2, 0.2) * step, y + rng.uniform(-0.2, 0.2) * step)
                  for x in gx for y in gy])
    keep = _inside(outer, G)
    for lp in loops:
        keep &= _dist(lp, G) > step * 0.45
    pts.extend(G[keep])
    co, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [outer_idx], 1, 1e-6)
    V = np.array([(c.x, c.y) for c in co])
    T = [f for f in faces if len(f) == 3]
    cen = np.array([V[list(f)].mean(axis=0) for f in T])
    if hole is not None:
        T = [f for f, c in zip(T, cen) if not _inside(hole, c[None])[0]]
        cen = np.array([V[list(f)].mean(axis=0) for f in T])
    room = _inside(inner, cen)

    # Top heights: a gentle crown, highest in the middle and falling to
    # every parapet so rain runs off to the spouts. Smoothed inside the
    # room so it rounds over instead of making a ridge; over the walls it
    # keeps the shared value, so neighbouring roofs meet without a step.
    rise = crown_rise(cfg, V)
    d_in = _dist(inner, V) * _inside(inner, V)
    free = d_in > 0
    nbr = [set() for _ in V]
    for f in T:
        for k in range(3):
            nbr[f[k]].update((f[(k + 1) % 3], f[(k + 2) % 3]))
    nbr = [np.array(sorted(s)) for s in nbr]
    for _ in range(cfg["crown_smooth"]):
        rise = np.array([rise[i] if not free[i] or len(nbr[i]) == 0 else
                         0.5 * rise[i] + 0.5 * rise[nbr[i]].mean() for i in range(len(V))])
    # Slight sagging: a soft, uneven dip and swell inside the room, fading
    # out toward the walls, plus fine roughness from the roller.
    ph = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 1.4), rng.uniform(0, math.pi)) for _ in range(3)]
    wave = sum(np.sin(f * (V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)) + p) for p, f, a in ph) / 3
    fade = 1 - np.exp(-d_in / cfg["mud_sag_reach"])
    top = (z["mud_top"] + rise + cfg["mud_sag"] * wave * fade
           + np.array([rng.uniform(-1, 1) for _ in V]) * cfg["mud_noise"] * free)
    col = cfg["colors"]
    var = col["variation"]
    ti = [m.vert((x, y, h), _shade(col["mud"], var, rng)) for (x, y), h in zip(V, top)]
    bot = {}

    def b(i, in_room):
        key = (i, in_room)
        if key not in bot:
            zb = z["reed_top"] if in_room else z["bed"]
            bot[key] = m.vert((V[i][0], V[i][1], zb), _shade(col["mud"], var, rng))
        return bot[key]

    for f, r in zip(T, room):
        m.face([ti[k] for k in f], smooth=True)
        m.face([b(k, r) for k in f][::-1])
    # Boundary and step faces.
    users = {}
    for f, r in zip(T, room):
        for k in range(3):
            e = (min(f[k], f[(k + 1) % 3]), max(f[k], f[(k + 1) % 3]))
            users.setdefault(e, []).append(r)
    for (i, j), rs in users.items():
        if len(rs) == 1:                       # outside edge or hole edge
            r = rs[0]
            m.face((ti[i], ti[j], b(j, r), b(i, r)))
        elif rs[0] != rs[1]:                   # inner wall face: step down to the wall top
            m.face((b(i, True), b(j, True), b(j, False), b(i, False)))
    return top, V


def _beams(m, R, cfg, z, rng, clip=None):
    """Rough round logs across the short direction, tops level, resting on
    the wall tops; at an outside wall the end shows past the face."""
    u, nrm = R.beam_axes()
    proj = R.inner @ u
    lo, hi = proj.min(), proj.max()
    pos = lo + rng.uniform(*cfg["beam_first"])
    out = []
    col = cfg["colors"]
    while pos < hi - cfg["beam_first"][0]:
        p0 = u * pos
        ins = _clip_line(R.inner, p0, nrm)
        if ins:
            i0, i1 = max(ins, key=lambda iv: iv[1] - iv[0])
            full = [iv for iv in _clip_line(R.outer, p0, nrm) if iv[0] <= i0 + 1e-6 and iv[1] >= i1 - 1e-6]
            t0, t1 = full[0] if full else (i0, i1)
            ends = []
            for t, ti, sgn in ((t0, i0, -1), (t1, i1, 1)):
                p = p0 + nrm * t
                if abs(t - ti) > cfg["beam_through_max"]:
                    # The beam meets this wall at a slant: run out to the
                    # outer face it would slide along inside the wall and
                    # break out of its face. Bed the end in the wall instead.
                    t = ti + sgn * cfg["beam_bearing"]
                    R.buried += 1
                elif R.edge_on_shared(p):
                    t -= sgn * cfg["beam_end_shared_inset"]
                else:
                    t += sgn * rng.uniform(*cfg["beam_proud"])
                ends.append(t)
            D = rng.uniform(*cfg["beam_diameter"])
            zc = z["beam_top"] - D / 2
            a, b = p0 + nrm * ends[0], p0 + nrm * ends[1]
            if clip is None or ((a + b) / 2 - clip[0]) @ np.asarray(clip[1]) >= 0:
                L = np.linalg.norm(b - a)
                rings = max(2, int(L / cfg["beam_ring_step"]) + 1)
                _prism(m, (*a, zc), (*b, zc), D / 2, cfg["beam_sides"],
                       _shade(col["timber"], col["variation"], rng), rng,
                       wobble=cfg["beam_wobble"], rjit=cfg["beam_radius_jitter"], rings=rings)
            out.append((pos, D))
        pos += rng.uniform(*R.spec.get("beam_spacing", cfg["beam_spacing"]))
    return u, nrm, out


def _reeds(m, R, cfg, z, rng, u, nrm, hole=None, clip=None):
    """Reeds laid side by side across the beams, ends tucked into the wall
    tops. Around a dug hole they end raggedly."""
    bed = _loop(_offset_pairs(R.P, [-(R.cfg["_t"] / 2) + cfg["reed_into_wall"]] * len(R.P)))
    proj = bed @ nrm
    pos, hi = proj.min(), proj.max()
    col = cfg["colors"]
    while pos < hi:
        r = rng.uniform(*cfg["reed_radius"])
        p0 = nrm * pos
        ivs = _clip_line(bed, p0, u)
        if hole is not None:
            hv = _clip_line(hole, p0, u)
            torn = []
            for h0, h1 in hv:
                torn.append((h0 + rng.uniform(*cfg["dug"]["torn_reed"]),
                             h1 - rng.uniform(*cfg["dug"]["torn_reed"])))
            ivs = _subtract(ivs, torn)
        if clip is not None:
            o, cn = np.asarray(clip[0], float), np.asarray(clip[1], float)
            den = u @ cn
            if abs(den) > 1e-9:
                tc = (o - p0) @ cn / den
                ivs = _subtract(ivs, [(-1e9, tc)] if den > 0 else [(tc, 1e9)])
            elif (p0 - o) @ cn < 0:
                ivs = []
        zc = z["beam_top"] + cfg["reed_radius"][1] + rng.uniform(-0.003, 0.003)
        for t0, t1 in ivs:
            if t1 - t0 < 0.05:
                continue
            a, b = p0 + u * t0, p0 + u * t1
            _prism(m, (*a, zc), (*b, zc), r, cfg["reed_sides"],
                   _shade(col["reed"], col["variation"], rng), rng, rings=2, smooth=True)
        pos += 2 * r + rng.uniform(*cfg["reed_gap"])


def _union_loops(polys, tol=1e-5):
    """Outline of the union of polygons that meet edge to edge (the roofs):
    every polygon edge is split where it meets another polygon, and the
    pieces inside another polygon or lying along one (a shared wall) are
    dropped; the rest are chained into closed loops. Returns a list of
    (V (k, 2) array, owner per edge V[j] -> V[j+1])."""
    pieces = []
    for rid, P in polys.items():
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            e = b - a
            ee = e @ e
            if ee < 1e-12:
                continue
            ts = {0.0, 1.0}
            for oid, Q in polys.items():
                if oid == rid:
                    continue
                for j in range(len(Q)):
                    c, d = Q[j], Q[(j + 1) % len(Q)]
                    f = d - c
                    den = e[0] * f[1] - e[1] * f[0]
                    w = c - a
                    if abs(den) < 1e-12:
                        if abs(e[0] * w[1] - e[1] * w[0]) / math.sqrt(ee) < tol:
                            for r in (c, d):            # collinear overlap ends
                                t = ((r - a) @ e) / ee
                                if 0 < t < 1:
                                    ts.add(t)
                        continue
                    t = (w[0] * f[1] - w[1] * f[0]) / den
                    u = (w[0] * e[1] - w[1] * e[0]) / den
                    if 0 < t < 1 and -1e-9 <= u <= 1 + 1e-9:
                        ts.add(t)
            ts = sorted(ts)
            for t0, t1 in zip(ts, ts[1:]):
                if (t1 - t0) * math.sqrt(ee) < 1e-6:
                    continue
                mid = a + e * (t0 + t1) / 2
                drop = False
                for oid, Q in polys.items():
                    if oid == rid:
                        continue
                    dd = _dist(Q, mid[None])[0]
                    if dd < 1e-4 or _inside(Q, mid[None])[0]:
                        drop = True
                        break
                if not drop:
                    pieces.append((a + e * t0, a + e * t1, rid))
    loops, used = [], [False] * len(pieces)
    starts = np.array([p[0] for p in pieces])
    for k0 in range(len(pieces)):
        if used[k0]:
            continue
        V, own, k = [], [], k0
        while not used[k]:
            used[k] = True
            V.append(pieces[k][0])
            own.append(pieces[k][2])
            dists = np.linalg.norm(starts - pieces[k][1], axis=1)
            cand = [j for j in np.argsort(dists) if dists[j] < 1e-4 and not used[j]]
            if not cand:
                break
            k = cand[0]
        if len(V) >= 3:
            loops.append((np.array(V), own))
    return loops


def _inner_loop(V, T):
    """The loop offset by T to its left (into the roof), mitred at corners;
    nearly straight corners just step, very sharp ones are clamped."""
    k = len(V)
    Q = []
    for j in range(k):
        a0, a1, b1 = V[j - 1], V[j], V[(j + 1) % k]
        ua = (a1 - a0) / np.linalg.norm(a1 - a0)
        ub = (b1 - a1) / np.linalg.norm(b1 - a1)
        na, nb = np.array([-ua[1], ua[0]]), np.array([-ub[1], ub[0]])
        cr = ua[0] * ub[1] - ua[1] * ub[0]
        if abs(cr) < 1e-3:
            Q.append(a1 + nb * T)
            continue
        pa, pb = a1 + na * T, a1 + nb * T
        t = ((pb - pa)[0] * ub[1] - (pb - pa)[1] * ub[0]) / cr
        x = pa + ua * t
        if np.linalg.norm(x - a1) > 3 * T:
            x = a1 + (na + nb) / np.linalg.norm(na + nb) * 3 * T
        Q.append(x)
    return np.array(Q)


def _wave(rng, n=3, lo=0.6, hi=2.0):
    """A smooth random field in [-1, 1] over the plan (sum of sines)."""
    ph = [(rng.uniform(0, 2 * math.pi), 2 * math.pi / rng.uniform(lo, hi), rng.uniform(0, math.pi))
          for _ in range(n)]

    def f(p):
        return sum(math.sin(k * (p[0] * math.cos(a) + p[1] * math.sin(a)) + q) for q, k, a in ph) / n
    return f


def _parapet_profile(cfg, T, H, zl):
    """Hand-moulded section, outer face at a=0 to inner face at a=T: sides
    leaning in a little, the top rounded over. (a, z) from the base."""
    b, r, k = cfg["parapet_batter"], cfg["parapet_round"], cfg["parapet_round_steps"]
    r = min(r, (T - 2 * b) / 2 - 1e-3, H - zl - 0.02)
    pts = [(0.0, zl)]
    for c, th0, th1 in (((b + r, H - r), math.pi, math.pi / 2), ((T - b - r, H - r), math.pi / 2, 0.0)):
        for i in range(k + 1):
            th = th0 + (th1 - th0) * i / k
            pts.append((c[0] + r * math.cos(th), c[1] + r * math.sin(th)))
    pts.append((T, zl))
    return pts


def _parapet(m, R, cfg, z, rng, spouts, seed, clip=None):
    """Packed-mud parapet along the outline of the whole roofed house (see
    _union_loops), so where two roofs meet the parapet runs on round the
    corner as one band instead of two overlapping ends. This room builds
    the stretches that lie along its own walls. The section is moulded by
    hand: battered sides, a flat top with rounded edges, corners rounded
    in plan, the height and thickness
    wandering a little. Gaps at its foot for the spouts, and open where a
    stair arrives. spouts: {edge index of R.P: [positions 0..1]}."""
    col = cfg["colors"]
    sp = cfg["spout"]
    T = cfg["parapet_thickness"]
    base = z["mud_top"] - cfg["parapet_sink"]
    H0 = cfg["parapet_height"] + cfg["parapet_sink"]
    wr = random.Random(f"{seed}:parapet")          # same for every room: seamless joins
    w_h, w_o, w_i = _wave(wr), _wave(wr, lo=0.3, hi=0.9), _wave(wr, lo=0.3, hi=0.9)
    lump = cfg["parapet_lump"]
    n = len(R.P)
    # Spouts as plan points on the wall centreline.
    sp_pts = [R.P[i] + (R.P[(i + 1) % n] - R.P[i]) * t for i, ts in spouts.items() for t in ts]
    rgb = _shade(col["parapet"], col["variation"] * 0.3, rng)
    rc, Kc = cfg["parapet_corner_round"], cfg["parapet_corner_steps"]

    def ring(po, pi, dlt, zl):
        H = H0 + cfg["parapet_jitter"] * w_h(po)
        across = pi - po
        dl = across / np.linalg.norm(across)
        out = []
        for a, zz in _parapet_profile(cfg, T, H - dlt, zl):
            a = dlt + a * (T - 2 * dlt) / T if a not in (0.0, T) or zz > zl else a
            f = a / T
            p = po + across * f - dl * lump * (w_o(po) * (1 - f) - w_i(po) * f)
            out.append(m.vert((p[0], p[1], base + zz), rgb))
        return out

    for V, own in cfg["_par_loops"]:
        if R.id not in own:
            continue
        Q = _inner_loop(V, T)
        k = len(V)
        E = []
        for j in range(k):
            oa = V[j]
            e = V[(j + 1) % k] - oa
            L = float(np.linalg.norm(e))
            if L < 1e-4:
                E.append(None)
                continue
            u = e / L
            nin = np.array([-u[1], u[0]])
            stair = []
            for p, q in cfg.get("_parapet_gaps", []):
                tp, tq = ((p - oa) @ u) / L, ((q - oa) @ u) / L
                off = max(abs((r - oa) @ nin) for r in (p, q))
                if off < cfg["_t"] and max(tp, tq) > 0 and min(tp, tq) < 1:
                    stair.append((max(0.0, min(tp, tq)), min(1.0, max(tp, tq))))
            E.append((oa, e, L, u, nin, stair))
        # Corners rounded in plan: outer and inner faces each follow an arc
        # of radius rc, sections fanning round between them.
        corners = {}
        for j in range(k):
            A, B = E[j - 1], E[j]
            if A is None or B is None:
                continue
            ua, ub, na, nb = A[3], B[3], A[4], B[4]
            th = math.atan2(ua[0] * ub[1] - ua[1] * ub[0], ua @ ub)
            if abs(th) < 0.05 or any(g1 > 1 - 1e-6 for _, g1 in A[5]) or any(g0 < 1e-6 for g0, _ in B[5]):
                continue
            sg = 1.0 if th > 0 else -1.0
            mv = (na + nb) / (1 + na @ nb)
            arcs = []
            for d in (0.0, T):
                C = V[j] + mv * (d + sg * rc)
                arcs.append([C - sg * rc * np.array([na[0] * math.cos(th * i / Kc) - na[1] * math.sin(th * i / Kc),
                                                     na[0] * math.sin(th * i / Kc) + na[1] * math.cos(th * i / Kc)])
                             for i in range(Kc + 1)])
            ta = ((arcs[0][0] - A[0]) @ ua) / A[2]
            tb = ((arcs[0][-1] - V[j]) @ ub) / B[2]
            if 0.5 < ta < 1 and 0 < tb < 0.5:
                corners[j] = (arcs, ta, tb)
        for j in range(k):
            if own[j] != R.id or E[j] is None:
                continue
            oa, e, L, u, nin, stair = E[j]
            j1 = (j + 1) % k
            t_lo = corners[j][2] if j in corners else 0.0
            t_hi = corners[j1][1] if j1 in corners else 1.0
            i_lo = corners[j][0][1][-1] if j in corners else Q[j]
            i_hi = corners[j1][0][1][0] if j1 in corners else Q[j1]
            s_lo, s_hi = (i_lo - oa) @ u, (i_hi - oa) @ u
            here = []
            for c in sp_pts:
                t = ((c - oa) @ u) / L
                off = abs((c - oa) @ nin)
                if t_lo < t < t_hi and off < cfg["_t"] + 0.1:
                    here.append(t)
            g = sp["width"] / 2 / L
            gaps = [(t - g, t + g) for t in here]
            pieces = [(a, b, 0.0) for a, b in _subtract([(t_lo, t_hi)], gaps)] + \
                     [(t - g, t + g, sp["gap_height"]) for t in here]
            if stair:
                pieces = [(a, b, zl) for s0, s1, zl in pieces for a, b in _subtract([(s0, s1)], stair)]
            step = cfg["parapet_step"] / L
            for s0, s1, zl in sorted(pieces):
                if s1 - s0 < 1e-4:
                    continue
                ts = sorted({s0, s1, *np.arange(math.ceil(s0 / step) * step, s1, step)})
                ts = [t for i_, t in enumerate(ts) if i_ == 0 or t - ts[i_ - 1] > 1e-4]
                # Ends left open at a stair are rounded off by hand: extra
                # sections near the end, each a little smaller.
                re_, K = cfg["parapet_end_round"], cfg["parapet_round_steps"]
                shrink = {}
                for end_t, inward in ((s0, 1), (s1, -1)):
                    if any(abs(end_t - g0) < 1e-6 or abs(end_t - g1) < 1e-6 for g0, g1 in stair):
                        for kk in range(K + 1):
                            ph = math.pi / 2 * kk / K
                            tt = end_t + inward * re_ * (1 - math.cos(ph)) / L
                            if s0 - 1e-9 <= tt <= s1 + 1e-9:
                                shrink[round(tt, 9)] = re_ * (1 - math.sin(ph))
                if shrink:
                    ts = sorted(set(round(t, 9) for t in ts) | set(shrink))
                    ts = [t for i_, t in enumerate(ts) if i_ == 0 or t - ts[i_ - 1] > 1e-7]
                st = []
                if j in corners and abs(s0 - t_lo) < 1e-9 and zl == 0.0:
                    ao, ai = corners[j][0]
                    st += [(ao[i], ai[i], 0.0) for i in range(Kc)]
                for t in ts:
                    po = oa + e * t
                    if abs(t - t_lo) < 1e-9:
                        pi = i_lo
                    elif abs(t - t_hi) < 1e-9:
                        pi = i_hi
                    else:
                        pi = po + nin * T              # square to the wall
                        si = (pi - oa) @ u
                        pi = pi + u * (min(max(si, s_lo), s_hi) - si)
                    st.append((po, pi, shrink.get(round(t, 9), 0.0)))
                if clip is not None:
                    o, cn = np.asarray(clip[0], float), np.asarray(clip[1], float)
                    st = [x for x in st if ((x[0] + x[1]) / 2 - o) @ cn >= 0]
                if len(st) < 2:
                    continue
                rings = [ring(po, pi, dlt, zl) for po, pi, dlt in st]
                M = len(rings[0])
                for r0, r1 in zip(rings, rings[1:]):
                    for q in range(M):
                        q2 = (q + 1) % M
                        m.face((r0[q], r1[q], r1[q2], r0[q2]), smooth=True)
                m.face(rings[0][::-1])
                m.face(rings[-1])
            if clip is None:
                for t in here:
                    po = oa + e * t
                    _spout(m, po, po + nin * T, cfg, z, rng)


def _spout(m, po, pi, cfg, z, rng):
    """An open channel through the parapet's foot, sticking out past the
    wall face so roof water clears it: some of basalt, some of fired clay."""
    sp = cfg["spout"]
    stuff = "clay" if rng.random() < sp["clay_share"] else "basalt"
    prev, m.mat = m.mat, ("terracotta" if stuff == "clay" else "basalt")
    out = po - pi
    out /= np.linalg.norm(out)
    side = np.array([-out[1], out[0]])
    a = pi - out * sp["inlet"]
    b = po + out * sp["overhang"]
    w, h, gw, gd = sp["width"] / 2, sp["height"], sp["groove_width"] / 2, sp["groove_depth"]
    z0 = z["mud_top"] - h + gd * 0.5         # groove floor just below the roof top
    prof = [(-w, 0), (w, 0), (w, h), (gw, h), (gw, h - gd), (-gw, h - gd), (-gw, h), (-w, h)]
    rgb = _shade(cfg["colors"][stuff], 0.2, rng)
    ends = []
    for p in (a, b):
        ends.append([m.vert((*(p + side * s), z0 + zz), rgb) for s, zz in prof])
    k = len(prof)
    for j in range(k):
        j2 = (j + 1) % k
        m.face((ends[0][j], ends[0][j2], ends[1][j2], ends[1][j]))
    # End caps are U shapes: split into convex quads.
    for e in ends:
        for q in ((0, 1, 2, 7), (7, 6, 5, 0), (5, 4, 1, 0), (4, 3, 2, 1)):
            m.face([e[i] for i in q])
    m.mat = prev


def _roller(m, cfg, top_at, rng):
    """A basalt roof roller lying on the roof, with a socket in each end for
    the wooden handle pins."""
    rc = cfg["roller"]
    x, y = rc["at"]
    r, L = rc["diameter"] / 2, rc["length"]
    ang = math.radians(rc["angle_deg"])
    ax = np.array([math.cos(ang), math.sin(ang), 0.0])
    cz = top_at(x, y) + r - 0.01
    c = np.array([x, y, cz])
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=rc["sides"],
                          radius1=r, radius2=r, depth=L)
    for v in bm.verts:
        v.co.x *= 1 + rng.uniform(-0.03, 0.03)
        v.co.y *= 1 + rng.uniform(-0.03, 0.03)
    caps = [f for f in bm.faces if len(f.verts) == rc["sides"]]
    for f in caps:
        res = bmesh.ops.inset_individual(bm, faces=[f], thickness=r - rc["socket_radius"])
        f.normal_update()
        nrm = f.normal.copy()
        ext = bmesh.ops.extrude_discrete_faces(bm, faces=[f])["faces"][0]
        for v in ext.verts:
            v.co -= nrm * rc["socket_depth"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # Lay it on its side along ax.
    rot = np.array([[ax[0], -ax[1], 0], [ax[1], ax[0], 0], [0, 0, 1]]) @ \
        np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    rgb = _shade(cfg["colors"]["basalt"], 0.15, rng)
    idx = {}
    for v in bm.verts:
        idx[v.index] = m.vert(rot @ np.array(v.co) + c, rgb)
    for f in bm.faces:
        m.face([idx[v.index] for v in f.verts])
    bm.free()


def _hole_outline(R, cfg, rng, u, nrm, beams):
    """A ragged outline for the hole dug through room 1's roof. It runs
    along the beams (nrm), long enough for a stretcher, and is centred
    across them on the clearest gap between two beams near the middle of
    the room (or on params' centre), so a stretcher can be lowered
    lengthwise between the beams."""
    d = cfg["dug"]
    c = np.asarray(d["center"], float) if d.get("center") is not None else _centroid(R.inner)
    cu = c @ u
    gaps = [((p0 + p1) / 2, p1 - p0 - (d0 + d1) / 2)
            for (p0, d0), (p1, d1) in zip(beams, beams[1:])]
    near = [g for g in gaps if abs(g[0] - cu) <= d["gap_search"]] or gaps
    g, clear = max(near, key=lambda g: (round(g[1], 3), -abs(g[0] - cu)))
    c = c + u * (g - cu)
    R.dug_info = {"center": c, "clear_gap": clear}
    cx, cy = c
    rx, ry = d["size"][0] / 2, d["size"][1] / 2      # along, across the beams
    k_n = d["points"]
    # Torn-edge wobble in metres, smoothed so the edge is ragged, not spiky.
    raw = [rng.uniform(-1, 1) for _ in range(k_n)]
    wob = [(raw[k - 1] + 2 * raw[k] + raw[(k + 1) % k_n]) / 4 * d["ragged"] for k in range(k_n)]
    pts = []
    for k in range(k_n):
        a = 2 * math.pi * k / k_n
        c, s = math.cos(a), math.sin(a)
        # A squarish oval: torn along the reeds, roughly.
        e = 0.6
        a_, b_ = rx * np.sign(c) * abs(c) ** e, ry * np.sign(s) * abs(s) ** e
        r = math.hypot(a_, b_)
        a_, b_ = a_ * (1 + wob[k] / r), b_ * (1 + wob[k] / r)
        pts.append((cx + nrm[0] * a_ + u[0] * b_, cy + nrm[1] * a_ + u[1] * b_))
    return np.array(pts)


def heights(params):
    """The roof's z levels, from the wall top up."""
    cfg = params["roofs"]
    wall_top = params["walls_default"]["room_height"]
    beam_top = wall_top + cfg["beam_diameter"][1]
    reed_top = beam_top + 2 * cfg["reed_radius"][1]
    return {"wall_top": wall_top, "bed": wall_top - cfg["mud_bed_drop"],
            "beam_top": beam_top, "reed_top": reed_top,
            "mud_top": reed_top + cfg["mud_thickness"]}


def plan_roofs(params):
    cfg = dict(params["roofs"])
    cfg["_t"] = params["walls_default"]["thickness"]
    outlines = {r["id"]: _ccw(r["outline"]) for r in cfg["rooms"]}
    shared = _shared_flags(outlines, cfg["shared_tolerance"])
    roofs = {rid: Roof(rid, P, shared[rid], cfg, cfg["_t"]) for rid, P in outlines.items()}
    # The parapets' inner faces, house-wide: the crown is measured from them.
    cfg["_par_loops"] = _union_loops({rid: R.outer for rid, R in roofs.items()})
    segs = []
    for V, own in cfg["_par_loops"]:
        Q = _inner_loop(V, cfg["parapet_thickness"])
        segs += [(Q[j], Q[(j + 1) % len(Q)]) for j in range(len(Q))]
    cfg["_crown_segs"] = segs
    cfg["_doors"] = [(np.asarray(o["at"], float), o.get("width", params["doors"]["width"]))
                     for o in params["openings"] if o["kind"] == "door"]
    # Stairs: open the parapet where each arrives, and keep spouts from
    # draining onto the steps.
    from . import stairs
    mud_top = heights(params)["mud_top"]
    cfg["_parapet_gaps"] = []
    for st in params.get("stairs", []):
        g0, g1 = stairs.gap_segment(st, mud_top)
        cfg["_parapet_gaps"].append((g0, g1))
        foot, d, o, n, rise, tread = stairs.plan(st, mud_top)
        cfg["_doors"].append((foot + d * n * tread / 2, n * tread))
        cfg["_doors"].append(((g0 + g1) / 2, float(np.linalg.norm(g1 - g0))))
    return roofs, cfg


def _spout_spots(R, spec, cfg):
    """Where the spouts go: {edge index: [positions along the edge]}.
    Each outside edge long enough gets one spout per cfg['spout']['spacing']
    metres, longest edges first, up to cfg['spout']['per_roof']. A spout
    never drips onto a doorway or sits in a parapet corner. params can
    override with "spouts": [[edge, position], ...] on a room."""
    if spec.get("spouts") is not None:
        out = {}
        for i, t in spec["spouts"]:
            out.setdefault(i, []).append(t)
        return out
    sp = cfg["spout"]
    n = len(R.P)
    edges = sorted(((np.linalg.norm(R.P[(i + 1) % n] - R.P[i]), i)
                    for i in range(n) if not R.shared[i]), reverse=True)

    def clear(p):
        return all(np.linalg.norm(p - a) > w / 2 + sp["door_clear"] for a, w in cfg["_doors"])

    out, count = {}, 0
    for L, i in edges:
        if count >= sp["per_roof"] or (L < sp["min_edge"] and count):
            break
        a, b = R.P[i], R.P[(i + 1) % n]
        k = max(1, int(round(L / sp["spacing"])))
        lo = min(0.5, sp["corner_clear"] / L)
        for j in range(k):
            if count >= sp["per_roof"]:
                break
            want = (j + 0.5) / k
            # Slide along the edge to the nearest spot clear of doors.
            for t in sorted(np.linspace(lo, 1 - lo, 41), key=lambda t: abs(t - want)):
                if abs(t - want) > 0.5 / k:
                    break
                if clear(a + (b - a) * t):
                    out.setdefault(i, []).append(float(t))
                    count += 1
                    break
    return out


def build_roof(R, cfg, z, seed, spec, dug=False, clip=None, roller=False):
    """One room's roof as a single mesh. dug=True: reeds and mud torn open
    over cfg['dug'] (beams kept). clip=(origin, normal): keep only that side
    (for the cutaway render). Each roof draws from its own generator seeded
    from --seed and the room id, so the dug variant and the cutaway get
    exactly the same beams as the roof they stand in for."""
    m = _Mesh()
    R.spec = spec
    rng = random.Random(f"{seed}:{R.id}")
    m.mat = "timber"
    u, nrm, beams = _beams(m, R, cfg, z, rng, clip)
    if R.buried:
        print(f"[roofs] {R.id}: {R.buried} beam end(s) bedded in a slanted wall")
    hole = _hole_outline(R, cfg, random.Random(f"{seed}:{R.id}:dug"), u, nrm, beams) if dug else None
    m.mat = "reed"
    _reeds(m, R, cfg, z, rng, u, nrm, hole, clip)
    m.mat = "mud"
    top, V = _mud_slab(m, R, cfg, z, rng, hole, clip)
    _parapet(m, R, cfg, z, rng, _spout_spots(R, spec, cfg), seed, clip)
    m.mat = "basalt"
    if roller:
        def top_at(x, y):
            # Rest on the highest bit of mud under the roller's footprint.
            near = np.linalg.norm(V - (x, y), axis=1) < cfg["roller"]["length"] / 2
            return top[near].max() if near.any() else top[np.argmin(np.linalg.norm(V - (x, y), axis=1))]
        _roller(m, cfg, top_at, rng)
    return m


def build_roofs(params, collection, seed):
    """Every roof (one object each), plus room 1's hidden dug-through
    variant. Returns {name: object}."""
    roofs, cfg = plan_roofs(params)
    z = heights(params)
    out = {}
    for spec in cfg["rooms"]:
        R = roofs[spec["id"]]
        m = build_roof(R, cfg, z, seed, spec, roller=cfg["roller"]["roof"] == spec["id"])
        out[f"roof_{R.id}"] = m.to_object(f"roof_{R.id}", collection)
    d = cfg["dug"]
    spec = next(s for s in cfg["rooms"] if s["id"] == d["roof"])
    R = roofs[d["roof"]]
    obj = build_roof(R, cfg, z, seed, spec, dug=True).to_object(f"roof_{R.id}_dug", collection)
    obj.hide_render = obj.hide_viewport = True     # swapped in for the Mark 2:4 scene
    out[obj.name] = obj
    return out


def build_cutaway(params, collection, seed):
    """Room 1's roof cut on the section plane, for the cutaway render only."""
    roofs, cfg = plan_roofs(params)
    z = heights(params)
    c = cfg["cutaway"]
    spec = next(s for s in cfg["rooms"] if s["id"] == c["roof"])
    R = roofs[c["roof"]]
    return build_roof(R, cfg, z, seed, spec, clip=(c["origin"], c["normal"])).to_object(
        f"roof_{R.id}_cut", collection)
