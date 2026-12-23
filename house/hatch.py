"""Stage 3: a small roof hatch with a ladder, for a room whose roof no
stair reaches (DECISIONS D101).

The opening sits between two beams, so no beam is cut. Four upright boards
rest on the beams and line it through reeds and mud; the mud is banked up
round them as a lip that sheds rain. A plank lid lies on the frame, or
(open) is lifted off and leant face down on the lip. A ladder with round
rungs let through its poles stands on the floor and leans on the frame.

The lip is part of the roof's mesh; frame, lid and ladder are objects of
their own, so a game can move the lid. Works in the hatch's own frame:
X across the beams (roofs' u), Y along them (nrm), origin at the opening's
centre. Every size comes from params["roofs"]["hatch"].
"""

import math
import random

import numpy as np

from . import roofs
from .roofs import _Mesh, _pnoise, _prism, _shade


def plan(R, cfg, z, u, nrm, beams):
    """Where the hatch goes: centred in the clearest gap between two beams
    near params' spot. Returns its frame, sizes and the hole in the mud."""
    h = cfg["hatch"]
    at = np.asarray(h["at"], float)
    gaps = [((p0 + d0 / 2 + p1 - d1 / 2) / 2, (p1 - d1 / 2) - (p0 + d0 / 2))
            for (p0, d0), (p1, d1) in zip(beams, beams[1:])]
    near = [g for g in gaps if abs(g[0] - at @ u) <= h["gap_search"]] or gaps
    pos, clear = max(near, key=lambda g: (round(g[1], 3), -abs(g[0] - at @ u)))
    if clear < h["min_clear"]:
        print(f"[hatch] warning: only {clear:.2f} m clear between the beams (want {h['min_clear']})")
    c = at + u * (pos - at @ u)
    th = h["frame"]["thickness"]
    hx = clear / 2 + h["frame"]["seat"]           # inner half-size across the beams
    hy = h["length"] / 2
    ox, oy = hx + th / 2, hy + th / 2             # the mud and reeds stop inside the boards
    hole = np.array([c + u * x + nrm * y for x, y in ((-ox, -oy), (ox, -oy), (ox, oy), (-ox, oy))])
    return {"roof": R.id, "c": c, "u": u, "nrm": nrm, "clear": clear, "hx": hx, "hy": hy, "th": th,
            "hole": hole, "beam_top": z["beam_top"], "mud": z["mud_top"]}


def placement(params, seed):
    """plan() on its own, for the furnishing, the export and checks; None if
    there is no hatch."""
    if not params["roofs"].get("hatch"):
        return None
    rs, cfg = roofs.plan_roofs(params)
    z = roofs.heights(params)
    rid = cfg["hatch"]["roof"]
    R = rs[rid]
    R.spec, R.seed = next(s for s in cfg["rooms"] if s["id"] == rid), seed
    u, nrm, beams = roofs._beams(_Mesh(), R, cfg, z, random.Random(f"{seed}:{rid}"))
    H = plan(R, cfg, z, u, nrm, beams)
    H["mud"] += float(roofs.crown_rise(cfg, H["c"][None])[0])
    return H


def _ladder_line(H, h):
    """The ladder's lean: (y at the floor, dy/dz). It rests on the +Y end
    board's top edge and its foot stands back toward -Y."""
    la = h["ladder"]
    k = math.tan(math.radians(la["lean_deg"]))
    top = H["mud"] + h["frame"]["above"]
    y_top = H["hy"] - la["pole_radius"] / math.cos(math.radians(la["lean_deg"])) - 0.004
    return y_top - k * top, k


def ladder_footprint(params, seed):
    """{room: plan rectangle to keep free of furniture}: the ladder up to
    furniture height, and room to step onto it."""
    H = placement(params, seed)
    if H is None:
        return {}
    h = params["roofs"]["hatch"]
    la = h["ladder"]
    y0, k = _ladder_line(H, h)
    w = la["width"][0] / 2 + la["side_clear"]
    ys = (y0 - la["step_clear"], y0 + k * la["clear_height"])
    return {H["roof"]: np.array([H["c"] + H["u"] * x + H["nrm"] * y
                                 for x, y in ((-w, ys[0]), (w, ys[0]), (w, ys[1]), (-w, ys[1]))])}


