"""Stone walls that are not square: the plan a preset with mitred joints hands
to walls.build_stone_walls.

The masonry code lays every wall in its own straight frame (s along it, off
across it, z up). This module says where each wall's courses stop at their
ends, and gives each wall a gentle warp, put on every stone and on the mud
core alike, so nothing comes apart:
  * near an end the stones slant to follow the wall they meet;
  * courses and wall tops waver a little between corners and openings;
  * a bulge pushes the whole thickness of the wall out of line.
Outside corners get their own stack of blocky corner stones, and the mud behind
them, at free wall ends and beside doors is worn round.
All numbers come from the preset's stone_walls block.
"""

import dataclasses
import math
import random

import bmesh
import bpy
import numpy as np

from .layout import _cross, _inside_poly


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


class Plan:
    """walls: the same walls laid out for masonry. At a corner each runs on to
    the other's outer face (the two take turns there); where a wall butts
    against another's side it runs on to that wall's middle, so the mud cores
    join, and its stones stop at the face. Where a wall only bends, its two
    halves meet on the bend's middle line and their courses interlock."""

    BEND = math.cos(math.radians(45))      # straighter than this is a bend, not a corner
    levels = {}                            # each part's course heights, set by the masonry

    def __init__(self, walls, params, seed):
        self.sw = params["stone_walls"]
        self.styles, self.ends, self.warps, self.late, self.seed = {}, {}, {}, {}, seed
        specs = {w["id"]: w for w in params["walls"]}
        raw = {w.id: w for w in walls}
        self.walls = [self._stone_wall(w, specs, raw) for w in walls]
        by_id = {w.id: w for w in self.walls}
        for w in self.walls:
            for i in (0, 1):
                e = self.ends[w.id, i]
                if e:
                    e["B"] = by_id[e["to"]]
            self.settle(w)
        self.quoins, self.corner = [], {}
        for w in self.walls:
            for i in (0, 1):
                e = self.ends[w.id, i]
                if e and e["kind"] == "corner" and (w.id, i) not in self.corner:
                    self._stack_corner(w, i, random.Random(f"{seed}:corner:{w.id}:{i}"))
                elif not e:
                    self._stack_end(w, i, random.Random(f"{seed}:corner:{w.id}:{i}"))
        self.patch = None
        if "patch" in self.sw:
            p = dict(self.sw["patch"])
            w = by_id[p["wall"]]
            # Outline given from the wall's start on the plan.
            p["outline"] = [(s + self.shift[w.id], z) for s, z in p["outline"]]
            p["fill"] = merge(self.styles[w.id]["fill"], p["fill"])
            self.patch = p

    # ------------------------------------------------------------ geometry

    def _meets(self, w, key, specs, raw):
        """(id, 'corner' or 'butt', gap) for one end; None if it is free."""
        sp = specs[w.id]
        if f"join_{key}" in sp:
            j = sp[f"join_{key}"]
            return j["to"], j["how"], j.get("gap", 0.0)
        P = sp[key]
        odd = self._bend(w, P, specs, raw)
        if odd:
            return odd
        for o in specs.values():
            if o["id"] == w.id:
                continue
            if min(math.dist(P, o["a"]), math.dist(P, o["b"])) < 0.03:
                return o["id"], "corner", 0.0
        for o in specs.values():
            if o["id"] == w.id:
                continue
            u, r = raw[o["id"]].u, (P[0] - o["a"][0], P[1] - o["a"][1])
            if 0 < r[0] * u[0] + r[1] * u[1] < math.dist(o["a"], o["b"]) and abs(_cross(u, r)) < 0.03:
                return o["id"], "butt", 0.0
        return None

    def _bend(self, w, P, specs, raw):
        """How w ends where a wall bends at P, or where three or more walls
        end there; None for a plain corner of two."""
        away = {}
        for o in specs.values():
            u = raw[o["id"]].u
            if math.dist(P, o["a"]) < 0.03:
                away[o["id"]] = u
            elif math.dist(P, o["b"]) < 0.03:
                away[o["id"]] = (-u[0], -u[1])
        dot = lambda p, q: away[p][0] * away[q][0] + away[p][1] * away[q][1]
        others = [i for i in away if i != w.id]
        if not others or (len(others) == 1 and dot(w.id, others[0]) > -self.BEND):
            return None
        square = lambda ids: max(ids, key=lambda i: abs(_cross(w.u, raw[i].u)))
        top = max(raw[i].height for i in away)
        tall = [i for i in others if raw[i].height > top - 0.01]
        if w.height < top - 0.01:               # a lower wall runs up against the higher ones
            B = square(tall)
            if abs(_cross(w.u, raw[B].u)) > 0.5:
                return B, "butt", 0.0
            return B, "cap", 0.015
        if not tall:                            # the higher wall ends here, over the lower one that goes on
            return others[0], "free", raw[others[0]].thickness / 2
        p, q = min(((p, q) for p in [w.id, *tall] for q in [w.id, *tall] if p < q), key=lambda x: dot(*x))
        if dot(p, q) > -self.BEND:
            return tall[0], "corner", 0.0
        if w.id in (p, q):
            return (q if w.id == p else p), "bend", 0.0
        return square((p, q)), "butt", 0.0

    def _onto_corner(self, w, i, P, d, specs, raw):
        """Where a wall runs slantwise onto the corner of two others, its two
        faces reach different walls: how far from P the middle stops, and the
        slant of each face (right, left). Empty where there is no need for it."""
        boxes = []
        for o in specs.values():
            at = next((e for e in "ab" if math.dist(P, o[e]) < 0.03), None)
            if o["id"] != w.id and at:
                B = raw[o["id"]]
                v = np.array(B.u) * (1 if at == "a" else -1)          # away from the corner
                boxes.append((np.array(o[at], float), v, np.array((-v[1], v[0])), B.thickness / 2, B.length))
        if len(boxes) < 2:
            return {}

        def hit(off):                       # coming along the wall: the first box met
            best = None
            for c, v, n, half, L in boxes:
                p0, lo, hi = np.array(P) + np.array(w.n) * off - c, -9.0, 9.0
                for axis, a, b in ((v, -half, L), (n, -half, half)):
                    q, m = p0 @ axis, np.array(d) @ axis
                    if abs(m) < 1e-9:
                        lo, hi = (lo, hi) if a < q < b else (1.0, 0.0)
                    else:
                        lo, hi = max(lo, min((a - q) / m, (b - q) / m)), min(hi, max((a - q) / m, (b - q) / m))
                if lo < hi:
                    best = hi if best is None else max(best, hi)
            return best
        half = w.thickness / 2
        near = hit(0.0)
        # A face that misses both walls stops beside the corner's edge.
        edge = max(float((c - v * h + n * k * h - np.array(P)) @ np.array(d)) for c, v, n, h, _ in boxes for k in (-1, 1))
        x = [hit(off * half) for off in (-0.98, 0.98)]
        x = [min(edge, near) if q is None else q for q in x]
        sign = 1 if i == 0 else -1
        k = tuple(sign * (q - near) / (off * half) for q, off in zip(x, (-1, 1)))
        # Laid as before where that leaves no more than corner_stops of bare clay.
        e = self.ends[w.id, i]
        gone = max(abs(near + sign * off * half * q - e["near"] - sign * off * half * e["skew"]) for q, off in zip(k, (-1, 1)))
        return {"near": near, "skew": max(k, key=abs), "sides": k} if gone > self.sw["corner_stops"] else {}

    def tooth(self, w, i, z):
        """How far the course at height z runs past a bend (its other half
        falls short by as much), so that no joint goes straight up."""
        ids = tuple(sorted((w.id, self.ends[w.id, i]["to"])))
        n = int(np.searchsorted(self.levels.get(w.group, ()), z))
        rng = random.Random(f"{self.seed}:bend:{ids}:{n}")
        return rng.uniform(0.06, 0.17) * (1 if (n % 2 == 0) == (w.id == ids[0]) else -1)

    def _stone_wall(self, w, specs, raw):
        self.shift = getattr(self, "shift", {})
        sp = specs[w.id]
        pts, new = {"a": tuple(sp["a"]), "b": tuple(sp["b"])}, {}
        for i, (key, d) in enumerate((("a", w.u), ("b", (-w.u[0], -w.u[1])))):
            m = self._meets(w, key, specs, raw)
            if m is None:
                free = sp.get("extend", 0.0)
                new[key] = (pts[key][0] - d[0] * free, pts[key][1] - d[1] * free)
                self.ends[w.id, i] = None
                continue
            B = raw[m[0]]
            if m[1] == "free":
                new[key] = (pts[key][0] - d[0] * m[2], pts[key][1] - d[1] * m[2])
                self.ends[w.id, i] = None
                continue
            if m[1] in ("bend", "cap"):
                if m[1] == "bend":                  # the line halfway between the two halves
                    e = B.u if math.dist(pts[key], specs[B.id]["a"]) < 0.03 else (-B.u[0], -B.u[1])
                    v, near = (-(d[1] - e[1]), d[0] - e[0]), 0.0
                else:                               # the higher wall's end face
                    v, near = (-B.u[1], B.u[0]), B.thickness / 2 + m[2]
                new[key] = pts[key]
                self.ends[w.id, i] = {"to": m[0], "kind": "butt" if m[1] == "cap" else "bend", "near": near,
                                      "skew": -_cross(w.n, v) / _cross(w.u, v)}
                continue
            reach = B.thickness / 2 / abs(_cross(d, B.u))
            out = reach if m[1] == "corner" else 0.0
            new[key] = (pts[key][0] - d[0] * out, pts[key][1] - d[1] * out)
            # Slant: metres along the wall per metre to its left, on B's line.
            self.ends[w.id, i] = {"to": m[0], "kind": m[1], "near": out + reach + m[2],
                                  "skew": -_cross(w.n, B.u) / _cross(w.u, B.u)}
            if m[1] == "butt" and self.sw.get("corner_stops"):
                self.ends[w.id, i].update(self._onto_corner(w, i, pts[key], d, specs, raw))
        s = dataclasses.replace(w, a=new["a"], b=new["b"], ext=0.0, ext_b=0.0, skew_a=0.0, skew_b=0.0, openings=[])
        ops = [dataclasses.replace(o, s=s.project(w.point(o.s))[0]) for o in w.openings + w.blocked]
        s.blocked = []
        # A window let in later: the wall is laid as if it weren't there yet.
        s.openings, self.late[w.id] = [o for o in ops if not o.late], [o for o in ops if o.late]
        self.shift[w.id] = s.project(pts["a"])[0]
        st = self.sw
        for name in (w.group, w.id):
            st = merge(st, self.sw.get("styles", {}).get(name, {}))
        self.styles[w.id] = st
        return s

    def settle(self, w):
        """The wall's warp; it is calm round its openings, so it is worked
        out again (from the same waves) when a window is let in later."""
        self.warps[w.id] = self._warp(w, random.Random(f"{self.seed}:warp:{w.id}"))

    def _warp(self, w, rng):
        """The wall's warp, on arrays (s, off, z) in its frame."""
        st, H, L = self.styles[w.id], w.height, w.length
        wv = st["waver"]
        slants = []
        for i in (0, 1):
            e = self.ends[w.id, i]
            if e:
                stops = [o.lo if i == 0 else L - o.hi for o in w.openings]
                slants.append((i, e.get("sides", (e["skew"], e["skew"])), e["near"], max(e["near"] + 0.02, min([e["near"] + wv["slant_reach"], *stops]))))
        quiet = [(o.lo - wv["quiet"], o.hi + wv["quiet"]) for o in w.openings]
        near = [self.ends[w.id, i]["near"] if self.ends[w.id, i] else st["quoins"]["long"][1] for i in (0, 1)]
        quiet += [(-1.0, near[0]), (L - near[1], L + 1.0)]
        waves = [(rng.uniform(*wv["length"]), rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.0)) for _ in range(3)]
        tops = [(rng.uniform(*wv["length"]), rng.uniform(0, 2 * math.pi)) for _ in range(2)]
        bulge = self.sw.get("bulge_out") if self.sw.get("bulge_out", {}).get("wall") == w.id else None
        shift = self.shift[w.id]
        worn = [x for x in self.sw.get("slumps", []) if x["wall"] == w.id]     # where a wall top has fallen

        def warp(s, off, z):
            ds = np.zeros_like(s)
            for i, k, near, stop in slants:
                x = s if i == 0 else L - s
                ds = ds + off * np.where(off < 0, *k) * (1 - _smooth((x - near) / (stop - near)))
            calm = np.ones_like(s)
            for a, b in quiet:
                gap = np.maximum(np.maximum(a - s, s - b), 0.0)
                calm = calm * _smooth(gap / wv["fade"])
            zr = np.clip(z / H, 0.0, 1.0)
            lift = sum(a * np.sin(2 * math.pi * s / l + p + 2.0 * zr) for l, p, a in waves) / 3 * wv["course"] * np.sin(math.pi * zr)
            top = -(0.5 + 0.5 * sum(np.sin(2 * math.pi * s / l + p) for l, p in tops) / 2) * wv["top"] * zr ** 2
            do = np.zeros_like(s)
            if bulge:
                qs = np.abs(s - shift - bulge["at"][0]) / bulge["reach"][0]
                qz = np.abs(z - bulge["at"][1]) / bulge["reach"][1]
                r = np.clip(1 - np.hypot(qs, qz), 0.0, 1.0)
                do = bulge["depth"] * _smooth(r * bulge["fullness"])     # flat-topped, fading to nothing
            fell = np.zeros_like(s)
            for x in worn:
                r = np.clip(1 - np.abs(s - shift - x["at"]) / x["reach"], 0.0, 1.0)
                fell = np.maximum(fell, x["depth"] * _smooth(r) * np.clip((z - x["from"]) / (H - x["from"]), 0.0, 1.0))
            return s + ds, off + do, z + calm * (lift + top) - fell

        return warp

    # ------------------------------------------------------------ corners

    def _stack_corner(self, A, i, rng):
        """Corner stones for one outside corner, from the ground to the top.
        Each is a block whose two faces follow the two walls; the long side
        lies along one wall, then the other."""
        B = self.ends[A.id, i]["B"]
        E = np.array(A.ends[i])
        j = 0 if math.dist(E, B.a) < math.dist(E, B.b) else 1
        away = lambda w, k: np.array(w.u) * (1 if k == 0 else -1)
        dA, dB = away(A, i), away(B, j)
        # Each wall's outer side is the one its neighbour does not run to.
        sA = -1 if dB @ np.array(A.n) > 0 else 1
        sB = -1 if dA @ np.array(B.n) > 0 else 1
        pA = np.array(A.point(0.0, sA * A.thickness / 2))
        pB = np.array(B.point(0.0, sB * B.thickness / 2))
        x = _cross(pB - pA, B.u) / _cross(A.u, B.u)
        c = {"X": pA + np.array(A.u) * x, "dA": dA, "dB": dB, "A": A, "B": B, "stones": []}
        q, H = self.styles[A.id]["quoins"], min(A.height, B.height)
        room = lambda w, k: min([w.length] + [o.lo if k == 0 else w.length - o.hi for o in w.openings]) - q["keep_clear"]
        hs = self._heights(H, q, rng)
        n, z, turn = len(hs), 0.0, rng.randrange(2)
        for k, h in enumerate(hs):
            legs = [rng.uniform(*q["long"]), rng.uniform(*q["short"])]
            if k == n - 1:
                legs = [rng.uniform(*q["cap"]) for _ in legs]
            if (k + turn) % 2:
                legs.reverse()
            c["stones"].append({"z0": z, "z1": z + h, "A": min(legs[0], room(A, i)), "B": min(legs[1], room(B, j))})
            z += h
        self.quoins.append(c)
        self.corner[A.id, i] = {sA: [(s["z0"], s["z1"], s["A"]) for s in c["stones"]]}
        self.corner[B.id, j] = {sB: [(s["z0"], s["z1"], s["B"]) for s in c["stones"]]}

    def _heights(self, H, q, rng):
        """Heights of a stack of corner stones, adding up to H."""
        lo, hi = q["height"]
        if lo == hi:                     # squared masonry: corners in step with the courses
            n = round(H / lo)
            return [H / n] * n
        n = math.ceil(H / ((lo + hi) / 2))
        while True:
            hs = [rng.uniform(lo, hi) for _ in range(n)]
            hs = [h * H / sum(hs) for h in hs]
            if lo <= min(hs) and max(hs) <= hi:
                return hs

    def _stack_end(self, w, i, rng):
        """The free end of a wall: a block right through it, then two side by
        side, and so on; one block caps it."""
        q, t = self.styles[w.id]["quoins"], w.thickness
        c = {"X": np.array(w.point(0.0 if i == 0 else w.length, -t / 2)), "dA": np.array(w.u) * (1 if i == 0 else -1),
             "dB": np.array(w.n), "A": w, "B": None, "stones": []}
        z, hs, faces = 0.0, self._heights(w.height, q, rng), {-1: [], 1: []}
        for k, h in enumerate(hs):
            if (len(hs) - 1 - k) % 2 == 0:
                a = rng.uniform(*q["short"])
                c["stones"].append({"z0": z, "z1": z + h, "A": a, "from": 0.0, "B": t, "ends": (1, 1)})
                a = (a, a)
            else:
                m, a = t * rng.uniform(*q["split"]), (rng.uniform(*q["long"]), rng.uniform(*q["short"]))
                a = a if rng.random() < 0.5 else a[::-1]
                c["stones"].append({"z0": z, "z1": z + h, "A": a[0], "from": 0.0, "B": m, "ends": (1, 0)})
                c["stones"].append({"z0": z, "z1": z + h, "A": a[1], "from": m, "B": t, "ends": (0, 1)})
            faces[-1].append((z, z + h, a[0]))
            faces[1].append((z, z + h, a[1]))
            z += h
        self.quoins.append(c)
        self.corner[w.id, i] = faces

    def lay_quoins(self, rng):
        """Yield every corner stone as (group, shape, matrix, centre, shade,
        its box as the masonry's fill pass wants it)."""
        self.quoin_meshes = []
        for c in self.quoins:
            A, st = c["A"], self.styles[c["A"].id]
            q = st["quoins"]
            if "cut" in q:                       # squared by a mason, like the blocks of the wall
                from .walls import _make_cut_prototypes
                shapes = _make_cut_prototypes(len(c["stones"]), q["cut"], rng)
            else:
                shapes = quoin_shapes(len(c["stones"]), q, rng)
            for s, shape in zip(c["stones"], shapes):
                pa, pb = rng.uniform(*q["proud"]), rng.uniform(*q["proud"])
                gap = rng.uniform(*q["gap"])
                # Across the second wall's direction: from b0 to b1, proud of
                # the faces and a joint short of a neighbour.
                e0, e1 = s.get("ends", (1, None))
                b0 = s.get("from", 0.0) - pb if e0 else s["from"] + gap / 2
                b1 = s["B"] + (0.0 if e1 is None else pb if e1 else -gap / 2)
                la, lb, h = s["A"] + pa, b1 - b0, s["z1"] - s["z0"] - gap
                M = np.array([[*(c["dA"] * la), 0.0], [*(c["dB"] * lb), 0.0], [0.0, 0.0, h]]).T
                if np.linalg.det(M) < 0:
                    M = M[:, [1, 0, 2]]
                a = np.radians([rng.uniform(-q["turn_deg"], q["turn_deg"]) for _ in range(3)])
                R = np.array([[1, -a[2], a[1]], [a[2], 1, -a[0]], [-a[1], a[0], 1]])   # a small turn
                ctr = c["X"] + c["dA"] * (la / 2 - pa) + c["dB"] * (b0 + b1) / 2
                zc = s["z0"] + gap / 2 + h / 2
                M = R @ M
                ctr = np.array([*ctr, zc])
                self.quoin_meshes.append((shape[0] @ M.T + ctr, shape[1]))
                shade = 1 + st["colors"]["basalt_variation"] * rng.uniform(-1, 1)
                yield A.group, shape, M, ctr, shade, (ctr[0], ctr[1], zc, *c["dA"], la / 2, lb / 2, h / 2, A.id)

    def leg(self, w, i, side, z0, z1):
        """How far the corner stones reach along one face of wall w between
        two heights; None where that face has none."""
        if (w.id, i) not in self.corner:
            return None
        stones = self.corner[w.id, i].get(side)
        if stones is None:
            return None
        return max([l for a, b, l in stones if min(b, z1) - max(a, z0) > 0.03], default=0.0)

    def corner_marks(self, w):
        """(side, s, z, half length, half height) of corner stones on w."""
        for i in (0, 1):
            if (w.id, i) in self.corner:
                for side, (a, b, l) in ((sd, x) for sd, stones in self.corner[w.id, i].items() for x in stones):
                    yield side, l / 2 if i == 0 else w.length - l / 2, (a + b) / 2, l / 2, (b - a) / 2

    # ----------------------------------------------------- used by the masonry

    def limit(self, w, i, k, z1):
        """Like walls._end_limit, at true angles."""
        free = 0.0 if i == 0 else w.length
        e = self.ends[w.id, i]
        if e is None:
            return free, "plain"        # its own stack of end stones
        if e["kind"] == "bend":
            t = self.tooth(w, i, z1 - 0.05)
            return (-t if i == 0 else w.length + t), "plain"
        if e["B"].height < z1 - 0.01:
            return free, "through"
        near = e["near"] if i == 0 else w.length - e["near"]
        if e["kind"] == "butt":
            return near, "plain"
        return near, "plain"            # the corner stones take the rest

    def fill_end(self, w, i, z1):
        """How far the gap-filling runs at an end that meets a wall, else None."""
        e = self.ends[w.id, i]
        if e is None or e["B"].height < z1 - 0.01:
            return None
        if e["kind"] == "bend":
            return self.limit(w, i, 0, z1)[0]
        d = e["near"] if e["kind"] == "butt" else self.styles[w.id]["quoins"]["fill_from"]
        return d if i == 0 else w.length - d

    def beam_margin(self, w, i):
        """Extra a door beam keeps from a wall it doesn't meet squarely."""
        e = self.ends[w.id, i]
        return abs(e["skew"]) * w.thickness / 2 + 0.01 if e else 0.0

    def face_s(self, w, S, side):
        """Where points S along the wall really lie on one face."""
        t = np.full(len(S), side * w.thickness / 2)
        return self.warps[w.id](np.asarray(S, float), t, np.full(len(S), 0.5))[0]

    def world(self, w, V):
        """Warp world points (N, 3) that belong to wall w."""
        a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
        r = V[:, :2] - a
        s, off, z = self.warps[w.id](r @ u, r @ n, V[:, 2])
        out = np.empty_like(V)
        out[:, :2] = a + np.outer(s, u) + np.outer(off, n)
        out[:, 2] = z
        return out

    def in_patch(self, w, side, s, z):
        p = self.patch
        return bool(p) and p["wall"] == w.id and p["side"] == side and _inside_poly(p["outline"], (s, z))


