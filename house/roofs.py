"""Stage 3: flat layered roofs (Mark 2:4).

Each roofed room gets one object, built bottom-up the way the evidence says:
  1. rough round log beams across the room's short direction, resting on the
     wall tops, their ends showing at the outer wall face;
  2. a layer of reeds laid across the beams;
  3. a rolled mud slab 0.2-0.3 m thick that also beds down onto the wall
     tops, crowned very slightly so rain runs off, with a slight sag;
  4. a low packed-mud parapet (Deut 22:8) on every edge that does not meet
     another roof, with a few basalt or clay spouts through it. Its outer
     face runs down over the slab's edge onto the top stones as one
     hand-laid mud skin, uneven, slumped and patched (D99).
The room under dug.roof also gets a hidden variant with a ragged hole dug through reeds and
mud (beams intact), one roof carries a basalt roof roller, and one has a
hatch with a ladder (hatch.py).

Rooms are given in params as wall-centreline outlines. An edge that another
room's outline also has is a shared wall: the roofs meet over its centreline
and it gets no parapet. Every size comes from params["roofs"].
"""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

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
        self.vn = {}                     # vertex -> normal its smooth faces must use
        self.wound = False               # faces added now already face outward ...
        self.fw = []                     # ... so to_object leaves these alone
        self.uv = {}                     # face -> its corners' UVs, for woven materials

    def vert(self, co, rgb):
        self.v.append(tuple(co))
        self.c.append((*rgb, 1.0))
        return len(self.v) - 1

    def face(self, idx, smooth=False, uv=None):
        if uv is not None:
            self.uv[len(self.f)] = dict(zip(idx, uv))
        self.f.append(tuple(idx))
        self.smooth.append(smooth)
        self.fm.append(self.mat)
        self.fw.append(self.wound)

    def to_object(self, name, collection):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, w in zip(bm.faces, self.fw) if not w])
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
        if self.uv:
            # By vertex, since recalculating normals may have turned a face round.
            uvs = np.zeros((len(mesh.loops), 2), np.float32)
            for i, at in self.uv.items():
                p = mesh.polygons[i]
                for li, v in zip(p.loop_indices, p.vertices):
                    uvs[li] = at[v]
            mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs.ravel())
        if self.vn:
            # Where two rooms' roofs meet, both use the same normal, so the
            # join does not show. A zero vector keeps Blender's own normal.
            ln = np.zeros((len(mesh.loops), 3))
            for p in mesh.polygons:
                if p.use_smooth:
                    for li, v in zip(p.loop_indices, p.vertices):
                        if v in self.vn:
                            ln[li] = self.vn[v]
            mesh.normals_split_custom_set(ln)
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


def tube(m, C, r, sides, rgb):
    """A round rod along the points C (k, 3); r is one radius or one each."""
    C = np.asarray(C, float)
    R_ = np.broadcast_to(r, len(C))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    loops = []
    for c, t, rr in zip(C, T, R_):
        s1 = np.cross(t, up)
        s1 /= np.linalg.norm(s1)
        s2 = np.cross(t, s1)
        up = np.cross(s1, t)                    # carried along, so it never twists
        loops.append([m.vert(c + (s1 * math.cos(a) + s2 * math.sin(a)) * rr, rgb)
                      for a in np.arange(sides) * 2 * math.pi / sides])
    for p, q in zip(loops, loops[1:]):
        for j in range(sides):
            j2 = (j + 1) % sides
            m.face((p[j], p[j2], q[j2], q[j]), True)
    m.face(loops[0][::-1])
    m.face(loops[-1])


def _log(m, a, b, D, ztop, cfg, rng, rgb, sag=None):
    """A roof beam from plan point a to b, its top level at ztop: a rough
    log a little thinner toward one end, not quite round, each end hacked
    off at its own slant with an axe (two facets meeting in a ridge). Its
    diameter stays between the lower limit of cfg['beam_diameter'] and D."""
    n, r_min = cfg["beam_sides"], cfg["beam_diameter"][0] / 2
    L = float(np.linalg.norm(b - a))
    d2 = (b - a) / L
    ax, side = np.array([*d2, 0.0]), np.array([-d2[1], d2[0], 0.0])
    rings = max(3, int(L / cfg["beam_ring_step"]) + 1)
    taper = rng.uniform(0, cfg["beam_taper"]) * rng.choice((-1, 1))
    ph = rng.uniform(0, 2 * math.pi)
    flat = [1 - rng.uniform(0, cfg["beam_radius_jitter"]) for _ in range(n)]   # its own cross-section
    cuts = [(math.tan(math.radians(rng.uniform(*cfg["beam_cut_deg"]))), rng.uniform(0, 2 * math.pi),
             rng.uniform(*cfg["beam_cut_ridge"]), rng.uniform(0, math.pi)) for _ in range(2)]
    bow = rng.uniform(*cfg["beam_bow"]) * rng.choice((-1, 1)) if "beam_bow" in cfg else 0.0
    loops = []
    for k in range(rings):
        t = k / (rings - 1)
        r = max(r_min, D / 2 * (1 - (taper * t if taper > 0 else -taper * (1 - t))))
        mid = 0 < k < rings - 1
        off = rng.uniform(-1, 1) * cfg["beam_wobble"] if mid else 0.0
        cen = np.array([*a, 0.0]) + ax * L * t + side * off
        cen[2] = ztop - r - (rng.uniform(0, 1) * cfg["beam_wobble"] if mid else 0.0)
        if bow:
            cen += side * bow * math.sin(math.pi * t)
        if sag is not None:
            cen[2] -= float(sag(cen[None, :2])[0])
        loop = []
        for j in range(n):
            ang = ph + 2 * math.pi * j / n
            c, s = math.cos(ang), math.sin(ang)
            rr = max(r_min, r * flat[j] * (1 - rng.uniform(0, 0.02)))
            along = 0.0
            if not mid:
                slope, sa, ridge, ra = cuts[0 if k == 0 else 1]
                # Slanted cut, and the rim falling back either side of a ridge.
                along = rr * (slope * math.cos(ang - sa)) - ridge * abs(math.sin(ang - ra))
                along *= -1 if k == 0 else 1
            loop.append(m.vert(cen + side * c * rr + np.array([0, 0, s * rr]) + ax * along, rgb))
        loops.append((loop, cen))
    for (l0, _), (l1, _) in zip(loops, loops[1:]):
        for j in range(n):
            j2 = (j + 1) % n
            m.face((l0[j], l0[j2], l1[j2], l1[j]), True)
    for k in (0, -1):
        loop, cen = loops[k]
        c = m.vert(cen, tuple(min(1.0, x * cfg["beam_cut_tone"]) for x in rgb))
        for j in range(n):
            m.face((loop[j], loop[(j + 1) % n], c))


# ------------------------------------------------------------- the roof

