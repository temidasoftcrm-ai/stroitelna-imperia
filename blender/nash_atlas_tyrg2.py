# Атлас 2048² №2 за НАШИТЕ търговски сгради (по ~/Documents/Games/shared/3D_STANDART.md, т. 3): квартални магазини, супермаркети,
# офиси, търговски центрове. Марките и имената — измислени. Нощем светят пикселите от нощната карта (витрини, прозорци, надписи).
#   python3 nash_atlas_tyrg2.py <atlas.png> <nosht.png> <atlas.json>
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
WHITE = (244, 244, 240)
def stoki(x0, y0, w, h, seed):   # рафтове със стоки (през стъклото)
    rs = np.random.RandomState(seed); dr.rectangle([x0, y0, x0 + w, y0 + h], fill=(96, 112, 124))
    for k in range(int(h // 26)):
        yy = y0 + 8 + k * 26; dr.rectangle([x0 + 2, yy + 18, x0 + w - 2, yy + 21], fill=(150, 140, 128))
        for j in range(0, w - 8, 9): c = [(200, 60, 50), (60, 140, 200), (230, 200, 60), (80, 170, 90), (230, 230, 230), (210, 120, 40)][rs.randint(6)]; dr.rectangle([x0 + 4 + j, yy + 4 + rs.randint(5), x0 + 10 + j, yy + 18], fill=c)

# ---------- общи: стени, покриви, настилки
x, y, w, h = cell('mag_stena', 256, 256); noise(x, y, w, h, (226, 212, 186), 10, 1); dr.rectangle([x, y + h - 40, x + w, y + h], fill=(120, 116, 110))   # мазилка + цокъл
x, y, w, h = cell('mag_stena2', 256, 256); noise(x, y, w, h, (184, 206, 214), 10, 2); dr.rectangle([x, y + h - 40, x + w, y + h], fill=(96, 100, 104))
x, y, w, h = cell('pokriv', 128, 128); noise(x, y, w, h, (92, 92, 94), 22, 3)
x, y, w, h = cell('beton', 256, 256); noise(x, y, w, h, (150, 150, 146), 14, 4); dr.line([(x, y + 1), (x + w, y + 1)], fill=(118, 118, 114), width=2); dr.line([(x + 1, y), (x + 1, y + h)], fill=(118, 118, 114), width=2)
x, y, w, h = cell('asfalt', 128, 128); noise(x, y, w, h, (62, 62, 64), 16, 5)
x, y, w, h = cell('liniq', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(236, 236, 230))
x, y, w, h = cell('trava', 128, 128); noise(x, y, w, h, (74, 118, 58), 30, 6)
x, y, w, h = cell('hrast', 128, 128); noise(x, y, w, h, (52, 96, 44), 40, 7)
x, y, w, h = cell('metal', 32, 32); noise(x, y, w, h, (170, 174, 180), 8, 8)
x, y, w, h = cell('tamen', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(40, 42, 46))
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 9); dr.ellipse([x + 12, y + 12, x + 52, y + 52], outline=(90, 90, 92), width=4)
x, y, w, h = cell('tryba', 16, 64); dr.rectangle([x, y, x + w, y + h], fill=(150, 152, 156)); dr.line([(x + 4, y), (x + 4, y + h)], fill=(190, 192, 196), width=3)
# ---------- кварталният магазин „ЗОРА“ (измислено име)
x, y, w, h = cell('mag_vitrina', 512, 192); dr.rectangle([x, y, x + w, y + h], fill=(60, 62, 66))
for i in range(3):
    px = x + 8 + i * 168; stoki(px, y + 8, 160, h - 16, 10 + i); dn.rectangle([px, y + 8, px + 160, y + h - 8], fill=(255, 220, 160))
    dr.line([(px + 20, y + 14), (px + 70, y + 60)], fill=(170, 190, 205), width=3)   # отблясък
dr.rectangle([x + 30, y + 30, x + 110, y + 80], fill=(230, 40, 40)); ctext(dr, x + 70, y + 55, '-20%', F(26), WHITE); dn.rectangle([x + 30, y + 30, x + 110, y + 80], fill=(255, 80, 60))
x, y, w, h = cell('mag_vrata', 128, 192); dr.rectangle([x, y, x + w, y + h], fill=(70, 72, 76)); stoki(x + 10, y + 10, w - 20, h - 30, 20); dn.rectangle([x + 10, y + 10, x + w - 10, y + h - 20], fill=(255, 220, 160))
dr.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=(200, 204, 210), width=6); dr.rectangle([x + 92, y + 90, x + 100, y + 130], fill=(210, 212, 216)); dr.rectangle([x + 26, y + 60, x + 102, y + 84], fill=(40, 150, 60)); ctext(dr, x + 64, y + 72, 'ОТВОРЕНО', F(13), WHITE)
x, y, w, h = cell('mag_tenta', 256, 64); [dr.rectangle([x + k, y, x + k + 16, y + h], fill=(200, 40, 36) if (k // 16) % 2 == 0 else WHITE) for k in range(0, w, 16)]
x, y, w, h = cell('mag_tenta_f', 256, 32); [dr.rectangle([x + k, y, x + k + 16, y + h], fill=(200, 40, 36) if (k // 16) % 2 == 0 else WHITE) for k in range(0, w, 16)]; [dr.pieslice([x + k, y + 14, x + k + 16, y + 46], 0, 180, fill=(110, 110, 112)) for k in range(0, w, 16)]   # ресните
x, y, w, h = cell('mag_nadpis', 512, 64); dr.rectangle([x, y, x + w, y + h], fill=(28, 92, 60)); ctext(dr, x + w // 2, y + 32, 'МАГАЗИН „ЗОРА“  ·  ХРАНИ И НАПИТКИ', F(23), WHITE); ctext(dn, x + w // 2, y + 32, 'МАГАЗИН „ЗОРА“  ·  ХРАНИ И НАПИТКИ', F(23), (220, 255, 220))
x, y, w, h = cell('mag_rolka', 128, 64); noise(x, y, w, h, (176, 178, 182), 6, 11); [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 152, 156), width=2) for k in range(0, h, 6)]
x, y, w, h = cell('shtand', 128, 64); dr.rectangle([x, y, x + w, y + h], fill=(150, 110, 60)); [dr.ellipse([x + 6 + j * 15, y + 6 + (j % 2) * 4, x + 18 + j * 15, y + 22 + (j % 2) * 4], fill=[(230, 60, 40), (240, 170, 30), (120, 190, 60)][(j // 3) % 3]) for j in range(8)]
x, y, w, h = cell('frizer', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=WHITE); dr.rectangle([x, y, x + w, y + 18], fill=(40, 110, 200)); ctext(dr, x + 32, y + 9, 'СЛАДОЛЕД', F(10), WHITE)
# ---------- офисът „IMPERIA BUSINESS“ (измислено): прозоречна ивица на един етаж/една ос (3 × 3,4 м) — три вида за нощта
for k, (lit, col) in {'of_proz_a': (False, None), 'of_proz_b': (True, (255, 226, 170)), 'of_proz_c': (True, (210, 230, 255))}.items():
    x, y, w, h = cell(k, 192, 216); dr.rectangle([x, y, x + w, y + h], fill=(70, 74, 80))   # рамката
    for i in range(2):
        px = x + 8 + i * 92; gl = (92, 118, 140); dr.rectangle([px, y + 8, px + 84, y + 158], fill=gl); dr.line([(px + 10, y + 20), (px + 50, y + 80)], fill=(140, 166, 186), width=4)
        if lit: dn.rectangle([px, y + 8, px + 84, y + 158], fill=col); [dn.line([(px, y + 8 + j), (px + 84, y + 8 + j)], fill=tuple(int(c * 0.75) for c in col), width=2) for j in range(0, 150, 14)] if k == 'of_proz_c' else None
    dr.rectangle([x, y + 166, x + w, y + h], fill=(52, 56, 62)); dr.line([(x, y + 166), (x + w, y + 166)], fill=(150, 156, 164), width=3)   # парапетната ивица
x, y, w, h = cell('of_kolona', 64, 256); noise(x, y, w, h, (216, 214, 206), 8, 12); dr.line([(x + 2, y), (x + 2, y + h)], fill=(240, 240, 236), width=3)
x, y, w, h = cell('of_vhod', 512, 216); dr.rectangle([x, y, x + w, y + h], fill=(64, 68, 74))
for i in range(6): px = x + 6 + i * 84; dr.rectangle([px, y + 50, px + 78, y + h - 6], fill=(110, 132, 150)); dn.rectangle([px, y + 50, px + 78, y + h - 6], fill=(255, 236, 200))
dr.ellipse([x + 206, y + 90, x + 306, y + h - 6], outline=(210, 214, 220), width=6); dr.line([(x + 256, y + 90), (x + 256, y + h - 6)], fill=(210, 214, 220), width=5)   # въртящата се врата
dr.rectangle([x, y, x + w, y + 44], fill=(30, 40, 60)); ctext(dr, x + w // 2, y + 22, 'IMPERIA BUSINESS', F(28), WHITE); ctext(dn, x + w // 2, y + 22, 'IMPERIA BUSINESS', F(28), (210, 225, 255))
x, y, w, h = cell('of_nadpis', 512, 64); dr.rectangle([x, y, x + w, y + h], fill=(30, 40, 60)); ctext(dr, x + w // 2, y + 32, 'IMPERIA BUSINESS CENTER', F(34), WHITE); ctext(dn, x + w // 2, y + 32, 'IMPERIA BUSINESS CENTER', F(34), (210, 225, 255))
x, y, w, h = cell('of_slyap', 128, 256); noise(x, y, w, h, (200, 200, 196), 8, 13)   # глухата стена (стълбището)
x, y, w, h = cell('of_lod', 512, 512)   # LOD1: цялата фасада (6 оси × 4 етажа) в една клетка
for f in range(4):
    for i in range(6):
        px, py = x + i * 85, y + f * 128; k = ['of_proz_a', 'of_proz_b', 'of_proz_c'][(f * 7 + i * 3) % 3]; sx, sy, sw, sh = rects[k]
        img.paste(img.crop((sx, sy, sx + sw, sy + sh)).resize((85, 128)), (px, py)); nig.paste(nig.crop((sx, sy, sx + sw, sy + sh)).resize((85, 128)), (px, py))
x, y, w, h = cell('velo', 64, 32); dr.rectangle([x, y, x + w, y + h], fill=(60, 62, 66)); [dr.ellipse([x + 4 + j * 20, y + 4, x + 22 + j * 20, y + 28], outline=(30, 30, 30), width=3) for j in range(3)]
# ---------- вариантите на магазините: цветове на стените, надписи, аптека, денонощен, жилищен етаж, реклами
for k, c in (('mag_stena3', (226, 186, 178)), ('mag_stena4', (232, 232, 226)), ('mag_stena5', (214, 222, 180))):
    x, y, w, h = cell(k, 128, 128); noise(x, y, w, h, c, 10, len(k) * 7 + c[0]); dr.rectangle([x, y + h - 20, x + w, y + h], fill=(110, 108, 104))
for k, (txt, bg, fg) in {'nad_lipa': ('БАКАЛИЯ „ЛИПА“', (150, 60, 30), WHITE), 'nad_roza': ('МИНИ МАРКЕТ „РОЗА“', (190, 40, 90), WHITE), 'nad_apteka': ('АПТЕКА „ЗДРАВЕ“', (20, 140, 80), WHITE), 'nad_24': ('НОН-СТОП  24/7  ·  ХРАНИ · НАПИТКИ', (20, 40, 110), (255, 220, 40))}.items():
    x, y, w, h = cell(k, 512, 64); dr.rectangle([x, y, x + w, y + h], fill=bg); ctext(dr, x + w // 2, y + 32, txt, F(26), fg); ctext(dn, x + w // 2, y + 32, txt, F(26), tuple(min(255, int(v * 1.1)) for v in fg))
x, y, w, h = cell('apt_vitrina', 512, 192); dr.rectangle([x, y, x + w, y + h], fill=(60, 64, 66))
for i in range(3):
    px = x + 8 + i * 168; dr.rectangle([px, y + 8, px + 160, y + h - 8], fill=(214, 230, 222)); dn.rectangle([px, y + 8, px + 160, y + h - 8], fill=(220, 255, 235))
    for k in range(5): [dr.rectangle([px + 6 + j * 13, y + 18 + k * 32, px + 15 + j * 13, y + 40 + k * 32], fill=[(240, 240, 240), (80, 160, 220), (230, 90, 90), (120, 200, 140)][(i + j + k) % 4]) for j in range(11)]
dr.rectangle([x + 214, y + 60, x + 298, y + 140], fill=(255, 255, 255)); dr.rectangle([x + 246, y + 66, x + 266, y + 134], fill=(20, 160, 80)); dr.rectangle([x + 220, y + 90, x + 292, y + 110], fill=(20, 160, 80))
x, y, w, h = cell('apt_kryst', 64, 64); dr.rectangle([x, y, x + w, y + h], fill=(30, 34, 36)); dr.rectangle([x + 24, y + 6, x + 40, y + 58], fill=(40, 220, 100)); dr.rectangle([x + 6, y + 24, x + 58, y + 40], fill=(40, 220, 100)); dn.rectangle([x + 24, y + 6, x + 40, y + 58], fill=(60, 255, 130)); dn.rectangle([x + 6, y + 24, x + 58, y + 40], fill=(60, 255, 130))
x, y, w, h = cell('nonstop_vitrina', 512, 192); dr.rectangle([x, y, x + w, y + h], fill=(50, 52, 58))
for i in range(3): px = x + 8 + i * 168; stoki(px, y + 8, 160, h - 16, 40 + i); dn.rectangle([px, y + 8, px + 160, y + h - 8], fill=(240, 240, 255))
dr.rectangle([x + 360, y + 24, x + 488, y + 70], fill=(255, 220, 40)); ctext(dr, x + 424, y + 47, 'НОН-СТОП', F(22), (20, 40, 110)); dn.rectangle([x + 360, y + 24, x + 488, y + 70], fill=(255, 230, 60))
x, y, w, h = cell('jil_proz', 128, 128); dr.rectangle([x, y, x + w, y + h], fill=(232, 226, 214))   # жилищният етаж: прозорец с рамка и щори
dr.rectangle([x + 20, y + 16, x + 108, y + 104], fill=(250, 250, 248)); dr.rectangle([x + 26, y + 22, x + 102, y + 98], fill=(110, 128, 140)); dr.line([(x + 64, y + 22), (x + 64, y + 98)], fill=(250, 250, 248), width=4); dr.rectangle([x + 26, y + 22, x + 102, y + 44], fill=(200, 190, 170))
dn.rectangle([x + 26, y + 44, x + 102, y + 98], fill=(255, 210, 150)); dr.rectangle([x + 16, y + 104, x + 112, y + 112], fill=(200, 196, 190))
x, y, w, h = cell('jil_proz_t', 128, 128); sx, sy, sw, sh = rects['jil_proz']; img.paste(img.crop((sx, sy, sx + sw, sy + sh)), (x, y))   # тъмен вариант (нощем не свети)
x, y, w, h = cell('parapet', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(60, 62, 66)); [dr.line([(x + k, y), (x + k, y + h)], fill=(120, 124, 130), width=2) for k in range(0, w, 8)]; dr.rectangle([x, y, x + w, y + 4], fill=(120, 124, 130))
for k, (t1, t2, bg) in {'reklama1': ('ЛЯТО -30%', 'В „ЗОРА“', (230, 120, 20)), 'reklama2': ('IMPERIA', 'МОБАЙЛ 5G', (30, 60, 160)), 'reklama3': ('ПИЙ', 'ВОДА „ИМПЕРИЯ“', (30, 140, 200))}.items():   # рекламите — измислени
    x, y, w, h = cell(k, 192, 96); dr.rectangle([x, y, x + w, y + h], fill=bg); ctext(dr, x + w // 2, y + 34, t1, F(30), WHITE); ctext(dr, x + w // 2, y + 70, t2, F(20), WHITE); dn.rectangle([x, y, x + w, y + h], fill=tuple(int(v * 0.8) for v in bg)); ctext(dn, x + w // 2, y + 34, t1, F(30), WHITE); ctext(dn, x + w // 2, y + 70, t2, F(20), WHITE)
# ---------- супермаркет: облицовка, вход, надписи (три измислени вериги), колички, рампа
x, y, w, h = cell('sup_stena', 256, 256); noise(x, y, w, h, (210, 212, 214), 6, 50); [dr.line([(x, y + k), (x + w, y + k)], fill=(186, 188, 192), width=2) for k in range(0, h, 40)]; dr.rectangle([x, y + h - 30, x + w, y + h], fill=(90, 92, 96))
x, y, w, h = cell('sup_vhod', 512, 160); dr.rectangle([x, y, x + w, y + h], fill=(60, 64, 70))
for i in range(6): px = x + 6 + i * 84; dr.rectangle([px, y + 10, px + 78, y + h - 8], fill=(120, 140, 156)); dn.rectangle([px, y + 10, px + 78, y + h - 8], fill=(250, 246, 230))
stoki(x + 12, y + 60, 150, 110, 60); stoki(x + 350, y + 60, 150, 110, 61); dr.rectangle([x + 190, y + 60, x + 322, y + h - 8], fill=(150, 170, 186)); dr.line([(x + 256, y + 60), (x + 256, y + h - 8)], fill=(220, 224, 228), width=4)
for k, (txt, bg, fg) in {'sup_jito': ('ЖИТО', (40, 130, 50), (255, 214, 40)), 'sup_nova': ('НОВА', (200, 30, 30), WHITE), 'sup_365': ('ПАЗАР 365', (20, 80, 170), WHITE)}.items():
    x, y, w, h = cell(k, 384, 96); dr.rectangle([x, y, x + w, y + h], fill=bg); ctext(dr, x + w // 2, y + 40, txt, F(54, FN), fg); ctext(dr, x + w // 2, y + 82, 'СУПЕРМАРКЕТ', F(16), fg)
    dn.rectangle([x, y, x + w, y + h], fill=tuple(int(v * 0.5) for v in bg)); ctext(dn, x + w // 2, y + 40, txt, F(54, FN), fg); ctext(dn, x + w // 2, y + 82, 'СУПЕРМАРКЕТ', F(16), fg)
x, y, w, h = cell('kolichki', 128, 64); dr.rectangle([x, y, x + w, y + h], fill=(70, 74, 80)); [dr.rectangle([x + 4 + j * 15, y + 18, x + 16 + j * 15, y + 54], outline=(200, 204, 210), width=2) for j in range(8)]
x, y, w, h = cell('rampa', 128, 128); noise(x, y, w, h, (176, 178, 182), 6, 62); [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 152, 156), width=3) for k in range(0, h, 10)]; dr.rectangle([x, y, x + w, y + 10], fill=(236, 196, 40))
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
img.save(OUT); nig.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
