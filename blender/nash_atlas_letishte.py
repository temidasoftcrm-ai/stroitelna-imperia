# Атлас 2048² за НАШИТЕ летищни сгради (nash_letishte.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_letishte“ в играта (група letishte, по образеца на nashigrad.js).
# Alpha на нощната карта = 255 − група (свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (залите при изходите,
# входовете, табелите, кабината на кулата — зелено-бяло, прожекторите по пероните, стрехите с лампи, отворът на хангара);
# стъклените фасади — 6 групи (st_m0…m5; летището работи денонощно → групите са ниски, гаснат късно); t — тъмни.
# Летището е измислено: „ЛАСТОВИЦА“ (лого — стилизирана лястовица в кръг), код LST, изходи A1…A6, „ЛАСТОВИЦА ТЕХНИК“ (хангарът).
#   python3 nash_atlas_letishte.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'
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
def streaks(x, y, w, h, seed, col=(110, 110, 106), n=10, k=0.25):   # стичания (отгоре надолу)
    rs = np.random.RandomState(seed); a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32)
    for _ in range(n):
        px = rs.randint(w); L = rs.randint(h // 4, h); ww = rs.randint(1, 4); y0 = rs.randint(0, max(1, h - L))
        al = np.linspace(k, 0, L)[:, None, None] * (0.5 + rs.rand() * 0.5)
        a[y0:y0 + L, px:px + ww] = a[y0:y0 + L, px:px + ww] * (1 - al) + np.array(col) * al
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.94, 0.82)):
    # прожекторите: там, където нощната карта е празна, слагаме градиент от дневния цвят; alpha 255 (група 0 = винаги)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    nig.paste(Image.fromarray(np.clip(np.where(m, a * k, n), 0, 255).astype('uint8')), (x, y))
def lit(x0, y0, x1, y1, col, g):   # светещо поле в нощната карта (+ група)
    dn.rectangle([x0, y0, x1, y1], fill=col); dg.rectangle([x0, y0, x1, y1], fill=g)

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(200, 222, 255), (226, 238, 255), (180, 206, 246)]; WHITE = (246, 246, 240)
G = [20, 45, 70, 100, 140, 190]   # групите на st_m0…m5 (ниска група = гасне последна; летището не спи)
def ncol(v): return [WHITE, COOL[1], WARM[1], COOL[0], WARM[0], (236, 244, 236)][v]
MW, MH = 96, 104   # модул: една ос (3,5 м) × един етаж (4 м)
FRAME = (186, 192, 198)

def people(x0, y0, x1, y1, col, rs, n=None):   # силуети на пътници (по-тъмни) в светнатото стъкло
    for k in range(n if n is not None else rs.randint(1, 4)):
        px = x0 + rs.randint(max(1, x1 - x0 - 8)); hh = 10 + rs.randint(6)
        dn.rectangle([px, y1 - hh, px + 5, y1 - 1], fill=dk(col, 0.42)); dn.ellipse([px, y1 - hh - 5, px + 5, y1 - hh], fill=dk(col, 0.42))
        if rs.rand() < 0.4: dn.rectangle([px + 6, y1 - 6, px + 11, y1 - 1], fill=dk(col, 0.5))   # куфар
