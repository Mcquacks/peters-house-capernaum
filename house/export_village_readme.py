"""The README that goes with the village houses' Unreal export (export_village.py)."""

WORD = {"ladder": "ladder", "steps": "stone steps", "level_above": "its roofs are the yard or lane above"}
REPO = "https://github.com/Mcquacks/peters-house-capernaum"


def write(path, ex, men, man, params, pale):
    parts = {}
    for m in men:
        for r in m["parts"]:
            parts[r["name"]] = r
    peters = {"T_" + r for r in ex["plain_from"]["peter"]}
    maps = sorted({f for q in man["materials"].values() for f in q.values()})
    base = lambda f: f.rsplit("_", 1)[0]
    of_peter = sorted({base(f)[2:] for f in maps if base(f) in peters})
    of_hanan = sorted({base(f)[2:] for f in maps if base(f)[2:] in ex["plain_from"]["hanan"]})
    st = next(m["way_to_the_roof"] for m in men if m["way_to_the_roof"]["kind"] in ("steps", "level_above"))
    say = ex["readme"]
    alone = ex.get("own_things")                         # one house: nothing is shared or mirrored
    pre = man["houses"][0]["house"].rsplit("_", 1)[0] + "_"
    L = [f"# {say['title']}: Unreal export", "",
         f"{say['intro']} Made by the scripts in <{REPO}> (`build_house.py --village-export {ex['name']}`). Do not edit by hand: rebuild instead.", "",
         f"The finished files are here: <{REPO}/releases/tag/{say['release']}>", "",
         "**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, "
         "but nobody has opened them in Unreal. Check one house first.", "",
         "**This folder works alone.** You do not need Peter's or Hanan's files for it.", "",
         "## The houses", "", "| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |", "|---|---|---|---|---|---|---:|"]
    for h, m in zip(man["houses"], men):
        L.append(f"| `{h['manifest']}` | {h['title']} | {h['household']} | {WORD[h['way_to_the_roof']]} | {h['street_door'] or 'none: one comes up from the lower level'} | {', '.join(h['may_touch']) or 'none'} | {h['triangles']['building']:,} / {h['triangles']['things']:,} |")
    L += ["", *([] if alone else ["A mirrored house has the same plan with left and right changed over, but its own stones, roof, repairs, mud tone and places for things.", ""]),
          "`village.json` lists which maps belong to each material." if alone else "`village.json` lists all houses, the things they share, and which maps belong to each material.", "",
          "## Setting a house down", "",
          "1. Import the FBX files the house's manifest lists under `parts` (they are all in this folder" + (")." if alone else "; shared things are in it once)."),
          "2. Put every building part at its `location_ue_cm`, with no turn. The house's own origin is the **south-west corner of its plot, at street level**.",
          "3. Put every thing at the places in `placements` (location, `rotation_ue_deg` as pitch, yaw, roll, and scale).",
          "4. Group it all and move the group from the origin. The house can be turned as a whole.", "",
          "Conventions as for Peter's house: centimetres, Z up, Blender (x, y, z) m = Unreal (100x, -100y, 100z), so **north is -Y and east is +X**; DirectX normal maps; collision as `UCX_<mesh>_NN` in the same file; "
          "custom property `physics` = `movable` or `static`. There is no ground, lane or light in this folder: the map brings those.", "",
          "### Beside other houses", "",
          "- `outline_ue_cm` is everything the house covers seen from above, with roof edges, beam ends and spouts. Two houses fit when their outlines do not cross.",
          "- `sides` says for east, north, west and south whether a neighbour may stand against it (`may_touch`), and if not, why: a door, a window or a roof spout is there.",
          *[f"- {x}" for x in say["beside"]],
          "- `street_door` says where the door is and which way it looks.", "",
          "## Furniture", "",
          "Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: "
          "the default set, which you may change for another family).", "",
          "## Things that move", "",
          "- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.",
          "- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.",
          *[f"- {x}" for x in say["moves"]],
          *([] if alone else ["- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two."]),
          "- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.", "",
          "## Up to the roof", "",
          f"- **Stone steps:** steep and real, as the old ones were: each {st['rise_cm']:g} cm high and {st['tread_cm']:g} cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.",
          "- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), "
          "`width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him." + say.get("ladder", ""),
          "- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.",
          f"- **Doorways** are 180 cm high; the collision over them starts {ex['export']['door_headroom'] * 100:.0f} cm higher so a 180 cm player gets through. A small ducking animation would help.", "",
          "## Materials", "",
          f"- Every house has its own mud and wood tones: `M_{men[0]['street_door']['part'].split('_')[1]}_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.",
          *([] if alone else ["- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them."]),
          "- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.",
          "- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):", "",
          "| Channel | Mark | How to use it in the material |", "|---|---|---|"]
    for ch, name, k in zip("RGBA", ("soot", "sun-bleached patches (old house only)" if any(q["mask"] == "pale" for q in pale) else "not used", "damp", "trodden earth"), looks(params, pale)):
        c = "leave out" if k is None else (f"mix toward linear colour ({', '.join(f'{v:g}' for v in k['color'])})" if "color" in k else f"multiply the colour by {k['tint']:g}") + f", strength {k['strength']:g} × mask; roughness toward {k['rough']:g}"
        L.append(f"| {ch} | {name} | {c} |")
    w = {f"M_{k}": r["vertex"] for k, r in params["materials"]["recipes"].items() if r.get("vertex")}
    used = {m for r in parts.values() for m in r["materials"]}
    L += ["", "- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: " +
          ", ".join(f"`{k}` {v:g}" for k, v in sorted(w.items()) if any(u == k or u.endswith(k[1:]) for u in used)) + ". Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.",
          f"- Tiling maps are 2048 px; one tile is {params['materials']['bake']['tile']:g} m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.", "",
          "### The same as in the other exports", "",
          "These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:", "",
          f"- from Peter's house (`export/textures/`): {', '.join(f'`{r}`' for r in of_peter)}",
          f"- from Hanan's house (`export/hanan/textures/`): {', '.join(f'`{r}`' for r in of_hanan)}", "",
          "No mesh is shared with those two folders.", ""]
    if alone:
        L += ["## Things", "", "| File | Triangles | Physics |", "|---|---:|---|"]
        L += [f"| `{r['file']}` | {r['triangles']:,} | {r['physics']} |" for r in sorted(parts.values(), key=lambda r: r["name"]) if r["category"] == "things"]
    else:
        L += ["## Shared things", "", "| File | Triangles | Physics | In |", "|---|---:|---|---|"]
    for r in man["shared_things"]:
        L.append(f"| `{r['file']}` | {r['triangles']:,} | {r['physics']} | {', '.join(h.replace(pre, '') for h in r['in_houses'])} |")
    L += ["", *([] if alone else ["A letter at the end (a, b, c) is another shape of the same thing.", ""]), "## Building parts", "", "| Part | What | Collision |", "|---|---|---|"]
    seen = {}
    for m in men:
        for r in m["parts"]:
            if not r["shared"] and r["category"] != "things":
                n = r["name"].split("_", 2)[2]
                q = seen.setdefault(n, [r["note"], set(), []])
                q[1].add(len(r["collision"]))
                q[2].append(m["house"].replace(pre, ""))
    for n, (note, c, hs) in sorted(seen.items()):
        L.append(f"| `{n}` | {note or n.replace('_', ' ').lower()} (in {'all' if len(hs) == len(men) else ', '.join(hs)}) | {'none' if c == {0} else f'{min(c)} to {max(c)} UCX' if len(c) > 1 else f'{max(c)} UCX'} |")
    tot = sum(r["triangles"] for r in parts.values())
    L += ["", "The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.", "", "## Totals", "",
          f"{len(parts)} FBX files, {tot:,} triangles with each file counted once, {len(maps)} textures.", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))


def looks(params, pale):
    """What each mask stands for here; None if no village house has it."""
    k = params["materials"]["grime"]["make"]
    out = []
    for c in ("soot", "pale", "damp", "trodden"):
        s = [q for q in [*k.values(), *pale] if isinstance(q, dict) and q["mask"] == c]
        out.append(max(s, key=lambda q: q["strength"]) if s else None)
    return out
