# Атлас за НАШАТА „пчелна пита“ от стълбища (12.12.2026, по Vessel в Хъдсън Ярдс; без надписи и марки): полирана мед отвън и отдолу, стъпала, площадки, площадът.
#   Нощем: топла светлина отдолу по медта и LED ивица по парапетите. python3 nash_atlas_vessel.py
import math
from uni_atlas import *
R = dict(med=(0, 0, 512, 256), med_d=(520, 0, 512, 256), med_v=(1040, 0, 512, 256), stapala=(0, 264, 256, 512), plosht=(264, 264, 256, 256), kamak=(528, 264, 256, 256),
         treva=(792, 264, 256, 256), ploshtad=(0, 784, 1024, 1024), korito=(1056, 264, 256, 128))
A = Atlas('vessel', R, seed=2019, fon=(170, 100, 60)); rnd = A.rnd; MED = np.array((176, 102, 60)); TOPLO = ((1, .62, .32), (1, .72, .45))
def med(n, k, sv, gr=(.0, .0)):
    w, h, d, g, dd, dg, _ = A.cell(n); a = np.zeros((h, w, 3), np.float32) + MED * k; yy, xx = np.mgrid[0:h, 0:w]
    a *= (1 + gr[0] * (yy / h - .5) + .05 * np.sin(xx * .021 + yy * .013))[..., None]; a += rnd.normal(0, 2.0, (h, w, 1))
    for x in range(0, w, 128): a[:, x:x + 3] *= .72       # фуги между листовете
    a[:6] *= .8; a[-6:] *= .8; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.svetni(d, g, (0, 1), sv, TOPLO, None, .18); return w, h, d, g, ImageDraw.Draw(d), ImageDraw.Draw(g)
w, h, d, g, dd, dg = med('med', 1.0, (1.0, .55), (.25, 0)); A.put('med', d, g)                         # външната страна (отдолу по-светла)
w, h, d, g, dd, dg = med('med_d', 1.18, (1.25, 1.2)); A.put('med_d', d, g)                               # дъното на стълбите — огледално, огряно
w, h, d, g, dd, dg = med('med_v', .86, (.4, .3)); dd.rectangle((0, 18, w, 30), fill=(70, 52, 40)); dg.rectangle((0, 20, w, 28), fill=(255, 226, 170)); A.put('med_v', d, g)   # вътрешната страна + LED под ръкохватката
w, h, d, g, dd, dg, _ = A.cell('stapala', (96, 70, 52))
for k in range(18): y0 = k * h / 18; dd.rectangle((0, y0, w, y0 + h / 18 * .78), fill=(132, 92, 62)); dd.rectangle((0, y0, w, y0 + 3), fill=(168, 120, 80))
dd.rectangle((0, 0, 10, h), fill=(70, 52, 40)); dd.rectangle((w - 10, 0, w, h), fill=(70, 52, 40)); dg.rectangle((0, 0, 6, h), fill=(140, 100, 60)); A.put('stapala', d, g)
w, h, d, g, dd, dg, _ = A.cell('plosht', (124, 88, 60)); [dd.line((0, y, w, y), fill=(104, 74, 52), width=2) for y in range(0, h, 16)]; dd.rectangle((0, 0, 8, h), fill=(70, 52, 40)); A.put('plosht', d, g)
w, h, d, g, dd, dg, _ = A.cell('kamak'); A.shum(d, np.array((150, 146, 140)), 32, 64, 4, 3, .9); A.put('kamak', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((84, 112, 58)), 8, 8, 10, 7, 1); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('korito', (70, 72, 74)); A.shum(d, np.array((80, 82, 84)), 999, 999, 0, 4, 1); A.put('korito', d, g)
# площадът: кръгъл, ∅ 70 м (35 м радиус = половин клетка), концентрични пояси от плочи, лъчи
w, h, d, g, dd, dg, _ = A.cell('ploshtad'); A.shum(d, np.array((176, 172, 164)), 16, 32, 5, 4, .93); dd = ImageDraw.Draw(d); c = w / 2; k = w / 70
for r_, col in ((34.5, (120, 118, 114)), (26, (150, 146, 140)), (18, (150, 146, 140)), (12, (138, 134, 128))): dd.ellipse((c - r_ * k, c - r_ * k, c + r_ * k, c + r_ * k), outline=col, width=5)
for i in range(40): a_ = 2 * math.pi * i / 40; dd.line((c + 12 * k * math.cos(a_), c + 12 * k * math.sin(a_), c + 34.5 * k * math.cos(a_), c + 34.5 * k * math.sin(a_)), fill=(158, 154, 148), width=3)
for i in range(16): a_ = 2 * math.pi * (i + .5) / 16; x, y = c + 30 * k * math.cos(a_), c + 30 * k * math.sin(a_); dg.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 220, 160))
A.put('ploshtad', d, g); A.zapishi(); webp('vessel')
