# Атлас за НАШИЯ курорт „The Gondolier“ (по The Venetian, без имена и лога): кремава кула, тухлена камбанария с камбанен етаж и зелен шпил, дворец с готически аркади
#   и розово-бели ромбове, цветни къщи по канала, мост. python3 nash_atlas_venetian.py
from uni_vegas2 import *
A, rnd, K = vegas2('venetian', 1999, (228, 208, 170), .5, (240, 230, 210), dict(tuhla='e1', zvonica='e2', spira='w1', rombove='e3', doz_ark='e4', kashti='y', most='e5', gondola='w2', tenta='e6'), krem=True)
w, h, d, g, dd, dg, _ = A.cell('tuhla'); A.shum(d, np.array((170, 82, 60)), 6, 14, 8, 4, .88); [dd.rectangle((x, 0, x + 18, h), fill=(186, 100, 74)) for x in (0, w // 2 - 9, w - 18)]; A.svetni(d, g, (0, 1), (.6, .3), ((1, .8, .55),) * 2); A.put('tuhla', d, g)
w, h, d, g, dd, dg, _ = A.cell('zvonica', (226, 214, 190))
for i in range(4): cx = (i + .5) * w / 4; dd.polygon(arka(cx - 34, 40, cx + 34, h - 20), fill=(40, 34, 30)); dg.polygon(arka(cx - 34, 40, cx + 34, h - 20), fill=(255, 210, 140)); [dd.line((cx + o, 80, cx + o, h - 20), fill=(226, 214, 190), width=6) for o in (-12, 12)]
dd.rectangle((0, h - 20, w, h), fill=(200, 186, 160)); dd.rectangle((0, 0, w, 18), fill=(200, 186, 160)); A.put('zvonica', d, g)
w, h, d, g, dd, dg, _ = A.cell('spira'); A.shum(d, np.array((96, 150, 126)), 6, 10, 6, 3, .95); A.svetni(d, g, (0, 1), (.5, .2), ((.7, 1, .85),) * 2); A.put('spira', d, g)
# rombове: горната стена на двореца — розово-бели ромбове, готически прозорци, зъбци отгоре
w, h, d, g, dd, dg, _ = A.cell('rombove', (236, 214, 206)); s = 22
for y in range(0, h, s):
    for x in range(0, w, s): ((x // s + y // s) % 2) and dd.polygon([(x + s / 2, y), (x + s, y + s / 2), (x + s / 2, y + s), (x, y + s / 2)], fill=(214, 150, 150))
for i in range(5): cx = (i + .5) * w / 5; proz(dd, dg, cx - 16, 90, cx + 16, 200, (240, 232, 220), (60, 50, 50), (255, 206, 140), 6, True)
for x in range(0, w, 22): dd.polygon([(x, 18), (x + 11, 0), (x + 22, 18)], fill=(244, 238, 228))
dd.rectangle((0, 18, w, 26), fill=(244, 238, 228)); A.svetni(d, g, (0, 1), (.3, .6), ((1, .85, .7),) * 2, np.asarray(g).sum(2) < 60); A.put('rombove', d, g)
# doz_ark: два реда готически аркади (долу големи, горе малки с четирилистник)
w, h, d, g, dd, dg, _ = A.cell('doz_ark', (242, 234, 220))
for i in range(6): cx = (i + .5) * w / 6; dd.polygon(arka(cx - 30, 170, cx + 30, h, True), fill=(56, 48, 44)); dg.polygon(arka(cx - 30, 170, cx + 30, h, True), fill=(255, 196, 120))
for i in range(12): cx = (i + .5) * w / 12; dd.polygon(arka(cx - 13, 50, cx + 13, 140, True), fill=(60, 52, 48)); dg.polygon(arka(cx - 13, 50, cx + 13, 140, True), fill=(255, 206, 140)); dd.ellipse((cx + w / 24 - 8, 30, cx + w / 24 + 8, 46), outline=(180, 170, 150), width=3)
dd.rectangle((0, 140, w, 152), fill=(250, 244, 232)); [dd.line((x, 152, x, 160), fill=(200, 190, 170), width=3) for x in range(0, w, 8)]; A.put('doz_ark', d, g)
# kashti: 6 къщи по канала в различен цвят (по 192 px), прозорци с капаци, тенти отдолу
w, h, d, g, dd, dg, _ = A.cell('kashti'); C = ((214, 120, 84), (226, 186, 120), (190, 96, 90), (232, 210, 170), (200, 150, 100), (170, 110, 120))
for i, c in enumerate(C):
    x0 = i * w / 6; dd.rectangle((x0, 0, x0 + w / 6, h), fill=c)
    for f in range(4):
        for j in range(3): x = x0 + 26 + j * 56; y = 40 + f * 104; proz(dd, dg, x, y, x + 26, y + 60, t3(c, 1.15), (50, 50, 56), (255, 210, 140) if rnd.random() < .5 else None, 4, f == 3); dd.rectangle((x - 10, y, x - 4, y + 60), fill=(70, 100, 80)); dd.rectangle((x + 30, y, x + 36, y + 60), fill=(70, 100, 80))
    dd.rectangle((x0, 0, x0 + w / 6, 14), fill=t3(c, 1.2))
A.put('kashti', d, g)
w, h, d, g, dd, dg, _ = A.cell('most'); A.shum(d, np.array((232, 226, 212)), 16, 32, 3, 2, .94); [dd.rectangle((x, 10, x + 10, 50), fill=(210, 204, 190)) for x in range(0, w, 20)]; A.svetni(d, g, (0, 1), (.5, .4)); A.put('most', d, g)
w, h, d, g, dd, dg, _ = A.cell('gondola', (24, 22, 26)); dd.rectangle((0, 0, w, 20), fill=(200, 170, 90)); A.put('gondola', d, g)
ivici(A, 'tenta', ((150, 40, 40), (236, 226, 200)), 10, True, .4)
A.zapishi(); webp('venetian')
