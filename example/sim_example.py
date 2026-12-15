"""An ordinary MuJoCo simulation script, as I would write it for a paper: a ram driven by a position actuator
presses a block against the floor. It compares the contact force with the force read from the actuator.

It renders frames with mujoco.Renderer and writes the forces on them with PIL, like any quick-look script.
kit/record.py runs it unchanged and stores every frame, the texts and the lists below.
"""
import numpy as np, mujoco
from PIL import Image, ImageDraw

m = mujoco.MjModel.from_xml_path("press.xml"); d = mujoco.MjData(m)
r = mujoco.Renderer(m, 360, 640)
cam = mujoco.MjvCamera(); cam.lookat[:] = (0, 0, 0.22); cam.distance = 1.1; cam.azimuth = 120; cam.elevation = -18

ram = m.joint("slide").qposadr[0]; block = m.geom("block").id; tip = m.geom("tip").id
t_log, f_motor, f_contact = [], [], []            # saved by record.py and plotted in the video
FPS, T = 30, 6.0
f6 = np.zeros(6)

def target(t):                                    # go down, press, release
    return -0.05 * min(1, t / 0.6) if t < 1 else (-0.05 - 0.14 * min(1, (t - 1) / 1.5) if t < 4 else -0.05)

next_frame = 0.0
while d.time < T:
    d.ctrl[0] = target(d.time)
    mujoco.mj_step(m, d)
    if d.time >= next_frame:
        fc = 0.0
        for i in range(d.ncon):                   # normal force between the tip and the block
            c = d.contact[i]
            if {c.geom1, c.geom2} == {tip, block}:
                mujoco.mj_contactForce(m, d, i, f6); fc += f6[0]
        fm = -float(d.actuator_force[0]) + 0.45 * 9.81   # actuator push plus the weight of the ram
        t_log.append(d.time); f_motor.append(fm); f_contact.append(fc)
        r.update_scene(d, cam); img = Image.fromarray(r.render())
        ImageDraw.Draw(img).text((10, 10), f"{fm:.2f} N from the actuator    {fc:.2f} N contact", fill=(0, 0, 0))
        next_frame += 1 / FPS

print("simulated", len(t_log), "frames, peak contact force", round(max(f_contact), 2), "N")
