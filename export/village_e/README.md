# Small terraced houses, type E: Unreal export

Four small houses of about 8 x 7 m for the steep villages, and each of them mirrored. The back is dug into the hill, and the roof is level with the yard or lane of the house above: about 3 m higher. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export e`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-27-terraced>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `e_1.json` | The house on the lane | a poor family; the door on the lane, a small yard in front | ladder | south | east, north, west | 105,139 / 63,485 |
| `e_1m.json` | The house on the lane, mirrored | a poor family; the door on the lane, a small yard in front | ladder | south | east, north, west | 104,903 / 62,881 |
| `e_2.json` | The house with a stall | a family with a goat; a stall that opens on the lane, a light yard behind | ladder | south | east, north, west | 102,929 / 60,293 |
| `e_2m.json` | The house with a stall, mirrored | a family with a goat; a stall that opens on the lane, a light yard behind | ladder | south | east, north, west | 103,826 / 60,215 |
| `e_3.json` | The corner house | a family at the corner of the row; a second door onto the roof of the house below | ladder | west | east, north | 100,977 / 60,645 |
| `e_3m.json` | The corner house, mirrored | a family at the corner of the row; a second door onto the roof of the house below | ladder | east | north, west | 100,963 / 60,775 |
| `e_4.json` | The house below the lane | a family below the lane; one comes in from above | its roofs are the yard or lane above | north | east, west | 114,258 / 50,719 |
| `e_4m.json` | The house below the lane, mirrored | a family below the lane; one comes in from above | its roofs are the yard or lane above | north | east, west | 115,568 / 50,629 |

A mirrored house has the same plan with left and right changed over, but its own stones, roof, repairs, mud tone and places for things.

`village.json` lists all houses, the things they share, and which maps belong to each material.

## Setting a house down

1. Import the FBX files the house's manifest lists under `parts` (they are all in this folder; shared things are in it once).
2. Put every building part at its `location_ue_cm`, with no turn. The house's own origin is the **south-west corner of its plot, at street level**.
3. Put every thing at the places in `placements` (location, `rotation_ue_deg` as pitch, yaw, roll, and scale).
4. Group it all and move the group from the origin. The house can be turned as a whole.

Conventions as for Peter's house: centimetres, Z up, Blender (x, y, z) m = Unreal (100x, -100y, 100z), so **north is -Y and east is +X**; DirectX normal maps; collision as `UCX_<mesh>_NN` in the same file; custom property `physics` = `movable` or `static`. There is no ground, lane or light in this folder: the map brings those.

### Beside other houses

- `outline_ue_cm` is everything the house covers seen from above, with roof edges, beam ends and spouts. Two houses fit when their outlines do not cross.
- `sides` says for east, north, west and south whether a neighbour may stand against it (`may_touch`), and if not, why: a door, a window or a roof spout is there.
- The back wall holds the hill: solid stone, with no door or window. Bring the earth of the next terrace right up against it, level with the roof.
- The roof has a gap in its edge at the back, where one steps over from the terrace above.
- `e_4` is entered from above: its street door stands 3 m up, level with the lane behind the house, and steps lead down into its court.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23 cm high and 23.4 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_E1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_leather` 0.75, `M_linen_undyed` 0.8, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `chalkstone`, `cookware`, `earth`, `floor`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 1m |
| `SM_V_basket_figs_b.fbx` | 3,278 | movable | 1, 3, 4m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 3m, 4 |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 2, 2m, 4m |
| `SM_V_basket_lentils_b.fbx` | 3,922 | movable | 1m, 3 |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 1, 3m, 4 |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 1m, 4m |
| `SM_V_bed_mat_b.fbx` | 792 | movable | 1, 2, 2m, 4 |
| `SM_V_bed_mat_b_a.fbx` | 792 | movable | 1, 1m, 4, 4m |
| `SM_V_bed_mat_b_b.fbx` | 792 | movable | 3 |
| `SM_V_bed_mat_b_c.fbx` | 792 | movable | 2, 2m, 3m |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 3, 3m |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 1, 3m, 4m |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 2 |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 1m, 2m, 3, 4 |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 1, 4, 4m |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1m, 3m |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 3 |
| `SM_V_blanket_child_b.fbx` | 2,496 | movable | 2m |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 2 |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1m, 2m |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 2, 4, 4m |
| `SM_V_bowl_a_c.fbx` | 272 | movable | 1, 3, 3m |
| `SM_V_bowl_b_a.fbx` | 272 | movable | 1, 2m |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 3, 4 |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 1m, 2, 3m, 4m |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 3m, 4, 4m |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 1, 1m, 2, 2m, 3 |
| `SM_V_broom_a.fbx` | 1,028 | movable | 1, 1m |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 2 |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 2m |
| `SM_V_casserole_a.fbx` | 438 | movable | 2, 2m, 4, 4m |
| `SM_V_casserole_b.fbx` | 438 | movable | 1m, 3 |
| `SM_V_casserole_c.fbx` | 438 | movable | 1, 3m |
| `SM_V_chest_a.fbx` | 484 | movable | 1, 2, 2m |
| `SM_V_chest_b.fbx` | 484 | movable | 3, 4, 4m |
| `SM_V_chest_c.fbx` | 484 | movable | 1m, 3m |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 1m, 3 |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 1, 4 |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 2, 2m, 3m, 4m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 1 |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 1m, 2, 3, 3m, 4 |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 2m, 4m |
| `SM_V_cup_a_a.fbx` | 156 | movable | 4, 4m |
| `SM_V_cup_a_b.fbx` | 156 | movable | 3 |
| `SM_V_cup_a_c.fbx` | 156 | movable | 1, 1m, 2, 2m, 3m |
| `SM_V_cup_b_a.fbx` | 156 | movable | 1, 3m |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1m |
| `SM_V_cup_b_c.fbx` | 156 | movable | 2, 2m, 3, 4, 4m |
| `SM_V_firewood_a.fbx` | 384 | movable | 3, 4 |
| `SM_V_firewood_b.fbx` | 384 | movable | 1, 2, 2m |
| `SM_V_firewood_c.fbx` | 384 | movable | 1m, 3m, 4m |
| `SM_V_goat_trough_b.fbx` | 436 | movable | 2m |
| `SM_V_goat_trough_c.fbx` | 436 | movable | 2 |
| `SM_V_hearth_a.fbx` | 514 | movable | 1, 2, 4 |
| `SM_V_hearth_b.fbx` | 514 | movable | 3m, 4m |
| `SM_V_hearth_c.fbx` | 514 | movable | 1m, 2m, 3 |
| `SM_V_jar_a_a.fbx` | 642 | movable | 1, 2, 3m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1m, 3, 4m |
| `SM_V_jar_a_c.fbx` | 642 | movable | 2m, 4 |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 1m, 3m |
| `SM_V_jar_b_b.fbx` | 642 | movable | 3, 4 |
| `SM_V_jar_b_c.fbx` | 642 | movable | 2, 2m, 4m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 2m, 3 |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1, 3m |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 1m, 2, 4, 4m |
| `SM_V_juglet_a.fbx` | 418 | movable | 1, 2, 3m |
| `SM_V_juglet_b.fbx` | 418 | movable | 2m, 3, 4 |
| `SM_V_juglet_c.fbx` | 418 | movable | 1m, 4m |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 2, 4, 4m |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 1, 1m, 2m, 3, 3m |
| `SM_V_ladle_a.fbx` | 180 | movable | 3 |
| `SM_V_ladle_b.fbx` | 180 | movable | 1m, 2, 2m, 4, 4m |
| `SM_V_ladle_c.fbx` | 180 | movable | 1, 3m |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 1m |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 1 |
| `SM_V_mattock_c.fbx` | 326 | movable | 1, 1m |
| `SM_V_sack_a.fbx` | 748 | movable | 3m, 4m |
| `SM_V_sack_b.fbx` | 748 | movable | 4 |
| `SM_V_sack_b_a.fbx` | 748 | movable | 3m |
| `SM_V_sack_b_b.fbx` | 748 | movable | 2m, 4 |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1, 1m, 2, 3, 4m |
| `SM_V_sack_c.fbx` | 748 | movable | 1, 1m, 2, 2m, 3 |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 2, 3m, 4 |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1, 2m, 4m |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 1m, 3 |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 2, 2m, 3 |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 3m |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 4m |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 1m, 2m, 3 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 1, 2, 3m, 4 |
| `SM_V_stool_a.fbx` | 120 | movable | 1, 3, 3m, 4 |
| `SM_V_stool_b.fbx` | 120 | movable | 2m |
| `SM_V_stool_c.fbx` | 120 | movable | 1m, 2, 4m |
| `SM_V_straw_heap_low_c.fbx` | 2,144 | movable | 2, 2m |
| `SM_V_tether_a.fbx` | 948 | movable | 2 |
| `SM_V_tether_b.fbx` | 948 | movable | 2m |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 1m, 2, 3m |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 1, 2m, 3 |
| `SM_V_window_cloth_1_b.fbx` | 11,120 | static | 1, 2, 4 |
| `SM_V_window_cloth_1_c.fbx` | 11,120 | static | 3 |
| `SM_V_window_cloth_2_a.fbx` | 11,120 | static | 2m |
| `SM_V_window_cloth_2_c.fbx` | 11,120 | static | 1m, 3m, 4m |
| `SM_V_window_cloth_closed_1_a.fbx` | 10,600 | static | 1, 4 |
| `SM_V_window_cloth_closed_1_b.fbx` | 10,600 | static | 3 |
| `SM_V_window_cloth_closed_1_c.fbx` | 10,600 | static | 2 |
| `SM_V_window_cloth_closed_2_a.fbx` | 10,600 | static | 1m |
| `SM_V_window_cloth_closed_2_b.fbx` | 10,600 | static | 3m |
| `SM_V_window_cloth_closed_2_c.fbx` | 10,600 | static | 2m, 4m |
| `SM_V_window_rod_a.fbx` | 162 | static | 1, 2, 2m, 3, 3m, 4 |
| `SM_V_window_rod_b.fbx` | 162 | static | 4m |
| `SM_V_window_rod_c.fbx` | 162 | static | 1m |
| `SM_V_wooden_fork_a.fbx` | 424 | movable | 2, 2m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 3 |
| `SM_V_wool_basket_b.fbx` | 2,926 | movable | 4 |
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 1, 1m, 3m, 4m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_back` | cloth on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_front` | rush mat on its rod; no collision, so the player walks through (in 1, 1m, 4, 4m) | none |
| `DoorCloth_door_yard` | cloth on its rod; no collision, so the player walks through (in 2, 2m, 3, 3m) | none |
| `Floor_back` | beaten earth (in 1, 1m, 4, 4m) | 2 to 3 UCX |
| `Floor_east` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_front` | beaten earth (in 1, 1m, 2, 2m, 4, 4m) | 3 to 4 UCX |
| `Floor_stall` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_store` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_west` | beaten earth (in 3, 3m) | 2 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `Roof_back` | roof back (in 1, 1m, 4, 4m) | 4 to 12 UCX |
| `Roof_east` | roof east (in 3, 3m) | 6 UCX |
| `Roof_front` | roof front (in 1, 1m, 2, 2m, 4, 4m) | 6 to 8 UCX |
| `Roof_stall` | roof stall (in 2, 2m) | 4 to 5 UCX |
| `Roof_store` | roof store (in all) | 4 to 13 UCX |
| `Roof_west` | roof west (in 3, 3m) | 6 UCX |
| `Steps` | steps (in 4, 4m) | 13 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Thresholds` | thresholds (in all) | 4 to 5 UCX |
| `Walls_court_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4m) | 8 UCX |
| `Walls_light_yard` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m, 3, 3m) | 2 UCX |
| `Walls_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 27 to 28 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 4 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 2 to 6 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

318 FBX files, 1,146,406 triangles with each file counted once, 144 textures.
