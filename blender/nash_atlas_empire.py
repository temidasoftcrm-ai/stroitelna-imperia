# Атлас за НАШИЯ Емпайър Стейт (11.12.2026, вместо Meshy assets/heavy/lm/empire3.glb): 2048², 23 px/м.
#   python3 nash_atlas_empire.py [out/atlas_empire]  → .png (ден), _nosht.png (готова нощ), _nightdata.png (данни за empirenight.js: същата одобрена нощ), .json
# Фасадата: варовикови пиластри, двойни прозорци с алуминиеви подпрозоречни пана (арт деко), стоманени делители. Клетката е 8 оси × 24 етажа.
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'atlas_empire')
S = 2048; rnd = np.random.default_rng(34)
R = dict(fas=(0, 0, 1024, 1152), kor1=(1032, 0, 1016, 432), kor2=(1032, 440, 1016, 240), baza=(1032, 688, 1016, 460),
         portal=(0, 1164, 512, 668), machta=(522, 1164, 256, 512), antena=(788, 1164, 64, 512), prasten=(862, 1164, 152, 64), stoman=(862, 1238, 152, 152),
         kamak=(862, 1400, 152, 152), pil=(1032, 1164, 64, 512), terasa=(1106, 1164, 256, 256), pokriv=(1372, 1164, 256, 256), observ=(1106, 1430, 522, 128),
         pil_k=(1638, 1164, 64, 512), vrah=(1032, 1690, 1016, 104), vrah_k=(1032, 1804, 1016, 104), tamen=(862, 1562, 64, 64), avia=(936, 1562, 64, 64), krilo=(1712, 1164, 128, 512))
D = Image.new('RGB', (S, S), (190, 184, 170)); N = Image.new('RGB', (S, S), (0, 0, 0)); ND = np.zeros((S, S, 3), np.uint8)
KAM = np.array((190, 176, 152)); PAN = np.array((126, 128, 130)); STO = np.array((196, 200, 205)); TOP_ = np.array((255, 206, 140))
t3 = lambda c, k=1.0: tuple(int(min(255, max(0, v * k))) for v in c)
H0, H1 = 268.0, 443.0                          # долу/горе на осветената зона (72-ри етаж … връх)
def cell(n):
    x, y, w, h = R[n]; return x, y, w, h, Image.new('RGB', (w, h)), Image.new('RGB', (w, h)), np.zeros((h, w, 3), np.uint8)
def put(n, d, g, nd):
    x, y, w, h = R[n]; p = 4                    # 4 px разширен ръб срещу протичане при далечни mip нива
    for im, big in ((np.asarray(d), D), (np.asarray(g), N)):
        e = np.pad(im, ((p, p), (p, p), (0, 0)), 'edge'); x0, y0 = max(0, x - p), max(0, y - p)
        big.paste(Image.fromarray(e[y0 - (y - p):, x0 - (x - p):]), (x0, y0))
    e = np.pad(nd, ((p, p), (p, p), (0, 0)), 'edge'); x0, y0 = max(0, x - p), max(0, y - p); e = e[y0 - (y - p):, x0 - (x - p):]
    hh, ww = min(e.shape[0], S - y0), min(e.shape[1], S - x0); ND[y0:y0 + hh, x0:x0 + ww] = e[:hh, :ww]
