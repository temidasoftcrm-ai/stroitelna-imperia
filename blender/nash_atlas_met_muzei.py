# Атлас за НАШИЯ Метрополитън музей (12.12.2026, част 9): бозарт фасадата към 5-о авеню от индиански варовик; три големи арки с остъклени ветрила,
#   двойни коринтски колони, недовършените каменни блокове над тях, крилата с двойни пиластри, гранитните фонтани. Без надписи/знамена с текст. python3 nash_atlas_met_muzei.py
from uni_atlas3 import *
R = dict(krilo=(0, 0, 768, 464), pavil=(776, 0, 384, 464), zid=(1168, 0, 512, 384), kolona=(1688, 0, 128, 512), kap=(1824, 0, 128, 128), svod=(1824, 136, 128, 128),
         vrata=(1168, 392, 320, 512), friz=(0, 472, 768, 128), korniz=(0, 608, 512, 96), atika=(0, 712, 768, 192), zad=(776, 472, 384, 256), rust=(776, 736, 384, 192),
         blok=(1496, 392, 128, 128), granit=(1632, 520, 128, 128), voda=(1768, 520, 128, 128), kupol=(1496, 664, 256, 256), oberl=(1760, 664, 256, 256),
         stap=(0, 936, 256, 256), ploch=(264, 936, 256, 256), trotoar=(528, 936, 256, 256), asfalt=(792, 936, 256, 256), pokriv=(1056, 936, 256, 256), dyrvo=(1320, 936, 128, 128), stvol=(1456, 936, 64, 64))
A = Atlas('met_muzei', R, seed=1902); rnd = A.rnd
LZ = ((1, .82, .58), (1, .9, .74))
class Kam2(Kam):
    def kr(s, n, d, g, sila=(.7, .45)): super().kr(n, d, g, (sila[0] * .55, sila[1] * .55))
K = Kam2(A, (214, 206, 190), LZ); T = K.T                              # индиански варовик
KG = Kam2(A, (150, 146, 140), LZ)                                       # сив гранит
ST = (48, 56, 66); SV = (255, 212, 146)
def pilastar(dd, x, ya, yb, r):
    for k in range(-r, r + 1): dd.line((x + k, ya, x + k, yb), fill=t3(T, 1.1 - .2 * (k / r) ** 2 + (.04 if k < 0 else -.05)))
    dd.rectangle((x - r - 4, ya - 12, x + r + 4, ya), fill=t3(T, 1.14)); dd.rectangle((x - r - 3, yb - 8, x + r + 3, yb), fill=t3(T, 1.08))
def okno(dd, dg, x0, y0, x1, y1, fr=None, on=.45):
    dd.rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), fill=t3(T, 1.12)); dd.rectangle((x0, y0, x1, y1), fill=ST); rnd.random() < on and dg.rectangle((x0, y0, x1, y1), fill=t3(SV, rnd.uniform(.6, 1)))
    dd.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=t3(T, .9), width=3); dd.line((x0, y0 + (y1 - y0) * .3, x1, y0 + (y1 - y0) * .3), fill=t3(T, .9), width=3)
    if fr == 'tri': dd.polygon([(x0 - 10, y0 - 8), ((x0 + x1) / 2, y0 - 8 - (x1 - x0) * .35), (x1 + 10, y0 - 8)], fill=t3(T, 1.15), outline=t3(T, .7))
    if fr == 'gor': dd.rectangle((x0 - 10, y0 - 16, x1 + 10, y0 - 7), fill=t3(T, 1.15), outline=t3(T, .75))
# крило: 4 оси × 7,5 м, 18 м; рустика до 7 м, горе високи прозорци с фронтончета, двойни пиластри между осите
w, h, d, g, dd, dg = K.st('krilo', 1.0, 16, 48, 4, .95); s = h / 18; py = lambda m: h - m * s; bw = w / 4
for y in np.arange(py(7), h, 15): dd.line((0, y, w, y), fill=t3(T, .78), width=2)
dd.rectangle((0, py(7.3), w, py(6.9)), fill=t3(T, 1.14))
for i in range(4):
    cx = (i + .5) * bw; okno(dd, dg, cx - 20, py(5.6), cx + 20, py(1.6), 'gor', .3); okno(dd, dg, cx - 24, py(14.0), cx + 24, py(8.4), 'tri' if i % 2 else 'gor', .5)
