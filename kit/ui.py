"""Graphic system of the videos: typography, colors, animated text, chapter bar, headers, plots and numbers.
Everything is drawn with PIL on 1920 x 1080 RGBA layers. One accent color, grays for everything else."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FADE = 0.45                                              # seconds of fade at the start and end of a scene

INK = (24, 25, 30); MID = (104, 107, 116); SOFT = (160, 163, 171); LINE = (218, 220, 225)
ACC = (31, 91, 219)                                      # the only accent color
REF = (150, 152, 160)                                    # reference curve (ground truth in the simulator)

# Inter (SIL Open Font License). Set FONT_DIR if it is installed elsewhere; DejaVu is the fallback.
FONT_DIR = os.environ.get("FONT_DIR", "/usr/share/fonts/opentype/inter")
_cache = {}
def _font(file, size):
    k = (file, size)
    if k not in _cache:
        try: _cache[k] = ImageFont.truetype(os.path.join(FONT_DIR, file), size)
        except OSError: _cache[k] = ImageFont.truetype("DejaVuSans.ttf", size)
    return _cache[k]
def fd(weight, size): return _font(f"InterDisplay-{weight}.otf", size)     # display: titles and numbers
def ft(weight, size): return _font(f"Inter-{weight}.otf", size)            # text: labels and notes

def cl(u): return float(np.clip(u, 0, 1))
def eo(u): u = cl(u); return 1 - (1 - u) ** 3                              # ease out
def eio(u): u = cl(u); return u * u * (3 - 2 * u)                          # ease in and out

def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def fade_layer(lay, a):
    if a < 1:
        al = np.asarray(lay.getchannel("A"), np.float32) * a
        lay.putalpha(Image.fromarray(al.astype(np.uint8)))
    return lay


def text(im, xy, s, font, fill, t=1.0, dy=18, anchor="la", tracking=0):
    """text that rises and fades in while t goes from 0 to 1"""
    a = eo(t)
    if a <= 0: return
    lay = layer(); d = ImageDraw.Draw(lay)
    x, y = xy[0], xy[1] + dy * (1 - a)
    if tracking:
        if anchor[0] in "mr":
            wt = sum(d.textlength(c, font=font) + tracking for c in s) - tracking
            x -= wt / 2 if anchor[0] == "m" else wt
        for c in s:
            d.text((x, y), c, font=font, fill=(*fill, 255), anchor="l" + anchor[1]); x += d.textlength(c, font=font) + tracking
    else:
        d.text((x, y), s, font=font, fill=(*fill, 255), anchor=anchor)
    im.alpha_composite(fade_layer(lay, a))


def title(im, t, s, sub=None, x=72, y=150, size=64):
    text(im, (x, y), s, fd("SemiBold", size), INK, (t - 0.2) / 0.8, dy=20)
    if sub: text(im, (x + 2, y + size + 22), sub, ft("Regular", 30), MID, (t - 0.35) / 0.8)


def number(im, x, y, value, label, t, col=INK, size=58):
    """a big number with a small label under it"""
    text(im, (x, y), value, fd("SemiBold", size), col, t, dy=12)
    text(im, (x + 2, y + size + 14), label, ft("Regular", 22), MID, t, dy=8)


def callout(im, xy_target, xy_text, s, t, col=MID):
    """short straight line from a part of the robot to its label (keep the line under about 150 px)"""
    a = eo(t)
    if a <= 0: return
    lay = layer(); d = ImageDraw.Draw(lay)
    (x0, y0), (x1, y1) = xy_target, xy_text
    d.ellipse([x0 - 5, y0 - 5, x0 + 5, y0 + 5], fill=(*INK, 255))
    d.line([(x0, y0), (x0 + (x1 - x0) * a, y0 + (y1 - y0) * a)], fill=(*SOFT, 255), width=2)
    im.alpha_composite(fade_layer(lay, a))
    text(im, (x1 + 10, y1), s, ft("Medium", 24), col, t, dy=0, anchor="lm")


def plot(im, x, y, w, h, tv, series, tmin, tmax, ymax, t, label=None, ymin=0.0, grid=()):
    """live plot drawn up to time t. series: list of (values, color, width); a dot marks the current value"""
    d = ImageDraw.Draw(im); tv = np.asarray(tv)
    d.line([(x, y + h), (x + w, y + h)], fill=(*LINE, 255), width=2)
    for g in grid:
        yy = y + h - h * (g - ymin) / (ymax - ymin); d.line([(x, yy), (x + w, yy)], fill=(*LINE, 120), width=1)
        d.text((x + w + 8, yy), f"{g:g}", font=ft("Regular", 17), fill=(*SOFT, 255), anchor="lm")
    if label: d.text((x, y - 12), label, font=ft("Medium", 22), fill=(*MID, 255), anchor="ls")
    sel = (tv <= t) & (tv >= tmin)
    if sel.sum() < 2: return
    X = x + w * (tv[sel] - tmin) / (tmax - tmin)
    for vals, col, lw in series:
        v = np.asarray(vals)[sel]; Y = y + h - h * (np.clip(v, ymin, ymax) - ymin) / (ymax - ymin)
        d.line(list(zip(X, Y)), fill=(*col, 255), width=lw, joint="curve")
        d.ellipse([X[-1] - lw - 2, Y[-1] - lw - 2, X[-1] + lw + 2, Y[-1] + lw + 2], fill=(*col, 255))


def legend(im, x, y, items, a=1.0):
    d = ImageDraw.Draw(im)
    for col, s, lw in items:
        d.line([(x, y), (x + 34, y)], fill=(*col, int(255 * a)), width=lw)
        d.text((x + 46, y), s, font=ft("Regular", 20), fill=(*MID, int(255 * a)), anchor="lm"); y += 32


def header(im, chapters, k, note=None, a=1.0):
    """small header top left ('02  FEELING THROUGH THE MOTORS') and an optional note top right"""
    lay = layer()
    text(lay, (72, 64), f"{k + 1:02d}", ft("SemiBold", 22), ACC, 1, dy=0, tracking=1)
    text(lay, (116, 64), chapters[k].upper(), ft("Medium", 22), MID, 1, dy=0, tracking=2.4)
    if note: text(lay, (W - 72, 64), note, ft("Regular", 22), SOFT, 1, dy=0, anchor="ra", tracking=0.6)
    im.alpha_composite(fade_layer(lay, a))


def chapter_bar(im, chapters, k, u, a=1.0):
    """progress bar at the bottom: one segment per chapter, the current one fills with u (0 to 1)"""
    if a <= 0: return
    lay = layer(); d = ImageDraw.Draw(lay); x0, x1, y = 72, W - 72, H - 46; gap = 16
    n = len(chapters); seg = (x1 - x0 - (n - 1) * gap) / n
    for j in range(n):
        p = x0 + j * (seg + gap)
        d.line([(p, y), (p + seg, y)], fill=(*LINE, 255), width=3)
        f = 1 if j < k else (cl(u) if j == k else 0)
        if f > 0: d.line([(p, y), (p + seg * f, y)], fill=(*(ACC if j == k else SOFT), 255), width=3)
        d.text((p, y - 14), chapters[j], font=ft("Medium", 17), fill=(*(INK if j == k else SOFT), 255), anchor="ls")
    im.alpha_composite(fade_layer(lay, a))


_bg = {}
def background():
    """studio background: very light radial gradient with a little grain (no banding after encoding)"""
    if "c" not in _bg:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x / W - 0.5) * 1.25) ** 2 + (y / H - 0.56) ** 2)
        k = np.clip(r / 0.85, 0, 1) ** 1.6
        c0, c1 = np.array([251, 251, 252], np.float32), np.array([234, 235, 238], np.float32)
        img = c0 * (1 - k[..., None]) + c1 * k[..., None] + np.random.default_rng(0).normal(0, 0.6, (H, W, 3))
        _bg["c"] = np.clip(img, 0, 255).astype(np.float32)
    return _bg["c"].copy()


def to_image(b): return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).convert("RGBA")


def fade(im, t, dur):
    """fade from and to the empty background at the ends of a scene"""
    k = min(eio(t / FADE), eio((dur - t) / FADE))
    if k >= 1: return im
    return Image.blend(to_image(background()), im, k)
