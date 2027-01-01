"""Pictures of the plans, to look at before building.

    python -m buildings.plans.draw sheet OUT.png COLUMNS KEY...   drawn plans
    python -m buildings.plans.draw iso OUT.png KEY                a block model
    python -m buildings.plans.draw check [KEY...]                 can every named place be reached?"""
import math
import sys
from collections import deque

from . import every, find
from .group1 import COL


def check(plans):
    """Can a 60 cm wide, 1.8 m tall player reach every place named in the plan?"""
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    from shapely.prepared import prep
    bad = 0
    for p in plans:
        if not p.walk:
            continue
        start, goals, floors = p.walk
        floor = unary_union([Polygon(q).buffer(0) for q in floors])
        blocks = [Polygon(s["pts"]).buffer(0) for s in p.shapes if s["solid"] and s["z0"] < 1.8 and s["z1"] > 0.45 - (0 if s["z0"] >= 0 else 0.5)]
        blocks += [Polygon(s["pts"]).buffer(0) for s in p.shapes if s["solid"] and 0.25 < s["z1"] <= 0.45]
        free = prep(floor.difference(unary_union(blocks).buffer(0.3)).buffer(-0.02) if blocks else floor)
        st, seen = 0.1, {}
        key = lambda q: (round(q[0] / st), round(q[1] / st))
        q0 = key(start); dq = deque([q0]); seen[q0] = free.contains(Point(start))
        if not seen[q0]: print(p.key, "START BLOCKED"); bad += 1; continue
        while dq:
            i, j = dq.popleft()
            for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if n not in seen:
                    seen[n] = free.contains(Point(n[0] * st, n[1] * st))
                    if seen[n]: dq.append(n)
        miss = [k for k, q in goals.items() if not any(seen.get((key(q)[0] + a, key(q)[1] + b)) for a in range(-3, 4) for b in range(-3, 4))]
        bad += len(miss)
        print(f"{p.key:10s} reached {len(goals) - len(miss)} of {len(goals)}", ("MISSED " + ", ".join(miss)) if miss else "")
        minx, miny, maxx, maxy = p.box
        for s in p.shapes:
            for x, y in s["pts"]:
                if not (minx - .01 <= x <= maxx + .01 and miny - .01 <= y <= maxy + .01): print("  outside the sheet:", s["col"], x, y)
    return bad


def draw(ax, p):
    from matplotlib.patches import Polygon as MP
    for s in sorted(p.shapes, key=lambda s: (s["z1"], s["z0"])):
        roof = s["z0"] >= 1.9
        ax.add_patch(MP(s["pts"], closed=True, fc="none" if (roof or s["dash"]) else COL[s["col"]], ec="#8a7a4a" if roof else ("#777" if s["dash"] else "#6f6a63"),
                        lw=1.0 if roof else .5, ls="--" if roof or s["dash"] else "-"))
    for kind, kw in p.fixtures:                                              # the crusher and the beam are built from their fixtures
        if kind == "crusher":
            for r, c in ((kw["r"], "stone"), (kw["r"] * .35, "block")): ax.add_patch(MP([(kw["at"][0] + r * math.cos(a / 12 * math.pi), kw["at"][1] + r * math.sin(a / 12 * math.pi)) for a in range(24)], closed=True, fc=COL[c], ec="#6f6a63", lw=.5))
        if kind == "press":
            (x, y), L, t = kw["at"], kw["L"], math.radians(kw["turn"]); at = lambda u, v: (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t))
            ax.add_patch(MP([at(0, -.15), at(L, -.15), at(L, .15), at(0, .15)], closed=True, fc=COL["wood"], ec="#6f6a63", lw=.5)); ax.add_patch(MP([at(1.1 + .5 * math.cos(a / 8 * math.pi), .5 * math.sin(a / 8 * math.pi)) for a in range(16)], closed=True, fc=COL["stone"], ec="#6f6a63", lw=.5))
    for t, x, y, z, r in p.labels:
        ax.text(x, y, t, fontsize=z, rotation=r, ha="center", va="center", color="#333")
    x0, y0, x1, y1 = p.box
    ax.set_xlim(x0 - .3, x1 + .3); ax.set_ylim(y0 - .3, y1 + .3); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(p.title + "\n", fontsize=14, color="#333"); ax.text(.5, 1.012, p.sub, transform=ax.transAxes, ha="center", fontsize=8.5, color="#444")
    L = 1 if x1 - x0 < 6 else 1.8
    ax.plot([x0, x0 + L], [y0 - .15] * 2, color="#333", lw=2.5, clip_on=False)
    ax.text(x0 + L + .015 * (x1 - x0), y0 - .15, f"{L} m", fontsize=7.5, va="center")


