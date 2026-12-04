import subprocess, numpy as np, cv2, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = "/root/.claude/uploads/3fe85582-6caa-519f-ac23-aa8f4d71c24e/591d7401-5100558135026336456_1.mp4"
OUT = sys.argv[1]
F = "/tmp/claude-0/s/441305428802/scratchpad/fonts/"
W, H, FPS, DUR = 1080, 1920, 30, 19.5

# pink palette (different from reference gold/yellow)
PINK_TOP = (255, 236, 160); PINK_BOT = (201, 146, 38)
PLUM = (12, 10, 8); WHITE = tuple(int(v) for v in __import__("os").environ.get("SMALLC", "255,255,255").split(","))

def font(n, s): return ImageFont.truetype(F + n, s)
BIG = font("montserrat800.ttf", 118)
SMALL = font("poppins600.ttf", 44)
TICK = font("poppins600.ttf", 40)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def grad_text(img, xy, text, fnt, anchor="la", reveal=1.0):
    """gradient pink text with plum outline + soft shadow; reveal = typewriter fraction"""
    n = max(0, int(round(len(text) * reveal)))
    t = text[:n]
    if not t: return
    d = ImageDraw.Draw(img)
    bb = d.textbbox(xy, t, font=fnt, anchor=anchor, stroke_width=8)
    pad = 20
    box = (bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad)
    w, h = box[2] - box[0], box[3] - box[1]
    lx, ly = xy[0] - box[0], xy[1] - box[1]
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).text((lx + 6, ly + 8), t, font=fnt, anchor=anchor, fill=170, stroke_width=8)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    img.paste(Image.new("RGBA", (w, h), PLUM + (255,)), box[:2], sh)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((lx, ly), t, font=fnt, anchor=anchor, fill=255, stroke_width=8)
    img.paste(Image.new("RGBA", (w, h), PLUM + (255,)), box[:2], m)
    m2 = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m2).text((lx, ly), t, font=fnt, anchor=anchor, fill=255)
    g = np.zeros((h, w, 4), np.uint8)
    yy = np.linspace(0, 1, h)[:, None]
    for c in range(3):
        g[..., c] = (PINK_TOP[c] * (1 - yy) + PINK_BOT[c] * yy).astype(np.uint8)
    g[..., 3] = 255
    img.paste(Image.fromarray(g), box[:2], m2)

def small_text(img, xy, text, fnt=SMALL, anchor="la", alpha=1.0):
    if alpha <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((xy[0] + 3, xy[1] + 4), text, font=fnt, anchor=anchor, fill=PLUM + (int(200 * alpha),), stroke_width=4, stroke_fill=PLUM + (int(200 * alpha),))
    d.text(xy, text, font=fnt, anchor=anchor, fill=WHITE + (int(255 * alpha),), stroke_width=3, stroke_fill=PLUM + (int(255 * alpha),))
    img.alpha_composite(lay)

def tick_pill(img, x, y, text, p):
    """pink tick + text on a soft white pill, slides in from left"""
    if p <= 0: return
    a = ease(p); x = x - int((1 - a) * 80)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(text, font=TICK)
    d.rounded_rectangle((x, y, x + 90 + tw, y + 66), 33, fill=(14, 12, 10, int(215 * a)), outline=PINK_BOT + (int(255 * a),), width=3)
    d.ellipse((x + 10, y + 9, x + 58, y + 57), fill=PINK_BOT + (int(255 * a),))
    d.line([(x + 22, y + 34), (x + 31, y + 44), (x + 47, y + 22)], fill=(14, 12, 10, int(255 * a)), width=7, joint="curve")
    d.text((x + 72, y + 33), text, font=TICK, anchor="lm", fill=(255, 226, 150, int(255 * a)))
    img.alpha_composite(lay)

def badge(img, cx, cy, p):
    """self-drawn SPF badge card (replaces reference's ingredient photo)"""
    if p <= 0: return
    a = ease(p); s = 0.6 + 0.4 * a
    bw, bh = int(330 * s), int(330 * s)
    lay = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 20, 20 + bw, 20 + bh), int(36 * s), fill=(14, 12, 10, 225), outline=PINK_BOT + (255,), width=max(3, int(8 * s)))
    c = (20 + bw // 2, 20 + int(bh * 0.36))
    r = int(bw * 0.24)
    for k in range(12):
        ang = k * math.pi / 6 + p * 2
        d.line([(c[0] + math.cos(ang) * r * 1.15, c[1] + math.sin(ang) * r * 1.15),
                (c[0] + math.cos(ang) * r * 1.5, c[1] + math.sin(ang) * r * 1.5)], fill=(255, 170, 60, 255), width=max(2, int(7 * s)))
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(255, 190, 70, 255))
    d.text(c, "SPF50+", font=font("montserrat800.ttf", max(10, int(40 * s))), anchor="mm", fill=(20, 14, 6))
    d.text((c[0], 20 + int(bh * 0.70)), "PA++++", font=font("montserrat800.ttf", max(10, int(46 * s))), anchor="mm", fill=(255, 214, 110))
    d.text((c[0], 20 + int(bh * 0.86)), "+ IRON OXIDE", font=font("poppins600.ttf", max(10, int(34 * s))), anchor="mm", fill=(255, 236, 190))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

