"""Layout: turns params.json into straight wall segments with openings.

No Blender code lives here, so the layout can be checked without bpy.

A wall is a straight centreline a -> b with a thickness and a height. Walls
need not be axis-aligned: the excavated block is skewed. Distances along a
wall ("s") are measured from a, after a is pulled back by the end extension.
"""

import copy
import json
import math
import os
from dataclasses import dataclass, field


@dataclass
class Opening:
    id: str
    kind: str          # 'door' or 'window'
    s: float           # centre, distance along the wall from its start
    width: float
    sill: float        # bottom of the gap above ground (0 for doors)
    height: float      # height of the gap
    label: str = ""
    late: bool = False # let into the wall after its stones were laid
    blocked: bool = False  # an old doorway, walled up again: jambs and lintel show
    beam: bool = False     # a wide window with a timber beam over it, as doors have (a shop front)
    rest: float = None     # how far its lintel reaches past the gap at each side (None: as all the others)

    @property
    def lo(self):
        return self.s - self.width / 2

    @property
    def hi(self):
        return self.s + self.width / 2


@dataclass
class Wall:
    id: str
    group: str         # mesh object the wall is built into
    kind: str          # 'room', 'court' or 'stub'
    a: tuple           # start of the centreline, after end extension
    b: tuple           # end of the centreline, after end extension
    thickness: float
    height: float
    ext: float = 0.0   # how far a and b were pushed out past the measured ends
    ext_b: float = None     # the same for b alone, when the two ends differ
    skew_a: float = 0.0     # slanted ends: metres further along the wall per metre
    skew_b: float = 0.0     # across it (0 = cut square)
    openings: list = field(default_factory=list)
    blocked: list = field(default_factory=list)     # openings walled up again

    @property
    def ends(self):
        """The measured (unextended) end points, start then end."""
        return self.point(self.ext), self.point(self.length - (self.ext if self.ext_b is None else self.ext_b))

    @property
    def length(self):
        return math.dist(self.a, self.b)

    @property
    def u(self):
        """Unit vector along the wall."""
        L = self.length
        return ((self.b[0] - self.a[0]) / L, (self.b[1] - self.a[1]) / L)

    @property
    def n(self):
        """Unit vector across the wall (u turned 90 degrees anticlockwise)."""
        ux, uy = self.u
        return (-uy, ux)

    def point(self, s, off=0.0):
        """Point s along the wall, off across it (positive = left of a->b)."""
        (ux, uy), (nx, ny) = self.u, self.n
        return (self.a[0] + ux * s + nx * off, self.a[1] + uy * s + ny * off)

    def project(self, p):
        """Distance along the wall of the point nearest to p, and how far off it p is."""
        ux, uy = self.u
        dx, dy = p[0] - self.a[0], p[1] - self.a[1]
        s = dx * ux + dy * uy
        nx, ny = self.n
        return s, abs(dx * nx + dy * ny)


DEFAULT_PRESET = "peters_house"
# What makes one house different from another. A preset must bring its own of
# each, so that no part of Peter's layout is built into another house.
HOUSE_KEYS = ("walls", "openings", "labels", "courtyards", "stairs", "ground")


def preset_names(root):
    """Peter's house (params.json itself), then every file in presets/."""
    folder = os.path.join(root, "presets")
    found = sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json")) if os.path.isdir(folder) else []
    return [DEFAULT_PRESET] + found


def _merge(base, over):
    """base with over laid on top: dicts merge, everything else replaces."""
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def tweaked(params, tweak):
    """What a mirrored house has otherwise than the first, written in the
    first house's own places: "set" is laid over its settings, "things" over
    its household things by id (null leaves the thing out), "pegs" over its pegs."""
    out = copy.deepcopy(_merge(params, tweak.get("set", {})))
    todo, items = dict(tweak.get("things", {})), []
    for it in out["home"]["items"]:
        new = todo.pop(it["id"], {})
        if new is not None:
            items.append({**it, **new})
    for g in out["home"]["pegs"]:
        g.update(tweak.get("pegs", {}).get(g["id"], {}))
    if todo:
        raise ValueError(f"no such things to change: {sorted(todo)}")
    out["home"]["items"] = items
    return out


def load_params(root, preset=DEFAULT_PRESET):
    """params.json holds the shared settings and Peter's layout; any other
    preset is presets/<name>.json laid over it. A preset with a "base" is laid
    over presets/shared/<base>.json first."""
    with open(os.path.join(root, "params.json"), encoding="utf-8") as f:
        params = json.load(f)
    if preset == DEFAULT_PRESET:
        return params
    with open(os.path.join(root, "presets", f"{preset}.json"), encoding="utf-8") as f:
        over = json.load(f)
    if "mirror_of" in over:         # the same plan with left and right changed over
        from .mirror import mirrored
        first = tweaked(load_params(root, over["mirror_of"]), over.pop("tweak", {}))
        return _merge(mirrored(first, {w.id: w.length for w in build_layout(copy.deepcopy(first))}), over)
    if "base" in over:              # settings shared by several houses
        with open(os.path.join(root, "presets", "shared", f"{over['base']}.json"), encoding="utf-8") as f:
            over = _merge(json.load(f), over)
    sw = over.get("stone_walls", {})
    if "palette" in sw:             # the local stone: basalt by the lake, limestone in the hills
        over = _merge(over, sw["palettes"][sw["palette"]])
    missing = [k for k in HOUSE_KEYS if k not in over] + \
        ([] if "rooms" in over.get("roofs", {}) else ["roofs.rooms"])
    if missing:
        raise ValueError(f"preset {preset} must have its own: {', '.join(missing)}")
    return _merge(params, over)


