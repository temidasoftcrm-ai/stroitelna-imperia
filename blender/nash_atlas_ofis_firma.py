# Атлас 2048² за НАШИЯ офис на фирмата на играча по нива (nash_ofis.py, ofis_l1…ofis_l10) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# (nash_atlas_ofis.py е друг — за офисите/търговските центрове в града; този е само за централата „СТРОИТЕЛНА ИМПЕРИЯ“.)
# Един атлас + нощна карта RGBA → един материал „nash_ofis_firma“. Alpha на нощната карта = 255 − група (както nash_atlas_obshtestveni.py):
# 255 = свети винаги (табела „СТРОИТЕЛНА ИМПЕРИЯ“, логото, лобито, входът, осветеният връх/корона, прожекторите по фасадата на 8–10);
# прозорците — 6 групи (m0…m5), генераторът ги подрежда по етажи и блокове; t0/t1 — тъмни.
# Една марка: синьо стъкло + светъл камък + златист акцент. Фасадни модули „една ос × един етаж“ (96 × 104 px) в 5 облика:
#   ks — светъл камък с пробити прозорци (ниските нива, подиумите), sg — синя стъклена окачена фасада със златна линия при плочата,
#   kg — камък + стъкло (каменни пиластри, стъкло между тях), kv — същото, но камъкът е осветен от прожектори (върхът на 8–10),
#   kn — контейнер (бяла трапецовидна ламарина, синя ивица) за ниво 1.
#   python3 nash_atlas_ofis_firma.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf'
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
def blocks(x, y, w, h, col, seed, bh=13):
    noise(x, y, w, h, col, 9, seed); j = dk(col, 0.86)
    for r in range(0, h, bh):
        dr.line([(x, y + r), (x + w, y + r)], fill=j, width=1)
        for k in range(((r // bh) % 2) * 16, w, 32): dr.line([(x + k, y + r), (x + k, y + min(h, r + bh))], fill=j, width=1)
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.9, 0.72)):
    # прожекторите: където нощната карта е празна (камъкът) — топъл градиент от дневния цвят; alpha 255 (група 0)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    nig.paste(Image.fromarray(np.clip(np.where(m, a * k, n), 0, 255).astype('uint8')), (x, y))

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(206, 226, 255), (228, 240, 255), (186, 210, 248)]; WHITE = (246, 246, 240)
NCOL = [COOL[0], WARM[1], WHITE, COOL[1], WARM[0], COOL[2]]   # офис: студено-бяло + топло
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5 (ниска група = гасне последна)
STONE = (226, 219, 200); BLUE = (40, 84, 138); GOLD = (214, 172, 80); NAVY = (22, 42, 82)

