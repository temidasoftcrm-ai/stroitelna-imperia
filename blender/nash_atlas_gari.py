# Атлас 2048² за НАШИТЕ ЖП гари и прелеза (nash_gari.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_gari“ в играта (по образеца на nash_atlas_letishte.py / nashigrad.js).
# Alpha на нощната карта = 255 − група (свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (часовниците, табелите
# „ГАРА …“, перонните лампи, навесите отдолу, входовете, касата за билети, стъкленото хале — слабо); прозорците — 6 групи
# (fz_m0…m5 / tu_m0…m5 — гаснат постепенно), t — тъмни.
# Гарите са измислени: „Явора“ (спирка), „Лазурен дол“, „Сребърни извори“, „Каменна река“, „Звездоград“ (централна).
#   python3 nash_atlas_gari.py <atlas.png> <nosht.png> <atlas.json>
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
    while sz > 8 and (F(sz, f).getlength(t) > w * 0.9 or (h and sz > h * 0.62)): sz -= 1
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
def streaks(x, y, w, h, seed, col=(110, 104, 96), n=10, k=0.22):   # стичания (отгоре надолу)
    rs = np.random.RandomState(seed); a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32)
    for _ in range(n):
        px = rs.randint(w); L = rs.randint(h // 4, h); ww = rs.randint(1, 4); y0 = rs.randint(0, max(1, h - L))
        al = np.linspace(k, 0, L)[:, None, None] * (0.5 + rs.rand() * 0.5)
        a[y0:y0 + L, px:px + ww] = a[y0:y0 + L, px:px + ww] * (1 - al) + np.array(col) * al
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def lit(x0, y0, x1, y1, col, g):   # светещо поле в нощната карта (+ група)
    dn.rectangle([x0, y0, x1, y1], fill=col); dg.rectangle([x0, y0, x1, y1], fill=g)
def glow_copy(x, y, w, h, k, tint=(1.0, 0.92, 0.78), add_=(0, 0, 0)):   # нощем: дневният цвят × k (група 0 = винаги)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * k * np.array(tint) + np.array(add_)
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=0)

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(214, 228, 255), (236, 240, 255)]; WHITE = (246, 246, 240)
G = [30, 60, 95, 130, 170, 210]   # групите на *_m0…m5 (ниска група = гасне последна; гарата работи и нощем)
def ncol(v): return [WARM[1], WARM[0], (255, 236, 196), WARM[2], COOL[0], (255, 220, 164)][v]
MW, MH = 96, 104   # модул: една ос (3,5 м) × един етаж (4 м)

def arch_win(d, x0, y0, x1, y1, fill):   # прозорец с полукръгла арка горе
    r = (x1 - x0) // 2; d.rectangle([x0, y0 + r, x1, y1], fill=fill); d.pieslice([x0, y0, x1, y0 + 2 * r], 180, 360, fill=fill)
def people(x0, y0, x1, y1, col, rs, n=None):
    for k in range(n if n is not None else rs.randint(0, 3)):
        px = x0 + rs.randint(max(1, x1 - x0 - 8)); hh = 9 + rs.randint(5)
        dn.rectangle([px, y1 - hh, px + 5, y1 - 1], fill=dk(col, 0.42)); dn.ellipse([px, y1 - hh - 5, px + 5, y1 - hh], fill=dk(col, 0.42))

