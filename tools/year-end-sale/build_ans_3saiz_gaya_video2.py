import sys
exec(open('/tmp/claude-0/-home-user-Sally-s-Claude/05d112d6-d78e-5149-8bdf-64ddc77cb22c/scratchpad/helpers_inc.py').read())
SRC = '/root/.claude/uploads/05d112d6-d78e-5149-8bdf-64ddc77cb22c/72b52d30-copy_8356D485-5377-43D6-B373-654EE52A15B4_3.mov'
OUT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
SCRIPT = [(255, 252, 240), (255, 230, 190)]

# ---------- footage ----------
cap = cv2.VideoCapture(SRC)
frames, times = [], []
while True:
    ok, f = cap.read()
    if not ok: break
    times.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0); frames.append(f)
times = np.array(times)

def clean_wm(f, t):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    mask = np.zeros(g.shape, np.uint8)
    boxes = []
    if t < 3.8: boxes.append((0, 372, 122, 470))
    if t > 3.2: boxes.append((366, 622, 464, 720))
    for (x0, y0, x1, y1) in boxes:
        sub = f[y0:y1, x0:x1].astype(int); b, gg, r = sub[..., 0], sub[..., 1], sub[..., 2]
        white = (g[y0:y1, x0:x1] > 175) & (hsv[y0:y1, x0:x1, 1] < 75)
        cyan = (gg > 135) & (b > 135) & (r < 160); red = (r > 160) & (gg < 120) & (b > 60) & (b > gg)
        mask[y0:y1, x0:x1] = (white | cyan | red).astype(np.uint8)
    if mask.sum() == 0: return f
    mask = cv2.dilate(mask * 255, np.ones((5, 5), np.uint8), iterations=2)
    return cv2.inpaint(f, mask, 7, cv2.INPAINT_TELEA)
frames = [cv2.flip(clean_wm(f, tt), 1) for f, tt in zip(frames, times)]

def src_frame(t):
    i = int(np.searchsorted(times, t, side='right') - 1); return frames[max(0, min(i, len(frames) - 1))]

