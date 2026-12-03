import cv2, numpy as np, math, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/-home-user-Sally-s-Claude/05d112d6-d78e-5149-8bdf-64ddc77cb22c/scratchpad/'
SRC = '/root/.claude/uploads/05d112d6-d78e-5149-8bdf-64ddc77cb22c/55f96cdb-document_6089260901188249617.mp4'
OUT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
W, H, FPS = 720, 1280, 30
F = S + 'fonts/'
CIN9 = F + 'cinzel-latin-900-normal.ttf'
CIN7 = F + 'cinzel-latin-700-normal.ttf'
MON8 = F + 'montserrat-latin-800-normal.ttf'
MON6 = F + 'montserrat-latin-600-normal.ttf'
MONI = F + 'montserrat-latin-700-italic.ttf'
GV = F + 'great-vibes-latin-400-normal.ttf'

# ---------------- source frames (VFR) + watermark removal ----------------
cap = cv2.VideoCapture(SRC)
frames, times = [], []
while True:
    ok, f = cap.read()
    if not ok: break
    times.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0)
    frames.append(f)
times = np.array(times)
SRC_DUR = 14.93

def clean_wm(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    boxes = [(2, 372, 104, 462), (372, 632, 464, 716)]
    mask = np.zeros(g.shape, np.uint8)
    for (x0, y0, x1, y1) in boxes:
        if (g[y0:y1, x0:x1] > 235).sum() < 60: continue
        sub = f[y0:y1, x0:x1].astype(int)
        b, gg, r = sub[..., 0], sub[..., 1], sub[..., 2]
        white = (g[y0:y1, x0:x1] > 185) & (hsv[y0:y1, x0:x1, 1] < 70)
        cyan = (gg > 150) & (b > 150) & (r < 140)
        red = (r > 170) & (gg < 110) & (b > 70)
        m = (white | cyan | red).astype(np.uint8)
        mask[y0:y1, x0:x1] = m
    if mask.sum() == 0: return f
    mask = cv2.dilate(mask * 255, np.ones((5, 5), np.uint8), iterations=2)
    return cv2.inpaint(f, mask, 6, cv2.INPAINT_TELEA)

frames = [clean_wm(f) for f in frames]

def src_frame(t):
    i = int(np.searchsorted(times, t, side='right') - 1)
    return frames[max(0, min(i, len(frames) - 1))]

def grade(f, zoom=1.0):
    h, w = f.shape[:2]
    if zoom != 1.0:
        cw, ch = w / zoom, h / zoom
        cx, cy = w / 2, h * 0.45
        x0, y0 = int(cx - cw / 2), int(max(0, cy - ch / 2))
        f = f[y0:int(y0 + ch), x0:int(x0 + cw)]
    f = cv2.resize(f, (W, int(round(W * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_CUBIC)
    oy = (f.shape[0] - H) // 2
    f = f[oy:oy + H]
    x = f.astype(np.float32) / 255.0
    x = np.clip(x * 1.04 + 0.025, 0, 1)
    bl = cv2.GaussianBlur(x, (0, 0), 14)
    x = 1 - (1 - x) * (1 - 0.20 * bl)           # soft glow
    x[..., 2] = np.clip(x[..., 2] * 1.02, 0, 1)  # tiny warmth
    return x

# festive maroon gradients top/bottom for readable gold text
yy = np.linspace(0, 1, H)[:, None]
top = np.clip((0.30 - yy) / 0.30, 0, 1) ** 1.3 * 0.62
bot = np.clip((yy - 0.70) / 0.30, 0, 1) ** 1.4 * 0.55
VIG = (top + bot)[..., None]
MAROON = np.array([0.10, 0.05, 0.28])[None, None, :]  # BGR

# ---------------- text helpers ----------------
GOLD = [(255, 247, 200), (247, 214, 120), (214, 160, 52), (160, 104, 24)]
BROWN = (52, 24, 10)

def grad_fill(size, stops):
    w, h = size
    arr = np.zeros((h, w, 3), np.float32)
    ys = np.linspace(0, 1, h)
    n = len(stops) - 1
    for i, y in enumerate(ys):
        k = min(int(y * n), n - 1); u = y * n - k
        c = np.array(stops[k]) * (1 - u) + np.array(stops[k + 1]) * u
        arr[i] = c
    return Image.fromarray(arr.astype(np.uint8))

def text_img(txt, font, size, stops=GOLD, stroke=5, stroke_col=BROWN, shadow=True, spacing=0):
    fnt = ImageFont.truetype(font, size)
    l, t, r, b = fnt.getbbox(txt, stroke_width=stroke)
    pad = 16
    w, h = r - l + pad * 2, b - t + pad * 2
    m = Image.new('L', (w, h), 0); ms = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=fnt, fill=255)
    ImageDraw.Draw(ms).text((pad - l, pad - t), txt, font=fnt, fill=255, stroke_width=stroke, stroke_fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = ms.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.7))
        shl = Image.new('RGBA', (w, h), (20, 5, 5, 0)); shl.putalpha(sh)
        out.alpha_composite(shl, (0, 3))
    sl = Image.new('RGBA', (w, h), stroke_col + (255,)); sl.putalpha(ms)
    out.alpha_composite(sl)
    fill = grad_fill((w, h), stops).convert('RGBA'); fill.putalpha(m)
    out.alpha_composite(fill)
    return out

def cream(txt, font=MON8, size=26, stroke=4):
    return text_img(txt, font, size, stops=[(255, 250, 235), (255, 236, 200)], stroke=stroke)

def gold(txt, font=CIN9, size=60, stroke=5):
    return text_img(txt, font, size, stroke=stroke)

def vstack(imgs, gap=-14):
    w = max(i.width for i in imgs); h = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in imgs:
        o.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return o

def hstack(imgs, gap=6):
    h = max(i.height for i in imgs); w = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for i in imgs:
        o.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return o

# ---------------- icons ----------------
def medallion(txt, d=86):
    big = d * 3
    im = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    g = grad_fill((big, big), [(255, 240, 170), (232, 186, 80), (170, 112, 26)]).convert('RGBA')
    m = Image.new('L', (big, big), 0); ImageDraw.Draw(m).ellipse((6, 6, big - 6, big - 6), fill=255)
    rim = Image.new('RGBA', (big, big), BROWN + (255,)); rim.putalpha(m); im.alpha_composite(rim)
    m2 = Image.new('L', (big, big), 0); ImageDraw.Draw(m2).ellipse((20, 20, big - 20, big - 20), fill=255)
    g.putalpha(m2); im.alpha_composite(g)
    ring = Image.new('L', (big, big), 0); ImageDraw.Draw(ring).ellipse((36, 36, big - 36, big - 36), outline=255, width=6)
    rl = Image.new('RGBA', (big, big), (255, 250, 220, 255)); rl.putalpha(ring.point(lambda v: v * 0.6)); im.alpha_composite(rl)
    fnt = ImageFont.truetype(CIN9, int(big * 0.42))
    ImageDraw.Draw(im).text((big / 2, big / 2 + 4), txt, font=fnt, fill=BROWN, anchor='mm')
    return im.resize((d, d), Image.LANCZOS)

def gift_icon(s=70):
    big = s * 4; im = Image.new('RGBA', (big, big), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 110, big - 30, big - 20), 16, fill=(196, 28, 52), outline=BROWN, width=8)
    d.rounded_rectangle((16, 76, big - 16, 130), 12, fill=(222, 44, 66), outline=BROWN, width=8)
    d.rectangle((big / 2 - 18, 76, big / 2 + 18, big - 20), fill=(250, 206, 96))
    d.ellipse((big / 2 - 88, 20, big / 2 - 4, 84), outline=(250, 206, 96), width=18)
    d.ellipse((big / 2 + 4, 20, big / 2 + 88, 84), outline=(250, 206, 96), width=18)
    return im.resize((s, s), Image.LANCZOS)

def bag_icon(s=110):
    big = s * 4; im = Image.new('RGBA', (big, big), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc((big * .3, big * .05, big * .7, big * .5), 180, 360, fill=BROWN, width=22)
    d.rounded_rectangle((big * .12, big * .28, big * .88, big * .95), 30, fill=(255, 205, 30), outline=BROWN, width=14)
    fnt = ImageFont.truetype(MON8, int(big * .17))
    d.text((big / 2, big * .62), 'BELI', font=fnt, fill=BROWN, anchor='mm')
    return im.resize((s, s), Image.LANCZOS)

def arrow_icon(s=90):
    big = s * 4; im = Image.new('RGBA', (big, big), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(big * .85, big * .15), (big * .45, big * .55), (big * .58, big * .68), (big * .12, big * .88), (big * .32, big * .42), (big * .45, big * .55)]
    d.polygon([(big*.88,big*.2),(big*.8,big*.12),(big*.38,big*.52),(big*.3,big*.42),(big*.12,big*.88),(big*.58,big*.70),(big*.48,big*.62)], fill=(255, 210, 40), outline=BROWN, width=12)
    return im.resize((s, s), Image.LANCZOS)

def sparkle(d, x, y, r, a):
    c = (255, 240, 190, int(255 * a))
    d.polygon([(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22), (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)], fill=c)

def burst(r=120):
    big = r * 2; im = Image.new('RGBA', (big, big), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(16):
        ang = k * math.pi / 8; L = r * (0.95 if k % 2 == 0 else 0.6)
        d.line((r, r, r + math.cos(ang) * L, r + math.sin(ang) * L), fill=(255, 230, 150, 200), width=5)
    glow = Image.new('RGBA', (big, big), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((r * .5, r * .5, r * 1.5, r * 1.5), fill=(255, 236, 170, 230))
    glow = glow.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(glow)
    return im.filter(ImageFilter.GaussianBlur(1.5))

# ---------------- products ----------------
P = {k: Image.open(S + f'cut/P_{k}.png').convert('RGBA') for k in ['serum', 'ans', 'cleanser', 'compact', 'hydra5', 'hydra', 'orange', 'starglow']}

def fit(im, w=None, h=None):
    if w: return im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
    return im.resize((int(im.width * h / im.height), int(h)), Image.LANCZOS)

def with_shadow(im):
    pad = 30
    o = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = im.split()[3]
    gl = Image.new('RGBA', im.size, (255, 226, 150, 0)); gl.putalpha(a.point(lambda v: int(v * .55)))
    glb = Image.new('RGBA', o.size, (0, 0, 0, 0)); glb.alpha_composite(gl, (pad, pad)); glb = glb.filter(ImageFilter.GaussianBlur(12))
    o.alpha_composite(glb)
    o.alpha_composite(im, (pad, pad))
    return o

ANS1 = P['ans'].crop((P['ans'].width // 2, 0, P['ans'].width, P['ans'].height)); ANS1 = ANS1.crop(ANS1.getbbox())

# ---------------- animation helpers ----------------
def ease_out_back(u):
    u = max(0, min(1, u)); c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2

def ease(u):
    u = max(0, min(1, u)); return 1 - (1 - u) ** 3

def place(base, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(base, im, cx, cy, t, t0, t1=None, dur=0.35):
    if t < t0 or (t1 is not None and t > t1): return
    u = (t - t0) / dur
    sc = 0.55 + 0.45 * ease_out_back(u)
    al = min(1, u * 2.5)
    if t1 is not None and t > t1 - 0.2: al *= (t1 - t) / 0.2
    place(base, im, cx, cy, sc, al)

def floatp(base, im, cx, cy, t, t0, t1, frm='left', phase=0.0, amp=9):
    if t < t0 or t > t1: return
    u = ease_out_back((t - t0) / 0.55)
    dx = {'left': -460, 'right': 460, 'bottom': 0}[frm] * (1 - u)
    dy = (500 * (1 - u) if frm == 'bottom' else 0) + math.sin((t + phase) * 2 * math.pi * 0.55) * amp
    rot = math.sin((t + phase) * 2 * math.pi * 0.4) * 2.2
    al = min(1, (t - t0) / 0.2)
    if t > t1 - 0.22: al *= (t1 - t) / 0.22
    place(base, im, cx + dx, cy + dy, 1.0, al, rot)

# ---------------- pre-render layers ----------------
L = {}
L['hook1'] = vstack([gold('JEKPOT', CIN9, 92), gold('AKHIR TAHUN!', CIN9, 58)], gap=-22)
L['hook2'] = text_img('Charms Year End Sale', GV, 58, stops=[(255, 252, 240), (255, 230, 190)], stroke=3)
L['hook3'] = gold('DAH BERMULA!', MON8, 40, stroke=4)
L['gift1'] = cream('Dah la tengah jimat,', MON8, 36)
L['gift2'] = hstack([gift_icon(70), gold('FREE GIFT!', CIN9, 64)], gap=10)
L['gift0'] = cream('siap ada', MON8, 30)

def head(sub_top, name, sub):
    parts = [cream(sub_top, MON8, 26), gold(name, CIN9, 58 if len(name) < 15 else 46)]
    if sub: parts.append(cream(sub, MON6, 22, stroke=3))
    return vstack(parts, gap=-18)

L['h_hydra'] = head('BELI 2', 'HYDRA FRESH', 'Tinted Moisturiser  SPF50 PA++++')
L['h_ans'] = head('BELI 2', 'ADVANCE NIGHT SPA', 'Krim malam')
L['h_serum'] = head('BELI 2', 'INTELLIGENCE SERUM', None)
L['h_clean'] = head('BELI LEBIH', 'CERAMIDE HYBRID', 'Gentle Cleanser')
L['h_makeup'] = head('BELI LEBIH', 'PRODUK MAKEUP', 'Pilihan kegemaran CHARMS')
L['h_star'] = head('BELI LEBIH', 'STARGLOW', 'Fairy Face Scrub')

def free_tag(item):
    return vstack([gold('+ PERCUMA 1', MON8, 34, stroke=4), cream(item, MON6, 22, stroke=3)], gap=-14)
L['f_hydra'] = free_tag('Hydra Fresh 5gm')
L['f_ans'] = free_tag('Advance Night Spa 5gm')
L['jimat'] = gold('LAGI JIMAT!', MON8, 34, stroke=4)
L['bmsm'] = vstack([cream('BELI LEBIH,', MON8, 50, 5), gold('JIMAT LEBIH!', CIN9, 72)], gap=-16)
L['bmsm2'] = text_img('Buy more, save more', GV, 50, stops=[(255, 252, 240), (255, 230, 190)], stroke=3)
L['cta1'] = vstack([gold('NAK LAGI JIMAT?', CIN9, 56), cream('JOM CHECKOUT SEKARANG!', MON8, 32)], gap=-14)
L['cta2'] = cream('Semak baucar sebelum checkout', MON6, 24, 3)
L['cta3'] = gold('1 DISEMBER  -  SELAGI STOK ADA', MON8, 26, 3)
L['x2'] = medallion('x2'); L['x3'] = medallion('x3')
L['bag'] = bag_icon(104); L['arrow'] = arrow_icon(86)
L['burst'] = burst(110)
L['ing'] = vstack([cream('Vitamin C', MON6, 22, 3), cream('Salicylic Acid', MON6, 22, 3), cream('Apricot', MON6, 22, 3)], gap=-14)

prod = {
    'hydra': with_shadow(fit(P['hydra'], w=330)),
    'ans': with_shadow(fit(P['ans'], w=340)),
    'serum': with_shadow(fit(P['serum'], h=300)),
    'clean': with_shadow(fit(P['cleanser'], h=300)),
    'compact': with_shadow(fit(P['compact'], h=220)),
    'orange': with_shadow(fit(P['orange'], h=170)),
    'star': with_shadow(fit(P['starglow'], h=290)),
    'hydra5': with_shadow(fit(P['hydra5'], h=105)),
    'ans5': with_shadow(fit(ANS1, h=88)),
}
# group for CTA
grp_items = [('serum', 150), ('clean', 150), ('star', 140), ('hydra', 105), ('ans', 92), ('compact', 110), ('orange', 92)]
def group():
    g = Image.new('RGBA', (700, 300), (0, 0, 0, 0))
    def put(k, h, x, y):
        im = with_shadow(fit(P[{'clean': 'cleanser', 'star': 'starglow'}.get(k, k)], h=h)); g.alpha_composite(im, (int(x - im.width / 2), int(y - im.height)))
    put('serum', 165, 95, 235); put('clean', 165, 235, 235); put('compact', 120, 375, 220); put('star', 160, 560, 235)
    put('ans', 100, 120, 300); put('hydra', 112, 320, 300); put('orange', 100, 500, 300)
    return g
prod['group'] = group()


import os
VAR = int(os.environ.get('VAR', '0'))
OFF = float(os.environ.get('OFF', '0'))
ZA = float(os.environ.get('ZA', '1.0'))
FN = F
BEB = FN + 'bebas-neue-latin-400-normal.ttf'; ABR = FN + 'abril-fatface-latin-400-normal.ttf'
RIG = FN + 'righteous-latin-400-normal.ttf'; DAN = FN + 'dancing-script-latin-700-normal.ttf'; ANT = FN + 'anton-latin-400-normal.ttf'
SCRIPT = [(255, 252, 240), (255, 230, 190)]
if VAR == 1:
    L['v_a'] = text_img('Kak Sally nak bagi', DAN, 58, stops=SCRIPT, stroke=4)
    L['v_b'] = gold('FREE GIFT', ABR, 96, 6)
    L['v_c'] = gold('NI!', ABR, 80, 6)
    L['v_d'] = cream('Year End Sale CHARMS dah bermula', MON8, 24, 3)
elif VAR == 2:
    L['v_a'] = gold('BELI 2', BEB, 120, 6)
    L['v_b'] = gold('DAPAT 3?!', BEB, 120, 6)
    L['v_c'] = text_img('Betul ke ni...', DAN, 56, stops=SCRIPT, stroke=4)
    L['v_d'] = hstack([medallion('2', 78), gold('+', MON8, 56, 4), medallion('1', 78), gold('=', MON8, 56, 4), medallion('3', 96)], gap=8)
elif VAR == 3:
    L['v_a'] = gold('STOK TERHAD!', ANT, 92, 6)
    L['v_b'] = text_img('Year End Sale', GV, 64, stops=SCRIPT, stroke=3)
    L['v_c'] = cream('CHARMS DAH BERMULA', MON8, 32, 4)
    L['v_d'] = cream('1 Disember - selagi stok ada', MON6, 24, 3)
elif VAR == 4:
    L['v_a'] = gold('LAST SALE', RIG, 96, 6)
    L['v_b'] = gold('TAHUN 2026!', RIG, 80, 6)
    L['v_c'] = text_img('Jangan terlepas', DAN, 56, stops=SCRIPT, stroke=4)
    L['v_d'] = cream('CHARMS YEAR END SALE', MON8, 28, 4)
elif VAR == 7:
    L['v_a'] = text_img('Rahsia kulit glowing', DAN, 56, stops=SCRIPT, stroke=4)
    L['v_b'] = gold('INTELLIGENCE', ABR, 78, 6)
    L['v_c'] = gold('SERUM', ABR, 96, 6)
    L['v_d'] = cream('Beli 2, PERCUMA Advance Night Spa 5gm', MON8, 24, 3)

random.seed(9)
CONF = [(random.uniform(0, W), random.uniform(-400, 0), random.uniform(80, 200), random.uniform(0, 6.28), random.choice([(255, 215, 90), (255, 240, 180), (200, 30, 50), (240, 180, 60)])) for _ in range(70)]

def hook_variant(base, t):
    if VAR == 1:
        pop(base, L['v_a'], W / 2, 95, t, 0.0, 3.3)
        pop(base, L['v_b'], W / 2, 190, t, 0.3, 3.3)
        pop(base, L['v_c'], W / 2, 285, t, 0.6, 3.3)
        if 0.9 <= t <= 1.6:
            u = (t - 0.9) / 0.7; place(base, L['burst'], W / 2, 960, 0.8 + u * 1.2, 1 - u, u * 40)
        pop(base, gift_big, W / 2, 960, t, 0.9, 3.3)
        floatp(base, prod['hydra5'], 165, 960, t, 1.3, 3.3, frm='left', amp=7)
        floatp(base, prod['ans5'], 560, 960, t, 1.5, 3.3, frm='right', phase=1, amp=7)
        pop(base, L['v_d'], W / 2, 1100, t, 1.2, 3.3)
    elif VAR == 2:
        pop(base, L['v_a'], W / 2, 105, t, 0.0, 3.3)
        pop(base, L['v_b'], W / 2, 215, t, 0.35, 3.3)
        pop(base, L['v_c'], W / 2, 315, t, 0.8, 3.3)
        pop(base, L['v_d'], W / 2, 1060, t, 1.2, 3.3)
        floatp(base, prod['hydra'], W / 2, 930, t, 1.0, 3.3, frm='bottom', amp=6)
    elif VAR == 3:
        pulse = 1 + 0.05 * math.sin(t * 2 * math.pi * 2.2)
        if t >= 0.0:
            place(base, L['v_a'], W / 2, 120, pulse * min(1, 0.55 + 0.45 * ease_out_back(t / 0.35)), min(1, t * 3))
        pop(base, L['v_b'], W / 2, 235, t, 0.4, 3.3)
        pop(base, L['v_c'], W / 2, 305, t, 0.7, 3.3)
        floatp(base, prod['serum'], 190, 940, t, 1.0, 3.3, frm='left', amp=7)
        floatp(base, prod['star'], 530, 950, t, 1.25, 3.3, frm='right', phase=1, amp=7)
        pop(base, L['v_d'], W / 2, 1110, t, 1.4, 3.3)
    elif VAR == 4:
        d = ImageDraw.Draw(base)
        for (x, y0, sp, ph, c) in CONF:
            y = y0 + sp * t * 1.6
            if 0 < y < H:
                xx = x + math.sin(t * 3 + ph) * 18
                w2 = 7 * abs(math.cos(t * 5 + ph)) + 2
                d.rectangle((xx - w2, y - 5, xx + w2, y + 5), fill=c + (230,))
        pop(base, L['v_a'], W / 2, 110, t, 0.0, 3.3)
        pop(base, L['v_b'], W / 2, 215, t, 0.35, 3.3)
        pop(base, L['v_c'], W / 2, 305, t, 0.8, 3.3)
        floatp(base, prod['group'], W / 2, 980, t, 1.0, 3.3, frm='bottom', amp=6)
        pop(base, L['v_d'], W / 2, 1140, t, 1.3, 3.3)
    elif VAR == 7:
        pop(base, L['v_a'], W / 2, 90, t, 0.0, 3.3)
        pop(base, L['v_b'], W / 2, 180, t, 0.3, 3.3)
        pop(base, L['v_c'], W / 2, 280, t, 0.55, 3.3)
        floatp(base, prod['serum'], 200, 930, t, 0.9, 3.3, frm='left', amp=7)
        if 1.3 <= t <= 1.9:
            u = (t - 1.3) / 0.6; place(base, L['burst'], 530, 930, 0.6 + u, 1 - u, u * 40)
        floatp(base, prod['ans5'], 530, 940, t, 1.3, 3.3, frm='right', phase=1, amp=7)
        pop(base, L['v_d'], W / 2, 1110, t, 1.5, 3.3)

gift_big = gift_icon(210)

# ---------------- timeline ----------------
TOTAL = 29.6
SPLIT = 14.9   # end of pass A
def footage(t):
    if t < SPLIT:
        st = (t + OFF) % (SRC_DUR - 0.05)
        return grade(src_frame(st), zoom=ZA)
    u = t - SPLIT
    st = 7.0 + u
    if st > SRC_DUR - 0.05: st = 0.3 + (st - (SRC_DUR - 0.05))
    return grade(src_frame(st), zoom=1.12)

random.seed(4)
SPARK = [(random.uniform(20, 700), random.uniform(20, 1150), random.uniform(6, 15), random.uniform(0, 6.28), random.uniform(0.6, 1.4)) for _ in range(26)]

PX, PY = 205, 950     # product anchor (left-chest area)

def segment_product(base, t, t0, t1, hkey, pkey, mkey, free=None, ftag=None, side_text=None):
    pop(base, L[hkey], W / 2, 150, t, t0 + 0.05, t1)
    floatp(base, prod[pkey], PX, PY, t, t0 + 0.15, t1)
    pop(base, L[mkey], PX + prod[pkey].width / 2 - 20, PY - prod[pkey].height / 2 + 10, t, t0 + 0.6, t1)
    if free:
        tf = t0 + 1.25
        if tf <= t <= tf + 0.6:
            u = (t - tf) / 0.6
            place(base, L['burst'], 520, 905, 0.5 + u * 0.9, 1 - u, u * 40)
        floatp(base, prod[free], 520, 900, t, tf, t1, frm='right', phase=1.3, amp=7)
        pop(base, L[ftag], 520, 1010, t, tf + 0.2, t1)
    if side_text:
        pop(base, L[side_text[0]], side_text[1], side_text[2], t, t0 + 1.2, t1)

def overlay(t):
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    for (x, y, r, ph, sp) in SPARK:
        a = max(0, math.sin(t * sp * 3 + ph)) ** 3
        if a > 0.05: sparkle(d, x, (y - t * 12) % 1180 + 20, r * (0.6 + 0.4 * a), a * 0.9)

    # 0 Hook
    if t < 3.3:
        if VAR == 0:
            pop(base, L['hook1'], W / 2, 150, t, 0.0, 3.3)
            pop(base, L['hook2'], W / 2, 270, t, 0.45, 3.3)
            pop(base, L['hook3'], W / 2, 330, t, 0.8, 3.3)
        else:
            hook_variant(base, t)
    # 1 free gift
    elif t < 5.3:
        pop(base, L['gift1'], W / 2, 900, t, 3.35, 5.3)
        pop(base, L['gift0'], W / 2, 955, t, 3.7, 5.3)
        if 3.95 <= t <= 4.55:
            u = (t - 3.95) / 0.6; place(base, L['burst'], W / 2, 1035, 0.6 + u, 1 - u, u * 30)
        pop(base, L['gift2'], W / 2, 1035, t, 3.95, 5.3)
    elif t < 8.5:
        segment_product(base, t, 5.3, 8.5, 'h_hydra', 'hydra', 'x2', 'hydra5', 'f_hydra')
    elif t < 11.7:
        segment_product(base, t, 8.5, 11.7, 'h_ans', 'ans', 'x2', 'ans5', 'f_ans')
    elif t < SPLIT:
        segment_product(base, t, 11.7, SPLIT, 'h_serum', 'serum', 'x2', 'ans5', 'f_ans')
    elif t < 17.0:
        pop(base, L['bmsm'], W / 2, 860, t, SPLIT + 0.1, 17.0)
        pop(base, L['bmsm2'], W / 2, 975, t, SPLIT + 0.5, 17.0)
        pop(base, L['bag'], W / 2, 1075, t, SPLIT + 0.8, 17.0)
    elif t < 19.9:
        segment_product(base, t, 17.0, 19.9, 'h_clean', 'clean', 'x2', side_text=('jimat', 520, 960))
    elif t < 22.8:
        if 19.9 <= t <= 22.8:
            pop(base, L['h_makeup'], W / 2, 150, t, 19.95, 22.8)
            floatp(base, prod['compact'], 190, 930, t, 20.05, 22.8)
            floatp(base, prod['orange'], 500, 960, t, 20.35, 22.8, frm='right', phase=1.1)
            pop(base, L['jimat'], 500, 1065, t, 20.9, 22.8)
    elif t < 25.7:
        segment_product(base, t, 22.8, 25.7, 'h_star', 'star', 'x3', side_text=('ing', 530, 940))
        pop(base, L['jimat'], 530, 1045, t, 24.2, 25.7)
    else:
        pop(base, L['cta1'], W / 2, 140, t, 25.75, None)
        floatp(base, prod['group'], W / 2, 935, t, 25.9, 99, frm='bottom', amp=6)
        pop(base, L['cta2'], W / 2, 1100, t, 26.5, None)
        pop(base, L['cta3'], W / 2, 1136, t, 26.8, None)
        if t > 27.2:
            b = abs(math.sin((t - 27.2) * 2 * math.pi * 1.2)) * 14
            pop(base, L['bag'], 68, 1222, t, 27.2)
            place(base, L['arrow'], 172 + b, 1200 - b, 1.0, min(1, (t - 27.2) * 4))
    return base


FLASH = (SPLIT, 25.7)
if VAR == 5:
    TOTAL = 21.0
    FLASH = (SPLIT, 16.4)
    def live_pill(txt='LIVE', size=40):
        fnt = ImageFont.truetype(MON8, size)
        l, t_, r, b = fnt.getbbox(txt); tw, th = r - l, b - t_
        dot = int(size * 0.45); pw = tw + dot + size * 1.4; ph = th + size * 0.8
        k = 3; im = Image.new('RGBA', (int(pw * k), int(ph * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw * k - 1, ph * k - 1), int(ph * k / 2), fill=(226, 26, 60), outline=(255, 214, 110), width=int(4 * k))
        cx = size * 0.6 * k + dot * k / 2
        d.ellipse((cx - dot * k / 2, ph * k / 2 - dot * k / 2, cx + dot * k / 2, ph * k / 2 + dot * k / 2), fill=(255, 255, 255))
        f2 = ImageFont.truetype(MON8, size * k)
        d.text((cx + dot * k / 2 + size * 0.3 * k, ph * k / 2), txt, font=f2, fill=(255, 255, 255), anchor='lm')
        return im.resize((int(pw), int(ph)), Image.LANCZOS)
    def avatar(d=190):
        f = frames[29][110:470, 20:380]
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).resize((d, d), Image.LANCZOS).convert('RGBA')
        m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255); im.putalpha(m)
        return im
    L['lv_pill'] = live_pill('LIVE', 44)
    L['lv_pill_s'] = live_pill('LIVE', 30)
    L['lv1'] = gold('JOM MASUK', CIN9, 62)
    L['lv2'] = gold('LIVE KAK SALLY!', CIN9, 60)
    L['lv3'] = cream('Year End Sale CHARMS', MON8, 28)
    L['lv4'] = cream('Dalam LIVE,', MON8, 40, 5)
    L['lv5'] = gold('HARGA LAGI', CIN9, 74)
    L['lv6'] = gold('JIMAT!', CIN9, 96, 6)
    L['lv7'] = hstack([gift_icon(64), gold('+ FREE GIFT', CIN9, 56)], gap=10)
    L['lv8'] = text_img('Selagi stok ada!', GV, 60, stops=SCRIPT, stroke=3)
    L['lv9'] = gold('JOM MASUK LIVE', CIN9, 56)
    L['lv10'] = gold('SEKARANG!', CIN9, 66)
    L['lv11'] = cream('Tekan gambar profil Kak Sally', MON8, 26)
    L['lv12'] = cream('bila nampak bulatan LIVE', MON6, 24, 3)
    L['lv13'] = gold('Checkout terus dalam LIVE', MON8, 28, 4)
    L['gift_big'] = gift_icon(200)
    AV = avatar(190)

    def overlay(t):
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        for (x, y, r, ph, sp) in SPARK:
            a = max(0, math.sin(t * sp * 3 + ph)) ** 3
            if a > 0.05: sparkle(d, x, (y - t * 12) % 1180 + 20, r * (0.6 + 0.4 * a), a * 0.9)
        pulse = 1 + 0.06 * math.sin(t * 2 * math.pi * 1.8)
        if t < 3.2:
            if t > 0: place(base, L['lv_pill'], W / 2, 60, pulse * min(1, 0.5 + 0.5 * ease_out_back(t / 0.35)), min(1, t * 4))
            pop(base, L['lv1'], W / 2, 140, t, 0.25, 3.2)
            pop(base, L['lv2'], W / 2, 215, t, 0.5, 3.2)
            pop(base, L['lv3'], W / 2, 285, t, 0.9, 3.2)
            floatp(base, prod['group'], W / 2, 960, t, 1.1, 3.2, frm='bottom', amp=6)
        elif t < 6.0:
            place(base, L['lv_pill_s'], W / 2, 55, pulse)
            pop(base, L['lv4'], W / 2, 830, t, 3.25, 6.0)
            pop(base, L['lv5'], W / 2, 905, t, 3.5, 6.0)
            if 3.8 <= t <= 4.5:
                u = (t - 3.8) / 0.7; place(base, L['burst'], W / 2, 1010, 0.8 + u * 1.3, 1 - u, u * 40)
            pop(base, L['lv6'], W / 2, 1010, t, 3.8, 6.0)
        elif t < 13.8:
            place(base, L['lv_pill_s'], 600, 52, pulse)
            for (t0, h, p, fr, tag) in [(6.0, 'h_hydra', 'hydra', 'hydra5', 'f_hydra'), (8.6, 'h_ans', 'ans', 'ans5', 'f_ans'), (11.2, 'h_serum', 'serum', 'ans5', 'f_ans')]:
                if t0 <= t < t0 + 2.6:
                    segment_product(base, t, t0, t0 + 2.6, h, p, 'x2', fr, tag)
        elif t < 16.4:
            place(base, L['lv_pill_s'], W / 2, 55, pulse)
            pop(base, L['lv7'], W / 2, 820, t, 13.85, 16.4)
            if 14.0 <= t <= 14.8:
                u = (t - 14.0) / 0.8; place(base, L['burst'], W / 2, 975, 1 + u * 1.4, 1 - u, u * 40)
            pop(base, L['gift_big'], W / 2, 975, t, 14.0, 16.4)
            floatp(base, prod['hydra5'], 170, 975, t, 14.3, 16.4, frm='left', amp=7)
            floatp(base, prod['ans5'], 550, 975, t, 14.45, 16.4, frm='right', phase=1, amp=7)
            pop(base, L['lv8'], W / 2, 1110, t, 14.7, 16.4)
        else:
            pop(base, L['lv9'], W / 2, 120, t, 16.45)
            pop(base, L['lv10'], W / 2, 195, t, 16.7)
            if t > 16.9:
                u = min(1, (t - 16.9) / 0.4)
                cx, cy = W / 2, 905
                for k in range(2):
                    ph = ((t - 16.9) * 0.9 + k * 0.5) % 1
                    rr = 100 + ph * 60
                    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(240, 40, 80, int(220 * (1 - ph) * u)), width=6)
                d.ellipse((cx - 104, cy - 104, cx + 104, cy + 104), outline=(240, 30, 70, int(255 * u)), width=9)
                place(base, AV, cx, cy, 0.6 + 0.4 * ease_out_back(u), u)
                place(base, L['lv_pill_s'], cx, cy + 108, pulse * (0.6 + 0.4 * ease_out_back(u)), u)
            pop(base, L['lv11'], W / 2, 1065, t, 17.3)
            pop(base, L['lv12'], W / 2, 1100, t, 17.5)
            pop(base, L['lv13'], W / 2, 1150, t, 18.2)
            if t > 18.6:
                b = abs(math.sin((t - 18.6) * 2 * math.pi * 1.2)) * 12
                pop(base, L['bag'], 68, 1222, t, 18.6)
                place(base, L['arrow'], 172 + b, 1205 - b, 0.9, min(1, (t - 18.6) * 4))
        return base


if VAR == 6:
    FLASH = ()
    SL = 2.7
    # ---- background (BGR float) ----
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    top_c = np.array([40, 22, 120]) / 255.0   # BGR maroon-red
    bot_c = np.array([14, 6, 40]) / 255.0
    u = (yy2 / H)[..., None]
    BG = top_c * (1 - u) + bot_c * u
    r = np.sqrt((xx2 - W / 2) ** 2 + ((yy2 - 690) * 0.9) ** 2)[..., None]
    BG = BG + np.array([60, 150, 230]) / 255.0 * np.exp(-(r / 300) ** 2) * 0.55
    fl = np.sqrt(((xx2 - W / 2) / 300) ** 2 + ((yy2 - 900) / 55) ** 2)[..., None]
    BG = BG + np.array([90, 190, 255]) / 255.0 * np.exp(-fl ** 2) * 0.45
    ANG = np.arctan2(yy2 - 690, xx2 - W / 2)
    random.seed(21)
    BOKEH = [(random.uniform(0, W), random.uniform(0, H), random.uniform(10, 38), random.uniform(0.15, 0.4), random.uniform(0, 6.28)) for _ in range(30)]

    def footage(t):
        rays = (0.5 + 0.5 * np.cos(ANG * 12 + t * 0.35)) ** 6
        fall = np.exp(-(np.sqrt((xx2 - W / 2) ** 2 + (yy2 - 690) ** 2) / 520) ** 2)
        x = BG + (rays * fall * 0.10)[..., None] * np.array([120, 200, 255]) / 255.0
        return np.clip(x, 0, 1)
    VIG = VIG * 0.6

    def big(k, h=None, w=None):
        im = fit(P[k], h=h, w=w)
        im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
        return with_shadow(im)
    SP = {
        'hydra': big('hydra', w=560), 'ans': big('ans', w=580), 'serum': big('serum', h=470), 'clean': big('cleanser', h=480),
        'compact': big('compact', h=330), 'orange': big('orange', h=250), 'star': big('starglow', h=460),
        'hydra5': big('hydra5', h=170), 'ans5': with_shadow(fit(ANS1, h=130)),
    }
    def grp_big():
        g = prod['group']; return g.resize((int(g.width * 1.0), int(g.height * 1.0)), Image.LANCZOS)
    SP['group'] = grp_big()

    def ttl(top, name, sub=None, nsize=72):
        parts = [cream(top, MON8, 32, 4), gold(name, CIN9, nsize, 6)]
        if sub: parts.append(cream(sub, MON6, 28, 3))
        return vstack(parts, gap=-16)
    def offer(a, b):
        return vstack([gold(a, MON8, 46, 5), cream(b, MON6, 30, 3)], gap=-14)
    SLIDES = [
        dict(title=vstack([gold('CHARMS', CIN9, 110, 6), text_img('Year End Sale', GV, 92, stops=SCRIPT, stroke=3)], gap=-30),
             items=[('group', 0, 0)], off=vstack([gold('1 DISEMBER', MON8, 44, 5), cream('selagi stok ada!', MON8, 34, 4)], gap=-12)),
        dict(title=ttl('BELI 2', 'HYDRA FRESH', 'Tinted Moisturiser SPF50 PA++++'), items=[('hydra', 0, 0)], badge='x2',
             free='hydra5', off=offer('+ PERCUMA 1', 'Hydra Fresh 5gm')),
        dict(title=ttl('BELI 2', 'ADVANCE', None, 80), title2=gold('NIGHT SPA', CIN9, 80, 6), items=[('ans', 0, 0)], badge='x2',
             free='ans5', off=offer('+ PERCUMA 1', 'Advance Night Spa 5gm')),
        dict(title=ttl('BELI 2', 'INTELLIGENCE', None, 72), title2=gold('SERUM', CIN9, 80, 6), items=[('serum', 0, 0)], badge='x2',
             free='ans5', off=offer('+ PERCUMA 1', 'Advance Night Spa 5gm')),
        dict(title=ttl('BELI LEBIH, JIMAT LEBIH', 'CERAMIDE HYBRID', 'Gentle Cleanser', 64), items=[('clean', 0, 0)], badge='x2',
             off=gold('LAGI JIMAT!', MON8, 52, 5)),
        dict(title=ttl('BELI LEBIH, JIMAT LEBIH', 'PRODUK MAKEUP', 'Pilihan kegemaran CHARMS', 64), items=[('compact', -150, -10), ('orange', 165, 40)],
             off=gold('LAGI JIMAT!', MON8, 52, 5)),
        dict(title=ttl('BELI LEBIH, JIMAT LEBIH', 'STARGLOW', 'Fairy Face Scrub', 80), items=[('star', 0, 0)], badge='x3',
             off=vstack([cream('Vitamin C  •  Salicylic Acid  •  Apricot', MON6, 26, 3), gold('LAGI JIMAT!', MON8, 52, 5)], gap=-6)),
        dict(title=vstack([gold('NAK LAGI JIMAT?', CIN9, 66, 6), cream('JOM CHECKOUT SEKARANG!', MON8, 36, 4)], gap=-14),
             items=[('group', 0, 0)], off=vstack([cream('Klik beg kuning atau masuk LIVE Kak Sally', MON6, 26, 3), gold('1 DISEMBER - SELAGI STOK ADA', MON8, 30, 4)], gap=-8), cta=True),
    ]
    TOTAL = SL * len(SLIDES) + 0.6
    MED = {'x2': medallion('x2', 110), 'x3': medallion('x3', 110)}

    def overlay(t):
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        for (x, y, rr, a, ph) in BOKEH:
            yb = (y - t * 25) % (H + 80) - 40
            al = a * (0.6 + 0.4 * math.sin(t * 1.5 + ph))
            d.ellipse((x - rr, yb - rr, x + rr, yb + rr), fill=(255, 215, 140, int(70 * al)))
        for (x, y, r_, ph, sp) in SPARK:
            a = max(0, math.sin(t * sp * 3 + ph)) ** 3
            if a > 0.05: sparkle(d, x, (y - t * 12) % 1180 + 20, r_ * (0.6 + 0.4 * a), a * 0.9)
        base = base.filter(ImageFilter.GaussianBlur(1.2))
        i = min(int(t // SL), len(SLIDES) - 1)
        s = SLIDES[i]; t0 = i * SL; lt = t - t0
        last = i == len(SLIDES) - 1
        # slide in from right, out to left
        dx = 0
        if lt < 0.45: dx = (1 - ease(lt / 0.45)) * W
        if not last and lt > SL - 0.35: dx = -ease((lt - (SL - 0.35)) / 0.35) * W
        def P_(im, x, y, tt, sc=1.0, bob=0, ph=0):
            if lt < tt: return
            u2 = ease_out_back((lt - tt) / 0.4)
            yb = math.sin((t + ph) * 2 * math.pi * 0.5) * bob
            rot = math.sin((t + ph) * 2 * math.pi * 0.35) * (2 if bob else 0)
            place(base, im, x + dx, y + yb, sc * (0.6 + 0.4 * u2), min(1, (lt - tt) * 4), rot)
        P_(s['title'], W / 2, 210 if 'title2' not in s else 175, 0.1)
        if 'title2' in s: P_(s['title2'], W / 2, 285, 0.2)
        for j, (k, ox, oy) in enumerate(s['items']):
            P_(SP[k], W / 2 + ox - (60 if s.get('free') else 0), 660 + oy, 0.25 + j * 0.15, bob=12, ph=j)
        if s.get('badge'):
            it = SP[s['items'][0][0]]
            P_(MED[s['badge']], W / 2 + it.width / 2 - 70 - (60 if s.get('free') else 0), 660 - it.height / 2 + 40, 0.6)
        if s.get('free'):
            if 0.9 <= lt <= 1.5:
                u3 = (lt - 0.9) / 0.6; place(base, L['burst'], W - 130 + dx, 820, 0.8 + u3, 1 - u3, u3 * 40)
            P_(SP[s['free']], W - 130, 820, 0.9, bob=8, ph=1.5)
        P_(s['off'], W / 2, 1030, 0.7)
        if s.get('cta') and lt > 1.0:
            b = abs(math.sin((lt - 1.0) * 2 * math.pi * 1.2)) * 12
            pop(base, L['bag'], 70, 1205, lt, 1.0)
            place(base, L['arrow'], 172 + b, 1185 - b, 0.9, min(1, (lt - 1.0) * 4))
        return base

# ---------------- render ----------------
times_out = np.arange(0, TOTAL, 1 / FPS)
if PREVIEW:
    times_out = [float(x) for x in sys.argv[2].split(',')]
else:
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n, t in enumerate(times_out):
    x = footage(t)
    x = x * (1 - VIG) + MAROON * VIG
    # gold flash at pass change / CTA
    for tf in FLASH:
        if 0 <= t - tf < 0.35:
            a = (1 - (t - tf) / 0.35) * 0.55
            x = x * (1 - a) + np.array([0.75, 0.92, 1.0]) * a
        elif 0 < tf - t < 0.12:
            a = (1 - (tf - t) / 0.12) * 0.55
            x = x * (1 - a) + np.array([0.75, 0.92, 1.0]) * a
    img = Image.fromarray((np.clip(x[..., ::-1], 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    img.alpha_composite(overlay(t))
    rgb = img.convert('RGB')
    if PREVIEW:
        rgb.save(S + f'prev_{t:05.2f}.jpg', quality=85)
    else:
        ff.stdin.write(rgb.tobytes())
if not PREVIEW:
    ff.stdin.close(); ff.wait()
print('ok')
