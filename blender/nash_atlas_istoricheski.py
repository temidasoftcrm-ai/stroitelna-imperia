# Атлас за НАШИЯ Исторически музей (11.12.2026, Москва): тъмночервена тухла с бели каменни рамки и кокошници, сребристо-бели шатри на кулите. python3 nash_atlas_istoricheski.py
from uni_atlas3 import *
R = dict(fas=(0, 0, 640, 512), kula=(648, 0, 256, 768), portal=(912, 0, 512, 512), shatyr=(1432, 0, 256, 256), tuhla=(1432, 264, 256, 256), kap=(1696, 0, 128, 128), zlato=(1696, 136, 64, 64), kaldaram=(0, 520, 256, 256), pokriv=(264, 520, 256, 256), fener=(1768, 136, 64, 64))
A = Atlas('istoricheski', R, seed=1883); rnd = A.rnd; K = Kam(A, (150, 50, 40), ((1, .86, .66), (1, .9, .74))); T = K.T; W_ = (232, 226, 214); SV = (255, 206, 130)
def koko(dd, x0, y0, x1): dd.polygon(arka(x0, y0, x1, y0 + (x1 - x0) * .7, ostra=True), fill=W_)
w, h, d, g, dd, dg = K.st('fas', 1.0, 10, 24, 6, .9)       # 4 оси × 2 етажа: прозорци с бели рамки и кокошници, бели пояси
for i in range(4):
    cx = (i + .5) * w / 4; [ (koko(dd, cx - 44, y - 50, cx + 44), proz(dd, dg, cx - 26, y, cx + 26, y + 130, W_, sv=SV, t=8, pr=1, red=1)) for y in (90, 330)]
[dd.rectangle((0, y, w, y + 12), fill=W_) for y in (0, 250, h - 14)]; [dd.rectangle((x - 8, 0, x + 8, h), fill=W_) for x in (0, w)]; K.kr('fas', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('kula', 1.0, 10, 24, 6, .9); [(koko(dd, w / 2 - 40, y - 46, w / 2 + 40), proz(dd, dg, w / 2 - 22, y, w / 2 + 22, y + 120, W_, sv=SV, t=7, ostra=y > 400)) for y in (100, 330, 560)]; [dd.rectangle((0, y, w, y + 12), fill=W_) for y in (0, 260, 500)]; [dd.rectangle((x - 10, 0, x + 10, h), fill=W_) for x in (0, w)]; K.kr('kula', d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('portal', 1.0, 10, 24, 6, .9); cx = w / 2; dd.polygon(arka(cx - 120, 160, cx + 120, h), fill=W_); dd.polygon(arka(cx - 90, 190, cx + 90, h), fill=(60, 44, 38)); dg.polygon(arka(cx - 90, 190, cx + 90, h), fill=(200, 140, 80)); [koko(dd, x - 50, 40, x + 50) for x in (cx - 140, cx, cx + 140)]; K.kr('portal', d, g, (1.0, .8))
w, h, d, g, dd, dg, _ = A.cell('shatyr', (196, 200, 204)); [dd.polygon([(x, y + 14), (x + 14, y), (x + 28, y + 14), (x + 14, y + 28)], fill=(150, 156, 162)) for x in range(0, w, 28) for y in range(0, h, 28)]; [dd.line((x, 0, x, h), fill=(236, 236, 236), width=4) for x in (0, w - 1)]; A.svetni(d, g, (0, 1), (.5, .4)); A.put('shatyr', d, g)
w, h, d, g, dd, dg = K.st('tuhla', 1.0, 10, 24, 6, .9); K.kr('tuhla', d, g, (.7, .5))
w, h, d, g, dd, dg, _ = A.cell('kap', W_); A.svetni(d, g, (0, 1), (.8, .7)); A.put('kap', d, g)
w, h, d, g, dd, dg, _ = A.cell('zlato', (214, 172, 74)); dg.rectangle((0, 0, w, h), fill=(170, 130, 60)); A.put('zlato', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); A.put('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('kaldaram'); A.shum(d, np.array((96, 92, 92)), 10, 14, 10, 6, .7); A.svetni(d, g, (0, 1), (.15, .15)); A.put('kaldaram', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((110, 116, 120)), 32, 32, 4, 3, .9); A.put('pokriv', d, g)
A.zapishi(); webp('istoricheski')