def grade(f, zoom=1.0):
    h, w = f.shape[:2]
    if zoom != 1.0:
        cw, ch = w / zoom, h / zoom; x0 = int(w / 2 - cw / 2); y0 = int(max(0, h * 0.42 - ch / 2))
        f = f[y0:int(y0 + ch), x0:int(x0 + cw)]
    f = cv2.resize(f, (W, int(round(W * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_CUBIC)
    oy = (f.shape[0] - H) // 2; f = f[oy:oy + H]
    x = f.astype(np.float32) / 255.0
    x = np.clip(x * 1.04 + 0.02, 0, 1)
    bl = cv2.GaussianBlur(x, (0, 0), 14); x = 1 - (1 - x) * (1 - 0.2 * bl)
    return x

yy = np.linspace(0, 1, H)[:, None]
VIG = (np.clip((0.30 - yy) / 0.30, 0, 1) ** 1.3 * 0.6 + np.clip((yy - 0.72) / 0.28, 0, 1) ** 1.4 * 0.55)[..., None]
CHOC = np.array([0.07, 0.10, 0.16])[None, None, :]

# ---------- slide background ----------
yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
u = (yy2 / H)[..., None]
BG = np.array([28, 40, 62]) / 255.0 * (1 - u) + np.array([10, 14, 22]) / 255.0 * u
r = np.sqrt((xx2 - W / 2) ** 2 + ((yy2 - 640) * 0.9) ** 2)[..., None]
BG = BG + np.array([40, 120, 200]) / 255.0 * np.exp(-(r / 330) ** 2) * 0.45
BG = np.clip(BG, 0, 1)
random.seed(5)
BOKEH = [(random.uniform(0, W), random.uniform(0, H), random.uniform(8, 30), random.uniform(0.15, 0.4), random.uniform(0, 6.28)) for _ in range(24)]
random.seed(4)
SPARK = [(random.uniform(20, 700), random.uniform(20, 1150), random.uniform(6, 14), random.uniform(0, 6.28), random.uniform(0.6, 1.4)) for _ in range(20)]

# ---------- assets ----------
A = P['ans']
JAR = A.crop((A.width // 2, 0, A.width, A.height)); JAR = JAR.crop(JAR.getbbox())
def sh(im): return with_shadow(im.filter(ImageFilter.UnsharpMask(2, 70, 2)))
J30, J15, J5 = sh(fit(JAR, h=190)), sh(fit(JAR, h=140)), sh(fit(JAR, h=100))
JBIG = sh(fit(JAR, h=240))
PAIR = sh(fit(A, w=430)); A5 = sh(fit(JAR, h=120))
def tick(d=54):
    k = 4; big = d * k; im = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    g = grad_fill((big, big), [(255, 240, 170), (232, 186, 80), (170, 112, 26)]).convert('RGBA')
    m = Image.new('L', (big, big), 0); ImageDraw.Draw(m).ellipse((4, 4, big - 4, big - 4), fill=255); g.putalpha(m); im.alpha_composite(g)
    ImageDraw.Draw(im).line([(big * .27, big * .52), (big * .44, big * .69), (big * .74, big * .34)], fill=BROWN, width=int(big * .1), joint='curve')
    return im.resize((d, d), Image.LANCZOS)
TICK = tick()

def headline(label, l1, l2=None, s1=78, s2=78):
    parts = [cream(label, MON8, 28, 4), gold(l1, CIN9, s1, 6)]
    if l2: parts.append(gold(l2, CIN9, s2, 6))
    return vstack(parts, gap=-22)
def sub(txt, size=30): return cream(txt, MON6, size, 4)

LAY = {
    'h1': headline('BARU NAK CUBA?', 'ADVANCE', 'NIGHT SPA', 78, 78), 's1': sub('Ada 3 saiz, pilih ikut bajet'),
    'h3': headline('RUTIN MALAM', 'CUKUP 1 JAR!', None, 80), 's3': sub('Sapu sebelum tidur'),
    'h5': headline('SAIZ MINI', 'SENANG BAWA!', None, 76), 's5': sub('Sesuai untuk travel & nak cuba'),
    'h8': headline('JANGAN TUNGGU LAMA,', 'TEKAN', 'BEG KUNING!', 80, 70), 's8': sub('Checkout sekarang, selagi stok ada!'),
    'z_t': headline('PILIH IKUT BAJET', '3 SAIZ', None, 100),
    'z_s': cream('CHARMS Advance Night Spa', MON6, 24, 3),
    'z30': vstack([gold('BESAR', MON8, 36, 5), cream('Pakai lebih lama', MON6, 20, 3)], gap=-12),
    'z15': vstack([gold('SEDERHANA', MON8, 30, 4), cream('Saiz pertengahan', MON6, 20, 3)], gap=-12),
    'z5': vstack([gold('MINI', MON8, 36, 5), cream('Sesuai nak cuba', MON6, 20, 3)], gap=-12),
    'q_t': headline('RAWATAN', 'KRIM MALAM', None, 84),
    'q1': vstack([gold('Sapu sebelum tidur', MON8, 36, 4), cream('rutin malam yang ringkas', MON6, 24, 3)], gap=-12),
    'q2': vstack([gold('Tekstur lembut', MON8, 36, 4), cream('mudah diratakan', MON6, 24, 3)], gap=-12),
    'q3': vstack([gold('Kulit rasa lembap', MON8, 36, 4), cream('bangun pagi rasa segar', MON6, 24, 3)], gap=-12),
    'o_t': vstack([text_img('Year End Sale', GV, 84, stops=SCRIPT, stroke=3), gold('BELI 2 ANS', CIN9, 60, 5)], gap=-18),
    'o_f': vstack([gold('+ PERCUMA 1', MON8, 48, 5), cream('Advance Night Spa 5gm', MON6, 30, 3)], gap=-12),
    'o_d': cream('1 Disember - selagi stok ada', MON6, 24, 3),
    'x2': medallion('x2', 100), 'bag': bag_icon(104), 'arrow': arrow_icon(86), 'burst': burst(110),
}

def left_align(im): return im

# ---------- timeline ----------
# (start, end, kind, data)
SEG = [
    (0.0, 3.0, 'foot', dict(src=0.0, zoom=1.0, h='h1', s='s1')),
    (3.0, 7.3, 'sizes', None),
    (7.3, 10.0, 'foot', dict(src=4.6, zoom=1.04, h='h3', s='s3')),
    (10.0, 13.6, 'three', None),
    (13.6, 16.3, 'foot', dict(src=12.8, zoom=1.0, h='h5', s='s5')),
    (16.3, 18.9, 'offer', None),
    (18.9, 22.4, 'foot', dict(src=16.2, zoom=1.04, h='h8', s='s8', cta=True)),
]
TOTAL = SEG[-1][1]

def seg_at(t):
    for s in SEG:
        if s[0] <= t < s[1]: return s
    return SEG[-1]

def slide_bg(t):
    return BG

def deco(base, t, bokeh):
    d = ImageDraw.Draw(base)
    if bokeh:
        for (x, y, rr, a, ph) in BOKEH:
            yb = (y - t * 22) % (H + 80) - 40; al = a * (0.6 + 0.4 * math.sin(t * 1.5 + ph))
            d.ellipse((x - rr, yb - rr, x + rr, yb + rr), fill=(255, 215, 140, int(60 * al)))
    for (x, y, r_, ph, sp) in SPARK:
        a = max(0, math.sin(t * sp * 3 + ph)) ** 3
        if a > 0.05: sparkle(d, x, (y - t * 12) % 1180 + 20, r_ * (0.6 + 0.4 * a), a * 0.85)

def overlay(t):
    s0, s1, kind, dat = seg_at(t); lt = t - s0; dur = s1 - s0
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    deco(base, t, kind != 'foot')
    def fade(): return 1.0 if lt < dur - 0.18 else max(0, (dur - lt) / 0.18)
    if kind == 'foot':
        pop(base, LAY[dat['h']], W / 2, 175, t, s0 + 0.05, s1)
        pop(base, LAY[dat['s']], W / 2, 1010, t, s0 + 0.45, s1)
        if dat.get('cta') and lt > 1.0:
            b = abs(math.sin((lt - 1.0) * 2 * math.pi * 1.2)) * 12
            pop(base, LAY['bag'], 70, 1205, t, s0 + 1.0)
            place(base, LAY['arrow'], 172 + b, 1185 - b, 0.9, min(1, (lt - 1.0) * 4))
    elif kind == 'sizes':
        pop(base, LAY['z_t'], W / 2, 205, t, s0 + 0.05, s1)
        pop(base, LAY['z_s'], W / 2, 315, t, s0 + 0.3, s1)
        hi = -1
        for k, tt in enumerate((0.6, 1.8, 3.0)):
            if lt >= tt: hi = k
        items = [(J30, 'z30', 140), (J15, 'z15', 365), (J5, 'z5', 585)]
        for k, (im, lab, x) in enumerate(items):
            if lt < 0.15 + k * 0.12: continue
            u2 = ease_out_back((lt - 0.15 - k * 0.12) / 0.4)
            on = (k == hi) or hi == -1
            sc = (1.15 if k == hi else 0.95) * (0.6 + 0.4 * u2)
            bob = math.sin((t + k) * 2 * math.pi * 0.5) * 7
            al = (1.0 if on else 0.45) * fade() * min(1, (lt - 0.15 - k * 0.12) * 4)
            if k == hi:
                g = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((40, 40, 260, 260), fill=(255, 220, 140, 120))
                place(base, g.filter(ImageFilter.GaussianBlur(30)), x, 690 - im.height * sc / 2 + 10, 1.0, al)
            place(base, im, x, 690 - im.height * sc / 2 + bob, sc, al)
            place(base, LAY[lab], x, 790, 1.08 if k == hi else 0.9, al)
    elif kind == 'three':
        pop(base, LAY['q_t'], W / 2, 205, t, s0 + 0.05, s1)
        if lt > 0.2:
            u2 = ease_out_back((lt - 0.2) / 0.45)
            place(base, JBIG, W / 2, 520 + math.sin(t * 3.1) * 8, 0.6 + 0.4 * u2, min(1, (lt - 0.2) * 4) * fade())
        for k in range(3):
            tt = 0.8 + k * 0.6
            if lt < tt: continue
            al = min(1, (lt - tt) * 4) * fade(); dx = (1 - ease((lt - tt) / 0.4)) * -120
            y = 790 + k * 120
            place(base, TICK, 175 + dx, y, 1.0, al)
            im = LAY['q%d' % (k + 1)]
            place(base, im, 215 + im.width / 2 + dx, y, 1.0, al)
    elif kind == 'texture':
        pop(base, LAY['t_t'], W / 2, 205, t, s0 + 0.05, s1)
        if lt > 0.2:
            u2 = ease_out_back((lt - 0.2) / 0.45)
            place(base, JOPEN, W / 2, 560 + math.sin(t * 3.1) * 8, (0.6 + 0.4 * u2) * 1.25, min(1, (lt - 0.2) * 4) * fade())
        for k in range(3):
            tt = 0.7 + k * 0.45
            if lt < tt: continue
            al = min(1, (lt - tt) * 4) * fade(); y = 860 + k * 95
            im = LAY['t%d' % (k + 1)]; tw = TICK.width + 14 + im.width
            x0 = W / 2 - tw / 2
            place(base, TICK, x0 + TICK.width / 2, y, 1.0, al)
            place(base, im, x0 + TICK.width + 14 + im.width / 2, y, 1.0, al)
    elif kind == 'offer':
        pop(base, LAY['o_t'], W / 2, 220, t, s0 + 0.05, s1)
        if lt > 0.2:
            u2 = ease_out_back((lt - 0.2) / 0.45)
            place(base, PAIR, 300, 600 + math.sin(t * 3) * 8, 0.6 + 0.4 * u2, min(1, (lt - 0.2) * 4) * fade())
        pop(base, LAY['x2'], 480, 470, t, s0 + 0.5, s1)
        if 0.8 <= lt <= 1.4:
            u3 = (lt - 0.8) / 0.6; place(base, LAY['burst'], 590, 640, 0.8 + u3, 1 - u3, u3 * 40)
        if lt > 0.8:
            place(base, A5, 590, 640 + math.sin(t * 3 + 1) * 7, 1.0, min(1, (lt - 0.8) * 4) * fade())
        pop(base, LAY['o_f'], W / 2, 860, t, s0 + 1.0, s1)
        pop(base, LAY['o_d'], W / 2, 960, t, s0 + 1.3, s1)
    return base

def background(t):
    s0, s1, kind, dat = seg_at(t); lt = t - s0
    if kind == 'foot':
        zoom = dat['zoom'] * (1 + 0.04 * min(1, lt / (s1 - s0)))   # slow punch-in
        x = grade(src_frame(dat['src'] + lt), zoom)
        return x * (1 - VIG) + CHOC * VIG
    return BG

times_out = np.arange(0, TOTAL, 1 / FPS)
if PREVIEW: times_out = [float(v) for v in sys.argv[2].split(',')]
else:
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cuts = [s[0] for s in SEG[1:]]
for t in times_out:
    x = background(t)
    for c in cuts:
        if 0 <= t - c < 0.2:
            a = (1 - (t - c) / 0.2) * 0.45; x = x * (1 - a) + np.array([0.75, 0.92, 1.0]) * a
    img = Image.fromarray((np.clip(x[..., ::-1], 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    img.alpha_composite(overlay(t))
    rgb = img.convert('RGB')
    if PREVIEW: rgb.save(S + f'n4/prev_{t:05.2f}.jpg', quality=85)
    else: ff.stdin.write(rgb.tobytes())
if not PREVIEW: ff.stdin.close(); ff.wait()
print('ok')
