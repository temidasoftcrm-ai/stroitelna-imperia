# Атлас за НАШАТА кула Галата (11.12.2026): каменна зидария, тесни прозорци, горната галерия с арки, оловният конус. python3 nash_atlas_galata.py
from uni_atlas3 import *
R = dict(zid=(0, 0, 512, 768), galeria=(520, 0, 512, 256), arki=(520, 264, 512, 256), konus=(1040, 0, 256, 256), kam=(1040, 264, 256, 256), plocha=(1304, 0, 256, 256), kashta=(0, 776, 512, 256), keremida=(520, 528, 256, 192), zlato=(1304, 264, 64, 64), treva=(1376, 264, 128, 128), dyrvo=(1512, 264, 128, 128), stvol=(1648, 264, 64, 64), kashta2=(784, 528, 512, 256))
A = Atlas('galata', R, seed=1348); rnd = A.rnd; K = Kam(A, (176, 160, 136), ((1, .88, .66), (1, .9, .72))); T = K.T; SV = (255, 206, 130)
w, h, d, g, dd, dg = K.st('zid', 1.0, 24, 48, 9, .86)          # 1/4 от обиколката × 30 м: тесни прозорци на редове
for y, sz in ((90, 1.0), (300, 1.1), (520, 1.0), (690, .9)):
    for x in (w / 4, 3 * w / 4): proz(dd, dg, x - 10 * sz, y, x + 10 * sz, y + 60 * sz, T, sv=SV if y < 650 else None, t=6)
patina(A, d, 30); K.kr('zid', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('galeria', 1.06, 24, 48, 6, .9)
for i in range(4): cx = (i + .5) * w / 4; proz(dd, dg, cx - 34, 50, cx + 34, h - 30, T, sv=SV, t=8, pr=1)
dd.rectangle((0, 0, w, 20), fill=t3(T, 1.12)); dd.rectangle((0, h - 24, w, h), fill=t3(T, 1.1)); K.kr('galeria', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('arki', 1.04, 24, 48, 6, .9); [(dd.polygon(arka(x - 20, 40, x + 20, h - 40), fill=t3(T, 1.12)), dd.polygon(arka(x - 14, 46, x + 14, h - 40), fill=(52, 44, 38)), dg.polygon(arka(x - 14, 46, x + 14, h - 40), fill=t3(SV, .7))) for x in np.arange(32, w, 64)]; K.kr('arki', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('kam', 1.0, 24, 48, 6, .9); K.kr('kam', d, g, (.6, .5))
w, h, d, g, dd, dg, _ = A.cell('konus', (96, 104, 108)); [dd.line((x, 0, x, h), fill=(78, 86, 90), width=3) for x in range(0, w, 16)]; [dd.line((0, y, w, y), fill=(110, 118, 122), width=2) for y in range(0, h, 24)]; A.put('konus', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((150, 142, 132)), 14, 20, 8, 5, .8); A.svetni(d, g, (0, 1), (.15, .15)); A.put('plocha', d, g)
for n, base in (('kashta', (210, 186, 150)), ('kashta2', (196, 160, 132))):
    w, h, d, g, dd, dg, _ = A.cell(n, base); A.shum(d, np.array(base), 64, 64, 4, 3, .98); dd = ImageDraw.Draw(d)
    for f in range(3):
        for i in range(6): x = (i + .5) * w / 6; y = 30 + f * 76; dd.rectangle((x - 14, y, x + 14, y + 46), fill=(70, 62, 56)); dd.rectangle((x - 17, y - 3, x + 17, y), fill=(236, 230, 220)); rnd.random() < .55 and dg.rectangle((x - 14, y, x + 14, y + 46), fill=t3(SV, rnd.uniform(.5, .9)))
    dd.rectangle((0, 0, w, 10), fill=(236, 230, 220)); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('keremida', (176, 92, 62)); [dd.line((0, y, w, y), fill=(130, 64, 42), width=4) for y in range(0, h, 14)]; A.put('keremida', d, g)
w, h, d, g, dd, dg, _ = A.cell('zlato', (206, 168, 76)); dg.rectangle((0, 0, w, h), fill=(170, 130, 60)); A.put('zlato', d, g)
for n, c in (('treva', (88, 130, 58)), ('dyrvo', (60, 102, 48)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('galata')
