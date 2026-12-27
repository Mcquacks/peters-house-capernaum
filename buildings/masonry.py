"""Stonework over any outline.

A piece of masonry is a set of parts, each an outline (a shapely polygon) with
a bottom and a top, less its openings. It is laid course by course: in every
course the parts that stand that high are joined into one footprint, and
stones are laid along each edge of it with their flat side out, so straight
walls, round curbs, jetties, steps and wall ends all come out of the same
rule. At corners the two sides take turns, course by course, as real
corners do. Behind the faces is a core: mud (it shows in the joints) or, for
dry stone, dark rubble. What lies open on top is paved or capped."""

import math
import random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon
from shapely import affinity
from shapely.prepared import prep
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, voronoi_diagram

from house.walls import _make_cut_prototypes, _make_prototypes

STYLE = {
    # fieldstone in mud, as the houses are built
    "field": dict(course=(0.15, 0.31), length=(0.15, 0.5), depth=0.24, gap=(0.008, 0.024), roll=6, wave=0.03, core="mud_joint", inset=0.05, mat="basalt", stack=0.35, cap="stones"),
    # the same laid dry: rounder, rougher, dark joints
    "dry": dict(course=(0.17, 0.36), length=(0.2, 0.62), depth=0.3, gap=(0.004, 0.02), roll=9, wave=0.045, core="basalt", inset=0.13, mat="basalt", stack=0.3, cap="stones"),
    # heavier blocks, roughly squared: the synagogue
    "block": dict(course=(0.345, 0.355), length=(0.5, 1.05), depth=0.36, gap=(0.006, 0.014), roll=1.5, wave=0.0, core="mud_joint", inset=0.06, mat="basalt", stack=0.0, cap="stones", dressed=True),
    # squared small blocks with good joints: Roman work, curbs
    "squared": dict(course=(0.2, 0.28), length=(0.26, 0.55), depth=0.22, gap=(0.006, 0.014), roll=2, wave=0.004, core="mud_joint", inset=0.045, mat="basalt", stack=0.0, cap="stones", dressed=True),
    # squared blocks in level courses of one Roman foot, on one set of lines through the whole building
    "roman": dict(course=(0.3, 0.3), length=(0.38, 0.78), depth=0.24, gap=(0.008, 0.012), roll=0.4, wave=0.0, core="mud_joint", inset=0.04, mat="basalt", stack=0.0, cap="stones", dressed=True),
}


def polys(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-4]


def fill(poly):
    """Triangles over a polygon with holes: (points (n, 2), faces)."""
    rings = [list(poly.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in poly.interiors]
    F = tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in rings])
    P = np.array([q for r in rings for q in r])
    out = []
    for a, b, c in F:
        (x0, y0), (x1, y1), (x2, y2) = P[a], P[b], P[c]
        s = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(s) > 1e-10:
            out.append((a, b, c) if s > 0 else (a, c, b))
    if len(rings) == 1 and abs(poly.convex_hull.area - poly.area) < 1e-4 * poly.area:
        turn = 1 if poly.exterior.is_ccw else -1
        return P, [(0, i, i + 1)[::turn] for i in range(1, len(P) - 1)]
    if abs(_area(P, out) - poly.area) > 1e-3 * poly.area:                  # the quick way left a slit: do it the careful way
        E, k = [], 0
        for r in rings:
            E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
            k += len(r)
        _, _, T, near, *_ = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-7)
        T = [tuple(near[i][0] if near[i] else -1 for i in t) for t in T]
        inside = prep(poly.buffer(1e-6))
        T = [t for t in T if min(t) >= 0 and inside.contains(Point(P[list(t)].mean(0)))]
        T = [t if _area(P, [t], True) > 0 else t[::-1] for t in T if abs(_area(P, [t])) > 1e-10]
        if abs(_area(P, T) - poly.area) < abs(_area(P, out) - poly.area):
            out = T
    return P, out


def _area(P, F, signed=False):
    if not F:
        return 0.0
    A = np.array([P[list(f)] for f in F])
    u, v = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]
    s = (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
    return float((s if signed else np.abs(s)).sum())


def _merged(P, tol):
    """An outline without its very short edges: where two walls meet a little
    out of line there is a small jog, and no mason would lay a corner there."""
    P = list(P)
    i = 0
    while len(P) > 4 and i < len(P):
        a, b = P[i], P[(i + 1) % len(P)]
        if math.dist(a, b) < tol:
            P[i] = (a + b) / 2
            P.pop((i + 1) % len(P))
            i = 0
        else:
            i += 1
    return np.array(P)


def _tight(ring, step):
    """A ring's points with long edges split."""
    P, out = np.array(ring.coords)[:-1], []
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out)


