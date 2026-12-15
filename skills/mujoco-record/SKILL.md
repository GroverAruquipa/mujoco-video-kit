---
name: mujoco-record
description: Record a MuJoCo simulation once, without drawing it, so it can be redrawn later in studio quality with any camera and layout. Use before making any video scene from a simulation.
---

# Record once, draw many times

The simulation script is run once with `kit/record.py`. It replaces `mujoco.Renderer` with a recorder, so the
script runs unchanged and nothing is drawn. Each frame the script asks for is stored as state, not pixels.

```bash
python3 kit/record.py <sim_folder> <script.py> <name> [script arguments]
```

What is stored in `recordings/<name>/`:

- `model_<k>.mjb`: the compiled model of each renderer the script created;
- per frame: time, qpos, mocap poses, camera, visible geom groups, colors changed by the script, and geoms the
  script added to the scene by hand (cables, arrows);
- per frame: every text the script drew with PIL (`ImageDraw.text`), to read forces or phases back;
- at the end: the script's global variables that are plain data (lists of forces, times, results).

## Rules

1. The script must render through `mujoco.Renderer` (`update_scene` then `render`). Frames are recorded at the
   rate the script renders them: render at the video frame rate (30 per second of video).
2. Keep the data the video will plot in global lists (time, estimated force, true force). They are saved
   automatically, so the plots are exact and need no parsing.
3. Run on a copy of the simulation folder if the script writes files you want to keep.
4. Headless machines use `MUJOCO_GL=egl` (default here). On a desktop, `MUJOCO_GL=glfw` also works.
5. Recordings are large and are not committed (`.gitignore`). The video is committed instead.
6. If the physics changes, record again. If only the look changes, never record again: redraw.

Check: the script prints the number of frames recorded. One frame per 1/30 s of simulated time is expected.
