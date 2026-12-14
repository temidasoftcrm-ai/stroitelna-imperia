# Атлас за НАШАТА кула „Skyneedle“ (по The STRAT / Stratosphere, без имена и лога): бял бетон, стъклените пояси на капсулата, червени светлини, атракциите,
#   хотелските кули в бяло и синьо, табела с НАШЕТО измислено име „SKYNEEDLE“. python3 nash_atlas_stratosphere.py
from uni_vegas2 import *
A, rnd, K = vegas2('stratosphere', 1996, (70, 110, 160), .45, (236, 238, 240), dict(beton='e1', pod_st='e2', pod_st2='e3', rampa='e4', chervena='w1', atrakcia='w2', tabela='e5', resh='e6'))
w, h, d, g, dd, dg, _ = A.cell('beton'); A.shum(d, np.array((226, 226, 222)), 20, 40, 3, 2, .96); [dd.line((x, 0, x, h), fill=(206, 206, 202), width=3) for x in range(0, w, 55)]; A.svetni(d, g, (0, 1), (.55, .35), ((.85, .9, 1),) * 2); A.put('beton', d, g)
stuklo(A, 'pod_st', (40, 70, 110), 12, 2, (220, 224, 230), .7, odr=(.6, 1.0)); stuklo(A, 'pod_st2', (60, 96, 130), 12, 3, (210, 214, 220), .55)
w, h, d, g, dd, dg, _ = A.cell('rampa', (214, 216, 220)); [dd.line((0, y, w, y), fill=(150, 152, 160), width=4) for y in range(0, h, 24)]; dd.rectangle((0, 0, w, 20), fill=(220, 40, 50)); dg.rectangle((0, 0, w, 20), fill=(255, 70, 70)); A.put('rampa', d, g)
edno(A, 'chervena', (200, 36, 40), (255, 40, 40)); edno(A, 'atrakcia', (240, 190, 40), (255, 200, 60))
tabela(A, 'tabela', [('SKYNEEDLE', 'goth', .6, (255, 255, 255), (130, 220, 255)), ('HOTEL · CASINO · TOWER', 'sans', .2, (255, 220, 120), (255, 220, 140))], (20, 40, 90))
reshetka(A, 'resh', (230, 200, 60), 44, 7, 10, True, (255, 220, 80))
A.zapishi(); webp('stratosphere')
