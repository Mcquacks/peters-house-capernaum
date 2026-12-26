"""python -m buildings.shots KEY OUTDIR [samples] [width] : the building's main pictures."""

import os
import sys
import time

from .build import dress, make, settings
from .catalog import CATALOG
from .look import shoot
from .plans import find


def main(key, out, samples=16, width=960, only=None):
    t = time.time()
    key, whole = key.removesuffix("_m"), key                               # "_m": the mirrored one
    b, scene = make(find(key), settings(), mirror=whole != key)
    print(f"{key}: {b.mason.count} stones, {sum(len(o.data.polygons) for o in b.things) // 1000}k faces, {len(b.solid)} collision shapes, {time.time() - t:.0f} s", flush=True)
    dress(b, scene)
    os.makedirs(out, exist_ok=True)
    for i, v in enumerate(CATALOG[key]["views"]):
        if only and i not in only:
            continue
        v = (b.place(v[0]), b.place(v[1]), *v[2:])
        lamp = v[3] if len(v) > 3 else None
        shoot(scene, f"{out}/{whole}_{i + 1}.jpg", *v[:3], size=(width, width * 2 // 3), samples=samples, lamp=lamp, exposure=0.6 if lamp else 0.0)
        print(i + 1, f"{time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], *(int(x) for x in a[3:5]), only=[int(x) - 1 for x in a[5].split(",")] if len(a) > 5 else None)
