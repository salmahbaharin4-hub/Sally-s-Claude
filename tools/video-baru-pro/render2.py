"""Hydra Fresh – video baru gaya rujukan (pil gold + tajuk putih/gold, slaid coklat gelap, sari kata putih).
Footage: AI-upscaled frames in srf/ (realesr-general-x4v3 blend), product = real jar from her own footage."""
import subprocess, numpy as np, cv2, math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = "/tmp/claude-0/s/441305428802/scratchpad/"
OUT = sys.argv[1] if len(sys.argv) > 1 else D + "out2.mp4"
PRESET = os.environ.get("PRESET", "slow"); CRF = os.environ.get("CRF", "15")
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None  # preview times
W, H, FPS = 1080, 1920, 30
F = D + "fonts/"
def fnt(n, s): return ImageFont.truetype(F + n, s)
TITLE = fnt("montserrat900.ttf", 112)
PILL = fnt("mont800i.ttf", 38)
SUB = fnt("montserrat800.ttf", 46)
CHK = fnt("montserrat800.ttf", 46)
CHK2 = fnt("montserrat600.ttf", 32)

GOLD_T = (255, 232, 150); GOLD_M = (236, 186, 70); GOLD_B = (176, 118, 26)
DARK = (28, 18, 10)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def gold_fill(w, h):
    yy = np.linspace(0, 1, h)[:, None].repeat(w, 1)
    g = np.zeros((h, w, 3), np.float32)
    for c in range(3):
        top, mid, bot = GOLD_T[c], GOLD_M[c], GOLD_B[c]
        g[..., c] = np.where(yy < 0.5, top + (mid - top) * yy * 2, mid + (bot - mid) * (yy - 0.5) * 2)
    return Image.fromarray(g.astype(np.uint8))

def title(img, cx, y, parts, p, TITLE=TITLE):
    """parts = [(text, 'w'|'g')]; centred; pops in with scale"""
    if p <= 0: return
    a = ease(p / 0.6); sc = 0.82 + 0.18 * back(p)
    d0 = ImageDraw.Draw(img)
    space = TITLE.getlength(" ")
    widths = [TITLE.getlength(t) for t, _ in parts]
    tw = int(sum(widths) + space * (len(parts) - 1)) + 60
    th = 170
    lay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    m_all = Image.new("L", (tw, th), 0)
    x = 30
    gold_m = Image.new("L", (tw, th), 0); white_m = Image.new("L", (tw, th), 0)
    for (t, c), wdt in zip(parts, widths):
        ImageDraw.Draw(m_all).text((x, 20), t, font=TITLE, fill=255)
        ImageDraw.Draw(gold_m if c == "g" else white_m).text((x, 20), t, font=TITLE, fill=255)
        x += wdt + space
    sh = m_all.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 1.6)))
    lay.paste(Image.new("RGBA", (tw, th), (20, 10, 2, 210)), (4, 10), sh)
    edge = m_all.filter(ImageFilter.MaxFilter(5))
    lay.paste(Image.new("RGBA", (tw, th), (60, 36, 8, 255)), (0, 0), edge)
    wf = Image.new("RGBA", (tw, th), (255, 255, 255, 255))
    # subtle grey bottom on white for depth
    wa = np.array(wf); yy = np.linspace(0, 1, th)[:, None]
    wa[..., :3] = (255 - 30 * yy[..., None] * np.ones((1, tw, 3))).astype(np.uint8)
    lay.paste(Image.fromarray(wa), (0, 0), white_m)
    gf = gold_fill(tw, th).convert("RGBA")
    lay.paste(gf, (0, 0), gold_m)
    if sc != 1:
        lay = lay.resize((max(1, int(tw * sc)), max(1, int(th * sc))), Image.LANCZOS)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(y - lay.height / 2)))

