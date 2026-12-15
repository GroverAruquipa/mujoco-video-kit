"""Render one scene frame by frame and encode it in its own file.

    python3 kit/scene.py <scenes_module> <scene>              -> scenes/<scene>.mp4
    PREVIEW=2,6 python3 kit/scene.py <scenes_module> <scene>  -> scenes/prev_<scene>_<t>.png (stills, no video)

<scenes_module> is your scenes file (for example example/scenes_example.py). It defines SCENES, a dict of
functions that return (frame_function, duration), and ORDER, the list of scene names in the final video.
"""
import os, sys, runpy, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import W, H, FPS

ROOT = os.environ.get("VIDEO_ROOT", os.getcwd())
OUT = os.path.join(ROOT, "scenes"); os.makedirs(OUT, exist_ok=True)

if __name__ == "__main__":
    mod = runpy.run_path(sys.argv[1]); name = sys.argv[2]
    frame, dur = mod["SCENES"][name]()
    if os.environ.get("PREVIEW"):
        for t in map(float, os.environ["PREVIEW"].split(",")):
            p = os.path.join(OUT, f"prev_{name}_{t:g}.png"); frame(t, dur).convert("RGB").save(p); print(p)
        sys.exit()
    out = os.path.join(OUT, f"{name}.mp4"); tmp = out.replace(".mp4", ".tmp.mp4")   # renamed only if ffmpeg succeeds
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        ff.stdin.write(np.asarray(frame(i / FPS, dur).convert("RGB")).tobytes())
        if i % 90 == 0: print(name, i, "/", n, flush=True)
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out); print("ok", out)
    else: sys.exit("ffmpeg failed for " + name)
