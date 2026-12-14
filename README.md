# Peter's House, Capernaum (c. AD 30)

Procedural Blender (bpy) build of the house block traditionally identified as Peter's house in Capernaum, as it stood around AD 30. It's made for accuracy-check renders and as Unreal Engine 5 assets.

- Spec: [PETERSHOUSE.md](PETERSHOUSE.md)
- Assumptions where the evidence is silent: [DECISIONS.md](DECISIONS.md)
- All dimensions: [params.json](params.json)

Build (headless):

```
blender --background --python build_house.py -- --stage 1
```

Check renders are written to `renders/`. Reference images in `reference/` are copyrighted and are not included in this repository.
