---
name: mujoco-studio-render
description: Redraw recorded MuJoCo frames in studio quality (supersampling, segmentation mask, real floor shadow, clean background) and place them in a 1920 x 1080 scene. Use when writing a scene that shows a simulation.
---

# Studio render of a recorded frame

`kit/replay.py` turns one recorded frame into three images at the requested size:

- **rgb**: the robot rendered at `SS` times the size (default 1.25), then reduced with Lanczos for smooth edges;
- **alpha**: the object mask from MuJoCo's segmentation renderer. The floor plane is not part of the object;
- **shade**: the real shadow on the floor, taken as the ratio between a render with shadows and one without.

`compose` pastes them on the studio background: the shadow darkens the background, then the robot goes on top.
The floor is never drawn, only its shadow, so the robot stands on a clean gradient.

```python
import replay as R
g = R.Recording("press"); m, d = g.model(0)
c = g.frames[i]; R.set_state(m, d, c)
cam = R.camera(lookat=(0, 0, 0.28), distance=1.45, azimuth=125, elevation=-16)   # or R.recorded_camera(c)
base = background()
R.compose(base, *R.plate(m, d, cam, 1000, 900, c["extra"]), x0=120, y0=150, strength=0.6)
```

## Rules

1. Choose the camera for the video, not the one the script used for debugging. Leave space for the title
   (top left, y from 150 to 290) and for the data column (right, x from 1180).
2. The plate size sets the scale of the robot. Keep the robot inside its plate with some margin, or it gets cut.
3. `hide=(geom ids)` turns geoms into background, for example a table or a mounting plate you do not want.
4. `strength` sets how dark the shadow is (0.5 to 0.75 reads well on a light background).
5. A scene shows one robot at a time in large size. Two robots side by side only to compare them.
6. To slow a fast event, repeat recorded frames (a frame plan), never resimulate. Say "slow motion" on screen.
7. To hold a pose, repeat its index in the frame plan (about 0.5 s at the start and 1 s at the end of a scene).
8. A renderer is cached per model and size. Keep the same plate size inside a scene so it is created once.
