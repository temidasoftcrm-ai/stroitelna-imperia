# Атлас за НАШИЯ Тауър Бридж (11.12.2026): готически каменни кули, шиферни покриви, сини стоманени ферми и вериги, пътят, Темза. python3 nash_atlas_towerbridge.py
from uni_atlas3 import *
R = dict(kula=(0, 0, 512, 768), kulica=(520, 0, 256, 512), kam=(784, 0, 256, 256), pokriv=(1048, 0, 256, 256), zlato=(1312, 0, 64, 64), sin=(1384, 0, 128, 128), ferma=(0, 776, 1024, 128), pat=(1048, 264, 256, 256), voda=(1312, 136, 256, 256), granit=(784, 264, 256, 256), ograda=(0, 912, 1024, 64), bial=(1520, 0, 64, 64), plaza=(1576, 136, 256, 256), dyrvo=(1048, 528, 128, 128), stvol=(1184, 528, 64, 64), fener=(1256, 528, 64, 64), sv_sin=(1328, 528, 64, 64))
A = Atlas('towerbridge', R, seed=1894); rnd = A.rnd; K = Kam(A, (200, 190, 172), ((1, .9, .72), (1, .92, .8))); T = K.T; SV = (255, 206, 130)
w, h, d, g, dd, dg = K.st('kula', 1.0, 24, 64, 4, .9)       # 20 м × 30 м: два етажа високи готически прозорци, пояси
for row, (y0, y1) in enumerate(((60, 330), (420, 700))):
    for i in range(3):
        cx = (i + .5) * w / 3; proz(dd, dg, cx - 38, y0, cx + 38, y1, T, sv=SV, t=10, ostra=True, pr=1, red=3)
    dd.rectangle((0, y1 + 22, w, y1 + 44), fill=t3(T, 1.12)); dd.line((0, y1 + 46, w, y1 + 46), fill=t3(T, .65), width=4)
[dd.rectangle((x - 14, 0, x + 14, h), fill=t3(T, 1.06)) for x in (0, w)]; K.kr('kula', d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('kulica', 1.02, 24, 64, 4, .9); [proz(dd, dg, w / 2 - 22, y, w / 2 + 22, y + 150, T, sv=SV, t=8, ostra=True) for y in (60, 300)]; dd.rectangle((0, 250, w, 266), fill=t3(T, 1.12)); K.kr('kulica', d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('kam', 1.0, 24, 64, 4, .9); K.kr('kam', d, g, (.6, .5))
w, h, d, g, dd, dg = K.st('granit', .78, 32, 64, 5, .88); K.kr('granit', d, g, (.4, .3))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((74, 82, 92)), 12, 24, 5, 3, .82); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('zlato', (206, 168, 76)); dg.rectangle((0, 0, w, h), fill=(160, 120, 50)); A.put('zlato', d, g)
SB = (70, 128, 186); WB = (236, 238, 240)
w, h, d, g, dd, dg, _ = A.cell('sin', SB); [dd.line((0, y, w, y), fill=t3(SB, .85), width=2) for y in range(0, h, 16)]; A.svetni(d, g, (0, 1), (.4, .4), ((.6, .8, 1), (.6, .8, 1))); A.put('sin', d, g)
w, h, d, g, dd, dg, _ = A.cell('ferma', (150, 170, 190))       # фермата на горните пасарели: сини пояси, бели диагонали, остъклени отвори
dd.rectangle((0, 0, w, 22), fill=SB); dd.rectangle((0, h - 22, w, h), fill=SB)
for x in range(0, w, 64): dd.rectangle((x, 0, x + 10, h), fill=SB); dd.line((x + 10, 22, x + 64, h - 22), fill=WB, width=7); dd.line((x + 10, h - 22, x + 64, 22), fill=WB, width=7); dg.rectangle((x + 12, 24, x + 62, h - 24), fill=(60, 90, 120))
dg.rectangle((0, 8, w, 14), fill=(150, 200, 255)); A.put('ferma', d, g)
w, h, d, g, dd, dg, _ = A.cell('ograda', (60, 64, 70)); dd.rectangle((0, 0, w, 10), fill=SB); [dd.rectangle((x, 10, x + 5, h), fill=SB) for x in range(0, w, 16)]; dd.rectangle((0, h - 12, w, h), fill=SB); A.put('ograda', d, g)
w, h, d, g, dd, dg, _ = A.cell('pat'); A.shum(d, np.array((92, 92, 96)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.rectangle((x, h // 2 - 3, x + 40, h // 2 + 3), fill=(220, 220, 210)) for x in range(0, w, 80)]; [dd.rectangle((0, y, w, y + 22), fill=(150, 146, 140)) for y in (0, h - 22)]; A.put('pat', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((84, 98, 90)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * .3), 200, 340, fill=(124, 136, 124), width=2) for x, y, s in zip(rnd.uniform(0, w, 50), rnd.uniform(0, h, 50), rnd.uniform(14, 40, 50))]; g.paste((14, 22, 30), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((170, 164, 152)), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put('plaza', d, g)
for n, c in (('dyrvo', (62, 104, 48)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('bial', WB); dg.rectangle((0, 0, w, h), fill=(200, 220, 255)); A.put('bial', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); A.put('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('sv_sin', (120, 170, 230)); dg.rectangle((0, 0, w, h), fill=(110, 170, 255)); A.put('sv_sin', d, g)
A.zapishi(); webp('towerbridge')
