# Small Greek houses, type S: Unreal export

Five small Greek houses on 7.2 x 8 m, each with its mirror, for Hippos and Tiberias. The wine shop is two models, one for each level: `s_5` and `s_5u`. Put both at the same x and y, the upper one higher by `other_level.higher_by_cm` in the manifest. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export s`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2027-01-01-greek>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `s_1.json` | Small Greek house | a plain small house: a priest, a magistrate or a water carrier | stone steps | south | none | 191,395 / 38,398 |
| `s_1m.json` | Small Greek house, mirrored | a plain small house: a priest, a magistrate or a water carrier | stone steps | south | none | 193,592 / 38,450 |
| `s_2.json` | Small Greek house with a shop | a shop: butcher, silversmith or wine seller | stone steps | south | none | 205,124 / 40,125 |
| `s_2m.json` | Small Greek house with a shop, mirrored | a shop: butcher, silversmith or wine seller | stone steps | south | none | 210,085 / 39,891 |
| `s_3.json` | Small Greek house with a porch | a small house with a porch: schoolmaster, gymnasium master or scribe | ladder | south | none | 188,201 / 54,196 |
| `s_3m.json` | Small Greek house with a porch, mirrored | a small house with a porch: schoolmaster, gymnasium master or scribe | ladder | south | none | 188,867 / 54,248 |
| `s_4.json` | Small Greek house with a workshop | a workshop: smith, potter, leather worker or rope-maker | stone steps | south | none | 197,004 / 37,006 |
| `s_4m.json` | Small Greek house with a workshop, mirrored | a workshop: smith, potter, leather worker or rope-maker | stone steps | south | none | 195,619 / 36,954 |
| `s_5.json` | Wine shop, street level | a gambling room or wine shop at the street | stone steps | south | east, north | 189,181 / 21,442 |
| `s_5u.json` | Wine shop, upper room | the keeper's room above | ladder | none: one comes up from the lower level | none | 61,243 / 32,844 |
| `s_5m.json` | Wine shop, street level, mirrored | a gambling room or wine shop at the street | stone steps | south | north, west | 192,191 / 21,442 |
| `s_5um.json` | Wine shop, upper room, mirrored | the keeper's room above | ladder | none: one comes up from the lower level | none | 61,029 / 32,844 |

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
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Shop front** (`s_2`, `s_5`): the counter board (open) and `shop_shut` (closed) are two states of one thing.
- **Window shutters** `SM_<house>_shutter_<window>` and `..._leaf_2`: two leaves for each window, placed as they hang by default (`hinge.default_state`); `closes_yaw_ue_deg` shuts a leaf, `opens_yaw_ue_deg` opens it wide, both from where it hangs.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.7 cm high and 24 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him. `s_3` has a ladder to the roof, and so has the upper room of the wine shop.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_S1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_leather` 0.75, `M_linen_undyed` 0.8, `M_paint_black` 0.45, `M_paint_green` 0.45, `M_paint_ochre` 0.45, `M_paint_red` 0.45, `M_plaster` 0.45, `M_produce` 0.92, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `bronze`, `chalkstone`, `cookware`, `earth`, `floor`, `lead`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `plaster`, `produce`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_amphora_row_2_a.fbx` | 2,524 | movable | 5, 5m |
| `SM_V_amphora_row_a.fbx` | 3,708 | movable | 5 |
| `SM_V_amphora_row_c.fbx` | 3,708 | movable | 5m |
| `SM_V_balance_a.fbx` | 890 | movable | 2m |
| `SM_V_balance_c.fbx` | 890 | movable | 2 |
| `SM_V_bed_a.fbx` | 2,404 | movable | 2, 2m, 4m |
| `SM_V_bed_b.fbx` | 2,404 | movable | 4 |
| `SM_V_bed_green_a.fbx` | 2,404 | movable | 1 |
| `SM_V_bed_green_b.fbx` | 2,404 | movable | 3, 3m, 5um |
| `SM_V_bed_green_c.fbx` | 2,404 | movable | 1m, 5u |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1m |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 1, 2, 2m |
| `SM_V_bowl_small_c.fbx` | 272 | movable | 5, 5m |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 2m |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1m, 2, 2m, 3m |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 1, 3, 4, 5 |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 4m, 5m |
| `SM_V_carry_basket_b.fbx` | 2,554 | movable | 4 |
| `SM_V_carry_basket_c.fbx` | 2,554 | movable | 4m |
| `SM_V_casserole_a.fbx` | 438 | movable | 3 |
| `SM_V_casserole_b.fbx` | 438 | movable | 1 |
| `SM_V_casserole_c.fbx` | 438 | movable | 1m, 3m |
| `SM_V_chest_a.fbx` | 484 | movable | 2m, 3, 4, 5um |
| `SM_V_chest_b.fbx` | 484 | movable | 1, 2, 3m, 4m |
| `SM_V_chest_c.fbx` | 484 | movable | 1m, 5u |
| `SM_V_cistern_head_a.fbx` | 1,104 | movable | 4, 4m |
| `SM_V_cistern_head_b.fbx` | 1,104 | movable | 2m, 3 |
| `SM_V_cistern_head_c.fbx` | 1,104 | movable | 1, 1m, 2, 3m, 5, 5m |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 1, 1m, 4, 4m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 2, 2m, 3m, 5u |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 3, 5um |
| `SM_V_cloak_pale_a.fbx` | 10,536 | movable | 1, 1m, 3, 3m |
| `SM_V_cloak_pale_b.fbx` | 10,536 | movable | 2, 2m, 4 |
| `SM_V_cloak_pale_c.fbx` | 10,536 | movable | 4m |
| `SM_V_coin_box_a.fbx` | 2,792 | movable | 5 |
| `SM_V_coin_box_b.fbx` | 2,792 | movable | 2, 5m |
| `SM_V_coin_box_c.fbx` | 2,792 | movable | 2m |
| `SM_V_coin_handful_a.fbx` | 624 | movable | 5m |
| `SM_V_coin_handful_b.fbx` | 624 | movable | 5 |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 1, 3m |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1m, 3 |
| `SM_V_couch_s_a.fbx` | 2,404 | movable | 3, 3m |
| `SM_V_couch_s_b.fbx` | 2,404 | movable | 1 |
| `SM_V_couch_s_c.fbx` | 2,404 | movable | 1m |
| `SM_V_cup_a_a.fbx` | 156 | movable | 1, 1m, 2, 5 |
| `SM_V_cup_a_b.fbx` | 156 | movable | 2m, 5m |
| `SM_V_cup_b_a.fbx` | 156 | movable | 5 |
| `SM_V_cup_b_c.fbx` | 156 | movable | 5m |
| `SM_V_floor_mat_small_a.fbx` | 792 | movable | 4m |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 4 |
| `SM_V_hearth_b.fbx` | 514 | movable | 1m |
| `SM_V_hearth_block_a.fbx` | 1,840 | movable | 3 |
| `SM_V_hearth_block_b.fbx` | 1,840 | movable | 1, 1m, 3m |
| `SM_V_hearth_c.fbx` | 514 | movable | 1, 3, 3m |
| `SM_V_jar_a_a.fbx` | 642 | movable | 2m, 3, 4m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1, 1m, 3m, 4 |
| `SM_V_jar_a_c.fbx` | 642 | movable | 2 |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 3, 3m |
| `SM_V_jar_b_b.fbx` | 642 | movable | 2m |
| `SM_V_jar_b_c.fbx` | 642 | movable | 1m, 2 |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1, 2, 3 |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1m |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 2m, 3m |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 2 |
| `SM_V_kitchen_stone_c.fbx` | 106 | movable | 2m |
| `SM_V_ladle_a.fbx` | 180 | movable | 3m |
| `SM_V_ladle_b.fbx` | 180 | movable | 1, 1m |
| `SM_V_ladle_c.fbx` | 180 | movable | 3 |
| `SM_V_lampstand_b.fbx` | 656 | movable | 5um |
| `SM_V_lampstand_c.fbx` | 656 | movable | 5u |
| `SM_V_onions_b.fbx` | 1,266 | movable | 2, 2m |
| `SM_V_plain_table_b.fbx` | 144 | movable | 2m |
| `SM_V_plain_table_c.fbx` | 144 | movable | 2 |
| `SM_V_round_table_a.fbx` | 864 | movable | 5u |
| `SM_V_round_table_b.fbx` | 864 | movable | 1, 2, 2m, 3, 5, 5m |
| `SM_V_round_table_c.fbx` | 864 | movable | 1m, 3m, 5um |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 2m |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2 |
| `SM_V_scroll_basket_b.fbx` | 3,792 | movable | 3m |
| `SM_V_scroll_basket_c.fbx` | 3,792 | movable | 3 |
| `SM_V_shop_shut_1_a.fbx` | 332 | movable | 2 |
| `SM_V_shop_shut_1_b.fbx` | 332 | movable | 2m |
| `SM_V_shop_shut_2_a.fbx` | 332 | movable | 5 |
| `SM_V_shop_shut_2_b.fbx` | 332 | movable | 5m |
| `SM_V_shutter_leaf_1_b.fbx` | 160 | movable | 2 |
| `SM_V_shutter_leaf_1_c.fbx` | 160 | movable | 2m |
| `SM_V_shutter_leaf_2_c.fbx` | 160 | movable | 5, 5m |
| `SM_V_shutter_leaf_up_1_b.fbx` | 160 | movable | 2m |
| `SM_V_shutter_leaf_up_1_c.fbx` | 160 | movable | 2 |
| `SM_V_shutter_leaf_up_2_a.fbx` | 160 | movable | 5m |
| `SM_V_shutter_leaf_up_2_b.fbx` | 160 | movable | 5 |
| `SM_V_stone_bench_a.fbx` | 1,728 | movable | 5, 5m |
| `SM_V_stone_bench_s_a.fbx` | 1,304 | movable | 5 |
| `SM_V_stone_bench_s_b.fbx` | 1,304 | movable | 3, 5m |
| `SM_V_stone_bench_s_c.fbx` | 1,304 | movable | 3m |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 2m |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 2 |
| `SM_V_stool_1_a.fbx` | 120 | movable | 1 |
| `SM_V_stool_1_b.fbx` | 120 | movable | 1m, 2, 4, 4m, 5, 5um |
| `SM_V_stool_1_c.fbx` | 120 | movable | 2m, 5u, 5m |
| `SM_V_wine_jug_a.fbx` | 418 | movable | 5 |
| `SM_V_wine_jug_b.fbx` | 418 | movable | 5m |
| `SM_V_work_bench_a.fbx` | 288 | movable | 4m |
| `SM_V_work_bench_b.fbx` | 288 | movable | 4 |
| `SM_V_writing_things_a.fbx` | 1,612 | movable | 3 |
| `SM_V_writing_things_c.fbx` | 1,612 | movable | 3m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `Column_1` | stuccoed stone column; carries a porch beam (in 3, 3m) | 1 UCX |
| `Column_2` | stuccoed stone column; carries a porch beam (in 3, 3m) | 1 UCX |
| `Floor_back` | beaten earth (in 5, 5m) | 2 UCX |
| `Floor_bed` | beaten earth (in 1, 1m, 3, 3m) | 2 UCX |
| `Floor_hall` | beaten earth (in 1, 1m, 2, 2m, 3, 3m, 4, 4m) | 2 to 3 UCX |
| `Floor_kitchen` | beaten earth (in 1, 1m, 2, 2m, 3, 3m) | 2 to 3 UCX |
| `Floor_pas` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_porch` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_shop` | beaten earth (in 2, 2m, 5, 5m) | 2 UCX |
| `Floor_upper` | beaten earth (in 5u, 5um) | 2 UCX |
| `Floor_work` | beaten earth (in 4, 4m) | 3 UCX |
| `FrontBeams` | the porches' beams on the columns (in 3, 3m) | 1 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `OuterPlaster` | white lime plaster round the outside, a thin layer in front of the wall (in all) | none |
| `Roof_back` | roof back (in 5, 5m) | 8 UCX |
| `Roof_bed` | roof bed (in 1, 1m, 3, 3m) | 4 to 5 UCX |
| `Roof_hall` | roof hall (in 1, 1m, 2, 2m, 3, 3m, 4, 4m) | 4 to 8 UCX |
| `Roof_kitchen` | roof kitchen (in 1, 1m, 2, 2m, 3, 3m) | 5 to 8 UCX |
| `Roof_pas` | roof pas (in 4, 4m) | 6 UCX |
| `Roof_porch` | roof porch (in 3, 3m) | 5 UCX |
| `Roof_shop` | roof shop (in 2, 2m, 5, 5m) | 9 to 10 UCX |
| `Roof_upper` | roof upper (in 5u, 5um) | 9 UCX |
| `Roof_work` | roof work (in 4, 4m) | 7 to 8 UCX |
| `ShutterStops` | the laths the shutters close against, all windows (in all) | none |
| `Steps` | steps (in 1, 1m, 2, 2m, 4, 4m, 5, 5m) | 13 to 18 UCX |
| `Tabun` | tabun (in 1, 1m, 2, 2m, 3, 3m, 4, 4m, 5, 5m) | 1 UCX |
| `Thresholds` | thresholds (in all) | 1 to 6 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in all) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 1 to 10 UCX |
| `Walls_front_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 3 to 11 UCX |
| `Walls_side_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 9 to 26 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 2, 2m, 3, 3m, 4, 4m, 5, 5m) | 2 to 5 UCX |
| `WindowBars` | iron bars of all windows (in all) | 2 to 9 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 2 to 3 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

451 FBX files, 2,286,807 triangles with each file counted once, 244 textures.
