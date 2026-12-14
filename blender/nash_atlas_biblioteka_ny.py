# Атлас за НАШАТА Нюйоркска обществена библиотека (12.12.2026, част 9): бозарт, бял мрамор; крилата — рустика долу, високи арки горе между пиластри;
#   крайните павилиони с голям арков прозорец; таванът (атиката) с панели без надписи; лъвове от по-тъмен мрамор; фонтаните в ниши. python3 nash_atlas_biblioteka_ny.py
from uni_atlas3 import *
R = dict(krilo=(0, 0, 768, 640), rust=(776, 0, 512, 256), zid=(776, 264, 512, 384), svod=(1296, 0, 128, 128), vrata=(1296, 136, 256, 320), kolona=(1560, 0, 128, 512), kap=(1696, 0, 128, 128),
         friz=(0, 648, 768, 128), balust=(776, 656, 512, 64), atika=(0, 784, 768, 192), korniz=(776, 728, 512, 96), statuya=(1832, 0, 64, 64), lav=(1832, 136, 128, 128), stap=(1296, 464, 256, 256),
         ploch=(1560, 520, 256, 256), trotoar=(1824, 520, 216, 216), asfalt=(1296, 728, 256, 256), pokriv=(1560, 784, 256, 256), dyrvo=(1824, 752, 128, 128), stvol=(1960, 752, 64, 64),
         nisha=(0, 984, 256, 384), voda=(264, 984, 128, 128), zala=(400, 984, 768, 192), pavil=(1176, 1048, 512, 640), oberl=(400, 1184, 256, 256))
A = Atlas('biblioteka_ny', R, seed=1911); rnd = A.rnd
LZ = ((1, .82, .58), (1, .9, .74))                                    # топла прожекторна светлина отдолу
class Kam2(Kam):
    def kr(s, n, d, g, sila=(.7, .45)): super().kr(n, d, g, (sila[0] * .55, sila[1] * .55))
K = Kam2(A, (226, 222, 212), LZ); T = K.T                               # бял върмонтски мрамор
ST = (48, 56, 66); SV = (255, 212, 146); BR = (98, 80, 52)
def pilastar(dd, x, ya, yb, r):
    for k in range(-r, r + 1): dd.line((x + k, ya, x + k, yb), fill=t3(T, 1.1 - .2 * (k / r) ** 2 + (.04 if k < 0 else -.05)))
    dd.rectangle((x - r - 4, ya - 12, x + r + 4, ya), fill=t3(T, 1.14)); dd.rectangle((x - r - 3, yb - 8, x + r + 3, yb), fill=t3(T, 1.08))
# крило: 4 оси × 6 м, 0–20 м; рустика до 8 м с правоъгълни прозорци, горе високи арки между пиластри
w, h, d, g, dd, dg = K.st('krilo', 1.0, 16, 48, 4, .95); s = h / 20; py = lambda m: h - m * s; bw = w / 4
for y in np.arange(py(8), h, 16): dd.line((0, y, w, y), fill=t3(T, .78), width=2)
dd.rectangle((0, py(8.3), w, py(7.8)), fill=t3(T, 1.14)); dd.line((0, py(7.8), w, py(7.8)), fill=t3(T, .7), width=2)
for i in range(4):
    cx = (i + .5) * bw; dd.rectangle((cx - 30, py(6.2), cx + 30, py(2.2)), fill=t3(T, 1.12)); dd.rectangle((cx - 22, py(6.0), cx + 22, py(2.4)), fill=ST); rnd.random() < .45 and dg.rectangle((cx - 22, py(6.0), cx + 22, py(2.4)), fill=t3(SV, .8))
    dd.line((cx, py(6.0), cx, py(2.4)), fill=t3(T, .9), width=3); dd.rectangle((cx - 34, py(6.6), cx + 34, py(6.2)), fill=t3(T, 1.16))
    dd.rectangle((cx - 52, py(18.2), cx + 52, py(9.0)), fill=t3(T, .9)); proz(dd, dg, cx - 38, py(17.4), cx + 38, py(9.6), T, ST, SV if rnd.random() < .6 else None, 7, pr=2, red=4)
    dd.rectangle((cx - 46, py(9.6), cx + 46, py(9.0)), fill=t3(T, 1.14))
