# Атлас за НАШИЯ НДК (11.12.2026): бял врачански камък, тъмнокафяво стъкло, тъмна медна ламарина, слънцето. python3 nash_atlas_ndk.py
import numpy as np, math
from uni_atlas import *
R = dict(stuklo=(0, 0, 1024, 640), slance=(1032, 0, 512, 512), kamak=(1552, 0, 256, 256), rebro=(1816, 0, 96, 512), med=(0, 650, 512, 256), medpl=(520, 650, 512, 512), patina=(1040, 650, 256, 256), vhod=(1304, 650, 512, 256), plochi=(0, 914, 256, 256), zelen=(264, 914, 128, 128), okna=(0, 1180, 1024, 128), stapala=(400, 914, 112, 128), tamen=(264, 1050, 64, 64), slot=(1824, 650, 128, 512), avia=(340, 1050, 48, 48))
A = Atlas('ndk', R, seed=1981); rnd = A.rnd; B_ = np.array((206, 203, 196)); G_ = (52, 40, 34); MD = np.array((74, 62, 60))
# стъклената стена: 16 × 8 полета с бронзови профили
w, h, d, g, dd, dg, _ = A.cell('stuklo', G_)
for i in range(16):
    for j in range(8):
        x0, y0, x1, y1 = i * 64 + 4, j * 80 + 4, i * 64 + 60, j * 80 + 76; s = rnd.uniform(0.75, 1.35); dd.rectangle((x0, y0, x1, y1), fill=t3((54, 48, 48), s)); dd.polygon([(x0, y1), (x0, y0 + 30), (x1, y0), (x1, y0 + 24)], fill=t3((70, 66, 68), s))
        L = 0.75 if j >= 4 else 0.45
        if rnd.random() < L: dg.rectangle((x0, y0, x1, y1), fill=t3((255, 196, 112), rnd.uniform(0.55, 0.95)))
    dd.line((i * 64, 0, i * 64, h), fill=(104, 84, 62), width=6)
for j in range(9): dd.line((0, j * 80, w, j * 80), fill=(104, 84, 62), width=5 if j % 2 else 9)
A.put('stuklo', d, g)
# емблемата: слънце с лъчи върху бял квадрат
w, h, d, g, dd, dg, _ = A.cell('slance'); A.shum(d, B_ * 1.04, 64, 128, 3, 1.2, 0.95); dd = ImageDraw.Draw(d); c = w / 2; dd.rectangle((0, 0, w - 1, h - 1), outline=(160, 156, 150), width=12)
for k in range(24):
    a = 2 * math.pi * k / 24; r = 196 if k % 2 == 0 else 158; q = math.pi / 24 * 1.05; dd.polygon([(c + 96 * math.cos(a - q), c + 96 * math.sin(a - q)), (c + r * math.cos(a), c + r * math.sin(a)), (c + 96 * math.cos(a + q), c + 96 * math.sin(a + q))], fill=(70, 54, 42))
