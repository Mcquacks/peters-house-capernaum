# PETERSHOUSE.md: Blender model of Peter's house, Capernaum, c. AD 30

Claude Code: read this whole file before you start. Work one stage at a time. At the end of each stage, render the check images listed for it, stop, and wait for approval before starting the next stage. Re-read this file at the start of every stage.

## Goal

Write a Python script for Blender (bpy) that procedurally builds the most historically accurate model possible of the house block traditionally identified as Peter's house in Capernaum, as it stood around AD 30. The model has two uses:

1. Still renders, to check accuracy.
2. Export to Unreal Engine 5 as game assets. The game is a first-century open-world story game, and this house is the player family's home in the first playable area.

**Historical accuracy comes first.** When realism and evidence disagree, follow the evidence. When the evidence is unknown, pick the plainest option common in 1st-century Galilean village houses, and record the choice in `DECISIONS.md`.

## Project setup

- Target Blender 4.2 LTS or later. Check the installed version with `blender --version`, and use only APIs that exist in it.
- Scripts run headless: `blender --background --python build_house.py -- --stage N`.
- Folder layout:
  - `build_house.py`: the entry point. Takes `--stage` and `--seed`, and rebuilds the scene from nothing on every run.
  - `house/`: one module per part (`layout.py`, `walls.py`, `roofs.py`, `openings.py`, `courtyard.py`, `materials.py`, `props.py`, `render.py`, `export.py`).
  - `params.json`: every dimension and count lives here, not in the code.
  - `reference/`: reference images the user supplies (see below). Read them, but never trace or copy copyrighted artwork. Use them only to check proportions.
  - `renders/`: check images, named `stageN_view.png`.
  - `export/`: FBX or GLB files for Unreal.
  - `DECISIONS.md`: every assumption made where evidence was missing, with its reason.
- Units are metres, 1 Blender unit = 1 m. Z is up. Y+ is north.
- Make the script deterministic: the same seed always gives the same stones.

## What the evidence says (build from this)

### Site

- Capernaum was a small, poor, conservative Jewish fishing village on the north shore of the Sea of Galilee, with about 1,000–1,500 people.
- Streets were unpaved packed dirt and pebbles, did not form a grid, and had no drains.
- Peter's house lies south of the synagogue area, between the synagogue and the shore. The lake is to the south and east.

### The house block (insula)

- One block of 4–5 rooms built around an **L-shaped open courtyard**. The largest room ("room 1") lies near the middle of the block. Later in the 1st century it was plastered and turned into a meeting room. Build it as it was before that change, as an ordinary room.
- There is **one entrance from the street, at the north-east corner of the courtyard.** Rooms open onto the courtyard, not onto the street.
- The whole later enclosure is roughly 25 × 25 m. The early 1st-century house inside it is smaller. Default to a block of about 22 × 20 m, and keep every size adjustable in `params.json`.
- Layout reference: in Leen Ritmeyer's composite plan of the Insula Sacra, the **black** walls are early 1st century. All other colours are later; ignore them. If the user puts that plan in `reference/`, match the black-wall layout as closely as possible. Otherwise use the default layout below.

Default layout (x east, y north, origin at the south-west corner of the block):

| Part | Footprint (m) | Notes |
| --- | --- | --- |
| North range | x 3–17, y 15.5–20 | Two rooms with a cross wall at x 10. Doors face south onto the courtyard |
| Room 1 (largest) | x 10–16.5, y 8–13.5 | Free-standing room in the courtyard. Door faces south |
| Inner court | x 0.4–8.2, y 7.8–14 | Walled but unroofed. Loom, goat pen. Door faces south |
| East range | x 18.5–23.6, y 3–15 | Two rooms. Doors face west |
| South-west range | x 0.4–12, y 0–6 | Two rooms. Doors face north. Stone steps to its roof run along its north wall |
| South room | x 12.4–17.2, y 0–5 | Storage. Door faces north |
| Street entrance | Gap at x 19.2–21, on the north wall (y 20) | Basalt jambs, wooden lintel, wooden door with a bar lock |

