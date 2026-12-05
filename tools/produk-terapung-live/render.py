"""Masukkan produk CHARMS terapung (tanpa latar) selepas sticker Year End Sale.

Video asal: sticker "YEAR END SALES 12.12" 0-2.8s, banner Year End Sale 3.6-6.0s,
"Masuk Live" dari ~11.8s. Produk terapung diletak di ruang atas yang kosong 6.0-11.7s.
Output 2x (928x1696) supaya produk lebih tajam. Audio asal dikekalkan.

Guna: python3 render.py <video_asal.mp4> <cut_dir> <output.mp4>
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC, CUT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 928, 1696, 30
T_IN, T_OUT = 6.0, 11.7  # selepas banner tamat, sebelum "Masuk Live"


def load(name, h):
    im = Image.open(f"{CUT}/{name}").convert("RGBA")
    bb = im.getchannel("A").getbbox()
    im = im.crop(bb)
    w = round(im.width * h / im.height)
    return im.resize((w, h), Image.LANCZOS)


def glow(im, pad=40):
    """Cahaya emas lembut di belakang produk (tiada kotak latar)."""
    a = im.getchannel("A")
    big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    big.paste(a, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(18))
    g = Image.new("RGBA", big.size, (255, 214, 120, 0))
    g.putalpha(big.point(lambda v: int(v * 0.55)))
    g.alpha_composite(im, (pad, pad))
    return g


# (fail, tinggi px, pusat-x, pusat-y, masa mula relatif)
ITEMS = [
    ("P_hydra.png", 150, 175, 255, 0.00),
    ("P_serum.png", 270, 464, 175, 0.30),
    ("P_ans.png", 150, 753, 255, 0.60),
]
SPR = [(glow(load(f, h)), cx, cy, d) for f, h, cx, cy, d in ITEMS]


def ease_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def sparkle(frame, cx, cy, r, alpha):
    s = int(r * 2.2) + 4
    lay = Image.new("L", (s, s), 0)
    arr = np.zeros((s, s), np.float32)
    yy, xx = np.mgrid[0:s, 0:s] - s / 2
    arr += np.clip(1 - np.abs(xx) / r, 0, 1) * np.exp(-(yy / (r * 0.12)) ** 2)
    arr += np.clip(1 - np.abs(yy) / r, 0, 1) * np.exp(-(xx / (r * 0.12)) ** 2)
    arr = np.clip(arr * alpha * 255, 0, 255).astype(np.uint8)
    lay = Image.fromarray(arr)
    star = Image.new("RGBA", (s, s), (255, 240, 190, 0))
    star.putalpha(lay)
    frame.alpha_composite(star, (int(cx - s / 2), int(cy - s / 2)))


SPARKS = [(90, 150, 0.0), (330, 70, 1.1), (610, 60, 0.5), (850, 160, 1.6), (470, 380, 2.2)]

dec = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
     "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC,
     "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
     "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = n / FPS
    n += 1
    if T_IN <= t <= T_OUT:
        fr = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
        out_k = min(1.0, (T_OUT - t) / 0.3)  # pudar keluar
        for spr, cx, cy, d in SPR:
            lt = t - T_IN - d
            if lt <= 0:
                continue
            k = min(1.0, lt / 0.45)
            sc = max(0.05, ease_back(k)) * (0.92 + 0.08 * out_k)
            bob = 9 * math.sin(2 * math.pi * (lt / 2.2) + d * 3)
            rot = 3 * math.sin(2 * math.pi * (lt / 3.0) + d * 5)
            im = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
            a = min(1.0, lt / 0.2) * out_k
            if a < 1:
                im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            fr.alpha_composite(im, (int(cx - im.width / 2), int(cy + bob - im.height / 2)))
        for sx, sy, ph in SPARKS:
            v = math.sin(2 * math.pi * ((t - T_IN) / 1.4) + ph * 2)
            if v > 0 and t - T_IN > 0.5:
                sparkle(fr, sx, sy, 22, v * out_k)
        buf = fr.convert("RGB").tobytes()
    enc.stdin.write(buf)

enc.stdin.close()
enc.wait()
dec.wait()
print("frames", n)