for i in range(5): pilastar(dd, i * bw, py(18.8), py(8.3), 13)
dd.rectangle((0, 0, w, py(18.8)), fill=t3(T, 1.06)); dd.line((0, py(18.8), w, py(18.8)), fill=t3(T, .72), width=3)
patina(A, d, 10, (.92, .98)); K.kr('krilo', d, g, (1.2, .7))
# крайният павилион: висок арков прозорец с балкон между двойни пиластри (колоните са в геометрията)
w, h, d, g, dd, dg = K.st('pavil', 1.0, 16, 48, 4, .95); s = h / 21; py = lambda m: h - m * s
for y in np.arange(py(8), h, 16): dd.line((0, y, w, y), fill=t3(T, .78), width=2)
dd.rectangle((0, py(8.3), w, py(7.8)), fill=t3(T, 1.14)); dd.rectangle((w / 2 - 70, py(6.4), w / 2 + 70, py(1.8)), fill=t3(T, 1.12)); dd.rectangle((w / 2 - 58, py(6.0), w / 2 + 58, py(2.2)), fill=ST); dg.rectangle((w / 2 - 58, py(6.0), w / 2 + 58, py(2.2)), fill=t3(SV, .7))
dd.rectangle((w / 2 - 110, py(19.4), w / 2 + 110, py(9.0)), fill=t3(T, .88)); proz(dd, dg, w / 2 - 84, py(18.6), w / 2 + 84, py(9.8), T, ST, SV, 9, pr=3, red=5)
dd.rectangle((w / 2 - 96, py(10.0), w / 2 + 96, py(9.2)), fill=t3(T, 1.16)); [dd.rectangle((x, py(9.2) + 2, x + 6, py(8.4)), fill=t3(T, .9)) for x in range(int(w / 2 - 92), int(w / 2 + 92), 14)]
relef(d, lambda dr: (dr.ellipse((w / 2 - 24, py(20.6), w / 2 + 24, py(19.0)), fill=220), dr.rectangle((w / 2 - 70, py(20.4), w / 2 + 70, py(20.0)), fill=180)))
dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, py(20.0)), fill=t3(T, 1.05)); K.kr('pavil', d, g, (1.3, .75))
w, h, d, g, dd, dg = K.st('rust', .98, 21, 64, 4, .74); K.kr('rust', d, g, (1.2, 1.0))
w, h, d, g, dd, dg = K.st('zid', 1.02, 18, 56, 4, .9); K.kr('zid', d, g, (1.2, .8))
w, h, d, g, dd, dg = K.st('svod', .9, 32, 32, 2, .9); [dd.rectangle((x + 4, y + 4, x + 28, y + 28), outline=t3(T, .7), width=2) for x in range(0, w, 32) for y in range(0, h, 32)]; dg.rectangle((0, 0, w, h), fill=(150, 104, 58)); A.put('svod', d, g)
# входовете в арките: бронзови врати с остъклен фрамуг
w, h, d, g, dd, dg, _ = A.cell('vrata', (40, 44, 50)); dd.rectangle((14, h * .42, w - 14, h), fill=BR); [dd.rectangle((x, h * .48, x + 44, h - 10), outline=t3(BR, 1.3), width=3) for x in (30, 82, 134, 186)]
for x in range(18, w - 14, 28): dd.line((x, 0, x, h * .4), fill=t3(BR, 1.1), width=4)
dd.rectangle((0, h * .4, w, h * .43), fill=t3(BR, 1.2)); dg.rectangle((0, 0, w, h * .4), fill=SV); dg.rectangle((14, h * .42, w - 14, h), fill=(190, 140, 70)); A.put('vrata', d, g)
w, h, d, g, dd, dg = K.st('kolona', 1.06, 512, 512, 2, 1.0); kaneli(d, T, 6, .3); K.kr('kolona', d, g, (1.4, .9))
w, h, d, g, dd, dg = K.st('kap', 1.06, 128, 128, 2, 1.0); K.kr('kap', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('friz', 1.04, 128, 256, 2, 1.0)
relef(d, lambda dr: (dr.rectangle((0, h - 34, w, h - 26), fill=200), dr.rectangle((0, h - 62, w, h - 54), fill=190), dr.rectangle((0, 0, w, 28), fill=240), [dr.rectangle((x, 30, x + 12, 46), fill=230) for x in range(0, w, 24)], [dr.ellipse((x + 40, 58, x + 64, 82), fill=215) for x in range(0, w, 128)]), 2.6)
K.kr('friz', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('korniz', 1.08, 96, 128, 2, 1.0); relef(d, lambda dr: (dr.rectangle((0, 0, w, 20), fill=240), [dr.rectangle((x, 26, x + 10, 44), fill=225) for x in range(0, w, 20)], dr.rectangle((0, 60, w, 68), fill=200)), 2.6); K.kr('korniz', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('balust', 1.06, 64, 128, 2, 1.0); dd.rectangle((0, 0, w, 10), fill=t3(T, 1.14)); dd.rectangle((0, h - 8, w, h), fill=t3(T, 1.1))
for x in range(0, w, 16): dd.ellipse((x + 4, 18, x + 12, 34), fill=t3(T, 1.06)); dd.rectangle((x + 6, 30, x + 10, h - 10), fill=t3(T, 1.0)); dd.line((x + 13, 12, x + 13, h - 8), fill=(110, 108, 102), width=3)
K.kr('balust', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('atika', 1.04, 32, 96, 3, .95)       # панели с венци, без надписи
relef(d, lambda dr: [(dr.rectangle((x + 14, 30, x + 178, h - 30), fill=120), dr.ellipse((x + 76, h / 2 - 20, x + 116, h / 2 + 20), outline=230, width=7)) for x in range(0, w, 192)], 3.0); K.kr('atika', d, g, (1.25, 1.1))
w, h, d, g, dd, dg, _ = A.cell('statuya', (214, 208, 196)); dg.rectangle((0, 0, w, h), fill=(170, 140, 100)); A.put('statuya', d, g)
w, h, d, g, dd, dg = Kam2(A, (204, 196, 180), LZ).st('lav', 1.0, 128, 128, 5, 1.0); dg.rectangle((0, 0, w, h), fill=(150, 120, 84)); A.put('lav', d, g)
w, h, d, g, dd, dg = K.st('stap', .96, 256, 256, 2, 1.0); [dd.rectangle((0, y, w, y + 5), fill=t3(T, .66)) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.4, .4), LZ); A.put('stap', d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((200, 196, 186)), 32, 32, 4, 3, .88); A.svetni(d, g, (0, 1), (.25, .25), LZ); A.put('ploch', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((172, 168, 160)), 27, 27, 4, 3, .86); A.svetni(d, g, (0, 1), (.15, .15), LZ); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((60, 62, 66)), 8, 8, 3, 5, 1.0); A.svetni(d, g, (0, 1), (.08, .08), LZ); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((128, 130, 132)), 32, 64, 4, 3, .9); [dd.line((x, 0, x, h), fill=(110, 112, 114), width=2) for x in range(0, w, 32)]; A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyrvo'); A.shum(d, np.array((62, 100, 50)), 6, 6, 10, 10, 1.0); A.put('dyrvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('stvol', (80, 66, 54)); A.put('stvol', d, g)
# ниша на фонтана: полукръгла ниша, раковина горе
w, h, d, g, dd, dg = K.st('nisha', 1.0, 16, 48, 4, .95); dd.polygon(arka(40, 40, w - 40, h - 40), fill=t3(T, .62)); relef(d, lambda dr: ([dr.line((w / 2, 150, w / 2 + 80 * math.cos(a_), 150 - 80 * math.sin(a_)), fill=230, width=6) for a_ in np.linspace(.2, math.pi - .2, 9)], dr.rectangle((0, h - 40, w, h), fill=200)), 2.4)
K.kr('nisha', d, g, (1.4, 1.0))
w, h, d, g, dd, dg, _ = A.cell('voda', (70, 110, 120)); [dd.line((0, y, w, y + 6), fill=(120, 160, 168), width=2) for y in range(0, h, 12)]; dg.rectangle((0, 0, w, h), fill=(80, 150, 180)); A.put('voda', d, g)
# залата горе (Розовата читалня): високи прозорци под корниза
w, h, d, g, dd, dg = K.st('zala', .98, 16, 48, 4, .95); bw = w / 8
for i in range(8): cx = (i + .5) * bw; proz(dd, dg, cx - 26, 34, cx + 26, h - 26, T, ST, SV, 6, pr=1, red=2)
dd.rectangle((0, 0, w, 20), fill=t3(T, 1.1)); K.kr('zala', d, g, (.9, .8))
w, h, d, g, dd, dg, _ = A.cell('oberl', (120, 140, 152)); dg.rectangle((0, 0, w, h), fill=(170, 140, 90)); [(q.line((x, 0, x, h), fill=c, width=5), q.line((0, x, w, x), fill=c, width=3)) for q, c in ((dd, (200, 200, 196)), (dg, (60, 50, 34))) for x in range(0, w + 1, 32)]; A.put('oberl', d, g)
A.zapishi(); webp('biblioteka_ny')
