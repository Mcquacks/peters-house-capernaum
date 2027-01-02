"""Checks on a preset's finished roofs, roof steps and shed shade: gaps over
the walls, things poking through the mud, the climb, the parapet's height,
where the spouts drip, headroom, and who can see into the hiding space."""

import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import checks, roofs, stairs
from .stone_checks import _arrays, _islands, floating

DOWN, UP = Vector((0, 0, -1)), Vector((0, 0, 1))


def _tree(objs, slot=None):
    V, F, n = [], [], 0
    for o in objs:
        v, f = _arrays(o)
        if slot is not None:
            names = [m.name for m in o.data.materials]
            f = [q for q, p in zip(f, o.data.polygons) if names[p.material_index] in slot]
        V.append(v)
        F += [tuple(i + n for i in q) for q in f]
        n += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), F)


def _poly(P, step, inset=0.0):
    lo, hi = P.min(0), P.max(0)
    G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2)
    return G[roofs._inside(P, G) & (roofs._dist(P, G) > inset)]


def report(params, segs, R, cfg, col_walls, roof_objs, stair_objs, shade, facts, seed):
    c, z = params["checks"]["roof"], roofs.heights(params)
    bad = []

    def say(name, ok, text):
        print(f"[roof] {name}: {text}{'' if ok else '   <-- FAILS'}")
        if not ok:
            bad.append(name)
    walls_t = _tree(col_walls)
    roof_t = _tree(roof_objs)
    solid = _tree([*col_walls, *roof_objs, *stair_objs])
    mt = z["mud_top"]

    # Light: from inside each room, look at everything above door height.
    rng = random.Random(0)
    leaks = []
    for r in R.values():
        G = _poly(r.inner, 0.5, 0.35)
        eye = r.spec.get("eaves", 2.25)          # a porch is open below its beams
        for g in G:
            for _ in range(c["rays"]):
                a, t = rng.uniform(0, 2 * math.pi), rng.uniform(0.02, 1.4)
                d = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))
                if solid.ray_cast(Vector((*g, eye)), d, 30.0)[0] is None:
                    leaks.append((r.id, *np.round(g, 1).tolist(), round(math.degrees(a)), round(math.degrees(t))))
    say("gaps", not leaks, f"{len(leaks)} sight lines out between walls and roof {leaks[:5]}")

    # From above, the first thing met inside the parapets is mud.
    beams_t = _tree(roof_objs, {"mat_timber", "mat_reed"})
    steps_t = _tree(stair_objs) if stair_objs else None
    poke, n, per = [], 0, {}
    # Where a level above goes on, its yard's earth lies over the wall's back,
    # and a wall that holds the hill stands higher than the roof beside it.
    yard_on = [(np.array(s["outline"][i], float), np.array(s["outline"][(i + 1) % len(s["outline"])], float))
               for s in params["roofs"]["rooms"] for i in s.get("open_edges", ())]
    tall = [w for w in segs if w.kind == "court" and w.height > mt]

    def covered(g):
        return any(abs((g - w.a) @ (-w.u[1], w.u[0])) < w.thickness / 2 + 0.06 and -0.3 < (g - w.a) @ w.u < w.length + 0.3 for w in tall) or \
            bool(yard_on) and min(roofs._seg_dist([q], g[None])[0] for q in yard_on) < 0.35 and not roofs._inside(r.inner, g[None])[0]
    for r in R.values():
        for g in _poly(r.outer, 0.04):
            a = roof_t.ray_cast(Vector((*g, 6.0)), DOWN)
            b = beams_t.ray_cast(Vector((*g, 6.0)), DOWN)
            w = walls_t.ray_cast(Vector((*g, 6.0)), DOWN)
            n += 1
            if not (a[0] or b[0] or (w[0] and w[0].z > z["wall_top"] - 0.05)) and np.linalg.norm(np.array(r.outer) - g, axis=1).min() < 0.26:
                continue                             # open air beside a rounded corner
            s = steps_t.ray_cast(Vector((*g, 6.0)), DOWN) if steps_t else (None,)
            if a[0] is None and s[0] is not None and s[0].z > mt - 0.08:
                continue                             # the landing, bedded into the wall
            if (yard_on or tall) and covered(g):
                continue
            if a[0] is None or (b[0] is not None and b[0].z > a[0].z - 0.02) or (w[0] is not None and w[0].z > a[0].z):
                poke.append((*g.round(2).tolist(), *[None if x[0] is None else round(x[0].z, 2) for x in (a, b, w)]))
                per.setdefault(r.id, []).append(g)
    say("poking through", not poke, f"{len(poke)} of {n} spots show wood, reeds or stone from above {poke[:4]}"
        + "".join(f"; {k}: {len(v)} within {np.min(v, 0).round(2).tolist()} to {np.max(v, 0).round(2).tolist()}" for k, v in per.items()))

    # Beams: both ends on a wall, and none in a door's or window's beam.
    off, spans, prouds = [], [], []
    for r in R.values():
        for a, b, D in r.beam_ends:
            spans.append(float(np.linalg.norm(b - a)))
            u = (b - a) / np.linalg.norm(b - a)
            for p, s in ((a, 1), (b, -1)):
                rest = max(0.0, *(iv[1] - iv[0] for iv in roofs._clip_line(r.inner, a, u)))
                bearing = roofs._dist(r.inner, (p)[None])[0]
                if roofs._inside(r.inner, p[None])[0] or bearing < c["bearing"]:
                    off.append((r.id, p.round(2).tolist()))
    lint = max((o.sill + o.height for w in segs if w.kind == "room" for o in w.openings))
    lh = params["stone_walls"]["lintel"]
    top = lint + max(lh["door_height"], lh["window_height"])
    say("beams", not off and z["beam_top"] - cfg["beam_diameter"][1] >= top - 1e-6,
        f"{sum(len(r.beam_ends) for r in R.values())} logs, {min(spans):.1f} to {max(spans):.1f} m long; not resting on a wall: {off}; "
        f"undersides {z['wall_top']:.2f} m or higher, highest lintel top {top:.2f} m")

    # The parapet's height above the mud one stands on beside it, all the way
    # round (in a corner that is another parapet: then above the roof's level).
    hs, low = [], []
    for q in (q for loop in roofs._stations(cfg) for q in loop):
        if q["kind"] != "full" or q["dlt"] > 0 or q["seg"] is None:
            continue
        n = (q["pi"] - q["po"]) / np.linalg.norm(q["pi"] - q["po"])
        h, g = (roof_t.ray_cast(Vector((*p, 6.0)), DOWN)[0] for p in ((q["po"] + q["pi"]) / 2, q["pi"] + n * 0.15))
        hs.append(h.z - (g.z if g is not None and abs(g.z - mt) < 0.15 else mt))
        if hs[-1] < c["parapet_min"]:
            low.append(((q["po"] + q["pi"]) / 2).round(1).tolist())
    say("parapet", min(hs) >= c["parapet_min"], f"{min(hs):.2f} to {max(hs):.2f} m high, median {np.median(hs):.2f}" + (f"; too low at {low[:6]}" if low else ""))
    # Neighbouring cross-sections must not run through each other, or the mud
    # folds over itself (a sliver of roof edge beside a stair does that).
    fold = []
    for st_ in roofs._stations(cfg):
        for p, q in zip(st_, st_[1:] + st_[:1]):
            if p["seg"] in ("full", "spout"):
                along = np.array([p["n"][1], -p["n"][0]])
                back = min((q[k_] - p[k_]) @ along for k_ in ("po", "pi"))
                if back < -0.02:
                    fold.append((p["po"].round(2).tolist(), round(float(back), 2)))
    say("parapet folds", not fold, f"{len(fold)} places where it doubles back {fold[:3]}")

    st = params["stairs"][0] if params["stairs"] else None
    climb = None
    if st:
        climb = _climb(params, c, cfg, st, stair_objs, roof_objs, col_walls, shade, solid, mt, say)
    rc = cfg["roller"]

    # Spouts.
    near = {}
    marks = {m["id"]: m for m in params["marks"]}
    keep = [("steps", np.array(checks.stair_poly(st)))] if st else []
    keep += [("ladder", np.array(checks.ladder_poly(x))) for x in params.get("ladders", [])]
    keep += [("shed", np.array(s, float)) for s in params.get("sheds", [])]
    wet = []
    for rid, pts in cfg["_spouts"].items():
        r = R[rid]
        for p in pts:
            i = int(np.argmin([roofs._seg_dist([(r.P[j], r.P[(j + 1) % len(r.P)])], p[None])[0] for j in range(len(r.P))]))
            u = (r.P[(i + 1) % len(r.P)] - r.P[i])
            u /= np.linalg.norm(u)
            tip = p + np.array([u[1], -u[0]]) * (r.half[i] + cfg["spout"]["overhang"])
            wet.append(tip.round(1).tolist())
            for name, q in keep:
                near[name] = min(near.get(name, 9), 0.0 if roofs._inside(q, tip[None])[0] else roofs._dist(q, tip[None])[0])
            for op in params["openings"]:
                near[op["id"]] = min(near.get(op["id"], 9), np.linalg.norm(tip - op["at"]) - params["doors"]["width"] / 2)
            for k in c.get("spout_marks", ["tabun"]):
                if k in marks:
                    near[k] = min(near.get(k, 9), np.linalg.norm(tip - marks[k]["at"]) - marks[k]["r"])
    say("spouts", min(near.values()) >= c["spout_clear"], f"drip at {wet}; nearest: " + ", ".join(f"{k} {v:.1f} m" for k, v in near.items()))
    if "roof_mat" in params["checks"]:           # room on the roof, clear of the roller
        area, fits = checks.roof_room(params, avoid=(rc["at"], math.hypot(rc["length"], rc["diameter"]) / 2 + 0.05) if rc else None)
        say("flax mats", fits, f"{area:.1f} m2 free on the main roof; mat {params['checks']['roof_mat']['size']} fits: {fits}")
    way = [np.mean(g, axis=0) for g in cfg["_parapet_gaps"]] if not st or "landing" not in st else [_landing(st, mt)]
    far = min(np.linalg.norm(e - np.array(rc["at"])) for e in way) if rc else 0
    if rc:
        say("roller", far > c.get("roller_clear", 1.5), f"{far:.1f} m from the {'landing' if st else 'ladder'}")
    if shade is not None:
        _shade_checks(params, c, segs, R, shade, facts, col_walls, walls_t, st, mt, rng, say, climb)
    print(f"[roof] failures: {bad or 'none'}")
    return bad


