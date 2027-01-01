"""Joins the lists of all exported buildings of a set (see export.py) into its folder and writes its README."""

import json
import os

from .build import ROOT, settings
from .export import DETAIL, GROUPS, LISTS, NOTES, OUT, REST, TEX, houses_names, keys, weights
from .build import RECIPES

BOATYARDS = "https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-boatyards-2026-12-26"
RELEASE = "https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-buildings-2026-12-26"
REST_RELEASE = "https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-lake-buildings-2027-01-01"
PLAYER = [
    "- **Steps** are at most 45 cm high: keep *Max Step Height* at Unreal's default of 45 cm.",
    "- **Low places:** in `dove1` (the cave with pigeon holes) and `oldtombs` the player has to crouch (about 130 cm). The roof in the sheep pen `pen1` leaves 170 cm. Everywhere else a standing player of 180 cm fits.",
    "- **Ladders** (`fieldhut2`, `wine_ruin`, `dove1`, `temple2`, and the mirrored ones) need climbing volumes. Their collision leans with them, but a mesh cannot be climbed by itself.",
    "- **Open edges:** quays, jetties, the theater, the quarries and the cisterns have no rail, as in life. Look at what a fall leads to.",
    "- The **breakwaters** (`mole1`, `mole2`) are loose boulders. Nobody walked them in the test.",
]


def intro(mans, n):
    return ["# The lake's other buildings: Unreal export", "",
            f"Everything on the plan's Buildings tab that came after the first 15: harbors, springs, farms, workshops, markets, inns, synagogues, ritual baths, Greek and Roman buildings, Gamla, Arbel village, ruins, hidden places and small pieces. {n} models, and mirrored versions of {len(mans) - n} of them. "
            "Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`BUILDING_SET=rest python -m buildings.export`). Do not edit by hand: rebuild instead.", "",
            f"The finished files are here: <{REST_RELEASE}>", "",
            "**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked through the exported collision by script, but nobody has opened them in Unreal. Check one building first (`inn2` is a good one).", "",
            "**This folder works alone.** Things and textures that the first buildings also use have the same names here, so a project that has them needs them only once.", "",
            "## Where they stand", "",
            "The positions are plotted for you in [witness-terrain](https://github.com/Mcquacks/witness-terrain), in `output/towns/*.json`: each building's model, place, turn and ground height. The ground there is shaped to fit.", ""]


def ground(mans):
    special = [m for m in mans if not m["mirror_of"] and m["ground"] not in ("", "Level ground.")]
    return ["- There is **no land and no lake** in these files. The plain sand and the water in the pictures were only for the pictures.",
            "- **Holes in the landscape:** `holes_in_the_land_ue_cm` in a building's list gives their outlines, in the building's own axes. These have some: " + ", ".join(f"`{m['building']}`" for m in mans if m["holes_in_the_land_ue_cm"]) + ".",
            "- **Shore pieces:** `lake_level_ue_cm` is the lake's surface measured from the piece's own ground. Let the lake bed cover their feet.",
            "- Walls start 14 cm under the ground, so small bumps leave no gap.", "",
            "What a building needs of its ground (also in its list, as `ground`):", "", "| Building | Ground |", "|---|---|",
            *[f"| `{m['building']}` | {m['ground']} |" for m in special], ""]


def load():
    mans, things = [], {}
    for k in keys():
        with open(os.path.join(LISTS, k + ".json"), encoding="utf-8") as f:
            m = json.load(f)
        for p in [p for p in m["parts"] if p["category"] == "things"]:
            t = things.setdefault(p["name"], {**p, "in": []})
            if t["digest"] != p["digest"]:
                raise SystemExit(f"{p['name']} is not the same thing in {k} and {t['in']}")
            t["in"].append(k)
        mans.append(m)
    return mans, things


