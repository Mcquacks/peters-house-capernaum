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
            if op.sill == 0 and op.height >= min(HEAD, w.height):      # a gap as high as its wall is open to the sky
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


def ladder_poly(ld):
    """The ground under a leaning ladder."""
    f, t, o = (np.array(ld[k], float) for k in ("foot", "top", "out"))
    s = np.array([-o[1], o[0]]) * ld["width"] / 2
    return [t - s, t + s, f + s, f - s][::-1]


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
    for ld in params.get("ladders", []):
        D = np.minimum(D, _poly_dist(X, Y, ladder_poly(ld)))
    for m in params["marks"]:
        if not m.get("block") or m["id"] in skip:
            continue
        D = np.minimum(D, _mark_dist(m, X, Y))
    return D


def _grid(params, step, margin=1.0):
    pts = np.array([p for w in params["walls"] for p in (w["a"], w["b"])] + [params["checks"]["from"], *params["checks"]["to"].values()])
    lo, hi = pts.min(0) - margin, pts.max(0) + margin
    i0, i1 = np.floor(lo / step).astype(int), np.ceil(hi / step).astype(int)
    return np.arange(i0[0], i1[0] + 1) * step, np.arange(i0[1], i1[1] + 1) * step


def path_widths(params, walls, extra=None, clear=None):
    """The widest route from checks.from to each goal: its narrowest clear
    width in metres (twice the distance to the nearest obstacle). A goal is
    reached at the roomiest grid point within "reach" of it. extra(X, Y):
    distance to further obstacles. clear: a dict that keeps the measured
    distances, for asking about several starts in the same rooms.
    Points are settled from the roomiest to the narrowest, so the first one
    settled near a goal has that goal's width; the search ends with the last goal."""
    cfg = params["checks"]
    gx, gy = _grid(params, cfg["grid"])
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    if clear and "D" in clear:
        D = clear["D"]
    else:
        D = obstacle_distance(params, walls, X, Y)
        if extra:
            D = np.minimum(D, extra(X, Y))
        if clear is not None:
            clear["D"] = D
    near, open_goals = {}, set(cfg["to"])
    for name, p in cfg["to"].items():
        for ij in np.argwhere(np.hypot(X - p[0], Y - p[1]) <= cfg["reach"]).tolist():
            near.setdefault(tuple(ij), []).append(name)
    width = dict.fromkeys(cfg["to"], 0.0)

    def node(p):
        return int(np.argmin(np.abs(gx - p[0]))), int(np.argmin(np.abs(gy - p[1])))

    start = node(cfg["from"])
    best = np.zeros(D.shape)
    best[start] = D[start]
    heap = [(-D[start], start)]
    while heap and open_goals:
        neg, (i, j) = heapq.heappop(heap)
        if -neg < best[i, j]:
            continue
        for name in near.get((i, j), ()):
            if name in open_goals:
                open_goals.remove(name)
                width[name] = 2 * float(-neg)
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1),
                     (i + 1, j + 1), (i - 1, j - 1), (i + 1, j - 1), (i - 1, j + 1)):
            if 0 <= a < len(gx) and 0 <= b < len(gy):
                c = min(-neg, D[a, b])
                if c > best[a, b]:
                    best[a, b] = c
                    heapq.heappush(heap, (-c, (a, b)))
    return width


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


def extent(walls):
    """Width and depth over all, wall faces included."""
    (x0, y0), (x1, y1) = _corners(walls)
    return x1 - x0, y1 - y0


def _corners(walls):
    P = np.array([w.point(s, k * w.thickness / 2) for w in walls
                  for s, k in ((w.skew_a * w.thickness / 2, 1), (-w.skew_a * w.thickness / 2, -1),
                               (w.length + w.skew_b * w.thickness / 2, 1), (w.length - w.skew_b * w.thickness / 2, -1))])
    return P.min(0), P.max(0)


