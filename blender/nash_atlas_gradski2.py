# Атлас 2048² за НАШИТЕ градски сгради, група „gradski2“ (nash_gradski2.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Три сгради: ъглово европейско кафене (kafene_aglovo_eu), ниско кафене/бистро (kafene_nisko), сталинска висока сграда (stalinska_kula).
# Един атлас + нощна карта RGBA → един материал „nash_gradski2“ в играта (nashigrad.js, група gradski2, winK 1,2).
# Alpha на нощната карта = 255 − група (прозорецът свети, докато alpha ≥ 1 − k; k пада с часа нощем):
#   255 (група 0) = свети винаги: витрините и вратите на кафенетата, табелата „КАФЕ“, входът на кулата, звездата и шпилът (осветени);
#   прозорците — 6 групи (варианти m0…m5 → групи 30…230), генераторът ги подрежда по етажи и блокове от съседни оси; t0/t1 — тъмни.
# Мащаб ~32 px/м (както gradski): модул „ос × етаж“ 96 × 112 px. Под светлините нощем — тъмно копие на дневния цвят (~15 %).
# Надписите са родови („КАФЕ“, „CAFÉ · BISTRO“) — без реални марки. Гербът на кулата — обобщен венец със звезда.
#   python3 nash_atlas_gradski2.py <atlas.png> <nosht.png> <atlas.json>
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
def fit(t, w, sz, f=FB):
    while sz > 8 and F(sz, f).getlength(t) > w * 0.86: sz -= 1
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
def pad_edges(x, y, w, h):
    for im in (img, nig, grp):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def grad(x0, y0, x1, y1, col, top, bot, im=None):   # вертикален преход (светлото горе)
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a += np.linspace(top, bot, y1 - y0)[:, None, None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))
def stone_blocks(x, y, w, h, col, seed, bh=14, bw=32, joint=None, amp=10):
    noise(x, y, w, h, col, amp, seed); j = joint or dk(col, 0.84)
    for r in range(0, h, bh):
        dr.line([(x, y + r), (x + w, y + r)], fill=j, width=1)
        for k in range(((r // bh) % 2) * (bw // 2), w, bw): dr.line([(x + k, y + r), (x + k, y + min(h, r + bh))], fill=j, width=1)
def brick(x, y, w, h, col, mortar, seed, course=3):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = mortar
    for r in range(0, h, course):
        off = (r // course % 2) * 4
        for k in range(-off, w, 8):
            c = np.array(col) * (0.86 + rs.rand() * 0.26) + rs.randint(-6, 6, 3)
            a[r:min(h, r + course - 1), max(0, k):max(0, min(w, k + 7))] = c
    a += ((rs.rand(h, w) - 0.5) * 10)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(200, 222, 255), (186, 206, 246)]
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5 (ниска група = гасне последна)
def lit(x0, y0, x1, y1, col, g, rs, people=True):   # светнал прозорец нощем: цвят + група; вътре — тъмни силуети
    if x1 - x0 < 3 or y1 - y0 < 3: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(1.0, 0.7, y1 - y0)[:, None, None]
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0)); dg.rectangle([x0, y0, x1 - 1, y1 - 1], fill=g)
    if people:
        for k in range(rs.randint(1, 3)):
            px = x0 + rs.randint(max(1, x1 - x0 - 8)); hh = 4 + rs.randint(max(2, (y1 - y0) // 3))
            dn.rectangle([px, y1 - hh, px + 6, y1 - 1], fill=dk(col, 0.45))
def glass(x0, y0, x1, y1, night, rs, muntin=None, mcol=(240, 240, 236), base=(78, 98, 116), cur=True):
    # стъкло денем (отражение на небето, перде); night = (цвят, група) или None (тъмен)
    grad(x0, y0, x1, y1, base, 30, -18)
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=dk(base, 1.7), width=2)
    hascur = cur and rs.rand() < 0.6
    if hascur: dr.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=(196, 192, 182))
    if night:
        lit(x0, y0, x1, y1, night[0], night[1], rs)
        if hascur: dn.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=dk(night[0], 0.75))
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2)
def nvar(v, rs, warm=True):   # нощен вариант на модула: m0…m5 → (цвят, група); t0/t1 → тъмно
    if v[0] == 't': return None
    k = int(v[1]); return ((WARM if warm else COOL)[k % len(WARM if warm else COOL)] if (k != 3 or not warm) else COOL[0], G[k])
