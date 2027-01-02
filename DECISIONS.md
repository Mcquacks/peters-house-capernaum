# DECISIONS.md

Assumptions made where the evidence is silent or sources disagree, with the reason for each. Every value named here is in `params.json`.

## Stage 1: Layout

**D0. Blender version.** The installed Blender is 5.3.1. The spec asks for 4.2 LTS or later, so the code uses only APIs present in 5.3 (bmesh, mathutils, Workbench render engine).

**D13. The layout follows the reference plans, not the spec's default table.** Four references were supplied in `reference/`, which is local only and not in git because the images are copyrighted:

| File | What it is | How it's used |
| --- | --- | --- |
| `ritmeyer_plan_late1c.jpg` | Ritmeyer, "Plan of Peter's House, late 1st century". North is up, with a 10 m scale bar | Primary source for wall positions |
| `excavation_plan_stones.png` | Excavated stone plan, rotated (north is to the left), 5 m scale bar | Cross-check |
| `ritmeyer_reconstruction_ad30.jpg` | Ritmeyer's AD 30 reconstruction | Check for massing, flat roofs and the open south courtyard |
| `corbo_isometric.jpg` | Corbo's isometric reconstruction | Check for massing only. Its pitched or thatched-looking roofs are ignored, because the spec says no pitched roofs |

Walls were measured from the Ritmeyer plan at 13 px = 1 m, read from its scale bar. They were then checked by overlaying the model's walls on the plan, and they agree to within about 0.1–0.2 m. Nothing was traced. Each wall is a straight centreline typed into `params.json`, rounded to 0.05 m.

The spec asks for the black (early 1st-century) walls of Ritmeyer's composite colour plan. The supplied plan is his late-1st-century plan instead, drawn all in black. The later change the spec describes was plastering room 1 for meetings, which does not move walls. So I use these walls as the AD 30 layout and build room 1 unplastered. Ritmeyer's own AD 30 reconstruction shows the same arrangement.

**D14. Origin and size.** x = 0 is the outer face of the west wall at its north end, and y = 0 is the south face of the south-east room. The block is about 20.4 m east-west and 27.9 m north-south. It is a skewed shape, not a rectangle:
- the north wall rises about 2.2 m from west to east;
- the west wall leans about 1 m;
- the south-east outer wall leans the other way.

These are kept because they are in the excavated plan. The spec's "about 22 × 20 m" was an estimate; the measured plan replaces it.

