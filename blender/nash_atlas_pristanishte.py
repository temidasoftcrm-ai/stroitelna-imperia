# Атлас 2048² за НАШИТЕ пристанищни съоръжения (nash_pristanishte.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_pristanishte“ в играта (група pristanishte, по образеца на nashigrad.js).
# Alpha на нощната карта = 255 − група (свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (прожектори, кабини на крановете,
# лампите над вратите, фенерът на фара, табели); прозорците — 6 групи (m0…m5, ниска група = гасне последна); t — тъмни.
# Боята на крановете — червено/бяло (STS), синьо (козлов), жълто (страдъл); логото „ЕВКСИН“ (котва + звезда) — измислено.
# Нощем: крановете и силозите — осветени отдолу/от прожекторите (градиент по боята, alpha 255), бетонът на двора под крана — светло петно.
#   python3 nash_atlas_pristanishte.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def fit(t, w, sz, f=FB, h=None):
    while sz > 8 and (F(sz, f).getlength(t) > w * 0.9 or (h and sz > h * 0.7)): sz -= 1
    return F(sz, f)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def newrow():
    global cx, cy, rowh
    if cx: cx, cy, rowh = 0, cy + rowh, 0
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def grad(x0, y0, x1, y1, col, top, bot, im=None):
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a += np.linspace(top, bot, y1 - y0)[:, None, None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))
def streaks(x, y, w, h, seed, col=(120, 64, 34), n=10, k=0.35):   # ръждиви стичания (отгоре надолу)
    rs = np.random.RandomState(seed); a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32)
    for _ in range(n):
        px = rs.randint(w); L = rs.randint(h // 4, h); ww = rs.randint(1, 4); y0 = rs.randint(0, max(1, h - L))
        al = np.linspace(k, 0, L)[:, None, None] * (0.5 + rs.rand() * 0.5)
        a[y0:y0 + L, px:px + ww] = a[y0:y0 + L, px:px + ww] * (1 - al) + np.array(col) * al
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.92, 0.78)):
    # прожекторите: там, където нощната карта е празна, слагаме градиент от дневния цвят; alpha 255 (група 0 = винаги)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    nig.paste(Image.fromarray(np.clip(np.where(m, a * k, n), 0, 255).astype('uint8')), (x, y))
def lit(x0, y0, x1, y1, col, g):   # светещо поле в нощната карта (+ група)
    dn.rectangle([x0, y0, x1, y1], fill=col); dg.rectangle([x0, y0, x1, y1], fill=g)

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(200, 222, 255), (226, 238, 255), (180, 206, 246)]; WHITE = (246, 246, 240)
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5
def ncol(v): return [WARM[0], COOL[0], WARM[1], (236, 240, 236), WARM[2], COOL[1]][v]

# ---------------------------------------------------------------- 1. боя на крановете: плоча (128²) и решетка-ферма (256×64) в 4 цвята
PAINT = {'cherv': (186, 38, 32), 'bql': (232, 232, 226), 'sin': (32, 82, 156), 'zhalt': (236, 182, 30)}
for i, (k, c) in enumerate(PAINT.items()):
    x, y, w, h = cell(f'kr_{k}', 128, 128); noise(x, y, w, h, c, 10, 10 + i)
    for r in (0, 42, 85, 127): dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.78), width=1)   # шевове на листовете
    for q in (0, 64): dr.line([(x + q, y), (x + q, y + h)], fill=dk(c, 0.8), width=1)
    for r in range(8, h, 21):
        for q in range(6, w, 21): dr.ellipse([x + q, y + r, x + q + 2, y + r + 2], fill=dk(c, 0.7))   # нитове
    streaks(x, y, w, h, 20 + i, n=7, k=0.22 if k != 'bql' else 0.3); flood(x, y, w, h, 0.55, 0.25)