def _landing(st, mt):
    foot, d, o, n, rise, tread = stairs.plan(st, mt)
    return foot + d * (stairs.run(st) - st["landing"] / 2)


def _climb(params, c, cfg, st, stair_objs, roof_objs, col_walls, shade, solid, mt, say):
    """Up the steps and over the wall onto the roof."""
    foot, d, o, n, rise, tread = stairs.plan(st, mt)
    L, W = stairs.run(st), st["width"]
    last = st.get("landing", tread)
    st_t = _tree([*stair_objs, *roof_objs])
    levels, head = [0.0], []
    ss = [(j + 0.55) * tread for j in range(n - 1)] + [L - last / 2]
    route = [foot + d * s + o * W * 0.5 for s in ss]
    # Over the wall onto the roof: turning on the landing, or straight on.
    if st.get("to_level"):                       # the yard of the level above is not part of this house
        route = route[:n]
    e, on, across = (foot + d * (L - last / 2), -o, d) if "landing" in st else (foot + d * L + o * W / 2, d, o)
    route += [e + on * k for k in (0.15, 0.45, 0.8)] if not st.get("to_level") else []
    for p in route:
        zs = [h.z for q in np.linspace(-0.25, 0.25, 7) if (h := st_t.ray_cast(Vector((*(p + o * q * (p is not None and len(levels) <= n)), 6.0)), DOWN)[0])]
        levels.append(float(np.median(zs)))
        head.append(solid.ray_cast(Vector((*p, levels[-1] + 0.3)), UP)[0] is None and
                    (shade is None or _tree([shade]).ray_cast(Vector((*p, levels[-1])), UP)[0] is None))
    steps = np.diff(levels)
    say("steps", steps.max() <= c["max_step"] and all(head), f"{n} steps, rises {steps[:n].min():.3f} to {steps[:n].max():.3f} m, "
        f"then {', '.join(f'{x:+.3f}' for x in steps[n:])} onto the roof; open sky over all of it: {all(head)}")
    V, F = _arrays(next(x for x in stair_objs if x.name.startswith("wall_stones")))
    core = _tree([*[x for x in stair_objs if not x.name.startswith("wall_stones")], *col_walls])
    dry, loose = floating(V, np.array(F), _islands(len(V), F), core)
    say("step stones", not loose, f"{_islands(len(V), F).max() + 1} stones, {len(loose)} loose {loose[:4]}")
    # What stands into the flight from the house wall, at body height.
    poke_in = []
    for s, zz in zip(ss, levels[1:]):
        for q in np.linspace(-0.3 * tread, 0.3 * tread, 3):
            for h in np.arange(0.3, 1.8, 0.1):          # above the next step's edge
                p = foot + d * (s + q) + o * W * 0.95
                hit = solid.ray_cast(Vector((*p, zz + h)), Vector((*-o, 0)), W)
                if hit[0] is not None:
                    poke_in.append(W * 0.95 - hit[3])
    say("room on the steps", W - max(poke_in, default=0) >= c["min_climb"], f"{W - max(poke_in, default=0):.2f} m clear at the tightest")
    if st.get("to_level"):
        return route, levels, n
    g0, g1 = cfg["_parapet_gaps"][0]
    gap_w = []
    for h in np.arange(0.08, 0.4, 0.08):
        for k in np.arange(0.03, cfg["parapet_thickness"], 0.06):
            p = Vector((*(e + on * k), mt + h))
            a, b = (solid.ray_cast(p, Vector((*(across * s), 0)), 3.0)[3] for s in (1, -1))
            gap_w.append((a or 9) + (b or 9))
    if "guard" in st:
        # From the middle of the landing, every way but back down and onto
        # the roof must meet the guard; and nothing on it may be too low.
        g, T = stairs.guard(st, cfg["parapet_thickness"]), cfg["parapet_thickness"]
        at = foot + d * (L - last / 2) + o * W / 2
        open_at = [round(math.degrees(a)) for a in np.arange(0, math.pi * 0.6, math.radians(4)) for h in (0.1, 0.25, 0.36)
                   if solid.ray_cast(Vector((*at, mt + h)), Vector((*(d * math.cos(a) + o * math.sin(a)), 0)), 1.3)[0] is None]
        mid = [(s, g["w1"] + T / 2) for s in np.arange(g["s0"] + 0.15, g["s1"] + T / 2, 0.05)] + \
              [(g["s1"] + T / 2, w) for w in np.arange(0.0, g["w1"] + T / 2, 0.05)]
        hs = [st_t.ray_cast(Vector((*(foot + d * s + o * w), 6.0)), DOWN)[0].z - mt for s, w in mid]
        room = [(st_t.ray_cast(Vector((*(foot + d * s + o * W / 2), mt + h)), Vector((*o, 0)), 2.0)[3] or 9) + W / 2
                for s in np.arange(g["s0"] + 0.1, g["s1"] - 0.05, 0.05) for h in (0.1, 0.25, 0.36)]
        say("landing guard", not open_at and min(hs) >= c["parapet_min"], f"{min(hs):.2f} to {max(hs):.2f} m high, median {np.median(hs):.2f}; "
            f"open where it should be shut: {sorted(set(open_at)) or 'nowhere'}")
        say("room on the landing", min(room) >= st["width"] - 0.05, f"{min(room):.2f} m from the wall to the guard at the tightest")
    say("parapet opening", min(gap_w) >= c["min_gap"], f"{min(gap_w):.2f} m wide at the tightest")
    return route, levels, n


