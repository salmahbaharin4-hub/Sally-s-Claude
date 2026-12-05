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


H_A = fit(red_stroke(HK[0], 66), 860)
H_B = fit(red_stroke(HK[1], 170), 880)
H_C = fit(float_white(HK[2], 46), 860)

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


def ben_card(i, s):
    a, b = wrap2(s)
    la = red_stroke(a, 62)
    lb = red_stroke(b, 62)
    num = pill(f"{i + 1}/5", 30, padx=20)
    sp = emoji("✨", 64)
    w = max(la.width, lb.width) + 20
    im = Image.new("RGBA", (max(w, 600), num.height + la.height + lb.height + 10), (0, 0, 0, 0))
    im.alpha_composite(num, ((im.width - num.width) // 2, 0))
    im.alpha_composite(sp, ((im.width - num.width) // 2 - sp.width - 10, max(0, (num.height - sp.height) // 2)))
    y = num.height + 2
    for l in (la, lb):
        im.alpha_composite(l, ((im.width - l.width) // 2, y))
        y += l.height - 18
    return fit(im, 900)


BCARDS = [ben_card(i, s) for i, s in enumerate(BEN)]
TITLE_P = fit(red_stroke("5 KELEBIHAN TONER", 64), 860)
TONER_N = fit(float_white("Concentrated Brightening Toner", 40), 860)
SAIZ = fit(float_white("Ada 2 saiz: 50ml & 100ml", 32), 860)
LIVE_BADGE = soft_shadow(pill("LIVE", 34, dot=True, padx=22), blur=6, op=0.5, off=(0, 3))
BADGE_TXT = float_white("Kak Sally", 34)
SPRAY = fit(float_white("Spray terus ke muka ✨", 48), 860) if False else fit(float_white("Spray terus ke muka!", 50), 860)
S4_A = red_stroke("HARGA LAGI JIMAT", 50)
S4_B = red_stroke("DALAM LIVE!", 120)
S5_FL = float_white("Jumpa dalam LIVE!", 56)
S5_SUB = float_white("Tekan gambar profil Kak Sally bila nampak LIVE", 30)
# butang & tangan dari live-gabung
g["BTN"] = soft_shadow(pill("JOM MASUK LIVE SEKARANG", 40, h=96, padx=46), blur=10, op=0.5, off=(0, 6))
g["HAND"] = soft_shadow(emoji("👆", 120), blur=5, op=0.5, off=(0, 4))
_full = open(LG).read()
exec(compile(_full[_full.index("def live_button"):_full.index("def overlay")], "lg_btn", "exec"), g)
live_button = g["live_button"]


def overlay(fr, t, seg, lt):
    put(fr, LIVE_BADGE, 110, 205, 1 + 0.06 * math.sin(t * 6))
    put(fr, BADGE_TXT, 110 + LIVE_BADGE.width / 2 + 10 + BADGE_TXT.width / 2, 207)
    dur = SEGS[seg][2]
    if seg == 0:
        out = min(1, (dur - lt) / 0.2)
        k1 = (lt - 0.1) / 0.3
        if k1 > 0:
            put(fr, H_A, W / 2, 1150 - (1 - ease_out(k1)) * 40, 1, min(1, k1 * 2) * out)
        k2 = (lt - 0.4) / 0.35
        if k2 > 0:
            sc = 1.6 - 0.6 * ease_back(k2) if k2 < 1 else 1 + 0.03 * math.sin(lt * 6)
            put(fr, H_B, W / 2, 1290, sc, min(1, k2 * 3) * out, -3)
        k3 = (lt - 1.0) / 0.3
        if k3 > 0:
            put(fr, H_C, W / 2, 1420 + 6 * math.sin(lt * 3), 1, min(1, k3 * 2) * out)
    elif 1 <= seg <= 3:
        pt = t - STARTS[1]               # masa dalam bahagian produk (8s)
        pd = STARTS[4] - STARTS[1]
        k = pt / 0.35
        put(fr, TITLE_P, W / 2, 300 - (1 - ease_out(k)) * 30, 1, min(1, k * 2) * min(1, (pd - pt) / 0.2))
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
            for im, y, d, big in ((S4_A, 1120, 0.05, False), (S4_B, 1230, 0.3, True)):
                kk = (l2 - d) / 0.35
                if kk > 0:
                    sc = (1.7 - 0.7 * ease_back(kk)) if big else 1
                    put(fr, im, W / 2, y, sc, min(1, kk * 2.5) * min(1, (dur - lt) / 0.15))
            live_button(fr, 3.2, lt, W / 2, 1400)
    elif seg == 5:
        k = (lt - 0.2) / 0.4
        if k > 0:
            put(fr, S5_FL, W / 2, 1210 + 8 * math.sin(lt * 3), 0.6 + 0.4 * ease_back(k), min(1, k * 2), -3)
        live_button(fr, 0.4, lt, 400, 1335)
        k2 = (lt - 1.2) / 0.4
        if k2 > 0:
            put(fr, S5_SUB, W / 2, 1410, 1, min(1, k2 * 2))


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
print("frames", n, "dur", round(n / FPS, 2))