### Walls

- Built of **unworked black basalt fieldstones**, roughly 0.2–0.6 m across, laid in two faces with a rubble core. Small stones and pebbles are packed into the gaps. They are bonded with **mud or marl, not lime mortar.**
- Walls are 0.55–0.7 m thick and 2.6–3.0 m high. They are **too weak to carry a second storey**, so build **no upper floors**.
- Courses are rough and uneven. Corners use somewhat larger stones. Leave the stone exposed on the outside, with mud showing in the joints.
- Inside faces: the excavation survey (Grey) reports no interior plaster in 1st-century rooms. Other summaries mention light plaster. Default to unplastered walls with a mud wash on the lower half, and add a `plastered_interior` flag in `params.json`.
- Floors are packed earth or basalt cobbles, uneven and dark.

### Roofs (critical for the story: Mark 2:4)

- Roofs are **flat**. Build them in layers:
  1. Wooden beams (rough round logs, 0.15–0.2 m diameter, spaced 0.5–0.7 m apart) spanning the short direction of each room, with their ends visible in the wall tops.
  2. A layer of reeds or branches across the beams.
  3. A mud layer 0.2–0.3 m thick, rolled smooth, with slight sagging and cracking.
- Give each roof a slight slope or crown so water drains off, and a few clay or stone spouts.
- Put a **low parapet** around the roof edges, about 0.5–0.8 m high, in basalt or packed mud. Jewish law required one (Deuteronomy 22:8).
- Place one **stone roof roller** (a basalt cylinder about 0.5 m long) on one roof.
- **No roof tiles, no pitched roofs, no thatch.** No ceramic roof tiles have been found in 1st-century Capernaum houses. Luke 5:19 says "tiles," but Mark 2:4 describes digging through a mud roof. Mark matches the evidence.
- Also build an alternate version of the roof over room 1 with a ragged hole dug through it (beams intact, reeds and mud torn away), as a separate object that is hidden by default.

### Openings

- Doorways are about 0.9–1.0 m wide and 1.8–1.9 m high. They have a basalt threshold, rough stone jambs and a wooden lintel. Exterior doors are plank doors with a wooden bar lock. Most inner rooms have a hanging mat or curtain instead of a door.
- Windows are few, small and high: about 0.3 × 0.5 m, set about 1.8–2.2 m up, with splayed (widening) inner sides. There is **no glass.** Some have wooden shutters.

### Courtyard

- Paved with irregular basalt cobbles, with packed earth in places.
- Contents:
  - A clay bread oven (tabun): a dome about 0.8 m wide with a side opening and ash around it.
  - Two basalt hand mills (querns).
  - Storage jars and cooking pots.
  - A loom with clay loom weights in the inner court.
  - A small animal pen with a low stone wall.
  - A fig or olive tree.
  - Rough stone steps against a wall, leading up to a roof.
  - A drying rack with fish and nets.
- No olive press in this house. Put the presses in the town elsewhere.

### Objects (keep them low-poly and reusable)

- Plain local pottery: cooking pots, casseroles, wine jugs, cups, bowls and storage jars. No imported fine ware.
- Stone vessels (chalkstone cups and jugs) for handwashing. Every excavated house had them, and they mark a Jewish household.
- Clay oil lamps of the 1st-century "Herodian" type, with a knife-pared nozzle.
- Fishing gear: nets, net weights (stone and lead sinkers), bone or bronze fish hooks, baskets and stone anchors.
- Baskets, woven mats, a low table and sleeping mats. There's little furniture.
- **Not allowed:** glass windows, roof tiles, lime-plastered exteriors, second floors, chimneys, iron hinges, paved streets, ceramic floor tiles, or anything Byzantine (the octagon, mosaics, the white limestone synagogue).

### Nearby setting (stage 8 only, kept simple)

