# Атлас (RGBA) за НАШАТА Айфелова кула (11.12.2026): прозрачна решетка, нитовани греди, аркатури, парапети; нощ — златно. python3 nash_atlas_ayfel.py
import numpy as np, math
from uni_atlas import *
R = dict(resh=(0, 0, 512, 512), resh2=(520, 0, 256, 512), friz=(784, 0, 512, 160), balkon=(784, 168, 512, 160), ograda=(784, 336, 512, 80), pavil=(784, 424, 512, 128), greda=(0, 520, 64, 512), pod=(72, 520, 128, 128), kamak=(208, 520, 256, 128), kabina=(472, 520, 256, 128), kapak=(736, 560, 128, 128), tamen=(872, 560, 64, 64), avia=(944, 560, 48, 48), resh3=(0, 1040, 512, 256))
A = Atlas('ayfel', R, size=1300 if False else 2048, seed=89, alfa=True, fon=(96, 78, 58)); rnd = A.rnd; J = np.array((122, 98, 72)); Z = ((1.0, 0.66, 0.24), (1.0, 0.72, 0.30))
PR = tuple(int(v) for v in J) + (0,)
def zlato(d, g, k=(1.0, 0.9)):      # нощем: златно × материала, само върху плътното
    m = np.asarray(d)[..., 3] > 100; A.svetni(d, g, (0, 1), k, Z, m, 0.34)
def linia(dd, a, b, w, k=1.0): dd.line((*a, *b), fill=t3(J, k) + (255,), width=w)
def panel(n, W, H, deb=20, sit=9, ram=26, diag=True):
    w, h, d, g, dd, dg, _ = A.cell(n, PR)
    st = 64
    for k in range(-h, w + h, st): linia(dd, (k, 0), (k + h, h), sit, 0.82); linia(dd, (k, h), (k + h, 0), sit, 0.92)
    if diag:
        for s in (0, 1): a, b = ((0, 0), (w, h)) if s else ((0, h), (w, 0)); linia(dd, a, b, deb + 8, 0.7); linia(dd, a, b, deb, 1.08)
    dd.rectangle((0, 0, w - 1, h - 1), outline=t3(J, 1.0) + (255,), width=ram); dd.rectangle((5, 5, w - 6, h - 6), outline=t3(J, 1.18) + (255,), width=5)
    for k in range(10, h, 22): [dd.ellipse((x - 3, k - 3, x + 3, k + 3), fill=t3(J, 1.3) + (255,)) for x in (16, w - 17)]
    zlato(d, g); A.put(n, d, g)
panel('resh', 1, 1); panel('resh2', 1, 2, 18, 8, 22); panel('resh3', 2, 1, 16, 10, 22, False)
w, h, d, g, dd, dg, _ = A.cell('greda', tuple(J)); [(dd.line((x, 0, x, h), fill=t3(J, k) + (255,), width=6)) for x, k in ((4, 1.22), (32, 0.82), (60, 1.22))]; [[dd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=t3(J, 1.32) + (255,)) for x in (16, 48)] for y in range(8, h, 18)]; zlato(d, g); A.put('greda', d, g)
# дъговидният фриз между краката (прозрачен): две ленти + кръгове и кръстчета
w, h, d, g, dd, dg, _ = A.cell('friz', PR); [dd.rectangle((0, y, w, y + 22), fill=t3(J, k) + (255,)) for y, k in ((0, 1.15), (h - 23, 1.05))]
for i in range(8): x = (i + 0.5) * w / 8; dd.ellipse((x - 27, h / 2 - 34, x + 27, h / 2 + 34), outline=t3(J, 1.1) + (255,), width=10); dd.line((x - 32, 22, x - 32, h - 22), fill=t3(J, 0.95) + (255,), width=10); linia(dd, (x - 18, h / 2 - 24), (x + 18, h / 2 + 24), 7); linia(dd, (x - 18, h / 2 + 24), (x + 18, h / 2 - 24), 7)
zlato(d, g); A.put('friz', d, g)
# балконът: конзолни арки, пояс с табели (без имена)
w, h, d, g, dd, dg, _ = A.cell('balkon', t3(J, 0.95)); dd.rectangle((0, 0, w, 14), fill=t3(J, 1.25) + (255,)); dd.rectangle((0, 54, w, 64), fill=t3(J, 1.2) + (255,)); dd.rectangle((0, h - 10, w, h), fill=t3(J, 1.1) + (255,))
for i in range(16): x = i * w / 16; dd.rectangle((x + 5, 20, x + 27, 48), fill=t3(J, 0.72) + (255,)); dd.rectangle((x + 6, 96, x + 26, h - 12), fill=(44, 36, 28, 255)); dd.pieslice((x + 6, 76, x + 26, 116), 180, 360, fill=(44, 36, 28, 255)); dd.line((x, 64, x, h), fill=t3(J, 1.2) + (255,), width=4)
zlato(d, g); A.put('balkon', d, g)
w, h, d, g, dd, dg, _ = A.cell('ograda', PR); [dd.rectangle((0, y, w, y + 9), fill=t3(J, 1.15) + (255,)) for y in (0, 34, h - 10)]; [dd.line((x, 0, x, h), fill=t3(J, 1.0) + (255,), width=7 if x % 128 else 14) for x in range(0, w + 1, 32)]; zlato(d, g); A.put('ograda', d, g)
w, h, d, g, dd, dg, _ = A.cell('pavil', (110, 58, 44)); dd.rectangle((0, 0, w, 16), fill=(150, 120, 92, 255))
for i in range(8): x = i * w / 8; dd.rectangle((x + 8, 26, x + w / 8 - 8, h - 10), fill=(58, 70, 80, 255)); dd.line((x + w / 16, 26, x + w / 16, h - 10), fill=(150, 120, 92, 255), width=4); dg.rectangle((x + 8, 26, x + w / 8 - 8, h - 10), fill=(255, 214, 140)); dg.line((x + w / 16, 26, x + w / 16, h - 10), fill=(120, 86, 40), width=4)
A.put('pavil', d, g)
w, h, d, g, dd, dg, _ = A.cell('kabina', t3(J, 0.95)); [(dd.rectangle((x + 5, 24, x + 27, 92), fill=(60, 72, 84, 255)), dg.rectangle((x + 5, 24, x + 27, 92), fill=(255, 220, 150))) for x in range(0, w, 32)]; dd.rectangle((0, 0, w, 12), fill=t3(J, 1.2) + (255,)); zlato(d, g, (0.7, 0.7)); A.put('kabina', d, g)
w, h, d, g, dd, dg, _ = A.cell('pod', (132, 118, 100)); [dd.line((0, k, w, k), fill=(112, 99, 83, 255), width=3) for k in range(0, h, 16)]; g.paste((60, 42, 20), (0, 0, w, h)); A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('kamak'); A.shum(d, np.array((186, 172, 146)), 32, 64, 7, 2, 0.8); A.svetni(d, g, (0, 1), (0.35, 0.5), Z); A.put('kamak', d, g)
w, h, d, g, dd, dg, _ = A.cell('kapak', t3(J, 1.05)); [dd.line((k, 0, k, h), fill=t3(J, 0.8) + (255,), width=4) for k in range(0, w, 16)]; zlato(d, g); A.put('kapak', d, g)
w, h, d, g, dd, dg, _ = A.cell('tamen', (40, 34, 28)); A.put('tamen', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('ayfel')
