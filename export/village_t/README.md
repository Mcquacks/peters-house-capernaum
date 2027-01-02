# Terraced houses on two levels, type T: Unreal export

Five houses built into a slope 3 m high, and each of them mirrored: shops, stores and stables at the street, the family's yard and rooms above, with stone steps between. `t_1` to `t_3` are village houses; `t_4` and `t_5` are Greek houses for Tiberias, white outside, with columns round the upper court. Each of these houses is two models, one for each level: `t_1` and `t_1u`. Put both at the same x and y, the upper one higher by `other_level.higher_by_cm` in the manifest (about 3 m). Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export t`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2027-01-01-greek>

**Not yet tested in Unreal.** Some files were read back into Blender and compared, and a player-sized shape was walked through the collision by script, but nobody has opened them in Unreal. Check one house first.

**This folder works alone.** You do not need Peter's or Hanan's files for it.

## The houses

| Manifest | House | Household | To the roof | Street door faces | Sides that may touch a neighbour | Triangles: building / things |
|---|---|---|---|---|---|---:|
| `t_1.json` | The grain dealer, street level | a grain dealer: shop, grain store and ox stable at the street | its roofs are the yard or lane above | south | east, west | 170,539 / 78,745 |
| `t_1u.json` | The grain dealer, upper level | the grain dealer's family: yard, rooms, food store and a guest room | ladder | none: one comes up from the lower level | east | 256,626 / 126,755 |
| `t_1m.json` | The grain dealer, street level, mirrored | a grain dealer: shop, grain store and ox stable at the street | its roofs are the yard or lane above | south | east, west | 171,521 / 78,745 |
| `t_1um.json` | The grain dealer, upper level, mirrored | the grain dealer's family: yard, rooms, food store and a guest room | ladder | none: one comes up from the lower level | west | 259,523 / 126,807 |
| `t_2.json` | The hill farmer, street level | a hill farmer: walled yard, stores for oil and grain, an open stall for two oxen | its roofs are the yard or lane above | south | east, west | 198,667 / 72,628 |
| `t_2u.json` | The hill farmer, upper level | the farmer's family: yard and three rooms | ladder | none: one comes up from the lower level | east, west | 202,669 / 108,575 |
| `t_2m.json` | The hill farmer, street level, mirrored | a hill farmer: walled yard, stores for oil and grain, an open stall for two oxen | its roofs are the yard or lane above | south | east, west | 198,832 / 72,410 |
| `t_2um.json` | The hill farmer, upper level, mirrored | the farmer's family: yard and three rooms | ladder | none: one comes up from the lower level | east, west | 202,995 / 108,671 |
| `t_3.json` | The oil seller, street level | an oil seller: shop, oil store and a small yard | its roofs are the yard or lane above | south | east, west | 116,188 / 47,762 |
| `t_3u.json` | The oil seller, upper level | the oil seller's family: yard, two rooms and a store | ladder | none: one comes up from the lower level | east, west | 143,221 / 87,395 |
| `t_3m.json` | The oil seller, street level, mirrored | an oil seller: shop, oil store and a small yard | its roofs are the yard or lane above | south | east, west | 121,626 / 47,774 |
| `t_3um.json` | The oil seller, upper level, mirrored | the oil seller's family: yard, two rooms and a store | ladder | none: one comes up from the lower level | east, west | 144,555 / 87,421 |
| `t_4.json` | Theron, a rich buyer at Tiberias, street level | Theron, a rich buyer: rooms of the slaves and the porter at the street | its roofs are the yard or lane above | south | none | 234,638 / 64,712 |
| `t_4u.json` | Theron, a rich buyer at Tiberias, upper level | Theron's rooms round a court with columns | ladder | none: one comes up from the lower level | none | 919,576 / 149,244 |
| `t_4m.json` | Theron's house, street level, mirrored | Theron, a rich buyer: rooms of the slaves and the porter at the street | its roofs are the yard or lane above | south | none | 234,859 / 64,700 |
| `t_4um.json` | Theron's house, upper level, mirrored | Theron's rooms round a court with columns | ladder | none: one comes up from the lower level | none | 925,387 / 149,244 |
| `t_5.json` | Asklepiades, the physician of Tiberias, street level | Asklepiades, physician: consulting room and medicines | its roofs are the yard or lane above | south | none | 184,252 / 49,940 |
| `t_5u.json` | Asklepiades, the physician of Tiberias, upper level | the physician's rooms above | ladder | none: one comes up from the lower level | none | 487,788 / 67,176 |
| `t_5m.json` | Herakleides, the architect of Tiberias, street level | Asklepiades, physician: consulting room and medicines | its roofs are the yard or lane above | south | none | 184,353 / 44,342 |
| `t_5um.json` | Herakleides, the architect of Tiberias, upper level | the physician's rooms above | ladder | none: one comes up from the lower level | none | 488,592 / 67,254 |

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
- The back and side walls of the lower level hold the hill: solid stone from the lower floor up, with no door or window. Bring the earth right up against them.
- The shops of `t_1` and `t_3` open onto the street through a wide window with a counter: keep the ground in front of it free.
- `street_door` says where the door is and which way it looks.

