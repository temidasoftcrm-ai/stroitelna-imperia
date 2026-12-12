# Атлас за НАШИЯ 30 Рокфелер Плаза (11.12.2026): варовикови пиластри без прекъсване, тесни тъмни ивици с алуминиеви пана. python3 nash_atlas_rokfeler.py
import numpy as np, math
from uni_atlas import *
R = dict(fas=(0, 0, 1024, 1152), niska=(1032, 0, 512, 576), baza=(1032, 584, 512, 460), portal=(1552, 0, 480, 640), kamak=(1552, 650, 128, 128), pil=(1690, 650, 64, 512), pano=(1762, 650, 128, 128), terasa=(1552, 788, 128, 128), pokriv=(1762, 788, 128, 128), gradina=(1552, 926, 128, 128), metal=(1762, 926, 128, 128), vrah=(0, 1162, 1024, 120), stuklo=(1900, 650, 128, 256), avia=(1900, 916, 48, 48))
A = Atlas('rokfeler', R, seed=30); rnd = A.rnd; K = np.array((188, 176, 154)); PAN = (112, 108, 104)
def fas(n, bays, floors, pw=0.50, p=0.30):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, K * 1.1, 14, 32, 4.5); dd = ImageDraw.Draw(d); bw, fh = w / bays, h / floors
    for i in range(bays):
        a, b = (i + pw / 2) * bw, (i + 1 - pw / 2) * bw; dd.rectangle((a, 0, b, h), fill=PAN)
        for f in range(floors):
            yb = h - f * fh; s = rnd.uniform(0.7, 1.3); dd.rectangle((a, yb - fh * 0.40, b, yb), fill=t3(PAN, 0.9 + 0.06 * (f % 2)))
            for q in (0.2, 0.4, 0.6, 0.8): dd.line((a + (b - a) * q, yb - fh * 0.36, a + (b - a) * q, yb - fh * 0.05), fill=t3(PAN, 1.22), width=2)
            X = (a + 3, yb - fh * 0.96, b - 3, yb - fh * 0.42); dd.rectangle(X, fill=t3((44, 52, 62), s))
            if rnd.random() < 0.4: dd.rectangle((X[0], X[1], X[2], X[1] + (X[3] - X[1]) * rnd.uniform(0.2, 0.55)), fill=t3((160, 152, 136), rnd.uniform(0.8, 1.05)))
            dd.line((X[0], (X[1] + X[3]) / 2, X[2], (X[1] + X[3]) / 2), fill=(98, 92, 86), width=2); dd.line(((a + b) / 2, X[1], (a + b) / 2, X[3]), fill=(98, 92, 86), width=2)
            if rnd.random() < p: dg.rectangle(X, fill=t3(((255, 190, 110), (255, 206, 140), (236, 232, 215))[int(rnd.integers(0, 3))], rnd.uniform(0.6, 1)))
        for x in (a, b): dd.line((x, 0, x, h), fill=t3(K, 0.6), width=3)
    A.put(n, d, g)
fas('fas', 12, 24); fas('niska', 6, 12)
w, h, d, g, dd, dg, _ = A.cell('baza'); A.shum(d, K * 1.02, 24, 64, 4); dd = ImageDraw.Draw(d); m = h / 14; bw = w / 4; dd.rectangle((0, h - 0.8 * m, w, h), fill=(70, 66, 62))        # 4 оси × 14 м
for i in range(4):
    a, b = (i + 0.14) * bw, (i + 0.86) * bw; dd.rectangle((a, h - 4.8 * m, b, h - 0.6 * m), fill=(96, 78, 48)); dd.rectangle((a + 5, h - 4.0 * m, b - 5, h - 0.8 * m), fill=(50, 58, 66)); dg.rectangle((a + 5, h - 4 * m, b - 5, h - 0.8 * m), fill=(255, 214, 150)); dd.line((a + 8, h - 4.4 * m, b - 8, h - 4.4 * m), fill=(224, 196, 122), width=5); dg.line((a + 8, h - 4.4 * m, b - 8, h - 4.4 * m), fill=(255, 226, 160), width=5); dd.line(((a + b) / 2, h - 4 * m, (a + b) / 2, h - 0.8 * m), fill=(140, 116, 74), width=4)
    for f in range(2):
        y0, y1 = h - (9.0 + f * 4.3) * m, h - (5.9 + f * 4.3) * m; dd.rectangle((a + 6, y0, b - 6, y1), fill=t3((46, 54, 64), rnd.uniform(0.8, 1.2))); [dd.line((a + 6 + (b - a - 12) * q, y0, a + 6 + (b - a - 12) * q, y1), fill=(110, 104, 96), width=3) for q in (0.33, 0.66)]; dd.line((a + 6, (y0 + y1) / 2, b - 6, (y0 + y1) / 2), fill=(110, 104, 96), width=3)
        if rnd.random() < 0.6: dg.rectangle((a + 6, y0, b - 6, y1), fill=(255, 200, 126))
