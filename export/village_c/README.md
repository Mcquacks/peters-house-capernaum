# Village houses, type C: Unreal export

Five large houses with two courtyards: fishermen with hired men and a potter, each on a plot of about 20 x 25 m and each also mirrored, and the house of Avtalion the tax farmer, which is larger and exists once. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export c`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-26>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `c_1.json` | Fishermen with hired men | a fishing family with a married son and hired men; a gear room, a salting trough and nets drying in the open court | stone steps | south | west | 486,773 / 404,547 |
| `c_1m.json` | Fishermen with hired men, mirrored | a fishing family with a married son and hired men; a gear room, a salting trough and nets drying in the open court | stone steps | south | east | 483,267 / 404,603 |
| `c_2.json` | Avtalion, the tax farmer | Avtalion the tax farmer, his wife and son, a steward, a guard, a housekeeper and servants | stone steps | south | east, west | 923,169 / 475,680 |
| `c_3.json` | The potter | a potter's family with two wheels, a clay basin, a drying shed and a store of fired pots | stone steps | south | east, west | 469,846 / 301,604 |
| `c_3m.json` | The potter, mirrored | a potter's family with two wheels, a clay basin, a drying shed and a store of fired pots | stone steps | south | east, west | 467,225 / 303,550 |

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
- The fishermen's outer court is open to the street: its trodden earth runs out 16 cm under the ground in front of it.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Two-leaf street door** (Avtalion) `SM_<house>_StreetDoor_leaf_2`: its own pivot and `hinge`; open the first leaf, then this one.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.7 cm high and 25 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him. Every house has stone steps and a ladder to a roof that stands apart; Avtalion's house has a second ladder, `SM_<house>_Ladder_2`, up to the kitchen roof. They stand in the manifest under `way_to_the_roof.ladder` and `way_to_the_roof.more_ladders`.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_C1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_flax` 0.7, `M_leather` 0.75, `M_linen_undyed` 0.8, `M_plaster` 0.45, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `bronze`, `chalkstone`, `cookware`, `earth`, `floor`, `lead`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `flax`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `plaster`, `produce`, `sackcloth`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_balance_c.fbx` | 890 | movable | 2 |
| `SM_V_bale_a.fbx` | 828 | movable | 2 |
| `SM_V_bale_b_a.fbx` | 828 | movable | 2 |
| `SM_V_barley_heap_a.fbx` | 16,104 | movable | 3, 3m |
| `SM_V_barley_heap_b.fbx` | 16,104 | movable | 1, 1m, 2 |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 1m, 3 |
| `SM_V_basket_figs_b.fbx` | 3,278 | movable | 2 |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 1, 3m |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 1m, 2 |
| `SM_V_basket_lentils_b.fbx` | 3,922 | movable | 1, 3 |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 3m |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 3m |
| `SM_V_bed_mat_b.fbx` | 792 | movable | 1, 1m |
| `SM_V_bed_mat_b_b.fbx` | 792 | movable | 1, 1m, 2, 3m |
| `SM_V_bed_mat_b_c.fbx` | 792 | movable | 3 |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 2, 3 |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 2, 3 |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 1, 1m, 3m |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 1m, 2 |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1, 3 |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 3m |
| `SM_V_blanket_child_a.fbx` | 2,496 | movable | 1, 2 |
| `SM_V_blanket_child_b.fbx` | 2,496 | movable | 1m |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 3, 3m |
| `SM_V_blanket_new_a.fbx` | 3,328 | movable | 3 |
| `SM_V_blanket_new_b.fbx` | 3,328 | movable | 3m |
| `SM_V_blanket_new_c.fbx` | 3,328 | movable | 1, 1m, 2 |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 2 |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 1, 1m |
| `SM_V_bowl_a_c.fbx` | 272 | movable | 3, 3m |
| `SM_V_bowl_b_a.fbx` | 272 | movable | 1, 1m, 3 |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 3m |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 1 |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 1m, 2, 3 |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 3m |
| `SM_V_bowls_fired_b.fbx` | 8,064 | movable | 3 |
| `SM_V_bowls_fired_c.fbx` | 9,856 | movable | 3m |
| `SM_V_broom_a.fbx` | 1,028 | movable | 1, 3, 3m |
| `SM_V_broom_b.fbx` | 1,028 | movable | 1m |
| `SM_V_broom_c.fbx` | 1,028 | movable | 2 |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 1, 2, 3 |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 1m, 3m |
| `SM_V_carry_basket_a.fbx` | 2,554 | movable | 2 |
| `SM_V_carry_basket_b.fbx` | 2,554 | movable | 1, 3m |
| `SM_V_carry_basket_c.fbx` | 2,554 | movable | 1m, 3 |
| `SM_V_casserole_a.fbx` | 438 | movable | 1m, 2, 3m |
| `SM_V_casserole_b.fbx` | 438 | movable | 1, 3 |
| `SM_V_casseroles_fired_b.fbx` | 9,792 | movable | 3, 3m |
| `SM_V_casseroles_green_b.fbx` | 5,468 | movable | 3 |
| `SM_V_casseroles_green_c.fbx` | 4,892 | movable | 3m |
| `SM_V_chest_1_b.fbx` | 484 | movable | 1, 1m |
| `SM_V_chest_2_a.fbx` | 484 | movable | 2 |
| `SM_V_chest_3_a.fbx` | 484 | movable | 3 |
| `SM_V_chest_3_b.fbx` | 484 | movable | 3m |
| `SM_V_clay_basin_b.fbx` | 1,612 | movable | 3, 3m |
| `SM_V_clay_doll_a.fbx` | 174 | movable | 3 |
| `SM_V_clay_doll_b.fbx` | 174 | movable | 1, 1m |
| `SM_V_clay_doll_c.fbx` | 174 | movable | 2, 3m |
| `SM_V_clay_heap_b.fbx` | 4,032 | movable | 3 |
| `SM_V_clay_heap_c.fbx` | 4,032 | movable | 3m |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 1m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 1, 3, 3m |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 2 |
| `SM_V_cloak_red_b.fbx` | 10,536 | movable | 1m, 2, 3 |
| `SM_V_cloak_red_c.fbx` | 10,536 | movable | 1, 3m |
| `SM_V_coin_box_b.fbx` | 2,792 | movable | 2 |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 1, 1m, 2, 3, 3m |
| `SM_V_couch_c.fbx` | 2,404 | movable | 2 |
| `SM_V_cradle_a.fbx` | 2,300 | movable | 1 |
| `SM_V_cradle_b.fbx` | 2,300 | movable | 3 |
| `SM_V_cradle_c.fbx` | 2,300 | movable | 1m, 3m |
| `SM_V_cup_a_a.fbx` | 156 | movable | 1, 1m |
| `SM_V_cup_a_b.fbx` | 156 | movable | 2 |
| `SM_V_cup_a_c.fbx` | 156 | movable | 3, 3m |
| `SM_V_cup_b_a.fbx` | 156 | movable | 3m |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1m |
| `SM_V_cup_b_c.fbx` | 156 | movable | 1, 2, 3 |
| `SM_V_firewood_a.fbx` | 384 | movable | 1m, 2 |
| `SM_V_firewood_b.fbx` | 384 | movable | 3 |
| `SM_V_firewood_c.fbx` | 384 | movable | 1, 3m |
| `SM_V_fish_basket_a_a.fbx` | 2,852 | movable | 1, 1m |
| `SM_V_fish_basket_a_b.fbx` | 2,852 | movable | 2 |
| `SM_V_fish_basket_b_a.fbx` | 2,312 | movable | 1 |
| `SM_V_fish_basket_b_b.fbx` | 2,312 | movable | 1m |
| `SM_V_float_string_a.fbx` | 1,056 | movable | 1m |
| `SM_V_float_string_b.fbx` | 1,056 | movable | 1 |
| `SM_V_floor_mat_small_a.fbx` | 792 | movable | 1m, 2 |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 1 |
| `SM_V_hank_blue_c.fbx` | 3,942 | movable | 2 |
| `SM_V_hank_flax_c.fbx` | 3,942 | movable | 1, 1m |
| `SM_V_hank_red_a.fbx` | 3,942 | movable | 2 |
| `SM_V_hank_white_a.fbx` | 3,942 | movable | 1m |
| `SM_V_hank_white_b.fbx` | 3,942 | movable | 1, 2, 3m |
| `SM_V_hank_white_c.fbx` | 3,942 | movable | 3 |
| `SM_V_hearth_a.fbx` | 514 | movable | 2, 3, 3m |
| `SM_V_hearth_b.fbx` | 514 | movable | 1 |
| `SM_V_hearth_c.fbx` | 514 | movable | 1m |
| `SM_V_jar_a_a.fbx` | 642 | movable | 2, 3m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 3 |
| `SM_V_jar_a_c.fbx` | 642 | movable | 1, 1m |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 3 |
| `SM_V_jar_b_b.fbx` | 642 | movable | 2 |
| `SM_V_jar_b_c.fbx` | 642 | movable | 1m, 3m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1m, 3m |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1, 2 |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 3 |
| `SM_V_jar_open_a.fbx` | 642 | movable | 3m |
| `SM_V_jar_open_c.fbx` | 642 | movable | 3 |
| `SM_V_jars_fired_b.fbx` | 1,344 | movable | 3, 3m |
| `SM_V_juglet_a.fbx` | 418 | movable | 1, 1m, 3 |
| `SM_V_juglet_b.fbx` | 418 | movable | 3m |
| `SM_V_juglet_c.fbx` | 418 | movable | 2 |
| `SM_V_jugs_green_a.fbx` | 6,396 | movable | 3 |
| `SM_V_jugs_green_b.fbx` | 6,812 | movable | 3m |
| `SM_V_kitchen_slab_a.fbx` | 106 | movable | 2, 3 |
| `SM_V_kitchen_slab_b.fbx` | 106 | movable | 1m |
| `SM_V_kitchen_slab_c.fbx` | 106 | movable | 1, 3m |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 3 |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 1, 3m |
| `SM_V_kitchen_stone_c.fbx` | 106 | movable | 1m |
| `SM_V_kitchen_stone_low_b.fbx` | 106 | movable | 1m |
| `SM_V_kitchen_stone_low_c.fbx` | 106 | movable | 1 |
| `SM_V_ladle_a.fbx` | 180 | movable | 1, 1m, 3m |
| `SM_V_ladle_b.fbx` | 180 | movable | 2 |
| `SM_V_ladle_c.fbx` | 180 | movable | 3 |
| `SM_V_lampstand_c.fbx` | 656 | movable | 2 |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 2, 3m |
| `SM_V_loom_weights_b.fbx` | 1,076 | movable | 1m, 3 |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 1 |
| `SM_V_mattock_a.fbx` | 326 | movable | 3, 3m |
| `SM_V_mending_net_c.fbx` | 7,230 | movable | 1, 1m |
| `SM_V_net_heap_b.fbx` | 8,062 | movable | 1m |
| `SM_V_net_heap_b_c.fbx` | 7,936 | movable | 1, 1m |
| `SM_V_net_heap_c.fbx` | 8,050 | movable | 1 |
| `SM_V_netting_needle_a.fbx` | 134 | movable | 1 |
| `SM_V_netting_needle_c.fbx` | 134 | movable | 1m |
| `SM_V_oar_b_c.fbx` | 236 | movable | 1, 1m |
| `SM_V_oar_c.fbx` | 236 | movable | 1, 1m |
| `SM_V_onions_a.fbx` | 1,266 | movable | 1, 2, 3m |
| `SM_V_onions_b.fbx` | 1,266 | movable | 1m |
| `SM_V_onions_c.fbx` | 1,266 | movable | 3 |
| `SM_V_patched_mat_c.fbx` | 2,832 | movable | 1, 1m, 2 |
| `SM_V_pots_fired_a.fbx` | 9,568 | movable | 3m |
| `SM_V_pots_fired_c.fbx` | 9,984 | movable | 3 |
| `SM_V_pots_green_b.fbx` | 5,564 | movable | 3 |
| `SM_V_pots_green_b_a.fbx` | 8,060 | movable | 3m |
| `SM_V_pots_green_b_c.fbx` | 7,644 | movable | 3 |
| `SM_V_pots_green_c.fbx` | 6,396 | movable | 3m |
| `SM_V_potter_wheel_a.fbx` | 1,856 | movable | 3, 3m |
| `SM_V_potter_wheel_b_a.fbx` | 1,568 | movable | 3 |
| `SM_V_potter_wheel_b_b.fbx` | 1,568 | movable | 3m |
| `SM_V_rag_ball_a.fbx` | 704 | movable | 3m |
| `SM_V_rag_ball_b.fbx` | 704 | movable | 1 |
| `SM_V_rag_ball_c.fbx` | 704 | movable | 1m, 3 |
| `SM_V_rolled_sail_a.fbx` | 7,840 | movable | 1 |
| `SM_V_rolled_sail_b.fbx` | 7,840 | movable | 1m |
| `SM_V_rope_coil_a.fbx` | 1,764 | movable | 1 |
| `SM_V_rope_coil_c.fbx` | 1,764 | movable | 1m |
| `SM_V_round_table_a.fbx` | 864 | movable | 2 |
| `SM_V_round_table_b_a.fbx` | 864 | movable | 2 |
| `SM_V_round_table_c_b.fbx` | 864 | movable | 2 |
| `SM_V_sack_a.fbx` | 748 | movable | 3m |
| `SM_V_sack_b.fbx` | 748 | movable | 1, 3 |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1m |
| `SM_V_sack_b_b.fbx` | 748 | movable | 2, 3, 3m |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1 |
| `SM_V_sack_c.fbx` | 748 | movable | 1m, 2 |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1m, 2, 3m |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1 |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 3 |
| `SM_V_salt_sack_b.fbx` | 748 | movable | 1m |
| `SM_V_salt_sack_c.fbx` | 748 | movable | 1, 2 |
| `SM_V_salt_trough_a.fbx` | 1,940 | movable | 1m |
| `SM_V_salt_trough_b.fbx` | 1,940 | movable | 1 |
| `SM_V_sandals_a.fbx` | 680 | movable | 1, 1m, 2 |
| `SM_V_sandals_b.fbx` | 680 | movable | 3m |
| `SM_V_sandals_c.fbx` | 680 | movable | 3 |
| `SM_V_scroll_basket_a.fbx` | 3,792 | movable | 2 |
| `SM_V_sitting_stone_a.fbx` | 106 | movable | 1, 3m |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 1m, 3 |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 2 |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 1, 1m, 2, 3m |
| `SM_V_small_basket_c.fbx` | 1,682 | movable | 3 |
| `SM_V_sorting_board_a.fbx` | 68 | movable | 1 |
| `SM_V_sorting_board_b.fbx` | 68 | movable | 1m |
| `SM_V_spindle_a.fbx` | 398 | movable | 2, 3 |
| `SM_V_spindle_b.fbx` | 398 | movable | 1m, 3m |
| `SM_V_spindle_c.fbx` | 398 | movable | 1 |
| `SM_V_staff_a.fbx` | 266 | movable | 1, 1m, 3m |
| `SM_V_staff_c.fbx` | 266 | movable | 2, 3 |
| `SM_V_stone_anchor_c.fbx` | 140 | movable | 1, 1m |
| `SM_V_stone_bench_b.fbx` | 1,856 | movable | 2 |
| `SM_V_stone_bench_s_b.fbx` | 1,304 | movable | 2 |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 1, 2 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 1m |
| `SM_V_stone_table_c.fbx` | 408 | movable | 2 |
| `SM_V_stone_table_k_c.fbx` | 408 | movable | 2 |
| `SM_V_stool_1_b.fbx` | 120 | movable | 1m |
| `SM_V_stool_1_c.fbx` | 120 | movable | 1 |
| `SM_V_stool_2_a.fbx` | 120 | movable | 2 |
| `SM_V_stool_3_a.fbx` | 120 | movable | 3m |
| `SM_V_stool_3_b.fbx` | 120 | movable | 3 |
| `SM_V_stool_fine_a.fbx` | 120 | movable | 2 |
| `SM_V_straw_heap_low_a.fbx` | 2,144 | movable | 3 |
| `SM_V_straw_heap_low_c.fbx` | 2,144 | movable | 3m |
| `SM_V_strongbox_b.fbx` | 528 | movable | 2 |
| `SM_V_upright_loom_1_a.fbx` | 6,072 | movable | 1 |
| `SM_V_upright_loom_1_c.fbx` | 6,072 | movable | 1m |
| `SM_V_upright_loom_2_b.fbx` | 6,108 | movable | 2 |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 1, 2, 3 |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 3m |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 1m |
| `SM_V_window_cloth_1_a.fbx` | 11,120 | static | 1 |
| `SM_V_window_cloth_2_c.fbx` | 11,120 | static | 1m |
| `SM_V_window_cloth_3_c.fbx` | 11,120 | static | 2 |
| `SM_V_window_cloth_4_c.fbx` | 11,120 | static | 3 |
| `SM_V_window_cloth_5_a.fbx` | 11,120 | static | 3m |
| `SM_V_window_cloth_closed_1_b.fbx` | 10,600 | static | 1 |
| `SM_V_window_cloth_closed_2_b.fbx` | 10,600 | static | 1m |
| `SM_V_window_cloth_closed_3_c.fbx` | 10,600 | static | 2 |
| `SM_V_window_cloth_closed_4_a.fbx` | 10,600 | static | 3 |
| `SM_V_window_cloth_closed_5_a.fbx` | 10,600 | static | 3m |
| `SM_V_window_rod_b.fbx` | 162 | static | 1m, 3 |
| `SM_V_window_rod_c.fbx` | 162 | static | 1, 2, 3m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 3m |
| `SM_V_wool_basket_b.fbx` | 2,926 | movable | 1, 1m, 2 |
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 3 |
| `SM_V_writing_things_a.fbx` | 1,612 | movable | 2 |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_dining` | cloth on its rod; no collision, so the player walks through (in 2) | none |
| `DoorCloth_door_east` | rush mat on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_guard` | cloth on its rod; no collision, so the player walks through (in 2) | none |
| `DoorCloth_door_keeper` | rush mat on its rod; no collision, so the player walks through (in 2) | none |
| `DoorCloth_door_main` | cloth on its rod; no collision, so the player walks through (in all) | none |
| `DoorCloth_door_men` | cloth on its rod; no collision, so the player walks through (in 1, 1m, 2) | none |
| `DoorCloth_door_second` | cloth on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_son` | rush mat on its rod; no collision, so the player walks through (in 1, 1m, 3, 3m) | none |
| `DoorCloth_door_weaving` | cloth on its rod; no collision, so the player walks through (in 2) | none |
| `DoorCloth_door_wheel` | rush mat on its rod; no collision, so the player walks through (in 3, 3m) | none |
| `DoorCloth_door_women` | rush mat on its rod; no collision, so the player walks through (in 2) | none |
| `DoorCloth_door_yair` | cloth on its rod; no collision, so the player walks through (in 2) | none |
| `Floor_dining` | beaten earth (in 2) | 2 UCX |
| `Floor_drying` | beaten earth (in 3, 3m) | 3 UCX |
| `Floor_east` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_food` | beaten earth (in 2) | 2 UCX |
| `Floor_gate` | beaten earth (in 2) | 2 UCX |
| `Floor_gear` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_guard` | beaten earth (in 2) | 2 UCX |
| `Floor_guests` | beaten earth (in 2) | 4 UCX |
| `Floor_inner` | beaten earth (in all) | 3 UCX |
| `Floor_keeper` | beaten earth (in 2) | 2 UCX |
| `Floor_kitchen` | beaten earth (in 2) | 2 UCX |
| `Floor_main` | beaten earth (in all) | 2 UCX |
| `Floor_men` | beaten earth (in 1, 1m, 2) | 2 UCX |
| `Floor_passage` | beaten earth (in 2) | 2 UCX |
| `Floor_pots` | beaten earth (in 3, 3m) | 3 UCX |
| `Floor_second` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_son` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_sonroom` | beaten earth (in 2, 3, 3m) | 2 UCX |
| `Floor_steward` | beaten earth (in 2) | 2 UCX |
| `Floor_store` | beaten earth (in 1, 1m, 3, 3m) | 2 UCX |
| `Floor_strong` | beaten earth (in 2) | 3 UCX |
| `Floor_weaving` | beaten earth (in 2) | 2 UCX |
| `Floor_wheel` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_wine` | beaten earth (in 2) | 2 UCX |
| `Floor_women` | beaten earth (in 2) | 2 UCX |
| `NetPoles` | netpoles (in 1, 1m) | 1 UCX |
| `NetPosts` | netposts (in 1, 1m) | 2 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `Roof_dining` | roof dining (in 2) | 5 UCX |
| `Roof_drying` | roof drying (in 3, 3m) | 7 to 8 UCX |
| `Roof_east` | roof east (in 1, 1m) | 9 UCX |
| `Roof_food` | roof food (in 2) | 5 UCX |
| `Roof_gate` | roof gate (in 2) | 5 UCX |
| `Roof_gear` | roof gear (in 1, 1m) | 5 UCX |
| `Roof_guard` | roof guard (in 2) | 5 UCX |
| `Roof_guests` | roof guests (in 2) | 10 UCX |
| `Roof_inner` | roof inner (in all) | 5 to 7 UCX |
| `Roof_keeper` | roof keeper (in 2) | 5 UCX |
| `Roof_kitchen` | roof kitchen (in 2) | 9 UCX |
| `Roof_main` | roof main (in all) | 4 to 7 UCX |
| `Roof_men` | roof men (in 1, 1m, 2) | 4 to 5 UCX |
| `Roof_passage` | roof passage (in 2) | 4 UCX |
| `Roof_pots` | roof pots (in 3, 3m) | 8 UCX |
| `Roof_second` | roof second (in 1, 1m) | 5 UCX |
| `Roof_son` | roof son (in 1, 1m) | 5 UCX |
| `Roof_sonroom` | roof sonroom (in 2, 3, 3m) | 4 to 6 UCX |
| `Roof_steward` | roof steward (in 2) | 5 UCX |
| `Roof_store` | roof store (in 1, 1m, 3, 3m) | 4 to 6 UCX |
| `Roof_strong` | roof strong (in 2) | 6 UCX |
| `Roof_weaving` | roof weaving (in 2) | 4 UCX |
| `Roof_wheel` | roof wheel (in 3, 3m) | 7 to 8 UCX |
| `Roof_wine` | roof wine (in 2) | 6 UCX |
| `Roof_women` | roof women (in 2) | 5 UCX |
| `Shade` | poles and reeds over the yard's corner (in all) | 15 UCX |
| `Steps` | steps (in all) | 12 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Tabun_2` | tabun 2 (in 2) | 1 UCX |
| `Thresholds` | thresholds (in all) | 10 to 25 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in 2) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 29 to 57 UCX |
| `Walls_drying_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 3, 3m) | 9 UCX |
| `Walls_east_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 13 UCX |
| `Walls_front_range` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2) | 48 UCX |
| `Walls_kitchen` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2) | 15 UCX |
| `Walls_middle_range` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2) | 48 UCX |
| `Walls_street_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 3, 3m) | 24 UCX |
| `Walls_west_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 3, 3m) | 12 UCX |
| `Walls_west_wing` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 37 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 7 to 12 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 15 to 29 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

643 FBX files, 3,573,018 triangles with each file counted once, 181 textures.
