# Атлас 2048² (до 2.12: 1024²) за НАШИТЕ съвременни къщи (nashi_kashti.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Дневна карта (цвят) + нощна карта (emissive): светят прозорците (не всички — вариантите _t са тъмни), входната лампа,
# покривните прозорци; под светлините — тъмно копие на дневния цвят (~15 %), за да се виждат стените нощем (както офисите).
# Марки/надписи — няма (само измислен номер на къщата).
#   python3 nash_atlas_kashti.py <atlas.png> <nosht.png> <atlas.json>
import sys, json
import numpy as np
from PIL import Image, ImageDraw

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3   # 2.12: 1024 → 2048 (30-те къщи в три стила — един атлас, един материал)
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
rects = {}; cx = cy = rowh = 0

def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def pad_edges(x, y, w, h):
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise(x, y, w, h, col, amp, seed, im=None):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

# ---------- мазилки (фасадата варира по сийда): бяло-кремаво, бежово, светла охра, прасковено, светло сиво, маслинено, графит (акцент)
MAZ = [(232, 226, 210), (214, 196, 164), (226, 200, 140), (230, 186, 156), (196, 196, 190), (186, 190, 160), (92, 94, 98)]
for i, c in enumerate(MAZ):
    x, y, w, h = cell(f'maz_{i}', 96, 96); noise(x, y, w, h, c, 12, 10 + i)
for i, c in enumerate([(150, 146, 138), (120, 104, 90), (70, 72, 76)]):   # цокъл: бетон/камък, кафяв, графит
    x, y, w, h = cell(f'cokal_{i}', 96, 48); noise(x, y, w, h, c, 18, 30 + i)
    if i == 1: [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.75), width=2) for k in (16, 32)]
x, y, w, h = cell('obl_drvo', 96, 96); noise(x, y, w, h, (150, 104, 66), 18, 41)   # дървена облицовка (хоризонтални летви)
for k in range(0, h, 8): dr.line([(x, y + k), (x + w, y + k)], fill=(104, 70, 44), width=2)
x, y, w, h = cell('obl_kamak', 96, 96); noise(x, y, w, h, (168, 160, 146), 10, 42)   # каменна облицовка
rs = np.random.RandomState(43)
for r in range(6):
    xx = x - rs.randint(20)
    while xx < x + w:
        ww = 18 + rs.randint(22); c = tuple(int(v) for v in np.array((176, 166, 150)) + rs.randint(-26, 26) + rs.randint(-6, 6, 3))
        dr.rectangle([max(x, xx), y + r * 16 + 1, min(x + w - 1, xx + ww - 2), y + r * 16 + 14], fill=c); xx += ww
# ---------- покриви: керемиди (червени, кафяви, графит, теракота), плосък покрив, стряха отдолу, ламарина
KER = [(168, 70, 48), (112, 66, 50), (70, 72, 78), (190, 104, 64)]
for i, c in enumerate(KER):
    x, y, w, h = cell(f'ker_{i}', 160, 160); noise(x, y, w, h, c, 16, 50 + i); rows = 16; rh = h / rows
    for r in range(rows):   # редовете керемиди: сянка под всеки ред + вълна
        yy = int(y + r * rh); dr.line([(x, yy), (x + w, yy)], fill=dk(c, 0.62), width=2)
        for k in range(0, w, 12):
            o = (r % 2) * 6; dr.arc([x + k + o - 6, yy - 2, x + k + o + 6, yy + 8], 0, 180, fill=dk(c, 1.22), width=1)
x, y, w, h = cell('plosak', 128, 128); noise(x, y, w, h, (110, 110, 108), 14, 60)
dr.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], outline=(130, 130, 128), width=2)
x, y, w, h = cell('strehi', 64, 64); noise(x, y, w, h, (222, 218, 208), 6, 61)
x, y, w, h = cell('strehi_drvo', 64, 64); noise(x, y, w, h, (150, 108, 70), 10, 62); [dr.line([(x + k, y), (x + k, y + h)], fill=(110, 78, 50), width=1) for k in range(0, w, 8)]
for i, c in enumerate([(98, 60, 40), (64, 66, 70), (226, 226, 222)]):   # улуци/ламарина: кафяво, графит, бяло
    x, y, w, h = cell(f'lam_{i}', 24, 24); noise(x, y, w, h, c, 6, 63 + i)