class Roof:
    """Geometry plan for one room's roof (all 2D work in world x, y)."""

    def __init__(self, rid, P, shared, cfg, t, halves=None):
        self.id, self.P, self.shared, self.cfg = rid, P, shared, cfg
        n = len(P)
        half = halves or [t / 2] * n          # from the centreline to the wall's face, per edge
        self.half = half
        self.d_out = [0.0 if shared[i] else half[i] for i in range(n)]
        self.outer_pairs = _offset_pairs(P, self.d_out)
        self.outer = _loop(self.outer_pairs)
        self.inner = _loop(_offset_pairs(P, [-h for h in half]))
        # The mud slab stops a little inside the wall face: the parapet's
        # mud skin covers its edge.
        self.slab = _loop(_offset_pairs(P, [0.0 if s else h - cfg["slab_inset"] for s, h in zip(shared, half)]))
        pt = cfg["parapet_thickness"]
        self.par_pairs = _offset_pairs(P, [h - pt if not s else 0.0 for s, h in zip(shared, half)])
        self.buried = 0                       # beam ends bedded in a slanted wall

    def edge_on_shared(self, p, tol=0.06):
        """Is the 2D point on (near) a shared wall's centreline?"""
        P, n = self.P, len(self.P)
        for i in range(n):
            if self.shared[i] and _dist(np.array([P[i], P[(i + 1) % n]]), p[None])[0] < tol:
                return True
        return False

    def sag(self, pts):
        """How far beams, reeds and the mud's underside hang down at each
        point: nothing at the walls, cfg['beam_sag'] well inside the room."""
        d = _dist(self.inner, pts) * _inside(self.inner, pts)
        t = np.clip(d / self.cfg["beam_sag_reach"], 0, 1)
        return self.cfg["beam_sag"] * t * t * (3 - 2 * t)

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
    outer, inner = R.slab, R.inner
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
    mvar = cfg.get("mud_variation", var)
    mend, tone = _mended(cfg, R.id, V, rng) if "remud" in cfg else (0.0, np.ones(len(V)))
    top = top + mend
    ti = [m.vert((x, y, h), _shade([c * k for c in col["mud"]], mvar, rng)) for (x, y), h, k in zip(V, top, tone)]
    hang = R.sag(V) if "beam_sag" in cfg else np.zeros(len(V))
    on_join = [(R.P[i], R.P[(i + 1) % len(R.P)]) for i in range(len(R.P)) if R.shared[i]]
    if on_join:                      # roofs meet here: level across the join
        for i in np.nonzero(_seg_dist(on_join, V) < 1e-4)[0]:
            m.vn[ti[i]] = (0.0, 0.0, 1.0)
            m.c[ti[i]] = (*col["mud"], 1.0)
    bot = {}

    def b(i, in_room):
        key = (i, in_room)
        if key not in bot:
            zb = z["reed_top"] - hang[i] if in_room else z["bed"]
            if not in_room and "bed_wander" in cfg:      # smeared over the top stones by hand, not cut off in a line
                x, y = V[i]
                zb += cfg["bed_wander"] * (0.6 * math.sin(x * 9.7 + y * 7.9) + 0.4 * math.sin(x * 23.1 - y * 26.3 + 1.7))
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


def _mended(cfg, rid, V, rng):
    """Where the roof has been mudded again: (how far each point stands
    proud, how much lighter or darker its mud is). Each patch has a crooked
    outline of its own and is smeared out into the old mud round it."""
    c = cfg["remud"]
    up, tone = np.zeros(len(V)), np.ones(len(V))
    for p in c["patches"]:
        if p["roof"] != rid:
            continue
        a = math.radians(p["angle_deg"])
        q = (V - np.array(p["at"])) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        th = np.arctan2(q[:, 1] / p["size"][1], q[:, 0] / p["size"][0])
        edge = 1.0
        for k, w in enumerate(c["ragged"], 2):
            edge = edge + w * np.sin(k * th + rng.uniform(0, 2 * math.pi))
        e = np.hypot(q[:, 0] / p["size"][0], q[:, 1] / p["size"][1]) / edge
        f = np.clip((1 - e) / c["feather"], 0, 1)
        f = f * f * (3 - 2 * f)
        up += f * p["raise"]
        tone *= 1 + f * (p["tone"] - 1)
    return up, tone


def _fan_beams(m, R, cfg, z, clip=None):
    """Beams for a room that is not square: they are shared out evenly along
    the two walls that carry them, so they fan gently instead of running out
    of the walls at a slant. spec['bearing'] = the two walls, each as corner
    numbers of the outline, both listed the same way round. Over a flight of
    steps the ends are cut back flush, so nothing sticks out at a climber."""
    sides = [R.P[ix] for ix in R.spec["bearing"]]
    rng = random.Random(f"{R.seed}:{R.id}:fan")
    runs = [np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]) for s in sides]
    mean = (runs[0][-1] + runs[1][-1]) / 2
    wall = max(R.half)

    def on(s, run, f):
        return np.array([np.interp(f * run[-1], run, s[:, k]) for k in (0, 1)])
    pos, stop = wall + rng.uniform(*cfg["beam_first"]), mean - wall - cfg["beam_first"][0]
    places = []
    while pos < stop:
        places.append(pos)
        pos += rng.uniform(*R.spec.get("beam_spacing", cfg["beam_spacing"]))
    col, R.beam_ends = cfg["colors"], []
    for i, pos in enumerate(places):
        a, b = (on(s, r, pos / mean) for s, r in zip(sides, runs))
        u = (b - a) / np.linalg.norm(b - a)
        ins = max(_clip_line(R.inner, a, u), key=lambda iv: iv[1] - iv[0])
        t0, t1 = next(iv for iv in _clip_line(R.outer, a, u) if iv[0] <= ins[0] + 1e-6 and iv[1] >= ins[1] - 1e-6)
        lr = random.Random(f"{R.seed}:{R.id}:log{i}")
        ends = []
        for t, sgn in ((t0, -1), (t1, 1)):
            p = a + u * t
            if R.edge_on_shared(p):
                t -= sgn * cfg["beam_end_shared_inset"]
            elif any(_dist(np.array([R.P[k], R.P[(k + 1) % len(R.P)]]), p[None])[0] < max(R.half) + 0.06 for k in R.spec.get("blind", ())):
                t -= sgn * lr.uniform(*cfg["beam_blind"])            # a neighbour's wall stands against this one
            elif any(-0.2 < (p - f) @ d < L + 0.2 and abs((p - f) @ o) < 0.3 for f, d, o, L in cfg["_flights"]):
                t -= sgn * lr.uniform(*cfg["beam_flush"])
            else:
                t += sgn * lr.uniform(*cfg["beam_proud"])
            ends.append(a + u * t)
        D = lr.uniform(*cfg["beam_diameter"])
        rgb = _shade(col["timber"], col["variation"], lr)
        R.beam_ends.append((*ends, D))
        if clip is None or ((ends[0] + ends[1]) / 2 - clip[0]) @ np.asarray(clip[1]) >= 0:
            _log(m, *ends, D, z["beam_top"], cfg, lr, rgb, R.sag if "beam_sag" in cfg else None)
    return (*R.beam_axes(), [])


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
            rgb = _shade(col["timber"], col["variation"], rng)
            a, b = p0 + nrm * ends[0], p0 + nrm * ends[1]
            # The log's shape has its own generator, so it can change without
            # moving any beam. The main one skips the numbers the shape used
            # to take, which keeps the beam spacing of every earlier build
            # (the gap for the stretcher, D42).
            rings = max(2, int(np.linalg.norm(b - a) / cfg["beam_ring_step"]) + 1)
            for _ in range(1 + rings + 2 * (rings - 2)):
                rng.random()
            lr = random.Random(f"{R.seed}:{R.id}:log{len(out)}")
            skew = cfg["beam_skew"]
            a, b = a + u * lr.uniform(-skew, skew), b + u * lr.uniform(-skew, skew)
            if clip is None or ((a + b) / 2 - clip[0]) @ np.asarray(clip[1]) >= 0:
                _log(m, a, b, D, z["beam_top"], cfg, lr, rgb)
            out.append((pos, D))
        pos += rng.uniform(*R.spec.get("beam_spacing", cfg["beam_spacing"]))
    return u, nrm, out


