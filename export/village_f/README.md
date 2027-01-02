# Large town houses, type F: Unreal export

Two large town houses for Magdala, each with its mirror. Shealtiel's house has a ritual bath sunk 2 m into the floor. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export f`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2027-01-01-greek>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `f_1.json` | Shealtiel, the salt merchant | Shealtiel, salt merchant, with his wife Mariamme, his mother Tabitha and their maids; his own ritual bath | stone steps | south | none | 938,709 / 203,706 |
| `f_1m.json` | The salt merchant's house, mirrored | Shealtiel, salt merchant, with his wife Mariamme, his mother Tabitha and their maids; his own ritual bath | stone steps | south | none | 945,238 / 203,628 |
| `f_2.json` | Mariam of Magdala | Mariam and her household | stone steps | south | none | 791,046 / 166,506 |
| `f_2m.json` | Mariam's house, mirrored | Mariam and her household | stone steps | south | none | 790,144 / 166,466 |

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
- The ritual bath of `f_1` and `f_1m` reaches 2.3 m below the floor: cut a hole in the landscape under `Pool`.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Window shutters** `SM_<house>_shutter_<window>` and `..._leaf_2`: two leaves for each window, placed as they hang by default (`hinge.default_state`); `closes_yaw_ue_deg` shuts a leaf, `opens_yaw_ue_deg` opens it wide, both from where it hangs.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 24.2 cm high and 25 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_F1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_leather` 0.75, `M_linen_undyed` 0.8, `M_paint_black` 0.45, `M_paint_green` 0.45, `M_paint_ochre` 0.45, `M_paint_red` 0.45, `M_plaster` 0.45, `M_produce` 0.92, `M_stick` 0.55, `M_water` 1, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `bronze`, `chalkstone`, `cookware`, `earth`, `floor`, `lead`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sackcloth`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_balance_a.fbx` | 890 | movable | 1 |
| `SM_V_balance_b.fbx` | 890 | movable | 1m |
| `SM_V_bale_a.fbx` | 828 | movable | 2 |
| `SM_V_bale_b.fbx` | 828 | movable | 2m |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 1, 1m, 2m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 2 |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 2, 2m |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 1, 1m |
| `SM_V_bed_blue_a.fbx` | 2,404 | movable | 2 |
| `SM_V_bed_blue_c.fbx` | 2,404 | movable | 2m |
| `SM_V_bed_c.fbx` | 2,404 | movable | 1, 1m |
| `SM_V_bed_green_c.fbx` | 2,404 | movable | 2, 2m |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 2, 2m |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 1, 1m |
| `SM_V_bed_small_a.fbx` | 2,404 | movable | 2, 2m |
| `SM_V_bed_small_c.fbx` | 2,404 | movable | 1, 1m |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 2, 2m |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 1m |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 1 |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 1m, 2 |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1, 2m |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1m, 2m |
| `SM_V_bowl_a_c.fbx` | 272 | movable | 1, 2 |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 2m |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 1, 1m |
| `SM_V_bronze_jug_a.fbx` | 980 | movable | 2m |
| `SM_V_bronze_jug_b.fbx` | 980 | movable | 1m |
| `SM_V_bronze_jug_c.fbx` | 980 | movable | 1, 2 |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1, 1m |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 2 |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 2m |
| `SM_V_casserole_b.fbx` | 438 | movable | 1, 2 |
| `SM_V_casserole_c.fbx` | 438 | movable | 1m, 2m |
| `SM_V_chest_a.fbx` | 484 | movable | 2, 2m |
| `SM_V_chest_b.fbx` | 484 | movable | 1m |
| `SM_V_chest_c.fbx` | 484 | movable | 1 |
| `SM_V_cistern_head_a.fbx` | 1,104 | movable | 1, 1m, 2 |
| `SM_V_cistern_head_c.fbx` | 1,104 | movable | 2m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 1, 1m, 2, 2m |
| `SM_V_cloak_pale_a.fbx` | 10,536 | movable | 1, 1m, 2, 2m |
| `SM_V_coin_box_a.fbx` | 2,792 | movable | 1 |
| `SM_V_coin_box_c.fbx` | 2,792 | movable | 1m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 2m |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 1m, 2 |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1 |
| `SM_V_couch_ochre_b.fbx` | 2,404 | movable | 1 |
| `SM_V_couch_ochre_c.fbx` | 2,404 | movable | 1m |
| `SM_V_cup_a_a.fbx` | 156 | movable | 1 |
| `SM_V_cup_a_b.fbx` | 156 | movable | 1m, 2, 2m |
| `SM_V_firewood_a.fbx` | 384 | movable | 2 |
| `SM_V_firewood_b.fbx` | 384 | movable | 1 |
| `SM_V_firewood_c.fbx` | 384 | movable | 1m, 2m |
| `SM_V_floor_mat_small_a.fbx` | 792 | movable | 2 |
| `SM_V_floor_mat_small_b.fbx` | 792 | movable | 1 |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 1m, 2m |
| `SM_V_goat_trough_c.fbx` | 436 | movable | 1, 1m |
| `SM_V_hank_blue_a.fbx` | 3,942 | movable | 2 |
| `SM_V_hank_blue_b.fbx` | 3,942 | movable | 2m |
| `SM_V_hank_gold_b.fbx` | 3,942 | movable | 2 |
| `SM_V_hank_gold_c.fbx` | 3,942 | movable | 2m |
| `SM_V_hank_red_c.fbx` | 3,942 | movable | 2, 2m |
| `SM_V_hearth_a.fbx` | 514 | movable | 1m, 2 |
| `SM_V_hearth_b.fbx` | 514 | movable | 1, 2m |
| `SM_V_hearth_block_a.fbx` | 2,420 | movable | 2, 2m |
| `SM_V_hearth_block_c.fbx` | 2,420 | movable | 1, 1m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1, 2, 2m |
| `SM_V_jar_a_c.fbx` | 642 | movable | 1m |
| `SM_V_jar_b_a.fbx` | 642 | movable | 2 |
| `SM_V_jar_b_c.fbx` | 642 | movable | 1, 1m, 2m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1, 2 |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1m, 2m |
| `SM_V_juglet_a.fbx` | 418 | movable | 1m, 2 |
| `SM_V_juglet_c.fbx` | 418 | movable | 1, 2m |
| `SM_V_ladle_a.fbx` | 180 | movable | 1m, 2 |
| `SM_V_ladle_b.fbx` | 180 | movable | 2m |
| `SM_V_ladle_c.fbx` | 180 | movable | 1 |
| `SM_V_lampstand_b.fbx` | 656 | movable | 1, 1m, 2m |
| `SM_V_lampstand_c.fbx` | 656 | movable | 2 |
| `SM_V_letter_table_a.fbx` | 408 | movable | 1, 1m |
| `SM_V_patched_mat_a.fbx` | 2,832 | movable | 1, 1m |
| `SM_V_plain_table_b.fbx` | 144 | movable | 1, 1m, 2 |
| `SM_V_plain_table_c.fbx` | 144 | movable | 2m |
| `SM_V_round_table_a.fbx` | 864 | movable | 1m |
| `SM_V_round_table_c.fbx` | 864 | movable | 1 |
| `SM_V_sack_a.fbx` | 748 | movable | 2, 2m |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1, 2 |
| `SM_V_sack_b_b.fbx` | 748 | movable | 2m |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1m |
| `SM_V_sack_big_a.fbx` | 748 | movable | 1m |
| `SM_V_sack_big_c.fbx` | 748 | movable | 1 |
| `SM_V_sack_c.fbx` | 748 | movable | 1, 1m |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1m |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1 |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2, 2m |
| `SM_V_salt_sack_c.fbx` | 748 | movable | 1, 1m |
| `SM_V_scroll_basket_a.fbx` | 3,792 | movable | 1, 2 |
| `SM_V_scroll_basket_b.fbx` | 3,792 | movable | 1m |
| `SM_V_scroll_basket_c.fbx` | 3,792 | movable | 2m |
| `SM_V_side_table_c.fbx` | 408 | movable | 2, 2m |
| `SM_V_silver_cup_a.fbx` | 1,240 | movable | 1 |
| `SM_V_silver_cup_c.fbx` | 1,240 | movable | 1m |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 2, 2m |
| `SM_V_small_basket_a.fbx` | 1,682 | movable | 2m |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 2 |
| `SM_V_spindle_a.fbx` | 398 | movable | 1, 1m |
| `SM_V_stone_bench_a.fbx` | 1,728 | movable | 1m |
| `SM_V_stone_bench_b.fbx` | 1,728 | movable | 1 |
| `SM_V_stone_bench_c_a.fbx` | 1,364 | movable | 2 |
| `SM_V_stone_bench_c_c.fbx` | 1,364 | movable | 2m |
| `SM_V_stone_bench_s_a.fbx` | 1,304 | movable | 1m |
| `SM_V_stone_bench_s_b.fbx` | 1,304 | movable | 2, 2m |
| `SM_V_stone_bench_s_c.fbx` | 1,304 | movable | 1 |
| `SM_V_stone_table_a.fbx` | 408 | movable | 2 |
| `SM_V_stone_table_c.fbx` | 408 | movable | 1, 1m, 2m |
| `SM_V_stool_a.fbx` | 120 | movable | 1, 1m, 2m |
| `SM_V_stool_c.fbx` | 120 | movable | 2 |
| `SM_V_stool_fine_a.fbx` | 120 | movable | 1m, 2, 2m |
| `SM_V_stool_fine_b.fbx` | 120 | movable | 1 |
| `SM_V_strongbox_b.fbx` | 528 | movable | 1, 1m, 2 |
| `SM_V_strongbox_c.fbx` | 528 | movable | 2m |
| `SM_V_upright_loom_b.fbx` | 6,108 | movable | 2m |
| `SM_V_upright_loom_c.fbx` | 6,108 | movable | 2 |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 1, 1m |
| `SM_V_water_trough_b.fbx` | 716 | movable | 1 |
| `SM_V_water_trough_c.fbx` | 716 | movable | 1m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 1 |
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 1m, 2, 2m |
| `SM_V_writing_things_b.fbx` | 1,612 | movable | 1m |
| `SM_V_writing_things_c.fbx` | 1,612 | movable | 1 |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `Column_1` | stuccoed stone column; carries a porch beam (in 2, 2m) | 1 UCX |
| `Column_2` | stuccoed stone column; carries a porch beam (in 2, 2m) | 1 UCX |
| `Floor_bath` | beaten earth (in 1, 1m) | 9 UCX |
| `Floor_change` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_couple` | beaten earth (in 1, 1m) | 3 UCX |
| `Floor_entry` | beaten earth (in all) | 2 UCX |
| `Floor_family` | beaten earth (in 1, 1m) | 3 UCX |
| `Floor_food` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_guest` | beaten earth (in 2, 2m) | 3 UCX |
| `Floor_hall` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_kitchen` | beaten earth (in all) | 2 UCX |
| `Floor_loom` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_maids` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_mariam` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_mother` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_office` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_pas` | beaten earth (in 1, 1m) | 3 UCX |
| `Floor_porch` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_porter` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_serv` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_store` | beaten earth (in all) | 2 UCX |
| `Floor_wc` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_wood` | beaten earth (in 2, 2m) | 2 UCX |
| `FrontBeams` | the porches' beams on the columns (in 2, 2m) | 1 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `Pool` | the ritual bath: steps and sides, 2 m deep; it needs a hole in the landscape under it (in 1, 1m) | 11 UCX |
| `PoolWater` | the water's surface; give it a water material and a water volume down to the floor (in 1, 1m) | none |
| `Roof_bath` | roof bath (in 1, 1m) | 6 UCX |
| `Roof_change` | roof change (in 1, 1m) | 5 UCX |
| `Roof_couple` | roof couple (in 1, 1m) | 6 UCX |
| `Roof_entry` | roof entry (in all) | 4 UCX |
| `Roof_family` | roof family (in 1, 1m) | 6 UCX |
| `Roof_food` | roof food (in all) | 4 to 7 UCX |
| `Roof_guest` | roof guest (in 2, 2m) | 6 to 7 UCX |
| `Roof_hall` | roof hall (in all) | 3 to 6 UCX |
| `Roof_kitchen` | roof kitchen (in all) | 4 to 5 UCX |
| `Roof_loom` | roof loom (in 2, 2m) | 5 UCX |
| `Roof_maids` | roof maids (in all) | 6 to 8 UCX |
| `Roof_mariam` | roof mariam (in 2, 2m) | 4 to 5 UCX |
| `Roof_mother` | roof mother (in 1, 1m) | 4 to 5 UCX |
| `Roof_office` | roof office (in 1, 1m) | 5 UCX |
| `Roof_pas` | roof pas (in 1, 1m) | 5 UCX |
| `Roof_porch` | roof porch (in 2, 2m) | 3 to 4 UCX |
| `Roof_porter` | roof porter (in 1, 1m) | 4 UCX |
| `Roof_serv` | roof serv (in 2, 2m) | 6 UCX |
| `Roof_store` | roof store (in all) | 4 to 5 UCX |
| `Roof_wc` | roof wc (in 1, 1m) | 4 to 5 UCX |
| `Roof_wood` | roof wood (in 2, 2m) | 5 UCX |
| `ShutterStops` | the laths the shutters close against, all windows (in all) | none |
| `Steps` | steps (in all) | 14 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Thresholds` | thresholds (in all) | 15 to 23 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in all) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 20 to 24 UCX |
| `Walls_front_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 20 to 27 UCX |
| `Walls_side_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 40 to 65 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 1 UCX |
| `WindowBars` | iron bars of all windows (in all) | 27 to 28 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 5 to 12 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

458 FBX files, 3,689,265 triangles with each file counted once, 157 textures.
