# The centurion's house: Unreal export

One large Roman house on a plot of about 25 x 20 m: rooms round a service yard and a house court, straight walls of squared basalt, white lime plaster outside and red painted walls in the best rooms. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export x`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-26-centurion>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `x_6.json` | Marcellus, the centurion | Marcellus, centurion of the garrison, with his steward Philon, the cook Phoebus, the stable boy Syros, the servant Tychon and the Greek tutor Theodotos | stone steps | south | none | 689,237 / 219,088 |

`village.json` lists which maps belong to each material.

## Setting a house down

1. Import the FBX files the house's manifest lists under `parts` (they are all in this folder).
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
- **Two-leaf street door** `SM_<house>_StreetDoor_leaf_2`: its own pivot and `hinge`; open the first leaf, then this one.
- **Window shutters** `SM_<house>_shutter_<window>` and `..._leaf_2`: two leaves for each window, placed as they hang by default (`hinge.default_state`); `closes_yaw_ue_deg` shuts a leaf, `opens_yaw_ue_deg` opens it wide, both from where it hangs.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.7 cm high and 25 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him. The house has stone steps to the southern roof and a ladder to the northern one, `SM_<house>_Ladder`. They stand in the manifest under `way_to_the_roof` and `way_to_the_roof.ladder`.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_X6_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_leather` 0.75, `M_linen_undyed` 0.8, `M_paint_red` 0.45, `M_plaster` 0.45, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `chalkstone`, `cookware`, `earth`, `floor`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Things

