# Атлас за НАШЕТО Радио Сити (11.12.2026): варовикова кула, неонова козирка и вертикални табели с НАШИ букви „MUSIC HALL“. python3 nash_atlas_radio.py
from uni_atlas2 import *
import glob
R = dict(fas=(0, 0, 1024, 1152), nad=(1032, 0, 512, 448), baza=(0, 1490, 768, 256), markiza=(0, 1160, 1536, 200), vert=(1552, 0, 112, 896), ryb=(1808, 456, 48, 256), kamak=(1672, 0, 128, 128), pil=(1672, 136, 64, 312), pokriv=(1808, 0, 128, 128), terasa=(1808, 136, 128, 128), vrah=(0, 1368, 1024, 110), lampi=(1808, 272, 128, 128), medal=(1672, 728, 256, 256), gradina=(1032, 720, 128, 128), metal=(1168, 720, 128, 128), vhod=(1032, 856, 384, 256), avia=(1440, 720, 48, 48), chereno=(1440, 776, 64, 64))
A = Atlas('radio', R, seed=1932); rnd = A.rnd; K = np.array((190, 178, 156)); PAN = (108, 104, 102); RED, BLU, GOLD = (255, 60, 44), (70, 120, 255), (255, 206, 120)
FN = SH.replace('DejaVuSans-Bold', 'DejaVuSansCondensed-Bold')
def fas(n, bays, floors, pw=0.5, p=0.32):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, K * 1.08, 14, 32, 4.5); dd = ImageDraw.Draw(d); bw, fh = w / bays, h / floors
    for i in range(bays):
        a, b = (i + pw / 2) * bw, (i + 1 - pw / 2) * bw; dd.rectangle((a, 0, b, h), fill=PAN)
        for f in range(floors):
            yb = h - f * fh; dd.rectangle((a, yb - fh * 0.40, b, yb), fill=t3(PAN, 0.9 + 0.06 * (f % 2))); [dd.line((a + (b - a) * q, yb - fh * 0.36, a + (b - a) * q, yb - fh * 0.05), fill=t3(PAN, 1.22), width=2) for q in (0.25, 0.5, 0.75)]
            X = (a + 2, yb - fh * 0.96, b - 2, yb - fh * 0.42); dd.rectangle(X, fill=t3((44, 52, 62), rnd.uniform(0.7, 1.3)))
            if rnd.random() < 0.4: dd.rectangle((X[0], X[1], X[2], X[1] + (X[3] - X[1]) * rnd.uniform(0.2, 0.55)), fill=t3((160, 152, 136), rnd.uniform(0.8, 1.05)))
            dd.line((X[0], (X[1] + X[3]) / 2, X[2], (X[1] + X[3]) / 2), fill=(98, 92, 86), width=2)
            if rnd.random() < p: dg.rectangle(X, fill=t3(((255, 190, 110), (255, 206, 140), (236, 232, 215))[int(rnd.integers(0, 3))], rnd.uniform(0.6, 1)))
        for x in (a, b): dd.line((x, 0, x, h), fill=t3(K, 0.6), width=3)
    A.put(n, d, g)
fas('fas', 12, 24)
w, h, d, g, dd, dg, _ = A.cell('nad'); A.shum(d, K * 1.06, 26, 64, 5); patina(A, d, 10); dd = ImageDraw.Draw(d)          # стената над козирката: високи тесни прозорци между ребра (4 оси)
for i in range(4):
    a, b = (i + 0.24) * w / 4, (i + 0.76) * w / 4; dd.rectangle((a - 8, 40, b + 8, h - 60), fill=t3(K, 0.8)); dd.rectangle((a, 48, b, h - 68), fill=(48, 56, 66)); dg.rectangle((a, 48, b, h - 68), fill=(250, 180, 100))
    for y in range(48, h - 68, 54): dd.rectangle((a, y, b, y + 12), fill=(150, 124, 76)); dg.rectangle((a, y, b, y + 12), fill=(90, 62, 26))
    dd.line(((a + b) / 2, 48, (a + b) / 2, h - 68), fill=(150, 124, 76), width=5); dg.line(((a + b) / 2, 48, (a + b) / 2, h - 68), fill=(90, 62, 26), width=5)
