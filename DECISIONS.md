# DECISIONS.md

Assumptions made where the evidence (PETERSHOUSE.md, "What the evidence says") is silent, with the reason for each. Every value named here is in `params.json`.

## Stage 1: Layout

**D0. Blender version.** The installed Blender is 5.3.1. The spec asks for 4.2 LTS or later, so the code uses only APIs present in 5.3 (bmesh, mathutils, Workbench render engine).

**D1. Footprints are outer wall faces.** The default layout table gives room footprints without saying whether they are outer faces or wall centrelines. I treat them as outer faces and build walls inward. This keeps every room inside the 0–23.6 × 0–20 m block outline and keeps the street wall on y = 20 exactly.

**D2. Block size follows the table, not "about 22 × 20 m".** The layout table runs from x 0 to 23.6 (east range), so the block is 23.6 × 20 m. That is close to the stated "about 22 × 20 m" and well inside the later ~25 × 25 m enclosure. No Ritmeyer plan is in `reference/`, so the default layout is used as written.

**D3. Courtyard boundary walls (enclosure).** The table lists rooms but no walls between them. Without walls the courtyard would be open on several sides, which contradicts "one entrance from the street". I close the gaps with free-standing boundary walls (`enclosure_walls`):
- north, x 17–23.6 (carries the street entrance) and x 0.4–3;
- west, y 14–19.4 and y 6–7.8;
- south, x 12–12.4 and x 17.2–23.6;
- east, y 15–19.4 and y 0.6–3.

They are 0.6 m thick, like the house walls, and 2.4 m high. That is lower than the roofed rooms because they carry no roof, but still well above eye level for privacy. This is the plainest closed-courtyard arrangement.

**D4. The street entrance is in a courtyard wall, not a room wall.** The north range ends at x 17, so the entrance gap (x 19.2–21 on y = 20) falls in the north boundary wall (D3). It opens straight into the north-east corner of the courtyard, which matches the spec. The gap is 1.8 m wide as tabulated, wider than the 0.9–1.0 m room doors. Stage 4 will fill it with jambs, a lintel and a door.

**D5. Cross-wall positions.** The north range cross wall is at x 10, as given. The spec does not place the other two, so each is set to split its range roughly in half:
- east range: wall at y 9 (rooms y 3–9 and 9–15);
- south-west range: wall at x 6.2 (rooms x 0.4–6.2 and 6.2–12).

Cross walls are 0.6 m thick and full height, with no doors through them, since each room opens onto the courtyard.

**D6. Door positions.** Each door sits in the wall the table names, roughly at the middle of its room:
- North rooms: x 6.5 and 13.5
- Room 1: x 13.25
- Inner court: x 4.3
- East rooms: y 6 and 12
- SW rooms: x 3.3 and 9.1
- South room: x 14.8

Doors are 0.95 m wide and 1.85 m high, the middle of the spec's ranges.

**D7. Window positions.** The spec says "few, small and high" but does not place them. Each roofed room gets one window (two in room 1, the largest), in a wall facing the courtyard. That fits rooms that open inward and keeps the street side blank. Windows are 0.3 m wide, 0.5 m high, with the sill at 1.9 m (top at 2.4 m), inside the spec's 1.8–2.2 m band. The inner court (unroofed) has none. The two SW-range windows (x 1.7 and 10.8) may need to move in stage 5 if the stone steps to the roof run past them along that wall.

**D8. Wall sizes.** Every wall is 0.6 m thick, in the 0.55–0.7 m range. Roofed rooms are 2.8 m high, in the 2.6–3.0 m range. The roof build-up added in stage 3 sits on top of this, and the parapet above that.

**D9. Inner court walls are 2.2 m.** The court is "walled but unroofed" and holds a loom and goat pen. Its walls need not carry a roof, so they are lower than the room walls, but still high enough to enclose animals and work.

**D10. Courtyard outline.** The courtyard is drawn as all open ground inside the enclosure that no room or the inner court covers, with room 1 standing in it as an island. The open area wraps around room 1: a north arm (y 14–15.5 plus the entrance forecourt in the north-east) and an east and south arm (beside the east range and in front of the south ranges). The spec calls the courtyard L-shaped. The north arm plus the east arm form the L, and the strip south of room 1 joins the two ends.

**D11. Narrow gap between the south-west range and the south room.** The table leaves 0.4 m between x 12 and 12.4. I keep it as given and close only its street end with a short wall (D3). This leaves a 0.4 × 5 m dead-end slot. If the black-wall plan shows a shared wall there instead, set `sw_range.x[1]` to 12.4 or `south_room.x[0]` to 12.0 in `params.json`.

**D12. Plan view is a section cut at 1.2 m.** This is a rendering choice, not a historical one. Seen from straight above, the wall over each door hides the gap, so the plan render uses copies of the walls cut off at 1.2 m. Door gaps then show (marked red). Windows sit above the cut, so they are marked blue on the cut wall tops.
