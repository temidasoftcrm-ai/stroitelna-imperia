# Атлас за НАШИЯ ГУМ (11.12.2026, Москва): светла каменна фасада в руски стил (арки, рамки, пиластри), централният портал, шатрите на кулите, стъклените сводове. python3 nash_atlas_gum.py
from uni_atlas3 import *
R = dict(fas=(0, 0, 640, 640), centar=(648, 0, 512, 768), kula=(1168, 0, 256, 512), shatyr=(1432, 0, 256, 256), stuklo=(1432, 264, 256, 256), pokriv=(1168, 520, 256, 256), kap=(1696, 0, 128, 128), zlato=(1696, 136, 64, 64), plocha=(0, 648, 256, 256), kaldaram=(264, 648, 256, 256), fener=(1768, 136, 64, 64))
A = Atlas('gum', R, seed=1893); rnd = A.rnd; K = Kam(A, (214, 206, 190), ((1, .9, .72), (1, .92, .8))); T = K.T; SV = (255, 212, 140)
def ramka(dd, x0, y0, x1, y1): dd.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 6), fill=t3(T, 1.1)); dd.polygon([(x0 - 14, y0 - 10), ((x0 + x1) / 2, y0 - 36), (x1 + 14, y0 - 10)], fill=t3(T, 1.12))
w, h, d, g, dd, dg = K.st('fas', 1.0, 20, 48, 5, .92)       # 4 оси × 3 етажа: долу витрини с арки, горе прозорци с рамки и фронтончета
for i in range(4):
    cx = (i + .5) * w / 4; proz(dd, dg, cx - 50, 450, cx + 50, 620, T, sv=SV, t=10, pr=2, red=1); ramka(dd, cx - 34, 250, cx + 34, 380); proz(dd, dg, cx - 34, 250, cx + 34, 380, T, sv=SV, t=0, pr=1, red=1); proz(dd, dg, cx - 26, 70, cx + 26, 170, T, sv=SV, t=6, pr=1)
    [dd.rectangle((x - 9, 0, x + 9, h), fill=t3(T, 1.06)) for x in (i * w / 4,)]
[dd.rectangle((0, y, w, y + 14), fill=t3(T, 1.12)) for y in (210, 420)]; dd.rectangle((0, 0, w, 22), fill=t3(T, 1.14)); K.kr('fas', d, g, (.9, .75))
w, h, d, g, dd, dg = K.st('centar', 1.02, 20, 48, 5, .92); cx = w / 2      # централният портал: голяма арка, двойни колонки, кокошник
dd.polygon(arka(cx - 150, 120, cx + 150, h), fill=t3(T, 1.12)); dd.polygon(arka(cx - 120, 150, cx + 120, h), fill=(70, 74, 82)); dg.polygon(arka(cx - 120, 150, cx + 120, h), fill=SV); [dd.line((cx + o, 300, cx + o, h), fill=t3(T, 1.06), width=10) for o in (-60, 0, 60)]; dd.rectangle((cx - 120, 520, cx + 120, 540), fill=t3(T, 1.1))
[proz(dd, dg, x - 30, 200, x + 30, 380, T, sv=SV, t=8, pr=1) for x in (60, w - 60)]; [proz(dd, dg, x - 30, 520, x + 30, 680, T, sv=SV, t=8, pr=1) for x in (60, w - 60)]; K.kr('centar', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('kula', 1.04, 20, 48, 5, .92); [proz(dd, dg, w / 2 - 30, y, w / 2 + 30, y + 120, T, sv=SV, t=8, pr=1) for y in (60, 300)]; [dd.rectangle((x - 10, 0, x + 10, h), fill=t3(T, 1.08)) for x in (0, w)]; K.kr('kula', d, g, (1.1, .9))
w, h, d, g, dd, dg, _ = A.cell('shatyr', (96, 126, 112)); [dd.line((0, y, w, y), fill=(74, 100, 88), width=3) for y in range(0, h, 14)]; [dd.line((x, 0, x, h), fill=(210, 200, 180), width=4) for x in (0, w - 1)]; A.svetni(d, g, (0, 1), (.35, .3)); A.put('shatyr', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (150, 172, 186)); [dd.line((x, 0, x, h), fill=(90, 100, 110), width=3) for x in range(0, w, 16)]; [dd.line((0, y, w, y), fill=(90, 100, 110), width=3) for y in range(0, h, 32)]; dg.rectangle((0, 0, w, h), fill=(180, 160, 110)); A.put('stuklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((120, 126, 128)), 32, 32, 4, 3, .9); A.put('pokriv', d, g)
w, h, d, g, dd, dg = K.st('kap', 1.1, 20, 48, 5, .92); K.kr('kap', d, g, (.8, .7))
w, h, d, g, dd, dg, _ = A.cell('zlato', (214, 172, 74)); dg.rectangle((0, 0, w, h), fill=(170, 130, 60)); A.put('zlato', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); A.put('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((170, 164, 156)), 32, 32, 4, 3, .9); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('kaldaram'); A.shum(d, np.array((96, 92, 92)), 10, 14, 10, 6, .7); A.svetni(d, g, (0, 1), (.15, .15)); A.put('kaldaram', d, g)
A.zapishi(); webp('gum')
