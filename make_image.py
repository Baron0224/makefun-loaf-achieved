#!/usr/bin/env python3
"""loaf-achieved v2: flour-dusted kitchen robot hoisting a lopsided sourdough.

v2 redesign (v1 scored rank 5107/6383 in round 1 -- cute but static):
the loaf now tilts ~14 degrees and slides toward the robot's right,
while the little robot leans hard left to counterbalance, one foot
kicked off the counter, arms shaking, teeth gritted, eyes locked on
the drooping side. Steam curls off the fresh loaf, flour bursts at
the hands, warm oven-glow background with hanging pans, counter
dressed with a rolling pin, wheat sprig and a flour bowl.

Drawn with PIL at 2x and downsampled to the sealed gate size:
PNG exactly 1024x1024, <= 1 MiB. Stdlib + PIL only, fixed seed.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
rng = random.Random(20261215)

# ---------- palette ----------
BG_TOP = (250, 222, 168)
BG_MID = (244, 190, 120)
BG_LOW = (233, 155, 83)
GLOW = (255, 236, 193)
VIGNETTE = (88, 44, 15)
PAN = (166, 104, 52)
PAN_IN = (196, 134, 76)
COUNTER_TOP = (199, 141, 86)
COUNTER_EDGE = (160, 107, 60)
PLANKS = [(152, 101, 56), (139, 91, 49), (126, 82, 44)]
SEAM = (97, 61, 31)
CREAM = (253, 246, 234)
CREAM_SHADE = (236, 220, 193)
OUTLINE_SOFT = (176, 146, 108)
STEEL = (130, 153, 179)
STEEL_DARK = (88, 110, 132)
STEEL_LIGHT = (160, 183, 207)
RED = (230, 69, 51)
RED_DARK = (193, 51, 37)
TEAL = (47, 212, 196)
TEAL_DARK = (18, 138, 130)
INK = (43, 52, 66)
ORANGE = (255, 166, 47)
CRUST = (203, 124, 47)
CRUST_LIGHT = (233, 165, 77)
CRUST_HI = (247, 202, 121)
CRUST_DARK = (166, 94, 32)
CRUST_LINE = (136, 78, 22)
SCORE = (255, 234, 191)
FLOUR = (255, 252, 245)
BROWN_INK = (112, 69, 32)
SWEAT = (127, 212, 242)
BLUSH = (250, 170, 150)


def u(v):
    return v * S


def box(x0, y0, x1, y1):
    return [u(x0), u(y0), u(x1), u(y1)]


def pt(p):
    return (u(p[0]), u(p[1]))


def rot_pt(p, c, deg):
    """Rotate point p around center c by deg (PIL convention: +deg = CCW on screen)."""
    t = math.radians(deg)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(t) + dy * math.sin(t),
            c[1] - dx * math.sin(t) + dy * math.cos(t))


def thick_line(d, p0, p1, width, fill):
    d.line([pt(p0), pt(p1)], fill=fill, width=u(width))
    r = width / 2
    for p in (p0, p1):
        d.ellipse(box(p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def soft_ellipse(base, cx, cy, rx, ry, color, alpha, blur):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(u(blur)))
    base.alpha_composite(layer)


def speckle(d, cx, cy, rx, ry, n, color, alpha, rmin=1.5, rmax=4.5):
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.uniform(0, 1))
        x = cx + math.cos(a) * rr * rx
        y = cy + math.sin(a) * rr * ry
        r = rng.uniform(rmin, rmax)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=color + (alpha,))


# ---------- background ----------
def background():
    img = Image.new("RGBA", (W, H), BG_MID + (255,))
    # vertical gradient
    grad = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(BG_TOP[j] + (BG_MID[j] - BG_TOP[j]) * k) for j in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(BG_MID[j] + (BG_LOW[j] - BG_MID[j]) * k) for j in range(3))
        grad.putpixel((0, i), c)
    img.paste(grad.resize((W, H)), (0, 0))
    # oven glow behind the action
    soft_ellipse(img, 520, 330, 470, 400, GLOW, 150, 90)
    soft_ellipse(img, 520, 300, 300, 250, (255, 246, 214), 120, 70)
    # bokeh warmth
    for (x, y, r, a) in [(180, 420, 46, 34), (850, 380, 58, 30), (760, 560, 36, 26),
                         (250, 620, 30, 24), (90, 260, 26, 30), (940, 600, 40, 22)]:
        soft_ellipse(img, x, y, r, r, (255, 240, 205), a, 14)
    # hanging pans (silhouettes, top corners)
    pans = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(pans)
    for (cx, cy, r) in [(112, 158, 64), (918, 140, 56)]:
        d.rectangle(box(cx - 6, 0, cx + 6, cy - r + 14), fill=PAN + (190,))
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=PAN + (190,))
        d.ellipse(box(cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62),
                  fill=PAN_IN + (170,))
    # hanging ladle, right side
    d.rectangle(box(826, 0, 834, 96), fill=PAN + (170,))
    d.ellipse(box(806, 92, 854, 140), fill=PAN + (170,))
    d.ellipse(box(816, 100, 844, 128), fill=PAN_IN + (150,))
    pans = pans.filter(ImageFilter.GaussianBlur(u(1.6)))
    img.alpha_composite(pans)
    return img


# ---------- counter ----------
def counter(img):
    d = ImageDraw.Draw(img, "RGBA")
    # top surface strip
    d.rectangle(box(0, 792, 1024, 828), fill=COUNTER_TOP + (255,))
    d.rectangle(box(0, 792, 1024, 800), fill=(222, 168, 108, 255))
    d.rectangle(box(0, 824, 1024, 830), fill=COUNTER_EDGE + (255,))
    # plank front
    y = 830
    for i, c in enumerate(PLANKS):
        h = 66
        d.rectangle(box(0, y, 1024, y + h), fill=c + (255,))
        d.rectangle(box(0, y + h - 3, 1024, y + h), fill=SEAM + (255,))
        y += h
    # flour dusting on the surface
    soft_ellipse(img, 470, 814, 210, 15, FLOUR, 110, 6)
    soft_ellipse(img, 700, 818, 90, 10, FLOUR, 80, 5)
    soft_ellipse(img, 180, 816, 80, 9, FLOUR, 70, 5)
    d = ImageDraw.Draw(img, "RGBA")
    speckle(d, 470, 812, 200, 12, 90, FLOUR, 190, 1.2, 3.2)
    speckle(d, 720, 816, 120, 10, 30, FLOUR, 150, 1.2, 3.0)


def counter_props(img):
    # grounding shadows first
    soft_ellipse(img, 852, 824, 130, 9, (80, 46, 18), 90, 5)
    soft_ellipse(img, 244, 824, 58, 8, (80, 46, 18), 90, 5)
    # rolling pin, right side, slight angle
    pin = Image.new("RGBA", (u(300), u(90)), (0, 0, 0, 0))
    d = ImageDraw.Draw(pin)
    d.rounded_rectangle(box(55, 22, 245, 62), radius=u(20), fill=(210, 154, 86, 255),
                        outline=(150, 100, 50, 255), width=u(3))
    d.rounded_rectangle(box(55, 26, 245, 40), radius=u(8), fill=(238, 196, 132, 160))
    for x0 in (8, 245):
        d.rounded_rectangle(box(x0, 33, x0 + 47, 51), radius=u(9),
                            fill=(172, 116, 60, 255), outline=(150, 100, 50, 255), width=u(3))
    pin = pin.rotate(7, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pin, (u(700), u(772)))
    # flour bowl, left
    d = ImageDraw.Draw(img, "RGBA")
    d.pieslice(box(196, 764, 292, 836), start=0, end=180, fill=RED + (255,))
    d.ellipse(box(196, 764, 292, 800), fill=RED_DARK + (255,))
    d.ellipse(box(204, 766, 284, 796), fill=FLOUR + (255,))
    d.ellipse(box(228, 758, 262, 784), fill=FLOUR + (255,))
    speckle(d, 244, 780, 40, 10, 14, (240, 232, 216), 200, 1.2, 2.6)
    # wheat sprig, far left
    stem = [(96, 824), (104, 788), (116, 756), (132, 730)]
    d.line([pt(p) for p in stem], fill=(172, 128, 54, 255), width=u(4))
    for i, (gx, gy, ang) in enumerate([(124, 742, -30), (142, 734, 25), (116, 762, -35),
                                       (138, 754, 30), (110, 782, -30), (132, 774, 28),
                                       (128, 722, -8)]):
        g = Image.new("RGBA", (u(40), u(40)), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.ellipse(box(13, 4, 27, 36), fill=(226, 178, 92, 255),
                   outline=(172, 128, 54, 255), width=u(2))
        g = g.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(g, (u(gx - 20), u(gy - 20)))


# ---------- robot ----------
HIP = (512, 742)
LEAN = 9.0          # degrees CCW -> top leans left
LIFT = -8           # paste shift so the planted (left) foot lands on the counter
HAND_L = (310, 305)
HAND_R = (712, 452)
ELBOW_L = (340, 455)
ELBOW_R = (688, 470)
SHOULDER_L = (402, 588)
SHOULDER_R = (622, 588)


def hand_final(p):
    q = rot_pt(p, HIP, LEAN)
    return (q[0], q[1] + LIFT)


def draw_hand(d, c, r=30):
    d.ellipse(box(c[0] - r, c[1] - r, c[0] + r, c[1] + r),
              fill=STEEL_LIGHT + (255,), outline=STEEL_DARK + (255,), width=u(4))
    for k in (-0.45, 0.0, 0.45):
        x = c[0] + k * r
        d.line([pt((x, c[1] - r * 0.92)), pt((x, c[1] - r * 0.45))],
               fill=STEEL_DARK + (255,), width=u(4))
    d.ellipse(box(c[0] - r * 0.55, c[1] - r * 0.1, c[0] - r * 0.1, c[1] + r * 0.35),
              fill=(196, 214, 235, 160))


def robot_layer():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # legs + feet (feet bottoms at y=812 before rotation)
    for (lx, fx) in [(455, 428), (540, 524)]:
        d.rectangle(box(lx, 730, lx + 30, 792), fill=STEEL + (255,),
                    outline=STEEL_DARK + (255,), width=u(3))
        d.rounded_rectangle(box(fx, 784, fx + 74, 812), radius=u(13),
                            fill=STEEL_DARK + (255,))
        d.rounded_rectangle(box(fx + 8, 788, fx + 34, 798), radius=u(5),
                            fill=STEEL_LIGHT + (200,))
    # arms (behind torso edges): outline pass then fill pass
    for (sh, el, ha) in [(SHOULDER_L, ELBOW_L, HAND_L), (SHOULDER_R, ELBOW_R, HAND_R)]:
        thick_line(d, sh, el, 42, STEEL_DARK + (255,))
        thick_line(d, el, ha, 42, STEEL_DARK + (255,))
        thick_line(d, sh, el, 33, STEEL + (255,))
        thick_line(d, el, ha, 33, STEEL + (255,))
        d.ellipse(box(el[0] - 21, el[1] - 21, el[0] + 21, el[1] + 21),
                  fill=STEEL_DARK + (255,))
        d.ellipse(box(el[0] - 7, el[1] - 7, el[0] + 7, el[1] + 7),
                  fill=STEEL_LIGHT + (255,))
    # torso
    d.rounded_rectangle(box(392, 545, 632, 762), radius=u(48), fill=CREAM + (255,),
                        outline=OUTLINE_SOFT + (255,), width=u(4))
    d.ellipse(box(420, 560, 610, 720), fill=(255, 251, 242, 120))
    # apron
    d.polygon([pt(p) for p in [(432, 612), (592, 612), (606, 752), (418, 752)]],
              fill=(255, 255, 255, 255), outline=OUTLINE_SOFT + (255,))
    d.rectangle(box(432, 606, 592, 632), fill=RED + (255,))
    thick_line(d, (446, 612), (440, 560), 13, RED + (255,))
    thick_line(d, (578, 612), (584, 560), 13, RED + (255,))
    d.rounded_rectangle(box(478, 676, 548, 726), radius=u(10),
                        outline=OUTLINE_SOFT + (255,), width=u(3))
    thick_line(d, (532, 690), (548, 664), 6, STEEL + (255,))
    d.ellipse(box(541, 652, 559, 670), fill=STEEL_LIGHT + (255,))
    speckle(d, 512, 680, 80, 55, 40, FLOUR, 200, 1.5, 4.0)
    # chest light
    d.ellipse(box(497, 570, 527, 600), fill=ORANGE + (255,))
    d.ellipse(box(504, 576, 514, 586), fill=(255, 214, 140, 255))
    # head
    d.ellipse(box(392, 330, 632, 562), fill=CREAM + (255,),
              outline=OUTLINE_SOFT + (255,), width=u(4))
    d.ellipse(box(420, 345, 600, 470), fill=(255, 252, 244, 130))
    # ears
    for (ex, flip) in [(366, 0), (624, 1)]:
        d.rounded_rectangle(box(ex, 428, ex + 34, 490), radius=u(15), fill=RED + (255,))
        d.rounded_rectangle(box(ex + 6, 436, ex + 16, 462), radius=u(5),
                            fill=(248, 130, 110, 200))
    # antenna: bent sideways, ball wobbling clear of the loaf
    thick_line(d, (446, 362), (382, 352), 7, STEEL_DARK + (255,))
    d.ellipse(box(352, 334, 382, 364), fill=ORANGE + (255,))
    d.ellipse(box(359, 340, 369, 350), fill=(255, 216, 150, 255))
    # face: wide eyes locked up-right on the drooping loaf
    for cx in (465, 560):
        cy = 448
        d.ellipse(box(cx - 31, cy - 31, cx + 31, cy + 31), fill=INK + (255,))
        d.ellipse(box(cx - 25, cy - 25, cx + 25, cy + 25), fill=TEAL + (255,))
        d.ellipse(box(cx - 25, cy - 25, cx + 25, cy + 25), outline=TEAL_DARK + (255,), width=u(3))
        px, py = cx + 9, cy - 10
        d.ellipse(box(px - 11, py - 11, px + 11, py + 11), fill=INK + (255,))
        d.ellipse(box(px - 8, py - 9, px - 1, py - 2), fill=(255, 255, 255, 255))
        d.ellipse(box(px + 3, py + 3, px + 7, py + 7), fill=(255, 255, 255, 200))
        d.arc(box(cx - 33, cy - 38, cx + 33, cy + 20), start=195, end=345,
              fill=INK + (255,), width=u(5))
    # worried brows: inner ends raised
    thick_line(d, (434, 398), (494, 384), 8, BROWN_INK + (255,))
    thick_line(d, (528, 384), (590, 398), 8, BROWN_INK + (255,))
    # gritted teeth
    d.rounded_rectangle(box(484, 500, 542, 526), radius=u(11), fill=(255, 255, 255, 255),
                        outline=BROWN_INK + (255,), width=u(4))
    for x in (498, 513, 528):
        d.line([pt((x, 503)), pt((x, 523))], fill=BROWN_INK + (255,), width=u(3))
    d.line([pt((487, 513)), pt((539, 513))], fill=BROWN_INK + (160,), width=u(2))
    # blush + flour smear
    soft = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(soft)
    sd.ellipse(box(408, 482, 452, 508), fill=BLUSH + (150,))
    sd.ellipse(box(574, 482, 618, 508), fill=BLUSH + (150,))
    img.alpha_composite(soft.filter(ImageFilter.GaussianBlur(u(5))))
    d = ImageDraw.Draw(img, "RGBA")
    speckle(d, 432, 500, 16, 10, 16, FLOUR, 230, 2.0, 5.0)
    speckle(d, 512, 415, 100, 85, 22, FLOUR, 90, 1.2, 3.0)
    # hands on top of everything robot-local
    draw_hand(d, HAND_L)
    draw_hand(d, HAND_R)
    speckle(d, HAND_L[0], HAND_L[1], 26, 22, 12, FLOUR, 200, 1.5, 3.5)
    speckle(d, HAND_R[0], HAND_R[1], 26, 22, 12, FLOUR, 200, 1.5, 3.5)
    return img


# ---------- loaf ----------
LOAF_TILT = -15.0     # PIL: negative = clockwise -> right side droops
LOAF_CENTER = (492, 218)


def loaf_layer():
    lw, lh = 700, 384
    img = Image.new("RGBA", (u(lw), u(lh)), (0, 0, 0, 0))
    mask = Image.new("L", (u(lw), u(lh)), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(8, 4, lw - 8, lh - 4), fill=255)
    # flat base (cut at lh-28) so the loaf rests on the hands like a real
    # loaf instead of sagging like a full ellipse over the robot's brows
    md.rectangle(box(0, lh - 28, lw, lh), fill=0)
    body = Image.new("RGBA", (u(lw), u(lh)), CRUST + (255,))
    bd = ImageDraw.Draw(body, "RGBA")
    bd.ellipse(box(-40, -110, lw + 40, 270), fill=CRUST_LIGHT + (255,))
    bd.ellipse(box(90, -60, lw - 120, 210), fill=CRUST_HI + (190,))
    bd.rectangle(box(0, lh - 84, lw, lh), fill=CRUST_DARK + (140,))
    bd.ellipse(box(150, 26, 420, 140), fill=(255, 226, 160, 120))
    bd.ellipse(box(lw - 300, 220, lw + 40, 400), fill=CRUST_DARK + (85,))
    body = body.filter(ImageFilter.GaussianBlur(u(5)))
    img.paste(body, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # outline: ellipse arc above the flat-base cut + the base line itself
    d.arc(box(8, 4, lw - 8, lh - 4), start=122, end=360, fill=CRUST_LINE + (255,), width=u(6))
    d.arc(box(8, 4, lw - 8, lh - 4), start=0, end=58, fill=CRUST_LINE + (255,), width=u(6))
    d.line([pt((169, lh - 28)), pt((531, lh - 28))], fill=CRUST_LINE + (255,), width=u(6))
    # toast spots
    for (x, y, r) in [(150, 130, 26), (560, 110, 20), (330, 230, 30), (620, 205, 16)]:
        d.ellipse(box(x - r, y - r * 0.6, x + r, y + r * 0.6), fill=CRUST_DARK + (70,))
    # score slashes (pale, opened, with a raised ear shadow)
    for (cx, cy, wdt) in [(215, 126, 150), (385, 98, 170), (540, 128, 140)]:
        sl = Image.new("RGBA", (u(220), u(90)), (0, 0, 0, 0))
        sld = ImageDraw.Draw(sl)
        sld.ellipse(box(12, 30, 208, 62), fill=(190, 116, 44, 255))
        sld.ellipse(box(10, 24, 210, 58), fill=SCORE + (255,))
        sld.ellipse(box(34, 30, 186, 52), fill=(255, 246, 220, 255))
        sld.line([pt((44, 41)), pt((176, 41))], fill=(216, 154, 74, 255), width=u(4))
        sl = sl.rotate(-20, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(sl, (u(cx - 110), u(cy - 45)))
    # flour dusting on top
    speckle(d, lw / 2, 112, 260, 62, 170, FLOUR, 200, 1.4, 4.2)
    speckle(d, lw / 2, 175, 300, 95, 80, FLOUR, 110, 1.2, 3.2)
    return img


def loaf_top_point(local):
    """Map a point in loaf-layer coords to final canvas coords."""
    lw, lh = 700, 384
    c = (lw / 2, lh / 2)
    q = rot_pt(local, c, LOAF_TILT)
    return (LOAF_CENTER[0] + q[0] - c[0], LOAF_CENTER[1] + q[1] - c[1])


# ---------- effects ----------
def steam(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    starts = [loaf_top_point((215, 34)), loaf_top_point((360, 16)), loaf_top_point((505, 36))]
    for i, (sx, sy) in enumerate(starts):
        pts = []
        steps = 26
        for k in range(steps + 1):
            t = k / steps
            x = sx + math.sin(t * math.pi * 1.7 + i * 1.3) * 20 * (0.4 + t)
            y = sy - t * 86
            pts.append((x, y))
        for width, alpha in [(19, 95), (11, 160)]:
            d.line([pt(p) for p in pts], fill=(255, 255, 255, alpha), width=u(width),
                   joint="curve")
    layer = layer.filter(ImageFilter.GaussianBlur(u(3)))
    img.alpha_composite(layer)


def flour_burst(img, c):
    soft_ellipse(img, c[0], c[1], 38, 25, FLOUR, 115, 8)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(16, 40)
        x, y = c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr * 0.7
        r = rng.uniform(3, 8)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=FLOUR + (200,))
    speckle(d, c[0], c[1] + 26, 56, 32, 22, FLOUR, 180, 1.4, 3.4)


def shake_ticks(d, c, angles, dist=52, length=22):
    for a in angles:
        t = math.radians(a)
        p0 = (c[0] + math.cos(t) * dist, c[1] + math.sin(t) * dist)
        p1 = (c[0] + math.cos(t) * (dist + length), c[1] + math.sin(t) * (dist + length))
        thick_line(d, p0, p1, 6, BROWN_INK + (235,))


def sweat_drop(d, c, r):
    x, y = c
    d.polygon([pt(p) for p in [(x, y - r * 1.7), (x - r * 0.8, y + r * 0.2),
                               (x + r * 0.8, y + r * 0.2)]], fill=SWEAT + (255,))
    d.ellipse(box(x - r * 0.85, y - r * 0.5, x + r * 0.85, y + r), fill=SWEAT + (255,))
    d.ellipse(box(x - r * 0.4, y - r * 0.2, x - r * 0.05, y + r * 0.35),
              fill=(225, 248, 255, 255))


def vignette(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rectangle(box(0, 0, 1024, 1024), fill=VIGNETTE + (120,))
    d.ellipse(box(-190, -170, 1214, 1194), fill=(0, 0, 0, 0))
    layer = layer.filter(ImageFilter.GaussianBlur(u(90)))
    img.alpha_composite(layer)


# ---------- compose ----------
def main():
    img = background()
    counter(img)
    hl, hr = hand_final(HAND_L), hand_final(HAND_R)
    # contact shadows on the counter
    soft_ellipse(img, 470, 818, 215, 20, (70, 38, 14), 110, 10)
    soft_ellipse(img, 420, 816, 80, 12, (60, 32, 12), 130, 6)
    soft_ellipse(img, 620, 820, 60, 10, (70, 38, 14), 60, 8)
    # robot, leaning left
    robot = robot_layer().rotate(LEAN, resample=Image.BICUBIC,
                                 center=pt(HIP), expand=False)
    img.alpha_composite(robot, (0, u(LIFT)))
    # soft shadow the loaf casts on the robot's forehead
    soft_ellipse(img, 470, 386, 150, 18, (120, 70, 26), 45, 12)
    # loaf, drooping right
    loaf = loaf_layer().rotate(LOAF_TILT, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(loaf, (u(LOAF_CENTER[0]) - loaf.width // 2,
                               u(LOAF_CENTER[1]) - loaf.height // 2))
    # flour bursts at the grips, then hand fronts over the loaf's bottom edge
    flour_burst(img, hl)
    flour_burst(img, hr)
    d = ImageDraw.Draw(img, "RGBA")
    for c in (hl, hr):
        draw_hand(d, c, r=27)
        speckle(d, c[0], c[1] - 6, 24, 16, 8, FLOUR, 190, 1.4, 3.2)
    # falling flour specks under the loaf
    speckle(d, 480, 415, 300, 55, 36, FLOUR, 120, 1.2, 3.0)
    # strain marks: shaking arms, wobbling antenna, kicked foot
    shake_ticks(d, hl, [200, 235, 270], dist=48)
    shake_ticks(d, hr, [-30, 5, 40], dist=48)
    shake_ticks(d, hand_final(ELBOW_L), [180, 215], dist=40, length=18)
    shake_ticks(d, hand_final(ELBOW_R), [-15, 20], dist=40, length=18)
    ant = hand_final((367, 349))
    shake_ticks(d, ant, [150, 190], dist=30, length=16)
    foot_r = hand_final((561, 798))
    shake_ticks(d, foot_r, [5, 38], dist=42, length=18)
    # sweat flying off the head
    head_r = hand_final((640, 400))
    sweat_drop(d, (head_r[0] + 34, head_r[1] - 6), 13)
    sweat_drop(d, (head_r[0] + 58, head_r[1] + 34), 9)
    steam(img)
    counter_props(img)
    vignette(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT} {size} bytes 1024x1024")
    print(f"hand L {hl}  hand R {hr}")


if __name__ == "__main__":
    main()
