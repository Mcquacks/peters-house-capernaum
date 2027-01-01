"""python -m buildings.around KEY OUT.jpg [width] : one sheet of a building seen
from all round (eight sides at eye height, four from above) and from the
corners of every room, to look for faults the main pictures miss."""

import math
import os
import sys
import tempfile

from PIL import Image
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from .build import dress, make, settings
from .catalog import CATALOG
from .look import shoot
from .masonry import polys
from .plans import find


def main(key, out, width=300):
    key, whole = key.removesuffix("_m"), key
    b, scene = make(find(key), settings(), mirror=whole != key)
    dress(b, scene)
    U = unary_union([q for q, z0, z1, _ in b.solid if z1 > 0.3])
    if U.is_empty:                                                         # a breakwater lies almost level with the water
        U = unary_union([q for q, *_ in b.solid])
    x0, y0, x1, y1 = U.bounds
    c, R = ((x0 + x1) / 2, (y0 + y1) / 2), max(x1 - x0, y1 - y0) / 2
    V = [((c[0] + math.cos(a) * (R + 3.5) * 1.25, c[1] + math.sin(a) * (R + 3.5) * 1.25, 1.7), (*c, 1.0), 22, None) for a in [math.pi * k / 4 for k in range(8)]]
    V += [((c[0] + math.cos(a) * R * 1.3, c[1] + math.sin(a) * R * 1.3, R * 1.3 + 3), (*c, 0.4), 24, None) for a in [math.pi * (k + 0.5) / 2 for k in range(4)]]
    walls = unary_union([q.buffer(0.02) for q, z0, z1, n in b.solid if n in ("wall", "lintel", "window stone", "rock")])
    body = unary_union([q for q, z0, z1, _ in b.solid if z1 > 0.9 and z0 < 1.75])
    roofs = unary_union([q for q, z0, z1, n in b.solid if n == "roof"])
    for q in polys(walls):
        for ring in q.interiors:
            room = Polygon(ring)
            if room.area < 3:
                continue
            m = room.centroid
            lit = 45 + 4 * room.area if roofs.contains(m) else None
            r = list(room.minimum_rotated_rectangle.exterior.coords)[:4]
            for p in r:
                for t in (0.18, 0.26, 0.36, 0.48):
                    e = (p[0] + (m.x - p[0]) * t, p[1] + (m.y - p[1]) * t)
                    if not body.buffer(0.18).contains(Point(e)):
                        V.append(((*e, 1.7), (2 * m.x - p[0], 2 * m.y - p[1], 0.7), 16, lit))
                        break
    d = tempfile.mkdtemp()
    P = []
    for i, (at, to, lens, lamp) in enumerate(V):
        z = b.land_height(CATALOG[key].get("land", {}))
        f = f"{d}/{i:02d}.jpg"
        if z:
            at = (at[0], at[1], at[2] + max(-0.9, float(z(at[0], at[1]))))
        shoot(scene, f, at, to, lens, (width, width * 2 // 3), 6, lamp, 0.6 if lamp else 0.0)
        P.append(Image.open(f))
    n = 4 if len(P) <= 16 else 6
    o = Image.new("RGB", (n * width, -(-len(P) // n) * (width * 2 // 3)))
    for i, p in enumerate(P):
        o.paste(p, (i % n * width, i // n * (width * 2 // 3)))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    o.save(out, quality=88)
    print(whole, len(P), "views")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(v) for v in sys.argv[3:4]))
