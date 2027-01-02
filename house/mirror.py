"""The mirrored twin of a house: the same plan with left and right changed
over. Only the layout is mirrored. The house is then built anew from its own
seed, so its stones, roof and repairs are not a reflection of the first.

A preset is a twin when it says "mirror_of": "<preset>". Everything else in
it is laid over the mirrored settings.

How each value is changed over (W = width of the plot):
  a place (x, y)            -> (W - x, y)
  a wall a -> b             -> b' -> a', so its left side stays its left side
  a distance s along a wall -> length - s
  a direction (degrees)     -> 180 - direction
  a turn (degrees)          -> -turn
"""

import copy
import math

SWAP = {"lo": "hi", "hi": "lo", "left": "right", "right": "left"}


def mirrored(params, lengths):
    """params with its layout mirrored; lengths = {wall id: length}."""
    c = copy.deepcopy(params)
    W = c["preset"]["plot"][0]

    def pt(p):
        return [round(W - p[0], 4), *p[1:]]

    def pts(P):
        return [pt(p) for p in reversed(P)]

    def move(d, *keys):
        for k in keys:
            if k in d:
                d[k] = pt(d[k])

    def aim(d, *keys):                       # a direction, seen from above
        for k in keys:
            if k in d:
                d[k] = (180 - d[k]) % 360

    def turn(d, *keys):
        for k in keys:
            if k in d:
                d[k] = -d[k]

    def span(d, k="s"):
        L = lengths[d["wall"]]
        d[k] = [round(L - x, 4) for x in reversed(d[k])]

    def flat(d, k="outline"):                # an outline on a wall: (s, z)
        L = lengths[d["wall"]]
        d[k] = [[round(L - s, 4), z] for s, z in reversed(d[k])]

    c["ground"]["x"] = [W - x for x in reversed(c["ground"]["x"])]
    for w in c["walls"]:
        w["a"], w["b"] = pt(w["b"]), pt(w["a"])
        ja, jb = w.pop("join_a", None), w.pop("join_b", None)
        w.update({k: v for k, v in (("join_a", jb), ("join_b", ja)) if v is not None})
    for o in c["openings"]:
        move(o, "at", "label_at")
        if "hinge" in o.get("fit", {}):
            o["fit"]["hinge"] = SWAP[o["fit"]["hinge"]]
        elif o.get("fit", {}).get("closure") in ("plank", "hurdle"):
            o["fit"]["hinge"] = "hi"
        if "side" in o.get("fit", {}):           # the side a curtain is drawn to
            o["fit"]["side"] = SWAP[o["fit"]["side"]]
    for d in c["labels"]:
        move(d, "at")
    for d in c["courtyards"]:
        move(d, "label_at")
        d["outline"] = pts(d["outline"])
    for d in c["stairs"]:
        move(d, "at", "label_at")
        turn(d, "toward")
        if "parapet_gap" in d and "landing" not in d:      # beside a landing it is counted along the flight, which turns with it
            d["parapet_gap"] = d["parapet_gap"][::-1]
    for d in c.get("ladders", []):
        move(d, "at", "label_at")
    if "pool" in c:                          # its steps still come down from the side between the first two corners
        c["pool"]["corners"] = [pt(c["pool"]["corners"][i]) for i in (1, 0, 3, 2)]
    for d in c["marks"]:
        move(d, "at", "label_at", "from", "to")
        turn(d, "turn", "rot")
        if "points" in d:
            d["points"] = pts(d["points"])

    r = c["roofs"]
    for room in r["rooms"]:
        n = len(room["outline"])
        room["outline"] = pts(room["outline"])
        if "bearing" in room:
            room["bearing"] = [[n - 1 - i for i in side] for side in room["bearing"]]
        if room.get("spouts") is not None:
            room["spouts"] = [[(n - 2 - i) % n, round(1 - t, 4)] for i, t in room["spouts"]]
        if "blind" in room:
            room["blind"] = [(n - 2 - i) % n for i in room["blind"]]
        if "open_edges" in room:
            room["open_edges"] = [(n - 2 - i) % n for i in room["open_edges"]]
        if "open_spans" in room:
            P = room["outline"]
            L = lambda i: math.dist(P[i], P[(i + 1) % n])
            room["open_spans"] = [[(n - 2 - i) % n, round(L((n - 2 - i) % n) - b, 4), round(L((n - 2 - i) % n) - a, 4)] for i, a, b in room["open_spans"]]
    for p in (r.get("remud") or {}).get("patches", []):
        move(p, "at")
        turn(p, "angle_deg")
    if "necks" in r:
        r["necks"]["at"] = [pt(p) for p in r["necks"]["at"]]
    if r.get("roller"):
        move(r["roller"], "at")
        aim(r["roller"], "angle_deg")

    s = c["stone_walls"]
    for q in s.get("relaid", []):
        span(q)
        if "jamb" in q:
            q["jamb"] = SWAP[q["jamb"]]
    for q in s.get("slumps", []):
        q["at"] = round(lengths[q["wall"]] - q["at"], 4)
    if s.get("bulge_out"):
        q = s["bulge_out"]
        q["at"] = [round(lengths[q["wall"]] - q["at"][0], 4), q["at"][1]]
    for k in ("patch", "smear"):
        if s.get(k):
            flat(s[k])

    k = c["checks"]
    move(k, "from")
    k["to"] = {n: pt(p) for n, p in k["to"].items()}
    for w in k["home"].get("ways", []):
        move(w, "from")
        w["to"] = {n: pt(p) for n, p in w["to"].items()}
    for f in k["home"].get("fires", []):
        move(f, "at")

    if "plot_sides" in c:
        q, ew = c["plot_sides"], {"east": "west", "west": "east"}
        if q["street_door"]:                         # an upper level has none
            q["street_door"] = "-".join(ew.get(s, s) for s in q["street_door"].split("-"))
        q["may_touch"] = [s for s in ("east", "north", "west", "south") if ew.get(s, s) in q["may_touch"]]
    for w in c.get("party_walls", []):
        w["line"] = pts(w["line"])
    for m in c["materials"]["grime"].get("marks", []):
        move(m, "at")
        if "box" in m:
            m["box"] = [W - m["box"][1], W - m["box"][0], *m["box"][2:]]
        if "line" in m:
            m["line"] = pts(m["line"])
    if c.get("sheds"):
        c["sheds"] = [pts(P) for P in c["sheds"]]
    if c.get("shade"):
        q = c["shade"]
        q["walls"]["left"], q["walls"]["right"] = q["walls"]["right"], q["walls"]["left"]
        for w in q["walls"].values():
            for k in ("line", "path"):
                if isinstance(w, dict) and k in w:
                    w[k] = pts(w[k])
        q["poles"]["at"] = pts(q["poles"]["at"])
    if c.get("roof_post"):
        move(c["roof_post"], "at")
        aim(c["roof_post"], "along_deg")
    if "columns" in c:
        c["columns"]["at"] = pts(c["columns"]["at"])[::-1]
    for b in c.get("front_beams", []):
        b["a"], b["b"] = pt(b["b"]), pt(b["a"])
    if c.get("fallen_roof"):
        for b in c["fallen_roof"]["beams"]:
            move(b, "from", "to")
        c["fallen_roof"]["heap"]["outline"] = pts(c["fallen_roof"]["heap"]["outline"])
        turn(c["fallen_roof"]["heap"], "reeds_deg")
    for h in c.get("hollows", {}).get("items", []):
        move(h, "at")
        turn(h.get("lamp", {}), "turn")

    y = c["yard"]
    move(y["ground"], *(k for k in ("low_at", "low_at_2") if k in y["ground"]))
    for q in (y, *y.get("second_households", [])):
        if "oven" in q:                              # a set of its own can be only a water jar
            aim(q["oven"], "mouth_deg")
        if "mill" in q:
            turn(q["mill"], "mat_turn")
            aim(q["mill"], "peg_deg")
        if "water_jar" in q:
            turn(q["water_jar"], "turn")
            if "chock_from" in q["water_jar"]:       # three stones, 120 degrees apart
                q["water_jar"]["chock_from"] = (180 - q["water_jar"]["chock_from"] - 240.6) % 360
        if "brushwood" in q:
            move(q["brushwood"], "at")
            aim(q["brushwood"], "dir_deg")
    for n in y.get("net_poles", {}).get("nets", []):
        n["side"] = -n.get("side", 1)               # which hem hangs on which side of the pole
    if "lines" in y["paths"]:
        y["paths"]["lines"] = [[pt(p) for p in L] for L in y["paths"]["lines"]]
    if "rails" in y:
        move(y["rails"]["post"], "at")
        move(y["rails"], "wall_at")
        turn(y["rails"], "side")
    if "straw" in y:
        move(y["straw"], "lies_at")
        if "points" in y["straw"]:
            y["straw"]["points"] = pts(y["straw"]["points"])

    h = c["home"]
    for g in h["pegs"]:
        move(g, "at")
        if "along" in g:
            g["along"] = [-a for a in g["along"]]
    for i in h["items"]:
        if "at" in i:                               # on another thing: measured from its middle
            i["at"] = [-i["at"][0], *i["at"][1:]] if "over" in i else i["at"] if "rack" in i else pt(i["at"])
        if "tip" in i:                              # tipped along its length: it points the other way
            i["turn"] = 180 - i.get("turn", 0.0)
        else:
            turn(i, "turn")
        turn(i, "roller")
    for m in h["models"].values():
        turn(m, "side")                             # to which side a cloth is tied
    return c