def pill(img, cx, y, text, p):
    if p <= 0: return
    a = ease(p / 0.4); off = int((1 - ease(p / 0.4)) * 30)
    tw = PILL.getlength(text)
    w, h = int(tw + 60), 64
    lay = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("L", lay.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((15, 19, 15 + w, 19 + h), 14, fill=150)
    lay.paste(Image.new("RGBA", lay.size, (20, 10, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    m = Image.new("L", lay.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((15, 15, 15 + w, 15 + h), 14, fill=255)
    lay.paste(gold_fill(*lay.size).convert("RGBA"), (0, 0), m)
    ImageDraw.Draw(lay).rounded_rectangle((15, 15, 15 + w, 15 + h), 14, outline=(255, 240, 190, 255), width=2)
    ImageDraw.Draw(lay).text((15 + w / 2, 15 + h / 2 + 1), text, font=PILL, anchor="mm", fill=DARK)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(y - lay.height / 2 + off)))

def subtitle(img, cx, y, text, p, f=SUB):
    if p <= 0: return
    a = ease(p / 0.25)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).text((cx + 2, y + 4), text, font=f, anchor="mm", fill=int(200 * a), stroke_width=5)
    lay.paste(Image.new("RGBA", img.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
    d.text((cx, y), text, font=f, anchor="mm", fill=(255, 255, 255, int(255 * a)), stroke_width=2, stroke_fill=(30, 20, 10, int(160 * a)))
    img.alpha_composite(lay)

def check(img, x, y, t1, t2, p):
    if p <= 0: return
    a = ease(p / 0.35); x = x - int((1 - a) * 60)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 26
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).ellipse((x, y, x + 2 * r, y + 2 * r), fill=int(255 * a))
    lay.paste(gold_fill(*img.size).convert("RGBA").crop((0, y - 10, img.size[0], y - 10 + img.size[1])) if False else Image.new("RGBA", img.size, GOLD_M + (255,)), (0, 0), m)
    s = min(1, p / 0.5)
    pts = [(x + 14, y + 27), (x + 23, y + 37), (x + 39, y + 17)]
    d.line(pts[:2] if s < 0.5 else pts, fill=DARK + (int(255 * a),), width=7, joint="curve")
    d.text((x + 2 * r + 24, y + r - 4), t1, font=CHK, anchor="ls", fill=(255, 255, 255, int(255 * a)))
    if t2: d.text((x + 2 * r + 24, y + r + 34), t2, font=CHK2, anchor="ls", fill=GOLD_M + (int(255 * a),))
    img.alpha_composite(lay)

# ---------- backgrounds ----------
def slide_bg(t):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.42 + 20 * math.sin(t * 0.8)
    r = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / (H * 0.8)) ** 2)
    glow = np.clip(1 - r / 0.55, 0, 1) ** 1.6
    base = np.array([34, 22, 13], np.float32); gold = np.array([150, 98, 36], np.float32)
    im = base[None, None] + (gold - base)[None, None] * glow[..., None] * 0.85
    return im
BG_CACHE = {}
def slide_bg_cached(t):
    k = round(t * 4) / 4
    if k not in BG_CACHE: BG_CACHE[k] = slide_bg(k)
    return BG_CACHE[k]
bokeh_rng = np.random.RandomState(3)
BOKEH = [(bokeh_rng.rand() * W, bokeh_rng.rand() * H, 6 + bokeh_rng.rand() * 22, bokeh_rng.rand() * 6.28, 0.15 + bokeh_rng.rand() * 0.3) for _ in range(26)]
def bokeh(img, t):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, ph, sp in BOKEH:
        yy = (y - t * 40 * sp * 3) % H
        a = int(60 + 50 * math.sin(t * 2 + ph))
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 210, 120, max(0, a)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))

# ---------- footage ----------
SRF = D + "srf/"
SRC = "/root/.claude/uploads/3fe85582-6caa-519f-ac23-aa8f4d71c24e/591d7401-5100558135026336456_1.mp4"
def load_src(i):
    return np.ascontiguousarray(_load_src(i)[:, ::-1])  # un-mirror selfie camera so CHARMS labels read correctly
def _load_src(i):
    p = SRF + f"{i:04d}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return cv2.imread(p)[:, :, ::-1]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{i / FPS:.4f}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)[:464 * 848 * 3].reshape(848, 464, 3)
    return cv2.resize(fr, (1081, 1975), interpolation=cv2.INTER_LANCZOS4)
