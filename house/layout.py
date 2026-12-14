"""Layout: turns params.json into a list of straight wall segments with openings.

No Blender code lives here, so the layout can be checked without bpy.

A wall segment is an axis-aligned box:
  along  -- 'x' if the wall runs east-west, 'y' if it runs north-south
  run    -- (r0, r1) extent along that axis
  span   -- (s0, s1) extent across it (the wall's thickness)
  height -- top of the wall above ground
Openings sit in a segment at an absolute position along its run.
"""

import json
import os
from dataclasses import dataclass, field


@dataclass
class Opening:
    id: str
    kind: str          # 'door' or 'window'
    center: float      # absolute coordinate along the wall's run
    width: float
    sill: float        # bottom of the gap above ground (0 for doors)
    height: float      # height of the gap
    label: str = ""

    @property
    def lo(self):
        return self.center - self.width / 2

    @property
    def hi(self):
        return self.center + self.width / 2


@dataclass
class Segment:
    id: str
    group: str         # object the segment is built into (room id or 'enclosure')
    kind: str          # 'room', 'inner_court' or 'enclosure'
    along: str
    run: tuple
    span: tuple
    height: float
    openings: list = field(default_factory=list)

    def bounds(self):
        """Return ((x0, x1), (y0, y1)) of the segment's footprint."""
        if self.along == "x":
            return self.run, self.span
        return self.span, self.run


def load_params(root):
    with open(os.path.join(root, "params.json"), encoding="utf-8") as f:
        return json.load(f)


def _room_height(params, room):
    w = params["walls"]
    return w["inner_court_height"] if room["kind"] == "inner_court" else w["room_height"]


def room_segments(params, room):
    """Four outer walls plus any cross walls of one room.

    Footprints are outer faces. North and south walls run the full width;
    east and west walls fit between them, so corners do not overlap.
    """
    t = params["walls"]["thickness"]
    h = _room_height(params, room)
    (x0, x1), (y0, y1) = room["x"], room["y"]
    rid, kind = room["id"], room["kind"]
    segs = [
        Segment(f"{rid}.south", rid, kind, "x", (x0, x1), (y0, y0 + t), h),
        Segment(f"{rid}.north", rid, kind, "x", (x0, x1), (y1 - t, y1), h),
        Segment(f"{rid}.west", rid, kind, "y", (y0 + t, y1 - t), (x0, x0 + t), h),
        Segment(f"{rid}.east", rid, kind, "y", (y0 + t, y1 - t), (x1 - t, x1), h),
    ]
    for i, cw in enumerate(room.get("cross_walls", [])):
        a = cw["at"]
        if cw["axis"] == "x":   # wall at a given x, running north-south
            segs.append(Segment(f"{rid}.cross{i}", rid, kind, "y",
                                (y0 + t, y1 - t), (a - t / 2, a + t / 2), h))
        else:                   # wall at a given y, running east-west
            segs.append(Segment(f"{rid}.cross{i}", rid, kind, "x",
                                (x0 + t, x1 - t), (a - t / 2, a + t / 2), h))
    return segs


def enclosure_segments(params):
    h = params["walls"]["enclosure_height"]
    return [Segment(e["id"], "enclosure", "enclosure", e["along"],
                    tuple(e["run"]), tuple(e["span"]), h)
            for e in params["enclosure_walls"]]


def build_layout(params):
    """Return all wall segments with their openings attached and checked."""
    segs = []
    for room in params["rooms"]:
        segs += room_segments(params, room)
    segs += enclosure_segments(params)
    by_id = {s.id: s for s in segs}

    d, w = params["doors"], params["windows"]
    for o in params["openings"]:
        seg = by_id.get(o["wall"])
        if seg is None:
            raise ValueError(f"opening {o['id']}: unknown wall {o['wall']}")
        if o["kind"] == "door":
            op = Opening(o["id"], "door", o["center"], o.get("width", d["width"]),
                         0.0, o.get("height", d["height"]), o.get("label", ""))
        else:
            op = Opening(o["id"], "window", o["center"], o.get("width", w["width"]),
                         o.get("sill", w["sill"]), o.get("height", w["height"]),
                         o.get("label", ""))
        # The gap must lie inside the wall and below its top.
        if op.lo < seg.run[0] - 1e-6 or op.hi > seg.run[1] + 1e-6:
            raise ValueError(f"opening {op.id} runs past the end of {seg.id}")
        if op.sill + op.height > seg.height:
            raise ValueError(f"opening {op.id} is taller than {seg.id}")
        seg.openings.append(op)

    for seg in segs:
        seg.openings.sort(key=lambda o: o.lo)
        for a, b in zip(seg.openings, seg.openings[1:]):
            if a.hi > b.lo:
                raise ValueError(f"openings {a.id} and {b.id} overlap in {seg.id}")
    return segs


def sub_rooms(params, room):
    """Split a room at its cross walls. Returns [(label, (cx, cy))] of the parts."""
    (x0, x1), (y0, y1) = room["x"], room["y"]
    cws = room.get("cross_walls", [])
    if not cws:
        return [(room["label"], ((x0 + x1) / 2, (y0 + y1) / 2))]
    axis = cws[0]["axis"]
    cuts = sorted(c["at"] for c in cws if c["axis"] == axis)
    lo, hi = (x0, x1) if axis == "x" else (y0, y1)
    edges = [lo] + cuts + [hi]
    names = room.get("sub_labels") or [f"{room['label']} {i + 1}" for i in range(len(edges) - 1)]
    out = []
    for name, a, b in zip(names, edges, edges[1:]):
        c = (a + b) / 2
        out.append((name, (c, (y0 + y1) / 2) if axis == "x" else ((x0 + x1) / 2, c)))
    return out
