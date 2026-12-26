# Boats and carts of Capernaum: Unreal export

11 boats and 4 carts, made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`python -m vehicles.export`). Do not edit by hand: rebuild instead. What is known and what is a guess: `vehicles/SOURCES.md` there.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-vehicles-2026-12-26>

**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked round and through the exported collision by script. Try `skiff1` and `handcart` first.

**This folder works alone.** Things named `SM_T_...` that the buildings' export also has are the same meshes under the same names, and so are the maps, so a project that has them needs them only once. New maps here: `T_Town_hull_wood`, `hide`, `pitch`, `painted`, `lake_in` and `mask`.

## What is here

| List | What | Length x width x height, as in the first state | States | Most triangles in one state |
|---|---|---|---|---:|
| `fish1.json` | Hanan's patched family boat | 8.4 x 4.8 x 6.2 m | `sail_up`, `rowing`, `beached`, `mast_down`, `swamped`, `overturned` | 96,158 |
| `fish2.json` | Zebedee's well-kept boat | 8.4 x 4.8 x 6.2 m | `sail_up`, `rowing`, `beached`, `mast_down`, `swamped`, `overturned` | 93,594 |
| `fish3.json` | Plain working boat | 8.4 x 4.8 x 6.2 m | `sail_up`, `rowing`, `beached`, `mast_down`, `swamped`, `overturned` | 94,026 |
| `fish4.json` | Old gray boat | 8.4 x 4.8 x 6.2 m | `sail_up`, `rowing`, `beached`, `mast_down`, `swamped`, `overturned` | 94,702 |
| `fish5.json` | Avtalion's boat, with the red strake all of his carry | 8.4 x 4.8 x 6.2 m | `sail_up`, `rowing`, `beached`, `mast_down`, `swamped`, `overturned` | 93,586 |
| `wreck.json` | Malluch's sunken boat | 8.4 x 3.4 x 2.0 m | `sunk` | 35,276 |
| `skiff1.json` | Skiff | 4.7 x 1.6 x 1.0 m | `beached`, `rowing`, `swamped`, `overturned` | 23,188 |
| `skiff2.json` | Old skiff | 4.7 x 1.6 x 1.0 m | `beached`, `rowing`, `swamped`, `overturned` | 23,248 |
| `patrol.json` | Patrol boat | 9.4 x 6.9 x 5.4 m | `rowing`, `sail_up`, `beached` | 82,024 |
| `cargo.json` | Cargo boat | 11.1 x 6.1 x 7.5 m | `sail_up`, `rowing`, `passengers`, `stone`, `animals`, `empty` | 114,904 |
| `smuggler.json` | Smugglers' boat | 6.8 x 1.8 x 0.9 m | `beached`, `rowing`, `empty`, `overturned` | 31,192 |
| `cart.json` | Light cart | 4.0 x 1.9 x 1.1 m | `loaded`, `jars`, `fish`, `family`, `parked`, `no_sides`, `tipped`, `broken_wheel` | 34,464 |
| `oxcart.json` | Ox cart | 5.0 x 1.6 x 1.3 m | `stone`, `harvest`, `timber`, `wicker`, `parked`, `tipped` | 87,752 |
| `handcart.json` | Hand cart | 2.1 x 1.0 x 0.9 m | `pots`, `market`, `builder`, `empty`, `pushed`, `knocked_over` | 25,860 |
| `barrow.json` | Hand barrow | 2.3 x 0.6 x 0.2 m | `stone`, `fish`, `empty`, `carried` | 5,836 |

Widths include oars, sail or yoke where that state has them.

| State | Means |
|---|---|
| `sail_up` | sail set |
| `rowing` | oars out |
| `beached` | pulled up on the shore |
| `mast_down` | mast and sail laid in the boat |
| `swamped` | full of water |
| `overturned` | upside down on land |
| `sunk` | on the lake bed |
| `passengers` | awning up |
| `stone` | cut stone aboard |
| `animals` | straw, trough and hurdle; add your animals |
| `empty` | nothing aboard |
| `loaded` | sacks |
| `jars` | jars in straw |
| `fish` | fish baskets |
| `family` | a family's things |
| `parked` | shafts or pole on the ground |
| `no_sides` | parked, sides off |
| `tipped` | on its side |
| `broken_wheel` | one wheel off and broken |
| `harvest` | sheaves, tall sides |
| `timber` | roof beams |
| `wicker` | wicker body |
| `pots` | Zakkai's pots |
| `market` | market goods |
| `builder` | stone and tools |
| `pushed` | tilted for pushing |
| `knocked_over` | Mission 2: over, its pots spilled |
| `carried` | lifted by two people |