def prism(m, poly, z0, z1, mat, rgb=(0.5, 0.5, 0.5), ease=0.0, wob=0.0, rng=None, step=0.0, smooth=False, bottom=True):
    """An upright solid over a polygon: ease rounds its top edge, wob shakes its sides."""
    for q in polys(poly):
        q = orient(q.simplify(0.004) if len(q.exterior.coords) > 400 else q)
        rings = [q.exterior, *q.interiors]
        if step:
            rings = [Polygon(_tight(Polygon(_merged(np.array(r.coords)[:-1], min(step * 0.4, 0.06))).exterior, step)).exterior if len(r.coords) > 6 else Polygon(_tight(r, step)).exterior for r in rings]
            q = Polygon(rings[0], rings[1:]) if Polygon(rings[0], rings[1:]).is_valid else q
            q = orient(q)
            rings = [q.exterior, *q.interiors]
        P, F = fill(q)
        N = []
        for r in rings:
            R = np.array(r.coords)[:-1]
            e = np.roll(R, -1, 0) - R
            e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
            k = e + np.roll(e, 1, 0)
            k /= np.maximum(np.linalg.norm(k, axis=1), 0.35)[:, None]
            N.append(np.stack([k[:, 1], -k[:, 0]], 1))
        N, n = np.concatenate(N), len(P)
        shake = np.array([rng.uniform(-wob, wob) for _ in range(n)]) if wob else np.zeros(n)
        lv = [(z0, 0.0)] + ([(z1 - ease, 0.0), (z1 - ease * 0.3, -ease * 0.3), (z1, -ease)] if ease else [(z1, 0.0)])
        T, lid = (len(lv) - 1) * n, F
        for calm in (1.0, 0.3, 0.0):
            V = np.concatenate([np.column_stack([P + N * (o + calm * shake[:, None] * (0.5 if i else 1)), np.full(n, z)]) for i, (z, o) in enumerate(lv)])
            if not (ease or wob):
                break
            at, tops = 0, []                                               # the lid is cut to the top edge as it really runs
            for r in rings:
                k = len(r.coords) - 1
                tops.append(V[T + at:T + at + k, :2])
                at += k
            t = Polygon(tops[0], tops[1:])
            if t.is_valid:
                lid = fill(t)[1]
                break
            if not calm and ease > 0.03:
                BAD.append((mat, round(q.area, 2), ease))
        G = [(a + T, b + T, c + T) for a, b, c in lid]
        if bottom:
            G += [(a, c, b) for a, b, c in F]
        m.add(V, G, mat, rgb)
        S, s = [], 0
        for r in rings:
            k = len(r.coords) - 1
            for lvl in range(len(lv) - 1):
                S += [(lvl * n + s + i, lvl * n + s + (i + 1) % k, (lvl + 1) * n + s + (i + 1) % k, (lvl + 1) * n + s + i) for i in range(k)]
            s += k
        m.add(V, S, mat, rgb, smooth)


BAD = []                                                                   # lids whose edge crosses itself: for the checks