def footage(ft, zoom=1.0, panx=0.0):
    i = min(584, max(0, int(round(ft * FPS))))
    fr = load_src(i)
    h0, w0 = fr.shape[:2]
    cw, ch = W / zoom, H / zoom
    x0 = (w0 - cw) / 2 + panx; y0 = (h0 - ch) / 2
    M = np.float32([[zoom, 0, -x0 * zoom], [0, zoom, -y0 * zoom]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

CLAHE = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(8, 8))
def retouch(fr):
    """beauty retouch: exposure, local contrast, skin-only smooth+brighten, rosy lips hint, bloom, light sharpen"""
    lab = cv2.cvtColor(fr, cv2.COLOR_RGB2LAB)
    l = lab[..., 0]; lab[..., 0] = cv2.addWeighted(CLAHE.apply(l), 0.5, l, 0.5, 0)
    fr = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    f = fr.astype(np.float32) / 255
    f = 1 - (1 - f) ** 1.2                       # lift exposure
    f = np.clip((f - 0.5) * 1.06 + 0.5, 0, 1)
    u8 = (f * 255).astype(np.uint8)
    ycc = cv2.cvtColor(u8, cv2.COLOR_RGB2YCrCb)
    sk = ((ycc[..., 1] > 138) & (ycc[..., 1] < 175) & (ycc[..., 2] > 85) & (ycc[..., 2] < 125) & (ycc[..., 0] > 60)).astype(np.float32)
    sk = cv2.GaussianBlur(sk, (0, 0), 12)[..., None]
    sm = cv2.bilateralFilter(u8, 11, 28, 9).astype(np.float32) / 255
    f = f * (1 - 0.4 * sk) + sm * 0.4 * sk
    f = 1 - (1 - f) * (1 - 0.13 * sk)            # brighter skin
    gray = f.mean(2, keepdims=True)
    f = gray + (f - gray) * 1.12                 # vibrance
    b1 = cv2.GaussianBlur(f, (0, 0), 2.0)
    f = f + 0.35 * (f - b1) * (1 - 0.7 * sk)     # sharpen detail (less on skin)
    br = np.clip((f - 0.62) / 0.38, 0, 1)
    glow = cv2.GaussianBlur(f * br, (0, 0), 22)
    f = 1 - (1 - np.clip(f, 0, 1)) * (1 - 0.22 * glow)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

# real jar photo (from her footage, frame 270 = 9.0s; packaging untouched)
def jar_card():
    fr = retouch(load_src(270))
    # srf frames are 1081x1975 (cover scale 2.33 of 464x848, centre-cropped later) -> source x0..215,y330..760
    s = 1081 / 464
    crop = fr[int(535 * s):int(770 * s), int(212 * s):int(464 * s)]
    im = Image.fromarray(crop).convert("RGBA")
    w = 470; h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=255)
    card = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    glow = Image.new("L", card.size, 0); ImageDraw.Draw(glow).rounded_rectangle((30, 30, w + 50, h + 50), 46, fill=200)
    card.paste(Image.new("RGBA", card.size, (255, 196, 90, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(22)))
    gm = Image.new("L", card.size, 0); ImageDraw.Draw(gm).rounded_rectangle((34, 34, w + 46, h + 46), 46, fill=255)
    card.paste(gold_fill(*card.size).convert("RGBA"), (0, 0), gm)
    card.paste(im, (40, 40), m)
    return card
JAR = None

def jar_float():
    """real Hydra Fresh jar cut from her (un-mirrored, AI-upscaled) footage, floating with gold glow + shadow"""
    j = Image.open(D + "jar_hydra_photo_cut.png").convert("RGBA")
    a = np.array(j).astype(np.float32)
    rgb = np.ascontiguousarray(a[..., :3].astype(np.uint8))
    j = Image.fromarray(np.dstack([rgb, a[..., 3].astype(np.uint8)]))
    w = 520; j = j.resize((w, int(j.height * w / j.width)), Image.LANCZOS)
    pad = 120
    card = Image.new("RGBA", (j.width + 2 * pad, j.height + 2 * pad), (0, 0, 0, 0))
    al = j.getchannel("A")
    g = Image.new("L", card.size, 0); g.paste(al, (pad, pad))
    card.paste(Image.new("RGBA", card.size, (255, 200, 100, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.75)))
    sh = Image.new("L", card.size, 0)
    ImageDraw.Draw(sh).ellipse((pad + 40, pad + j.height - 10, pad + j.width - 40, pad + j.height + 50), fill=170)
    card.paste(Image.new("RGBA", card.size, (10, 5, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    card.alpha_composite(j, (pad, pad))
    return card

def paste_card(img, t, cx, cy, p, scale=1.0):
    if p <= 0: return
    a = ease(p / 0.5); s = (0.85 + 0.15 * back(p / 0.6)) * scale * (1 + 0.02 * math.sin(t * 1.5))
    c = JAR.resize((int(JAR.width * s), int(JAR.height * s)), Image.LANCZOS).rotate(3 * math.sin(t * 1.3), Image.BICUBIC, expand=True)
    c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2 + 14 * math.sin(t * 2))))

def arrow(img, t, x, y):
    b = int(18 * abs(math.sin(t * 5)))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x, y + b), (x + 70, y + b), (x + 70, y - 40 + b), (x + 130, y + 30 + b), (x + 70, y + 100 + b), (x + 70, y + 60 + b), (x, y + 60 + b)]
    # rotate to point down-left
    c = np.array([x + 65, y + 30 + b]); ang = math.radians(135)
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    pr = [tuple(R @ (np.array(p) - c) + c) for p in pts]
    d.polygon(pr, fill=(255, 214, 0, 255), outline=(60, 30, 0, 255), width=5)
    img.alpha_composite(lay)

