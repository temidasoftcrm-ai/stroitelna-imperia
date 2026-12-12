# Атлас за НАШИЯ курорт „Римският дворец“ (по Caesars Palace, без имена и лога): бели кули, колони, фронтон, кипариси, фонтани. python3 nash_atlas_caesars.py
from uni_vegas import *
A, rnd, K = vegas_atlas('caesars', 1966, (236, 234, 228), .5, (246, 244, 238), krem=True); A.zapishi(); webp('caesars')