def finish():
    mans, things = load()
    params = settings()
    used = sorted({n for m in mans for p in m["parts"] for n in p["materials"]})
    W, mats = weights(params), {}
    rec, tile0 = params["materials"]["recipes"], params["materials"]["bake"]["tile"]
    for r in rec:
        for n in [f"Town_{r}"] if r in RECIPES else houses_names(r):
            if f"M_{n}" in used:
                files = {}
                for label in ("BaseColor", "Roughness", "Normal"):
                    c = [f"T_{x}_{label}.png" for x in ([f"Town_{r}"] if r in RECIPES else houses_names(r))]
                    files[label] = next(x for x in c if os.path.exists(os.path.join(TEX, x)))
                mats[f"M_{n}"] = {"maps": files, "own_colour_weight": W.get(r, 0), "tile_m": rec[r].get("tile", tile0)}
    assert set(mats) == set(used), set(used) ^ set(mats)
    keep = {f for m in mats.values() for f in m["maps"].values()}
    for f in os.listdir(TEX):
        if f not in keep:
            os.remove(os.path.join(TEX, f))
    files = {p["file"] for m in mans for p in m["parts"]}
    there = {f for f in os.listdir(OUT) if f.endswith(".fbx")}
    if files - there:
        raise SystemExit(f"missing: {sorted(files - there)}")
    for f in there - files:
        os.remove(os.path.join(OUT, f))
    if REST:                                                               # what each needs of the land, as the map's makers have it
        with open(os.path.join(ROOT, "buildings", "ground.json"), encoding="utf-8") as f:
            land = json.load(f)
        for m in mans:
            g = land[m["mirror_of"] or m["building"]]
            m["ground"] = g["ground"]
            m["lake_level_ue_cm"] = None if g["water_level_m"] is None else round(g["water_level_m"] * 100, 1)
    for m in mans:
        with open(os.path.join(OUT, m["building"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(m, f, indent=1)
    index = {"units": "cm", "up": "Z", "materials": mats,
             "buildings": [{"manifest": m["building"] + ".json", **{k: m[k] for k in ("title", "about", "mirror_of", "covers_ue_cm", "triangles")}} for m in mans],
             "things": [{k: t[k] for k in ("name", "file", "triangles", "materials", "collision", "in")} for t in things.values()]}
    with open(os.path.join(OUT, "buildings.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=1)
    total = sum(p["triangles"] for m in mans for p in m["parts"] if p["category"] != "things") + sum(t["triangles"] for t in things.values())
    write(mans, things, mats, files, keep, total)
    print(f"{len(mans)} models, {len(files)} FBX files, {len(keep)} textures, {total:,} triangles, {len(things)} shared things")


def write(mans, things, mats, files, tex, total):
    doors = [(m["building"], q["mesh"], q["hinge"]) for m in mans for q in m["placements"] if q["kind"] == "door"]
    two = sorted({p["name"] for m in mans for p in m["parts"] if p.get("two_sided")})
    n = len([m for m in mans if not m["mirror_of"]])
    L = (intro(mans, n) if REST else ["# Buildings of Capernaum and its neighbors: Unreal export", "",
         f"The harbor, wells, ovens, shops, workshops, tombs and field buildings of the \"Build these first\" list: {n} models, and mirrored versions of {len(MIRRORED)} of them. "
         "Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`python -m buildings.export`). Do not edit by hand: rebuild instead.", "",
         f"The finished files are here: <{RELEASE}>", "",
         f"**The three boatyards (`boat1`, `boat2`, `boat3`) and the oar on Zebedee's jetty (`pair`) changed after that zip.** Their boats are now the same as the fishing boats in `export/vehicles`. Get the small zip here and unpack it over this folder: <{BOATYARDS}>", "",
         "**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked through the exported collision by script, but nobody has opened them in Unreal. Check one building first (`wine1` is a good one).", "",
         "**This folder works alone.** You do not need the houses' files for it.", ""]) + ["## The buildings", "", "| List | Building | What it is | Size on the ground | Triangles: building / things |", "|---|---|---|---|---:|"]
    for m in mans:
        a, b = m["covers_ue_cm"]["min"], m["covers_ue_cm"]["max"]
        L.append(f"| `{m['building']}.json` | {m['title']} | {m['about']} | {(b[0] - a[0]) / 100:.1f} x {(b[1] - a[1]) / 100:.1f} m | {m['triangles']['building']:,} / {m['triangles']['things']:,} |")
    L += ["", "A mirrored building (`_m`) has left and right changed over, and its own stones. Only buildings that stand in more than one place have one.", "",
          "`buildings.json` lists all of them, the things they share, and the maps of every material.", "",
          "## Setting a building down", "",
          "1. Import the FBX files listed under `parts` (shared things are in the folder once).",
          "2. Put every part of category `building` at **0, 0, 0**. They all have the same origin, at ground level, so they fall into place.",
          "3. Put every door and thing at the places in `placements` (location, `rotation_ue_deg` as pitch, yaw, roll, and scale).",
          "4. Group it all and move or turn the group. Do not scale it by -1: use the mirrored version.", "",
          "Conventions as for the houses: centimeters, Z up, Blender (x, y, z) m = Unreal (100x, -100y, 100z), so **north is -Y and east is +X**; DirectX normal maps; collision as `UCX_<mesh>_NN` in the same file; custom property `physics` = `movable` or `static`.", "",
          "`covers_ue_cm` is the box a building fills. `places_ue_cm` names useful spots in it (the way in, the counter, the oven...): all of them were reached in the walk test.", "",
          "## The ground is yours", ""] + (ground(mans) if REST else [
          "- There is **no land and no lake** in these files. The plain sand and the water in the pictures were only for the pictures.",
          "- **Holes in the landscape** are plotted for you in witness-terrain: [`output/holes.json`](https://github.com/Mcquacks/witness-terrain/blob/master/output/holes.json) and `output/holes_mask.png`, with the steps in that repository's README (\"Holes under the wells\"). Put the building exactly where that file says. It holds Capernaum's town well (`well1`) now; `well2` and `well3` are added when their towns are laid out. `kiln1` needs no hole: the ground under its clay pit is dipped in the terrain instead.",
          "- The harbor's quay and jetties and Zebedee's jetty have footings down to about 3.4 m below ground level. Let the lake bed cover their feet.",
          "- The boatyards and the harbor stand on the real shore: set them level with it, and let the land slope away under them.",
          "- Walls start 14 cm under the ground, so small bumps leave no gap.", ""]) + [
          "## Building parts", "", "| Part | What | Collision |", "|---|---|---|"]
    L += [f"| `{GROUPS[g]}` | {NOTES[g]} | {'none' if g == 'water' else 'yes, where the player can meet it'} |" for g in GROUPS]
    L += [f"| `Door_1`, `Door_2` | a door leaf, pivot at its hinge | 1 or more |", "",
          f"The stones of walls keep {DETAIL['stone']:.0%} of the triangles they have in the pictures. The big `Stone` meshes suit Nanite.", "",
          "## Doors", "", "Built standing as they are in the pictures. To shut an open one, turn it by `hinge.closes_yaw_ue_deg` about its own pivot.", "",
          "| Building | Door | Built | Turn to shut |", "|---|---|---|---:|"]
    L += [f"| {k} | `{d}` | {h['default_state']} | {h['closes_yaw_ue_deg']:g}° |" for k, d, h in doors]
    L += ["", *([] if REST else ["The wells' lids (`SM_Well1_Lid_1` and so on) are parts of their own too. `lid.closed_location_ue_cm` in `placements` is where the lid lies when the well is shut.", ""]),
          "## For the player", "", *(PLAYER if REST else [
          "- **Steps** are at most 45 cm high: keep *Max Step Height* at Unreal's default of 45 cm.",
          "- **Doorways** are at least 180 cm high. **The tombs are not:** the player has to crouch (about 105 cm) to get in.",
          "- **The round tower's ladder** (`tower2`, `tower2_m`) needs a climbing volume. Its collision leans with it, but a mesh cannot be climbed by itself.",
          "- **Open edges:** the quay, the jetties and the synagogue's unfinished walls and ramp have no rail, as in life. A fall from the quay ends in the water."]),
          "- In `placements`, `blocks_the_player: false` marks small things (cups, lamps, mats). Set those to ignore the player.", "",
          "## Materials", "",
          "Every mesh has one vertex colour layer (linear, 0 to 1). Import with *Vertex Color Import Option* = **Replace**. One material rule serves all of them:", "",
          "`Base Color = lerp(BaseColor map, VertexColor.RGB, weight) * VertexColor.A * 2`", "",
          "The weight belongs to the material (below; 0 where it is not listed). Alpha is brightness: 0.5 leaves the map as it is. It makes one stone differ from the next, so do not leave it out.", "",
          "| Material | Weight |", "|---|---:|"]
    L += [f"| `{k}` | {m['own_colour_weight']:g} |" for k, m in sorted(mats.items()) if m["own_colour_weight"]]
    L += ["", "The maps are 2048 px and tile; the meshes' UVs already have the right size. Maps not named `T_Town_...` are byte for byte those of the houses' exports, under the same names, so a project that has them needs them only once."]
    if two:
        L += ["", "Two-sided material needed for: " + ", ".join(f"`{t}`" for t in two) + "."]
    L += ["", "## Shared things", "", "| File | Triangles | In |", "|---|---:|---|"]
    L += [f"| `{t['file']}` | {t['triangles']:,} | {', '.join(t['in'])} |" for t in sorted(things.values(), key=lambda t: t["name"])]
    L += ["", "## Totals", "", f"{len(files)} FBX files, {total:,} triangles with each file counted once, {len(tex)} textures.", ""]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
