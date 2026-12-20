# Mithu the macaw (3D talking character)

The Talk tab shows a 3D macaw that listens to a child's question and answers out loud.

- Model file the app loads: `ui/public/models/macaw.glb`
- The bundled model is built by `build_macaw.py` (Blender). To rebuild it:
  ```bash
  blender -b -P character/build_macaw.py -- ui/public/models/macaw.glb
  # or, without the Blender app:  pip install bpy==4.5.*   (needs Python 3.11)
  python character/build_macaw.py ui/public/models/macaw.glb
  ```

## Using your own macaw

1. In Blender, export your macaw: **File → Export → glTF 2.0 (.glb)**, with *Animation*, *Skinning* and *Shape Keys* switched on.
2. Save it as `ui/public/models/macaw.glb`, replacing the bundled one.
3. That's it. The app frames any size of model and finds these parts by name:

| Part | Found if its name contains | Used for |
|---|---|---|
| Jaw / lower-beak bone | `jaw`, `lower beak`, `beak_low`, `mandible`, `mouth` | Beak opens while talking |
| Head bone | `head` | Tilts while listening, nods while talking |
| Wing bones | `wing` | Flutter while listening |
| Mouth shape key | `mouth`, `beak`, `jaw`, `open`, `talk` | Beak opens (if no jaw bone) |
| Blink shape key | `blink`, `eyes closed` | Blinks every few seconds |
| Animation clips | `Idle`, `Talk`, `Happy`, `Wave` | Played at the right moments; missing ones are animated in code |

If your names are different, or the beak closes instead of opening, copy
`ui/public/models/macaw.example.json` to `macaw.json` and set the names. For example, `"jawOpenDegrees": -45` flips the direction.

Keep the file small for phones: under about 3 MB and under 30k vertices is a good target.
