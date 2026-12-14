# Атлас за НАШИЯ курорт „Camelot Castle“ (по Excalibur, без имена и лога): бели кули със зъбери, камък, конични покриви в червено, синьо и злато, знамена.
#   python3 nash_atlas_excalibur.py
from uni_vegas2 import *
A, rnd, K = vegas2('excalibur', 1990, (236, 232, 222), .5, (244, 240, 232), dict(kamak='e1', zabci='e2', k_cherven='w1', k_sin='w2', k_zlat='z1', vrata='e3', zname='z2', kula_st='e4'), krem=True)
w, h, d, g, dd, dg = K.st('kamak', 1.0, 24, 48, 4); K.kr('kamak', d, g, (.6, .4))
w, h, d, g, dd, dg = K.st('zabci', 1.02, 24, 48, 4); [dd.rectangle((x, 0, x + 40, 90), fill=(40, 44, 60)) for x in range(20, w, 80)]; K.kr('zabci', d, g, (.6, .5))
for n, c in (('k_cherven', (200, 40, 44)), ('k_sin', (40, 70, 170)), ('k_zlat', (220, 176, 60))):
    w, h, d, g, dd, dg, _ = A.cell(n, c); [dd.line((0, y, w, y), fill=t3(c, .75), width=3) for y in range(0, h, 14)]; A.svetni(d, g, (0, 1), (.5, .3)); A.put(n, d, g)
w, h, d, g, dd, dg = K.st('vrata', .95, 24, 48, 4); dd.polygon(arka(w / 2 - 110, 40, w / 2 + 110, h, False), fill=(60, 40, 30)); dg.polygon(arka(w / 2 - 110, 40, w / 2 + 110, h), fill=(255, 190, 110)); [dd.line((x, 140, x, h), fill=(40, 30, 24), width=5) for x in range(int(w / 2 - 100), int(w / 2 + 100), 20)]; K.kr('vrata', d, g, (.7, .4))
ivici(A, 'zname', ((200, 40, 44), (240, 200, 60), (40, 70, 170)), 3, False, .5)
w, h, d, g, dd, dg = K.st('kula_st', 1.0, 24, 48, 4)
for i in range(4): cx = (i + .5) * w / 4; proz(dd, dg, cx - 12, 100, cx + 12, 180, (236, 232, 222), (50, 54, 70), (255, 210, 140), 4)
K.kr('kula_st', d, g, (.6, .4))
A.zapishi(); webp('excalibur')
