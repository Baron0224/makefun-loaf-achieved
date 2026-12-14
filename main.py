#!/usr/bin/env python3
"""loaf-achieved: flour-dusted kitchen robot hoisting a lopsided sourdough loaf.
Procedural PIL illustration, deterministic (fixed seed), 1024x1024 PNG.
Writes /output/entry.png (gate) and ./entry.png for local inspection.
"""
import os, sys, random, math
from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
S = 2
def X(v): return int(v * S)
OUT_DIR = "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.png")
LOCAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
MAX_BYTES = 1_048_576

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def smooth_poly(pts, samples=10):
    """Catmull-Rom smoothing of a closed polygon outline."""
    out = []
    n = len(pts)
    for i in range(n):
        p0 = pts[(i - 1) % n]; p1 = pts[i]; p2 = pts[(i + 1) % n]; p3 = pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples; t2 = t * t; t3 = t2 * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((X(x), X(y)))
    return out

def main():
    rng = random.Random(20261214)
    img = Image.new("RGB", (X(W), X(H)), (247, 217, 168))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm kitchen background ----
    top = (253, 233, 190); mid = (246, 199, 140); low = (233, 166, 112)
    for y in range(X(H)):
        t = y / X(H)
        c = lerp(top, mid, t / 0.62) if t < 0.62 else lerp(mid, low, (t - 0.62) / 0.38)
        d.line([(0, y), (X(W), y)], fill=c)
    glow = Image.new("RGBA", (X(W), X(H)), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([X(-280), X(-320), X(580), X(540)], fill=(255, 246, 204, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(X(90)))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # hanging frying pans at far edges (subtle silhouettes)
    pan = (178, 112, 70, 105); pan_in = (205, 140, 92, 90)
    for (px, py) in [(84, 150), (940, 138)]:
        d.line([X(px), X(0), X(px), X(py - 52)], fill=pan, width=X(6))
        d.rounded_rectangle([X(px - 7), X(py - 58), X(px + 7), X(py - 18)], radius=X(6), fill=pan)
        d.ellipse([X(px - 52), X(py - 22), X(px + 52), X(py + 82)], fill=pan)
        d.ellipse([X(px - 36), X(py - 6), X(px + 36), X(py + 66)], fill=pan_in)

    # ---- wooden counter ----
    cy = 818
    d.rectangle([0, X(cy), X(W), X(H)], fill=(150, 96, 58))
    d.rectangle([0, X(cy), X(W), X(cy + 15)], fill=(188, 130, 80))
    for yy in range(cy + 42, H, 44):
        d.line([0, X(yy), X(W), X(yy)], fill=(126, 76, 44, 110), width=X(3))
    d.rectangle([0, X(H - 36), X(W), X(H)], fill=(0, 0, 0, 26))

    sh = Image.new("RGBA", (X(W), X(H)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([X(292), X(792), X(732), X(868)], fill=(90, 48, 24, 135))
    sh = sh.filter(ImageFilter.GaussianBlur(X(18)))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # ================= LOPSIDED LOAF =================
    # Hand-shaped outline: plump high dome on the left, right end sagging/drooping down.
    outline = [
        (244, 224), (262, 164), (326, 110), (436, 84), (546, 96),
        (640, 138), (716, 200), (772, 280), (776, 344), (736, 376),
        (676, 372), (606, 338), (518, 332), (428, 330), (344, 316),
        (278, 282), (248, 254),
    ]
    loaf = smooth_poly(outline, 8)
    # soft shadow under loaf
    d.polygon([(x, y + X(18)) for x, y in loaf], fill=(120, 70, 30, 65))
    d.polygon(loaf, fill=(198, 130, 62))
    d.line(loaf + [loaf[0]], fill=(146, 86, 38, 200), width=X(6), joint="curve")
    inner = smooth_poly([(512 + (x - 512) * 0.95, 214 + (y - 214) * 0.90) for x, y in outline], 8)
    d.polygon(inner, fill=(216, 152, 78))
    inner2 = smooth_poly([(498 + (x - 512) * 0.84, 196 + (y - 214) * 0.76) for x, y in outline], 8)
    d.polygon(inner2, fill=(232, 176, 102))
    # underside shade (bottom band + droop underside darker)
    d.ellipse([X(300), X(268), X(700), X(346)], fill=(176, 108, 52, 120))
    d.ellipse([X(656), X(282), X(780), X(380)], fill=(158, 94, 44, 155))
    # sag crease where the right end bends down (short curve kept inside the crust)
    d.arc([X(660), X(210), X(736), X(320)], start=290, end=80, fill=(146, 86, 38, 150), width=X(6))
    # top highlight from upper-left light
    d.ellipse([X(296), X(100), X(562), X(200)], fill=(248, 210, 142, 150))
    # scored slashes: tapered lens-shaped openings following the dome curve
    for (sx, sy, ln, ang, wid) in [(340, 176, 112, -18, 17), (464, 148, 122, -11, 19), (584, 164, 106, 3, 16)]:
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        lens = []
        for k in range(13):
            t = k / 12; bulge = math.sin(math.pi * t) * wid
            lens.append((X(sx + ux * ln * t + vx * bulge), X(sy + uy * ln * t + vy * bulge)))
        for k in range(12, -1, -1):
            t = k / 12; bulge = math.sin(math.pi * t) * wid * 0.45
            lens.append((X(sx + ux * ln * t - vx * bulge), X(sy + uy * ln * t - vy * bulge)))
        d.polygon(lens, fill=(250, 226, 172))
        d.line(lens + [lens[0]], fill=(146, 86, 38), width=X(4), joint="curve")
    # flour dusting on loaf dome
    for _ in range(52):
        fx = rng.uniform(292, 720)
        fy = rng.uniform(112, 210) + max(0.0, (fx - 560)) * 0.10
        r = rng.uniform(3, 9)
        d.ellipse([X(fx - r), X(fy - r * 0.6), X(fx + r), X(fy + r * 0.6)], fill=(255, 250, 238, rng.randint(90, 175)))

    # ================= ROBOT =================
    # feet / legs
    d.rounded_rectangle([X(400), X(786), X(490), X(828)], radius=X(16), fill=(90, 100, 114))
    d.rounded_rectangle([X(534), X(786), X(624), X(828)], radius=X(16), fill=(90, 100, 114))
    d.rectangle([X(426), X(750), X(466), X(794)], fill=(118, 130, 146))
    d.rectangle([X(558), X(750), X(598), X(794)], fill=(118, 130, 146))

    # arms raised high, hands gripping loaf underside (clear gap above head)
    arm = (150, 164, 180); arm_dark = (108, 122, 140)
    d.line([X(384), X(604), X(306), X(466)], fill=arm_dark, width=X(46))
    d.line([X(384), X(604), X(306), X(466)], fill=arm, width=X(35))
    d.line([X(306), X(466), X(316), X(322)], fill=arm_dark, width=X(44))
    d.line([X(306), X(466), X(316), X(322)], fill=arm, width=X(33))
    d.line([X(640), X(604), X(724), X(474)], fill=arm_dark, width=X(46))
    d.line([X(640), X(604), X(724), X(474)], fill=arm, width=X(35))
    d.line([X(724), X(474), X(702), X(348)], fill=arm_dark, width=X(44))
    d.line([X(724), X(474), X(702), X(348)], fill=arm, width=X(33))
    for (ex, ey) in [(306, 466), (724, 474)]:
        d.ellipse([X(ex - 25), X(ey - 25), X(ex + 25), X(ey + 25)], fill=(102, 116, 134))
        d.ellipse([X(ex - 10), X(ey - 10), X(ex + 10), X(ey + 10)], fill=(172, 186, 202))

    # body
    d.rounded_rectangle([X(372), X(556), X(652), X(786)], radius=X(66), fill=(239, 227, 206))
    d.rounded_rectangle([X(372), X(556), X(652), X(786)], radius=X(66), outline=(148, 136, 116), width=X(5))
    d.rounded_rectangle([X(566), X(568), X(652), X(774)], radius=X(50), fill=(214, 198, 172, 125))
    d.ellipse([X(494), X(582), X(530), X(618)], fill=(255, 176, 66))
    d.ellipse([X(503), X(591), X(521), X(609)], fill=(255, 216, 132))

    # apron
    d.polygon([(X(420), X(630)), (X(604), X(630)), (X(626), X(782)), (X(398), X(782))], fill=(246, 244, 239))
    d.polygon([(X(420), X(630)), (X(604), X(630)), (X(626), X(782)), (X(398), X(782))], outline=(194, 188, 176), width=X(4))
    d.rectangle([X(420), X(630), X(604), X(652)], fill=(214, 84, 74))
    d.line([X(434), X(630), X(446), X(574)], fill=(214, 84, 74), width=X(12))
    d.line([X(590), X(630), X(578), X(574)], fill=(214, 84, 74), width=X(12))
    d.rounded_rectangle([X(470), X(706), X(554), X(760)], radius=X(10), fill=(236, 232, 224), outline=(194, 188, 176), width=X(4))
    d.line([X(534), X(712), X(554), X(680)], fill=(148, 158, 170), width=X(7))
    d.ellipse([X(545), X(666), X(564), X(687)], fill=(176, 188, 200))

    # neck + head (rounder, taller)
    d.rectangle([X(484), X(528), X(540), X(566)], fill=(128, 142, 158))
    d.ellipse([X(368), X(356), X(656), X(568)], fill=(241, 231, 213))
    d.ellipse([X(368), X(356), X(656), X(568)], outline=(148, 136, 116), width=X(5))
    d.ellipse([X(544), X(384), X(654), X(542)], fill=(216, 202, 176, 105))
    d.ellipse([X(394), X(376), X(524), X(446)], fill=(255, 250, 238, 145))
    d.ellipse([X(348), X(452), X(388), X(508)], fill=(214, 84, 74))
    d.ellipse([X(636), X(452), X(676), X(508)], fill=(214, 84, 74))

    # antenna on top-left of head, ball clear of loaf and arms
    d.line([X(436), X(382), X(404), X(356)], fill=(108, 122, 140), width=X(9))
    d.ellipse([X(380), X(336), X(412), X(368)], fill=(255, 176, 66))
    d.ellipse([X(388), X(343), X(401), X(356)], fill=(255, 226, 152))

    # face — left eye: proud happy squint (glowing arc, squeezed shut with pride)
    d.arc([X(420), X(440), X(492), X(504)], start=180, end=360, fill=(96, 220, 196), width=X(17))
    d.arc([X(420), X(440), X(492), X(504)], start=185, end=355, fill=(44, 62, 74), width=X(10))
    # right eye: big round glowing eye looking up at the loaf
    d.ellipse([X(534), X(436), X(598), X(500)], fill=(44, 62, 74))
    d.ellipse([X(542), X(444), X(590), X(492)], fill=(96, 220, 196))
    d.ellipse([X(552), X(450), X(574), X(472)], fill=(224, 255, 247))
    d.ellipse([X(559), X(454), X(568), X(463)], fill=(255, 255, 255))
    # proud brows
    d.arc([X(424), X(416), X(488), X(452)], start=200, end=340, fill=(118, 104, 84), width=X(8))
    d.arc([X(538), X(420), X(594), X(452)], start=200, end=340, fill=(118, 104, 84), width=X(8))
    # rosy cheeks
    d.ellipse([X(402), X(496), X(448), X(522)], fill=(244, 150, 120, 145))
    d.ellipse([X(578), X(496), X(624), X(522)], fill=(244, 150, 120, 145))
    # delighted open smile
    d.pieslice([X(484), X(488), X(542), X(540)], start=15, end=165, fill=(118, 60, 46))
    d.pieslice([X(495), X(502), X(531), X(537)], start=15, end=165, fill=(226, 110, 96))

    # hands gripping loaf underside
    for (hx, hy) in [(316, 312), (700, 344)]:
        d.ellipse([X(hx - 31), X(hy - 23), X(hx + 31), X(hy + 25)], fill=(162, 176, 192))
        d.ellipse([X(hx - 31), X(hy - 23), X(hx + 31), X(hy + 25)], outline=(102, 116, 134), width=X(4))
        for k in range(-1, 2):
            d.line([X(hx + k * 14), X(hy - 17), X(hx + k * 14), X(hy + 8)], fill=(102, 116, 134), width=X(4))

    # ================= FLOUR =================
    # clear flour handprint on the left cheek (shadow offset + palm + long fingers)
    hx0, hy0 = 422, 530
    for (ox, oy, col) in [(3, 3, (214, 196, 170, 160)), (0, 0, (255, 253, 246, 235))]:
        d.ellipse([X(hx0 + ox - 16), X(hy0 + oy - 8), X(hx0 + ox + 16), X(hy0 + oy + 17)], fill=col)
        for (fx, fy, fr, fl) in [(-18, -16, 5, 10), (-6, -21, 5, 12), (5, -21, 5, 12), (15, -15, 5, 9), (20, -3, 4, 8)]:
            d.rounded_rectangle([X(hx0 + ox + fx - fr), X(hy0 + oy + fy - fl), X(hx0 + ox + fx + fr), X(hy0 + oy + fy + fr)], radius=X(fr), fill=col)
    zones = [(366, 380, 660, 552, 95), (412, 636, 618, 776, 115), (282, 322, 348, 480, 26), (688, 330, 756, 490, 26)]
    for (zx0, zy0, zx1, zy1, n) in zones:
        for _ in range(n):
            fx = rng.uniform(zx0, zx1); fy = rng.uniform(zy0, zy1); r = rng.uniform(2, 7)
            if 414 < fx < 500 and 432 < fy < 510: continue  # keep squint eye clear
            if 530 < fx < 602 and 430 < fy < 506: continue  # keep round eye clear
            if 478 < fx < 548 and 482 < fy < 544: continue  # keep smile clear
            d.ellipse([X(fx - r), X(fy - r * 0.7), X(fx + r), X(fy + r * 0.7)], fill=(255, 252, 244, rng.randint(70, 175)))
    for (sx, sy, sr) in [(466, 676, 26), (552, 730, 20), (498, 748, 16)]:
        d.ellipse([X(sx - sr), X(sy - sr * 0.55), X(sx + sr), X(sy + sr * 0.55)], fill=(255, 252, 244, 110))

    puff = Image.new("RGBA", (X(W), X(H)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(puff)
    for (px, py, pr) in [(262, 238, 18), (752, 330, 24), (512, 112, 20), (388, 146, 16), (700, 210, 18)]:
        pd.ellipse([X(px - pr), X(py - pr * 0.7), X(px + pr), X(py + pr * 0.7)], fill=(255, 252, 244, 125))
    for _ in range(42):
        fx = rng.uniform(292, 732); fy = rng.uniform(120, 420); r = rng.uniform(2, 5)
        pd.ellipse([X(fx - r), X(fy - r), X(fx + r), X(fy + r)], fill=(255, 252, 244, 140))
    puff = puff.filter(ImageFilter.GaussianBlur(X(7)))
    img = Image.alpha_composite(img.convert("RGBA"), puff).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(30):
        fx = rng.uniform(336, 688); fy = rng.uniform(818, 852); r = rng.uniform(3, 10)
        d.ellipse([X(fx - r), X(fy - r * 0.4), X(fx + r), X(fy + r * 0.4)], fill=(255, 250, 238, rng.randint(60, 140)))

    # vignette
    dark = Image.new("RGBA", (X(W), X(H)), (70, 36, 16, 70))
    mask = Image.new("L", (X(W), X(H)), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([X(-120), X(-90), X(1144), X(1114)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(X(120)))
    img = Image.composite(img, Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB"), mask)

    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT_PATH, "PNG", optimize=True)
    # Grader runs with the repo read-only at /bot, so no local copy:
    # /output/entry.png is the only artifact written.
    for p, mode in [(OUT_DIR, 0o755), (OUT_PATH, 0o644)]:
        try: os.chmod(p, mode)
        except Exception: pass
    with Image.open(OUT_PATH) as chk:
        assert chk.format == "PNG" and chk.size == (1024, 1024), (chk.format, chk.size)
    n = os.path.getsize(OUT_PATH)
    assert n <= MAX_BYTES, f"too big: {n}"
    print(f"OK {OUT_PATH} {n} bytes 1024x1024")
    return 0

if __name__ == "__main__":
    sys.exit(main())
