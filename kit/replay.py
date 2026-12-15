"""Draw a recorded frame again, in studio quality.

For each frame: supersampled render, object mask from MuJoCo's segmentation renderer, real floor shadow
(ratio between a render with shadows and one without), and composition over a clean studio background.
The camera can be the recorded one or a new one. The floor itself is never drawn: only its shadow is kept.
"""
import os, pickle, numpy as np
os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco
from PIL import Image, ImageFilter

SS = float(os.environ.get("SS", 1.25))        # supersampling factor (1.25 is a good speed and quality trade)
ROOT = os.environ.get("VIDEO_ROOT", os.getcwd())


class Recording:
    def __init__(self, name):
        self.dir = os.path.join(ROOT, "recordings", name)
        g = pickle.load(open(os.path.join(self.dir, "recording.pkl"), "rb"))
        self.frames, self.renders, self.globals = g["frames"], g["renders"], g["globals"]
        self._m = {}

    def model(self, k=0):
        if k not in self._m:
            m = mujoco.MjModel.from_binary_path(os.path.join(self.dir, f"model_{k}.mjb"))
            self._m[k] = (m, mujoco.MjData(m))
        return self._m[k]


def set_state(m, d, c):
    d.qpos[:] = c["qpos"]; d.mocap_pos[:] = c["mocap_pos"]; d.mocap_quat[:] = c["mocap_quat"]
    if "geom_rgba" in c: m.geom_rgba[:] = c["geom_rgba"]
    mujoco.mj_kinematics(m, d); mujoco.mj_camlight(m, d)


def recorded_camera(c):
    k = mujoco.MjvCamera()
    if c.get("cam"):
        k.lookat[:] = c["cam"]["lookat"]
        k.distance, k.azimuth, k.elevation = c["cam"]["distance"], c["cam"]["azimuth"], c["cam"]["elevation"]
        k.type = c["cam"]["type"]; k.fixedcamid = c["cam"]["fixedcamid"]
    return k


def camera(lookat, distance, azimuth, elevation):
    k = mujoco.MjvCamera(); k.lookat[:] = lookat
    k.distance, k.azimuth, k.elevation = distance, azimuth, elevation
    return k


_R = {}
def _renderer(m, w, h, seg=False):
    key = (id(m), w, h, seg)
    if key not in _R:
        m.vis.global_.offwidth = max(m.vis.global_.offwidth, w)
        m.vis.global_.offheight = max(m.vis.global_.offheight, h)
        ns, sh = m.vis.quality.offsamples, m.vis.quality.shadowsize
        m.vis.quality.shadowsize = 8192
        m.vis.quality.offsamples = 0 if seg else 8
        r = mujoco.Renderer(m, h, w, max_geom=20000)
        m.vis.quality.offsamples, m.vis.quality.shadowsize = ns, sh
        if seg: r.enable_segmentation_rendering()
        _R[key] = r
    return _R[key]


def _add_extra(scn, extra, segid=None):
    for e in extra:
        if scn.ngeom >= scn.maxgeom: break
        g = scn.geoms[scn.ngeom]
        mujoco.mjv_initGeom(g, e["type"], e["size"], e["pos"], e["mat"].ravel(), e["rgba"].astype(np.float32))
        if segid is not None: g.segid = segid
        scn.ngeom += 1


def _planes(m):
    return {g for g in range(m.ngeom) if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE}


def plate(m, d, cam, w, h, extra=(), opt=None, hide=(), shadow=True):
    """RGB, alpha and shadow factor (1 = no shadow) at w x h, rendered at SS times the size.
    hide: geom ids treated as background (for example a table you want to remove)."""
    sw, sh = int(round(w * SS)), int(round(h * SS))
    opt = opt or mujoco.MjvOption()
    r = _renderer(m, sw, sh); r.update_scene(d, cam, scene_option=opt); _add_extra(r.scene, extra)
    rgb = r.render().astype(np.float32)
    rs = _renderer(m, sw, sh, seg=True); rs.update_scene(d, cam, scene_option=opt)
    sc = rs.scene; n0 = sc.ngeom; fl = _planes(m)
    ref = next((j for j in range(n0) if sc.geoms[j].objtype == int(mujoco.mjtObj.mjOBJ_GEOM)
                and sc.geoms[j].objid not in fl), 0)
    _add_extra(sc, extra, sc.geoms[ref].segid)
    sg = rs.render().copy(); seg, typ = sg[..., 0], sg[..., 1]
    is_geom = typ == int(mujoco.mjtObj.mjOBJ_GEOM)
    floor = np.zeros(seg.shape, bool)
    for g in set(fl) | set(hide): floor |= is_geom & (seg == g)
    obj = ~((typ == -1) | floor)
    shade = np.ones(seg.shape, np.float32)
    if shadow and floor.any():
        cs = m.light_castshadow.copy(); m.light_castshadow[:] = 0
        r.update_scene(d, cam, scene_option=opt); _add_extra(r.scene, extra); flat = r.render().astype(np.float32)
        m.light_castshadow[:] = cs
        ratio = (rgb.mean(-1) + 1) / (flat.mean(-1) + 1)
        shade = np.where(floor, np.clip(ratio, 0, 1), 1.0).astype(np.float32)

    def down(a, mode): return np.asarray(Image.fromarray(a).resize((w, h), mode), np.float32)
    rgb = down(np.clip(rgb, 0, 255).astype(np.uint8), Image.LANCZOS)
    alpha = down((obj * 255).astype(np.uint8), Image.BOX) / 255
    shade = down((shade * 255).astype(np.uint8), Image.BOX) / 255
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)),
                       np.float32) / 255
    return rgb, alpha, shade


def compose(base, rgb, alpha, shade, x0=0, y0=0, strength=0.7):
    """paste a plate on the background at (x0, y0); strength sets how dark the shadow is"""
    h, w = alpha.shape; H, W = base.shape[:2]
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xa >= xb or ya >= yb: return base
    sx, sy = xa - x0, ya - y0
    reg = base[ya:yb, xa:xb]
    A = alpha[sy:sy + yb - ya, sx:sx + xb - xa, None]
    S = shade[sy:sy + yb - ya, sx:sx + xb - xa, None]
    reg *= 1 - strength * (1 - S)
    reg[:] = reg * (1 - A) + rgb[sy:sy + yb - ya, sx:sx + xb - xa] * A
    return base