def lip(m, R, cfg, V, top, rng):
    """Mud banked up round the frame: steep inside, running out to nothing
    on the roof. Uneven like the rest. Also notes the roof level there."""
    H, h = R.hatch, cfg["hatch"]
    lp = h["lip"]
    ox, oy = H["hx"] + H["th"] - 0.008, H["hy"] + H["th"] - 0.008   # just inside the boards' outer face
    n = _pnoise(rng)
    near = np.linalg.norm(V - H["c"], axis=1) < max(ox, oy) + lp["width"]
    H["mud"] = float(top[near].max())

    def ground(p):
        # Weighted by nearness: the roof's mesh is coarser than the lip's.
        w = 1 / (np.linalg.norm(V - p, axis=1) ** 3 + 1e-6)
        return float((top * w).sum() / w.sum())
    # Round the rectangle: straight sides, and the outward direction
    # turning through each corner.
    path = []
    C = [(ox, -oy), (ox, oy), (-ox, oy), (-ox, -oy)]
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b - a)
        e = (b - a) / L
        nn = np.array([e[1], -e[0]])
        k = max(2, int(L / lp["step"]))
        path += [(a + (b - a) * j / k, nn) for j in range(k + 1)]
        e2 = np.array([-e[1], e[0]])               # the next side's direction
        n2 = np.array([e2[1], -e2[0]])
        for j in range(1, 4):
            d = nn * math.cos(math.pi / 8 * j) + n2 * math.sin(math.pi / 8 * j)
            path.append((b, d))
    rings = []
    col = cfg["colors"]["mud"]
    for q, d in path:
        wd = H["c"] + H["u"] * q[0] + H["nrm"] * q[1]
        dw = H["u"] * d[0] + H["nrm"] * d[1]
        far = wd + dw * lp["width"]
        hh = lp["height"] + lp["jitter"] * n((*far, 0.0), 0.35)
        ww = lp["width"] * (1 + lp["spread"] * n((*far, 9.0), 0.5))
        rgb = tuple(x * (1 + 0.1 * n((*far, 20.0), 0.4)) for x in col)
        ring = [m.vert((*wd, H["mud"] - 0.06), rgb)]
        for f, g in lp["profile"]:                 # (share of width, share of height)
            p = wd + dw * ww * f
            ring.append(m.vert((*p, (H["mud"] if f < 0.3 else ground(p)) + hh * g), rgb))
        p = wd + dw * ww
        ring.append(m.vert((*p, ground(p) - lp["sink"]), rgb))
        rings.append(ring)
    M = len(rings[0])
    for i in range(len(rings)):
        r0, r1 = rings[i], rings[(i + 1) % len(rings)]
        for q in range(M):
            q2 = (q + 1) % M
            m.face((r0[q], r1[q], r1[q2], r0[q2]), smooth=True)


