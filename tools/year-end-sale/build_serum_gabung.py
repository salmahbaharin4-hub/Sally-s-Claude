import sys
exec(open('/tmp/claude-0/-home-user-Sally-s-Claude/05d112d6-d78e-5149-8bdf-64ddc77cb22c/scratchpad/helpers_inc.py').read())
# Year End Sale: Beli 2 Intelligence Serum, percuma 1 Advance Night Spa 5gm (ANS 5gm terapung di depan)
SRCS = ['/root/.claude/uploads/05d112d6-d78e-5149-8bdf-64ddc77cb22c/8fc132e3-document_6093764500815619096.mp4',
        '/root/.claude/uploads/05d112d6-d78e-5149-8bdf-64ddc77cb22c/4f5bc03f-document_6093764500815619097.mp4']
OUT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
SCRIPT = [(255, 252, 240), (255, 230, 190)]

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
def load(src):
    cap = cv2.VideoCapture(src); fr, ts = [], []
    while True:
        ok, f = cap.read()
        if not ok: break
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        ts.append(t); fr.append(cv2.flip(clean_wm(f, t), 1))   # selfie camera is mirrored
    return fr, np.array(ts)
CLIPS = [load(s_) for s_ in SRCS]

def src_frame(c, t):
    fr, ts = CLIPS[c]
    i = int(np.searchsorted(ts, t, side='right') - 1); return fr[max(0, min(i, len(fr) - 1))]

