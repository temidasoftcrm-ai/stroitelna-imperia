# НАШИЯТ КУРОРТ „VOLCANO PALMS“ (13.12.2026; по The Mirage, без имена и лога): кула „Y“ (30 етажа, 104 м) със златни прозорци и бели ленти, стъпаловидни краища,
#   по-висок център; отпред лагуна с вулкан (скала, лава нощем свети, водопад), палми, табела „VOLCANO PALMS“ (НАШЕ име) към булеварда (+Z).   ./vegas2.sh mirage
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('mirage', seed=1989, grub=.4, metal=.1); b, l = B(), B()
TC = (0.0, -70.0); ST = [(0, 52, 98), (52, 60, 90), (60, 68, 80)]
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -200.0, 220.0), 192.0)
    kula_y(q, TC, -PI / 2, ST if d else [(0, 68, 98)], 12.0, HF=12.0, W=24, krona=4.0)
    konus(q, 16, 0, 16, 104, 6, 'fas', PI / 6, 6, TC) if not d else (loft(b, lambda y: krag(15, 6, TC, 1, PI / 6)[::-1] if False else sam_orient(krag(15, 6, TC, 1, PI / 6)), [0] + list(range(12, 100, 12)) + [100], 'fas', 12, W=24), loft(b, lambda y: sam_orient(krag(15, 6, TC, 1, PI / 6)), [100, 104], 'krona', 4, kapak='pokriv', W=24))
    r = (-170.0, 170.0, -40.0, 50.0); [stena(q, r, sd, 0, 16, 'podium', 1, 1, 30, 16, sluch=False) for sd in ALL]; pokriv(q, r, 16, 'pokriv', 30 if d else None)
    # лагуната с вулкана
    E = sam_orient(krag(95, 24 if d else 8, (0.0, 120.0), .55)); plocha(q, E, .3, 'voda')
    VC = (-30.0, 118.0)
    if d:
        pateka(b, E, .02, .7, 'skala', 12, (0, .2), True)
        konus(b, 26, .3, 14, 9, 10, 'skala2', 0, 3, VC, kz=.7); konus(b, 14, 9, 6, 17, 10, 'skala2', 0, 2, VC, kz=.7); konus(b, 6, 17, 4.5, 19.5, 10, 'skala2', 0, 2, VC, kz=.7); plocha(b, krag(4.6, 10, VC, .7), 18.6, 'lava')
        for k in range(5): a = -PI / 2 + PI * (k + .5) / 5 * .8; trba(b, [(VC[0] + 5 * math.cos(a), 19, VC[1] + 3.5 * math.sin(a) + 2), (VC[0] + 13 * math.cos(a), 10, VC[1] + 9 * math.sin(a) + 3), (VC[0] + 22 * math.cos(a), 1, VC[1] + 15 * math.sin(a) + 3)], [1.2, .9, .5], 4, 'lava')      # потоци лава
        konus(b, 10, .3, 3, 12, 8, 'skala2', 0, 2, (35.0, 115.0)); b.q([(33.0, .4, 121.6), (40.0, .4, 121.2), (37.0, 11, 117.4), (33.0, 11, 117.8)], 'vodopad')
        for k in range(18): a = 2 * PI * k / 18; palma(b, 104 * math.cos(a), 120 + 58 * math.sin(a), random.uniform(10, 14))
        for x in (-60, -40, 50, 70): palma(b, x, 112 + random.uniform(-6, 6), random.uniform(9, 12))
        kutia(b, (110.0, 112.0, 180.0, 184.0), 0, 12, 'zlato', 'zlato'); kutia(b, (150.0, 152.0, 180.0, 184.0), 0, 12, 'zlato', 'zlato'); lice(b, [(108.0, 12, 182.0), (154.0, 12, 182.0), (154.0, 26, 182.0), (108.0, 26, 182.0)], 'tabela', (131.0, 182.0), (1, 0), 46, 12, 14)
        b.q([(154.0, 12, 181.9), (108.0, 12, 181.9), (108.0, 26, 181.9), (154.0, 26, 181.9)], 'zlato'); kutia(b, (107.0, 155.0, 181.0, 183.0), 26, 27.5, 'zlato', 'zlato')
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 80, 480), (0, 45, 0), 32, 1400, 800), 'vulkan': ((30, 18, 220), (-20, 12, 115), 32, 1400, 800), 'bok': ((440, 140, -40), (0, 40, -20), 32, 1400, 800), 'otgore': ((-300, 340, -300), (0, 30, 20), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'vulkan'], None, sila=1.1)