def _in_room(outline, walls, X, Y):
    inside = np.zeros(X.shape, bool)
    for i in np.ndindex(X.shape):
        inside[i] = _inside_poly(outline, (X[i], Y[i]))
    return inside & (wall_distance([_closed(w) for w in walls], X, Y) > 0)


def _closed(w):
    """The wall without its openings."""
    from dataclasses import replace
    return replace(w, openings=[])


def room_sizes(params, walls, step=0.03):
    """{room: (shorter, longer) inside}: the usual distance between facing
    walls, measured along and across the room's longest side."""
    out = {}
    for r in params["roofs"]["rooms"]:
        P = np.array(r["outline"], float)
        E = np.roll(P, -1, 0) - P
        u = E[np.argmax(np.linalg.norm(E, axis=1))]
        u /= np.linalg.norm(u)
        half = np.linalg.norm(P - P.mean(0), axis=1).max()
        a = np.arange(-half, half + step, step)
        A, B = np.meshgrid(a, a, indexing="ij")
        c = P.mean(0)
        ins = _in_room(r["outline"], walls, c[0] + A * u[0] - B * u[1], c[1] + A * u[1] + B * u[0])
        dims = [float(np.median(n[n > 0])) * step for n in (ins.sum(0), ins.sum(1))]
        out[r["id"]] = tuple(sorted(dims))
    return out


def player_everywhere(params, walls):
    """Floor a player of checks.player's width could stand on but can't walk
    to from the street door: (square metres in all, largest pocket)."""
    cfg = params["checks"]
    gx, gy = _grid(params, cfg["grid"])
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    free = obstacle_distance(params, walls, X, Y) >= cfg["player"]["width"] / 2
    todo, seen = [], np.zeros(X.shape, bool)
    sizes = []

    def flood(i, j):
        todo.append((i, j))
        seen[i, j] = True
        n = 0
        while todo:
            a, b = todo.pop()
            n += 1
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < len(gx) and 0 <= d < len(gy) and free[c, d] and not seen[c, d]:
                    seen[c, d] = True
                    todo.append((c, d))
        return n * cfg["grid"] ** 2
    flood(int(np.argmin(np.abs(gx - cfg["from"][0]))), int(np.argmin(np.abs(gy - cfg["from"][1]))))
    inside = np.zeros(X.shape, bool)
    for r in [*params["roofs"]["rooms"], *params["courtyards"]]:
        for i in np.ndindex(X.shape):
            inside[i] |= _inside_poly(r["outline"], (X[i], Y[i]))
    for i, j in zip(*np.where(free & inside)):
        if not seen[i, j]:
            sizes.append(flood(i, j))
    return sum(sizes), max(sizes, default=0.0)


def roof_access(params, walls):
    """{roof: how it is reached, or None}: by steps or a ladder that end at
    its edge, or from a roof beside it that is."""
    cfg = params["checks"]
    rooms = {r["id"]: np.array(r["outline"], float) for r in params["roofs"]["rooms"]}
    half = max(w.thickness for w in walls) / 2

    def off(p, P):
        return min(_seg_dist(np.array(p, float), a, b) for a, b in zip(P, np.roll(P, -1, 0)))
    how = dict.fromkeys(rooms)
    for r in params["roofs"]["rooms"]:
        if r.get("open_edges") or r.get("open_spans"):
            how[r["id"]] = "from the level above"
    for st in params["stairs"]:
        if st.get("to_level"):
            continue
        f, a, b, c = stair_poly(st)
        d, land = np.array(st["dir"]), st.get("landing", st["tread"])
        top = [a, b, a - d * land, b - d * land]
        head_on = max(off(a, rooms[st["roof"]]), off(b, rooms[st["roof"]]))
        beside = max(off(a, rooms[st["roof"]]), off(top[2], rooms[st["roof"]]))
        if min(head_on, beside) <= half + cfg["roof_reach"]:
            how[st["roof"]] = f"steps {st['id']}"
    for ld in params.get("ladders", []):
        if off(ld["top"], rooms[ld["roof"]]) <= half + cfg["roof_reach"]:
            how[ld["roof"]] = f"ladder {ld['id']}"
    for _ in rooms:
        for k, P in rooms.items():
            if how[k]:
                continue
            for o, Q in rooms.items():
                if how[o] and o != k and _shared(P, Q) >= cfg["roof_joined"]:
                    how[k] = f"over the {o} roof"
    return how