def grid_box(bm, w, warp, s0, s1, z0, z1, half, step):
    """A box of wall (s0..s1, z0..z1, half thickness) cut into cells no longer
    than step and warped, so it bends with the stones."""
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
        return
    S = np.linspace(s0, s1, max(1, math.ceil((s1 - s0) / step)) + 1)
    Z = np.linspace(z0, z1, max(1, math.ceil((z1 - z0) / step)) + 1)
    ns, nz = len(S) - 1, len(Z) - 1
    vs = {}

    def v(i, o, j):
        if (i, o, j) not in vs:
            s, off, z = warp(np.array([S[i]]), np.array([half * o]), np.array([Z[j]]))
            vs[i, o, j] = bm.verts.new((*w.point(float(s[0]), float(off[0])), float(z[0])))
        return vs[i, o, j]

    for i in range(ns):
        for j in range(nz):
            bm.faces.new((v(i, -1, j), v(i + 1, -1, j), v(i + 1, -1, j + 1), v(i, -1, j + 1)))
            bm.faces.new((v(i + 1, 1, j), v(i, 1, j), v(i, 1, j + 1), v(i + 1, 1, j + 1)))
        bm.faces.new((v(i, 1, 0), v(i + 1, 1, 0), v(i + 1, -1, 0), v(i, -1, 0)))
        bm.faces.new((v(i, -1, nz), v(i + 1, -1, nz), v(i + 1, 1, nz), v(i, 1, nz)))
    for j in range(nz):
        bm.faces.new((v(0, 1, j), v(0, -1, j), v(0, -1, j + 1), v(0, 1, j + 1)))
        bm.faces.new((v(ns, -1, j), v(ns, 1, j), v(ns, 1, j + 1), v(ns, -1, j + 1)))


