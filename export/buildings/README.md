# Buildings of Capernaum and its neighbors: Unreal export

The harbor, wells, ovens, shops, workshops, tombs and field buildings of the "Build these first" list: 35 models, and mirrored versions of 13 of them. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`python -m buildings.export`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-buildings-2026-12-26>

**The three boatyards (`boat1`, `boat2`, `boat3`) and the oar on Zebedee's jetty (`pair`) changed after that zip.** Their boats are now the same as the fishing boats in `export/vehicles`. Get the small zip here and unpack it over this folder: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-boatyards-2026-12-26>

**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked through the exported collision by script, but nobody has opened them in Unreal. Check one building first (`wine1` is a good one).

**This folder works alone.** You do not need the houses' files for it.

## The buildings

| List | Building | What it is | Size on the ground | Triangles: building / things |
|---|---|---|---|---:|
| `harbor.json` | Harbor and quay | quay 44 m long and 5 to 6 m deep, three jetties of 17 to 26 m | 44.2 x 31.8 m | 405,979 / 53,538 |
| `pair.json` | Zebedee's small jetty | two lines of stones with a boat's berth between, 14 m | 7.8 x 14.6 m | 78,562 / 20,892 |
| `synagogue.json` | Synagogue building site, Act 1 | hall 15.2 x 18.3 m outside, walls 1 to 2 m high, with a working yard round it | 21.8 x 23.7 m | 86,230 / 21,438 |
| `well1.json` | Town well | a ring stone on a low round wall, 1.5 m across, with a stone lid. Capernaum | 6.5 x 5.8 m | 36,462 / 3,240 |
| `well2.json` | Road well | a square cap stone on a low wall, closed with a lid. The inn | 7.7 x 6.8 m | 32,655 / 3,506 |
| `well3.json` | Village well | one great ring stone, 1.9 m across, its lid beside it. Magdala, Bethsaida, Hammath | 6.1 x 6.4 m | 35,966 / 2,000 |
| `oven1.json` | Shared oven | one large oven behind a wind wall. Capernaum | 4.1 x 3.1 m | 27,786 / 6,016 |
| `oven2.json` | Two ovens | side by side under a reed roof. Magdala | 5.1 x 4.2 m | 35,911 / 6,064 |
| `oven2_m.json` | Two ovens, mirrored | side by side under a reed roof. Magdala | 5.1 x 4.2 m | 34,565 / 6,064 |
| `oven3.json` | Oven hut | a sunk oven in a small stone hut. Bethsaida, Chorazin | 5.0 x 4.3 m | 111,643 / 3,210 |
| `oven3_m.json` | Oven hut, mirrored | a sunk oven in a small stone hut. Bethsaida, Chorazin | 5.0 x 4.3 m | 108,726 / 3,210 |
| `store.json` | Avtalion's storehouse | walled yard with a storeroom, 12 x 15 m outside | 12.4 x 15.3 m | 780,722 / 23,102 |
| `booth1.json` | Customs booth | a cloth awning, 4 x 3 m, beside the imperial road. Capernaum | 9.0 x 7.1 m | 22,285 / 9,276 |
| `booth2.json` | Shore road booth | a reed shelter against a low wall. Magdala | 6.4 x 3.5 m | 56,574 / 8,560 |
| `boat1.json` | Tobi's boatyard | one hull on props, a stone tool shed 4 x 3 m. Capernaum | 16.0 x 11.7 m | 141,907 / 15,422 |
| `boat2.json` | Old Jarib's boatyard | a new boat half planked and an old one being stripped. Magdala | 16.1 x 11.4 m | 62,454 / 8,870 |
| `boat3.json` | Hothir's boatyard | a small yard with a lean-to on a boulder wall. Bethsaida | 13.1 x 7.4 m | 87,853 / 8,862 |
| `wine1.json` | Gaddiel's wine shop | one room, 4 x 5 m inside, with a bench by the door. Capernaum | 5.7 x 7.3 m | 218,696 / 4,736 |
| `wine2.json` | Hashum's wine shop | an open front closed with boards at night, rough benches. Magdala | 6.8 x 5.8 m | 207,050 / 12,228 |
| `wine3.json` | Village wine shop | a small room with a vine shade in front. Bethsaida, Chorazin | 5.6 x 7.7 m | 174,292 / 2,182 |
| `wine3_m.json` | Village wine shop, mirrored | a small room with a vine shade in front. Bethsaida, Chorazin | 5.5 x 7.7 m | 162,036 / 2,182 |
| `press1.json` | Benjamin's olive press | a roofed press room and its yard, 17 x 15 m outside. Capernaum | 17.4 x 15.3 m | 760,784 / 13,174 |
| `press2.json` | Village olive press | one low room against the hillside, 10 x 6.5 m outside. Chorazin | 10.5 x 9.7 m | 327,957 / 6,322 |
| `press2_m.json` | Village olive press, mirrored | one low room against the hillside, 10 x 6.5 m outside. Chorazin | 10.4 x 9.7 m | 311,681 / 6,964 |
| `kiln1.json` | Zakkai's kiln and yard | an open yard at the edge of town, about 14 x 12 m. Capernaum | 12.4 x 10.7 m | 61,348 / 12,018 |
| `kiln2.json` | Pottery behind a shop | a small walled yard with the kiln in the corner. Magdala | 11.3 x 10.2 m | 213,939 / 6,996 |
| `tannery.json` | Judah's tannery | a walled yard, 17 x 15 m outside, door to the shore road. Capernaum | 17.3 x 15.2 m | 627,837 / 14,478 |
| `post.json` | Roman post | a small walled yard with two rooms, 13 x 11 m outside | 12.9 x 11.0 m | 140,298 / 10,418 |
| `post_m.json` | Roman post, mirrored | a small walled yard with two rooms, 13 x 11 m outside | 12.9 x 11.0 m | 141,521 / 10,418 |
| `bath.json` | Small bathhouse | three rooms in a row and a furnace, 13.5 x 5.5 m | 14.2 x 6.4 m | 112,268 / 32,636 |
| `tomb1.json` | Family tomb | one chamber, six slots | 8.9 x 8.4 m | 29,440 / 690 |
| `tomb1_m.json` | Family tomb, mirrored | one chamber, six slots | 9.0 x 8.5 m | 29,433 / 690 |
| `tomb2.json` | Tomb with a court | a bench round the chamber, four slots | 8.8 x 8.7 m | 13,964 / 690 |
| `tomb2_m.json` | Tomb with a court, mirrored | a bench round the chamber, four slots | 8.8 x 8.7 m | 13,904 / 690 |
| `tomb3.json` | Older tomb, two rooms | a shelf room first, slots added later | 8.5 x 8.5 m | 13,388 / 690 |
| `tomb3_m.json` | Older tomb, two rooms, mirrored | a shelf room first, slots added later | 9.0 x 8.6 m | 13,365 / 690 |
| `camp.json` | Lepers' camp | seven huts of branches and cloth among the rocks, about 24 x 18 m | 23.3 x 16.9 m | 128,050 / 36,742 |
| `floor1.json` | Threshing floor | beaten earth, 12 m across, with a low stone edge | 12.7 x 12.3 m | 115,866 / 13,326 |
| `floor2.json` | Rock threshing floor | level bedrock, half edged with boulders, with a watcher's shelter | 13.4 x 12.6 m | 96,041 / 11,590 |
| `floor2_m.json` | Rock threshing floor, mirrored | level bedrock, half edged with boulders, with a watcher's shelter | 13.4 x 12.6 m | 97,197 / 10,382 |
| `tower1.json` | Square field tower | 4.6 x 4.4 m, store below, steps to a reed shelter on top | 6.0 x 4.9 m | 136,835 / 7,452 |
| `tower1_m.json` | Square field tower, mirrored | 4.6 x 4.4 m, store below, steps to a reed shelter on top | 6.0 x 4.9 m | 146,012 / 7,452 |
| `tower2.json` | Round field tower | 4.8 m across, a ladder to the top | 5.7 x 5.0 m | 98,175 / 5,488 |
| `tower2_m.json` | Round field tower, mirrored | 4.8 m across, a ladder to the top | 5.7 x 5.0 m | 106,251 / 6,130 |
| `fold1.json` | Sheepfold | a rough stone ring, 11 m across, thorns on the wall | 12.6 x 13.0 m | 342,106 / 7,692 |
| `fold1_m.json` | Sheepfold, mirrored | a rough stone ring, 11 m across, thorns on the wall | 12.5 x 13.0 m | 340,706 / 7,692 |
| `fold2.json` | Hillside sheepfold | two pens built against a rock face, with a lambing shelter | 13.3 x 12.2 m | 234,941 / 5,776 |
| `fold2_m.json` | Hillside sheepfold, mirrored | two pens built against a rock face, with a lambing shelter | 13.3 x 12.1 m | 246,345 / 5,776 |

