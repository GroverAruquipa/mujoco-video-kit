---
name: video-render-review
description: Check stills, render the scenes one at a time, assemble without re-encoding and review the final video with contact sheets. Use whenever a scene is ready to render or a finished video must be checked.
---

# Render and review

## Before the full render

1. Render stills at the busiest moments of each scene (all text on screen, robot at its widest pose):
   `PREVIEW=2,6 python3 kit/scene.py scenes.py <scene>` writes `scenes/prev_<scene>_<t>.png`.
2. Open every still at full size. Check overlaps, cut robots, callout lines, numbers, spelling.
3. Fix and draw the stills again until they are clean. This is cheap; a full render is not.

## Render

- `kit/render_all.sh scenes.py <name>` renders each scene of `ORDER` in its own file, then assembles.
- One scene at a time. Two full-size MuJoCo renderers in parallel can run out of memory.
- Each scene is written to a temporary name and renamed only when ffmpeg ends without error, so an
  interrupted render never leaves a short file that still plays.
- Existing scene files are skipped. To redo one scene, delete its file (or `FORCE=1` for all).
- All scenes share size (1920 x 1080), 30 fps and encoder settings (H.264, CRF 17, yuv420p), so
  `kit/assemble.py` joins them with the concat demuxer and `-c copy`, with no second encoding.
- The assembler also writes a 720p copy for e-mail (a few MB) and re-encodes the 1080p once at CRF 18 if it is
  over 50 MB.

## Review

1. Contact sheet, one frame every 2.5 s:
   `ffmpeg -i output/<name>_720p.mp4 -vf "fps=1/2.5,scale=480:-1,tile=4x4" sheet_%02d.png`
2. Look at every sheet: order of scenes, chapter bar progress, nothing cut, no empty frames.
3. Extract single frames around each cut (`-ss <time> -frames:v 1`) and check that header and bar do not jump.
4. Read every text on screen once more for spelling, units and claims.
5. If one scene is wrong, render only that scene again and assemble. Never re-render the whole video for it.
