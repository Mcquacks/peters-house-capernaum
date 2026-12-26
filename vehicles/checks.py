"""python -m vehicles.checks [KEY ...] : the buildings' walk test for boats and
carts (reach, bump, ghost, fall: see buildings/checks.py). A player walks round
every craft in every state it can be left standing in, and climbs aboard the
boats from inside, the way the game sets him on the floor boards."""

import sys

import numpy as np

from buildings.checks import G, TALL, Walk, seen_points

from .scenes import craft, settings, yard

SHUT = ("rowing", "swamped", "overturned", "stone", "animals")                # oars across the benches, or a full hold: nobody walks about inside
LOOSE = ("harness", "sail_set", "sheets", "rigging")                         # soft things: seen, never solid


def check(key, params, only=None, fill=None):
    """fill(yard, craft, state): puts the craft there; left out, it is built afresh."""
    c = craft(key)
    good = True
    for state in c.states:
        if only and state != only:
            continue
        y = yard(params, box=(-7, -5, 7, 5))
        fill(y, c, state) if fill else y.put(c, state)
        w = Walk(y, None, TALL)
        round_ = w.flood((0, -4.4) if key != "cargo" else (0, -4.6))
        cells = {}
        for i, j, z in round_:
            cells.setdefault((i, j), []).append(z)
        miss = []
        s = c.walk["goals"].get("floor") or c.walk["goals"].get("hold")
        if s and state not in SHUT and not (key == "cargo" and state == "sail_up"):
            inside = flood_from(w, s)
            for goal, p in c.walk["goals"].items():
                if goal.startswith("under"):
                    continue
                i, j = w.cell(p)
                if not any(-0.12 < z - p[2] < 0.4 for a in range(-3, 4) for d in range(-3, 4) for z in inside.get((i + a, j + d), ())):
                    miss.append(goal)
        else:
            for goal, p in c.walk["goals"].items():
                if len(p) > 2 and p[2] > 0.05:
                    continue
                i, j = w.cell(p)
                if not any((i + a, j + d) in cells for a in range(-3, 4) for d in range(-3, 4)):
                    miss.append(goal)
        # seen inside the body of a player walking round it
        occ = np.full((w.nx, w.ny), np.nan)
        for (i, j), z in cells.items():
            occ[i, j] = min(z)
        bump = {}
        pts = seen_points(y)
        for P, name in pts:
            if any(k in name for k in LOOSE):
                continue
            I, J = np.round((P[:, 0] - w.x0) / G).astype(int), np.round((P[:, 1] - w.y0) / G).astype(int)
            ok = (I >= 0) & (J >= 0) & (I < w.nx) & (J < w.ny)
            P, I, J = P[ok], I[ok], J[ok]
            f = occ[I, J]
            hit = (P[:, 2] > f + 0.47) & (P[:, 2] < f + TALL - 0.05)
            for x, u, z in P[hit][:: max(1, hit.sum() // 2000)]:
                bump.setdefault((round(x * 2) / 2, round(u * 2) / 2, name.split(".")[0]), []).append(round(float(z), 2))
        bump = {k: v for k, v in bump.items() if len(v) >= 3}
        # solid but not seen
        grid = set()
        for P, _ in pts:
            q = np.unique(np.floor(P / 0.2).astype(int), axis=0)
            grid.update(map(tuple, q.tolist()))
        ghost = {}
        for q, z0, z1, name in y.solid:
            for t in np.arange(0.05, q.exterior.length, 0.3):
                p = q.exterior.interpolate(t)
                k = np.floor(np.array([p.x, p.y, (z0 + z1) / 2]) / 0.2).astype(int)
                if not any((k[0] + a, k[1] + b, k[2] + d) in grid for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)):
                    ghost.setdefault(name, []).append((round(p.x, 1), round(p.y, 1), round((z0 + z1) / 2, 1)))
        fine = not (miss or bump or ghost)
        good &= fine
        print(f"{key}:{state:13s} {'OK' if fine else '  '} walked {len(cells)} cells" + (f" | MISSED {miss}" if miss else ""), flush=True)
        for k, v in sorted(bump.items(), key=lambda q: -len(q[1]))[:6]:
            print("     bump", k, len(v), v[0])
        for k, v in list(ghost.items())[:6]:
            print("     ghost", k, len(v), v[:3])
    return good


def flood_from(w, p):
    """Everywhere reached from a point inside a boat: (cell) -> heights. The gunwale is too high to step over by itself."""
    from collections import deque
    i, j = w.cell(p)
    s = [z for z in w.levels(i, j) if abs(z - p[2]) < 0.1]
    if not s:
        return {}
    seen, Q = {(i, j, s[0])}, deque([(i, j, s[0])])
    while Q:
        i, j, z = Q.popleft()
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + c
            if 0 <= u < w.nx and 0 <= v < w.ny:
                ok = [q for q in w.levels(u, v) if z - 1.2 < q <= z + 0.45]
                if ok and (u, v, max(ok)) not in seen:
                    seen.add((u, v, max(ok)))
                    Q.append((u, v, max(ok)))
    out = {}
    for i, j, z in seen:
        out.setdefault((i, j), []).append(z)
    return out


if __name__ == "__main__":
    from .boats import BOATS
    from .carts import CARTS
    p = settings()
    for k in sys.argv[1:] or [*BOATS, *CARTS]:
        key, _, st = k.partition(":")
        check(key, p, st or None)