- Unpaved dirt lanes on the north and west sides.
- The shore 20–40 m to the east and south: rough basalt along the water and **one small stacked-stone jetty, not a big harbour.**
- A boat drawn up on the shore, modelled on the 1st-century Galilee boat: about 8.2 m long and 2.3 m wide, with a mast and a square sail.
- A fish seller's linen awning near the shore.

## Stages

**Stage 1: Layout.** Build the walls as simple boxes from `params.json`, with door and window gaps, plus a ground plane and the courtyard outline. No textures yet.
*Check renders:* a top-down orthographic plan with a 1 m grid and labels, and one isometric view from the south-east.

**Stage 2: Stone walls.** Replace the boxes with procedural stone walls. Either instance individual stone meshes along each wall face with random size, rotation and slight bulge, or use a displaced wall mesh driven by a Voronoi stone pattern. Fill the gaps with mud. Corners use bigger stones. Offer both a high-detail version and a low-poly version, the second for Unreal (see stage 9).
*Check renders:* one close-up of a wall corner and one full view.

**Stage 3: Roofs.** Build the layered roofs, beam ends, parapets, spouts and roof roller, plus the hidden "dug-through" roof variant for room 1.
*Check renders:* an aerial view, a cutaway section through room 1 showing the roof layers, and the dug-through variant.

**Stage 4: Openings.** Add thresholds, jambs, lintels, plank doors with a bar lock, curtains, splayed windows and the street entrance.
*Check renders:* the street entrance from outside, and a courtyard view toward room 1.

**Stage 5: Courtyard.** Add the cobbles, oven, querns, steps to the roof, loom, animal pen, tree, drying rack and jars.
*Check renders:* two courtyard views at eye level (1.65 m camera height).

**Stage 6: Materials.** Use procedural materials only, with no downloaded textures:
- Black basalt: dark grey to black with a slight vesicular (pitted) texture.
- Dried mud: tan to brown, with cracking.
- Rough wood, reeds, linen, coarse wool, terracotta and chalkstone.
- Add dirt and soot near the oven and wear on thresholds.

Bake the materials to texture maps at 2048 px for export.
*Check renders:* the same views as stage 5, plus a material swatch sheet.

**Stage 7: Objects.** Add the pottery, stone vessels, lamps, fishing gear, mats and baskets. Model each object once and place it as an instance.
*Check renders:* an interior view of one room, and the object sheet.

**Stage 8: Setting and lighting.** Add the lanes, shore, jetty, boat and awning. Light the scene with a Nishita sky and late-afternoon sun from the west, and render in Cycles.
*Check renders:* a hero shot from the north-east lane toward the street entrance, a lake-side view, and a high aerial view.

**Stage 9: Export to Unreal.**
- Export each part as a separate mesh: every room, every roof, the doors, the props and the courtyard paving. Apply transforms, set pivots at the base, and export to FBX with a scale that matches Unreal (centimetres).
- Use the low-poly walls with baked normal maps. Give big static meshes clean geometry so they can use Unreal's Nanite.
- Add a simple collision mesh (named with the `UCX_` prefix) for each building piece.
- Write `export/README.md` listing each file, its polygon count and its materials.

*Check:* polygon counts per object, and one render of the low-poly set.

## Rules for every stage

- Run the script, render the check images and look at them yourself before reporting. Fix anything that clips, floats or looks wrong first.
- Report what changed, the image paths, and every new entry in `DECISIONS.md`.
- Keep the code commented. Sizes come from `params.json`, never hard-coded numbers.
- If any step would contradict "What the evidence says," stop and ask.

## Sources behind this spec

- Matthew J. Grey, "Simon Peter in Capernaum: An Archaeological Survey of the First-Century Village," BYU Religious Studies Center.
- Excavation reports by Virgilio Corbo and Stanislao Loffreda (Franciscan excavations, 1968–1986).
- Leen Ritmeyer, the Capernaum town plan and the composite plan of Peter's house (reference only, copyrighted).
- Biblical Archaeology Review: articles on Peter in Capernaum, the Capernaum synagogue, and Mendel Nun's survey of Galilee harbours.
- The Galilee boat (Ginosar), 1st century AD.
