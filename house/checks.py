"""Layout checks that need no Blender: walking-path widths, clear floor, the
hiding place's sight lines and the rooms' inside sizes.

Everything is measured on a plan grid. Walls (with their door gaps), the
roof steps and every mark that says "block" are the obstacles; distances to
them are exact, only the walker's position is on the grid.
"""

import heapq
import math
import random

import numpy as np

from .layout import _inside_poly

HEAD = 1.7      # a gap whose head is lower than this can't be walked through


def _solid_rects(walls):
    """(wall, s0, s1) for every stretch of wall a walker can't pass."""
    for w in walls:
        s = 0.0
        for op in w.openings:
            if op.sill == 0 and op.height >= HEAD:
                yield w, s, op.lo
                s = op.hi
        yield w, s, w.length


def _rect_dist(X, Y, cx, cy, hx, hy, ux=1.0, uy=0.0):
    """Distance from points to a (turned) rectangle; 0 inside it."""
    dx, dy = X - cx, Y - cy
    a = np.abs(dx * ux + dy * uy) - hx
    b = np.abs(-dx * uy + dy * ux) - hy
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0))


def stair_rect(st):
    """The steps' footprint: (x0, x1, y0, y1) for a flight along x or y."""
    (fx, fy), d, o = st["foot"], st["dir"], st["out"]
    run = stair_run(st)
    ex, ey = fx + d[0] * run + o[0] * st["width"], fy + d[1] * run + o[1] * st["width"]
    return min(fx, ex), max(fx, ex), min(fy, ey), max(fy, ey)


def stair_run(st):
    """Length of the flight; the top step may be deeper, as a landing."""
    return (st["risers"] - 1) * st["tread"] + st.get("landing", st["tread"])


def wall_distance(walls, X, Y):
    D = np.full(X.shape, np.inf)
    for w, s0, s1 in _solid_rects(walls):
        if s1 - s0 < 1e-6:
            continue
        c = w.point((s0 + s1) / 2)
        D = np.minimum(D, _rect_dist(X, Y, *c, (s1 - s0) / 2, w.thickness / 2, *w.u))
    return D


def obstacle_distance(params, walls, X, Y, skip=()):
    D = wall_distance(walls, X, Y)
    for st in params["stairs"]:
        x0, x1, y0, y1 = stair_rect(st)
        D = np.minimum(D, _rect_dist(X, Y, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2))
    for m in params["marks"]:
        if not m.get("block") or m["id"] in skip:
            continue
        if m["shape"] == "rect":
            d = _rect_dist(X, Y, *m["at"], m["size"][0] / 2, m["size"][1] / 2)
        elif m["shape"] == "strut":
            (ax, ay, _), (bx, by, _) = m["from"], m["to"]
            L = math.hypot(bx - ax, by - ay)
            d = _rect_dist(X, Y, (ax + bx) / 2, (ay + by) / 2, L / 2, m["r"], (bx - ax) / L, (by - ay) / L)
        else:
            d = np.maximum(np.hypot(X - m["at"][0], Y - m["at"][1]) - m["r"], 0)
        D = np.minimum(D, d)
    return D


def _grid(params, step, margin=1.0):
    pts = np.array([p for w in params["walls"] for p in (w["a"], w["b"])])
    lo, hi = pts.min(0) - margin, pts.max(0) + margin
    i0, i1 = np.floor(lo / step).astype(int), np.ceil(hi / step).astype(int)
    return np.arange(i0[0], i1[0] + 1) * step, np.arange(i0[1], i1[1] + 1) * step


def path_widths(params, walls):
    """The widest route from checks.from to each goal: its narrowest clear
    width in metres (twice the distance to the nearest obstacle)."""
    cfg = params["checks"]
    gx, gy = _grid(params, cfg["grid"])
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    D = obstacle_distance(params, walls, X, Y)

    def node(p):
        return int(np.argmin(np.abs(gx - p[0]))), int(np.argmin(np.abs(gy - p[1])))

    start = node(cfg["from"])
    best = np.zeros(D.shape)
    best[start] = D[start]
    heap = [(-D[start], start)]
    while heap:
        neg, (i, j) = heapq.heappop(heap)
        if -neg < best[i, j]:
            continue
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1),
                     (i + 1, j + 1), (i - 1, j - 1), (i + 1, j - 1), (i - 1, j + 1)):
            if 0 <= a < len(gx) and 0 <= b < len(gy):
                c = min(-neg, D[a, b])
                if c > best[a, b]:
                    best[a, b] = c
                    heapq.heappush(heap, (-c, (a, b)))
    return {name: 2 * float(best[node(p)]) for name, p in cfg["to"].items()}


def blocked_marks(params, walls, step=0.02):
    """Marks that must be clear floor but are not: {id: share covered}."""
    out = {}
    for m in params["marks"]:
        if not m.get("clear"):
            continue
        hx, hy = (m["size"][0] / 2, m["size"][1] / 2) if m["shape"] == "rect" else (m["r"], m["r"])
        X, Y = np.meshgrid(np.arange(-hx, hx + 1e-9, step), np.arange(-hy, hy + 1e-9, step))
        X, Y = X + m["at"][0], Y + m["at"][1]
        inside = np.ones(X.shape, bool) if m["shape"] == "rect" else \
            np.hypot(X - m["at"][0], Y - m["at"][1]) <= m["r"]
        bad = inside & (obstacle_distance(params, walls, X, Y, skip={m["id"]}) <= 1e-6)
        if bad.any():
            out[m["id"]] = float(bad.sum() / inside.sum())
    return out