def kamen(im, k=1.0, red=12):                  # варовик: блокове с едва видими фуги и петна
    w, h = im.size; a = np.zeros((h, w, 3), np.float32); a[:] = KAM * k
    b = rnd.normal(0, 4.5, (h // red + 1, w // 32 + 1)); a += np.kron(b, np.ones((red, 32)))[:h, :w, None]; a += rnd.normal(0, 1.6, (h, w, 1)); a[::red] *= 0.94
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def fasada(n, bays, floors, flood=None, zona=None):
    x, y, w, h, d, g, nd = cell(n); kamen(d); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g); bw, fh = w / bays, h / floors
    pw = bw * 0.27                              # пиластърът (~1,5 м), по половин от двете страни на оста
    for i in range(bays):
        x0, x1 = i * bw + pw / 2, (i + 1) * bw - pw / 2; xm = (x0 + x1) / 2
        dd.rectangle((x0, 0, x1, h), fill=t3(PAN))
        for f in range(floors):
            yb = h - f * fh; yt = yb - fh       # етаж f (отдолу)
            gid = int(rnd.integers(1, 255)) if i == 0 else fl[f]
            if i == 0:
                if f == 0: fl = {}
                fl[f] = gid
            # пано под прозореца: три вертикални ребра и шеврон
            py0, py1 = yb - fh * 0.40, yb
            dd.rectangle((x0, py0, x1, py1), fill=t3(PAN, 0.92 + 0.05 * (f % 2)))
            for a, b in ((x0, xm), (xm, x1)):
                for q in (0.28, 0.5, 0.72): xx = a + (b - a) * q; dd.line((xx, py0 + 3, xx, py1 - 2), fill=t3(PAN, 1.28), width=2)
                dd.line((a + 4, py1 - 3, (a + b) / 2, py0 + 4, b - 4, py1 - 3), fill=t3(PAN, 0.68), width=1)
                # прозорецът: рамка, две крила, щора
                wx0, wx1, wy0, wy1 = a + 4, b - 4, yt + 2, py0 - 1
                dd.rectangle((wx0 - 1, wy0, wx1 + 1, wy1), fill=(92, 70, 62))
                s = rnd.uniform(0.75, 1.3); gl = (int(44 * s), int(56 * s), int(70 * s)); dd.rectangle((wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1), fill=gl)
                if rnd.random() < 0.45: dd.rectangle((wx0 + 1, wy0 + 1, wx1 - 1, wy0 + 1 + (wy1 - wy0) * rnd.uniform(0.2, 0.55)), fill=t3((150, 146, 134), rnd.uniform(0.75, 1.05)))
                dd.line((wx0 + 1, (wy0 + wy1) / 2, wx1 - 1, (wy0 + wy1) / 2), fill=(96, 76, 68), width=2)
                bid = int(rnd.integers(1, 255)); X0, X1, Y0, Y1 = (int(round(q)) for q in (wx0 + 1, wx1 - 1, wy0 + 1, wy1 - 1))
                nd[Y0:Y1 + 1, X0:X1 + 1] = (255, gid, bid)
                if rnd.random() < (0.28 if flood is None else 0.2): dg.rectangle((X0, Y0, X1, Y1), fill=t3(((255, 190, 110), (255, 206, 140), (235, 232, 215))[int(rnd.integers(0, 3))], rnd.uniform(0.6, 1.0)))
        for xx in (x0, x1): dd.line((xx, 0, xx, h), fill=t3(KAM, 0.62), width=3)       # сянка до пиластъра
        dd.rectangle((xm - 3, 0, xm + 3, h), fill=t3(STO)); dd.line((xm + 3, 0, xm + 3, h), fill=t3(PAN, 0.7), width=1)   # стоманеният делител
    if zona: svetni(d, g, nd, zona, flood)
    put(n, d, g, nd)
def svetni(d, g, nd, zona, sila, prozor=True):   # прожекторите на короната: по-силно долу на всяка тераса, × камъка; данни за играта
    h, w = nd.shape[:2]; v = 1 - (np.arange(h) + 0.5) / h; y = zona[0] + (zona[1] - zona[0]) * v; k = sila[0] + (sila[1] - sila[0]) * v
    a = np.asarray(d).astype(np.float32) / 255; lum = (a @ np.array((0.299, 0.587, 0.114)))
    q = np.clip((y - H0) / (H1 - H0), 0, 1); c = np.clip((q - 0.36) / 0.12, 0, 1)[:, None]; col = np.array((1.0, 0.80, 0.52)) * (1 - c) + np.array((0.90, 0.94, 1.0)) * c
    fl = col[:, None] * (k[:, None] * (0.10 + 1.15 * lum ** 1.6))[..., None]; m = nd[..., 0] < 200
    G_ = np.asarray(g).astype(np.float32) / 255; G_[m] = np.clip(fl[m], 0, 1); g.paste(Image.fromarray((G_ * 255).astype(np.uint8)))
    nd[m] = np.stack([np.full((h, w), 128), np.broadcast_to((q * 254 + 1).astype(int)[:, None], (h, w)), np.broadcast_to((np.clip(k, 0, 1) * 255).astype(int)[:, None], (h, w))], -1)[m]

fasada('fas', 8, 24); fasada('kor1', 8, 9, (0.95, 0.6), (268, 301.4)); fasada('kor2', 8, 5, (1.0, 0.8), (301.4, 320))

# ------------------------------------------------------------ основата: 5 етажа, 8 оси, 22 м
x, y, w, h, d, g, nd = cell('baza'); kamen(d, 1.0, 23); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g); m = h / 22.0; bw = w / 8
dd.rectangle((0, h - 1.1 * m, w, h), fill=(62, 58, 56))          # гранитен цокъл
for i in range(8):
    a, b = i * bw + bw * 0.135, (i + 1) * bw - bw * 0.135
    # витрина до 6 м: бронзова рамка, табела, козирка
    dd.rectangle((a, h - 6.3 * m, b, h - 0.6 * m), fill=(88, 74, 54)); dd.rectangle((a + 4, h - 4.6 * m, b - 4, h - 0.9 * m), fill=(38, 46, 56))
    c = [(120, 40, 36), (34, 62, 52), (40, 48, 84), (96, 72, 34)][i % 4]; dd.rectangle((a + 2, h - 6.1 * m, b - 2, h - 4.8 * m), fill=c); dd.line((a + 10, h - 5.45 * m, b - 10, h - 5.45 * m), fill=(220, 196, 130), width=4)
    dd.line(((a + b) / 2, h - 4.6 * m, (a + b) / 2, h - 0.9 * m), fill=(120, 102, 72), width=3)
    for k in range(5): hx = a + 8 + k * (b - a - 16) / 5; dd.rectangle((hx, h - (1.2 + rnd.uniform(0.8, 2.0)) * m, hx + 9, h - 1.0 * m), fill=t3((96, 88, 80), rnd.uniform(0.6, 1.4)))
    dg.rectangle((a + 4, h - 4.6 * m, b - 4, h - 0.9 * m), fill=(255, 214, 150)); dg.line((a + 10, h - 5.45 * m, b - 10, h - 5.45 * m), fill=(255, 230, 170), width=4)
    nd[int(h - 4.6 * m):int(h - 0.9 * m), int(a + 4):int(b - 4)] = (128, 1, 190)
    # високи прозорци 7–17 м + един ред горе
    dd.rectangle((a, h - 17.2 * m, b, h - 7.4 * m), fill=t3(PAN, 0.9))
    for q in range(2):
        p0, p1 = a + q * (b - a) / 2 + 3, a + (q + 1) * (b - a) / 2 - 3
        for f in range(3):
            yb, yt = h - (7.7 + f * 3.2) * m, h - (7.7 + f * 3.2 + 2.3) * m; dd.rectangle((p0, yt, p1, yb), fill=t3((46, 58, 72), rnd.uniform(0.8, 1.25))); dd.line((p0, (yt + yb) / 2, p1, (yt + yb) / 2), fill=(96, 76, 68), width=2)
            nd[int(yt):int(yb), int(p0):int(p1)] = (255, int(rnd.integers(1, 255)), int(rnd.integers(1, 255)))
            if rnd.random() < 0.35: dg.rectangle((p0, yt, p1, yb), fill=(255, 200, 125))
        yb, yt = h - 18.2 * m, h - 20.0 * m; dd.rectangle((p0 + 2, yt, p1 - 2, yb), fill=(48, 58, 70)); nd[int(yt):int(yb), int(p0 + 2):int(p1 - 2)] = (255, 77, int(rnd.integers(1, 255)))
    dd.rectangle(((a + b) / 2 - 3, h - 17.2 * m, (a + b) / 2 + 3, h - 7.4 * m), fill=t3(STO))