## Putting one together

1. In the craft's list, pick a state under `states`. Each entry names a `part` and where it stands (location in cm, `rotation_ue_deg` as pitch, yaw, roll).
2. `parts` says which `mesh` that part is and which `things` belong to it, such as the jars of a load. A thing's place is given **from its part**, so attach it to the part. A part whose `mesh` is null is only its things.
3. Attach all parts to one actor. To change state, move, add or take away parts.
4. A part named more than once in a state (wheels, oars, pins) is the same mesh used again.

Centimeters, Z up. **Forward is Unreal +X.** Blender (x, y, z) m = Unreal (100x, -100y, 100z). Every mesh's origin is its pivot. Collision is `UCX_<mesh>_NN` in the same file. DirectX normal maps.

`unused_in_states` names parts that are ready but stand in no state: poles, spare wheels, the water masks.

## Boats

- **Origin:** under the keel, amidships. `floats_with_origin_below_water_cm` is how deep that point lies when the boat floats level.
- **Keep the lake out of the boat:** `water_mask` fills the inside of the hull. Use it to hide the water there. Do not draw it. The swamped states have `water_inside` instead.
- **The hull's collision is hollow:** a player can stand, walk and climb in it. From floor to bench to deck is never more than 45 cm. The rail is too high to step over from outside: set the player inside when he boards.
- **Oars** turn about their pin; the blade points along the part's own -Y in Unreal. While they are out, nobody can walk along the benches.
- **The steering oar** turns about its own length (Z) at its lashing.
- **The oar pin** is a part of its own, so it can snap.
- **Sail:** swap `sail_set` and `sheets` for `sail_rolled`. The set sail is one stiff shape, blown forward, with no collision. `mast_down` shows where mast and yard lie.
- **The lamp** on the patrol boat: put the flame at its spout, 11.5 cm forward of the pole and 148 cm above its foot.
- `fish1` to `fish5` share every part except the hull and the sails.

## Carts

- **Wheels** turn about Y through their pivot. The ox cart's `wheels` are one part with the axle, because they turn together.
- **Light cart:** `harness_donkey` is built for a donkey about 1 m high at the back. Fit it to yours. No animals are included.
- **Ox cart:** `yoke` is for two oxen side by side, 84 cm between their necks.
- **Hand cart:** `pushed` is tilted for pushing. `spill` is the straw, jars and shards of Mission 2.
- Sides lift off. Loads are parts of their own, so a cart can be robbed or unloaded one load at a time.

## Materials

The same rule as for the buildings. Import vertex colors with **Replace**:

`Base Color = lerp(BaseColor map, VertexColor.RGB, weight) * VertexColor.A * 2`

| Material | Weight |
|---|---:|
| `M_D3_wood_grey` | 0.45 |
| `M_Town_hide` | 0.85 |
| `M_Town_hull_wood` | 0.82 |
| `M_Town_painted` | 0.9 |
| `M_Town_straw` | 0.5 |
| `M_Village_stick` | 0.55 |
| `M_linen_undyed` | 0.8 |
| `M_produce` | 0.92 |
| `M_wool_home` | 0.8 |

Weight 0 where a material is not listed. The maps are 2048 px and tile. `M_Town_lake_in` is a stand-in for your own water, and `M_Town_mask` is never drawn.

## Parts