def grade(f, zoom=1.0):
    h, w = f.shape[:2]
    if zoom != 1.0:
        cw, ch = w / zoom, h / zoom; x0 = int(w / 2 - cw / 2); y0 = int(max(0, h * 0.42 - ch / 2))
        f = f[y0:int(y0 + ch), x0:int(x0 + cw)]
    f = cv2.resize(f, (W, int(round(W * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_CUBIC)
    oy = (f.shape[0] - H) // 2; f = f[oy:oy + H]
    x = np.clip(f.astype(np.float32) / 255.0 * 1.04 + 0.02, 0, 1)
    bl = cv2.GaussianBlur(x, (0, 0), 14); return 1 - (1 - x) * (1 - 0.2 * bl)

yy = np.linspace(0, 1, H)[:, None]
VIG = (np.clip((0.32 - yy) / 0.32, 0, 1) ** 1.3 * 0.62 + np.clip((yy - 0.66) / 0.34, 0, 1) ** 1.3 * 0.6)[..., None]
MAROON = np.array([0.08, 0.06, 0.20])[None, None, :]

random.seed(4)
SPARK = [(random.uniform(20, 700), random.uniform(20, 1150), random.uniform(6, 14), random.uniform(0, 6.28), random.uniform(0.6, 1.4)) for _ in range(22)]

# ---------- assets ----------
A = P['ans']
JAR = A.crop((A.width // 2, 0, A.width, A.height)); JAR = JAR.crop(JAR.getbbox())
def sh(im): return with_shadow(im.filter(ImageFilter.UnsharpMask(2, 70, 2)))
ANS5 = sh(fit(JAR, h=165))
SER2 = sh(fit(P['serum'], h=200))
def glow(d=360, col=(255, 222, 140, 150)):
    g = Image.new('RGBA', (d, d), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((d * .18, d * .18, d * .82, d * .82), fill=col)
    return g.filter(ImageFilter.GaussianBlur(d * .1))
GLOW = glow()

def ribbon(txt, size=30, pad=(26, 10)):
    t = text_img(txt, MON8, size, stops=[(80, 30, 10), (60, 22, 8)], stroke=0, shadow=False)
    w, h = t.width + pad[0] * 2, t.height + pad[1] * 2
    im = grad_fill((w, h), [(255, 240, 170), (232, 186, 80), (190, 132, 36)]).convert('RGBA')
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=255); im.putalpha(m)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return im

LAY = {
    'yes': text_img('Year End Sale', GV, 82, stops=SCRIPT, stroke=3),
    'b2': gold('BELI 2', CIN9, 92, 6),
    'ser': gold('INTELLIGENCE SERUM', CIN9, 50, 5),
    'perc': gold('PERCUMA 1!', CIN9, 92, 6),
    'krim': cream('Krim malam Advance Night Spa 5gm', MON8, 28, 4),
    'tag': ribbon('FREE GIFT', 30),
    'tag5': vstack([gold('ANS 5GM', MON8, 40, 5), cream('Advance Night Spa', MON6, 22, 3)], gap=-12),
    'eq': hstack([medallion('2', 84), gold('+', MON8, 60, 4), medallion('1', 84)], gap=10),
    'cta1': cream('JANGAN TUNGGU LAMA,', MON8, 30, 4),
    'cta2': gold('TEKAN', CIN9, 92, 6), 'cta3': gold('BEG KUNING!', CIN9, 80, 6),
    'date': cream('1 Disember - selagi stok ada', MON6, 26, 3),
    'cp1': cream('CARA PAKAI', MON8, 30, 4), 'cp2': gold('TITIS & RATAKAN', CIN9, 62, 5), 'cp3': cream('Ratakan lembut di seluruh muka', MON6, 28, 3),
    'tr1': cream('INTELLIGENCE SERUM', MON8, 30, 4), 'tr2': gold('KELEBIHAN', CIN9, 80, 6),
    'k1': gold('Membantu melembapkan kulit', MON8, 30, 4), 'k2': gold('Membantu mencerahkan kulit', MON8, 30, 4), 'k3': gold('Membaik pulih skin barrier', MON8, 30, 4), 'k4': gold('Membantu tona kulit tak sekata', MON8, 30, 4),
    'x2': medallion('x2', 96), 'bag': bag_icon(104), 'arrow': arrow_icon(86), 'burst': burst(130),
}

# (start, end, clip, clip_start, kind)
SEG = [(0.0, 3.6, 0, 0.0, 'hook'), (3.6, 9.4, 0, 3.6, 'free'),
       (9.4, 14.2, 1, 0.0, 'cara'), (14.2, 18.8, 1, 4.8, 'tekstur'), (18.8, 23.9, 1, 9.8, 'cta')]
TOTAL = SEG[-1][1]
def tick(d=40):
    k = 4; big = d * k; im = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    g = grad_fill((big, big), [(255, 240, 170), (232, 186, 80), (170, 112, 26)]).convert('RGBA')
    m = Image.new('L', (big, big), 0); ImageDraw.Draw(m).ellipse((4, 4, big - 4, big - 4), fill=255); g.putalpha(m); im.alpha_composite(g)
    ImageDraw.Draw(im).line([(big * .27, big * .52), (big * .44, big * .69), (big * .74, big * .34)], fill=BROWN, width=int(big * .1), joint='curve')
    return im.resize((d, d), Image.LANCZOS)
TICK = tick()
CUTS = [s_[0] for s_ in SEG[1:]]
GX, GY = 530, 960   # free-gift ANS 5gm position (front, lower right)
def seg_at(t):
    for s_ in SEG:
        if s_[0] <= t < s_[1]: return s_
    return SEG[-1]

def overlay(t):
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    for (x, y, r_, ph, sp) in SPARK:
        a = max(0, math.sin(t * sp * 3 + ph)) ** 3
        if a > 0.05: sparkle(d, x, (y - t * 12) % 1180 + 20, r_ * (0.6 + 0.4 * a), a * 0.85)
    s0, s1, c, cs, kind = seg_at(t)
    if kind == 'hook':
        pop(base, LAY['yes'], W / 2, 70, t, 0.0, s1)
        pop(base, LAY['b2'], W / 2, 165, t, 0.25, s1)
        pop(base, LAY['ser'], W / 2, 248, t, 0.5, s1)
        floatp(base, SER2, 175, 975, t, 0.8, s1, frm='left', amp=7)
        pop(base, LAY['x2'], 260, 860, t, 1.2, s1)
    elif kind == 'free':
        pop(base, LAY['perc'], W / 2, 120, t, s0 + 0.05, s1)
        pop(base, LAY['krim'], W / 2, 210, t, s0 + 0.35, s1)
        pop(base, LAY['eq'], 150, 1170, t, s0 + 0.7, s1)
    elif kind == 'cara':
        pop(base, LAY['cp1'], W / 2, 70, t, s0 + 0.05, s1)
        pop(base, LAY['cp2'], W / 2, 150, t, s0 + 0.25, s1)
        pop(base, LAY['cp3'], W / 2, 1120, t, s0 + 0.6, s1)
    elif kind == 'tekstur':
        pop(base, LAY['tr1'], W / 2, 70, t, s0 + 0.05, s1)
        pop(base, LAY['tr2'], W / 2, 150, t, s0 + 0.25, s1)
        for k in range(4):
            tt = s0 + 0.4 + k * 0.6
            if t < tt: continue
            u = ease(min(1, (t - tt) / 0.4)); al = min(1, (t - tt) * 4) * (1.0 if t < s1 - 0.15 else max(0, (s1 - t) / 0.15))
            im = LAY['k%d' % (k + 1)]; y = 950 + k * 64; dx = (1 - u) * -160
            x0 = W / 2 - (TICK.width + 12 + max(LAY['k%d' % j].width for j in (1, 2, 3, 4))) / 2
            place(base, TICK, x0 + TICK.width / 2 + dx, y, 1.0, al)
            place(base, im, x0 + TICK.width + 12 + im.width / 2 + dx, y, 1.0, al)
    else:
        pop(base, LAY['cta1'], W / 2, 70, t, s0 + 0.05)
        pop(base, LAY['cta2'], W / 2, 150, t, s0 + 0.25)
        pop(base, LAY['cta3'], W / 2, 240, t, s0 + 0.45)
        pop(base, LAY['date'], W / 2, 312, t, s0 + 0.8)
        if t > s0 + 1.0:
            lt = t - s0 - 1.0; b = abs(math.sin(lt * 2 * math.pi * 1.2)) * 12
            pop(base, LAY['bag'], 70, 1215, t, s0 + 1.0)
            place(base, LAY['arrow'], 172 + b, 1195 - b, 0.9, min(1, lt * 4))
    if kind in ('cara', 'tekstur'):
        return base
    # FREE GIFT ANS 5gm floats in front from 1.6s to the end
    tf = 1.6 if kind in ('hook', 'free') else s0 + 0.3
    if t >= tf:
        lt = t - tf
        if lt <= 0.7:
            u = lt / 0.7; place(base, LAY['burst'], GX, GY, 0.6 + u * 1.1, 1 - u, u * 40)
        big = 1.18 if kind == 'free' else 1.0
        pulse = 1 + 0.035 * math.sin(t * 2 * math.pi * 0.9)
        place(base, GLOW, GX, GY, big * pulse, min(1, lt * 3) * 0.9)
        floatp(base, ANS5 if big == 1.0 else ANS5.resize((int(ANS5.width * big), int(ANS5.height * big)), Image.LANCZOS),
               GX, GY, t, tf, 99, frm='right', phase=1.0, amp=9)
        pop(base, LAY['tag'], GX, GY - 125 * big, t, tf + 0.25)
        pop(base, LAY['tag5'], GX, GY + 125 * big, t, tf + 0.4)
    return base

def background(t):
    s0, s1, c, cs, kind = seg_at(t)
    zoom = 1.0 + 0.05 * ((t - s0) / (s1 - s0))
    x = grade(src_frame(c, cs + t - s0), zoom)
    return x * (1 - VIG) + MAROON * VIG

times_out = np.arange(0, TOTAL, 1 / FPS)
if PREVIEW: times_out = [float(v) for v in sys.argv[2].split(',')]
else:
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for t in times_out:
    x = background(t)
    for c in CUTS:
        if 0 <= t - c < 0.25:
            a = (1 - (t - c) / 0.25) * 0.45; x = x * (1 - a) + np.array([0.75, 0.92, 1.0]) * a
    img = Image.fromarray((np.clip(x[..., ::-1], 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    img.alpha_composite(overlay(t))
    rgb = img.convert('RGB')
    if PREVIEW: rgb.save(S + f'n6/prev_{t:05.2f}.jpg', quality=85)
    else: ff.stdin.write(rgb.tobytes())
if not PREVIEW: ff.stdin.close(); ff.wait()
print('ok')