for i in range(5):
    for o in (-11, 11): pilastar(dd, i * bw + o, py(15.6), py(7.3), 8)
dd.rectangle((0, 0, w, py(15.6)), fill=t3(T, 1.05)); dd.line((0, py(15.6), w, py(15.6)), fill=t3(T, .72), width=3)
relef(d, lambda dr: [dr.ellipse((x - 14, py(17.4), x + 14, py(16.2)), fill=200) for x in np.arange(bw / 2, w, bw)], 2.4); patina(A, d, 10, (.92, .98)); K.kr('krilo', d, g, (1.2, .7))
# краен павилион на крилото: ниша със статуя (рисувана) между двойни пиластри
w, h, d, g, dd, dg = K.st('pavil', 1.02, 16, 48, 4, .95); s = h / 18; py = lambda m: h - m * s
for y in np.arange(py(7), h, 15): dd.line((0, y, w, y), fill=t3(T, .78), width=2)
dd.polygon(arka(w / 2 - 60, py(15.0), w / 2 + 60, py(7.6)), fill=t3(T, .6)); relef(d, lambda dr: (chovek(dr, w / 2, py(7.8), 6.4 * s, rnd, 230), dr.rectangle((w / 2 - 70, py(7.6), w / 2 + 70, py(7.2)), fill=220)), 2.8)
dd = ImageDraw.Draw(d); okno(dd, dg, w / 2 - 34, py(5.6), w / 2 + 34, py(1.6), 'gor', .6)
for x in (22, 52, w - 52, w - 22): pilastar(dd, x, py(15.6), py(7.3), 11)
dd.rectangle((0, 0, w, py(15.6)), fill=t3(T, 1.05)); K.kr('pavil', d, g, (1.3, .8))
w, h, d, g, dd, dg = K.st('zid', 1.02, 18, 56, 4, .9); [dd.line((0, y, w, y), fill=t3(T, .8), width=2) for y in range(h - 120, h, 18)]; K.kr('zid', d, g, (1.2, .8))
w, h, d, g, dd, dg = K.st('rust', .98, 21, 64, 4, .74); K.kr('rust', d, g, (1.2, 1.0))
w, h, d, g, dd, dg = K.st('svod', .9, 32, 32, 2, .9); [dd.rectangle((x + 4, y + 4, x + 28, y + 28), outline=t3(T, .7), width=2) for x in range(0, w, 32) for y in range(0, h, 32)]; dg.rectangle((0, 0, w, h), fill=(150, 104, 58)); A.put('svod', d, g)
# голямата арка: ветрило от стъкло с радиални профили горе, остъклена стена и врати долу
w, h, d, g, dd, dg, _ = A.cell('vrata', (52, 60, 70)); yk = h - w * .5 * 0 - h * .62
for a_ in np.linspace(0, math.pi, 9): dd.line((w / 2, h * .32, w / 2 - w * .55 * math.cos(a_), h * .32 - w * .55 * math.sin(a_)), fill=(150, 150, 146), width=5)
for rr in (w * .2, w * .36): dd.arc((w / 2 - rr, h * .32 - rr, w / 2 + rr, h * .32 + rr), 180, 360, fill=(150, 150, 146), width=4)
dd.rectangle((0, h * .30, w, h * .34), fill=t3(T, 1.1)); [dd.line((x, h * .34, x, h), fill=(140, 140, 136), width=4) for x in range(0, w + 1, 40)]; [dd.line((0, y, w, y), fill=(140, 140, 136), width=3) for y in (h * .55, h * .78)]
dd.rectangle((w * .25, h * .78, w * .75, h), fill=(84, 70, 52)); dg.rectangle((0, 0, w, h), fill=(255, 214, 150)); [dg.line((x, h * .34, x, h), fill=(70, 54, 34), width=4) for x in range(0, w + 1, 40)]
for a_ in np.linspace(0, math.pi, 9): dg.line((w / 2, h * .32, w / 2 - w * .55 * math.cos(a_), h * .32 - w * .55 * math.sin(a_)), fill=(70, 54, 34), width=5)
A.put('vrata', d, g)
w, h, d, g, dd, dg = K.st('kolona', 1.06, 512, 512, 2, 1.0); kaneli(d, T, 6, .3); K.kr('kolona', d, g, (1.4, .9))
w, h, d, g, dd, dg = K.st('kap', 1.06, 128, 128, 2, 1.0); K.kr('kap', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('friz', 1.04, 128, 256, 2, 1.0)
relef(d, lambda dr: (dr.rectangle((0, h - 34, w, h - 26), fill=200), dr.rectangle((0, h - 62, w, h - 54), fill=190), dr.rectangle((0, 0, w, 28), fill=240), [dr.rectangle((x, 30, x + 12, 46), fill=230) for x in range(0, w, 24)]), 2.6)
K.kr('friz', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('korniz', 1.08, 96, 128, 2, 1.0); relef(d, lambda dr: (dr.rectangle((0, 0, w, 20), fill=240), [dr.rectangle((x, 26, x + 10, 44), fill=225) for x in range(0, w, 20)], dr.rectangle((0, 60, w, 68), fill=200)), 2.6); K.kr('korniz', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('atika', 1.04, 32, 96, 3, .95); relef(d, lambda dr: [dr.rectangle((x + 16, 34, x + 176, h - 34), fill=125) for x in range(0, w, 192)], 3.0); K.kr('atika', d, g, (1.25, 1.1))
w, h, d, g, dd, dg = K.st('blok', 1.0, 16, 32, 9, .82); patina(A, d, 6, (.85, .95), (2, 5)); K.kr('blok', d, g, (1.4, 1.2))      # недовършен камък
w, h, d, g, dd, dg = K.st('zad', .97, 16, 48, 4, .94); bw = w / 4
for f in (h * .18, h * .58): [okno(dd, dg, (i + .5) * bw - 18, f, (i + .5) * bw + 18, f + h * .26, None, .4) for i in range(4)]
K.kr('zad', d, g, (.8, .5))
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((128, 124, 120)), 32, 64, 4, 4, .9); A.svetni(d, g, (0, 1), (.3, .3), LZ); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda', (70, 110, 120)); [dd.line((0, y, w, y + 6), fill=(120, 160, 168), width=2) for y in range(0, h, 12)]; dg.rectangle((0, 0, w, h), fill=(80, 150, 180)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('kupol'); A.shum(d, np.array((136, 140, 142)), 24, 48, 4, 3, .9); [dd.line((x, 0, x, h), fill=(112, 116, 118), width=3) for x in range(0, w, 32)]; A.put('kupol', d, g)
w, h, d, g, dd, dg, _ = A.cell('oberl', (120, 140, 152)); dg.rectangle((0, 0, w, h), fill=(170, 140, 90)); [(q.line((x, 0, x, h), fill=c, width=5), q.line((0, x, w, x), fill=c, width=3)) for q, c in ((dd, (200, 200, 196)), (dg, (60, 50, 34))) for x in range(0, w + 1, 32)]; A.put('oberl', d, g)
w, h, d, g, dd, dg = K.st('stap', .96, 256, 256, 2, 1.0); [dd.rectangle((0, y, w, y + 5), fill=t3(T, .66)) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.35, .35), LZ); A.put('stap', d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((176, 172, 164)), 32, 32, 4, 3, .88); A.svetni(d, g, (0, 1), (.2, .2), LZ); A.put('ploch', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((168, 164, 156)), 27, 27, 4, 3, .86); A.svetni(d, g, (0, 1), (.15, .15), LZ); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((60, 62, 66)), 8, 8, 3, 5, 1.0); A.svetni(d, g, (0, 1), (.08, .08), LZ); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((128, 130, 132)), 32, 64, 4, 3, .9); [dd.line((x, 0, x, h), fill=(110, 112, 114), width=2) for x in range(0, w, 32)]; A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyrvo'); A.shum(d, np.array((62, 100, 50)), 6, 6, 10, 10, 1.0); A.put('dyrvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('stvol', (80, 66, 54)); A.put('stvol', d, g)
A.zapishi(); webp('met_muzei')