**D15. Rooms (my names, for reference in later stages):**
- **North range:** three rooms. *North room W* is about 5.5 × 3.4 m, *North room middle* about 4.7 × 3.8 m, and *North room E* about 2.6 × 3.6 m.
- **West rooms:** *W1* (small, with a door north into North room W), *W2* (narrow, door north onto a passage from the courtyard), and *W3a* and *W3b* (connected by a door, with W3b's door opening east onto the north courtyard (D94; it first opened south onto the south courtyard)).
- **Central room:** about 3.3 × 6.7 m, with its door facing west onto the oven strip of the north courtyard.
- **Room 1 (largest)** *(now the open east courtyard, D107)***:** the "venerated room" of the plan, about 6.2 × 6.8 m inside.
- **South-east building:** one building divided into *SE room N* and *SE room S*, with an inside doorway between them (D19).

**D16. Wall sizes.** All walls are 0.6 m thick, matching the plan's drawn thickness of about 8 px (0.6 m) and inside the spec's 0.55–0.7 m. Heights:
- Room walls: 2.8 m, inside the spec's 2.6–3.0 m range.
- Courtyard wall (the east wall carrying the main entrance): 2.4 m, because it carries no roof.
- Short stub walls (beside the oven, and the small box south of the Central room, D24): 1.2 m. The plan shows them only as short lengths, so their height is unknown, and I used the plainest low wall.
- The half wall (D19): 1.0 m high and 1.0 m long.

**D17. Openings.** Door gaps follow the plan's gaps:
- *Main entrance:* 1.0 m wide, on the east side of the north courtyard at its north-east corner. It is the only doorway from the street into the north courtyard. The south courtyard is open (D20).
- *Other doors:* 0.8–1.1 m wide.

All doors are 1.85 m high. Windows are not shown on any plan, so I placed 7 small high windows on courtyard-facing walls:
- size 0.3 × 0.5 m, sill at 1.9 m;
- none in walls facing the street.
- *(Removed: D108.)* Room 1's west window was moved from y 16.6 to y 17.7 in Stage 3 (D45), so the new roof stair doesn't block it.

**D18. Plan view is a section cut at 1.2 m.** This is a rendering choice, not a historical one. Seen from straight above, the wall over each door hides the gap, so the plan render uses copies of the walls cut off at 1.2 m. Door gaps show in red. Windows sit above the cut, so they are marked in blue on the cut wall tops.

### Resolved with the user (2026-12-13)

**D19. South-east building and half wall** (was Q2, second part).
- *What the plan shows:* an L-shaped "room" south of room 1.
- *What it really is,* per the user and the reconstructions: a **half wall 1 m tall and 1 m long, running west** from the west wall of the south-east building. It does not turn north. The north-running part of the plan's L is the building's own west wall (x 16.5).
- *Entrance:* the building's door is just south of the half wall, in its west wall (x 15.3, y 6.75–7.75). It faces the south courtyard.
- *Inside:* the building is divided into two rooms, SE room N and SE room S, by the existing partition at y 6.25, which has an inside doorway. The excavated stone plan also shows this corner block split in two.

**D20. The south courtyard is open on its south and west sides.** The user confirmed there was no wall there in the 1st century. This matches both plans and Ritmeyer's AD 30 view, where the courtyard opens toward the shore. A south wall was added in one revision and then removed. The south-east building's entrance (D19) opens off the east side of this courtyard.

**D21. Room 1 has one door, on the north,** onto the north courtyard (was Q2). The plan's second, south door is removed.

**D22. The north courtyard is the unroofed inner court** (was Q3). It holds the loom and the goat pen (stage 5). All other rooms, including the Central room, are roofed in stage 3.

**D23. North room E is enclosed** (was Q4). Its street door is removed, and a doorway through its west partition joins it to North room middle. Its east wall keeps the plan's slight angle, and the north-east corner now finishes flush with that wall instead of sticking out past it.

**D24. The small box south of the Central room opens east.**
- *Walls:* the plan shows a small closed walled box at x 10.0–12.2, y 6.2–7.9, against the long south wall. As the user directed, its east wall is removed: room 1's west wall now stops at the long south wall, which leaves a doorway gap about 0.55 m wide on the east side.
- *Bottom wall:* moved to the plan's position (centre y 6.5).
- *Size:* the inside is only about 1.3 × 0.55 m, so it reads as a bin, niche or store rather than a room.
- *Height:* the walls are 1.2 m stubs. If it should be a taller store with a lintel, its height can be raised in `params.json`.

**D25. North room W's south wall is continuous, with a proper doorway.** In the first measured version, the gap at x 4.2–5.0 was two wall ends that didn't line up. The north range's south wall now starts at W1's east wall (x 3.95). The gap is now a real doorway in that wall, 0.8 m wide and centred at x 4.7, opening from North room W onto the north courtyard, as the user confirmed.

## Stage 2: Stone walls

**D26. Method: loose, rounded fieldstones, matched to the excavation photo.** Every wall is built stone by stone in rough courses, with two independent faces, as it would have been laid. The look follows the user's excavation photo of the site (`reference/capernaum_excavation_photo.jpg`, used only for character, not traced). There, the 1st-century walls are rounded-to-lumpy basalt boulders of very mixed size, in uneven courses, with mud and small stones packed between them. The big squared limestone blocks in that photo belong to the later octagonal church, so they are not used here. Settings are in `params.json` → `stone_walls`.
- *Stone shapes:* each big stone has a face outline drawn from a mix of rectangles, trapezoids (often a little lopsided) and irregular 5–7-sided polygons. All have knocked-off corners, rounded edges and a slightly domed face, and narrow a little toward the back. Big stones are never oval or round. Medium fill stones use the same mix plus the odd oval. Only the tiny stones are round. Because these outlines fill their spaces better than round stones, they fit close, as if roughly trimmed to suit their neighbours.
- *Big stones, packed close but not in neat rows:* courses are 0.16–0.55 m high, with joints of 0.5–1.6 cm. Each stone fills its slot to within 10% and sits low, high or in the middle of it, turned only a few degrees. About 30% of slots hold two smaller stones, one above the other. About 20% of face slots are left open, so medium stones have room.
- *Medium stones fitted to their gaps:* once every wall is laid, a fill pass maps the mud still showing on each face. It sets medium stones, largest first, each started in a clear spot and then grown sideways and up or down until it nearly touches its neighbours (up to 42 × 30 cm). So each one roughly fits its gap, the way a builder picks a stone for a hole, without tight cut joints. Stones are made about 16% larger than the gap kept for them, so the joints close up.
- *Tiny stones only here and there:* afterwards, only about a quarter of the gaps still big enough for a 5 × 4 cm stone get one, set back from the face.
- *Corners:* the fill reaches into corners. Stones of the meeting wall count as taken, judged by their rounded outline, and no filler goes inside another wall. Settings are in `stone_walls.fill`.
- *Mud:* it sits 9 cm back from the face, a dark earth colour, and shows only as thin joints.
- *Wall tops:* the top course is spaced through-stones with mud between them. Stage 3's roofs cover most of these; the open courtyard walls show them.

*Rejected:* soft "pillow" stones (first try), separate faceted blocks, and stones cut to fit with tight joints. All three looked too regular or too dressed for this site.

**D27. Stone sizes.** These sit inside the spec's "0.2–0.6 m across":
- *Face stones:* 0.16–0.66 m long, in courses 0.18–0.5 m high, 0.2–0.32 m deep into the wall.
- *Larger stones:* corner, wall-end and door-edge stones are 0.42–0.72 m long and run the full wall thickness. They use their own blockier shapes, flattened on both faces, which matches "corners use somewhat larger stones". They stand 4–8 cm past free ends and corners, and half that into doorways, so the mud core never shows there.

**D28. Courses and corners.**
- *Courses:* all walls share one set of course heights. Near doors and windows, courses are forced to break at the sill and the head.
- *Corners:* the two walls take turns, course by course, laying the corner stone.
- *T-junctions:* where one wall meets the side of another, it butts against that wall's face.
- *Three walls at one point* (the street-entrance corner, where the courtyard wall meets the north range's corner): the third wall's end is laid as a free end, so it is always covered in stone.
- *Corner edges:* because the stones are rounded, short stretches of mud still show here and there along a corner edge.

**D35. Door and window sides.** Each side of every door and window is built of squared blocks, with edges only softened. The blocks run through the wall, flush with the opening edge, and alternate long (0.5–0.62 m) and short (0.28–0.36 m) course by course, the usual way stone door and window sides are bonded into rubble walls. Each window sits on one solid sill stone that runs 14 cm past the window on each side. The opening tops stay for the Stage 4 lintels.

**D29. Mud core.** The rubble-and-mud core is a box set back 9 cm from each face, from each end and from every opening, and 3 cm below the top. The top course of every wall is through-stones, so wall tops are stone for the roofs in Stage 3.

**D30. Lintels are built in Stage 2, not Stage 4 (user's call).** A wall with an unsupported opening would cave in, so every opening gets its lintel with the walls. Following the spec's evidence ("a wooden lintel" for doorways):
- *Doors:* a squared timber beam 22 cm deep, the full wall thickness.
- *Windows:* the spec says nothing about window lintels, so each gets one basalt slab 20 cm deep, as the user chose.

Both rest 20–28 cm on the stonework at each side, and the courses break at the lintel's top so the stones above sit on it.
- *Clearing the door beams:* a door beam is always its full 22 cm depth. Stones are fitted around it: no stone sits inside a beam (checked by an inside test on every stone vertex). A stone in the way is removed, or trimmed flat against the beam. One trimmed down to a sliver is removed.
- *Stones over the beams:* these are bedded right down on the beam, at full course height with no shrink, so they come out a little bigger and close the space, as the user asked. The fill pass treats the beam as solid.
- *No thin courses:* three walls have a door head at 1.85 m next to a window sill at 1.90 m. A window sill break closer than the minimum course height to a door head or lintel top is dropped. The window's sill stone then stands 5 cm taller than its course, and the stones beside it sit on it. Earlier, those walls had a 5 cm course of sliver stones and a 4 cm stub of beam. Stage 4 still adds the thresholds, doors, curtains, shutters and the windows' splayed inner sides, and may refine the timber.

**D31. High-detail and low-poly versions.**
- *High-detail:* collection `walls_stone`, about 14,000 stones (big, medium and a few small), 2.2 million triangles. That's heavy, but it's only the source for baking.
- *Low-poly:* collection `walls_lowpoly`, the stage 1 box walls with 462 faces. In stage 9 they get normal maps baked from the high-detail walls.

**D32. Preview renders.** The Stage 2 checks render in Eevee with one sun, a sky colour and a matte, slightly bumpy stone material that uses each stone's colour (`render.preview` in params). This shows shapes honestly; Workbench made everything look like plastic. The real basalt and mud materials come in stage 6.

**D34. `.blend` files are not kept in git.** The Stage 2 file is 75 MB, close to GitHub's limit, and the script rebuilds it exactly from the seed. Run `blender --background --python build_house.py -- --stage N` to regenerate it.

**D33. Deterministic.** All randomness comes from one `random.Random(--seed)`. Two builds with seed 1 give identical stone geometry (checked by hashing every vertex position).

## Stage 3: Roofs

**D36. Which rooms are roofed.** *(Now ten: room 1 is open, D107.)* Eleven rooms get a roof, each as one object (`roof_<id>`): the three north rooms, W1, W2, W3a, W3b, the central room, room 1, and SE rooms N and S. The two courtyards (the north one is the spec's walled, unroofed inner court) and the 1.5 m passage between W1 and W2 stay open. Room outlines are the wall centrelines in `params.json` → `roofs.rooms`. Where two rooms share a wall, their roofs meet over its centreline and neither has a parapet there.

**D37. How the roof sits on the walls.** *(Beam ends and the mud's outer edge were changed later: see D99 and D100.)* The evidence gives the layers but not how they meet the wall. I chose the plainest build:
- *Beams:* the log beams rest on the wall tops (2.8 m) instead of being set into sockets, so the stone walls stay as built. Their tops are levelled, as if shimmed with mud. A thinner log sits a little higher on its bed.
- *Beam ends:* at an outside wall each beam end shows 4–10 cm past the face, which is how the spec's "ends visible in the wall tops" reads. Over a shared wall the ends stop just short of the centreline.
- *Mud:* the mud layer covers the whole roof out to the outer wall faces and beds down onto the wall tops around the beam ends. That makes a mud band about 0.5 m deep above the stonework.
- *Heights:* wall top 2.8 m, beam tops 3.0 m, reeds 3.03 m, rolled mud top 3.28 m at the parapets and up to 3.34 m in the middle (D39), parapet top about 3.9 m.
- *Logs:* 15–20 cm thick, 0.5–0.7 m apart, rough and slightly bent, spanning each room's short direction.

**D38. Reeds, not branches.** The spec allows either. One layer of reeds 2–3.4 cm thick is laid side by side across the beams, with the ends tucked into the wall tops. Reeds grew on the lake shore, so they were the obvious local material.

**D39. Mud layer and crown.** The mud is 25 cm thick at the parapets (the spec allows 0.2–0.3 m).
- *Crown:* the roof is very slightly higher in the middle, so rain runs off to the spouts: the mud thickens to about 31 cm at the middle of the wider rooms, a rise of 6 cm over about 3 m. The beams stay level; the fall is built up in the mud, as rolled roofs were. It is not a pitched roof. The rise is measured from the parapets of the whole house, so roofs that meet over a shared wall stay level with each other there. It is also smoothed, so the middle rounds over instead of forming a ridge.
- *Sag:* the spec's slight sagging is a soft, uneven dip and swell of about ±1 cm inside each room, with a small hand-rolled roughness on top. It no longer sags toward the middle, since that would hold water against the crown.
- *Cracking:* the spec's "cracking" is left to the Stage 6 mud material as a texture. Shallow cracks would only be visible as shading, and real cut geometry would make the roof meshes much heavier for Unreal.

**D40. Parapets and spouts.** *(The height, swell and corner radii below were made more uneven later: see D99.)* The parapets are packed mud, not basalt, because it is the plainer of the two options the spec allows and it is the same material as the roof. Sizes and placement:
- *Parapet:* 0.6 m high and 0.35 m thick on every roof edge that does not meet another roof.
- *Shape:* it is moulded by hand, as the user asked. The sides lean in 3.5 cm. The top is flat with its edges rounded at a 4 cm radius: a rounded square, not a half-round, as the user asked. Its corners are rounded in plan, on the outside and the inside faces, with an 8 cm radius. The height wanders ±2.5 cm. Each face swells and dips by up to 1.5 cm, so the band is not ruler-straight. Where the parapet is left open for the stair, its ends are rounded off too.
- *One band:* the parapet follows the outline of all the roofs together, not each roof on its own. Where two roofs meet at a corner, it turns the corner as one band with a clean diagonal joint, instead of two ends overlapping, which the user flagged at the corner by the stair. Each roof object still holds the stretches along its own walls, and the shared height and swell keep the joins seamless. The crown is measured from this band's inner face.
- *Spouts:* each roof has a few spouts, 28 in all: three on most roofs, two on the north middle room, W3a and SE room N, and one on W2, which has only one outside edge clear of its door. Each outside edge at least 2 m long gets one per 4.5 m of length, longest edges first, up to three a roof. A spout keeps 0.7 m from a parapet corner and never sits above a doorway, so it doesn't drip on people going in. Each is an open channel through a gap at the parapet's foot and sticks out 35 cm past the wall face. About 40% are fired clay, the rest basalt, since the spec allows either. A room in `params.json` can list its own `spouts` to override the placement.
- *Stair gap:* the parapet is left open where the roof stair arrives (D45).

**D41. Roof roller.** It is a basalt cylinder 0.5 m long and 0.3 m across, with a socket in each end for the wooden handle. It lies on the north room middle roof.

**D42. Dug-through roof (Mark 2:4).** *(Now in the central room's roof: D111.)* The variant is a ragged hole in the middle of room 1's roof, about 2.3 m long and 1.0 m wide. Room 1 is the large, nearly square room east of the central room, the one later venerated.
- *Shape:* the hole runs along the beams, as the user directed. A man on a stretcher about 2 m long was lowered through it, so it is long enough for that and lies between two beams.
- *Position:* it is centred on the room's floor plan by default (`dug.center` null). Across the beams, it moves to the widest gap between two beams within 1 m of that centre. To give a stretcher room, room 1's beams are spaced a little wider than elsewhere: 0.70–0.82 m centre to centre, against the spec's 0.5–0.7 m, as the user directed. That is set in `params.json` as `beam_spacing` on room 1, which any room may override. With seed 1 the gap at the hole is 0.63 m clear. The edge is torn raggedly, with a smoothed wobble of up to 16 cm.
- *What's removed:* the reeds and mud are gone, and the torn reed ends stick a little into the hole.
- *What's kept:* the beams are intact, as the spec says.
- *The object:* it is a complete second roof, `roof_room1_dug`, hidden by default, so a game or render swaps one object for the other.
- *Matching:* each roof draws its randomness from its own generator, seeded from `--seed` and the room id. The variant and the cutaway therefore have exactly the same beams as the normal roof, and the build stays deterministic: two builds hash identically.

**D43. Room 1's span: no central post.** *(Superseded by D107: no roof there. SE room N's part still holds.)* Room 1 is about 5.9 m wide between wall faces, and SE room N's lobby end about 4.5 m. Single 15–20 cm logs carrying 25 cm of wet-season mud over 5.9 m is near the limit of what such timber can bear. Wide rooms in the region were sometimes helped by a central post or beam. The user confirmed there is no archaeological evidence of one here, so the logs span the room unaided.

**D44. Corners where nearly parallel edges meet.** Where a shared roof edge and an outside edge meet almost in line, their offset lines cross metres away. The roof outline now steps from one to the other at the corner whenever that crossing is more than four offsets from the corner. Before, it used a fixed angle limit, which missed a corner of the north-west room. There, the south parapet had collapsed to almost nothing, and a spout placed on it went astray. Parapets no longer use these per-room outlines (see D40, One band), but the mud slab still does.

**D45. Stair to room 1's roof.** *(The stair is unchanged, but it now reaches only the central room's roof, and the window is gone: D107, D108.)* The user placed it in the north courtyard, against the outside of room 1's west wall, between the central room's north wall and room 1's north-west corner.
- *Direction:* it climbs from north to south, as the user directed. The foot is at the courtyard end and the top meets the central room's north wall.
- *Arrival:* the top step is level with the roof's mud top (3.28 m), and the parapet straight ahead of it is open. The climber walks straight on, with no turn, over the central room's north wall onto that roof. Over their shared wall, the central room's roof runs on into room 1's roof.
- *Build:* it is a solid flight of 12 steps, 0.9 m wide, with 27 cm risers and 26 cm treads, which gives a pitch of about 46°, steep but usual for outside stone steps. It is laid the same way as the walls (D26–D35), as the user asked, around a mud core:
  - *Treads:* each step's tread is a row of one to three large (0.4–0.75 m) and medium (0.18–0.36 m) cut basalt stones across the stair, with rounded geometric outlines. They are set flush at the top, their fronts form the riser, and small stones are chinked into the joints on top and in the riser.
  - *Open side:* the west face is a rubble face like the walls. Its courses have random heights not tied to the steps, filled with runs of large and medium cut stones of random length, sometimes stacked two high or left open. A fill pass then packs medium stones into the gaps, each grown to fit, and small stones into the rest.
- *Window:* room 1's west window was moved north to y 17.7, where the stair is about 1.1 m high. At its old place (y 16.6) the steps would have covered the bottom of the opening.
- *Spouts and spec:* no spout drains onto the stair or its landing. The spec's default layout put the steps along the south-west range's north wall, and its stage plan put them in Stage 5. Those notes came before the user placed this stair, so it is built here with the roofs. The stair is defined in `params.json` → `stairs`.

### Superseded

D1–D12 described the first Stage 1 layout, built from the spec's default table before any references were supplied. That layout was replaced by D13–D18 and is preserved in git history (commit "Stage 1: box-wall layout from default spec table").

## Stage 4: Openings

**D46. Jambs and lintels come from Stage 2.** The spec lists jambs and lintels under Stage 4, but they were built with the walls (D30, D35), because an opening without its lintel cannot stand. Stage 4 adds what fills the openings. Which fitting each opening gets is set per opening in `params.json` (`fit`); sizes are in `fittings`.

**D47. Thresholds.** Every doorway has a rough basalt slab sunk 12 cm into the ground, with its top 6 cm (±1.2 cm) above it. The slab runs through the wall and stands 3 cm proud of both faces. Doorways over 1.05 m wide get two slabs. Wear comes with the materials in Stage 6.

**D48. Which doors have plank doors.** *(Room 1's north doorway now has a wattle hurdle, not a curtain: D110.)* The spec gives plank doors with a bar lock to exterior doors, and a mat or curtain to most inner rooms. I read "exterior" as any doorway that leads outdoors from the household:
- *Plank doors (3):* the street entrance, W3b's door onto the courtyard (D94), and the south-east building's entrance. The south courtyard is open toward the shore (D20), so the south-east entrance is an outside door too.
- *Curtains (3) and reed mats (2):* these are for the rooms opening off the walled north courtyard. The curtains were taken out during Stage 4 and put back after Stage 5, at the user's request.
  - *Curtains:* North room middle's hangs straight. Room 1's and the central room's are drawn aside and tied.
  - *Mats:* North room W's is half rolled up; W2's hangs down.
- *Nothing (4):* doorways between two rooms are left open. That is the plainest option, and the evidence says nothing either way.

**D49. How the plank doors are made and hung.** No iron hinges are allowed, so each door turns on wooden pivots: the hung edge has a pin at its foot in a socket in the threshold, and one at its head in the timber lintel. That was the usual way to hang a door in the region.
- *Leaf:* vertical planks 18–28 cm wide and 4 cm thick, with two battens and a diagonal brace on the inside. The brace runs from the lower batten at the free edge up to the upper batten at the hung edge, so the leaf cannot sag.
- *Position:* the leaf sits in the opening, 13 cm in from the inside face, and swings inward.
- *Bar lock:* a wooden bar slides through two keepers on the inside of the leaf. When the door is shut, the bar goes 7 cm into a socket in the jamb stone. When it is open, the bar is drawn back.
- *As built:* the street door is shown shut. The other two stand open, at 70° and 35°.
- *Chinking:* rough jamb stones leave gaps round a flat leaf, and light showed through them. Each plank doorway is packed with mud and small stones on the outer side of the leaf, at the sides, under the lintel and as a low stop on the threshold, as the user asked. The packing is 8 cm deep, runs 8 cm into the jamb stones, and the leaf overlaps it by 3.5 cm, so a shut door closes against it and seals. From outside it shows as a mud border round the door.

**D50. Curtains and mats, and no shutters for now.** *(The shutters part is superseded by D168: Peter's six windows now have board shutters.)*
- *Curtains:* undyed linen or brown wool cloth in soft folds, darker toward the hem.
- *Curtains and mats:* each hangs from a wooden rod just under the lintel, on the room side, with the rod's ends set into the jamb stones. They are woven rush (D114), rolled up from the foot and held by two cords.
- *Shutters:* the spec says "some have wooden shutters," but the user asked for none for now, so every window is an open hole. The shutter code is kept, and a window gets one with `"fit": {"shutter": "open"}` or `"closed"`.

**D51. Splayed windows.** For 25 cm in from the outside face, each window is its full 0.3 m wide. From there to the room face, both sides slant out 12 cm, so the window is 0.54 m wide on the inside and spreads light into the room. The stones are cut back flat on the slant, as a mason dresses a reveal, and the mud core follows the slant. The cut is done when the walls are built, and only from Stage 4 on, so Stage 2 and 3 builds are unchanged. The low-poly walls keep straight window sides for now; Stage 9 will decide whether they need the splay.

**D52. Stage 4 check renders.** Besides the two the spec asks for (`stage4_street.png` and `stage4_courtyard.png`), there are two more:
- `stage4_entrance_inside.png` shows the bar lock;
- `stage4_window_inside.png` shows a splayed window. Room 1's roof is hidden for that view, because Eevee's preview lighting leaves the closed room too dark to read.

## Stage 5: Courtyard

**D53. Which courtyard holds what.** *(The animal pen is now in the east courtyard: D109.)* The north courtyard is the walled inner court (D22). It holds the household's work: the oven, the querns, jars and pots, the loom, the animal pen and the fig tree. The south courtyard opens toward the shore (D20), so the fishing gear goes there: the drying rack with a net and fish, plus a few more jars. The spec's "rough stone steps against a wall, leading up to a roof" were built with the roofs (D45) and are not repeated. Every position is in `params.json` → `court`.

**D54. Paving.** Both courtyards have a packed-earth surface, gently uneven (±8 mm), with irregular rounded basalt cobbles 6–26 cm across set into it. The cobbles stand 4–6 cm proud of the earth. Big stones are laid first and small ones go into the gaps.
- *Packed earth:* it shows between the stones, in patches across both courtyards, and inside the pen.
- *Bare areas:* round the oven, under the jars and querns, at the tree's foot and under the stair.
- *South courtyard:* the paving thins out toward its open sides, about 3 m from the walls.

With seed 1 there are about 4,500 cobbles. They are the heaviest part of Stage 5 (about 570k faces in all), so Stage 9 will need a lighter version for Unreal.

**D55. Oven (tabun).** It is a clay dome 0.8 m across and 0.55 m high, with walls 5 cm thick. The top is open (26 cm), and a 30 × 24 cm arched mouth at its foot faces east, into the courtyard. Ash and charcoal spread in front of the mouth. It stands in the corner the plan marks for it: north of the stub wall, against the west wall of the strip beside the central room. The stub wall shelters it.

**D56. Querns.** Capernaum was a known centre for basalt grinding stones. Both kinds the period used are shown:
- *Rotary hand mill:* a lower stone with a low cone, and an upper stone with a feed hole and a wooden turning peg. It is 0.44 m across.
- *Saddle quern:* a slab worn hollow along its length, with its rubbing stone on it.

**D57. Pottery.** These are the plain local shapes:
- *Storage jars:* bag-shaped, 0.56 m tall, with a rounded base, short neck and two small handles. Round-based jars cannot stand on their own, so each is set a little into the ground and leans against a wall. There are three by the oven and three against the south courtyard's wall.
- *Cooking pots:* globular, 0.22 m tall, with two handles. There are two by the oven and one in the south courtyard.

The models are in `house/props.py`, ready to be reused in Stage 7.

**D58. Loom.** It is a warp-weighted loom, the usual upright loom of the period, leaning against the north range's south wall between North room middle's door and its window.
- *Frame:* two posts 1.95 m tall, the cloth beam across their tops with 55 cm of woven cloth below it, a heddle bar on pegs, and a shed rod.
- *Warps and weights:* the warp threads hang in bundles of four to two rows of ring-shaped clay loom weights. The front row's threads run forward over the heddle bar.

**D59. Animal pen.** *(Moved and rebuilt in the east courtyard: D109.)* It is a low stone enclosure, 2.4 × 2.2 m, in the north courtyard's west part, clear of the doors of North room W, North room middle and W2. Its walls are 0.9 m high and 0.5 m thick, laid stone by stone like the house walls, with their own random seed so the house walls are unchanged. The floor is bare earth, and a woven wattle hurdle closes the gap on its east side.

**D60. Fig tree and drying rack.**
- *Fig tree:* the spec allows a fig or an olive. A fig is the usual courtyard shade tree, so the north courtyard has one. It is about 3 m tall, with smooth grey bark and a short trunk forking low into four spreading limbs, each branching twice more, with big lobed leaves. It stands in the open middle of the courtyard, clear of the stair, the pen and the loom.
- *Drying rack:* crossed poles at each end carry a 3 m ridge pole, 1.6 m up. A fishing net (6 cm mesh) hangs over the western 1.6 m, with floats on one foot rope and sinkers on the other. Split fish hang in pairs, tied tail to tail, over the rest.

**D61. Stage 5 check renders.** The spec asks for two eye-level views (camera 1.65 m up). There are three:
- `stage5_north.png`: the north courtyard;
- `stage5_oven.png`: the oven corner;
- `stage5_south.png`: the south courtyard and the rack.

**D62. Movable props and physics (plan, agreed with the user).** Up to Stage 5, each kind of item is merged into one mesh (for example, all the pottery is one object), so in a game nothing can be picked up on its own. Physics is set in Unreal, not Blender. Blender's job is to deliver each item as its own clean mesh:
- *Stage 7:* split every movable item into its own object, with its pivot at its base. Each model is built once and placed as an instance, as the spec says.
- *Stage 9:* give each item a simple `UCX_` collision shape, and tag it `movable` or `static` so the Unreal import knows which to set to Simulate Physics.
- *Movable:* jars, cooking pots, fish, the rotary quern's upper stone and peg, the saddle quern's rubbing stone, loom weights, and the household objects that Stage 7 adds.
- *Static:* walls, cobbles, the oven, pen walls, the fig tree, the loom frame, the drying rack and the lower quern stones.
- *The net:* it could become cloth in Unreal. That is a game-side choice.

## Stage 6: Materials

**D63. Procedural only, one recipe per material.** There are 18 materials, all built from procedural noise and Voronoi in `house/materials.py`, with no image textures:
- basalt, worn basalt, roof mud, wall mud, earth;
- timber (lintels, roof beams), wood (doors, poles, loom, gate), reed;
- linen, wool, twine;
- terracotta, oven clay, ash, chalkstone;
- bark, leaf, fish.

Each recipe in `params.json` → `materials.recipes` is a stack of the same few layers: a two-colour mottle, blotches, pits, cracks, specks and a fine bump. Chalkstone is on nothing yet; it is ready for Stage 7's stone vessels.

**D64. Keeping the variation from earlier stages.** The vertex colours from Stages 2–5 become a brightness factor called `var`: each vertex's brightness divided by the median for its material. So each stone, cobble and pot keeps its own lighter or darker shade, while the colour itself comes from the recipe. Parts were tagged with their material while they were built (for example: roof beams = timber, reeds = reed, slab and parapet = mud, spouts = basalt or terracotta). Untagged objects get theirs by name (`materials.by_name`).

**D65. What each looks like.**
- *Basalt:* near-black to dark grey, with vesicles (round pits) at two sizes, about 5 cm and 2 cm apart, and faint rust-brown weathering.
- *Mud:* tan to brown. Roof mud has a network of drying cracks at two sizes; wall mud has fewer cracks and more straw flecks.
- *Earth:* trodden darker in patches, with grit.
- *Wood (timber and wood):* weathered brown going grey in patches. The grain always runs along each piece's long length (the user's rule). For every separate piece (beam, plank, batten, brace, pole, stake, peg) the build finds its long axis, the main axis of its vertex positions, and stores it as the point attribute `grain`. The material draws its texture out 10 times longer along that axis (`grain` in the recipe).
- *Cloth:* linen is undyed off-white; wool is coarse and brown, with a soft sheen.
- *Terracotta:* red-brown, with darker fire clouds and light grit specks.
- *Oven:* lumpy clay with cracks, blackened toward the top hole.
- *Ash:* grey with charcoal flecks.

**D66. Dirt, soot and wear.**
- *Soot:* a plume of soot rises from the oven, widening as it goes up and fading out by 2.8 m. It darkens the wall mortar and stones behind the oven and the ground round it.
- *Dirt:* splashed earth on every steep face up to 0.4 m above the ground, in patches.
- *Thresholds:* use worn basalt. The upward faces are polished (smoother and slightly lighter) and their pits are filled with dust.

These effects depend on where a surface is in the house, so they are in the scene materials but not in the baked maps.

**D67. Baked maps.** Every material is baked to three 2048 px PNG maps in `textures/`: `<name>_BaseColor`, `_Roughness` and `_Normal`.
- *Tiling:* each map tiles with no seam and covers 2 m (cloth, leaf, twine and fish cover 1 m). In tile mode the texture space is the bake plane wrapped onto a flat torus in 4D, so every texture repeats exactly once across the tile.
- *Normal maps:* DirectX style (green down), as Unreal expects.
- *Wood grain:* in the baked wood and timber maps it runs up the map (V). In Unreal, lay each piece's UVs out along its length to match.
- *Repeatability:* the maps are baked on the GPU (OptiX). Two bakes can differ by at most 1/255 in under 0.1% of pixels. The geometry hash is unchanged.
- *Not in git:* the 54 maps come to about 200 MB, so `textures/` is in `.gitignore`. `--no-bake` skips baking and reuses the maps already on disk.

**D68. Stage 6 check renders.**
- *Views:* the three Stage 5 eye-level views again (`stage6_north`, `stage6_oven`, `stage6_south`). They are still lit with the simple Eevee sun; real lighting comes in Stage 8.
- *Swatch sheet:* `stage6_swatches.png` shows each material twice: as a flat square using its baked maps, which checks the bake, and as a sphere using the live procedural material.

## Stage 7: Objects

**D69. One model, many instances.** Every object is modelled once (`house/props.py`) as a mesh in the hidden `assets` collection. Each placement is its own object sharing that mesh (a linked duplicate), with its pivot at its base centre and a `model` property naming its model.
- *Stage 5 props:* the courtyard's jars and cooking pots, quern stones, peg, loom weights and drying fish now work the same way. This carries out D62: every movable thing is a separate object.
- *Scale:* the setting has 27 models and 173 room placements, plus 52 in the courtyards.
- *Variety:* each placement is scaled a little (±5%, jars slightly taller or wider). The material varies each instance's brightness by up to ±7.5% (Object Info → Random, `materials.instance_variation`).

**D70. The models.** All are low-poly, plain and local; there is no imported fine ware.
- *Pottery:*
  - storage jar (D57);
  - cooking pot and casserole: the wide, low, carinated cooking pan with two small handles;
  - wine jug with one handle;
  - small cup;
  - bowl on a low ring base.

  Cooking vessels use a new `cookware` material: darker, and sooty in patches.
- *Stone vessels (chalkstone):*
  - a knife-pared mug with flat facets and a squared, carved handle, the "measuring cup" type;
  - a lathe-turned jug with a pedestal foot, turned grooves and one handle.
- *Lamp:* a Herodian oil lamp, about 11 cm long. It has a wheel-made round body with a filling hole in a sunken top, and a knife-pared nozzle: narrow waist and splayed, spade-shaped end. Lamps stand on the floor or the table; there are no lamp stands or wall niches.
- *Fishing gear:*
  - a net heaped in a pile;
  - stone anchors: rough basalt slabs pierced for the rope;
  - grooved stone net sinkers;
  - rolled-lead net weights;
  - bronze fish hooks (new `bronze` and `lead` materials);
  - tall narrow-mouthed fish baskets.
- *Furniture and bedding:*
  - shallow baskets;
  - woven reed floor mats;
  - sleeping mats with a folded wool blanket;
  - sleeping mats rolled up for the day;
  - one kind of low table (0.3 m high). There's no other furniture, as the evidence says.

**D71. Room floors.** *(Superseded by D102–D104: three rooms now have cobbled floors and the earth floors are no longer flat.)* The rooms had no floor until now. Each roofed room gets a packed-earth floor, uneven by ±1 cm, darker and more trodden than the courtyards (`floor` material). The spec allows basalt cobbles indoors, but earth is the plainer choice for rooms people sleep on mats in.

**D72. What each room is for.** The evidence doesn't say, so these are household guesses (`params.json` → `furnish.rooms`):
- *(W2 is a storeroom since D105, no longer a sleeping room. Room 1 is an open yard since D107; its things moved, D112.)*
- *Living and sleeping:* Room 1, North room W, North room middle and W2. They have sleeping mats laid out and rolled, lamps, a jar or two and baskets. Room 1 also has a floor mat with the low table set with bowls, cups and a lamp. Each living room has a chalkstone jug or mug for handwashing, the marker of a Jewish household.
- *Cooking and eating:* the central room, next to the oven court. It has cooking pots and casseroles, and a floor mat with bowls, cups and a lamp.
- *Stores:* North room E, W1, W3a and SE room S, the south room the spec names as storage. They hold storage jars, baskets and jugs.
- *Fishing gear:* W3b and SE room N. They hold net piles, anchors, fish baskets, a basket of sinkers, and a bowl of hooks.

**D73. How things are placed.** A small placer stands each item:
- *Against a wall:* back to the wall, facing in. Round-based storage jars lean 6° toward the wall and are set 4 cm into the floor.
- *In the open floor:* mats and the table are squared to the room.
- *On another item:* on the table, on a mat, in a basket or in a bowl.

Nothing goes within 0.85 m of a doorway, inside a wall, or over another item. Each room draws from its own random generator seeded from `--seed`. With seed 1 every item finds a place.

**D74. Stage 7 check renders.** *(`stage7_interior.png` now shows North room middle: D112.)*
- *`stage7_interior.png`:* Room 1 from its south-east corner at eye level. Its roof is hidden so the room is lit, as in D52.
- *`stage7_objects.png`:* the object sheet. Every model has its own cell, scaled to fit, and its label gives its real size.

## Stage 8: Setting and lighting

**D75. Ground and lake.** Stage 1's flat ground plane is replaced by terrain (`house/setting.py`, `params.json` → `setting`).
- *Ground:* flat at the house, rolling gently (±0.6 m) farther than 6 m from it, then falling over a 9 m beach to the water.
- *Water:* the lake surface is 0.6 m below the house floor, and the bed shelves down to 3 m.
- *Beyond:* the terrain covers 140 × 145 m. Beyond that, flat land and open water run to the horizon, with a ring of hills 1.5–12 km away: nearest behind the town to the north, the Golan side to the east, farthest to the south-west down the lake.
- *Materials:*
  - open ground is a new `field` material: dark basalt soil with patches of dry grass;
  - the courtyards keep `earth`;
  - the water is clear and faintly green, with wind ripples, and absorbs light with depth so the bed fades out;
  - the hills fade into the haze with distance.
- *Shoreline:* the water's edge lies to the south and east, as the spec places it: about 31 m south of the house and 26–30 m east of its east wall, inside the spec's 20–40 m.

**D76. Lanes.** These are unpaved strips of trodden dust and pebbles (`lane`), paler than the soil, with slightly wavering edges:
- *North:* 3.2 m wide, at y ≈ 30.
- *West:* 3.0 m wide, at x ≈ −2.6.
- *North-east:* 2.8 m, from the north lane down the east side to the street entrance. The spec names this lane as the hero viewpoint.
- *Shore path:* 2.2 m, from the south-east corner to the awning.

**D77. Shore and jetty.**
- *Shore:* a band of dark basalt gravel and sand (`shore`) follows the water's edge, from 3 m out under the water to about 4.5 m up the beach. About 345 rough basalt boulders (0.15–0.65 m) lie partly sunk along the edge, made from the same stone shapes as the walls.
- *Jetty:* one small jetty, not a harbour. It is a mound of stacked basalt in five layers, 13 m long, 3.4 m wide at its foot narrowing to 2.2 m, with flatter stones on top just above the water. It runs out from the shore south-east of the house (about 180 stones). Small rubble piers like this are what survives at the Galilee fishing villages.

**D78. The boat.** It follows the 1st-century Galilee (Ginosar) boat, as the spec gives:
- *Hull:* 8.2 × 2.3 × 1.2 m, a rounded shell with a slight rise toward both ends.
- *Fittings:* three thwarts, short decks at bow and stern, a mast 6.5 m tall with a 5 m yard, and two steering oars at the stern quarters.
- *Sail:* the square sail is furled along the yard, as it would be on a boat drawn up on the beach. It is made in sections, thickest in the middle.
- *Position:* the boat is drawn up bow-first onto the beach south-east of the house, heeled 6°, with the stern still in the water. A net pile and a stone anchor lie beside it.

**D79. The fish seller's awning.** It stands near the shore by the jetty:
- *Frame:* four poles, the back pair 25 cm lower, so the linen cloth (3.0 × 2.4 m) sags between them and sheds rain to the back.
- *Selling board:* a plank on two trestles, with seven fish laid out on it.
- *Around it:* a fish basket, a basket and a storage jar. These are instances of the Stage 7 models.

**D80. Light: a physical sky with the late-afternoon sun in the west.**
- *Sky:* Cycles with Blender's physical sky. Blender 5 calls the Nishita model "Single Scattering".
- *Sun:* 14° above the horizon at azimuth 270°, due west, with a little extra haze (dust 1.5). I tested the rotation: shadows fall east.
- *Exposure:* −1.3 under AgX, since the physical sun is very bright.
- *Samples:* 96, denoised.

**D81. Stage 8 check renders.**
- *`stage8_hero.png`:* from the north-east lane toward the street entrance, at eye level. The east faces are in the house's own shade.
- *`stage8_lake.png`:* from the beach south-east of the house. The boat and boulders are in the foreground, and the awning and house are behind.
- *`stage8_aerial.png`:* about 60 m up from the south-east, over the shore, jetty, boat, lanes and house.
- *`stage8_roof_edge.png`, `stage8_hatch.png`, `stage8_hatch_inside.png`:* close views of the mud edge and the hatch (D99–D101). The last is lit only by daylight through the hatch, window and doorway, so it has its own exposure (+6 EV).

## Stage 9: Export to Unreal

**D82. What is a separate file.** The script `house/export.py` writes 80 FBX files to `export/`:
- *Walls:* one per building block (Room 1, central room, north range, west rooms, south-east rooms, courtyard walls). Walls are shared between rooms, so a block, not a room, is the natural piece.
- *Rooms:* each room's floor (11).
- *Roofs:* each roof (11), plus the dug-through variant of Room 1.
- *Doors:* each doorway's closures (8): plank door, curtain or mat.
- *Courtyard:* the paving (earth and cobbles), oven, loom, drying rack, fig tree, pen gate, pen walls, the stair to the roofs, and the thresholds.
- *Setting:* terrain, lanes, shore, shore boulders, jetty, boat and awning.
- *Props:* the 27 Stage 7 models, each written once. `export/manifest.json` lists every one of the 185 copies (model, location, yaw, scale and the full matrix), so a level can place them as instances.
- *Not exported:* the lake surface, lake bed, distant land and hills. Unreal's own water and sky do that job better.

**D83. Units, axes and pivots.**
- *Units:* centimetres. Blender's FBX exporter with "apply unit scale" and "All Local" writes the vertices in cm with the file's unit set to cm. A test cube confirmed this.
- *Re-import check:* the build re-imports two files (a wall block and the storage jar) and checks they come back at their built size, with their UCX shapes and `physics` tag.
- *Axes:* Z up, with Blender's default FBX axes baked into the vertices, so no object carries a rotation or scale.
- *Pivots:* every mesh is moved so the centre of its base is the file's origin. Its world position is in `manifest.json`, in metres and in Unreal centimetres, using x, −y, z, since Unreal mirrors Blender's Y. That mapping is the usual Blender-to-Unreal result but is untested in Unreal here, so the README asks for a check on first import.

**D84. Low-poly walls with baked maps.** The walls in the export are the Stage 1 boxes, about 460 polygons for the whole house, with the stone look baked onto them:
- *Source:* colour, roughness and a DirectX tangent-space normal map are baked in Cycles, selected-to-active, from the 2.2 M-face stone walls plus their mud core, lintels and door chinking. The cage reaches 15 cm and rays 30 cm, so every stone that bulges past the box face is caught.
- *What's baked in:* the Stage 6 grime (soot round the oven, dirt at the wall foot).
- *Map size:* the walls are unwrapped with Smart UV Project. Each block's map size is chosen for about 100 px/m at a 55% UV fill: 2048 px for the central room and courtyard walls, 4096 px for the other four. Maps are named `T_Walls_<block>_<Map>.png`.

**D85. Materials for everything else.**
- *Maps:* every other mesh uses the Stage 6 tileable maps (`T_<recipe>_<Map>.png`, copied into `export/textures/`) through materials named `M_<recipe>`.
- *UVs:* world-aligned box projection at the maps' tile size, so textures keep their true scale and line up across parts. Faces of wood and timber get V along the piece's long axis, which is how their baked grain runs (the wood-grain rule).
- *Ground tiles:* the four ground materials (field, lane, shore, lake bed) are now baked as 8 m tiles instead of 2 m, because 2 m tiles visibly repeated across the open ground.
- *Lost in export:* per-copy brightness variation (D69) and wall-foot grime on non-wall parts exist only in Blender. In Unreal they would be a material instance parameter or decal.

**D86. Collision (`UCX_`).** *(Parapet boxes now stop at the stair's gap: D113.)* Each part's convex collision shapes sit in its file as `UCX_<mesh>_NN`:
- *Walls:* one box per wall piece (solid run, above a door, below a window), so doorways stay open.
- *Floors and courtyard paving:* triangular prisms filling the outline, up to the walking surface.
- *Roofs:* prisms from the lowest beam up to the mud's walking surface (the median of the highest points over the roof's interior), plus one box per edge that has a parapet. The dug-through variant uses the same collision as the whole roof, so a scene that uses the hole must handle that itself.
- *Plank doors:* one hull. Curtains and mats get none, so you can walk through them.
- *Courtyard features:*
  - the oven, loom, drying rack and pen gate each get one hull;
  - the fig tree's hull covers its trunk and branches, not its leaves;
  - the pen walls and stairs get one hull per block of their core.
- *Props:* one hull of at most 32 points.
- *Boat:* its hull; the awning gets its poles and board.
- *No UCX:* the terrain, lanes, shore, boulders and jetty. They are large irregular Nanite meshes, so the README says to use complex collision for them.

**D87. Physics tags.** Every exported mesh carries the custom property `physics` (`movable` or `static`), also listed in the README and manifest, following D62:
- *Movable:* the 25 movable prop models.
- *Static:* the lower quern stone, the saddle quern, and every building, courtyard and setting part. Doors are static meshes; hinging them is a game-side job.

**D88. Stage 9 checks.**
- *Counts:* polygon and triangle counts per file are printed by the build and tabled in `export/README.md`. The total is about 777 k triangles with each prop counted once. Most of that is the cobbled paving (504 k), which Nanite handles.
- *`stage9_lowpoly.png`:* the exported set alone (low-poly walls with baked maps, roofs, floors, doors, courtyard, setting and every prop copy), under the Stage 8 sky. The lake and hills are shown for context only.
- *`stage9_collision.png`:* the UCX shapes alone, in flat colours.
- *What's tracked:* the FBX files and textures (about 440 MB) are rebuilt by the script and kept out of git; `export/README.md` and `export/manifest.json` are committed.

## Walkthrough video

**D89. Camera.** The walkthrough is one camera on a keyed path through the finished Stage 8 scene.
- *Eye height:* 1.5 m over the floor (changed from 2 m at the user's request). Doors are 1.85 m, so the eye never dips at a doorway.
- *Lens:* 22 mm, for rooms only 3–4 m across.
- *Waypoints:* the camera walks at 1.15 m/s between waypoints, with holds where a feature deserves a look. The floor under a waypoint is a height, or a ray dropped onto named objects (terrain, stair stones and core, roofs). On the stair there is a waypoint every two risers, because one per 1.5 m let the straight-line eye sink into the steps between them.
- *Shots:* five, joined by fades through black:
  1. the north lane, street entrance and north courtyard (loom, fig tree, pen), then the north rooms;
  2. the oven yard and the central room;
  3. room 1, then up the stair onto the roofs;
  4. the shore (jetty, awning, boat), the lane, the south-east rooms and the south yard (drying rack), ending on W3b's new south window;
  5. the west rooms: in through W3b's east door from the courtyard, then on into W3a (D94).
- *Check:* `--check-path` steps along the path and lists every frame where the eye is closer than 0.25 m to geometry. The ones left are side passes (a door leaf, the fig tree, a jamb at 0.09–0.24 m). That is beyond the 5 cm near clip, so nothing cuts through the picture.

**D90. Doors opened for the walk.** A household opens its doors by day, so the walkthrough overrides some fits (`walkthrough.open_doors`):
- *Plank doors:* W3b's east door opens to 95°, the street entrance to 92° (D98). The SE entry opens to 85°: at 95° its free edge ran into the bulging stones of the lobby's north wall (D98).
- *Mats* (north west, west room 2) are rolled right up.
- *Curtains* (north middle, central room, room 1 north) are drawn fully and tied up at 1.72 m, above the eye. Tied at the usual 1.05 m, a drawn curtain still crosses the doorway at eye height. Curtain fits may now set their own `tie_z`.
- *House fix, SE entry door:* hinged on its south jamb, the open leaf lay straight across the inner doorway to SE room S. It is now hinged on the north jamb (`hinge: lo`), so it folds back against the lobby's north wall. This changes the door's position in Stage 6 and later builds.

**D91. Rendering.** Eevee, under the Stage 8 physical sky.
- *Sun:* Eevee pulls a shadow-casting sun out of the sky (sun threshold 10, 1° disc).
- *Exposure:* −1.3 EV outdoors and +1.8 EV indoors, keyed so it eases over as you cross a threshold, like eyes adapting. A waypoint can set its own exposure: SE room S, lit only by a door and a small window, uses +4.
- *Light probes:* each roofed room gets an irradiance volume (one sample per 0.5 m) and a reflection sphere, baked before the frames. Without them, rooms were lit as if the roof were open sky.
- *Lamps:* each oil lamp has a small warm point light at its nozzle (6 lamps).
- *Settings:* 24 samples a frame. Screen-space ray tracing and fast GI are off: the baked probes give the bounce light, and a frame renders in about 2–3 s.

**D92. Eevee-only fixes.** Two sky and water settings that are right for Cycles drew a dark band at the horizon in Eevee:
- *Sky below the horizon:* the physical sky is black there, and every wall reflected that black line. For the walkthrough only, the world blends to a ground colour over 6° below the horizon. The colour is about half the measured horizon sky away from the sun.
- *Lake:* Eevee spreads an open plane's volume over its whole bounding box, so the lake's depth absorption veiled the entire view up to the horizon. For the walkthrough the water keeps its surface and gets its depth colour from a deeper base tint with 60% transmission instead.
The Stage 8 Cycles renders keep the physical sky and the volume.

**D93. Video.** 1920×1080 at 24 fps, written to `renders/walkthrough/peters_house_walkthrough.mp4` (H.264, encoded by Blender's own FFmpeg through the sequencer). The frames and the MP4 are rebuilt by the script and kept out of git. Commands:
- `--walkthrough --frames 1-99999` renders every frame and skips frames already on disk, so a stopped run resumes.
- `--walkthrough --encode` joins the frames into the MP4.

## Corrections after the walkthrough

**D94. W3b: door and window swapped (user request).** The door now opens east onto the strip of the north courtyard beside the central room (`door_w3_east`, at 5.05, 10.0, the same 0.9 m plank door). The window moved to the south wall (3.45, 7.65), looking onto the south courtyard. The ground on the courtyard side of the new door is clear: the nearest courtyard feature is more than 3 m away. W3a and W3b are now reached from the north courtyard, so the walkthrough gained a fifth shot for them (D89).

**D95. Stair treads bedded in mud.** In the video, stones on the stair looked as if they floated. There were two causes:
- *The mud core under each step* stopped at the bottom of only its outermost tread stone, and started 4 cm behind the step's front. Thinner tread stones and the front of every tread were left over a void.
- *The chinking pebbles* in the joints between tread stones sat at tread height, but the rounded stones open each joint into a deep V. The pebbles hung in mid-air there.

Each step's core now runs from 4 cm behind the tread's front (`riser_inset`, so the stones' fronts make the riser) to the top of the flight, and rises to 3.5 cm under the tread's top (`joint_mud`). Every tread stone is bedded, and the joints are packed with mud as on the walls, so the pebbles sit in mud. Checked by measuring the gap under every stair stone: none of the tread stones has one.

**D96. Window splays dragged stones in other walls (bug).** From Stage 4 on, stones beside each window are cut back on the slant (D51). That pass chose stones by their position along the window's wall and their height, but not by their depth. So it also caught the parallel wall across the room, 3–4 m away, and stretched its stones along the wall into bars 1.3–10 m long at 1.8–2.5 m height. These were visible on the north, west and south-east outside faces and inside W1. The pass now touches only stones within the window's own wall (its inner face plus `face_reach`, 0.15 m, for stones bulging out of it). After the fix no wall stone is longer than 1.3 m.

**D97. Roof beams meeting a slanted wall.** A beam runs across the room to the roof's outer edge, plus a short end showing on the outside face. Where it meets a slanted wall at a shallow angle, that edge is much farther than the wall's thickness, and the beam would slide along inside the wall and break out of its face. If a beam would run more than 0.75 m past the inner face (`beam_through_max`), its end now stops 0.35 m into the wall (`beam_bearing`), bedded out of sight. This applies to 7 beam ends (rooms N-E, 1 and SE N).

**D98. Clipping fixes.** A check measured how far every placed object sinks into anything around it. Fixed:
- *Boat:* its hull was 16 cm into the shore boulders. Boulders now keep out of the boat's footprint (its length and beam plus `boat_clear`, 0.15 m).
- *Sinkers in baskets* poked 2–3 cm through the basket sides. Things placed in a container now lie on its floor disk (`floor_share`, the floor's radius as a share of the rim's, 0.66 for the basket), not anywhere within the rim.
- *Loom:* its top bar was 4–6 cm into the middle north door's timber lintel and the stones beside it. It is now 1.1 m wide (was 1.2) and 7 cm further east, clear of the lintel and short of the window. Its top also leans to 12 cm from the wall face (`top_off`, was 6 cm), clear of the bulging stones.
- *Courtyard cooking pot:* 5 cm into the oven stub's end stones. Moved 25 cm east, to (7.2, 14.45).
- *Shore net pile:* 9 cm sunk into the sloping lane. Shore things are now lifted to the highest ground (terrain, lane or shore strip) under any of nine points across their footprint, not only under their centre.
- *SE entry door:* opens to 85° for the walkthrough (D90).
- *Street entrance door:* at 95° its leaf touched a bulging stone at knee height. It now opens to 92° for the walkthrough, and the camera's first hold inside the gate moved 45 cm north, to (13.6, 22.75), in line with the doorway and clear of the open leaf.

Left as they are: the awning's poles going into the ground (posts are dug in), the doors' top pivot pins going into the mud above their lintels, and a sleeping mat edge 1.8 cm under a bulging wall-foot stone in room 1.

## Roofs and wall tops, second pass

The user asked for uneven, slumped mud edges, varied beam ends and a roof hatch, so the house looks less boxy. The layout, walls and room positions are unchanged.

**D99. Mud edges made uneven.** The mud band and the parapet above it were two pieces with a straight ledge between them. They are now one skin of mud, from the top stones up and over the parapet to the roof. It is still a kept-up house, not a ruin. The unevenness comes from the seed and the position on the house, so it runs on without a break from one roof to the next.
- *Height:* it wanders in long and short waves with soft slumps, 0.50–0.68 m as built (median 0.59). `parapet_limits` keeps it within the spec's 0.5–0.8 m.
- *Thickness:* 0.32–0.38 m, and the faces swell and dip by 2–3 cm.
- *Lower edge:* it hangs 0–13 cm down over the top stones, raggedly, instead of ending in a ruled line.
- *Patches:* some places are smeared with fresh mud and about 40% of them are worn hollows instead.
- *Kept from D40:* the rounded-square top, rounded corners (now 8–14 cm radius), one continuous band, the stair gap, and the spout positions.
- *Spouts:* the channel's ends were closed by mistake, so no water could have run through. They are open now. Some spouts changed between clay and basalt.
- *Cost:* the exported roofs have about 2.5–3.6 times the triangles they had (for example room 1: 9,814 to 27,239).

**D100. Hewn beam ends.** Each log now tapers, is not quite round, and has an axe-cut end at its own slant (2–16°), sometimes with a low ridge where two cuts met. The ends show 5–17 cm past the wall (was 4–10). Logs stay 15–20 cm thick with level tops, no beam has moved, and D97's bedding is unchanged.

**D101. Roof hatch.** There is one hatch, over the north middle room, at (9.61, 24.45).
- *Evidence:* there is no direct evidence for a roof hatch at Capernaum. The roofs have not survived, and the excavated stairs led up from the courtyards. This is a plausible guess, made for looks and use: a small way up to a roof that no stair reaches. To leave it out, remove `hatch` from `roofs` in `params.json`.
- *Opening:* 0.58 × 0.75 m, lined with four upright boards, between two beams 0.52 m apart, so no beam is cut or moved. The mud is banked up round it as a lip against rain.
- *Lid:* three planks on two battens, with no hinges and no iron. It is lifted off and leans on the lip, which lets light in. `lid.open: false` shuts it.
- *Ladder:* round rungs let through two poles, leaning 15°, standing on the floor. Furnishings keep clear of its foot.
- *Clearances:* 0.40 m or more from frame to roller, and 1.06 m to the nearest spout.
- *Export:* frame, lid and ladder are separate files (`SM_Hatch_*`). The lid is movable. The roof's collision is open at the hatch.

The walkthrough video was not rendered again, so it still shows the earlier roofs.

## Room floors and the storeroom

The user asked (2026-12-23) for floors based on research into what they were probably like, and for the small room W2 to become a storeroom. The layout, walls, roofs and outside are unchanged.

**What the sources say.** They were read as web pages, partly through summaries, not in the full excavation volumes (Corbo, Loffreda, the Gamla reports).
- *Capernaum* (Matthew J. Grey, "Simon Peter in Capernaum", https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village): living-room floors were either packed dirt or basalt cobbles. The gaps between cobbles often held broken pottery and now and then a coin. People probably sat on mats. Inside walls had no plaster.
- *Room 1's plastered floor* is late 1st century or later and has no parallel in the village (Grey), so there is no plaster at AD 30.
- *Gamla* (basalt-built, same region, to AD 67; IAA Reports, https://publications.iaa.org.il/cgi/viewcontent.cgi?article=1032&context=iaareports, and 'Atiqot, https://publications.iaa.org.il/cgi/viewcontent.cgi?article=1166&context=atiqot): beaten-earth floors, and others of fieldstones, some with a flat upper side. Storage jars and cooking pots stood in the houses. The lower part of one stepped wall "may have served as a bench or shelf".
- *Yodefat* (New Encyclopedia of Archaeological Excavations, https://library.biblicalarchaeology.org/book/the-new-encyclopedia-of-archaeological-excavations-in-the-holy-land/yodfat/): floors of levelled rock or beaten earth.
- *Not found in any source:* which room of this house had which floor, how jars stood in a storeroom, or what W2 was used for.

**D102. Which room has which floor (a guess).** *(Room 1 is an open yard since D107, with courtyard paving instead.)* Both kinds are attested, but not room by room.
- *Cobbles:* Room 1, the central room (cooking) and SE room N (the way in with wet fishing gear). These rooms get the most traffic, spills and wet.
- *Beaten earth:* the other eight.
- To change a room, edit `furnish.floor.rooms` in `params.json`.

**D103. Cobbled floors.** Irregular basalt fieldstones, 6–30 cm across, laid flat side up and close-set, with small ones filling in between.
- *Not squared:* each stone follows its neighbours loosely, with rounded, uneven corners. There are no cut slabs and no lime.
- *Relief:* the tops lie within about 1–2 cm, far flatter than the courtyards' cobbles (4–6 cm proud, D54). On the ways in from the doors they are 3 mm lower and more often polished.
- *Gaps:* dark earth, with about one small potsherd per square metre. No coins are placed.
- *Levels:* tops are about 4–5 cm up, just under the thresholds.

**D104. Beaten-earth floors.** Each room now has its own surface:
- a gentle unevenness of about ±6 mm;
- smooth, darker paths from door to door and into the middle of the room, about 1 cm lower;
- untrodden edges at the wall foot, up to 1.4 cm higher;
- a few worn hollows, and pebbles and potsherds trodden in.

There is no plaster and no raised sleeping platform. The only parallel found, at Gamla, is of unknown function.

**D105. W2 is a storeroom.** This is the user's choice. No evidence says what W2 was.
- *Taken out:* the sleeping mat with its blanket, and the rolled mat. The lamp stays, because the room has no window.
- *Jars:* five storage jars in a row along the south wall, leaning 7° against it, their bases set 4–5 cm into the earth (as D57 and D73).
- *Shelf:* one low, rough fieldstone shelf along the short west end, 1.15 m long, 0.36 m deep and 0.42 m high. It carries three jugs, a cooking pot and the lamp. Its only support is the possible bench or shelf at Gamla, so it is a guess. To leave it out, empty `furnish.shelves` and take out the items placed on it.
- *Baskets:* two at the east end.
- *Walkway:* about 0.8 m wide from the door to the shelf. The room, its walls and its door are unchanged.
- No barrels, wooden shelves or new kinds of vessel are used.

**D106. Seating things on uneven floors.** Furniture keeps its place in plan (D73). The floors are made round it, then each item is lowered onto the real surface:
- *Earth* lies flat under a mat or basket.
- *Cobbles* carry an item on their high points, tilted at most 2.5°.
- *Round-based jars and pots* are set into the earth, and no cobble is laid under them.
- *Check:* an automatic check of every item found none floating or buried. Two sleeping mats touch bulging wall-foot stones by 1.4 cm (North room W) and 2.3 cm (Room 1), as D98 already allowed.
- *Not placed:* two of W3b's stone sinkers find no room in their basket. This was already so before this change.

**Export.** Floors have their own collision height per room (`level_<room>`), and the shelf is a file of its own, `SM_shelf_w2`. The floors grew from 2,357 to 187,861 triangles, nearly all of it the cobbles (Room 1: 90,449). The whole export goes from 916,488 to 1,103,588.

The walkthrough video was not rendered again, so it still shows the old floors.

## The east courtyard

The user chose (2026-12-23) to make room 1 an open courtyard for the AD 30 house. **This overrides the spec, which asks for room 1 as an ordinary roofed room.**

*Sources, which disagree:*
- *Leen Ritmeyer* (https://www.ritmeyer.com/2022/03/): the house had ten rooms round three courtyards: a north one for most of the housework, an east one (our room 1, 5.80 × 6.45 m) for animals and a south one for fishing. The east one was open to the sky and was roofed only in the late 1st century. The page could not be opened from here, so this rests on a summary passed on by the project's assistant.
- *Matthew Grey* (Brigham Young University, https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village): calls the same space the house's largest room, not a court. Grey also says Capernaum's courtyards were paved with basalt cobbles, and that some had areas for animals.
- The excavation volumes themselves were not read. No source was found for mangers, troughs or other fittings in this yard, so there are none.

**D107. Room 1 is the open east courtyard.** It has no roof, beams, spouts or indoor floor. The plan and `params.json` → `courtyards` call it `east_courtyard`. The ids that begin `room1` or `r1_` (wall group, stair, north doorway) keep their old names, so nothing that refers to them breaks.
- *Roofs beside it:* the central room and SE room N now have their own parapets, beam ends and spouts on the sides that used to join room 1's roof (D40, D99, D100). The parapet stays open where the stair arrives.

**D108. Its walls.** The north and east walls, and the south wall as far as SE room N, carry no roof. They are courtyard walls 2.4 m high (D16) with the same bare stone tops. The rest stays at 2.8 m: the west wall, which the central room and the stair lean on, and the stretch shared with SE room N. The south wall is therefore two walls in `params.json`, `r1_south_w` and `r1_south_e`.
- *West window:* removed. A window between two open yards serves no purpose.

**D109. An animal yard.** The paving is the courtyards' rough cobbles in earth (D54), with somewhat larger stones and more bare earth, not the flat indoor cobbling.
- *Pen:* moved here from the north courtyard, following Ritmeyer's use of the courts. It now stands in the south-east corner and uses the house walls for two of its sides, so it needs only two walls of its own. It is about 2.0 × 2.0 m inside, with the same 0.9 m walls and wattle gate, and its floor is bare earth. The old spot is paved.
- *Straw:* a few loose stalks in the pen and by its gate. There are no animals, mangers or troughs.

**D110. The yard's doorway** has a wattle hurdle 1.15 m high, made like the pen's gate. It keeps animals in and lets air through. This is a guess. `fit.open_deg` swings it into the yard.

**D111. The Mark 2:4 hole is in the central room's roof,** which the stair reaches directly. It is the hidden object `roof_central_dug`.
- *Size:* about 2.3 × 1.0 m along the beams, which are all intact. The room is 3.0 m wide inside, so the hole stays clear of both parapets. It is about 3 m from the stair's arrival.
- *Beams:* the central room's beams are now spaced 0.70–0.82 m, as room 1's were (D42). With seed 1 the clear gap at the hole is 0.63 m, the same as before.
- *Cutaway:* the section view is of this roof too.

**D112. Room 1's household things.** The floor mat, low table, tableware and a lamp went to North room middle, clear of the hatch ladder, with the stone mug and a jug. One sleeping mat and one rolled mat went to North room W. The other mats, jars, jug, lamp and baskets are left out so the rooms don't get crowded.

**D113. Stair landing in the export.** The central roof's collision used to have an unbroken parapet box across the top of the stair, which would have stopped a player there. It is now open at the gap, and a landing block joins the roof to the top step.

**Checks.** All props were checked for floating and clipping: one sleeping mat still touches a wall stone by 1.4 cm (as D98 allows). The walkthrough path no longer crosses the removed roof. The video was not rendered again, so it still shows room 1 roofed.

**Export.** 83 files, 1,104,615 triangles (1,103,588 before): the yard's paving costs about what room 1's floor and roof did. Files no longer used, which may still lie in an old `export` folder: `SM_Roof_room1.fbx`, `SM_Roof_room1_dug.fbx`, `SM_Room_room1_Floor.fbx`, and from earlier work `SM_Door_door_w3_south.fbx`. The tracked `stage7_floor_room1.png` shows the old room and is no longer made.

## Woven mats and baskets

Asked for by the project assistant, as a fix to how these looked: mats and baskets used the roof's `reed` material, which up close looked like green marbled cloth.

**What the sources say**
- *Baskets:* palm-leaf basketry from Qumran, 1st century BC to 1st century AD ([Library of Congress](https://www.loc.gov/exhibits/scrolls/art2.html)). One long braid of 13 strips in 2/2 twill winds from base to rim. Its courses are joined round cords, which show as ridges. Each basket had two arched rope handles. The ropes are 3-ply, 7–10 mm thick; a loose handle is 15–20 mm. This is Dead Sea evidence, not Galilee.
- *Mats:* the Talmud names the reed mats of Usha and Tiberias, both in Galilee ([Sukkah 20](https://fuchsbergcenter.org/sukkah-daf-kaf-part-3/)). It doesn't say how they were woven, and says the Usha ones were for sitting on and the Tiberias ones were not.
- *Later mats:* a 10th-century mat from Tiberias is reported as straw wefts packed over hemp warps in plain weave ([Met Museum](https://www.metmuseum.org/art/collection/search/449682)). That page would not open for me, so this comes from the project assistant's summary. In 1943 rush mats were still loom-woven in Palestinian villages, and papyrus mats at Lake Hule ([G. M. Crowfoot](https://doi.org/10.1017/S0001972000055200)).

**D114. Mats: plain weave, undyed (a reasoned guess).** No 1st-century mat from Galilee was found in the sources, so the weave follows the later ones: 5 mm rushes across the mat, packed over cords 5 cm apart, with a cord round the edge. The floor mats, sleeping mats, rolled mats and the two doorway mats all use it (`rush_mat`). A rolled mat is a real spiral, so its ends show the turns.

**D115. Baskets: one plaited braid wound in courses.** Both baskets follow the Qumran ones (`palm_plait`, `palm_rope`), including the ridge at each join and a rope rim. The open basket has two arched handles of 15 mm rope. The braid's width, about 3 cm, is my choice, as the page doesn't give it. The fish basket keeps its shape and has no handles.

**D116. The weave follows each object.** Other materials are laid out in world space. These three use UVs made with the model, in metres, so the weave runs along each mat and round each basket at true size, in Blender and in the export. The strands are in the colour and normal maps, not the mesh. The roof's `reed` is unchanged.

**The storage jars' pale specks are intended.** They are the grit in the clay, a `specks` layer in the `terracotta` recipe, so they stay.

**Checks.** No basket or handle goes into a wall. Three mats touch wall stones, by 1.7 cm at most (as D98 allows). Export: 83 files, 1,110,735 triangles (1,104,615 before). New picture: `stage7_weaves.png`.

## Hanan's house (the player's home), stage 1: layout

**Approved by Matt on 2026-12-24** ("Build it as drawn"): crooked walls, two rooms, the shed inside the yard. Its numbers are in `presets/hanan_house.json`.

**What the sources say.** The project assistant read these as web pages or summaries, not as full excavation reports, and passed them on. I did not open them myself.
- *House type:* rooms opening only onto a yard, one lockable street door, mats in the inner doorways, one storey ([Grey](https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village)).
- *Size:* a small house at Nazareth covers about 51 m² with its courtyard (a secondary source).
- *Salting:* Magdala has four plastered rectangular pools of about 0.5 × 0.5 × 0.7 m. A link to fish is suggested, not proven ([paper](https://core.ac.uk/download/84363323.pdf)). No household-scale salting place in Galilee was found.
- *Sleeping platform:* the only parallel is a low platform of unknown use in Gamla Room 4012.

**D117. The house is invented for the story.** It follows the general house type above, not a dig. It is the design doc's "small house" (one or two rooms on a courtyard, the commonest kind, for poorer families) plus a working shed, for a family of five.

**D118. Small and simple, because the family is in debt.** Matt asked on 2026-12-24 whether the player's house should be simpler than Peter's, since the family is in debt and can't pay its taxes. It is about 11 × 11 m, 119 m², against 451 m² for Peter's block measured the same way (walls, rooms and yards). That falls between the Nazareth house and the design doc's small compound (15 × 17 m). The written specs' 14 × 13 m and the design doc's 18 × 24 m are both set aside.

**D119. Where it stands.** West of Peter's house, across the west lane, as in the design doc's Map tab; the written specs put it to the east. The shed is inside the yard, as in the specs; the Map tab has a separate shed on the shore. Matt settled both when he approved the plan on 2026-12-24: west of Peter's, shed inside the yard.
- *Position:* the south-west corner is at world (-15.5, 0). The target was about -15.4; the extra 0.1 m keeps the east wall off the lane's edge, even where that edge wavers most. The lane is unchanged.
- *South lane:* a new, slightly crooked lane 2 m wide runs past the south wall and joins the west lane.
- *For stage 8:* Peter's terrain is only flat near his house, so the flat area must grow to take in this one.

**D120. Rooms and walls.** Walls are 0.5 to 0.6 m thick (D128). Rooms are 2.5 m high (Peter's are 2.8 m) and yard walls 2.3 m.
- *Main room:* about 6.7 m long inside, 2.3 m deep at the west end and 3.2 m at the east; 18.6 m². Door in the south wall, 0.9 × 1.8 m.
- *Brothers' room:* about 2.3 to 2.4 × 5.1 m inside, 12.1 m², no window. Its door is in the west wall onto the yard; there is no door between the rooms. The two rooms share one wall, which closes the useless 0.5 m gap in the written specs.
- *Window:* only one, high in the main room's west wall. Its sill is at 1.7 m, a little under the usual 1.8–2.2 m, so that a lintel still fits under the lower roof.
- *Yard walls:* they close every open side, including the west side (y 3.5–7), which the written specs leave out although they say there is no other way in.

**D121. Roof steps.** 15 steps of 0.199 m reach the roof's mud top at 2.98 m, which is the wall height plus the same beams, reeds and mud as Peter's. The flight is 0.8 m wide and 4.44 m long, climbs west along the main room's south face, and starts about 0.4 m clear of the door. The top step is 0.8 m deep, because the climber turns right there onto the roof. At Peter's the climber walks straight on, so stage 3 must learn to open the parapet at the side. The roof has about 18 m² free inside the parapets beyond that step, enough for flax mats over a man lying down.

**D122. Salting shed (a guess).** A lean-to with a reed shade on poles, open to the north. The two small basins are about 0.65 m square outside, scaled to the Magdala pools.

**D123. The hiding space.** About 2.0 × 0.6 m of clear floor against the south wall, reached by a gap of about 0.65 m at the east end of the jars. (The ledge was shortened by 7 cm at stage 9, D176, because the finished stones left only 58 cm.) Household storage jars are only 0.56 m tall, too low to hide a crouched man, so the row of six stands on a stone ledge 0.85 m high. For a man up to 0.9 m high in the western part, about 99% of sight lines from the shed's open front are blocked. The rest are slits between the jars' bases, which stage 5 can close with a net or sacking. The ledge is invented.

**D124. Main room floor.** The sleeping area at the west end is about 2.1 × 2.4 m, room for three mats, and only 0.12 m high (a guess, from the project specs). A clear circle 2.3 m across is kept for five people to eat. The hearth is in the north-east corner; with no north window its smoke leaves by the door and the west window.

**D125. Brothers' room floor.** Two mats of 0.7 × 1.8 m lie side by side, the eastern one over the loose floor stone.

**D126. Yard.** Tabun, hand mill, water jar, one drying rack, and the goat tether and lamb pen together in the south-east. The fig tree fits without blocking a path, so it stays. Two repairs are marked: a patch of newer stones in the brothers' room's south wall, and a bulge in the west yard wall braced with a post. Both places are my choice: they can be seen from the yard and are out of the way.

**D127. Presets and checks.** `--preset` picks the house. `params.json` stays Peter's house and the shared settings; a file in `presets/` is laid over it and must bring its own walls, openings, labels, yards, stairs, roofs and ground. A preset stops at its own `max_stage`, because later stages would still use Peter's contents. Every build of this layout measures the paths, clear floors, hiding space, roof and angles (`house/checks.py`). It stops if a path is under 0.8 m, a floor that must be clear is not, the flax mat doesn't fit on the roof, the house touches a lane, or a corner is within 1° of square.

**D128. Nothing is square.** Matt asked for this on 2026-12-24: Peter's rooms aren't square, and a square house next to his would look too perfect. The first drawing was made of rectangles and is replaced.
- *Measured from the wall centrelines in `params.json` and the preset, in degrees:*

| | Peter's house | Hanan's house |
| --- | --- | --- |
| Corners, off 90° | 0 to 11.0, median 0.4 (43 corners) | 1.1 to 11.4, median 5.3 (15 corners) |
| Facing walls of a room, off parallel | 0 to 7.9, median 1.6 (24 pairs) | 1.9 to 7.9, median 6.2 (5 pairs) |

- *Same range, but no square corners:* many of Peter's inner corners were drawn as exact right angles, which is why his median is low; his outer walls are the crooked ones. Hanan's house is small, so nearly all its walls are outer walls.
- *Why it is crooked (invented):* the main room came first. The brothers' room was added when the sons grew, at its own angle, so the north wall bends where they meet and the shared wall bends beside the main room's door. The yard walls came last: the east one leans with the west lane's edge and the south one runs along the south lane. The shed's wall is the crookedest.
- *Fittings:* the steps, basins, wall patch, platform, jar ledge and hiding space follow the real walls. The mats, basins and drying rack are each turned a little.
- *Corners:* walls that meet share one slanted cut, so there are no gaps or overshooting ends. Peter's walls still use the older square ends.
- *For later stages:* the stone walls now follow the slanted ends and thicknesses (D129); the roofs (stage 3) still have to.

## Hanan's house, stage 2: stone walls

**Not approved yet.** Numbers are in `presets/hanan_house.json` under `stone_walls`; what isn't there comes from Peter's.

**D129. Same way of building as Peter's, but poorer.** D26 to D35 still hold: uncut basalt fieldstones in mud.
- *Evidence:* Matthew Grey (https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village) describes Capernaum's house walls as basalt fieldstones of various sizes, not chiselled to fit, held with pebbles and a mortar of marly soil, water and straw, with no plaster inside, and too weak for a second storey. The project's assistant read this as a web page, not as an excavation report.
- *Poorer (a guess, from the project specs):* stones are smaller and rougher, courses less even, more mud shows, and wall tops waver by up to 5 cm on the rooms, 9 cm on the yard walls and 12 cm in the shed. Only corners and door edges get bigger stones, and they are less squared than Peter's.
- *Shed and jar ledge:* the roughest work, with more tilted and uneven stones.
- *Beams:* wooden lintels over the three doors, a rough basalt slab over the one window.

**D130. Crooked corners.** Stones and mud near a corner slant to follow the wall they meet. The mud core is bent by the same rule as the stones, so none come loose from it.
- *Corner stones:* every outside corner has its own stack of rounded, blocky fieldstones, 0.18 to 0.32 m high, shaped to the corner's real angle. The long side (about 0.5 m) lies along one wall, then the other. The first version bent the walls' own stones round the corner, and they looked like bananas.
- *Free ends:* the shed wall and the jar ledge end in the same kind of stones: one right through the wall, then two side by side.
- *Mud:* worn round at corners, free ends and doors, with an uneven radius of 8 to 15 cm, so no straight mud edge shows. Small stones fill what is left.
- *Door moved:* the brothers' door sits about 0.1 m further south than in the approved plan, so that its lintel rests on wall at both ends. Paths are still at least 0.86 m wide. The stage 1 pictures are redrawn.

**D131. The later room (a guess).** On the outside of the north wall, where it bends, a straight joint runs from the ground to the top. The main room's old corner stones are on one side and the brothers' room's stones stop against them, with their own course heights and nothing interlocked. The old corner stands about 5 cm proud. Mud closes the joint, so there is no gap through the wall. No source found describes how additions were joined.

**D132. Wall patch (a guess).** About 1.3 m wide and 1.5 m high in the brothers' room's south wall, facing the yard: smaller, lighter stones in paler, fresher mud, with an uneven edge. It is on the outer face only. No source found describes repairs.

**D133. Bulge and post (a guess).** The west yard wall leans into the yard by up to 11.5 cm, fading to nothing about 1.2 m away on each side. The whole thickness moves, mud included. A rough pole planted 0.3 m deep leans against the stones where it is worst. The low-poly wall has the same bulge.

**D134. Checks on the stonework.** Every build of this house runs `house/stone_checks.py` on holes, doors, windows, lintels, loose stones, bent corner stones and overlaps, and says so if any but the last fails (it does not stop the build).
- *Result:* no holes at walls, corners or the bulge; doors at their planned 0.9 and 1.0 x 1.8 m, window 0.30 x 0.49 m; nothing in a lintel; no loose stones. All 107 corner stones are convex (deepest hollow 0.03 mm). In a sample of 1,500 stones, 1.3% are more than a third sunk into a neighbour (Peter's: 7%).
- *Peter's house is unchanged:* object for object, stages 3, 5 and 7 match the version before this work.

**D135. Hanan's roofs: Peter's layers, poorer.** Matt approved the stone walls on 2026-12-24. D37 to D45 and D99 to D100 still hold: log beams, reeds, rolled mud, a moulded parapet.
- *Evidence:* Nazareth Village, a modern reconstruction (https://nazarethvillage.com/about/research-and-archaeology/the-houses/roofs), describes trunks as beams, woven cane, wet earth and straw, then dry earth, rolled; each year after the first autumn rain the roof is rolled again, the parapets repaired and the mud renewed. Traditional Palestinian mud and brush roofs also needed yearly upkeep (https://english.noonpost.com/p/how-the-palestinian-peasant-built). The project's assistant read these as web pages. They are modern or later parallels, so the wear and patches are reasonable guesses, not finds.
- *No tar on the beams:* there is no 1st-century evidence for it here.
- *Heights:* wall top 2.5 m, roof mud 2.95 m at its edge. The mud beds 12 cm down into the wall tops, because their stones are uneven.
- *Beams:* 19 logs, 12 to 17 cm thick, more crooked than Peter's, 0.5 to 0.7 m apart. They are shared out along the two walls that carry them, so they fan between walls that are not parallel. Ends stick out 3 to 24 cm. Over the steps they are cut back flush, so nothing catches a climber.
- *Sag:* beams, reeds and the mud's underside hang up to 3.5 cm in mid-room. The top still rises about 7 cm to the middle, so it drains.
- *Not built:* no hatch and no dug-through roof.

**D136. Patches, parapet, spouts and roller (guesses).**
- *Patches:* three re-mudded places with crooked outlines, 0.9 to 1.4 cm proud: a clearly newer light one and a darker one on the main roof, a faint one on the brothers'.
- *Parapet:* 0.47 to 0.59 m high as built, one band round both roofs, through the bend in the north wall and the inside corner by the doors.
- *Spouts:* two on each roof. The main roof's both drip on the north side, the brothers' on the north and the east lane. The nearest one to a door, the steps, the shed or the tabun drips more than 2 m away.
- *Roller:* basalt, 0.48 m long, by the north parapet, 5.6 m from the landing. The 2.0 x 1.2 m flax mat still fits.

**D137. Roof steps.** 15 steps, rising 17 to 23 cm each as built, laid like the walls, with a landing 0.8 m deep. The parapet is open 0.92 m on the north side of the landing, so the climber turns right onto the roof.
- *Wider:* 0.88 m instead of 0.8, since the house wall's stones and mud stand up to 7 cm into the flight. That leaves 0.81 m clear. The path to the steps is still 0.90 m. The stage 1 pictures are redrawn.
- *Far end:* it stands free, so it is a stone face too, with blocky corner stones as in D130.

**D138. The shed's reed shade (a guess).** Front yards had shade under trees and trellises (the second page in D135, a later parallel). No find shows a shade over a work shed.
- *Build:* two forked poles where the plan had them, a cross pole, six thin rafters resting on the back wall, two loose layers of reeds, and long canes on top tied with cord.
- *Fall:* gently toward the yard. Headroom is 2.09 m at the lowest.
- *Light:* about a quarter of it is open to the sky, counting the strips beside the walls.

**D139. Who can see the hiding space from above.** From the steps and the roof, about 1% of sight lines to the crouched man get through, 4 to 5% from the worst spot. The jars and the ledge do most of the hiding, so the jars must stay in place; the shade only helps a little.

**D140. Checks on the roofs.** Every stage 3 build of this house runs `house/roof_checks.py`: gaps between walls and roof, anything poking through the mud, beam ends, parapet height, the climb, loose step stones, spouts, flax mat and roller, headroom and sight lines. It says so if any fails (it does not stop the build). All pass. Two builds with the same seed are identical, the stage 2 walls have not changed, and Peter's house matches object for object at stages 3, 5 and 7.

**D141. Hanan's street door.** Matt approved the roofs, steps and shade on 2026-12-24 and asked for the doors and the yard to follow without a stop. The fittings follow D47 to D51, plainer.
- *Evidence:* Grey (above) describes one lockable street door with threshold and jambs, and inner rooms closed by a mat or curtain.
- *Leaf:* rough boards on wooden pivots, one board a paler replacement (a guess), chinked like Peter's (D49). It is shown shut.
- *For the game:* the leaf is its own object and its origin is the foot of its pivot. The bar is its own object with the same origin: it slides back 10 cm, out of its socket, before the door can turn. The mud packing round the frame and the threshold are separate too. The timber over the door stays part of the wall.
- *Swing:* it opens a full 90 degrees into the yard and touches nothing. For that the leaf reaches only 0.8 cm behind its turning axis; Peter's, at 3 cm, was not tested for this.

**D142. Door mats and thresholds.** Worn rush mats on rods, with wavy sides, dirt low down and ragged hems (a guess): the main room's is rolled partly up on two cords, the brothers' hangs down. Threshold tops are 4.7 to 4.9 cm above the ground, so nobody trips.

**D143. The one window.** *(The shutter is superseded by D167, a cloth cover; two more windows came with D166.)* Splayed like Peter's (D51), with one plain board shutter, open against the slant. The shutter comes from Hanan's own spec; Matt wanted none on Peter's for now (D50). The splay only trims the stones beside the window; none was removed, and every other stone is as approved.

## Hanan's house, stage 5: yard and shed

**D144. The yard, and what the sources say.** Read as web pages, not full excavation reports. Grey (above) describes courtyards with ovens, grinding stones and animals. The Magdala project page (https://www.anahuac.mx/mexico/EscuelasyFacultades/educacion/sites/default/files/inline-files/The-Magdala-Archaeological-Project.pdf) reports pottery tabuns ringed with stones, and compacted-earth floors. No direct 1st-century evidence was found for a family fish-drying rack, a lamb pen or salting basins in a Galilee home, so those three are guesses. The models are Peter's (D52 to D62), smaller and plainer.

**D145. Floor.** Packed earth, with worn basalt cobbles only on the busy paths (street door to rooms, steps and shed) and round the water jar. It falls about 3 cm to the street door; more would bury the thresholds. How the cobbles are spread is a guess.

**D146. Yard things.** Places follow the approved plan.
- *Tabun:* 0.76 m across, ringed with small stones where there is room, with soot and an ash patch.
- *Hand mill:* one rotary mill on a mat on the ground. *Water jar:* one, set in the earth and leaning on the wall. *Brushwood:* a small stack.
- *Fig tree:* 2.7 m high. Its crown stays inside the plan's circle and spreads only above 1.9 m.
- *Animals:* a goat stake with rope and feed, and a pen of low wattle hurdles with straw. The animals are game characters and are not modelled.
- *Drying rack:* 1.5 m long, with one patched net and a few split fish.

**D147. The shed.** Two chipped, plastered basins with a salt crust and salt left in one; six storage jars on the ledge, each a different shape, two with chipped rims; a basket of salt and one of fish. All of it is a guess apart from the basins' size (D117 on). Old sacking is pushed between the jars' bases and hangs over the ledge, because it closes the slits a searcher would look through.

**D148. The hiding space.** It stays clear at 2.0 x 0.6 m. For a crouched man up to 0.9 m high, the share of sight lines that get through (all lines, then the worst single spot). The check measures against an invisible box of that size, not a model:

| Seen from | All | Worst spot |
|---|---|---|
| Shed's front | 0.1% | 1% |
| Yard | 0.0% | 1% |
| Roof steps | 0.2% | 1% |
| Roof | 0.3% | 2% |
| Inside the shed | 1.0% | 8% |

Without the sacking the worst spots are 4 to 6% (11% inside the shed). Each jar is its own object, so moving one opens the view. Anyone who walks round the ledge's open end sees him.

**D149. The player's secret spot.** Matt asked for it on 2026-12-24. One of the wall's own stones, in the brothers' room's north wall beside the player's mat and about 0.5 m up, is loose. Behind it is a mud-lined hollow of 0.25 x 0.18 x 0.20 m, with 0.29 m of wall left behind that. Shut, its only clue is a wider, crumbly joint. Eleazar keeps the loose floor stone under his own mat. *Evidence:* coins in a leather pouch were found hidden in or behind a kitchen wall at a roadside station on the ancient Nahal Tirzah road (University of Haifa and Zinman Institute, December 2024; read in a news report, https://www.yahoo.com/news/2-000-old-miracle-coins-124515366.html). This spot is invented.

**D150. Washing place.** Matt asked for it on 2026-12-24. A slightly dished basalt slab beside the water jar slopes to a small pebble soak-away, with a clay basin and a stone cup on it. *Evidence:* Grey says Capernaum's houses had stone vessels, mostly cups, for purity washing, and that no ritual baths were found there. The slab, basin and drain are guesses. It is marked on the plan.

**D151. A place by the door.** Matt asked for it on 2026-12-24. Just inside the brothers' room is a mud-lined niche, 0.25 x 0.25 x 0.20 m and 1.2 m up, holding a clay lamp, with two wooden pegs in the mud joints beside it. The pegs are empty: bag and knife are game items. *Evidence:* a wall niche about 0.4 m wide at Gamla; the pegs come from the project spec.

**D152. Objects and checks.** Everything that can be moved is its own object with its origin at the middle of its base. Every stage 5 build runs `house/yard_checks.py`, and all of it passes: the street door opens 90 degrees, paths past the real objects are 0.86 to 0.90 m wide, nothing hangs in the air or runs into anything else, and the hiding space is clear. The hollows trimmed 12 stones of the brothers' room and took out 3, one of which is the loose stone; no hole goes through. The other walls, and Peter's house at stages 3, 5 and 7, are unchanged. Plaster, salt and sacking need materials of their own in stage 6.

### Hanan's house, stage 6: materials

**D153. Same materials as Peter's.** Basalt, mud, reed, mat, clay and rope use the recipes of D63 to D73 unchanged, so the two houses look like neighbours. New recipes are plaster, salt and sacking, plus a greyer, more weathered wood and timber for this house. A preset can swap one material for another (`materials.swap`); Peter's house swaps nothing. *Evidence:* D63 to D73. The greyer wood is a guess for a poorer family.

**D154. Repairs look fresher.** The replaced door plank keeps its paler, warmer wood, and the mud of the wall patch and of the newest roof patch is lighter than the old mud round it. *A guess* from the project spec.

**D155. Mud wash inside.** The lower 1.2 m of the inside walls has a thin, uneven mud wash, brushed on and worn off the stones that stand out, so the basalt still shows. It is colour only: no stone was moved. *Evidence:* the project spec asks for it. Grey found no inside plaster at Capernaum, so this is a wash of the same mud as the joints, not plaster, and a guess.

**D156. Marks of use.** Soot rises above the hearth, the tabun and the lamp niche. Salt lies in broken tide marks round the two basins and on the wall behind them. The ground is damp round the washing slab and the water jar, and darker and smoother along the trodden ways to the doors, steps and shed. Mud splash stains the foot of the walls. Each mark has a place, size and strength in `materials.grime.stains`. *Guesses*, following how each thing is used.

**D157. Baking.** Only the five new recipes were baked; the maps stay out of git, like the others. The marks and the wash depend on place, so they are in the Blender scene but not in the tiling maps: in Unreal they need decals or vertex colours.

### Hanan's house, stage 7: floors and household things

The evidence below was read as web pages or summaries, or is carried over from Peter's house. *Grey* is the BYU page cited under D117. *Furnishing sets* and *Household props* are tabs of the design doc and hold general knowledge or story needs, so what rests on them alone is a guess.

**D158. Floors.** Both rooms have beaten earth, made as in D104: trodden ways, low hollows, untrodden edges, a few pebbles and sherds. The trodden ways stay level to about 3 cm. The shed keeps the yard's packed earth from stage 5. The main room's west end is a packed-earth sleeping platform about 0.12 m high with a soft, worn edge. *Evidence:* earth floors, D104. The platform is a guess with one weak parallel, the unexplained low platform in Gamla Room 4012 (see the notes from D117 on).

**D159. Eleazar's loose floor stone.** A flat stone over a small mud-lined hollow, under his mat and blanket. It is its own object and sits shut. *Evidence:* the project spec asks for it; coins hidden in a wall at a roadside station (D149) show that people hid valuables in buildings. The player's loose wall stone (D149) now carries the same mud wash as the stones round it, because it stood out without it.

**D160. Main room.** Three rolled mats and folded blankets on the platform, a small clay doll by Tamar's, and an undyed curtain drawn aside on a pole let into the mud joints. A low table stands on a mat with Tamar's bowl on it. Along the walls: a pegged chest, a shelf with five bowls (one chipped and cracked) and four cups, two lidded storage jars, a half-empty sack, baskets of lentils and dried figs, a stool, a broom, firewood, a string of onions, a cloak and a water skin. Three hearth stones hold a cooking pot. *Evidence:* Grey for local pots, jugs, bowls, cups, stone cups and little furniture; Schwartz for a curtain screening a sleeping area (https://lisa.biu.ac.il/files/lisa/shared/Shofar_Jesus__Schwartz_corrected.pdf, cited in the design doc and not opened by us). *Guesses:* everything else, from the two tabs. The doll is a plain toy without a face.

**D161. Brothers' room.** Two mats with a blanket each, two oars and a rolled spare sail on wall pegs, a net heap, a net half mended with its wooden needle, a bowl of eight sinkers, a string of wooden floats, a stone anchor and a fish basket. The two pegs by the door stay empty (D151). *Evidence:* the fishing gear follows Peter's. Keeping it in the bedroom, and the needle's shape, are guesses.

**D162. Shed, yard and roof.** *Shed:* a gutting board across one basin with a knife on it, a wooden scoop in the salt and a second fish basket. *Yard:* a hollowed kneading trough, a bucket hollowed from a log with a rope, flour on the mill and a sitting stone by the street door. *Roof:* a mat of drying flax, 2.0 x 1.2 m and 0.34 m high, and two small wedges that keep the roller still. *Evidence for the flax:* Joshua 2:6, where Rahab hides two men under stalks of flax laid out on her roof. It is a much older story, but it shows the custom. The rest are guesses.

**D163. Poor, not destitute.** The set sits between the doc's "poor" and "ordinary" sets, plus the fishing gear and one child's things. There is no glass, barrel, chair, raised bed, iron hinge or imported pottery. The only iron is the knife blade.

**D164. New models.** `house/household.py` holds 32 new builders that any house can use, and `house/home.py` sets things down: each is lowered until it touches, or pushed back to its wall, so nothing is placed by eye. Peter's models are reused at other sizes for mats, table, bowls, cups, jugs, pots, jars, net heap, sinkers and baskets. Every thing is its own object with its origin at the middle of its base; what hangs has it at the hook. New materials are leather, produce, flour, iron, flax, and plainer wool and linen for this house.

**D165. Checks.** Every stage 7 build measures these, and all pass:
- Nothing runs into anything else, hangs in the air or is sunk in the floor.
- Clear ways are at least 0.84 m wide from the main door to the hearth and the sleeping place, and 0.85 m from the brothers' door to both mats and the player's loose stone.
- Five people fit round the table with 0.53 m clear each.
- No household thing that burns is within 1 m of the hearth or the tabun. The stage 5 brushwood stack and the mill's mat are closer to the tabun than that, and were left as approved.
- Both loose stones are free, the street door opens fully and the hiding space's sight lines are as in D148.
- The same seed gives the same build. Peter's house and Hanan's stage 5 match their earlier builds exactly.

## Window covers, and two more windows for Hanan

**D166. Two more windows for Hanan.** Matt asked whether more could be put in. Both are the size and splay of the first (0.3 x 0.5 m, sill at 1.7 m).
- *Main room, north wall* (`win_main_north`, x 4.5): Hanan's own spec asks for a high window there. It is 0.6 m clear of the nearest roof spout's drip, above the shelf, and its cloth keeps 0.2 m to the side of the shelf lamp.
- *Brothers' room, east wall* (`win_brothers_east`, y 9.08): looks onto Peter's west lane, between the oars and the corner. With the sill at 1.7 m a passer-by sees roof beams, not the room.
- *Let in, not rebuilt:* each is cut into the finished wall, as one would do it in a standing house: the stones in the way come out, their neighbours are dressed back, and a sill, squared jambs and a lintel go in. 96% of the main room's stones and 94% of the brothers' are exactly as approved; the other walls, the shed and the hiding space are untouched. Pegs for the shelf, oars, sail and onions moved by a joint at most.
- *No window elsewhere:* the shared wall, the yard side and the shed have none.

**D167. Cloth covers for Hanan's windows.** Matt's choice: wood for Peter's, cloth for Hanan's. *Evidence:* a window plug tied on and hanging is discussed in Mishnah Shabbat 17:7 (R. Eliezer, late 1st century), which does not say what it was made of; Nazareth Village thinks both wooden shutters and fabric or skin covers probable for winter, and is still looking into it. So a cover is likely, and wood or cloth is a choice, not a finding.
- Each is worn wool or undyed cloth, patched and frayed, looped to a peeled stick lying on two pegs on the room side. The three differ in tone and patches (a guess).
- Each has two states with the same hook: drawn to one side and tied (day), and hanging shut (night). The shut one is kept in the collection `home_other`.
- Shut, each hangs 8 to 10 cm below the sill, so no strip of light shows under it.

**D168. Board shutters for Peter's windows.** Two or three planks and two battens, turning on wooden pins let into the sill and lintel, no iron. Four stand open; `win_w3b` and `win_n_east` are shut (which ones is a guess).
- Each is its own object with its origin on the hinge line, and opens 90 degrees into the room side of the opening. Square to the wall, it also clears the straight window sides of the low-poly walls.
- Shut, each fills its window but for 3 mm on either side. Where the stones beside the window stand a little back from its edge, sky still showed past the leaf, so a thin lath is wedged upright behind each side of it. Only a hairline of light is left. *A guess:* no such lath has been found.
- Turned through the full swing in 5-degree steps, none touches the stones, the low-poly walls or anything in the rooms. The pins alone go into the stone.
- Everything else in Peter's house is exactly as before: each shutter draws its own random numbers.

**D169. Looked at from every side.** Matt asked on 2026-12-24 to move the camera about "to make sure there are no errors". Hanan's house was photographed from about 190 places: all round at eye height and from above, along the foot of every wall, inside each room with the roof on, up the steps, along the parapets, and close to every joint and object. What was wrong, and what was done:
- *Fig tree:* rings showed at the branch joints and leaves floated beside them. The wood now grows in one piece and every leaf has a stalk on a twig.
- *Curtain, cloak, blankets:* edges were square and the cloth was as stiff as board. They now fold, sag and hang unevenly. The curtain's folds are few, wide and unequal, not a row of ripples.
- *Family boat:* it looked newly built. See D172.
- *Far shore:* a dark gap showed between the lake and the hills. The far land now slopes down to the water.
- *Spare sail:* looked like a sausage. It is now creased cloth with spiral ends and knotted cords, resting on its pegs.
- *Nets, sack, water skin, bucket, roof roller:* flat facets showed. They are rounder, and netting lies over the heaps. The bucket also looked transparent and is darker at the foot.
- *Tabun:* the mouth was stepped and its soot was square. It is now an arch, and the soot follows it.
- *Mud joints:* the cracks looked like netting. This house has its own softer mud.
- *Flax:* the mat showed bare at its ends. Stalks cover it.
- *Goat pen:* the lashings were loose hoops. They are tight, and the rods bend. The goat has more to eat.
- *Thresholds:* straight slabs with floor showing through. They are worn, with uneven edges, and stand 4 to 6 cm above the floor.
- *Loose wall stone:* its pocket was square. It now follows the stone's outline.
- *No holes, gaps or floating things* were found. The mug's facets stay: such mugs were cut with a knife.
Pictures from the last round are in `renders/hanan/inspect_*.png`. The same outside and roof round of Peter's house found no holes, gaps or floating things. Two small things were left as they are: his roof rollers show facets, and a few cobbles trail past the south edge of the paving.

### Hanan's house, stage 8: setting and light

**D170. Where it stands.** Across Peter's west lane, its south-west corner 15.5 m west of his origin, not turned. The ground is made level under Hanan's plot in this preset only (`setting.flat_boxes`); Peter's own terrain is unchanged. Peter's real walls and roofs stand across the lane. *A guess* from the story: no such house is known there.

**D171. Lanes.** Beaten earth, with two worn ruts, wandering edges that run out into the ground and a few small stones, and no footprints. The west lane goes on down towards the shore, the crooked south lane passes the street door, and a path goes from there to the family's boat. *Evidence:* the unpaved lanes of D76. The south lane and the path are guesses.

**D172. The family's boat.** Drawn up about 30 m south of the house, bow up the beach. It is the Galilee boat of D78 (8.2 x 2.3 m), as an older boat, same shape: grey planks of uneven tone, black pitch in the seams and up to a wavering waterline, nailed patches in three other woods, and a furled sail whose loose edge hangs between its ties. *Evidence:* the Galilee boat was itself much repaired, with many kinds of wood (general knowledge; no source opened for this). The family owns this one boat. The neighbouring boat, jetty and awning are Peter's.

**D173. Times of day.** Dawn (sun 5° up in the east, over the lake), midday, and night. The day picture of the main room is taken in the morning, when no sun falls straight through the door. At night three oil lamps burn, coals glow under the cooking pot, the moon is weak and bluish, and the window cloths hang shut. The night pictures are exposed much longer than an eye would see, so that the game artist can read them. Brightness is by eye, not measured.

**D174. Pictures and checks.** `render.stage8` holds every view and its time of day; `--views name,name` renders some of them. Rooms by day need a much longer exposure than the yard, because the windows are small and high. There are no people in any scene. All stage 3 to 7 checks still pass with the setting in place.

### Hanan's house, stage 9: export for Unreal

**D175. What is exported.** To `export/hanan/`, never into Peter's `export/`. Conventions are Peter's (D103 and after): centimetres, pivots at the base, `UCX_` collision, low-poly walls with their stones baked into normal maps.
- *One frame for both houses:* positions are measured from Peter's origin, so both exports can be placed without any offset. Hanan's own corner is at (-1550, 0, 0) cm, not turned.
- *Nothing twice:* a thing that has the same shape as one in Peter's export (to 1.5 mm, after stretching) uses his file, and the manifest names it.
- *Separate and movable:* the street door and its bar (both turn on the hinge line), the two loose stones, every jar, the flax, and all other loose things. Each window cloth has an open and a closed mesh.
- *Soot, salt, damp and trodden earth* are masks in the vertex colours (red, green, blue, alpha), because tiling maps cannot hold them. On the walls they are baked in, with the mud wash. The masks are smooth: Unreal's material has to break up their edges.
- *Peter's export* gains only his six shutters, one file each, pivot on the hinge line, and the laths they close against, in one fixed file (`SM_ShutterStops`, no collision).
- The files have not been opened in Unreal.

**D176. Walked through.** A script moves an upright cylinder 1.8 m tall and 0.6 m wide through the exported collision, from the lane to every room, the shed, the hiding space, the steps and both roofs; then a crouched one 0.9 m tall. It also checks that the shut street door keeps the player out. Places are in `export.walk`.
- It found the hiding space closed off: a basket of fish stood in the way in, and the gap past the jar ledge was 58 cm. The basket now stands by the gutting board, and the ledge ends 7 cm earlier.
- The old sacking had then been left sticking out 24 cm past the ledge's stones, with nothing under it. It now folds over the ledge's end and hangs there almost to the floor, as a flap without collision that the player brushes past. It has its own coarse plain weave (`sackcloth`), threads 6 mm wide, dark brown like goat hair. *A guess:* goat-hair sackcloth was common, but nothing shows it used like this.
- On the level the player may step up 25 cm. On the roof steps he needs Unreal's own default of 45 cm (Max Step Height): the treads are only 26 cm deep, so his body, 30 cm from middle to edge, touches the second step up while he stands on the first.
- With that done, a player up to 62 cm wide gets through to the back of the hiding space. Seen from outside it is as well hidden as before: 0.1% of sight lines from the shed's front get through, none from the yard, 0.2% from the steps, 0.3% from the roof and 1% from inside the shed (8% from the worst spot there).
- The doorways are 1.8 m high, as tall as the player, so the collision over them starts 14 cm higher.
- Crouched, a player sticks out of the flax, which is 34 cm high. He has to lie down.

## Village houses

### Type D-small: five small houses, floor plans (stage 1)

**D177. What these plans are.** The five plans are our own designs, built from the evidence below. None is a copy of an excavated house. The type itself (one family, about 7 x 8 m with its yard, one or two rooms at the back of a small yard, one storey) comes from the project's house list, and its size is an estimate.

*Found or written down (what the plans rest on):*
- *Room sizes.* Mishnah Bava Batra 6:4, written about AD 200, gives a small house as 6 x 8 cubits and a large one as 8 x 10. R. Akiva allows 4 x 6 for a newlywed son or a widowed daughter; R. Ishmael calls that size a cattle shed. The height is half of length plus width. [Text](https://www.jewishvirtuallibrary.org/tractate-bava-batra-chapter-6). It is a rule about contracts, about 170 years later than our date, not a measured house.
- *Floor area.* A typical Galilean house held five to seven people in 15-20 m2, perhaps with an upper or side room; fieldstone, mud, wood for doors and roofs, earth floors; people slept on mats. [Fiensy and Strange, Galilee 1-2, conclusions](https://jamestabor.com/wp-content/uploads/2018/07/Fiensy-and-Strange-Galilee-Vols-1-2-Conclusions.pdf).
- *A small house with its yard.* One in Nazareth had about 35 m2 of rooms (377 sq ft) and 51 m2 with the yard (546 sq ft). At the Sisters of Nazareth site a stairway led from the yard to a flat roof. Yard walls stood at least 2 m high. [Article](https://thewaterfieldsjournal.substack.com/p/nazareths-houses-village-layout-and), a secondary source.
- *Capernaum.* Basalt fieldstone, one storey, no inner plaster in the walls sampled, a lockable wooden door from the street into the yard, mats or curtains in most inner doorways, windows high in the wall, crude stone steps to the roofs, ovens and hand mills in the yards, some animal pens. [Grey](https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village).

*Guessed:*
- A cubit of 0.46 m, so 6 x 8 is about 2.8 x 3.7 m, 8 x 10 about 3.7 x 4.6 m and 4 x 6 about 1.8 x 2.8 m.
- Every outline, angle and position, who lives in which house, and the oven, mill, jars and mats (stand-ins for now).
- *Room height 2.4 m.* The Mishnah's rule would give 3.2 m for a 6 x 8 room. We stay near Hanan's 2.5 m, because the Capernaum walls were weak and high walls would make the steps too long for these yards. Yard walls are 2.1 m.
- *Windows.* One to three small high ones in each house. The Nazareth article notes that no window has been found in a first-century wall there, so even these are a guess for the poorest houses.
- *Ladders.* The pages above speak of stone steps only. Ladders in houses 1 and 3 are our guess for people who had no room or money for steps.
- *The reed lean-to, the straight joint, the fallen outhouse and the walled-up doorway* are our own ways to show use and age.

**D178. The five houses.** Sizes are the widest outside measures; areas include walls and yard. Room sizes are the usual distance between facing walls, since no room is square.

| | House | Over all | Rooms inside | Way to the roof |
|---|---|---|---|---|
| 1 | The widow's | 7.2 x 7.8 m, 47 m2 | 2.8 x 3.8 m | ladder |
| 2 | The new couple's | 6.9 x 8.4 m, 50 m2 | old 2.8 x 3.8 m, new 1.9 x 2.8 m | 12 steps along the yard wall |
| 3 | The laborer's | 6.4 x 8.4 m, 46 m2 | 2.5 x 5.7 m | ladder |
| 4 | The corner house | 7.3 x 8.4 m, 45 m2 | 2.7 x 4.0 m, store 1.8 x 3.0 m | 12 steps in the angle |
| 5 | The old house | 7.3 x 8.4 m, 52 m2 | 3.6 x 4.5 m | 12 steps along the room |

- The new couple's second room only touches the old wall, so a straight joint shows. Its size is the one R. Akiva allows for a newlywed son.
- The laborer's house has a wall of its own on the plot's edge, without openings, so it also stands without the neighbour. A neighbour must be placed against it.
- The Nazareth article gives 2.5 m as the width beyond which a room needed a post. We use it as a reason for the old house's post, not as a rule: our beams already span more in Hanan's and Peter's houses.
- Steps rise 24 cm each with 25 cm treads. In houses 2 and 4 the second roof is reached over the first.
- All five differ from square by at least 1 degree at every corner.

**D179. Checks.** Each plan is refused unless a player 0.6 m wide can walk from the street door to every spot of floor he fits on (narrowest way 0.73 m), every roof has a way up, and the house stays inside a plot of 7.5 x 8.5 m, so two fit side by side on a 15 x 17 m plot. Doorways are 1.8 m high, as tall as the player, so the collision above them must start higher, as at Hanan's (D176).

**D180. Shared settings.** `presets/shared/village_base.json` holds what village houses have in common; a preset names it with `"base"` and holds only its own layout. `presets/sheets/dsmall.json` describes the three pictures. Peter's and Hanan's houses do not use these files, and their stage 1 is unchanged, object by object.

**D181. Placing, turning and mirroring.** A house's origin is the south-west corner of its plot, at ground level, and the house lies entirely to the north and east of it.
- *Turning* to any angle is safe in Unreal: doors, collision and all else turn with it.
- *Mirroring* is to be done by the build script, not by a negative scale in Unreal. The script will mirror the plan (x becomes plot width minus x) before anything is built and export it as its own set of files. Stones and collision are then built the normal way round. A negative scale would also flip the collision shapes and turn a door's opening direction round.
- *Doors:* a mirrored door gets its hinge on the other side, with its own pivot on that hinge line, and still opens into the yard. The opening angle in the manifest changes sign.
- *Collision* is made anew from the mirrored walls, so it always fits them.
- The mirrored build is a rule for the later stages. It has not been built yet.

### Type D-small: walls and roofs (stages 2 and 3)

**D182. One stonework, five hands.** All five use Hanan's rules for stone, mud and corners (D129-D134). Each house has a seed of its own and its own stone sizes, share of mud, mud colour, waver of the wall tops, bulges and mended places, in its own preset. `stone_walls.palette` picks the local stone: `basalt` (used here, as at Capernaum) or `limestone` for hill towns later. The limestone colours are a guess and have not been rendered yet. The seeds and all differences between the houses are our own choice.

**D183. Traces of age and repair** (all our own design, no find behind any one of them):
- *New couple:* the new room's two walls butt against the old wall with an open straight joint of 3.5 cm instead of bonding with it.
- *Old house:* a walled-up doorway in the south wall. The old jambs and lintel still show; the filling is of smaller stones in paler mud. An opening gets this with `"blocked": true`.
- *Old house:* the outhouse walls have slumped (`stone_walls.slumps`). Its south wall is 2.1 m high, not 1.9 m as first noted in the plan's file: the lintel of the pen's door needs it. No wall line has moved.

**D184. Roofs.** Hanan's roof (D135-D141) with thinner beams (11-16 cm) and a lower parapet (about 48 cm; 42 cm and worn at the old house). A low earthen edge of this height is kept for the reason in Deuteronomy 22:8; its height is a guess. Each house has its own mud colour, patches, sag, spout and a roof roller held by a stone. In the laborer's house the beams stop inside the west wall, where the neighbour stands. The parapet's mud there bulges about 5 cm over the plot's edge, so leave a small gap to the neighbour.

**D185. Ladders** (houses 1 and 3): two peeled poles with 11 rungs lashed on with cord, no nails, standing in the earth and leant until they touch the roof's edge (77 degrees). The parapet is open in front of them. That these houses had ladders is a guess (D177).

**D186. Roof post, fallen roof, lean-to.**
- *Post:* a forked trunk with a short cross-piece under the beams of the old house.
- *Fallen roof:* two broken beams leaning on the walls, with reeds and clods of roof mud below them. The way in and the middle of the pen stay free.
- *Widow's lean-to:* reeds on light poles over the oven corner, as in the approved plan. Reeds over an oven are a fire risk, so this is a guess that can be argued with. The oven is small, stands in the open side and the reeds are more than 2 m up.

**D187. Checks.** As for Hanan's: no view through a wall, planned size of every door and window, no stone in a beam, nothing loose, beams bearing on both walls, steps of at most 27 cm, a way onto each roof at least 70 cm wide, ladders touching ground and roof. Peter's and Hanan's houses were built again before and after: every object is the same, point for point. Only the threshold slabs' points come out numbered in another order from one build to the next, as they always have (Blender's bevel does that); their shape is identical.

### Type D-small: yards, colors and homes (stages 4 to 7)

**D188. Repairs differ from house to house** (replaces the one round pale patch that D182 gave all five):

| House | Repair |
|---|---|
| 1, widow | a low, wide patch at the foot of the street wall |
| 2, new couple | larger, newer stones along the top of the street wall |
| 3, laborer | one rebuilt side of the street door |
| 4, corner house | a patch high up near the west corner |
| 5, old house | mud smeared over the joints of the east wall |

Settings: `stone_walls.relaid` and `stone_walls.smear`. All of this is our own design.

**D189. Doors, mats and cloths.** One plank door on the street, with its own width of boards, wood color and battens in each house; the widow's has one newer board. Reed mats hang in the inner doorways, a cloth in the couple's new room. Four houses have one window cloth, the widow has none. The laborer's yard window was let into the wall later, like two of Hanan's (D166).

**D190. An oven in every yard, a mill in three.** Poor homes often shared a neighbour's oven, so five ovens for five houses may be more than there were. They are kept because the approved plans show them. Houses 3 and 5 have no mill and use only the old rubbing stone. The goat pen has rails, bedding, a trough and a tether but no animal, because nothing alive is modelled.

**D191. Poor homes.** Each home has the poor set of the project's list (one mat and blanket for each adult, one pot, one casserole, a bowl each, a cup for two people, one lamp) plus what tells its story:
- *Widow:* one mat, one bowl, one cup, staff, stool, spindle, wool basket. The other side of the room is bare.
- *New couple:* an old mat and a new one, one dyed cloth, a cradle in a nearly empty new room.
- *Laborer, wife and two children:* mattock, carrying basket, gleaned barley (Leviticus 19:9-10; Ruth 2), three toys, goat pen.
- *Corner house, spinners:* spindles, hanks of yarn, wool, clay loom weights, two jars in the store.
- *Old couple in hard times:* two jars standing open and empty, half the food, a patched mat, a pale patch on the floor where something was sold.

The families, the amounts and every position are guesses. Fourteen small models are new, with their sizes in [new_props.png](renders/dsmall/new_props.png); their shapes follow common ancient types, not one particular find. The cradle and the buzzing disc are the least certain. Kitchens, pegs, jars and beds stand in different places in each house.

**D192. Roof rollers: about one house in three** (Matt's choice). Only the corner house and the old house have one, each with its own size, stone and resting place. Neighbours would share. Peter's and Hanan's keep theirs. The same goes for the types that follow.

**D193. Things are set down on what is really there.** A thing against a wall is moved out until it reaches the floor. The old check missed things caught on a wall stone 36 to 52 cm up; a new one, "on the ground", catches that. A peg looks for a mud joint near its place.

**D194. Every house is looked at from all sides before it counts as finished** (Matt's rule). `--look-round` takes about 200 pictures of any finished house: from eight directions at eye height and from above, along the foot of every wall, in the yard at two heights, in every corner of every room with the roof on, up at the beams, on roof and steps, and close to every joint, opening, repair and thing. Only contact sheets are kept, in `renders/<type>/look_*.jpg`. What it found is listed in D195.

**D195. What the look-round found in the five small houses.** Fixed, then photographed again from the same places.
- All five: a thin strip of yard earth or floor showed through the middle of the doorsteps (clearest in the new couple's house and the corner house). The ground is now pressed down 3 cm under each slab (`yard.steps`).
- All five: the doorstep edge ended in a sharp cut step; it is now worn round.
- All five: the firewood looked like straight pipes; it is now bent, broken branches.
- Laborer's house: bare mud under the late yard window; it is now filled with small stones like the other late openings.
- Corner house: the cord of the loom weights ended in the air between the holes; it now runs through all of them.
- Nothing was found wrong with walls, corners, roofs, beams, steps or repairs. Places where the camera would have stood inside a wall or a thing are skipped and named in the log.
- Old house (found later, on a second look at the pictures): one point of a corner stone was drawn out 42 cm into a needle beside the room door's beam. The step that dresses stones off door beams took a point diagonally off the beam's corner for one inside it. In the village houses only points truly inside the beam are moved now, and none farther than 15 cm (`stone_walls.lintel.dress_reach`); the check for stones in beams uses the same test.

**D196. More difference between the five small houses.** All guesses of taste within what the evidence allows, set per house.
- Corner stones (`stone_walls.quoins`): widow, small stones with much mud; new couple, squarer picked blocks; laborer, thick and thin by turns; corner house, low flat slabs; old house, rounded and shifted with the mud washed out.
- Mud: pale straw, brown, grey-brown, reddish, pale grey. Kept close together: all are earths of one village.
- Wood: weathered wood was almost the color of the ground. It is now darker and browner, a little different in every house. No material of the houses is see-through.
- Door mats: each its own tone, wear and rolled height. The laborer's room door has an old wool cloth instead of a mat.
- Changing the corner stones lays the walls again, so a hearth, two ovens, a blanket, a rubbing stone, a curtain rod and some pegs were moved by up to 12 cm. No wall moved.

**D197. Mirrored houses are houses of their own.** A mirror has the plan of its original with left and right changed over, and nothing else in common: its own stones, roof, repairs, mud tone, wear and places for things (`mirror_of`, with its own differences under `tweak`). Things that are held or used by hand are turned, not reflected. Which side a door is hung on does change over.

**D198. Three shapes of every small thing.** Pots, jars, baskets, mats and tools exist in up to three shapes for all ten houses (`home.shape_seeds`), so the export holds each once and still no two neighbours have the same set in the same spot.

**D199. Which sides may touch a neighbour** (`plot_sides`). A side is free when it has no door, window or roof spout. Every export measures this again on the built house and stops if the preset says something else.

| House | Street door looks | A neighbour may stand |
|---|---|---|
| 1, widow | south | east, west |
| 2, new couple | south | nowhere |
| 3, laborer | south | east, west |
| 4, corner house | south-east | nowhere |
| 5, old house | east | south |

In a mirror east and west change over. The laborer's long closed wall is flat, stones and roof mud too, and lies on the edge of its plot, so a neighbour can stand right against it (`party_walls`). Shared walls between poor houses are common in the dug village; which of our houses share one is a guess.

**D200. The old house's pen.** A fallen beam lay across the way in. Its foot was moved 30 cm in the mirrored house so that a player can get through; in the original there was room.

**D201. How the village houses are exported.** All in one folder that works alone (`export/village`), with the few maps it shares with the other two exports copied in unchanged. Building and furniture are separate; the furniture of the five families is the default set. Ladders and steps: a script walks a player 1.80 m tall and 0.60 m wide from the street through every door, room and yard and up to the roof of every house. Two things are eased for the player and not seen: collision over doors starts 14 cm above the 1.80 m opening, and the roof's collision laps 12 cm over the top step, where a narrow slit was left.

### Type D: four small houses with a yard, floor plans (stage 1)

**D202. What these plans are.** Four designs of our own, about 14 x 16 m each on a plot of 15 x 17 m: one storey, one row of rooms along the back of a yard, for poorer families. The type comes from the project's house list. None copies an excavated house. What was said about room sizes, stone, doors, windows and roofs for the smallest houses (D177) holds here too.

*Found or written down:*
- *Rooms round a yard.* Houses at Gamla, Yodfat, Capernaum, Khirbet Qana and Sepphoris in this period were rooms grouped round a yard or work area, well suited to a family with its relatives. [Article summary](https://cris.iucc.ac.il/en/publications/na%E1%B9%A3r-ed-din-bet-maon-near-tiberias-village-and-city-in-roman-peri/).
- *Capernaum.* Blocks of houses with streets between, one entrance from the street, many ovens and basalt grinding stones in the yards, steps along the walls to the roof. [Overview](https://www.jewishvirtuallibrary.org/capernaum); some animal pens, [Grey](https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village).
- *Work and trade at home.* Mishnah Bava Batra 2:3, about AD 200: someone who shares a yard may object to a shop opened in it, because of the customers, but not to the noise of a craftsman's hammer or a millstone. [Text](https://www.jewishvirtuallibrary.org/tractate-bava-batra-chapter-2). So the craftsman's workshop faces the yard and his shop faces the street.
- *Brothers.* Several households could share one yard (same summary; Mark 1:29 names the house "of Simon and Andrew").

*Guessed:* every outline, angle and position; the families; the fold, the reed-roofed shed, the net poles and the open net shed; the counter as the shop's only opening to the street; the low wall between the brothers.

**D203. The four houses.** Areas include walls and yard.

| | House | Over all | Rooms inside | Way to the roof | A neighbor may stand |
|---|---|---|---|---|---|
| 1 | The farmer | 14.5 x 16.2 m, 211 m2 | store 3.3 x 3.8, room 3.3 x 3.9, room 3.2 x 3.9 m | 12 steps along the yard wall | east, west |
| 2 | The fisherman | 13.3 x 16.4 m, 166 m2 | room 3.2 x 4.0, inner room 3.1 x 3.4, net shed 3.2 x 3.7 m | 12 steps along the inner room, foot by the net shed (changed, D208) | east |
| 3 | The craftsman | 14.1 x 16.2 m, 193 m2 | store 3.0 x 3.3, room 3.2 x 4.0, workshop 4.3 x 5.1, shop 2.7 x 3.4 m | 12 steps in the angle by the workshop; a ladder to the shop's roof | west |
| 4 | The two brothers | 14.8 x 16.6 m, 205 m2 | old rooms 3.0 x 3.2 and 3.0 x 3.3, new rooms 2.7 x 3.2 and 2.8 x 3.3 m | 12 steps beside the low wall | west |

- The craftsman's shop is a small fourth room apart from the row, so that customers never enter the yard.
- Each house has one street door that can be locked. The shop's counter opening is too high to walk through.
- Silhouettes: a bow bent outward, a funnel, a deep block pushed forward with a corner shop, a row bent inward.
- Yard and side walls bend, so against a straight neighbor a narrow wedge of ground stays open.

**D204. Checks.** The same as D179, with a new one: steps may not run into a wall. It was added because the first draft of the brothers' steps ran into their new room.

### Type D: walls, openings, roofs, steps (stages 2 and 3)

**D205. What was looked up before building.**
- *Reed roofs on posts.* Mishnah Maasrot 3:7 speaks of the shelters of the people of Ginosar, the plain beside Capernaum, with hand mills and fowl in them; the commentaries explain them as light shelters put up for shade in the hot season. [Text and commentary](https://www.mishnah.org/?p=3653). *Guessed:* that a farmer roofed his animals' corner the same way, and every size of it.
- *A shop front with boards.* Mishnah Beitzah 1:5 speaks of taking down and putting back a shop's shutters (*terisin*), and a commentary there says the wares were spread out on them. [Text and commentary](https://www.mishnah.org/?p=3732). *Guessed:* a waist-high opening in a house wall, its width, and the timber over it.
- *Nets.* Three kinds were used on the lake, and thousands of net weights have come out of it. [Article after Mendel Nun](https://www.christianitytoday.com/history/issues/issue-59/fishers-of-fish.html). *Guessed:* an open-fronted room in the yard to keep them in, and poles to dry them on.
- *A joint between old and new rooms.* As at the new couple's house (D178 and after): the new wall only stands against the old one.
- Roof timbers over the workshop span 4.3 m, the widest of these four. *Guessed:* that a carpenter could get logs that long.

**D206. The stone of each house.** The farmer: rounded field stones of every size in yellowish mud, the foot of the street wall mended. The fisherman: rolled shore stones in grey-brown mud, a stretch smeared over by hand, a yard wall that leans out. The craftsman: stones picked and knocked square, reddish mud, part of the street wall laid again. The brothers: dark worn stones in the father's rooms, longer and better sorted ones in the younger brother's. All of it guessed, to keep them apart. Only the brothers keep a roof roller.

**D207. New in the builder.**
- *Walls that bend.* A wall bending by less than 45 degrees is no longer built as a corner. Its two halves meet on the bend and their courses interlock; a third wall that ends there stands against them. The first try treated the bends as corners and ran walls on over some windows.
- *Roof edges* follow such a bend in a wide curve of 3 m, so no hard line shows.
- *Open front.* The net shed's roof edge lies on two hewn beams from wall to wall.
- *Wide window.* A shop front has a timber over it and several stones under it, and no slanted sides.
- *Shed against a side wall.* A reed roof can lean on a wall that bends and be open at one side.
- *Steps beside a low wall* get stones on both sides.
- The brothers' low wall starts 13 cm farther east than on the plan, because the corner of the old house narrowed the steps to 61 cm. They are now 76 cm wide at the tightest.

**D208. The fisherman's steps turned round.** Matt's change, 2026-12-24: "Let's change the fisherman house staircase to run the other direction". They stand against the same wall, the inner room's, but now start at the east end beside the net shed's open front and climb west, to a landing on the inner room's roof near the joint with the main room. The flight also moved about 30 cm west along the wall, so that its foot does not stick out in front of the net shed. The main room's door, 1.7 m from the landing's end, stays free, and the way to the first step is 86 cm wide at its narrowest. The steps themselves are 71 cm wide at the tightest. Their landing is bedded 2 cm into the wall, which closed a thin slit beside it.

### Type D: yards, doors, colors and household things (stages 4 to 7)

**D209. What was looked up for the trades.**
- *Threshing sledge.* Heavy boards, bent up in front, with sharp stones set in rows underneath, pulled over the grain by animals. The type is ancient and stayed in use into the 20th century. [Overview](https://en.wikipedia.org/wiki/Threshing_board). Isaiah 41:15 speaks of a new sharp threshing sledge with teeth. *Guessed:* that this farmer owns one, its size (1.5 x 1.0 m, small, for a village farm), basalt for the teeth, and that he stands it against the yard wall between harvests.
- *Fork and shovel.* Threshed grain was thrown up into the wind, with a fork and then a shovel (Isaiah 30:24; Matthew 3:12). *Guessed:* the shapes, a branch trained into five tines and a broad wooden blade, after farm tools of the recent Near East.
- *Carpenter's tools.* Saw, axe or adze, chisel, hammer or mallet, drill and measuring line are named in the Bible and known from finds. [Bible encyclopedia, "Tools"](https://www.biblegateway.com/resources/encyclopedia-of-the-bible/Tools). The boat found by the lake was built with such tools, from many kinds of reused and poor timber. [Overview](https://en.wikipedia.org/wiki/Sea_of_Galilee_Boat). *Guessed:* the frame saw's and bow drill's exact form, the bench (a split plank on four legs), the wares (bowls, ladles, stools, a kneading trough, a yoke).
- *Shop front.* The boards that shut the shop by night serve as its counter by day (Beitzah 1:5, see D205). Here two loose shutters stand one over the other in the opening, held by a bar from inside; by day one lies on the sill with wares on it and the other leans under it. *Guessed:* two of them, and the bar.
- *Nets.* After fishing, nets were washed (Luke 5:2) and mended (Mark 1:19), and linen nets had to be dried or they would rot. *Guessed:* forked posts with poles lashed across, in the yard.
- *Two households in one yard.* The younger brother has an oven, hand mill, water jar and hearth of his own. *Guessed:* that each wife cooked for herself; and that the elder works the fields while the younger keeps sheep.

**D210. New in the builder.**
- `house/trades.py` holds the 21 new things of the trades. They are in the shared list, so any later house can use them.
- *Door in two leaves* for the fisherman's 1.6 m doorway: the first leaf carries the bar, which slides into a keeper on the second; a lath on the second covers the gap between them. Both are objects of their own and swing.
- *Second household:* a yard can hold a second oven, mill, water jar and brushwood, each with its own shape and stains.
- *Net poles* with hung nets, floats along one edge and stone sinkers along the other.
- *Mud repair.* The fisherman's patch of mud beside his door covered the stones only half and left slivers. The builder now asks of every stone whether at least half of it lies under the patch: then it is covered whole, otherwise it is left whole. The mud is smooth and its rim runs along the joints. No other house of this type has a patch like it.
- *Soot stays in.* The craftsman's oven stands against the yard wall, and its soot showed on the street side of that wall. Soot and hearth stains now mark only the side of a wall the fire is on (`soot_stays_in`, type D only).
- *Gate as high as its wall.* The farmer's fold gate had an invisible sliver of collision left over it, which shut the player out. Such slivers are left out now.
- *Walk test* (`presets/exports/d.json`): it opens every hung door, both leaves of a double one, and climbs a ladder to a roof apart as well as the steps.

**D211. How the four are furnished.** 1 farmer: 70 things, among them the threshing sledge, fork, winnowing shovel, sickle, mattock, yoke, straw and storage jars, a penned fold and a reed shed. 2 fisherman: 77 things, nets on poles in the yard, a net shed, oars, floats, sinkers, a gutting board. 3 craftsman: 90 things, a workshop open to the yard, a corner shop with its counter to the street, a ladder to the shop's roof. 4 two brothers: 90 things, two households with an oven, mill, hearth and water jar each, one low wall between them. Only house 4 has a roof roller. What each family owns is a guess, after the finds listed in D177 to D184 and D209.

**D212. Roof parapets at least ten handbreadths high, on every house.** Matt's decision, 2026-12-25: "Probably raise them because that was likely verbal tradition before it was written". This replaces the heights in D99, D136 and D184.
- *Deuteronomy 22:8* asks for a parapet on a new house's roof, so that nobody falls from it. It gives no height.
- *Ten handbreadths* comes from later writing: [Sifre Devarim 229](https://jewishstudies.washington.edu/book/sifre-devarim/chapter/pisqa-229), and in the Middle Ages [Maimonides, Rotzeach 11:1-4](https://www.chabad.org/library/article_cdo/aid/1088927/jewish/Rotzeach-uShmirat-Nefesh-Chapter-11.htm), who adds that it must be strong enough to lean on. Both were read through summaries only. That the measure was already spoken tradition in AD 30 is likely, not proven.
- *In metres:* a handbreadth is taken as 7.5 to 8 cm, an estimate, so ten are 75 to 80 cm.
- *Built:* one setting for all houses (`parapet_height`, `parapet_limits` in `params.json`). The edge wanders by hand as before, and eases off towards its limits instead of being cut off level. `house/roof_checks.py` measures it all the way round, above the mud one stands on beside it, and fails under 75 cm. The thickness stays 35 cm.
- *Ladders* reach about 0.9 m above the roof now, so that there is still something to hold beside the higher edge.
- *What moved because of it:* in D-small 4 the higher parapets closed the narrow way between its two roofs, so the inner corner there is cut rounder (`roofs.necks`, 0.6 m); both roofs can be walked again. In D-small 5 the oven's mouth now faces 2 degrees instead of 32 and the brushwood lies at the yard's side, so that neither reaches the widened foot of the steps.

**D213. A guard round an open stair landing.** Matt's decision, 2026-12-25: "I think the staircases that don't reach their top inside a parapit should have a parapit extended to the end so someone doesn't fall off the stairs at the top, keeping with Jewish law about parapits around roof tops".
- *Evidence:* none for house stairs. Sifre Devarim 229 widens the duty to other dangers, such as pits and cisterns, and Maimonides to any deadly danger; neither names a house's stairs. The guard is in the spirit of the law, not a find.
- *Which houses:* those where the climber turns sideways onto the roof from a landing outside its edge: Hanan's, type D 2 (fisherman) with its mirror, and D-small 5 (the old house) with its mirror. Everywhere else the top step runs straight in between the parapet's ends, and nothing was changed: Peter's, D-small 2 and 4 and type D 1, 3 and 4, all with their mirrors. D-small 1 and 3 have only ladders.
- *Built:* the roof's own parapet runs on round the landing as one strip of mud, along its open side and across its far end. The stones under the landing are built out by the parapet's thickness to carry it, so the landing loses no width. At the old house it runs flush with the house's corner.
- *The lower end* of the guard is a blunt, hand-smoothed half oval over its full height, uneven by about 2 cm, and settles onto the stones beside the last step (`guard_end` in `params.json`).
- *Collision:* two boxes on the roof's part and the wider block on the steps' part; the way up and the way onto the roof stay open.

**D214. Mirrors of the four type D houses.** `d_1m` to `d_4m`, made like the mirrors of D-small: left and right of the plan are changed over (`house/mirror.py`), then the house is built from its own seed. So each has other stones, another roof surface and other repairs, its own mud and wood color, and a few household things in other places.
- *Neighbor sides change over too:* 1 east and west, 2 west, 3 east, 4 east. The street door stays on the south side.
- *New in the mirror code:* the net poles and which way each net hangs, the net shed's front beam, the animal shed's roof lines, the second household's oven, mill, jar and brushwood, and the side a curtain is drawn to. The settings of the D-small mirrors come out the same as before.
- *Roller:* house 4's mirror has one too, lying in another place; the other three mirrors have none.
- *Steps of 2's mirror:* 0.83 m wide instead of 0.80, because its own stones left only 0.70 m to climb at the tightest; now 0.73 m.
- *Checked:* every mirror from the same camera places as the first four (outside, above, roofs, steps, both sides of every door and window, yard corners at 1.65 and 0.5 m, wall feet, wall joints, ceilings, floors, each thing by itself) and walked with a player 0.60 m wide and 1.80 m tall. Found and put right: a stool in the way in the middle of 1, a cloak, a cup and a loose stone in 2, a cloak, a water skin and a bowl in 3, and curtain pegs, a bed, a cloak and firewood in 4 that touched a wall in the new stones.

**D215. Second release for Unreal.** `export-2026-12-25` holds four packages: Peter's house, Hanan's house, the ten D-small houses and the eight type D houses. It replaces the packages of 2026-12-24, which stay in place but have the lower parapets. Peter's and both village packages work alone; Hanan's also needs Peter's, whose textures some of its models use. Peter's package no longer holds four old files (`SM_Roof_room1`, `SM_Roof_room1_dug`, `SM_Room_room1_Floor`, `SM_Door_door_w3_south`): they date from when the east courtyard was a roofed room, and its parts list has not named them since. Nothing in the packages has been tested in Unreal.

### Type A: four L-shaped houses, floor plans (stage 1)

**D216. What these plans are.** Four designs of our own on plots of 20 x 22 m: one storey, rooms along two sides of one yard, for families better off than those of type D. The type comes from the project's house list. None copies an excavated house, and **no page we read describes a house with rooms on exactly two adjoining sides of its yard.** The L is our reading of houses that grew room by room round a yard.

*Found or written down:*
- *Rooms round a yard.* Houses in Capernaum had three or four rooms round a yard, one locked street door, mats or curtains in most inner doorways and high windows. In the yards were ovens, hand mills, loom weights, places for animals and stone steps to the roofs, and some had a small shop to the street. Peter's house had four or five rooms round an L-shaped yard. There it is the yard that is L-shaped, not the rooms. [Grey](https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village).
- *Houses with the yard at one side* are one of three kinds at Khirbet Qana. The page doesn't say how their rooms lay. [Overview](https://en.wikipedia.org/wiki/Khirbet_Qana).
- *Growth.* A small house becomes a yard house as sons marry and build round the same yard. [Article](https://thewaterfieldsjournal.substack.com/p/nazareths-houses-village-layout-and), a secondary source about Nazareth.
- *Craft and trade in a yard.* Mishnah Bava Batra 2:3, see D202.
- *Salted fish* was the trade of Magdala, down the shore. [Article](https://www.worldhistory.org/article/1219/the-archaeological-excavations-at-magdala/). *Hired men* in a fishing family's boat: Mark 1:20.

*Guessed:* every outline, angle and position; the families; that a farmer kept his oxen in a room of the house; that a boat owner salted fish at home; the loom room, the dye jars and the cloth shop; the mason's open workshop; the reed roofs. Room sizes, heights, doors and windows follow D177.

**D217. The four houses.** Areas include walls and yard.

| | House | Over all | Rooms inside | Way to the roof | A neighbor may stand |
|---|---|---|---|---|---|
| 1 | The farmer with oxen | 19.3 x 21.2 m, 359 m2 | grain store 3.2 x 3.6, rooms 3.8 x 4.7 and 3.7 x 4.2, fodder room 4.0 x 4.2, ox stable 3.9 x 4.7 m | 12 steps in the angle | east |
| 2 | The boat owner | 17.0 x 19.6 m, 282 m2 | rooms 3.6 x 4.0 and 3.8 x 3.9, inner room 3.7 x 4.5, salting room 3.6 x 4.0, net store 3.8 x 5.1 m | 12 steps in the angle | west |
| 3 | The cloth trader | 18.3 x 19.3 m, 303 m2 | cloth store 2.9 x 3.7, shop 3.6 x 4.3, loom room 3.8 x 4.6, room 3.7 x 4.0, inner room 3.5 x 4.1 m | 12 steps in the angle | west, east |
| 4 | The stonemason's family | 18.7 x 20.2 m, 337 m2 | old rooms 3.8 x 3.9 and 3.9 x 4.2, sons' rooms 3.6 x 3.8 and 3.4 x 3.5, workshop 4.3 x 4.6 m | 12 steps along the yard wall; a ladder to the sons' roofs | west |

- The L lies differently in each: back and west; back and east, swinging outward; street and west; back and east with the corner still open.
- They pass the checks of D179 and D204. Mirrors follow once the houses are built.

**D218. Stone and roofs of the four L-shaped houses** (stages 2 and 3; Matt approved the plans on 2026-12-25). All guessed, to keep them apart, with the parapets of D212.
- *The farmer with oxen:* field stones in ochre mud, the later ox wing in longer ones, the foot of the street wall mended.
- *The boat owner:* shore stones in grey mud, the wing squarer, mud smeared over a stretch between two doors.
- *The cloth trader:* stones knocked square, the street rooms best of all, the top of the north yard wall laid again. The roof beams stop inside the west wall, where a neighbor may stand.
- *The stonemason's family:* dark worn stones in the old rooms, better sorted ones in the sons' rooms, the squarest in the workshop. The only one of the four with a roof roller.
- *The plough shed* leans on the west yard wall and is open to the east and south. On the plan it leaned on the ox wing, but there its rafters would have run into the roof's edge. One post moved 4 m for this; the covered ground is the same.

**D219. What was looked up for the new trades.**
- *Loom:* loom weights are still found across Roman Palestine in the second and third centuries, so a loom with hanging weights fits. [Article](https://muse.jhu.edu/article/728869). We found nothing on which looms Galilee's own weavers used, so its shape is Peter's loom again (params `court.loom`).
- *Dyes:* the wool from the Judean Desert caves is mostly dyed with plants, red from madder and blue from woad. [Article](https://arkeonews.net/a-2000-year-old-fashion-fraud-roman-textiles-imitated-royal-murex-purple/), [article](https://www.livescience.com/42265-ancient-israeli-fabrics-regal-dye.html). The yellow, and dyeing in jars at a trader's house, are guesses.
- *Plough:* wood throughout but for an iron point, with one or two handles. [Page](https://womeninthebible.net/?p=19461) (a popular one); iron points in a museum, though older: [Jewish Museum](https://collections.thejewishmuseum.org/collection/617-plow-point). The bent beam is a guess.
- *Mason's tools:* stone was worked with struck tools. [Essay](https://web.archive.org/web/20241207063250/https://artofmaking.ac.uk/content/essays/2-stoneworking-tools-and-toolmarks-w-wootton-b-russell-p-rockwell/). We found no source on the tools of Galilee's basalt masons: the hammer, the points and the wooden square are general Roman ones.

**D220. New in the builder.**
- `house/crafts.py`: plough, upright loom, cloth roll, dye jar, salting trough, cut and half-cut stone, stone chips, mason's hammer, pointed iron, square. They are listed among the household models as those of `trades.py` are.
- `"aligned": true` on a thing that lies on another turns it as that one is turned (cloth on a shelf along a slanting wall).
- `knock` in `stone_trough`: how uneven the block is (1 as before).

**D221. How the four are furnished.** 1 farmer: 81 things, among them the plough, two mangers, a threshing sledge, straw, a yoke, jars and sacks. 2 boat owner: 103 things, nets on poles, a gutting board, a salting trough and six fish jars, oars, a spare sail, net heaps. 3 cloth trader: 93 things, a counter to the street, shelves of cloth, two looms, three dye jars. 4 stonemason: 116 things, three hearths, two ovens and mills for two kitchens in the yard, a workshop with stones and tools. Only house 4 has a roof roller. What each family owns is a guess.

**D222. Mirrors of the four L-shaped houses, and what the camera check changed.** `a_1m` to `a_4m`, made like the mirrors of D214: left and right of the plan are changed over, then the house is built from its own seed, so its stones, roof, repairs, mud and wood color are its own, and a few household things stand elsewhere.
- *Neighbor sides change over too:* 1 west, 2 east, 3 east and west, 4 east. The street door stays on the south side.
- *Roller:* only house 4's mirror has one, lying in another place.
- *Checked:* build checks, walk tests and photos from every side, as in D214.
- *Put right in the mirrors:* straw, a sickle and an ox goad in 1, a bucket and a sitting stone in 2, two cloth rolls, the yard loom and a stirring stick in 3, curtain pegs and a row of pegs in 4.
- *Put right in the first four:* a bowl hanging in the air in 4, a mud patch too bright and lumpy in 2, dye showing outside a jar in 3.
- *The ladle:* it lay with its bowl on the rim of the cooking pot and its handle in the air. Now the bowl is inside the pot and the handle rests on the rim. The earlier houses (Hanan's, D-small, D) still have the old placing. Corrected in D-small and D on 2026-12-26 (D241); Hanan's house still has it.
- *New setting:* `"to_ground": true` on a leaning thing makes it go down to the floor when it would otherwise stop on a stone that sticks out.

**D223. Unreal export of the eight L-shaped houses.** To `export/village_a/`, made as in D201 and working alone: 705 FBX files, 204 textures, 922 MB. Settings: `presets/exports/a.json`.
- *Checked:* each house's own checks, some files read back into Blender and compared, the walk from the street through every door and up to the roofs, the free sides measured on the built house, and the whole folder for missing, left over or differing files. No failures. Not tested in Unreal.
- *The cloth trader's shop* opens onto the street, so the ground in front of its counter must stay free.
- *Published* on 2026-12-25 with Matt's go-ahead, as a fifth package (`village-houses-a.zip`) in the release of D215. The other four packages did not change and still have the ladle as it was before D222.

### Type B, U-shaped houses: floor plans (stage 1)

**D224. What these plans are.** Three designs of our own on plots of 20 x 24 m: one storey, rooms along three sides of one yard, for large or working households. The type comes from the project's house list. None copies an excavated house, and **no page we found describes a Galilean house of this period with rooms on exactly three sides.** The U is our reading, as the L was (D216).

*Found or written down:*
- *Rooms round a yard.* Early Roman houses at Gamla, Yodfat, Capernaum, Khirbet Qana and Sepphoris were clusters of rooms round a yard or work area, most of the rooms for sleeping or storage. [Bible Odyssey](https://www.bibleodyssey.org/articles/iron-age-houses/). Khirbet Qana had houses with a large central yard on its flattest ground. [Overview](https://en.wikipedia.org/wiki/Khirbet_Qana).
- *Growth* as sons marry: see D216.
- *Donkey drivers for hire:* the Mishnah has rules for hiring one (Bava Metzia 6), and the Jerusalem Talmud on it speaks of donkey caravans. [Text](https://www.sefaria.org.il/Jerusalem_Talmud_Bava_Metzia.6.4). Both are later than AD 30.
- *Linen:* the Mishnah speaks of women in Galilee selling linen goods (Bava Kamma 10:9). [Mentioned here](https://en.wikipedia.org/wiki/Linum_strictum).

*Guessed:* every outline, angle and position; the families; that a carrier kept his donkeys in a room of the house and lodged drivers; that nets were made at home as a trade, and of flax (we found no source on what Galilee's nets were made of); the treading trough in the yard; the reed roofs. Room sizes, heights, doors and windows follow D177.

**D225. The three houses.** Areas include walls and yard.

| | House | Over all | Rooms inside | Way to the roof | A neighbor may stand |
|---|---|---|---|---|---|
| 1 | Three generations | 19.1 x 23.1 m, 404 m2 | store 3.8 x 4.4, old rooms 3.3 x 3.9 and 3.2 x 4.0, eldest son 3.5 x 4.6 and 3.7 x 4.1, younger son 3.7 x 4.9 and 4.0 x 5.1 m | 12 steps in the angle | west, east |
| 2 | The carrier with donkeys | 19.1 x 21.4 m, 353 m2 | goods 3.8 x 4.0, stable 4.1 x 6.7, packs 3.5 x 4.6, drivers 3.4 x 5.0, inner room 3.9 x 4.3, room 4.3 x 4.4, food store 4.2 x 4.3 m | 12 steps in the angle | west, east |
| 3 | The net maker | 18.9 x 23.1 m, 400 m2 | net room 3.8 x 6.3, flax store 3.3 x 3.5, rooms 3.6 x 5.1 and 3.4 x 4.5, daughter 3.2 x 5.0 and 3.4 x 4.0 m | 12 steps in the angle; a ladder to the east roofs | west, north |

- The U opens another way in each: to the street, to the east side, to the back. At the net maker's the way in lies between two street rooms.
- They pass the checks of D179 and D204. Mirrors follow once the houses are built.

**D226. Stone and roofs of the three U-shaped houses** (stages 2 and 3; Matt approved the plans on 2026-12-25). All guessed, to keep them apart, with the parapets of D212.
- *Three generations:* dark worn stones and washed-out mud in the old rooms, longer field stones at the eldest son's, the best sorted ones at the younger son's. The only one of the three with a roof roller.
- *The carrier with donkeys:* squared stones in reddish mud along the street, field stones in the west wing, the foot of the stable's wall mended.
- *The net maker:* rolled shore stones in grey mud, squarer ones in the daughter's wing.
- Where a neighbor may stand, the roof beams stop inside the wall and no spout drains that way.
- *Changed since the plans:* the reed roofs of houses 1 and 3 are shorter, so that no spout drips on them and each leans on one straight stretch of wall; one window and one door moved by 25 and 9 cm; a wall corner of house 1 by 9 cm.

**D227. New things for the U-shaped houses** (`house/crafts.py`: `pack_saddle`, `saddle_rail`, `flax_sheaf`, `scutching_board`, `flax_comb`, `cord_posts`).
- *Pack saddle:* two pairs of crossed wooden pieces joined by side bars, on a stuffed pad. Mishnah Kelim 23:3 mentions a donkey's pack frame with gaps between its slats ([mishnah.org](https://www.mishnah.org/?p=2881)). That donkeys were hired by the weight and volume of the load is in Bava Metzia 6:5 ([mishnah.org](https://www.mishnah.org/?p=1735)). No local saddle of the period was found, so the shape is a guess, and so is the rack.
- *Flax comb:* long needles set in a wooden block, after Kelim 13:8 ([mishnah.org](https://mishnah.org/?p=2800)).
- *Board and blade for beating flax, dried sheaves:* the steps of the work are described [here](https://link.springer.com/article/10.1007/s12520-018-0677-8) and [here](https://acoup.blog/2021/03/12/collections-clothing-how-did-they-make-it-part-ii-scouring-in-the-shire/); the shapes are a guess.
- *Linen nets, mended with needle and linen thread:* [Jerusalem Perspective](https://www.jerusalemperspective.com/2451/).
- *Cord-twisting frame:* rope laying is known from Egyptian tomb scenes ([paper](https://arxiv.org/abs/1004.0814)). A frame like this in Roman Galilee is a guess.
- *Treading trough at home:* a stone trough used for treading grapes in the yard is a guess; no find of one in a house like this turned up.

**D228. How the three U-shaped houses are furnished.** Counted with lids and window cloths: 1 three generations 157 things, 2 carrier 128, 3 net maker 129. What each family owns is a guess.
- *Three generations:* three hearths, a cradle in each son's rooms, one loom in the grandparents' second room, oil and wine jars, figs, lentils and barley in the shared store, a treading trough with baskets of grapes, two ovens and two mills in the yard. The only roof roller of the three.
- *The carrier:* two mangers, tethers and straw in the stable, a water trough in the yard, two pack saddles on a rack, ropes and carrying baskets in the harness room, a third saddle in the yard, sacks and jars in the goods store, a room with a hearth and mats for hired drivers. The street gate has two leaves, 1.6 m wide.
- *The net maker:* net heaps, floats, sinkers and netting needles in the net room, flax, comb and beating board in the store, nets on poles in the long back yard, the twisting frame under the reed roof.
- *Doors between two rooms are open,* as before: only doors to the yard or the street have a leaf, a mat or a cloth.
- *Changed by the camera check:* the flax sheaves were hollow seen from above, and the flax on the comb looked like stiff sticks.
- *In the builder:* a yard may have a kitchen without its own oven or mill.

**D229. Mirrors of the three U-shaped houses, and what the camera check changed.** `b_1m` to `b_3m`, made like the mirrors of D214 and D222: left and right of the plan are changed over, then the house is built from its own seed.
- *Neighbor sides change over too:* 1 and 2 keep both sides, 3 has its neighbors on the east and the north. The blank back wall of house 3 was missing from its plan as a side where a neighbor may stand; the export measured it on the built house. The street door stays on the south side.
- *Roller:* the three generations and their mirror have one, so two of the six houses do.
- *Checked:* build checks, walk tests and photos from every side, as in D214.
- *Put right in the mirrors:* the pegs of four window cloths and one curtain rod in 1, a peg and the height of the parapet in 2, three net heaps in 3.
- *Folded mud at the carrier's steps:* the parapet beside the stair opening doubled back on itself in house 2 and its mirror, and showed as a ragged edge. A sliver of roof edge 3 to 4 cm long was the cause; the setting `outline_min_edge` (0.12) now leaves such slivers out.
- *New check, "parapet folds":* neighboring cross-sections of a parapet may not run back past each other by more than 2 cm. Tried on the houses already published, it finds `dsmall_2` and `dsmall_2m` (10 cm on the inner face where two roofs meet). In the pictures that reads as a step made by hand, so they stay as they are; the check will name them if they are built again.

**D230. Unreal export of the six U-shaped houses.** To `export/village_b/`, made as in D201 and working alone: 583 FBX files, 180 textures, 880 MB. Settings: `presets/exports/b.json`.
- *Checked:* each house's own checks, some files read back into Blender and compared, the walk from the street through every door and up to the roofs, the free sides measured on the built house, and the whole folder for missing, left over or differing files. No failures, after the sides written in the plans were corrected (D229). Not tested in Unreal.
- *The carrier's street gate* has two leaves; the ground in front of it must stay free for a loaded donkey.
- *Published* on 2026-12-25 with Matt's go-ahead, as a sixth package (`village-houses-b.zip`) in the release of D215. The other five packages did not change.

### Type C, houses with two courtyards: floor plans (stage 1)

**D231. What these plans are.** Three designs of our own, two on plots of 20 x 25 m and Avtalion's on 25 x 30 m: one storey, rooms round an inner court, and a second, outer court. The type comes from the project's house list, which describes it as "like Simon and Andrew's house". None copies an excavated house.

*Found or written down:*
- *Two courts at Capernaum.* Peter's house is described as a few small rooms clustered around two open courtyards. [Madain Project](https://madainproject.com/octagonal_church_(capernaum)), [Bible Reading Archeology](https://biblereadingarcheology.com/2018/07/26/is-this-the-home-of-the-apostle-peter/), which adds that related families may have lived there. Others see only one, L-shaped or irregular. [Eller](https://ellerbible.com/evidence/peters-house-at-capernaum/), [BAS](https://library.biblicalarchaeology.org/sidebar/peter-in-capernaum/). So even there the number of courts is argued over.
- *One court behind another.* Mishnah Eruvin 6:9-10 has rules for two courtyards, one inside the other, where the people of the inner one walk out through the outer one. [Text](https://www.sefaria.org/Mishnah_Eruvin.6.9).
- *A gatehouse and a door.* The people of a shared courtyard can make each other pay for them, though one rabbi says not every courtyard needs a gatehouse (Bava Batra 1:5). [Text](https://www.sefaria.org/Mishnah_Bava_Batra.1.5).
- *Working at home.* A neighbor may stop a shop in a shared courtyard, but not someone who makes vessels at home and sells them in the market (Bava Batra 2:3). [Text](https://www.sefaria.org/Mishnah_Bava_Batra.2.3).
- *A potter working at home.* At Shikhin in Galilee the kiln of a lamp maker was dug up in what was probably the courtyard of his house and workshop. It had a central pillar and was less than 3 feet (0.9 m) across; the house was simple, with packed earth floors. [Report](https://paleojudaica.blogspot.com/2017/07/the-shikhin-excavation-2017.html). Lamps were made in that village from about AD 70 to 135, later than our date. [Biblical Archaeology Society](https://www.biblicalarchaeology.org/daily/news/an-ancient-jewish-lamp-workshop-in-the-galilee/).

The Mishnah was written down about AD 200, so its rules are later than our date.

*Guessed:* every outline, angle and position; the families; that hired fishermen lodged in the house; that the outer court of house 1 is open, as at our Peter's house (D20); the whole house of the tax farmer (guard room, guest hall, office, store for tolls paid in goods); the potter's rooms, clay basin and drying shed, and that he dried pots on the roof; the reed roofs. Room sizes, heights, doors and windows follow D177.

**D232. The three houses.** Areas include walls and courts.

| | House | Over all | Rooms inside | Way to the roof | The two courts |
|---|---|---|---|---|---|
| 1 | Fishermen with hired men | 19.0 x 23.8 m, 404 m2 | gear 3.8 x 4.1, hired men 3.8 x 4.5, second son 3.8 x 4.1, food store 3.7 x 4.0, inner room 3.6 x 4.0, parents 3.6 x 4.2, elder son 3.8 x 4.0, household room 4.0 x 4.4 m | 12 steps; a ladder to the household room's roof | outer one open to the street and the shore; the street door leads into the inner one |
| 2 | Avtalion, the tax farmer | 24.1 x 29.1 m, 638 m2 | guard 3.3 x 3.6, gatehouse 3.1 x 3.8, business and records 3.9 x 5.2, guest hall 4.4 x 7.0, men servants 3.8 x 4.3, tolls paid in goods 3.7 x 3.9, dining room 3.8 x 4.3, passage 1.9 x 3.9, servant women 3.8 x 4.2, food store 3.7 x 4.3, weaving room 3.6 x 4.4, son 3.7 x 4.8, inner room 3.5 x 4.0, Avtalion 3.7 x 4.4, housekeeper 3.7 x 4.0, wine and oil 3.5 x 4.1, kitchen 4.0 x 4.2 m | 12 steps; ladders to the guest hall and the kitchen | outer one for business behind the gatehouse, large inner one for the family behind a passage |
| 3 | The potter | 19.1 x 24.0 m, 417 m2 | inner room 3.6 x 4.0, room 3.6 x 4.1, finished pots 3.7 x 4.1, son 3.5 x 4.7, drying room 3.9 x 6.0, food store 3.7 x 4.2, wheel room 3.8 x 4.0 m | 12 steps in the work court; a ladder to the street rooms | side by side: work court on the street, family court behind a wall with its own door |

- They fit households of the town plan: 1 Zebedee's or a house like it, 2 Avtalion's own, 3 Shemaiah's.
- *Avtalion's house was drawn twice.* The first plan was 19 x 24 m without a kitchen. The town plan (Map tab) gives his house about 25 x 30 m, plastered walls, a large courtyard, a kitchen with ovens where Tamar works, servants' rooms and a room for his business; the second plan has them all. It is one house in the town, so it gets no mirror.
- *The potter has no kiln at home.* The town plan has the town's one kiln at Zakkai's yard on the edge of town, away from the houses, so Shemaiah's pots are only shaped and dried here.
- In house 1 the reed roof moved to the hired men's door when the building began: there it can lean on the lower wall between the courts.
- They pass the checks of D179 and D204. Mirrors of 1 and 3 follow once they are built.

**D233. Stone, roofs and plaster of the three houses with two courts** (stages 2 and 3; Matt approved the plans on 2026-12-26). All guessed, to keep them apart, with the parapets of D212.
- *Fishermen:* black stones from the shore, many of them rolled round, in brown-grey mud; the household room across the court is later and of squarer field stones.
- *Avtalion:* the best masons in town, with large squared stones in even courses; the old west wing is rougher. The only one of the three with a roof roller.
- *The potter:* clay-colored mud from his own pit, stones of every size; the drying room was added last.
- *Lime plaster* (`house/plaster.py`) inside Avtalion's guest hall, dining room, business room and own room, because the town plan asks for plastered walls. It is plain and off-white: painted walls are known from rich houses in Jerusalem, and none are claimed here for Capernaum. Which rooms have it, its color and its thickness are guesses.
- *Reed roofs moved since the plans:* Avtalion's stands against the west wall of the outer court beside the guard's room, the potter's against the east wall of the work court. Each now leans on a wall and has no spout dripping on it.
- *Open court:* where the fishermen's outer court has no wall, the trodden earth now runs out under the street's ground. Before, its cut edge showed as a dark line.
- *In the builder:* a door between two courts names the court it opens into (`inside`). The outline of a parapet used to break off where two rooms had worked out their shared corner less than a millimeter apart; it now joins them, and stops the build if the outline is not closed.

**D234. New things for the houses with two courts** (`house/callings.py`).
- *Potter's wheel, turned with the feet:* Sirach 38:29-30 describes the potter at his wheel, turning it with his feet and treading the clay ([text](https://bible.usccb.org/bible/sirach/38)). In a Jerusalem workshop a small stone wheel was dug up, with hollows in the floor for a row of them, but from the 2nd and 3rd centuries, later than our date ([report](https://jewishvirtuallibrary.org/politics-wing/peace-process/other-58/binyane-ha-uma-ceramics-workshop-in-jerusalem)). The wooden frame and seat are a guess.
- *Clay basin:* settling pits of about 100 BC are known from the same site ([Levantine Ceramics Project](https://www.levantineceramics.org/kilns/jerusalem-international-convention-center-jicc)). A small one in the potter's court is a guess.
- *Pots drying and fired:* pans, cooking pots, bowls, jugs and small jars, the kinds made at Kefar Hananya in Galilee ([Posen Library](https://www.posenlibrary.com/node/10907)).
- *Stone tables:* after those of rich houses in Jerusalem: a high one on a single leg, 71 to 81 cm high with a top of about 46 x 86 cm, and a round one about 50 cm across that stood on three wooden legs ([Avigad](https://cojs.org/nahman-avigad-jerusalem-flourishing-a-craft-center-for-stone-pottery-and-glass-biblical-archaeology-review-9-6-1983/)). The round table's height is a guess.
- *Couches:* reclining at table belonged mainly, perhaps only, to the Judean elite; most families did not ([Biblical Archaeology Society](https://www.biblicalarchaeology.org/daily/biblical-topics/laying-out-the-last-supper/)). So only the tax farmer has couches. That he had them in Capernaum is a guess.
- *Scales, coin box, strongbox, wax tablets, scrolls, bales, lampstands:* guesses for what a man who collects tolls would keep.

**D235. How the three houses are furnished.** What each family owns is a guess.
- *Fishermen:* net heaps, floats and sinkers in the gear room, nets on poles, a salting trough and baskets in the open court, mats and one hearth for the hired men, three hearths for the family, a loom in the household room.
- *Avtalion:* a guard at the gate, a street door with two leaves, stone benches for those who wait, a business room with table, scales and strongbox, couches in the guest hall and the dining room, tolls paid in goods (bales, salt, oil, fish) in the store, rooms for men and women servants and a housekeeper, a kitchen with a hearth and an oven inside and a second oven in the court behind it.
- *The potter:* two wheels and a heap of clay, a clay basin in the work court, boards of pots drying in the shed, the court and the drying room, finished pots stacked in straw, and an ordinary household round the family court. No kiln (D232).
- *In the builder:* an oven, a mill and a water jar may also stand in a room, and a door or cloth between two rooms may name the room it opens into.

**D236. What the photos of the fishermen's house showed.** About 860 photos, taken from every side.
- *Open court:* the trodden earth ended in a cut edge that showed as a dark line. It now slopes down under the street's ground.
- *Doorstep of the parents' room:* a strip of the court's earth, 5 to 7 mm high, lay across the slab, because long narrow triangles crossed it between two points that had been pressed down. The earth under every doorstep is now cut in a 6 cm grid before it is pressed down. On this house and on Type B house 2, no earth or floor stands above a slab any more, more than 6 cm in from its rim.
- *Lamp niches in the Unreal files:* the export took the niches' clay lining only where a niche is called plain `niche`. All type B houses, A2, A3, A4 and D4, with their mirrors, went out with one or more niches open to the inside of the wall. The export now takes every niche, and it stops with a message when something the pictures show is in no part. The published files still have the fault until they are made again.

**D237. What the photos of the potter's house showed.** About 800 photos, taken from every side, and the outside, doors and courts once more after the corrections.
- *Soot through the wall:* the bread oven's soot showed on the street side of the court wall. Soot was kept to its own side only up to 1.0 m from the oven (`soot_stays_in`), and this oven stands farther from its wall. The limit is 1.6 m for all Type C houses. By distance, the published houses A1, A2, A4, B1, B2, B3, D1 and D4 can have the same fault, and the small houses have no limit set at all; it has not been looked at there yet. They will get the limit when their Unreal files are made again.
- *Doorsteps:* at three doors the court's earth lay over parts of the slab's rounded front edge, so the edge looked bitten off. Within 7 cm of a slab the earth now stays 1.6 cm under its top (`rim` in the shared settings).
- *Things in the mirrored houses:* the stones of a mirrored house are not a reflection, so a few things met a stone there. Cloaks, a window curtain, a mattock and two net heaps have places or turns of their own in `presets/c_1m.json` and `presets/c_3m.json`.

**D238. More than one ladder in the Unreal files.** Avtalion's house has two ladders, one to the guest hall's roof and one to the kitchen's. The export knew only one per house, and both had the same name, so the second had not been checked. Each has its own name now; the second is `SM_<house>_Ladder_2`, listed under `way_to_the_roof.more_ladders`, and the walk test climbs both.

**D239. A wall that runs slantwise onto a house corner.** In Avtalion's house two pieces of the court wall meet the corner of the middle range at about 45 degrees. The stones of both faces stopped at the line of one house wall, so on the far side of the corner up to 39 cm of the court wall showed bare clay. Each face now runs until it meets the wall that is really there (`_onto_corner` in `house/crooked.py`). It is used only where the old way leaves more than `corner_stops` (10 cm) bare, so every other joint is laid as before. Smaller strips of the same kind are in published houses: D1 (26 cm, twice), B2 (28 cm), B3 (17 cm), A2 (16 cm), A1 (11 cm) and A4 (10 cm), with their mirrors. They can be corrected when those files are made again.

**D240. Curtain rods checked against their pegs.** In the weaving room of Avtalion's house the two pegs had gone into joints 88 cm apart while the rod is 85 cm long, so rod and curtain dropped to the floor. The pegs there are now closer together, and every build checks that a rod or board lies on both of its pegs ("on its pegs"). The other 38 finished houses were measured the same way: every rod lies on its pegs.

**D241. The corrections go into the houses that are already published.** `corner_stops` (D239) and `soot_stays_in` (soot from an oven stays on the oven's side of a yard wall, now for walls up to 1.6 m away) stand in `presets/shared/village_base.json` and so hold for every village house. Soot on the far side of a wall: A1, A2, A4, B1, B2, B3, D1, D4 and all small type D houses, with their mirrors. Bare clay at a slanted joint: A1, A2, A4, B2, B3, D1. Lining of the lamp niches missing in the Unreal files: A2, A3, A4, B1, B2, B3, D4. All 34 houses are built again, so every doorstep also gets its clean front edge (D237). The corrected files are in the release `export-2026-12-26-corrected`; the release of 2026-12-25 still has the old ones for these 34 houses.
- *Second small house:* where the two roofs meet, the edge makes a step of 25 cm. The inner corners were rounded by 14 cm each, more than the step has room for, so the mud folded over itself and left an open crack. The corners there are now rounded by 8 cm (`parapet_corner_round`).
- *D3:* the rim of the lowest wooden bowl caught on a stone of the wall and hung 2 cm above its shelf (7 cm in the mirror); it stands 3 cm further out.
- *A2 mirrored:* an oar caught on a stone 15 cm above its pegs; both oars hang about 4 cm further from the wall.

**D242. Unreal export of the five houses with two courts.** To `export/village_c/`, made as in D201 and working alone: 643 FBX files, 229 of them shared things, 181 textures. Every house reads back into Blender unchanged, nothing seen in the pictures is missing, and the walk test reaches every room, court and roof, with the street door shut keeping the player out. Not tested in Unreal.
- *Published* on 2026-12-26 with Matt's go-ahead, as `village-houses-c.zip` in a release of its own (`export-2026-12-26`). The release of D215 did not change.

### The centurion's house (X6): floor plan (stage 1)

**D243. What this plan is.** Our own design for Marcellus's house above the town, on a plot of 25 x 20 m with the street door in the middle of the south wall, where the town plan ends Centurion's lane. One storey of basalt, 24.4 x 18.8 m over all, 454 m2 with walls and courts. It copies no excavated house. Matt likes the layout and asked on 2026-12-26 for Roman walls after real finds; the plan was drawn again with straight walls (D245). Nothing is built yet.

*Found or written down:*
- *A centurion at Capernaum* comes from the Gospels (Matthew 8:5-13, Luke 7:1-10). No officer's house or proven garrison of the first century is known there. [Grey, BYU](https://rsc.byu.edu/ministry-peter-chief-apostle/simon-peter-capernaum-archaeological-survey-first-century-village); [Bible Odyssey](https://bibleodyssey.com/articles/capernaum/) suggests he may have been an officer of Herod Antipas. That Marcellus is "an officer of Rome" is the game's story.
- *Rooms round a court, not a Roman house with colonnades:* the Roman plan was not common in Galilee this early; houses at Gamla, Yodefat and Capernaum are rooms clustered round a courtyard. [Posen Library](https://www.posenlibrary.com/node/11894).
- *What an officer's house held:* in Roman forts the commander's house had dining room, kitchen, study, bedrooms and stables round a central court. [Segedunum guide](https://www.northeastmuseums.org.uk/segedunum/files/369566-a-short-guide-to-buildings-within-the-fort.pdf). That is Britain, a century or more later, and a higher rank.
- *Painted walls:* a centurion's house at South Shields had red and white wall painting and whitewash, about AD 230. [Current Archaeology](https://archaeology.co.uk/articles/features/south-shields.htm).
- *A stable with a large trough:* rock-cut stables of the first century at Eilabun in Galilee. [Jewish Virtual Library](https://www.jewishvirtuallibrary.org/archaeology-in-israel-biblical-era-roman-stables). No size of a stall was found.

*Guessed:* every outline, size and position; the two courts with a wall and a gate between them; the gatehouse; which room belongs to whom; the armor room behind the office; the shrine in the court; three couches in the dining room.

**D244. The rooms.**
- *Front:* stable 3.6 x 5.0, stable boy and saddles 2.6 x 3.6, gatehouse 3.1 x 3.6, steward 3.6 x 4.6, armor and strongbox 3.6 x 5.3 m, reached only through the office.
- *Sides:* fodder 3.1 x 3.1, kitchen 3.1 x 3.3, office 4.2 x 5.3 m.
- *Back:* food store 3.1 x 3.3, cook and servant 3.3 x 4.5, dining room 3.3 x 6.6, Marcellus 3.3 x 3.4, Greek tutor 3.0 x 3.3 m.
- The gatehouse opens into the house court; the horse goes through it and the gate in the dividing wall to the service yard. 12 steps lead to the office roof, a ladder to the roof of Marcellus's room.
- The household is the one of the town plan: Marcellus, his steward Philon, the cook Phoebus, the servant Tychon, the stable boy Syros and the tutor Theodotos. It is one house in the town, so it gets no mirror.
- It passes the checks of D179 and D204, except that corners may be square here (`min_crooked_deg` is 0 in its preset).

**D245. How straight and square Roman buildings were.** Matt's question of 2026-12-26. Short answer: they were meant to be straight and square, and came out nearly so. The crooked walls of our village houses (D177) stay as they are; this is for Roman buildings only.

*Found or written down:*
- *Right angles were set out with an instrument,* the groma, from a point in the middle of a fort. Inside the fort at Metchley in Britain two buildings of one range differ by 3 degrees and two building stages by 7; the interior at Pen Llystyn came out as a parallelogram, less exact the farther from the starting point. [Metchley report](https://www.fulcrum.org/epubs_download_interval/cn69m7488?chapter_index=166&title=7.+Discussion+and+Synthesis).
- *The same in this country:* the large camp at the foot of Masada (about AD 73) is of the "playing card" type but slanted like a rhombus, 168 x 136 m. A building in it is probably the quarters of the legion's senior officers: rectangular, with two dining rooms, a living wing and a service wing with a kitchen. [New Encyclopedia of Archaeological Excavations](https://library.biblicalarchaeology.org/book/the-new-encyclopedia-of-archaeological-excavations-in-the-holy-land/masada/).
- *Plaster was trued* with rule and line, plumb line and square corners, in several coats. [Vitruvius 7.3](https://www.lexundria.com/vitr/7.3/mg). A dining room should be twice as long as wide. [Vitruvius 6.3](https://www.lexundria.com/vitr/6.3/mg). Walls: small stones with plenty of lime mortar, or two faces bonded through a core. [Vitruvius 2.8](https://www.lexundria.com/vitr/2.8/mg). He describes Italy, not Galilee.
- *Whitewash inside and out, red and white painting* in the centurion's house at South Shields (about AD 230); its outer walls were rough facing stones in clay, without mortar. [Current Archaeology](https://archaeology.co.uk/articles/features/south-shields.htm).
- *The nearest house of the kind:* at Omrit in the north of Israel, late first or early second century, with plastered floor and frescoes of plants, fish and ducks; its excavator thinks it may have been built for a Roman official. No plan or sizes were found. [Archaeology Magazine](https://archaeology.org/news/2017/02/21/170221-israel-roman-house/).
- *Roofs:* flat in first-century Galilee ([Nazareth Village](https://nazarethvillage.com/about/research-and-archaeology/the-houses/roofs)); roof tiles came in with Roman public and military buildings ([overview](https://www.israeliarchaeology.org/תקופות/התקופה-הרומית/?lang=en), which gives no date).

*Not found:* a measured plan of any officer's house of our date in Galilee, room sizes of a centurion's quarters, window sizes. The one large study of centurions' quarters (Hoffmann 1995) could not be opened.

*What the plan takes from it:* every wall straight, one line of rooms on each side, 59 cm thick (two Roman feet) against 50 cm in the village; the dining room exactly twice as long as wide; the whole house slanted by 0.7 degrees, as a setting-out error. *For the building:* squared basalt in even courses, lime plaster outside and in, white walls with red bands and a red base in the dining room, office and bedroom. *Guessed:* the wall thickness, the size of the slant, where the paint is, the flat roof (tiles would be possible for an officer, but are not proven here so early).

**D246. The centurion's walls** (stage 2). Squared basalt blocks in level courses 30 cm high, about one Roman foot, so that wall courses, corner stones, door tops and door beams share the same lines. Joints are about 1 cm. The course height and block lengths are guesses. The windows are those of D248.
- *Plaster and paint* (stage 3): a coat of white lime on the outside from 60 cm up, over a foot of bare basalt, and on the parapets; the walls of the courts stay bare. Inside, the dining room, office and Marcellus's room are white with a red base 60 cm high, a thin red line above it and a red band at 1.95 m. Red and white painting and whitewash are from South Shields (D245). The bare foot, the heights of the bands and the shade of red are guesses. The parapets are straight and the beam ends stay hidden in the walls.
- *In the builder:* `plaster` -> `bands`, `outside`, `reveal`; `roofs` -> `parapet_mat`.
- *In the builder:* a squared block (`block` in `cut_shape`), corner stones cut the same way (`quoins` -> `cut`), corner heights in step with the courses when `quoins` -> `height` gives one number twice, and crisp edges (`sharp_deg`). Houses that don't ask for them are built as before.

**D247. Roman household things.** Fifteen new models in `house/roman.py`, for this house and for later Greek and Roman buildings. No marble, statues, standards or emperor's image: a soldier's house, good but plain.

*Found:*
- *Silver cup*, 11 cm high: the Warren Cup is 11 x 9.9 cm, AD 5-15, and is said to come from Bittir near Jerusalem. [TheCollector](https://www.thecollector.com/gallery/warren-cup/)
- *Folding stool*, 46 x 40 x 43 cm: an iron one in Brussels is 56 x 38.7 x 37.5 cm. [Europeana](https://classic.europeana.eu/en/item/322/Museu_ProvidedCHO_Mus_es_Royaux_d_Art_et_d_Histoire_103426)
- *Cupboard shrine*, 73 x 163 cm: a small temple with columns over a cupboard, from Herculaneum V.31. [pompeiiinpictures](https://pompeiiinpictures.com/herculaneum/Ins%205/Herculaneum%205%2031.htm)
- *Vine staff, medals on a harness, sword, dagger, greaves, belt with bronze plaques:* the tombstones of the centurions Marcus Caelius and Marcus Favonius Facilis. [Livius, Caelius](https://www.livius.org/articles/person/caelius/), [Livius, Facilis](https://www.livius.org/pictures/england/colchester-camulodunum/colchester-tombstone-of-centurion-marcus-favonius-facilis/)
- *Saddle with four horns, no stirrups:* two horns in front lean out over the thighs, two behind stand straight. [EXARC](https://exarc.net/ark:/88735/10554), [Britannia](https://www.cambridge.org/core/journals/britannia/article/roman-cavalry-saddle/B94F665AA39C169357EB255B87796211)
- *Jars of fish sauce:* a Spanish one was found in Herod's Masada. [Hebrew University](https://cris.huji.ac.il/en/publications/salted-fish-and-fish-sauces-from-masada-a-preliminary-report/)
- *Dining:* three couches in a U round a table. [Metropolitan Museum](https://www.metmuseum.org/en/essays/the-roman-banquet)

*Guessed:* the crest set crosswise on the helmet and the mail shirt (general knowledge, not confirmed by the pages above); the saddle's size; the jars' height of 95 cm; the couches' sizes; the incense bowl, roster board, horse brush and bridle; who owns what and where it stands.

*For the story:* four silver cups belong to the dining table and one is missing; horse hairs lie on the dining room floor; a handful of coins lies by the trough; new leather sandals stand by the stable boy's bed.

**D248. Windows and roofs: like Italy or not?** Matt's question of 2026-12-26: look up window sizes; were the roofs like those in Italy?

*Roofs, found:* not yet. No roof tiles were found in any of Herod's buildings, and hundreds of dig reports from this country name none from the Persian to the Herodian period. They become common after AD 70, with the Tenth Legion. Until then houses and public buildings alike had flat roofs of beams, branches, reeds, mud and plaster, also those of rich people who liked Greek ways. [Vukosavović and others 2022](https://www.archaeopresspublishing.com/ojs/index.php/jhp/article/download/1973/1548/14344), pages 54 to 56. So this house keeps its flat roof. For later tiled buildings elsewhere: pan tiles at Pompeii measure about 59-69 x 47-52 cm. [Wikander](https://publicera.kb.se/opuscula/article/download/61483/49499/155059)

*Windows, found:* a study of doors and windows in Roman houses in Italy (Michielin, Edinburgh 2019; about 460 windows with a known width). [Thesis](https://era.ed.ac.uk/server/api/core/bitstreams/2dcffd4a-4699-459c-a94a-f79f5170c27d/content)
- Width and height keep nearly the same proportion in all places and centuries (p. 210 to 211); openings wider than high are rare (p. 179), but the average for windows is only in a diagram, so our 0.67 to 0.75 is a guess. Ground floor windows average 1.20 m wide (p. 220).
- Windows that widen toward the room average 60 cm and are most common in the early Empire (p. 214 to 215). Windows facing outward at Herculaneum are about 70 cm wide (p. 188).
- 45% have their sill between 90 cm and 1.5 m, 42% higher, and the high ones are much smaller (p. 219).
- The bars that survive are mostly iron, 1 to 5 cm thick, 6 to 38 cm apart upright and 6 to 23 cm across, uneven even within one grille (p. 221). Shutters with two leaves are the kind recorded most.

*Ours:* 60 x 90 cm with the sill at 1.2 m on the outer walls, 45 x 60 cm at 1.5 m for the stable, kitchen, store and servants, 90 x 120 cm at 90 cm where the dining room and the office look into the court. All have iron bars, about 17 x 20 cm apart, and two-leaved board shutters; no glass. No measured windows of an officer's house in Galilee were found, so using the Italian sizes here is a guess.

*In the builder:* `fit` -> `bars`, `leaves`; `fittings` -> `window_bars`; `home` -> `pegs` -> `iron`: iron pegs in drilled holes, since the joints of squared masonry are too fine for wooden ones (a guess).

**D249. The centurion's house, finished.** What the photo round from every side changed:
- *Plaster at the yard walls:* the outer coat felt the stones of the yard walls and swelled onto them. It now ignores what stands in front of its own wall, so it ends in a straight edge.
- *Window reveals:* in openings that widen toward the room, the plaster follows the slope of the jambs to the back (`plaster` -> `reveal`).
- *Under the ceilings:* village roofs bed their mud 12 cm down over rough wall tops (`mud_bed_drop`); these tops are level, so it is 1 cm here.
- *Tables:* stone only in the dining room and the office; plain wooden ones for the kitchen, the steward and the tutor (a guess: the better tables stand where guests are received).
- *Bronze:* brown and gold, not green, since it is in daily use.
- *Shutters in Unreal:* every leaf is a part of its own, placed as it hangs by default; the manifest gives the turns that shut it and open it wide.

**D250. Terraced houses: floor plans (types E and T; built since, see D251).** Matt's request of 2026-12-26: terraced homes, some of them for Capernaum. Drawn by `presets/sheets/type_e_plans.py`; pictures in `renders/type_e/`.

*Found:*
- *Gamla's houses* stood close together on a slope so steep that the town seemed to hang; when Roman soldiers climbed on the low roofs, houses fell and pulled down those below them. [Josephus, War 4.5 to 4.26](https://lexundria.com/j_bj/4.1-4.30/wst)
- *Yodefat's houses* stood on terraces with their backs cut into the rock; where it was steep the rooms went up like steps, each up to half a meter higher than the last. [Jewish Virtual Library](https://www.jewishvirtuallibrary.org/yodefat). Walls of fieldstone, probably with mud plaster, floors of leveled rock or beaten earth. [New Encyclopedia of Archaeological Excavations](https://library.biblicalarchaeology.org/book/the-new-encyclopedia-of-archaeological-excavations-in-the-holy-land/yodfat/)
- *The roof below as the yard above:* given for Gamla, Yodefat and Khirbet Qana by a secondary article that follows Fiensy's house types. [Waterfields Journal](https://thewaterfieldsjournal.substack.com/p/nazareths-houses-village-layout-and). We did not see it in a dig report: the Gamla architecture volume could not be opened.

*Guessed:* every plan; 3 m from a floor to the roof one walks on (it fits the rows in `gamla.json`, where one floor is about 3 m above the next); that Capernaum had such houses at all. The houses dug there stand on flat ground by the shore, and the slope is that of our map.

*Slopes in Capernaum,* measured on the ground before it was cut level: ten of the family houses, besides Avtalion's, stand where the land rises 4 m or more across the lot. In all ten the street door is on the downhill side, so the plans put the street at the bottom.

**D251. Terraced houses: two levels, two presets.** Matt approved the plans of D250 on 2026-12-26 and asked for all seven with mirrors.
- *Two levels (T1, T2, T3):* each level is a preset of its own (`t_1` at the street, `t_1u` above), built and checked alone with its floor at 0. The upper one stands 2.994 m higher, level with the lower roofs, at the same x and y (`house/levels.py`). The upper yard runs out over the lower roofs: those have no parapet on that side (`open_edges`), only toward the street.
- *Walls in the hill:* the back and side walls of the lower level hold the earth themselves. They are solid stone from the lower floor up to the upper yard, without door or window (lamp niches are only cut into the room side), so the ground can lie right against them. The windows in the north wall of the upper rooms are about 1.5 m above the upper floor: behind them the ground has to stay at the height of that floor.
- *Small houses (E1 to E4):* one level, the back in the hill. The roofs at the back have no parapet where they carry the yard or lane above. E4 is entered from the lane above: its street door is 3 m up, with steps down into a court.

**D252. What changed from the plans while building.**
- Steps between the levels: 13 steps of 23 cm, 0.9 m wide in T1, T3 and E4, 1.0 m in T2 (guess; the ones in our other houses are as steep).
- T1: the steps start farther back, so that the top one meets the upper yard; the door to the shop is 0.9 m wide.
- E1: the oven stands in the corner, to keep the foot of the ladder free.
- E4: the wall beside the gate rises to the height of the lane, as a parapet for the steps (Deut 22:8).
- Doors between two rooms have neither mat nor curtain.
- Each house has its own shade of mud and wood; each mirror is built with its own seed. A roof roller lies on T1 and E3.

**D253. What the photo round changed on the terraced houses.**
- E2, E3 and T3: the high yard walls start 27 cm out from the corner of the house, so their stones no longer come through the roof's mud edge.
- E4: the roof edge is open round the pier of the gate, up to the corner. The gate's beam lies over the whole pier (`rest`).
- All: the clay under the ceilings ends in an uneven, hand-smeared line over the top stones (`bed_wander`, `mud_bed_drop`); a straight line made the stones look cut off. The houses published before keep the old line.
- After the repairs all fourteen houses (20 levels) were built, walked and photographed again.

**D254. Export of the terraced houses.** Two sets on 2026-12-27, made like the other village sets, each complete by itself.
- *Type T* (`export/village_t`): 12 models, two for each house, 530 FBX files and 200 textures, zip 988 MB. The manifest names the other level and the height between them (299.4 cm).
- *Type E* (`export/village_e`): 8 models, 318 FBX files and 144 textures, zip 453 MB.
- Both folders passed the script's checks and the walk through the collision. Not tested in Unreal.
- *Published* on 2026-12-27 with Matt's go-ahead, as `village-houses-t.zip` and `village-houses-e.zip` in a release of their own (`export-2026-12-27-terraced`). The other releases did not change.

**D255. Plans of the large town houses (F) and the Greek homes.** Drawn for Matt's approval on 2027-01-01 with `presets/sheets/type_fg_plans.py`: two for Magdala, four large and five small Greek houses, two Greek houses on two levels for Tiberias, a mirror of each.

*Found:*
- *Magdala:* building E1 had a courtyard of about 50 m² with a basalt floor and a ritual bath in its north-east corner. Read only in search extracts of the report ('Atiqot 90, 2018); the pages themselves could not be opened. Our two paved courts are 51 to 52 m².
- *Ritual bath:* a pool in a house at Magdala measures 2.2 x 2.3 m and is 2.0 m deep, with seven steps down from the south over its whole width, unplastered, in a small flagstone-paved room, filled by ground water. [Bonnie, catalogue of stepped pools, no. 30](https://zenodo.org/records/1482679/files/Being%20Jewish%20in%20Galilee_app_B_SteppedPools.pdf). Shealtiel's bath takes this size.
- *Gamla's mansion* (Area K): a front of squared stone, almost no right angles, doorways of 1.5 and 1.65 m, no plaster found. [New Encyclopedia](https://library.biblicalarchaeology.org/book/the-new-encyclopedia-of-archaeological-excavations-in-the-holy-land/gamala/). So the two F houses stand slightly out of square.
- *Delos, House on the Hill:* 18.6 x 18.9 m; north rooms 5.1 m deep and 8.15, 5.06 and 3.08 m long; an open court of 4.2 x 4.45 m with three columns a side about 2.4 to 2.5 m apart; a cistern under the court; red and black painted stucco. [Martienssen](https://wiredspace.wits.ac.za/server/api/core/bitstreams/247315ae-f494-4812-9031-4ee7735063fa/content). G2 follows it.
- *Delos in general:* blank walls to the street, shops opening on it, columns only in the richest houses, most houses of one storey. [French School at Athens](https://www.efa.gr/delos-la-ville-et-l-habitat-3/). The smallest ordinary houses cover about 65 m² (Trümper 1998, as quoted in search extracts); our small ones cover 58. Upper rooms could be let separately. [Zarmakoupi](https://research-bulletin.chs.harvard.edu/2013/10/25/the-city-of-late-hellenistic-delos/)
- *Near the lake:* a villa with columns and painted stucco at Tel Anafa, late 2nd century BC. [Image caption](https://library.biblicalarchaeology.org/images/bsba250605000ljpg/)

*Not found:* any first-century house at Hippos or a private one at Tiberias.

*Guessed:* every plan; that Greek families there lived in houses like those of Delos; the porch on three columns; who has which room. Flat roofs as in D248.

**D256. Columns, porches and open courts.** Matt approved the plans of D255 on 2027-01-01 and asked for mirrors of all.
- **Columns** (`house/columns.py`): stuccoed stone with a plain Doric head on a square block, 29 to 40 cm thick; painted red at the foot in G2; plain basalt ones at the sculptor's. Heights, thickness and the red foot are guesses after the look of Delos.
- **Porch roofs** lie on one thick timber beam from column to column (`front_beams`). They are flat mud roofs like the rest and a little lower at the eaves.
- **The steps** go up inside the ring of porches, in a slot between two roofs with a parapet on each side. In S3 the court is too short for steps, so a ladder stands on the kitchen wall.
- **Walls** of the Greek houses are straight and square, of basalt in level courses, white lime outside above a bare foot. The two F houses stand slightly out of square (D255).

**D257. The ritual bath** (`house/pool.py`) has the size of the one in D255: 2.2 x 2.3 m, 2.0 m deep, seven steps over the whole width, unplastered stone. The water stands 72 cm below the floor; that height is a guess. The pool lies 50 cm further from the door than on the plan, so one can walk round to the rest of the room without stepping into it. The level above needs nothing; the ground under it needs a hole.

**D258. Who lives there and what they own.** The families are those of the plan doc. All placing of things is a guess, and so are these models in `house/greek.py`: cistern mouth with a wooden lid, racked shipping jars, store jars sunk in the floor, a draped statue, a grave slab with an empty field, a column head waiting for its cart, a knee-high court altar, the physician's case, the architect's whitened board. The statues and altars stand only in the Greek houses, none at Magdala.

**D259. The mirrors** have a seed, mud and paint of their own. Two belong to other families: G3's to Menandros, wine merchant (shipping jars instead of grain sacks), T5's to Herakleides, architect (drawing board and chest instead of the physician's things).

**D260. What the walk test found.** A player 1.8 m tall and 60 cm wide reaches every room and roof of all 32 models, after these corrections:
- Plaster hung into a doorway where the door spans the corner of two rooms' outlines; now cut clean.
- A slit of up to 30 cm in the collision between the top step and the roof; the top step's collision now runs on under the roof's edge.
- The upper floor of T4 was closed over the steps in the collision; now open.

**D261. What the look from all sides found** in these houses, corrected in the builder, so every later house gets it too:
- **Lime coats:** two coats meet exactly in the middle of a doorway; the outer coat covers the free end of a wall and has a top, so no dark slit shows between two storeys or under a ladder's way in; the narrow stairwells stay bare stone.
- **Stones:** corner stones, step sides and the free back of a stair have faces of their own instead of bare mud.
- **Roofs:** round a corner with no parapet on either side none stands on the corner either; the mud roofs of the two F houses cover the corner stones.
- **Porch windows** have shutters and bars like the others.
- **Floors:** paving stones stop at the edge of a stairwell and of the ritual bath. The bath itself was missing from its room until then.
- Left as they are: the thin slot between a stair landing's parapet and the house's, and the bare basalt walls of the yards.

**D262. Export of the Greek homes and town houses.** Three new sets on 2027-01-01, and type T with two more houses. Each folder is complete by itself.
- *Type F* (`export/village_f`): 4 models, 458 FBX files and 157 textures, zip 825 MB. The ritual bath reaches 2.3 m below the floor, so the ground needs a hole there.
- *Type G* (`export/village_g`): 8 models, 756 FBX files and 196 textures, zip 1165 MB.
- *Type S* (`export/village_s`): 12 models (the wine shop is two, one for each level), 451 FBX files and 244 textures, zip 602 MB.
- *Type T* (`export/village_t`): 20 models, 950 FBX files and 318 textures, zip 1604 MB. The twelve models of D254 did not change; `t_4` and `t_5` with their mirrors are new.
- All four folders passed the script's checks and the walk through the collision, also down into the ritual bath and out. Not tested in Unreal.
- *Neighbor sides:* only the wine shop may touch a neighbor, on the east and the north at its street level, and there its upper room has a window or a spout, so nothing higher than that level. All other houses have windows or spouts on every side, as in the approved plans, and need a gap.
- Silver and the wall paints have no plain version in the other exports. Things that several houses share now take the first house's version, named `Village_...`.
- *Published* with Matt's go-ahead (Yes on 2027-01-02, 04:23 UTC) in a release of their own (`export-2027-01-01-greek`). Its `village-houses-t.zip` replaces the one of 2026-12-27; the other releases did not change.

## Buildings other than houses

The harbor, wells, ovens, shops, workshops, tombs and field buildings are made by the package `buildings/`. What the sources give for each, and what is a guess, is in [buildings/SOURCES.md](buildings/SOURCES.md). Numbered B, apart from the houses' D.

**B1. From plan to building.** The plans in `buildings/plans/` were approved first; the builder reads the same shapes, so a wall stands where its plan has it. `buildings/catalog*.py` adds what a plan does not show: windows, roofs, tools, goods. Materials and things are those of the houses, stones are laid by `buildings/masonry.py`.

**B2. Roofs and parapets.** Mud parapets come from the houses' own code (`house/roofs.py`), 75 cm high or more, and run on round an open stair landing. The two field towers have dry stone ones. Every reed roof is held at each corner by a post or a wall.

**B3. Collision and checks.** Collision is a list of upright solids kept while building. `python -m buildings.checks` walks a player 1.8 m tall and 60 cm wide to every place named on the plan, and lists what is seen but not solid, solid but not seen, and open edges over 1 m. What stays: open edges of quay, jetties, unfinished synagogue walls and steps; a loose mooring rope, a few thorn twigs, small mismatches on one tomb's rock, and gaps in the stripped boat too narrow to pass.

**B4. Mirrored buildings.** Only what stands in more than one place has one: 13 of the 35. A mirrored building is laid with a seed of its own and then turned over, so its stones are not a reflection. The things in it are not reflected, only their places. Unlike the houses' twins it is made by turning the finished building, because these plans hold single shapes and not a layout of rooms.

**B5. Unreal export** (`python -m buildings.export`, to `export/buildings/`).
- All parts of a building share one origin, so they need no positions of their own.
- Stones keep 20% of their triangles. Beside the full ones the pictures show next to no difference; the whole set has about 8 million triangles instead of about 35. Plaster is a part of its own and is not thinned, because thinning cracked it.
- The stones are not baked down to flat walls as in the houses: the buildings are few, and their stones carry shapes (columns, curbs, quays) that a flat wall would lose.
- Every mesh has one vertex colour layer, with one rule for all materials: own colour in RGB, brightness in alpha.
- Parapets are unrolled for their texture along the wall and over the top. Projecting it from the sides, as for stones, broke it into patches on such a wavy surface.
- Doors are parts of their own, with the pivot at the hinge.
- All 309 files read back the same, and a player walked through the collision read from the files reaches every place in all 48. Not tested in Unreal.

**B6. Wells: ring stones with lids.** The first wells had a wide curb of small stones, and the one at the inn a roller on two posts. Cisterns dug up at Bet She'arim in Lower Galilee, most of them from the late 1st or early 2nd century, had a ring-like stone with a lid over a shaft 0.5 to 0.9 m wide; the Mishnah expects a pit to be covered. So all three wells now have a low rim, a ring or square cap stone with a narrow mouth, rope grooves and a stone lid: half drawn aside in town, closed on the road, lying beside the village one. The lids are parts of their own and can move. No bucket or rope is left at a well (Matt, 2026-12-26): each household brought its own. Sources: [buildings/SOURCES.md](buildings/SOURCES.md).

**B7. The Roman post and bath look Roman.** Matt asked on 2026-12-26 for Roman buildings after real finds and approved this look the same day; the layouts did not change. Walls are straight and square, of squared basalt in level courses of 30 cm. Outside is white lime over a bare foot of 60 cm; the post's yard side stays bare stone. The rooms are white with a red base, a thin line and a red band. Roofs stay flat with a straight plastered parapet, because no roof tiles are known in this country before AD 70. The post's windows are 60 x 90 cm, high and barred; the bath's are 40 x 60 cm to keep the heat in. The heights of the bands, the course height and the window sizes are guesses. Sources: [buildings/SOURCES.md](buildings/SOURCES.md).

**B8. Boats and carts.** Matt asked on 2026-12-26 for the vehicles used in Capernaum, boats included, and approved the finished set the same day.
- **Which:** the plan doc's Vehicles tab names the first three carts for Capernaum and the lake's five boats. Built with them: the hand barrow and Malluch's wreck. Left for later: four-wheeled wagon, traveling carriage, racing chariot, litter, boats of other waters.
- **After finds:** fishing boat (the boat from Ginosar, with Steffy's bow, stern and rowers), cargo boat (the Magdala mosaic as Raban reads it), wheels and ox cart (Roman finds and texts). Skiff, patrol boat, smugglers' boat and hand cart are our own designs. See `vehicles/SOURCES.md`.
- **For the player:** floor boards 30 cm above the keel in the fishing boats and a step before each deck, so no step is over 45 cm.
- **Parts and states:** every craft is a set of parts with pivots, and its list says where each part stands in each state (sail up, rowing, beached, tipped...). The five fishing boats share all parts but hull and sails.
- 128 files read back the same. In all 76 states a player can walk round the craft, and in the boats reach floor and decks where oars or cargo do not fill them, on the collision read from the files. Not tested in Unreal.

**B9. One design of boat.** Matt asked on 2026-12-26 that the boats in the buildings have the design of the boats built as vehicles.
- **Boatyards:** the four hulls on props are now built by the code of the lake's fishing boat (`vehicles/boats.py`): under repair with planks off (Tobi, Hothir), in frames and stripped (Jarib). The older hull in `buildings/parts.py` is gone. The yards keep their layout, and every named place is still reached.
- **Zebedee's jetty:** the oar lying there is as long as the boats' oars (3.3 m).
- **Peter's and Hanan's shore:** their exports still hold an older boat each (`SM_Boat`, `SM_Hanan_FamilyBoat`). The notes tell Alex to put `fish3` and `fish1` there instead; those two houses were not exported again.

**B10. The rest of the Buildings tab.** Matt asked on 2026-12-27 for the rest of the list, researched, with Roman buildings built the Roman way and variants of whatever is used more than once.
- **162 pieces** in six groups (`buildings/plans/group5.py` to `group10.py`, models in `buildings/catalog_water.py`, `_work`, `_faith`, `_roman`, `_hidden` and `_small`). Matt has not yet approved them one by one.
- **Roman and Greek buildings** have straight walls, square corners and level courses, like the centurion's house. Village buildings stay crooked.
- **Left out:** watermills, screw presses, big round tomb stones, aqueducts, town walls at Magdala and Tiberias (only the south gate), and Hippos's 2nd-century bathhouse, theater and great entrance.
- **Ruins** have broken tops that slope, not steps like battlements.
- **Checked:** in every piece that can be entered, a player reaches every named place. Two harbor breakwaters have no walk.
- Sources, and what is a guess: `buildings/SOURCES.md`, groups 5 to 10.

**B11. The export of the 162.** Made on 2027-01-01, in a folder of its own (`export/lake_buildings`), by the same scripts with `BUILDING_SET=rest` set; the first 15 buildings' files did not change.
- **Mirrored versions** of the 17 pieces that stand in rows or more than once near each other on the map: shops, field huts, field presses, sheep pens, house cistern, pigeon cave, old tombs, smugglers' cove.
- **The two stoniest models** (`inn1`, `oldgate`: about 70,000 stones each) are thinned in portions and further than the rest, to under 1 million triangles each.
- **The round tower of Hippos's gate:** its inner doorway is now 185 cm high. At exactly 180 cm a rounding in the file shut a player out.
- **Each list says what the ground needs** (`ground`, `holes_in_the_land_ue_cm`, `lake_level_ue_cm`). Where each piece stands is in witness-terrain.
- All 887 files read back the same, and a player walked through the collision read from the files reaches every place in all 177 that can be walked. 14 of them were pictured again from the exported files. Not tested in Unreal.