for r, f in ((100, (70, 54, 42)), (78, (120, 92, 60)), (64, (70, 54, 42)), (30, (142, 110, 70))): dd.ellipse((c - r, c - r, c + r, c + r), fill=f)
for k in range(12): a = 2 * math.pi * k / 12; dd.ellipse((c + 47 * math.cos(a) - 8, c + 47 * math.sin(a) - 8, c + 47 * math.cos(a) + 8, c + 47 * math.sin(a) + 8), fill=(142, 110, 70))
A.svetni(d, g, (0, 1), (0.75, 0.5), ((1, .9, .74),) * 2); A.put('slance', d, g)
w, h, d, g, dd, dg, _ = A.cell('kamak'); A.shum(d, B_, 32, 64, 4, 1.4, 0.9); A.svetni(d, g, (0, 1), (0.45, 0.12), ((1, .88, .7),) * 2); A.put('kamak', d, g)
w, h, d, g, dd, dg, _ = A.cell('rebro'); A.shum(d, B_ * 1.05, 64, 96, 3, 1.2, 0.93); A.svetni(d, g, (0, 1), (0.8, 0.2), ((1, .88, .7),) * 2); A.put('rebro', d, g)
w, h, d, g, dd, dg, _ = A.cell('med', tuple(MD)); [dd.rectangle((i * 64 + 3, j * 64 + 3, i * 64 + 61, j * 64 + 61), fill=t3(MD, rnd.uniform(0.86, 1.18))) for i in range(8) for j in range(4)]; [dd.line((0, j * 64 + 4, w, j * 64 + 4), fill=t3(MD, 1.35), width=3) for j in range(4)]; A.put('med', d, g)
M2 = np.array((118, 106, 116)); w, h, d, g, dd, dg, _ = A.cell('medpl', tuple(M2)); [(dd.rectangle((i * 32, 0, i * 32 + 31, h), fill=t3(M2, rnd.uniform(0.94, 1.06))), dd.line((i * 32, 0, i * 32, h), fill=t3(M2, 0.78), width=3)) for i in range(16)]; [dd.line((0, y, w, y), fill=t3(M2, 0.86), width=2) for y in (170, 340)]; A.put('medpl', d, g)
P_ = np.array((104, 142, 130)); w, h, d, g, dd, dg, _ = A.cell('patina', tuple(P_)); [(dd.rectangle((i * 32, 0, i * 32 + 31, h), fill=t3(P_, rnd.uniform(0.9, 1.08))), dd.line((i * 32, 0, i * 32, h), fill=t3(P_, 0.74), width=3)) for i in range(8)]; A.put('patina', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod', (70, 54, 42)); [(dd.rectangle((i * 64 + 6, 40, i * 64 + 58, h - 4), fill=(66, 72, 78)), dg.rectangle((i * 64 + 6, 40, i * 64 + 58, h - 4), fill=(255, 218, 150)), dd.line((i * 64 + 32, 40, i * 64 + 32, h), fill=(150, 120, 80), width=4), dg.line((i * 64 + 32, 40, i * 64 + 32, h), fill=(90, 66, 34), width=4)) for i in range(8)]; dd.rectangle((0, 8, w, 28), fill=(168, 138, 92)); A.put('vhod', d, g)
w, h, d, g, dd, dg, _ = A.cell('plochi', (176, 170, 162)); [dd.rectangle((i * 32 + 1, j * 32 + 1, i * 32 + 30, j * 32 + 30), fill=t3((184, 178, 170), rnd.uniform(0.92, 1.05))) for i in range(8) for j in range(8)]; A.put('plochi', d, g)
w, h, d, g, dd, dg, _ = A.cell('zelen'); A.shum(d, np.array((66, 92, 44)), 8, 8, 16, 9, 1); A.put('zelen', d, g)
w, h, d, g, dd, dg, _ = A.cell('okna'); A.shum(d, B_ * 0.98, 32, 64, 3); dd = ImageDraw.Draw(d); [(dd.rectangle((i * 64 + 5, 34, i * 64 + 59, 104), fill=(54, 48, 48)), dg.rectangle((i * 64 + 5, 34, i * 64 + 59, 104), fill=t3((255, 196, 112), rnd.uniform(0.4, 0.9)))) for i in range(16)]; A.put('okna', d, g)
w, h, d, g, dd, dg, _ = A.cell('stapala', (190, 186, 178)); [dd.rectangle((0, k, w, k + 5), fill=(140, 136, 130)) for k in range(0, h, 16)]; A.put('stapala', d, g)
w, h, d, g, dd, dg, _ = A.cell('tamen', (38, 32, 30)); A.put('tamen', d, g)
w, h, d, g, dd, dg, _ = A.cell('slot', G_); [(dd.rectangle((8 + i * 58, j * 32 + 4, 60 + i * 58, j * 32 + 28), fill=t3((60, 54, 54), rnd.uniform(0.8, 1.3))), rnd.random() < 0.6 and dg.rectangle((8 + i * 58, j * 32 + 4, 60 + i * 58, j * 32 + 28), fill=t3((255, 200, 120), rnd.uniform(0.5, 0.9)))) for i in range(2) for j in range(16)]; A.put('slot', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('ndk')
