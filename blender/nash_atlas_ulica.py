# Атлас 2048² за НАШАТА улица на „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md, т. 3): лампи (боя на стълбовете,
# основи с болтове, капаци, табелки с номер, банери, саксии), светофари (кутии, лещи, таймер, стрелка, трамваен, пешеходен, бутон),
# пътни знаци — Европа (Виенска конвенция) и САЩ (MUTCD), щитове на пътищата (E-, A-, I-, US-номера), километрични табелки.
# Един материал за всичко; светещите части (абажурите, лещите) — с материалите на играта. Нощна карта: светлоотразителното фолио на знаците.
#   python3 nash_atlas_ulica.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (90, 90, 92)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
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
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise_fill(x, y, w, h, col, amp, seed, vert_hi=True):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col
    a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    if vert_hi:   # отблясък по дължината (цилиндрите: u е по обиколката)
        u = np.linspace(0, 1, w)[None, :, None]; a *= 0.78 + 0.35 * np.clip(1 - np.abs(u - 0.35) * 3, 0, 1)
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def ctext(d, cxx, cyy, t, f, fill): d.text((cxx, cyy), t, font=f, fill=fill, anchor='mm')
def refl(x, y, w, h, k=0.35):   # нощем: светлоотразителното фолио на знака (леко)
    reg = img.crop((x, y, x + w, y + h)); a = np.asarray(reg).astype(float) * k; nig.paste(Image.fromarray(a.astype('uint8')), (x, y))

# ---------- боя (стълбове, рамена): 64×128, u — по обиколката
PAINT = {'cheren': (34, 36, 36), 'zelen': (32, 62, 46), 'antracit': (62, 66, 70), 'pocink': (150, 156, 160), 'bql': (225, 226, 222), 'bronz': (96, 72, 46), 'sin': (30, 56, 104), 'cherven': (150, 34, 30), 'zhalt': (220, 172, 30), 'siv': (118, 122, 126)}
for i, (k, c) in enumerate(PAINT.items()):
    x, y, w, h = cell('boya_' + k, 64, 128); noise_fill(x, y, w, h, c, 14, 10 + i); pad_edges(x, y, w, h)
# ---------- основи: чугунена (канелюри + болтове), бетонна с болтове, капак за обслужване, табелка с номер
for i, (k, c) in enumerate([('cheren', PAINT['cheren']), ('zelen', PAINT['zelen']), ('antracit', PAINT['antracit']), ('pocink', PAINT['pocink'])]):
    x, y, w, h = cell('osnova_' + k, 128, 64); noise_fill(x, y, w, h, c, 12, 40 + i)
    for xx in range(0, w, 16): dr.line([(x + xx, y + 8), (x + xx, y + h - 10)], fill=tuple(int(v * 0.6) for v in c), width=3)   # канелюри
    dr.rectangle([x, y + h - 10, x + w, y + h], fill=tuple(int(v * 0.8) for v in c))
    for xx in range(10, w, 32): dr.ellipse([x + xx - 4, y + h - 9, x + xx + 4, y + h - 1], fill=(170, 170, 165))   # болтовете
    pad_edges(x, y, w, h)
x, y, w, h = cell('beton_osnova', 128, 64); noise_fill(x, y, w, h, (150, 148, 142), 30, 50, False)
for xx in (14, 50, 78, 114): dr.ellipse([x + xx - 5, y + 8, x + xx + 5, y + 18], fill=(110, 110, 112)); dr.ellipse([x + xx - 2, y + 11, x + xx + 2, y + 15], fill=(200, 200, 196))
pad_edges(x, y, w, h)
for i, k in enumerate(['antracit', 'pocink', 'zelen', 'cheren']):   # капакът (вратичката за кабелите) — върху боята
    c = PAINT[k]; x, y, w, h = cell('kapak_' + k, 64, 128); noise_fill(x, y, w, h, c, 12, 60 + i)
    dr.rounded_rectangle([x + 16, y + 30, x + 48, y + 100], 4, outline=tuple(int(v * 0.5) for v in c), width=3); dr.ellipse([x + 38, y + 60, x + 44, y + 66], fill=(30, 30, 30))
    dr.rectangle([x + 14, y + 104, x + 50, y + 118], fill=(240, 240, 235)); ctext(dr, x + 32, y + 111, str(120 + i * 37), F(12), (0, 0, 0))   # номерът на стълба
    pad_edges(x, y, w, h)
