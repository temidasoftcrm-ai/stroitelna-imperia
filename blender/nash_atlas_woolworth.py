# Атлас за НАШИЯ Уулуърт (12.12.2026, Ню Йорк, 1913): бяла/кремава теракота, непрекъснати готически пиластри, двойни прозорци с орнаментни пана,
#   готически корони с ажурни арки, меден (патиниран) шатър със златни ребра, капандури. python3 nash_atlas_woolworth.py   (2048², ~32 px/м)
from uni_atlas_ny import *
R = dict(fas=(0, 0, 336, 752), partr=(344, 0, 336, 320), portal=(688, 0, 416, 480), gotika=(1112, 0, 336, 256), med=(1456, 0, 256, 512), kapandura=(1720, 0, 192, 192),
         kap=(1920, 0, 128, 128), pokriv=(1720, 200, 200, 200), zlato=(1928, 136, 64, 64), trotoar=(1928, 208, 112, 112), pinakyl=(1112, 264, 128, 384), dvor=(344, 328, 336, 400),
         fener=(1248, 264, 192, 256), cokal=(688, 488, 416, 128), vrah_med=(1456, 520, 128, 256))
A = Atlas('woolworth', R, seed=1913); rnd = A.rnd
TE = (226, 220, 204); MED = np.array((104, 156, 136)); ZL = (214, 172, 80); SV = ((1, .9, .7), (.86, .92, 1.0))
K = Kam(A, TE, SV); T = K.T
def stylb(dd, x, w_, h, k=1.08): dd.rectangle((x - w_, 0, x + w_, h), fill=t3(T, k)); dd.line((x + w_, 0, x + w_, h), fill=t3(T, .7), width=2); dd.line((x - w_, 0, x - w_, h), fill=t3(T, 1.15), width=1)
def pano(dd, x0, y0, x1, y1):
    """Пано под прозорците: светлосиньо-зелен фон с готически триъгълни арки (полихромната теракота)."""
    dd.rectangle((x0, y0, x1, y1), fill=t3(T, .86)); n = max(1, round((x1 - x0) / 18))
    for k in range(n): a = x0 + k * (x1 - x0) / n; c = a + (x1 - x0) / n; dd.polygon(arka(a + 2, y0 + 3, c - 2, y1 - 3, True), fill=(150, 170, 176)); dd.line(arka(a + 2, y0 + 3, c - 2, y1 - 3, True), fill=t3(T, 1.1), width=2)
# --- фасадата: 4 оси × 6 етажа (10,4 × 23,4 м), основни пиластри на всяка ос, двойки прозорци, пана
w, h, d, g, dd, dg = K.st('fas', 1.0, 10, 30, 4, .95); fh = h / 6; bw = w / 4
for f in range(6):
    yb = h - f * fh
    for i in range(4):
        x0 = i * bw; [okno(dd, dg, rnd, x0 + a, yb - fh + 8, x0 + c, yb - 30, (240, 236, 224), st=(50, 60, 74), t=2, krila=1, red=1, pal=.42) for a, c in ((12, bw / 2 - 4), (bw / 2 + 4, bw - 12))]
        pano(dd, x0 + 10, yb - 28, x0 + bw - 10, yb - 4)
for i in range(5): stylb(dd, i * bw, 9, h)
for i in range(4): stylb(dd, i * bw + bw / 2, 3, h, 1.04)
patina(A, d, 10, (.9, .98)); K.kr('fas', d, g, (.7, .75))
# --- партер: две етажа витрини под плоски готически арки (4 оси × 10 м)
w, h, d, g, dd, dg = K.st('partr', 1.0, 10, 30, 4, .95); bw = w / 4
for i in range(4):
    x0 = i * bw + 12; x1 = (i + 1) * bw - 12; dd.polygon(arka(x0, 40, x1, h - 18, True), fill=(46, 54, 64)); dg.polygon(arka(x0, 40, x1, h - 18, True), fill=(255, 220, 160)); dd.line((x0, 170, x1, 170), fill=t3(T, 1.1), width=8); dd.line(((x0 + x1) / 2, 90, (x0 + x1) / 2, h - 18), fill=t3(T, 1.05), width=4)
    dd.line(arka(x0, 40, x1, h - 18, True), fill=t3(T, 1.18), width=6)
