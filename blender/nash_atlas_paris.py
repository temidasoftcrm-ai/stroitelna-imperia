# Атлас (RGBA — решетката на кулата с алфа) за НАШИЯ курорт „Belle Époque“ (по Paris Las Vegas, без имена и лога): кремава кула с мансарди, бронзова решетка,
#   каменна арка с фриз, фасада тип Лувър/Опера, балон-табела с НАШЕТО измислено име „BELLE ÉPOQUE“. python3 nash_atlas_paris.py
from uni_vegas2 import *
A, rnd, K = vegas2('paris', 1999, (226, 212, 184), .5, (238, 230, 214), dict(resh='y1', mansard='e1', luvr='e2', arka_k='e3', balon='y2', tabela='e4', chervena='w1'), krem=True, alfa=True)
reshetka(A, 'resh', (118, 92, 66), 46, 8, 12, True, (255, 196, 110))
w, h, d, g, dd, dg, _ = A.cell('mansard', (78, 90, 104)); A.shum(d, np.array((78, 90, 104)), 6, 12, 4, 3, .9)
for i in range(8): cx = (i + .5) * w / 8; dd.rectangle((cx - 16, 90, cx + 16, h - 30), fill=(232, 222, 200)); dd.polygon([(cx - 22, 92), (cx, 60), (cx + 22, 92)], fill=(232, 222, 200)); dd.rectangle((cx - 10, 100, cx + 10, h - 36), fill=(50, 60, 70)); rnd.random() < .5 and dg.rectangle((cx - 10, 100, cx + 10, h - 36), fill=(255, 210, 140))
dd.rectangle((0, h - 24, w, h), fill=(232, 222, 200)); dd.rectangle((0, 0, w, 10), fill=(200, 170, 90)); A.put('mansard', d, g)
# luvr: класическа фасада — рустика долу, двойни колони, високи прозорци с фронтончета, балюстрада
w, h, d, g, dd, dg, _ = A.cell('luvr'); KR = np.array((230, 218, 192)); A.shum(d, KR, 10, 30, 3, 2, .95); dd = ImageDraw.Draw(d)
for y in range(h - 80, h, 16): dd.line((0, y, w, y), fill=t3(KR, .8), width=2)
for i in range(6):
    cx = (i + .5) * w / 6; proz(dd, dg, cx - 16, 70, cx + 16, 170, KR, (60, 66, 72), (255, 210, 140), 5); dd.polygon([(cx - 24, 66), (cx, 48), (cx + 24, 66)], fill=t3(KR, 1.1))
    proz(dd, dg, cx - 14, h - 70, cx + 14, h - 6, KR, (60, 54, 48), (255, 200, 120), 4)
for i in range(7): x = i * w / 6; [dd.rectangle((x + o - 5, 40, x + o + 5, h - 84), fill=t3(KR, 1.12)) for o in (-8, 8)]
dd.rectangle((0, 26, w, 40), fill=t3(KR, 1.12)); [dd.ellipse((x + 2, 4, x + 10, 24), fill=t3(KR, .85)) for x in range(0, w, 12)]; A.svetni(d, g, (0, 1), (.6, .4), ((1, .9, .7),) * 2, np.asarray(g).sum(2) < 60); A.put('luvr', d, g)
w, h, d, g, dd, dg = K.st('arka_k', 1.0, 200, 200, 1); relef(d, lambda dr: (dr.rectangle((0, 40, w, 120), fill=150), tylpa(dr, w, h, 116, 70, 7, rnd), dr.rectangle((0, 0, w, 26), fill=230), dr.rectangle((0, 132, w, 142), fill=230)), 3); K.kr('arka_k', d, g, (.9, .8))
# балонът: сини и златни ивици, по средата бял пояс с НАШЕТО измислено име (повтаря се два пъти около балона)
w, h, d, g, dd, dg, _ = A.cell('balon', (40, 60, 150))
for i in range(16): c = ((40, 60, 150), (230, 190, 80))[i % 2]; dd.rectangle((i * w / 16, 0, (i + 1) * w / 16, h), fill=c); dg.rectangle((i * w / 16, 0, (i + 1) * w / 16, h), fill=t3(c, .5))
dd.rectangle((0, h * .38, w, h * .62), fill=(250, 246, 236)); dg.rectangle((0, h * .38, w, h * .62), fill=(60, 40, 30))
for cx in (w * .25, w * .75): pishi(dd, 'BELLE ÉPOQUE', 'serif', cx, h * .5, w * .46, h * .2, (200, 30, 40)); pishi(dg, 'BELLE ÉPOQUE', 'serif', cx, h * .5, w * .46, h * .2, (255, 80, 90))
A.put('balon', d.convert('RGBA'), g)
tabela(A, 'tabela', [('BELLE ÉPOQUE', 'serif', .55, (250, 236, 200), (255, 230, 170)), ('HÔTEL · CASINO', 'goth', .22, (230, 200, 130), (255, 210, 140))], (40, 46, 70))
edno(A, 'chervena', (170, 40, 46), (200, 50, 60))
A.zapishi(); webp('paris')