for i, (bg, fg, t) in enumerate([((245, 245, 240), (0, 0, 0), 'А 127'), ((250, 210, 40), (0, 0, 0), '0418'), ((20, 60, 140), (255, 255, 255), 'L-36'), ((240, 240, 240), (180, 20, 20), '№ 52')]):
    x, y, w, h = cell(f'nomer_{i}', 64, 32); dr.rectangle([x, y, x + w, y + h], fill=bg); dr.rectangle([x + 1, y + 1, x + w - 2, y + h - 2], outline=fg, width=2); ctext(dr, x + w // 2, y + h // 2, t, F(16), fg); pad_edges(x, y, w, h)
# ---------- банери (двустранни платна по стълбовете) и висящи саксии
BAN = [((180, 30, 40), (255, 255, 255), 'ФЕСТ'), ((30, 90, 160), (255, 220, 60), '2027'), ((40, 120, 70), (255, 255, 255), 'ПАРК'), ((240, 190, 30), (40, 40, 40), 'ЛЯТО'), ((110, 40, 120), (255, 255, 255), 'ДЖАЗ'), ((20, 20, 24), (230, 190, 90), 'ТЕАТЪР')]
for i, (bg, fg, t) in enumerate(BAN):
    x, y, w, h = cell(f'baner_{i}', 96, 224); dr.rectangle([x, y, x + w, y + h], fill=bg)
    lay = Image.new('RGBA', (h, w), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((h // 2, w // 2), t, font=F(56), fill=fg + (255,), anchor='mm'); lay = lay.rotate(90, expand=True); img.paste(lay, (x, y), lay)
    dr.rectangle([x, y, x + w, y + 6], fill=(40, 40, 40)); dr.rectangle([x, y + h - 6, x + w, y + h], fill=(40, 40, 40)); pad_edges(x, y, w, h)
for i in range(3):
    x, y, w, h = cell(f'saksia_{i}', 128, 64); rs = random.Random(70 + i)
    dr.rectangle([x, y + 30, x + w, y + h], fill=[(60, 50, 40), (30, 34, 30), (120, 60, 40)][i])
    for _ in range(140): px, py = x + rs.randint(0, w - 6), y + rs.randint(0, 38); c = rs.choice([(220, 40, 60), (250, 200, 40), (240, 240, 240), (200, 60, 160), (250, 120, 30)]) if rs.random() < 0.55 else rs.choice([(40, 110, 40), (60, 140, 50), (30, 90, 40)]); dr.ellipse([px, py, px + 6, py + 6], fill=c)
    pad_edges(x, y, w, h)
x, y, w, h = cell('kabel', 32, 64); dr.rectangle([x, y, x + w, y + h], fill=(18, 18, 18)); pad_edges(x, y, w, h)
x, y, w, h = cell('steklo', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(240, 228, 196)); dr.rectangle([x, y, x + w, y + h], outline=(30, 30, 30), width=5); dr.line([(x + 32, y), (x + 32, y + h)], fill=(30, 30, 30), width=3); dn.rectangle([x, y, x + w, y + h], fill=(255, 200, 120)); pad_edges(x, y, w, h)

# ---------- светофари: кутия (лице с 3 тъмни лещи, вертикално и хоризонтално), жълт/черен гръб, козирка, таймер, стрелка, трамваен, пешеходен, бутон
newrow()
def lenses(x, y, w, h, vert, cols, dark=0.28):
    n = len(cols)
    for k, c in enumerate(cols):
        if vert: cxx, cyy, r = x + w // 2, y + h * (k + 0.5) / n, min(w, h / n) * 0.36
        else: cxx, cyy, r = x + w * (k + 0.5) / n, y + h // 2, min(h, w / n) * 0.36
        dr.ellipse([cxx - r - 4, cyy - r - 4, cxx + r + 4, cyy + r + 4], fill=(10, 10, 10)); dr.ellipse([cxx - r, cyy - r, cxx + r, cyy + r], fill=tuple(int(v * dark) for v in c))
x, y, w, h = cell('tl_lice_v', 64, 192); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24)); lenses(x, y, w, h, True, [(255, 40, 30), (255, 190, 20), (40, 220, 90)]); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_lice_h', 192, 64); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24)); lenses(x, y, w, h, False, [(255, 40, 30), (255, 190, 20), (40, 220, 90)]); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_kutia', 64, 64); noise_fill(x, y, w, h, (24, 25, 26), 8, 90, False); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_gryb', 96, 224); dr.rectangle([x, y, x + w, y + h], fill=(20, 20, 20)); dr.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(250, 200, 20), width=8); refl(x, y, w, h, 0.25); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_taimer', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(12, 12, 12)); ctext(dr, x + 32, y + 32, '15', F(34, FN), (90, 20, 15)); ctext(dn, x + 32, y + 32, '15', F(34, FN), (255, 60, 40)); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_strelka', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24)); dr.ellipse([x + 6, y + 6, x + 58, y + 58], fill=(10, 30, 16)); dr.polygon([(x + 18, y + 28), (x + 36, y + 28), (x + 36, y + 18), (x + 50, y + 32), (x + 36, y + 46), (x + 36, y + 36), (x + 18, y + 36)], fill=(40, 110, 60)); dn.polygon([(x + 18, y + 28), (x + 36, y + 28), (x + 36, y + 18), (x + 50, y + 32), (x + 36, y + 46), (x + 36, y + 36), (x + 18, y + 36)], fill=(60, 255, 120)); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_migasht', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24)); dr.ellipse([x + 8, y + 8, x + 56, y + 56], fill=(120, 90, 10)); dn.ellipse([x + 8, y + 8, x + 56, y + 56], fill=(255, 190, 20)); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_tramvai', 64, 192); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24))
for k, sh in enumerate(['-', '|', '/']):
    cyy = y + 32 + k * 64; dr.ellipse([x + 6, cyy - 26, x + 58, cyy + 26], fill=(14, 14, 14)); c = (170, 170, 160)
    if sh == '-': dr.rectangle([x + 16, cyy - 4, x + 48, cyy + 4], fill=c); dn.rectangle([x + 16, cyy - 4, x + 48, cyy + 4], fill=(255, 255, 230))
    elif sh == '|': dr.rectangle([x + 28, cyy - 16, x + 36, cyy + 16], fill=c)
    else: dr.line([(x + 20, cyy + 14), (x + 44, cyy - 14)], fill=c, width=8)