def _reeds(m, R, cfg, z, rng, u, nrm, hole=None, clip=None, torn_by=None):
    """Reeds laid side by side across the beams, ends tucked into the wall
    tops. Around a dug hole they end raggedly, up to torn_by (a range) into
    it; at the hatch they are cut off at its frame."""
    bed = _loop(_offset_pairs(R.P, [-h + cfg["reed_into_wall"] for h in R.half]))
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
                torn.append((h0 + rng.uniform(*torn_by),
                             h1 - rng.uniform(*torn_by)))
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
            if "beam_sag" in cfg:               # it lies along the sagging beams
                k = max(2, int(math.ceil((t1 - t0) / cfg["reed_ring_step"])) + 1)
                C = a + (b - a) * np.linspace(0, 1, k)[:, None]
                tube(m, np.column_stack([C, zc - R.sag(C)]), r, cfg["reed_sides"],
                     _shade(col["reed"], col["variation"], rng))
                continue
            _prism(m, (*a, zc), (*b, zc), r, cfg["reed_sides"],
                   _shade(col["reed"], col["variation"], rng), rng, rings=2, smooth=True)
        pos += 2 * r + rng.uniform(*cfg["reed_gap"])


def _union_loops(polys, min_edge, tol=1e-5):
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
            # Two rooms work out the corner they share each from its own walls,
            # so their points can differ by a fraction of a millimetre.
            cand = [j for j in np.argsort(dists) if dists[j] < 2e-3 and not used[j]]
            if not cand:
                if np.linalg.norm(pieces[k][1] - V[0]) > 2e-3:
                    raise ValueError(f"the roofs' outline breaks off at {pieces[k][1].round(3)} ({own[-1]})")
                break
            k = cand[0]
        # Rooms whose outer corners miss each other by a hair leave an edge
        # far shorter than the wall is thick, pointing anywhere: drop it.
        k = len(V)
        good = [j for j in range(k) if np.linalg.norm(V[(j + 1) % k] - V[j]) > min_edge]
        if len(good) >= 3:
            loops.append((np.array([V[j] for j in good]), [own[j] for j in good]))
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


def _pnoise(rng):
    """Smooth random field over space (Perlin), about [-1, 1], as
    f(point, wavelength)."""
    off = Vector([rng.uniform(-500, 500) for _ in range(3)])

    def f(p, wl):
        return max(-1.0, min(1.0, 2.0 * noise.noise(Vector(p) / wl + off)))
    return f