def sheet(out, cols, plans, size=6.2):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = -(-len(plans) // cols)
    fig, axs = plt.subplots(rows, cols, figsize=(size * cols, size * 1.06 * rows), facecolor="#fbfaf7", squeeze=False)
    for ax in axs.flat:
        ax.axis("off")
    for ax, p in zip(axs.flat, plans):
        draw(ax, p)
    fig.tight_layout(pad=1.6)
    fig.savefig(out, dpi=110, facecolor=fig.get_facecolor())


def iso(p, out):
    import bpy, mathutils
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    mats = {}
    def mat(c):
        if c not in mats:
            m = bpy.data.materials.new(c); m.use_nodes = True
            h = COL[c].lstrip("#"); rgb = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
            b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = .9; mats[c] = m
        return mats[c]
    extra = []
    for kind, kw in p.fixtures:                                                  # the crusher and the beam are built from their fixtures
        if kind == "crusher": a, r = kw["at"], kw["r"]; extra += [(a, r, 0, .75, "stone"), (a, r * .35, .75, 1.35, "block")]
        if kind == "press":
            (x, y), L, t = kw["at"], kw["L"], math.radians(kw["turn"]); f = lambda u, v: (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t))
            extra += [(f(1.1, 0), .5, 0, .9, "stone")]; extra.append(([f(0, -.15), f(L, -.15), f(L, .15), f(0, .15)], None, 1.0, 1.3, "wood"))
    extra = [dict(pts=a if r is None else [(a[0] + r * math.cos(i / 12 * math.pi), a[1] + r * math.sin(i / 12 * math.pi)) for i in range(24)], z0=z0, z1=z1, col=c, dash=False) for a, r, z0, z1, c in extra]
    for k, s in enumerate(p.shapes + extra):
        if s["dash"] or (p.cut and s["z0"] >= min(p.cut, 1.9)): continue      # cut: roofs off, walls cut level
        g = p.grade if s["col"] != "water" else (lambda x, y: 0); top = min(s["z1"], p.cut or 99) + (.002 * (k % 9) if s["col"] == "wall" else 0)    # no two wall tops level
        n = len(s["pts"]); mx, my = (sum(q[i] for q in s["pts"]) / n for i in (0, 1)); e = .0035 * (k % 7)    # no two wall faces flush, or they render black
        pts = [(x - math.copysign(min(e, abs(x - mx)), x - mx), y - math.copysign(min(e, abs(y - my)), y - my)) for x, y in s["pts"]] if s["col"] != "ground" else s["pts"]
        v = [(x, y, s["z0"] + g(x, y)) for x, y in pts] + [(x, y, top + g(x, y)) for x, y in pts]
        me = bpy.data.meshes.new("m"); me.from_pydata(v, [], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        o = bpy.data.objects.new("m", me); me.materials.append(mat(s["col"])); sc.collection.objects.link(o)
    x0, y0, x1, y1 = p.box; c = mathutils.Vector(((x0 + x1) / 2, (y0 + y1) / 2, 1.0 if x1 - x0 < 6 else 0)); R = max(x1 - x0, y1 - y0)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.type = "ORTHO"; cam.data.ortho_scale = R * p.zoom * (1.75 if R < 6 else 1.3)
    d = mathutils.Vector((.62, -.85, .85)).normalized(); cam.location = c + d * R * 3; cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); cam.data.clip_end = R * 8
    sc.collection.objects.link(cam); sc.camera = cam
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2.1; sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-50)); sc.collection.objects.link(sun)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .93, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(__import__("os").environ.get("ISO", 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = 900; sc.render.resolution_y = 720; sc.render.film_transparent = False
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2], int(sys.argv[3]), [find(k) for k in sys.argv[4:]])
    elif sys.argv[1] == "check":
        sys.exit(check([p for p in every() if p.key in sys.argv[2:] or len(sys.argv) == 2]))
    else:
        iso(find(sys.argv[3]), sys.argv[2])