pad_edges(x, y, w, h)
x, y, w, h = cell('tl_peshe', 64, 128); dr.rectangle([x, y, x + w, y + h], fill=(22, 23, 24))
for k, (c, walk) in enumerate([((255, 40, 30), False), ((40, 220, 90), True)]):
    cyy = y + 32 + k * 64; dr.rectangle([x + 6, cyy - 28, x + 58, cyy + 28], fill=(10, 10, 10)); col = tuple(int(v * 0.35) for v in c)
    dr.ellipse([x + 28, cyy - 22, x + 36, cyy - 14], fill=col); dr.rectangle([x + 27, cyy - 12, x + 37, cyy + 6], fill=col)
    if walk: dr.line([(x + 30, cyy + 6), (x + 22, cyy + 22)], fill=col, width=5); dr.line([(x + 34, cyy + 6), (x + 42, cyy + 22)], fill=col, width=5)
    else: dr.rectangle([x + 27, cyy + 6, x + 37, cyy + 22], fill=col)
pad_edges(x, y, w, h)
x, y, w, h = cell('tl_buton', 64, 96); dr.rectangle([x, y, x + w, y + h], fill=(240, 196, 20)); dr.rectangle([x + 8, y + 8, x + 56, y + 40], fill=(20, 20, 20)); ctext(dr, x + 32, y + 24, 'ЧАКАЙ', F(11), (255, 80, 60)); dr.ellipse([x + 20, y + 52, x + 44, y + 76], fill=(40, 40, 40)); dr.ellipse([x + 25, y + 57, x + 39, y + 71], fill=(200, 200, 200)); ctext(dr, x + 32, y + 86, 'НАТИСНИ', F(10), (0, 0, 0)); pad_edges(x, y, w, h)
x, y, w, h = cell('tl_buton_us', 64, 96); dr.rectangle([x, y, x + w, y + h], fill=(230, 230, 225)); ctext(dr, x + 32, y + 16, 'PUSH', F(14), (0, 0, 0)); ctext(dr, x + 32, y + 32, 'BUTTON', F(11), (0, 0, 0)); dr.ellipse([x + 20, y + 48, x + 44, y + 72], fill=(40, 40, 40)); dr.ellipse([x + 25, y + 53, x + 39, y + 67], fill=(200, 200, 200)); pad_edges(x, y, w, h)