def _make_wall(params, w):
    d = params["walls_default"]
    t = w.get("thickness", d["thickness"])
    h = w.get("height", d[f"{w['kind']}_height"])
    ax, ay = w["a"]
    bx, by = w["b"]
    L = math.dist((ax, ay), (bx, by))
    ux, uy = (bx - ax) / L, (by - ay) / L
    # Extend both ends by half the thickness so that walls meeting at a
    # corner or a T overlap instead of leaving a notch.
    e = w.get("extend", t / 2)
    a = (ax - ux * e, ay - uy * e)
    b = (bx + ux * e, by + uy * e)
    return Wall(w["id"], w["group"], w["kind"], a, b, t, h, e)


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _cut(P, d, h, line):
    """Where a wall leaving P along d is cut by a line (point, direction):
    (distance along d at the centreline, change per metre to the left of d)."""
    Q, v = line
    n = (-d[1], d[0])
    k = _cross(d, v)
    return _cross((Q[0] - P[0], Q[1] - P[1]), v) / k, -_cross(n, v) / k


STRAIGHT_ON = math.radians(30)    # walls that bend less than this are cut on the bend's bisector


def _joint_cut(P, d, wall, others):
    """The cut that closes one wall's end at P, where others = [(kind, wall,
    direction)]: 'end' for walls that end there too, 'side' for one it runs into."""
    h = wall.thickness / 2
    side = next((o for o in others if o[0] == "side"), None)
    if side:                                    # butt against the near face
        _, w, v = side
        nv = (-v[1], v[0])
        k = math.copysign(w.thickness / 2, d[0] * nv[0] + d[1] * nv[1])
        return _cut(P, d, h, ((P[0] + nv[0] * k, P[1] + nv[1] * k), v))
    if len(others) == 2:                        # the straightest two join; the third runs into them
        (_, _, e), (_, _, f) = others
        if e[0] * f[0] + e[1] * f[1] < min(d[0] * e[0] + d[1] * e[1], d[0] * f[0] + d[1] * f[1]):
            return 0.0, 0.0
        others = [min(others, key=lambda o: d[0] * o[2][0] + d[1] * o[2][1])]
    _, w, e = others[0]
    if d[0] * e[0] + d[1] * e[1] < -math.cos(STRAIGHT_ON):
        c = (d[0] - e[0], d[1] - e[1])
        return _cut(P, d, h, (P, (-c[1], c[0])))
    # A corner: both walls end on the line from the inner to the outer corner.
    g, pts = w.thickness / 2, []
    for s in (1, -1):
        A = (P[0] - s * h * -d[1], P[1] - s * h * d[0])
        B = (P[0] + s * g * -e[1], P[1] + s * g * e[0])
        t = _cross((B[0] - A[0], B[1] - A[1]), e) / _cross(d, e)
        pts.append((A[0] + d[0] * t, A[1] + d[1] * t))
    return _cut(P, d, h, (pts[0], (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])))


def _mitre(walls, specs, tol=0.03):
    """Close every corner exactly, whatever its angle: walls that meet end to
    end share a slanted cut, and a wall that runs into another stops at its
    face. Free ends keep their 'extend' (0 unless given)."""
    ends = {}
    for w, sp in zip(walls, specs):
        a, b = tuple(sp["a"]), tuple(sp["b"])
        L = math.dist(a, b)
        ends[w.id] = (a, b, ((b[0] - a[0]) / L, (b[1] - a[1]) / L), L)
    cuts = {}
    for w in walls:
        a, b, u, _ = ends[w.id]
        for key, P, d in (("a", a, u), ("b", b, (-u[0], -u[1]))):
            met = []
            for o in walls:
                if o is w:
                    continue
                oa, ob, ou, oL = ends[o.id]
                if math.dist(P, oa) < tol:
                    met.append(("end", o, ou))
                elif math.dist(P, ob) < tol:
                    met.append(("end", o, (-ou[0], -ou[1])))
                else:
                    r = (P[0] - oa[0], P[1] - oa[1])
                    s = r[0] * ou[0] + r[1] * ou[1]
                    if 0 < s < oL and abs(_cross(ou, r)) < tol:
                        met.append(("side", o, ou))
            cuts[w.id, key] = _joint_cut(P, d, w, met) if met else None
    for w, sp in zip(walls, specs):
        a, b, u, _ = ends[w.id]
        free = sp.get("extend", 0.0)
        ca, ka = cuts[w.id, "a"] or (-free, 0.0)
        cb, kb = cuts[w.id, "b"] or (-free, 0.0)
        w.a = (a[0] + u[0] * ca, a[1] + u[1] * ca)
        w.b = (b[0] - u[0] * cb, b[1] - u[1] * cb)
        w.ext, w.ext_b, w.skew_a, w.skew_b = -ca, -cb, ka, kb


