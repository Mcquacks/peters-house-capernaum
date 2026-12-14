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
- **West rooms:** *W1* (small, with a door north into North room W), *W2* (narrow, door north onto a passage from the courtyard), and *W3a* and *W3b* (connected by a door, with W3b's door opening south onto the south courtyard).
- **Central room:** about 3.3 × 6.7 m, with its door facing west onto the oven strip of the north courtyard.
- **Room 1 (largest):** the "venerated room" of the plan, about 6.2 × 6.8 m inside.
- **South-east:** *SE small*, *SE mid* (an alcove, open south-west) and the *SE room* (about 3.9 × 5.5 m, door north).

**D16. Wall sizes.** All walls are 0.6 m thick, matching the plan's drawn thickness of about 8 px (0.6 m) and inside the spec's 0.55–0.7 m. Room walls are 2.8 m high, which is inside the 2.6–3.0 m range. The free-standing east wall of the north courtyard, which carries the main entrance, is 2.4 m because it carries no roof. Three short stub walls (beside the oven, and an L south-west of room 1) are 1.2 m. The plan shows them only as short lengths, so their height is unknown, and I used the plainest low wall.

**D17. Openings.** Door gaps follow the plan's gaps:
- *Main entrance:* 1.0 m wide, on the east side of the north courtyard at its north-east corner.
- *Other doors:* 0.8–1.1 m wide.

All doors are 1.85 m high. Windows are not shown on any plan, so I placed 7 small high windows on courtyard-facing walls:
- size 0.3 × 0.5 m, sill at 1.9 m;
- none in walls facing the street.

**D18. Plan view is a section cut at 1.2 m.** This is a rendering choice, not a historical one. Seen from straight above, the wall over each door hides the gap, so the plan render uses copies of the walls cut off at 1.2 m. Door gaps show in red. Windows sit above the cut, so they are marked in blue on the cut wall tops.

### Points where the references contradict the spec (awaiting your call)

**Q1. The south courtyard is open.** Neither plan draws a wall on the south or west side of the south courtyard, and Ritmeyer's AD 30 view shows it open toward the shore and the fish stalls. The spec says "one entrance from the street". For now it is modelled open, as the evidence shows.

**Q2. Room 1's doors.** The plan puts room 1's main door on its **north** side, onto the north courtyard, plus a second door on its south side. The spec's table says "door faces south". The model follows the plan.

**Q3. Which space is the unroofed inner court (loom, goat pen)?** The plans don't say which spaces had roofs. In Ritmeyer's AD 30 view, an unroofed walled court sits beside the central roofed room. The best match in the plan is the *Central room* (x 8.3–11.9). This needs deciding before stage 3 (roofs).

**Q4. North room E's door opens east, outside the courtyard.** On the plan, the gap in North room E's east wall faces the street, just north of the main entrance. The spec says rooms open onto the courtyard. It is modelled as on the plan for now.

### Superseded

D1–D12 described the first Stage 1 layout, built from the spec's default table before any references were supplied. That layout was replaced by D13–D18 and is preserved in git history (commit "Stage 1: box-wall layout from default spec table").
