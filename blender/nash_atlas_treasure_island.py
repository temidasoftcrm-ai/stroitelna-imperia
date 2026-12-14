# Атлас за НАШИЯ курорт „Corsair Cove“ (по Treasure Island, без имена и лога): фасада в цвят пясък-сьомга, дърво и платна на корабите, карибски къщи, табела с НАШЕТО измислено име.
#   python3 nash_atlas_treasure_island.py
from uni_vegas2 import *
A, rnd, K = vegas2('treasure_island', 1993, (222, 170, 140), .5, (240, 226, 210), dict(darvo='w1', platno='e1', kashti='y', tabela='e2', cheren='w2', skala2='e3'))
w, h, d, g, dd, dg, _ = A.cell('darvo', (110, 70, 40)); [dd.line((0, y, w, y), fill=(80, 50, 30), width=3) for y in range(0, h, 12)]; A.svetni(d, g, (0, 1), (.3, .2)); A.put('darvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('platno', (236, 228, 206)); [dd.line((x, 0, x, h), fill=(210, 200, 176), width=3) for x in range(0, w, 40)]; [dd.line((0, y, w, y), fill=(214, 204, 180), width=2) for y in range(0, h, 60)]; A.svetni(d, g, (0, 1), (.35, .25)); A.put('platno', d, g)
w, h, d, g, dd, dg, _ = A.cell('kashti'); C = ((220, 140, 90), (120, 170, 160), (230, 200, 120), (170, 110, 90), (210, 180, 150), (140, 120, 170))
for i, c in enumerate(C):
    x0 = i * w / 6; dd.rectangle((x0, 0, x0 + w / 6, h), fill=c)
    for f in range(3):
        for j in range(3): x = x0 + 24 + j * 56; y = 50 + f * 130; dd.rectangle((x, y, x + 28, y + 70), fill=(60, 50, 44)); rnd.random() < .6 and dg.rectangle((x, y, x + 28, y + 70), fill=(255, 196, 120)); dd.rectangle((x - 8, y, x - 2, y + 70), fill=(80, 110, 90)); dd.rectangle((x + 30, y, x + 36, y + 70), fill=(80, 110, 90))
    dd.rectangle((x0, 0, x0 + w / 6, 20), fill=t3(c, .7))
A.put('kashti', d, g)
tabela(A, 'tabela', [('CORSAIR COVE', 'book', .6, (250, 220, 150), (255, 210, 130)), ('HOTEL · CASINO', 'goth', .22, (240, 230, 210), (255, 240, 220))], (60, 36, 24))
edno(A, 'cheren', (30, 28, 30), None)
w, h, d, g, dd, dg, _ = A.cell('skala2'); A.shum(d, np.array((150, 120, 96)), 14, 20, 14, 8, .85); A.svetni(d, g, (0, 1), (.5, .3)); A.put('skala2', d, g)
A.zapishi(); webp('treasure_island')
