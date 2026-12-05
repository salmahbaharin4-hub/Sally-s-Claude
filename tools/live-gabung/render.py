"""Gabung video selfie (Hydra Fresh dalam kereta) + video booth produk, ikut struktur
video rujukan "12.12 Year End Sale" (label merah, teks terapung putih, teks besar merah
bergaris putih, butang LIVE + tangan tekan). Objektif: tarik penonton masuk LIVE.
Hanya offer yang disahkan Kak Sally: Beli 2 Free 1 (5gm). Video senyap.

Input = footage yang dah diproses prep.py (AI upscale, watermark dibuang, selfie diflip).
Guna: python3 render.py <dir_footage> <output.mp4>
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 928, 1696, 30
F = lambda n, s: ImageFont.truetype(f"{HERE}/fonts/{n}.ttf", s)  # noqa: E731
RED = (226, 18, 42)
DRED = (150, 6, 22)

# (fail, mula dalam fail, tempoh)
SEGS = [("s_b.mp4", 4.50, 2.95),   # 1 hook: muka senyum + jar
        ("s_a.mp4", 0.00, 3.50),   # 2 jar ke kamera
        ("b.mp4", 0.30, 6.00),     # 3 booth produk
        ("s_b.mp4", 0.00, 4.50)]   # 4 CTA LIVE, muka
STARTS = np.cumsum([0] + [s[2] for s in SEGS])
TOTAL = STARTS[-1]


# ---------- elemen grafik ----------
def ease_back(x):
    x = min(max(x, 0), 1)
    return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def soft_shadow(im, blur=8, op=0.55, off=(0, 5)):
    pad = blur * 3
    a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    a.paste(im.getchannel("A"), (pad + off[0], pad + off[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    s = Image.new("RGBA", a.size, (20, 0, 4, 0))
    s.putalpha(a)
    s.alpha_composite(im, (pad, pad))
    return s


def text_img(txt, font, fill, stroke=0, stroke_fill=(255, 255, 255)):
    l, t, r, b = font.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def red_stroke(txt, size, font="poppins-latin-900-normal"):
    """Gaya rujukan "40% OFF": merah tebal, garis putih, bayang lembut."""
    return soft_shadow(text_img(txt, F(font, size), RED, max(3, size // 11)), blur=10, op=0.45, off=(0, 6))


def float_white(txt, size):
    """Teks putih condong terapung (gaya "Big Discount!")."""
    return soft_shadow(text_img(txt, F("poppins-latin-800-italic", size), (255, 255, 255)), blur=6, op=0.75, off=(0, 4))


def label_block(lines, size=86, padx=34, pady=18):
    """Label merah "12.12 / YEAR END SALE" (gaya rujukan, teks Oswald putih)."""
    f = F("oswald-latin-700-normal", size)
    ims = [text_img(l, f, (255, 255, 255)) for l in lines]
    w = max(i.width for i in ims) + 2 * padx
    h = sum(i.height for i in ims) + 14 * (len(ims) - 1) + 2 * pady
    bg = Image.new("RGBA", (w, h), RED + (255,))
    g = np.linspace(1.12, 0.86, h)[:, None, None]
    arr = np.clip(np.asarray(bg).astype(np.float32)[..., :3] * g, 0, 255).astype(np.uint8)
    bg = Image.fromarray(np.dstack([arr, np.full((h, w), 240, np.uint8)]), "RGBA")
    y = pady
    for i in ims:
        bg.alpha_composite(i, ((w - i.width) // 2, y))
        y += i.height + 14
    return soft_shadow(bg, blur=12, op=0.5, off=(0, 8))


def pill(txt, size=44, bg=RED, fg=(255, 255, 255), padx=40, h=None, dot=False):
    f = F("poppins-latin-800-italic" if False else "poppins-latin-900-normal", size)
    t = text_img(txt, f, fg)
    h = h or t.height + 30
    dw = int(h * 0.42) if dot else 0
    w = t.width + 2 * padx + dw
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,), outline=(255, 255, 255, 255), width=4)
    if dot:
        r = h * 0.15
        cx, cy = padx + r, h / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    im.alpha_composite(t, (padx + dw, (h - t.height) // 2))
    return im


def emoji(ch, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 6), ch, font=f, embedded_color=True)
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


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


def wipe(im, k):
    """Dedah dari kiri ke kanan (k 0..1) dengan bar putih di tepi."""
    k = ease_out(k)
    w = int(im.width * k)
    if w <= 0:
        return None
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.crop((0, 0, w, im.height)), (0, 0))
    if k < 1:
        ImageDraw.Draw(out).rectangle((max(0, w - 14), 10, w, im.height - 20), fill=(255, 255, 255, 230))
    return out


# ---------- aset ----------
LIVE_BADGE = soft_shadow(pill("LIVE", 34, dot=True, padx=22), blur=6, op=0.5, off=(0, 3))
BADGE_TXT = float_white("Kak Sally", 34)
LABEL = label_block(["12.12", "YEAR END SALE"], 84)
FL1 = float_white("Beli 2 Free 1!", 50)
FL2 = float_white("Free Gift 5gm!", 50)
S2_A = red_stroke("BELI 2 HYDRA FRESH", 46)
S2_B = red_stroke("FREE 1", 150)
S2_C = red_stroke("saiz 5gm, percuma!", 44, "poppins-latin-700-normal")
S3_A = red_stroke("DAPATKAN", 50)
S3_B = red_stroke("BELI 2 FREE 1", 112)
S3_C = red_stroke("Hydra Fresh • Advance Night Spa • Serum", 35, "poppins-latin-700-normal")
S3_D = red_stroke("HARGA LAGI JIMAT", 52)
S3_E = red_stroke("DALAM LIVE!", 130)
BTN = soft_shadow(pill("JOM MASUK LIVE SEKARANG", 40, h=96, padx=46), blur=10, op=0.5, off=(0, 6))
HAND = soft_shadow(emoji("👆", 120), blur=5, op=0.5, off=(0, 4))
S4_FL = float_white("Jumpa dalam LIVE!", 52)
S4_SUB = float_white("Tekan gambar profil Kak Sally bila nampak LIVE", 30)

# ---- gambar produk kecil terapung di bawah: Beli 2 Hydra + FREE 1 jar 5gm ----
CUT = os.path.join(HERE, "..", "produk-terapung-live", "cut_hd")


def cut(name, h):
    im = Image.open(f"{CUT}/{name}").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def glow_burst(r=95):
    s = r * 2
    yy, xx = np.mgrid[0:s, 0:s] - r
    d = np.hypot(xx, yy) / r
    ang = np.arctan2(yy, xx)
    rays = np.clip(np.cos(ang * 6) ** 30, 0, 1) * np.clip(1 - d, 0, 1)
    core = np.exp(-(d / 0.45) ** 2) * 0.85
    a = np.clip(rays * 0.8 + core, 0, 1)
    im = Image.new("RGBA", (s, s), (255, 232, 160, 0))
    im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    return im


# gaya video awal (podium emas, medal x2, tag PERCUMA): ambil fungsi dari render2.py
_ns = {"__file__": os.path.join(HERE, "..", "produk-terapung-live", "render2.py")}
_src = open(os.path.join(HERE, "..", "produk-terapung-live", "render2.py")).read()
_src = _src[:_src.index("POD, PCX, PCY = podium()")]
_argv = sys.argv
sys.argv = ["render2", "-", "-"]
exec(compile(_src, "render2_parts", "exec"), _ns)
sys.argv = _argv
MINI_POD, MPCX, MPCY = _ns["podium"](300, 56, 26)
MINI_PAIR = _ns["shadow"](_ns["cut"]("P_hydra_sr.png", 128), blur=8, op=0.45, dy=6)
MINI_FREE = _ns["shadow"](_ns["cut"]("P_hydra_R.png", 92), blur=8, op=0.45, dy=6)
MINI_X2 = _ns["medallion"]("x2", 34)
MINI_TAG = _ns["tag"](["PERCUMA", "Hydra Fresh 5GM"])
MINI_TAG = MINI_TAG.resize((int(MINI_TAG.width * 0.72), int(MINI_TAG.height * 0.72)), Image.LANCZOS)
MINI_BURST = glow_burst()


def mini_products(fr, t):
    """Kecil di bawah: 2 jar Hydra atas podium emas + x2 + jar percuma 5gm bercahaya."""
    k = (t - 0.8) / 0.5
    if k <= 0:
        return
    a = min(1, k * 2) * min(1, (TOTAL - t) / 0.3)
    sc = 0.6 + 0.4 * ease_back(k)
    px, py = 250, 1610          # pusat atas podium
    bob = 5 * math.sin(t * 2.4)
    put(fr, MINI_POD, px + MINI_POD.width / 2 - MPCX, py + MINI_POD.height / 2 - MPCY, sc, a)
    put(fr, MINI_PAIR, px, py - MINI_PAIR.height / 2 + 40 + bob * 0.4, sc, a)
    put(fr, MINI_X2, px + MINI_PAIR.width / 2 - 20, py - 118 + bob, sc * (0.95 + 0.05 * math.sin(t * 6)), a)
    fx, fy = 545, 1548 + 7 * math.sin(t * 2.4 + 1.3)
    put(fr, MINI_BURST, fx, fy, sc * (1.05 + 0.08 * math.sin(t * 3)), a * 0.9, t * 20)
    put(fr, MINI_FREE, fx, fy, sc, a, 5 * math.sin(t * 1.7))
    put(fr, MINI_TAG, fx, fy + 92, sc, a)


def live_button(fr, t0, t, cx, cy):
    """Butang LIVE: bar merah kosong memanjang -> teks -> tangan tekan (gaya rujukan)."""
    lt = t - t0
    if lt < 0:
        return
    grow = ease_out(lt / 0.3)
    press = 0
    if 0.75 < lt < 1.05:
        press = math.sin((lt - 0.75) / 0.3 * math.pi)
    breathe = 1 + 0.03 * math.sin(lt * 5) if lt > 1.2 else 1
    sc = (1 - 0.07 * press) * breathe
    if grow < 1:
        bw = max(40, int(BTN.width * grow))
        bar = Image.new("RGBA", (bw, 96), (0, 0, 0, 0))
        ImageDraw.Draw(bar).rounded_rectangle((0, 0, bw - 1, 95), 48, fill=RED + (255,), outline=(255, 255, 255, 255), width=4)
        put(fr, bar, cx, cy)
    else:
        put(fr, BTN, cx, cy, sc)
    # riak putih bila ditekan
    if 0.85 < lt < 1.5:
        k = (lt - 0.85) / 0.65
        r = int(40 + 120 * k)
        ring = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((4, 4, 2 * r + 4, 2 * r + 4), outline=(255, 255, 255, int(220 * (1 - k))), width=6)
        put(fr, ring, cx + 70, cy + 6)
    # tangan masuk dari bawah kanan, tekan, keluar sedikit
    if lt > 0.35:
        hk = ease_out((lt - 0.35) / 0.4)
        hx = cx + 90 + (1 - hk) * 160
        hy = cy + 70 + (1 - hk) * 200 + 18 * press
        if lt > 1.6:
            hy += ease_out((lt - 1.6) / 0.4) * 40
        put(fr, HAND, hx, hy, 1.0, min(1, (lt - 0.35) / 0.2) * (1 - min(1, max(0, lt - 2.0) / 0.3)), -12)


def overlay(fr, t, seg, lt):
    # lencana LIVE sentiasa (CTA sepanjang video, bukan di hujung sahaja)
    pulse = 1 + 0.06 * math.sin(t * 6)
    put(fr, LIVE_BADGE, 110, 205, pulse)
    mini_products(fr, t)
    put(fr, BADGE_TXT, 110 + LIVE_BADGE.width / 2 + 10 + BADGE_TXT.width / 2, 207)

    if seg == 0:
        w = wipe(LABEL, (lt - 0.1) / 0.45)
        if w is not None:
            put(fr, w, max(40 + LABEL.width / 2, 330), 1330)
        for im, x, y, d in ((FL1, 690, 330, 0.55), (FL2, 250, 400, 1.15)):
            k = (lt - d) / 0.35
            if k > 0:
                put(fr, im, x, y + 8 * math.sin(lt * 3 + d), 0.6 + 0.4 * ease_back(k), min(1, k * 2), -4)
    elif seg == 1:
        out = min(1, (SEGS[1][2] - lt) / 0.2)
        k1 = (lt - 0.05) / 0.3
        if k1 > 0:
            put(fr, S2_A, W / 2, 300 - (1 - ease_out(k1)) * 40, 1, min(1, k1 * 2) * out)
        k2 = (lt - 0.35) / 0.35
        if k2 > 0:
            put(fr, S2_B, W / 2, 420, 1.6 - 0.6 * ease_back(k2) if k2 < 1 else 1 + 0.03 * math.sin(lt * 6),
                min(1, k2 * 3) * out, -3)
        k3 = (lt - 0.9) / 0.3
        if k3 > 0:
            put(fr, S2_C, W / 2, 535 + (1 - ease_out(k3)) * 30, 1, min(1, k3 * 2) * out)
    elif seg == 2:
        half = 3.0
        if lt < half:
            out = min(1, (half - lt) / 0.2)
            for im, y, d, big in ((S3_A, 300, 0.1, False), (S3_B, 405, 0.35, True), (S3_C, 505, 0.85, False)):
                k = (lt - d) / 0.35
                if k > 0:
                    sc = (1.7 - 0.7 * ease_back(k)) if big else 1
                    put(fr, im, W / 2, y - (0 if big else (1 - ease_out(k)) * 30), sc, min(1, k * 2.5) * out)
        else:
            l2 = lt - half
            for im, y, d, big in ((S3_D, 300, 0.05, False), (S3_E, 420, 0.3, True)):
                k = (l2 - d) / 0.35
                if k > 0:
                    sc = (1.7 - 0.7 * ease_back(k)) if big else 1 + (0.03 * math.sin(l2 * 6) if big else 0)
                    put(fr, im, W / 2, y, sc, min(1, k * 2.5))
            live_button(fr, half + 0.9, lt, W / 2, 1300)
    elif seg == 3:
        k = (lt - 0.3) / 0.4
        if k > 0:
            put(fr, S4_FL, W / 2, 330 + 8 * math.sin(lt * 3), 0.6 + 0.4 * ease_back(k), min(1, k * 2), -3)
        live_button(fr, 0.6, lt, 400, 1335)
        k2 = (lt - 1.5) / 0.4
        if k2 > 0:
            put(fr, S4_SUB, W / 2, 1405, 1, min(1, k2 * 2))


def frames(path, start, dur):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", f"{FD}/{path}", "-t", str(dur),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield b
    p.wait()


ONLY = os.environ.get("ONLY")  # ujian: senarai masa dipisah koma -> png
enc = None
if not ONLY:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                           "-map", "0:v", "-map", "1:a", "-shortest",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
want = [float(x) for x in ONLY.split(",")] if ONLY else None
n = 0
for si, (path, st, dur) in enumerate(SEGS):
    nf = int(round(dur * FPS))
    for i, buf in enumerate(frames(path, st, dur + 0.1)):
        if i >= nf:
            break
        t = n / FPS
        lt = i / FPS
        n += 1
        if want and not any(abs(t - w) < 0.5 / FPS for w in want):
            continue
        fr = Image.frombuffer("RGB", (W, H), buf)
        # punch-in sedikit di awal setiap segmen (lebih dinamik)
        z = 1 + 0.06 * (1 - ease_out(lt / 0.35))
        if z > 1.001:
            fr = fr.resize((int(W * z), int(H * z)), Image.BICUBIC)
            ox, oy = (fr.width - W) // 2, (fr.height - H) // 2
            fr = fr.crop((ox, oy, ox + W, oy + H))
        fr = fr.convert("RGBA")
        overlay(fr, t, si, lt)
        if want:
            fr.convert("RGB").save(f"{OUT}_{t:.2f}.png")
        else:
            enc.stdin.write(fr.convert("RGB").tobytes())
if enc:
    enc.stdin.close()
    enc.wait()
print("frames", n, "dur", round(n / FPS, 2))
