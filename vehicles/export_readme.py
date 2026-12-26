"""Joins the lists of all exported boats and carts into export/vehicles/ and writes its README."""

import json
import os

from buildings import export as bx

from .export import MANS, OUT, keys
from .scenes import settings

RELEASE = "https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-vehicles-2026-12-26"
STATES = {
    "sail_up": "sail set", "rowing": "oars out", "beached": "pulled up on the shore", "mast_down": "mast and sail laid in the boat", "swamped": "full of water", "overturned": "upside down on land",
    "sunk": "on the lake bed", "passengers": "awning up", "stone": "cut stone aboard", "animals": "straw, trough and hurdle; add your animals", "empty": "nothing aboard",
    "loaded": "sacks", "jars": "jars in straw", "fish": "fish baskets", "family": "a family's things", "parked": "shafts or pole on the ground", "no_sides": "parked, sides off", "tipped": "on its side", "broken_wheel": "one wheel off and broken",
    "harvest": "sheaves, tall sides", "timber": "roof beams", "wicker": "wicker body", "pots": "Zakkai's pots", "market": "market goods", "builder": "stone and tools", "pushed": "tilted for pushing", "knocked_over": "Mission 2: over, its pots spilled", "carried": "lifted by two people",
}


def finish():
    mans, files = [], {}
    for k in keys():
        with open(os.path.join(MANS, k + ".json"), encoding="utf-8") as f:
            m = json.load(f)
        for p in m["files"]:
            t = files.setdefault(p["name"], {**p, "in": []})
            if t["digest"] != p["digest"]:
                raise SystemExit(f"{p['name']} is not the same thing in {k} and {t['in']}")
            t["in"].append(k)
        mans.append(m)
    params = settings()
    used = sorted({n for t in files.values() for n in t["materials"]})
    W, rec, tile0, mats = bx.weights(params), params["materials"]["recipes"], params["materials"]["bake"]["tile"], {}
    for r in rec:
        for n in [f"Town_{r}"] if r in bx.RECIPES else bx.houses_names(r):
            if f"M_{n}" in used:
                maps = {label: next(x for x in (f"T_{q}_{label}.png" for q in ([f"Town_{r}"] if r in bx.RECIPES else bx.houses_names(r))) if os.path.exists(os.path.join(bx.TEX, x))) for label in ("BaseColor", "Roughness", "Normal")}
                mats[f"M_{n}"] = {"maps": maps, "own_colour_weight": W.get(r, 0), "tile_m": rec[r].get("tile", tile0)}
    assert set(mats) == set(used), set(used) ^ set(mats)
    keep = {f for m in mats.values() for f in m["maps"].values()}
    for f in os.listdir(bx.TEX):
        if f not in keep:
            os.remove(os.path.join(bx.TEX, f))
    there = {f[:-4] for f in os.listdir(OUT) if f.endswith(".fbx")}
    if set(files) - there:
        raise SystemExit(f"missing: {sorted(set(files) - there)}")
    for f in there - set(files):
        os.remove(os.path.join(OUT, f + ".fbx"))
    for m in mans:
        with open(os.path.join(OUT, m["craft"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, indent=1)
    index = {"units": "cm", "up": "Z", "materials": mats, "crafts": [{"manifest": m["craft"] + ".json", **{k: m[k] for k in ("title", "size_cm")}, "states": list(m["states"])} for m in mans],
             "files": [{k: t[k] for k in ("name", "file", "category", "triangles", "materials", "collision", "in")} for t in files.values()]}
    with open(os.path.join(OUT, "vehicles.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=1)
    total = sum(t["triangles"] for t in files.values())
    write(mans, files, mats, keep, total)
    print(f"{len(mans)} crafts, {len(files)} FBX files, {len(keep)} textures, {total:,} triangles")


def write(mans, files, mats, tex, total):
    two = sorted(n for n, t in files.items() if t.get("two_sided"))
    boats = [m for m in mans if m["craft"] not in ("cart", "oxcart", "handcart", "barrow")]
    L = ["# Boats and carts of Capernaum: Unreal export", "",
         f"{len(boats)} boats and {len(mans) - len(boats)} carts, made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`python -m vehicles.export`). Do not edit by hand: rebuild instead. What is known and what is a guess: `vehicles/SOURCES.md` there.", "",
         f"The finished files are here: <{RELEASE}>", "",
         "**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked round and through the exported collision by script. Try `skiff1` and `handcart` first.", "",
         "**This folder works alone.** Things named `SM_T_...` that the buildings' export also has are the same meshes under the same names, and so are the maps, so a project that has them needs them only once. New maps here: `T_Town_hull_wood`, `hide`, `pitch`, `painted`, `lake_in` and `mask`.", "",
         "## What is here", "", "| List | What | Length x width x height, as in the first state | States | Most triangles in one state |", "|---|---|---|---|---:|"]
    for m in mans:
        a = m["size_cm"]
        L.append(f"| `{m['craft']}.json` | {m['title']} | {a[0] / 100:.1f} x {a[1] / 100:.1f} x {a[2] / 100:.1f} m | {', '.join(f'`{s}`' for s in m['states'])} | {max(m['triangles'].values()):,} |")
    L += ["", "Widths include oars, sail or yoke where that state has them.", "", "| State | Means |", "|---|---|"]
    L += [f"| `{s}` | {STATES[s]} |" for s in dict.fromkeys(s for m in mans for s in m["states"])]
    L += ["", "## Putting one together", "",
          "1. In the craft's list, pick a state under `states`. Each entry names a `part` and where it stands (location in cm, `rotation_ue_deg` as pitch, yaw, roll).",
          "2. `parts` says which `mesh` that part is and which `things` belong to it, such as the jars of a load. A thing's place is given **from its part**, so attach it to the part. A part whose `mesh` is null is only its things.",
          "3. Attach all parts to one actor. To change state, move, add or take away parts.",
          "4. A part named more than once in a state (wheels, oars, pins) is the same mesh used again.", "",
          "Centimeters, Z up. **Forward is Unreal +X.** Blender (x, y, z) m = Unreal (100x, -100y, 100z). Every mesh's origin is its pivot. Collision is `UCX_<mesh>_NN` in the same file. DirectX normal maps.", "",
          "`unused_in_states` names parts that are ready but stand in no state: poles, spare wheels, the water masks.", "",
          "## Boats", "",
          "- **Origin:** under the keel, amidships. `floats_with_origin_below_water_cm` is how deep that point lies when the boat floats level.",
          "- **Keep the lake out of the boat:** `water_mask` fills the inside of the hull. Use it to hide the water there. Do not draw it. The swamped states have `water_inside` instead.",
          "- **The hull's collision is hollow:** a player can stand, walk and climb in it. From floor to bench to deck is never more than 45 cm. The rail is too high to step over from outside: set the player inside when he boards.",
          "- **Oars** turn about their pin; the blade points along the part's own -Y in Unreal. While they are out, nobody can walk along the benches.",
          "- **The steering oar** turns about its own length (Z) at its lashing.",
          "- **The oar pin** is a part of its own, so it can snap.",
          "- **Sail:** swap `sail_set` and `sheets` for `sail_rolled`. The set sail is one stiff shape, blown forward, with no collision. `mast_down` shows where mast and yard lie.",
          "- **The lamp** on the patrol boat: put the flame at its spout, 11.5 cm forward of the pole and 148 cm above its foot.",
          "- `fish1` to `fish5` share every part except the hull and the sails.", "",
          "## Carts", "",
          "- **Wheels** turn about Y through their pivot. The ox cart's `wheels` are one part with the axle, because they turn together.",
          "- **Light cart:** `harness_donkey` is built for a donkey about 1 m high at the back. Fit it to yours. No animals are included.",
          "- **Ox cart:** `yoke` is for two oxen side by side, 84 cm between their necks.",
          "- **Hand cart:** `pushed` is tilted for pushing. `spill` is the straw, jars and shards of Mission 2.",
          "- Sides lift off. Loads are parts of their own, so a cart can be robbed or unloaded one load at a time.", "",
          "## Materials", "",
          "The same rule as for the buildings. Import vertex colors with **Replace**:", "",
          "`Base Color = lerp(BaseColor map, VertexColor.RGB, weight) * VertexColor.A * 2`", "", "| Material | Weight |", "|---|---:|"]
    L += [f"| `{k}` | {m['own_colour_weight']:g} |" for k, m in sorted(mats.items()) if m["own_colour_weight"]]
    L += ["", "Weight 0 where a material is not listed. The maps are 2048 px and tile. `M_Town_lake_in` is a stand-in for your own water, and `M_Town_mask` is never drawn."]
    if two:
        L += ["", "Two-sided material needed for: " + ", ".join(f"`{t}`" for t in two) + "."]
    L += ["", "## Parts", "", "| File | What | Triangles | Collision shapes | In |", "|---|---|---:|---:|---|"]
    L += [f"| `{t['file']}` | {t['note'] or 'thing'} | {t['triangles']:,} | {t['collision'] or 'none'} | {', '.join(t['in'])} |" for t in sorted(files.values(), key=lambda t: (t["category"] == "things", t["name"]))]
    L += ["", "## Totals", "", f"{len(files)} FBX files, {total:,} triangles with each file counted once, {len(tex)} textures.", ""]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