for i, (k, c) in enumerate(PAINT.items()):
    x, y, w, h = cell(f'kr_{k}_r', 256, 64); a = np.zeros((h, w, 3)); a[:] = (34, 36, 40); img.paste(Image.fromarray(a.astype('uint8')), (x, y))
    noise(x, y, w, 9, c, 8, 30 + i); noise(x, y + h - 9, w, 9, c, 8, 31 + i)   # горен и долен пояс
    for p in range(6):   # 6 полета: стойка + диагонал (N-ферма)
        q = x + p * w // 6; dr.rectangle([q, y, q + 5, y + h], fill=c); dr.line([(q + 4, y + 8), (q + w // 6, y + h - 8)], fill=c, width=6)
    dr.rectangle([x + w - 5, y, x + w, y + h], fill=c); streaks(x, y, w, h, 40 + i, n=6, k=0.18); flood(x, y, w, h, 0.4, 0.16)
newrow()
# ---------------------------------------------------------------- 2. логото „ЕВКСИН“ (котва в кръг + звезда), табели по крановете и сградите
def anchor(d, cx_, cy_, r, fg, bg):
    d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=fg); d.ellipse([cx_ - r + 4, cy_ - r + 4, cx_ + r - 4, cy_ + r - 4], fill=bg)
    lw = max(2, r // 7); d.line([(cx_, cy_ - r * 0.62), (cx_, cy_ + r * 0.6)], fill=fg, width=lw); d.line([(cx_ - r * 0.36, cy_ - r * 0.3), (cx_ + r * 0.36, cy_ - r * 0.3)], fill=fg, width=lw)
    d.ellipse([cx_ - r * 0.16, cy_ - r * 0.8, cx_ + r * 0.16, cy_ - r * 0.5], outline=fg, width=max(1, lw // 2)); d.arc([cx_ - r * 0.55, cy_ - r * 0.1, cx_ + r * 0.55, cy_ + r * 0.66], 20, 160, fill=fg, width=lw)
    for s in (-1, 1): d.polygon([(cx_ + s * r * 0.56, cy_ + r * 0.16), (cx_ + s * r * 0.66, cy_ + r * 0.36), (cx_ + s * r * 0.42, cy_ + r * 0.33)], fill=fg)
LOGOS = [('logo_cherv', 'ЕВКСИН', (186, 38, 32), WHITE, 512, 96), ('logo_bql', 'ЕВКСИН', (236, 236, 230), (186, 38, 32), 512, 96),
         ('logo_sin', 'ЕВКСИН ТЕРМИНАЛ', (32, 82, 156), (250, 206, 60), 512, 96), ('logo_zhalt', 'ЕВКСИН', (236, 182, 30), (24, 24, 28), 256, 64),
         ('n_zarno', 'ЗЪРНЕН ТЕРМИНАЛ · ЕВКСИН', (28, 70, 130), WHITE, 512, 72), ('n_sklad', 'СКЛАД 3 · ЕВКСИН', (40, 44, 50), (250, 206, 60), 512, 72)]
for n_, t, bg, fg, W_, H_ in LOGOS:
    x, y, w, h = cell(n_, W_, H_); noise(x, y, w, h, bg, 8, 60 + len(n_))
    for d in (dr, dn):
        if d is dn: d.rectangle([x, y, x + w, y + h], fill=dk(bg, 0.6))
        anchor(d, x + h // 2 + 6, y + h // 2, h // 2 - 8, fg, bg if d is dr else dk(bg, 0.6))
        f_ = fit(t, w - h - 20, 64, h=h); d.text((x + h + 12 + (w - h - 20) // 2, y + h // 2), t, font=f_, fill=fg, anchor='mm')
    if n_.startswith('logo'): flood(x, y, w, h, 0.5, 0.3)   # логата по крановете — осветени от прожекторите
newrow()
# ---------------------------------------------------------------- 3. кабини, машинно отделение, прожектори, светлини
def cab(n_, body, seed):   # кабината на оператора: стъкло отпред и отдолу, свети винаги (смяната работи денонощно)
    x, y, w, h = cell(n_, 128, 128); noise(x, y, w, h, body, 6, seed)
    dr.rectangle([x + 8, y + 14, x + w - 8, y + h - 22], fill=(40, 44, 50)); grad(x + 12, y + 18, x + w - 12, y + h - 26, (80, 110, 130), 30, -20)
    dr.line([(x + 16, y + 22), (x + 60, y + 70)], fill=(170, 196, 210), width=3)
    for q in (x + w // 3, x + 2 * w // 3): dr.line([(q, y + 14), (q, y + h - 22)], fill=(40, 44, 50), width=3)
    a = np.zeros((h - 44, w - 24, 3), np.float32); a[:] = (255, 236, 200); a *= np.linspace(1.0, 0.6, h - 44)[:, None, None]
    nig.paste(Image.fromarray(a.astype('uint8')), (x + 12, y + 18)); dn.rectangle([x + 40, y + 60, x + 60, y + h - 26], fill=(120, 100, 80))   # операторът
cab('kabina_bql', (230, 230, 224), 80); cab('kabina_zhalt', (236, 182, 30), 81); cab('kabina_sin', (32, 82, 156), 82)
x, y, w, h = cell('masinno', 256, 128); noise(x, y, w, h, (232, 232, 226), 6, 90)   # машинното отделение: бели панели, жалюзи, прозорче, врата
for q in range(0, w, 32): dr.line([(x + q, y), (x + q, y + h)], fill=(200, 200, 196), width=2)
for k in range(3):
    q = x + 20 + k * 80; [dr.line([(q, y + 30 + r), (q + 44, y + 30 + r)], fill=(120, 122, 126), width=2) for r in range(0, 40, 6)]
dr.rectangle([x + 200, y + 60, x + 236, y + h], fill=(90, 94, 100)); dr.rectangle([x + 140, y + 80, x + 180, y + 104], fill=(70, 90, 110)); lit(x + 140, y + 80, x + 180, y + 104, WARM[0], G[1])
dn.rectangle([x + 206, y + 52, x + 230, y + 58], fill=(255, 240, 210)); streaks(x, y, w, h, 91, n=8, k=0.2); flood(x, y, w, h, 0.36, 0.2)
x, y, w, h = cell('prozh', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(50, 52, 56))   # прожектор (отпред): свети винаги
dr.ellipse([x + 6, y + 6, x + w - 6, y + h - 6], fill=(200, 206, 210)); dn.rectangle([x, y, x + w, y + h], fill=(60, 58, 54)); dn.ellipse([x + 4, y + 4, x + w - 4, y + h - 4], fill=(255, 250, 236))
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_cherv', (255, 50, 40)), ('svet_zhalt', (255, 186, 40)), ('svet_zelen', (60, 255, 110))):
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('pod_svet', 256, 256); noise(x, y, w, h, (150, 148, 142), 14, 95)   # бетон на двора под крана: денем — петна, нощем — светло петно
rs = np.random.RandomState(96)
for k in range(14): px, py = rs.randint(w - 40), rs.randint(h - 30); dr.ellipse([x + px, y + py, x + px + 20 + rs.randint(30), y + py + 10 + rs.randint(20)], fill=dk((150, 148, 142), 0.84))
for q in (40, 128, 216): dr.rectangle([x + q - 2, y, x + q + 2, y + h], fill=(232, 196, 40))   # жълтите линии на редовете
yy, xx = np.mgrid[0:h, 0:w]; r_ = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2); kk = np.clip(1.05 - r_, 0, 1) ** 1.2 * 0.85
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * kk[..., None] * np.array([1.0, 0.96, 0.86]); nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
newrow()
# ---------------------------------------------------------------- 4. метал, ръжда, бетон, гуми, релси, контейнери
for n_, c, amp in (('metal_tamen', (46, 48, 52), 8), ('metal_svetal', (170, 174, 178), 8), ('ruzhda', (128, 70, 40), 30), ('beton', (176, 174, 168), 12),
                   ('beton_tamen', (118, 118, 114), 12), ('asfalt', (64, 66, 68), 10), ('kabeli', (30, 30, 32), 4), ('kamak', (128, 124, 116), 30), ('gumi', (32, 32, 34), 6)):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, amp, 100 + len(n_))
    if n_ == 'ruzhda': streaks(x, y, w, h, 101, col=(90, 44, 24), n=10, k=0.5)
    if n_ == 'gumi': dr.ellipse([x + 14, y + 14, x + 50, y + 50], fill=(150, 152, 156)); dr.ellipse([x + 26, y + 26, x + 38, y + 38], fill=(60, 62, 66))   # джанта (страничната стена на колелото)
    if n_ == 'kamak':
        for k in range(10): rs = np.random.RandomState(110 + k); px, py = rs.randint(50), rs.randint(50); dr.line([(x + px, y + py), (x + px + rs.randint(14), y + py + rs.randint(-8, 8))], fill=(90, 88, 82), width=1)
    if n_ in ('beton', 'kamak'): flood(x, y, w, h, 0.28, 0.34)
x, y, w, h = cell('protektor', 64, 64); noise(x, y, w, h, (30, 30, 32), 4, 120); [dr.line([(x, y + r), (x + w, y + r + 6)], fill=(56, 56, 58), width=3) for r in range(-6, h, 10)]
x, y, w, h = cell('relsa', 64, 256); noise(x, y, w, h, (150, 148, 142), 10, 121)   # релсовият път: бетон + релса по средата (по дължината на клетката)
dr.rectangle([x + 26, y, x + 38, y + h], fill=(90, 92, 96)); dr.rectangle([x + 29, y, x + 35, y + h], fill=(196, 200, 204)); [dr.line([(x + 2, y + r), (x + w - 2, y + r)], fill=(130, 128, 122), width=1) for r in range(0, h, 32)]
for k in range(0, h, 64): dr.rectangle([x + 4, y + k, x + 10, y + k + 30], fill=(232, 196, 40)); dr.rectangle([x + w - 10, y + k + 32, x + w - 4, y + k + 62], fill=(232, 196, 40))
x, y, w, h = cell('zhalto_cherno', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(232, 186, 30))
for k in range(-h, w, 24): dr.polygon([(x + max(0, k), y + h), (x + min(w, k + 12), y + h), (x + min(w, k + 12 + h), y), (x + min(w, k + h), y)], fill=(24, 24, 26))
x, y, w, h = cell('kei', 128, 128); noise(x, y, w, h, (168, 166, 158), 14, 125)   # ръбът на кея/рампата: бетон с жълта ивица и гумени отбивачи
dr.rectangle([x, y, x + w, y + 10], fill=(232, 196, 40)); [dr.rectangle([x + q, y + 30, x + q + 14, y + 90], fill=(30, 30, 32)) for q in range(10, w, 40)]
streaks(x, y, w, h, 126, col=(80, 74, 66), n=8, k=0.3); flood(x, y, w, h, 0.3, 0.2)
for n_, c, txt in (('kont_sin', (30, 82, 150), 'EVKU'), ('kont_cherv', (170, 40, 34), 'EVKU'), ('kont_zelen', (40, 110, 70), 'PNTU'), ('kont_oranzh', (220, 110, 30), 'EVKU')):
    x, y, w, h = cell(n_, 192, 80); noise(x, y, w, h, c, 10, 130 + len(n_))   # контейнер (страничната стена 20'): ребра + надпис
    for q in range(4, w, 8): dr.line([(x + q, y + 4), (x + q, y + h - 4)], fill=dk(c, 0.72), width=2)
    dr.rectangle([x, y, x + w, y + 4], fill=dk(c, 0.6)); dr.rectangle([x, y + h - 4, x + w, y + h], fill=dk(c, 0.6)); dr.text((x + w - 70, y + 14), txt + ' 20' + str(len(n_)) + '41 5', font=F(10), fill=WHITE)
    streaks(x, y, w, h, 131 + len(n_), n=6, k=0.25)
newrow()
# ---------------------------------------------------------------- 5. зърнен терминал: силоз, кула (модули прозорци), галерия
x, y, w, h = cell('silo', 256, 256); noise(x, y, w, h, (196, 192, 180), 10, 140)   # силоз: кофраж (хоризонтални фуги), стичания, мръсно долу
for r in range(0, h, 16): dr.line([(x, y + r), (x + w, y + r)], fill=(176, 172, 160), width=1)
for q in range(0, w, 64): dr.line([(x + q, y), (x + q, y + h)], fill=(184, 180, 168), width=1)
grad(x, y + h - 30, x + w, y + h, (150, 146, 136), -20, 10); dr.rectangle([x + 120, y + 6, x + 126, y + h - 8], fill=(90, 92, 96))   # стълбата
for r in range(10, h, 8): dr.line([(x + 118, y + r), (x + 128, y + r)], fill=(70, 72, 76), width=1)
streaks(x, y, w, h, 141, col=(110, 100, 86), n=18, k=0.3); flood(x, y, w, h, 0.18, 0.6)   # нощем — прожекторите отдолу
x, y, w, h = cell('silo_vrah', 128, 128); noise(x, y, w, h, (170, 168, 160), 10, 142); dr.ellipse([x + 50, y + 50, x + 78, y + 78], fill=(90, 92, 96))
MW, MH = 96, 104
def kmod(n_, litv):   # модул на кулата/работилницата: бетон, лентов прозорец
    x, y, w, h = cell(n_, MW, MH); noise(x, y, w, h, (188, 184, 172), 8, 150 + len(n_) + (litv or 0)); rs = np.random.RandomState(151 + (litv or 9))
    dr.rectangle([x + 8, y + 26, x + w - 8, y + 70], fill=(60, 64, 70)); grad(x + 11, y + 29, x + w - 11, y + 67, (82, 104, 120), 26, -16)
    for q in (x + w // 3, x + 2 * w // 3): dr.line([(q, y + 26), (q, y + 70)], fill=(60, 64, 70), width=2)
    if litv is not None:
        a = np.zeros((38, w - 22, 3), np.float32); a[:] = ncol(litv); a *= np.linspace(1.0, 0.7, 38)[:, None, None]
        nig.paste(Image.fromarray(a.astype('uint8')), (x + 11, y + 29)); dg.rectangle([x + 11, y + 29, x + w - 12, y + 66], fill=G[litv])
        for k in range(rs.randint(1, 3)): px = x + 14 + rs.randint(w - 36); dn.rectangle([px, y + 50, px + 8, y + 66], fill=dk(ncol(litv), 0.45))
    dr.rectangle([x, y + h - 8, x + w, y + h], fill=(160, 156, 146)); streaks(x, y, w, h, 152 + len(n_), col=(110, 100, 86), n=5, k=0.25); flood(x, y, w, h, 0.16, 0.3)
for v in range(6): kmod(f'ku_m{v}', v)
for v in range(2): kmod(f'ku_t{v}', None)
x, y, w, h = cell('ku_stena', MW, MH); noise(x, y, w, h, (188, 184, 172), 8, 160); [dr.line([(x, y + r), (x + w, y + r)], fill=(170, 166, 156), width=1) for r in range(0, h, 16)]
streaks(x, y, w, h, 161, col=(110, 100, 86), n=6, k=0.25); flood(x, y, w, h, 0.16, 0.4)
x, y, w, h = cell('ku_lod', 2 * MW, 2 * MH)   # LOD блок 4 × 4 модула (по етажи)
rs = np.random.RandomState(165)
for r in range(4):
    v = [f'ku_m{rs.randint(6)}', 'ku_t0', f'ku_m{rs.randint(6)}', f'ku_m{rs.randint(6)}'][r]
    for q in range(4):
        sx, sy, sw, sh = rects[v]
        for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
for v, g in ((0, G[2]), (1, G[4])):   # галерията (транспортьорите): велпапе ламарина + лента прозорци (светят по групи)
    x, y, w, h = cell(f'galeria{v}', 256, 64); noise(x, y, w, h, (150, 154, 158), 8, 170 + v)
    for q in range(0, w, 6): dr.line([(x + q, y), (x + q, y + h)], fill=(126, 130, 134), width=2)
    dr.rectangle([x, y + 20, x + w, y + 36], fill=(60, 64, 70))
    for q in range(4, w, 32): dr.rectangle([x + q, y + 22, x + q + 24, y + 34], fill=(90, 112, 128)); lit(x + q, y + 22, x + q + 24, y + 34, WARM[v], g)
    streaks(x, y, w, h, 172 + v, n=8, k=0.3)
for n_, c in (('lamarina', (150, 154, 158)), ('lamarina_ruzh', (132, 92, 66)), ('lamarina_sin', (70, 100, 130))):
    x, y, w, h = cell(n_, 128, 128); noise(x, y, w, h, c, 10, 180 + len(n_))
    for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=dk(c, 0.8), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=add(c, 16), width=1)
    streaks(x, y, w, h, 181 + len(n_), n=12, k=0.35 if n_ != 'lamarina_ruzh' else 0.5)
newrow()
# ---------------------------------------------------------------- 6. фарът: кулата на ивици, фенерът (свети силно), лещата, парапет, къщата на пазача
x, y, w, h = cell('far_kula', 128, 256)   # 4 ивици (бяло/червено) от долу нагоре; по 1 прозорче в белите
for b in range(4):
    c = (236, 234, 226) if b % 2 == 0 else (190, 36, 30); y0 = y + h - (b + 1) * h // 4; noise(x, y0, w, h // 4, c, 8, 190 + b)
    if b % 2 == 0: dr.rectangle([x + 54, y0 + 20, x + 74, y0 + 44], fill=(60, 66, 72)); lit(x + 56, y0 + 22, x + 72, y0 + 42, WARM[0], G[1 + b // 2])
streaks(x, y, w, h, 194, col=(120, 110, 96), n=10, k=0.2); flood(x, y, w, h, 0.3, 0.5)
x, y, w, h = cell('fener', 128, 128); grad(x, y, x + w, y + h, (150, 170, 180), 30, -10)   # фенерът: стъкло с ромбова решетка; нощем — силно бяло-жълто
a = np.zeros((h, w, 3), np.float32); a[:] = (255, 250, 220); nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
for im, col in ((img, (40, 40, 44)), (nig, (200, 190, 150))):   # ромбовете — в отделно парче (да не излизат от клетката)
    sub = im.crop((x, y, x + w, y + h)); ds = ImageDraw.Draw(sub)
    for q in range(0, w + h, 24): ds.line([(q, 0), (q - h, h)], fill=col, width=2); ds.line([(q - h, 0), (q, h)], fill=col, width=2)
    im.paste(sub, (x, y))
x, y, w, h = cell('far_leshta', 64, 64); grad(x, y, x + w, y + h, (210, 220, 200), 20, -20)   # лещата на Френел (кръгове) — най-ярко
yy, xx = np.mgrid[0:h, 0:w]; r_ = np.hypot(xx - w / 2, yy - h / 2) / (w / 2); a = np.clip(1.2 - r_ * 0.5, 0, 1)[..., None] * np.array([255, 252, 236])
nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for rr in range(6, 32, 6): dr.ellipse([x + 32 - rr, y + 32 - rr, x + 32 + rr, y + 32 + rr], outline=(160, 176, 150), width=1)
x, y, w, h = cell('kupol_cherv', 128, 128); noise(x, y, w, h, (170, 36, 30), 12, 196); grad(x, y, x + w, y + h, (170, 36, 30), 20, -20)
for q in range(0, w, 16): dr.rectangle([x + q, y, x + q + 2, y + h], fill=(120, 26, 22))
x, y, w, h = cell('ograda', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(40, 42, 46)); [dr.rectangle([x + k, y, x + k + 2, y + h], fill=(200, 200, 196)) for k in range(0, w, 10)]   # парапет (тъмно отзад)
dr.rectangle([x, y, x + w, y + 5], fill=(220, 220, 214)); dr.rectangle([x, y + 22, x + w, y + 25], fill=(200, 200, 196))
def hmod(n_, litv, door=False):   # къщата на пазача: бяла мазилка, прозорец с капаци (или врата)
    x, y, w, h = cell(n_, MW, MH); noise(x, y, w, h, (238, 234, 222), 6, 200 + len(n_) + (litv or 0)); rs = np.random.RandomState(201 + (litv or 7))
    if door:
        dr.rectangle([x + 28, y + 24, x + 68, y + h], fill=(40, 76, 110)); dr.rectangle([x + 36, y + 32, x + 60, y + 52], fill=(90, 120, 140)); dr.ellipse([x + 42, y + 8, x + 54, y + 20], fill=(230, 220, 190))
        dn.ellipse([x + 36, y + 2, x + 60, y + 26], fill=(255, 214, 150)); dn.rectangle([x + 36, y + 32, x + 60, y + 52], fill=(255, 220, 160)); return
    dr.rectangle([x + 30, y + 26, x + 66, y + 76], fill=(60, 66, 72)); grad(x + 33, y + 29, x + 63, y + 73, (80, 104, 120), 26, -16)
    for q in (x + 14, x + 68): dr.rectangle([q, y + 26, q + 14, y + 76], fill=(40, 76, 110))
    dr.line([(x + 48, y + 26), (x + 48, y + 76)], fill=(236, 234, 226), width=2)
    if litv is not None:
        a = np.zeros((44, 30, 3), np.float32); a[:] = WARM[litv % 3]; nig.paste(Image.fromarray(a.astype('uint8')), (x + 33, y + 29)); dg.rectangle([x + 33, y + 29, x + 62, y + 72], fill=G[litv])
hmod('ka_m0', 1); hmod('ka_m1', 3); hmod('ka_t0', None); hmod('ka_vrata', None, door=True)
x, y, w, h = cell('keremidi', 128, 128); c = (164, 72, 50); noise(x, y, w, h, c, 14, 210)
for r in range(0, h, 10):
    dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.62), width=2)
    for k in range(((r // 10) % 2) * 5, w, 10): dr.arc([x + k - 5, y + r - 2, x + k + 5, y + r + 7], 0, 180, fill=dk(c, 1.2), width=1)
newrow()
# ---------------------------------------------------------------- 7. складът: ос 8 м × 9 м (цокъл, бетонни пиластри, ламарина, лента прозорци горе), врати с номера
SW, SH = 128, 144
def smod(n_, litv, door=None):
    x, y, w, h = cell(n_, SW, SH); rs = np.random.RandomState(220 + len(n_) + (litv or 0) + (door or 0))
    noise(x, y, w, h, (120, 132, 142), 8, 221 + len(n_))   # синьо-сива ламарина
    for q in range(0, w, 6): dr.line([(x + q, y), (x + q, y + h)], fill=(100, 110, 120), width=2)
    noise(x, y + h - 20, w, 20, (170, 166, 156), 10, 222); dr.line([(x, y + h - 20), (x + w, y + h - 20)], fill=(120, 118, 110), width=2)   # бетонен цокъл
    for q in (0, w - 10): noise(x + q, y, 10, h, (176, 172, 162), 8, 223 + q)   # пиластрите
    dr.rectangle([x + 14, y + 10, x + w - 14, y + 30], fill=(56, 60, 66)); grad(x + 16, y + 12, x + w - 16, y + 28, (86, 106, 120), 20, -10)   # лентата прозорци горе
    for q in range(x + 14, x + w - 14, 20): dr.line([(q, y + 10), (q, y + 30)], fill=(56, 60, 66), width=2)
    if litv is not None:
        a = np.zeros((16, w - 32, 3), np.float32); a[:] = ncol(litv); nig.paste(Image.fromarray(a.astype('uint8')), (x + 16, y + 12)); dg.rectangle([x + 16, y + 12, x + w - 17, y + 27], fill=G[litv])
    if door is not None:   # плъзгаща се врата 5 × 5,5 м с номер; лампа отгоре (свети винаги), пред вратата — осветено
        x0, x1, y0 = x + 24, x + w - 24, y + 56
        dr.rectangle([x0 - 4, y0 - 4, x1 + 4, y + h - 2], fill=(60, 62, 66)); dr.rectangle([x0, y0, x1, y + h - 2], fill=(206, 160, 40))
        for r in range(y0 + 8, y + h - 2, 10): dr.line([(x0, r), (x1, r)], fill=(170, 130, 30), width=2)
        dr.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y + h - 2)], fill=(120, 90, 20), width=2)
        dr.rectangle([x0 + 22, y0 + 14, x1 - 22, y0 + 44], fill=(246, 246, 240)); dr.text(((x0 + x1) // 2, y0 + 29), str(door), font=F(26), fill=(24, 24, 28), anchor='mm')
        dr.rectangle([x + w // 2 - 12, y + 40, x + w // 2 + 12, y + 46], fill=(40, 42, 46)); dn.rectangle([x + w // 2 - 10, y + 44, x + w // 2 + 10, y + 47], fill=(255, 246, 220))
        a = np.asarray(img.crop((x0, y0, x1, y + h - 2))).astype(np.float32) * np.linspace(0.75, 0.3, y + h - 2 - y0)[:, None, None] * np.array([1.0, 0.94, 0.82])
        nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0)); dn.text(((x0 + x1) // 2, y0 + 29), str(door), font=F(26), fill=(30, 30, 30), anchor='mm')
    streaks(x, y, w, h, 224 + len(n_) + (door or 0), col=(110, 70, 40), n=10, k=0.35)
for v in range(6): smod(f'sk_m{v}', v)
smod('sk_t0', None)
for d in range(1, 7): smod(f'sk_vrata{d}', G.index(G[d % 6]) if d % 2 else None, door=d)
x, y, w, h = cell('sk_lod', 256, 144)   # LOD: 4 оси (врати) в едно
for q, nm in enumerate(['sk_vrata1', 'sk_vrata2', 'sk_vrata3', 'sk_vrata4']):
    sx, sy, sw, sh = rects[nm]
    for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((64, 144), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * 64, y))
x, y, w, h = cell('sk_lod_m', 256, 144)
for q, nm in enumerate(['sk_m0', 'sk_t0', 'sk_m3', 'sk_m1']):
    sx, sy, sw, sh = rects[nm]
    for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((64, 144), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * 64, y))
x, y, w, h = cell('svetlinik', 64, 64); grad(x, y, x + w, y + h, (150, 176, 190), 20, -10); [dr.line([(x, y + r), (x + w, y + r)], fill=(200, 206, 210), width=2) for r in range(0, h, 16)]
a = np.zeros((h, w, 3), np.float32); a[:] = (255, 226, 176); a *= 0.55; nig.paste(Image.fromarray(a.astype('uint8')), (x, y)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G[3])

# нощем всичко останало — слабо (тъмно копие на дневния цвят ~10 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.10).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
