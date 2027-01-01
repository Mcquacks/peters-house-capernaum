# The lake's other buildings: Unreal export

Everything on the plan's Buildings tab that came after the first 15: harbors, springs, farms, workshops, markets, inns, synagogues, ritual baths, Greek and Roman buildings, Gamla, Arbel village, ruins, hidden places and small pieces. 162 models, and mirrored versions of 17 of them. Made by the scripts in <https://github.com/Mcquacks/peters-house-capernaum> (`BUILDING_SET=rest python -m buildings.export`). Do not edit by hand: rebuild instead.

The finished files are here: <https://github.com/Mcquacks/peters-house-capernaum/releases/tag/export-lake-buildings-2027-01-01>

**Not yet tested in Unreal.** Every file was read back into Blender and compared, and a player-sized shape was walked through the exported collision by script, but nobody has opened them in Unreal. Check one building first (`inn2` is a good one).

**This folder works alone.** Things and textures that the first buildings also use have the same names here, so a project that has them needs them only once.

## Where they stand

The positions are plotted for you in [witness-terrain](https://github.com/Mcquacks/witness-terrain), in `output/towns/*.json`: each building's model, place, turn and ground height. The ground there is shaped to fit.

## The buildings

| List | Building | What it is | Size on the ground | Triangles: building / things |
|---|---|---|---|---:|
| `cistern1.json` | Village cistern | a stone mouth over a bell-shaped pit, fed by rain. Chorazin | 7.8 x 4.3 m | 37,445 / 2,716 |
| `cistern2.json` | House cistern | a flat slab with a hole, under a courtyard. Hippos | 1.6 x 4.9 m | 30,747 / 4,930 |
| `cistern2_m.json` | House cistern, mirrored | a flat slab with a hole, under a courtyard. Hippos | 1.6 x 4.9 m | 32,904 / 4,930 |
| `spring1.json` | Spring basin | rock behind, a low wall round a pool of 3 x 2 m. Tabgha | 9.2 x 7.7 m | 17,792 / 2,716 |
| `spring2.json` | Round spring | a rounded pool under a rough wall, no rock. The Gennesaret plain | 7.5 x 7.9 m | 24,774 / 1,358 |
| `hotpools.json` | Hot pools of Hammath | three stone-edged pools in the open and a plain hall, 15.6 x 10.6 m | 15.6 x 19.6 m | 197,788 / 18,250 |
| `dam.json` | Farm dam | a bank of earth faced with stone, 15 m long and 2 m high, with a wooden gate. It can be broken | 20.1 x 13.0 m | 57,146 / 2,880 |
| `jetty4.json` | Wooden jetty | planks on posts, 2.2 m wide and 16 m long. Bethsaida | 2.8 x 17.6 m | 8,388 / 14,978 |
| `jetty5.json` | City jetty | dressed blocks laid end-on, straight, 3 x 18 m. Tiberias, two of them | 10.0 x 21.0 m | 60,621 / 6,350 |
| `jetty6.json` | Harbor jetty of Hippos | squared basalt with an elbow at the end, 3.2 m wide, 20 m long | 14.0 x 22.4 m | 82,014 / 14,498 |
| `quay1.json` | Quay of Magdala, plain piece | 15 m long; ten pieces make the 150 m quay | 15.0 x 8.4 m | 49,324 / 12,594 |
| `quay2.json` | Quay piece with steps | a flight 4 m wide | 15.0 x 9.4 m | 52,019 / 3,902 |
| `quay3.json` | Quay piece with a slipway | for hauling boats out, 5 m wide | 15.0 x 12.6 m | 59,260 / 13,222 |
| `mole1.json` | Breakwater of Magdala | loose boulders in a curve, 40 m long | 37.0 x 14.8 m | 7,936 / 0 |
| `mole2.json` | Breakwater of Hippos | straighter, with a hooked end, 45 m long | 20.8 x 40.6 m | 10,088 / 0 |
| `nets1.json` | Net yard | six racks and a dye vat behind a low wall. Capernaum | 13.5 x 9.2 m | 73,296 / 10,842 |
| `nets2.json` | Net yard on the beach | bent racks round a shade roof, a wooden dye tub. Bethsaida | 10.6 x 8.8 m | 34,840 / 25,476 |
| `nets3.json` | Beach racks | three to scatter on every fishing beach | 10.8 x 2.3 m | 12,048 / 10,902 |
| `fishyard.json` | Fish-drying yard | five long racks and a lean-to where two men sleep. Bethsaida landing | 14.7 x 11.6 m | 88,380 / 22,778 |
| `saltworks.json` | Salt works yard | nine stone vats, brine pans and racks. Magdala, the south end | 21.6 x 18.7 m | 440,537 / 10,283 |
| `shed1.json` | Salt shed, jars | 15 x 6 m, the finished fish in jars | 15.3 x 6.9 m | 392,724 / 8,814 |
| `shed2.json` | Salt shed, salt | loose salt and sacks | 15.4 x 6.9 m | 436,440 / 3,745 |
| `shed3.json` | Salt shed, workroom | tables for gutting and packing | 15.3 x 6.9 m | 405,958 / 7,994 |
| `fishtank.json` | Fish tank | a plastered pool of 5 x 3 m fed by a channel. The east shore | 11.0 x 6.1 m | 16,266 / 12,584 |
| `harbortower.json` | Harbor watchtower | squared basalt, 6 x 6 m and 10.5 m high, stairs inside. Magdala | 6.2 x 6.2 m | 259,410 / 1,564 |
| `netstore.json` | Net and rope store | one crowded room, 5.6 x 6.6 m outside. Bethsaida landing | 5.9 x 6.8 m | 214,480 / 42,730 |
| `cove.json` | Smugglers' cove | a dry cave 6 m deep above a pebble beach. Below Hippos | 15.9 x 14.5 m | 18,661 / 6,604 |
| `cove_m.json` | Smugglers' cove, mirrored | a dry cave 6 m deep above a pebble beach. Below Hippos | 15.8 x 14.6 m | 18,635 / 6,604 |
| `wine_a.json` | Winepress | a treading floor and one vat cut in flat rock | 8.4 x 7.5 m | 13,959 / 8,400 |
| `wine_a_m.json` | Winepress, mirrored | a treading floor and one vat cut in flat rock | 8.4 x 7.5 m | 13,959 / 11,678 |
| `wine_b.json` | Shaded winepress | a branch roof, a small vat that catches skins, then a deep one. Gaham's, Bethsaida | 7.6 x 8.5 m | 24,795 / 10,632 |
| `wine_b_m.json` | Shaded winepress, mirrored | a branch roof, a small vat that catches skins, then a deep one. Gaham's, Bethsaida | 7.6 x 8.5 m | 24,795 / 10,632 |
| `wine_c.json` | Old round winepress | a rounded floor worn smooth, one round vat | 7.8 x 8.1 m | 19,000 / 10,632 |
| `wine_c_m.json` | Old round winepress, mirrored | a rounded floor worn smooth, one round vat | 7.8 x 8.1 m | 18,821 / 10,632 |
| `wine_ruin.json` | Ruined winepress | cracked and overgrown, with a cistern under the floor. The Chorazin road | 9.7 x 8.1 m | 10,816 / 0 |
| `fieldhut1.json` | Field hut | four poles and a roof of branches, 2 x 2 m | 2.9 x 3.1 m | 5,292 / 9,196 |
| `fieldhut1_m.json` | Field hut, mirrored | four poles and a roof of branches, 2 x 2 m | 2.9 x 3.1 m | 5,292 / 7,156 |
| `fieldhut2.json` | Raised hut | a sleeping deck 1.5 m up, with a ladder, for the watchman | 3.4 x 3.8 m | 7,564 / 2,602 |
| `fieldhut2_m.json` | Raised hut, mirrored | a sleeping deck 1.5 m up, with a ladder, for the watchman | 3.4 x 3.8 m | 7,564 / 2,602 |
| `pen1.json` | Woven pen | branches woven between stakes, 6 x 8 m. Goats | 8.6 x 7.0 m | 33,886 / 4,184 |
| `pen1_m.json` | Woven pen, mirrored | branches woven between stakes, 6 x 8 m. Goats | 8.6 x 7.0 m | 33,886 / 4,184 |
| `pen2.json` | Stone pen | a low dry wall with a corner shelter. Donkeys, the toll post, inns | 9.3 x 7.1 m | 93,645 / 5,990 |
| `pen2_m.json` | Stone pen, mirrored | a low dry wall with a corner shelter. Donkeys, the toll post, inns | 9.3 x 7.1 m | 89,886 / 5,990 |
| `pen3.json` | Goat pen by a house | two small pens that share a wall | 9.2 x 6.8 m | 90,556 / 4,304 |
| `pen3_m.json` | Goat pen by a house, mirrored | two small pens that share a wall | 9.2 x 6.8 m | 86,588 / 4,304 |
| `grain1.json` | Grain store | thick walls, a raised floor, two bins and jars. Capernaum, Magdala | 9.1 x 7.1 m | 291,103 / 4,652 |
| `grain2.json` | City grain store | the same room built straight, three bins and sacks. Tiberias, Hippos | 8.8 x 7.0 m | 73,218 / 5,400 |
| `dove1.json` | Dovecote tower | round, 4.2 m across and 5 m high, rows of nest holes inside | 4.2 x 4.3 m | 170,871 / 3,014 |
| `dove1_m.json` | Dovecote tower, mirrored | round, 4.2 m across and 5 m high, rows of nest holes inside | 4.2 x 4.3 m | 168,812 / 3,014 |
| `dove2.json` | Dovecote cave | square nest holes cut in the walls of a cave | 9.6 x 7.9 m | 15,357 / 11,478 |
| `bakery1.json` | Bakery | a shop in front, a donkey mill and oven behind, 9 x 12 m. Tiberias | 8.6 x 12.8 m | 107,185 / 8,156 |
| `bakery2.json` | Small bakery | a hand mill worked by a lever, two ovens, 7 x 9 m. Hippos | 6.8 x 9.4 m | 81,616 / 8,878 |
| `smithy1.json` | Smithy | one open-fronted room, 6.6 x 5.8 m. Magdala, Gamla | 6.8 x 6.4 m | 181,245 / 4,994 |
| `smithy2.json` | Small smithy | 5 x 4.8 m, the hearth on the other side. Capernaum | 5.4 x 5.3 m | 140,416 / 4,994 |
| `smithy3.json` | City smithy | squared stone, straight. Hippos | 6.6 x 6.3 m | 47,509 / 4,994 |
| `dye1.json` | Dye works | a walled yard with eight vats and drying lines, 12 x 11 m. Tiberias | 11.8 x 11.0 m | 115,372 / 25,282 |
| `dye2.json` | Small dye yard | a narrow yard off a lane, 7 x 10 m. Tiberias | 7.0 x 9.8 m | 64,917 / 20,724 |
| `laundry1.json` | Laundry | four treading tubs, three basins and drying lines, 11 x 9 m. Tiberias | 10.8 x 9.2 m | 94,139 / 21,940 |
| `laundry2.json` | Laundry of Hippos | three tubs, the same basins | 10.8 x 9.2 m | 93,326 / 20,104 |
| `rope1.json` | Rope walk | 25 m along a wall, with a shade. Capernaum | 26.7 x 3.9 m | 88,994 / 21,654 |
| `rope2.json` | Rope walk of Hippos | the same length, a straight wall and no shade | 26.5 x 3.8 m | 39,352 / 21,654 |
| `glass.json` | Glass workshop | a shop, and two small furnaces in a yard behind, 7 x 11 m. Magdala | 7.1 x 11.2 m | 337,564 / 14,202 |
| `quarry1.json` | Basalt quarry and yard | a stepped face 25 m long, half-cut blocks, a sledge. Chorazin | 25.5 x 14.3 m | 15,148 / 21,008 |
| `quarry2.json` | Limestone quarry | pale rock with square channels round the blocks. Near Tiberias | 25.5 x 14.4 m | 16,919 / 6,740 |
| `limekiln.json` | Lime kiln | a stone-lined pit, 3 m across, in a slope. Outside Tiberias | 9.4 x 9.9 m | 69,476 / 3,196 |
| `cupcave.json` | Stone cup workshop | a cave cut in white chalk, full of cores. The road to Sepphoris | 13.3 x 12.5 m | 32,122 / 3,054 |
| `shop1.json` | Cloth shop | one room, 3.5 x 4.6 m, for rows. Magdala | 4.2 x 5.6 m | 153,194 / 12,910 |
| `shop1_m.json` | Cloth shop, mirrored | one room, 3.5 x 4.6 m, for rows. Magdala | 4.2 x 5.6 m | 158,512 / 12,910 |
| `shop2.json` | Pot shop | shelves and floor full of pots. Magdala | 4.2 x 5.5 m | 151,476 / 4,346 |
| `shop2_m.json` | Pot shop, mirrored | shelves and floor full of pots. Magdala | 4.2 x 5.5 m | 148,601 / 4,346 |
| `shop3.json` | Food shop | a stone counter with jars set in it. Tiberias, Hippos | 4.0 x 5.6 m | 39,712 / 1,950 |
| `shop3_m.json` | Food shop, mirrored | a stone counter with jars set in it. Tiberias, Hippos | 4.0 x 5.6 m | 40,285 / 1,950 |
| `shop4.json` | Craft shop | a workbench by the door, tools on the wall. Tiberias, Hippos | 4.0 x 5.6 m | 34,871 / 10,034 |
| `shop4_m.json` | Craft shop, mirrored | a workbench by the door, tools on the wall. Tiberias, Hippos | 4.0 x 5.6 m | 34,642 / 10,034 |
| `shop5.json` | Shut shop | empty, for rent or closed for the Sabbath | 4.2 x 5.5 m | 145,948 / 2,178 |
| `shop5_m.json` | Shut shop, mirrored | empty, for rent or closed for the Sabbath | 4.2 x 5.5 m | 143,138 / 2,178 |
| `market1.json` | Market square of Magdala | paved, 45 x 35 m, stalls in rows. The shop rows stand round it | 44.6 x 34.6 m | 115,393 / 37,474 |
| `market2.json` | Market square of Tiberias | basalt paving and a covered walk along one side, 30 x 22 m | 29.6 x 21.6 m | 126,678 / 17,076 |
| `market3.json` | Market square of Hippos | 25 x 13 m, as much as was dug of the later square | 24.6 x 13.6 m | 96,426 / 23,610 |
| `market4.json` | Earth market | stalls round a trodden open space, no paving. Capernaum, villages | 15.5 x 8.9 m | 17,086 / 33,028 |
| `inn1.json` | Inn on the Tiberias road | 22 x 26 m round a yard on two levels, as on the Inns tab | 23.1 x 27.1 m | 925,995 / 37,010 |
| `inn2.json` | City inn | a cart gate, a wine counter on the street, guest rooms on an upper floor, 16 x 18 m. Tiberias | 16.4 x 18.8 m | 490,623 / 23,100 |
| `inn3.json` | Caravan inn | the largest yard, for a dozen camels, with locked stores, 28 x 26 m. Hippos | 28.9 x 26.2 m | 471,806 / 52,684 |
| `wine4.json` | Wine shop of Hippos | a counter on the street and a gambling room behind, 6 x 9.5 m | 5.9 x 10.7 m | 83,917 / 2,824 |
| `synhall.json` | Synagogue of Capernaum, finished | 15 x 18 m, ten columns, heart-shaped at the corners. From Act 2 | 18.4 x 20.9 m | 451,504 / 762 |
| `syn2.json` | First synagogue of Magdala | 11 x 11 m, painted walls, mosaic edge, a carved stone in the middle | 12.1 x 16.2 m | 396,924 / 1,322 |
| `syn3.json` | Second synagogue of Magdala | 10 x 10 m, white and colored plaster, a side room with a shelf for scrolls | 14.0 x 11.3 m | 310,061 / 1,768 |
| `syn4.json` | Synagogue of Arbel village | 11 x 13 m, fluted columns, plastered walls, two side rooms with benches | 16.8 x 14.4 m | 474,960 / 1,126 |
| `syn5.json` | Small synagogue | 9 x 9 m, one row of white stone benches, two pillars, after Tel Rekhesh. Bethsaida | 9.3 x 9.9 m | 400,604 / 642 |
| `syn6.json` | Great prayer house of Tiberias | 20 x 30 m, two rows of tall columns, a gallery of benches, a porch of six columns | 21.2 x 35.5 m | 567,160 / 762 |
| `mikveh1.json` | Ritual bath | 3 x 4 m and 2 m deep, seven steps, filled by ground water. Magdala | 4.6 x 6.3 m | 168,828 / 2,496 |
| `mikveh2.json` | Ritual bath with a divider | a changing bench beside it. Magdala | 5.8 x 6.5 m | 193,132 / 5,672 |
| `mikveh3.json` | Open ritual bath | smaller, unroofed, fed by rain. Chorazin | 6.6 x 5.7 m | 13,579 / 2,496 |
| `mikveh4.json` | Ritual bath of Gamla | 4.5 x 4 m, beside the synagogue | 7.4 x 6.2 m | 17,961 / 680 |
| `mikveh5.json` | Dry ritual bath | cracked, half full of earth. The empty quarter of Gamla | 5.3 x 5.0 m | 11,903 / 0 |
| `graves1.json` | Poor people's graves | low mounds edged with fieldstones | 8.2 x 9.5 m | 9,840 / 0 |
| `graves2.json` | Village graves | one short row, with a few small ones | 7.7 x 3.5 m | 10,200 / 0 |
| `oldtombs.json` | Old graves of Tiberias | three broken tombs among building rubble; mirrored for six | 17.2 x 11.1 m | 25,766 / 9,208 |
| `oldtombs_m.json` | Old graves of Tiberias, mirrored | three broken tombs among building rubble; mirrored for six | 17.2 x 11.1 m | 24,596 / 9,208 |
| `philip.json` | Philip's tomb | a cut rock front 9 m wide with two columns and a plain door. Bethsaida | 12.7 x 12.4 m | 19,748 / 3,434 |
| `temple1.json` | Greek temple of Hippos | 12 x 20 m on a stepped base, four columns in front, an altar, a walled court of 24 x 36 m | 24.0 x 36.3 m | 535,821 / 1,026 |
| `temple3.json` | Temple to the emperor's family, being built | 20 x 6 m, porch, two rooms and a back porch. Bethsaida, Act 1 | 21.9 x 10.0 m | 60,563 / 18,090 |
| `temple2.json` | Temple to the emperor's family, open | 20 x 6 m, porch, two rooms and a back porch. Bethsaida, from AD 30 | 21.2 x 9.0 m | 191,842 / 914 |
| `shrine1.json` | Shrine by the stair | a niche in a small pillar, a shelf for gifts. Hippos | 1.0 x 1.1 m | 1,936 / 428 |
| `shrine2.json` | Altar at the gate | a waist-high block with a hollow for the fire. Hippos | 1.1 x 1.0 m | 584 / 690 |
| `shrine3.json` | Harbor shrine | a little temple front on a base, a carved figure inside. Hippos | 1.5 x 1.2 m | 8,414 / 914 |
| `toll.json` | Toll post | a mud-brick hut, 5 x 4 m, with a bar across the road and a pen. The Jordan crossing | 16.0 x 10.3 m | 102,391 / 8,134 |
| `gate1.json` | South gate of Tiberias | two round towers, 7 m across, a 3.6 m passage and a paved square behind | 21.2 x 23.2 m | 322,647 / 4,270 |
| `gate2.json` | East gate of Hippos | a passage of 3.2 m, one round tower of 8 m and one square one, after the dig | 16.6 x 18.2 m | 295,608 / 1,978 |
| `jail.json` | Jail | three cells of 2 x 3 m behind a guard's room, beside the south gate. Tiberias | 8.2 x 8.7 m | 87,529 / 5,836 |
| `barracks.json` | Barracks | six rooms for eight men each round a yard, 25 x 15 m. Tiberias | 25.2 x 15.5 m | 397,491 / 8,378 |
| `bank.json` | Bank and archive | a hall with two columns, a barred strongroom and shelves of scrolls, 12 x 15 m. Tiberias | 13.0 x 18.0 m | 220,970 / 5,432 |
| `baths.json` | Bathhouse of Tiberias | the full set of rooms, 24 x 17 m, with an exercise yard | 24.2 x 17.5 m | 439,939 / 15,952 |
| `palace.json` | Palace of Antipas | 60 x 40 m on two terraces, a columned court, a great hall, and a garden toward the lake. Tiberias | 60.5 x 40.9 m | 1,451,237 / 3,582 |
| `stadium1.json` | Stadium, straight piece | 20 m long, a track 13 m wide, six rows of seats on both sides; five pieces make the length | 20.0 x 22.4 m | 82,696 / 0 |
| `stadium2.json` | Stadium, round end | the seats turn in a half circle | 11.2 x 22.4 m | 71,306 / 0 |
| `stadium3.json` | Stadium, starting end | an open end with a stone starting line and two piers | 8.0 x 21.2 m | 10,024 / 0 |
| `theater.json` | Theater of Tiberias | 30 m across, half the size of the first real one, two blocks of seats against the hill | 32.2 x 24.8 m | 281,729 / 0 |
| `gym.json` | Gymnasium of Hippos | a walled court 25 m square with columns all round, rooms on the north side | 25.2 x 25.7 m | 393,253 / 14,160 |
| `crosses.json` | Hill of the crucified | a bare hilltop with standing posts. The Tiberias road | 12.9 x 7.3 m | 5,122 / 1,764 |
| `bandits.json` | Bandit camp | three tents and a lookout rock round a hidden fire. The hills above Chorazin | 14.5 x 13.1 m | 15,126 / 30,638 |
| `caves.json` | Rebel caves | five linked caves in the cliff: living room, stores, sleeping places, a cistern and a ritual bath. Arbel | 36.2 x 20.4 m | 43,772 / 31,142 |
| `armory.json` | The hidden armory | a deep cave with racks of weapons, and a flooded cistern as the way out | 19.8 x 18.9 m | 32,923 / 15,522 |
| `mound1.json` | Ruin mound | stubs of walls and three standing stones. Tel Kinrot | 16.7 x 13.0 m | 96,644 / 0 |
| `mound2.json` | Great ruin mound | the foot of a very old round building and a paved street. Tel Bet Yerah | 16.7 x 13.0 m | 107,749 / 0 |
| `oldgate.json` | Old gate of Bethsaida | four chambers of a gate 750 years older than the story, 35 x 17 m, half carried off | 37.0 x 26.4 m | 777,160 / 9,208 |
| `gsyn.json` | Synagogue of Gamla | 25.5 x 17 m, stepped benches all round, columns heart-shaped at the corners, a study room | 26.1 x 18.2 m | 729,151 / 1,330 |
| `ghall.json` | Public hall of Gamla | 16 x 15 m, three aisles divided by pillars and arches | 16.5 x 15.5 m | 356,898 / 1,294 |
| `press3.json` | Large olive press of Gamla | 11 x 5.5 m, a crusher and two beams, a roof on stone arches | 11.4 x 6.7 m | 158,213 / 4,480 |
| `press4.json` | Small olive press of Gamla | one crusher and one beam, 8 x 5.5 m | 8.4 x 6.6 m | 229,517 / 4,018 |
| `press5.json` | Dead olive press | roof gone, beam broken, walls half fallen, 8 x 5.5 m. The empty quarter | 8.4 x 6.9 m | 268,824 / 508 |
| `flour.json` | Flour mill of Gamla | 8 x 7 m, a donkey mill and two lever mills, a storage cave behind | 9.8 x 13.1 m | 268,787 / 11,572 |
| `gtower.json` | Round tower of Gamla | 8.5 m across, 10 m high, basalt, a stair inside | 8.7 x 8.6 m | 257,746 / 2,152 |
| `gsquare.json` | Square of Gamla | paved, 14 x 7 m, on a built terrace | 15.1 x 8.0 m | 39,562 / 8,102 |
| `empty1.json` | Empty house 1 | roofless, 7.5 x 7 m. The empty quarter of Gamla | 8.8 x 8.9 m | 318,378 / 0 |
| `empty2.json` | Empty house 2 | roofless, 7.5 x 7 m. The empty quarter of Gamla | 8.5 x 8.8 m | 302,721 / 0 |
| `empty3.json` | Empty house 3 | roofless, 7.5 x 7 m. The empty quarter of Gamla | 9.3 x 8.3 m | 199,105 / 0 |
| `empty4.json` | Empty house 4 | roofless, 7.5 x 7 m. The empty quarter of Gamla | 9.1 x 8.6 m | 319,248 / 2,144 |
| `gspring.json` | Spring pool of Gamla | a stone-lined pool under the hill with steps down | 8.5 x 6.6 m | 37,686 / 1,284 |
| `dolmen1.json` | Dolmen | two uprights and a capstone, 1.8 m high. Near Gamla, thousands of years old | 4.7 x 4.1 m | 4,333 / 0 |
| `dolmen2.json` | Dolmen with a fallen cap | the capstone slid off one side | 5.0 x 4.0 m | 3,863 / 0 |
| `dolmen3.json` | Dolmen half buried | a low heap of stones round it | 4.9 x 4.2 m | 5,311 / 0 |
| `flax.json` | Flax yard of Arbel village | two soaking pools of 3 x 4 m, drying racks and a beating stone, 15 x 12 m | 15.1 x 12.2 m | 186,809 / 19,896 |
| `aspring.json` | Spring basin of Arbel village | a square basin with steps the whole way round | 6.9 x 5.5 m | 25,105 / 2,000 |
| `wall1.json` | Dry stone wall | fieldstones, 1.1 m high, 6 m long | 6.0 x 1.6 m | 16,600 / 0 |
| `wall2.json` | Low terrace wall | 60 cm, wider and bent | 6.0 x 1.6 m | 12,921 / 0 |
| `wall3.json` | Broken wall | with a gap where stones have fallen | 6.1 x 1.9 m | 14,248 / 0 |
| `gate_a.json` | Field gate | a wooden leaf between two posts | 6.1 x 0.7 m | 13,030 / 0 |
| `gate_b.json` | Bar gate | three poles slid into stone uprights | 6.1 x 0.6 m | 8,629 / 0 |
| `gate_c.json` | Thorn gate | a bush dragged across | 6.1 x 0.9 m | 40,661 / 0 |
| `trough1.json` | Stone trough | one hollowed basalt block, 1.6 m | 1.4 x 0.5 m | 2 / 716 |
| `trough2.json` | Long trough | 2.6 m, for a flock | 2.4 x 0.5 m | 4 / 2,004 |
| `trough3.json` | Wooden trough | a hollowed log | 1.8 x 0.6 m | 552 / 0 |
| `shade1.json` | Cloth awning | four poles | 3.6 x 3.0 m | 2,896 / 0 |
| `shade2.json` | Reed shade | four poles, a flat reed roof | 3.7 x 3.0 m | 5,608 / 0 |
| `shade3.json` | Awning from a wall | two poles, tied to the wall behind | 4.2 x 3.3 m | 35,552 / 0 |
| `rail1.json` | Hitching rail | three posts | 3.2 x 0.2 m | 856 / 2,144 |
| `rail2.json` | Short rail | two posts | 3.2 x 0.2 m | 800 / 0 |
| `rail3.json` | Tying stones | holes through stones set in a wall | 4.3 x 0.8 m | 12,040 / 0 |
| `rubbish1.json` | Rubbish heap | broken pots, ash and bones | 2.9 x 2.9 m | 7,604 / 1,556 |
| `rubbish2.json` | Pot heap | mostly broken jars | 2.3 x 2.4 m | 11,552 / 2,064 |
| `wood1.json` | Woodpile | split logs, stacked | 2.2 x 0.9 m | 9,856 / 0 |
| `wood2.json` | Brushwood | bundles of twigs for ovens | 1.9 x 1.3 m | 13,536 / 0 |
| `wood3.json` | Timber | long poles on the ground | 3.5 x 0.9 m | 672 / 0 |
| `dung1.json` | Dung heap | fresh, by a stable | 2.5 x 2.6 m | 4,000 / 0 |
| `dung2.json` | Dung cakes | dried for fuel, stacked | 1.4 x 1.4 m | 9,240 / 0 |
| `bench1.json` | Slab bench | a long stone on two blocks | 2.3 x 0.5 m | 188 / 1,288 |
| `bench2.json` | Built bench | fieldstone and mud plaster | 2.2 x 0.5 m | 6,939 / 0 |
| `bench3.json` | Sitting stone | one flat boulder | 1.0 x 1.0 m | 144 / 0 |
| `drain1.json` | Open drain | a street gutter with a few slabs left | 5.0 x 1.1 m | 2,372 / 0 |
| `drain2.json` | Covered drain | slabs the whole way | 5.0 x 1.1 m | 2,932 / 0 |
| `steps1.json` | Four steps | for a sloping lane, 1.6 m wide | 1.7 x 1.4 m | 18,528 / 0 |
| `steps2.json` | Seven steps | with a low side wall | 1.8 x 2.5 m | 14,724 / 0 |
| `steps3.json` | Two wide steps | 2.6 m wide | 2.7 x 0.7 m | 13,364 / 0 |
| `mark1.json` | Boundary stone | a rough upright, 70 cm | 1.4 x 1.2 m | 1,216 / 0 |
| `mark2.json` | Squared marker | a cut stone, 90 cm, by the roads of the towns | 1.4 x 1.2 m | 1,124 / 0 |
| `cairn1.json` | Cairn | stones piled by travelers, 80 cm | 2.2 x 1.7 m | 6,472 / 0 |
| `cairn2.json` | Tall cairn | 1.4 m, seen from far off | 2.1 x 1.6 m | 17,128 / 0 |
| `latrine.json` | Public latrine | a bench of twelve seats over a running drain, 6.5 x 5 m. Tiberias | 7.1 x 5.4 m | 56,398 / 1,004 |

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
- **Holes in the landscape:** `holes_in_the_land_ue_cm` in a building's list gives their outlines, in the building's own axes. These have some: `cistern1`, `cistern2`, `cistern2_m`, `hotpools`, `wine_a`, `wine_a_m`, `wine_b`, `wine_b_m`, `wine_c`, `wine_c_m`, `wine_ruin`, `mikveh1`, `mikveh2`, `mikveh3`, `mikveh4`, `mikveh5`, `caves`, `armory`, `gspring`, `aspring`, `drain1`, `drain2`.
- **Shore pieces:** `lake_level_ue_cm` is the lake's surface measured from the piece's own ground. Let the lake bed cover their feet.
- Walls start 14 cm under the ground, so small bumps leave no gap.

What a building needs of its ground (also in its list, as `ground`):

| Building | Ground |
|---|---|
| `cistern1` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `cistern2` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `hotpools` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `dam` | Put it across a small valley: the land must rise about 1.9 m at both ends of the bank, and rise again 10 to 13 m north of its south edge so that the pond (level 0.86 m) meets the ground. |
| `jetty4` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `jetty5` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `jetty6` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `quay1` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `quay2` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `quay3` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `mole1` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `mole2` | Shore piece: the lake's surface is 0.95 m below its ground level. |
| `nets1` | Flat ground near the shore. |
| `cove` | Stands on the beach under Hippos; the back goes into the slope. Lake level is 0.35 m below its ground. Shore piece: the lake's surface is 0.35 m below its ground level. |
| `wine_a` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `wine_b` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `wine_c` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `wine_ruin` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `dove2` | Set the back into a hillside. |
| `rope1` | Flat strip. The wall is on the long north side. |
| `quarry1` | The back of the rock face is plain: set it into a hillside. |
| `quarry2` | The back of the rock face is plain: set it into a hillside. |
| `limekiln` | Has its own earth mound; a slope behind it is good. |
| `cupcave` | Set the back into a hillside. |
| `market4` | Flat open space. It is only stalls and seats, so lanes can cross it. |
| `synhall` | Act 2 onward. It replaces the building site (model synagogue) with the same yaw. To put its walls exactly over the old ones, move its origin 0.4 m along the model own +x (its east) from the origin of the site. |
| `mikveh1` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `mikveh2` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `mikveh3` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `mikveh4` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `mikveh5` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `oldtombs` | Set the back into a slope. |
| `philip` | A rock front: set it into a slope. |
| `theater` | The seats stand on their own fill; put the back against the hill. |
| `caves` | Goes into the Arbel cliff. Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `armory` | Goes into a hillside. Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `flour` | The storage cave behind goes into the hill. |
| `gspring` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `aspring` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `drain1` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |
| `drain2` | Needs a hole in the landscape (holes_in_the_land_ue_cm). |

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
| `Plants` | reeds and weeds, no collision, for your own plants to replace | yes, where the player can meet it |
| `Door_1`, `Door_2` | a door leaf, pivot at its hinge | 1 or more |

The stones of walls keep 20% of the triangles they have in the pictures. The big `Stone` meshes suit Nanite.

## Doors

Built standing as they are in the pictures. To shut an open one, turn it by `hinge.closes_yaw_ue_deg` about its own pivot.

| Building | Door | Built | Turn to shut |
|---|---|---|---:|
| shed1 | `SM_Shed1_Door_1` | open | 100° |
| shed2 | `SM_Shed2_Door_1` | open | 100° |
| shed3 | `SM_Shed3_Door_1` | open | 100° |
| harbortower | `SM_Harbortower_Door_1` | open | 95° |
| netstore | `SM_Netstore_Door_1` | open | 95° |
| grain1 | `SM_Grain1_Door_1` | open | 95° |
| grain2 | `SM_Grain2_Door_1` | open | 95° |
| bakery1 | `SM_Bakery1_Door_1` | open | 95° |
| dye1 | `SM_Dye1_Door_1` | open | 95° |
| glass | `SM_Glass_Door_1` | open | 95° |
| inn1 | `SM_Inn1_Door_1` | open | 80° |
| inn1 | `SM_Inn1_Door_2` | open | 80° |
| inn1 | `SM_Inn1_Door_3` | open | 80° |
| inn1 | `SM_Inn1_Door_4` | open | 80° |
| inn1 | `SM_Inn1_Door_5` | open | 90° |
| inn1 | `SM_Inn1_Door_6` | open | 90° |
| inn1 | `SM_Inn1_Door_7` | open | -92° |
| inn1 | `SM_Inn1_Door_8` | open | 92° |
| inn2 | `SM_Inn2_Door_1` | open | 90° |
| inn2 | `SM_Inn2_Door_2` | open | 90° |
| inn2 | `SM_Inn2_Door_3` | open | 90° |
| inn2 | `SM_Inn2_Door_4` | open | 92° |
| inn2 | `SM_Inn2_Door_5` | open | -92° |
| inn3 | `SM_Inn3_Door_1` | open | 92° |
| inn3 | `SM_Inn3_Door_2` | open | -92° |
| inn3 | `SM_Inn3_Door_3` | open | 60° |
| inn3 | `SM_Inn3_Door_4` | open | 60° |
| inn3 | `SM_Inn3_Door_5` | open | 60° |
| inn3 | `SM_Inn3_Door_6` | open | 60° |
| inn3 | `SM_Inn3_Door_7` | open | 60° |
| inn3 | `SM_Inn3_Door_8` | open | 60° |
| inn3 | `SM_Inn3_Door_9` | open | 88° |
| inn3 | `SM_Inn3_Door_10` | open | 88° |
| inn3 | `SM_Inn3_Door_11` | open | 88° |
| wine4 | `SM_Wine4_Door_1` | open | 95° |
| synhall | `SM_Synhall_Door_1` | open | -93° |
| synhall | `SM_Synhall_Door_2` | open | 93° |
| syn2 | `SM_Syn2_Door_1` | open | 92° |
| syn3 | `SM_Syn3_Door_1` | open | 92° |
| syn4 | `SM_Syn4_Door_1` | open | 92° |
| syn4 | `SM_Syn4_Door_2` | open | -92° |
| syn5 | `SM_Syn5_Door_1` | open | 92° |
| syn6 | `SM_Syn6_Door_1` | open | 93° |
| syn6 | `SM_Syn6_Door_2` | open | -93° |
| syn6 | `SM_Syn6_Door_3` | open | 93° |
| syn6 | `SM_Syn6_Door_4` | open | -93° |
| syn6 | `SM_Syn6_Door_5` | open | 93° |
| syn6 | `SM_Syn6_Door_6` | open | -93° |
| mikveh1 | `SM_Mikveh1_Door_1` | open | 92° |
| mikveh2 | `SM_Mikveh2_Door_1` | open | 92° |
| temple1 | `SM_Temple1_Door_1` | open | 92° |
| temple1 | `SM_Temple1_Door_2` | open | -92° |
| temple1 | `SM_Temple1_Door_3` | open | 92° |
| temple1 | `SM_Temple1_Door_4` | open | -92° |
| temple2 | `SM_Temple2_Door_1` | open | 92° |
| temple2 | `SM_Temple2_Door_2` | open | -92° |
| toll | `SM_Toll_Door_1` | open | 95° |
| gate1 | `SM_Gate1_Door_1` | open | 92° |
| gate1 | `SM_Gate1_Door_2` | open | 92° |
| gate1 | `SM_Gate1_Door_3` | open | 90° |
| gate1 | `SM_Gate1_Door_4` | open | -90° |
| gate2 | `SM_Gate2_Door_1` | open | 90° |
| gate2 | `SM_Gate2_Door_2` | open | -90° |
| jail | `SM_Jail_Door_1` | open | 92° |
| jail | `SM_Jail_Door_2` | open | 94° |
| jail | `SM_Jail_Door_3` | open | 94° |
| jail | `SM_Jail_Door_4` | open | 94° |
| barracks | `SM_Barracks_Door_1` | open | 92° |
| barracks | `SM_Barracks_Door_2` | open | -92° |
| barracks | `SM_Barracks_Door_3` | open | 92° |
| barracks | `SM_Barracks_Door_4` | open | 92° |
| barracks | `SM_Barracks_Door_5` | open | 92° |
| barracks | `SM_Barracks_Door_6` | open | 92° |
| barracks | `SM_Barracks_Door_7` | open | 92° |
| barracks | `SM_Barracks_Door_8` | open | 92° |
| bank | `SM_Bank_Door_1` | open | 92° |
| bank | `SM_Bank_Door_2` | open | -92° |
| bank | `SM_Bank_Door_3` | open | 92° |
| bank | `SM_Bank_Door_4` | open | -92° |
| baths | `SM_Baths_Door_1` | open | 92° |
| baths | `SM_Baths_Door_2` | open | -92° |
| palace | `SM_Palace_Door_1` | open | 92° |
| palace | `SM_Palace_Door_2` | open | -92° |
| gym | `SM_Gym_Door_1` | open | 92° |
| gym | `SM_Gym_Door_2` | open | -92° |
| gsyn | `SM_Gsyn_Door_1` | open | 92° |
| gsyn | `SM_Gsyn_Door_2` | open | -92° |
| gsyn | `SM_Gsyn_Door_3` | open | 92° |
| ghall | `SM_Ghall_Door_1` | open | 92° |
| ghall | `SM_Ghall_Door_2` | open | -92° |
| gtower | `SM_Gtower_Door_1` | open | 80° |
| gtower | `SM_Gtower_Door_2` | open | -80° |
| gate_a | `SM_Gate_a_Door_1` | closed | 0° |
| gate_a | `SM_Gate_a_Door_2` | closed | 0° |
| gate_a | `SM_Gate_a_Door_3` | closed | 0° |
| latrine | `SM_Latrine_Door_1` | open | 92° |

## For the player

- **Steps** are at most 45 cm high: keep *Max Step Height* at Unreal's default of 45 cm.
- **Low places:** in `dove1` (the cave with pigeon holes) and `oldtombs` the player has to crouch (about 130 cm). The roof in the sheep pen `pen1` leaves 170 cm. Everywhere else a standing player of 180 cm fits.
- **Ladders** (`fieldhut2`, `wine_ruin`, `dove1`, `temple2`, and the mirrored ones) need climbing volumes. Their collision leans with them, but a mesh cannot be climbed by itself.
- **Open edges:** quays, jetties, the theater, the quarries and the cisterns have no rail, as in life. Look at what a fall leads to.
- The **breakwaters** (`mole1`, `mole2`) are loose boulders. Nobody walked them in the test.
- In `placements`, `blocks_the_player: false` marks small things (cups, lamps, mats). Set those to ignore the player.

## Materials

Every mesh has one vertex colour layer (linear, 0 to 1). Import with *Vertex Color Import Option* = **Replace**. One material rule serves all of them:

`Base Color = lerp(BaseColor map, VertexColor.RGB, weight) * VertexColor.A * 2`

The weight belongs to the material (below; 0 where it is not listed). Alpha is brightness: 0.5 leaves the map as it is. It makes one stone differ from the next, so do not leave it out.

| Material | Weight |
|---|---:|
| `M_D3_wood_grey` | 0.45 |
| `M_Town_grain` | 0.6 |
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
| `SM_T_adze.fbx` | 236 | netstore, shop4, shop4_m |
| `SM_T_basket_figs.fbx` | 3,278 | netstore, wine_a_m, dove2, market1, market4, inn1, inn3, bandits, flax |
| `SM_T_basket_lentils.fbx` | 3,922 | netstore, market1, market2, market3, market4, inn1, inn3, caves, flax |
| `SM_T_bed_mat_a.fbx` | 792 | fieldhut2, fieldhut2_m, inn1, inn2, toll, gate1, jail, barracks, bandits, caves |
| `SM_T_bed_mat_b.fbx` | 792 | fishyard, fieldhut1_m |
| `SM_T_blanket_a.fbx` | 3,328 | hotpools, fishyard, inn1, inn2, bandits, caves |
| `SM_T_blanket_b.fbx` | 2,496 | hotpools, inn1, inn2, toll, jail, barracks, bandits |
| `SM_T_blanket_c.fbx` | 2,496 | hotpools, fishyard, fieldhut1, fieldhut1_m, inn1, inn2, bandits, caves |
| `SM_T_bow_drill.fbx` | 288 | cupcave |
| `SM_T_bowl_a.fbx` | 272 | bakery1, bakery2, dye1, shop2, shop2_m, shop3, shop3_m, inn1, inn2, wine4, toll, bank, bandits, ghall |
| `SM_T_bowl_b.fbx` | 272 | bakery1, bakery2, dye1, shop2, shop2_m, gate1, bank |
| `SM_T_bowl_small.fbx` | 272 | bakery1, bakery2, dye1, shop2, shop2_m, philip, shrine1, shrine3, gate1, bank |
| `SM_T_bowl_wide.fbx` | 272 | hotpools, shed3, bakery1, bakery2, dye1, shop2, shop2_m, inn1, temple2, shrine2, gate1, bank, palace, gym, caves |
| `SM_T_broom.fbx` | 1,028 | shop5, shop5_m, flour |
| `SM_T_bucket.fbx` | 1,004 | pen1, pen1_m, pen3, pen3_m, dye1, dye2, laundry1, laundry2, glass, inn3, temple3, jail, baths, gym, flax, latrine |
| `SM_T_carry_basket.fbx` | 2,554 | cistern2, cistern2_m, dam, jetty5, fishyard, saltworks, shed1, shed2, wine_a, wine_a_m, grain1, grain2, dove2, bakery1, bakery2, smithy1, smithy2, smithy3, laundry1, laundry2, quarry1, quarry2, limekiln, cupcave, market1, market4, inn3, temple3, gym, caves, press3, press4, flour, gsquare, flax |
| `SM_T_chest.fbx` | 484 | cove, cove_m, inn1, inn2, inn3, syn3, syn4, toll, gate1, jail, barracks, bank, palace, bandits, armory, gsyn, ghall |
| `SM_T_chisel.fbx` | 92 | quarry1, quarry2, cupcave |
| `SM_T_chisel_b.fbx` | 92 | netstore, shop4, shop4_m |
| `SM_T_cup_a.fbx` | 156 | shop3, shop3_m, inn1, inn2, wine4, shrine1 |
| `SM_T_cup_b.fbx` | 156 | inn2, wine4 |
| `SM_T_cut_0_d213.fbx` | 1,172 | quarry1, market1, market2, market3, oldtombs, oldtombs_m, temple3, oldgate |
| `SM_T_cut_1_d393.fbx` | 1,172 | quarry1, market1, oldtombs, temple3, oldgate, gsquare |
| `SM_T_cut_2_0e2c.fbx` | 1,172 | quarry1, market1, market3, market4, oldtombs, oldtombs_m, temple3, oldgate, gsquare |
| `SM_T_eating_mat.fbx` | 792 | netstore, wine_a, wine_a_m, dove2, glass, market1, market2, market3, market4, inn1, inn3, bandits, caves, armory, flax |
| `SM_T_firewood.fbx` | 384 | nets2, harbortower, bakery1, bakery2, dye1, dye2, glass, shop3, shop3_m, inn1, inn2, inn3, temple1, toll, gate2, barracks, baths |
| `SM_T_fish_basket_a.fbx` | 2,852 | jetty4, jetty6, quay3, nets3, fishyard, saltworks, shed3, fishtank, dove2, market1, market2, market4, inn3, armory, flax |
| `SM_T_fish_basket_b.fbx` | 2,312 | jetty4, jetty6, quay3, fishyard, saltworks, shed3 |
| `SM_T_flax_comb.fbx` | 7,988 | rope1, rope2 |
| `SM_T_flax_sheaf.fbx` | 4,164 | rope1, rope2 |
| `SM_T_float_string.fbx` | 1,056 | netstore |
| `SM_T_fold_blue.fbx` | 2,496 | laundry1, laundry2, shop1, shop1_m, mikveh2, baths |
| `SM_T_fold_gold.fbx` | 2,496 | shop1, shop1_m, baths |
| `SM_T_fold_nat.fbx` | 2,496 | hotpools, laundry1, laundry2, shop1, shop1_m, mikveh1, mikveh2, mikveh3, baths, gym, caves |
| `SM_T_fold_red.fbx` | 2,496 | shop1, shop1_m, baths, gym, bandits |
| `SM_T_grape_basket.fbx` | 9,990 | wine_b, wine_b_m, wine_c, wine_c_m, glass, market1, market3, market4, inn3, caves, armory |
| `SM_T_gutting_board.fbx` | 68 | shed3 |
| `SM_T_gutting_knife.fbx` | 64 | fishyard, shed3 |
| `SM_T_hank_blue.fbx` | 3,942 | dye1, dye2 |
| `SM_T_hank_flax.fbx` | 3,942 | netstore, rope1, rope2, shop4, shop4_m |
| `SM_T_hank_gold.fbx` | 3,942 | dye1, dye2 |
| `SM_T_hank_red.fbx` | 3,942 | dye1, dye2 |
| `SM_T_hank_white.fbx` | 3,942 | dye1, dye2 |
| `SM_T_iron_point.fbx` | 60 | smithy1, smithy2, smithy3 |
| `SM_T_jar_a.fbx` | 642 | cistern1, cistern2, spring1, spring2, hotpools, jetty5, jetty6, quay1, quay2, fishyard, saltworks, shed1, shed3, harbortower, netstore, cove, cove_m, wine_a, wine_a_m, wine_b, wine_b_m, fieldhut1, bakery1, bakery2, dye1, dye2, laundry1, laundry2, rope1, rope2, glass, shop2, shop2_m, shop3, shop3_m, shop5_m, market1, market2, market3, market4, inn1, inn2, inn3, wine4, synhall, syn2, syn3, syn4, syn5, syn6, temple1, temple2, toll, gate1, gate2, jail, barracks, bank, baths, palace, gym, bandits, caves, armory, gsyn, press3, press4, flour, gtower, gsquare, gspring, aspring |
| `SM_T_jar_b.fbx` | 642 | cistern2_m, spring1, jetty6, nets1, shed1, netstore, cove, cove_m, wine_a, wine_a_m, wine_c, wine_c_m, laundry1, laundry2, glass, shop2, shop2_m, shop5, market1, market2, market3, market4, inn1, inn2, inn3, gym, bandits, caves, armory, press3, press4, flour, gtower, gsquare, gspring, aspring, rubbish1, rubbish2 |
| `SM_T_jar_c.fbx` | 642 | cistern1, cistern2, cistern2_m, hotpools, jetty5, quay1, fishyard, saltworks, shed1, cove, cove_m, wine_a, wine_a_m, fieldhut1_m, bakery1, dye1, shop2, shop2_m, market1, market2, market3, market4, inn1, inn2, inn3, wine4, syn3, shrine3, baths, gym, press3, flour |
| `SM_T_jar_lid.fbx` | 140 | shed1 |
| `SM_T_jug.fbx` | 418 | hotpools, fishyard, harbortower, bakery1, bakery2, dye1, shop2, shop2_m, inn1, inn2, inn3, wine4, shrine2, gate1, jail, bank, baths, ghall, rubbish1, rubbish2 |
| `SM_T_juglet.fbx` | 418 | dye1, shop2, shop2_m, inn2, wine4, philip, gate1, bank |
| `SM_T_kitchen_stone.fbx` | 106 | inn2 |
| `SM_T_kneading_trough.fbx` | 436 | bakery1 |
| `SM_T_ladle.fbx` | 180 | wine_a, wine_a_m, press4 |
| `SM_T_leaning_boards.fbx` | 272 | shop4, shop4_m |
| `SM_T_mallet.fbx` | 152 | netstore, smithy1, smithy2, smithy3, quarry1, quarry2, shop4, shop4_m, flax |
| `SM_T_manger.fbx` | 716 | inn1 |
| `SM_T_market_fish_3a81.fbx` | 90 | fishyard, saltworks |
| `SM_T_mason_hammer.fbx` | 96 | quarry1, quarry2, temple3 |
| `SM_T_mason_square.fbx` | 136 | quarry1, quarry2, temple3 |
| `SM_T_mattock.fbx` | 326 | dam, smithy1, smithy2, smithy3 |
| `SM_T_mended_bowl.fbx` | 508 | shop5, shop5_m, press5, rubbish2 |
| `SM_T_mending_net.fbx` | 7,134 | nets2 |
| `SM_T_net_heap.fbx` | 8,050 | jetty4, jetty6, quay1, quay3, nets1, nets2, nets3, fishtank, netstore |
| `SM_T_net_heap_b.fbx` | 7,990 | nets2, netstore |
| `SM_T_netting_needle.fbx` | 134 | nets1, netstore |
| `SM_T_oar.fbx` | 236 | nets2, netstore |
| `SM_T_onions.fbx` | 1,266 | wine_a, wine_a_m, market1, market2, inn1, inn3, bandits, caves |
| `SM_T_pack_saddle.fbx` | 1,248 | pen2, pen2_m, inn1, inn2, inn3, bandits |
| `SM_T_pannier.fbx` | 2,844 | inn3, bandits |
| `SM_T_patched_mat.fbx` | 2,832 | hotpools, fishyard, fieldhut1 |
| `SM_T_plough.fbx` | 934 | smithy1, smithy2, smithy3 |
| `SM_T_pot_b.fbx` | 496 | bakery1, bakery2, dye1, shop2, shop2_m, shop3, shop3_m, inn1, gate1, bank, bandits, caves, rubbish1, rubbish2 |
| `SM_T_quern_new.fbx` | 586 | inn1, caves |
| `SM_T_rolled_sail.fbx` | 7,840 | netstore |
| `SM_T_roller_wedge.fbx` | 8 | quay3 |
| `SM_T_rope_coil.fbx` | 1,764 | jetty4, jetty5, quay1, quay2, shed1, netstore, cove, cove_m, rope1, rope2, shop4, shop4_m, temple3, crosses |
| `SM_T_rough_0_ecbb.fbx` | 1,172 | quarry1, market1, market2, market4, oldtombs_m, temple3, oldgate |
| `SM_T_rough_1_eee6.fbx` | 1,172 | quarry1, market1, market3, market4, oldtombs_m, temple3, oldgate |
| `SM_T_rough_2_ee39.fbx` | 1,172 | quarry1, market1, market3, oldtombs, temple3, oldgate, gsquare |
| `SM_T_sack.fbx` | 748 | quay1, quay2, grain1, grain2, inn3 |
| `SM_T_sack_b.fbx` | 748 | jetty5, quay1, quay2, shed2, shed3, cove, cove_m, grain1, grain2, bakery1, bakery2, dye1, glass, market1, market2, market3, market4, inn2, inn3, bandits, flour, gsquare |
| `SM_T_sack_big.fbx` | 748 | fishyard, grain2, bakery1, bakery2, dye1, inn2, inn3, gate2, caves, gtower |
| `SM_T_salt_bowl.fbx` | 320 | shed3, pen1, pen1_m, pen3, pen3_m, dove1, dove1_m, dove2 |
| `SM_T_salt_sack.fbx` | 748 | fishyard, saltworks, shed1 |
| `SM_T_salt_scoop.fbx` | 225 | saltworks, shed2 |
| `SM_T_sandals.fbx` | 680 | hotpools, inn1, syn2, mikveh2, mikveh4, barracks, baths |
| `SM_T_shavings.fbx` | 1,654 | shop4, shop4_m |
| `SM_T_sickle.fbx` | 132 | smithy1, smithy2, smithy3 |
| `SM_T_sinker_a.fbx` | 140 | netstore |
| `SM_T_sinker_b.fbx` | 140 | netstore |
| `SM_T_sitting_stone.fbx` | 106 | quarry1, quarry2 |
| `SM_T_slab_05a8.fbx` | 2,896 | temple3 |
| `SM_T_slab_05ec.fbx` | 644 | bench1 |
| `SM_T_slab_13bf.fbx` | 1,012 | dove1, dove1_m |
| `SM_T_slab_1b69.fbx` | 1,800 | bakery2 |
| `SM_T_slab_22e6.fbx` | 1,768 | market4 |
| `SM_T_slab_29fb.fbx` | 1,836 | laundry2 |
| `SM_T_slab_2a0f.fbx` | 1,092 | cistern2, cistern2_m |
| `SM_T_slab_2d3d.fbx` | 2,176 | oldgate |
| `SM_T_slab_3051.fbx` | 1,836 | laundry2 |
| `SM_T_slab_3367.fbx` | 1,836 | laundry2 |
| `SM_T_slab_3a68.fbx` | 1,836 | laundry2 |
| `SM_T_slab_3c55.fbx` | 3,780 | quarry1 |
| `SM_T_slab_3f70.fbx` | 1,716 | flour |
| `SM_T_slab_414b.fbx` | 644 | bench1 |
| `SM_T_slab_49f2.fbx` | 1,836 | laundry1 |
| `SM_T_slab_59f2.fbx` | 3,036 | oldtombs, oldtombs_m |
| `SM_T_slab_5d59.fbx` | 1,800 | flour |
| `SM_T_slab_6502.fbx` | 1,836 | laundry1 |
| `SM_T_slab_6dbd.fbx` | 3,456 | quarry1 |
| `SM_T_slab_7306.fbx` | 2,744 | philip |
| `SM_T_slab_7443.fbx` | 1,664 | inn1 |
| `SM_T_slab_a71f.fbx` | 1,484 | oldtombs, oldtombs_m |
| `SM_T_slab_a7e3.fbx` | 1,800 | flour |
| `SM_T_slab_a7fd.fbx` | 572 | trough2 |
| `SM_T_slab_ae5b.fbx` | 1,836 | laundry1 |
| `SM_T_slab_af0e.fbx` | 1,836 | laundry1 |
| `SM_T_slab_c71f.fbx` | 1,516 | flax |
| `SM_T_slab_f3d0.fbx` | 1,836 | laundry1 |
| `SM_T_small_basket.fbx` | 1,682 | hotpools, nets1, nets2, shed1, fishtank, netstore, cove, cove_m, wine_a, wine_a_m, fieldhut1, fieldhut1_m, dove1, dove1_m, dove2, shop4, shop4_m, market1, market2, market4, inn1, inn3, bank, bandits, flax |
| `SM_T_sorting_board.fbx` | 68 | nets1 |
| `SM_T_staff.fbx` | 266 | hotpools, fieldhut2, fieldhut2_m |
| `SM_T_stirring_stick.fbx` | 266 | nets1 |
| `SM_T_stone_bench.fbx` | 1,980 | barracks, baths, palace, gym |
| `SM_T_stone_chips.fbx` | 2,060 | quarry1, quarry2, temple3 |
| `SM_T_stool.fbx` | 120 | harbortower, pen3, pen3_m, smithy1, smithy2, smithy3, rope1, rope2, cupcave, shop4, shop4_m, inn1, inn2, inn3, wine4, synhall, syn6, toll, gate1, gate2, barracks, bank, palace, caves, armory, gsyn, ghall, gtower |
| `SM_T_stool_new.fbx` | 120 | shop4, shop4_m |
| `SM_T_straw_heap.fbx` | 3,144 | inn1, inn2, inn3 |
| `SM_T_straw_heap_low.fbx` | 2,144 | pen1, pen1_m, pen2, pen2_m, pen3, pen3_m, inn1, inn2, inn3, toll, bandits, empty4, flax, rail1 |
| `SM_T_table.fbx` | 84 | inn1, inn2, inn3, toll, gate1, gate2, barracks, bank, palace, gsyn |
| `SM_T_tether.fbx` | 948 | pen2, pen2_m, bandits |
| `SM_T_timber_stack.fbx` | 548 | temple3 |
| `SM_T_tow_basket.fbx` | 3,034 | rope1, rope2 |
| `SM_T_trough_0403.fbx` | 716 | inn3 |
| `SM_T_trough_0413.fbx` | 716 | inn3 |
| `SM_T_trough_0631.fbx` | 716 | smithy1 |
| `SM_T_trough_0ce5.fbx` | 716 | shed3 |
| `SM_T_trough_1266.fbx` | 716 | aspring |
| `SM_T_trough_1690.fbx` | 716 | inn1 |
| `SM_T_trough_1e04.fbx` | 716 | inn3 |
| `SM_T_trough_2342.fbx` | 716 | trough2 |
| `SM_T_trough_24ca.fbx` | 716 | smithy3 |
| `SM_T_trough_2674.fbx` | 716 | gym |
| `SM_T_trough_2a99.fbx` | 716 | pen2, pen2_m |
| `SM_T_trough_34e7.fbx` | 716 | toll |
| `SM_T_trough_36f3.fbx` | 716 | spring1 |
| `SM_T_trough_4ccc.fbx` | 716 | inn3 |
| `SM_T_trough_51fb.fbx` | 716 | pen2, pen2_m |
| `SM_T_trough_5786.fbx` | 716 | trough2 |
| `SM_T_trough_5a0e.fbx` | 716 | market1 |
| `SM_T_trough_619f.fbx` | 716 | inn3 |
| `SM_T_trough_6e65.fbx` | 716 | pen1, pen1_m |
| `SM_T_trough_7529.fbx` | 716 | cistern1 |
| `SM_T_trough_7be2.fbx` | 716 | inn3 |
| `SM_T_trough_7e0d.fbx` | 716 | gym |
| `SM_T_trough_7ebb.fbx` | 716 | fishyard |
| `SM_T_trough_8329.fbx` | 716 | inn2 |
| `SM_T_trough_8cdf.fbx` | 716 | spring2 |
| `SM_T_trough_8df5.fbx` | 716 | pen3, pen3_m |
| `SM_T_trough_944f.fbx` | 716 | cistern1 |
| `SM_T_trough_9b55.fbx` | 716 | inn3 |
| `SM_T_trough_a5e9.fbx` | 716 | inn3 |
| `SM_T_trough_a872.fbx` | 716 | spring1 |
| `SM_T_trough_bd47.fbx` | 716 | market1 |
| `SM_T_trough_c308.fbx` | 716 | inn3 |
| `SM_T_trough_cc64.fbx` | 716 | smithy2 |
| `SM_T_trough_d404.fbx` | 716 | inn3 |
| `SM_T_trough_dae9.fbx` | 716 | trough1 |
| `SM_T_trough_f557.fbx` | 716 | inn2 |
| `SM_T_water_skin.fbx` | 1,544 | fishyard, fieldhut1, fieldhut1_m, fieldhut2, fieldhut2_m, quarry1, quarry2, market2, market3, bandits |
| `SM_T_water_trough.fbx` | 716 | inn1, barracks |
| `SM_T_winnowing_shovel.fbx` | 218 | saltworks, shed2, pen2, pen2_m, grain1, grain2, limekiln, inn3, baths |
| `SM_T_wooden_bowl.fbx` | 384 | grain1, grain2 |
| `SM_T_wooden_fork.fbx` | 424 | limekiln |
| `SM_T_wool_basket.fbx` | 2,926 | dye1, dye2, laundry1, laundry2, shop1, shop1_m, inn3 |
| `SM_T_yoke.fbx` | 732 | inn1 |

## Totals

887 FBX files, 22,795,793 triangles with each file counted once, 132 textures.
