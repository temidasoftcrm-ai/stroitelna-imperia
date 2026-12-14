# Атлас за НАШИЯ курорт „Volcano Palms“ (по The Mirage, без имена и лога): златни прозорци с бели ленти, скала и лава на вулкана, водопад, табела с НАШЕТО измислено име. python3 nash_atlas_mirage.py
from uni_vegas2 import *
A, rnd, K = vegas2('mirage', 1989, (214, 170, 80), .45, (246, 244, 238), dict(lava='w1', vodopad='w2', tabela='e1', skala2='e2'))
w, h, d, g, dd, dg, _ = A.cell('lava', (220, 90, 30)); A.shum(d, np.array((210, 80, 30)), 6, 10, 18, 8, 1); g.paste(d); A.put('lava', d, g)
w, h, d, g, dd, dg, _ = A.cell('vodopad', (220, 236, 245)); [dd.line((x, 0, x + rnd.uniform(-4, 4), h), fill=(170, 200, 220), width=2) for x in range(0, w, 6)]; dg.rectangle((0, 0, w, h), fill=(140, 190, 255)); A.put('vodopad', d, g)
w, h, d, g, dd, dg, _ = A.cell('skala2'); A.shum(d, np.array((120, 92, 76)), 14, 20, 16, 9, .85); A.svetni(d, g, (0, 1), (.9, .2), ((1, .45, .2),) * 2); A.put('skala2', d, g)
tabela(A, 'tabela', [('VOLCANO PALMS', 'serif', .6, (255, 226, 140), (255, 220, 130)), ('RESORT · CASINO', 'goth', .22, (250, 240, 220), (255, 240, 220))], (30, 60, 50))
A.zapishi(); webp('mirage')