class Mason:
    """Holds the stone shapes and lays them."""

    def __init__(self, params, seed):
        self.rng = random.Random(f"{seed}:mason")
        sw = params["stone_walls"]
        self.cut = _make_cut_prototypes(40, dict(sw["cut_shape"], jitter=0.09), self.rng)
        self.dressed = _make_cut_prototypes(16, sw["dressed_shape"], self.rng)
        self.boulders = _make_prototypes(24, dict(sw["stone_shape"], lump=0.22), self.rng)
        self.count = 0

    def stone(self, m, c, n, size, mat="basalt", roll=0.0, dressed=False, tone=None, pool=None):
        """One stone: centre c, outward direction n (2D), size (long, deep, high)."""
        r = self.rng
        V, F = r.choice(pool or (self.dressed if dressed else self.cut))
        y = np.array([n[0], n[1], 0.0])
        x = np.array([-y[1], y[0], 0.0]) * -1
        a, b = math.radians(r.uniform(-roll, roll)), math.radians(r.uniform(-roll, roll) * 0.5)
        up = np.array([0, 0, 1.0])
        x2 = x * math.cos(a) + up * math.sin(a)
        z2 = np.cross(x2, y)
        y2 = y * math.cos(b) + z2 * math.sin(b)
        z2 = np.cross(x2, y2)
        s = -1 if r.random() < 0.5 else 1                                  # mirrored copies double the shapes
        P = V * np.array([size[0] * s, size[1], size[2]])
        k = tone or r.uniform(0.72, 1.32)
        m.add(P @ np.array([x2, y2, z2]) + np.asarray(c, float), F if s > 0 else F[:, ::-1], mat, (0.5 * k,) * 3, not dressed)
        self.count += 1

    def lay(self, m, parts, openings=(), style="field", mat=None, cap=None, z_base=None, tone=1.0, skip=None):
        """Lay masonry. parts, openings: [(polygon, z0, z1)]; skip(x, y, z): leave this face stone out (against rock)."""
        st, r = STYLE[style], self.rng
        mat, cap = mat or st["mat"], cap or st["cap"]
        zs = sorted({round(z, 4) for q in (*parts, *openings) for z in q[1:3]})
        zs = [z for z in zs if min(p[1] for p in parts) - 1e-6 <= z <= max(p[2] for p in parts) + 1e-6]
        keep = [zs[0]]
        for z in zs[1:]:
            if z - keep[-1] > 0.035:
                keep.append(z)
        levels = [keep[0]]
        for a, b in zip(keep, keep[1:]):
            h, cuts = b - a, []
            z = a
            while b - z > st["course"][1] * 1.25:
                z += r.uniform(*st["course"])
                if b - z < st["course"][0] * 0.8:
                    break
                cuts.append(z)
            levels += cuts + [b]
        fixed = set(keep)
        waves = [(r.uniform(0.7, 1.9), r.uniform(0, 6.3), r.uniform(0.7, 1.9), r.uniform(0, 6.3)) for _ in levels]

        def zat(i, p):                                                     # courses waver a little between fixed levels
            z = levels[i]
            if z in fixed or not st["wave"]:
                return z
            a, b, c, d = waves[i]
            return z + st["wave"] * (math.sin(a * p[0] + b) + math.sin(c * p[1] + d)) / 2

        def foot(zm):
            F = unary_union([p[0] for p in parts if p[1] < zm < p[2]])
            cut = [o[0] for o in openings if o[1] < zm < o[2]]
            return F.difference(unary_union(cut)) if cut else F

        feet = [foot((a + b) / 2) for a, b in zip(levels, levels[1:])]
        for i, F in enumerate(feet):
            z0, z1 = levels[i], levels[i + 1]
            for q in polys(F):
                q = orient(q.simplify(0.008))
                for ring in (q.exterior, *q.interiors):
                    self._ring(m, ring, i, zat, st, mat, tone, skip, levels[0], levels[-1])
            above = feet[i + 1] if i + 1 < len(feet) else Polygon()
            core = F.buffer(-st["inset"], join_style="mitre")
            shade = (0.5, 0.5, 0.5) if st["core"] != "basalt" else (0.25,) * 3
            under = core.intersection(above)                               # right up to the next course: no light through the wall
            for q, top in ((under, z1 + 0.005), (core.difference(under), z1 - (0.03 if cap != "none" else 0.0))):
                if not q.is_empty:
                    prism(m, q, z0, top, st["core"], shade, bottom=False)
            bare = F.difference(above.buffer(0.02)) if not above.is_empty else F
            for q in polys(bare.buffer(-0.02).buffer(0.02)):
                if q.area < 0.02 or cap == "none":
                    continue
                if cap == "mud":
                    prism(m, q.buffer(0.015), z1 - 0.05, z1 + 0.035, "mud_wall", ease=0.03, wob=0.012, rng=r, step=0.12, smooth=True)
                else:
                    self.pave(m, q, z1, 0.30 if cap == "stones" else cap, mat=mat, thick=0.09, uneven=0.008, tone=tone)

    def _ring(self, m, ring, k, zat, st, mat, tone, skip, levels_lo, levels_hi):
        P = _merged(np.array(ring.coords)[:-1], 0.07)
        n = len(P)
        if n < 3:
            return
        E = np.roll(P, -1, 0) - P
        L = np.linalg.norm(E, axis=1)
        ang = np.arctan2(E[:, 1], E[:, 0])
        turn = (ang - np.roll(ang, 1) + math.pi) % (2 * math.pi) - math.pi  # at each point; > 0 is an outer corner
        corners = [i for i in range(n) if abs(turn[i]) > math.radians(32)]
        runs = []
        if corners:
            for a, b in zip(corners, corners[1:] + [corners[0] + n]):
                runs.append(([P[i % n] for i in range(a, b + 1)], turn[a % n] > 0, turn[b % n] > 0))
        else:
            P = np.roll(P, -(k * 5 % n), 0)                               # a round wall: every course starts elsewhere, so no joint runs up it
            runs.append(([*P, P[0]], None, None))
        D, r = st["depth"], self.rng
        for line, c0, c1 in runs:
            line = LineString(line)
            T = line.length
            if T < 0.03:
                continue
            even = k % 2 == 0
            lo, hi = 0.0, T
            narrow = T < 2.2 * D                                           # a wall end: one or two stones right across it
            if c0 and not even:
                lo = min(D * 0.9, T * 0.5) if not narrow else 0.0
            if c1 and even:
                hi = T - min(D * 0.9, T * 0.5) if not narrow else T
            if hi - lo < 0.06:
                continue
            s, cuts = lo, [lo]
            while hi - s > 1e-6:
                l = r.uniform(*st["length"])
                if (s == lo and c0 and even) or (s == lo and c0 is None):
                    l = r.uniform(st["length"][1] * 0.75, st["length"][1] * 1.05)
                if hi - s - l < st["length"][0]:
                    l = hi - s if hi - s < st["length"][1] * 1.35 else (hi - s) / 2
                s = min(hi, s + l)
                cuts.append(s)
            if c1 and not even and len(cuts) > 2 and cuts[-1] - cuts[-2] < st["length"][1] * 0.6:
                cuts.pop(-2)                                               # a long stone on this corner too
            for a, b in zip(cuts, cuts[1:]):
                p, q = np.array(line.interpolate(a).coords[0]), np.array(line.interpolate(b).coords[0])
                l = math.dist(p, q)
                if l < 0.02:
                    continue
                u = (q - p) / l
                nn = np.array([u[1], -u[0]])
                mid = np.array(line.interpolate((a + b) / 2).coords[0])
                z0, z1 = zat(k, mid), zat(k + 1, mid)
                if skip and skip(*(mid + nn * 0.05), (z0 + z1) / 2):
                    continue
                rows = [(z0, z1)]
                if st["stack"] and z1 - z0 > 0.23 and l < 0.42 and r.random() < st["stack"]:
                    zz = z0 + (z1 - z0) * r.uniform(0.38, 0.62)
                    rows = [(z0, zz), (zz, z1)]
                for za, zb in rows:
                    g = r.uniform(*st["gap"])
                    d = D * r.uniform(0.85, 1.15)
                    c = mid + nn * (-d / 2 + r.uniform(-0.006, 0.02 if not st.get("dressed") else 0.006))
                    self.stone(m, (*c, (za + zb) / 2), nn, (max(l - g, 0.05) * (1.0 if st.get("dressed") else 1.09), d, max(zb - za - g, 0.04) * (1.0 if st.get("dressed") else 1.08)),
                               mat, st["roll"], st.get("dressed"), tone * r.uniform(0.72, 1.32))
                    if not st.get("dressed"):                              # small stones pushed into the joints
                        for e, zz in ((-0.5, za), (0.5, zb), (0.5, (za + zb) / 2)):
                            if r.random() < 0.6:
                                v = r.uniform(0.05, 0.1)
                                c = mid + u * l * e + nn * (-v * 0.5 - r.uniform(0.0, 0.03))
                                self.stone(m, (*c, min(max(zz, levels_lo + v / 2), levels_hi - v / 2)), nn, (v * r.uniform(0.9, 1.7), v * 1.3, v), mat, 30, tone=tone * r.uniform(0.8, 1.35))

    # -------------------------------------------------------------- flat work

    def cells(self, poly, size):
        """An outline broken into irregular pieces about `size` across."""
        r = self.rng
        x0, y0, x1, y1 = poly.bounds
        a = r.uniform(0, math.pi / 2)
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        R = math.dist((x0, y0), (x1, y1)) / 2 + size * 2
        n = int(R / size) + 1
        pts = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = (i + 0.5 * (j % 2) + r.uniform(-0.3, 0.3)) * size, (j + r.uniform(-0.3, 0.3)) * size * 0.85
                q = c + [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]
                if x0 - 2 * size < q[0] < x1 + 2 * size and y0 - 2 * size < q[1] < y1 + 2 * size:
                    pts.append(q)
        out = []
        for g in voronoi_diagram(MultiPoint(pts)).geoms:
            if g.intersects(poly):
                out += polys(g.intersection(poly))
        return out

    def pave(self, m, poly, z, size=0.5, mat="basalt", thick=0.1, uneven=0.012, joint=0.012, tone=1.0, bed=None):
        """Flat stones fitted together, their tops at z. bed: what shows in the joints."""
        r = self.rng
        for q in polys(poly):
            if bed:
                prism(m, q, z - thick, z - 0.022, bed, bottom=False)
            for c in self.cells(q, size):
                k = min(0.05, size * 0.1)
                e = c.buffer(-joint - k).buffer(k, quad_segs=2)
                if e.is_empty:
                    e = c.buffer(-joint * 0.5)
                for e in polys(e):
                    t = r.uniform(0.7, 1.3) * tone
                    prism(m, e.simplify(0.006), z - thick, z + r.uniform(-uneven, uneven), mat, (0.5 * t,) * 3, ease=min(0.014, size * 0.04), bottom=False)
                    self.count += 1

    def rock(self, m, poly, z0, z1, mat, rough=0.12, seed=0, top=0.35, step=0.35, holes=(), taper=0.10):
        """Living rock or a boulder over an outline: craggy sides that lean in, an uneven top.
        rough 0 keeps the sides true. holes: (polygon) shafts left open from above."""
        r = random.Random(f"rock:{seed}")
        W = [(np.array([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.8)]) * f, r.uniform(0, 6.3), 1 / f) for f in (0.8, 1.7, 3.6, 7.5) for _ in range(3)]
        noise = lambda V: sum(np.sin(V @ k + p) * a for k, p, a in W) / 2.2
        q = orient(polys(poly)[0])
        R = _tight(q.exterior, step * 0.6)
        n, H = len(R), z1 - z0
        c = np.array(q.representative_point().coords[0])
        rows = max(3, int(H / step * 1.4))
        lv = [(i / rows, 1.0 - taper * (i / rows) ** 2 * min(1, rough * 8)) for i in range(rows + 1)]
        V = np.concatenate([np.column_stack([c + (R - c) * s, np.full(n, z0 + H * t)]) for t, s in lv])
        d = np.column_stack([R - c, np.zeros(n)])
        d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]
        d = np.tile(d, (rows + 1, 1))
        V += d * (np.minimum(noise(V), 0.35)[:, None] * rough)
        T = rows * n
        lid = V[T:].copy()
        self.last = V.reshape(rows + 1, n, 3).copy()
        F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(rows) for i in range(n)]
        shell, idx = [V], T
        rim = Polygon(lid[:, :2])
        if q.area > 6 and rim.is_valid:                                    # a long rock: an even net over its top, not a fan
            inner = rim.buffer(-step * 0.5)
            x0, y0, x1, y1 = inner.bounds
            G = [(x, y) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step) if inner.contains(Point(x, y))]
            pts, _, tris, *_ = delaunay_2d_cdt([Vector(p[:2]) for p in lid] + [Vector(p) for p in G], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6)
            A = np.array([[p.x, p.y, z1] for p in pts])
            e = np.array([rim.exterior.distance(Point(p[:2])) for p in A])
            A[:, 2] += (np.clip(e, 0, 1.2) / 1.2) ** 0.6 * top * 0.7 + noise(A) * rough * np.clip(e * 2, 0, 1)
            V = np.concatenate([V, A])
            F += [tuple(T + n + i for i in (t if _area(A[:, :2], [t], True) > 0 else t[::-1])) for t in tris]
            tone = 0.5 * (1 + 0.35 * noise(V * 1.7))
            m.add(V, F, mat, np.repeat(tone[:, None], 3, 1), True)
            return
        for s in (0.86, 0.6, 0.3):
            L = lid.copy()
            L[:, :2] = c + (lid[:, :2] - c) * s
            L[:, 2] = z1 + (1 - s) * top * 0.5 + noise(L) * rough * 0.7
            b = sum(len(x) for x in shell)
            shell.append(L)
            F += [(idx + i, idx + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
            idx = b
        b = sum(len(x) for x in shell)
        p = np.array([[*c, z1 + top * 0.42]])
        shell.append(p + [[0, 0, float(noise(p)[0]) * rough * 0.7]])
        F += [(idx + i, idx + (i + 1) % n, b) for i in range(n)]
        V = np.concatenate(shell)
        tone = 0.5 * (1 + 0.35 * noise(V * 1.7))
        m.add(V, F, mat, np.repeat(tone[:, None], 3, 1), True)
