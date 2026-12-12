# Атлас за НАШАТА Скайтри (11.12.2026): бяла стоманена решетка (синкаво-бяла), стъклените наблюдателни площадки, комплексът в основата, реката. python3 nash_atlas_skytree.py
from uni_atlas2 import *
R = dict(resh=(0, 0, 512, 1024), staklo=(520, 0, 512, 256), bial=(520, 264, 256, 256), kompleks=(520, 528, 512, 256), plaza=(1040, 0, 256, 256), voda=(1040, 264, 256, 256), dyrvo=(1040, 528, 128, 128), stvol=(1176, 528, 64, 64), avia=(1248, 528, 64, 64), pokriv=(1304, 0, 256, 256), svetlo=(1304, 264, 64, 64), asf=(1304, 336, 256, 256))
A = Atlas('skytree', R, seed=634); rnd = A.rnd; WB = (226, 234, 240)
w, h, d, g, dd, dg, _ = A.cell('resh', (54, 62, 72))         # 20 м × 40 м решетка: колони, хоризонтали, диагонали; нощем синкаво сияние
for x in range(0, w + 1, 128): dd.rectangle((x - 9, 0, x + 9, h), fill=WB); dg.rectangle((x - 9, 0, x + 9, h), fill=(80, 140, 220))
for y in range(0, h + 1, 128): dd.rectangle((0, y - 6, w, y + 6), fill=t3(WB, .94))
for y in range(0, h, 128):
    for x in range(0, w, 128): dd.line((x, y, x + 128, y + 128), fill=t3(WB, .9), width=8); dd.line((x + 128, y, x, y + 128), fill=t3(WB, .9), width=8)
a = np.asarray(d).astype(np.float32); a[..., :] *= np.linspace(1.04, .96, h)[:, None, None]; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.put('resh', d, g)
w, h, d, g, dd, dg, _ = A.cell('staklo', (120, 150, 172)); [dd.line((x, 0, x, h), fill=WB, width=4) for x in range(0, w, 32)]; [dd.rectangle((0, y, w, y + 8), fill=WB) for y in (0, h // 3, 2 * h // 3, h - 8)]; dg.rectangle((0, 8, w, h - 8), fill=(200, 220, 255)); [dg.rectangle((0, y, w, y + 8), fill=(30, 30, 40)) for y in (h // 3, 2 * h // 3)]; A.put('staklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('bial', WB); [dd.line((0, y, w, y), fill=t3(WB, .9), width=3) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.5, .5), ((.6, .8, 1),) * 2); A.put('bial', d, g)
w, h, d, g, dd, dg, _ = A.cell('kompleks', (186, 190, 194)); [(dd.rectangle((x + 4, y + 10, x + 60, y + 54), fill=(96, 118, 136)), rnd.random() < .6 and dg.rectangle((x + 4, y + 10, x + 60, y + 54), fill=(255, 226, 170))) for x in range(0, w, 64) for y in range(0, h, 64)]; A.put('kompleks', d, g)
for n, c in (('plaza', (180, 176, 168)), ('pokriv', (140, 146, 150)), ('asf', (86, 86, 90))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((58, 96, 104)), 256, 256, 1, 4, 1); g.paste((14, 30, 44), (0, 0, w, h)); A.put('voda', d, g)
for n, c in (('dyrvo', (60, 104, 52)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (250, 250, 250)); dg.rectangle((0, 0, w, h), fill=(200, 230, 255)); A.put('svetlo', d, g)
A.zapishi(); webp('skytree')