## Furniture

Building and furniture are separate files. In `placements`, `kind` is `fitting` (door, bar, ladder, pegs, lamp, window cloths: leave them in) or `furniture` (the family's own things: the default set, which you may change for another family).

## Things that move

- **Street door** `SM_<house>_StreetDoor_leaf`: pivot on the hinge line, built shut; `hinge.opens_yaw_ue_deg` in `placements`.
- **Door bar** `SM_<house>_StreetDoor_bar`: same pivot. Slide it by `slide.to_unbar_ue_cm`, then turn it with the leaf. Bar in place = the door is locked.
- **Shop front** (`t_1`, `t_3`): the counter board (open) and `shop_shut` (closed) are two states of one thing, as with the window cloths.
- **Window shutters** `SM_<house>_shutter_<window>` and `..._leaf_2`: two leaves for each window, placed as they hang by default (`hinge.default_state`); `closes_yaw_ue_deg` shuts a leaf, `opens_yaw_ue_deg` opens it wide, both from where it hangs.
- **Window cloths**: each has an open (day) and a closed (night) mesh; `state_of` says which go together. Show one of the two.
- Keep physics off on doors, gates, ladders and pegs, and start loose things asleep.

## Up to the roof

- **Stone steps:** steep and real, as the old ones were: each 23 cm high and 23 cm deep. Keep the character's *Max Step Height* at Unreal's default of 45 cm. If he judders on them, lay a hidden ramp over the steps.
- **Ladder:** a mesh cannot be climbed by itself. **Make a climbing volume** from `way_to_the_roof.climb` in the manifest: from `foot_ue_cm` to `top_ue_cm` (the player's middle, in front of the ladder), `width_cm` and `depth_cm` wide; at the top put the player on the roof at `step_off_ue_cm`. The ladder's collision stops at the roof's edge, so its ends do not block him. The upper levels have a ladder to the roof.
- **Roof edges** stand 75 to 87 cm high and block the player; where a stair turns onto the roof from the side, a mud guard closes the landing's open sides.
- **Doorways** are 180 cm high; the collision over them starts 14 cm higher so a 180 cm player gets through. A small ducking animation would help.

## Materials

- Every house has its own mud and wood tones: `M_T1_mud_roof` and so on. They differ from the plain material only in the BaseColor map; `village.json` > `materials` names the three maps of each.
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
| `SM_V_balance_b.fbx` | 890 | movable | 1 |
| `SM_V_balance_c.fbx` | 890 | movable | 1m |
| `SM_V_barley_heap_b.fbx` | 16,104 | movable | 1, 2m |
| `SM_V_barley_heap_c.fbx` | 16,104 | movable | 1m, 2, 3, 3m |
| `SM_V_basket_figs_a.fbx` | 3,278 | movable | 1m, 2m, 3um |
| `SM_V_basket_figs_b.fbx` | 3,278 | movable | 1u, 1um, 2, 3u, 3m |
| `SM_V_basket_figs_c.fbx` | 3,278 | movable | 1, 3 |
| `SM_V_basket_lentils_a.fbx` | 3,922 | movable | 2, 3u |
| `SM_V_basket_lentils_b.fbx` | 3,922 | movable | 1u, 3um |
| `SM_V_basket_lentils_c.fbx` | 3,922 | movable | 1, 1m, 1um, 2m |
| `SM_V_bed_blue_a.fbx` | 2,404 | movable | 4u |
| `SM_V_bed_blue_c.fbx` | 2,404 | movable | 4um |
| `SM_V_bed_green_a.fbx` | 2,404 | movable | 4u, 4um, 5um |
| `SM_V_bed_green_c.fbx` | 2,404 | movable | 5u |
| `SM_V_bed_mat_a.fbx` | 792 | movable | 3um, 5 |
| `SM_V_bed_mat_b.fbx` | 792 | movable | 1um, 3u |
| `SM_V_bed_mat_b_a.fbx` | 792 | movable | 3um |
| `SM_V_bed_mat_b_b.fbx` | 792 | movable | 1um |
| `SM_V_bed_mat_b_c.fbx` | 792 | movable | 1u, 2u, 2um, 3u |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 1u, 2u, 2um, 4, 4u, 4m, 4um, 5m |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 2um, 4u, 4m, 5 |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 3u, 3um, 4, 5m |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 1u, 1um, 2u, 4um |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 2, 3u, 4um |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1um, 2u, 2m, 2um, 4, 4m |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 1u, 3um, 4u |
| `SM_V_blanket_child_b.fbx` | 2,496 | movable | 1u, 2um |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 1um, 2u |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1um, 2um, 3u |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 1u, 2u, 3um |
| `SM_V_bowl_b_a.fbx` | 272 | movable | 3u |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 1um, 2u, 2um |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 1u, 3um |
| `SM_V_bowl_small_b.fbx` | 272 | movable | 1u, 1um, 3 |
| `SM_V_bowl_small_c.fbx` | 272 | movable | 3m, 5 |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 1m, 1um, 3u, 4u, 4um |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 2um, 3um, 5u, 5um |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 1, 1u, 2u |
| `SM_V_bronze_jug_a.fbx` | 980 | movable | 4u |
| `SM_V_bronze_jug_c.fbx` | 980 | movable | 4um |
| `SM_V_broom_a.fbx` | 1,028 | movable | 2u, 3um |
| `SM_V_broom_b.fbx` | 1,028 | movable | 1u, 2um, 3u |
| `SM_V_broom_c.fbx` | 1,028 | movable | 1um |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1, 1um, 2, 2m, 4um |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 1m, 2u, 2um, 3, 3u, 3m, 3um, 5um |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 1u, 4u, 5u |
| `SM_V_carry_basket_a.fbx` | 2,554 | movable | 2u, 2m |
| `SM_V_carry_basket_b.fbx` | 2,554 | movable | 1u, 1m, 3u, 3m, 3um |
| `SM_V_carry_basket_c.fbx` | 2,554 | movable | 1, 1um, 2, 2um, 3 |
| `SM_V_casserole_a.fbx` | 438 | movable | 1um, 4um, 5u, 5um |
| `SM_V_casserole_b.fbx` | 438 | movable | 1u, 2u, 2um, 4u |
| `SM_V_casserole_c.fbx` | 438 | movable | 3u, 3um |
| `SM_V_chest_2_a.fbx` | 484 | movable | 4u, 4m, 5u |
| `SM_V_chest_2_b.fbx` | 484 | movable | 4, 5, 5um |
| `SM_V_chest_2_c.fbx` | 484 | movable | 4um, 5m |
| `SM_V_chest_a.fbx` | 484 | movable | 1u, 3u |
| `SM_V_chest_b.fbx` | 484 | movable | 1um, 3um |
| `SM_V_chest_c.fbx` | 484 | movable | 2u, 2um |
| `SM_V_cistern_head_a.fbx` | 1,104 | movable | 5um |
| `SM_V_cistern_head_c.fbx` | 1,104 | movable | 4u, 4um, 5u |
| `SM_V_clay_doll_b.fbx` | 174 | movable | 1u, 1um |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 2u, 3u, 4, 4m, 4um |
| `SM_V_cloak_b.fbx` | 10,536 | movable | 5m, 5um |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 1u, 1um, 2um, 3um, 4u, 5, 5u |
| `SM_V_cloak_pale_a.fbx` | 10,536 | movable | 4um |
| `SM_V_cloak_pale_b.fbx` | 10,536 | movable | 4u, 5um |
| `SM_V_cloak_pale_c.fbx` | 10,536 | movable | 5, 5u, 5m |
| `SM_V_cloak_red_a.fbx` | 10,536 | movable | 4um |
| `SM_V_cloak_red_c.fbx` | 10,536 | movable | 4u |
| `SM_V_coin_box_b.fbx` | 2,792 | movable | 1m |
| `SM_V_coin_box_c.fbx` | 2,792 | movable | 1, 3, 3m, 4, 4m |
| `SM_V_cooking_pot_a.fbx` | 496 | movable | 5u, 5um |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 2u, 2um, 3u |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1u, 1um, 3um, 4u, 4um |
| `SM_V_couch_c.fbx` | 2,404 | movable | 5u, 5um |
| `SM_V_couch_long_a.fbx` | 2,404 | movable | 4u |
| `SM_V_couch_long_c.fbx` | 2,404 | movable | 4um |
| `SM_V_couch_s_a.fbx` | 2,404 | movable | 4um, 5u, 5um |
| `SM_V_couch_s_b.fbx` | 2,404 | movable | 4u, 5 |
| `SM_V_cradle_a.fbx` | 2,300 | movable | 1u, 1um |
| `SM_V_cradle_b.fbx` | 2,300 | movable | 2u |
| `SM_V_cradle_c.fbx` | 2,300 | movable | 2um |
| `SM_V_cup_a_a.fbx` | 156 | movable | 2um, 3um |
| `SM_V_cup_a_b.fbx` | 156 | movable | 1u, 2u, 3u |
| `SM_V_cup_a_c.fbx` | 156 | movable | 1um |
| `SM_V_cup_b_a.fbx` | 156 | movable | 1um, 3um |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1u, 2u |
| `SM_V_cup_b_c.fbx` | 156 | movable | 2um, 3u, 5 |
| `SM_V_drawing_board_a.fbx` | 144 | movable | 5m |
| `SM_V_feed_trough_a.fbx` | 716 | movable | 3 |
| `SM_V_feed_trough_c.fbx` | 716 | movable | 2, 2m, 3m |
| `SM_V_firewood_a.fbx` | 384 | movable | 3um |
| `SM_V_firewood_c.fbx` | 384 | movable | 1u, 1um, 2u, 2um, 3u |
| `SM_V_floor_mat_small_a.fbx` | 792 | movable | 1, 2 |
| `SM_V_floor_mat_small_b.fbx` | 792 | movable | 1m, 1um |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 1u, 2m |
| `SM_V_goad_b.fbx` | 266 | movable | 2, 2m |
| `SM_V_hearth_a.fbx` | 514 | movable | 2u, 5u |
| `SM_V_hearth_b.fbx` | 514 | movable | 2um, 4u, 4um |
| `SM_V_hearth_block_1_a.fbx` | 2,420 | movable | 4u, 4um |
| `SM_V_hearth_block_2_c.fbx` | 2,156 | movable | 5u, 5um |
| `SM_V_hearth_c.fbx` | 514 | movable | 1u, 1um, 3u, 3um, 5um |
| `SM_V_jar_a_a.fbx` | 642 | movable | 1u, 1m, 2, 2m, 3, 3u, 3um, 4, 4um |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1um, 4u, 4m, 5um |
| `SM_V_jar_a_c.fbx` | 642 | movable | 1, 3m, 5, 5u, 5m |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 1m, 3, 4, 4u, 5u, 5m |
| `SM_V_jar_b_b.fbx` | 642 | movable | 1um, 2, 3u, 4um |
| `SM_V_jar_b_c.fbx` | 642 | movable | 1u, 2m, 3m, 3um, 4m, 5, 5um |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1, 1u, 3m, 3um, 4m, 5u |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1um, 2, 2m, 3, 4u, 4um, 5, 5m, 5um |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 1m, 3u, 4 |
| `SM_V_juglet_a.fbx` | 418 | movable | 3m, 3um, 4um |
| `SM_V_juglet_b.fbx` | 418 | movable | 3, 3u, 5 |
| `SM_V_juglet_c.fbx` | 418 | movable | 1u, 1um, 2u, 2um, 4u, 5u, 5um |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 2um, 3u |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 1u, 3um |
| `SM_V_kitchen_stone_c.fbx` | 106 | movable | 1um, 2u |
| `SM_V_kitchen_stone_low_b.fbx` | 106 | movable | 2, 2m, 3 |
| `SM_V_kitchen_stone_low_c.fbx` | 106 | movable | 1u, 1um, 3m |
| `SM_V_ladle_a.fbx` | 180 | movable | 2um, 4um, 5um |
| `SM_V_ladle_b.fbx` | 180 | movable | 1u, 2u, 3um, 5u |
| `SM_V_ladle_c.fbx` | 180 | movable | 1um, 3u, 4u |
| `SM_V_lampstand_a.fbx` | 656 | movable | 4um, 5u, 5um |
| `SM_V_lampstand_b.fbx` | 656 | movable | 4u |
| `SM_V_letter_table_a.fbx` | 408 | movable | 4 |
| `SM_V_letter_table_c.fbx` | 408 | movable | 4m |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 2u, 2um |
| `SM_V_loom_weights_b.fbx` | 1,076 | movable | 1u, 1um |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 3u, 3um |
| `SM_V_manger_a.fbx` | 716 | movable | 1, 1m, 2 |
| `SM_V_manger_c.fbx` | 716 | movable | 2m |
| `SM_V_mattock_a.fbx` | 326 | movable | 2 |
| `SM_V_mattock_b.fbx` | 326 | movable | 2m |
| `SM_V_medicine_case_a.fbx` | 1,008 | movable | 5 |
| `SM_V_onions_a.fbx` | 1,266 | movable | 1u, 5 |
| `SM_V_onions_b.fbx` | 1,266 | movable | 2u, 2um, 3u, 3um |
| `SM_V_onions_c.fbx` | 1,266 | movable | 1um |
| `SM_V_patched_mat_b.fbx` | 2,832 | movable | 1, 2m, 3, 3m |
| `SM_V_patched_mat_c.fbx` | 2,832 | movable | 1m, 2 |
| `SM_V_plain_table_a.fbx` | 144 | movable | 4u, 5m |
| `SM_V_plain_table_b.fbx` | 144 | movable | 4um, 5, 5um |
| `SM_V_plain_table_c.fbx` | 144 | movable | 5u |
| `SM_V_plough_b.fbx` | 934 | movable | 2m |
| `SM_V_plough_c.fbx` | 934 | movable | 2 |
| `SM_V_rag_ball_a.fbx` | 704 | movable | 2um |
| `SM_V_rag_ball_b.fbx` | 704 | movable | 2u |
| `SM_V_round_table_b_b.fbx` | 864 | movable | 4u, 4um |
| `SM_V_round_table_b_c.fbx` | 864 | movable | 5u, 5um |
| `SM_V_rubbing_stone_a.fbx` | 586 | movable | 2um |
| `SM_V_rubbing_stone_b.fbx` | 586 | movable | 1u, 1um, 2u, 3u |
| `SM_V_rubbing_stone_c.fbx` | 586 | movable | 3um |
| `SM_V_sack_a.fbx` | 748 | movable | 2u, 2m, 3u, 3um, 4 |
| `SM_V_sack_b.fbx` | 748 | movable | 1, 1m, 1um, 2um |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1, 1u, 2um |
| `SM_V_sack_b_b.fbx` | 748 | movable | 3u, 3um |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1m, 1um, 2, 2u, 2m, 4, 4m |
| `SM_V_sack_c.fbx` | 748 | movable | 1u, 2, 4m |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1u, 3u, 4u, 5u |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1um, 3um, 5um |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2u, 2um, 4um |
| `SM_V_sandals_a.fbx` | 680 | movable | 1um, 2um |
| `SM_V_sandals_b.fbx` | 680 | movable | 1u |
| `SM_V_sandals_c.fbx` | 680 | movable | 2u |
| `SM_V_scroll_basket_a.fbx` | 3,792 | movable | 4, 4m, 5u |
| `SM_V_scroll_basket_c.fbx` | 3,792 | movable | 5um |
| `SM_V_shop_shut_b.fbx` | 332 | movable | 1, 1m, 3 |
| `SM_V_shop_shut_c.fbx` | 332 | movable | 3m |
| `SM_V_shutter_leaf_a.fbx` | 160 | movable | 1m, 3 |
| `SM_V_shutter_leaf_b.fbx` | 160 | movable | 1, 3m |
| `SM_V_shutter_leaf_up_a.fbx` | 160 | movable | 1 |
| `SM_V_shutter_leaf_up_b.fbx` | 160 | movable | 3m |
| `SM_V_shutter_leaf_up_c.fbx` | 160 | movable | 1m, 3 |
| `SM_V_sickle_b.fbx` | 132 | movable | 2 |
| `SM_V_sickle_c.fbx` | 132 | movable | 2m |
| `SM_V_side_table_a.fbx` | 408 | movable | 5 |
| `SM_V_side_table_b.fbx` | 408 | movable | 4um |
| `SM_V_side_table_c.fbx` | 408 | movable | 4u, 5m |
| `SM_V_silver_cup_b.fbx` | 1,240 | movable | 4um |
| `SM_V_silver_cup_c.fbx` | 1,240 | movable | 4u |
| `SM_V_sitting_stone_a.fbx` | 106 | movable | 2u, 2m, 3 |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 1u, 1um, 3u, 3m |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 2, 2um, 3um |
| `SM_V_small_altar_b.fbx` | 1,868 | movable | 4u, 4um |
| `SM_V_small_basket_a.fbx` | 1,682 | movable | 1u, 1um, 2um |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 3, 3m |
| `SM_V_small_basket_c.fbx` | 1,682 | movable | 2u |
| `SM_V_spindle_a.fbx` | 398 | movable | 1u, 1um, 3um |
| `SM_V_spindle_b.fbx` | 398 | movable | 2um |
| `SM_V_spindle_c.fbx` | 398 | movable | 2u, 3u |
| `SM_V_statue_b.fbx` | 12,140 | movable | 4u |
| `SM_V_statue_c.fbx` | 12,140 | movable | 4um |
| `SM_V_stone_bench_s_a.fbx` | 1,304 | movable | 4um, 5u |
| `SM_V_stone_bench_s_b.fbx` | 1,304 | movable | 5, 5m |
| `SM_V_stone_bench_s_c.fbx` | 1,304 | movable | 4u, 5um |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 1u, 1um, 3u, 3m, 3um |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 1, 2um, 3 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 1m, 2u |
| `SM_V_stone_table_b.fbx` | 408 | movable | 4um, 5um |
| `SM_V_stone_table_c.fbx` | 408 | movable | 4u, 5u |
| `SM_V_stool_1_a.fbx` | 120 | movable | 1u, 1m, 1um, 3, 3u, 3m, 3um |
| `SM_V_stool_1_b.fbx` | 120 | movable | 1, 2u |
| `SM_V_stool_1_c.fbx` | 120 | movable | 2um |
| `SM_V_stool_3_b.fbx` | 120 | movable | 4, 4m, 5, 5m |
| `SM_V_stool_3_c.fbx` | 120 | movable | 5u, 5um |
| `SM_V_stool_fine_b.fbx` | 120 | movable | 4m |
| `SM_V_stool_fine_c.fbx` | 120 | movable | 4 |
| `SM_V_straw_heap_a.fbx` | 3,144 | movable | 1m |
| `SM_V_straw_heap_b.fbx` | 3,144 | movable | 1, 2m |
| `SM_V_straw_heap_c.fbx` | 3,144 | movable | 2 |
| `SM_V_straw_heap_low_a.fbx` | 2,144 | movable | 3 |
| `SM_V_straw_heap_low_b.fbx` | 2,144 | movable | 1, 1m, 2, 2m, 3m |
| `SM_V_strongbox_b.fbx` | 528 | movable | 4, 4u, 4m |
| `SM_V_strongbox_c.fbx` | 528 | movable | 4um |
| `SM_V_tether_b.fbx` | 948 | movable | 2m, 3 |
| `SM_V_tether_c.fbx` | 948 | movable | 1, 1m, 2, 3m |
| `SM_V_threshing_sledge_a.fbx` | 6,900 | movable | 2m |
| `SM_V_threshing_sledge_b.fbx` | 7,260 | movable | 2 |
| `SM_V_upright_loom_a.fbx` | 6,108 | movable | 4um |
| `SM_V_upright_loom_c.fbx` | 6,108 | movable | 4u |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 1u |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 1um, 2um, 3u |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 2u, 3um |
| `SM_V_water_trough_a.fbx` | 716 | movable | 4u |
| `SM_V_water_trough_b.fbx` | 716 | movable | 4um |
| `SM_V_window_cloth_2_a.fbx` | 11,120 | static | 1u |
| `SM_V_window_cloth_2_c.fbx` | 11,120 | static | 2u, 3u |
| `SM_V_window_cloth_4_a.fbx` | 11,120 | static | 3um |
| `SM_V_window_cloth_4_b.fbx` | 11,120 | static | 1um |
| `SM_V_window_cloth_4_c.fbx` | 11,120 | static | 2um |
| `SM_V_window_cloth_closed_1_a.fbx` | 10,600 | static | 1u, 2u, 3u |
| `SM_V_window_cloth_closed_2_a.fbx` | 10,600 | static | 3um |
| `SM_V_window_cloth_closed_2_b.fbx` | 10,600 | static | 1um |
| `SM_V_window_cloth_closed_2_c.fbx` | 10,600 | static | 2um |
| `SM_V_window_rod_a.fbx` | 162 | static | 2um |
| `SM_V_window_rod_b.fbx` | 162 | static | 1um, 3u |
| `SM_V_window_rod_c.fbx` | 162 | static | 1u, 2u, 3um |
| `SM_V_winnowing_shovel_a.fbx` | 218 | movable | 2 |
| `SM_V_winnowing_shovel_b.fbx` | 218 | movable | 1 |
| `SM_V_winnowing_shovel_c.fbx` | 218 | movable | 1m, 2m |
| `SM_V_wooden_fork_a.fbx` | 424 | movable | 1 |
| `SM_V_wooden_fork_b.fbx` | 424 | movable | 1m |
| `SM_V_wooden_fork_c.fbx` | 424 | movable | 2, 2m |
| `SM_V_wool_basket_a.fbx` | 2,926 | movable | 1u, 3um |
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 1um, 2u, 2um, 3u, 4u, 4um |
| `SM_V_writing_things_c.fbx` | 1,612 | movable | 4, 4m |
| `SM_V_yoke_a.fbx` | 732 | movable | 2, 2m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `Column_1` | stuccoed stone column; carries a porch beam (in 4u, 4um, 5u, 5um) | 1 UCX |
| `Column_2` | stuccoed stone column; carries a porch beam (in 4u, 4um, 5u, 5um) | 1 UCX |
| `Column_3` | stuccoed stone column; carries a porch beam (in 4u, 4um, 5u, 5um) | 1 UCX |
| `Column_4` | stuccoed stone column; carries a porch beam (in 4u, 4um) | 1 UCX |
| `Column_5` | stuccoed stone column; carries a porch beam (in 4u, 4um) | 1 UCX |
| `Column_6` | stuccoed stone column; carries a porch beam (in 4u, 4um) | 1 UCX |
| `Column_7` | stuccoed stone column; carries a porch beam (in 4u, 4um) | 1 UCX |
| `Column_8` | stuccoed stone column; carries a porch beam (in 4u, 4um) | 1 UCX |
| `DoorCloth_door_east` | rush mat on its rod; no collision, so the player walks through (in 2u, 2um) | none |
| `DoorCloth_door_food` | rush mat on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_guest` | cloth on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_main` | cloth on its rod; no collision, so the player walks through (in 1u, 1um, 2u, 2um, 3u, 3um) | none |
| `DoorCloth_door_room` | rush mat on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_shop` | cloth on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_tools` | rush mat on its rod; no collision, so the player walks through (in 2, 2m) | none |
| `DoorCloth_door_west` | rush mat on its rod; no collision, so the player walks through (in 2u, 2um, 3u, 3um) | none |
| `Floor_andron` | beaten earth (in 4u, 4um) | 3 UCX |
| `Floor_bath` | beaten earth (in 4u, 4um) | 2 UCX |
| `Floor_bed` | beaten earth (in 5u, 5um) | 2 UCX |
| `Floor_cons` | beaten earth (in 5, 5m) | 2 UCX |
| `Floor_dine` | beaten earth (in 5u, 5um) | 2 UCX |
| `Floor_east` | beaten earth (in 2u, 2um) | 2 UCX |
| `Floor_entry` | beaten earth (in 4, 4m, 5, 5m) | 2 UCX |
| `Floor_food` | beaten earth (in 1u, 1um, 3u, 3um) | 2 to 3 UCX |
| `Floor_grain` | beaten earth (in 1, 1m, 2, 2m) | 2 UCX |
| `Floor_guest` | beaten earth (in 1u, 1um, 4u, 4um) | 3 UCX |
| `Floor_hall` | beaten earth (in 4u, 4um, 5u, 5um) | 2 to 3 UCX |
| `Floor_kitchen` | beaten earth (in 4u, 4um, 5u, 5um) | 3 to 4 UCX |
| `Floor_maid` | beaten earth (in 4u, 4um) | 4 UCX |
| `Floor_main` | beaten earth (in 1u, 1um, 2u, 2um, 3u, 3um) | 2 UCX |
| `Floor_med` | beaten earth (in 5, 5m) | 2 UCX |
| `Floor_office` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_oil` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_porch` | beaten earth (in 5u, 5um) | 3 UCX |
| `Floor_porter` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_room` | beaten earth (in 1u, 1um) | 2 UCX |
| `Floor_shop` | beaten earth (in 1, 1m, 3, 3m) | 2 UCX |
| `Floor_slave` | beaten earth (in 5, 5m) | 2 UCX |
| `Floor_slaves` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_stable` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_stall` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_store` | beaten earth (in 4, 4m) | 2 UCX |
| `Floor_theron` | beaten earth (in 4u, 4um) | 3 UCX |
| `Floor_tools` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_walk_e` | beaten earth (in 4u, 4um) | 2 UCX |
| `Floor_walk_n` | beaten earth (in 4u, 4um) | 6 UCX |
| `Floor_walk_s` | beaten earth (in 4u, 4um) | 9 UCX |
| `Floor_walk_w` | beaten earth (in 4u, 4um) | 3 UCX |
| `Floor_west` | beaten earth (in 2u, 2um, 3u, 3um) | 2 UCX |
| `FrontBeams` | the porches' beams on the columns (in 4u, 4um, 5u, 5um) | 1 to 4 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `OuterPlaster` | white lime plaster round the outside, a thin layer in front of the wall (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | none |
| `Roof_andron` | roof andron (in 4u, 4um) | 6 UCX |
| `Roof_bath` | roof bath (in 4u, 4um) | 4 to 5 UCX |
| `Roof_bed` | roof bed (in 5u, 5um) | 4 to 6 UCX |
| `Roof_cons` | roof cons (in 5, 5m) | 7 UCX |
| `Roof_dine` | roof dine (in 5u, 5um) | 5 UCX |
| `Roof_east` | roof east (in 2u, 2um) | 5 UCX |
| `Roof_entry` | roof entry (in 4, 4m, 5, 5m) | 5 UCX |
| `Roof_food` | roof food (in 1u, 1um, 3u, 3um) | 6 to 8 UCX |
| `Roof_grain` | roof grain (in 1, 1m, 2, 2m) | 6 to 7 UCX |
| `Roof_guest` | roof guest (in 1u, 1um, 4u, 4um) | 4 to 8 UCX |
| `Roof_hall` | roof hall (in 4u, 4um, 5u, 5um) | 4 to 5 UCX |
| `Roof_kitchen` | roof kitchen (in 4u, 4um, 5u, 5um) | 5 to 9 UCX |
| `Roof_maid` | roof maid (in 4u, 4um) | 5 to 6 UCX |
| `Roof_main` | roof main (in 1u, 1um, 2u, 2um, 3u, 3um) | 4 to 8 UCX |
| `Roof_med` | roof med (in 5, 5m) | 6 UCX |
| `Roof_office` | roof office (in 4, 4m) | 6 to 7 UCX |
| `Roof_oil` | roof oil (in 3, 3m) | 6 to 7 UCX |
| `Roof_porch` | roof porch (in 5u, 5um) | 6 UCX |
| `Roof_porter` | roof porter (in 4, 4m) | 5 to 6 UCX |
| `Roof_room` | roof room (in 1u, 1um) | 5 to 6 UCX |
| `Roof_shop` | roof shop (in 1, 1m, 3, 3m) | 6 to 7 UCX |
| `Roof_slave` | roof slave (in 5, 5m) | 6 to 7 UCX |
| `Roof_slaves` | roof slaves (in 4, 4m) | 6 to 7 UCX |
| `Roof_stable` | roof stable (in 1, 1m) | 7 UCX |
| `Roof_stall` | roof stall (in 2, 2m) | 7 UCX |
| `Roof_store` | roof store (in 4, 4m) | 6 UCX |
| `Roof_theron` | roof theron (in 4u, 4um) | 5 to 6 UCX |
| `Roof_tools` | roof tools (in 2, 2m) | 5 UCX |
| `Roof_walk_e` | roof walk e (in 4u, 4um) | 4 UCX |
| `Roof_walk_n` | roof walk n (in 4u, 4um) | 7 to 8 UCX |
| `Roof_walk_s` | roof walk s (in 4u, 4um) | 9 to 10 UCX |
| `Roof_walk_w` | roof walk w (in 4u, 4um) | 4 to 5 UCX |
| `Roof_west` | roof west (in 2u, 2um, 3u, 3um) | 5 to 7 UCX |
| `ShutterStops` | the laths the shutters close against, all windows (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | none |
| `Steps` | steps (in 1, 1m, 2, 2m, 3, 3m, 4, 4m, 5, 5m) | 13 to 14 UCX |
| `Tabun` | tabun (in 1u, 1um, 2, 2u, 2m, 2um, 3u, 3um, 4u, 4um, 5u, 5um) | 1 UCX |
| `Thresholds` | thresholds (in all) | 3 to 10 UCX |
| `WallPlaster` | lime plaster on the walls of the better rooms, a thin layer in front of the wall (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | none |
| `Walls_back_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | 5 to 31 UCX |
| `Walls_entry` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 3 UCX |
| `Walls_front_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | 4 to 11 UCX |
| `Walls_guest_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um) | 8 UCX |
| `Walls_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um, 2u, 2um, 3u, 3um) | 31 to 33 UCX |
| `Walls_side_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | 11 to 32 UCX |
| `Walls_stores` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m) | 20 UCX |
| `Walls_street_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 3, 3m) | 18 to 34 UCX |
| `Walls_terrace` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 2, 2m, 3, 3m, 4, 4m, 5, 5m) | 5 to 10 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um, 2, 2u, 2m, 2um, 3, 3u, 3m, 3um, 5u, 5um) | 3 to 7 UCX |
| `WindowBars` | iron bars of all windows (in 4, 4u, 4m, 4um, 5, 5u, 5m, 5um) | 6 to 27 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 2 to 11 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

950 FBX files, 6,461,094 triangles with each file counted once, 318 textures.
