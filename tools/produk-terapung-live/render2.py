"""Produk terapung gaya rujukan: pasangan produk atas podium emas + lencana x2 +
jar percuma 5GM terapung dengan pancaran kilauan. Selepas sticker YEAR END SALES.

Segmen (dari sticker hilang ~2.9s hingga sebelum "Masuk Live" ~11.7s):
  Hydra Fresh (percuma Hydra 5GM) -> ANS (percuma ANS 5GM) -> Serum (percuma ANS 5GM)
Gambar produk = poster cut-outs dibesarkan 4x (realesr-general-x4v3, sr_cut.py).
Guna: python3 render2.py <video_asal.mp4> <output.mp4>
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 928, 1696, 30
# CUT: buang awal video (sticker merah) dan bawa banner Year End Sale ke depan
CUT = float(os.environ.get("CUT", "0"))
T0, T1 = (3.2 if CUT else 2.9), 11.7
BANNER_END = 4.15           # banner asal muncul sendiri pada 4.1s
BANNER_XY = (122, 235)
SEG = (T1 - T0) / 3
PX, PY = 360, 1335          # pusat atas podium
FX, FY = 780, 1120          # pusat jar percuma
FONT = f"{HERE}/fonts/montserrat-latin-800-normal.ttf"


def cut(name, h):
    im = Image.open(f"{HERE}/cut_hd/{name}").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def shadow(im, blur=14, op=0.45, dy=10):
    pad = blur * 3
    a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    s = Image.new("RGBA", a.size, (40, 10, 10, 0))
    s.putalpha(a)
    s.alpha_composite(im, (pad, pad))
    return s


def gold_grad(w, h, stops=((0, (255, 241, 190)), (0.45, (231, 182, 82)), (0.7, (176, 120, 40)), (1, (240, 200, 110)))):
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 1, 3))
    for c in range(3):
        out[..., c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    return Image.fromarray(np.repeat(out, w, 1).astype(np.uint8))


def podium(w=540, eh=96, band=46):
    im = Image.new("RGBA", (w + 80, eh + band + 80), (0, 0, 0, 0))
    ox, oy = 40, 20
    # bayang lembut bawah
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).ellipse((ox + 10, oy + band + 20, ox + w - 10, oy + band + eh + 30), fill=150)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    im = Image.merge("RGBA", (*Image.new("RGB", im.size, (40, 10, 10)).split(), im.getchannel("A")))
    # sisi (band)
    side_m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(side_m)
    d.rectangle((ox, oy + eh // 2, ox + w, oy + eh // 2 + band), fill=255)
    d.ellipse((ox, oy + band, ox + w, oy + band + eh), fill=255)
    xs = np.linspace(0, 1, im.width)
    shade = (0.55 + 0.45 * np.cos((xs - 0.38) * math.pi * 1.1) ** 2)[None, :, None]
    base = np.array([196, 140, 52])[None, None, :] * shade + np.array([40, 30, 10]) * (1 - shade)
    side = Image.fromarray(np.clip(np.repeat(base, im.height, 0), 0, 255).astype(np.uint8))
    im.paste(side, (0, 0), side_m)
    # permukaan atas
    top_m = Image.new("L", im.size, 0)
    ImageDraw.Draw(top_m).ellipse((ox, oy, ox + w, oy + eh), fill=255)
    g = gold_grad(im.width, im.height, ((0, (255, 236, 170)), (0.08, (240, 200, 110)), (0.14, (214, 160, 70)), (1, (180, 120, 40))))
    im.paste(g, (0, 0), top_m)
    # rim kilat
    rim = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse((ox + 2, oy + 2, ox + w - 2, oy + eh - 2), outline=(255, 248, 210, 230), width=4)
    ImageDraw.Draw(rim).arc((ox + 6, oy + band - 4, ox + w - 6, oy + band + eh - 4), 15, 165, fill=(255, 235, 170, 160), width=3)
    im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(0.8)))
    return im, ox + w // 2, oy + eh // 2  # imej, pusat permukaan


def medallion(text, r=58):
    s = r * 2 + 30
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    glow = Image.new("L", (s, s), 0)
    ImageDraw.Draw(glow).ellipse((6, 6, s - 6, s - 6), fill=170)
    im.putalpha(glow.filter(ImageFilter.GaussianBlur(9)))
    im = Image.merge("RGBA", (*Image.new("RGB", (s, s), (255, 210, 120)).split(), im.getchannel("A")))
    m = Image.new("L", (s, s), 0)
    c = s // 2
    ImageDraw.Draw(m).ellipse((c - r, c - r, c + r, c + r), fill=255)
    im.paste(gold_grad(s, s), (0, 0), m)
    ImageDraw.Draw(im).ellipse((c - r + 5, c - r + 5, c + r - 5, c + r - 5), outline=(255, 246, 205), width=3)
    f = ImageFont.truetype(FONT, int(r * 0.95))
    ImageDraw.Draw(im).text((c, c + 2), text, font=f, fill=(74, 22, 24), anchor="mm")
    return im


def tag(lines):
    f1 = ImageFont.truetype(FONT, 30)
    f2 = ImageFont.truetype(FONT, 20)
    w = max(f1.getlength(lines[0]), f2.getlength(lines[1])) + 44
    h = 86
    im = Image.new("RGBA", (int(w) + 20, h + 20), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, w + 10, h + 14), 22, fill=140)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(6)))
    im = Image.merge("RGBA", (*Image.new("RGB", im.size, (20, 5, 5)).split(), im.getchannel("A")))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((10, 10, w + 10, h + 10), 22, fill=255)
    im.paste(Image.new("RGB", im.size, (96, 20, 32)), (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 22, outline=(236, 190, 100), width=3)
    gt = gold_grad(im.width, 40)
    tm = Image.new("L", im.size, 0)
    ImageDraw.Draw(tm).text((w / 2 + 10, 40), lines[0], font=f1, fill=255, anchor="mm")
    gfull = Image.new("RGB", im.size)
    gfull.paste(gt, (0, 22))
    im.paste(gfull, (0, 0), tm)
    d.text((w / 2 + 10, 74), lines[1], font=f2, fill=(255, 240, 215), anchor="mm")
    return im


def burst(r=170, n=16):
    s = r * 2
    arr = np.zeros((s, s), np.float32)
    yy, xx = np.mgrid[0:s, 0:s] - r
    ang = np.arctan2(yy, xx)
    dist = np.hypot(xx, yy) / r
    rays = np.clip(np.cos(ang * n / 2) ** 40, 0, 1) * np.clip(1 - dist, 0, 1) ** 1.2
    core = np.exp(-(dist / 0.32) ** 2) * 0.8
    arr = np.clip(rays * 0.9 + core, 0, 1)
    im = Image.new("RGBA", (s, s), (255, 228, 150, 0))
    im.putalpha(Image.fromarray((arr * 255).astype(np.uint8)))
    return im


POD, PCX, PCY = podium()
POD_POS = (PX - PCX, PY - PCY)
BURST = burst()
PRODUCTS = [
    dict(pair=shadow(cut("P_hydra_sr.png", 250)), free=shadow(cut("P_hydra_R.png", 190)),
         tag=tag(["PERCUMA", "Hydra Fresh 5GM"]), name="HYDRA FRESH"),
    dict(pair=shadow(cut("P_ans_sr.png", 250)), free=shadow(cut("P_ans_R.png", 180)),
         tag=tag(["PERCUMA", "Advance Night Spa 5GM"]), name="ADVANCE NIGHT SPA"),
    dict(pair=shadow(cut("P_serum_sr.png", 340)), free=shadow(cut("P_ans_R.png", 180)),
         tag=tag(["PERCUMA", "Advance Night Spa 5GM"]), name="INTELLIGENCE SERUM"),
]
MED = medallion("x2")


def title(name):
    """Tajuk gaya rujukan: pil emas "BELI 2 FREE 1" + nama produk emas besar."""
    im = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    # pil BELI 2
    fp = ImageFont.truetype(FONT, 34)
    pw, ph = int(fp.getlength("BELI 2 FREE 1")) + 56, 58
    px0 = (W - pw) // 2
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((px0, 14, px0 + pw, 14 + ph), ph // 2, fill=170)
    shl = Image.new("RGBA", im.size, (40, 8, 8, 0))
    shl.putalpha(sh.filter(ImageFilter.GaussianBlur(8)))
    im.alpha_composite(shl)
    pm = Image.new("L", im.size, 0)
    ImageDraw.Draw(pm).rounded_rectangle((px0, 8, px0 + pw, 8 + ph), ph // 2, fill=255)
    gp = Image.new("RGB", im.size)
    gp.paste(gold_grad(W, ph), (0, 8))
    im.paste(gp, (0, 0), pm)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((px0, 8, px0 + pw, 8 + ph), ph // 2, outline=(255, 246, 205), width=3)
    d.text((W // 2, 8 + ph // 2 + 1), "BELI 2 FREE 1", font=fp, fill=(74, 22, 24), anchor="mm")
    # nama produk
    size = 92
    f = ImageFont.truetype(FONT, size)
    while f.getlength(name) > W - 70:
        size -= 2
        f = ImageFont.truetype(FONT, size)
    cy = 8 + ph + 18 + size // 2
    tm = Image.new("L", im.size, 0)
    ImageDraw.Draw(tm).text((W // 2, cy), name, font=f, fill=255, anchor="mm")
    # bayang + garis gelap
    st = tm.filter(ImageFilter.MaxFilter(7))
    shadow_l = Image.new("RGBA", im.size, (60, 12, 16, 0))
    shadow_l.putalpha(st)
    im.alpha_composite(shadow_l)
    soft = Image.new("RGBA", im.size, (30, 5, 5, 0))
    soft.putalpha(ImageChops.offset(st, 0, 7).filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.7)))
    im.alpha_composite(soft)
    im.alpha_composite(shadow_l)
    gt = Image.new("RGB", im.size)
    gt.paste(gold_grad(W, size + 10), (0, cy - size // 2 - 5))
    im.paste(gt, (0, 0), tm)
    return im


TITLE_ON = os.environ.get("TAJUK") == "1"


def ease_back(x):
    x = min(max(x, 0), 1)
    return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


def put(fr, im, cx, cy, sc=1.0, a=1.0, rot=0.0):
    if sc <= 0.02 or a <= 0.01:
        return
    if sc != 1:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def sparkle(fr, cx, cy, r, a):
    if a <= 0.02:
        return
    s = int(r * 2.2) + 4
    yy, xx = np.mgrid[0:s, 0:s] - s / 2
    arr = np.clip(1 - np.abs(xx) / r, 0, 1) * np.exp(-(yy / (r * 0.12)) ** 2)
    arr += np.clip(1 - np.abs(yy) / r, 0, 1) * np.exp(-(xx / (r * 0.12)) ** 2)
    arr += np.exp(-(np.hypot(xx, yy) / (r * 0.18)) ** 2)
    st = Image.new("RGBA", (s, s), (255, 240, 195, 0))
    st.putalpha(Image.fromarray(np.clip(arr * a * 255, 0, 255).astype(np.uint8)))
    fr.alpha_composite(st, (int(cx - s / 2), int(cy - s / 2)))


rng = np.random.default_rng(7)
DUST = [(rng.uniform(60, 880), rng.uniform(980, 1500), rng.uniform(5, 13), rng.uniform(0, 6.28), rng.uniform(0.8, 1.8)) for _ in range(16)]


def overlay(fr, t):
    gin = min(1, (t - T0) / 0.35)
    gout = min(1, (T1 - t) / 0.35)
    g = max(0, min(gin, gout))
    # cahaya lembut di belakang produk
    put(fr, BURST, PX, PY - 120, 2.0, 0.28 * g)
    put(fr, POD, PX + POD.width / 2 - PCX, PY + POD.height / 2 - PCY + (1 - g) * 40, 1.0, g)
    k = min(2, int((t - T0) // SEG))
    lt = t - T0 - k * SEG
    p = PRODUCTS[k]
    seg_out = min(1, (SEG - lt) / 0.25) if k < 2 else 1
    a = min(1, lt / 0.2) * seg_out * gout
    bob = 6 * math.sin(lt * 2.6)
    if TITLE_ON:
        if "tim" not in p:
            p["tim"] = title(p["name"])
        tk = min(1, lt / 0.35)
        put(fr, p["tim"], W / 2, 40 + 115 - (1 - tk) * 30, 0.9 + 0.1 * ease_back(tk), tk * seg_out * gout)
    # pasangan produk turun ke podium
    drop = (1 - min(1, lt / 0.4)) ** 2 * -160
    sq = 1 + 0.06 * math.sin(min(1, max(0, (lt - 0.4) / 0.25)) * math.pi)
    pair = p["pair"]
    put(fr, pair, PX, PY - pair.height / 2 + 66 + drop + bob * 0.4, sq, a)
    # x2
    put(fr, MED, PX + pair.width / 2 - 45, PY - min(pair.height, 290) + 75 + bob, ease_back((lt - 0.45) / 0.35) * (0.95 + 0.05 * math.sin(lt * 6)), a)
    # jar percuma terbang masuk + pancaran
    fl = (lt - 0.75) / 0.45
    if fl > 0:
        fx = FX + (1 - min(1, fl)) ** 2 * 260
        brot = lt * 25
        put(fr, BURST, FX, FY, 0.9 + 0.08 * math.sin(lt * 4), min(1, fl) * a, brot)
        put(fr, p["free"], fx, FY + bob * 1.4, 1.0, min(1, fl * 1.5) * a, 6 * math.sin(lt * 1.8))
        put(fr, p["tag"], FX, FY + 150, ease_back((lt - 1.1) / 0.35), a)
        for i, (dx, dy) in enumerate([(-120, -80), (110, -110), (130, 60), (-100, 90)]):
            v = math.sin(lt * 4 + i * 1.7)
            sparkle(fr, FX + dx, FY + dy, 24, max(0, v) * a * min(1, fl))
    for x, y, r, ph, sp in DUST:
        v = math.sin(t * sp * 3 + ph)
        sparkle(fr, x, y - (t * 20 % 60), r, max(0, v) * 0.8 * g)


BANNER = Image.open(os.environ.get("BANNER", f"{HERE}/banner_yes.png")).convert("RGBA")
DUR = 14.93 - CUT
# SEEK: berapa saat dipotong dari SRC (0 jika SRC sudah dipotong, cth footage enhance.py)
SEEK = os.environ.get("SEEK", str(CUT))
MUTE = os.environ.get("MUTE") == "1"   # tiada lagu/bunyi langsung
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", SEEK, "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
                        "-map", "0:v", *([] if MUTE else ["-map", "1:a?",
                        "-af", f"atrim=0:{DUR},afade=t=out:st={DUR - 0.8}:d=0.8"]), "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                        "-pix_fmt", "yuv420p", *(["-an"] if MUTE else ["-c:a", "aac", "-b:a", "160k", "-shortest"]),
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = 0
only = os.environ.get("ONLY")  # ujian: render bingkai tertentu sahaja
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = CUT + n / FPS
    lt0 = n / FPS
    n += 1
    if (T0 <= t <= T1) or (CUT and t < BANNER_END):
        fr = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
        if CUT and t < BANNER_END:
            k = min(1, lt0 / 0.35)
            put(fr, BANNER, BANNER_XY[0] + BANNER.width / 2, BANNER_XY[1] + BANNER.height / 2,
                0.6 + 0.4 * ease_back(k), min(1, lt0 / 0.15))
        if T0 <= t <= T1:
            overlay(fr, t)
        buf = fr.convert("RGB").tobytes()
    enc.stdin.write(buf)
enc.stdin.close()
enc.wait()
dec.wait()
print("frames", n)
