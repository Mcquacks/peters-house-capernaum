# Terraced houses on two levels, type T: Unreal export

Three houses built into a slope 3 m high, and each of them mirrored: shops, stores and stables at the street, the family's yard and rooms above, with stone steps between. Each of these houses is two models, one for each level: `t_1` and `t_1u`. Put both at the same x and y, the upper one higher by `other_level.higher_by_cm` in the manifest (299 cm). Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`build_house.py --village-export t`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-2026-12-27-terraced>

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

- Things painted one by one carry their own colour there instead (`vertex_colour` = `own colour`). Mix it over the BaseColor with this weight: `M_flax` 0.7, `M_leather` 0.75, `M_linen_undyed` 0.8, `M_produce` 0.92, `M_stick` 0.55, `M_wood_grey` 0.45, `M_wool_home` 0.8. Use separate material instances for the two, and import with *Vertex Color Import Option* = **Replace**.
- Tiling maps are 2048 px; one tile is 2 m unless `village.json` > `tile_m` says otherwise. The meshes' UVs already allow for it.

### The same as in the other exports

These maps are byte for byte the ones in the other two folders, under the same names, so an Unreal project that has them needs them only once:

- from Peter's house (`export/textures/`): `bark`, `basalt`, `basalt_worn`, `bronze`, `chalkstone`, `cookware`, `earth`, `floor`, `lead`, `palm_plait`, `palm_rope`, `reed`, `rush_mat`, `terracotta`, `twine`
- from Hanan's house (`export/hanan/textures/`): `clay_tabun`, `flax`, `iron`, `leather`, `linen_undyed`, `mud_joint`, `mud_roof`, `produce`, `sackcloth`, `sacking`, `salt`, `timber_grey`, `wood_grey`, `wool_home`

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
| `SM_V_bed_mat_a.fbx` | 792 | movable | 3um |
| `SM_V_bed_mat_b.fbx` | 792 | movable | 1um, 3u |
| `SM_V_bed_mat_b_a.fbx` | 792 | movable | 3um |
| `SM_V_bed_mat_b_b.fbx` | 792 | movable | 1um |
| `SM_V_bed_mat_b_c.fbx` | 792 | movable | 1u, 2u, 2um, 3u |
| `SM_V_bed_mat_c.fbx` | 792 | movable | 1u, 2u, 2um |
| `SM_V_blanket_a_a.fbx` | 3,328 | movable | 2um |
| `SM_V_blanket_a_b.fbx` | 3,328 | movable | 3u, 3um |
| `SM_V_blanket_a_c.fbx` | 3,328 | movable | 1u, 1um, 2u |
| `SM_V_blanket_b_a.fbx` | 2,496 | movable | 2, 3u |
| `SM_V_blanket_b_b.fbx` | 2,496 | movable | 1um, 2u, 2m, 2um |
| `SM_V_blanket_b_c.fbx` | 2,496 | movable | 1u, 3um |
| `SM_V_blanket_child_b.fbx` | 2,496 | movable | 1u, 2um |
| `SM_V_blanket_child_c.fbx` | 2,496 | movable | 1um, 2u |
| `SM_V_bowl_a_a.fbx` | 272 | movable | 1um, 2um, 3u |
| `SM_V_bowl_a_b.fbx` | 272 | movable | 1u, 2u, 3um |
| `SM_V_bowl_b_a.fbx` | 272 | movable | 3u |
| `SM_V_bowl_b_b.fbx` | 272 | movable | 1um, 2u, 2um |
| `SM_V_bowl_b_c.fbx` | 272 | movable | 1u, 3um |
| `SM_V_bowl_small_b.fbx` | 272 | movable | 1u, 1um, 3 |
| `SM_V_bowl_small_c.fbx` | 272 | movable | 3m |
| `SM_V_bowl_wide_a.fbx` | 272 | movable | 1m, 1um, 3u |
| `SM_V_bowl_wide_b.fbx` | 272 | movable | 2um, 3um |
| `SM_V_bowl_wide_c.fbx` | 272 | movable | 1, 1u, 2u |
| `SM_V_broom_a.fbx` | 1,028 | movable | 2u, 3um |
| `SM_V_broom_b.fbx` | 1,028 | movable | 1u, 2um, 3u |
| `SM_V_broom_c.fbx` | 1,028 | movable | 1um |
| `SM_V_bucket_a.fbx` | 1,004 | movable | 1, 1um, 2, 2m |
| `SM_V_bucket_b.fbx` | 1,004 | movable | 1m, 2u, 2um, 3, 3u, 3m, 3um |
| `SM_V_bucket_c.fbx` | 1,004 | movable | 1u |
| `SM_V_carry_basket_a.fbx` | 2,554 | movable | 2u, 2m |
| `SM_V_carry_basket_b.fbx` | 2,554 | movable | 1u, 1m, 3u, 3m, 3um |
| `SM_V_carry_basket_c.fbx` | 2,554 | movable | 1, 1um, 2, 2um, 3 |
| `SM_V_casserole_a.fbx` | 438 | movable | 1um |
| `SM_V_casserole_b.fbx` | 438 | movable | 1u, 2u, 2um |
| `SM_V_casserole_c.fbx` | 438 | movable | 3u, 3um |
| `SM_V_chest_a.fbx` | 484 | movable | 1u, 3u |
| `SM_V_chest_b.fbx` | 484 | movable | 1um, 3um |
| `SM_V_chest_c.fbx` | 484 | movable | 2u, 2um |
| `SM_V_clay_doll_b.fbx` | 174 | movable | 1u, 1um |
| `SM_V_cloak_a.fbx` | 10,536 | movable | 2u, 3u |
| `SM_V_cloak_c.fbx` | 10,536 | movable | 1u, 1um, 2um, 3um |
| `SM_V_coin_box_b.fbx` | 2,792 | movable | 1m |
| `SM_V_coin_box_c.fbx` | 2,792 | movable | 1, 3, 3m |
| `SM_V_cooking_pot_b.fbx` | 496 | movable | 2u, 2um, 3u |
| `SM_V_cooking_pot_c.fbx` | 496 | movable | 1u, 1um, 3um |
| `SM_V_cradle_a.fbx` | 2,300 | movable | 1u, 1um |
| `SM_V_cradle_b.fbx` | 2,300 | movable | 2u |
| `SM_V_cradle_c.fbx` | 2,300 | movable | 2um |
| `SM_V_cup_a_a.fbx` | 156 | movable | 2um, 3um |
| `SM_V_cup_a_b.fbx` | 156 | movable | 1u, 2u, 3u |
| `SM_V_cup_a_c.fbx` | 156 | movable | 1um |
| `SM_V_cup_b_a.fbx` | 156 | movable | 1um, 3um |
| `SM_V_cup_b_b.fbx` | 156 | movable | 1u, 2u |
| `SM_V_cup_b_c.fbx` | 156 | movable | 2um, 3u |
| `SM_V_feed_trough_a.fbx` | 716 | movable | 3 |
| `SM_V_feed_trough_c.fbx` | 716 | movable | 2, 2m, 3m |
| `SM_V_firewood_a.fbx` | 384 | movable | 3um |
| `SM_V_firewood_c.fbx` | 384 | movable | 1u, 1um, 2u, 2um, 3u |
| `SM_V_floor_mat_small_a.fbx` | 792 | movable | 1, 2 |
| `SM_V_floor_mat_small_b.fbx` | 792 | movable | 1m, 1um |
| `SM_V_floor_mat_small_c.fbx` | 792 | movable | 1u, 2m |
| `SM_V_goad_b.fbx` | 266 | movable | 2, 2m |
| `SM_V_hearth_a.fbx` | 514 | movable | 2u |
| `SM_V_hearth_b.fbx` | 514 | movable | 2um |
| `SM_V_hearth_c.fbx` | 514 | movable | 1u, 1um, 3u, 3um |
| `SM_V_jar_a_a.fbx` | 642 | movable | 1u, 1m, 2, 2m, 3, 3u, 3um |
| `SM_V_jar_a_b.fbx` | 642 | movable | 1um |
| `SM_V_jar_a_c.fbx` | 642 | movable | 1, 3m |
| `SM_V_jar_b_a.fbx` | 642 | movable | 1, 1m, 3 |
| `SM_V_jar_b_b.fbx` | 642 | movable | 1um, 2, 3u |
| `SM_V_jar_b_c.fbx` | 642 | movable | 1u, 2m, 3m, 3um |
| `SM_V_jar_lid_a.fbx` | 140 | movable | 1, 1u, 3m, 3um |
| `SM_V_jar_lid_b.fbx` | 140 | movable | 1um, 2, 2m, 3 |
| `SM_V_jar_lid_c.fbx` | 140 | movable | 1m, 3u |
| `SM_V_juglet_a.fbx` | 418 | movable | 3m, 3um |
| `SM_V_juglet_b.fbx` | 418 | movable | 3, 3u |
| `SM_V_juglet_c.fbx` | 418 | movable | 1u, 1um, 2u, 2um |
| `SM_V_kitchen_stone_a.fbx` | 106 | movable | 2um, 3u |
| `SM_V_kitchen_stone_b.fbx` | 106 | movable | 1u, 3um |
| `SM_V_kitchen_stone_c.fbx` | 106 | movable | 1um, 2u |
| `SM_V_kitchen_stone_low_b.fbx` | 106 | movable | 2, 2m, 3 |
| `SM_V_kitchen_stone_low_c.fbx` | 106 | movable | 1u, 1um, 3m |
| `SM_V_ladle_a.fbx` | 180 | movable | 2um |
| `SM_V_ladle_b.fbx` | 180 | movable | 1u, 2u, 3um |
| `SM_V_ladle_c.fbx` | 180 | movable | 1um, 3u |
| `SM_V_loom_weights_a.fbx` | 1,076 | movable | 2u, 2um |
| `SM_V_loom_weights_b.fbx` | 1,076 | movable | 1u, 1um |
| `SM_V_loom_weights_c.fbx` | 1,076 | movable | 3u, 3um |
| `SM_V_manger_a.fbx` | 716 | movable | 1, 1m, 2 |
| `SM_V_manger_c.fbx` | 716 | movable | 2m |
| `SM_V_mattock_a.fbx` | 326 | movable | 2 |
| `SM_V_mattock_b.fbx` | 326 | movable | 2m |
| `SM_V_onions_a.fbx` | 1,266 | movable | 1u |
| `SM_V_onions_b.fbx` | 1,266 | movable | 2u, 2um, 3u, 3um |
| `SM_V_onions_c.fbx` | 1,266 | movable | 1um |
| `SM_V_patched_mat_b.fbx` | 2,832 | movable | 1, 2m, 3, 3m |
| `SM_V_patched_mat_c.fbx` | 2,832 | movable | 1m, 2 |
| `SM_V_plough_b.fbx` | 934 | movable | 2m |
| `SM_V_plough_c.fbx` | 934 | movable | 2 |
| `SM_V_rag_ball_a.fbx` | 704 | movable | 2um |
| `SM_V_rag_ball_b.fbx` | 704 | movable | 2u |
| `SM_V_rubbing_stone_a.fbx` | 586 | movable | 2um |
| `SM_V_rubbing_stone_b.fbx` | 586 | movable | 1u, 1um, 2u, 3u |
| `SM_V_rubbing_stone_c.fbx` | 586 | movable | 3um |
| `SM_V_sack_a.fbx` | 748 | movable | 2u, 2m, 3u, 3um |
| `SM_V_sack_b.fbx` | 748 | movable | 1, 1m, 1um, 2um |
| `SM_V_sack_b_a.fbx` | 748 | movable | 1, 1u, 2um |
| `SM_V_sack_b_b.fbx` | 748 | movable | 3u, 3um |
| `SM_V_sack_b_c.fbx` | 748 | movable | 1m, 1um, 2, 2u, 2m |
| `SM_V_sack_c.fbx` | 748 | movable | 1u, 2 |
| `SM_V_salt_bowl_a.fbx` | 320 | movable | 1u, 3u |
| `SM_V_salt_bowl_b.fbx` | 320 | movable | 1um, 3um |
| `SM_V_salt_bowl_c.fbx` | 320 | movable | 2u, 2um |
| `SM_V_sandals_a.fbx` | 680 | movable | 1um, 2um |
| `SM_V_sandals_b.fbx` | 680 | movable | 1u |
| `SM_V_sandals_c.fbx` | 680 | movable | 2u |
| `SM_V_shop_shut_b.fbx` | 332 | movable | 1, 1m, 3 |
| `SM_V_shop_shut_c.fbx` | 332 | movable | 3m |
| `SM_V_shutter_leaf_a.fbx` | 160 | movable | 1m, 3 |
| `SM_V_shutter_leaf_b.fbx` | 160 | movable | 1, 3m |
| `SM_V_shutter_leaf_up_a.fbx` | 160 | movable | 1 |
| `SM_V_shutter_leaf_up_b.fbx` | 160 | movable | 3m |
| `SM_V_shutter_leaf_up_c.fbx` | 160 | movable | 1m, 3 |
| `SM_V_sickle_b.fbx` | 132 | movable | 2 |
| `SM_V_sickle_c.fbx` | 132 | movable | 2m |
| `SM_V_sitting_stone_a.fbx` | 106 | movable | 2u, 2m, 3 |
| `SM_V_sitting_stone_b.fbx` | 106 | movable | 1u, 1um, 3u, 3m |
| `SM_V_sitting_stone_c.fbx` | 106 | movable | 2, 2um, 3um |
| `SM_V_small_basket_a.fbx` | 1,682 | movable | 1u, 1um, 2um |
| `SM_V_small_basket_b.fbx` | 1,682 | movable | 3, 3m |
| `SM_V_small_basket_c.fbx` | 1,682 | movable | 2u |
| `SM_V_spindle_a.fbx` | 398 | movable | 1u, 1um, 3um |
| `SM_V_spindle_b.fbx` | 398 | movable | 2um |
| `SM_V_spindle_c.fbx` | 398 | movable | 2u, 3u |
| `SM_V_stone_mug_a.fbx` | 135 | movable | 1u, 1um, 3u, 3m, 3um |
| `SM_V_stone_mug_b.fbx` | 135 | movable | 1, 2um, 3 |
| `SM_V_stone_mug_c.fbx` | 135 | movable | 1m, 2u |
| `SM_V_stool_1_a.fbx` | 120 | movable | 1u, 1m, 1um, 3, 3u, 3m, 3um |
| `SM_V_stool_1_b.fbx` | 120 | movable | 1, 2u |
| `SM_V_stool_1_c.fbx` | 120 | movable | 2um |
| `SM_V_straw_heap_a.fbx` | 3,144 | movable | 1m |
| `SM_V_straw_heap_b.fbx` | 3,144 | movable | 1, 2m |
| `SM_V_straw_heap_c.fbx` | 3,144 | movable | 2 |
| `SM_V_straw_heap_low_a.fbx` | 2,144 | movable | 3 |
| `SM_V_straw_heap_low_b.fbx` | 2,144 | movable | 1, 1m, 2, 2m, 3m |
| `SM_V_tether_b.fbx` | 948 | movable | 2m, 3 |
| `SM_V_tether_c.fbx` | 948 | movable | 1, 1m, 2, 3m |
| `SM_V_threshing_sledge_a.fbx` | 6,900 | movable | 2m |
| `SM_V_threshing_sledge_b.fbx` | 7,260 | movable | 2 |
| `SM_V_water_skin_a.fbx` | 1,544 | movable | 1u |
| `SM_V_water_skin_b.fbx` | 1,544 | movable | 1um, 2um, 3u |
| `SM_V_water_skin_c.fbx` | 1,544 | movable | 2u, 3um |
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
| `SM_V_wool_basket_c.fbx` | 2,926 | movable | 1um, 2u, 2um, 3u |
| `SM_V_yoke_a.fbx` | 732 | movable | 2, 2m |