# ---------- пътни знаци, Европа (Виенска конвенция): 128×128, гърбът — сива боя
newrow()
RED, BLUE, WHITE, BLACK, YEL = (200, 24, 30), (0, 76, 152), (250, 250, 248), (14, 14, 14), (250, 196, 0)
def tri(d, x, y, w, h, down=False, border=RED, fill=WHITE, bw=12):
    m = 6
    P = [(x + w / 2, y + h - m), (x + m, y + m + 8), (x + w - m, y + m + 8)] if down else [(x + w / 2, y + m), (x + m, y + h - m - 8), (x + w - m, y + h - m - 8)]
    d.polygon(P, fill=border); c = (x + w / 2, y + h * (0.42 if down else 0.6)); k = 1 - bw * 2.6 / w
    d.polygon([(c[0] + (px - c[0]) * k, c[1] + (py - c[1]) * k) for px, py in P], fill=fill)
def circ(d, x, y, w, h, border=RED, fill=WHITE, bw=13):
    d.ellipse([x + 4, y + 4, x + w - 4, y + h - 4], fill=border); d.ellipse([x + 4 + bw, y + 4 + bw, x + w - 4 - bw, y + h - 4 - bw], fill=fill)
def eu(name, fn):
    x, y, w, h = cell('eu_' + name, 128, 128); dr.rectangle([x, y, x + w, y + h], fill=(128, 132, 136)); fn(dr, x, y, w, h); refl(x, y, w, h); pad_edges(x, y, w, h)