# ---------- source frames ----------
cmd = ["ffmpeg", "-v", "error", "-i", SRC, "-t", str(DUR), "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
sw, sh_ = 464, 848

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)

def clean_wm(fr, t):
    """inpaint white TikTok watermark letters (top-left early, right side later)"""
    boxes = []
    if t < 3.0: boxes.append((0, 380, 75, 475))
    if t > 2.6: boxes.append((380, 615, 464, 760))
    if not boxes: return fr
    hsv = cv2.cvtColor(fr, cv2.COLOR_RGB2HSV)
    mask = np.zeros(fr.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes:
        sub = hsv[y0:y1, x0:x1]
        m = ((sub[..., 2] > 130) & (sub[..., 1] < 90)).astype(np.uint8) * 255
        mask[y0:y1, x0:x1] = m
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), 2)
    return cv2.inpaint(fr, mask, 4, cv2.INPAINT_TELEA)

CLAHE = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
def pre(fr):
    """at source res: denoise + local contrast"""
    fr = cv2.fastNlMeansDenoisingColored(fr, None, 4, 4, 5, 15)
    lab = cv2.cvtColor(fr, cv2.COLOR_RGB2LAB)
    l = lab[..., 0]
    lab[..., 0] = cv2.addWeighted(CLAHE.apply(l), 0.6, l, 0.4, 0)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

def grade(fr):
    f = fr.astype(np.float32) / 255
    # sharpen (two-radius unsharp mask)
    b1 = cv2.GaussianBlur(f, (0, 0), 1.6); b2 = cv2.GaussianBlur(f, (0, 0), 5)
    f = f + 0.35 * (f - b1) + 0.15 * (f - b2)
    f = np.clip(f, 0, 1)
    # exposure + gentle lift of shadows
    f = 1 - (1 - f) ** 1.18
    f = np.clip((f - 0.5) * 1.07 + 0.5, 0, 1)
    # vibrance + slight warm/rosy, cooler highlights
    gray = f.mean(2, keepdims=True)
    sat = np.abs(f - gray).max(2, keepdims=True)
    f = gray + (f - gray) * (1 + 0.25 * (1 - np.clip(sat * 3, 0, 1)))
    f[..., 0] *= 1.015; f[..., 2] *= 0.99
    # skin-only lift: brighter, smoother face
    u8 = (np.clip(f, 0, 1) * 255).astype(np.uint8)
    ycc = cv2.cvtColor(u8, cv2.COLOR_RGB2YCrCb)
    sk = ((ycc[..., 1] > 138) & (ycc[..., 1] < 175) & (ycc[..., 2] > 85) & (ycc[..., 2] < 125) & (ycc[..., 0] > 60)).astype(np.float32)
    sk = cv2.GaussianBlur(sk, (0, 0), 9)[..., None]
    smooth = cv2.bilateralFilter(u8, 9, 30, 7).astype(np.float32) / 255
    f = f * (1 - 0.35 * sk) + smooth * 0.35 * sk
    f = 1 - (1 - f) * (1 - 0.12 * sk)
    # soft glow (bloom on brights)
    br = np.clip((f - 0.6) / 0.4, 0, 1)
    glow = cv2.GaussianBlur(f * br, (0, 0), 18)
    f = 1 - (1 - f) * (1 - 0.28 * glow)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