def _shade_checks(params, c, segs, R, shade, facts, col_walls, walls_t, st, mt, rng, say, climb):
    """Headroom and light under the reeds, and who can see into a hiding space there."""
    # The shade.
    sh = _tree([shade])
    shed = np.array(params["sheds"][0], float)
    low = []
    for g in _poly(shed, 0.03, 0.27):
        if min(np.linalg.norm(g - p) for p in facts["poles"]) < 0.16:
            continue
        h = sh.ray_cast(Vector((*g, 0.05)), UP)[0]
        if h is not None:
            low.append((h.z, g))
    low.sort(key=lambda x: x[0])
    P = [np.array(p) for p in facts["poles"]]
    front = [h for h, g in low if g[1] > shed[:, 1].max() - 0.35] if not isinstance(params["shade"]["walls"]["back"], dict) else \
        [h for h, g in low if roofs._seg_dist([(P[0], P[1])], np.array(g)[None])[0] < 0.35]
    say("headroom", low[0][0] >= c["headroom"], f"{low[0][0]:.2f} m at the lowest, {np.median(front):.2f} m at the front")
    G = _poly(shed, 0.02, 0.27)
    cover = np.mean([sh.ray_cast(Vector((*g, 0.05)), UP)[0] is not None for g in G])
    say("light through", 0.02 < 1 - cover < 0.4, f"{1 - cover:.0%} of the shade is open to the sky")

    if "hiding" not in params["checks"]:
        return
    # Who can see the crouched man, past walls, shade and jars?
    h = params["checks"]["hiding"]
    (x0, x1), (y0, y1), (z0, z1) = h["body"]
    walls_shade = _tree([*col_walls, shade])
    walls_only = walls_t
    radius = checks._jar_radius(params)
    jars = [m for m in params["marks"] if m.get("jar")]

    def behind_jar(a, b):
        q = np.array(a) + np.linspace(0, 1, 500)[:, None] * (np.array(b) - np.array(a))
        for j in jars:
            f = (q[:, 2] - j["z"]) / j["h"]
            if ((f >= 0) & (f <= 1) & (np.hypot(*(q[:, :2] - j["at"]).T) <= radius(f))).any():
                return True
        return False
    out, (route, levels, n) = {}, climb
    eye = params["checks"]["roof"]["eye"]
    spots = {"the steps": [(p, lv + eye) for p, lv in zip(route[:n], levels[1:])],
             "the roof": [(g, mt + eye) for g in _poly(R[st["roof"]].inner, 0.4, 0.2)]}
    for name, E in spots.items():
        seen, bare, worst = 0, 0, 0.0
        total = 0
        for p, ez in E:
            s_ = 0
            for _ in range(c["sight_samples"]):
                b = Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)))
                a = Vector((*p, ez))
                v = b - a
                if walls_only.ray_cast(a, v.normalized(), v.length)[0] is not None or behind_jar(a, b):
                    continue
                bare += 1
                s_ += walls_shade.ray_cast(a, v.normalized(), v.length)[0] is None
            seen, worst, total = seen + s_, max(worst, s_ / c["sight_samples"]), total + c["sight_samples"]
        out[name] = worst
        print(f"[roof] hiding space from {name}: {seen / total:.1%} of sight lines get through, {worst:.0%} from the worst spot "
              f"({bare / total:.0%} without the shade)")
    say("hidden from above", max(out.values()) <= c["seen_max"], f"worst {max(out.values()):.0%}")
