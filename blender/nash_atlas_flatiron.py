# Атлас за НАШИЯ Флатайрън (12.12.2026, Ню Йорк, 1902): рустиран варовиков цокъл, бледа теракота с орнаменти по стволa, арки в „капитела“, голям корниз.
#   python3 nash_atlas_flatiron.py      (2048², ~48 px/м; клетка = 2 оси × 2,8 м)
from uni_atlas_ny import *
R = dict(parter=(0, 0, 336, 330), baza=(344, 0, 272, 672), telo=(624, 0, 272, 688), kapitel=(904, 0, 272, 528), atika=(1184, 0, 272, 168), atika2=(1184, 176, 272, 144),
         korniz=(1184, 328, 512, 160), kamyk=(1464, 0, 128, 128), pokriv=(1600, 0, 256, 256), trotoar=(1864, 0, 180, 180), teracota=(1704, 264, 256, 256), vitrina=(0, 344, 336, 120))
A = Atlas('flatiron', R, seed=1902); rnd = A.rnd
KA = (208, 196, 172); TE = (206, 178, 138); RA = (236, 230, 216); SV = ((1, .86, .6), (1, .82, .56))
Kk = Kam(A, KA, SV); Kt = Kam(A, TE, SV)
def spandrel(dd, x0, y0, x1, y1, c):
    dd.rectangle((x0, y0, x1, y1), fill=t3(c, .92)); n = max(2, int((x1 - x0) // 14))
    for k in range(n): x = x0 + (k + .5) * (x1 - x0) / n; dd.ellipse((x - 4, (y0 + y1) / 2 - 4, x + 4, (y0 + y1) / 2 + 4), fill=t3(c, 1.12)); dd.line((x - 6, y1 - 2, x + 6, y1 - 2), fill=t3(c, .7), width=2)
# --- партер (5,6 × 5,5 м): гранитни пилони и витрини (нощем светят силно)
w, h, d, g, dd, dg = Kk.st('parter', .92, 30, 90, 4); rustika(d, 30); dd = ImageDraw.Draw(d); m = lambda v: h - v * 60
for cx in (1.4, 4.2):
    a, c = (cx - 1.05) * 60, (cx + 1.05) * 60; dd.rectangle((a, m(4.6), c, m(.45)), fill=(40, 46, 54)); dg.rectangle((a, m(4.6), c, m(.45)), fill=(255, 214, 150))
    dd.rectangle((a, m(4.6), c, m(3.7)), fill=(60, 70, 82)); dg.rectangle((a, m(4.6), c, m(3.7)), fill=(255, 236, 190)); dd.line((a, m(3.7), c, m(3.7)), fill=(30, 30, 30), width=4); dd.line(((a + c) / 2, m(3.7), (a + c) / 2, m(.45)), fill=(30, 30, 30), width=3)
    [dd.rectangle((a + 10 + k * 28, m(1.3), a + 30 + k * 28, m(.5)), fill=(96, 70, 50)) for k in range(int((c - a - 20) // 28))]
    dd.rectangle((a - 4, m(.45), c + 4, h), fill=t3(KA, .7))
dd.rectangle((0, m(5.5), w, m(4.9)), fill=t3(KA, 1.08)); dd.line((0, m(4.9), w, m(4.9)), fill=t3(KA, .5), width=3); Kk.kr('parter', d, g, (.9, .7))
# --- цокъл, етажи 2–4 (5,6 × 14 м, 48 px/м): дълбока рустика, прозорци с рамки
w, h, d, g, dd, dg = Kk.st('baza', 1.0, 24, 96, 5); rustika(d, 24, sh=.55); dd = ImageDraw.Draw(d); fh = 14 / 3
for f in range(3):
    for cx in (1.4, 4.2): a, c = (cx - .62) * 48, (cx + .62) * 48; y1 = h - (f * fh + .9) * 48; y0 = h - (f * fh + .9 + 2.55) * 48; okno(dd, dg, rnd, a, y0, c, y1, RA, krila=2, red=1, pal=.5); dd.rectangle((a - 8, y1, c + 8, y1 + 8), fill=t3(KA, 1.1))
dd.rectangle((0, 0, w, 14), fill=t3(KA, 1.1)); patina(A, d, 6); Kk.kr('baza', d, g, (.9, .7))
# --- стволът (5,6 × 4 етажа по 3,58 м): теракотени пиластри, орнаментни пана под прозорците
w, h, d, g, dd, dg = Kt.st('telo', 1.0, 12, 36, 5, .93); dd = ImageDraw.Draw(d); fh = 3.58 * 48
for x in (0, w / 2, w): dd.rectangle((x - 9, 0, x + 9, h), fill=t3(TE, 1.07)); dd.line((x + 9, 0, x + 9, h), fill=t3(TE, .72), width=2)
for f in range(4):
    yb = h - f * fh
    for cx in (w / 4, 3 * w / 4):
        a, c = cx - .66 * 48, cx + .66 * 48; okno(dd, dg, rnd, a, yb - fh + 18, c, yb - 46, RA, t=3, krila=2, red=1, pal=.42); spandrel(dd, a - 6, yb - 42, c + 6, yb - 8, TE)
    dd.rectangle((0, yb - 6, w, yb), fill=t3(TE, 1.1))
patina(A, d, 10, (.88, .97)); Kt.kr('telo', d, g, (.55, .6))
# --- „капителът“ (етажи 18–20, 5,6 × 11 м): долу правоъгълни, горе два етажа под обща арка, медальони
w, h, d, g, dd, dg = Kt.st('kapitel', 1.02, 12, 36, 5, .93); dd = ImageDraw.Draw(d); m = lambda v: h - v * 48
for x in (0, w / 2, w): dd.rectangle((x - 12, 0, x + 12, h), fill=t3(TE, 1.08)); dd.line((x + 12, 0, x + 12, h), fill=t3(TE, .7), width=2)
for cx in (w / 4, 3 * w / 4):
    a, c = cx - .66 * 48, cx + .66 * 48; okno(dd, dg, rnd, a, m(3.1), c, m(.7), RA, t=3, krila=2, red=1, pal=.45); spandrel(dd, a - 6, m(.6), c + 6, m(.1), TE)
    dd.polygon(arka(a - 12, m(10.2), c + 12, m(3.7)), fill=t3(TE, 1.12)); dd.polygon(arka(a, m(10.0), c, m(3.8)), fill=(52, 62, 74)); sv = rnd.random() < .5
    if sv: dg.polygon(arka(a, m(10.0), c, m(3.8)), fill=(255, 206, 140))
    dd.rectangle((a, m(6.9), c, m(6.4)), fill=t3(TE, .95)); dd.line((cx, m(9.3), cx, m(3.8)), fill=RA, width=4); dd.line((a, m(5.2), c, m(5.2)), fill=RA, width=3); dd.line((a, m(8.2), c, m(8.2)), fill=RA, width=3)
    dd.ellipse((cx + .9 * 48, m(10.5), cx + .9 * 48 + 34, m(10.5) + 34), fill=t3(TE, 1.15)); dd.ellipse((cx + .9 * 48 + 8, m(10.5) + 8, cx + .9 * 48 + 26, m(10.5) + 26), fill=t3(TE, .8))
dd.rectangle((0, m(3.55), w, m(3.35)), fill=t3(TE, 1.12)); patina(A, d, 8); Kt.kr('kapitel', d, g, (.7, .9))
# --- атиките над корниза
for n, hh, sv in (('atika', 3.5, .4), ('atika2', 3.0, .3)):
    w, h, d, g, dd, dg = Kt.st(n, 1.0, 12, 36, 5, .93); dd = ImageDraw.Draw(d)
    for cx in (w / 4, 3 * w / 4): a, c = cx - .5 * 48, cx + .5 * 48; okno(dd, dg, rnd, a, 30, c, h - 30, RA, t=3, krila=2, red=0, pal=sv)
    [dd.rectangle((x - 8, 0, x + 8, h), fill=t3(TE, 1.06)) for x in (0, w / 2, w)]; dd.rectangle((0, 0, w, 10), fill=t3(TE, 1.12)); Kt.kr(n, d, g, (.6, .8))
# --- корнизът: конзоли, зъбци, яйца (долу→горе в клетката: наклонената долна страна, после челото)
w, h, d, g, dd, dg = Kt.st('korniz', 1.04, 160, 512, 3); dd = ImageDraw.Draw(d)
for x in range(0, w, 40): dd.rectangle((x + 6, 40, x + 24, 104), fill=t3(TE, 1.14)); dd.rectangle((x + 24, 46, x + 30, 104), fill=t3(TE, .62))
[dd.rectangle((x, 108, x + 8, 120), fill=t3(TE, .8)) for x in range(0, w, 14)]; dd.rectangle((0, 0, w, 30), fill=t3(TE, 1.1)); [dd.ellipse((x, 6, x + 12, 24), fill=t3(TE, .85)) for x in range(4, w, 18)]; dd.rectangle((0, 124, w, h), fill=t3(TE, .95))
Kt.kr('korniz', d, g, (.6, 1.0))
w, h, d, g, dd, dg = Kk.st('kamyk', 1.04, 32, 64); Kk.kr('kamyk', d, g, (.7, .6))
w, h, d, g, dd, dg = Kt.st('teracota', 1.02, 12, 36, 5, .93); Kt.kr('teracota', d, g, (.6, .6))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((104, 102, 98)), 32, 32, 5, 4, .9); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((170, 166, 160)), 90, 90, 5, 3, .8); dd = ImageDraw.Draw(d); dd.line((90, 0, 90, h), fill=(130, 126, 120), width=2); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('vitrina', (40, 46, 54)); dg.rectangle((0, 0, w, h), fill=(255, 214, 150)); [dd.line((x, 0, x, h), fill=(20, 20, 20), width=4) for x in range(0, w, 56)]; A.put('vitrina', d, g)
A.zapishi(); webp('flatiron')