i = 0
fs = sw * sh_ * 3
prev = None
while True:
    if i >= 585: break
    t = i / FPS
    # AI-upscaled, watermark-cleaned frame; flipped so CHARMS labels read correctly (selfie cam mirrors)
    fr = cv2.imread(f"/tmp/claude-0/s/441305428802/scratchpad/srf/{i:04d}.jpg")[:, ::-1, ::-1]
    lab = cv2.cvtColor(np.ascontiguousarray(fr), cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.addWeighted(CLAHE.apply(lab[..., 0]), 0.5, lab[..., 0], 0.5, 0)
    fr = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    z = 1.0 + (0.06 * ease(t / 4.5) if t < 4.5 else 0.06 - 0.06 * ease((t - 4.5) / 0.6) if t < 5.1 else 0)
    scale = max(W / fr.shape[1], H / fr.shape[0]) * z
    nw, nh = int(fr.shape[1] * scale + 0.5), int(fr.shape[0] * scale + 0.5)
    big = cv2.resize(fr, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (nw - W) // 2, (nh - H) // 2
    fr = grade(big[y0:y0 + H, x0:x0 + W])
    if t < 3.2:  # leftover "@salcharms" letters (flipped side)
        r = fr[940:1110, 820:1080]
        hsv = cv2.cvtColor(r, cv2.COLOR_RGB2HSV)
        mk = ((hsv[..., 2] > 170) & (hsv[..., 1] < 60)).astype(np.uint8) * 255
        mk = cv2.dilate(mk, np.ones((5, 5), np.uint8), 2)
        fr = fr.copy(); fr[940:1110, 820:1080] = cv2.inpaint(np.ascontiguousarray(r), mk, 6, cv2.INPAINT_TELEA)
    # glitch transition before the CTA
    if 13.6 <= t < 14.1:
        k = 1 - abs((t - 13.85) / 0.25)
        off = int(26 * k)
        g = fr.copy()
        g[..., 0] = np.roll(fr[..., 0], off, 1); g[..., 2] = np.roll(fr[..., 2], -off, 1)
        rnd = random.Random(i)
        for _ in range(8):
            yy = rnd.randrange(0, H - 60); hh = rnd.randrange(10, 60)
            g[yy:yy + hh] = np.roll(g[yy:yy + hh], rnd.randrange(-80, 80), 1)
        fr = g
    img = Image.fromarray(fr).convert("RGBA")
    L = 70
    # --- seg 1: hook (0 - 4.5)
    if t < 4.6:
        small_text(img, (L, 250), "umur 30-an ke atas?", alpha=ease(t / 0.3))
        grad_text(img, (L, 310), "JOM TUKAR", BIG, reveal=ease((t - 0.3) / 0.6))
        grad_text(img, (L, 440), "SUNSCREEN", BIG, reveal=ease((t - 0.8) / 0.7))
    # --- seg 2: SPF + iron oxide (4.6 - 9.2)
    elif t < 9.2:
        u = t - 4.6
        small_text(img, (L, 250), "bukan sunscreen biasa,", alpha=ease(u / 0.3))
        grad_text(img, (L, 310), "ADA IRON OXIDE", font("montserrat800.ttf", 100), reveal=ease((u - 0.8) / 0.8))
        small_text(img, (L, 440), "extra perlindungan kulit", alpha=ease((u - 1.5) / 0.4))
        badge(img, 220, 1330, (u - 1.2) / 0.6)
    # --- seg 3: 3 dalam 1 checklist (9.2 - 13.8)
    elif t < 13.85:
        u = t - 9.2
        small_text(img, (L, 250), "tak perlu lagi asing-asing", alpha=ease(u / 0.3))
        tick_pill(img, L, 1060, "Moisturiser", (u - 0.4) / 0.4)
        tick_pill(img, L, 1146, "Sunscreen SPF50+", (u - 1.2) / 0.4)
        tick_pill(img, L, 1232, "BB cream / tint", (u - 2.0) / 0.4)
        grad_text(img, (L, 310), "3 DALAM 1", BIG, reveal=ease((u - 2.7) / 0.6))
    # --- seg 4: CTA (13.85 - end)
    else:
        u = t - 13.85
        cy = 1420
        small_text(img, (W // 2, cy - 30), "nak kulit nampak segar & glowing,", anchor="mm", alpha=ease((u - 0.2) / 0.3))
        grad_text(img, (W // 2, cy + 60), "HYDRA FRESH", BIG, anchor="mm", reveal=ease((u - 0.4) / 0.7))
        grad_text(img, (W // 2, cy + 175), "TINTED MOISTURISER", font("montserrat800.ttf", 70), anchor="mm", reveal=ease((u - 1.0) / 0.7))
        bob = int(8 * math.sin(u * 6))
        small_text(img, (W // 2, cy + 265 + bob), "ada di beg kuning", anchor="mm", alpha=ease((u - 1.6) / 0.3))
    enc.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    i += 1
enc.stdin.close(); enc.wait()
print("frames", i)