def _jar_radius(params):
    """Radius of a storage jar at a height (0..1 of it), from its real outline."""
    from .props import jar_outline
    c = params["court"]["pottery"]["storage"]
    prof = jar_outline(c, c["height"], c["radius"])
    r, z = np.array(prof).T
    return lambda f: np.interp(f * c["height"], z, r)


def hidden_share(params, walls):
    """Share of sight lines, from people standing along the shed's open front
    to the crouched man, that the ledge, jars and walls stop."""
    h = params["checks"]["hiding"]
    n = h["samples"]
    rng = random.Random(0)
    (x0, x1), (y0, y1), (z0, z1) = h["body"]
    ex0, ex1 = h["eyes"]["x"]
    ez0, ez1 = h["eyes"]["z"]
    N = n ** 4
    E = np.array([[rng.uniform(ex0, ex1), h["eyes"]["y"], rng.uniform(ez0, ez1)] for _ in range(N)])
    B = np.array([[rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)] for _ in range(N)])
    T = np.linspace(0, 1, 400)[:, None]
    X, Y, Z = (E[:, k] + T * (B[:, k] - E[:, k]) for k in range(3))
    hit = np.zeros(N, bool)
    for w, s0, s1 in _solid_rects(walls):
        c = w.point((s0 + s1) / 2)
        inside = _rect_dist(X, Y, *c, (s1 - s0) / 2, w.thickness / 2, *w.u) <= 0
        hit |= (inside & (Z <= w.height)).any(0)
    radius = _jar_radius(params)
    for m in params["marks"]:
        if m.get("jar"):
            f = (Z - m["z"]) / m["h"]
            hit |= ((f >= 0) & (f <= 1) & (np.hypot(X - m["at"][0], Y - m["at"][1]) <= radius(f))).any(0)
    return float(hit.mean())


def roof_room(params):
    """Free roof inside the parapets beside the stair's landing, (x, y) size
    in metres, and whether checks.roof_mat fits there."""
    c = params["checks"]["roof_mat"]
    t, p = params["walls_default"]["thickness"], params["roofs"]["parapet_thickness"]
    P = np.array(next(r["outline"] for r in params["roofs"]["rooms"] if r["id"] == c["roof"]))
    lo, hi = P.min(0) - t / 2 + p, P.max(0) + t / 2 - p
    st = next(s for s in params["stairs"] if s["roof"] == c["roof"])
    x0 = stair_rect(st)[0] + st["landing"]         # east of the way up
    size = (float(hi[0] - x0), float(hi[1] - lo[1]))
    return size, size[0] >= c["size"][0] and size[1] >= c["size"][1]


def areas(params, walls, step=0.05):
    """(ground covered by the house: walls, rooms and yards; {room: floor
    area inside its walls}), in square metres."""
    gx, gy = _grid(params, step)
    X, Y = np.meshgrid(gx + step / 2, gy + step / 2, indexing="ij")
    solid = np.zeros(X.shape, bool)
    for w in walls:
        solid |= _rect_dist(X, Y, *w.point(w.length / 2), w.length / 2, w.thickness / 2, *w.u) <= 0

    def cover(poly):
        out = np.zeros(X.shape, bool)
        (x0, y0), (x1, y1) = np.min(poly, 0), np.max(poly, 0)
        for i in np.where((gx >= x0 - step) & (gx <= x1))[0]:
            for j in np.where((gy >= y0 - step) & (gy <= y1))[0]:
                out[i, j] = _inside_poly(poly, (X[i, j], Y[i, j]))
        return out

    rooms = {}
    total = solid.copy()
    for r in params["roofs"]["rooms"]:
        c = cover(r["outline"])
        total |= c
        rooms[r["id"]] = float((c & ~solid).sum() * step * step)
    for y in params["courtyards"]:
        total |= cover(y["outline"])
    for s in params.get("sheds", []):
        total |= cover(s)
    return float(total.sum() * step * step), rooms


def report(params, walls):
    """Print every check; returns the list of failures."""
    cfg = params["checks"]
    bad = []
    for name, w in path_widths(params, walls).items():
        ok = w >= cfg["min_width"] - 1e-6
        print(f"[check] street door -> {name}: {w:.2f} m clear at its narrowest{'' if ok else '  TOO NARROW'}")
        bad += [] if ok else [name]
    for mid, share in blocked_marks(params, walls).items():
        print(f"[check] {mid}: {share:.0%} of it is blocked")
        bad.append(mid)
    print(f"[check] hiding space: {hidden_share(params, walls):.1%} of sight lines from the open front are stopped")
    size, ok = roof_room(params)
    print(f"[check] roof beside the landing: {size[0]:.2f} x {size[1]:.2f} m; mat fits: {ok}")
    bad += [] if ok else ["roof mat"]
    from .roofs import heights
    for st in params["stairs"]:
        top = heights(params)["mud_top"]
        print(f"[check] steps {st['id']}: roof {top:.3f} m / {st['risers']} risers = {top / st['risers']:.3f} m; "
              f"run {stair_run(st):.2f} m; footprint {[round(v, 2) for v in stair_rect(st)]}")
    print(f"[check] failures: {bad or 'none'}")
    return bad