A letter at the end (a, b, c) is another shape of the same thing.

## Building parts

| Part | What | Collision |
|---|---|---|
| `DoorCloth_door_east` | rush mat on its rod; no collision, so the player walks through (in 2u, 2um) | none |
| `DoorCloth_door_food` | rush mat on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_guest` | cloth on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_main` | cloth on its rod; no collision, so the player walks through (in 1u, 1um, 2u, 2um, 3u, 3um) | none |
| `DoorCloth_door_room` | rush mat on its rod; no collision, so the player walks through (in 1u, 1um) | none |
| `DoorCloth_door_shop` | cloth on its rod; no collision, so the player walks through (in 1, 1m) | none |
| `DoorCloth_door_tools` | rush mat on its rod; no collision, so the player walks through (in 2, 2m) | none |
| `DoorCloth_door_west` | rush mat on its rod; no collision, so the player walks through (in 2u, 2um, 3u, 3um) | none |
| `Floor_east` | beaten earth (in 2u, 2um) | 2 UCX |
| `Floor_food` | beaten earth (in 1u, 1um, 3u, 3um) | 2 to 3 UCX |
| `Floor_grain` | beaten earth (in 1, 1m, 2, 2m) | 2 UCX |
| `Floor_guest` | beaten earth (in 1u, 1um) | 3 UCX |
| `Floor_main` | beaten earth (in 1u, 1um, 2u, 2um, 3u, 3um) | 2 UCX |
| `Floor_oil` | beaten earth (in 3, 3m) | 2 UCX |
| `Floor_room` | beaten earth (in 1u, 1um) | 2 UCX |
| `Floor_shop` | beaten earth (in 1, 1m, 3, 3m) | 2 UCX |
| `Floor_stable` | beaten earth (in 1, 1m) | 2 UCX |
| `Floor_stall` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_tools` | beaten earth (in 2, 2m) | 2 UCX |
| `Floor_west` | beaten earth (in 2u, 2um, 3u, 3um) | 2 UCX |
| `Niche` | the lamp's niche; the wall's collision is open here (in all) | none |
| `Roof_east` | roof east (in 2u, 2um) | 5 UCX |
| `Roof_food` | roof food (in 1u, 1um, 3u, 3um) | 6 to 8 UCX |
| `Roof_grain` | roof grain (in 1, 1m, 2, 2m) | 6 to 7 UCX |
| `Roof_guest` | roof guest (in 1u, 1um) | 7 to 8 UCX |
| `Roof_main` | roof main (in 1u, 1um, 2u, 2um, 3u, 3um) | 4 to 8 UCX |
| `Roof_oil` | roof oil (in 3, 3m) | 6 to 7 UCX |
| `Roof_room` | roof room (in 1u, 1um) | 5 to 6 UCX |
| `Roof_shop` | roof shop (in 1, 1m, 3, 3m) | 6 to 7 UCX |
| `Roof_stable` | roof stable (in 1, 1m) | 7 UCX |
| `Roof_stall` | roof stall (in 2, 2m) | 7 UCX |
| `Roof_tools` | roof tools (in 2, 2m) | 5 UCX |
| `Roof_west` | roof west (in 2u, 2um, 3u, 3um) | 5 to 7 UCX |
| `Steps` | steps (in 1, 1m, 2, 2m, 3, 3m) | 13 UCX |
| `Tabun` | tabun (in 1u, 1um, 2, 2u, 2m, 2um, 3u, 3um) | 1 UCX |
| `Thresholds` | thresholds (in all) | 3 to 6 UCX |
| `Walls_entry` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m) | 3 UCX |
| `Walls_guest_room` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um) | 8 UCX |
| `Walls_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um, 2u, 2um, 3u, 3um) | 31 to 33 UCX |
| `Walls_stores` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 2, 2m) | 20 UCX |
| `Walls_street_rooms` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 3, 3m) | 18 to 34 UCX |
| `Walls_terrace` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1, 1m, 2, 2m, 3, 3m) | 7 to 10 UCX |
| `Walls_yard_walls` | low-poly, own baked maps; soot, salt, damp and mud wash are in the maps (in 1u, 1um, 2, 2u, 2m, 2um, 3, 3u, 3m, 3um) | 3 to 7 UCX |
| `Yard` | beaten earth with a few set stones (in all) | 2 to 11 UCX |

The big static meshes (roofs, steps, yards) suit Nanite. The low-poly walls need not use it.

## Totals

530 FBX files, 2,591,187 triangles with each file counted once, 200 textures.