def yellow_bag(img, t, x, y):
    s = 1 + 0.06 * math.sin(t * 6)
    w, h = int(150 * s), int(130 * s)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((x - 20, y + 20, x + w + 20, y + h + 70), fill=(255, 220, 80, 90))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    d.arc((x + w * 0.28, y + 8, x + w * 0.72, y + 78), 180, 360, fill=(90, 55, 0, 255), width=9)
    d.polygon([(x + 8, y + 44), (x + w - 8, y + 44), (x + w, y + 44 + h), (x, y + 44 + h)], fill=(255, 208, 0, 255), outline=(90, 55, 0, 255), width=5)
    d.text((x + w / 2, y + 44 + h / 2), "BELI", font=fnt("montserrat900.ttf", int(40 * s)), anchor="mm", fill=(90, 40, 0, 255))
    img.alpha_composite(lay)

# ---------- timeline ----------
# (start, end, kind, footage_start, payload)
SEG = [
    (0.0, 4.0, "foot", 0.0),
    (4.0, 8.6, "slide", "3dalam1"),
    (8.6, 12.6, "foot", 5.0),
    (12.6, 16.6, "slide", "tekstur"),
    (16.6, 20.6, "foot", 9.4),
    (20.6, 26.1, "foot", 14.0),
]
DUR = SEG[-1][1]