dd.rectangle((0, h - 5.5 * m, w, h - 5.2 * m), fill=t3(K, 0.8)); A.put('baza', d, g)
# порталът: три високи входа, над средния — златисто-синьо каменно пано (наш орнамент: лъчи и облаци)
w, h, d, g, dd, dg, _ = A.cell('portal'); A.shum(d, K * 1.06, 32, 80, 4); dd = ImageDraw.Draw(d); rnd2 = np.random.default_rng(5)
for i in range(3):
    a, b = (0.06 + i * 0.315) * w, (0.31 + i * 0.315) * w; dd.rectangle((a - 8, h * 0.30, b + 8, h), fill=t3(K, 0.78)); dd.rectangle((a, h * 0.44, b, h), fill=(58, 60, 58)); dg.rectangle((a, h * 0.44, b, h), fill=(255, 204, 130))
    for x in np.linspace(a, b, 6): dd.line((x, h * 0.44, x, h), fill=(176, 146, 84), width=4); dg.line((x, h * 0.44, x, h), fill=(80, 56, 24), width=4)
    for y in np.linspace(h * 0.44, h * 0.86, 9): dd.line((a, y, b, y), fill=(176, 146, 84), width=3); dg.line((a, y, b, y), fill=(80, 56, 24), width=3)
    c = (a + b) / 2; col = (58, 92, 130) if i == 1 else (120, 78, 52); dd.rectangle((a, h * 0.30, b, h * 0.43), fill=col); dg.rectangle((a, h * 0.30, b, h * 0.43), fill=t3(col, 0.9))
    for k in range(-5, 6): dd.line((c, h * 0.43, c + k * 14, h * 0.305), fill=(226, 190, 104), width=3); dg.line((c, h * 0.43, c + k * 14, h * 0.305), fill=(240, 196, 104), width=3)
    for k in range(5): x = a + (k + 0.5) * (b - a) / 5; dd.ellipse((x - 13, h * 0.408, x + 13, h * 0.445), fill=(214, 178, 98)); 
A.svetni(d, g, (0, 1), (0.4, 0.1)); A.put('portal', d, g)
w, h, d, g, dd, dg, _ = A.cell('kamak'); A.shum(d, K, 16, 40); A.put('kamak', d, g)
w, h, d, g, dd, dg, _ = A.cell('pil'); A.shum(d, K * 1.07, 30, 64, 4); dd = ImageDraw.Draw(d); dd.line((w / 2, 0, w / 2, h), fill=t3(K, 0.86), width=4); A.put('pil', d, g)
w, h, d, g, dd, dg, _ = A.cell('vrah'); A.shum(d, K * 1.05, 20, 48, 4); dd = ImageDraw.Draw(d); bw = w / 12        # края на ивиците: плитък назъбен каменен връх
for i in range(12): a, b = (i + 0.2) * bw, (i + 0.8) * bw; [dd.rectangle((a + k * 5, h * (0.62 - 0.14 * k), b - k * 5, h), fill=t3(K, 0.9 - 0.1 * k)) for k in range(3)]; dd.rectangle((a + 12, h * 0.5, b - 12, h), fill=PAN)
dd.rectangle((0, 0, w, 8), fill=t3(K, 1.16)); A.put('vrah', d, g)
w, h, d, g, dd, dg, _ = A.cell('pano'); A.shum(d, np.array((120, 112, 100)), 16, 32); A.put('pano', d, g)
w, h, d, g, dd, dg, _ = A.cell('terasa', (142, 132, 118)); [(dd.line((k, 0, k, h), fill=(120, 111, 99), width=2), dd.line((0, k, w, k), fill=(120, 111, 99), width=2)) for k in range(0, w, 16)]; A.put('terasa', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((98, 94, 90)), 64, 64, 2, 6, 1); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('gradina'); A.shum(d, np.array((74, 96, 48)), 8, 8, 14, 8, 1); A.put('gradina', d, g)
w, h, d, g, dd, dg, _ = A.cell('metal', (128, 130, 132)); [dd.line((0, k, w, k), fill=(96, 98, 100), width=4) for k in range(0, h, 12)]; A.put('metal', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (70, 92, 110)); dg.rectangle((0, 0, w, h), fill=(120, 130, 150)); [(dd.line((k, 0, k, h), fill=(176, 182, 186), width=5), dg.line((k, 0, k, h), fill=(40, 44, 52), width=5)) for k in range(0, w + 1, 32)]; A.put('stuklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('rokfeler')
