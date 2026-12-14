# Атлас за НАШАТА пожарна Hook & Ladder 8 (12.12.2026, Ню Йорк, Трайбека): рустиран гранитен партер с голямата червена порта, тухла с варовикови рамки, метален корниз.
#   python3 nash_atlas_pozharna_ny.py      (1024²: лицето 64/56 px/м, страните 40 px/м)
from uni_atlas_ny import *
R = dict(partr_lice=(0, 0, 512, 384), gore_lice=(520, 0, 448, 576), partr_strana=(0, 392, 120, 240), partr_vrata=(124, 392, 116, 240), gore_strana=(248, 392, 240, 408), zid=(0, 640, 240, 240),
         korniz=(520, 584, 384, 96), kamyk=(912, 584, 104, 104), pokriv=(520, 688, 128, 128), trotoar=(656, 688, 128, 128), balkon=(520, 824, 384, 72), cherveno=(792, 688, 96, 96), lampa=(896, 696, 64, 64))
A = Atlas('pozharna_ny', R, size=1024, seed=1903); rnd = A.rnd
GR = (170, 162, 152); TU = (148, 66, 50); KA = (222, 214, 196); RED = (178, 32, 30); SV = ((1, .86, .6), (1, .84, .58))
Kg = Kam(A, GR, SV); Kt = Kam(A, TU, SV); Kk = Kam(A, KA, SV)
def vrata(dd, dg, x0, y0, x1, y1, redove=4, kol=4):
    """Червена секционна порта: пана, горният ред — стъкла (светят нощем)."""
    dd.rectangle((x0, y0, x1, y1), fill=RED); hh = (y1 - y0) / redove; ww = (x1 - x0) / kol
    for i in range(redove):
        for j in range(kol):
            a, b, c, e = x0 + j * ww + 5, y0 + i * hh + 5, x0 + (j + 1) * ww - 5, y0 + (i + 1) * hh - 5
            if i == 0: dd.rectangle((a, b, c, e), fill=(48, 56, 66)); dg.rectangle((a, b, c, e), fill=(255, 200, 130))
            else: dd.rectangle((a, b, c, e), fill=t3(RED, .82)); dd.line((a, b, c, b), fill=t3(RED, 1.25), width=2); dd.line((a, b, a, e), fill=t3(RED, 1.2), width=2)
        dd.line((x0, y0 + (i + 1) * hh, x1, y0 + (i + 1) * hh), fill=t3(RED, .5), width=3)
    dd.rectangle((x0, y0, x1, y1), outline=t3(RED, .45), width=4)
def lampa_d(dd, dg, x, y, s):
    dd.rectangle((x - s * .5, y - s * 1.2, x + s * .5, y), fill=(250, 236, 190)); dd.rectangle((x - s * .6, y - s * 1.4, x + s * .6, y - s * 1.2), fill=(40, 40, 40)); dd.rectangle((x - s * .4, y, x + s * .4, y + s * .3), fill=(40, 40, 40))
    dg.ellipse((x - s * 1.6, y - s * 2.2, x + s * 1.6, y + s * 1), fill=(150, 110, 60)); dg.rectangle((x - s * .5, y - s * 1.2, x + s * .5, y), fill=(255, 230, 170))
def ram_kam(dd, x0, y0, x1, y1, t, klyuch=True):
    dd.rectangle((x0 - t, y0 - t, x1 + t, y1), fill=t3(KA, 1.02)); dd.line((x0 - t, y0 - t, x1 + t, y0 - t), fill=t3(KA, 1.15), width=2)
    if klyuch: cx = (x0 + x1) / 2; dd.polygon([(cx - t * .9, y0 - t * 1.6), (cx + t * .9, y0 - t * 1.6), (cx + t * .6, y0 + t * .2), (cx - t * .6, y0 + t * .2)], fill=t3(KA, 1.1))