# ---------------------------------------------------------------- 1. фасадни модули: мазилка (fz_) и тухла (tu_) — прозорец с арка, 6 светещи групи + 2 тъмни, вход, каса, стена, LOD
def wall_bg(x, y, w, h, kind, seed):
    if kind == 'fz':
        noise(x, y, w, h, (226, 208, 170), 7, seed)
        for r in range(0, h, 13): dr.line([(x, y + r), (x + w, y + r)], fill=(208, 190, 152), width=1)   # рустика
    else:
        noise(x, y, w, h, (150, 72, 52), 10, seed); rs = np.random.RandomState(seed)
        for r in range(0, h, 6):
            dr.line([(x, y + r), (x + w, y + r)], fill=(196, 182, 160), width=1)
            off = 0 if (r // 6) % 2 else 6
            for q in range(off, w, 12): dr.line([(x + q, y + r), (x + q, y + r + 5)], fill=(196, 182, 160), width=1)
            for q in range(off, w, 12):
                if rs.rand() < 0.25: dr.rectangle([x + q + 1, y + r + 1, x + q + 11, y + r + 5], fill=dk((150, 72, 52), 0.8 + rs.rand() * 0.35))
    dr.rectangle([x, y, x + w, y + 7], fill=(238, 228, 204) if kind == 'fz' else (220, 208, 186))   # корниз (между етажите)
def facade_mod(n_, kind, litv, seed):
    x, y, w, h = cell(n_, MW, MH); wall_bg(x, y, w, h, kind, seed); rs = np.random.RandomState(seed)
    fr = (246, 240, 226)
    arch_win(dr, x + 24, y + 18, x + 72, y + 90, fr); arch_win(dr, x + 28, y + 22, x + 68, y + 86, (66, 86, 100))
    dr.line([(x + 48, y + 30), (x + 48, y + 86)], fill=fr, width=2); dr.line([(x + 28, y + 56), (x + 68, y + 56)], fill=fr, width=2)
    dr.rectangle([x + 20, y + 88, x + 76, y + 93], fill=(236, 230, 214))   # подпрозоречна плоча
    if litv is not None:
        col = ncol(litv)
        arch_win(dn, x + 28, y + 22, x + 68, y + 86, col); arch_win(dg, x + 28, y + 22, x + 68, y + 86, G[litv])
        people(x + 30, y + 40, x + 66, y + 86, col, rs)
        dn.line([(x + 48, y + 30), (x + 48, y + 86)], fill=(20, 16, 12), width=2); dn.line([(x + 28, y + 56), (x + 68, y + 56)], fill=(20, 16, 12), width=2)
    elif rs.rand() < 0.6:   # капаци (тъмните)
        dr.rectangle([x + 28, y + 50, x + 68, y + 86], fill=(92, 110, 84) if kind == 'fz' else (70, 84, 70))
        for r in range(52, 86, 5): dr.line([(x + 28, y + r), (x + 68, y + r)], fill=(70, 86, 64), width=1)
    streaks(x, y, w, h, seed + 3, n=5, k=0.14)
def facade_special(kind):
    x, y, w, h = cell(f'{kind}_vrata', MW, MH); wall_bg(x, y, w, h, kind, 300 + len(kind))   # входът: двукрила врата с остъклена арка, лампа отгоре (свети винаги)
    arch_win(dr, x + 16, y + 14, x + 80, y + h, (238, 230, 210)); arch_win(dr, x + 21, y + 19, x + 75, y + h, (110, 74, 44))
    arch_win(dr, x + 25, y + 23, x + 71, y + 58, (80, 100, 112)); dr.line([(x + 48, y + 58), (x + 48, y + h)], fill=(70, 46, 28), width=2)
    for q in (x + 28, x + 54): dr.rectangle([q, y + 64, q + 14, y + 96], outline=(86, 56, 34), width=2)
    arch_win(dn, x + 21, y + 19, x + 75, y + h, (255, 222, 160)); arch_win(dg, x + 16, y + 14, x + 80, y + h, 0)
    people(x + 24, y + 60, x + 72, y + h - 1, (255, 222, 160), np.random.RandomState(7), 2)
    x, y, w, h = cell(f'{kind}_kasa', MW, MH); wall_bg(x, y, w, h, kind, 310 + len(kind))   # касата за билети: витрина + табелка „БИЛЕТИ“ (свети винаги)
    dr.rectangle([x + 12, y + 22, x + 84, y + 86], fill=(238, 230, 210)); dr.rectangle([x + 16, y + 40, x + 80, y + 82], fill=(70, 92, 106))
    dr.rectangle([x + 34, y + 62, x + 62, y + 82], fill=(200, 190, 170)); dr.rectangle([x + 14, y + 82, x + 82, y + 88], fill=(120, 96, 70))
    for d_ in (dr, dn): d_.rectangle([x + 14, y + 22, x + 82, y + 38], fill=(24, 70, 52) if d_ is dr else (40, 110, 80)); d_.text((x + 48, y + 30), 'БИЛЕТИ', font=F(13), fill=(255, 240, 200), anchor='mm')
    lit(x + 16, y + 40, x + 80, y + 82, (255, 232, 186), 0); dn.rectangle([x + 40, y + 52, x + 52, y + 82], fill=(120, 90, 60)); dn.ellipse([x + 40, y + 44, x + 52, y + 54], fill=(120, 90, 60))
    dg.rectangle([x + 14, y + 22, x + 82, y + 38], fill=0)
    x, y, w, h = cell(f'{kind}_stena', MW, MH); wall_bg(x, y, w, h, kind, 320 + len(kind)); streaks(x, y, w, h, 321, n=6, k=0.14)
facade_lod_src = {}
for kind in ('fz', 'tu'):
    for v in range(6): facade_mod(f'{kind}_m{v}', kind, v, (10 if kind == 'fz' else 40) + v)
    for v in range(2): facade_mod(f'{kind}_t{v}', kind, None, (20 if kind == 'fz' else 50) + v)
    facade_special(kind)
    x, y, w, h = cell(f'{kind}_lod', 2 * MW, 2 * MH); rs = np.random.RandomState(60 if kind == 'fz' else 61)   # LOD блок 4 × 4 модула (по етажи)
    for r in range(4):
        for q in range(4):
            v = f'{kind}_m{rs.randint(6)}' if rs.rand() < 0.75 else f'{kind}_t0'
            sx, sy, sw, sh = rects[v]
            for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
    newrow()
x, y, w, h = cell('fz_arka', MW, 2 * MH)   # висок прозорец с арка през 2 етажа (централната зала на голямата гара): свети (група 20)
noise(x, y, w, h, (226, 208, 170), 7, 70); arch_win(dr, x + 8, y + 10, x + 88, y + h - 4, (240, 232, 214)); arch_win(dr, x + 13, y + 15, x + 83, y + h - 4, (66, 88, 104))
for q in (x + 30, x + 48, x + 66): dr.line([(q, y + 30), (q, y + h - 4)], fill=(232, 224, 206), width=2)
for r in range(60, h - 4, 34): dr.line([(x + 13, y + r), (x + 83, y + r)], fill=(232, 224, 206), width=2)
for k in range(0, 180, 30):   # ветрилото в арката
    a = math.radians(180 + k + 15); dr.line([(x + 48, y + 50), (x + 48 + 34 * math.cos(a), y + 50 + 34 * math.sin(a))], fill=(232, 224, 206), width=2)
arch_win(dn, x + 13, y + 15, x + 83, y + h - 4, (255, 226, 170)); arch_win(dg, x + 13, y + 15, x + 83, y + h - 4, 20)
for q in (x + 30, x + 48, x + 66): dn.line([(q, y + 30), (q, y + h - 4)], fill=(30, 24, 18), width=2)
for r in range(60, h - 4, 34): dn.line([(x + 13, y + r), (x + 83, y + r)], fill=(30, 24, 18), width=2)
people(x + 16, y + 150, x + 80, y + h - 5, (255, 226, 170), np.random.RandomState(71), 4)
x, y, w, h = cell('fz_portal', 2 * MW, 2 * MH)   # главният портал (централната): голяма арка с часовника в тимпана — свети винаги
noise(x, y, w, h, (230, 214, 178), 7, 72)
for r in range(0, h, 13): dr.line([(x, y + r), (x + w, y + r)], fill=(210, 192, 156), width=1)
arch_win(dr, x + 14, y + 14, x + w - 14, y + h, (244, 236, 216)); arch_win(dr, x + 22, y + 22, x + w - 22, y + h, (70, 92, 108))
for q in range(x + 40, x + w - 30, 28): dr.line([(q, y + 100), (q, y + h)], fill=(232, 224, 206), width=3)
dr.line([(x + 22, y + 120), (x + w - 22, y + 120)], fill=(232, 224, 206), width=3)
arch_win(dn, x + 22, y + 22, x + w - 22, y + h, (255, 222, 160)); arch_win(dg, x + 14, y + 14, x + w - 14, y + h, 0)
for q in range(x + 40, x + w - 30, 28): dn.line([(q, y + 100), (q, y + h)], fill=(40, 30, 20), width=3)
dn.line([(x + 22, y + 120), (x + w - 22, y + 120)], fill=(40, 30, 20), width=3)
people(x + 30, y + 160, x + w - 30, y + h - 2, (255, 222, 160), np.random.RandomState(73), 6)
def clock(d, cx_, cy_, r, night=False):
    d.ellipse([cx_ - r - 4, cy_ - r - 4, cx_ + r + 4, cy_ + r + 4], fill=(60, 56, 50) if not night else (90, 80, 60))
    d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(246, 242, 230) if not night else (255, 244, 214))
    for k in range(12):
        a = math.radians(k * 30); r0 = r * (0.78 if k % 3 else 0.68)
        d.line([(cx_ + r0 * math.sin(a), cy_ - r0 * math.cos(a)), (cx_ + r * 0.92 * math.sin(a), cy_ - r * 0.92 * math.cos(a))], fill=(30, 28, 26), width=3 if k % 3 == 0 else 2)
    for ang, L, wd in ((-60, 0.5, 5), (60, 0.78, 3)):   # 10:10
        a = math.radians(ang); d.line([(cx_, cy_), (cx_ + r * L * math.sin(a), cy_ - r * L * math.cos(a))], fill=(20, 20, 20), width=wd)
    d.ellipse([cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4], fill=(150, 30, 26))
