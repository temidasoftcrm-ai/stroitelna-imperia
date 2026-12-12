# Атлас за НАШИЯ Крайслер (11.12.2026): бяла тухла, черни тухлени акценти, фриз с колела, стоманени арки с триъгълни прозорци. python3 nash_atlas_chrysler.py
import numpy as np, math
from uni_atlas import *
R = dict(fas=(0, 0, 768, 1152), kula=(776, 0, 576, 1152), ugal=(1360, 0, 192, 1152), gore=(1560, 0, 480, 240), luk=(1560, 250, 480, 480), luk_t=(1560, 740, 400, 560), baza=(0, 1162, 768, 560), portal=(776, 1162, 384, 560), friz=(1168, 1310, 384, 192),
         stoman=(1168, 1162, 128, 140), shpil=(1304, 1162, 64, 140), tuhla=(1376, 1162, 140, 140), cherna=(1168, 1512, 128, 128), terasa=(1304, 1512, 128, 128), pokriv=(1440, 1512, 128, 128), okr=(1578, 1310, 384, 64), avia=(1578, 1384, 48, 48), orel=(1640, 1384, 128, 128))
A = Atlas('chrysler', R, seed=77, nd=True); rnd = A.rnd; T = np.array((194, 187, 170)); CH = (58, 58, 62); ST = np.array((180, 185, 190))
def okno(dd, dg, nd, x0, x1, y0, y1, gid, p=0.28):
    s = rnd.uniform(0.75, 1.3); dd.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 3), fill=(150, 148, 142)); dd.rectangle((x0, y0, x1, y1), fill=t3((46, 54, 64), s)); X = [int(round(v)) for v in (x0, x1, y0, y1)]
    if rnd.random() < 0.4: dd.rectangle((x0, y0, x1, y0 + (y1 - y0) * rnd.uniform(0.2, 0.5)), fill=t3((168, 160, 142), rnd.uniform(0.8, 1.1)))
    dd.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(120, 118, 114), width=2); nd[X[2]:X[3], X[0]:X[1]] = (255, gid, int(rnd.integers(1, 255)))
    if rnd.random() < p: dg.rectangle((x0, y0, x1, y1), fill=t3(((255, 190, 110), (255, 206, 140), (240, 232, 210))[int(rnd.integers(0, 3))], rnd.uniform(0.6, 1)))
def fas(n, bays, floors, vid):
    w, h, d, g, dd, dg, nd = A.cell(n); A.shum(d, T, 6, 20, 5, 2.2, 0.95); dd = ImageDraw.Draw(d); bw, fh = w / bays, h / floors; gid = [int(v) for v in rnd.integers(1, 255, floors)]
    if vid == 'kula':                                    # средата на кулата: тъмни вертикални ивици от прозорец до прозорец
        for i in range(bays): dd.rectangle(((i + 0.24) * bw, 0, (i + 0.76) * bw, h), fill=(128, 128, 130))
    for f in range(floors):
        yb = h - f * fh
        if vid == 'ugal': dd.rectangle((0, yb - fh * 0.92, w, yb - fh * 0.30), fill=CH); dd.rectangle((0, yb - fh * 0.30, w, yb - fh * 0.22), fill=t3(T, 0.82))
        elif vid == 'fas' and f % 8 == 7: dd.rectangle((0, yb - 8, w, yb - 3), fill=(150, 148, 146))
        for i in range(bays):
            k = 0.24 if vid != 'ugal' else 0.12; okno(dd, dg, nd, (i + k) * bw, (i + 1 - k) * bw, yb - fh * 0.86, yb - fh * 0.34, gid[f])
            if vid == 'kula':
                for q in (0.36, 0.5, 0.64): dd.line(((i + q) * bw, yb - fh * 0.28, (i + q) * bw, yb - fh * 0.04), fill=(170, 170, 170), width=2)
    A.put(n, d, g, nd)
