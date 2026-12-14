# Атлас за НАШИЯ курорт „Golden Lotus“ (по Mandalay Bay, без имена и лога): златно стъкло с тънки ленти, пясък и вълнов басейн, табела с НАШЕТО измислено име. python3 nash_atlas_mandalay_bay.py
from uni_vegas2 import *
A, rnd, K = vegas2('mandalay_bay', 1999, (206, 164, 74), .45, (180, 140, 60), dict(pyasak='e1', tabela='e2', krov_tr='w1', fas3='e3'))
edno(A, 'pyasak', (226, 206, 160), None, (8, 8, 8, 3), (.3, .2)); edno(A, 'krov_tr', (110, 70, 44), None, (8, 8, 8, 3))
stuklo(A, 'fas3', (200, 160, 80), 16, 4, (150, 116, 50), .45)
tabela(A, 'tabela', [('GOLDEN LOTUS', 'serif', .58, (255, 220, 120), (255, 210, 120)), ('RESORT · CASINO', 'goth', .22, (250, 240, 220), (255, 240, 210))], (60, 40, 30))
A.zapishi(); webp('mandalay_bay')
