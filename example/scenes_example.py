"""Scenes of the example video. Each scene is a function that returns (frame(t, dur), dur).
frame(t, dur) returns a 1920 x 1080 PIL image for time t of the scene. ORDER sets the final sequence.

    PREVIEW=2,5 python3 kit/scene.py example/scenes_example.py press      # stills to check the layout
    kit/render_all.sh example/scenes_example.py press_demo                # full video
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from ui import *
import replay as R

CHAPTERS = ["The idea", "Force from the actuator"]
_rec = {}
def rec(name):
    if name not in _rec: _rec[name] = R.Recording(name)
    return _rec[name]


def opening():
    dur = 5.0
    def frame(t, dur=dur):
        im = to_image(background())
        text(im, (W / 2, 430), "Feeling through the motors", fd("SemiBold", 84), INK, (t - 0.3) / 0.9, anchor="mm")
        text(im, (W / 2, 530), "A ram that knows how hard it presses, with no force sensor", ft("Regular", 34), MID,
             (t - 0.8) / 0.9, anchor="mm")
        text(im, (W / 2, 640), "Simulation in MuJoCo", ft("Medium", 24), SOFT, (t - 1.4) / 0.9, anchor="mm", tracking=1.5)
        return fade(im, t, dur)
    return frame, dur


C_X, C_Y = 645, 610         # pixel of the part to label, read from a PREVIEW still

def press():
    g = rec("press"); C = g.frames; G = g.globals
    tl, fm, fc = map(np.asarray, (G["t_log"], G["f_motor"], G["f_contact"]))
    hold0, hold1 = 15, 30                              # frames held still at the start and at the end
    plan = [0] * hold0 + list(range(len(C))) + [len(C) - 1] * hold1
    dur = len(plan) / FPS
    m, d = g.model(0)
    cam = R.camera((0, 0, 0.28), 1.45, 125, -16)        # a new camera, not the one of the script

    def frame(t, dur=dur):
        i = plan[min(int(t * FPS), len(plan) - 1)]; c = C[i]
        R.set_state(m, d, c)
        base = background()
        R.compose(base, *R.plate(m, d, cam, 1000, 900, c["extra"]), x0=120, y0=150, strength=0.6)
        im = to_image(base)
        title(im, t, "Pressing a block", "contact force read from the actuator alone")
        u = (t - 0.6) / 0.8; x0 = 1180; tc = c["t"]
        text(im, (x0, 330), "Vertical force on the block", ft("Medium", 24), MID, u)
        plot(im, x0, 380, 560, 280, tl, [(fc, REF, 7), (fm, ACC, 3)], 0, tl[-1], 20, tc, grid=(5, 10, 15))
        k = int(np.searchsorted(tl, tc))
        number(im, x0, 720, f"{fm[min(k, len(fm) - 1)]:.2f} N", "from the actuator", u, ACC)
        number(im, x0 + 300, 720, f"{fc[min(k, len(fc) - 1)]:.2f} N", "contact, simulation", u, (110, 113, 122))
        legend(im, x0, 880, [(REF, "contact force in the simulation", 7), (ACC, "estimated from the actuator", 3)], eo(u))
        callout(im, (C_X, C_Y), (C_X + 110, C_Y - 60), "ram", (t - 1.2) / 0.6)
        im = fade(im, t, dur)
        header(im, CHAPTERS, 1, "simulation"); chapter_bar(im, CHAPTERS, 1, t / dur)
        return im
    return frame, dur


def closing():
    dur = 5.0
    def frame(t, dur=dur):
        im = to_image(background())
        text(im, (W / 2, 470), "The gap while it moves is joint damping.", fd("Medium", 48), INK, (t - 0.3) / 0.9, anchor="mm")
        text(im, (W / 2, 560), "At rest, the two forces agree.", fd("Medium", 48), ACC, (t - 1.0) / 0.9, anchor="mm")
        text(im, (W / 2, 700), "All results from simulation.", ft("Regular", 24), SOFT, (t - 1.6) / 0.9, anchor="mm")
        return fade(im, t, dur)
    return frame, dur


SCENES = {"opening": opening, "press": press, "closing": closing}
ORDER = ["opening", "press", "closing"]
