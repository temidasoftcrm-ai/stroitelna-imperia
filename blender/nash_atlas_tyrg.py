# Атлас 2048² за НАШИТЕ търговски сгради на „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md, т. 3):
# първо — бензиностанцията (марка IMPERIA PETROL — измислена; без истински марки/лога). Един материал за всичко;
# нощем светят пикселите от нощната карта (навесът, ръбът му, витрината, табелите, таблото с цените, дисплеите).
#   python3 nash_atlas_tyrg.py <atlas.png> <nosht.png> <atlas.json>
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (110, 110, 112)); dr = ImageDraw.Draw(img)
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
def pad_edges(x, y, w, h):
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def ctext(d, x, y, t, f, fill): d.text((x, y), t, font=f, fill=fill, anchor='mm')
BLUE, BLUE2, ORANGE, WHITE = (18, 52, 120), (30, 80, 170), (240, 128, 24), (244, 244, 240)

# ---- настилки и стени
x, y, w, h = cell('beton', 256, 256); noise(x, y, w, h, (150, 150, 146), 14, 1); dr.line([(x, y + 1), (x + w, y + 1)], fill=(118, 118, 114), width=2); dr.line([(x + 1, y), (x + 1, y + h)], fill=(118, 118, 114), width=2)   # плочи 4 м с фуги
for k in range(6): dr.ellipse([x + 30 + k * 37, y + 60 + (k * 53) % 140, x + 52 + k * 37, y + 74 + (k * 53) % 140], fill=(132, 132, 128))   # петна
x, y, w, h = cell('asfalt', 256, 256); noise(x, y, w, h, (62, 62, 64), 16, 2)
x, y, w, h = cell('bordyur', 128, 32); noise(x, y, w, h, (176, 176, 170), 10, 3); dr.line([(x, y + 4), (x + w, y + 4)], fill=(200, 200, 196), width=3)
x, y, w, h = cell('liniq', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(236, 236, 230))
x, y, w, h = cell('liniq_j', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(236, 196, 40))
x, y, w, h = cell('stena_tyrg', 128, 128); noise(x, y, w, h, (214, 214, 208), 8, 4); [dr.line([(x, y + yy), (x + w, y + yy)], fill=(196, 196, 190), width=2) for yy in range(0, h, 32)]   # панели
x, y, w, h = cell('pokriv', 128, 128); noise(x, y, w, h, (92, 92, 94), 22, 5)
x, y, w, h = cell('metal', 32, 32); noise(x, y, w, h, (170, 174, 180), 8, 6)
x, y, w, h = cell('tamen', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(40, 42, 46))
x, y, w, h = cell('krovlq', 128, 128); noise(x, y, w, h, (196, 198, 202), 6, 7)
# ---- навесът: долу — светлинни панели (нощем светят), ръбът — марката
x, y, w, h = cell('navec_dolu', 512, 320); dr.rectangle([x, y, x + w, y + h], fill=(226, 228, 230))
for i in range(4):
    for j in range(2):
        px, py = x + 50 + i * 120, y + 70 + j * 140; dr.rectangle([px, py, px + 70, py + 40], fill=(250, 250, 246)); dn.rectangle([px, py, px + 70, py + 40], fill=(255, 250, 232))
x, y, w, h = cell('fascia', 1024, 64); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 12, x + w, y + h], fill=ORANGE); dr.rectangle([x, y, x + w, y + 8], fill=BLUE)
dn.rectangle([x, y + h - 12, x + w, y + h], fill=(255, 150, 40)); dn.rectangle([x, y, x + w, y + 8], fill=(60, 110, 230))
for xx in (x + 170, x + 640):
    dr.rounded_rectangle([xx - 22, y + 14, xx + 22, y + 48], 6, fill=BLUE); ctext(dr, xx, y + 31, 'IP', F(22), WHITE)   # знакът (измислен): IP
    ctext(dr, xx + 160, y + 31, 'IMPERIA PETROL', F(28), BLUE); ctext(dn, xx + 160, y + 31, 'IMPERIA PETROL', F(28), (120, 170, 255)); dn.rounded_rectangle([xx - 22, y + 14, xx + 22, y + 48], 6, fill=(80, 130, 240))
