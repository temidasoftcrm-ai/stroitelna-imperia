# Атлас 2048² за НАШИТЕ панелни блокове (Източна Европа, соцпанел) на „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md, т. 3):
# всички блокове на една текстура → един материал. Клетка = един панел: 3 м широк × 2,8 м висок (етаж), 256 px.
# Детайлите — в текстурата: фугите между панелите, прозорците, балконите (открити, усвоени/остъклени, с пране, сателитна чиния, климатик),
# ЕПК балконските ленти, входовете с козирка, графитите ниско, потеците (износване). Похватите — като Kvartalat/blender/nash_atlas_ny.py.
# Изход: атлас (PNG) + нощна карта (emission: светещите прозорци) + JSON с правоъгълниците (px).
#   python3 nash_atlas_imperia.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1], sys.argv[2], sys.argv[3]
S = 2048; C = 256; PAD = 4
img = Image.new('RGB', (S, S), (60, 60, 62)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'

def cell(name, w=C, h=C):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    rects[name] = [x, y, w, h]; return x, y, w, h

def noise(w, h, amp, seed):
    rs = np.random.RandomState(seed); n = rs.rand(h // 8 + 2, w // 8 + 2)
    n = np.array(Image.fromarray((n * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0
    return (n - 0.5) * amp + (rs.rand(h, w) - 0.5) * amp * 0.4

def base(x, y, w, h, col, amp, seed, dirt=0.12):
    arr = np.zeros((h, w, 3)); arr[:] = col; arr += noise(w, h, amp, seed)[..., None]
    arr *= (1 - dirt * np.linspace(0, 1, h)[:, None, None])   # потъмняване надолу
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype('uint8')), (x, y))

def pad_edges(x, y, w, h):
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))

def bricks(x, y, w, h, col, seed):
    rs = random.Random(seed); arr = np.zeros((h, w, 3)); arr[:] = (150, 140, 128)
    rows = 38; bh = h / rows; bw = bh * 3.1
    for r in range(rows):
        xx = -(bw / 2 if r % 2 else 0)
        while xx < w:
            c = np.array(col) * (0.8 + rs.random() * 0.35)
            x0, x1, y0, y1 = int(max(0, xx + 1)), int(min(w, xx + bw - 1)), int(r * bh + 1), int((r + 1) * bh - 1)
            if x1 > x0: arr[y0:y1, x0:x1] = c
            xx += bw
    arr += noise(w, h, 26, seed)[..., None]; arr *= (1 - 0.1 * np.linspace(0, 1, h)[:, None, None])
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype('uint8')), (x, y))

def pane(x0, y0, x1, y1, rs, lit_p=0.35, tint=(70, 90, 115)):
    top, bot = np.array(tint), np.array(tint) * 0.35
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, y1 - y0); dr.line([(x0, yy), (x1, yy)], fill=tuple(int(v) for v in top * (1 - t) + bot * t))
    dr.polygon([(x0 + 4, y1), (x0 + 14, y1), (x1 - 4, y0 + 6), (x1 - 4, y0 + 18)], fill=tuple(min(255, int(v * 1.35)) for v in tint))   # отблясък
    if rs.random() < lit_p:   # нощем свети
        warm = rs.choice([(255, 205, 120), (255, 225, 160), (230, 240, 255), (255, 190, 100)])
        dn.rectangle([x0, y0, x1, y1], fill=warm)
        if rs.random() < 0.5: dn.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=(150, 60, 40))   # перде

def window(x, y, wx0, wy0, wx1, wy1, rs, frame=(235, 232, 225), sill=True, split=True, tint=(70, 90, 115), lit_p=0.35):
    dr.rectangle([x + wx0 - 4, y + wy0 - 4, x + wx1 + 4, y + wy1 + 4], fill=frame)
    if split:
        mx = (wx0 + wx1) // 2
        pane(x + wx0, y + wy0, x + mx - 2, y + wy1, rs, lit_p, tint); pane(x + mx + 2, y + wy0, x + wx1, y + wy1, random.Random(rs.random()), lit_p, tint)
    else: pane(x + wx0, y + wy0, x + wx1, y + wy1, rs, lit_p, tint)
    if sill: dr.rectangle([x + wx0 - 8, y + wy1 + 4, x + wx1 + 8, y + wy1 + 10], fill=(200, 198, 190))

