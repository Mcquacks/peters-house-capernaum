"""Layout: turns params.json into straight wall segments with openings.

No Blender code lives here, so the layout can be checked without bpy.

A wall is a straight centreline a -> b with a thickness and a height. Walls
need not be axis-aligned: the excavated block is skewed. Distances along a
wall ("s") are measured from a, after a is pulled back by the end extension.
"""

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
    openings: list = field(default_factory=list)

    @property
    def ends(self):
        """The measured (unextended) end points, start then end."""
        return self.point(self.ext), self.point(self.length - self.ext)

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


def load_params(root, preset=DEFAULT_PRESET):
    """params.json holds the shared settings and Peter's layout; any other
    preset is presets/<name>.json laid over it."""
    with open(os.path.join(root, "params.json"), encoding="utf-8") as f:
        params = json.load(f)
    if preset == DEFAULT_PRESET:
        return params
    with open(os.path.join(root, "presets", f"{preset}.json"), encoding="utf-8") as f:
        over = json.load(f)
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


def build_layout(params):
    """Return all walls with their openings attached and checked."""
    walls = [_make_wall(params, w) for w in params["walls"]]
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
            op = Opening(o["id"], "door", s, o.get("width", d["width"]), 0.0,
                         o.get("height", d["height"]), o.get("label", ""))
        else:
            op = Opening(o["id"], "window", s, o.get("width", win["width"]),
                         o.get("sill", win["sill"]), o.get("height", win["height"]),
                         o.get("label", ""))
        # The gap must lie inside the wall and below its top.
        if op.lo < 0 or op.hi > wall.length:
            raise ValueError(f"opening {op.id} runs past the end of {wall.id}")
        if op.sill + op.height > wall.height:
            raise ValueError(f"opening {op.id} is taller than {wall.id}")
        wall.openings.append(op)

    for wall in walls:
        wall.openings.sort(key=lambda o: o.lo)
        for p, q in zip(wall.openings, wall.openings[1:]):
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
    doorway between two rooms)."""
    areas = [(r["id"], r["outline"], 2) for r in params["roofs"]["rooms"]]
    areas += [(c["id"], c["outline"], 1) for c in params["courtyards"]]
    found = []
    for off in (probe, -probe):
        pt = wall.point(op.s, off)
        found.append(next(((n, rank) for n, poly, rank in areas if _inside_poly(poly, pt)),
                          ("outside", 0)))
    (na, ra), (nb, rb) = found
    sign = 0 if ra == rb else (1 if ra > rb else -1)
    return na, nb, sign