def _shared(P, Q, step=0.05):
    """Length of the edge two outlines have in common."""
    n = 0
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = np.linalg.norm(b - a)
        for s in np.arange(step / 2, L, step):
            n += min(_seg_dist(a + (b - a) * s / L, c, d) for c, d in zip(Q, np.roll(Q, -1, 0))) < 0.05
    return n * step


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
    if "hiding" in cfg:
        print(f"[check] hiding space: {hidden_share(params, walls):.1%} of sight lines from the open front are stopped")
    if "roof_mat" in cfg:
        free, ok = roof_room(params)
        print(f"[check] main roof inside the parapets, past the landing: {free:.1f} m2; mat fits: {ok}")
        bad += [] if ok else ["roof mat"]
    if "player" in cfg:
        lost, pocket = player_everywhere(params, walls)
        print(f"[check] a player {cfg['player']['width']} m wide can't get to {lost:.2f} m2 of floor he would fit on")
        bad += [] if pocket <= cfg["player"]["pocket_max"] else ["floor out of reach"]
    if "roof_reach" in cfg:
        for roof, how in roof_access(params, walls).items():
            print(f"[check] roof {roof}: {how or 'NO WAY UP'}")
            bad += [] if how else [f"no way onto the {roof} roof"]
    if "plot" in params["preset"]:
        W, D = params["preset"]["plot"]
        lo, hi = _corners(walls)
        ok = min(lo) >= -1e-6 and hi[0] <= W and hi[1] <= D
        print(f"[check] stands from ({lo[0]:.2f}, {lo[1]:.2f}) to ({hi[0]:.2f}, {hi[1]:.2f}) on its {W} x {D} m plot; "
              f"{areas(params, walls)[0]:.1f} m2; rooms inside " +
              ", ".join(f"{k} {a:.2f} x {b:.2f} m" for k, (a, b) in room_sizes(params, walls).items()))
        bad += [] if ok else ["runs off its plot"]
    from .roofs import heights
    for st in params["stairs"]:
        F = np.array(stair_poly(st))
        T = np.stack(np.meshgrid(np.linspace(0.02, 0.98, 60), np.linspace(0.05, 0.95, 12)), -1).reshape(-1, 2)
        Q = F[0] + T[:, :1] * (F[1] - F[0]) + T[:, 1:] * (F[3] - F[0])
        if (wall_distance([_closed(w) for w in walls], Q[:, 0], Q[:, 1]) <= 0).mean() > 0.04:      # a slanted wall may clip a corner
            print(f"[check] steps {st['id']} run into a wall")
            bad.append(f"steps {st['id']} in a wall")
        if "guard" in st:                 # the block under a guarded landing: on the plot, off the other walls and the doorways
            from . import stairs
            B = stairs.guard_poly(st, params["roofs"]["parapet_thickness"])
            near = min((min(_seg_dist(np.asarray(o["at"], float), a, b) for a, b in zip(B, np.roll(B, -1, 0))) - o.get("width", params["doors"]["width"]) / 2, o["id"])
                       for o in params["openings"])
            plot = params.get("preset", {}).get("plot")
            ok = near[0] > 0.1 and (not plot or (B.min() >= 0 and (B.max(0) <= plot).all()))
            print(f"[check] guarded landing of {st['id']}: block {B.round(2).tolist()}; nearest opening {near[1]}, {near[0]:.2f} m clear")
            bad += [] if ok else [f"landing of {st['id']}"]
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
