"""python -m vehicles.around KEY:STATE OUT.jpg [width] : eleven looks at one craft, all round, from above, from a man's height and from inside."""

import math
import os
import sys
import tempfile

import numpy as np
from PIL import Image

from buildings.look import shoot

from .scenes import craft, dress, setting, waterline, yard


def main(what, out, width=440):
    key, _, state = what.partition(":")
    c = craft(key)
    state = state or next(iter(c.states))
    land, water, M = setting(key, state, c)
    y = yard(land=land, water=water, hole=waterline(c) if water is not None and state != "swamped" else None)
    y.put(c, state, M)
    P = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in list(o.data.vertices)[::7]]) for o in y.things])
    lo, hi = P.min(0), P.max(0)
    body = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in list(o.data.vertices)[::7]]) for o in y.things if o.name.endswith(("_hull", "_body"))])
    a, b = body.min(0), body.max(0)
    m = (a + b) / 2
    size = max(b[0] - a[0], 1.5)
    V = []
    for d in (20, 75, 130, 200, 250, 320):
        q = math.radians(d)
        r = size * 1.12 + 0.6
        V.append(((m[0] + r * math.cos(q), m[1] + r * math.sin(q), b[2] + size * 0.16), (m[0], m[1], m[2]), 26))
    V.append(((m[0], m[1] - 0.01, b[2] + size * 1.0 + 0.5), (m[0], m[1], 0), 30))
    V.append(((a[0] - size * 0.2, m[1], b[2] + size * 0.22), (m[0], m[1], m[2] - 0.2), 20))
    V.append(((b[0] + size * 0.2, m[1], b[2] + size * 0.22), (m[0], m[1], m[2] - 0.2), 20))
    if water is None:
        V.append(((m[0] - size * 0.35, a[1] - size * 0.3, 0.35), (m[0] + size * 0.05, m[1], m[2]), 20))
    if hi[2] > b[2] + 1.5:
        V.append(((m[0] - size * 1.25, m[1] - size * 1.0, 2.0), (m[0], m[1], hi[2] * 0.55), 24))
    dress(y)
    d = tempfile.mkdtemp()
    F = []
    for i, v in enumerate(V):
        shoot(y.scene, f"{d}/{i}.jpg", *v, size=(width, width * 2 // 3), samples=8)
        F.append(Image.open(f"{d}/{i}.jpg").convert("RGB"))
    n = 4
    S = Image.new("RGB", (n * width, -(-len(F) // n) * (width * 2 // 3)))
    for i, f in enumerate(F):
        S.paste(f, (i % n * width, i // n * (width * 2 // 3)))
    S.save(out, quality=88)
    print(what, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:4]))