def stop_oct(d, x, y, w, h, txt='STOP', sz=34):
    r = w / 2 - 4; c = (x + w / 2, y + h / 2); P = [(c[0] + r * math.cos(math.pi / 8 + k * math.pi / 4), c[1] + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(P, fill=WHITE); d.polygon([(c[0] + (px - c[0]) * 0.9, c[1] + (py - c[1]) * 0.9) for px, py in P], fill=RED); ctext(d, c[0], c[1], txt, F(sz), WHITE)
eu('stop', lambda d, x, y, w, h: stop_oct(d, x, y, w, h))
eu('yield', lambda d, x, y, w, h: tri(d, x, y, w, h, True))
eu('prio', lambda d, x, y, w, h: (d.polygon([(x + 64, y + 4), (x + 124, y + 64), (x + 64, y + 124), (x + 4, y + 64)], fill=WHITE), d.polygon([(x + 64, y + 22), (x + 106, y + 64), (x + 64, y + 106), (x + 22, y + 64)], fill=YEL)))
eu('noentry', lambda d, x, y, w, h: (d.ellipse([x + 4, y + 4, x + 124, y + 124], fill=RED), d.rectangle([x + 24, y + 54, x + 104, y + 74], fill=WHITE)))
for sp in (20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 130):
    eu(f'speed{sp}', lambda d, x, y, w, h, sp=sp: (circ(d, x, y, w, h), ctext(d, x + 64, y + 66, str(sp), F(54 if sp < 100 else 44, FN), BLACK)))
eu('speedend', lambda d, x, y, w, h: (d.ellipse([x + 4, y + 4, x + 124, y + 124], fill=(40, 40, 40)), d.ellipse([x + 7, y + 7, x + 121, y + 121], fill=WHITE), ctext(d, x + 64, y + 66, '50', F(54, FN), (150, 150, 150)), [d.line([(x + 30 + k * 7, y + 104 + k), (x + 98 + k * 7 - 14, y + 24 + k)], fill=BLACK, width=2) for k in range(5)]))
def rb(d, x, y, w, h):
    d.ellipse([x + 4, y + 4, x + 124, y + 124], fill=BLUE)
    for k in range(3):
        a = k * 2.094; px, py = x + 64 + 32 * math.cos(a), y + 64 + 32 * math.sin(a); d.arc([x + 32, y + 32, x + 96, y + 96], math.degrees(a) + 20, math.degrees(a) + 100, fill=WHITE, width=10)
        hx, hy = x + 64 + 32 * math.cos(a + 1.75), y + 64 + 32 * math.sin(a + 1.75); d.polygon([(hx + 12 * math.cos(a + 1.75 + 1.57), hy + 12 * math.sin(a + 1.75 + 1.57)), (hx - 10 * math.cos(a + 1.75), hy - 10 * math.sin(a + 1.75)), (hx + 10 * math.cos(a + 1.75), hy + 10 * math.sin(a + 1.75))], fill=WHITE)
eu('roundabout', rb)
def ped_fig(d, cx_, cy_, s, col):
    d.ellipse([cx_ - 5 * s, cy_ - 26 * s, cx_ + 5 * s, cy_ - 16 * s], fill=col); d.line([(cx_, cy_ - 14 * s), (cx_ - 2 * s, cy_ + 4 * s)], fill=col, width=int(6 * s))
    d.line([(cx_ - 2 * s, cy_ + 4 * s), (cx_ - 12 * s, cy_ + 22 * s)], fill=col, width=int(5 * s)); d.line([(cx_ - 2 * s, cy_ + 4 * s), (cx_ + 10 * s, cy_ + 22 * s)], fill=col, width=int(5 * s)); d.line([(cx_ - 1 * s, cy_ - 8 * s), (cx_ + 12 * s, cy_ + 2 * s)], fill=col, width=int(4 * s))
eu('peshehodna', lambda d, x, y, w, h: (d.rectangle([x + 4, y + 4, x + 124, y + 124], fill=BLUE), d.polygon([(x + 64, y + 14), (x + 116, y + 108), (x + 12, y + 108)], fill=WHITE), [d.rectangle([x + 30 + k * 16, y + 92, x + 38 + k * 16, y + 104], fill=BLACK) for k in range(5)], ped_fig(d, x + 66, y + 70, 1.0, BLACK)))
eu('parking', lambda d, x, y, w, h: (d.rectangle([x + 4, y + 4, x + 124, y + 124], fill=BLUE), ctext(d, x + 64, y + 66, 'P', F(92, FN), WHITE)))
eu('zavoi_l', lambda d, x, y, w, h: (tri(d, x, y, w, h), d.line([(x + 72, y + 98), (x + 72, y + 72), (x + 56, y + 56)], fill=BLACK, width=8), d.polygon([(x + 46, y + 46), (x + 64, y + 50), (x + 50, y + 64)], fill=BLACK)))
eu('zavoi_d', lambda d, x, y, w, h: (tri(d, x, y, w, h), d.line([(x + 56, y + 98), (x + 56, y + 72), (x + 72, y + 56)], fill=BLACK, width=8), d.polygon([(x + 82, y + 46), (x + 64, y + 50), (x + 78, y + 64)], fill=BLACK)))
def works(d, x, y, w, h):
    tri(d, x, y, w, h); ped_fig(d, x + 60, y + 78, 0.85, BLACK); d.polygon([(x + 70, y + 98), (x + 90, y + 98), (x + 80, y + 84)], fill=BLACK); d.line([(x + 68, y + 72), (x + 82, y + 88)], fill=BLACK, width=4)
eu('remont', works)
eu('deca', lambda d, x, y, w, h: (tri(d, x, y, w, h), ped_fig(d, x + 54, y + 80, 0.8, BLACK), ped_fig(d, x + 76, y + 84, 0.65, BLACK)))
eu('dvupos', lambda d, x, y, w, h: (tri(d, x, y, w, h), d.line([(x + 54, y + 100), (x + 54, y + 56)], fill=BLACK, width=7), d.polygon([(x + 46, y + 60), (x + 62, y + 60), (x + 54, y + 46)], fill=BLACK), d.line([(x + 74, y + 56), (x + 74, y + 100)], fill=BLACK, width=7), d.polygon([(x + 66, y + 96), (x + 82, y + 96), (x + 74, y + 110)], fill=BLACK)))
eu('nalqvo', lambda d, x, y, w, h: (d.ellipse([x + 4, y + 4, x + 124, y + 124], fill=BLUE), d.line([(x + 76, y + 100), (x + 76, y + 60), (x + 44, y + 60)], fill=WHITE, width=12), d.polygon([(x + 28, y + 60), (x + 50, y + 42), (x + 50, y + 78)], fill=WHITE)))
eu('nadqsno', lambda d, x, y, w, h: (d.ellipse([x + 4, y + 4, x + 124, y + 124], fill=BLUE), d.line([(x + 52, y + 100), (x + 52, y + 60), (x + 84, y + 60)], fill=WHITE, width=12), d.polygon([(x + 100, y + 60), (x + 78, y + 42), (x + 78, y + 78)], fill=WHITE)))
eu('bezparking', lambda d, x, y, w, h: (circ(d, x, y, w, h, fill=BLUE, bw=12), d.line([(x + 30, y + 30), (x + 98, y + 98)], fill=RED, width=12)))
eu('bezspirane', lambda d, x, y, w, h: (circ(d, x, y, w, h, fill=BLUE, bw=12), d.line([(x + 30, y + 30), (x + 98, y + 98)], fill=RED, width=12), d.line([(x + 98, y + 30), (x + 30, y + 98)], fill=RED, width=12)))
eu('ednopos', lambda d, x, y, w, h: (d.rectangle([x + 4, y + 24, x + 124, y + 104], fill=BLUE), d.rectangle([x + 22, y + 56, x + 84, y + 72], fill=WHITE), d.polygon([(x + 84, y + 44), (x + 110, y + 64), (x + 84, y + 84)], fill=WHITE)))
eu('spirka', lambda d, x, y, w, h: (d.rectangle([x + 4, y + 4, x + 124, y + 124], fill=BLUE), d.rectangle([x + 18, y + 18, x + 110, y + 110], fill=WHITE), d.rounded_rectangle([x + 30, y + 36, x + 98, y + 92], 8, fill=BLUE), d.rectangle([x + 36, y + 44, x + 92, y + 64], fill=WHITE), d.ellipse([x + 36, y + 86, x + 50, y + 100], fill=BLACK), d.ellipse([x + 78, y + 86, x + 92, y + 100], fill=BLACK)))
eu('zadyn', lambda d, x, y, w, h: (d.rectangle([x + 4, y + 4, x + 124, y + 124], fill=BLUE), d.rectangle([x + 56, y + 46, x + 72, y + 112], fill=WHITE), d.rectangle([x + 32, y + 28, x + 96, y + 46], fill=RED)))
# ---------- САЩ (MUTCD)
newrow()
def us(name, w, h, fn):
    x, y, ww, hh = cell('us_' + name, w, h); dr.rectangle([x, y, x + ww, y + hh], fill=(128, 132, 136)); fn(dr, x, y, ww, hh); refl(x, y, ww, hh); pad_edges(x, y, ww, hh)
us('stop', 128, 128, lambda d, x, y, w, h: stop_oct(d, x, y, w, h))
us('yield', 128, 128, lambda d, x, y, w, h: (tri(d, x, y, w, h, True), ctext(d, x + 64, y + 44, 'YIELD', F(20), RED)))
us('noentry', 128, 128, lambda d, x, y, w, h: (d.rectangle([x, y, x + w, y + h], fill=WHITE), d.ellipse([x + 6, y + 6, x + 122, y + 122], fill=RED), d.rectangle([x + 18, y + 56, x + 110, y + 72], fill=WHITE), ctext(d, x + 64, y + 36, 'DO NOT', F(18), WHITE), ctext(d, x + 64, y + 94, 'ENTER', F(18), WHITE)))
for sp in (25, 30, 35, 45, 55, 65):
    us(f'speed{sp}', 96, 128, lambda d, x, y, w, h, sp=sp: (d.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=WHITE), d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=BLACK, width=3), ctext(d, x + 48, y + 26, 'SPEED', F(17), BLACK), ctext(d, x + 48, y + 44, 'LIMIT', F(17), BLACK), ctext(d, x + 48, y + 88, str(sp), F(52, FN), BLACK)))
