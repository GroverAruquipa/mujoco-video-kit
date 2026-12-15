"""Record a MuJoCo simulation without drawing it.

Runs your own simulation script unchanged, with mujoco.Renderer replaced by a recorder. Every time the
script asks for a frame, the recorder stores the state (qpos, mocap, camera, geoms the script added to the
scene) and the compiled model (.mjb). Text that the script draws with PIL (forces, phase labels) is stored
with the frame, and the script's global variables (lists of forces, times, results) are saved at the end.
The physics is not touched: the recording is exactly what your script simulated.

    python3 kit/record.py <sim_folder> <script.py> <name> [script arguments]

Output: recordings/<name>/recording.pkl and model_<k>.mjb. Run it on a COPY of your simulation folder if the
script writes videos or results that you do not want overwritten.
"""
import os, sys, pickle, runpy, numpy as np
os.environ.setdefault("MUJOCO_GL", "egl")          # headless; use "glfw" on a desktop, "osmesa" as a fallback
import mujoco

SIM, SCRIPT, NAME = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
ROOT = os.environ.get("VIDEO_ROOT", os.getcwd())
OUT = os.path.join(ROOT, "recordings", NAME)
os.makedirs(OUT, exist_ok=True)
REC = {"frames": [], "renders": []}
_Original = mujoco.Renderer


class Recorder(_Original):
    def __init__(self, model, height=240, width=320, max_geom=10000):
        super().__init__(model, height, width, max_geom)
        self._m = model; self._h, self._w = height, width
        self._k = len(REC["renders"])
        f = os.path.join(OUT, f"model_{self._k}.mjb"); mujoco.mj_saveModel(model, f)
        REC["renders"].append(dict(h=height, w=width, mjb=f, rgba0=model.geom_rgba.copy()))
        self._snap = None

    def update_scene(self, data, camera=-1, scene_option=None):
        super().update_scene(data, camera, scene_option)
        c = camera if isinstance(camera, mujoco.MjvCamera) else None
        self._snap = dict(
            r=self._k, t=float(data.time), qpos=data.qpos.copy(),
            mocap_pos=data.mocap_pos.copy(), mocap_quat=data.mocap_quat.copy(),
            cam=None if c is None else dict(lookat=c.lookat.copy(), distance=float(c.distance),
                                            azimuth=float(c.azimuth), elevation=float(c.elevation),
                                            type=int(c.type), fixedcamid=int(c.fixedcamid)),
            cam_id=None if c is not None else camera,
            geomgroup=None if scene_option is None else np.array(scene_option.geomgroup).copy(),
            n0=self.scene.ngeom)
        if not np.array_equal(self._m.geom_rgba, REC["renders"][self._k]["rgba0"]):
            self._snap["geom_rgba"] = self._m.geom_rgba.copy()      # colors changed by the script

    def render(self, *a, **k):
        s = dict(self._snap or {}); sc = self.scene; extra = []
        for j in range(s.get("n0", sc.ngeom), sc.ngeom):               # geoms added by hand (cables, arrows)
            g = sc.geoms[j]
            extra.append(dict(type=int(g.type), size=np.array(g.size).copy(), pos=np.array(g.pos).copy(),
                              mat=np.array(g.mat).copy(), rgba=np.array(g.rgba).copy()))
        s["extra"] = extra
        REC["frames"].append(s)
        return np.zeros((self._h, self._w, 3), np.uint8)                # nothing is drawn: fast


mujoco.Renderer = Recorder

# Text drawn by the script with PIL is kept with the last frame (to read forces or phases back later).
from PIL import ImageDraw as _ID
_text = _ID.ImageDraw.text
def _record_text(self, xy, text, *a, **k):
    if REC["frames"]:
        REC["frames"][-1].setdefault("texts", []).append((tuple(np.round(np.array(xy, float), 1)), str(text)))
    return _text(self, xy, text, *a, **k)
_ID.ImageDraw.text = _record_text

sys.path.insert(0, SIM); os.chdir(SIM)
sys.argv = [os.path.join(SIM, SCRIPT)] + sys.argv[4:]
G = runpy.run_path(sys.argv[0], run_name="__main__")


def clean(v, depth=0):
    """keep only plain data (numbers, strings, arrays, small lists and dicts) from the script's globals"""
    if isinstance(v, np.ndarray): return v if v.dtype != object else ...
    if isinstance(v, (int, float, str, bool, np.floating, np.integer)) or v is None: return v
    if isinstance(v, (list, tuple)) and depth < 4:
        r = [clean(x, depth + 1) for x in v]; return r if not any(x is ... for x in r) else ...
    if isinstance(v, dict) and depth < 4:
        r = {k: clean(x, depth + 1) for k, x in v.items() if isinstance(k, (str, int))}
        return {k: x for k, x in r.items() if x is not ...}
    return ...


glob = {}
for k, v in G.items():
    if k.startswith("__"): continue
    x = clean(v)
    if x is ...: continue
    try: pickle.dumps(x); glob[k] = x
    except Exception: pass
pickle.dump(dict(frames=REC["frames"], renders=REC["renders"], globals=glob),
            open(os.path.join(OUT, "recording.pkl"), "wb"))
print("recorded", len(REC["frames"]), "frames in", OUT)