def curtain(x, y, w, h, litv, seed, base=(70, 110, 132), split=0.5):
    # окачена стъклена фасада: 2 × 2 стъкла, тънки светли профили; денем — отражение на небето; нощем — залата (таван с лампи, хора)
    rs = np.random.RandomState(seed)
    grad(x, y, x + w, y + h, base, 40, -14)
    for k in range(3):   # отражения (диагонални ивици)
        q = rs.randint(w); dr.line([(x + q, y), (x + q - h // 2, y + h)], fill=add(base, 26 + rs.randint(20)), width=3 + rs.randint(6))
    if rs.rand() < 0.5: dr.rectangle([x + rs.randint(w // 2), y + h - 24, x + w - 4, y + h - 6], fill=dk(base, 0.7))   # вътре — гишета/пейки
    if litv is not None:
        col = ncol(litv) if isinstance(litv, int) else litv[0]; g = G[litv] if isinstance(litv, int) else litv[1]
        a = np.zeros((h, w, 3), np.float32); a[:] = col; a *= np.linspace(1.0, 0.66, h)[:, None, None]
        nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=g)
        for q in range(8, w, 22): dn.rectangle([x + q, y + 3, x + q + 10, y + 6], fill=(255, 255, 250))   # лампите на тавана
        people(x + 2, y + 10, x + w - 2, y + h - 2, col, rs)
    for q in (0, int(w * split), w - 2): dr.rectangle([x + q, y, x + q + 2, y + h], fill=FRAME); dn.rectangle([x + q, y, x + q + 2, y + h], fill=(10, 10, 12)); dg.rectangle([x + q, y, x + q + 2, y + h], fill=0)
    for r in (0, h // 2, h - 3): dr.rectangle([x, y + r, x + w, y + r + 3], fill=FRAME); dn.rectangle([x, y + r, x + w, y + r + 3], fill=(10, 10, 12)); dg.rectangle([x, y + r, x + w, y + r + 3], fill=0)

# ---------------------------------------------------------------- 1. стъклени фасади (терминалите, основата на кулата): 6 светещи групи + 2 тъмни + вход + изход към ръкав + LOD
for v in range(6): x, y, w, h = cell(f'st_m{v}', MW, MH); curtain(x, y, w, h, v, 10 + v)
for v in range(2): x, y, w, h = cell(f'st_t{v}', MW, MH); curtain(x, y, w, h, None, 20 + v, base=(62, 100, 124) if v else (78, 116, 138))
x, y, w, h = cell('st_vhod', MW, MH); curtain(x, y, w, h, (WARM[1], 0), 30)   # входът: плъзгащи се врати, козирка с табела „ВХОД“ (свети винаги)
dr.rectangle([x + 14, y + 52, x + w - 14, y + h - 3], fill=(50, 70, 84)); dr.line([(x + w // 2, y + 52), (x + w // 2, y + h - 3)], fill=FRAME, width=3)
dn.rectangle([x + 14, y + 52, x + w - 14, y + h - 3], fill=(255, 236, 196)); people(x + 16, y + 56, x + w - 16, y + h - 3, (255, 236, 196), np.random.RandomState(31), 2)
for d_ in (dr, dn): d_.rectangle([x + 8, y + 30, x + w - 8, y + 46], fill=(28, 52, 92)); d_.text((x + w // 2, y + 38), 'ВХОД', font=F(12), fill=(255, 255, 255), anchor='mm')
x, y, w, h = cell('st_izhod', MW, MH); curtain(x, y, w, h, (WHITE, 0), 32)   # изходът към ръкава (airside): залата при изхода (свети винаги)
for d_ in (dr, dn): d_.rectangle([x + 4, y + 4, x + 40, y + 22], fill=(250, 200, 30)); d_.text((x + 22, y + 13), 'A', font=F(14), fill=(20, 20, 24), anchor='mm')
x, y, w, h = cell('st_lod', 2 * MW, 2 * MH)   # LOD блок 4 × 4 модула (по етажи)
rs = np.random.RandomState(40)
for r in range(4):
    v = [f'st_m{rs.randint(3)}', f'st_m{rs.randint(6)}', 'st_t0', f'st_m{rs.randint(6)}'][r]
    for q in range(4):
        sx, sy, sw, sh = rects[v]
        for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
x, y, w, h = cell('st_visoko', MW, 2 * MH)   # висока стена на главната зала (2 етажа без плоча): ромбова мрежа (диагрид) + залата
curtain(x, y, w, h, (WARM[1], 10), 41, base=(74, 114, 136))
for im, col in ((img, FRAME), (nig, (14, 14, 16))):
    sub = im.crop((x, y, x + w, y + h)); ds = ImageDraw.Draw(sub)
    for q in range(-h, w + h, 48): ds.line([(q, 0), (q + h // 2, h)], fill=col, width=3); ds.line([(q + h // 2, 0), (q, h)], fill=col, width=3)
    im.paste(sub, (x, y))
x, y, w, h = cell('st_tamno', 64, 64); grad(x, y, x + w, y + h, (40, 62, 78), 26, -10)   # тъмно стъкло (покривни фенери, ръкави)
dr.line([(x + 4, y + 8), (x + 30, y + 40)], fill=(90, 120, 140), width=3)
newrow()
# ---------------------------------------------------------------- 2. бели панели с лентов прозорец (крилата, основата на кулата, офисите на хангара)
def panel(n_, litv, seed):
    x, y, w, h = cell(n_, MW, MH); rs = np.random.RandomState(seed); noise(x, y, w, h, (226, 228, 228), 5, seed)
    for r in (0, h // 2): dr.line([(x, y + r), (x + w, y + r)], fill=(200, 204, 206), width=1)
    dr.line([(x, y), (x, y + h)], fill=(200, 204, 206), width=1)
    dr.rectangle([x + 6, y + 28, x + w - 6, y + 72], fill=(150, 156, 162)); grad(x + 8, y + 30, x + w - 8, y + 70, (74, 110, 132), 30, -12)
    for q in (x + w // 3, x + 2 * w // 3): dr.line([(q, y + 28), (q, y + 72)], fill=(150, 156, 162), width=2)
    dr.rectangle([x, y + 78, x + w, y + 84], fill=(40, 96, 168))   # синята ивица на летището
    if litv is not None:
        col = ncol(litv); a = np.zeros((40, w - 16, 3), np.float32); a[:] = col; a *= np.linspace(1.0, 0.7, 40)[:, None, None]
        nig.paste(Image.fromarray(a.astype('uint8')), (x + 8, y + 30)); dg.rectangle([x + 8, y + 30, x + w - 9, y + 69], fill=G[litv])
        for k in range(rs.randint(1, 3)): px = x + 12 + rs.randint(w - 30); dn.rectangle([px, y + 52, px + 8, y + 69], fill=dk(col, 0.45))
    for q in (x + w // 3, x + 2 * w // 3): dn.line([(q, y + 28), (q, y + 72)], fill=(0, 0, 0), width=2); dg.line([(q, y + 28), (q, y + 72)], fill=0, width=2)
    streaks(x, y, w, h, seed + 1, n=4, k=0.12)
for v in range(6): panel(f'pn_m{v}', v, 50 + v)
panel('pn_t0', None, 58); panel('pn_t1', None, 62)
x, y, w, h = cell('pn_stena', MW, MH); noise(x, y, w, h, (226, 228, 228), 5, 59); [dr.line([(x, y + r), (x + w, y + r)], fill=(200, 204, 206), width=1) for r in (0, h // 2)]
dr.rectangle([x, y + 78, x + w, y + 84], fill=(40, 96, 168)); streaks(x, y, w, h, 60, n=5, k=0.12)
x, y, w, h = cell('pn_lod', 2 * MW, 2 * MH)
for r in range(4):
    v = [f'pn_m{rs.randint(6)}', 'pn_t0', f'pn_m{rs.randint(6)}', f'pn_m{rs.randint(6)}'][r]
    for q in range(4):
        sx, sy, sw, sh = rects[v]
        for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
newrow()
# ---------------------------------------------------------------- 3. покриви, стрехи, колони
x, y, w, h = cell('pokriv_val', 256, 256); noise(x, y, w, h, (206, 210, 214), 8, 70)   # вълнообразният покрив: алуминий с прави фалцове (по v)
for q in range(0, w, 12): dr.line([(x + q, y), (x + q, y + h)], fill=(176, 182, 188), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(232, 236, 238), width=1)
for k in range(5): dr.rectangle([x + 40 + k * 44, y + 100, x + 52 + k * 44, y + 156], fill=(84, 120, 142))   # покривни фенери
streaks(x, y, w, h, 71, col=(150, 150, 146), n=12, k=0.15)
for k in range(5): lit(x + 40 + k * 44, y + 100, x + 52 + k * 44, y + 156, WARM[1], 30)
x, y, w, h = cell('pokriv_bql', 128, 128); noise(x, y, w, h, (214, 218, 222), 6, 72)   # гладка бяла мембрана (наклонения покрив на малкия)
for q in range(0, w, 32): dr.line([(x + q, y), (x + q, y + h)], fill=(196, 200, 204), width=1)
x, y, w, h = cell('pokriv_ploski', 128, 128); noise(x, y, w, h, (150, 150, 146), 22, 73)   # плосък покрив: чакъл
x, y, w, h = cell('hvac', 128, 64); noise(x, y, w, h, (176, 180, 184), 6, 74)   # климатична станция (отгоре): вентилатори
for k in range(3): cx_ = x + 22 + k * 42; dr.ellipse([cx_ - 16, y + 16, cx_ + 16, y + 48], fill=(60, 64, 70)); dr.ellipse([cx_ - 4, y + 28, cx_ + 4, y + 36], fill=(150, 154, 158))
x, y, w, h = cell('streha', 128, 128); noise(x, y, w, h, (176, 128, 84), 10, 75)   # стрехата отдолу: дървени летви + лампи (свети винаги)
for r in range(0, h, 8): dr.line([(x, y + r), (x + w, y + r)], fill=(140, 98, 62), width=2)
for q in range(16, w, 32):
    for r in range(16, h, 32): dr.ellipse([x + q - 4, y + r - 4, x + q + 4, y + r + 4], fill=(240, 236, 220))
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.45; nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
for q in range(16, w, 32):
    for r in range(16, h, 32): dn.ellipse([x + q - 6, y + r - 6, x + q + 6, y + r + 6], fill=(255, 244, 214))
x, y, w, h = cell('kolona', 64, 128); grad(x, y, x + w, y + h, (226, 228, 230), 10, -14); dr.rectangle([x + 28, y, x + 36, y + h], fill=(246, 246, 246))
x, y, w, h = cell('parapet', 128, 32); noise(x, y, w, h, (218, 220, 222), 5, 76); dr.rectangle([x, y + h - 6, x + w, y + h], fill=(160, 166, 172))
x, y, w, h = cell('trotoar', 128, 128); noise(x, y, w, h, (176, 172, 164), 12, 77)   # настилката под козирката: нощем — светло петно (свети винаги)
for q in range(0, w, 16): dr.line([(x + q, y), (x + q, y + h)], fill=(156, 152, 146), width=1)
for r in range(0, h, 16): dr.line([(x, y + r), (x + w, y + r)], fill=(156, 152, 146), width=1)
yy, xx = np.mgrid[0:h, 0:w]; r_ = np.abs(yy - h / 2) / (h / 2); kk = np.clip(1.0 - r_ * 0.7, 0, 1) * 0.7
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * kk[..., None] * np.array([1.0, 0.95, 0.85]); nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
newrow()
# ---------------------------------------------------------------- 4. табели и лого „ЛАСТОВИЦА“ (свети винаги)
def swallow(d, cx_, cy_, r, fg, bg):   # стилизирана лястовица в кръг: тяло-стрела, две крила-сърпове, раздвоена опашка
    d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=fg); d.ellipse([cx_ - r + 3, cy_ - r + 3, cx_ + r - 3, cy_ + r - 3], fill=bg)
    k = r / 40.0; P = lambda pts: [(cx_ + px * k, cy_ + py * k) for px, py in pts]
    d.polygon(P([(-30, 6), (-4, -2), (24, -14), (30, -12), (8, 2), (-2, 6), (16, 22), (6, 22), (-8, 10), (-26, 12)]), fill=fg)   # крило + тяло
    d.polygon(P([(-6, 0), (-20, -24), (-10, -26), (2, -4)]), fill=fg)   # горното крило
    d.polygon(P([(-26, 12), (-34, 26), (-28, 14), (-38, 18), (-30, 8)]), fill=fg)   # опашката
BLUE = (28, 64, 128); YEL = (250, 200, 30)
SIGNS = [('logo_ime', 'ЛАСТОВИЦА', BLUE, WHITE, 512, 96, True), ('logo_ime_en', 'LASTOVITSA AIRPORT · LST', WHITE, BLUE, 512, 96, True),
         ('n_zamin', 'ЗАМИНАВАЩИ · DEPARTURES', (30, 32, 38), YEL, 512, 64, False), ('n_prist', 'ПРИСТИГАЩИ · ARRIVALS', (30, 32, 38), YEL, 512, 64, False),
         ('n_angar', 'ЛАСТОВИЦА ТЕХНИК', BLUE, WHITE, 512, 96, True), ('n_kula', 'ЛАСТОВИЦА · КУЛА', (236, 238, 240), BLUE, 512, 64, True)]
for n_, t, bg, fg, W_, H_, logo in SIGNS:
    x, y, w, h = cell(n_, W_, H_); noise(x, y, w, h, bg, 6, 80 + len(n_))
    for d in (dr, dn):
        light = sum(bg) > 500; nbg = dk(bg, 0.85) if light else dk(bg, 0.35)   # светлата табела нощем свети цялата (тъмни букви), тъмната — буквите
        if d is dn: d.rectangle([x, y, x + w, y + h], fill=nbg)
        tx0 = x + 10
        if logo: swallow(d, x + h // 2 + 4, y + h // 2, h // 2 - 8, fg, bg if d is dr else nbg); tx0 = x + h + 8
        elif n_ in ('n_zamin', 'n_prist'):   # пиктограма: самолет нагоре/надолу
            cx_, cy_ = x + 34, y + h // 2; s_ = -1 if n_ == 'n_zamin' else 1
            d.polygon([(cx_ - 20, cy_ + 10 * s_), (cx_ + 20, cy_ - 10 * s_), (cx_ + 24, cy_ - 6 * s_), (cx_ - 14, cy_ + 16 * s_)], fill=fg); d.polygon([(cx_ - 2, cy_), (cx_ - 12, cy_ - 16), (cx_ - 4, cy_ - 16), (cx_ + 8, cy_ - 2)], fill=fg)
            tx0 = x + 66
        f_ = fit(t, x + w - tx0 - 8, 60, h=h); d.text(((tx0 + x + w - 8) // 2, y + h // 2), t, font=f_, fill=fg if (d is dr or light) else add(fg, 10), anchor='mm')
for i in range(6):   # изходите A1…A6 (жълто на тъмно) — над вратите към ръкавите
    x, y, w, h = cell(f'n_gate{i + 1}', 96, 48)
    for d in (dr, dn): d.rectangle([x, y, x + w, y + h], fill=YEL if d is dr else (255, 210, 60)); d.text((x + w // 2, y + h // 2), f'A{i + 1}', font=F(30), fill=(20, 20, 24), anchor='mm')
x, y, w, h = cell('logo_kv', 128, 128)   # квадратното лого (кулата, хангарът, опашките на ръкавите)
for d in (dr, dn): d.rectangle([x, y, x + w, y + h], fill=BLUE if d is dr else dk(BLUE, 0.5)); swallow(d, x + 64, y + 64, 56, WHITE, BLUE if d is dr else dk(BLUE, 0.5))
newrow()
# ---------------------------------------------------------------- 5. ръкавите (пътнически мостове): стена с прозорчета, глава с гумен маншон, колона, колела
x, y, w, h = cell('rk_strana', 256, 64); noise(x, y, w, h, (214, 216, 218), 5, 90)   # гофрирана стена (ребра), лента прозорчета (свети винаги — хората вървят)
for q in range(0, w, 6): dr.line([(x + q, y), (x + q, y + h)], fill=(190, 194, 198), width=2)
dr.rectangle([x, y + 22, x + w, y + 38], fill=(150, 156, 162))
for q in range(6, w, 24): dr.rectangle([x + q, y + 24, x + q + 16, y + 36], fill=(70, 100, 122)); lit(x + q, y + 24, x + q + 16, y + 36, WARM[1], 0)
dr.rectangle([x, y + 52, x + w, y + 58], fill=(40, 96, 168)); streaks(x, y, w, h, 91, n=8, k=0.15)
x, y, w, h = cell('rk_glava', 128, 128); noise(x, y, w, h, (200, 202, 204), 5, 92)   # главата: маншонът (черен, акордеон) + стъкло на оператора
dr.rectangle([x + 10, y + 10, x + w - 10, y + h - 10], fill=(34, 34, 36))
for r in range(14, h - 10, 8): dr.line([(x + 10, y + r), (x + w - 10, y + r)], fill=(60, 60, 62), width=2)
dr.rectangle([x + 34, y + 30, x + w - 34, y + h - 24], fill=(255, 244, 214)); dn.rectangle([x + 34, y + 30, x + w - 34, y + h - 24], fill=(255, 236, 190))   # вратата (светла)
x, y, w, h = cell('rk_rotonda', 128, 128); noise(x, y, w, h, (206, 208, 210), 5, 93); dr.rectangle([x, y + 40, x + w, y + 60], fill=(70, 100, 122))
for q in range(0, w, 32): lit(x + q + 4, y + 42, x + q + 24, y + 58, WARM[0], 0)
dr.rectangle([x, y + 96, x + w, y + 102], fill=(40, 96, 168))
x, y, w, h = cell('rk_pod', 64, 64); noise(x, y, w, h, (70, 72, 76), 8, 94)
x, y, w, h = cell('gumi', 64, 64); noise(x, y, w, h, (32, 32, 34), 6, 95); dr.ellipse([x + 14, y + 14, x + 50, y + 50], fill=(150, 152, 156)); dr.ellipse([x + 26, y + 26, x + 38, y + 38], fill=(60, 62, 66))
newrow()
# ---------------------------------------------------------------- 6. хангарът: дъговиден покрив, гофрирани стени, голямата плъзгаща се врата, отворът (свети винаги)
x, y, w, h = cell('an_pokriv', 256, 256); noise(x, y, w, h, (188, 194, 200), 8, 100)   # по v — по дъгата; фалцове по дъгата, 2 ивици поликарбонат
for q in range(0, w, 10): dr.line([(x + q, y), (x + q, y + h)], fill=(160, 166, 172), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(214, 218, 222), width=1)
for r0 in (70, 170): dr.rectangle([x, y + r0, x + w, y + r0 + 16], fill=(196, 212, 214)); lit(x, y + r0, x + w, y + r0 + 16, (255, 230, 180), 60)
streaks(x, y, w, h, 101, col=(130, 130, 126), n=16, k=0.18)
x, y, w, h = cell('an_stena', 128, 128); noise(x, y, w, h, (150, 160, 170), 8, 102)   # страничната стена: синьо-сива ламарина, горе — лента прозорци
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(128, 138, 148), width=2)
dr.rectangle([x, y + 10, x + w, y + 30], fill=(60, 70, 80))
for q in range(4, w, 24): dr.rectangle([x + q, y + 12, x + q + 18, y + 28], fill=(110, 140, 160)); lit(x + q, y + 12, x + q + 18, y + 28, WARM[0], 70)
noise(x, y + h - 18, w, 18, (160, 158, 150), 8, 103); streaks(x, y, w, h, 104, col=(100, 90, 80), n=10, k=0.25)
x, y, w, h = cell('an_frontal', 128, 128); noise(x, y, w, h, (150, 160, 170), 8, 105)   # челото над вратата: ламарина + лого (по-долу отделно)
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(128, 138, 148), width=2)
streaks(x, y, w, h, 106, col=(100, 90, 80), n=8, k=0.2); flood(x, y, w, h, 0.12, 0.3)
x, y, w, h = cell('an_vrata', 256, 128)   # 4 крила на плъзгащата се врата (сини, с ребра, жълто-черен ръб долу), номерът „2“
for k in range(4):
    x0 = x + k * 64; noise(x0, y, 64, h, (70, 100, 140), 8, 107 + k)
    for r in range(0, h, 10): dr.line([(x0, y + r), (x0 + 64, y + r)], fill=(56, 84, 120), width=2)
    dr.rectangle([x0, y, x0 + 2, y + h], fill=(30, 40, 56)); dr.rectangle([x0 + 8, y + 10, x0 + 56, y + 26], fill=(100, 130, 150))   # прозорче
for k in range(-16, w, 16): dr.polygon([(x + max(0, k), y + h), (x + min(w, k + 8), y + h), (x + min(w, k + 16), y + h - 8), (x + min(w, k + 8), y + h - 8)], fill=(24, 24, 26))
dr.rectangle([x, y + h - 9, x + w, y + h - 8], fill=(232, 186, 30)); [dr.text((x + q, y + 62), '2', font=F(44), fill=(246, 246, 240), anchor='mm') for q in (32, w - 32)]   # номерът — на крайните крила (средата е отворът)
streaks(x, y, w, h, 111, col=(60, 60, 56), n=10, k=0.2); flood(x, y, w, h, 0.18, 0.34)
x, y, w, h = cell('an_otvor', 128, 128)   # отворът (вътре): под, самолет в сянка, лампи на тавана; нощем — топло (свети винаги)
grad(x, y, x + w, y + h, (46, 50, 56), 0, 20); dr.rectangle([x, y + h - 24, x + w, y + h], fill=(120, 120, 116))
dr.polygon([(x + 10, y + 90), (x + 118, y + 84), (x + 118, y + 96), (x + 10, y + 102)], fill=(170, 176, 182)); dr.polygon([(x + 80, y + 88), (x + 100, y + 40), (x + 112, y + 40), (x + 104, y + 88)], fill=(190, 196, 202))   # фюзелаж + кил
for q in range(10, w, 28): dr.rectangle([x + q, y + 6, x + q + 16, y + 10], fill=(220, 220, 210))
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 1.5 * np.array([1.0, 0.9, 0.72]) + np.array([30, 24, 14]); nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for q in range(10, w, 28): dn.rectangle([x + q, y + 4, x + q + 16, y + 12], fill=(255, 250, 230))
newrow()
# ---------------------------------------------------------------- 7. контролната кула: стъбло, кабина (зелено-бяло нощем, винаги), техническият етаж, покрив
x, y, w, h = cell('kl_stablo', 128, 256); noise(x, y, w, h, (226, 226, 222), 6, 120)   # бетон с хоризонтални фуги + вертикална лента прозорци (стълбището)
for r in range(0, h, 16): dr.line([(x, y + r), (x + w, y + r)], fill=(206, 206, 200), width=1)
dr.rectangle([x + 56, y + 6, x + 72, y + h - 6], fill=(64, 90, 110))
for r in range(10, h - 6, 16): lit(x + 58, y + r, x + 70, y + r + 10, WARM[0], 120)
dr.rectangle([x, y + h - 26, x + w, y + h - 20], fill=(40, 96, 168)); streaks(x, y, w, h, 121, n=12, k=0.18); flood(x, y, w, h, 0.12, 0.42)
x, y, w, h = cell('kl_kabina', 128, 128); grad(x, y, x + w, y + h, (60, 104, 100), 40, -10)   # наклонено зелено стъкло, пултовете, силуетите на ръководителите
for q in (0, 42, 85, 126): dr.rectangle([x + q, y, x + q + 2, y + h], fill=(220, 224, 226))
dr.rectangle([x, y + h - 30, x + w, y + h], fill=(48, 56, 60)); dr.line([(x + 8, y + 10), (x + 40, y + 60)], fill=(130, 170, 166), width=3)
a = np.zeros((h, w, 3), np.float32); a[:] = (200, 255, 220); a *= np.linspace(1.0, 0.75, h)[:, None, None]; nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
for q in range(6, w, 22): dn.rectangle([x + q, y + h - 34, x + q + 14, y + h - 24], fill=(255, 255, 255)); dn.rectangle([x + q + 3, y + h - 52, x + q + 9, y + h - 34], fill=(70, 110, 90))   # мониторите + хората
for q in (0, 42, 85, 126): dn.rectangle([x + q, y, x + q + 2, y + h], fill=(20, 30, 26))
x, y, w, h = cell('kl_tehnika', 128, 64); noise(x, y, w, h, (60, 66, 72), 6, 122)   # техническият етаж под кабината: тъмна лента + малки прозорци
for q in range(6, w, 20): dr.rectangle([x + q, y + 24, x + q + 10, y + 36], fill=(110, 130, 140)); lit(x + q, y + 24, x + q + 10, y + 36, COOL[0], 40)
dr.rectangle([x, y, x + w, y + 6], fill=(220, 224, 226)); dr.rectangle([x, y + h - 6, x + w, y + h], fill=(220, 224, 226))
x, y, w, h = cell('kl_pokriv', 64, 64); noise(x, y, w, h, (90, 94, 100), 8, 123); dr.ellipse([x + 20, y + 20, x + 44, y + 44], fill=(200, 204, 208))
x, y, w, h = cell('ograda', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(40, 42, 46)); [dr.rectangle([x + k, y, x + k + 2, y + h], fill=(200, 200, 196)) for k in range(0, w, 10)]
dr.rectangle([x, y, x + w, y + 5], fill=(220, 220, 214)); dr.rectangle([x, y + 22, x + w, y + 25], fill=(200, 200, 196))
x, y, w, h = cell('radom', 64, 64); grad(x, y, x + w, y + h, (240, 240, 236), 10, -20); dr.line([(x, y + 32), (x + w, y + 32)], fill=(210, 210, 206), width=2)
newrow()
# ---------------------------------------------------------------- 8. светлини, прожектори, материали
x, y, w, h = cell('prozh', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(50, 52, 56))   # прожектор (отпред): свети винаги
for q in (6, 34):
    for r in (6, 34): dr.rectangle([x + q, y + r, x + q + 24, y + r + 24], fill=(200, 206, 210))
dn.rectangle([x, y, x + w, y + h], fill=(70, 66, 60))
for q in (6, 34):
    for r in (6, 34): dn.rectangle([x + q, y + r, x + q + 24, y + r + 24], fill=(255, 250, 236))
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_cherv', (255, 50, 40)), ('svet_zelen', (60, 255, 110)), ('svet_sin', (60, 120, 255))):
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
for n_, c, amp in (('metal_tamen', (46, 48, 52), 8), ('metal_svetal', (176, 180, 184), 8), ('beton', (184, 182, 176), 12), ('beton_tamen', (124, 124, 120), 12),
                   ('asfalt', (64, 66, 68), 10), ('bql', (236, 238, 238), 4), ('sin', (40, 96, 168), 6)):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, amp, 130 + len(n_))
    if n_ == 'beton': flood(x, y, w, h, 0.24, 0.3)
x, y, w, h = cell('zhalto_cherno', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(232, 186, 30))
for k in range(-h, w, 24): dr.polygon([(x + max(0, k), y + h), (x + min(w, k + 12), y + h), (x + min(w, k + 12 + h), y), (x + min(w, k + h), y)], fill=(24, 24, 26))
x, y, w, h = cell('cherveno_bqlo', 128, 32)   # маркировка на мачтите (червено/бяло)
for k in range(4): dr.rectangle([x + k * 32, y, x + k * 32 + 31, y + h], fill=(206, 40, 32) if k % 2 == 0 else (240, 240, 236))

# нощем всичко останало — слабо (тъмно копие на дневния цвят ~10 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.10).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