class _Skin:
    """How the hand-laid mud of the parapet and the band below it wanders:
    height, thickness, lumps, the ragged hem on the top stones, slumps, and
    patches (some freshly mended and proud, some worn hollow). Everything is
    a function of the place alone, never of the room, so two rooms' lengths
    of parapet meet without a step."""

    def __init__(self, cfg, z, seed):
        self.cfg, self.z = cfg, z
        rng = random.Random(f"{seed}:parapet")
        self.n_h, self.n_t, self.n_f, self.n_b, self.n_c = (_pnoise(rng) for _ in range(5))
        self.slumps, self.patches = [], []
        sl, pa = cfg["slumps"], cfg["patches"]
        T = cfg["parapet_thickness"]
        for V, _ in cfg["_par_loops"]:
            Q = _inner_loop(V, T)
            for face in (V, Q):
                E = [(face[j], face[(j + 1) % len(face)]) for j in range(len(face))]
                ends = np.cumsum([np.linalg.norm(b - a) for a, b in E])

                def at(d):
                    j = int(np.searchsorted(ends, d % ends[-1], side="right")) % len(E)
                    a, b = E[j]
                    t = 1 - (ends[j] - d % ends[-1]) / max(np.linalg.norm(b - a), 1e-9)
                    return a + (b - a) * t

                if face is V:
                    d = rng.uniform(0, sl["spacing"][1])
                    while d < ends[-1]:
                        self.slumps.append((at(d), rng.uniform(*sl["width"]), rng.uniform(*sl["depth"])))
                        d += rng.uniform(*sl["spacing"])
                d = rng.uniform(0, pa["spacing"][1])
                while d < ends[-1]:
                    worn = rng.random() < pa["worn_share"]
                    zc = (z["bed"] if face is V else z["mud_top"]) + rng.uniform(*pa["z"])
                    self.patches.append((np.array([*at(d), zc]), rng.uniform(*pa["length"]), rng.uniform(*pa["height"]),
                                         -rng.uniform(*pa["worn_depth"]) if worn else rng.uniform(*pa["raise"]),
                                         pa["worn_tone"] if worn else pa["tone"]))
                    d += rng.uniform(*pa["spacing"])

    def slump(self, p):
        """(share of a slump 0..1, how far the top has sunk) at a plan point."""
        g = [(math.exp(-((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2) / w ** 2), d) for c, w, d in self.slumps]
        return max((x for x, _ in g), default=0.0), max((x * d for x, d in g), default=0.0)

    def height(self, p, sunk):
        """Parapet height above the roof mud."""
        cfg = self.cfg
        h = cfg["parapet_height"] + sum(a * self.n_h((p[0], p[1], 7.0 * i), wl)
                                        for i, (a, wl) in enumerate(cfg["parapet_waves"])) - sunk
        # Hand-made, but never below what the law asks: high and low spots
        # ease off towards the limits, so none ends in a dead level stretch.
        lo, hi = cfg["parapet_limits"]
        return (lo + hi) / 2 + (hi - lo) / 2 * math.tanh((h - (lo + hi) / 2) / ((hi - lo) / 2))

    def hem(self, p):
        """How far the mud hangs below the wall top, over the top stones."""
        lo, hi = self.cfg["hem"]["hang"]
        k = sum(a * self.n_b((p[0], p[1], 7.0 * i), wl) for i, (a, wl) in enumerate(self.cfg["hem"]["waves"]))
        return lo + (hi - lo) * min(1.0, max(0.0, 0.5 + 0.5 * k))

    def _patch(self, q):
        out = tone = 0.0
        for c, rx, rz, d, tn in self.patches:
            e = ((q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2) / rx ** 2 + ((q[2] - c[2]) / rz) ** 2
            if e < 1.0:
                k = min(1.0, (1 - e) * 2.0)
                k = k * k * (3 - 2 * k)
                out, tone = out + d * k, tone + tn * k
        return out, tone

    def face(self, q):
        """(how far a point of a face stands proud, its tone) at q = (x, y, z)."""
        d = self.cfg["face_proud"] + sum(a * self.n_f((q[0], q[1], q[2] + 7.0 * i), wl)
                                         for i, (a, wl) in enumerate(self.cfg["face_lumps"]))
        pd, tone = self._patch(q)
        return d + pd, 1 + tone + self.cfg["face_mottle"] * self.n_c(q, 0.8)

    def thick(self, p):
        a, wl = self.cfg["thick_wave"]
        return a * self.n_t((p[0], p[1], 0.0), wl)


def _stations(cfg):
    """The parapet as one run of cross-sections round each loop of
    cfg['_par_loops'], made once for the whole house. Per loop: a list of
    stations {po, pi: outer and inner plan points, n: which way is in, dlt: how much the section
    shrinks (rounded ends at the stair), kind: 'full' or 'sill' (down to the
    roof mud, at the stair), own: the room that builds the stretch from here
    to the next station, seg: that stretch, 'full', 'spout', 'sill' or None
    for a break}. Corners are rounded in plan: outer and inner faces each
    follow an arc of their own radius, sections fanning round between."""
    if "_par_stations" in cfg:
        return cfg["_par_stations"]
    out = _loop_stations(cfg, cfg["_par_loops"], cfg.get("_parapet_gaps", []), [])
    if cfg.get("_guards"):
        # A guard round a stair's landing: the parapet runs on round it, as
        # if the landing were part of the roof, and only the climber's side
        # is left open. The roof mud over the wall stays as it was.
        sills = []
        for st in out:
            for i, s in enumerate(st):
                if s["seg"] == "sill":
                    if st[i - 1]["seg"] != "sill":
                        sills.append([])
                    sills[-1].append(s)
                    if st[(i + 1) % len(st)]["seg"] != "sill":
                        sills[-1].append({**st[(i + 1) % len(st)], "kind": "sill", "seg": None, "dlt": 0.0})
        shut = [g["gap"] for g in cfg["_guards"]]
        out = _loop_stations(cfg, cfg["_guard_loops"], [g for g in cfg["_parapet_gaps"] if not any(g is x for x in shut)],
                             [g["way"] for g in cfg["_guards"]]) + sills
    cfg["_par_stations"] = out
    return out


def _blunt(cfg, th):
    """A guard's end seen from above, a blunt half oval: at the angle th
    (0 the side, 90 degrees the tip), how far on and how far in it is."""
    e = 2 / cfg["guard_end"]["blunt"]
    return cfg["guard_end"]["depth"] * math.sin(th) ** e, cfg["guard_end"]["half"] * (1 - math.cos(th) ** e)


_TURN = math.radians(45)        # the parapet's own sections go this far round a guard's end; rings do the rest


def _loop_stations(cfg, loops, gaps, ways):
    """See _stations. gaps: where stairs arrive; ways: (p, q, c), whole edges
    left out, with the parapet cut off square on both sides of them. c is
    the end at the guard's corner: it is rounded off over its full height
    ('soft': how far round) and closed by a bulge ('dome': which way)."""
    T, sp, Kc = cfg["parapet_thickness"], cfg["spout"], cfg["parapet_corner_steps"]
    rc_o, rc_i = cfg["parapet_corner_round"]       # outer, inner face
    re_, K = cfg["parapet_end_round"], cfg["parapet_round_steps"]
    out = []
    for V, own in loops:
        Q = _inner_loop(V, T)
        k = len(V)
        E = []
        skip = [any(np.linalg.norm(V[j] - p) < 0.05 and np.linalg.norm(V[(j + 1) % k] - q) < 0.05 for w in ways for p, q in (w[:2], w[1::-1]))
                for j in range(k)]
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
            for p, q in gaps:
                tp, tq = ((p - oa) @ u) / L, ((q - oa) @ u) / L
                off = max(abs((r - oa) @ nin) for r in (p, q))
                g0, g1 = max(0.0, min(tp, tq)), min(1.0, max(tp, tq))
                if off < cfg["_t"] and (g1 - g0) * L > re_:
                    stair.append((g0, g1))
            E.append((oa, e, L, u, nin, [(0.0, 1.0)] if skip[j] else sorted(stair)))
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
            wide = "parapet_bend_round" in cfg and abs(th) < math.radians(45)       # a bend, not a corner
            ro, ri = rc_o, rc_i
            if wide:                                # as wide a curve as a stair's gap beside it leaves room for
                free = min([(1 - g1) * A[2] for _, g1 in A[5]] + [g0 * B[2] for g0, _ in B[5]] + [1e9]) - re_ - 0.05
                ro = ri = max(rc_o, min(cfg["parapet_bend_round"], free / math.tan(abs(th) / 2)))
            neck = cfg.get("necks")                 # where two roofs meet in a narrow place: more room to walk through
            if neck and sg < 0 and any(np.linalg.norm(V[j] - np.array(p)) < 0.6 for p in neck["at"]):
                ri = neck["round"]
            for d, rc in ((0.0, ro), (T, ri)):
                C = V[j] + mv * (d + sg * rc)
                arcs.append([C - sg * rc * np.array([na[0] * math.cos(th * i / Kc) - na[1] * math.sin(th * i / Kc),
                                                     na[0] * math.sin(th * i / Kc) + na[1] * math.cos(th * i / Kc)])
                             for i in range(Kc + 1)])
            ta = ((arcs[0][0] - A[0]) @ ua) / A[2]
            tb = ((arcs[0][-1] - V[j]) @ ub) / B[2]
            if 0.5 < ta < 1 and 0 < tb < 0.5:
                rot = [np.array([na[0] * math.cos(th * i / Kc) - na[1] * math.sin(th * i / Kc),
                                 na[0] * math.sin(th * i / Kc) + na[1] * math.cos(th * i / Kc)]) for i in range(Kc)]
                corners[j] = (arcs, ta, tb, rot)
        st = []
        real = [j for j in range(k) if E[j] is not None]
        for n_, j in enumerate(real):
            oa, e, L, u, nin, stair = E[j]
            j1, nxt, prv = (j + 1) % k, E[real[(n_ + 1) % len(real)]], E[real[n_ - 1]]
            if skip[j]:
                continue
            sq_lo, sq_hi = skip[real[n_ - 1]], skip[real[(n_ + 1) % len(real)]]
            soft_lo, soft_hi = (sq and any(np.linalg.norm(x - w[2]) < 0.05 for w in ways) for sq, x in ((sq_lo, oa), (sq_hi, oa + e)))
            t_lo = corners[j][2] if j in corners else 0.0
            t_hi = corners[j1][1] if j1 in corners else 1.0
            i_lo = corners[j][0][1][-1] if j in corners else Q[j]
            i_hi = corners[j1][0][1][0] if j1 in corners else Q[j1]
            i_lo, i_hi = oa + nin * T if sq_lo else i_lo, oa + e + nin * T if sq_hi else i_hi
            # The inner face is shorter or longer than the outer at a corner:
            # the sections slant to make that up over a short reach, spread
            # evenly so none bunch up, and stand square to the wall beyond.
            sk_lo, sk_hi = (i_lo - oa) @ u - t_lo * L, (i_hi - oa) @ u - t_hi * L
            reach = min(cfg["parapet_corner_reach"], (t_hi - t_lo) * L)

            def add(t, dlt, kind, seg):
                po = oa + e * t
                if abs(t - t_lo) < 1e-9:
                    pi = i_lo
                elif abs(t - t_hi) < 1e-9:
                    pi = i_hi
                else:
                    pi = po + nin * T + u * (sk_lo * max(0.0, 1 - (t - t_lo) * L / reach)
                                             + sk_hi * max(0.0, 1 - (t_hi - t) * L / reach))
                nn = nin
                if t < 1e-9 and not sq_lo:         # a joint left square: between the two walls
                    nn = (nin + prv[4]) / np.linalg.norm(nin + prv[4])
                st.append({"po": po, "pi": pi, "n": nn, "dlt": dlt, "kind": kind, "own": own[j], "seg": seg})
            if j in corners:
                (ao, ai), rot = corners[j][0], corners[j][3]
                st += [{"po": ao[i], "pi": ai[i], "n": rot[i], "dlt": 0.0, "kind": "full", "own": own[j], "seg": "full"}
                       for i in range(Kc)]
            g = sp["width"] / 2 / L
            here = []
            for c in cfg["_spouts"][own[j]]:
                t = ((c - oa) @ u) / L
                if t_lo < t < t_hi and abs((c - oa) @ nin) < cfg["_t"] + 0.1:
                    here.append((t - g, t + g))
            step = cfg["parapet_step"] / L
            runs = [(a, b, "full") for a, b in _subtract([(t_lo, t_hi)], stair)] + \
                   [(max(a, t_lo), min(b, t_hi), "sill") for a, b in stair]
            # Is this edge's end open, because the next one starts (or the
            # last one ended) with the stair's gap?
            open_hi = any(g0 < 1e-6 for g0, _ in nxt[5])
            open_lo = any(g1 > 1 - 1e-6 for _, g1 in prv[5])
            tip = cfg["guard_end"]["depth"] - _blunt(cfg, _TURN)[0] if soft_lo or soft_hi else 0.0
            for s0, s1, kind in sorted(runs):
                at_lo, at_hi = soft_lo and s0 < 1e-9, soft_hi and s1 > 1 - 1e-9
                s0, s1 = s0 + at_lo * tip / L, s1 - at_hi * tip / L
                last = abs(s1 - t_hi) < 1e-9
                ends = [(s0, 1, s0 > t_lo + 1e-9 or open_lo), (s1, -1, not last or open_hi)]
                ts = {s0, s1, *np.arange(math.ceil(s0 / step) * step, s1, step)}
                fixed, shrink, soft = {s0, s1}, {}, {}
                if kind == "full":
                    for g0, g1 in here:
                        fixed |= {g0, g1}
                    for end_t, inward, is_open in ends:
                        if (at_lo and end_t == s0) or (at_hi and end_t == s1):
                            for kk in range(K + 1):
                                on, dlt = _blunt(cfg, _TURN * kk / K)
                                tt = end_t + inward * (_blunt(cfg, _TURN)[0] - on) / L if kk < K else end_t
                                shrink[tt], soft[tt] = dlt, kk / K
                            continue
                        for kk in range(K + 1) if is_open else ():
                            # Ends left open at a stair are rounded off by hand.
                            ph = math.pi / 2 * kk / K
                            tt = end_t + inward * re_ * (1 - math.cos(ph)) / L
                            shrink[tt] = re_ * (1 - math.sin(ph))
                fixed |= set(shrink)
                near = 0.25 * step              # no slivers beside a fixed section
                ts = sorted(fixed | {t for t in ts if all(abs(t - f_) > near for f_ in fixed)})
                for i, t in enumerate(ts):
                    end = i == len(ts) - 1
                    if end and last and not open_hi and kind == "full":
                        break                   # the next edge starts with this section
                    seg = None if end else kind
                    if seg == "full" and any(g0 - 1e-9 <= t < g1 - 1e-9 for g0, g1 in here):
                        seg = "spout"
                    add(t, shrink.get(t, 0.0), kind, seg)
                    if t in soft:
                        st[-1]["soft"] = soft[t]
                        if soft[t] == 1:
                            st[-1]["dome"] = u if t == s1 else -u
        out.append(st)
    return out


def _parapet(m, R, cfg, z, seed, clip=None):
    """Packed-mud parapet along the outline of the whole roofed house (see
    _union_loops), so where two roofs meet the parapet runs on round the
    corner as one band instead of two overlapping ends. This room builds
    the stretches that lie along its own walls. The section is moulded by
    hand: the outer face rises in one piece from a ragged hem bedded on the
    top stones, past the mud slab's edge, to a flat top with rounded edges;
    battered sides, a small cove where the inner face meets the roof,
    corners rounded in plan. _Skin makes it wander, slump and bulge. Holes
    are left in it for the spouts, and it is open down to the roof mud where
    a stair arrives."""
    col = cfg["colors"]
    sp = cfg["spout"]
    T = cfg["parapet_thickness"]
    mt, sink, hem = z["mud_top"], cfg["parapet_sink"], cfg["hem"]
    bt, k = cfg["parapet_batter"], cfg["parapet_round_steps"]
    if "_skin" not in cfg:                         # one for the house, and its sections kept:
        cfg["_skin"], cfg["_rings"] = _Skin(cfg, z, seed), {}      # neighbours look at each other's
    skin, rings = cfg["_skin"], cfg["_rings"]
    sp_bed = mt - sp["height"] + sp["groove_depth"] * 0.5 + sp["bed"]   # mud under a spout
    sp_top = mt - sink + sp["gap_height"]                               # and the lip over it
    rows = [max(1, int(math.ceil(h / cfg["face_step"])))
            for h in (sp_bed - z["bed"], sp_top - sp_bed, mt + cfg["parapet_height"] - sp_top)]
    # Where the rows of a full section are (see section()).
    q_bed = 2 + rows[0]
    q_top = q_bed + rows[1]
    q_in = q_top + rows[2] + 2 * k + 2 + rows[2]
    q_cove = q_in + 3                              # the cove's end, sunk in the roof mud
    q_foot = q_cove + 1

    def section(po, dlt, kind, soft=0.0):
        """The closed section at po as (a, z, hidden): a = 0 at the wall
        face, T at the inner face, from the outer hem up, over and down."""
        g, sunk = skin.slump(po)
        top = mt + skin.height(po, sunk) - dlt
        r = min(cfg["parapet_round"] + cfg["slumps"]["round"] * g, (T - 2 * bt - 2 * dlt) / 2 - 1e-3)

        def lean(zz):
            return bt * max(0.0, (zz - mt) / (top - mt)) + dlt * (1.0 if soft else min(1.0, max(0.0, (zz - mt) / 0.05)))
        zb = z["wall_top"] - skin.hem(po)
        # A guard's end is rounded all the way down, and comes to lie on the
        # stones beside the last step.
        low, foot = dlt if soft else 0.0, hem["foot"]
        if soft:
            zb += soft * cfg["guard_end"]["lift"]
            foot += soft * (T - low - foot)
        pts = [(hem["tuck"] + low, zb, False), (hem["tuck"] * 0.3 + low, zb + hem["feather"] * 0.35, False)]
        if kind == "sill":
            zt = mt + cfg["sill_lift"]
            pts += [(0.0, zz, False) for zz in np.linspace(zb + hem["feather"], zt, rows[0] + 2)]
            return pts + [(hem["foot"], zt - 0.004, True), (hem["foot"], zb, True)]
        zs = [*np.linspace(zb + hem["feather"], sp_bed, rows[0] + 1),
              *np.linspace(sp_bed, sp_top, rows[1] + 1)[1:], *np.linspace(sp_top, top - r, rows[2] + 1)[1:]]
        pts += [(lean(zz), zz, False) for zz in zs]
        for c, th0, th1 in ((lean(top) + r, math.pi, math.pi / 2), (T - lean(top) - r, math.pi / 2, 0.0)):
            for i in range(k + 1):
                if i == 0 and th0 == math.pi:
                    continue                        # the face already ends there
                th = th0 + (th1 - th0) * i / k
                pts.append((c + r * math.cos(th), top - r + r * math.sin(th), False))
            if th0 == math.pi:                      # a point on the flat top
                pts.append((T / 2, top, False))
        cw, ch = cfg["parapet_cove"]
        s = 1.0 if dlt == 0 else 0.3                # hardly any cove round an open end
        pts += [(T - lean(zz), zz, False) for zz in np.linspace(top - r, sp_top, rows[2] + 1)[1:]]
        return pts + [(T - lean(mt + ch), mt + ch, False), (T + cw * 0.3 * s - low, mt + ch * 0.35, False),
                      (T + cw * s - low, mt - sink, False), (foot, mt - 0.06, True), (foot, zb, True)]

    def ring(li, i):
        """(points, tones, flat section) of station i of loop li."""
        key = (li, i)
        if key in rings:
            return rings[key]
        st = loops[li][i]
        po, across = st["po"], st["pi"] - st["po"]
        dl = st["n"]
        thick = skin.thick(st["pi"])
        P, C, flat = [], [], []
        for a, zz, hidden in section(po, st["dlt"], st["kind"], st.get("soft", 0.0)):
            f = a / T
            p = po + across * f
            tone = 1.0
            if not hidden:
                fo = min(1.0, max(0.0, f))
                d, tone = skin.face((p[0], p[1], zz))
                if st["kind"] == "sill":
                    d = min(d, 0.0)                 # keep off the stair's top step
                # Proud of the outer face outward, of the inner face inward.
                p = p - dl * (d * (1 - fo) - (d - cfg["face_proud"] + thick) * fo)
                if zz > mt + 0.3:                   # the top is not dead level across
                    zz += cfg["top_lump"] * skin.n_f((p[0], p[1], 50.0), 0.35)
            P.append((p[0], p[1], zz))
            C.append(tuple(min(1.0, x * tone) for x in col["parapet"]))
            flat.append(Vector((a, zz, 0.0)))
        rings[key] = (np.array(P), C, flat)
        return rings[key]

    def fill(idx, flat, st, ahead, smooth=False):
        """A flat face through points of the section at st, cut into
        triangles (it is not convex), facing on along the parapet or back."""
        across = st["pi"] - st["po"]
        along = np.array([across[1], -across[0], 0.0]) * (1 if ahead else -1)
        for t in tessellate_polygon([flat]):
            a, b, c = (np.array(m.v[idx[q]]) for q in t)
            m.face([idx[q] for q in (t if np.cross(b - a, c - a) @ along > 0 else t[::-1])], smooth)

    def dome(idx, flat, st, ahead):
        """Close a guard's end with a hand-smoothed bulge instead of a flat
        face: rings that draw in towards the section's middle."""
        P, F = np.array([m.v[i] for i in idx]), np.array([tuple(f) for f in flat])
        mid = (F[:, 0].min() + F[:, 0].max()) / 2
        half = (F[:, 0].max() - F[:, 0].min()) / 2
        G = np.column_stack([np.full(len(F), mid), np.clip(F[:, 1], F[:, 1].min() + half, F[:, 1].max() - half), np.zeros(len(F))])
        ac = (st["pi"] - st["po"]) / T
        out, n = np.array([*st["dome"], 0.0]), cfg["guard_end"]["rings"]
        prev = idx
        for i in range(1, n + 1):
            on, dlt = _blunt(cfg, _TURN + (math.pi / 2 - _TURN) * i / (n + 0.1))
            D = (G - F) * (dlt - _blunt(cfg, _TURN)[1]) / (cfg["guard_end"]["half"] - _blunt(cfg, _TURN)[1])
            Q = P + np.column_stack([D[:, :1] * ac, D[:, 1]]) + out * (on - _blunt(cfg, _TURN)[0])
            for q in Q:
                q += out * cfg["guard_end"]["uneven"] * skin.n_f((q[0], q[1], q[2] + 9.0), 0.22) * i / n
            cur = [m.vert(tuple(q), m.c[j][:3]) for q, j in zip(Q, idx)]
            for q in range(len(cur)):
                q2, (a, b) = (q + 1) % len(cur), (prev, cur) if ahead else (cur, prev)
                m.face((a[q], b[q], b[q2], a[q2]), smooth=True)
            prev = cur
        fill(prev, [Vector(f) for f in F + D], st, ahead, True)

    # An open strip (the next room carries on from its end) has no inside to
    # tell its outside by, so every face here is wound to face out.
    m.wound = True
    loops = _stations(cfg)
    for li, st in enumerate(loops):
        n = len(st)
        keep = [True] * n
        if clip is not None:
            o, cn = np.asarray(clip[0], float), np.asarray(clip[1], float)
            keep = [((x["po"] + x["pi"]) / 2 - o) @ cn >= 0 for x in st]

        def seg(i):
            """The stretch from station i on, as far as this room goes."""
            i %= n
            return st[i]["seg"] if st[i]["own"] == R.id and keep[i] and keep[(i + 1) % n] else None
        vid = {}

        def verts(i):
            i %= n
            if i not in vid:
                P, C, _ = ring(li, i)
                vid[i] = [m.vert(p, c) for p, c in zip(P, C)]
                before, after = st[i - 1], st[i]
                if before["own"] != after["own"] and before["seg"] and after["seg"]:
                    # The next room carries on from here: a normal from
                    # both sides of the join.
                    P0, P1 = ring(li, (i - 1) % n)[0], ring(li, (i + 1) % n)[0]
                    if len(P0) == len(P1) == len(P):
                        nn = np.cross(P1 - P0, np.roll(P, -1, 0) - np.roll(P, 1, 0))
                        nn /= np.linalg.norm(nn, axis=1)[:, None]
                        m.vn.update(zip(vid[i], map(tuple, nn)))
            return vid[i]
        for i in range(n):
            sg = seg(i)
            if sg is None:
                continue
            r0, r1 = verts(i), verts(i + 1)
            M = len(r0)
            open_rows = (*range(q_bed, q_top), *range(q_in, q_foot)) if sg == "spout" else ()
            for q in range(M):
                if q not in open_rows:
                    q2 = (q + 1) % M
                    m.face((r0[q], r1[q], r1[q2], r0[q2]), smooth=True)
            if sg == "spout":                       # roof and floor of the hole
                m.face((r0[q_top], r0[q_in], r1[q_in], r1[q_top]))
                m.face((r0[q_foot], r0[q_bed], r1[q_bed], r1[q_foot]))
            for at, other in ((i, seg(i - 1)), (i + 1, seg(i + 1))):
                idx, flat = verts(at), ring(li, at % n)[2]
                if sg == "spout" and other != "spout":          # its sides
                    side = [*range(q_bed, q_top + 1), *range(q_in, q_foot + 1)]
                    fill([idx[q] for q in side], [flat[q] for q in side], st[at % n], at == i)
                # Close the ends at the stair and on a cutaway; where the
                # next room carries on there is nothing to close.
                joins = (st[at % n] if at > i else st[i - 1])["seg"] and keep[(at + 1) % n if at > i else i - 1]
                if other is None and not joins:
                    (dome if "dome" in st[at % n] else fill)(idx, flat, st[at % n], at != i)
    m.wound = False
    if clip is None:
        sp_rng = random.Random(f"{seed}:{R.id}:spouts")
        for c in cfg["_spouts"][R.id]:
            # Through the parapet, square to the outline's nearest edge.
            best = min(((_seg_dist([(V[j], V[(j + 1) % len(V)])], c)[0], tuple(V[j]), tuple(V[(j + 1) % len(V)]))
                        for V, own in cfg["_par_loops"] for j in range(len(V))
                        if own[j] == R.id and np.linalg.norm(V[(j + 1) % len(V)] - V[j]) > 1e-4), key=lambda x: x[0])
            a, b = np.array(best[1]), np.array(best[2])
            u = (b - a) / np.linalg.norm(b - a)
            po = a + u * ((c - a) @ u)
            _spout(m, po, po + np.array([-u[1], u[0]]) * T, cfg, z, sp_rng)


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
        for q in ((0, 5, 6, 7), (0, 1, 4, 5), (1, 2, 3, 4)):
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
    rgb = _shade([q * rc.get("tone", 1.0) for q in cfg["colors"]["basalt"]], 0.15, rng)
    idx = {}
    for v in bm.verts:
        idx[v.index] = m.vert(rot @ np.array(v.co) + c, rgb)
    for f in bm.faces:
        m.face([idx[v.index] for v in f.verts], rc.get("round", False) and abs(f.normal.z) < 0.5)
    bm.free()


def _hole_outline(R, cfg, rng, u, nrm, beams):
    """A ragged outline for the hole dug through the roof. It runs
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


def _wall_half(params, p):
    """Half the thickness of the wall whose centreline runs through p."""
    def off(w):
        return _seg_dist([(np.array(w["a"], float), np.array(w["b"], float))], p[None])[0]
    w = min([*params["walls"], *params.get("front_beams", [])], key=off)
    if off(w) > params["roofs"]["shared_tolerance"]:
        raise ValueError(f"no wall under the roof edge at {p.round(2)}")
    return w.get("thickness", params["walls_default"]["thickness"]) / 2


def plan_roofs(params):
    cfg = dict(params["roofs"])
    cfg["_t"] = params["walls_default"]["thickness"]
    outlines = {r["id"]: _ccw(r["outline"]) for r in cfg["rooms"]}
    shared = _shared_flags(outlines, cfg["shared_tolerance"])
    halves = {}
    if params.get("joints") == "mitred":        # walls of different thickness: each edge its own
        for rid, P in outlines.items():
            halves[rid] = [_wall_half(params, (P[i] + P[(i + 1) % len(P)]) / 2) for i in range(len(P))]
    roofs = {rid: Roof(rid, P, shared[rid], cfg, cfg["_t"], halves.get(rid)) for rid, P in outlines.items()}
    # The parapets' inner faces, house-wide: the crown is measured from them.
    cfg["_par_loops"] = _union_loops({rid: R.outer for rid, R in roofs.items()}, cfg["outline_min_edge"])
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
    cfg["_parapet_gaps"], cfg["_flights"] = [], []
    for st in params.get("stairs", []):
        g0, g1 = stairs.gap_segment(st, mud_top)
        if not st.get("to_level"):               # (else it ends on the yard of the level above)
            cfg["_parapet_gaps"].append((g0, g1))
        foot, d, o, n, rise, tread = stairs.plan(st, mud_top)
        cfg["_doors"].append((foot + d * n * tread / 2, n * tread))
        cfg["_flights"].append((foot, d, o, stairs.run(st)))
        cfg["_doors"].append(((g0 + g1) / 2, float(np.linalg.norm(g1 - g0))))
        if "guard" in st:
            cfg.setdefault("_guards", []).append({"st": st, "gap": cfg["_parapet_gaps"][-1],
                                                  "poly": stairs.guard_poly(st, cfg["parapet_thickness"], back=0.15)})
    if "_guards" in cfg:
        G = {f"guard:{i}": g for i, g in enumerate(cfg["_guards"])}
        L = _union_loops({**{rid: R.outer for rid, R in roofs.items()}, **{k: g["poly"] for k, g in G.items()}}, cfg["outline_min_edge"])
        for g in cfg["_guards"]:                 # the side the climber comes in by: the edge across the flight, nearest its foot
            foot, d, o, *_ = stairs.plan(g["st"], mud_top)
            s0 = stairs.guard(g["st"], cfg["parapet_thickness"])["s0"]
            g["way"] = max(((V[j], V[(j + 1) % len(V)]) for V, own in L for j in range(len(V)) if own[j] in G and G[own[j]] is g
                            and max(abs((x - foot) @ d - s0) for x in (V[j], V[(j + 1) % len(V)])) < 1e-3),
                           key=lambda w: np.linalg.norm(w[1] - w[0]))
            g["way"] = (*g["way"], max(g["way"], key=lambda x: (x - foot) @ o))
        cfg["_guard_loops"] = [(V, [G[x]["st"]["roof"] if x in G else x for x in own]) for V, own in L]
    for ld in params.get("ladders", []):         # a way through the parapet beside each ladder's head
        if "gap" in cfg.get("ladder", {}):
            top, u = np.array(ld["top"], float), np.array([-ld["out"][1], ld["out"][0]])
            w = cfg["ladder"]["gap"]
            cfg["_parapet_gaps"].append((top - u * w / 2, top + u * w / 2))
            cfg["_flights"].append((top - u * w / 2, u, np.array(ld["out"], float), w))
            cfg["_doors"].append((top, w))
    for spec in cfg["rooms"]:                    # where the yard of the level above goes on: no parapet
        for i in spec.get("open_edges", ()):
            P = np.array(spec["outline"], float)
            a, b = P[i], P[(i + 1) % len(P)]
            on = (b - a) / np.linalg.norm(b - a) * 0.12          # past a bend, where the outer face's corner lies further on
            beside = [np.array(r["outline"][k % len(r["outline"])], float) for r in cfg["rooms"] if r is not spec for j in r.get("open_edges", ()) for k in (j, j + 1)]
            near = [any(np.linalg.norm(q - x) < 0.05 for x in beside) for q in (a, b)]
            n, all_ = len(P), spec["open_edges"]                 # round an outer corner with no parapet on either side: none on the corner
            past = [3.0 if k % n in all_ else float(q) for k, q in zip((i - 1, i + 1), near)]
            cfg["_parapet_gaps"].append((a - on * past[0], b + on * past[1]))
        for i, a, b in spec.get("open_spans", ()):              # the way in from there, as metres along one edge
            P = np.array(spec["outline"], float)
            u = P[(i + 1) % len(P)] - P[i]
            u /= np.linalg.norm(u)
            cfg["_parapet_gaps"].append((P[i] + u * a, P[i] + u * b))
            cfg["_doors"].append((P[i] + u * (a + b) / 2, b - a))
    # Every room's spouts, as plan points on the wall centreline.
    cfg["_spouts"] = {}
    for spec in cfg["rooms"]:
        R = roofs[spec["id"]]
        n = len(R.P)
        cfg["_spouts"][R.id] = [R.P[i] + (R.P[(i + 1) % n] - R.P[i]) * t
                                for i, ts in _spout_spots(R, spec, cfg).items() for t in ts]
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
    from . import hatch
    m = _Mesh()
    R.spec, R.seed, R.hatch = spec, seed, None
    rng = random.Random(f"{seed}:{R.id}")
    m.mat = "timber"
    u, nrm, beams = (_fan_beams(m, R, cfg, z, clip) if "bearing" in spec else _beams(m, R, cfg, z, rng, clip))
    if R.buried:
        print(f"[roofs] {R.id}: {R.buried} beam end(s) bedded in a slanted wall")
    hole = _hole_outline(R, cfg, random.Random(f"{seed}:{R.id}:dug"), u, nrm, beams) if dug else None
    torn = cfg["dug"]["torn_reed"] if dug else (0.0, 0.0)
    if cfg.get("hatch") and cfg["hatch"]["roof"] == R.id and not dug:
        R.hatch = hatch.plan(R, cfg, z, u, nrm, beams)
        hole, torn = R.hatch["hole"], (0.0, 0.0)
    m.mat = "reed"
    _reeds(m, R, cfg, z, rng, u, nrm, hole, clip, torn)
    m.mat = "mud"
    top, V = _mud_slab(m, R, cfg, z, rng, hole, clip)
    if R.hatch:
        hatch.lip(m, R, cfg, V, top, random.Random(f"{seed}:{R.id}:hatch_lip"))
    m.mat = cfg.get("parapet_mat", "mud")
    _parapet(m, R, cfg, z, seed, clip)
    m.mat = "basalt"
    if roller:
        def top_at(x, y):
            # Rest on the highest bit of mud under the roller's footprint.
            near = np.linalg.norm(V - (x, y), axis=1) < cfg["roller"]["length"] / 2
            return top[near].max() if near.any() else top[np.argmin(np.linalg.norm(V - (x, y), axis=1))]
        _roller(m, cfg, top_at, rng)
    return m


def build_roofs(params, collection, seed, access):
    """Every roof (one object each), plus the hidden dug-through
    variant. The hatch's frame, lid and ladder go in the `access`
    collection, beside the stairs. Returns {name: object} for the roofs."""
    from . import hatch
    roofs, cfg = plan_roofs(params)
    z = heights(params)
    out = {}
    for spec in cfg["rooms"]:
        R = roofs[spec["id"]]
        m = build_roof(R, cfg, z, seed, spec, roller=bool(cfg["roller"]) and cfg["roller"]["roof"] == spec["id"])
        out[f"roof_{R.id}"] = m.to_object(f"roof_{R.id}", collection)
        if R.hatch:
            hatch.build(R.hatch, cfg, access, seed)
    d = cfg["dug"]
    if not d:
        return out
    spec = next(s for s in cfg["rooms"] if s["id"] == d["roof"])
    R = roofs[d["roof"]]
    obj = build_roof(R, cfg, z, seed, spec, dug=True).to_object(f"roof_{R.id}_dug", collection)
    obj.hide_render = obj.hide_viewport = True     # swapped in for the Mark 2:4 scene
    out[obj.name] = obj
    return out


def build_cutaway(params, collection, seed):
    """The cutaway roof cut on the section plane, for the cutaway render only."""
    roofs, cfg = plan_roofs(params)
    z = heights(params)
    c = cfg["cutaway"]
    spec = next(s for s in cfg["rooms"] if s["id"] == c["roof"])
    R = roofs[c["roof"]]
    return build_roof(R, cfg, z, seed, spec, clip=(c["origin"], c["normal"])).to_object(
        f"roof_{R.id}_cut", collection)