def quoin_shapes(count, cfg, rng):
    """Blocky, weathered corner stones: a lopsided block with its corners
    rounded off. Convex by construction (the surface points of a rounded
    hull, hulled again). Fits [-0.5, 0.5]^3."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=cfg["subdivisions"], radius=1.0)
    D = np.array([v.co[:] for v in bm.verts], float)
    bm.free()
    D = np.sign(D) * np.abs(D) ** cfg["edge_detail"]         # more points where it curves
    D /= np.linalg.norm(D, axis=1)[:, None]
    out = []
    for _ in range(count):
        P = [[sx * (1 - rng.uniform(*cfg["knock"])), sy * (1 - rng.uniform(*cfg["knock"])), sz * (1 - rng.uniform(*cfg["knock"]))]
             for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        for _ in range(cfg["bumps"]):
            p = [rng.uniform(-0.7, 0.7) for _ in range(3)]
            p[rng.randrange(3)] = rng.choice((-1, 1)) * rng.uniform(0.92, 1.04)
            P.append(p)
        P = np.array(P)
        dots = np.maximum(D @ P.T, 0.0)
        h = (dots ** cfg["round"]).sum(1) ** (1 / cfg["round"])
        V = ((dots / h[:, None]) ** (cfg["round"] - 1)) @ P
        bm = bmesh.new()
        for v in V:
            bm.verts.new(v)
        bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.verts.index_update()
        V = np.array([v.co[:] for v in bm.verts], float)
        F = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
        bm.free()
        lo, hi = V.min(0), V.max(0)
        out.append(((V - (lo + hi) / 2) / (hi - lo), F))
    return out


def _arc(x, y, r, dx, dy, rng, rough, n=5):
    """Points rounding the corner (x, y) of a shape lying toward (dx, dy),
    from the side along x to the side along y, worn in here and there."""
    out = []
    for a in np.linspace(math.pi / 2, 0.0, n + 1):
        k = r - (rng.uniform(0, rough) if 0.01 < a < 1.56 else 0.0)
        out.append((x + dx * (r - k * math.cos(a)), y + dy * (r - k * math.sin(a))))
    return out


def _prism(bm, rings):
    """Skin a stack of rings (equal numbers of 3D points)."""
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])


def _levels(z0, z1, step):
    return np.linspace(z0, z1, max(1, round((z1 - z0) / step)) + 1)


def mud_piece(bm, plan, w, core, s0, s1, z0, z1, doors, free=()):
    """One piece of the mud core. Where it meets an outside corner it stops
    short (corner_mud rounds that off); at a free end or beside a door its
    edges are worn round."""
    st = plan.styles[w.id]
    for i in (0, 1):                 # above a lower wall it meets, the end is a free end
        e = plan.ends[w.id, i]
        at_end = s0 < 1e-6 if i == 0 else s1 > w.length - 1e-6
        if at_end and e and e["kind"] == "corner" and i not in free and z1 > e["B"].height + 0.05:
            h = e["B"].height
            if z0 < h:
                mud_piece(bm, plan, w, core, s0, s1, z0, h, doors, (*free,))
            return mud_piece(bm, plan, w, core, s0, s1, max(z0, h), z1, doors, (*free, i))
    q, half = st["worn_mud"], core.thickness / 2
    back, over = q["reach"], 0.02
    warp = plan.warps[w.id]
    for i in (0, 1):
        pos = s0 if i == 0 else s1
        d = 1 if i == 0 else -1
        at_end = pos < 1e-6 if i == 0 else pos > w.length - 1e-6
        e = plan.ends[w.id, i] if i not in free else None
        door = next((o for o in doors if abs((o.hi if i == 0 else o.lo) - pos) < 1e-6), None)
        if at_end and e and e["kind"] == "corner":
            B = e["B"]
            pos += d * (plan.styles[B.id]["mud_inset"] / abs(_cross(w.u, B.u)) + back)
        elif at_end and e and e["kind"] == "bend":
            pos -= d * 0.004                         # the two halves of the core touch
        elif at_end and e:
            pos += d * st["mud_end_inset"]
        elif at_end or door:
            pos += d * (st["mud_end_inset"] if at_end else 0.0)
            rng = random.Random(f"{w.id}:{i}:{pos:.3f}:mud")
            rings = []
            for z in _levels(z0, z1, q["step"]):
                sharp = door and z > door.height - 0.03      # over the door the wall runs on
                r = [0.004 if sharp else rng.uniform(*q["radius"]) for _ in (0, 1)]
                rough = 0.0 if sharp else q["rough"]
                P = [(pos + d * (back + over), -half), *_arc(pos, -half, r[0], d, 1, rng, rough),
                     *_arc(pos, half, r[1], d, -1, rng, rough)[::-1], (pos + d * (back + over), half)]
                a = np.array(P)
                S, O, Z = warp(a[:, 0], a[:, 1], np.full(len(a), z))
                rings.append([(*w.point(float(x), float(y)), float(t)) for x, y, t in zip(S, O, Z)])
            _prism(bm, rings)
            pos += d * back
        if i == 0:
            s0 = pos
        else:
            s1 = pos
    grid_box(bm, core, warp, s0, s1, z0, z1, half, st["waver"]["mesh_step"])


def corner_mud(bm, plan, group):
    """The rounded mud behind the corner stones."""
    for c in plan.quoins:
        A, B = c["A"], c["B"]
        if A.group != group or not B:
            continue
        st = plan.styles[A.id]
        q = st["worn_mud"]
        sin = abs(_cross(A.u, B.u))
        x, y = plan.styles[B.id]["mud_inset"] / sin, st["mud_inset"] / sin
        rng = random.Random(f"{A.id}:{B.id}:mud")
        far = q["reach"] + 0.02
        rings = []
        for z in _levels(0.0, min(A.height, B.height) - plan.sw["mud_top_inset"], q["step"]):
            P = [(x + far, y), *_arc(x, y, rng.uniform(*q["radius"]), 1, 1, rng, q["rough"]), (x, y + far), (x + far, y + far)]
            rings.append([(*(c["X"] + c["dA"] * a + c["dB"] * b), z) for a, b in P])
        _prism(bm, rings)


def patch_mud(bm, plan, w):
    """Fresh mud of a wall repair: a slab over the core, nearer the face."""
    p, st = plan.patch, plan.styles[w.id]
    P = p["outline"]
    d0, d1 = w.thickness / 2 - st["mud_inset"] - 0.02, w.thickness / 2 - p["mud_inset"]
    rows = []
    for d in (d0, d1):
        s, off, z = plan.warps[w.id](np.array([q[0] for q in P]), np.full(len(P), p["side"] * d), np.array([q[1] for q in P]))
        rows.append([bm.verts.new((*w.point(a, b), c)) for a, b, c in zip(s, off, z)])
    faces = [bm.faces.new(rows[1]), bm.faces.new(rows[0][::-1])]
    n = len(P)
    faces += [bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i])) for i in range(n)]
    return [v for r in rows for v in r]


def bulged_low_poly(plan, segs, collection, step, corner=0.05):
    """Give the plain box version of the bulging wall the same bulge. corner:
    how far past the wall's end its outer face may reach (slanted corners)."""
    b = plan.sw["bulge_out"]
    w = next(x for x in segs if x.id == b["wall"])
    for o in collection.objects:
        if not o.name.startswith(f"walls_{w.group}"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        a, u, n = np.array(w.a), np.array(w.u), np.array(w.n)
        s0 = w.ext                      # the plan's start of the wall
        near = [f for f in bm.faces if all(abs((np.array(v.co[:2]) - a) @ n) < w.thickness / 2 + 0.02
                                           and -max(0.4, corner) < (np.array(v.co[:2]) - a) @ u < w.length + corner for v in f.verts)]
        edges = {e for f in near for e in f.edges}
        geom = near + list(edges) + list({v for f in near for v in f.verts})
        A, Z = b["at"]
        rs, rz = b["reach"]
        cuts = [((*w.point(A + rs * k), 0.0), (*u, 0.0)) for k in np.arange(-1, 1.01, step)]
        cuts += [((0.0, 0.0, Z + rz * k), (0.0, 0.0, 1.0)) for k in np.arange(-1, 1.01, step) if 0.02 < Z + rz * k < w.height - 0.02]
        for co, no in cuts:
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
            geom = r["geom"]
        for v in {x for x in geom if isinstance(x, bmesh.types.BMVert)}:
            s = (np.array(v.co[:2]) - a) @ u - s0
            q = max(0.0, 1 - math.hypot((s - A) / rs, (v.co.z - Z) / rz))
            d = b["depth"] * float(_smooth(q * b["fullness"]))
            v.co.x += n[0] * d
            v.co.y += n[1] * d
        bm.to_mesh(o.data)
        bm.free()


def build_post(params, collection, seed):
    """The timber that props the bulge: a rough pole planted in the ground,
    its head cut where it meets the stones."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from .walls import set_point_colors
    c = params["stone_walls"]["prop"]
    A, B = Vector(c["from"]), Vector(c["to"])
    d = (B - A).normalized()
    stones = bpy.data.objects[f"wall_stones_{c['group']}"].data
    tree = BVHTree.FromPolygons([v.co[:] for v in stones.vertices], [p.vertices[:] for p in stones.polygons])
    # The pole's head stops where its middle line has gone 'bite' into a stone.
    hit = tree.ray_cast(A, d, 4.0)
    if hit[0] is None:
        raise ValueError("the prop post never reaches the wall")
    end = hit[0] + d * c["bite"]
    start = A - d * (c["planted"] / d.z)
    rng = random.Random(f"{seed}:prop")
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    rings, k, m = [], c["sides"], c["rings"]
    ph = [rng.uniform(0.92, 1.08) for _ in range(k)]
    for i in range(m + 1):
        f = i / m
        o = start.lerp(end, f) + (side * math.sin(f * 5 + 1) + up * math.sin(f * 3)) * c["bend"] * math.sin(math.pi * f)
        r = c["radius"][0] + (c["radius"][1] - c["radius"][0]) * f
        rings.append([o + (side * math.cos(a) + up * math.sin(a)) * r * ph[j] * rng.uniform(0.96, 1.04)
                      for j, a in enumerate(np.linspace(0, 2 * math.pi, k, endpoint=False))])
    V = [tuple(p) for r in rings for p in r]
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m) for j in range(k)]
    F += [tuple(range(k))[::-1], tuple(range(m * k, (m + 1) * k))]
    me = bpy.data.meshes.new("wall_prop_post")
    me.from_pydata(V, [], F)
    me.update()
    me.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in me.polygons])
    set_point_colors(me, [(*params["stone_walls"]["colors"]["timber"], 1.0)] * len(V))
    ob = bpy.data.objects.new("wall_prop_post", me)
    collection.objects.link(ob)
    return ob