dd.rectangle((0, 0, w, 18), fill=t3(K, 1.14)); A.svetni(d, g, (0, 1), (0.55, 0.10), ((1, .62, .5), (1, .8, .6)), np.asarray(d).sum(2) > 380); A.put('nad', d, g)
w, h, d, g, dd, dg, _ = A.cell('baza', (36, 34, 38)); dd.rectangle((0, h - 14, w, h), fill=(70, 66, 62))           # партер: черен мрамор, бронзови врати и афиши
for i in range(6):
    a, b = i * w / 6 + 12, (i + 1) * w / 6 - 12
    if i % 3 == 2:
        c = [(150, 40, 46), (30, 84, 120)][i // 3]; dd.rectangle((a, 34, b, h - 34), fill=(196, 160, 88)); dd.rectangle((a + 8, 42, b - 8, h - 42), fill=c); dg.rectangle((a + 8, 42, b - 8, h - 42), fill=t3(c, 1.2)); x = (a + b) / 2
        for q in (dd, dg): q.ellipse((x - 26, 62, x + 26, 114), fill=GOLD); [q.line((x, 150, x + k * 12, 196), fill=GOLD, width=4) for k in range(-3, 4)]
    else: dd.rectangle((a, 26, b, h - 12), fill=(186, 150, 82)); [(dd.rectangle((a + 6 + k * (b - a - 6) / 2, 34, a + (k + 1) * (b - a - 6) / 2, h - 16), fill=(70, 72, 74)), dg.rectangle((a + 6 + k * (b - a - 6) / 2, 34, a + (k + 1) * (b - a - 6) / 2, h - 16), fill=(255, 214, 140))) for k in range(2)]; dd.rectangle((a, 120, b, 130), fill=(186, 150, 82)); dg.rectangle((a, 120, b, 130), fill=(90, 64, 26))
A.put('baza', d, g)
# козирката: три сини неона, червени букви; повтаря се на 36 м
w, h, d, g, dd, dg, _ = A.cell('markiza', (22, 26, 46)); dg.rectangle((0, 0, w, h), fill=(8, 12, 30)); F = ImageFont.truetype(FN, 112); Fs = ImageFont.truetype(FN, 50)
for y in (6, 24, h - 34, h - 16):
    for q in (dd, dg): q.rectangle((0, y, w, y + 8), fill=BLU)
for x0, t, f, c in ((250, 'MUSIC HALL', F, RED), (1060, 'STAGE · FILM · DANCE', None, GOLD)):
    if f:
        for q in (dd, dg): q.text((x0 + 380, h / 2), t, font=f, fill=c, anchor='mm')
    else:
        for q in (dd, dg): q.text((1250, h / 2 - 26), 'GRAND STAGE', font=Fs, fill=c, anchor='mm'); q.text((1250, h / 2 + 30), 'EVERY NIGHT', font=Fs, fill=(240, 244, 255), anchor='mm')
for x in (60, 120, 180, 1010, 1060, 1480):
    for q in (dd, dg): q.polygon([(x, h / 2 - 24), (x + 18, h / 2), (x, h / 2 + 24), (x - 18, h / 2)], fill=GOLD)
A.put('markiza', d, g)
w, h, d, g, dd, dg, _ = A.cell('vert', (22, 26, 46)); dg.rectangle((0, 0, w, h), fill=(8, 12, 30)); F = ImageFont.truetype(FN, 84)
for q in (dd, dg): q.rectangle((5, 5, w - 6, h - 6), outline=BLU, width=7)
for i, c in enumerate('MUSIC HALL'):
    if c != ' ':
        for q in (dd, dg): q.text((w / 2, 52 + i * 88), c, font=F, fill=RED, anchor='mm')
A.put('vert', d, g)
w, h, d, g, dd, dg, _ = A.cell('ryb', (30, 34, 60)); [q.rectangle((14, 0, 34, h), fill=BLU) for q in (dd, dg)]; A.put('ryb', d, g)
w, h, d, g, dd, dg, _ = A.cell('kamak'); A.shum(d, K * 1.04, 16, 40); A.put('kamak', d, g)
w, h, d, g, dd, dg, _ = A.cell('pil'); A.shum(d, K * 1.1, 30, 64, 4); A.put('pil', d, g)
w, h, d, g, dd, dg, _ = A.cell('vrah'); A.shum(d, K * 1.06, 20, 48, 4); dd = ImageDraw.Draw(d); bw = w / 12; [[dd.rectangle((((i + 0.25) * bw) + k * 4, h * (0.62 - 0.16 * k), ((i + 0.75) * bw) - k * 4, h), fill=t3(K, 0.9 - 0.12 * k)) for k in range(3)] for i in range(12)]; dd.rectangle((0, 0, w, 8), fill=t3(K, 1.18)); A.put('vrah', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((98, 94, 90)), 64, 64, 2, 6, 1); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('terasa', (142, 132, 118)); [(dd.line((k, 0, k, h), fill=(120, 111, 99), width=2), dd.line((0, k, w, k), fill=(120, 111, 99), width=2)) for k in range(0, w, 16)]; A.put('terasa', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampi', (60, 52, 40)); dg.rectangle((0, 0, w, h), fill=(90, 66, 34)); [[q.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 236, 190)) for q in (dd, dg)] for x in range(16, w, 32) for y in range(16, h, 32)]; A.put('lampi', d, g)
w, h, d, g, dd, dg, _ = A.cell('medal'); A.shum(d, np.array((150, 122, 76)), 256, 256, 2); relef(d, lambda dr: (dr.ellipse((4, 4, w - 4, h - 4), fill=230), dr.ellipse((20, 20, w - 20, h - 20), fill=90), [chovek(dr, w / 2 + k * 52, h - 44 + abs(k) * -8, h * 0.62, rnd, 225) for k in (-1, 1, 0)])); A.svetni(d, g, (0, 1), (0.7, 0.5)); A.put('medal', d, g)
w, h, d, g, dd, dg, _ = A.cell('gradina'); A.shum(d, np.array((74, 96, 48)), 8, 8, 14, 8, 1); A.put('gradina', d, g)
w, h, d, g, dd, dg, _ = A.cell('metal', (128, 130, 132)); [dd.line((0, k, w, k), fill=(96, 98, 100), width=4) for k in range(0, h, 12)]; A.put('metal', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod', (40, 38, 42)); [(dd.rectangle((x + 4, 10, x + 44, h), fill=(186, 150, 82)), dd.rectangle((x + 9, 18, x + 39, h), fill=(70, 72, 74)), dg.rectangle((x + 9, 18, x + 39, h), fill=(255, 220, 150))) for x in range(0, w, 48)]; A.put('vhod', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('chereno', (34, 34, 38)); A.put('chereno', d, g)
A.zapishi(); webp('radio')
