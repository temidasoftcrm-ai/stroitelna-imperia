# Атлас за НАШИЯ курорт „Pink Heron“ (по Flamingo, без имена и лога): розова фасада с оранжеви ленти, неонови пера (розово-оранжеви), табела с НАШЕТО измислено име. python3 nash_atlas_flamingo.py
from uni_vegas2 import *
import math
A, rnd, K = vegas2('flamingo', 1946, (232, 150, 170), .5, (250, 140, 70), dict(pera='y1', fas_or='e1', tabela='e2', rozovo='w1', perce='w2'))
fasada(A, 'fas_or', (246, 170, 110), .5, (255, 236, 220), 16, 4, 10)
# пера: вертикални неонови пера в розово и оранжево (ден — боядисани, нощ — светят)
w, h, d, g, dd, dg, _ = A.cell('pera', (240, 200, 210))
for i in range(6):
    cx = (i + .5) * w / 6; c = ((255, 90, 160), (255, 150, 60))[i % 2]
    for k in range(18):
        y = h - k * h / 18; s = 1 - k / 22; pts = [(cx, y), (cx - 26 * s, y - 30), (cx, y - 60), (cx + 26 * s, y - 30)]; dd.polygon(pts, fill=t3(c, .85)); dg.polygon(pts, fill=c); dd.line((cx, y, cx, y - 60), fill=(255, 255, 255), width=2); dg.line((cx, y, cx, y - 60), fill=(255, 240, 250), width=3)
A.put('pera', d, g)
tabela(A, 'tabela', [('PINK HERON', 'script', .62, (255, 110, 170), (255, 90, 170)), ('HOTEL · CASINO', 'goth', .22, (255, 170, 80), (255, 160, 70))], (40, 20, 40))
edno(A, 'rozovo', (236, 120, 160), (255, 80, 160)); edno(A, 'perce', (250, 170, 190), None)
A.zapishi(); webp('flamingo')