us('speedend', 96, 128, lambda d, x, y, w, h: (d.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=WHITE), d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=BLACK, width=3), ctext(d, x + 48, y + 30, 'END', F(22), BLACK), ctext(d, x + 48, y + 64, 'SPEED', F(17), BLACK), ctext(d, x + 48, y + 88, 'LIMIT', F(17), BLACK)))
def diamond(d, x, y, w, h, col=YEL): d.polygon([(x + w / 2, y + 2), (x + w - 2, y + h / 2), (x + w / 2, y + h - 2), (x + 2, y + h / 2)], fill=BLACK); d.polygon([(x + w / 2, y + 8), (x + w - 8, y + h / 2), (x + w / 2, y + h - 8), (x + 8, y + h / 2)], fill=col)
us('peshehodna', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h, (190, 230, 30)), ped_fig(d, x + 64, y + 70, 1.15, BLACK)))
us('zavoi_l', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h), d.line([(x + 72, y + 96), (x + 72, y + 66), (x + 52, y + 50)], fill=BLACK, width=9), d.polygon([(x + 40, y + 40), (x + 62, y + 44), (x + 46, y + 62)], fill=BLACK)))
us('zavoi_d', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h), d.line([(x + 56, y + 96), (x + 56, y + 66), (x + 76, y + 50)], fill=BLACK, width=9), d.polygon([(x + 88, y + 40), (x + 66, y + 44), (x + 82, y + 62)], fill=BLACK)))
us('remont', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h, (245, 120, 20)), ctext(d, x + 64, y + 46, 'ROAD', F(17), BLACK), ctext(d, x + 64, y + 64, 'WORK', F(17), BLACK), ctext(d, x + 64, y + 82, 'AHEAD', F(17), BLACK)))
us('roundabout', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h), d.arc([x + 40, y + 40, x + 88, y + 88], 20, 340, fill=BLACK, width=8)))
us('ednopos', 160, 64, lambda d, x, y, w, h: (d.rectangle([x, y, x + w, y + h], fill=BLACK), d.rectangle([x + 8, y + 18, x + 120, y + 46], fill=WHITE), d.polygon([(x + 120, y + 8), (x + 152, y + 32), (x + 120, y + 56)], fill=WHITE), ctext(d, x + 64, y + 32, 'ONE WAY', F(20), BLACK)))
us('bezparking', 96, 128, lambda d, x, y, w, h: (d.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=WHITE), d.ellipse([x + 14, y + 30, x + 82, y + 98], outline=RED, width=8), ctext(d, x + 48, y + 64, 'P', F(44, FN), BLACK), d.line([(x + 24, y + 40), (x + 72, y + 88)], fill=RED, width=8), ctext(d, x + 48, y + 16, 'NO', F(14), RED)))
us('parking', 96, 128, lambda d, x, y, w, h: (d.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=WHITE), ctext(d, x + 48, y + 56, 'P', F(64, FN), (20, 110, 50)), ctext(d, x + 48, y + 106, 'PARKING', F(14), (20, 110, 50))))
us('deca', 128, 128, lambda d, x, y, w, h: (diamond(d, x, y, w, h, (190, 230, 30)), ped_fig(d, x + 54, y + 72, 0.9, BLACK), ped_fig(d, x + 78, y + 78, 0.7, BLACK)))
# ---------- щитове на пътищата: E-номер (зелен), A-номер (БГ/ЕС магистрала: син/зелен), Interstate (САЩ), US route, км табелка
newrow()
for e in ('E80', 'E79', 'E85', 'E70', 'E773', 'E871', 'E55', 'E95'):
    x, y, w, h = cell('shtit_' + e, 96, 56); dr.rectangle([x, y, x + w, y + h], fill=(0, 112, 60)); dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=WHITE, width=3); ctext(dr, x + 48, y + 28, e, F(30), WHITE); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