| File | Triangles | Physics |
|---|---:|---|
| `SM_X6_Ladder.fbx` | 6,736 | movable |
| `SM_X6_StreetDoor_bar.fbx` | 12 | movable |
| `SM_X6_StreetDoor_leaf.fbx` | 200 | movable |
| `SM_X6_StreetDoor_leaf_2.fbx` | 176 | movable |
| `SM_X6_armor_stand_b.fbx` | 9,604 | movable |
| `SM_X6_basket_figs_a.fbx` | 3,278 | movable |
| `SM_X6_basket_lentils_b.fbx` | 3,922 | movable |
| `SM_X6_bed_b.fbx` | 2,404 | movable |
| `SM_X6_bed_mat_b.fbx` | 792 | movable |
| `SM_X6_bed_mat_b_b.fbx` | 792 | movable |
| `SM_X6_bed_small_b.fbx` | 2,404 | movable |
| `SM_X6_blanket_a_c.fbx` | 3,328 | movable |
| `SM_X6_blanket_b_c.fbx` | 2,496 | movable |
| `SM_X6_blanket_new_b.fbx` | 3,328 | movable |
| `SM_X6_bowl_a_a.fbx` | 272 | movable |
| `SM_X6_bowl_wide_a.fbx` | 272 | movable |
| `SM_X6_bridle_b.fbx` | 1,720 | movable |
| `SM_X6_bronze_jug_b.fbx` | 980 | movable |
| `SM_X6_broom_b.fbx` | 1,028 | movable |
| `SM_X6_brushwood.fbx` | 946 | movable |
| `SM_X6_bucket_b.fbx` | 1,004 | movable |
| `SM_X6_carry_basket_c.fbx` | 2,554 | movable |
| `SM_X6_casserole_b.fbx` | 438 | movable |
| `SM_X6_chest_a.fbx` | 484 | movable |
| `SM_X6_cloak_c.fbx` | 10,536 | movable |
| `SM_X6_cloak_red_c.fbx` | 10,536 | movable |
| `SM_X6_coin_box_a.fbx` | 2,792 | movable |
| `SM_X6_coin_handful_b.fbx` | 624 | movable |
| `SM_X6_cooking_pot_c.fbx` | 496 | movable |
| `SM_X6_couch_a.fbx` | 2,404 | movable |
| `SM_X6_couch_long_b.fbx` | 2,404 | movable |
| `SM_X6_cup_b_b.fbx` | 156 | movable |
| `SM_X6_cupboard_shrine_a.fbx` | 1,080 | movable |
| `SM_X6_door_door_armor.fbx` | 212 | movable |
| `SM_X6_door_door_armor_bar.fbx` | 12 | movable |
| `SM_X6_door_door_office.fbx` | 200 | movable |
| `SM_X6_door_door_office_bar.fbx` | 12 | movable |
| `SM_X6_door_door_stable.fbx` | 224 | movable |
| `SM_X6_door_door_stable_bar.fbx` | 12 | movable |
| `SM_X6_door_door_steward.fbx` | 212 | movable |
| `SM_X6_door_door_steward_bar.fbx` | 12 | movable |
| `SM_X6_door_door_store.fbx` | 212 | movable |
| `SM_X6_door_door_store_bar.fbx` | 12 | movable |
| `SM_X6_firewood_b.fbx` | 384 | movable |
| `SM_X6_fish_sauce_jars_a.fbx` | 3,708 | movable |
| `SM_X6_floor_mat_small_a.fbx` | 792 | movable |
| `SM_X6_folding_stool_b.fbx` | 888 | movable |
| `SM_X6_hay_fork_b.fbx` | 424 | movable |
| `SM_X6_hay_heap_b.fbx` | 3,544 | movable |
| `SM_X6_hearth_b.fbx` | 514 | movable |
| `SM_X6_hearth_block_b.fbx` | 2,508 | movable |
| `SM_X6_horned_saddle_b_a.fbx` | 3,688 | movable |
| `SM_X6_horned_saddle_c.fbx` | 3,688 | movable |
| `SM_X6_horse_brush_b.fbx` | 1,744 | movable |
| `SM_X6_horse_hairs_b.fbx` | 616 | movable |
| `SM_X6_incense_bowl_b.fbx` | 456 | movable |
| `SM_X6_jar_a_c.fbx` | 642 | movable |
| `SM_X6_jar_b_a.fbx` | 642 | movable |
| `SM_X6_jar_lid_b.fbx` | 140 | movable |
| `SM_X6_kitchen_slab_b.fbx` | 106 | movable |
| `SM_X6_ladle_b.fbx` | 180 | movable |
| `SM_X6_lamp_by_door.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_001.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_002.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_003.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_004.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_005.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_006.fbx` | 196 | movable |
| `SM_X6_lamp_by_door_007.fbx` | 196 | movable |
| `SM_X6_lampstand_c.fbx` | 656 | movable |
| `SM_X6_letter_table_b.fbx` | 408 | movable |
| `SM_X6_manger_c.fbx` | 716 | movable |
| `SM_X6_mill_lower_stone.fbx` | 120 | movable |
| `SM_X6_mill_mat.fbx` | 792 | movable |
| `SM_X6_mill_peg.fbx` | 14 | movable |
| `SM_X6_mill_upper_stone.fbx` | 240 | movable |
| `SM_X6_onions_a.fbx` | 1,266 | movable |
| `SM_X6_peg_row_armor_1.fbx` | 52 | static |
| `SM_X6_peg_row_armor_2.fbx` | 52 | static |
| `SM_X6_peg_row_armor_3.fbx` | 52 | static |
| `SM_X6_peg_row_boy_1.fbx` | 52 | static |
| `SM_X6_peg_row_boy_2.fbx` | 52 | static |
| `SM_X6_peg_row_guest_1.fbx` | 52 | static |
| `SM_X6_peg_row_guest_2.fbx` | 52 | static |
| `SM_X6_peg_row_kitchen_1.fbx` | 52 | static |
| `SM_X6_peg_row_kitchen_2.fbx` | 52 | static |
| `SM_X6_peg_row_servants_1.fbx` | 52 | static |
| `SM_X6_peg_row_servants_2.fbx` | 52 | static |
| `SM_X6_peg_row_stable_1.fbx` | 52 | static |
| `SM_X6_peg_row_stable_2.fbx` | 52 | static |
| `SM_X6_peg_row_stable_3.fbx` | 52 | static |
| `SM_X6_peg_row_steward_1.fbx` | 52 | static |
| `SM_X6_peg_row_steward_2.fbx` | 52 | static |
| `SM_X6_peg_row_store_1.fbx` | 52 | static |
| `SM_X6_peg_row_store_2.fbx` | 52 | static |
| `SM_X6_plain_table_b.fbx` | 144 | movable |
| `SM_X6_roster_board_a.fbx` | 312 | movable |
| `SM_X6_round_dining_b.fbx` | 864 | movable |
| `SM_X6_round_table_a.fbx` | 864 | movable |
| `SM_X6_sack_b.fbx` | 748 | movable |
| `SM_X6_sack_b_b.fbx` | 748 | movable |
| `SM_X6_saddle_rail_c.fbx` | 228 | movable |
| `SM_X6_salt_bowl_a.fbx` | 320 | movable |
| `SM_X6_sandals_new_c.fbx` | 680 | movable |
| `SM_X6_scroll_basket_b.fbx` | 3,792 | movable |
| `SM_X6_shutter_win_boy.fbx` | 104 | movable |
| `SM_X6_shutter_win_boy_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining_2_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining_3.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining_3_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_dining_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_guest.fbx` | 104 | movable |
| `SM_X6_shutter_win_guest_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_kitchen.fbx` | 104 | movable |
| `SM_X6_shutter_win_kitchen_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_main.fbx` | 104 | movable |
| `SM_X6_shutter_win_main_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_office.fbx` | 104 | movable |
| `SM_X6_shutter_win_office_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_office_2_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_office_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_servants.fbx` | 104 | movable |
| `SM_X6_shutter_win_servants_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_stable.fbx` | 104 | movable |
| `SM_X6_shutter_win_stable_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_steward.fbx` | 104 | movable |
| `SM_X6_shutter_win_steward_leaf_2.fbx` | 104 | movable |
| `SM_X6_shutter_win_store.fbx` | 104 | movable |
| `SM_X6_shutter_win_store_leaf_2.fbx` | 104 | movable |
| `SM_X6_side_table_a.fbx` | 408 | movable |
| `SM_X6_silver_cup_a.fbx` | 1,240 | movable |
| `SM_X6_staff_a.fbx` | 266 | movable |
| `SM_X6_stone_bench_b.fbx` | 1,728 | movable |
| `SM_X6_stool_b.fbx` | 120 | movable |
| `SM_X6_stool_fine_b.fbx` | 120 | movable |
| `SM_X6_straw_bed_a.fbx` | 2,344 | movable |
| `SM_X6_strongbox_a.fbx` | 528 | movable |
| `SM_X6_vine_staff_b.fbx` | 480 | movable |
| `SM_X6_water_jar.fbx` | 942 | movable |
| `SM_X6_water_jar_2.fbx` | 942 | movable |
| `SM_X6_water_skin_a.fbx` | 1,544 | movable |
| `SM_X6_water_trough_c.fbx` | 716 | movable |
| `SM_X6_writing_things_b.fbx` | 1,612 | movable |

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_boy` | rush mat on its rod; no collision, so the player walks through (in all) | none |
| `DoorCloth_door_dining` | cloth on its rod; no collision, so the player walks through (in all) | none |
| `DoorCloth_door_guest` | cloth on its rod; no collision, so the player walks through (in all) | none |
| `DoorCloth_door_main` | cloth on its rod; no collision, so the player walks through (in all) | none |
| `DoorCloth_door_servants` | rush mat on its rod; no collision, so the player walks through (in all) | none |
| `Floor_armor` | beaten earth (in all) | 2 UCX |
| `Floor_boy` | beaten earth (in all) | 2 UCX |
| `Floor_dining` | beaten earth (in all) | 2 UCX |
| `Floor_fodder` | beaten earth (in all) | 2 UCX |
| `Floor_gate` | beaten earth (in all) | 2 UCX |
| `Floor_guest` | beaten earth (in all) | 2 UCX |
| `Floor_kitchen` | beaten earth (in all) | 2 UCX |
| `Floor_main` | beaten earth (in all) | 2 UCX |
| `Floor_office` | beaten earth (in all) | 2 UCX |
| `Floor_servants` | beaten earth (in all) | 2 UCX |
| `Floor_stable` | beaten earth (in all) | 3 UCX |
| `Floor_steward` | beaten earth (in all) | 2 UCX |
| `Floor_store` | beaten earth (in all) | 2 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `OuterPlaster` | white lime plaster round the outside, a thin layer in front of the wall (in all) | none |
| `Roof_armor` | roof armor (in all) | 5 UCX |
| `Roof_boy` | roof boy (in all) | 5 UCX |
| `Roof_dining` | roof dining (in all) | 5 UCX |
| `Roof_fodder` | roof fodder (in all) | 6 UCX |
| `Roof_gate` | roof gate (in all) | 5 UCX |
| `Roof_guest` | roof guest (in all) | 6 UCX |
| `Roof_kitchen` | roof kitchen (in all) | 5 UCX |
| `Roof_main` | roof main (in all) | 6 UCX |
| `Roof_office` | roof office (in all) | 6 UCX |
| `Roof_servants` | roof servants (in all) | 5 UCX |
| `Roof_stable` | roof stable (in all) | 7 UCX |
| `Roof_steward` | roof steward (in all) | 7 UCX |
| `Roof_store` | roof store (in all) | 5 UCX |
| `Shade` | poles and reeds over the yard's corner (in all) | 15 UCX |
| `ShutterStops` | the laths the shutters close against, all windows (in all) | none |
| `Steps` | steps (in all) | 12 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Thresholds` | thresholds (in all) | 20 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in all) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 59 UCX |
| `Walls_east_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 11 UCX |
| `Walls_front_range` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 51 UCX |
| `Walls_west_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 17 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 5 UCX |
| `WindowBars` | iron bars of all windows (in all) | 74 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 14 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

191 FBX files, 826,329 triangles with each file counted once, 111 textures.