A mirrored building (`_m`) has left and right changed over, and its own stones. Only buildings that stand in more than one place have one.

`buildings.json` lists all of them, the things they share, and the maps of every material.

## Setting a building down

1. Import the FBX files listed under `parts` (shared things are in the folder once).
2. Put every part of category `building` at **0, 0, 0**. They all have the same origin, at ground level, so they fall into place.
3. Put every door and thing at the places in `placements` (location, `rotation_ue_deg` as pitch, yaw, roll, and scale).
4. Group it all and move or turn the group. Do not scale it by -1: use the mirrored version.

Conventions as for the houses: centimeters, Z up, Blender (x, y, z) m = Unreal (100x, -100y, 100z), so **north is -Y and east is +X**; DirectX normal maps; collision as `UCX_<mesh>_NN` in the same file; custom property `physics` = `movable` or `static`.

`covers_ue_cm` is the box a building fills. `places_ue_cm` names useful spots in it (the way in, the counter, the oven...): all of them were reached in the walk test.

## The ground is yours

- There is **no land and no lake** in these files. The plain sand and the water in the pictures were only for the pictures.
- **Holes in the landscape** are plotted for you in witness-terrain: [`output/holes.json`](https://github.com/Mcquacks/witness-terrain/blob/master/output/holes.json) and `output/holes_mask.png`, with the steps in that repository's README ("Holes under the wells"). Put the building exactly where that file says. It holds Capernaum's town well (`well1`) now; `well2` and `well3` are added when their towns are laid out. `kiln1` needs no hole: the ground under its clay pit is dipped in the terrain instead.
- The harbor's quay and jetties and Zebedee's jetty have footings down to about 3.4 m below ground level. Let the lake bed cover their feet.
- The boatyards and the harbor stand on the real shore: set them level with it, and let the land slope away under them.
- Walls start 14 cm under the ground, so small bumps leave no gap.

## Building parts

| Part | What | Collision |
|---|---|---|
| `Stone` | walls and stonework | yes, where the player can meet it |
| `Wood` | beams, posts, lintels, benches | yes, where the player can meet it |
| `Roof` | flat roofs, reed roofs, awnings | yes, where the player can meet it |
| `Fittings` | things fixed in place | yes, where the player can meet it |
| `Ground` | earth floors laid by the builders | yes, where the player can meet it |
| `Liquid` | water, oil or dye standing in basins; use your own liquid material if you like | none |
| `Parapet` | mud parapet round the roof | yes, where the player can meet it |
| `Plaster` | lime plaster on the walls, and the straight parapets, of the Roman post and bath | yes, where the player can meet it |
| `Door_1`, `Door_2` | a door leaf, pivot at its hinge | 1 or more |

The stones of walls keep 20% of the triangles they have in the pictures. The big `Stone` meshes suit Nanite.

## Doors

Built standing as they are in the pictures. To shut an open one, turn it by `hinge.closes_yaw_ue_deg` about its own pivot.

| Building | Door | Built | Turn to shut |
|---|---|---|---:|
| store | `SM_Store_Door_1` | closed | 0° |
| store | `SM_Store_Door_2` | open | 100° |
| store | `SM_Store_Door_3` | open | 95° |
| boat1 | `SM_Boat1_Door_1` | open | 105° |
| wine1 | `SM_Wine1_Door_1` | open | -100° |
| wine3 | `SM_Wine3_Door_1` | open | 100° |
| wine3_m | `SM_Wine3M_Door_1` | open | -100° |
| press1 | `SM_Press1_Door_1` | open | 95° |
| press2 | `SM_Press2_Door_1` | open | 100° |
| press2_m | `SM_Press2M_Door_1` | open | -100° |
| tannery | `SM_Tannery_Door_1` | open | 95° |
| post | `SM_Post_Door_1` | open | 95° |
| post | `SM_Post_Door_2` | open | 95° |
| post_m | `SM_PostM_Door_1` | open | -95° |
| post_m | `SM_PostM_Door_2` | open | -95° |
| bath | `SM_Bath_Door_1` | open | 95° |

The wells' lids (`SM_Well1_Lid_1` and so on) are parts of their own too. `lid.closed_location_ue_cm` in `placements` is where the lid lies when the well is shut.

## For the player

- **Steps** are at most 45 cm high: keep *Max Step Height* at Unreal's default of 45 cm.
- **Doorways** are at least 180 cm high. **The tombs are not:** the player has to crouch (about 105 cm) to get in.
- **The round tower's ladder** (`tower2`, `tower2_m`) needs a climbing volume. Its collision leans with it, but a mesh cannot be climbed by itself.
- **Open edges:** the quay, the jetties and the synagogue's unfinished walls and ramp have no rail, as in life. A fall from the quay ends in the water.
- In `placements`, `blocks_the_player: false` marks small things (cups, lamps, mats). Set those to ignore the player.

## Materials

Every mesh has one vertex colour layer (linear, 0 to 1). Import with *Vertex Color Import Option* = **Replace**. One material rule serves all of them:

`Base Color = lerp(BaseColor map, VertexColor.RGB, weight) * VertexColor.A * 2`

The weight belongs to the material (below; 0 where it is not listed). Alpha is brightness: 0.5 leaves the map as it is. It makes one stone differ from the next, so do not leave it out.

| Material | Weight |
|---|---:|
| `M_D3_wood_grey` | 0.45 |
| `M_Town_grain` | 0.6 |
| `M_Town_hull_wood` | 0.82 |
| `M_Town_liquid` | 1 |
| `M_Town_oil` | 1 |
| `M_Town_straw` | 0.5 |
| `M_Village_stick` | 0.55 |
| `M_flax` | 0.7 |
| `M_leather` | 0.75 |
| `M_linen_undyed` | 0.8 |
| `M_plaster` | 0.45 |
| `M_produce` | 0.92 |
| `M_wool_home` | 0.8 |

The maps are 2048 px and tile; the meshes' UVs already have the right size. Maps not named `T_Town_...` are byte for byte those of the houses' exports, under the same names, so a project that has them needs them only once.

Two-sided material needed for: `SM_T_market_fish_3a81`, `SM_T_shavings`.

## Shared things

| File | Triangles | In |
|---|---:|---|
| `SM_T_adze.fbx` | 236 | boat1, boat2, boat3, tannery |
| `SM_T_basket_figs.fbx` | 3,278 | harbor |
| `SM_T_basket_lentils.fbx` | 3,922 | harbor, camp |
| `SM_T_bed_mat_a.fbx` | 792 | store, camp |
| `SM_T_bed_mat_b.fbx` | 792 | store, camp, floor2_m, tower1, tower1_m, fold1, fold1_m |
| `SM_T_blanket_a.fbx` | 3,328 | store, bath, camp, floor2_m |
| `SM_T_blanket_b.fbx` | 2,496 | camp, floor2, tower1, tower1_m, fold1, fold1_m |
| `SM_T_blanket_c.fbx` | 2,496 | store, bath, camp |
| `SM_T_bow_drill.fbx` | 288 | boat2, boat3 |
| `SM_T_bowl_a.fbx` | 272 | harbor, store, wine1, wine2, wine3, wine3_m, kiln1, post, post_m, tomb2, tomb2_m, tomb3, tomb3_m, camp |
| `SM_T_bowl_b.fbx` | 272 | kiln1 |
| `SM_T_bowl_small.fbx` | 272 | kiln1, tomb1, tomb1_m |
| `SM_T_bowl_wide.fbx` | 272 | oven3, oven3_m, booth2, press1, kiln1, kiln2, tannery, bath, camp |
| `SM_T_broom.fbx` | 1,028 | oven1, oven2, oven2_m, press1 |
| `SM_T_bucket.fbx` | 1,004 | synagogue, store, boat1, boat2, boat3, kiln1, kiln2, tannery, post, post_m |
| `SM_T_carry_basket.fbx` | 2,554 | harbor, synagogue, oven1, oven2, oven2_m, oven3, oven3_m, store, booth1, booth2, boat1, boat2, boat3, wine1, press1, press2, press2_m, kiln1, kiln2, tannery, bath, camp, floor1, floor2, floor2_m, tower1, tower1_m, tower2, tower2_m, fold2, fold2_m |
| `SM_T_chest.fbx` | 484 | store, booth1, booth2, post, post_m |
| `SM_T_chisel.fbx` | 92 | boat2, boat3 |
| `SM_T_chisel_b.fbx` | 92 | boat1, boat2, boat3, tannery |
| `SM_T_cloak.fbx` | 10,536 | wine2, bath, camp |
| `SM_T_cloak_red.fbx` | 10,536 | bath |
| `SM_T_cubit_rod.fbx` | 162 | synagogue |
| `SM_T_cup_a.fbx` | 156 | wine1, wine2, wine3, wine3_m, post, post_m |
| `SM_T_cup_b.fbx` | 156 | wine1, wine2, wine3, wine3_m |
| `SM_T_cut_0_d213.fbx` | 1,172 | synagogue |
| `SM_T_cut_1_d393.fbx` | 1,172 | synagogue |
| `SM_T_cut_2_0e2c.fbx` | 1,172 | synagogue |
| `SM_T_eating_mat.fbx` | 792 | harbor |
| `SM_T_firewood.fbx` | 384 | oven3, oven3_m, boat1, boat2, boat3, press2, press2_m, post, post_m, camp |
| `SM_T_fish_basket_a.fbx` | 2,852 | harbor, pair |
| `SM_T_fish_basket_b.fbx` | 2,312 | harbor |
| `SM_T_frame_saw.fbx` | 1,036 | boat1 |
| `SM_T_goat_trough.fbx` | 436 | fold2, fold2_m |
| `SM_T_grape_basket.fbx` | 9,990 | harbor |
| `SM_T_hank_flax.fbx` | 3,942 | boat1, tannery |
| `SM_T_iron_point.fbx` | 60 | synagogue |
| `SM_T_jar_a.fbx` | 642 | harbor, synagogue, well1, well2, well3, oven2, oven2_m, store, booth2, boat1, boat2, boat3, wine1, wine3, wine3_m, press1, press2, press2_m, kiln1, kiln2, tannery, post, post_m, bath, camp, floor1, tower2, tower2_m |
| `SM_T_jar_b.fbx` | 642 | harbor, well3, oven1, store, press1, press2_m, kiln1, kiln2, camp, floor2, floor2_m, tower1, tower1_m, tower2, tower2_m, fold2, fold2_m |
| `SM_T_jar_c.fbx` | 642 | harbor, synagogue, well1, store, booth2, press1, press2, press2_m, kiln1, kiln2, tannery, post, post_m, bath, camp, tower1, tower1_m, tower2_m |
| `SM_T_jug.fbx` | 418 | harbor, store, booth2, wine1, wine2, wine3, wine3_m, press1, press2, press2_m, kiln1, kiln2, post, post_m, tomb3, tomb3_m, camp |
| `SM_T_juglet.fbx` | 418 | wine1, wine2, wine3, wine3_m, kiln1, tomb1, tomb1_m, tomb2, tomb2_m |
| `SM_T_kneading_trough.fbx` | 436 | oven1 |
| `SM_T_ladle.fbx` | 180 | press1 |
| `SM_T_lamp_new_0884.fbx` | 196 | kiln1 |
| `SM_T_leaning_boards.fbx` | 272 | boat1, wine2 |
| `SM_T_mallet.fbx` | 152 | synagogue, boat1, boat2, boat3, tannery |
| `SM_T_market_fish_3a81.fbx` | 90 | harbor |
| `SM_T_mason_hammer.fbx` | 96 | synagogue |
| `SM_T_mason_square.fbx` | 136 | synagogue |
| `SM_T_mattock.fbx` | 326 | synagogue, kiln2, bath, tower1, tower1_m |
| `SM_T_net_heap.fbx` | 8,050 | harbor, pair |
| `SM_T_net_heap_b.fbx` | 7,990 | harbor, pair |
| `SM_T_oar.fbx` | 236 | pair |
| `SM_T_oil_lamp_b_9122.fbx` | 196 | store |
| `SM_T_onions.fbx` | 1,266 | harbor |
| `SM_T_pannier.fbx` | 2,844 | press1 |
| `SM_T_patched_mat.fbx` | 2,832 | camp, floor2 |
| `SM_T_pot_b.fbx` | 496 | kiln1, kiln2, post, post_m, camp |
| `SM_T_press_frail_7459.fbx` | 792 | press1 |
| `SM_T_roller_wedge.fbx` | 8 | boat1, boat2 |
| `SM_T_rope_coil.fbx` | 1,764 | harbor, pair, synagogue, store, boat1, boat2, boat3, tannery |
| `SM_T_rough_0_ecbb.fbx` | 1,172 | synagogue |
| `SM_T_rough_1_eee6.fbx` | 1,172 | synagogue |
| `SM_T_rough_2_ee39.fbx` | 1,172 | synagogue |
| `SM_T_sack.fbx` | 748 | booth1, press1, floor1 |
| `SM_T_sack_b.fbx` | 748 | harbor, store, booth1, booth2, press1, floor1, floor2, floor2_m |
| `SM_T_sack_big.fbx` | 748 | tannery |
| `SM_T_salt_sack.fbx` | 748 | harbor, tannery |
| `SM_T_sandals.fbx` | 680 | post, post_m, bath |
| `SM_T_shavings.fbx` | 1,654 | boat1, boat2, boat3 |
| `SM_T_sickle.fbx` | 132 | floor2, floor2_m |
| `SM_T_sitting_stone.fbx` | 106 | tower2, tower2_m |
| `SM_T_slab_0070.fbx` | 1,240 | well1 |
| `SM_T_slab_0b20.fbx` | 2,236 | kiln1 |
| `SM_T_slab_495c.fbx` | 1,516 | booth1 |
| `SM_T_slab_6e67.fbx` | 2,680 | booth2 |
| `SM_T_slab_af5a.fbx` | 1,356 | oven1 |
| `SM_T_slab_c7cd.fbx` | 1,804 | store |
| `SM_T_slab_f026.fbx` | 1,840 | oven2, oven2_m |
| `SM_T_small_basket.fbx` | 1,682 | harbor, booth1, boat1, press2, press2_m, kiln1, tannery, camp |
| `SM_T_stall_foot_e9d1.fbx` | 828 | harbor |
| `SM_T_stall_slab_52c5.fbx` | 1,916 | harbor |
| `SM_T_stone_anchor.fbx` | 140 | harbor |
| `SM_T_stone_chips.fbx` | 2,060 | synagogue |
| `SM_T_stone_jug_b_4953.fbx` | 624 | bath |
| `SM_T_stool.fbx` | 120 | synagogue, store, booth2, wine1, wine3, wine3_m, post, post_m |
| `SM_T_straw_heap.fbx` | 3,144 | synagogue |
| `SM_T_straw_heap_low.fbx` | 2,144 | store, post, post_m, fold1, fold1_m, fold2, fold2_m |
| `SM_T_tether.fbx` | 948 | press1 |
| `SM_T_threshing_sledge.fbx` | 7,260 | floor1 |
| `SM_T_trough_0fee.fbx` | 716 | well2 |
| `SM_T_trough_2491.fbx` | 716 | well2 |
| `SM_T_trough_2d0b.fbx` | 716 | well1 |
| `SM_T_trough_6943.fbx` | 716 | well2 |
| `SM_T_trough_8be3.fbx` | 716 | post, post_m |
| `SM_T_trough_92d3.fbx` | 716 | well2 |
| `SM_T_trough_96af.fbx` | 716 | store |
| `SM_T_trough_9b47.fbx` | 716 | fold1, fold1_m |
| `SM_T_trough_a062.fbx` | 716 | press1 |
| `SM_T_trough_ada6.fbx` | 716 | post, post_m |
| `SM_T_trough_b222.fbx` | 716 | well3 |
| `SM_T_water_skin.fbx` | 1,544 | synagogue, store, booth1, post, post_m, camp, floor2, floor2_m, tower2, tower2_m, fold1, fold1_m |
| `SM_T_winnowing_shovel.fbx` | 218 | floor1, floor2, floor2_m |
| `SM_T_wooden_fork.fbx` | 424 | floor1, floor2, floor2_m |
| `SM_T_yoke.fbx` | 732 | floor1 |

## Totals

309 FBX files, 7,963,374 triangles with each file counted once, 120 textures.