fas('fas', 8, 24, 'fas'); fas('kula', 6, 24, 'kula'); fas('ugal', 2, 24, 'ugal')
# горните 3 етажа под орлите: високи тъмни отвори между бели пиластри
w, h, d, g, dd, dg, nd = A.cell('gore'); A.shum(d, T * 1.03, 6, 20); dd = ImageDraw.Draw(d)
for i in range(10): a = (i + 0.2) * w / 10; b = (i + 0.8) * w / 10; dd.rectangle((a, 26, b, h - 14), fill=(44, 48, 54)); [dd.line((a, y, b, y), fill=(150, 150, 150), width=4) for y in (95, 165)]; dg.rectangle((a, 26, b, h - 14), fill=(120, 92, 52)); nd[26:h - 14, int(a):int(b)] = (128, 20, 90)
dd.rectangle((0, 0, w, 12), fill=t3(ST)); A.put('gore', d, g, nd)
# стоманената арка: лъчи + триъгълни прозорци по дъгата (UV: u = (a/w+1)/2, v = (y−y0)/h; ръбът v = 1−|2u−1|^2.3)
w, h, d, g, dd, dg, nd = A.cell('luk'); dd.rectangle((0, 0, w, h), fill=t3(ST, 0.97)); xy = lambda a, q: (w / 2 + a * w / 2, h - q * h)
nd[:] = (128, 90, 26)
for k in range(-30, 31): dd.line((*xy(0, -0.25), *xy(k / 9, 1.4)), fill=t3(ST, 0.80 if k % 2 else 1.12), width=3)
rim = lambda th, s: (math.copysign(abs(math.cos(th)) ** 0.9, math.cos(th)) * s, (1 - abs(math.copysign(abs(math.cos(th)) ** 0.9, math.cos(th))) ** 2.3) * s)
for s, c, ww in ((0.99, 1.2, 7), (0.955, 0.6, 3)): pts = [xy(*rim(math.pi * k / 60, s)) for k in range(61)]; dd.line(pts, fill=t3(ST, c), width=ww)
g2 = Image.new('L', (w, h)); dm = ImageDraw.Draw(g2)
for th in np.linspace(math.radians(34), math.radians(146), 7):
    dth = math.radians(7.2); tri = [xy(*rim(th, 0.94)), xy(*rim(th - dth, 0.70)), xy(*rim(th + dth, 0.70))]; big = [xy(*rim(th, 0.965)), xy(*rim(th - dth * 1.35, 0.675)), xy(*rim(th + dth * 1.35, 0.675))]
    dd.polygon(big, fill=t3(ST, 1.2)); dd.polygon(tri, fill=(40, 46, 56)); dg.polygon(tri, fill=(255, 232, 190)); dm.polygon(tri, fill=255)
nd[np.asarray(g2) > 100] = (128, 60, 255); A.svetni(d, g, (0, 1), (0.10, 0.10), ((1, .88, .7),) * 2); A.put('luk', d, g, nd)
# тухлената арка под стоманата: 4 колони × 8 етажа + свод
w, h, d, g, dd, dg, nd = A.cell('luk_t'); A.shum(d, T * 1.02, 6, 20); dd = ImageDraw.Draw(d)
for f in range(7):
    gid = int(rnd.integers(1, 255))
    for i in range(4): okno(dd, dg, nd, (0.16 + i * 0.18) * w, (0.28 + i * 0.18) * w, h - (f + 0.82) * 62, h - (f + 0.30) * 62, gid)
for s, c in ((0, CH), (12, t3(ST)), (24, CH)): dd.arc((6 + s, 6 + s, w - 6 - s, w - 6 - s), 180, 360, fill=c, width=8); dd.line((10 + s, w / 2, 10 + s, h), fill=c, width=8); dd.line((w - 10 - s, w / 2, w - 10 - s, h), fill=c, width=8)
A.put('luk_t', d, g, nd)
# основата: черен гранит с витрини (3 ет.), после бяла тухла; 4 оси × 20 м
w, h, d, g, dd, dg, nd = A.cell('baza'); A.shum(d, T, 6, 20); dd = ImageDraw.Draw(d); m = h / 20; bw = w / 4; dd.rectangle((0, h - 9.6 * m, w, h), fill=(40, 40, 44)); dd.rectangle((0, h - 9.9 * m, w, h - 9.5 * m), fill=t3(ST))
for i in range(4):
    a, b = (i + 0.1) * bw, (i + 0.9) * bw; dd.rectangle((a, h - 4.6 * m, b, h - 0.4 * m), fill=(62, 70, 80)); dg.rectangle((a, h - 4.6 * m, b, h - 0.4 * m), fill=(255, 216, 156)); nd[int(h - 4.6 * m):int(h - 0.4 * m), int(a):int(b)] = (128, 1, 200); dd.rectangle((a, h - 5.6 * m, b, h - 4.8 * m), fill=[(130, 30, 34), (24, 60, 74), (92, 74, 30), (44, 44, 88)][i]); dg.line((a + 14, h - 5.2 * m, b - 14, h - 5.2 * m), fill=(255, 226, 170), width=5); dd.line((a + 14, h - 5.2 * m, b - 14, h - 5.2 * m), fill=(226, 206, 150), width=5)
    for q in (0.33, 0.66): dd.line((a + (b - a) * q, h - 4.6 * m, a + (b - a) * q, h - 0.4 * m), fill=t3(ST, 0.8), width=4)
    dd.rectangle((a, h - 9.0 * m, b, h - 6.2 * m), fill=(50, 60, 72)); nd[int(h - 9 * m):int(h - 6.2 * m), int(a):int(b)] = (255, 40 + i, int(rnd.integers(1, 255))); [dd.line((a + (b - a) * q, h - 9 * m, a + (b - a) * q, h - 6.2 * m), fill=t3(ST, 0.75), width=4) for q in (0.25, 0.5, 0.75)]
    for f in range(2):
        for j in range(2): okno(dd, dg, nd, (i + 0.12 + j * 0.5) * bw, (i + 0.38 + j * 0.5) * bw, h - (13.4 + f * 4.4) * m, h - (11.2 + f * 4.4) * m, 60 + f)