for yy, k in ((6.9, 0.8), (17.6, 0.82), (20.6, 0.86), (21.5, 1.1)): dd.rectangle((0, h - yy * m - 3, w, h - yy * m + 3), fill=t3(KAM, k))
put('baza', d, g, nd)

# ------------------------------------------------------------ порталът: 16,8 × 22 м (входът откъм авенюто)
x, y, w, h, d, g, nd = cell('portal'); kamen(d, 1.05, 28); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g); m = w / 16.8
for k in range(4): dd.rectangle(((1.6 + k * 0.45) * m, h - (19.0 - k * 0.5) * m, w - (1.6 + k * 0.45) * m, h), fill=t3(KAM, 0.98 - 0.10 * k))
X0, X1 = 3.4 * m, w - 3.4 * m; dd.rectangle((X0, h - 17.0 * m, X1, h), fill=(84, 70, 50)); dg.rectangle((X0, h - 17.0 * m, X1, h), fill=(40, 28, 12)); nd[int(h - 17 * m):, int(X0):int(X1)] = (128, 1, 60)
for i in range(6):
    a, b = X0 + i * (X1 - X0) / 6 + 4, X0 + (i + 1) * (X1 - X0) / 6 - 4
    for f in range(4): yb, yt = h - (6.2 + f * 2.65) * m, h - (8.6 + f * 2.65) * m; dd.rectangle((a, yt, b, yb), fill=(54, 66, 80)); dg.rectangle((a, yt, b, yb), fill=(255, 206, 136)); nd[int(yt):int(yb), int(a):int(b)] = (128, 1, 210)
