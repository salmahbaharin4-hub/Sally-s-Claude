"""Video Toner (Concentrated Brightening Toner): selfie Kak Sally (hook) -> produk dari
video 2 (5 kelebihan toner, slide satu-satu) -> Kak Sally spray -> CTA LIVE. Senyap.
Gaya sama dengan tools/live-gabung/render.py (yang Kak Sally dah suka).

Input = footage dari tools/live-gabung/prep.py:
  p1.mp4  (selfie v1 0-13s, flip + watermark dibuang + enhance)
  p2a/p2b/p2c.mp4 (video produk 0.3-3.3s, 10.6-12.6s, 33.2-36.2s)
Guna: python3 render.py <dir_footage> <output.mp4>   (ONLY=t1,t2 -> png ujian)
Env HOOK=1..5 pilih tajuk utama.
"""
import math
import os
import subprocess
import sys

from PIL import Image

LG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "live-gabung", "render.py")
_src = open(LG).read()
_src = _src[:_src.index("# ---------- aset ----------")]
g = {"__file__": LG, "__name__": "lg"}
exec(compile(_src, "lg_parts", "exec"), g)
globals().update({k: v for k, v in g.items() if not k.startswith("__")})

FD, OUT = sys.argv[1], sys.argv[2]
SEGS = [("p1.mp4", 0.0, 3.0),    # 0 hook: muka + toner
        ("p2a.mp4", 0.0, 3.0),   # 1 produk
        ("p2b.mp4", 0.0, 2.0),   # 2 tekstur di tangan
        ("p2c.mp4", 0.0, 3.0),   # 3 produk
        ("p1.mp4", 4.7, 5.3),    # 4 spray
        ("p1.mp4", 10.3, 2.7)]   # 5 CTA LIVE
STARTS = [0]
for s in SEGS:
    STARTS.append(STARTS[-1] + s[2])
TOTAL = STARTS[-1]

HOOKS = {
    "0": ("5 KELEBIHAN", "TONER", "Dalam Rutin Skincare"),   # tajuk dari Kak Sally
    "1": ("JANGAN SKIP", "TONER!", "Langkah wajib sebelum serum & pelembap"),
    "2": ("SPRAY SEKALI,", "TERUS SEGAR!", "Rahsia kulit segar Kak Sally"),
    "3": ("KULIT RASA KERING?", "CUBA NI!", "Toner yang Kak Sally pakai hari-hari"),
    "4": ("SEBELUM SERUM,", "TONER DULU!", "Kulit lebih sedia, lebih lembut"),
    "5": ("RAHSIA KULIT", "LEMBUT!", "Spray toner ni dulu"),
}
HK = HOOKS[os.environ.get("HOOK", "0")]


def fit(im, maxw):
    return im if im.width <= maxw else im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)


import numpy as np
from PIL import ImageDraw, ImageFilter

YEL = (255, 221, 0)
BLK = (12, 8, 4)