def pane(x0, y0, x1, y1, col, g, rs):   # светнал прозорец: таван с лампи, хора/бюра (по-тъмни)
    if x1 - x0 < 3 or y1 - y0 < 3: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(1.0, 0.74, y1 - y0)[:, None, None]
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0)); dg.rectangle([x0, y0, x1 - 1, y1 - 1], fill=g)
    dn.rectangle([x0, y0, x1 - 1, y0 + max(1, (y1 - y0) // 10)], fill=add(col, 10))
    for k in range(rs.randint(1, 3)):
        px = x0 + rs.randint(max(1, x1 - x0 - 9)); hh = 5 + rs.randint(max(2, (y1 - y0) // 3))
        dn.rectangle([px, y1 - hh, px + 9, y1 - 1], fill=dk(col, 0.45))
def glass(x0, y0, x1, y1, lit, rs, muntin=None, mcol=(200, 206, 212), base=(56, 98, 142), blinds=False):
    grad(x0, y0, x1, y1, base, 38, -18)   # синьо стъкло: отражение на небето отгоре
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=add(base, 64), width=2)
    if blinds and rs.rand() < 0.5: dr.rectangle([x0, y0, x1, y0 + (y1 - y0) // 4], fill=(170, 178, 186))
    if lit: pane(x0, y0, x1 + 1, y1 + 1, lit[0], lit[1], rs)
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2); dg.line([(xx, y0), (xx, y1)], fill=0, width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2); dg.line([(x0, yy), (x1, yy)], fill=0, width=2)

STY = ['ks', 'sg', 'kg', 'kv', 'kn']
MW, MH = 96, 104
def corrug(x, y, w, h, col, seed, step=8):   # трапецовидна ламарина (вертикални ребра)
    noise(x, y, w, h, col, 5, seed)
    for k in range(0, w, step): dr.rectangle([x + k, y, x + k + 2, y + h], fill=dk(col, 0.84)); dr.line([(x + k + 4, y), (x + k + 4, y + h)], fill=add(col, 10), width=1)
def wall_fill(st, x, y, w, h, seed):
    if st in ('ks', 'kg', 'kv'): blocks(x, y, w, h, STONE, seed, bh=26)
    elif st == 'sg': grad(x, y, x + w, y + h, (52, 92, 134), 26, -14)
    else: corrug(x, y, w, h, (234, 236, 238), seed); dr.rectangle([x, y + h - 14, x + w, y + h - 4], fill=BLUE)
def modul(st, x, y, w, h, lit, seed):
    rs = np.random.RandomState(seed); X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    wall_fill(st, x, y, w, h, seed)
    if st == 'ks':   # пробит прозорец в камъка: тъмна рамка, златен перваз
        x0, x1, y0, y1 = X(.16), X(.84), Y(.16), Y(.8)
        dr.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=(60, 66, 74)); glass(x0, y0, x1, y1, lit, rs, {'v': [0.5], 'h': [0.75]}, (60, 66, 74), blinds=True)
        dr.rectangle([x0 - 6, y1 + 3, x1 + 6, y1 + 6], fill=GOLD)
    elif st == 'sg':   # стъклена стена до 0,82, тъмносин парапет със златна линия, профили
        glass(x, y, x + w, Y(.82), lit, rs, None)
        grad(x, Y(.82), x + w, y + h, NAVY, 10, -6); dr.rectangle([x, Y(.82), x + w, Y(.82) + 2], fill=GOLD)
        for q in (0, w // 2, w - 2): dr.rectangle([x + q, y, x + q + 2, y + h], fill=(190, 198, 206)); dn.rectangle([x + q, y, x + q + 2, y + h], fill=(0, 0, 0)); dg.rectangle([x + q, y, x + q + 2, y + h], fill=0)
    elif st in ('kg', 'kv'):   # каменни пиластри по краищата, стъкло между тях, каменен парапет долу
        x0, x1, y0, y1 = X(.17), X(.83), Y(.04), Y(.84)
        glass(x0, y0, x1, y1, lit, rs, {'v': [0.5]}, (178, 186, 194))
        dr.rectangle([x0, y1, x1, y + h], fill=dk(STONE, 0.95)); dr.rectangle([x0, y1, x1, y1 + 2], fill=GOLD)
        dr.line([(x0, y), (x0, y + h)], fill=dk(STONE, 0.78), width=1); dr.line([(x1, y), (x1, y + h)], fill=dk(STONE, 0.78), width=1)
        if st == 'kv': flood(x, y, w, h, 0.62, 0.3)   # прожекторите отгоре надолу по камъка (короната)
    else:   # контейнер: прозорец с решетка
        x0, x1, y0, y1 = X(.22), X(.78), Y(.26), Y(.66)
        dr.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=(90, 96, 104)); glass(x0, y0, x1, y1, lit, rs, {'v': [0.33, 0.66]}, (120, 126, 132), blinds=True)

# ---------------------------------------------------------------- модулите: 5 облика × (6 светещи групи + 2 тъмни), гладка стена
for si, st in enumerate(STY):
    for v in range(6):
        x, y, w, h = cell(f'{st}_m{v}', MW, MH); modul(st, x, y, w, h, (NCOL[v], G[v]), 100 + si * 10 + v)
    for v in range(2):
        x, y, w, h = cell(f'{st}_t{v}', MW, MH); modul(st, x, y, w, h, None, 170 + si * 10 + v)
    x, y, w, h = cell(f'{st}_stena', MW, MH); wall_fill(st, x, y, w, h, 300 + si)
    if st == 'kv': flood(x, y, w, h, 0.62, 0.3)
    newrow()
# ---------------------------------------------------------------- партер (1 ос × ~4–5 м): p0 лоби (свети винаги), p1 кабинет (група 150), p2 тъмно; входът
for si, st in enumerate(['ks', 'sg', 'kg']):
    for v, lit in enumerate([((255, 236, 200), 0), (NCOL[3], 150), None]):
        x, y, w, h = cell(f'{st}_p{v}', MW, 136); rs = np.random.RandomState(400 + si * 5 + v)
        if st == 'sg': grad(x, y, x + w, y + h, NAVY, 10, -6)
        else: blocks(x, y, w, h, dk(STONE, 0.97), 400 + v, bh=17)
        x0, x1 = (x + 3, x + w - 3) if st == 'sg' else (x + 10, x + w - 10)
        dr.rectangle([x0 - 2, y + 16, x1 + 2, y + h - 4], fill=(48, 52, 58)); glass(x0 + 1, y + 18, x1 - 1, y + h - 6, lit, rs, {'v': [0.5], 'h': [0.18]}, (48, 52, 58))
        dr.rectangle([x, y + 6, x + w, y + 12], fill=GOLD); dn.rectangle([x, y + 9, x + w, y + 12], fill=(120, 96, 50) if lit and lit[1] == 0 else (0, 0, 0))
    x, y, w, h = cell(f'{st}_vrata', MW, 136); rs = np.random.RandomState(500 + si)   # стъклена врата със златна рамка, лампи — свети винаги
    if st == 'sg': grad(x, y, x + w, y + h, NAVY, 10, -6)
    else: blocks(x, y, w, h, dk(STONE, 0.97), 500 + si, bh=17)
    dr.rectangle([x + 8, y + 22, x + w - 8, y + h], fill=GOLD); glass(x + 12, y + 26, x + w - 12, y + h - 2, ((255, 240, 212), 0), rs, {'v': [0.5], 'h': [0.2]}, GOLD)
    dr.rectangle([x + 2, y + 6, x + w - 2, y + 18], fill=NAVY); dn.rectangle([x + 10, y + 14, x + w - 10, y + 18], fill=(255, 246, 226))
newrow()
x, y, w, h = cell('kn_vrata', MW, MH); corrug(x, y, w, h, (234, 236, 238), 520); dr.rectangle([x, y + h - 14, x + w, y + h - 4], fill=BLUE)   # вратата на контейнера (свети прозорчето и лампата)
dr.rectangle([x + 26, y + 18, x + w - 26, y + h], fill=(96, 102, 110)); dr.rectangle([x + 34, y + 26, x + w - 34, y + 50], fill=(70, 100, 130)); dn.rectangle([x + 34, y + 26, x + w - 34, y + 50], fill=(255, 230, 190))
dr.rectangle([x + 40, y + 6, x + w - 40, y + 13], fill=(240, 240, 230)); dn.rectangle([x + 38, y + 5, x + w - 38, y + 14], fill=(255, 246, 220)); dr.ellipse([x + w - 36, y + 60, x + w - 31, y + 65], fill=GOLD)
x, y, w, h = cell('kn_krov', 128, 64); corrug(x, y, w, h, (214, 216, 218), 521, 10)
newrow()
# ---------------------------------------------------------------- LOD блокове 4 оси × 4 етажа (редовете — по етажи)
for si, st in enumerate(STY):
    x, y, w, h = cell(f'{st}_lod', 4 * MW // 2, 4 * MH // 2); rs = np.random.RandomState(1000 + si)
    for r in range(4):
        v = [f'm{rs.randint(6)}', f'm{rs.randint(6)}', 't0', f'm{rs.randint(6)}'][r]
        for q in range(4):
            sx, sy, sw, sh = rects[f'{st}_{v if q != 3 or r % 2 else "t1"}']
            for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
newrow()
# ---------------------------------------------------------------- марката: табели, лого (свети винаги)
def logo_draw(d, x, y, s, night=False):   # емблемата: синьо кръгче, златен пръстен, кула + кран, „СИ“
    cx_, cy_ = x + s / 2, y + s / 2; r = s / 2 - 2
    d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=NAVY if not night else (30, 60, 120)); d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], outline=GOLD if not night else (255, 214, 110), width=max(2, int(s * 0.05)))
    g_ = GOLD if not night else (255, 214, 110); k = s / 128
    d.rectangle([cx_ - 12 * k, cy_ - 34 * k, cx_ + 4 * k, cy_ + 22 * k], fill=g_)   # кулата
    for q in range(5): d.rectangle([cx_ - 9 * k, cy_ - 30 * k + q * 10 * k, cx_ + 1 * k, cy_ - 26 * k + q * 10 * k], fill=NAVY)
    d.rectangle([cx_ + 10 * k, cy_ - 40 * k, cx_ + 14 * k, cy_ + 22 * k], fill=(240, 240, 236))   # кранът
    d.rectangle([cx_ - 26 * k, cy_ - 42 * k, cx_ + 34 * k, cy_ - 38 * k], fill=(240, 240, 236)); d.line([(cx_ + 30 * k, cy_ - 38 * k), (cx_ + 30 * k, cy_ - 22 * k)], fill=(240, 240, 236), width=max(1, int(2 * k)))
    d.rectangle([cx_ - 34 * k, cy_ + 22 * k, cx_ + 34 * k, cy_ + 26 * k], fill=g_)
    f_ = F(max(8, int(22 * k))); d.text((cx_, cy_ + 38 * k), 'СИ', font=f_, fill=(255, 255, 255), anchor='mm')
for n_, s in (('logo', 128), ('logo_pokriv', 256)):
    x, y, w, h = cell(n_, s, s)
    if n_ == 'logo_pokriv': noise(x, y, w, h, (96, 98, 102), 10, 1199)   # нарисувано на покрива (около него — битум)
    logo_draw(dr, x, y, s); logo_draw(dn, x, y, s, True)
    if n_ == 'logo_pokriv':   # нощем — по-слабо (осветено от лампите по парапета), но винаги
        a = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32) * 0.7; nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
for n_, t, w_, h_ in (('n_firma', 'СТРОИТЕЛНА ИМПЕРИЯ', 512, 72), ('n_firma2', None, 256, 112)):
    x, y, w, h = cell(n_, w_, h_)
    for d_, night in ((dr, False), (dn, True)):
        d_.rectangle([x, y, x + w, y + h], fill=NAVY if not night else (26, 52, 104)); d_.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=GOLD if not night else (255, 210, 110), width=3)
        lg = h - 14; logo_draw(d_, x + 8, y + 7, lg, night)
        if t: f_ = fit(t, w - lg - 30, 46, FB, h); d_.text((x + lg + 16 + (w - lg - 22) // 2, y + h // 2), t, font=f_, fill=(255, 226, 140) if night else GOLD, anchor='mm')
        else:
            f_ = fit('СТРОИТЕЛНА', w - lg - 30, 34, FB, h // 2); d_.text((x + lg + 14 + (w - lg - 20) // 2, y + h * 0.33), 'СТРОИТЕЛНА', font=f_, fill=(255, 255, 255), anchor='mm')
            d_.text((x + lg + 14 + (w - lg - 20) // 2, y + h * 0.7), 'ИМПЕРИЯ', font=f_, fill=(255, 226, 140) if night else GOLD, anchor='mm')
x, y, w, h = cell('n_firma_v', 64, 320)   # вертикална табела (фасадата на кулите)
for d_, night in ((dr, False), (dn, True)):
    d_.rectangle([x, y, x + w, y + h], fill=NAVY if not night else (26, 52, 104)); d_.rectangle([x + 2, y + 2, x + w - 3, y + h - 3], outline=GOLD, width=2)
    for k, ch in enumerate('ИМПЕРИЯ'): d_.text((x + w // 2, y + 26 + k * 42), ch, font=F(34), fill=(255, 226, 140) if night else GOLD, anchor='mm')
newrow()
# ---------------------------------------------------------------- корона / фенер (свети винаги), хеликоптерна площадка
x, y, w, h = cell('koruna', 128, 128); grad(x, y, x + w, y + h, (150, 184, 214), 30, -20)   # стъклена решетка със злато
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (255, 228, 170); a_ *= np.linspace(1.0, 0.62, h)[:, None, None]; nig.paste(Image.fromarray(a_.astype('uint8')), (x, y))
for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 3, y + h], fill=GOLD); dn.rectangle([x + k, y, x + k + 3, y + h], fill=(255, 200, 90))
for k in range(0, h, 32): dr.rectangle([x, y + k, x + w, y + k + 3], fill=GOLD); dn.rectangle([x, y + k, x + w, y + k + 3], fill=(255, 200, 90))
x, y, w, h = cell('koruna_ram', 64, 64); noise(x, y, w, h, GOLD, 10, 1290); flood(x, y, w, h, 0.85, 0.85, (1.0, 0.92, 0.7))   # позлатената рамка (осветена)
x, y, w, h = cell('heli', 256, 256); noise(x, y, w, h, (70, 74, 80), 8, 1300); dr.ellipse([x + 14, y + 14, x + w - 14, y + h - 14], outline=(250, 250, 246), width=8)
dr.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], outline=(240, 200, 40), width=6)
f_ = F(140); dr.text((x + w // 2, y + h // 2), 'H', font=f_, fill=(250, 250, 246), anchor='mm')
for k in range(16):   # светлините по ръба (зелени) — винаги
    a = 2 * math.pi * k / 16; px, py = x + w / 2 + (w / 2 - 14) * math.cos(a), y + h / 2 + (h / 2 - 14) * math.sin(a)
    dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(200, 230, 200)); dn.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(120, 255, 140))
dn.text((x + w // 2, y + h // 2), 'H', font=f_, fill=(110, 110, 100), anchor='mm')
newrow()
# ---------------------------------------------------------------- покриви и материали
def roof(n_, c, amp, seed, pat=None, sz=128):
    x, y, w, h = cell(n_, sz, sz); noise(x, y, w, h, c, amp, seed)
    if pat == 'bitum':
        rs = np.random.RandomState(seed)
        for k in range(8): px, py = rs.randint(w - 40), rs.randint(h - 30); dr.rectangle([x + px, y + py, x + px + 16 + rs.randint(24), y + py + 10 + rs.randint(20)], fill=dk(c, 0.8 + rs.rand() * 0.4))
        for k in range(0, w, 32): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.86), width=1)
    elif pat == 'deck':
        for k in range(0, h, 10): dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.72), width=2)
        for k in range(6): dr.ellipse([x + 10 + k * 20, y + 12 + (k % 2) * 70, x + 30 + k * 20, y + 34 + (k % 2) * 70], fill=(70, 120, 60))
    elif pat == 'plochi':
        for k in range(0, w, 16): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.86), width=1); dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.86), width=1)
    return x, y, w, h