# --- партерът на лицето (8 × 6 м, 64 px/м): рустика, голямата порта, табелата, фенери
w, h, d, g, dd, dg = Kg.st('partr_lice', 1.0, 32, 96, 4); rustika(d, 32, vert=96); dd = ImageDraw.Draw(d); m = lambda v: h - v * 64
x0, x1 = 1.6 * 64, 6.4 * 64; ram_kam(dd, x0, m(4.75), x1, h, 22); dd.rectangle((x0, m(4.75), x1, h), fill=(40, 34, 32)); vrata(dd, dg, x0 + 8, m(4.62), x1 - 8, h, 4, 5)
dd.rectangle((x0 - 30, m(5.75), x1 + 30, m(5.0)), fill=t3(KA, 1.04)); dd.rectangle((x0 - 30, m(5.75), x1 + 30, m(5.0)), outline=t3(KA, .7), width=3); nadpis(d, 'HOOK & LADDER 8', (x0 - 10, m(5.68), x1 + 10, m(5.08)), (70, 62, 54))
dd = ImageDraw.Draw(d); [lampa_d(dd, dg, x, m(3.4), 12) for x in (.8 * 64, 7.2 * 64)]; dd.rectangle((0, m(.35), w, h), fill=t3(GR, .78))
Kg.kr('partr_lice', d, g, (.9, .6))
# --- горните етажи на лицето (8 × 10.2 м от y = 6.6, 56 px/м): тухла, варовикови ъгли, прозорци с ключове, пояси, фриз
w, h, d, g, dd, dg = Kt.st('gore_lice', 1.0, 4, 14, 6, .86); m = lambda v: h - (v - 6.6) * 56
for x in (0, w - 22):
    for k, y in enumerate(range(0, h, 22)): dd.rectangle((x - (6 if k % 2 and x else 0), y, x + 22 + (6 if k % 2 and not x else 0), y + 19), fill=t3(KA, rnd.uniform(.96, 1.04)))
for y0, y1 in ((10.45, 10.75), (13.7, 13.95)): dd.rectangle((0, m(y1), w, m(y0)), fill=t3(KA, 1.02)); dd.line((0, m(y0), w, m(y0)), fill=t3(KA, .55), width=2)
dd.rectangle((0, m(16.8), w, m(16.0)), fill=t3(KA, .98)); [dd.rectangle((x, m(16.35), x + 8, m(16.1)), fill=t3(KA, .7)) for x in range(4, w, 16)]
for (s0, s1, kr, rd) in ((7.4, 10.1, 2, 2), (10.95, 13.2, 2, 2), (14.15, 15.75, 2, 1)):
    for cx in (1.75, 4.0, 6.25):
        a, c = cx * 56 - .62 * 56, cx * 56 + .62 * 56; ram_kam(dd, a, m(s1), c, m(s0), 10); okno(dd, dg, rnd, a, m(s1), c, m(s0), KA, krila=kr, red=rd, pal=.55)
        dd.rectangle((a - 14, m(s0) - 2, c + 14, m(s0) + 8), fill=t3(KA, 1.06))
patina(A, d, 6); Kt.kr('gore_lice', d, g, (.55, .45))
# --- страната към Varick: партер (1 ос 3 × 6 м, 40 px/м) — прозорец с решетка; отделна ос с врата
for n in ('partr_strana', 'partr_vrata'):
    w, h, d, g, dd, dg = Kg.st(n, 1.0, 20, 60, 4); rustika(d, 20, vert=60); dd = ImageDraw.Draw(d); m = lambda v: h - v * 40; a, c = .9 * 40, 2.1 * 40
    if n == 'partr_strana': ram_kam(dd, a, m(3.6), c, m(1.1), 12); okno(dd, dg, rnd, a, m(3.6), c, m(1.1), KA, krila=2, red=2, pal=.7); [dd.line((x, m(3.6), x, m(1.1)), fill=(30, 30, 30), width=2) for x in np.arange(a + 6, c, 10)]
    else:
        a, c = .95 * 40, 2.05 * 40; ram_kam(dd, a, m(2.5), c, h, 12); dd.rectangle((a, m(2.5), c, h), fill=RED); dd.rectangle((a + 6, m(2.4), c - 6, m(1.7)), fill=(48, 56, 66)); dg.rectangle((a + 6, m(2.4), c - 6, m(1.7)), fill=(255, 200, 130)); dd.rectangle((a, m(2.5), c, h), outline=t3(RED, .5), width=3)
        lampa_d(dd, dg, .5 * 40, m(2.6), 8)
    dd = ImageDraw.Draw(d); dd.rectangle((0, m(.3), w, h), fill=t3(GR, .78)); Kg.kr(n, d, g, (.85, .55))
