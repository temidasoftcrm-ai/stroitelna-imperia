# Атлас за НАШИЯ курорт „Изумрудът“ (по MGM Grand, без имена и лога): изумрудено стъкло с бели ленти. python3 nash_atlas_mgm.py
from uni_vegas import *
A, rnd, K = vegas_atlas('mgm', 1993, (40, 132, 96), .5, (226, 232, 226)); A.zapishi(); webp('mgm')