for i in range(5): stylb(dd, i * bw, 10, h)
dd.rectangle((0, h - 18, w, h), fill=t3(T, .7)); K.kr('partr', d, g, (1.1, .9))
# --- главният портал: висока заострена арка на три етажа, прозорец над вратите, орнамент
w, h, d, g, dd, dg = K.st('portal', 1.0, 10, 30, 4, .95)
relef(d, lambda dr: ([dr.polygon(arka(40 + k * 14, 30 + k * 16, w - 40 - k * 14, h, True), fill=235 - 60 * (k % 2)) for k in range(5)], [dr.rectangle((x - 12, 0, x + 12, h), fill=240) for x in (14, w - 14)]), 3); dd = ImageDraw.Draw(d)
dd.polygon(arka(116, 110, w - 116, h, True), fill=(46, 52, 62)); dg.polygon(arka(116, 110, w - 116, h, True), fill=(255, 214, 150))
[dd.line((x, 200, x, h - 120), fill=t3(T, 1.05), width=5) for x in np.linspace(116, w - 116, 6)[1:-1]]; dd.rectangle((116, h - 120, w - 116, h - 108), fill=t3(T, 1.12))
dd.rectangle((150, h - 104, w - 150, h), fill=(110, 84, 46)); dg.rectangle((150, h - 104, w - 150, h), fill=(200, 150, 80)); [dd.line((x, h - 104, x, h), fill=(70, 52, 30), width=3) for x in np.linspace(150, w - 150, 5)]
K.kr('portal', d, g, (1.3, 1.0))
# --- готическа корона/парапет: ажурни заострени арки с кулички, светят нощем
w, h, d, g, dd, dg = K.st('gotika', 1.04, 10, 30, 4, .95); n = 8; bw = w / n
relef(d, lambda dr: ([dr.polygon(arka(i * bw + 6, 40, (i + 1) * bw - 6, h - 30, True), fill=120) for i in range(n)], [dr.rectangle((i * bw - 4, 0, i * bw + 4, h), fill=245) for i in range(n + 1)], dr.rectangle((0, h - 30, w, h - 20), fill=240)), 3)
dd = ImageDraw.Draw(d)
for i in range(n): dd.polygon(arka(i * bw + 12, 70, (i + 1) * bw - 12, h - 40, True), fill=(70, 74, 80)); dg.polygon(arka(i * bw + 12, 70, (i + 1) * bw - 12, h - 40, True), fill=(160, 180, 230)); dd.line((i * bw + bw / 2, 110, i * bw + bw / 2, h - 40), fill=t3(T, 1.1), width=3)
K.kr('gotika', d, g, (1.3, 1.1))
# --- медният шатър: патина, шевове, златни ребра по ръбовете
w, h, d, g, dd, dg, _ = A.cell('med'); A.shum(d, MED, 26, 64, 7, 4, .9); dd = ImageDraw.Draw(d)
[dd.line((x, 0, x, h), fill=t3(MED, .72), width=2) for x in range(0, w, 22)]; [(dd.rectangle((x - 3, 0, x + 3, h), fill=ZL)) for x in (2, w - 3)]; patina(A, d, 14, (.8, .95)); A.svetni(d, g, (0, 1), (.55, .25), ((.8, 1, .9), (1, .9, .7))); A.put('med', d, g)
w, h, d, g, dd, dg, _ = A.cell('vrah_med'); A.shum(d, MED * 1.05, 20, 40, 6, 4, .9); dd = ImageDraw.Draw(d); [dd.rectangle((0, y, w, y + 6), fill=ZL) for y in range(30, h, 64)]; A.svetni(d, g, (0, 1), (.7, .4), ((.8, 1, .9), (1, .9, .7))); A.put('vrah_med', d, g)
w, h, d, g, dd, dg = K.st('kapandura', 1.06, 10, 30); dd.polygon(arka(40, 30, w - 40, h - 20, True), fill=(52, 60, 72)); dg.polygon(arka(40, 30, w - 40, h - 20, True), fill=(255, 210, 150)); dd.line((w / 2, 70, w / 2, h - 20), fill=t3(T, 1.1), width=4); K.kr('kapandura', d, g, (1.0, 1.0))
w, h, d, g, dd, dg = K.st('kap', 1.08, 32, 64); K.kr('kap', d, g, (.9, .8))
w, h, d, g, dd, dg = K.st('pinakyl', 1.06, 10, 30); [dd.polygon(arka(x + 8, y, x + 56, y + 90, True), fill=t3(T, .72)) for x in (0, 64) for y in range(10, h, 120)]; [dd.rectangle((x - 3, 0, x + 3, h), fill=t3(T, 1.15)) for x in (2, 64, 125)]; K.kr('pinakyl', d, g, (1.2, 1.2))
w, h, d, g, dd, dg, _ = A.cell('zlato', ZL); dg.rectangle((0, 0, w, h), fill=(220, 180, 90)); A.put('zlato', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((110, 110, 108)), 32, 32, 5, 4, .9); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((170, 166, 160)), 56, 56, 5, 3, .8); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
# --- двор (задни фасади към светлия двор): по-скромна бяла тухла, 4 оси × 6 етажа
w, h, d, g, dd, dg = Kam(A, (214, 210, 200), SV).st('dvor', 1.0, 5, 16, 4, .9); fh = h / 6; bw = w / 4
for f in range(6):
    for i in range(4): okno(dd, dg, rnd, i * bw + 18, h - (f + 1) * fh + 16, (i + 1) * bw - 18, h - f * fh - 22, (236, 232, 222), t=2, krila=2, red=1, pal=.35)
A.svetni(d, g, (0, 1), (.25, .2), SV, np.asarray(g).sum(2) < 60, .12); A.put('dvor', d, g)
w, h, d, g, dd, dg = K.st('fener', 1.06, 10, 30); [ (dd.polygon(arka(x + 10, 30, x + 54, h - 30, True), fill=(52, 60, 72)), dg.polygon(arka(x + 10, 30, x + 54, h - 30, True), fill=(255, 220, 160))) for x in range(0, w, 64)]; K.kr('fener', d, g, (1.4, 1.4))
w, h, d, g, dd, dg = K.st('cokal', .9, 32, 96, 4); rustika(d, 32); K.kr('cokal', d, g, (.9, .8))
A.zapishi(); webp('woolworth')