def interior(x0, y0, x1, y1, rs, col=(255, 212, 150), g=0):   # витрина отвътре: топла светлина, лампи, маси и хора (денем — по-тъмни)
    grad(x0, y0, x1, y1, (86, 80, 72), 18, -24)
    lit(x0, y0, x1, y1, col, g, rs, people=False)
    for k in range(3):   # висящи лампи
        px = x0 + (x1 - x0) * (k + 0.5) / 3; dr.line([(px, y0), (px, y0 + 10)], fill=(30, 30, 30)); dr.ellipse([px - 4, y0 + 9, px + 4, y0 + 15], fill=(230, 200, 140))
        dn.ellipse([px - 5, y0 + 8, px + 5, y0 + 16], fill=(255, 250, 220))
    for k in range(2 + rs.randint(2)):   # маси и хора (силуети)
        px = x0 + 4 + rs.randint(max(1, x1 - x0 - 16)); by = y1 - 4
        dr.rectangle([px, by - 14, px + 12, by - 12], fill=(60, 44, 34)); dr.rectangle([px + 5, by - 12, px + 7, by], fill=(50, 40, 30))
        dn.rectangle([px, by - 14, px + 12, by - 12], fill=(120, 80, 40))
        hx = px + (14 if rs.rand() < 0.5 else -8); dr.rectangle([hx, by - 26, hx + 6, by], fill=(70, 60, 58)); dr.ellipse([hx, by - 33, hx + 6, by - 26], fill=(80, 66, 60))
        dn.rectangle([hx, by - 26, hx + 6, by], fill=(90, 58, 32)); dn.ellipse([hx, by - 33, hx + 6, by - 26], fill=(90, 58, 32))
    dr.line([(x0 + 4, y0 + 6), (x0 + (x1 - x0) // 3, y0 + (y1 - y0) // 2)], fill=(170, 186, 198), width=3)   # отблясък

MW, MH = 96, 112   # модул: ос × етаж (~3 × 3,5 м)
# ================================================================== КАФЕНЕ (ъглово, френско): кремава мазилка, шисти, тъмнозелено
FR = dict(wall=(230, 218, 192), frame=(246, 244, 238), trim=(240, 232, 214), zel=(30, 66, 48), shutter=(64, 96, 80))
def fr_wall(x, y, w, h, seed): noise(x, y, w, h, FR['wall'], 8, seed)
def cvetya(x0, y0, x1, y1, rs):   # сандъче с мушката (червено/розово) — денем; нощем тъмно
    dr.rectangle([x0, y0 + (y1 - y0) // 2, x1, y1], fill=(120, 76, 52))
    for k in range(int((x1 - x0) * 1.2)):
        px = x0 + rs.randint(max(1, x1 - x0)); py = y0 + rs.randint(max(1, (y1 - y0) * 2 // 3)); r = 1 + rs.randint(3)
        c = [(60, 110, 50), (70, 130, 60), (200, 40, 50), (230, 70, 110), (240, 240, 236)][rs.randint(5) if k % 3 else rs.randint(2)]
        dr.ellipse([px - r, py - r, px + r, py + r], fill=c)
newrow()
for v in ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0', 't1']:   # горният етаж: висок френски прозорец до пода, кован парапет, капаци, сандъче с цветя
    x, y, w, h = cell(f'fr_{v}', MW, MH); rs = np.random.RandomState(100 + sum(map(ord, v)) % 97); fr_wall(x, y, w, h, 101 + len(rects))
    X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    x0, x1, y0, y1 = X(.31), X(.69), Y(.16), Y(.86)
    dr.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 2], fill=FR['trim']); dr.rectangle([x0 - 9, y0 - 12, x1 + 9, y0 - 6], fill=dk(FR['trim'], 0.92))   # обрамчване + корниз над прозореца
    for sx in (x0 - 20, x1 + 7):   # капаци (тъмнозелени, с ламели)
        dr.rectangle([sx, y0, sx + 13, y1], fill=FR['shutter']); [dr.line([(sx + 1, k), (sx + 12, k)], fill=dk(FR['shutter'], 0.75)) for k in range(y0 + 2, y1, 4)]
    dr.rectangle([x0, y0, x1, y1], fill=FR['frame']); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, nvar(v, rs), rs, muntin={'v': [0.5], 'h': [0.3, 0.62]}, mcol=FR['frame'])
    ry = Y(.66); dr.rectangle([x0 - 3, ry, x1 + 3, ry + 2], fill=(34, 34, 36))   # кован парапет
    for k in range(x0 - 2, x1 + 3, 4): dr.line([(k, ry), (k, y1)], fill=(34, 34, 36)); dn.line([(k, ry), (k, y1)], fill=(0, 0, 0))
    cvetya(x0 - 4, y1 - 8, x1 + 4, y1 + 4, rs); dn.rectangle([x0 - 4, y1 - 8, x1 + 4, y1 + 4], fill=(0, 0, 0)); dg.rectangle([x0 - 4, y1 - 8, x1 + 4, y1 + 4], fill=0)
x, y, w, h = cell('fr_stena', MW, MH); fr_wall(x, y, w, h, 120)
x, y, w, h = cell('fr_cvetya', 64, 24); rs = np.random.RandomState(121); noise(x, y, w, h, (120, 76, 52), 10, 122); cvetya(x, y, x + w, y + h, rs)   # сандъчето (геометрия)
# партерът на кафенето (ос × 4,2 м = 96 × 136): голяма витрина в тъмнозелена рамка, фриз отгоре; нощем свети винаги (група 0)
for k in range(2):
    x, y, w, h = cell(f'fr_vitrina{k}', MW, 136); rs = np.random.RandomState(130 + k)
    dr.rectangle([x, y, x + w, y + h], fill=FR['zel']); dr.rectangle([x, y, x + w, y + 20], fill=dk(FR['zel'], 0.85))
    for q in range(0, w, 8): dr.line([(x + q, y + 2), (x + q, y + 18)], fill=dk(FR['zel'], 1.25))   # фриз с канелюри
    interior(x + 7, y + 26, x + w - 7, y + h - 18, rs)
    dr.rectangle([x + 7, y + 26, x + w - 7, y + 28], fill=dk(FR['zel'], 0.7)); dr.line([(x + w // 2, y + 26), (x + w // 2, y + h - 18)], fill=FR['zel'], width=3)
    dr.rectangle([x + 4, y + h - 18, x + w - 4, y + h], fill=dk(FR['zel'], 0.9)); dr.rectangle([x + 10, y + h - 14, x + w - 10, y + h - 4], outline=dk(FR['zel'], 1.3))   # цокъл с пано
x, y, w, h = cell('fr_vrata', MW, 136); rs = np.random.RandomState(140)
dr.rectangle([x, y, x + w, y + h], fill=FR['zel']); dr.rectangle([x, y, x + w, y + 20], fill=dk(FR['zel'], 0.85))
interior(x + 8, y + 26, x + w - 8, y + 44, rs)   # горното стъкло
for q in (x + 12, x + w // 2 + 3):   # двукрила остъклена врата
    dr.rectangle([q - 2, y + 48, q + w // 2 - 13, y + h], fill=dk(FR['zel'], 0.8)); interior(q + 3, y + 53, q + w // 2 - 18, y + h - 22, rs)
dn.text((x + w // 2, y + 11), 'CAFÉ', font=F(13), fill=(255, 236, 190), anchor='mm'); dr.text((x + w // 2, y + 11), 'CAFÉ', font=F(13), fill=(236, 214, 150), anchor='mm')
x, y, w, h = cell('fr_ulaz', MW, 136); stone_blocks(x, y, w, h, dk(FR['wall'], 0.95), 141, bh=17, bw=48)   # входът за жилищата: дървена врата с горно стъкло
dr.rectangle([x + 22, y + 30, x + w - 22, y + h], fill=FR['trim']); dr.rectangle([x + 28, y + 36, x + w - 28, y + 54], fill=(90, 106, 120)); dn.rectangle([x + 28, y + 36, x + w - 28, y + 54], fill=(240, 196, 130))
dr.rectangle([x + 28, y + 56, x + w - 28, y + h], fill=(70, 46, 32)); dr.line([(x + w // 2, y + 56), (x + w // 2, y + h)], fill=(40, 28, 20), width=2)
for q in (x + 32, x + w // 2 + 4): dr.rectangle([q, y + 62, q + 14, y + 96], outline=(48, 32, 22), width=2)
dr.rectangle([x + 12, y + 58, x + 17, y + 66], fill=(220, 210, 180)); dn.rectangle([x + 12, y + 58, x + 17, y + 66], fill=(255, 220, 160))
for k in range(2):   # задният партер: рустика + прозорец с решетка (групи)
    x, y, w, h = cell(f'fr_p{k}', MW, 136); rs = np.random.RandomState(150 + k); stone_blocks(x, y, w, h, dk(FR['wall'], 0.95), 151 + k, bh=17, bw=48)
    x0, x1, y0, y1 = x + 26, x + w - 26, y + 40, y + h - 24
    dr.rectangle([x0 - 4, y0 - 5, x1 + 4, y1 + 4], fill=FR['trim']); dr.rectangle([x0, y0, x1, y1], fill=FR['frame'])
    glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, (WARM[k], G[1 + 3 * k]), rs, muntin={'h': [0.5]}, mcol=FR['frame'])
    for q in range(0, x1 - x0 - 2, 6): dr.line([(x0 + 3 + q, y0 + 3), (x0 + 3 + q, y1 - 3)], fill=(40, 40, 42)); dn.line([(x0 + 3 + q, y0 + 3), (x0 + 3 + q, y1 - 3)], fill=(0, 0, 0))
x, y, w, h = cell('fr_rustika', MW, 136); stone_blocks(x, y, w, h, dk(FR['wall'], 0.95), 160, bh=17, bw=48)
# сенниците (тъмнозелени): горната страна — ивици; челото — надпис CAFÉ · BISTRO (родово), нощем — осветено отдолу
x, y, w, h = cell('tenta_zel', 128, 96)
for q in range(0, w, 16): dr.rectangle([x + q, y, x + q + 8, y + h], fill=(28, 70, 50)); dr.rectangle([x + q + 8, y, x + q + 16, y + h], fill=(22, 56, 40))
grad(x, y, x + w, y + 6, (40, 90, 66), 10, -10)
x, y, w, h = cell('tenta_zel_chelo', 256, 32); dr.rectangle([x, y, x + w, y + h], fill=(24, 60, 44))
for q in range(0, w, 32): dr.pieslice([x + q, y + h - 14, x + q + 32, y + h + 14], 180, 360, fill=(20, 50, 36))
ff = fit('CAFÉ · BISTRO', w, 20, FS); dr.text((x + w // 2, y + 13), 'CAFÉ · BISTRO', font=ff, fill=(240, 230, 200), anchor='mm'); dn.text((x + w // 2, y + 13), 'CAFÉ · BISTRO', font=ff, fill=(255, 236, 190), anchor='mm')
x, y, w, h = cell('tenta_dolu', 64, 64); grad(x, y, x + w, y + h, (24, 52, 40), 6, -6)   # отдолу на сенника: нощем — отблясък от витрините
grad(x, y, x + w, y + h, (90, 70, 40), -10, 10, im=nig)
# мансарда: шисти, капандури (групи), корниз, комин, ламарина
x, y, w, h = cell('shist', 256, 256); c = (72, 78, 90); noise(x, y, w, h, c, 14, 170)
for r in range(0, h, 10):
    dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.66), width=1)
    for k in range(((r // 10) % 2) * 8, w, 16): dr.line([(x + k, y + r), (x + k, y + r + 10)], fill=dk(c, 0.75), width=1)
for k, v in enumerate(['m2', 't0', 'm4', 'm1']):
    x, y, w, h = cell(f'mansarda{k}', 64, 80); rs = np.random.RandomState(180 + k)
    dr.rectangle([x, y, x + w, y + h], fill=FR['trim']); dr.polygon([(x, y + 14), (x + w // 2, y), (x + w, y + 14)], fill=dk(FR['trim'], 0.9)); dr.rectangle([x + 9, y + 16, x + w - 9, y + h - 6], fill=FR['frame'])
    glass(x + 12, y + 19, x + w - 12, y + h - 9, nvar(v, rs), rs, muntin={'v': [0.5], 'h': [0.4]}, mcol=FR['frame'])
x, y, w, h = cell('korniz_svetal', 128, 48); noise(x, y, w, h, (232, 224, 206), 8, 190); [dr.rectangle([x + k, y + 30, x + k + 5, y + 38], fill=(196, 188, 170)) for k in range(2, w, 10)]; dr.line([(x, y + 26), (x + w, y + 26)], fill=(186, 178, 160), width=2)
x, y, w, h = cell('tuhla', 64, 64); brick(x, y, w, h, (150, 70, 52), (190, 176, 160), 191)
for n_, c in (('metal_tamen', (40, 42, 46)), ('metal_svetal', (172, 176, 180)), ('kamak_svetal', (220, 214, 198)), ('darvo', (120, 84, 54)), ('beton', (176, 174, 168))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 10, 200 + len(n_))
    if n_ == 'darvo': [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.75), width=1) for k in range(0, h, 6)]
x, y, w, h = cell('lampa', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(40, 40, 42)); dr.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], fill=(236, 226, 196)); dn.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], fill=(255, 222, 160))
# масичките на тротоара: мраморен плот, ратан стол, чадър (кремав с тъмнозелен кант)
x, y, w, h = cell('plot', 64, 64); noise(x, y, w, h, (232, 230, 224), 8, 210); dr.ellipse([x + 2, y + 2, x + w - 3, y + h - 3], outline=(150, 150, 150), width=2)
x, y, w, h = cell('stol', 64, 64); noise(x, y, w, h, (150, 108, 64), 10, 211)
for k in range(0, w, 6): dr.line([(x + k, y), (x + k, y + h)], fill=(118, 82, 46)); dr.line([(x, y + k), (x + w, y + k)], fill=(176, 132, 84))
x, y, w, h = cell('chadar', 128, 64); noise(x, y, w, h, (236, 230, 214), 6, 212); dr.rectangle([x, y + h - 10, x + w, y + h], fill=(28, 70, 50))
for k in range(0, w, 16): dr.line([(x + k, y), (x + k, y + h - 10)], fill=(214, 206, 188), width=1)
newrow()
# ================================================================== НИСКО КАФЕНЕ (бистро): червена тухла, черни рамки, теракотен сенник
BI = dict(wall=(150, 74, 56), mortar=(196, 184, 168), frame=(28, 30, 32), ter=(176, 82, 52))
for k in range(2):
    x, y, w, h = cell(f'bi_vitrina{k}', MW, 144); rs = np.random.RandomState(300 + k)   # витрина до пода (ос × 4,5 м)
    brick(x, y, w, h, BI['wall'], BI['mortar'], 301 + k); dr.rectangle([x + 3, y + 14, x + w - 3, y + h - 6], fill=BI['frame'])
    interior(x + 6, y + 17, x + w - 6, y + h - 14, rs, col=(255, 206, 140))
    dr.line([(x + w // 2, y + 17), (x + w // 2, y + h - 14)], fill=BI['frame'], width=3); dr.rectangle([x + 6, y + 40, x + w - 6, y + 42], fill=BI['frame'])
    dr.rectangle([x + 3, y + h - 14, x + w - 3, y + h - 6], fill=dk(BI['frame'], 1.6))
x, y, w, h = cell('bi_vrata', MW, 144); rs = np.random.RandomState(310); brick(x, y, w, h, BI['wall'], BI['mortar'], 311)
dr.rectangle([x + 3, y + 14, x + w - 3, y + h], fill=BI['frame']); interior(x + 6, y + 17, x + w - 6, y + 38, rs)
interior(x + 24, y + 44, x + w - 24, y + h - 3, rs); dr.rectangle([x + 28, y + 90, x + 32, y + 104], fill=(196, 160, 90))   # стъклена врата с бронзова дръжка
x, y, w, h = cell('bi_stena', MW, 144); brick(x, y, w, h, BI['wall'], BI['mortar'], 320)
x, y, w, h = cell('bi_zadna', MW, 144); rs = np.random.RandomState(321); brick(x, y, w, h, BI['wall'], BI['mortar'], 322)   # отзад: малък прозорец (кухнята)
dr.rectangle([x + 26, y + 34, x + w - 26, y + 74], fill=(200, 200, 196)); glass(x + 29, y + 37, x + w - 29, y + 71, (COOL[0], G[2]), rs, cur=False, muntin={'v': [0.5]}, mcol=(200, 200, 196))
x, y, w, h = cell('bi_sluzhebna', MW, 144); brick(x, y, w, h, BI['wall'], BI['mortar'], 323)   # служебна врата (метална) + лампа
dr.rectangle([x + 26, y + 70, x + w - 26, y + h], fill=(90, 94, 98)); dr.rectangle([x + 60, y + 104, x + 64, y + 112], fill=(30, 30, 30))
dr.rectangle([x + 44, y + 56, x + 52, y + 62], fill=(236, 230, 200)); dn.rectangle([x + 42, y + 54, x + 54, y + 64], fill=(255, 226, 170))
x, y, w, h = cell('bi_tabela', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=(24, 26, 28)); dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=(196, 160, 90), width=2)
ff = fit('КАФЕ · CAFE', w - 40, 30); dr.text((x + w // 2 + 14, y + h // 2), 'КАФЕ · CAFE', font=ff, fill=(244, 226, 186), anchor='mm'); dn.text((x + w // 2 + 14, y + h // 2), 'КАФЕ · CAFE', font=ff, fill=(255, 230, 180), anchor='mm')
cxp, cyp = x + 22, y + h // 2   # чашка (родов знак)
for im_, c in ((dr, (244, 226, 186)), (dn, (255, 230, 180))):
    im_.rectangle([cxp - 9, cyp - 6, cxp + 7, cyp + 8], fill=c); im_.ellipse([cxp + 4, cyp - 3, cxp + 13, cyp + 5], outline=c, width=3)
    for q in (-5, 1): im_.arc([cxp + q - 3, cyp - 18, cxp + q + 3, cyp - 8], 90, 270, fill=c, width=2)
x, y, w, h = cell('tenta_ter', 128, 96)
for q in range(0, w, 16): dr.rectangle([x + q, y, x + q + 8, y + h], fill=BI['ter']); dr.rectangle([x + q + 8, y, x + q + 16, y + h], fill=(238, 228, 208))
x, y, w, h = cell('tenta_ter_chelo', 256, 32); dr.rectangle([x, y, x + w, y + h], fill=dk(BI['ter'], 0.9))
for q in range(0, w, 32): dr.pieslice([x + q, y + h - 14, x + q + 32, y + h + 14], 180, 360, fill=dk(BI['ter'], 0.75))
ff = fit('КАФЕ', w, 20); dr.text((x + w // 2, y + 13), 'КАФЕ', font=ff, fill=(250, 242, 226), anchor='mm'); dn.text((x + w // 2, y + 13), 'КАФЕ', font=ff, fill=(255, 220, 170), anchor='mm')
x, y, w, h = cell('krov_bitum', 256, 256); noise(x, y, w, h, (92, 92, 94), 18, 330); rs = np.random.RandomState(331)
for k in range(10): px, py = rs.randint(w - 60), rs.randint(h - 40); dr.rectangle([x + px, y + py, x + px + 30 + rs.randint(30), y + py + 14 + rs.randint(26)], fill=dk((92, 92, 94), 0.8 + rs.rand() * 0.4))
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 332); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('zelenina', 64, 64); noise(x, y, w, h, (60, 104, 50), 46, 333); rs = np.random.RandomState(334)
for k in range(24): px, py, r = rs.randint(w), rs.randint(h), 3 + rs.randint(6); dr.ellipse([x + px - r, y + py - r, x + min(w - 1, px + r), y + min(h - 1, py + r)], fill=(70 + rs.randint(30), 120 + rs.randint(40), 50 + rs.randint(20)))
newrow()
# ================================================================== СТАЛИНСКАТА КУЛА: светъл камък (варовик/керамика), пиластри, тъмни прозорци
SK = dict(wall=(222, 210, 184), pil=(236, 226, 204), frame=(58, 50, 42), dark=(52, 60, 68), rel=(204, 190, 162))
def sk_wall(x, y, w, h, seed, bh=14): stone_blocks(x, y, w, h, SK['wall'], seed, bh=bh, bw=40, joint=dk(SK['wall'], 0.88), amp=8)
def pilastri(x, y, w, h):   # тесни пиластри по краищата на модула (светли, със сянка) → по фасадата се редуват ос/пиластър
    for px, sg in ((x, 1), (x + w - 9, -1)):
        dr.rectangle([px, y, px + 8, y + h], fill=SK['pil']); dr.line([(px + (8 if sg > 0 else 0), y), (px + (8 if sg > 0 else 0), y + h)], fill=dk(SK['wall'], 0.72), width=1)
for v in ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0', 't1']:   # етажен модул: тесен висок прозорец с профилирана рамка, пано под перваза, пиластри
    x, y, w, h = cell(f'sk_{v}', MW, MH); rs = np.random.RandomState(400 + sum(map(ord, v)) % 89); sk_wall(x, y, w, h, 401 + len(rects))
    pilastri(x, y, w, h)
    x0, x1, y0, y1 = x + 30, x + w - 30, y + 18, y + 84
    dr.rectangle([x0 - 5, y0 - 8, x1 + 5, y1 + 3], fill=dk(SK['pil'], 0.97)); dr.rectangle([x0 - 7, y0 - 11, x1 + 7, y0 - 7], fill=dk(SK['wall'], 0.8))   # профилирана рамка + „вежда“
    dr.rectangle([x0, y0, x1, y1], fill=SK['frame']); glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, nvar(v, rs), rs, base=SK['dark'], muntin={'v': [0.5], 'h': [0.3]}, mcol=SK['frame'])
    dr.rectangle([x0 - 4, y1 + 6, x1 + 4, y1 + 20], fill=dk(SK['wall'], 1.03), outline=dk(SK['wall'], 0.82))   # пано под перваза
x, y, w, h = cell('sk_stena', MW, MH); sk_wall(x, y, w, h, 420); pilastri(x, y, w, h)
x, y, w, h = cell('sk_gladka', MW, MH); sk_wall(x, y, w, h, 421)
for k in range(3):   # партерът (ос × 7 м, два етажа): гранитен цокъл, рустика, висок сводест прозорец (групи)
    x, y, w, h = cell(f'sk_p{k}', MW, 224); rs = np.random.RandomState(430 + k)
    stone_blocks(x, y, w, h, (196, 180, 152), 431 + k, bh=20, bw=48, joint=(150, 136, 112), amp=10)
    dr.rectangle([x, y + h - 26, x + w, y + h], fill=(112, 96, 86)); dr.line([(x, y + h - 26), (x + w, y + h - 26)], fill=(80, 68, 60), width=2)   # гранитен цокъл
    x0, x1, y0, y1 = x + 22, x + w - 22, y + 30, y + h - 40
    dr.ellipse([x0 - 6, y0 - 6, x1 + 6, y0 + (x1 - x0) + 6], fill=(214, 200, 172)); dr.rectangle([x0 + (x1 - x0) // 2 - 5, y0 - 9, x0 + (x1 - x0) // 2 + 5, y0 + 6], fill=SK['pil'])   # свод с ключов камък
    dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=SK['frame']); dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=SK['frame'])
    glass(x0 + 3, y0 + 10, x1 - 3, y1 - 3, (WARM[k], G[k * 2]), rs, base=SK['dark'], muntin={'v': [0.5], 'h': [0.25, 0.55]}, mcol=SK['frame'], cur=False)
x, y, w, h = cell('sk_vhod', 192, 224); rs = np.random.RandomState(440)   # монументалният вход (портал): колони, високи врати, осветено фоайе (винаги)
stone_blocks(x, y, w, h, (196, 180, 152), 441, bh=20, bw=48, joint=(150, 136, 112))
for q in (6, 60, 114, 168):   # колони
    dr.rectangle([x + q, y + 24, x + q + 18, y + h], fill=SK['pil']); [dr.line([(x + q + k, y + 30), (x + q + k, y + h - 6)], fill=dk(SK['pil'], 0.85)) for k in (4, 9, 14)]
    dr.rectangle([x + q - 3, y + 18, x + q + 21, y + 26], fill=dk(SK['pil'], 0.92))
for q in (24, 78, 132):
    interior(x + q + 4, y + 40, x + q + 32, y + 120, rs, col=(255, 222, 168)); dr.rectangle([x + q + 4, y + 124, x + q + 32, y + h], fill=(70, 50, 34))   # горно стъкло + бронзова врата
    interior(x + q + 8, y + 128, x + q + 28, y + h - 6, rs, col=(255, 222, 168))
dr.rectangle([x, y, x + w, y + 16], fill=dk(SK['pil'], 0.95)); [dr.rectangle([x + k, y + 10, x + k + 4, y + 16], fill=dk(SK['wall'], 0.75)) for k in range(2, w, 9)]
x, y, w, h = cell('sk_korniz', 128, 48); noise(x, y, w, h, SK['pil'], 6, 450)   # корниз със зъбци (дентикули) и конзоли
dr.rectangle([x, y, x + w, y + 10], fill=dk(SK['pil'], 1.03)); [dr.rectangle([x + k, y + 16, x + k + 5, y + 26], fill=dk(SK['wall'], 0.72)) for k in range(2, w, 9)]
dr.line([(x, y + 14), (x + w, y + 14)], fill=dk(SK['wall'], 0.7), width=2); dr.rectangle([x, y + 32, x + w, y + 36], fill=dk(SK['wall'], 0.85))
x, y, w, h = cell('sk_balust', 128, 40); noise(x, y, w, h, SK['wall'], 6, 451); dr.rectangle([x, y, x + w, y + 6], fill=SK['pil'])   # балюстрада
for k in range(4, w, 10): dr.ellipse([x + k, y + 9, x + k + 7, y + 34], fill=dk(SK['wall'], 1.05), outline=dk(SK['wall'], 0.7))
dr.rectangle([x, y + h - 5, x + w, y + h], fill=dk(SK['wall'], 0.9))
x, y, w, h = cell('sk_gerb', 192, 192); noise(x, y, w, h, SK['wall'], 6, 452); cxg, cyg = x + w // 2, y + h // 2   # обобщен герб: венец от лаврови листа + звезда (релеф)
for sg in (-1, 1):
    for k in range(10):
        a = math.radians(-30 + k * 22); px = cxg + sg * 70 * math.cos(a); py = cyg + 70 * math.sin(a)   # листата по дъга отдолу нагоре
        dr.ellipse([px - 10, py - 5, px + 10, py + 5], fill=SK['rel'], outline=dk(SK['rel'], 0.8))
star = lambda cx_, cy_, R, r: [(cx_ + (R if i % 2 == 0 else r) * math.sin(i * math.pi / 5), cy_ - (R if i % 2 == 0 else r) * math.cos(i * math.pi / 5)) for i in range(10)]
dr.polygon(star(cxg, cyg - 4, 44, 18), fill=dk(SK['rel'], 1.05), outline=dk(SK['rel'], 0.75)); dr.rectangle([cxg - 50, cyg + 64, cxg + 50, cyg + 74], fill=SK['rel'])
x, y, w, h = cell('sk_kruna', MW, 224); rs = np.random.RandomState(460)   # коронната ротонда: високи сводести отвори между пиластри, осветена винаги (прожектори)
stone_blocks(x, y, w, h, SK['pil'], 461, bh=18, bw=48, joint=dk(SK['pil'], 0.86), amp=6); pilastri(x, y, w, h)
x0, x1, y0, y1 = x + 24, x + w - 24, y + 24, y + h - 24
dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=SK['frame']); dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=SK['frame'])
glass(x0 + 3, y0 + 8, x1 - 3, y1 - 3, (WARM[1], 0), rs, base=SK['dark'], cur=False, muntin={'v': [0.5], 'h': [0.3, 0.6]}, mcol=SK['frame'])
x, y, w, h = cell('sk_krov', 128, 128); noise(x, y, w, h, (110, 122, 118), 12, 470)   # покрив: сиво-зелена ламарина на шевове
for k in range(0, w, 12): dr.line([(x + k, y), (x + k, y + h)], fill=(86, 96, 92), width=2)
x, y, w, h = cell('sk_shpil', 64, 256)   # шпилът: позлатени ребра и „кристални“ пояси; нощем — осветен отдолу (винаги)
grad(x, y, x + w, y + h, (196, 164, 84), 30, -20)
for k in range(0, w, 8): dr.line([(x + k, y), (x + k, y + h)], fill=(150, 120, 56), width=2)
for k in range(10, h, 36): dr.rectangle([x, y + k, x + w, y + k + 5], fill=(226, 200, 120))
grad(x, y, x + w, y + h, (150, 120, 60), -60, 40, im=nig)
x, y, w, h = cell('zvezda', 64, 64)   # звездата: рубинено червено със златен кант; нощем — силно (винаги)
dr.rectangle([x, y, x + w, y + h], fill=(200, 160, 70)); dr.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], fill=(196, 24, 30)); grad(x + 8, y + 8, x + w - 8, y + h - 8, (210, 30, 36), 30, -30)
dn.rectangle([x, y, x + w, y + h], fill=(255, 190, 110)); dn.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], fill=(255, 40, 34))
x, y, w, h = cell('sk_pinakal', 64, 64); noise(x, y, w, h, SK['pil'], 8, 480); [dr.line([(x + k, y), (x + k, y + h)], fill=dk(SK['pil'], 0.86)) for k in range(0, w, 16)]   # пинакли/обелиски
x, y, w, h = cell('granit', 64, 64); noise(x, y, w, h, (112, 96, 86), 14, 481)
newrow()
# ---------- LOD блокове: 4 оси × 4 етажа (половин резолюция; редовете — по етажи, като в генератора)
def lodblock(name, pref, vs, rows=4, cols=4, mh=MH):
    x, y, w, h = cell(name, cols * MW // 2, rows * mh // 2); rs = np.random.RandomState(900 + len(rects))
    for r in range(rows):
        vv = vs[rs.randint(len(vs))]
        for q in range(cols):
            if rs.rand() < 0.3: vv = vs[rs.randint(len(vs))]
            sx, sy, sw, sh = rects[f'{pref}{vv}']
            for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, mh // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * mh // 2))
lodblock('fr_lod', 'fr_', ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0'], rows=1)
lodblock('fr_lod_p', 'fr_', ['vitrina0', 'vitrina1'], rows=1, mh=136)
lodblock('sk_lod', 'sk_', ['m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0', 't1'])
lodblock('sk_lod_p', 'sk_', ['p0', 'p1', 'p2'], rows=1, mh=224)
lodblock('bi_lod', 'bi_', ['vitrina0', 'vitrina1'], rows=1, cols=3, mh=144)

# нощем стените да се виждат слабо: под светлините — тъмно копие на дневния цвят (~15 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.15).astype('uint8')))
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
