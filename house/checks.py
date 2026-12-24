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


def stair_poly(st):
    """The steps' footprint, from the foot at the wall round to the open side."""
    f, d, o = (np.array(st[k], float) for k in ("foot", "dir", "out"))
    a, b = d * stair_run(st), o * st["width"]
    return [f, f + a, f + a + b, f + b]


def stair_run(st):
    """Length of the flight; the top step may be deeper, as a landing."""
    return (st["risers"] - 1) * st["tread"] + st.get("landing", st["tread"])


def _poly_dist(X, Y, P):
    """Distance from points to a convex polygon; 0 inside it."""
    P = np.asarray(P, float)
    D, side = np.full(X.shape, np.inf), []
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a
        t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1)
        D = np.minimum(D, np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1]))
        side.append(e[0] * (Y - a[1]) - e[1] * (X - a[0]))
    side = np.array(side)
    return np.where((side >= 0).all(0) | (side <= 0).all(0), 0.0, D)


def _mark_dist(m, X, Y):
    if m["shape"] == "rect":
        r = math.radians(m.get("rot", 0.0))
        return _rect_dist(X, Y, *m["at"], m["size"][0] / 2, m["size"][1] / 2, math.cos(r), math.sin(r))
    if m["shape"] == "poly":
        return _poly_dist(X, Y, m["points"])
    if m["shape"] == "strut":
        (ax, ay, _), (bx, by, _) = m["from"], m["to"]
        L = math.hypot(bx - ax, by - ay)
        return _rect_dist(X, Y, (ax + bx) / 2, (ay + by) / 2, L / 2, m["r"], (bx - ax) / L, (by - ay) / L)
    return np.maximum(np.hypot(X - m["at"][0], Y - m["at"][1]) - m["r"], 0)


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
        D = np.minimum(D, _poly_dist(X, Y, stair_poly(st)))
    for m in params["marks"]:
        if not m.get("block") or m["id"] in skip:
            continue
        D = np.minimum(D, _mark_dist(m, X, Y))
    return D


def _grid(params, step, margin=1.0):
    pts = np.array([p for w in params["walls"] for p in (w["a"], w["b"])])
    lo, hi = pts.min(0) - margin, pts.max(0) + margin
    i0, i1 = np.floor(lo / step).astype(int), np.ceil(hi / step).astype(int)
    return np.arange(i0[0], i1[0] + 1) * step, np.arange(i0[1], i1[1] + 1) * step


def path_widths(params, walls, extra=None):
    """The widest route from checks.from to each goal: its narrowest clear
    width in metres (twice the distance to the nearest obstacle). A goal is
    reached at the roomiest grid point within "reach" of it. extra(X, Y):
    distance to further obstacles."""
    cfg = params["checks"]
    gx, gy = _grid(params, cfg["grid"])
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    D = obstacle_distance(params, walls, X, Y)
    if extra:
        D = np.minimum(D, extra(X, Y))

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
    return {name: 2 * float(best[np.hypot(X - p[0], Y - p[1]) <= cfg["reach"]].max()) for name, p in cfg["to"].items()}


def blocked_marks(params, walls, step=0.02):
    """Marks that must be clear floor but are not: {id: share covered}."""
    out = {}
    for m in params["marks"]:
        if not m.get("clear"):
            continue
        if m["shape"] == "poly":
            lo, hi = np.min(m["points"], 0), np.max(m["points"], 0)
        else:
            r = np.full(2, math.hypot(*m["size"]) / 2 if m["shape"] == "rect" else m["r"])
            lo, hi = np.array(m["at"]) - r, np.array(m["at"]) + r
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + step, step), np.arange(lo[1], hi[1] + step, step))
        inside = _mark_dist(m, X, Y) <= 0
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