for a, col in (('A1', (0, 112, 60)), ('A2', (0, 112, 60)), ('A3', (0, 112, 60)), ('A4', (0, 112, 60)), ('A6', (0, 112, 60)), ('1', (0, 76, 152)), ('5', (0, 76, 152)), ('8', (0, 76, 152))):
    x, y, w, h = cell('shtit_' + a, 72, 56); dr.rectangle([x, y, x + w, y + h], fill=col); dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=WHITE, width=3); ctext(dr, x + 36, y + 28, a, F(32), WHITE); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
def interstate(d, x, y, w, h, n):
    d.rectangle([x, y, x + w, y + h], fill=(128, 132, 136)); P = [(x + 6, y + 18), (x + w / 2, y + 8), (x + w - 6, y + 18), (x + w - 8, y + 60), (x + w / 2, y + h - 4), (x + 8, y + 60)]
    d.polygon(P, fill=WHITE); d.polygon([(x + w / 2 + (px - x - w / 2) * 0.9, y + 45 + (py - y - 45) * 0.9) for px, py in P], fill=(0, 56, 150)); d.rectangle([x + 12, y + 18, x + w - 12, y + 30], fill=(190, 20, 30))
    ctext(d, x + w / 2, y + 24, 'INTERSTATE', F(9), WHITE); ctext(d, x + w / 2, y + 56, n, F(32), WHITE)