def grad_text(txt, size, stops, stroke=None, font="poppins-latin-900-normal"):
    """Teks isi gradien menegak + garis hitam tebal + bayang (gaya gold-hitam)."""
    f = F(font, size)
    sw = stroke if stroke is not None else max(3, size // 10)
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    w, h = r - l + 10, b - t + 10
    m_fill = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m_fill).text((5 - l, 5 - t), txt, font=f, fill=255)
    m_all = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m_all).text((5 - l, 5 - t), txt, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    ys = np.linspace(0, 1, h)
    xs = np.array([p for p, _ in stops])
    col = np.stack([np.interp(ys, xs, [c[i] for _, c in stops]) for i in range(3)], 1)
    fill = np.repeat(col[:, None, :], w, 1).astype(np.uint8)
    im = Image.new("RGBA", (w, h), BLK + (0,))
    im.putalpha(m_all)
    fl = Image.fromarray(fill, "RGB").convert("RGBA")
    fl.putalpha(m_fill)
    im.alpha_composite(fl)
    return soft_shadow(im, blur=9, op=0.55, off=(0, 6))


GOLD = [(0, (255, 244, 190)), (0.45, (240, 196, 80)), (0.55, (204, 148, 36)), (1, (255, 220, 120))]
YELL = [(0, (255, 240, 120)), (1, (255, 206, 0))]
gold = lambda t, s: grad_text(t, s, GOLD)  # noqa: E731
yellow = lambda t, s: grad_text(t, s, YELL)  # noqa: E731

H_A = fit(yellow(HK[0] + " " + HK[1], 84), 880)
H_C = fit(float_white(HK[2], 44), 860)

BEN = ["Membantu menyegarkan kulit",
       "Membantu mengekalkan hidrasi",
       "Menyediakan kulit untuk serum dan pelembap",
       "Membantu kulit terasa lebih lembut",
       "Menyokong rutin penjagaan skin barrier"]


def wrap2(s):
    w = s.split()
    best = None
    for i in range(1, len(w)):
        a, b = " ".join(w[:i]), " ".join(w[i:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a, b)
    return best[1], best[2]


def num_pill(txt):
    f = F("poppins-latin-900-normal", 30)
    t = text_img(txt, f, (255, 226, 130))
    h = t.height + 22
    w = t.width + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=BLK + (235,), outline=(232, 186, 70, 255), width=3)
    im.alpha_composite(t, (20, (h - t.height) // 2))
    return im


def ben_card(i, s):
    a, b = wrap2(s)
    la, lb = gold(a, 62), gold(b, 62)
    num = num_pill(f"{i + 1}/5")
    sp = emoji("✨", 64)
    w = max(la.width, lb.width) + 20
    im = Image.new("RGBA", (max(w, 600), num.height + la.height + lb.height + 10), (0, 0, 0, 0))
    im.alpha_composite(num, ((im.width - num.width) // 2, 0))
    im.alpha_composite(sp, ((im.width - num.width) // 2 - sp.width - 10, max(0, (num.height - sp.height) // 2)))
    y = num.height + 2
    for l in (la, lb):
        im.alpha_composite(l, ((im.width - l.width) // 2, y))
        y += l.height - 22
    return fit(im, 900)


BCARDS = [ben_card(i, s) for i, s in enumerate(BEN)]
TITLE_P = H_A
TONER_N = fit(float_white("Concentrated Brightening Toner", 40), 860)
SAIZ = fit(float_white("Ada 2 saiz: 50ml & 100ml", 32), 860)
LIVE_BADGE = soft_shadow(pill("LIVE", 34, dot=True, padx=22), blur=6, op=0.5, off=(0, 3))
BADGE_TXT = float_white("Kak Sally", 34)
SPRAY = fit(float_white("Spray terus ke muka!", 50), 860)
S4_A = yellow("NAK CUBA?", 56)
S4_B = fit(gold("TEKAN BEG KUNING!", 96), 880)
S5_FL = float_white("Jom checkout sekarang!", 52)
S5_SUB = float_white("Klik beg kuning di bawah & checkout terus", 30)


def ybutton(txt, size=40, h=96, padx=46):
    f = F("poppins-latin-900-normal", size)
    t = text_img(txt, f, BLK)
    cart = emoji("🛒", 58)
    w = t.width + 2 * padx + cart.width + 14
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 214, 0, 255), outline=BLK + (255,), width=5)
    im.alpha_composite(cart, (padx - 6, (h - cart.height) // 2))
    im.alpha_composite(t, (padx + cart.width + 8, (h - t.height) // 2))
    return soft_shadow(im, blur=10, op=0.5, off=(0, 6))


BTN_Y = ybutton("TEKAN BEG KUNING")
HAND_DL = soft_shadow(emoji("👇", 110), blur=5, op=0.5, off=(0, 4))


def bag_button(fr, t0, t, cx, cy):
    """Butang kuning "TEKAN BEG KUNING" + tangan tunjuk ke bawah kiri (beg kuning TikTok)."""
    lt = t - t0
    if lt < 0:
        return
    k = ease_back(lt / 0.4)
    breathe = 1 + 0.035 * math.sin(lt * 6) if lt > 0.5 else 1
    put(fr, BTN_Y, cx, cy, (0.4 + 0.6 * k) * breathe, min(1, lt / 0.15))
    if lt > 0.4:
        hk = ease_out((lt - 0.4) / 0.35)
        bob = 14 * abs(math.sin(lt * 4))
        put(fr, HAND_DL, 110 - (1 - hk) * 60, cy + 120 + bob, 1, min(1, (lt - 0.4) / 0.2), 25)


# ---------- muka cerah + bibir merah sikit (selfie sahaja) ----------
import cv2  # noqa: E402
import mediapipe as mp  # noqa: E402
from mediapipe.tasks.python import BaseOptions, vision  # noqa: E402

FACE_MODEL = os.environ.get("FACE_MODEL", "/tmp/claude-0/s/675308266107/scratchpad/models/face_landmarker.task")
LMK = vision.FaceLandmarker.create_from_options(
    vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=1))
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
        150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LIP_O = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
LIP_I = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
_last = {"pts": None, "age": 99}
# sisa logo TikTok (fasa kiri-atas, selepas flip jadi kanan): inpaint semula pada resolusi penuh
_ma = cv2.imread(os.path.join(os.path.dirname(LG), "ma.png"), 0)[:, ::-1]
MA_BIG = cv2.dilate(cv2.resize(_ma, (W, H), interpolation=cv2.INTER_NEAREST), np.ones((15, 15), np.uint8))


_REF = None
_FM = None


def patch_wall(arr):
    """Ganti kawasan logo dengan dinding batu bersih dari bingkai kemudian (dinding statik)."""
    global _REF, _FM
    if _REF is None:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", "4.0", "-i", f"{FD}/p1.mp4", "-frames:v", "1",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        _REF = np.frombuffer(p, np.uint8).reshape(H, W, 3).astype(np.float32)
        _FM = cv2.GaussianBlur(MA_BIG.astype(np.float32) / 255, (0, 0), 6)
        _FM = np.clip(_FM * 1.6, 0, 1)[..., None]
    ys, xs = np.nonzero(MA_BIG)
    y0, y1, x0, x1 = max(0, ys.min() - 200), min(H, ys.max() + 200), max(0, xs.min() - 150), W
    a = cv2.cvtColor(arr[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(_REF[y0:y1, x0:x1].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    (dx, dy), _ = cv2.phaseCorrelate(b, a)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    ref = cv2.warpAffine(_REF, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    # padankan kecerahan
    m = MA_BIG > 0
    ref = ref * (arr[m].mean(0) + 1) / (ref[m].mean(0) + 1)
    out = arr.astype(np.float32) * (1 - _FM) + ref * _FM
    return np.clip(out, 0, 255).astype(np.uint8)


def beauty(rgb):
    """Muka: cerah sikit (bukan pucat) + kulit lembut; bibir: merah sikit."""
    r = LMK.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    if r.face_landmarks:
        pts = np.array([[p.x * W, p.y * H] for p in r.face_landmarks[0]], np.float32)
        if _last["pts"] is not None and _last["age"] < 3:
            pts = 0.5 * pts + 0.5 * _last["pts"]   # kurangkan gegar
        _last.update(pts=pts, age=0)
    else:
        _last["age"] += 1
        if _last["pts"] is None or _last["age"] > 6:
            return rgb
        pts = _last["pts"]
    face = np.zeros((H, W), np.uint8)
    cv2.fillPoly(face, [pts[OVAL].astype(np.int32)], 255)
    lips = np.zeros((H, W), np.uint8)
    cv2.fillPoly(lips, [pts[LIP_O].astype(np.int32)], 255)
    cv2.fillPoly(lips, [pts[LIP_I].astype(np.int32)], 0)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    skin = ((hsv[..., 0] < 25) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 25) & (hsv[..., 2] > 60)
    fm = cv2.GaussianBlur((face > 0).astype(np.float32) * (0.35 + 0.65 * skin), (0, 0), 14)
    fm = np.clip(fm, 0, 1)[..., None]
    img = rgb.astype(np.float32) / 255
    lift = 1 - (1 - img) ** 1.22                      # cerahkan midtone
    warm = lift * np.array([1.015, 1.0, 0.985], np.float32)
    smooth = cv2.bilateralFilter((np.clip(warm, 0, 1) * 255).astype(np.uint8), 9, 28, 9).astype(np.float32) / 255
    fx = 0.7 * warm + 0.3 * smooth
    out = img * (1 - 0.8 * fm) + fx * 0.8 * fm
    lm = cv2.GaussianBlur(lips.astype(np.float32) / 255, (0, 0), 3)[..., None]
    o8 = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    lh = cv2.cvtColor(o8, cv2.COLOR_RGB2HSV).astype(np.float32)
    hh = lh[..., 0]
    hh = np.where(hh > 90, hh - 180, hh)               # hue sekitar merah
    lh[..., 0] = np.mod(hh * 0.6 + (-3) * 0.4, 180)   # tarik ke merah ros
    lh[..., 1] = np.clip(lh[..., 1] * 1.28 + 10, 0, 255)
    lh[..., 2] = np.clip(lh[..., 2] * 0.97, 0, 255)
    red = cv2.cvtColor(lh.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    out = out * (1 - 0.6 * lm) + red * 0.6 * lm
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


HERE2 = os.path.dirname(os.path.abspath(__file__))
LOGOS = [soft_shadow(Image.open(f"{HERE2}/logo_{n}.png").convert("RGBA").resize((84, 84), Image.LANCZOS),
                     blur=5, op=0.45, off=(0, 3)) for n in ("halal", "dermatologist", "uthm")]


def logos(fr, t):
    """3 logo kecil terapung di tepi kanan (Halal, Dermatologist Tested, Clinically Tested UTHM)."""
    for i, im in enumerate(LOGOS):
        k = (t - 0.4 - 0.15 * i) / 0.35
        if k > 0:
            put(fr, im, W - 62, 545 + i * 98 + 4 * math.sin(t * 2.2 + i), 0.5 + 0.5 * ease_back(k), min(1, k * 2))


def overlay(fr, t, seg, lt):
    logos(fr, t)
    put(fr, LIVE_BADGE, 110, 205, 1 + 0.06 * math.sin(t * 6))
    put(fr, BADGE_TXT, 110 + LIVE_BADGE.width / 2 + 10 + BADGE_TXT.width / 2, 207)
    dur = SEGS[seg][2]
    if seg == 0:
        out = min(1, (dur - lt) / 0.2)
        k1 = (lt - 0.1) / 0.35
        if k1 > 0:
            sc = 1.5 - 0.5 * ease_back(k1) if k1 < 1 else 1 + 0.025 * math.sin(lt * 6)
            put(fr, H_A, W / 2, 310, sc, min(1, k1 * 3))
        k3 = (lt - 0.7) / 0.3
        if k3 > 0:
            put(fr, H_C, W / 2, 395 + 5 * math.sin(lt * 3), 1, min(1, k3 * 2) * out)
    elif 1 <= seg <= 3:
        pt = t - STARTS[1]               # masa dalam bahagian produk (8s)
        pd = STARTS[4] - STARTS[1]
        k = pt / 0.35
        put(fr, TITLE_P, W / 2, 310, 1 + 0.025 * math.sin(t * 6), min(1, (pd - pt) / 0.2))
        put(fr, TONER_N, W / 2, 390, 1, min(1, max(0, pt - 0.3) * 3) * min(1, (pd - pt) / 0.2))
        put(fr, SAIZ, W / 2, 445, 1, min(1, max(0, pt - 0.6) * 3) * min(1, (pd - pt) / 0.2))
        step = pd / 5
        i = min(4, int(pt / step))
        l = pt - i * step
        cin = ease_out(l / 0.35)
        x = W / 2 + (1 - cin) * W
        if l > step - 0.3 and i < 4:
            x -= ease_out((l - (step - 0.3)) / 0.3) * W
        a = 1 if i < 4 else min(1, (pd - pt) / 0.2)
        put(fr, BCARDS[i], x, 1300 + 5 * math.sin(pt * 3), 1, a)
    elif seg == 4:
        k = (lt - 0.2) / 0.35
        if k > 0 and lt < 2.4:
            put(fr, SPRAY, W / 2, 1250 + 6 * math.sin(lt * 3), 0.6 + 0.4 * ease_back(k), min(1, k * 2) * min(1, (2.4 - lt) / 0.2), -3)
        if lt > 2.5:
            l2 = lt - 2.5
            for im, y, d, big in ((S4_A, 1130, 0.05, False), (S4_B, 1240, 0.3, True)):
                kk = (l2 - d) / 0.35
                if kk > 0:
                    sc = (1.7 - 0.7 * ease_back(kk)) if big else 1
                    put(fr, im, W / 2, y, sc, min(1, kk * 2.5) * min(1, (dur - lt) / 0.15))
            bag_button(fr, 3.1, lt, W / 2, 1390)
    elif seg == 5:
        k = (lt - 0.2) / 0.4
        if k > 0:
            put(fr, S5_FL, W / 2, 1210 + 8 * math.sin(lt * 3), 0.6 + 0.4 * ease_back(k), min(1, k * 2), -3)
        bag_button(fr, 0.4, lt, W / 2, 1335)
        k2 = (lt - 1.2) / 0.4
        if k2 > 0:
            put(fr, S5_SUB, W / 2, 1420, 1, min(1, k2 * 2))


def frames(path, start, dur):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", f"{FD}/{path}", "-t", str(dur),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield b
    p.wait()


ONLY = os.environ.get("ONLY")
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
        t, lt = n / FPS, i / FPS
        n += 1
        if want and not any(abs(t - w) < 0.5 / FPS for w in want):
            continue
        if path == "p1.mp4":
            arr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            if st + lt < 102 / 30:
                arr = patch_wall(arr)
            fr = Image.fromarray(beauty(arr))
        else:
            fr = Image.frombuffer("RGB", (W, H), buf)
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
print("frames", n, "dur", round(n / FPS, 2), flush=True)
os._exit(0)  # elak ralat tutup mediapipe
