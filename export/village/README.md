# Village houses, type D-small: Unreal export

Ten tiny houses for the poorest families of Capernaum, about 7.5 x 8.5 m each: five floor plans, and each of them mirrored. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export dsmall`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-25>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `dsmall_1.json` | The widow's house | a widow living alone; spins wool | ladder | south | east, west | 93,178 / 44,635 |
| `dsmall_1m.json` | The widow's house, mirrored | a widow living alone; spins wool | ladder | south | east, west | 92,848 / 44,597 |
| `dsmall_2.json` | The new couple's house | a young couple with a baby, one room old and one new | stone steps | south | none | 108,062 / 58,611 |
| `dsmall_2m.json` | The new couple's house, mirrored | a young couple with a baby, one room old and one new | stone steps | south | none | 104,934 / 58,559 |
| `dsmall_3.json` | The laborer's house | a day laborer with wife, two children and a goat pen | ladder | south | east, west | 80,838 / 83,347 |
| `dsmall_3m.json` | The laborer's house, mirrored | a day laborer with wife, two children and a goat pen | ladder | south | east, west | 80,209 / 83,483 |
| `dsmall_4.json` | The corner house | a family of spinners; spindles, yarn, loom weights and a store | stone steps | south-east | none | 106,923 / 77,431 |
| `dsmall_4m.json` | The corner house, mirrored | a family of spinners; spindles, yarn, loom weights and a store | stone steps | south-west | none | 104,891 / 77,547 |
| `dsmall_5.json` | The old house | an old couple in a house past its best | stone steps | east | south | 129,249 / 53,655 |
| `dsmall_5m.json` | The old house, mirrored | an old couple in a house past its best | stone steps | west | south | 127,405 / 53,695 |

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
- The laborer's house is made to lean on a neighbour: its long closed wall lies exactly on the edge of its plot.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Pen gate** (old house) `SM_<house>_Gate_door_pen`: a wattle hurdle, pivot at its hinge, built standing open.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.7 cm high and 25 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_DSmall1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
- **Shared things** (`SM_V_…`) carry the plain material. `material_swaps` in a house's manifest says which of the house's tones to put on them.
- Walls have their own baked maps (`T_<house>_Walls_…`), soot and mud wash included.
- Floors, yards, roofs, steps and ovens carry their marks as **vertex colours** (linear, 0 to 1):

| Channel | Mark | How to use it in the material |
|---|---|---|
| R | soot | mix toward linear colour (0.02, 0.018, 0.016), strength 0.92 × mask; roughness toward 1 |
| G | sun-bleached patches (old house only) | mix toward linear colour (0.47, 0.4, 0.3), strength 0.62 × mask; roughness toward 0.95 |
| B | damp | multiply the colour by 0.5, strength 0.8 × mask; roughness toward 0.5 |
| A | trodden earth | multiply the colour by 0.72, strength 0.8 × mask; roughness toward 0.68 |

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_flax` 0.7, `M_leather` 0.75, `M_linen_undyed` 0.8, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `chalkstone`, `cookware`, `earth`, `floor`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `flax`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sackcloth`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_barley_heap_a.fbx` | 16,104 | movable | 3, 3m |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 2, 4m |
| `SM_V_basket_figs_b.fbx` | 3,278 | movable | 2m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 4 |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 3m |
| `SM_V_basket_lentils_b.fbx` | 3,922 | movable | 1, 4, 4m |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 1m, 3 |
| `SM_V_basket_poor_a.fbx` | 2,326 | movable | 5m |
| `SM_V_basket_poor_b.fbx` | 2,326 | movable | 5 |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 1m, 2 |
| `SM_V_bed_mat_b_a.fbx` | 792 | movable | 5, 5m |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 1, 2m |
| `SM_V_bed_mat_new_b.fbx` | 792 | movable | 2m |
| `SM_V_bed_mat_new_c.fbx` | 792 | movable | 2 |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 1m, 3m |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 1, 3, 4 |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 4m, 5, 5m |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 1m, 2m |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1, 2, 3, 4, 4m |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 3m, 5, 5m |
| `SM_V_blanket_child_a.fbx` | 2,496 | movable | 3, 4 |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 3m, 4m |
| `SM_V_blanket_new_b.fbx` | 2,496 | movable | 2m |
| `SM_V_blanket_new_c.fbx` | 2,496 | movable | 2 |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 3, 4 |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 2, 3m |
| `SM_V_bowl_a_c.fbx` | 272 | movable | 2m, 4m |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 1m, 2, 3m, 4m, 5, 5m |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 1, 2m, 3, 4 |
| `SM_V_bowl_child_c.fbx` | 272 | movable | 3, 3m |
| `SM_V_bowl_small_a.fbx` | 272 | movable | 3, 3m |
| `SM_V_bowl_small_b.fbx` | 272 | movable | 4 |
| `SM_V_bowl_small_c.fbx` | 272 | movable | 4m |
| `SM_V_broom_a.fbx` | 1,028 | movable | 4 |
| `SM_V_broom_b.fbx` | 1,028 | movable | 1, 1m, 2, 3, 3m, 4m |
| `SM_V_broom_c.fbx` | 1,028 | movable | 2m, 5, 5m |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1m, 2m, 3m |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 2, 5, 5m |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 1, 3, 4, 4m |
| `SM_V_buzz_disc_a.fbx` | 826 | movable | 3 |
| `SM_V_buzz_disc_c.fbx` | 826 | movable | 3m |
| `SM_V_carry_basket_a.fbx` | 2,554 | movable | 3m |
| `SM_V_carry_basket_c.fbx` | 2,554 | movable | 3 |
| `SM_V_casserole_a.fbx` | 438 | movable | 3, 5m |
| `SM_V_casserole_b.fbx` | 438 | movable | 1m, 2, 3m, 4 |
| `SM_V_casserole_c.fbx` | 438 | movable | 1, 2m, 4m, 5 |
| `SM_V_clay_doll_b.fbx` | 174 | movable | 3, 3m |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 1, 2m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 1m, 3m, 4 |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 2, 3, 4m, 5, 5m |
| `SM_V_cloak_pale_b.fbx` | 10,536 | movable | 2, 2m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 2 |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 1m, 4m, 5m |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1, 2m, 3, 3m, 4, 5 |
| `SM_V_cradle_a.fbx` | 2,300 | movable | 2 |
| `SM_V_cradle_b.fbx` | 2,300 | movable | 2m |
| `SM_V_cup_a_a.fbx` | 156 | movable | 2, 3m, 4 |
| `SM_V_cup_a_b.fbx` | 156 | movable | 1, 1m, 3, 4m |
| `SM_V_cup_a_c.fbx` | 156 | movable | 2m |
| `SM_V_cup_b_a.fbx` | 156 | movable | 2m, 3 |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1, 2, 3m, 4m |
| `SM_V_cup_b_c.fbx` | 156 | movable | 1m, 4, 5, 5m |
| `SM_V_dyed_cloth_a.fbx` | 2,496 | movable | 2 |
| `SM_V_dyed_cloth_b.fbx` | 2,496 | movable | 2m |
| `SM_V_firewood_a.fbx` | 384 | movable | 1, 2, 2m, 3, 5m |
| `SM_V_firewood_b.fbx` | 384 | movable | 3m, 4m |
| `SM_V_firewood_c.fbx` | 384 | movable | 1m, 4, 5 |
| `SM_V_floor_mat_small_b.fbx` | 792 | movable | 3m, 4m |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 3, 4 |
| `SM_V_goat_trough_b.fbx` | 436 | movable | 3m |
| `SM_V_goat_trough_c.fbx` | 436 | movable | 3 |
| `SM_V_hank_brown_a.fbx` | 3,942 | movable | 4, 4m |
| `SM_V_hank_red_a.fbx` | 3,942 | movable | 4m |
| `SM_V_hank_red_b.fbx` | 3,942 | movable | 4 |
| `SM_V_hank_white_a.fbx` | 3,942 | movable | 4, 4m |
| `SM_V_hearth_a.fbx` | 514 | movable | 1, 2, 4m |
| `SM_V_hearth_b.fbx` | 514 | movable | 2m, 3, 3m |
| `SM_V_hearth_c.fbx` | 514 | movable | 1m, 4, 5, 5m |
| `SM_V_jar_a_a.fbx` | 642 | movable | 2 |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1, 2m, 4, 5, 5m |
| `SM_V_jar_a_c.fbx` | 642 | movable | 1m, 4m |
| `SM_V_jar_b_a.fbx` | 642 | movable | 3, 5 |
| `SM_V_jar_b_b.fbx` | 642 | movable | 4, 4m |
| `SM_V_jar_b_c.fbx` | 642 | movable | 3m, 5m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1 |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1m, 2, 3, 3m, 4m |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 2m, 4 |
| `SM_V_juglet_a.fbx` | 418 | movable | 3m, 4, 4m, 5m |
| `SM_V_juglet_b.fbx` | 418 | movable | 1m, 2m, 3, 5 |
| `SM_V_juglet_c.fbx` | 418 | movable | 1, 2 |
| `SM_V_kitchen_slab_b.fbx` | 106 | movable | 3m |
| `SM_V_kitchen_slab_c.fbx` | 106 | movable | 3 |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 1m, 4 |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 4m |
| `SM_V_kitchen_stone_c.fbx` | 106 | movable | 1 |
| `SM_V_kitchen_stone_low_b.fbx` | 106 | movable | 2, 2m |
| `SM_V_ladle_a.fbx` | 180 | movable | 1, 5, 5m |
| `SM_V_ladle_b.fbx` | 180 | movable | 1m, 2m, 3, 4 |
| `SM_V_ladle_c.fbx` | 180 | movable | 2, 3m, 4m |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 4m |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 4 |
| `SM_V_mattock_a.fbx` | 326 | movable | 3 |
| `SM_V_mattock_b.fbx` | 326 | movable | 3m |
| `SM_V_mended_bowl_a.fbx` | 508 | movable | 5m |
| `SM_V_mended_bowl_c.fbx` | 508 | movable | 5 |
| `SM_V_patched_mat_b.fbx` | 2,832 | movable | 5, 5m |
| `SM_V_rag_ball_a.fbx` | 704 | movable | 3 |
| `SM_V_rag_ball_b.fbx` | 704 | movable | 3m |
| `SM_V_roll_a_a.fbx` | 1,036 | movable | 3, 4m |
| `SM_V_roll_a_b.fbx` | 1,036 | movable | 3m, 4 |
| `SM_V_roll_b_b.fbx` | 1,076 | movable | 3m, 4, 4m |
| `SM_V_roll_b_c.fbx` | 1,076 | movable | 3 |
| `SM_V_roll_child_a.fbx` | 852 | movable | 3m, 4 |
| `SM_V_roll_child_b.fbx` | 852 | movable | 4m |
| `SM_V_roll_child_c.fbx` | 852 | movable | 3 |
| `SM_V_roller_wedge_a.fbx` | 8 | movable | 5m |
| `SM_V_roller_wedge_b.fbx` | 8 | movable | 4, 5 |
| `SM_V_roller_wedge_c.fbx` | 8 | movable | 4m |
| `SM_V_rubbing_stone_a.fbx` | 586 | movable | 1, 3, 4 |
| `SM_V_rubbing_stone_b.fbx` | 586 | movable | 1m, 2, 3m, 4m |
| `SM_V_rubbing_stone_c.fbx` | 586 | movable | 2m, 5, 5m |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1, 5 |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1m, 2m, 3, 4m |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2, 3m, 4, 5m |
| `SM_V_sandals_a.fbx` | 680 | movable | 1, 2, 3, 4m |
| `SM_V_sandals_b.fbx` | 680 | movable | 5, 5m |
| `SM_V_sandals_c.fbx` | 680 | movable | 1m, 2m, 3m, 4 |
| `SM_V_sandals_small_a.fbx` | 680 | movable | 3m |
| `SM_V_sandals_small_c.fbx` | 680 | movable | 3 |
| `SM_V_sitting_stone_a.fbx` | 106 | movable | 3m, 5 |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 1, 2, 3, 4, 5m |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 1m, 2m, 4m |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 2, 2m |
| `SM_V_spindle_b.fbx` | 398 | movable | 1, 1m, 4 |
| `SM_V_spindle_c.fbx` | 398 | movable | 4m |
| `SM_V_staff_a.fbx` | 266 | movable | 1 |
| `SM_V_staff_b.fbx` | 266 | movable | 1m, 5 |
| `SM_V_staff_c.fbx` | 266 | movable | 5m |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 1, 2, 3, 3m, 4 |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 2m, 5 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 1m, 4m, 5m |
| `SM_V_stool_a.fbx` | 120 | movable | 1, 1m, 2, 2m, 4m, 5m |
| `SM_V_stool_b.fbx` | 120 | movable | 4, 5 |
| `SM_V_tether_b.fbx` | 948 | movable | 3m |
| `SM_V_tether_c.fbx` | 948 | movable | 3 |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 3, 3m, 4m, 5 |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 4 |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 1, 1m, 5m |
| `SM_V_window_cloth_10_c.fbx` | 15,680 | movable | 5m |
| `SM_V_window_cloth_3_b.fbx` | 8,400 | movable | 2 |
| `SM_V_window_cloth_4_c.fbx` | 8,400 | movable | 2m |
| `SM_V_window_cloth_5_c.fbx` | 11,840 | movable | 3 |
| `SM_V_window_cloth_6_c.fbx` | 11,840 | movable | 3m |
| `SM_V_window_cloth_7_a.fbx` | 13,368 | movable | 4 |
| `SM_V_window_cloth_8_b.fbx` | 13,368 | movable | 4m |
| `SM_V_window_cloth_9_c.fbx` | 15,680 | movable | 5 |
| `SM_V_window_cloth_closed_1_a.fbx` | 7,880 | movable | 2 |
| `SM_V_window_cloth_closed_2_c.fbx` | 7,880 | movable | 2m |
| `SM_V_window_cloth_closed_3_b.fbx` | 11,320 | movable | 3 |
| `SM_V_window_cloth_closed_4_c.fbx` | 11,320 | movable | 3m |
| `SM_V_window_cloth_closed_5_b.fbx` | 12,848 | movable | 4 |
| `SM_V_window_cloth_closed_6_b.fbx` | 12,848 | movable | 4m |
| `SM_V_window_cloth_closed_7_a.fbx` | 15,160 | movable | 5 |
| `SM_V_window_cloth_closed_8_b.fbx` | 15,160 | movable | 5m |
| `SM_V_window_rod_a.fbx` | 162 | static | 2, 3, 5 |
| `SM_V_window_rod_b.fbx` | 162 | static | 3m, 4m |
| `SM_V_window_rod_c.fbx` | 162 | static | 2m, 4, 5m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 4 |
| `SM_V_wool_basket_b.fbx` | 2,926 | movable | 1 |
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 1m, 4m |
| `SM_V_wool_brown_a.fbx` | 2,926 | movable | 4m |
| `SM_V_wool_brown_b.fbx` | 2,926 | movable | 4 |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_new` | cloth on its rod; no collision, so the player walks through (in 2, 2m) | none |
| `DoorCloth_door_old` | rush mat on its rod; no collision, so the player walks through (in 2, 2m) | none |
| `DoorCloth_door_room` | rush mat on its rod; no collision, so the player walks through (in 1, 1m, 3, 3m, 4, 4m, 5, 5m) | none |
| `DoorCloth_door_store` | rush mat on its rod; no collision, so the player walks through (in 4, 4m) | none |
| `FallenRoof` | what is left of the pen's roof (in 5, 5m) | 4 UCX |
| `Floor_main` | beaten earth (in 1, 1m, 3, 3m, 4, 4m, 5, 5m) | 2 to 3 UCX |
| `Floor_new` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_old` | beaten earth (in 2, 2m) | 4 UCX |
| `Floor_store` | beaten earth (in 4, 4m) | 3 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `PenRails` | penrails (in 3, 3m) | 3 UCX |
| `PenStraw` | flat stalks; two-sided material (in 3, 3m, 5, 5m) | none |
| `RoofPost` | props the sagging roof beam (in 5, 5m) | 1 UCX |
| `Roof_main` | roof main (in 1, 1m, 3, 3m, 4, 4m, 5, 5m) | 9 to 12 UCX |
| `Roof_new` | roof new (in 2, 2m) | 8 UCX |
| `Roof_old` | roof old (in 2, 2m) | 9 to 10 UCX |
| `Roof_store` | roof store (in 4, 4m) | 10 UCX |
| `Shade` | poles and reeds over the yard's corner (in 1, 1m) | 13 UCX |
| `Steps` | steps (in 2, 2m, 4, 4m, 5, 5m) | 12 to 17 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Thresholds` | thresholds (in all) | 2 to 3 UCX |
| `Walls_new_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m) | 8 UCX |
| `Walls_old_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m) | 14 UCX |
| `Walls_outhouse` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 5, 5m) | 22 UCX |
| `Walls_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 3, 3m, 4, 4m, 5, 5m) | 13 to 16 UCX |
| `Walls_store` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4m) | 7 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 5 to 7 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 3 to 6 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

438 FBX files, 1,503,960 triangles with each file counted once, 195 textures.