for n in ('95', '80', '87', '278', '495', '90', '10', '5'):
    x, y, w, h = cell('shtit_I' + n, 96, 96); interstate(dr, x, y, w, h, n); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
for n in ('1', '9', '22'):
    x, y, w, h = cell('shtit_US' + n, 96, 96); dr.rectangle([x, y, x + w, y + h], fill=BLACK); dr.polygon([(x + 10, y + 8), (x + 86, y + 8), (x + 88, y + 40), (x + 48, y + 90), (x + 8, y + 40)], fill=WHITE); ctext(dr, x + 48, y + 44, n, F(36), BLACK); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
for k in ('km', 'mile'):
    x, y, w, h = cell('tabelka_' + k, 64, 96); dr.rectangle([x, y, x + w, y + h], fill=WHITE if k == 'km' else (0, 112, 60)); dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=BLACK if k == 'km' else WHITE, width=3)
    ctext(dr, x + 32, y + 30, '124' if k == 'km' else 'MILE', F(20 if k == 'km' else 14), BLACK if k == 'km' else WHITE); ctext(dr, x + 32, y + 66, '+5' if k == 'km' else '37', F(22), BLACK if k == 'km' else WHITE); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
# фоновете на табелите (текстът е в играта, на платно): зелен / син / жълт / бял, + рамка; гредата на портала
for k, c in (('zelen', (0, 112, 60)), ('sin', (0, 76, 152)), ('zhalt', (250, 196, 0)), ('bql', WHITE), ('kafqv', (110, 60, 30))):
    x, y, w, h = cell('tabela_' + k, 128, 64); dr.rectangle([x, y, x + w, y + h], fill=c); dr.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], outline=WHITE if k not in ('bql', 'zhalt') else BLACK, width=3); refl(x, y, w, h, 0.4); pad_edges(x, y, w, h)
x, y, w, h = cell('reshetka', 128, 64); dr.rectangle([x, y, x + w, y + h], fill=(160, 166, 170)); [dr.line([(x + k, y), (x + k + 32, y + h)], fill=(110, 114, 118), width=4) for k in range(-32, w, 32)]; [dr.line([(x + k + 32, y), (x + k, y + h)], fill=(110, 114, 118), width=4) for k in range(-32, w, 32)]; dr.rectangle([x, y, x + w, y + 6], fill=(120, 124, 128)); dr.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 124, 128)); pad_edges(x, y, w, h)
x, y, w, h = cell('gryb_znak', 64, 64); noise_fill(x, y, w, h, (150, 154, 158), 10, 300, False); dr.rectangle([x + 24, y, x + 40, y + h], fill=(120, 124, 128)); pad_edges(x, y, w, h)

img.save(OUT); nig.save(NIGHT)
json.dump({'size': S, 'rects': rects}, open(JS, 'w'), ensure_ascii=False, indent=0)
print('клетки:', len(rects), 'до y =', cy + rowh)