# --- страната: горе (2 оси × 10.2 м)
w, h, d, g, dd, dg = Kt.st('gore_strana', 1.0, 3, 10, 6, .86); m = lambda v: h - (v - 6.6) * 40
for y0, y1 in ((10.45, 10.75), (13.7, 13.95)): dd.rectangle((0, m(y1), w, m(y0)), fill=t3(KA, 1.02))
dd.rectangle((0, m(16.8), w, m(16.0)), fill=t3(KA, .98))
for (s0, s1, rd) in ((7.4, 10.1, 2), (10.95, 13.2, 2), (14.15, 15.75, 1)):
    for cx in (1.5, 4.5): a, c = (cx - .55) * 40, (cx + .55) * 40; ram_kam(dd, a, m(s1), c, m(s0), 7); okno(dd, dg, rnd, a, m(s1), c, m(s0), KA, t=3, krila=2, red=rd, pal=.5)
patina(A, d, 4); Kt.kr('gore_strana', d, g, (.5, .4))
# --- гладка тухла (калкан/двор), корниз, камък, покрив, тротоар, балкон
w, h, d, g, dd, dg = Kt.st('zid', .94, 4, 12, 7, .85); patina(A, d, 8, (.8, .95)); Kt.kr('zid', d, g, (.3, .25))
w, h, d, g, dd, dg, _ = A.cell('korniz', (200, 194, 180)); A.shum(d, np.array((200, 194, 180)), 96, 96, 3, 2, 1); dd = ImageDraw.Draw(d)
dd.rectangle((0, 0, w, 14), fill=(216, 210, 196)); dd.rectangle((0, 14, w, 18), fill=(120, 114, 104)); [ (dd.rectangle((x, 24, x + 14, 70), fill=(222, 216, 202)), dd.rectangle((x + 14, 28, x + 18, 70), fill=(110, 104, 96))) for x in range(6, w, 32)]
[dd.rectangle((x, 78, x + 7, 88), fill=(150, 144, 132)) for x in range(2, w, 12)]; dd.rectangle((0, 88, w, h), fill=(186, 180, 166)); A.svetni(d, g, (0, 1), (.6, .5), SV); A.put('korniz', d, g)
w, h, d, g, dd, dg = Kk.st('kamyk', 1.0, 26, 52); Kk.kr('kamyk', d, g, (.6, .5))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((92, 90, 88)), 32, 32, 5, 4, .9); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((168, 164, 158)), 64, 64, 5, 3, .8); dd = ImageDraw.Draw(d); dd.line((64, 0, 64, h), fill=(130, 126, 120), width=2); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg = Kk.st('balkon', 1.0, 72, 200); dd.rectangle((0, 0, w, 10), fill=t3(KA, 1.12)); dd.rectangle((0, h - 10, w, h), fill=t3(KA, .9)); [dd.ellipse((x + 6, 14, x + 20, h - 12), fill=(70, 66, 62)) for x in range(0, w, 26)]; Kk.kr('balkon', d, g, (.7, .6))
w, h, d, g, dd, dg, _ = A.cell('cherveno', RED); A.shum(d, np.array(RED), 96, 96, 3, 2, 1); A.put('cherveno', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampa', (250, 236, 190)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); A.put('lampa', d, g)
A.zapishi(); webp('pozharna_ny')