| File | What | Triangles | Collision shapes | In |
|---|---|---:|---:|---|
| `SM_Barrow_Body.fbx` | carried by two people; pivot on the ground below its middle | 672 | 7 | barrow |
| `SM_Cargo_Anchor.fbx` | basalt anchor stone with its rope; about 25 kg | 2,544 | 1 | cargo |
| `SM_Cargo_Awning.fbx` | cloth over poles for passengers; lifts off | 2,672 | 4 | cargo |
| `SM_Cargo_Bailer.fbx` | wooden scoop for bailing | 264 | none | cargo |
| `SM_Cargo_BoatHook.fbx` | pole with an iron hook | 286 | none | cargo |
| `SM_Cargo_Hull.fbx` | deep hull with an open hold amidships | 55,496 | 218 | cargo |
| `SM_Cargo_LoadAnimals.fbx` | straw underfoot, a trough and a hurdle; the animals are yours to add | 17,124 | 1 | cargo |
| `SM_Cargo_LoadJars.fbx` | jars of fish sauce and oil, bedded in straw | 12,798 | none | cargo |
| `SM_Cargo_LoadStone.fbx` | cut basalt blocks on bearers | 264 | none | cargo |
| `SM_Cargo_Mast.fbx` | pivot at its foot, on the keel | 1,068 | 1 | cargo |
| `SM_Cargo_Oar.fbx` | pivot where it rests against its pin; blade along +Y | 1,000 | 1 | cargo |
| `SM_Cargo_OarPin.fbx` | wooden pin and rope ring that hold an oar; can snap | 196 | none | cargo |
| `SM_Cargo_Pole.fbx` | mooring and poling pole | 158 | none | cargo |
| `SM_Cargo_Rigging.fbx` | stays and halyard, for the mast standing | 3,024 | none | cargo |
| `SM_Cargo_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | cargo |
| `SM_Cargo_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 17,012 | none | cargo |
| `SM_Cargo_Sheets.fbx` | lines of the set sail | 1,128 | none | cargo |
| `SM_Cargo_SteeringOar.fbx` | pivot at its lashing; turns about its own length (Z) | 1,092 | 1 | cargo |
| `SM_Cargo_WaterMask.fbx` | not to be drawn: the inside of the boat, where the lake must not show | 1,016 | none | cargo |
| `SM_Cart_Body.fbx` | bed, axle and shafts; pivot on the ground under the axle | 3,236 | 11 | cart |
| `SM_Cart_HarnessDonkey.fbx` | breast strap, back pad and belly band for one donkey; pivot on the ground below the back pad; fit it to your donkey | 3,204 | none | cart |
| `SM_Cart_LoadJars.fbx` | jars bedded in straw | 4,750 | none | cart |
| `SM_Cart_Prop.fbx` | a forked stick that holds the shafts level when no animal is in them | 92 | 1 | cart |
| `SM_Cart_SideEnd.fbx` | lifts off; pivot at its foot | 192 | 1 | cart |
| `SM_Cart_SideLeft.fbx` | lifts off; pivot at its foot | 292 | 1 | cart |
| `SM_Cart_Wheel.fbx` | turns about Y | 4,852 | 1 | cart |
| `SM_Cart_WheelBroken.fbx` | a broken wheel: one felloe and three spokes gone, the tire sprung | 4,284 | 1 | cart |
| `SM_Fish1_Hull.fbx` | planked shell with decks, benches and floor boards | 43,092 | 134 | fish1 |
| `SM_Fish1_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | fish1 |
| `SM_Fish1_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 17,276 | none | fish1 |
| `SM_Fish2_Hull.fbx` | planked shell with decks, benches and floor boards | 40,880 | 134 | fish2 |
| `SM_Fish2_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | fish2 |
| `SM_Fish2_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 16,924 | none | fish2 |
| `SM_Fish3_Hull.fbx` | planked shell with decks, benches and floor boards | 41,248 | 134 | fish3 |
| `SM_Fish3_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | fish3 |
| `SM_Fish3_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 16,988 | none | fish3 |
| `SM_Fish4_Hull.fbx` | planked shell with decks, benches and floor boards | 41,844 | 134 | fish4 |
| `SM_Fish4_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | fish4 |
| `SM_Fish4_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 17,068 | none | fish4 |
| `SM_Fish5_Hull.fbx` | planked shell with decks, benches and floor boards | 40,872 | 134 | fish5 |
| `SM_Fish5_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | fish5 |
| `SM_Fish5_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 16,924 | none | fish5 |
| `SM_Fish_Anchor.fbx` | basalt anchor stone with its rope; about 25 kg | 2,544 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_Bailer.fbx` | wooden scoop for bailing | 264 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_BoatHook.fbx` | pole with an iron hook | 268 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_Mast.fbx` | pivot at its foot, on the keel | 1,068 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_Oar.fbx` | pivot where it rests against its pin; blade along +Y | 1,000 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_OarPin.fbx` | wooden pin and rope ring that hold an oar; can snap | 196 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_Rigging.fbx` | stays and halyard, for the mast standing | 2,796 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_Sheets.fbx` | lines of the set sail | 1,128 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_SteeringOar.fbx` | pivot at its lashing; turns about its own length (Z) | 1,092 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_WaterInside.fbx` | water surface inside the swamped boat | 78 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Fish_WaterMask.fbx` | not to be drawn: the inside of the boat, where the lake must not show | 1,016 | none | fish1, fish2, fish3, fish4, fish5 |
| `SM_Handcart_Body.fbx` | bed, axle and handles; pivot on the ground under the axle; pushed or pulled by the handles at the back | 1,300 | 8 | handcart |
| `SM_Handcart_LoadJars.fbx` | jars bedded in straw | 2,422 | none | handcart |
| `SM_Handcart_SideEnd.fbx` | lifts off; pivot at its foot | 192 | 1 | handcart |
| `SM_Handcart_SideLeft.fbx` | lifts off; pivot at its foot | 192 | 1 | handcart |
| `SM_Handcart_Spill.fbx` | Zakkai's load after the cart is knocked over: jars and shards | 1,352 | none | handcart |
| `SM_Handcart_Wheel.fbx` | turns about Y | 1,440 | 1 | handcart |
| `SM_Handcart_WheelBroken.fbx` | a broken wheel: one outer plank split away | 1,204 | 1 | handcart |
| `SM_Oxcart_Body.fbx` | bed and pole; pivot on the ground under the axle | 1,748 | 4 | oxcart |
| `SM_Oxcart_LoadBaskets.fbx` | earth or fruit inside the wicker body | 5,598 | none | oxcart |
| `SM_Oxcart_LoadSheaves.fbx` | harvest: sheaves of wheat or barley | 72,480 | 1 | oxcart |
| `SM_Oxcart_LoadStone.fbx` | cut basalt for a building site | 168 | none | oxcart |
| `SM_Oxcart_LoadTimber.fbx` | roof beams, tied down | 1,344 | 9 | oxcart |
| `SM_Oxcart_Prop.fbx` | a forked post under the pole when the oxen are out | 92 | 1 | oxcart |
| `SM_Oxcart_StakesLow.fbx` | low stake side; lifts out | 1,780 | 1 | oxcart |
| `SM_Oxcart_StakesTall.fbx` | tall stake side for the harvest; lifts out | 4,812 | 1 | oxcart |
| `SM_Oxcart_WheelBroken.fbx` | a broken wheel: one outer plank split away | 1,008 | 1 | oxcart |
| `SM_Oxcart_Wheels.fbx` | both wheels and the axle in one: they turn together about Y, in the wooden bearings | 2,616 | 3 | oxcart |
| `SM_Oxcart_Wicker.fbx` | wicker body, set on the bed for loose loads; lifts off | 7,348 | 4 | oxcart |
| `SM_Oxcart_Yoke.fbx` | neck yoke for two oxen; pivot where the pole's peg goes through | 1,284 | 1 | oxcart |
| `SM_Patrol_Anchor.fbx` | basalt anchor stone with its rope; about 25 kg | 2,544 | 1 | patrol |
| `SM_Patrol_Bailer.fbx` | wooden scoop for bailing | 264 | none | patrol |
| `SM_Patrol_BoatHook.fbx` | pole with an iron hook | 268 | none | patrol |
| `SM_Patrol_BowLamp.fbx` | lamp on a pole; put the flame at the spout, 1.52 m up | 736 | 1 | patrol |
| `SM_Patrol_Hull.fbx` | narrow hull for six oars | 39,012 | 143 | patrol |
| `SM_Patrol_Mast.fbx` | pivot at its foot, on the keel | 1,068 | 1 | patrol |
| `SM_Patrol_Oar.fbx` | pivot where it rests against its pin; blade along +Y | 1,000 | 1 | patrol |
| `SM_Patrol_OarPin.fbx` | wooden pin and rope ring that hold an oar; can snap | 196 | none | patrol |
| `SM_Patrol_Rigging.fbx` | stays and halyard, for the mast standing | 2,796 | none | patrol |
| `SM_Patrol_SailRolled.fbx` | yard with the sail rolled on it; pivot at the middle of the yard | 6,460 | 1 | patrol |
| `SM_Patrol_SailSet.fbx` | yard and sail; pivot at the middle of the yard | 16,924 | none | patrol |
| `SM_Patrol_Sheets.fbx` | lines of the set sail | 1,128 | none | patrol |
| `SM_Patrol_Shields.fbx` | the crew's shields hung outside the rail | 9,280 | 8 | patrol |
| `SM_Patrol_SteeringOar.fbx` | pivot at its lashing; turns about its own length (Z) | 1,092 | 1 | patrol |
| `SM_Patrol_WaterMask.fbx` | not to be drawn: the inside of the boat, where the lake must not show | 1,016 | none | patrol |
| `SM_Skiff1_Hull.fbx` | open boat, no mast | 17,988 | 54 | skiff1 |
| `SM_Skiff2_Hull.fbx` | open boat, no mast | 18,048 | 54 | skiff2 |
| `SM_Skiff_Anchor.fbx` | basalt anchor stone with its rope; about 25 kg | 2,544 | 1 | skiff1, skiff2 |
| `SM_Skiff_Bailer.fbx` | wooden scoop for bailing | 264 | none | skiff1, skiff2 |
| `SM_Skiff_Oar.fbx` | pivot where it rests against its pin; blade along +Y | 1,000 | 1 | skiff1, skiff2 |
| `SM_Skiff_OarPin.fbx` | wooden pin and rope ring that hold an oar; can snap | 196 | none | skiff1, skiff2 |
| `SM_Skiff_Pole.fbx` | mooring and poling pole | 122 | none | skiff1, skiff2 |
| `SM_Skiff_WaterInside.fbx` | water surface inside the swamped boat | 78 | none | skiff1, skiff2 |
| `SM_Skiff_WaterMask.fbx` | not to be drawn: the inside of the boat, where the lake must not show | 1,016 | none | skiff1, skiff2 |
| `SM_Smuggler_Hull.fbx` | flat bottom, tarred black, no mast | 19,152 | 73 | smuggler |
| `SM_Smuggler_Oar.fbx` | pivot where it rests against its pin; blade along +Y | 1,932 | 1 | smuggler |
| `SM_Smuggler_OarPin.fbx` | wooden pin and rope ring that hold an oar; can snap | 196 | none | smuggler |
| `SM_Smuggler_Pole.fbx` | mooring and poling pole | 140 | none | smuggler |
| `SM_Smuggler_WaterMask.fbx` | not to be drawn: the inside of the boat, where the lake must not show | 1,016 | none | smuggler |
| `SM_Wreck_FallenMast.fbx` | the broken length of mast, lying beside the wreck | 62 | 1 | wreck |
| `SM_Wreck_Hull.fbx` | for the lake bed only; not a boat that floats | 35,214 | 116 | wreck |
| `SM_T_basket_figs.fbx` | thing | 3,278 | 1 | handcart |
| `SM_T_block_a.fbx` | thing | 1,240 | 1 | cargo, oxcart |
| `SM_T_block_b.fbx` | thing | 944 | 1 | cargo, oxcart |
| `SM_T_carry_basket.fbx` | thing | 2,554 | 1 | cart, handcart |
| `SM_T_chest.fbx` | thing | 484 | 1 | cart |
| `SM_T_fish_basket_a.fbx` | thing | 2,852 | 1 | fish1, fish2, fish3, fish4, fish5, cart, handcart, barrow |
| `SM_T_fish_basket_b.fbx` | thing | 2,312 | 1 | fish1, fish2, fish3, fish4, fish5, cart, barrow |
| `SM_T_goat_trough.fbx` | thing | 436 | 1 | cargo |
| `SM_T_grape_basket.fbx` | thing | 9,990 | 1 | handcart |
| `SM_T_jar_a.fbx` | thing | 642 | 1 | cargo, smuggler, cart, handcart |
| `SM_T_jar_b.fbx` | thing | 642 | 1 | fish1, fish2, fish3, fish4, fish5, cargo, smuggler, cart, handcart |
| `SM_T_jar_c.fbx` | thing | 642 | 1 | cargo, cart, handcart |
| `SM_T_jug.fbx` | thing | 418 | 1 | cart |
| `SM_T_net_heap.fbx` | thing | 8,050 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_T_net_heap_b.fbx` | thing | 7,990 | 1 | fish1, fish2, fish3, fish4, fish5 |
| `SM_T_roll_blue.fbx` | thing | 932 | 1 | cart |
| `SM_T_roll_nat.fbx` | thing | 1,052 | 1 | cart |
| `SM_T_roll_red.fbx` | thing | 932 | 1 | cart |
| `SM_T_rough_block.fbx` | thing | 1,240 | 1 | handcart, barrow |
| `SM_T_rough_small.fbx` | thing | 824 | 1 | handcart, barrow |
| `SM_T_sack.fbx` | thing | 748 | 1 | cargo, smuggler, cart, oxcart, handcart |
| `SM_T_sack_b.fbx` | thing | 748 | 1 | cargo, smuggler, cart, oxcart |
| `SM_T_sack_big.fbx` | thing | 748 | 1 | cargo, smuggler, cart, oxcart |
| `SM_T_small_basket.fbx` | thing | 1,682 | 1 | handcart |
| `SM_T_straw_heap_low.fbx` | thing | 2,144 | 1 | handcart |

## Totals

128 FBX files, 826,698 triangles with each file counted once, 66 textures.