def roof_room(params, step=0.05, avoid=None):
    """The roof inside its parapets, beyond the stair's landing: (free area,
    whether checks.roof_mat fits there lying along the stair's wall).
    avoid = (point, radius): something standing on the roof."""
    c = params["checks"]["roof_mat"]
    t, p = params["walls_default"]["thickness"], params["roofs"]["parapet_thickness"]
    P = np.array(next(r["outline"] for r in params["roofs"]["rooms"] if r["id"] == c["roof"]), float)
    st = next(s for s in params["stairs"] if s["roof"] == c["roof"])
    d, foot = np.array(st["dir"]), np.array(st["foot"])
    limit = stair_run(st) - st["landing"]
    n = np.stack([-(np.roll(P, -1, 0) - P)[:, 1], (np.roll(P, -1, 0) - P)[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    n *= np.sign(((P.mean(0) - P) * n).sum(1))[:, None]      # inward

    def free(Q):
        ok = (Q - foot) @ d <= limit
        for a, m in zip(P, n):
            ok &= (Q - a) @ m >= p - t / 2
        return ok if avoid is None else ok & (np.linalg.norm(Q - avoid[0], axis=1) > avoid[1])

    gx, gy = np.arange(P[:, 0].min(), P[:, 0].max(), step), np.arange(P[:, 1].min(), P[:, 1].max(), step)
    C = np.stack(np.meshgrid(gx, gy), -1).reshape(-1, 2)
    e = np.array([-d[1], d[0]])
    fits = np.ones(len(C), bool)
    for i, j in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for f in (0.0, 0.25, 0.5, 0.75, 1.0):       # along every side, not only the corners
            fits &= free(C + d * i * c["size"][0] / 2 * f + e * j * c["size"][1] / 2)
            fits &= free(C + d * i * c["size"][0] / 2 + e * j * c["size"][1] / 2 * f)
    return float(free(C).sum() * step * step), bool(fits.any())


def crookedness(params, walls):
    """How far the plan is from square, in degrees: {"corners": [(names, off
    90)]} for every two walls that meet, and {"opposite": [(room, off
    parallel)]} for the facing sides of every room."""
    raw = {w["id"]: (np.array(w["a"], float), np.array(w["b"], float)) for w in params["walls"]}
    corners = []
    ids = list(raw)
    for i, p in enumerate(ids):
        for q in ids[i + 1:]:
            (a, b), (c, d) = raw[p], raw[q]
            near = min(_seg_dist(x, *raw[o]) for x, o in ((a, q), (b, q), (c, p), (d, p)))
            turn = abs(_turn(b - a, d - c))
            if near < 0.35 and turn > 45:
                corners.append((f"{p}/{q}", 90 - turn))
    opposite = []
    for r in params["roofs"]["rooms"]:
        P = np.array(r["outline"], float)
        L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
        E = np.roll(P, -1, 0) - P
        for i in range(len(P)):
            for j in range(i + 1, len(P)):
                if min(L[i], L[j]) > 1.0 and E[i] @ E[j] < -0.7 * L[i] * L[j]:
                    opposite.append((r["id"], abs(_turn(E[i], E[j]))))
    return {"corners": corners, "opposite": opposite}


def _seg_dist(p, a, b):
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return float(np.linalg.norm(p - a - t * (b - a)))


def _turn(u, v):
    """Angle between two lines, 0..90 degrees."""
    c = abs(u @ v) / np.linalg.norm(u) / np.linalg.norm(v)
    return math.degrees(math.acos(min(1.0, c)))


def lane_gap(params, walls):
    """Smallest gap between the house's walls and the lanes, whose edges may
    waver by the setting's wobble. Negative = they overlap."""
    lc, ps = params["setting"]["lanes"], params["preset"]
    paths = [(p, ps["origin"]) for p in lc["paths"] if p["id"] in ps["neighbour_lanes"]] + \
            [(p, (0.0, 0.0)) for p in params["lanes"]]
    out = {}
    for p, off in paths:
        Q = np.array(p["points"], float) - np.array(off)
        out[p["id"]] = min(_seg_dist(np.array(w.point(s, k * w.thickness / 2)), a, b)
                           for w in walls for s in np.linspace(0, w.length, 40) for k in (-1, 1)
                           for a, b in zip(Q[:-1], Q[1:])) - p["width"] / 2 * (1 + lc["wobble"])
    return out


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


def describe_angles(ang):
    out = []
    for key, text in (("corners", "corners off 90"), ("opposite", "facing walls off parallel")):
        v = sorted(x for _, x in ang[key])
        out.append(f"{text}: {v[0]:.1f} to {v[-1]:.1f} degrees, median {np.median(v):.1f} ({len(v)})")
    return "; ".join(out)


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
    free, ok = roof_room(params)
    print(f"[check] main roof inside the parapets, past the landing: {free:.1f} m2; mat fits: {ok}")
    bad += [] if ok else ["roof mat"]
    from .roofs import heights
    for st in params["stairs"]:
        top = heights(params)["mud_top"]
        print(f"[check] steps {st['id']}: roof {top:.3f} m / {st['risers']} risers = {top / st['risers']:.3f} m; "
              f"run {stair_run(st):.2f} m; footprint {[np.round(p, 2).tolist() for p in stair_poly(st)]}")
    for name, gap in lane_gap(params, walls).items():
        print(f"[check] gap to the {name} lane: {gap:.2f} m")
        bad += [] if gap >= 0 else [f"{name} lane"]
    ang = crookedness(params, walls)
    for name, off in ang["corners"]:
        if off < cfg["min_crooked_deg"]:
            print(f"[check] {name} is too square: {off:.1f} degrees off")
            bad.append(name)
    print("[check] " + describe_angles(ang))
    print(f"[check] failures: {bad or 'none'}")
    return bad