A.put('baza', d, g, nd)
# порталът: черен гранит, стъкло на зигзаг
w, h, d, g, dd, dg, nd = A.cell('portal'); A.shum(d, np.array((46, 46, 50)), 40, 96, 3); dd = ImageDraw.Draw(d); c = w / 2
for k in range(3): s = k * 18; dd.polygon([(50 + s, h), (50 + s, 190 + s), (c - 40 + s / 3, 44 + s * 1.2), (c + 40 - s / 3, 44 + s * 1.2), (w - 50 - s, 190 + s), (w - 50 - s, h)], fill=(74 + k * 26,) * 3)
P_ = [(104, h), (104, 238), (c - 28, 100), (c + 28, 100), (w - 104, 238), (w - 104, h)]; dd.polygon(P_, fill=(58, 70, 84)); dg.polygon(P_, fill=(250, 196, 124)); mm = Image.new('L', (w, h)); ImageDraw.Draw(mm).polygon(P_, fill=255); nd[np.asarray(mm) > 0] = (128, 1, 220)
for y in range(130, h - 120, 34): pts = [(x, y + (14 if i % 2 else -14)) for i, x in enumerate(range(104, w - 100, 22))]; dd.line(pts, fill=t3(ST, 0.9), width=4); dg.line(pts, fill=(90, 66, 34), width=4)
dd.rectangle((104, h - 108, w - 104, h - 96), fill=t3(ST)); [dd.line((x, h - 96, x, h), fill=t3(ST), width=5) for x in range(104, w - 100, 44)]; A.put('portal', d, g, nd)
# фризът на 31-ви етаж: сива тухла + колела с тасове и калници
w, h, d, g, dd, dg, nd = A.cell('friz'); A.shum(d, T, 6, 20); dd = ImageDraw.Draw(d); dd.rectangle((0, 48, w, 150), fill=(120, 120, 122)); dd.rectangle((0, 40, w, 48), fill=CH); dd.rectangle((0, 150, w, 158), fill=CH)
for i in range(4): x = (i + 0.5) * w / 4; dd.arc((x - 46, 54, x + 46, 146), 180, 360, fill=CH, width=10); dd.ellipse((x - 32, 68, x + 32, 132), fill=CH); dd.ellipse((x - 20, 80, x + 20, 120), fill=t3(ST, 1.15)); dd.ellipse((x - 8, 92, x + 8, 108), fill=t3(ST, 0.75)); dd.rectangle((x + 34, 108, x + 62, 122), fill=(86, 86, 90))
A.put('friz', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('stoman'); dd.rectangle((0, 0, w, h), fill=t3(ST)); [dd.line((x, 0, x, h), fill=t3(ST, 0.78 if x % 32 else 1.2), width=3) for x in range(0, w, 16)]; nd[:] = (128, 90, 22); A.svetni(d, g, (0, 1), (0.1, 0.1), ((1, .9, .75),) * 2); A.put('stoman', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('shpil'); dd.rectangle((0, 0, w, h), fill=t3(ST, 1.06)); [dd.line((x, 0, x, h), fill=t3(ST, 0.8), width=4) for x in (12, 32, 52)]; nd[:] = (128, 150, 90); A.svetni(d, g, (0, 1), (0.35, 0.6), ((0.95, .97, 1),) * 2); A.put('shpil', d, g, nd)
for n, col, k in (('tuhla', T, 6), ('cherna', np.array((54, 54, 58)), 20)): w, h, d, g, dd, dg, nd = A.cell(n); A.shum(d, col, k, 20 if n == 'tuhla' else 64); A.put(n, d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('orel'); dd.rectangle((0, 0, w, h), fill=t3(ST, 1.02)); [dd.line((0, y, w, y + 20), fill=t3(ST, 0.8), width=3) for y in range(-20, h, 18)]; nd[:] = (128, 90, 40); A.svetni(d, g, (0, 1), (0.15, 0.15)); A.put('orel', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('terasa', (138, 130, 120)); [(dd.line((k, 0, k, h), fill=(118, 110, 101), width=2), dd.line((0, k, w, k), fill=(118, 110, 101), width=2)) for k in range(0, w, 16)]; A.put('terasa', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('pokriv'); A.shum(d, np.array((96, 94, 92)), 64, 64, 2, 6, 1); A.put('pokriv', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('okr'); A.shum(d, T * 1.04, 8, 24); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 10), fill=t3(ST)); [dd.rectangle((x, 22, x + 16, 54), fill=CH) for x in range(8, w, 32)]; A.put('okr', d, g, nd)
w, h, d, g, dd, dg, nd = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); nd[:] = (128, 1, 255); A.put('avia', d, g, nd)
A.zapishi(); webp('chrysler')