x, y, w, h = cell('komin', 64, 64); noise(x, y, w, h, (168, 86, 62), 10, 66)   # тухла
for r in range(0, h, 8):
    dr.line([(x, y + r), (x + w, y + r)], fill=(206, 196, 180), width=1)
    for k in range(((r // 8) % 2) * 8, w, 16): dr.line([(x + k, y + r), (x + k, y + r + 8)], fill=(206, 196, 180), width=1)
x, y, w, h = cell('tamen', 24, 24); dr.rectangle([x, y, x + w, y + h], fill=(48, 50, 54))
x, y, w, h = cell('metal', 24, 24); noise(x, y, w, h, (170, 174, 178), 8, 67)
x, y, w, h = cell('beton', 64, 64); noise(x, y, w, h, (176, 174, 168), 12, 68)
# ---------- прозорците (PVC, бяла или графитна рамка; щори; перденца). Нощни варианти: _t тъмен, _w топло, _c студено (телевизор), _p с полуспусната щора
def okno(x, y, w, h, frame, sashes, night, seed, shutter=False, door=False):
    rs = np.random.RandomState(seed)
    dr.rectangle([x, y, x + w - 1, y + h - 1], fill=frame)
    sb = 14 if shutter else 0   # кутията на щората отгоре
    if shutter: dr.rectangle([x, y, x + w - 1, y + sb], fill=dk(frame, 0.9)); dr.line([(x, y + sb), (x + w, y + sb)], fill=dk(frame, 0.7), width=1)
    fw = 6; sw = (w - fw * (sashes + 1)) / sashes
    for s in range(sashes):
        gx0 = int(x + fw + s * (sw + fw)); gx1 = int(gx0 + sw); gy0 = y + sb + fw; gy1 = y + h - fw - 1
        a = np.zeros((gy1 - gy0, gx1 - gx0, 3)); a[:] = (84, 104, 122); a += np.linspace(34, -14, gy1 - gy0)[:, None, None]   # небето се отразява горе
        img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (gx0, gy0))
        dr.line([(gx0 + 4, gy0 + 6), (gx0 + (gx1 - gx0) // 2, gy0 + (gy1 - gy0) // 2)], fill=(150, 170, 186), width=3)   # отблясъкът
        cur = rs.rand() < 0.6   # перденце (тюл) отстрани
        if cur: dr.rectangle([gx0, gy0, gx0 + (gx1 - gx0) // 4, gy1], fill=(176, 182, 186))
        if night in ('w', 'c', 'p'):
            col = (255, 214, 150) if night != 'c' else (176, 200, 255)
            a = np.zeros((gy1 - gy0, gx1 - gx0, 3)); a[:] = col; a *= np.linspace(1.0, 0.72, gy1 - gy0)[:, None, None]   # лампата горе — по-светло
            nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (gx0, gy0))
            if cur: dn.rectangle([gx0, gy0, gx0 + (gx1 - gx0) // 4, gy1], fill=dk(col, 0.8))
            if night == 'p':   # спусната до половината щора
                yy = gy0 + (gy1 - gy0) // 2; dr.rectangle([gx0, gy0, gx1, yy], fill=dk(frame, 0.82)); dn.rectangle([gx0, gy0, gx1, yy], fill=(0, 0, 0))
                [dr.line([(gx0, k), (gx1, k)], fill=dk(frame, 0.7), width=1) for k in range(gy0, yy, 5)]
            for k in range(rs.randint(1, 3)):   # силует на мебел/човек долу
                px = gx0 + rs.randint(max(1, gx1 - gx0 - 14)); dn.rectangle([px, gy1 - 10 - rs.randint(20), px + 10, gy1], fill=dk(col, 0.45))
        if door: dr.rectangle([gx0 + (gx1 - gx0) - 6, gy0 + (gy1 - gy0) // 2 - 4, gx0 + (gx1 - gx0) - 3, gy0 + (gy1 - gy0) // 2 + 6], fill=(200, 200, 200))
    dr.rectangle([x, y + h - 4, x + w - 1, y + h - 1], fill=dk(frame, 0.8))
WHITE_F = (236, 236, 232); ANTH_F = (66, 68, 72)
NV = ['t', 'w', 'c', 'p', 'w', 't']   # нощните варианти по клетките (4 от 6 светят)
for fr, fn in ((WHITE_F, 'b'), (ANTH_F, 'g')):
    for k, nv in enumerate(NV):
        x, y, w, h = cell(f'okno_{fn}{k}', 64, 80); okno(x, y, w, h, fr, 2, nv, 100 + k + len(fn), shutter=(k % 2 == 0))
    for k, nv in enumerate(['w', 't', 'c', 'w']):   # широк прозорец (хол): 3 крила
        x, y, w, h = cell(f'shirok_{fn}{k}', 128, 80); okno(x, y, w, h, fr, 3, nv, 200 + k + len(fn), shutter=(k % 2 == 1))
    for k, nv in enumerate(['w', 't', 'p']):   # балконска врата
        x, y, w, h = cell(f'bvrata_{fn}{k}', 56, 144); okno(x, y, w, h, fr, 1, nv, 300 + k + len(fn), shutter=True, door=True)
    for k, nv in enumerate(['t', 'w']):   # малко (баня/стълбище)
        x, y, w, h = cell(f'malko_{fn}{k}', 48, 48); okno(x, y, w, h, fr, 1, nv, 400 + k + len(fn))
for k, nv in enumerate(['w', 't', 'c']):   # покривен прозорец (таван)
    x, y, w, h = cell(f'velux_{k}', 64, 80); okno(x, y, w, h, (70, 72, 76), 1, nv, 500 + k)
# ---------- входни врати (дърво, графит, бяла) със стъклена ивица; лампата до вратата свети нощем
for k, c in enumerate([(120, 78, 46), (58, 60, 64), (226, 226, 220)]):
    x, y, w, h = cell(f'vrata_{k}', 64, 160); dr.rectangle([x, y, x + w, y + h], fill=dk(c, 0.8)); noise(x + 6, y + 6, w - 12, h - 6, c, 10, 600 + k)
    if k == 0: [dr.line([(x + 6, y + j), (x + w - 6, y + j)], fill=dk(c, 0.82), width=1) for j in range(10, h, 6)]
    dr.rectangle([x + w - 26, y + 16, x + w - 14, y + h - 16], fill=(120, 140, 152)); dn.rectangle([x + w - 26, y + 16, x + w - 14, y + h - 16], fill=(230, 190, 130))
    dr.rectangle([x + 14, y + h // 2 - 2, x + 30, y + h // 2 + 3], fill=(200, 200, 200))   # дръжката
    x, y, w, h = cell(f'nomer_{k}', 32, 24); dr.rectangle([x, y, x + w, y + h], fill=(40, 44, 50)); dr.text((x + 6, y + 5), str(7 + k * 5), fill=(240, 240, 240))   # измислен номер
x, y, w, h = cell('lampa', 16, 24); dr.rectangle([x, y, x + w, y + h], fill=(220, 214, 196)); dn.rectangle([x, y, x + w, y + h], fill=(255, 226, 170))
# ---------- гаражни врати (секционни: бяла, графит, дървесна)
for k, c in enumerate([(228, 228, 224), (72, 74, 78), (150, 108, 70)]):
    x, y, w, h = cell(f'garaj_{k}', 160, 112); noise(x, y, w, h, c, 6, 700 + k)
    for j in range(0, h, 14): dr.line([(x, y + j), (x + w, y + j)], fill=dk(c, 0.78), width=2); dr.line([(x, y + j + 2), (x + w, y + j + 2)], fill=dk(c, 1.08), width=1)
    dr.rectangle([x, y, x + w - 1, y + h - 1], outline=dk(c, 0.6), width=3)
# ---------- парапети: стъкло с рамка, метален (пръчки на тъмен фон), плътен (мазилка с ивица)
x, y, w, h = cell('par_staklo', 128, 64); a = np.zeros((h, w, 3)); a[:] = (150, 172, 184); a += np.linspace(20, -10, h)[:, None, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
dr.rectangle([x, y, x + w - 1, y + 5], fill=(190, 194, 198)); dr.line([(x + 10, y + 50), (x + 40, y + 12)], fill=(200, 216, 226), width=3)
x, y, w, h = cell('par_metal', 128, 64); noise(x, y, w, h, (150, 150, 146), 10, 801); dr.rectangle([x, y, x + w - 1, y + 5], fill=(50, 52, 56))
for k in range(4, w, 10): dr.rectangle([x + k, y, x + k + 3, y + h], fill=(52, 54, 58))
dr.rectangle([x, y + h - 6, x + w - 1, y + h - 1], fill=(50, 52, 56))
# ---------- двор: трева, плочки (пътека), павета (алеята), ограда (хоризонтални летви — графит и дърво), колона (камък)
x, y, w, h = cell('trava', 128, 128); noise(x, y, w, h, (84, 128, 62), 34, 900)
x, y, w, h = cell('plochki', 64, 64); noise(x, y, w, h, (184, 176, 162), 10, 901); [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 144, 132), width=2) for k in range(0, h, 16)]; [dr.line([(x + k, y), (x + k, y + h)], fill=(150, 144, 132), width=2) for k in range(0, w, 16)]
x, y, w, h = cell('paveta', 96, 96); noise(x, y, w, h, (140, 136, 130), 12, 902)
for r in range(0, h, 12):
    dr.line([(x, y + r), (x + w, y + r)], fill=(104, 100, 96), width=2)
    for k in range(((r // 12) % 2) * 9, w, 18): dr.line([(x + k, y + r), (x + k, y + r + 12)], fill=(104, 100, 96), width=2)
for k, c in enumerate([(66, 68, 72), (142, 100, 62)]):
    x, y, w, h = cell(f'ograda_{k}', 128, 48); noise(x, y, w, h, c, 10, 910 + k)
    for j in range(0, h, 8): dr.line([(x, y + j), (x + w, y + j)], fill=dk(c, 0.6), width=2)
x, y, w, h = cell('hrast', 64, 64); noise(x, y, w, h, (56, 98, 46), 44, 920)

# ================================================================== 2.12: стиловете „американски“ и „средиземноморски“ (+ селски източноевропейски)
# ---------- американски: дъсчена обшивка (siding), шинди, прозорци с капаци (shutters), широки гаражни врати, бели колони/парапети, ниска летвена ограда
SID = [(236, 236, 230), (196, 206, 214), (234, 222, 176), (176, 190, 164), (214, 200, 176), (156, 172, 186)]
for i, c in enumerate(SID):
    x, y, w, h = cell(f'siding_{i}', 128, 96); noise(x, y, w, h, c, 6, 1000 + i)
    for k in range(0, h, 8): dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.72), width=1); dr.line([(x, y + k + 1), (x + w, y + k + 1)], fill=dk(c, 1.06), width=1)
for i, c in enumerate([(112, 114, 118), (104, 84, 68), (66, 72, 84)]):   # асфалтови шинди: сиви, кафяви, тъмно синкави
    x, y, w, h = cell(f'shindi_{i}', 160, 160); noise(x, y, w, h, c, 26, 1010 + i); rs = np.random.RandomState(1020 + i)
    for r in range(0, h, 10):
        dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.6), width=2)
        for k in range(((r // 10) % 2) * 8, w, 16): dr.line([(x + k, y + r), (x + k, y + r + 10)], fill=dk(c, 0.7), width=1)
        for k in range(4): xx = x + rs.randint(w - 16); dr.rectangle([xx, y + r + 2, xx + 15, y + r + 9], fill=dk(c, 0.85 + rs.rand() * 0.35))
def shutters(x, y, w, h, sc, sw):
    for xx in (x, x + w - sw):
        dr.rectangle([xx, y, xx + sw - 1, y + h - 1], fill=sc); dr.rectangle([xx, y, xx + sw - 1, y + h - 1], outline=dk(sc, 0.7), width=1)
        for j in range(y + 4, y + h - 3, 5): dr.line([(xx + 3, j), (xx + sw - 4, j)], fill=dk(sc, 0.72), width=1)   # ламелите
SHC = [(30, 32, 36), (46, 78, 56), (36, 50, 86), (110, 34, 40)]   # капаци: черни, зелени, тъмносини, бордо
for s, sc in enumerate(SHC):
    for k, nv in enumerate(['w', 't', 'c']):
        x, y, w, h = cell(f'okno_am_{s}{k}', 104, 96); dr.rectangle([x, y, x + w, y + h], fill=(0, 0, 0)); sw = 22
        okno(x + sw, y, w - 2 * sw, h, (240, 240, 236), 1, nv, 1100 + s * 3 + k)
        gx0, gx1 = x + sw + 6, x + w - sw - 6   # колониалната решетка на стъклото
        for gy in (y + h // 3, y + 2 * h // 3): dr.line([(gx0, gy), (gx1, gy)], fill=(240, 240, 236), width=2); dn.line([(gx0, gy), (gx1, gy)], fill=(0, 0, 0), width=2)
        dr.line([((gx0 + gx1) // 2, y + 6), ((gx0 + gx1) // 2, y + h - 6)], fill=(240, 240, 236), width=2); dn.line([((gx0 + gx1) // 2, y + 6), ((gx0 + gx1) // 2, y + h - 6)], fill=(0, 0, 0), width=2)
        dn.rectangle([x, y, x + sw - 1, y + h], fill=(0, 0, 0)); dn.rectangle([x + w - sw, y, x + w, y + h], fill=(0, 0, 0)); shutters(x, y, w, h, sc, sw)
for k, c in enumerate([(236, 236, 232), (200, 196, 186)]):   # двойна гаражна врата (за 2 коли) с прозорчета горе
    x, y, w, h = cell(f'garaj2_{k}', 256, 112); noise(x, y, w, h, c, 5, 1200 + k)
    for j in range(0, h, 28): dr.line([(x, y + j), (x + w, y + j)], fill=dk(c, 0.75), width=2)
    for i in range(8):
        px = x + 6 + i * 31; dr.rectangle([px + 3, y + 34, px + 26, y + 50], outline=dk(c, 0.8), width=2); dr.rectangle([px + 3, y + 62, px + 26, y + 78], outline=dk(c, 0.8), width=2)
        dr.rectangle([px + 3, y + 6, px + 26, y + 22], fill=(84, 100, 116))
    dr.rectangle([x, y, x + w - 1, y + h - 1], outline=dk(c, 0.6), width=3)
for k, c in enumerate([(150, 30, 36), (30, 44, 80), (240, 240, 236)]):   # входна врата с 6 табла и странични стъкла
    x, y, w, h = cell(f'vrata_am_{k}', 112, 160); dr.rectangle([x, y, x + w, y + h], fill=(240, 240, 236))
    dr.rectangle([x + 26, y + 8, x + w - 27, y + h - 1], fill=c)
    for r in range(3):
        for q in range(2): dr.rectangle([x + 32 + q * 26, y + 16 + r * 46, x + 52 + q * 26, y + 52 + r * 46], outline=dk(c, 0.75), width=2)
    for xx in (x + 6, x + w - 20):
        dr.rectangle([xx, y + 10, xx + 13, y + h - 10], fill=(110, 130, 146)); dn.rectangle([xx, y + 10, xx + 13, y + h - 10], fill=(255, 214, 150))
    dr.rectangle([x + w - 44, y + 84, x + w - 38, y + 92], fill=(210, 180, 90))
x, y, w, h = cell('par_bel', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(70, 80, 70))   # бял парапет с балюстри
dr.rectangle([x, y, x + w - 1, y + 6], fill=(244, 244, 240)); dr.rectangle([x, y + h - 6, x + w - 1, y + h - 1], fill=(244, 244, 240))
for k in range(2, w, 9): dr.rectangle([x + k, y, x + k + 4, y + h], fill=(236, 236, 232))
x, y, w, h = cell('ograda_bela', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(84, 126, 64))   # бяла летвена ограда (picket)
for k in range(1, w, 12): dr.polygon([(x + k, y + 8), (x + k + 4, y + 1), (x + k + 8, y + 8), (x + k + 8, y + h), (x + k, y + h)], fill=(244, 244, 240))
dr.rectangle([x, y + 14, x + w - 1, y + 18], fill=(230, 230, 226)); dr.rectangle([x, y + 34, x + w - 1, y + 38], fill=(230, 230, 226))
x, y, w, h = cell('kolona_bela', 32, 128); noise(x, y, w, h, (240, 240, 236), 5, 1300); dr.line([(x + 6, y), (x + 6, y + h)], fill=(255, 255, 255), width=3); dr.line([(x + 26, y), (x + 26, y + h)], fill=(206, 206, 202), width=3)
x, y, w, h = cell('aleya', 96, 96); noise(x, y, w, h, (196, 194, 188), 8, 1301); dr.line([(x, y + 48), (x + w, y + 48)], fill=(160, 158, 152), width=2)   # бетонна алея с фуга
x, y, w, h = cell('pod_drvo', 64, 64); noise(x, y, w, h, (168, 128, 88), 12, 1302); [dr.line([(x + k, y), (x + k, y + h)], fill=(120, 88, 58), width=1) for k in range(0, w, 6)]   # дек
# ---------- средиземноморски: мазилки, канални керемиди, арки (по мазилката), прозорци с дървени капаци, сводеста врата, теракотен под, каменна ограда, кипарис, саксия
MZM = [(242, 240, 232), (216, 172, 100), (198, 116, 78), (230, 188, 168), (226, 208, 168)]
for i, c in enumerate(MZM):
    x, y, w, h = cell(f'mzm_{i}', 96, 96); noise(x, y, w, h, c, 14, 1400 + i)
    x, y, w, h = cell(f'arka_{i}', 96, 128); noise(x, y, w, h, c, 14, 1410 + i)   # арка на лоджия/вход: тъмен отвор; нощем — топла светлина отвътре
    ox0, ox1, oy0 = x + 14, x + w - 14, y + 28
    dr.rectangle([ox0, oy0 + 20, ox1, y + h], fill=(54, 46, 40)); dr.ellipse([ox0, oy0, ox1, oy0 + (ox1 - ox0)], fill=(54, 46, 40))
    dn.rectangle([ox0, oy0 + 20, ox1, y + h], fill=(150, 110, 60)); dn.ellipse([ox0, oy0, ox1, oy0 + (ox1 - ox0)], fill=(150, 110, 60))
    dr.arc([ox0 - 4, oy0 - 4, ox1 + 4, oy0 + (ox1 - ox0) + 4], 180, 360, fill=dk(c, 0.82), width=4)
    dr.rectangle([ox0 + 8, y + h - 30, ox0 + 30, y + h], fill=(80, 64, 48)); dn.rectangle([ox0 + 8, y + h - 30, ox0 + 30, y + h], fill=(70, 50, 30))   # стол/саксия в сянката
for i, c in enumerate([(184, 96, 58), (170, 110, 80)]):   # керемиди тип „канал“: улеите вървят надолу по ската (вертикално в клетката)
    x, y, w, h = cell(f'kanal_{i}', 160, 160); noise(x, y, w, h, c, 22, 1420 + i); rs = np.random.RandomState(1430 + i)
    for k in range(0, w, 12):
        dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.62), width=3); dr.line([(x + k + 6, y), (x + k + 6, y + h)], fill=dk(c, 1.18), width=2)
        for r in range(0, h, 20): dr.line([(x + k, y + r), (x + k + 12, y + r)], fill=dk(c, 0.78 + rs.rand() * 0.2), width=2)
MSH = [(46, 92, 150), (54, 112, 78), (112, 76, 46)]   # дървени капаци: синьо, зелено, кафяво
for s, sc in enumerate(MSH):
    for k, nv in enumerate(['w', 't', 'p']):
        x, y, w, h = cell(f'okno_med_{s}{k}', 104, 104); dr.rectangle([x, y, x + w, y + h], fill=(0, 0, 0)); sw = 22
        dr.rectangle([x + sw - 4, y, x + w - sw + 3, y + h], fill=(236, 230, 214))   # каменната рамка
        okno(x + sw + 2, y + 6, w - 2 * sw - 4, h - 12, (140, 100, 64) if s == 2 else (236, 232, 222), 2, nv, 1500 + s * 3 + k)
        dn.rectangle([x, y, x + sw - 1, y + h], fill=(0, 0, 0)); dn.rectangle([x + w - sw, y, x + w, y + h], fill=(0, 0, 0)); shutters(x, y, w, h, sc, sw)
for k, c in enumerate([(120, 78, 46), (60, 90, 120)]):   # сводеста дървена врата с каменна рамка
    x, y, w, h = cell(f'vrata_med_{k}', 80, 160); dr.rectangle([x, y, x + w, y + h], fill=(206, 196, 176))
    dr.rectangle([x, y + 40, x + w, y + h], fill=(220, 210, 190)); dr.ellipse([x, y, x + w, y + 80], fill=(220, 210, 190))
    dr.rectangle([x + 8, y + 40, x + w - 8, y + h], fill=c); dr.ellipse([x + 8, y + 8, x + w - 8, y + 72], fill=c)
    for j in range(x + 14, x + w - 8, 10): dr.line([(j, y + 20), (j, y + h)], fill=dk(c, 0.75), width=2)
    dr.ellipse([x + 22, y + 20, x + w - 22, y + 44], fill=(130, 140, 150)); dn.ellipse([x + 22, y + 20, x + w - 22, y + 44], fill=(255, 210, 140))
x, y, w, h = cell('teracota_pod', 96, 96); noise(x, y, w, h, (186, 104, 70), 14, 1600); [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 84, 58), width=2) for k in range(0, h, 24)]; [dr.line([(x + k, y), (x + k, y + h)], fill=(150, 84, 58), width=2) for k in range(0, w, 24)]
x, y, w, h = cell('kamak_med', 128, 64); noise(x, y, w, h, (190, 172, 140), 10, 1601); rs = np.random.RandomState(1602)
for r in range(4):
    xx = x - rs.randint(20)
    while xx < x + w:
        ww = 14 + rs.randint(26); hh = 12 + rs.randint(4); c = tuple(int(v) for v in np.array((196, 176, 142)) + rs.randint(-30, 22) + rs.randint(-8, 8, 3))
        if min(x + w - 1, xx + ww - 2) > max(x, xx): dr.ellipse([max(x, xx), y + r * 16 + 1, min(x + w - 1, xx + ww - 2), y + r * 16 + hh], fill=c)
        xx += ww
x, y, w, h = cell('kiparis', 64, 96); noise(x, y, w, h, (40, 72, 40), 40, 1603); [dr.line([(x + k, y), (x + k + 4, y + h)], fill=(28, 52, 30), width=2) for k in range(0, w, 7)]
x, y, w, h = cell('saksia', 32, 32); noise(x, y, w, h, (176, 96, 60), 12, 1604); dr.line([(x, y + 6), (x + w, y + 6)], fill=(140, 72, 44), width=3)
x, y, w, h = cell('tuhla_ograda', 128, 64); noise(x, y, w, h, (160, 82, 60), 12, 1605)   # тухлена ограда (селска къща)
for r in range(0, h, 8):
    dr.line([(x, y + r), (x + w, y + r)], fill=(196, 184, 168), width=1)
    for k in range(((r // 8) % 2) * 8, w, 16): dr.line([(x + k, y + r), (x + k, y + r + 8)], fill=(196, 184, 168), width=1)

# нощем стените да се виждат слабо: под светлините — тъмно копие на дневния цвят (~15 %), както при офисите
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.15).astype('uint8')))
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
img.save(OUT); nig.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