dd.rectangle((X0, h - 6.0 * m, X1, h - 4.6 * m), fill=(120, 100, 62)); cx = w / 2
for k in range(-9, 10): dd.line((cx, h - 4.6 * m, cx + k * 12, h - 5.95 * m), fill=(212, 184, 112), width=2)
for i in range(4): a, b = X0 + i * (X1 - X0) / 4 + 5, X0 + (i + 1) * (X1 - X0) / 4 - 5; dd.rectangle((a, h - 4.3 * m, b, h - 0.3 * m), fill=(48, 58, 66)); dg.rectangle((a, h - 4.3 * m, b, h - 0.3 * m), fill=(255, 226, 170)); nd[int(h - 4.3 * m):int(h - 0.3 * m), int(a):int(b)] = (128, 1, 230)
for s in (2.45 * m, w - 2.45 * m):                                  # каменни пилони със стъпаловиден връх
    dd.rectangle((s - 0.6 * m, h - 17 * m, s + 0.6 * m, h), fill=t3(KAM, 1.08)); [dd.rectangle((s - (0.95 - 0.2 * q) * m, h - (17.6 + 0.8 * q) * m, s + (0.95 - 0.2 * q) * m, h - (16.8 + 0.8 * q) * m), fill=t3(KAM, 1.12), outline=t3(KAM, 0.66)) for q in range(4)]; dd.line((s, h - 16.6 * m, s, h - 2 * m), fill=t3(KAM, 0.78), width=3)
put('portal', d, g, nd)

# ------------------------------------------------------------ мачтата за дирижабли (336–368 м): стъкло между стоманени ребра; една от 8 страни
x, y, w, h, d, g, nd = cell('machta'); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g); dd.rectangle((0, 0, w, h), fill=t3(STO, 0.95))
for k in range(-3, 4): dd.line((w / 2 + k * 34, 0, w / 2 + k * 34, h), fill=t3(STO, 0.72), width=3)
dd.rectangle((w * 0.28, 14, w * 0.72, h), fill=(58, 70, 84))
for f in range(16): yy = h - f * h / 16; dd.line((w * 0.28, yy, w * 0.72, yy), fill=t3(STO, 0.8), width=4); dd.rectangle((w * 0.3, yy - h / 16 + 6, w * 0.7, yy - 7), fill=t3((62, 78, 94), 0.85 + 0.3 * (f % 2)))
for q in (0.42, 0.58): dd.line((w * q, 14, w * q, h), fill=t3(STO), width=3)
svetni(d, g, nd, (336, 368), (1.0, 0.9)); ga = np.asarray(g).copy(); st = slice(int(w * 0.28), int(w * 0.72)); ga[14:, st] = np.maximum(ga[14:, st], (170, 178, 190)); g = Image.fromarray(ga); put('machta', d, g, nd)
# крилата на мачтата (алуминиеви, с вертикални ребра)
x, y, w, h, d, g, nd = cell('krilo'); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, h), fill=t3(STO, 1.02))
for k in range(0, w, 16): dd.line((k, 0, k, h), fill=t3(STO, 0.78), width=3); dd.line((k + 4, 0, k + 4, h), fill=t3(STO, 1.22), width=2)
for k in range(0, h, 64): dd.line((0, k, w, k), fill=t3(STO, 0.82), width=2)
svetni(d, g, nd, (331, 368), (1.0, 0.85)); put('krilo', d, g, nd)
x, y, w, h, d, g, nd = cell('antena'); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, h), fill=(150, 153, 158))
for k in range(0, h, 16): dd.line((0, k, w, k), fill=(92, 94, 98), width=4)
for k in (12, 32, 52): dd.line((k, 0, k, h), fill=(198, 200, 204), width=4)
svetni(d, g, nd, (381, 443), (0.95, 0.75)); put('antena', d, g, nd)
for n, col, z, k in (('stoman', STO, (320, 340), 0.9), ('prasten', STO, (366, 381), 1.0)):
    x, y, w, h, d, g, nd = cell(n); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, h), fill=t3(col))
    if n == 'prasten':
        for q in range(0, h, 16): dd.line((0, q, w, q), fill=t3(col, 0.66), width=4); dd.line((0, q + 6, w, q + 6), fill=t3(col, 1.2), width=3)
    else:
        for q in range(0, w, 19): dd.line((q, 0, q, h), fill=t3(col, 0.8), width=3)
        dd.rectangle((0, 0, w, 10), fill=t3(col, 1.15)); dd.rectangle((0, h * 0.35, w, h * 0.7), fill=(52, 62, 74))
        for q in range(0, w, 19): dd.line((q, h * 0.35, q, h * 0.7), fill=t3(col, 0.95), width=4)
    svetni(d, g, nd, z, (k, k)); put(n, d, g, nd)