def frame(t):
    for k, (a, b, kind, arg) in enumerate(SEG):
        if a <= t < b: break
    u = t - a
    if kind == "foot":
        z = 1.0 + 0.05 * ease(u / (b - a)) if k != 0 else 1.10 - 0.10 * ease(u / 1.2) + 0.03 * ease(u / 4)
        fr = retouch(footage(arg + u, z))
        img = Image.fromarray(fr).convert("RGBA")
    else:
        bg = slide_bg_cached(u)
        img = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
        bokeh(img, t)
    cx = W // 2
    if k == 0:
        pill(img, cx, 215, "KALAU BARU NAK CUBA", u - 0.15)
        title(img, cx, 315, [("HYDRA", "w"), ("FRESH", "g")], u - 0.3)
        subtitle(img, cx, 1230, "Untuk yang baru nak cuba…" if u < 2.0 else "ni dia, Hydra Fresh Kak Sally!", 1 if u >= 2.0 else u - 0.4)
    elif kind == "slide" and arg == "3dalam1":
        pill(img, cx, 250, "DALAM SATU JAR", u - 0.1)
        title(img, cx, 350, [("3", "w"), ("DALAM", "w"), ("1", "g")], u - 0.25)
        paste_card(img, t, cx, 820, u - 0.4, 1.0)
        check(img, 300, 1150, "Moisturiser", "melembapkan", u - 1.0)
        check(img, 300, 1265, "Sunscreen", "SPF50+ PA++++", u - 1.5)
        check(img, 300, 1380, "BB cream", "ada tint", u - 2.0)
        subtitle(img, cx, 1560, "satu jar, terus siap!", u - 2.6)
    elif k == 2:
        pill(img, cx, 215, "BUKAN SUNSCREEN BIASA", u - 0.15)
        title(img, cx, 315, [("ADA", "w"), ("IRON", "g"), ("OXIDE", "g")], u - 0.3, fnt("montserrat900.ttf", 100))
        subtitle(img, cx, 1230, "SPF50+ PA++++ & Iron Oxide" if u < 2.0 else "extra perlindungan kulit", 1 if u >= 2.0 else u - 0.5)
    elif kind == "slide" and arg == "tekstur":
        pill(img, cx, 250, "TEKSTUR", u - 0.1)
        title(img, cx, 350, [("RINGAN", "g"), ("&", "w")], u - 0.25)
        title(img, cx, 470, [("TAK", "w"), ("MELEKIT", "g")], u - 0.45)
        paste_card(img, t, cx, 915, u - 0.5, 0.85)
        check(img, 300, 1265, "Cepat meresap", "", u - 1.0)
        check(img, 300, 1365, "Senang blend", "", u - 1.4)
        check(img, 300, 1465, "Tiada white cast", "", u - 1.8)
        subtitle(img, cx, 1580, "tak bercapuk, tak berminyak", u - 2.4) if False else subtitle(img, cx, 1610, "tak bercapuk, sesuai semua jenis kulit", u - 2.4)
    elif k == 4:
        pill(img, cx, 215, "TAK PERLU LAGI", u - 0.15)
        title(img, cx, 315, [("ASING-ASING", "g")], u - 0.3)
        subtitle(img, cx, 1230, "pelembap asing-asing," if u < 1.3 else ("sunscreen asing-asing," if u < 2.6 else "semua dah ada dalam ni!"), 1 if u >= 1.3 else u - 0.4)
    elif k == 5:
        pill(img, cx, 215, "JANGAN LAMBAT", u - 0.15)
        title(img, cx, 315, [("TEKAN", "w"), ("BEG", "g"), ("KUNING", "g")], u - 0.3, fnt("montserrat900.ttf", 92))
        subtitle(img, cx, 1200, "Year End Sale: beli 2,", u - 0.8)
        subtitle(img, cx, 1262, "PERCUMA Hydra Fresh 5gm", u - 1.1)
        subtitle(img, cx, 1324, "*selagi stok ada", u - 1.4, f=CHK2)
        if u > 1.8:
            arrow(img, t, 250, 1540)
            yellow_bag(img, t, 60, 1660)
    # whip transition: zoom-blur + flash around cuts
    fr = np.asarray(img.convert("RGB"))
    for (a2, b2, _, _) in SEG[1:]:
        dt = t - a2
        if -0.12 <= dt < 0.12:
            k2 = 1 - abs(dt) / 0.12
            blur = cv2.blur(fr, (1 + int(60 * k2), 1))
            fr = cv2.addWeighted(blur, 0.8, np.full_like(fr, 255), 0.2 * k2, 0)
    return fr

if __name__ == "__main__":
    JAR = jar_float()
    if ONLY:
        for tt in ONLY:
            Image.fromarray(frame(tt)).save(D + f"v/p_{tt:05.2f}.jpg", quality=92)
        sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", PRESET, "-crf", CRF, "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        enc.stdin.write(frame(i / FPS).tobytes())
        if i % 100 == 0: print(i, flush=True)
    enc.stdin.close(); enc.wait(); print("done", n)
