# Large Greek houses, type G: Unreal export

Four large Greek houses round a paved court with columns, each with its mirror, for Hippos and Tiberias. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export g`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2027-01-01-greek>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `g_1.json` | Aristion, councillor of Hippos | Aristion, councillor, with Nikaso and Kleon | stone steps | south | none | 893,625 / 124,028 |
| `g_1m.json` | The councillor's house, mirrored | Aristion, councillor, with Nikaso and Kleon | stone steps | south | none | 891,594 / 123,912 |
| `g_2.json` | Hegesias, the oil merchant of Hippos | Hegesias, oil merchant, with Myrrhine, Glaukos and Polemon | stone steps | south | none | 1,062,953 / 149,893 |
| `g_2m.json` | The oil merchant's house, mirrored | Hegesias, oil merchant, with Myrrhine, Glaukos and Polemon | stone steps | south | none | 1,059,766 / 149,829 |
| `g_3.json` | Demetrios, the grain merchant of Hippos | Demetrios, grain merchant | stone steps | south | none | 651,403 / 94,382 |
| `g_3m.json` | Menandros, the wine merchant of Tiberias | Demetrios, grain merchant | stone steps | south | none | 648,475 / 98,046 |
| `g_4.json` | Pamphilos, the sculptor of Hippos | Pamphilos, sculptor, with Chrysis and Hermon | stone steps | south | none | 561,238 / 132,304 |
| `g_4m.json` | The sculptor's house, mirrored | Pamphilos, sculptor, with Chrysis and Hermon | stone steps | south | none | 553,894 / 132,266 |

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
- **Window shutters** `SM_<house>_shutter_<window>` and `..._leaf_2`: two leaves for each window, placed as they hang by default (`hinge.default_state`); `closes_yaw_ue_deg` shuts a leaf, `opens_yaw_ue_deg` opens it wide, both from where it hangs.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23.5 cm high and 23.5 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_G1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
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

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `bronze`, `chalkstone`, `cookware`, `earth`, `floor`, `lead`, `palm_plait`, `palm_rope`, `reed`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `plaster`, `produce`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

No mesh is shared with those two folders.

## Shared things

| File | Triangles | Physics | In |
|---|---:|---|---|
| `SM_V_amphora_row_a.fbx` | 3,708 | movable | 3m |
| `SM_V_amphora_row_c.fbx` | 3,708 | movable | 2, 2m |
| `SM_V_balance_b.fbx` | 890 | movable | 3 |
| `SM_V_balance_c.fbx` | 890 | movable | 3m |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 2m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 2 |
| `SM_V_bed_a.fbx` | 2,404 | movable | 4m |
| `SM_V_bed_b.fbx` | 2,404 | movable | 4 |
| `SM_V_bed_blue_a.fbx` | 2,404 | movable | 3 |
| `SM_V_bed_blue_b.fbx` | 2,404 | movable | 1, 1m, 2, 2m, 3m |
| `SM_V_bed_green_a.fbx` | 2,404 | movable | 1m, 3, 3m |
| `SM_V_bed_green_b.fbx` | 2,404 | movable | 2 |
| `SM_V_bed_green_c.fbx` | 2,404 | movable | 1, 2m |
| `SM_V_bed_small_a.fbx` | 2,404 | movable | 4 |
| `SM_V_bed_small_b.fbx` | 2,404 | movable | 1, 4m |
| `SM_V_bed_small_c.fbx` | 2,404 | movable | 1m, 2, 2m |
| `SM_V_bowl_small_a.fbx` | 272 | movable | 2m |
| `SM_V_bowl_small_b.fbx` | 272 | movable | 2 |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 1, 2m, 4m |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 1m, 2, 4 |
| `SM_V_bronze_jug_a.fbx` | 980 | movable | 2m |
| `SM_V_bronze_jug_b.fbx` | 980 | movable | 1, 1m, 2 |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1, 1m, 2, 3 |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 3m, 4m |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 2m, 4 |
| `SM_V_casserole_a.fbx` | 438 | movable | 1, 3m, 4, 4m |
| `SM_V_casserole_b.fbx` | 438 | movable | 1m, 3 |
| `SM_V_casserole_c.fbx` | 438 | movable | 2, 2m |
| `SM_V_chest_a.fbx` | 484 | movable | 3m |
| `SM_V_chest_b.fbx` | 484 | movable | 1, 2m, 4m |
| `SM_V_chest_c.fbx` | 484 | movable | 1m, 2, 3, 4 |
| `SM_V_cistern_head_a.fbx` | 1,104 | movable | 1, 1m, 2, 2m |
| `SM_V_cistern_head_b.fbx` | 1,104 | movable | 3m, 4m |
| `SM_V_cistern_head_c.fbx` | 1,104 | movable | 3, 4 |
| `SM_V_clay_doll_a.fbx` | 174 | movable | 3, 3m |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 1, 3, 3m |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 4 |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 1m, 2, 2m, 4m |
| `SM_V_cloak_pale_a.fbx` | 10,536 | movable | 1 |
| `SM_V_cloak_pale_b.fbx` | 10,536 | movable | 1m, 2, 3m, 4, 4m |
| `SM_V_cloak_pale_c.fbx` | 10,536 | movable | 2m, 3 |
| `SM_V_coin_box_a.fbx` | 2,792 | movable | 1, 3 |
| `SM_V_coin_box_c.fbx` | 2,792 | movable | 1m, 2, 2m, 3m |
| `SM_V_column_head_a.fbx` | 1,040 | movable | 4 |
| `SM_V_column_head_c.fbx` | 1,040 | movable | 4m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 3m, 4m |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 1, 1m, 2, 3, 4 |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 2m |
| `SM_V_couch_a.fbx` | 2,404 | movable | 4m |
| `SM_V_couch_b.fbx` | 2,404 | movable | 1m, 2, 2m, 3 |
| `SM_V_couch_c.fbx` | 2,404 | movable | 1, 3m, 4 |
| `SM_V_couch_s_a.fbx` | 2,404 | movable | 2 |
| `SM_V_couch_s_b.fbx` | 2,404 | movable | 1m, 2m |
| `SM_V_couch_s_c.fbx` | 2,404 | movable | 1 |
| `SM_V_grave_slab_a.fbx` | 988 | movable | 4, 4m |
| `SM_V_hearth_a.fbx` | 514 | movable | 2, 2m, 4, 4m |
| `SM_V_hearth_b.fbx` | 514 | movable | 1, 1m, 3m |
| `SM_V_hearth_block_1_a.fbx` | 2,420 | movable | 2, 2m |
| `SM_V_hearth_block_1_b.fbx` | 2,420 | movable | 1 |
| `SM_V_hearth_block_1_c.fbx` | 2,420 | movable | 1m |
| `SM_V_hearth_block_2_a.fbx` | 2,156 | movable | 4, 4m |
| `SM_V_hearth_block_2_c.fbx` | 2,156 | movable | 3, 3m |
| `SM_V_hearth_c.fbx` | 514 | movable | 3 |
| `SM_V_iron_point_b_a.fbx` | 60 | movable | 4m |
| `SM_V_iron_point_b_c.fbx` | 60 | movable | 4 |
| `SM_V_iron_point_c.fbx` | 60 | movable | 4, 4m |
| `SM_V_jar_a_a.fbx` | 642 | movable | 1, 1m, 4, 4m |
| `SM_V_jar_a_b.fbx` | 642 | movable | 2, 2m, 3m |
| `SM_V_jar_a_c.fbx` | 642 | movable | 3 |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1m, 3, 3m, 4 |
| `SM_V_jar_b_b.fbx` | 642 | movable | 1, 2, 2m |
| `SM_V_jar_b_c.fbx` | 642 | movable | 4m |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 3, 4, 4m |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1, 2, 3m |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 1m, 2m |
| `SM_V_juglet_a.fbx` | 418 | movable | 2m |
| `SM_V_juglet_b.fbx` | 418 | movable | 1, 4, 4m |
| `SM_V_juglet_c.fbx` | 418 | movable | 1m, 2 |
| `SM_V_ladle_a.fbx` | 180 | movable | 1m, 2, 2m, 3m, 4 |
| `SM_V_ladle_b.fbx` | 180 | movable | 1, 4m |
| `SM_V_ladle_c.fbx` | 180 | movable | 3 |
| `SM_V_lampstand_a.fbx` | 656 | movable | 1m, 2 |
| `SM_V_lampstand_b.fbx` | 656 | movable | 1, 4 |
| `SM_V_lampstand_c.fbx` | 656 | movable | 2m, 3, 3m, 4m |
| `SM_V_letter_table_a.fbx` | 408 | movable | 1 |
| `SM_V_letter_table_c.fbx` | 408 | movable | 1m, 3, 3m |
| `SM_V_mallet_a.fbx` | 152 | movable | 4m |
| `SM_V_mallet_b.fbx` | 152 | movable | 4 |
| `SM_V_marble_a_a.fbx` | 1,500 | movable | 4 |
| `SM_V_marble_a_c.fbx` | 1,500 | movable | 4m |
| `SM_V_marble_b_a.fbx` | 1,524 | movable | 4 |
| `SM_V_marble_b_c.fbx` | 1,524 | movable | 4m |
| `SM_V_marble_c_a.fbx` | 764 | movable | 4, 4m |
| `SM_V_marble_chips_a.fbx` | 2,376 | movable | 4 |
| `SM_V_marble_chips_b.fbx` | 2,352 | movable | 4m |
| `SM_V_mason_square_a.fbx` | 136 | movable | 4m |
| `SM_V_mason_square_b.fbx` | 136 | movable | 4 |
| `SM_V_pack_saddle_a.fbx` | 1,248 | movable | 2, 2m |
| `SM_V_pithos_b.fbx` | 1,772 | movable | 2m |
| `SM_V_pithos_b_a.fbx` | 1,772 | movable | 2 |
| `SM_V_pithos_b_b.fbx` | 1,772 | movable | 2m |
| `SM_V_pithos_c.fbx` | 1,772 | movable | 2 |
| `SM_V_plain_table_a.fbx` | 144 | movable | 4m |
| `SM_V_plain_table_b.fbx` | 144 | movable | 1, 2, 4 |
| `SM_V_plain_table_c.fbx` | 144 | movable | 1m, 2m |
| `SM_V_rope_coil_a.fbx` | 1,764 | movable | 2m, 4 |
| `SM_V_rope_coil_b.fbx` | 1,764 | movable | 2 |
| `SM_V_rope_coil_c.fbx` | 1,764 | movable | 4m |
| `SM_V_round_dining_a.fbx` | 864 | movable | 3 |
| `SM_V_round_dining_b.fbx` | 864 | movable | 3m, 4 |
| `SM_V_round_dining_c.fbx` | 864 | movable | 4m |
| `SM_V_round_table_b_a.fbx` | 864 | movable | 2m |
| `SM_V_round_table_b_b.fbx` | 864 | movable | 1, 1m |
| `SM_V_round_table_b_c.fbx` | 864 | movable | 2 |
| `SM_V_sack_a.fbx` | 748 | movable | 1, 1m, 3 |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1m, 3 |
| `SM_V_sack_b_b.fbx` | 748 | movable | 1 |
| `SM_V_sack_big_a.fbx` | 748 | movable | 3 |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 2 |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1m |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 1, 2m, 4, 4m |
| `SM_V_scroll_basket_b.fbx` | 3,792 | movable | 1m, 3, 3m |
| `SM_V_scroll_basket_c.fbx` | 3,792 | movable | 1 |
| `SM_V_shop_shut_b.fbx` | 332 | movable | 2 |
| `SM_V_shop_shut_c.fbx` | 332 | movable | 2m |
| `SM_V_shutter_leaf_a.fbx` | 160 | movable | 2, 2m |
| `SM_V_shutter_leaf_up_a.fbx` | 160 | movable | 2m |
| `SM_V_shutter_leaf_up_c.fbx` | 160 | movable | 2 |
| `SM_V_side_table_a.fbx` | 408 | movable | 1, 1m, 2, 3m |
| `SM_V_side_table_b.fbx` | 408 | movable | 2m |
| `SM_V_side_table_c.fbx` | 408 | movable | 3 |
| `SM_V_silver_cup_a.fbx` | 1,240 | movable | 1m, 2, 2m |
| `SM_V_silver_cup_b.fbx` | 1,240 | movable | 1 |
| `SM_V_small_altar_a.fbx` | 1,868 | movable | 1m, 2, 4 |
| `SM_V_small_altar_b.fbx` | 1,868 | movable | 1, 3m, 4m |
| `SM_V_small_altar_c.fbx` | 1,868 | movable | 2m, 3 |
| `SM_V_small_basket_a.fbx` | 1,682 | movable | 1m |
| `SM_V_small_basket_c.fbx` | 1,682 | movable | 1 |
| `SM_V_statue_a.fbx` | 12,140 | movable | 4 |
| `SM_V_statue_b.fbx` | 12,140 | movable | 4m |
| `SM_V_statue_begun_a.fbx` | 14,028 | movable | 4m |
| `SM_V_statue_begun_b.fbx` | 14,028 | movable | 4 |
| `SM_V_statue_c.fbx` | 12,140 | movable | 1, 1m, 2, 2m |
| `SM_V_statue_small_a.fbx` | 11,876 | movable | 4 |
| `SM_V_statue_small_b.fbx` | 11,876 | movable | 4m |
| `SM_V_stone_bench_b.fbx` | 1,728 | movable | 2, 2m |
| `SM_V_stone_bench_c_a.fbx` | 1,364 | movable | 4, 4m |
| `SM_V_stone_bench_c_b.fbx` | 1,364 | movable | 3 |
| `SM_V_stone_bench_c_c.fbx` | 1,364 | movable | 3m |
| `SM_V_stone_bench_s_a.fbx` | 1,304 | movable | 1, 2, 3, 3m, 4m |
| `SM_V_stone_bench_s_b.fbx` | 1,304 | movable | 2m |
| `SM_V_stone_bench_s_c.fbx` | 1,304 | movable | 1m, 4 |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 2 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 2m |
| `SM_V_stone_table_a.fbx` | 408 | movable | 1, 2, 2m |
| `SM_V_stone_table_c.fbx` | 408 | movable | 1m |
| `SM_V_stool_a.fbx` | 120 | movable | 1, 1m, 3 |
| `SM_V_stool_b.fbx` | 120 | movable | 2 |
| `SM_V_stool_c.fbx` | 120 | movable | 2m, 3m, 4, 4m |
| `SM_V_stool_fine_a.fbx` | 120 | movable | 1m |
| `SM_V_stool_fine_b.fbx` | 120 | movable | 1, 3 |
| `SM_V_stool_fine_c.fbx` | 120 | movable | 3m |
| `SM_V_strongbox_a.fbx` | 528 | movable | 1, 2m, 3, 3m |
| `SM_V_strongbox_b.fbx` | 528 | movable | 2 |
| `SM_V_strongbox_c.fbx` | 528 | movable | 1m |
| `SM_V_upright_loom_a.fbx` | 6,108 | movable | 1m |
| `SM_V_upright_loom_b.fbx` | 6,108 | movable | 1 |
| `SM_V_water_trough_a.fbx` | 716 | movable | 1 |
| `SM_V_water_trough_b.fbx` | 716 | movable | 1m, 2m |
| `SM_V_water_trough_c.fbx` | 716 | movable | 2 |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 3, 3m |
| `SM_V_wool_basket_b.fbx` | 2,926 | movable | 1, 1m |
| `SM_V_work_bench_a.fbx` | 288 | movable | 4m |
| `SM_V_work_bench_b.fbx` | 288 | movable | 4 |
| `SM_V_writing_things_a.fbx` | 1,612 | movable | 1, 3, 3m |
| `SM_V_writing_things_c.fbx` | 1,612 | movable | 1m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `Column_1` | stuccoed stone column; carries a porch beam (in all) | 1 UCX |
| `Column_10` | stuccoed stone column; carries a porch beam (in 1, 1m) | 1 UCX |
| `Column_2` | stuccoed stone column; carries a porch beam (in all) | 1 UCX |
| `Column_3` | stuccoed stone column; carries a porch beam (in all) | 1 UCX |
| `Column_4` | stuccoed stone column; carries a porch beam (in 1, 1m, 2, 2m, 4, 4m) | 1 UCX |
| `Column_5` | stuccoed stone column; carries a porch beam (in 1, 1m, 2, 2m, 4, 4m) | 1 UCX |
| `Column_6` | stuccoed stone column; carries a porch beam (in 1, 1m, 2, 2m) | 1 UCX |
| `Column_7` | stuccoed stone column; carries a porch beam (in 1, 1m, 2, 2m) | 1 UCX |
| `Column_8` | stuccoed stone column; carries a porch beam (in 1, 1m, 2, 2m) | 1 UCX |
| `Column_9` | stuccoed stone column; carries a porch beam (in 1, 1m) | 1 UCX |
| `Floor_andron` | beaten earth (in 1, 1m, 2, 2m) | 2 UCX |
| `Floor_bath` | beaten earth (in 1, 1m, 2, 2m) | 2 UCX |
| `Floor_couple` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_entry` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_estate` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_girl` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_hall` | beaten earth (in all) | 2 to 3 UCX |
| `Floor_jars` | beaten earth (in 2, 2m) | 4 UCX |
| `Floor_kitchen` | beaten earth (in all) | 2 to 4 UCX |
| `Floor_kleon` | beaten earth (in 1, 1m) | 4 UCX |
| `Floor_load` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_office` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_porch` | beaten earth (in 3, 3m, 4, 4m) | 3 UCX |
| `Floor_porch_b` | beaten earth (in 2, 2m) | 9 UCX |
| `Floor_porch_d` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_shed` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_shop` | beaten earth (in 2, 2m) | 3 UCX |
| `Floor_show` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_son` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_sons` | beaten earth (in 2, 2m) | 4 UCX |
| `Floor_st1` | beaten earth (in 3, 3m) | 3 UCX |
| `Floor_st2` | beaten earth (in 3, 3m) | 3 UCX |
| `Floor_walk_e` | beaten earth (in 1, 1m, 2, 2m) | 2 UCX |
| `Floor_walk_n` | beaten earth (in 1, 1m) | 6 UCX |
| `Floor_walk_s` | beaten earth (in 1, 1m, 2, 2m) | 6 to 7 UCX |
| `Floor_walk_w` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_walk_w_a` | beaten earth (in 1, 1m) | 3 UCX |
| `Floor_walk_w_d` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_women` | beaten earth (in 1, 1m) | 2 UCX |
| `FrontBeams` | the porches' beams on the columns (in all) | 1 to 6 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `OuterPlaster` | white lime plaster round the outside, a thin layer in front of the wall (in all) | none |
| `Roof_andron` | roof andron (in 1, 1m, 2, 2m) | 3 to 5 UCX |
| `Roof_bath` | roof bath (in 1, 1m, 2, 2m) | 4 to 5 UCX |
| `Roof_couple` | roof couple (in all) | 4 to 6 UCX |
| `Roof_entry` | roof entry (in all) | 3 to 7 UCX |
| `Roof_estate` | roof estate (in 1, 1m) | 4 to 5 UCX |
| `Roof_girl` | roof girl (in 3, 3m) | 5 UCX |
| `Roof_hall` | roof hall (in all) | 4 to 7 UCX |
| `Roof_jars` | roof jars (in 2, 2m) | 5 to 6 UCX |
| `Roof_kitchen` | roof kitchen (in all) | 3 to 7 UCX |
| `Roof_kleon` | roof kleon (in 1, 1m) | 6 to 7 UCX |
| `Roof_load` | roof load (in 2, 2m) | 5 UCX |
| `Roof_office` | roof office (in 3, 3m) | 6 to 7 UCX |
| `Roof_porch` | roof porch (in 3, 3m, 4, 4m) | 5 to 6 UCX |
| `Roof_porch_b` | roof porch b (in 2, 2m) | 12 UCX |
| `Roof_porch_d` | roof porch d (in 2, 2m) | 4 to 5 UCX |
| `Roof_shed` | roof shed (in 4, 4m) | 9 to 10 UCX |
| `Roof_shop` | roof shop (in 2, 2m) | 6 UCX |
| `Roof_show` | roof show (in 4, 4m) | 4 to 5 UCX |
| `Roof_son` | roof son (in 4, 4m) | 4 to 5 UCX |
| `Roof_sons` | roof sons (in 2, 2m) | 7 UCX |
| `Roof_st1` | roof st1 (in 3, 3m) | 7 UCX |
| `Roof_st2` | roof st2 (in 3, 3m) | 6 UCX |
| `Roof_walk_e` | roof walk e (in 1, 1m, 2, 2m) | 3 to 5 UCX |
| `Roof_walk_n` | roof walk n (in 1, 1m) | 9 UCX |
| `Roof_walk_s` | roof walk s (in 1, 1m, 2, 2m) | 8 to 9 UCX |
| `Roof_walk_w` | roof walk w (in 2, 2m) | 3 to 4 UCX |
| `Roof_walk_w_a` | roof walk w a (in 1, 1m) | 5 UCX |
| `Roof_walk_w_d` | roof walk w d (in 1, 1m) | 5 UCX |
| `Roof_women` | roof women (in 1, 1m) | 4 to 5 UCX |
| `ShutterStops` | the laths the shutters close against, all windows (in all) | none |
| `Steps` | steps (in all) | 15 to 19 UCX |
| `Tabun` | tabun (in all) | 1 UCX |
| `Thresholds` | thresholds (in all) | 15 to 18 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in all) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 26 to 32 UCX |
| `Walls_front_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 13 to 42 UCX |
| `Walls_side_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in all) | 9 to 27 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m, 3, 3m, 4, 4m) | 1 to 5 UCX |
| `WindowBars` | iron bars of all windows (in all) | 18 to 35 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 4 to 6 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

756 FBX files, 6,706,344 triangles with each file counted once, 196 textures.