GRAF = ['ЛЕВСКИ', 'БОТЕВ', 'ЦСКА', 'ЛОКО', 'SOFIA', 'ВЪЗРАЖДАНЕ', 'NO LIMIT', 'KRASI+IVA', 'ZONA']
def graffiti(x, y, w, h, rs):
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); t = rs.choice(GRAF)
    f = ImageFont.truetype(FB, 52)
    while d.textlength(t, font=f) > w * 0.86: f = ImageFont.truetype(FB, f.size - 3)
    fill = rs.choice([(255, 60, 160), (60, 200, 255), (255, 220, 40), (110, 240, 90), (255, 110, 30)]); tx, ty = int((w - d.textlength(t, font=f)) / 2), int(h * 0.62)
    for dx in (-3, 0, 3):
        for dy in (-3, 0, 3): d.text((tx + dx, ty + dy), t, font=f, fill=(20, 15, 25, 255))
    d.text((tx, ty), t, font=f, fill=fill + (255,))
    layer = layer.rotate(rs.uniform(-6, 6), resample=Image.BICUBIC); img.paste(layer, (x, y), layer)

def streaks(x, y, w, h, rs, k=0.75):   # потеци от фугите/первазите (износване)
    for _ in range(rs.randint(3, 7)):
        sx = x + rs.randint(6, w - 6); sy = y + rs.randint(0, h // 2); L = rs.randint(40, h - (sy - y))
        for t in range(L):
            px = img.getpixel((sx, sy + t)); a = 1 - (1 - k) * (1 - t / L)
            img.putpixel((sx, sy + t), tuple(int(c * a) for c in px)); img.putpixel((sx + 1, sy + t), tuple(int(c * (a + 1) / 2) for c in px))

def joints(x, y, w, h, col):   # фугите между панелите: отгоре и отляво (повтарят се при съседните клетки)
    jc = tuple(int(c * 0.62) for c in col)
    dr.rectangle([x, y, x + w, y + 3], fill=jc); dr.rectangle([x, y, x + 3, y + h], fill=jc)
    dr.line([(x, y + 4), (x + w, y + 4)], fill=tuple(min(255, int(c * 1.08)) for c in col), width=1)

def railing(x0, y0, x1, y1, col=(60, 62, 66)):
    dr.rectangle([x0, y0, x1, y0 + 5], fill=col)
    for xx in range(x0, x1, 9): dr.line([(xx, y0), (xx, y1)], fill=col, width=2)

PANEL = [('bql', (208, 205, 195)), ('bej', (212, 194, 158)), ('siv', (158, 158, 154)), ('ohra', (204, 168, 112))]
WIN = (54, 70, 202, 178)   # прозорецът в панела (px)
for i, (nm, col) in enumerate(PANEL):
    sd = 1000 + i * 50
    def P(name, seed, dirt=0.07):
        x, y, w, h = cell(f'p_{nm}_{name}'); base(x, y, w, h, col, 14, seed, dirt); joints(x, y, w, h, col); return x, y, w, h, random.Random(seed)
    x, y, w, h, rs = P('win', sd); window(x, y, *WIN, rs); pad_edges(x, y, w, h)
    x, y, w, h, rs = P('win2', sd + 1, 0.12); window(x, y, *WIN, rs); streaks(x, y, w, h, rs); pad_edges(x, y, w, h)   # износен
    x, y, w, h, rs = P('win3', sd + 2); window(x, y, 40, 70, 120, 178, rs); window(x, y, 146, 70, 216, 178, random.Random(sd + 9), split=False); pad_edges(x, y, w, h)   # два прозореца (кухня+стая)
    x, y, w, h, rs = P('bal', sd + 3)   # открит балкон: врата+прозорец зад плътен парапет с перила
    window(x, y, 26, 56, 92, 200, rs, split=False, sill=False); window(x, y, 118, 56, 230, 150, rs)
    dr.rectangle([x + 10, y + 158, x + 246, y + 250], fill=tuple(int(c * 0.93) for c in col)); dr.line([(x + 10, y + 158), (x + 246, y + 158)], fill=tuple(int(c * 0.6) for c in col), width=4)
    dr.rectangle([x + 10, y + 246, x + 246, y + 256], fill=tuple(int(c * 0.55) for c in col)); pad_edges(x, y, w, h)
    x, y, w, h, rs = P('gol', sd + 4); pad_edges(x, y, w, h)
    x, y, w, h, rs = P('gol2', sd + 5, 0.14); streaks(x, y, w, h, rs, 0.7); pad_edges(x, y, w, h)
    x, y, w, h, rs = P('vhod', sd + 6, 0.16)   # входът: двукрила врата, козирка, номер
    dr.rectangle([x + 60, y + 92, x + 196, y + 256], fill=(70, 74, 80)); dr.rectangle([x + 70, y + 102, x + 125, y + 250], fill=(60, 82, 104)); dr.rectangle([x + 131, y + 102, x + 186, y + 250], fill=(60, 82, 104))
    dn.rectangle([x + 70, y + 102, x + 186, y + 250], fill=(255, 220, 150))
    dr.rectangle([x + 36, y + 70, x + 220, y + 90], fill=(130, 130, 128)); dr.rectangle([x + 36, y + 88, x + 220, y + 94], fill=(70, 70, 70))
    dr.ellipse([x + 104, y + 22, x + 152, y + 58], fill=(30, 60, 140)); dr.text((x + 128, y + 40), str(i + 1), font=ImageFont.truetype(FB, 26), fill=(255, 255, 255), anchor='mm')   # табелката с номера
    dr.rectangle([x + 164, y + 40, x + 178, y + 58], fill=(240, 236, 210)); dn.rectangle([x + 164, y + 40, x + 178, y + 58], fill=(255, 230, 160)); dn.ellipse([x + 140, y + 30, x + 202, y + 92], fill=(90, 70, 40)); dn.rectangle([x + 164, y + 40, x + 178, y + 58], fill=(255, 240, 190))   # лампата над вратата (нощем свети)
    graffiti(x, y + 10, w, h // 2 + 60, rs) if rs.random() < 0.3 else None; pad_edges(x, y, w, h)
    x, y, w, h, rs = P('graf', sd + 7, 0.18); window(x, y, *WIN, rs, lit_p=0.2)   # партер с графити и решетка
    for xx in range(WIN[0], WIN[2], 12): dr.line([(x + xx, y + WIN[1]), (x + xx, y + WIN[3])], fill=(40, 40, 40), width=3)
    graffiti(x, y + 40, w, h - 40, rs); pad_edges(x, y, w, h)

# балкони, общи за всички цветове (рамката е панел със собствен цвят): усвоени/остъклени, пране, чиния, климатик
USV = [((240, 240, 236), (90, 120, 150)), ((120, 80, 50), (70, 90, 100)), ((230, 230, 225), (60, 110, 90)), ((180, 150, 110), (90, 100, 120))]
for i, (fr, tint) in enumerate(USV):
    x, y, w, h = cell(f'bal_usv_{i}'); rs = random.Random(1500 + i); base(x, y, w, h, (190, 186, 176), 12, 1500 + i, 0.08); joints(x, y, w, h, (190, 186, 176))
    dr.rectangle([x + 8, y + 40, x + 248, y + 250], fill=fr)   # дограмата
    n = rs.choice([3, 4, 5]); pw = 232 // n
    for k in range(n): pane(x + 12 + k * pw, y + 46, x + 8 + (k + 1) * pw, y + 150, random.Random(rs.random()), 0.35, tint)
    lower = rs.choice([fr, (150, 150, 150), (200, 120, 80), (110, 150, 190)]); dr.rectangle([x + 10, y + 158, x + 246, y + 248], fill=lower)   # долната плоскост — всеки различна
    dr.line([(x + 8, y + 154), (x + 248, y + 154)], fill=tuple(int(c * 0.6) for c in fr), width=4); pad_edges(x, y, w, h)
x, y, w, h = cell('bal_prane'); rs = random.Random(1600); base(x, y, w, h, (190, 186, 176), 12, 1600, 0.08); joints(x, y, w, h, (190, 186, 176))
window(x, y, 26, 56, 92, 200, rs, split=False, sill=False); window(x, y, 118, 56, 230, 150, rs)
dr.line([(x + 14, y + 118), (x + 242, y + 118)], fill=(30, 30, 30), width=2)
for xx in range(20, 230, 22): c = rs.choice([(230, 60, 60), (240, 240, 240), (70, 110, 200), (250, 210, 60), (90, 170, 90)]); dr.rectangle([x + xx, y + 118, x + xx + 16, y + 118 + rs.randint(26, 48)], fill=c)
dr.rectangle([x + 10, y + 164, x + 246, y + 250], fill=(185, 180, 170)); railing(x + 10, y + 158, x + 246, y + 250); pad_edges(x, y, w, h)
x, y, w, h = cell('bal_chinia'); rs = random.Random(1601); base(x, y, w, h, (190, 186, 176), 12, 1601, 0.08); joints(x, y, w, h, (190, 186, 176))
window(x, y, 26, 56, 92, 200, rs, split=False, sill=False); window(x, y, 118, 56, 230, 150, rs)
dr.rectangle([x + 10, y + 158, x + 246, y + 250], fill=(196, 190, 178)); dr.ellipse([x + 150, y + 120, x + 234, y + 204], fill=(225, 225, 222)); dr.ellipse([x + 162, y + 132, x + 222, y + 192], fill=(200, 200, 198)); dr.line([(x + 192, y + 162), (x + 222, y + 132)], fill=(60, 60, 60), width=3)
pad_edges(x, y, w, h)
x, y, w, h = cell('win_klima'); rs = random.Random(1602); base(x, y, w, h, (190, 186, 176), 12, 1602, 0.08); joints(x, y, w, h, (190, 186, 176)); window(x, y, *WIN, rs)
dr.rectangle([x + 150, y + 190, x + 236, y + 246], fill=(228, 228, 224)); dr.ellipse([x + 160, y + 196, x + 204, y + 240], fill=(150, 150, 150)); dr.line([(x + 220, y + 246), (x + 220, y + 256)], fill=(80, 80, 80), width=2)
streaks(x, y, w, h, rs); pad_edges(x, y, w, h)
for i in range(2):   # ЕПК балконска лента: непрекъсната бетонна плоскост с кантове (за полоските отпред)
    x, y, w, h = cell(f'epk_lenta_{i}'); rs = random.Random(1700 + i); col = (196, 192, 184) if i == 0 else (176, 168, 150)
    base(x, y, w, h, (60, 66, 74), 8, 1700 + i, 0)   # сянката зад лентата
    window(x, y, 30, 30, 120, 150, rs, split=False, sill=False); window(x, y, 140, 30, 226, 120, rs)
    dr.rectangle([x, y + 150, x + w, y + 256], fill=col); dr.rectangle([x, y + 150, x + w, y + 160], fill=tuple(int(c * 1.08) for c in col)); dr.rectangle([x, y + 244, x + w, y + 256], fill=tuple(int(c * 0.6) for c in col))
    for xx in range(0, w, 64): dr.line([(x + xx, y + 152), (x + xx, y + 246)], fill=tuple(int(c * 0.7) for c in col), width=2)
    streaks(x, y + 150, w, 100, rs, 0.8); pad_edges(x, y, w, h)
x, y, w, h = cell('pokriv_bitum'); base(x, y, w, h, (58, 58, 60), 22, 1800, 0)
for yy in range(0, h, 40): dr.line([(x, y + yy), (x + w, y + yy)], fill=(48, 48, 50), width=2)
pad_edges(x, y, w, h)
x, y, w, h = cell('pokriv_chakal'); base(x, y, w, h, (124, 120, 112), 44, 1801, 0); pad_edges(x, y, w, h)
x, y, w, h = cell('beton'); base(x, y, w, h, (150, 148, 142), 18, 1802, 0.05); pad_edges(x, y, w, h)
x, y, w, h = cell('cokal'); base(x, y, w, h, (110, 108, 104), 26, 1803, 0.1); dr.rectangle([x, y, x + w, y + 8], fill=(90, 88, 84)); pad_edges(x, y, w, h)
x, y, w, h = cell('mashinno'); base(x, y, w, h, (170, 168, 160), 16, 1804, 0.1); dr.rectangle([x + 90, y + 120, x + 166, y + 256], fill=(80, 84, 90)); dr.rectangle([x + 30, y + 40, x + 80, y + 80], fill=(70, 80, 90)); pad_edges(x, y, w, h)
x, y, w, h = cell('atika'); base(x, y, w, h, (176, 174, 168), 12, 1805, 0.02); dr.rectangle([x, y, x + w, y + 10], fill=(120, 120, 118)); pad_edges(x, y, w, h)

# ---------- за истинските тераси (геометрия): парапети 3 × 1,4 м (половин клетка) и сенници
def parapet(name, col, seed, grid=False, stripe=None):
    x, y, w, h = cell(name, C, 128); rs = random.Random(seed)
    if grid:
        base(x, y, w, h, (70, 74, 78), 6, seed, 0); dr.rectangle([x, y, x + w, y + 10], fill=(50, 52, 56)); dr.rectangle([x, y + h - 10, x + w, y + h], fill=(150, 148, 142))
        for xx in range(0, w, 12): dr.line([(x + xx, y + 10), (x + xx, y + h - 10)], fill=(40, 42, 46), width=3)
    else:
        base(x, y, w, h, col, 14, seed, 0.15); dr.rectangle([x, y, x + w, y + 8], fill=tuple(int(c * 0.75) for c in col)); dr.rectangle([x, y + h - 8, x + w, y + h], fill=tuple(int(c * 0.6) for c in col))
        if stripe: dr.rectangle([x, y + 30, x + w, y + 44], fill=stripe)
        streaks(x, y, w, h, rs, 0.8)
    pad_edges(x, y, w, h)
parapet('parapet_beton', (186, 182, 172), 1900); parapet('parapet_zel', (96, 140, 96), 1901); parapet('parapet_zhalt', (214, 186, 90), 1902)
parapet('parapet_kaf', (150, 110, 80), 1903); parapet('parapet_resh', None, 1904, grid=True)
for i, (c1, c2) in enumerate([((200, 60, 50), (240, 236, 226)), ((40, 110, 70), (230, 226, 210))]):
    x, y, w, h = cell(f'sennik_{i}', C, 128)
    for xx in range(0, w, 32): dr.rectangle([x + xx, y, x + xx + 15, y + h], fill=c1); dr.rectangle([x + xx + 16, y, x + xx + 31, y + h], fill=c2)
    pad_edges(x, y, w, h)

img.save(OUT); nig.save(NIGHT)
json.dump({'size': S, 'cell_m': [3.0, 2.8], 'rects': rects}, open(JS, 'w'), ensure_ascii=False, indent=0)
print('клетки:', len(rects), 'до y =', cy + rowh)
