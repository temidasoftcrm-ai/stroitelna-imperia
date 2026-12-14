# Атлас за НАШИЯ курорт „Promenade & Sky Wheel“ (по The LINQ + High Roller, без имена и лога): бяло-синя хотелска плоча, магазините на алеята, бял обръч,
#   стъклени капсули (синьо нощем), табели с НАШИ имена. python3 nash_atlas_linq.py
from uni_vegas2 import *
A, rnd, K = vegas2('linq', 2014, (90, 130, 180), .45, (240, 242, 246), dict(obrach='w1', kapsula='e1', magazini='y', tabela='e2', tabela2='e3', beton='e4', kabeli='w2'))
edno(A, 'obrach', (238, 240, 244), (40, 120, 255), (8, 8, 4, 2))
w, h, d, g, dd, dg, _ = A.cell('kapsula', (130, 180, 210)); [dd.line((x, 0, x, h), fill=(230, 236, 240), width=6) for x in range(0, w, 55)]; dd.rectangle((0, 0, w, 30), fill=(230, 236, 240)); dd.rectangle((0, h - 30, w, h), fill=(230, 236, 240)); dg.rectangle((0, 30, w, h - 30), fill=(60, 140, 255)); A.put('kapsula', d, g)
w, h, d, g, dd, dg, _ = A.cell('magazini'); C = ((60, 60, 70), (200, 190, 170), (150, 70, 60), (230, 230, 230), (70, 90, 120), (190, 120, 60))
NAD = ('SHOES', 'TACOS', 'BURGERS', 'GELATO', 'SPORTS BAR', 'CANDY')
for i, c in enumerate(C):
    x0 = i * w / 6; dd.rectangle((x0, 0, x0 + w / 6, h), fill=c); dd.rectangle((x0 + 12, h - 220, x0 + w / 6 - 12, h), fill=(40, 46, 56)); dg.rectangle((x0 + 12, h - 220, x0 + w / 6 - 12, h), fill=(255, 220, 170))
    dd.rectangle((x0 + 8, h - 280, x0 + w / 6 - 8, h - 230), fill=(20, 20, 24)); pishi(dd, NAD[i], 'sans', x0 + w / 12, h - 255, w / 6 - 30, 30, (255, 230, 170)); pishi(dg, NAD[i], 'sans', x0 + w / 12, h - 255, w / 6 - 30, 30, ((255, 90, 160), (90, 220, 255), (255, 200, 80))[i % 3])
    for j in range(3): x = x0 + 22 + j * 58; dd.rectangle((x, 40, x + 34, 150), fill=(50, 56, 66)); rnd.random() < .5 and dg.rectangle((x, 40, x + 34, 150), fill=(255, 210, 150))
A.put('magazini', d, g)
tabela(A, 'tabela', [('SKY WHEEL', 'goth', .55, (255, 255, 255), (90, 200, 255)), ('OBSERVATION WHEEL', 'sans', .2, (200, 230, 255), (150, 220, 255))], (20, 40, 80))
tabela(A, 'tabela2', [('THE PROMENADE', 'goth', .55, (255, 230, 170), (255, 120, 200)), ('HOTEL · SHOPS · DINING', 'sans', .2, (255, 255, 255), (255, 240, 220))], (40, 30, 50))
w, h, d, g, dd, dg, _ = A.cell('beton'); A.shum(d, np.array((214, 214, 210)), 20, 40, 3, 2, .96); A.svetni(d, g, (0, 1), (.4, .3), ((.8, .9, 1),) * 2); A.put('beton', d, g)
edno(A, 'kabeli', (200, 204, 210), (40, 110, 230))
A.zapishi(); webp('linq')