x, y, w, h, d, g, nd = cell('observ'); kamen(d, 1.0, 16); dd = ImageDraw.Draw(d)          # 86-ият етаж: наблюдателната площадка
for k in range(12): a = k * w / 12 + 9; dd.rectangle((a, 30, a + w / 12 - 18, h - 12), fill=(50, 62, 76)); dd.line((a + w / 24 - 9, 30, a + w / 24 - 9, h - 12), fill=t3(STO), width=3)
dd.rectangle((0, 12, w, 20), fill=t3(STO)); svetni(d, g, nd, (320, 326), (1.0, 0.95)); put('observ', d, g, nd)
for n, lit in (('pil', 0), ('pil_k', 1)):      # изпъкналият пиластър: 1,5 м с две вдлъбнати канелюри
    x, y, w, h, d, g, nd = cell(n); kamen(d, 1.06, 32); dd = ImageDraw.Draw(d)
    for q in (0.3, 0.7): dd.line((w * q, 0, w * q, h), fill=t3(KAM, 0.8), width=4); dd.line((w * q + 4, 0, w * q + 4, h), fill=t3(KAM, 1.16), width=2)
    if lit: svetni(d, g, nd, (268, 320), (0.95, 0.75))
    put(n, d, g, nd)
for n, lit in (('vrah', 0), ('vrah_k', 1)):    # увенчанието на прозоречните ивици: алуминиево ветрило под гладък камък (8 оси × 4,5 м)
    x, y, w, h, d, g, nd = cell(n); kamen(d, 1.04, 26); dd = ImageDraw.Draw(d); bw = w / 8
    for i in range(8):
        for q in range(2):
            a = i * bw + bw * 0.135 + q * bw * 0.365 + 3; b = a + bw * 0.365 - 6; c = (a + b) / 2
            dd.polygon([(a, h), (a, h * 0.52), (c, h * 0.26), (b, h * 0.52), (b, h)], fill=t3(PAN, 1.1), outline=t3(KAM, 0.6))
            for k in range(-2, 3): dd.line((c, h, c + k * (b - a) / 5, h * (0.36 + 0.07 * abs(k))), fill=t3(STO, 1.1), width=2)
    dd.rectangle((0, 0, w, 7), fill=t3(KAM, 1.14)); dd.line((0, 9, w, 9), fill=t3(KAM, 0.72), width=2)
    if lit: svetni(d, g, nd, (296, 301), (0.8, 0.8))
    put(n, d, g, nd)
x, y, w, h, d, g, nd = cell('kamak'); kamen(d, 1.0, 19); put('kamak', d, g, nd)
x, y, w, h, d, g, nd = cell('terasa'); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, h), fill=(146, 138, 126))
for k in range(0, w, 32): dd.line((k, 0, k, h), fill=(124, 117, 107), width=2); dd.line((0, k, w, k), fill=(124, 117, 107), width=2)
put('terasa', d, g, nd)
x, y, w, h, d, g, nd = cell('pokriv'); a = np.clip(rnd.normal(104, 7, (h, w, 1)) * np.array((1, 0.98, 0.95)), 0, 255).astype(np.uint8); put('pokriv', Image.fromarray(a), g, nd)
x, y, w, h, d, g, nd = cell('tamen'); d.paste((40, 42, 46), (0, 0, w, h)); put('tamen', d, g, nd)
x, y, w, h, d, g, nd = cell('avia'); d.paste((190, 20, 16), (0, 0, w, h)); g.paste((255, 30, 20), (0, 0, w, h)); nd[:] = (128, 1, 255); put('avia', d, g, nd)
D.save(OUT + '.png'); N.save(OUT + '_nosht.png'); Image.fromarray(ND).save(OUT + '_nightdata.png'); json.dump(dict(size=S, rects=R), open(OUT + '.json', 'w')); print('OK атлас', OUT)
