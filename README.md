# MuJoCo video kit

I made this kit to turn my MuJoCo simulations into clean research videos for proposals, talks and papers,
without any video editing software. Everything is a Python script: the simulation is recorded once, then every
frame is drawn again in studio quality and composed with titles, live force plots and a chapter bar.

![Example frame](docs/example_frame.jpg)

The example in this repository (a ram pressing a block, 17 s) shows the whole pipeline on a small model.
The video of my coaxial parallel hand (about 3 minutes, 16 scenes) uses exactly the same kit.

## How it works

I split the work in four stages, so that changing the look never means simulating again.

1. **Record** (`kit/record.py`). My simulation script runs unchanged, but `mujoco.Renderer` is replaced by a
   recorder. Each frame the script asks for is stored as state (qpos, mocap, camera, added geoms) together with
   the compiled model, the texts the script draws with PIL and its global lists (forces, times). The physics is
   exactly what the script simulated, and nothing is drawn, so recording is fast.
2. **Redraw** (`kit/replay.py`). Each recorded frame is rendered again with MuJoCo's offscreen renderer (EGL) at
   1.25 times the output size and reduced with Lanczos filtering. MuJoCo's segmentation renderer gives the mask
   of the robot, and the ratio between a render with shadows and one without gives the real shadow on the
   floor. The robot and its shadow are composited over a light studio gradient, without the floor itself.
3. **Compose** (`kit/ui.py`, your scenes file). Titles, numbers, callouts, live plots and the chapter bar are
   drawn frame by frame with Pillow and NumPy in the Inter typeface. A scene is a Python function
   `frame(t, dur)` that returns one 1920 x 1080 image.
4. **Encode and assemble** (`kit/scene.py`, `kit/assemble.py`). FFmpeg encodes each scene in H.264 in its own
   file. The scenes are joined with the concat demuxer without a second encoding, and a 720p copy is made for
   e-mail.

![Contact sheet of the example](docs/example_sheet.jpg)

## Install

```bash
pip install -r requirements.txt          # mujoco, numpy, pillow
# FFmpeg: apt install ffmpeg   or   brew install ffmpeg
# Inter typeface (free, SIL Open Font License): apt install fonts-inter, or download it from rsms.me/inter
# and set FONT_DIR to the folder with Inter-*.otf. Without it, the kit falls back to DejaVu Sans.
```

On a headless machine the kit uses `MUJOCO_GL=egl`. On a laptop, `MUJOCO_GL=glfw` also works.

## Run the example

```bash
python3 kit/record.py example sim_example.py press                     # 1. record (a few seconds)
PREVIEW=1,3.5 python3 kit/scene.py example/scenes_example.py press      # 2. stills in scenes/ to check
kit/render_all.sh example/scenes_example.py press_demo                  # 3. render all scenes and assemble
```

The video is written to `output/press_demo.mp4` and `output/press_demo_720p.mp4`.

## Make your own video

1. Write the storyboard: one row per scene, with the on-screen text and the file each number comes from.
2. Make sure your simulation script renders with `mujoco.Renderer` at 30 frames per second of video, and keeps
   the quantities you want to plot in global lists.
3. Record it: `python3 kit/record.py <your_sim_folder> <your_script.py> <name>`.
4. Copy `example/scenes_example.py`, write one function per scene, and set `ORDER`.
5. Check stills with `PREVIEW`, fix the layout, then render with `kit/render_all.sh`.
6. Review with a contact sheet, and render again only the scene that needs it.

## Skills for Claude Code

I use this kit with Claude Code as a coding assistant. The folder `skills/` holds the rules I follow, written
as skills so that the assistant follows them too:

| Skill | What it covers |
|---|---|
| `video-storyboard` | the storyboard before any rendering, the text rules, honesty about what is simulated |
| `mujoco-record` | recording a simulation once, without drawing it |
| `mujoco-studio-render` | supersampling, segmentation mask, real shadow, camera and plate placement |
| `video-design-system` | layout grid, typography, one accent color, plots, numbers, callouts |
| `video-render-review` | stills first, one scene at a time, assembly without re-encoding, contact sheets |

To use them in this project: `mkdir -p .claude && ln -s ../skills .claude/skills`. To use them in every
project: `cp -r skills/* ~/.claude/skills/`. Then ask, for example, "make a 2-minute video of my simulation
`grasp.py` following the storyboard skill first".

## Files

```
kit/record.py         record a simulation script without drawing it
kit/replay.py         studio render of a recorded frame, composition over the background
kit/ui.py             graphic system: fonts, colors, text animation, header, chapter bar, plots, callouts
kit/scene.py          render one scene (or stills with PREVIEW) and encode it
kit/assemble.py       join the scenes, make the 720p copy
kit/render_all.sh     render every scene one after the other, then assemble
example/              a small MuJoCo model, its simulation script and the scenes of the example video
skills/               the rules, as Claude Code skills
```

Recordings and scene files are not versioned (`.gitignore`); only the final videos are.
