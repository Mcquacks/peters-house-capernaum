# Peter's House, Capernaum (c. AD 30)

Procedural Blender (bpy) build of the house block traditionally identified as Peter's house in Capernaum, as it stood around AD 30. It's made for accuracy-check renders and as Unreal Engine 5 assets.

- Spec: [PETERSHOUSE.md](PETERSHOUSE.md)
- Assumptions where the evidence is silent: [DECISIONS.md](DECISIONS.md)
- All dimensions: [params.json](params.json)

Build (headless):

```
blender --background --python build_house.py -- --stage 1
```

The script can build other houses from the same parts. `--preset` picks one (default `peters_house`, which is `params.json` itself); any other name is a file in `presets/` holding only what differs. Hanan's house, the player's home, has its layout, stone walls, roofs, roof steps, doors, window, yard, salting shed, materials, floors and household things (stages 1 to 7):

```
blender --background --python build_house.py -- --preset hanan_house --stage 7
```

Check renders are written to `renders/`. Reference images in `reference/` are copyrighted and are not included in this repository.