roof('krov_bitum', (92, 94, 98), 16, 1500, 'bitum'); roof('krov_chakal', (150, 146, 138), 46, 1501); roof('terasa', (156, 116, 78), 10, 1502, 'deck'); roof('krov_plochi', (196, 192, 182), 8, 1503, 'plochi')
for n_, c in (('beton', (176, 174, 168)), ('metal_tamen', (44, 48, 54)), ('metal_svetal', (172, 178, 184)), ('kamak_svetal', STONE), ('stalbi', (206, 200, 186)),
              ('zlato', GOLD), ('sin', BLUE), ('tamnosin', NAVY), ('bql', (240, 240, 236))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 8, 1530 + len(n_))
    if n_ == 'stalbi': [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.7), width=2) for k in range(0, h, 12)]
    if n_ == 'zlato': flood(x, y, w, h, 0.32, 0.32, (1.0, 0.9, 0.7))
x, y, w, h = cell('korniz_zlato', 128, 32); noise(x, y, w, h, GOLD, 8, 1560); dr.line([(x, y + 6), (x + w, y + 6)], fill=add(GOLD, 24), width=2); dr.line([(x, y + 24), (x + w, y + 24)], fill=dk(GOLD, 0.7), width=2)
dn.rectangle([x, y, x + w, y + h], fill=(150, 112, 50))   # златният корниз нощем — осветен (винаги)
x, y, w, h = cell('parapet_staklo', 128, 32); grad(x, y, x + w, y + h, (120, 160, 190), 20, -10); dr.rectangle([x, y, x + w, y + 3], fill=(200, 206, 212))
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_zlato', (255, 206, 110)), ('svet_cherv', (255, 50, 40)), ('svet_zelen', (90, 255, 130))):   # светещи ленти/лампи
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 1580); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('reshetka', 64, 64); noise(x, y, w, h, (150, 154, 158), 6, 1581); [dr.line([(x, y + k), (x + w, y + k)], fill=(96, 100, 106), width=2) for k in range(0, h, 6)]   # техническият етаж (жалузи)

# синьо-златната корона (l8, l10): синьо стъкло със златна решетка; нощем свети синьо (alpha 255)
x, y, w, h = cell('koruna_sin', 128, 128); grad(x, y, x + w, y + h, (90, 140, 200), 30, -20)
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (110, 175, 255); a_ *= np.linspace(1.0, 0.6, h)[:, None, None]; nig.paste(Image.fromarray(a_.astype('uint8')), (x, y))
for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 3, y + h], fill=GOLD); dn.rectangle([x + k, y, x + k + 3, y + h], fill=(255, 200, 90))
for k in range(0, h, 32): dr.rectangle([x, y + k, x + w, y + k + 3], fill=GOLD); dn.rectangle([x, y + k, x + w, y + k + 3], fill=(255, 200, 90))
x, y, w, h = cell('svet_sin', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(120, 170, 230)); dn.rectangle([x, y, x + w, y + h], fill=(80, 160, 255))
# нощем стените — слабо (тъмно копие на дневния цвят ~12 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.12).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
