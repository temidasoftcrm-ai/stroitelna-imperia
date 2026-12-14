# Атлас за НАШИЯ курорт „Liberty Heights“ (по New York-New York, без имена и лога): фасади от тухла, варовик и стъкло, хромирана корона, патина за статуята,
#   готически кули на моста, влакчето (червено-жълто), фасади на ниските сгради. python3 nash_atlas_nyny.py
from uni_vegas2 import *
A, rnd, K = vegas2('nyny', 1997, (196, 186, 168), .5, (210, 200, 182), dict(fas_ny2='e1', fas_ny3='e2', hrom='e3', patina='w1', most_k='e4', vlakche='w2', ulica='y', kabeli='z1', fakla='z2'), krem=True)
fasada(A, 'fas_ny2', (150, 70, 56), .5, (190, 170, 150), 12, 4, 6); fasada(A, 'fas_ny3', (70, 90, 110), .55, (180, 186, 196), 12, 4, 4)
w, h, d, g, dd, dg, _ = A.cell('hrom', (200, 206, 214))
for i in range(5):      # дъги и триъгълни прозорци на короната (наш стил „арт деко“)
    cx = (i + .5) * w / 5; [dd.arc((cx - r, 40, cx + r, 40 + 2 * r), 180, 360, fill=(120, 126, 136), width=8) for r in (30, 22)]
    for k in range(4): x = cx - 30 + k * 16; dd.polygon([(x, h - 20), (x + 8, h - 70), (x + 16, h - 20)], fill=(40, 44, 54)); dg.polygon([(x, h - 20), (x + 8, h - 70), (x + 16, h - 20)], fill=(255, 240, 200))
A.svetni(d, g, (0, 1), (.4, .9), ((.85, .9, 1),) * 2, np.asarray(g).sum(2) < 60); A.put('hrom', d, g)
edno(A, 'patina', (98, 160, 140), None, (8, 8, 8, 3), (.6, .5))
w, h, d, g, dd, dg = K.st('most_k', .86, 24, 48, 4)
for cx in (w * .3, w * .7): dd.polygon(arka(cx - 40, 60, cx + 40, h, True), fill=(60, 58, 56)); dg.polygon(arka(cx - 40, 60, cx + 40, h, True), fill=(255, 220, 160))
K.kr('most_k', d, g, (.6, .4))
ivici(A, 'vlakche', ((210, 40, 40), (240, 200, 40)), 4, True, .6)
# ulica: ниските сгради — 6 витрини/фасади в стила на Ню Йорк (наши табели без марки)
w, h, d, g, dd, dg, _ = A.cell('ulica'); C = ((150, 80, 60), (190, 170, 140), (120, 110, 104), (170, 110, 80), (200, 190, 170), (110, 70, 60))
NAD = ('DELI', 'BAKERY', 'PIZZA', 'DINER', 'BOOKS', 'CAFÉ')
for i, c in enumerate(C):
    x0 = i * w / 6; dd.rectangle((x0, 0, x0 + w / 6, h), fill=c); dd.rectangle((x0, 0, x0 + w / 6, 14), fill=t3(c, 1.2))
    for f in range(3):
        for j in range(3): x = x0 + 24 + j * 58; y = 40 + f * 100; dd.rectangle((x, y, x + 30, y + 64), fill=(50, 56, 62)); rnd.random() < .5 and dg.rectangle((x, y, x + 30, y + 64), fill=(255, 210, 140)); dd.rectangle((x - 3, y + 64, x + 33, y + 70), fill=t3(c, 1.25))
    dd.rectangle((x0 + 10, h - 150, x0 + w / 6 - 10, h), fill=(40, 46, 52)); dg.rectangle((x0 + 10, h - 150, x0 + w / 6 - 10, h), fill=(255, 220, 160))
    dd.rectangle((x0 + 6, h - 186, x0 + w / 6 - 6, h - 152), fill=(30, 30, 34)); pishi(dd, NAD[i], 'sans', x0 + w / 12, h - 169, w / 6 - 30, 22, (240, 220, 160)); pishi(dg, NAD[i], 'sans', x0 + w / 12, h - 169, w / 6 - 30, 22, (255, 120, 140))
A.put('ulica', d, g)
w, h, d, g, dd, dg, _ = A.cell('kabeli', (90, 90, 92)); A.put('kabeli', d, g)
edno(A, 'fakla', (230, 180, 60), (255, 200, 80))
A.zapishi(); webp('nyny')
