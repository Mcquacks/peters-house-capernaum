# Village houses, type D: Unreal export

Eight small houses with a yard, each on a plot of about 15 x 17 m: four floor plans (a farmer, a fisherman, a carpenter with a corner shop, two brothers), and each of them mirrored. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export d`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-25>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `d_1.json` | The farmer | a farmer's family with animals, a threshing sledge and stores | stone steps | south | east, west | 235,631 / 111,021 |
| `d_1m.json` | The farmer, mirrored | a farmer's family with animals, a threshing sledge and stores | stone steps | south | east, west | 241,461 / 111,413 |
| `d_2.json` | The fisherman | a fisherman's family; nets, oars, a net shed | stone steps | south | east | 198,113 / 171,151 |
| `d_2m.json` | The fisherman, mirrored | a fisherman's family; nets, oars, a net shed | stone steps | south | west | 195,732 / 171,107 |
| `d_3.json` | The craftsman | a carpenter's family with a workshop and a corner shop | stone steps | south | west | 241,514 / 76,231 |
| `d_3m.json` | The craftsman, mirrored | a carpenter's family with a workshop and a corner shop | stone steps | south | east | 234,084 / 76,283 |
| `d_4.json` | The two brothers | two brothers and their families round one yard: the elder works the fields, the younger keeps sheep | stone steps | south | west | 227,749 / 152,087 |
| `d_4m.json` | The two brothers, mirrored | two brothers and their families round one yard: the elder works the fields, the younger keeps sheep | stone steps | south | east | 230,373 / 152,099 |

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
- The craftsman's shop opens onto the street through a wide window with a counter: keep the ground in front of it free.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Two-leaf street door** (fisherman) `SM_<house>_StreetDoor_leaf_2`: its own pivot and `hinge`; open the first leaf, then this one.
- **Shop front** (craftsman): the counter board (open) and `shop_shut` (closed) are two states of one thing, as with the window cloths.
- **Fold gate** (farmer) `SM_<house>_Gate_gate_fold`: a wattle hurdle, pivot at its hinge, built standing open.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.7 cm high and 25 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him. Only the craftsman's shop has a ladder, for its own low roof; his other roofs have stone steps. It stands in the manifest under `way_to_the_roof.ladder`.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_D1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | not used | leave out |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_flax` 0.7, `M_leather` 0.75, `M_linen_undyed` 0.8, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `chalkstone`, `cookware`, `earth`, `floor`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `flax`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_adze_b.fbx` | 236 | movable | 3m |
| `SM_V_adze_c.fbx` | 236 | movable | 3 |
| `SM_V_barley_heap_a.fbx` | 16,104 | movable | 1m, 4, 4m |
| `SM_V_barley_heap_b.fbx` | 16,104 | movable | 1 |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 1 |
| `SM_V_basket_figs_b.fbx` | 3,278 | movable | 1m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 3, 3m |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 4, 4m |
| `SM_V_basket_lentils_b.fbx` | 3,922 | movable | 1, 1m |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 2, 2m, 3, 3m |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 1m, 4m |
| `SM_V_bed_mat_b.fbx` | 792 | movable | 3 |
| `SM_V_bed_mat_b_a.fbx` | 792 | movable | 1, 3m, 4m |
| `SM_V_bed_mat_b_b.fbx` | 792 | movable | 2, 2m, 4 |
| `SM_V_bed_mat_b_c.fbx` | 792 | movable | 1m, 3 |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 1, 2, 2m, 3m, 4 |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 3 |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 1, 1m, 2, 2m, 3m, 4, 4m |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 1m, 2m, 3m, 4m |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1, 2 |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 3, 4 |
| `SM_V_blanket_child_a.fbx` | 2,496 | movable | 2, 2m |
| `SM_V_blanket_child_b.fbx` | 2,496 | movable | 1, 3, 4m |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 1m, 3m, 4 |
| `SM_V_blanket_new_a.fbx` | 3,328 | movable | 4 |
| `SM_V_blanket_new_c.fbx` | 3,328 | movable | 4m |
| `SM_V_bow_drill_a.fbx` | 288 | movable | 3 |
| `SM_V_bow_drill_b.fbx` | 288 | movable | 3m |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1m, 2m, 3 |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 3m |
| `SM_V_bowl_a_c.fbx` | 272 | movable | 1, 2, 4, 4m |
| `SM_V_bowl_b_a.fbx` | 272 | movable | 3, 4m |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 2, 2m, 3m, 4 |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 1, 1m |
| `SM_V_bowl_small_b.fbx` | 272 | movable | 2m |
| `SM_V_bowl_small_c.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 1, 2m |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 1m |
| `SM_V_broom_a.fbx` | 1,028 | movable | 1m, 3, 4 |
| `SM_V_broom_b.fbx` | 1,028 | movable | 2m, 3m, 4m |
| `SM_V_broom_c.fbx` | 1,028 | movable | 1, 2 |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 2 |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 2m, 4, 4m |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 1, 1m, 3, 3m |
| `SM_V_carry_basket_a.fbx` | 2,554 | movable | 4m |
| `SM_V_carry_basket_b.fbx` | 2,554 | movable | 4 |
| `SM_V_casserole_a.fbx` | 438 | movable | 1m, 4 |
| `SM_V_casserole_b.fbx` | 438 | movable | 2, 2m, 3 |
| `SM_V_casserole_c.fbx` | 438 | movable | 1, 3m, 4m |
| `SM_V_chest_a.fbx` | 484 | movable | 3 |
| `SM_V_chest_b.fbx` | 484 | movable | 3m |
| `SM_V_chisel_b_b.fbx` | 92 | movable | 3 |
| `SM_V_chisel_b_c.fbx` | 92 | movable | 3m |
| `SM_V_chisel_c.fbx` | 92 | movable | 3, 3m |
| `SM_V_clay_doll_a.fbx` | 174 | movable | 1m |
| `SM_V_clay_doll_b.fbx` | 174 | movable | 1 |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 2, 3m, 4, 4m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 3 |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 1, 1m, 2m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 1m, 2, 3m |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 2m, 3 |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1, 4, 4m |
| `SM_V_cradle_a.fbx` | 2,300 | movable | 1, 1m, 4m |
| `SM_V_cradle_c.fbx` | 2,300 | movable | 4 |
| `SM_V_cup_a_a.fbx` | 156 | movable | 1, 2m, 3m, 4 |
| `SM_V_cup_a_b.fbx` | 156 | movable | 1m, 3, 4m |
| `SM_V_cup_a_c.fbx` | 156 | movable | 2 |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1m, 2, 2m, 3, 3m, 4 |
| `SM_V_cup_b_c.fbx` | 156 | movable | 1, 4m |
| `SM_V_feed_trough_a.fbx` | 716 | movable | 1m |
| `SM_V_feed_trough_c.fbx` | 716 | movable | 1 |
| `SM_V_firewood_a.fbx` | 384 | movable | 4 |
| `SM_V_firewood_b.fbx` | 384 | movable | 1, 1m, 2, 2m, 3, 3m |
| `SM_V_firewood_c.fbx` | 384 | movable | 4m |
| `SM_V_fish_basket_a_a.fbx` | 2,852 | movable | 2m |
| `SM_V_fish_basket_a_b.fbx` | 2,852 | movable | 2 |
| `SM_V_fish_basket_b_b.fbx` | 2,312 | movable | 2m |
| `SM_V_fish_basket_b_c.fbx` | 2,312 | movable | 2 |
| `SM_V_float_string_c.fbx` | 1,056 | movable | 2, 2m |
| `SM_V_frame_saw_b.fbx` | 1,036 | movable | 3 |
| `SM_V_frame_saw_c.fbx` | 1,036 | movable | 3m |
| `SM_V_gutting_board_a.fbx` | 68 | movable | 2 |
| `SM_V_gutting_board_b.fbx` | 68 | movable | 2m |
| `SM_V_gutting_knife_b.fbx` | 64 | movable | 2, 2m |
| `SM_V_hearth_a.fbx` | 514 | movable | 1, 2 |
| `SM_V_hearth_b.fbx` | 514 | movable | 3, 3m |
| `SM_V_hearth_c.fbx` | 514 | movable | 1m, 2m, 4, 4m |
| `SM_V_jar_a_a.fbx` | 642 | movable | 2m, 3m, 4, 4m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1, 1m, 3 |
| `SM_V_jar_a_c.fbx` | 642 | movable | 2 |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 3 |
| `SM_V_jar_b_b.fbx` | 642 | movable | 1m, 2, 2m |
| `SM_V_jar_b_c.fbx` | 642 | movable | 3m, 4, 4m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1, 1m, 2, 3m, 4 |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 3 |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 2m, 4m |
| `SM_V_juglet_a.fbx` | 418 | movable | 1m |
| `SM_V_juglet_b.fbx` | 418 | movable | 2, 2m, 3, 4 |
| `SM_V_juglet_c.fbx` | 418 | movable | 1, 3m, 4m |
| `SM_V_kitchen_slab_b.fbx` | 106 | movable | 2, 2m |
| `SM_V_kitchen_slab_c.fbx` | 106 | movable | 4, 4m |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 1m, 4m |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 1, 4 |
| `SM_V_kitchen_stone_low_a.fbx` | 106 | movable | 1, 1m, 3m |
| `SM_V_kitchen_stone_low_c.fbx` | 106 | movable | 3, 4, 4m |
| `SM_V_ladle_a.fbx` | 180 | movable | 4 |
| `SM_V_ladle_b.fbx` | 180 | movable | 1m, 2m, 3m, 4m |
| `SM_V_ladle_c.fbx` | 180 | movable | 1, 2, 3 |
| `SM_V_ladle_new_a.fbx` | 180 | movable | 3, 3m |
| `SM_V_leaning_boards_a.fbx` | 272 | movable | 3, 3m |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 4m |
| `SM_V_loom_weights_b.fbx` | 1,076 | movable | 1, 1m |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 4 |
| `SM_V_mallet_a.fbx` | 152 | movable | 3m |
| `SM_V_mallet_c.fbx` | 152 | movable | 3 |
| `SM_V_mattock_a.fbx` | 326 | movable | 1, 4 |
| `SM_V_mattock_b.fbx` | 326 | movable | 1m, 4m |
| `SM_V_mending_net_a.fbx` | 7,134 | movable | 2 |
| `SM_V_mending_net_b.fbx` | 7,206 | movable | 2m |
| `SM_V_net_heap_a.fbx` | 7,960 | movable | 2m |
| `SM_V_net_heap_b.fbx` | 8,062 | movable | 2 |
| `SM_V_net_heap_b_a.fbx` | 8,002 | movable | 2 |
| `SM_V_net_heap_b_c.fbx` | 7,936 | movable | 2m |
| `SM_V_netting_needle_b.fbx` | 134 | movable | 2, 2m |
| `SM_V_oar_b.fbx` | 236 | movable | 2 |
| `SM_V_oar_b_a.fbx` | 236 | movable | 2, 2m |
| `SM_V_oar_c.fbx` | 236 | movable | 2m |
| `SM_V_onions_a.fbx` | 1,266 | movable | 4m |
| `SM_V_onions_c.fbx` | 1,266 | movable | 1, 1m, 4 |
| `SM_V_rag_ball_a.fbx` | 704 | movable | 4, 4m |
| `SM_V_rolled_sail_b.fbx` | 7,840 | movable | 2 |
| `SM_V_rolled_sail_c.fbx` | 7,840 | movable | 2m |
| `SM_V_roller_wedge_c.fbx` | 8 | movable | 4, 4m |
| `SM_V_rope_coil_a.fbx` | 1,764 | movable | 2m |
| `SM_V_rope_coil_c.fbx` | 1,764 | movable | 2 |
| `SM_V_rubbing_stone_a.fbx` | 586 | movable | 4 |
| `SM_V_rubbing_stone_b.fbx` | 586 | movable | 4m |
| `SM_V_sack_a.fbx` | 748 | movable | 1, 1m |
| `SM_V_sack_b.fbx` | 748 | movable | 3, 4, 4m |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1m |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1 |
| `SM_V_sack_c.fbx` | 748 | movable | 3m |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1, 1m |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 2m, 3, 4 |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2, 3m, 4m |
| `SM_V_sandals_a.fbx` | 680 | movable | 2m, 4 |
| `SM_V_sandals_b.fbx` | 680 | movable | 1, 3, 4m |
| `SM_V_sandals_c.fbx` | 680 | movable | 1m, 2, 3m |
| `SM_V_shavings_b.fbx` | 2,828 | movable | 3m |
| `SM_V_shavings_c.fbx` | 2,724 | movable | 3 |
| `SM_V_shelf_board_a.fbx` | 68 | movable | 3m |
| `SM_V_shelf_board_c.fbx` | 68 | movable | 3 |
| `SM_V_shop_shut_b.fbx` | 332 | movable | 3m |
| `SM_V_shop_shut_c.fbx` | 332 | movable | 3 |
| `SM_V_shutter_leaf_b.fbx` | 160 | movable | 3, 3m |
| `SM_V_shutter_leaf_up_a.fbx` | 160 | movable | 3m |
| `SM_V_shutter_leaf_up_b.fbx` | 160 | movable | 3 |
| `SM_V_sickle_1_a.fbx` | 132 | movable | 1m |
| `SM_V_sickle_1_b.fbx` | 132 | movable | 1 |
| `SM_V_sickle_2_a.fbx` | 132 | movable | 4, 4m |
| `SM_V_sinker_a_b.fbx` | 140 | movable | 2 |
| `SM_V_sinker_a_c.fbx` | 140 | movable | 2m |
| `SM_V_sinker_b_b.fbx` | 140 | movable | 2m |
| `SM_V_sinker_b_c.fbx` | 140 | movable | 2 |
| `SM_V_sinker_c_a.fbx` | 140 | movable | 2 |
| `SM_V_sinker_c_b.fbx` | 140 | movable | 2m |
| `SM_V_sitting_stone_a.fbx` | 106 | movable | 1, 1m, 2, 2m, 3 |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 3m, 4, 4m |
| `SM_V_small_basket_a.fbx` | 1,682 | movable | 1 |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 2m |
| `SM_V_small_basket_c.fbx` | 1,682 | movable | 1m, 2 |
| `SM_V_spindle_a.fbx` | 398 | movable | 1m, 4 |
| `SM_V_spindle_b.fbx` | 398 | movable | 2m |
| `SM_V_spindle_c.fbx` | 398 | movable | 1, 2, 3, 3m, 4m |
| `SM_V_staff_a.fbx` | 266 | movable | 4, 4m |
| `SM_V_stone_anchor_b.fbx` | 140 | movable | 2, 2m |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 1, 1m, 4m |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 3, 3m |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 2, 2m, 4 |
| `SM_V_stool_1_a.fbx` | 120 | movable | 1 |
| `SM_V_stool_1_c.fbx` | 120 | movable | 1m |
| `SM_V_stool_2_a.fbx` | 120 | movable | 2 |
| `SM_V_stool_2_b.fbx` | 120 | movable | 2m |
| `SM_V_stool_3_b.fbx` | 120 | movable | 3 |
| `SM_V_stool_3_c.fbx` | 120 | movable | 3m |
| `SM_V_stool_4_c.fbx` | 120 | movable | 4, 4m |
| `SM_V_stool_new_b.fbx` | 120 | movable | 3m |
| `SM_V_stool_new_c.fbx` | 120 | movable | 3 |
| `SM_V_straw_heap_c.fbx` | 2,344 | movable | 1, 1m |
| `SM_V_tether_a.fbx` | 948 | movable | 1 |
| `SM_V_tether_c.fbx` | 948 | movable | 1m |
| `SM_V_threshing_sledge_a.fbx` | 6,900 | movable | 1 |
| `SM_V_threshing_sledge_c.fbx` | 7,188 | movable | 1m |
| `SM_V_timber_stack_c.fbx` | 548 | movable | 3, 3m |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 4 |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 2, 3 |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 2m, 3m, 4m |
| `SM_V_window_cloth_1_b.fbx` | 11,120 | static | 1 |
| `SM_V_window_cloth_2_b.fbx` | 11,120 | static | 1m |
| `SM_V_window_cloth_3_c.fbx` | 13,256 | static | 2 |
| `SM_V_window_cloth_4_c.fbx` | 13,256 | static | 2m |
| `SM_V_window_cloth_5_a.fbx` | 9,096 | static | 3 |
| `SM_V_window_cloth_6_c.fbx` | 9,096 | static | 3m |
| `SM_V_window_cloth_7_a.fbx` | 13,856 | static | 4 |
| `SM_V_window_cloth_8_a.fbx` | 13,856 | static | 4m |
| `SM_V_window_cloth_closed_1_b.fbx` | 10,600 | static | 1 |
| `SM_V_window_cloth_closed_2_a.fbx` | 10,600 | static | 1m |
| `SM_V_window_cloth_closed_3_c.fbx` | 12,736 | static | 2 |
| `SM_V_window_cloth_closed_4_b.fbx` | 12,736 | static | 2m |
| `SM_V_window_cloth_closed_5_a.fbx` | 8,576 | static | 3 |
| `SM_V_window_cloth_closed_6_a.fbx` | 8,576 | static | 3m |
| `SM_V_window_cloth_closed_7_a.fbx` | 13,336 | static | 4 |
| `SM_V_window_cloth_closed_8_b.fbx` | 13,336 | static | 4m |
| `SM_V_window_rod_a.fbx` | 162 | static | 2, 2m, 3m, 4m |
| `SM_V_window_rod_b.fbx` | 162 | static | 1, 4 |
| `SM_V_window_rod_c.fbx` | 162 | static | 1m, 3 |
| `SM_V_winnowing_shovel_a.fbx` | 218 | movable | 1 |
| `SM_V_winnowing_shovel_b.fbx` | 218 | movable | 1m |
| `SM_V_wood_trough_a.fbx` | 436 | movable | 3, 3m |
| `SM_V_wooden_bowl_b.fbx` | 384 | movable | 3, 3m |
| `SM_V_wooden_bowl_b_a.fbx` | 384 | movable | 3, 3m |
| `SM_V_wooden_bowl_c_a.fbx` | 384 | movable | 3m |
| `SM_V_wooden_bowl_c_c.fbx` | 384 | movable | 3 |
| `SM_V_wooden_fork_b.fbx` | 424 | movable | 1, 1m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 1, 2, 2m, 4, 4m |
| `SM_V_wool_basket_b.fbx` | 2,926 | movable | 1m |
| `SM_V_wool_brown_b.fbx` | 2,926 | movable | 4 |
| `SM_V_wool_brown_c.fbx` | 2,926 | movable | 4m |
| `SM_V_work_bench_a.fbx` | 288 | movable | 3m |
| `SM_V_work_bench_b.fbx` | 288 | movable | 3 |
| `SM_V_yoke_1_a.fbx` | 732 | movable | 1 |
| `SM_V_yoke_1_b.fbx` | 732 | movable | 1m |
| `SM_V_yoke_2_c.fbx` | 732 | movable | 3, 3m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_east` | rush mat on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_main` | cloth on its rod; no collision, so the player walks through (in 1, 1m, 2, 2m, 3, 3m) | none |
| `DoorCloth_door_new_1` | cloth on its rod; no collision, so the player walks through (in 4, 4m) | none |
| `DoorCloth_door_old_1` | rush mat on its rod; no collision, so the player walks through (in 4, 4m) | none |
| `DoorCloth_door_old_2` | rush mat on its rod; no collision, so the player walks through (in 4, 4m) | none |
| `DoorCloth_door_store` | rush mat on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `Floor_east` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_inner` | beaten earth (in 2, 2m) | 3 UCX |
| `Floor_main` | beaten earth (in 1, 1m, 2, 2m, 3, 3m) | 2 to 3 UCX |
| `Floor_new_1` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_new_2` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_old_1` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_old_2` | beaten earth (in 4, 4m) | 4 UCX |
| `Floor_shed` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_shop` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_store` | beaten earth (in 1, 1m, 3, 3m) | 2 UCX |
| `Floor_work` | beaten earth (in 3, 3m) | 3 UCX |
| `FrontBeams` | carries the open net shed's roof (in 2, 2m) | 1 UCX |
| `NetPoles` | netpoles (in 2, 2m) | 2 UCX |
| `NetPosts` | netposts (in 2, 2m) | 3 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in 1, 1m, 2, 2m, 3, 3m) | none |
| `PenStraw` | flat stalks; two-sided material (in 1, 1m) | none |
| `Roof_east` | roof east (in 1, 1m) | 6 UCX |
| `Roof_inner` | roof inner (in 2, 2m) | 10 UCX |
| `Roof_main` | roof main (in 1, 1m, 2, 2m, 3, 3m) | 4 to 7 UCX |
| `Roof_new_1` | roof new 1 (in 4, 4m) | 6 UCX |
| `Roof_new_2` | roof new 2 (in 4, 4m) | 5 to 6 UCX |
| `Roof_old_1` | roof old 1 (in 4, 4m) | 6 UCX |
| `Roof_old_2` | roof old 2 (in 4, 4m) | 9 to 10 UCX |
| `Roof_shed` | roof shed (in 2, 2m) | 6 UCX |
| `Roof_shop` | roof shop (in 3, 3m) | 8 to 9 UCX |
| `Roof_store` | roof store (in 1, 1m, 3, 3m) | 5 to 7 UCX |
| `Roof_work` | roof work (in 3, 3m) | 9 to 10 UCX |
| `Shade` | poles and reeds over the yard's corner (in 1, 1m) | 15 UCX |
| `Steps` | steps (in all) | 12 to 17 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Tabun_2` | tabun 2 (in 4, 4m) | 1 UCX |
| `Thresholds` | thresholds (in all) | 4 to 6 UCX |
| `Walls_fold_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 3 UCX |
| `Walls_low_wall` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4m) | 16 UCX |
| `Walls_net_shed` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m) | 2 UCX |
| `Walls_new_pair` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4m) | 20 UCX |
| `Walls_old_pair` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4m) | 21 UCX |
| `Walls_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 2, 2m, 3, 3m) | 21 to 29 UCX |
| `Walls_shop` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 3, 3m) | 9 UCX |
| `Walls_workshop` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 3, 3m) | 8 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 7 to 9 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 6 to 10 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

576 FBX files, 2,462,174 triangles with each file counted once, 189 textures.