def _board(m, a, b, X, Y, w, t, cfg, rng, rgb):
    """A hewn board from a to b, w wide along X and t thick along Y, its
    edges softened and its faces a little uneven."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    bv, jt = cfg["bevel"], cfg["jitter"]
    prof = [(-w / 2 + bv, -t / 2), (w / 2 - bv, -t / 2), (w / 2, -t / 2 + bv), (w / 2, t / 2 - bv),
            (w / 2 - bv, t / 2), (-w / 2 + bv, t / 2), (-w / 2, t / 2 - bv), (-w / 2, -t / 2 + bv)]
    k = max(2, int(np.linalg.norm(b - a) / cfg["ring"]) + 1)
    loops = []
    for i in range(k):
        c = a + (b - a) * i / (k - 1)
        jx, jy = rng.uniform(-jt, 0), rng.uniform(-jt, 0)
        loops.append([m.vert(c + X * (x + math.copysign(jx, -x) * (x != 0)) + Y * (y + math.copysign(jy, -y)), rgb)
                      for x, y in prof])
    for l0, l1 in zip(loops, loops[1:]):
        for j in range(8):
            m.face((l0[j], l0[(j + 1) % 8], l1[(j + 1) % 8], l1[j]))
    m.face(loops[0][::-1])
    m.face(loops[-1])


def build(H, cfg, collection, seed):
    """Frame, lid and ladder as three objects. Returns {name: object}."""
    h, rid = cfg["hatch"], H["roof"]
    rng = random.Random(f"{seed}:{rid}:hatch")
    U, N, Z = np.array([*H["u"], 0.0]), np.array([*H["nrm"], 0.0]), np.array([0, 0, 1.0])
    o = np.array([*H["c"], 0.0])
    fr, lid, la = h["frame"], h["lid"], h["ladder"]
    var, rgb = cfg["colors"]["variation"], h["color"]
    hx, hy, th = H["hx"], H["hy"], H["th"]
    ztop = H["mud"] + fr["above"]
    out = {}

    # Frame: two side boards along the beams, notched down onto them, and
    # two end boards held between.
    m = _Mesh()
    m.mat = "wood"
    z0 = H["beam_top"] - fr["notch"]
    for s in (-1, 1):
        x = s * (hx + th / 2)
        zc, w = (z0 + ztop) / 2, ztop - z0
        e = hy + th + fr["overrun"]
        _board(m, o + U * x - N * e + Z * zc, o + U * x + N * e + Z * zc, Z, U, w, th, h["board"], rng, _shade(rgb, var, rng))
        y = s * (hy + th / 2)
        zc, w = (H["beam_top"] + ztop) / 2, ztop - H["beam_top"]
        _board(m, o + N * y - U * (hx + 0.004) + Z * zc, o + N * y + U * (hx + 0.004) + Z * zc, Z, N, w, th,
               h["board"], rng, _shade(rgb, var, rng))
    out["frame"] = m

    # Lid: planks along the beams over two battens that drop inside the
    # frame and keep it from sliding. Its own axes: A across the planks, B
    # along them, C out of the battened face.
    m = _Mesh()
    m.mat = "wood"
    W, L, t = 2 * (hx + th + lid["overhang"]), 2 * (hy + th + lid["overhang"]), lid["thickness"]
    if lid["open"]:
        s = 1.0 if lid["side"] > 0 else -1.0
        # Upside down (battens up), one edge on the frame's top, the other
        # on the roof beside it.
        p0 = np.array([s * (hx + th - lid["rest"]), ztop])
        dz = ztop - (H["mud"] + lid["roof_gap"])
        run = math.sqrt(W * W - dz * dz)
        A = (U * s * run - Z * dz) / W
        B = N * s
        C = np.cross(A, B)
        if C[2] < 0:
            B, C = -B, -C
        # Turned a little: nobody sets a lid down square.
        org = o + U * p0[0] + Z * (ztop + 0.001) + C * t / 2 + B * lid["shift"]
    else:
        A, B, C = U, N, -Z
        org = o - U * W / 2 + Z * (ztop + t / 2 + 0.001)
    k = lid["planks"]
    cuts = [0.0] + [(i + rng.uniform(-0.12, 0.12)) / k for i in range(1, k)] + [1.0]
    for c0, c1 in zip(cuts, cuts[1:]):
        x, w = (c0 + c1) / 2 * W, (c1 - c0) * W - lid["gap"]
        e = [L / 2 - rng.uniform(0, lid["end_jitter"]) for _ in range(2)]
        _board(m, org + A * x - B * e[0], org + A * x + B * e[1], A, C, w, t, h["board"], rng, _shade(rgb, var, rng))
    bw, bt = lid["batten"]
    for s in (-1, 1):
        y = s * hy * lid["batten_at"]
        half = hx - lid["batten_clear"]
        c = org + A * W / 2 + B * y + C * (t / 2 + bt / 2 - 0.002)
        _board(m, c - A * half, c + A * half, B, C, bw, bt, h["board"], rng, _shade(rgb, var, rng))
    out["lid"] = m

    # Ladder: two poles, narrowing upward, with rungs let right through.
    m = _Mesh()
    y0, kk = _ladder_line(H, h)
    zt = ztop + la["above"]
    r = la["pole_radius"]

    def pole(s, zz):
        f = zz / zt
        return o + U * s * (la["width"][0] * (1 - f) + la["width"][1] * f) / 2 + N * (y0 + kk * zz) + Z * zz
    m.mat = "wood"
    for s in (-1, 1):
        _prism(m, pole(s, 0.0), pole(s, zt + rng.uniform(-1, 1) * la["end_jitter"]), r, la["sides"],
               _shade(rgb, var, rng), rng, wobble=la["wobble"], rjit=la["radius_jitter"], rings=9)
    zz = la["first_rung"]
    while zz < zt - la["top_clear"]:
        a, b = pole(-1, zz), pole(1, zz + rng.uniform(-1, 1) * la["rung_jitter"])
        e = (b - a) / np.linalg.norm(b - a) * (r + rng.uniform(*la["rung_proud"]))
        _prism(m, a - e, b + e, la["rung_radius"], la["sides"], _shade(rgb, var, rng), rng,
               rjit=la["radius_jitter"], wobble=0.002, rings=4)
        zz += la["rung_step"]
    out["ladder"] = m
    print(f"[hatch] {rid}: at {H['c'].round(2).tolist()}, {H['clear']:.2f} m clear between beams, "
          f"opening {2 * hx:.2f} x {2 * hy:.2f} m, frame top {ztop:.2f} m")
    return {f"hatch_{k}_{rid}": x.to_object(f"hatch_{k}_{rid}", collection) for k, x in out.items()}