def attach(params, walls):
    """Marks and stairs that name a "wall" are set against its face, on the
    side their point is on, at the wall's own angle. "gap" is the space left
    to the face and "turn" an extra turn in degrees."""
    by_id = {w.id: w for w in walls}
    for it in [*params.get("marks", []), *params["stairs"], *params.get("ladders", [])]:
        if "wall" not in it:
            continue
        w = by_id[it["wall"]]
        p = it["at"]
        s, _ = w.project(p)
        c = w.point(s)
        side = 1 if (p[0] - c[0]) * w.n[0] + (p[1] - c[1]) * w.n[1] > 0 else -1
        n = (w.n[0] * side, w.n[1] * side)
        off = w.thickness / 2 + it.get("gap", 0.0)
        if "risers" in it:              # a stair: "toward" tells which way along the wall it climbs
            k = it["toward"]
            it["foot"], it["out"] = [c[0] + n[0] * off, c[1] + n[1] * off], list(n)
            it["dir"] = [w.u[0] * k, w.u[1] * k]
        elif "lean" in it:              # a ladder: its foot stands "lean" away from the wall
            it["top"], it["out"] = [c[0] + n[0] * off, c[1] + n[1] * off], list(n)
            it["foot"] = [it["top"][0] + n[0] * it["lean"], it["top"][1] + n[1] * it["lean"]]
        else:
            off += it["size"][1] / 2
            it["at"] = [c[0] + n[0] * off, c[1] + n[1] * off]
            it["rot"] = math.degrees(math.atan2(w.u[1], w.u[0])) + it.get("turn", 0.0)


def build_layout(params):
    """Return all walls with their openings attached and checked."""
    walls = [_make_wall(params, w) for w in params["walls"]]
    if params.get("joints") == "mitred":
        _mitre(walls, params["walls"])
    by_id = {w.id: w for w in walls}

    d, win = params["doors"], params["windows"]
    for o in params["openings"]:
        wall = by_id.get(o["wall"])
        if wall is None:
            raise ValueError(f"opening {o['id']}: unknown wall {o['wall']}")
        s, off = wall.project(o["at"])
        if off > wall.thickness * 1.5:
            raise ValueError(f"opening {o['id']}: point {o['at']} is {off:.2f} m off wall {wall.id}")
        if o["kind"] == "door":
            op = Opening(o["id"], "door", s, o.get("width", d["width"]), o.get("sill", 0.0),       # a door onto a lane higher up has a sill
                         o.get("height", d["height"]), o.get("label", ""))
        else:
            op = Opening(o["id"], "window", s, o.get("width", win["width"]),
                         o.get("sill", win["sill"]), o.get("height", win["height"]),
                         o.get("label", ""), o.get("late", False))
        # The gap must lie inside the wall and below its top.
        if op.lo < 0 or op.hi > wall.length:
            raise ValueError(f"opening {op.id} runs past the end of {wall.id}")
        if op.sill + op.height > wall.height:
            raise ValueError(f"opening {op.id} is taller than {wall.id}")
        op.blocked, op.beam = o.get("blocked", False), o.get("beam", False)
        op.rest = o.get("rest")
        (wall.blocked if op.blocked else wall.openings).append(op)

    for wall in walls:
        wall.openings.sort(key=lambda o: o.lo)
        every = sorted(wall.openings + wall.blocked, key=lambda o: o.lo)
        for p, q in zip(every, every[1:]):
            if p.hi > q.lo:
                raise ValueError(f"openings {p.id} and {q.id} overlap in {wall.id}")
    return walls


def _inside_poly(poly, p):
    """Even-odd point-in-polygon test (plan coordinates)."""
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def opening_sides(params, wall, op, probe=0.5):
    """What lies on each side of an opening: (name on the +n side, name on
    the -n side, inside sign). A roofed room counts as more 'inside' than a
    courtyard, and a courtyard more than the street; the inside sign is +1
    or -1 for the more inside side, or 0 when both sides are rooms (a
    doorway between two rooms). A door between two courtyards, or one with a
    leaf or a cloth between two rooms, names the inner one itself: "inside": id."""
    areas = [(r["id"], r["outline"], 2) for r in params["roofs"]["rooms"]]
    areas += [(c["id"], c["outline"], 1) for c in params["courtyards"]]
    found = []
    for off in (probe, -probe):
        pt = wall.point(op.s, off)
        found.append(next(((n, rank) for n, poly, rank in areas if _inside_poly(poly, pt)),
                          ("outside", 0)))
    (na, ra), (nb, rb) = found
    sign = 0 if ra == rb else (1 if ra > rb else -1)
    if ra == rb >= 1:
        inner = next((o.get("inside") for o in params["openings"] if o["id"] == op.id), None)
        sign = {na: 1, nb: -1}.get(inner, 0) if na != nb and inner else 0
    return na, nb, sign