x, y, w, h = cell('fascia_k', 512, 64); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 12, x + w, y + h], fill=ORANGE); dr.rectangle([x, y, x + w, y + 8], fill=BLUE)
dn.rectangle([x, y + h - 12, x + w, y + h], fill=(255, 150, 40)); dn.rectangle([x, y, x + w, y + 8], fill=(60, 110, 230)); dr.rounded_rectangle([x + 234, y + 14, x + 278, y + 48], 6, fill=BLUE); ctext(dr, x + 256, y + 31, 'IP', F(22), WHITE); dn.rounded_rectangle([x + 234, y + 14, x + 278, y + 48], 6, fill=(80, 130, 240))
x, y, w, h = cell('kolona', 64, 256); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 40, x + w, y + h], fill=BLUE); dr.rectangle([x, y + h - 48, x + w, y + h - 40], fill=ORANGE)
# ---- островите и колонките
x, y, w, h = cell('ostrov', 256, 32); dr.rectangle([x, y, x + w, y + h], fill=(196, 196, 190)); [dr.rectangle([x + k, y, x + k + 16, y + h], fill=(232, 190, 40)) for k in range(0, w, 32)]
x, y, w, h = cell('kolonka', 96, 240); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y, x + w, y + 34], fill=BLUE); ctext(dr, x + w // 2, y + 17, 'IP', F(20), WHITE); dn.rectangle([x, y, x + w, y + 34], fill=(60, 110, 230))
dr.rectangle([x + 10, y + 46, x + w - 10, y + 100], fill=(24, 28, 30)); [ctext(d_, x + w // 2, y + 60 + k * 18, t, F(13, FN), c) for d_, c in ((dr, (120, 240, 140)), (dn, (120, 255, 150))) for k, t in enumerate(('12.40 €', '9.38 л'))]   # дисплеят
for k, (t, c) in enumerate((('95', (40, 150, 60)), ('98', (30, 90, 180)), ('D', (30, 30, 30)))): dr.rounded_rectangle([x + 8 + k * 28, y + 112, x + 30 + k * 28, y + 136], 4, fill=c); ctext(dr, x + 19 + k * 28, y + 124, t, F(13), WHITE)   # бутоните
dr.rectangle([x, y + h - 60, x + w, y + h], fill=(206, 208, 212)); dr.rectangle([x, y + h - 66, x + w, y + h - 60], fill=ORANGE)
x, y, w, h = cell('kolonka_bok', 64, 240); dr.rectangle([x, y, x + w, y + h], fill=(226, 228, 230)); dr.rectangle([x, y, x + w, y + 34], fill=BLUE); dr.rectangle([x, y + h - 66, x + w, y + h - 60], fill=ORANGE); dn.rectangle([x, y, x + w, y + 34], fill=(40, 80, 190))
x, y, w, h = cell('markuch', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(22, 22, 24))
x, y, w, h = cell('pistolet', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(36, 120, 50))
x, y, w, h = cell('stulbche', 32, 64); [dr.rectangle([x, y + k, x + w, y + k + 8], fill=(236, 196, 40) if (k // 8) % 2 == 0 else (24, 24, 24)) for k in range(0, h, 8)]
# ---- магазинът: витрина (нощем — топла светлина отвътре), надпис, врата
x, y, w, h = cell('vitrina', 640, 192); dr.rectangle([x, y, x + w, y + h], fill=(70, 74, 80))
for i in range(8):
    px = x + 8 + i * 79; glass = (96, 120, 140) if i not in (3, 4) else (84, 104, 122)
    dr.rectangle([px, y + 8, px + 71, y + h - 30], fill=glass); dn.rectangle([px, y + 8, px + 71, y + h - 30], fill=(255, 214, 150))
    if i not in (3, 4):
        for k in range(3): dr.rectangle([px + 4, y + 50 + k * 40, px + 67, y + 56 + k * 40], fill=(150, 130, 110)); [dr.rectangle([px + 6 + j * 10, y + 34 + k * 40, px + 13 + j * 10, y + 50 + k * 40], fill=[(200, 60, 50), (60, 140, 200), (230, 200, 60), (80, 170, 90)][(i + j + k) % 4]) for j in range(6)]   # рафтовете
dr.rectangle([x + 245, y + 6, x + 395, y + h - 28], outline=(200, 204, 210), width=5); dr.line([(x + 320, y + 6), (x + 320, y + h - 28)], fill=(200, 204, 210), width=4)   # плъзгащата се врата
dr.rectangle([x + 20, y + 40, x + 90, y + 100], fill=(240, 128, 24)); ctext(dr, x + 55, y + 70, '24/7', F(20), WHITE); dn.rectangle([x + 20, y + 40, x + 90, y + 100], fill=(255, 150, 40))   # плакат
dr.rectangle([x, y + h - 30, x + w, y + h], fill=(120, 122, 126))
x, y, w, h = cell('nadpis', 640, 48); dr.rectangle([x, y, x + w, y + h], fill=BLUE); ctext(dr, x + w // 2, y + 24, 'IMPERIA PETROL  ·  МАГАЗИН  ·  КАФЕ  ·  24/7', F(26), WHITE); ctext(dn, x + w // 2, y + 24, 'IMPERIA PETROL  ·  МАГАЗИН  ·  КАФЕ  ·  24/7', F(26), (230, 240, 255))
# ---- миялната клетка, таблото с цените, дребните
x, y, w, h = cell('mivka_stena', 128, 128); noise(x, y, w, h, (190, 206, 220), 8, 8); dr.rectangle([x, y + h - 24, x + w, y + h], fill=BLUE)
x, y, w, h = cell('mivka_nadpis', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=ORANGE); ctext(dr, x + w // 2, y + 24, 'АВТОМИВКА', F(28), WHITE); ctext(dn, x + w // 2, y + 24, 'АВТОМИВКА', F(28), (255, 236, 200))
x, y, w, h = cell('chetka', 64, 128); [dr.rectangle([x + k, y, x + k + 8, y + h], fill=(40, 110, 210) if (k // 8) % 2 == 0 else (230, 90, 40)) for k in range(0, w, 8)]
x, y, w, h = cell('totem', 160, 400); dr.rectangle([x, y, x + w, y + h], fill=BLUE); dr.rectangle([x + 6, y + 6, x + w - 6, y + 96], fill=WHITE); dr.rounded_rectangle([x + 50, y + 16, x + 110, y + 60], 8, fill=BLUE); ctext(dr, x + 80, y + 38, 'IP', F(30), WHITE); ctext(dr, x + 80, y + 78, 'IMPERIA PETROL', F(15), BLUE)
dn.rectangle([x + 6, y + 6, x + w - 6, y + 96], fill=(230, 236, 255)); dn.rounded_rectangle([x + 50, y + 16, x + 110, y + 60], 8, fill=(60, 110, 230))
for k, (t, p) in enumerate((('А95', '1.32'), ('А98', '1.49'), ('ДИЗЕЛ', '1.35'), ('LPG', '0.63'))):
    yy = y + 120 + k * 68; dr.rectangle([x + 8, yy, x + w - 8, yy + 56], fill=(16, 18, 22)); dr.text((x + 16, yy + 28), t, font=F(18), fill=WHITE, anchor='lm'); dr.text((x + w - 14, yy + 28), p, font=F(26, FN), fill=(255, 70, 50), anchor='rm')
    dn.text((x + 16, yy + 28), t, font=F(18), fill=(200, 210, 230), anchor='lm'); dn.text((x + w - 14, yy + 28), p, font=F(26, FN), fill=(255, 80, 50), anchor='rm')
x, y, w, h = cell('kosh', 32, 64); dr.rectangle([x, y, x + w, y + h], fill=(40, 110, 70)); dr.rectangle([x, y, x + w, y + 8], fill=(30, 30, 30))
x, y, w, h = cell('vazduh', 64, 96); dr.rectangle([x, y, x + w, y + h], fill=(220, 40, 40)); ctext(dr, x + 32, y + 22, 'ВЪЗДУХ', F(12), WHITE); ctext(dr, x + 32, y + 40, 'ВОДА', F(12), WHITE); dr.rectangle([x + 12, y + 52, x + 52, y + 78], fill=(30, 30, 30)); ctext(dn, x + 32, y + 22, 'ВЪЗДУХ', F(12), (255, 120, 100))
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 9); dr.ellipse([x + 12, y + 12, x + 52, y + 52], outline=(90, 90, 92), width=4)
x, y, w, h = cell('gaz_kletka', 128, 96); dr.rectangle([x, y, x + w, y + h], fill=(232, 232, 228)); [dr.line([(x + k, y), (x + k, y + h)], fill=(150, 150, 150), width=2) for k in range(0, w, 10)]; dr.rectangle([x, y, x + w, y + 22], fill=BLUE); ctext(dr, x + w // 2, y + 11, 'ПРОПАН-БУТАН', F(13), WHITE)
x, y, w, h = cell('lampa', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(240, 240, 230)); dn.rectangle([x, y, x + w, y + h], fill=(255, 240, 210))
x, y, w, h = cell('trava', 128, 128); noise(x, y, w, h, (74, 118, 58), 30, 10)
# ---- втора измислена марка (варианти): SOKOL PETROL — зелено/жълто; клетките с наставка _b
def marka(SX, NAME, AB, C1, C2, C1n, C2n):
    x, y, w, h = cell('fascia' + SX, 1024, 64); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 12, x + w, y + h], fill=C2); dr.rectangle([x, y, x + w, y + 8], fill=C1)
    dn.rectangle([x, y + h - 12, x + w, y + h], fill=C2n); dn.rectangle([x, y, x + w, y + 8], fill=C1n)
    for xx in (x + 170, x + 640):
        dr.rounded_rectangle([xx - 22, y + 14, xx + 22, y + 48], 6, fill=C1); ctext(dr, xx, y + 31, AB, F(22), WHITE); dn.rounded_rectangle([xx - 22, y + 14, xx + 22, y + 48], 6, fill=C1n)
        ctext(dr, xx + 160, y + 31, NAME, F(28), C1); ctext(dn, xx + 160, y + 31, NAME, F(28), C1n)
    x, y, w, h = cell('fascia_k' + SX, 512, 64); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 12, x + w, y + h], fill=C2); dr.rectangle([x, y, x + w, y + 8], fill=C1)
    dn.rectangle([x, y + h - 12, x + w, y + h], fill=C2n); dn.rectangle([x, y, x + w, y + 8], fill=C1n); dr.rounded_rectangle([x + 234, y + 14, x + 278, y + 48], 6, fill=C1); ctext(dr, x + 256, y + 31, AB, F(22), WHITE); dn.rounded_rectangle([x + 234, y + 14, x + 278, y + 48], 6, fill=C1n)
    x, y, w, h = cell('kolona' + SX, 64, 256); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y + h - 40, x + w, y + h], fill=C1); dr.rectangle([x, y + h - 48, x + w, y + h - 40], fill=C2)
    x, y, w, h = cell('kolonka' + SX, 96, 240); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y, x + w, y + 34], fill=C1); ctext(dr, x + w // 2, y + 17, AB, F(20), WHITE); dn.rectangle([x, y, x + w, y + 34], fill=C1n)
    dr.rectangle([x + 10, y + 46, x + w - 10, y + 100], fill=(24, 28, 30)); [ctext(d_, x + w // 2, y + 60 + k * 18, t, F(13, FN), c) for d_, c in ((dr, (120, 240, 140)), (dn, (120, 255, 150))) for k, t in enumerate(('18.75 €', '14.2 л'))]
    for k, (t, c) in enumerate((('95', (40, 150, 60)), ('D', (30, 30, 30)), ('LPG', (200, 120, 20)))): dr.rounded_rectangle([x + 8 + k * 28, y + 112, x + 30 + k * 28, y + 136], 4, fill=c); ctext(dr, x + 19 + k * 28, y + 124, t[:2], F(13), WHITE)
    dr.rectangle([x, y + h - 60, x + w, y + h], fill=(206, 208, 212)); dr.rectangle([x, y + h - 66, x + w, y + h - 60], fill=C2)
    x, y, w, h = cell('kolonka_bok' + SX, 64, 240); dr.rectangle([x, y, x + w, y + h], fill=(226, 228, 230)); dr.rectangle([x, y, x + w, y + 34], fill=C1); dr.rectangle([x, y + h - 66, x + w, y + h - 60], fill=C2); dn.rectangle([x, y, x + w, y + 34], fill=C1n)
    x, y, w, h = cell('nadpis' + SX, 640, 48); dr.rectangle([x, y, x + w, y + h], fill=C1); ctext(dr, x + w // 2, y + 24, NAME + '  ·  МАГАЗИН  ·  ЗАКУСКИ  ·  24/7', F(26), WHITE); ctext(dn, x + w // 2, y + 24, NAME + '  ·  МАГАЗИН  ·  ЗАКУСКИ  ·  24/7', F(26), (230, 255, 230))
    x, y, w, h = cell('totem' + SX, 160, 400); dr.rectangle([x, y, x + w, y + h], fill=C1); dr.rectangle([x + 6, y + 6, x + w - 6, y + 96], fill=WHITE); dr.rounded_rectangle([x + 50, y + 16, x + 110, y + 60], 8, fill=C1); ctext(dr, x + 80, y + 38, AB, F(30), WHITE); ctext(dr, x + 80, y + 78, NAME, F(15), C1)
    dn.rectangle([x + 6, y + 6, x + w - 6, y + 96], fill=(230, 255, 236)); dn.rounded_rectangle([x + 50, y + 16, x + 110, y + 60], 8, fill=C1n)
    for k, (t, pr) in enumerate((('А95', '1.29'), ('А100', '1.52'), ('ДИЗЕЛ', '1.33'), ('LPG', '0.61'))):
        yy = y + 120 + k * 68; dr.rectangle([x + 8, yy, x + w - 8, yy + 56], fill=(16, 18, 22)); dr.text((x + 16, yy + 28), t, font=F(18), fill=WHITE, anchor='lm'); dr.text((x + w - 14, yy + 28), pr, font=F(26, FN), fill=(255, 210, 40), anchor='rm')
        dn.text((x + 16, yy + 28), t, font=F(18), fill=(200, 230, 210), anchor='lm'); dn.text((x + w - 14, yy + 28), pr, font=F(26, FN), fill=(255, 220, 60), anchor='rm')
marka('_b', 'SOKOL PETROL', 'SP', (22, 110, 60), (250, 200, 30), (60, 210, 110), (255, 220, 60))
x, y, w, h = cell('kamioni', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(236, 196, 40)); ctext(dr, x + 32, y + 32, 'TIR', F(20), (20, 20, 20))   # табелата за камионите
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
img.save(OUT); nig.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