clock(dr, x + w // 2, y + 70, 36); clock(dn, x + w // 2, y + 70, 36, True); dg.ellipse([x + w // 2 - 40, y + 30, x + w // 2 + 40, y + 110], fill=0)
newrow()
# ---------------------------------------------------------------- 2. покриви, корнизи, часовник, кула
x, y, w, h = cell('keremida', 256, 256); noise(x, y, w, h, (168, 74, 50), 14, 80); rs = np.random.RandomState(81)   # керемиди: редове (по v), вълни
for r in range(0, h, 10):
    dr.line([(x, y + r), (x + w, y + r)], fill=(122, 52, 36), width=2)
    for q in range((r // 10) % 2 * 8, w, 16): dr.arc([x + q, y + r - 4, x + q + 16, y + r + 8], 0, 180, fill=(140, 60, 40), width=1)
for _ in range(40): px, py = rs.randint(w - 16), rs.randint(h - 10); dr.rectangle([x + px, y + py, x + px + 14, y + py + 8], fill=dk((168, 74, 50), 0.75 + rs.rand() * 0.4))
streaks(x, y, w, h, 82, col=(90, 80, 70), n=20, k=0.18)
x, y, w, h = cell('lamarina', 128, 128); noise(x, y, w, h, (120, 128, 134), 8, 83)   # ламарина с фалцове (сива)
for q in range(0, w, 10): dr.line([(x + q, y), (x + q, y + h)], fill=(96, 104, 110), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(150, 156, 162), width=1)
x, y, w, h = cell('lamarina_zel', 128, 128); noise(x, y, w, h, (92, 150, 128), 12, 84)   # медна патина (кули, куполи)
for q in range(0, w, 10): dr.line([(x + q, y), (x + q, y + h)], fill=(70, 120, 102), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(130, 180, 158), width=1)
streaks(x, y, w, h, 85, col=(60, 90, 76), n=10, k=0.2)
x, y, w, h = cell('pokriv_ploski', 128, 128); noise(x, y, w, h, (140, 138, 132), 22, 86)
x, y, w, h = cell('kornizh', 128, 32); noise(x, y, w, h, (236, 226, 200), 5, 87)   # корниз/парапет: светли профили
for r in (6, 14, 22): dr.line([(x, y + r), (x + w, y + r)], fill=(206, 194, 166), width=2)
for q in range(4, w, 12): dr.rectangle([x + q, y + 24, x + q + 6, y + 31], fill=(214, 202, 176))
x, y, w, h = cell('cokal', 128, 32); noise(x, y, w, h, (150, 146, 136), 14, 88)   # каменен цокъл
for q in range(0, w, 24): dr.line([(x + q, y), (x + q, y + h)], fill=(120, 116, 108), width=2)
dr.line([(x, y + 15), (x + w, y + 15)], fill=(120, 116, 108), width=2)
x, y, w, h = cell('chasovnik', 128, 128); noise(x, y, w, h, (232, 216, 180), 6, 89); clock(dr, x + 64, y + 64, 54)   # часовникът (свети винаги)
noise_n = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.25; nig.paste(Image.fromarray(noise_n.astype('uint8')), (x, y)); clock(dn, x + 64, y + 64, 54, True); dg.rectangle([x, y, x + w, y + h], fill=0)
x, y, w, h = cell('kula_jaluzi', MW, MH); noise(x, y, w, h, (226, 208, 170), 7, 90)   # кулата: тесен прозорец с жалузи
arch_win(dr, x + 34, y + 16, x + 62, y + 92, (60, 56, 50))
for r in range(36, 92, 6): dr.line([(x + 34, y + r), (x + 62, y + r)], fill=(130, 120, 104), width=2)
lit(x + 36, y + 36, x + 60, y + 90, (90, 70, 40), 100)
x, y, w, h = cell('kula_tu', MW, MH); wall_bg(x, y, w, h, 'tu', 91); arch_win(dr, x + 34, y + 16, x + 62, y + 92, (60, 56, 50))
for r in range(36, 92, 6): dr.line([(x + 34, y + r), (x + 62, y + r)], fill=(130, 120, 104), width=2)
newrow()
# ---------------------------------------------------------------- 3. табелите на гарите (свети винаги) + номера на пероните
SIGNS = [('n_yavora', 'СПИРКА ЯВОРА'), ('n_lazuren', 'ГАРА ЛАЗУРЕН ДОЛ'), ('n_srebarni', 'ГАРА СРЕБЪРНИ ИЗВОРИ'), ('n_kamenna', 'ГАРА КАМЕННА РЕКА'),
         ('n_zvezdograd', 'ЦЕНТРАЛНА ГАРА ЗВЕЗДОГРАД')]
GREEN = (22, 72, 54); GOLD = (240, 206, 120)
for n_, t in SIGNS:
    x, y, w, h = cell(n_, 512, 80); noise(x, y, w, h, GREEN, 6, 100 + len(t))
    for d in (dr, dn):
        bg = GREEN if d is dr else (30, 96, 70)
        if d is dn: d.rectangle([x, y, x + w, y + h], fill=bg)
        d.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=GOLD, width=3)
        f_ = fit(t, w - 24, 52, FS, h=h); d.text((x + w // 2, y + h // 2 + 1), t, font=f_, fill=GOLD if d is dr else (255, 236, 170), anchor='mm')
    dg.rectangle([x, y, x + w, y + h], fill=0)
for i in range(1, 5):   # номерата на пероните (синьо-бяло)
    x, y, w, h = cell(f'n_peron{i}', 64, 48)
    for d in (dr, dn): d.rectangle([x, y, x + w, y + h], fill=(28, 70, 150) if d is dr else (60, 110, 220)); d.text((x + w // 2, y + h // 2), str(i), font=F(34), fill=(255, 255, 255), anchor='mm')
    dg.rectangle([x, y, x + w, y + h], fill=0)
x, y, w, h = cell('n_podlez', 128, 48)
for d in (dr, dn): d.rectangle([x, y, x + w, y + h], fill=(28, 70, 150) if d is dr else (60, 110, 220)); d.text((x + w // 2, y + h // 2), '↓ ПОДЛЕЗ', font=F(22), fill=(255, 255, 255), anchor='mm')
dg.rectangle([x, y, x + w, y + h], fill=0)
x, y, w, h = cell('n_kasa', 128, 48)
for d in (dr, dn): d.rectangle([x, y, x + w, y + h], fill=(24, 70, 52) if d is dr else (40, 110, 80)); d.text((x + w // 2, y + h // 2), 'БИЛЕТИ', font=F(24), fill=(255, 240, 200), anchor='mm')
dg.rectangle([x, y, x + w, y + h], fill=0)
newrow()
# ---------------------------------------------------------------- 4. перони, навеси, коловози, надлез
x, y, w, h = cell('peron', 128, 128); noise(x, y, w, h, (178, 174, 166), 12, 110)   # плочи; жълтата ивица и ръбът — горе (v = 1: към коловоза)
for q in range(0, w, 16): dr.line([(x + q, y), (x + q, y + h)], fill=(156, 152, 146), width=1)
for r in range(0, h, 16): dr.line([(x, y + r), (x + w, y + r)], fill=(156, 152, 146), width=1)
dr.rectangle([x, y, x + w, y + 8], fill=(230, 226, 216)); dr.rectangle([x, y + 14, x + w, y + 19], fill=(236, 196, 40))
x, y, w, h = cell('peron_rab', 128, 32); noise(x, y, w, h, (150, 146, 138), 12, 111); dr.rectangle([x, y, x + w, y + 5], fill=(226, 222, 212))
x, y, w, h = cell('relsi', 96, 128); noise(x, y, w, h, (112, 104, 96), 30, 112)   # коловоз: баласт, траверси, две релси (по v)
for r in range(4, h, 14): dr.rectangle([x + 8, y + r, x + w - 8, y + r + 6], fill=(92, 78, 64))
for q in (26, 66): dr.rectangle([x + q, y, x + q + 4, y + h], fill=(70, 68, 66)); dr.line([(x + q + 1, y), (x + q + 1, y + h)], fill=(196, 196, 196), width=1)
x, y, w, h = cell('navec_gore', 128, 128); noise(x, y, w, h, (110, 126, 116), 8, 113)   # навесът отгоре: зелена ламарина (вълни)
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(88, 104, 94), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(140, 156, 146), width=1)
streaks(x, y, w, h, 114, col=(70, 70, 64), n=10, k=0.16)
x, y, w, h = cell('navec_dolu', 128, 128); noise(x, y, w, h, (190, 172, 140), 8, 115)   # отдолу: летви + лампи (свети винаги — перонът е осветен)
for r in range(0, h, 8): dr.line([(x, y + r), (x + w, y + r)], fill=(160, 140, 110), width=2)
for q in range(16, w, 32):
    for r in range(16, h, 32): dr.rectangle([x + q - 8, y + r - 3, x + q + 8, y + r + 3], fill=(240, 236, 220))
glow_copy(x, y, w, h, 0.5)
for q in range(16, w, 32):
    for r in range(16, h, 32): dn.rectangle([x + q - 9, y + r - 4, x + q + 9, y + r + 4], fill=(255, 246, 216))
x, y, w, h = cell('trotoar', 128, 128); noise(x, y, w, h, (180, 176, 168), 12, 116)   # перонът под навеса: нощем — светло петно (свети винаги)
for q in range(0, w, 16): dr.line([(x + q, y), (x + q, y + h)], fill=(158, 154, 148), width=1)
for r in range(0, h, 16): dr.line([(x, y + r), (x + w, y + r)], fill=(158, 154, 148), width=1)
dr.rectangle([x, y, x + w, y + 8], fill=(230, 226, 216)); dr.rectangle([x, y + 14, x + w, y + 19], fill=(236, 196, 40))
yy, xx = np.mgrid[0:h, 0:w]; kk = np.clip(1.0 - np.abs(yy - h / 2) / (h / 2) * 0.6, 0, 1) * 0.6
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * kk[..., None] * np.array([1.0, 0.94, 0.82]); nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
x, y, w, h = cell('hale_staklo', 256, 256); grad(x, y, x + w, y + h, (120, 150, 166), 18, -10)   # стъкленото хале: стъкла между тъмни ребра; нощем — слабо топло (група 40)
rs = np.random.RandomState(117)
for k in range(6): q = rs.randint(w); dr.line([(x + q, y), (x + q - 60, y + h)], fill=(150, 178, 192), width=4 + rs.randint(6))
a = np.zeros((h, w, 3), np.float32); a[:] = (190, 160, 110); a *= 0.55 + 0.1 * np.sin(np.linspace(0, 6, h))[:, None, None]; nig.paste(Image.fromarray(a.astype('uint8')), (x, y)); dg.rectangle([x, y, x + w, y + h], fill=40)
for q in range(0, w, 32):
    for im_d in (dr, dn): im_d.rectangle([x + q, y, x + q + 4, y + h], fill=(52, 58, 62) if im_d is dr else (12, 12, 12))
for r in range(0, h, 64):
    for im_d in (dr, dn): im_d.rectangle([x, y + r, x + w, y + r + 5], fill=(52, 58, 62) if im_d is dr else (12, 12, 12))
x, y, w, h = cell('hale_chelo', 256, 128)   # челото на халето (полукръг): ветрило от ребра; долу — тъмен отвор за влаковете
grad(x, y, x + w, y + h, (120, 150, 166), 18, -6)
a = np.zeros((h, w, 3), np.float32); a[:] = (220, 186, 130); a *= 0.6; nig.paste(Image.fromarray(a.astype('uint8')), (x, y)); dg.rectangle([x, y, x + w, y + h], fill=40)
for k in range(0, 181, 15):
    t_ = math.radians(k)
    for im_d in (dr, dn): im_d.line([(x + w // 2, y + h), (x + w // 2 + (w // 2) * math.cos(t_), y + h - h * math.sin(t_))], fill=(52, 58, 62) if im_d is dr else (12, 12, 12), width=4)
for rr in (0.45, 0.75):
    for im_d in (dr, dn): im_d.arc([x + w // 2 - w * rr / 2, y + h - h * rr, x + w // 2 + w * rr / 2, y + h + h * rr], 180, 360, fill=(52, 58, 62) if im_d is dr else (12, 12, 12), width=4)
x, y, w, h = cell('most_strana', 256, 64); noise(x, y, w, h, (70, 92, 84), 6, 118)   # надлезът отстрани: стоманена обшивка с лента прозорци (свети винаги)
dr.rectangle([x, y + 16, x + w, y + 40], fill=(48, 60, 58))
for q in range(4, w, 20): dr.rectangle([x + q, y + 18, x + q + 15, y + 38], fill=(110, 140, 150)); lit(x + q, y + 18, x + q + 15, y + 38, WARM[1], 0)
dr.rectangle([x, y + h - 8, x + w, y + h], fill=(52, 64, 60))
x, y, w, h = cell('stalbi', 128, 128); noise(x, y, w, h, (70, 92, 84), 6, 119)   # стълбищната кула: стъкло + диагоналът на стълбите
dr.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], fill=(100, 128, 140))
for k in range(0, w, 12): dr.line([(x + 6 + k, y + h - 6), (x + 6 + k + 40, y + 6)], fill=(70, 92, 84), width=2)
lit(x + 6, y + 6, x + w - 6, y + h - 6, (150, 138, 112), 0)
for k in range(0, w, 12): dn.line([(x + 6 + k, y + h - 6), (x + 6 + k + 40, y + 6)], fill=(40, 40, 36), width=2)
x, y, w, h = cell('podlez', 128, 64); noise(x, y, w, h, (150, 146, 138), 10, 120)   # входът на подлеза (отгоре): стъпалата навътре в тъмното (свети винаги — слабо)
for r in range(0, h, 6): dr.rectangle([x + 10, y + r, x + w - 10, y + r + 3], fill=dk((180, 176, 168), 1.0 - r / h * 0.8))
lit(x + 10, y, x + w - 10, y + h, (120, 104, 80), 0)
newrow()
# ---------------------------------------------------------------- 5. будката (спирката), пейки, лампи, прелезът
x, y, w, h = cell('kiosk', MW, MH); noise(x, y, w, h, (60, 98, 80), 6, 130)   # будка за билети: зелена ламарина, прозорче „БИЛЕТИ“ (свети винаги)
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(48, 84, 66), width=2)
dr.rectangle([x + 16, y + 30, x + 80, y + 78], fill=(230, 224, 210)); dr.rectangle([x + 20, y + 34, x + 76, y + 74], fill=(80, 104, 116))
for d_ in (dr, dn): d_.rectangle([x + 12, y + 8, x + 84, y + 24], fill=(236, 232, 218) if d_ is dr else (250, 240, 210)); d_.text((x + 48, y + 16), 'БИЛЕТИ', font=F(13), fill=(24, 70, 52), anchor='mm')
lit(x + 20, y + 34, x + 76, y + 74, (255, 228, 176), 0); dg.rectangle([x + 12, y + 8, x + 84, y + 24], fill=0); dn.rectangle([x + 42, y + 52, x + 54, y + 74], fill=(120, 90, 60))
x, y, w, h = cell('kiosk_strana', MW, MH); noise(x, y, w, h, (60, 98, 80), 6, 131)
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(48, 84, 66), width=2)
dr.rectangle([x + 30, y + 30, x + 66, y + 60], fill=(80, 104, 116)); lit(x + 30, y + 30, x + 66, y + 60, (220, 190, 140), 120)
x, y, w, h = cell('darvo', 64, 64); noise(x, y, w, h, (150, 104, 62), 14, 132)
for r in range(0, h, 10): dr.line([(x, y + r), (x + w, y + r)], fill=(110, 74, 42), width=2)
x, y, w, h = cell('lampa', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(236, 230, 210)); dn.rectangle([x, y, x + w, y + h], fill=(255, 240, 200))   # глава на перонна лампа (свети винаги)
x, y, w, h = cell('svet_cherv', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(150, 40, 34)); dn.rectangle([x, y, x + w, y + h], fill=(40, 6, 4))   # прелезните лампи: тъмни в нощната карта — мигането е от кода (railx.js, свой материал)
x, y, w, h = cell('cherveno_bqlo', 128, 32)   # рамото на бариерата: червено/бяло (по u), светлоотразителни ивици
for k in range(8): dr.rectangle([x + k * 16, y, x + k * 16 + 15, y + h], fill=(206, 36, 30) if k % 2 == 0 else (244, 244, 240))
x, y, w, h = cell('kryst', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(206, 36, 30)); dr.rectangle([x + 4, y + 5, x + w - 4, y + h - 5], fill=(246, 246, 240))   # андреевски кръст: бяло с червен кант
x, y, w, h = cell('stalb_cb', 32, 128)   # стълбът на прелеза: черно-бели пояси
for k in range(8): dr.rectangle([x, y + k * 16, x + w, y + k * 16 + 15], fill=(24, 24, 26) if k % 2 == 0 else (240, 240, 236))
x, y, w, h = cell('ekran', 64, 64); noise(x, y, w, h, (26, 26, 28), 4, 133); dr.ellipse([x + 4, y + 4, x + w - 4, y + h - 4], outline=(244, 244, 240), width=3)   # черният щит зад лампите (бял кант)
x, y, w, h = cell('kutia', 64, 64); noise(x, y, w, h, (176, 180, 176), 6, 134); dr.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(130, 134, 130), width=2)   # кутията на механизма
dr.rectangle([x + w - 16, y + 30, x + w - 12, y + 36], fill=(60, 60, 60)); dr.polygon([(x + 26, y + 20), (x + 38, y + 20), (x + 30, y + 34), (x + 40, y + 34), (x + 24, y + 50), (x + 30, y + 36), (x + 22, y + 36)], fill=(236, 196, 40))
newrow()
# ---------------------------------------------------------------- 6. материали
for n_, c, amp in (('metal_tamen', (46, 48, 52), 8), ('metal_svetal', (176, 180, 184), 8), ('zelen_metal', (40, 76, 62), 8), ('beton', (184, 182, 176), 12), ('beton_tamen', (124, 124, 120), 12),
                   ('asfalt', (64, 66, 68), 10), ('bql', (236, 238, 238), 4), ('chakal', (120, 112, 104), 34), ('mazilka', (226, 208, 170), 7)):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, amp, 140 + len(n_))

# нощем всичко останало — слабо (тъмно копие на дневния цвят ~9 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.09).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
