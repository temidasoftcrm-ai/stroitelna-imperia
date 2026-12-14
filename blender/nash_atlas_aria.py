# Атлас за НАШИЯ курорт „Crescendo“ (по ARIA, без имена и лога): сребристо-синьо стъкло с вертикални ребра, светли ленти. python3 nash_atlas_aria.py
from uni_vegas2 import *
A, rnd, K = vegas2('aria', 2009, (150, 170, 190), .4, (200, 210, 220), dict(stuklo_a='e1', stuklo_a2='e2', podium2='e3'))
stuklo(A, 'stuklo_a', (120, 146, 170), 16, 4, (210, 216, 226), .4); stuklo(A, 'stuklo_a2', (90, 120, 150), 16, 4, (190, 200, 214), .45)
stuklo(A, 'podium2', (70, 80, 96), 10, 2, (200, 200, 210), .7)
A.zapishi(); webp('aria')
