# НАШИЯТ КУРОРТ „PINK HERON“ (13.12.2026; по Flamingo, без имена и лога): три розови кули (28 етажа, 94 м) с оранжеви ленти, на ъгъла към булеварда (+Z)
#   кръгла неонова ротонда с пера, разширяваща се нагоре като перо, табела „PINK HERON“ (НАШЕ име), градина с лагуна и розови птици отзад.   ./vegas2.sh flamingo
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('flamingo', seed=1946, grub=.6); b, l = B(), B()
def ptica(q, x, z, a):
    """Розова птица на един крак (стилизирана)."""
    f = (math.cos(a), math.sin(a)); trba(q, [(x, 0, z), (x, 1.1, z)], .04, 3, 'rozovo', kap=False); trba(q, [(x - f[0] * .35, 1.25, z - f[1] * .35), (x, 1.3, z), (x + f[0] * .3, 1.4, z + f[1] * .3)], [.12, .2, .1], 5, 'perce')
    trba(q, [(x + f[0] * .3, 1.4, z + f[1] * .3), (x + f[0] * .25, 1.9, z + f[1] * .25), (x + f[0] * .45, 2.0, z + f[1] * .45)], [.05, .05, .07], 4, 'perce')
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -230.0, 200.0), 172.0)
    for c, a, L, H, cell in (((-120.0, -60.0), PI / 2 - .2, 60, 94, 'fas'), ((-10.0, -90.0), 0.0, 70, 94, 'fas_or'), ((120.0, -40.0), PI / 2 + .25, 60, 86, 'fas')):
        C = sam_orient(rot_rect(c, a, -L, L, 11)); blok(q, C, H, 12.0, 24, 4.0, 'pokriv', cell)
    r = (-190.0, 190.0, -20.0, 80.0); [stena(q, r, sd, 0, 16, 'podium', 1, 1, 30, 16, sluch=False) for sd in ALL]; pokriv(q, r, 16, 'pokriv', 30 if d else None)
    # ротондата с перата на ъгъла (Ø40 м, до 38 м, разширява се нагоре)
    RC = (120.0, 100.0); n = 20 if d else 8
    konus(q, 20, 0, 20, 18, n, 'pera', 0, 4, RC); konus(q, 20, 18, 26, 32, n, 'pera', 0, 4, RC); konus(q, 26, 32, 29, 38, n, 'rozovo', 0, 4, RC); plocha(q, krag(29, n, RC), 38, 'pokriv')
    if d:
        for k in range(10):      # перата над ротондата
            a = 2 * PI * k / 10; p0 = (RC[0] + 24 * math.cos(a), 38, RC[1] + 24 * math.sin(a)); p1 = (RC[0] + 34 * math.cos(a), 52, RC[1] + 34 * math.sin(a)); t = (-math.sin(a) * 3, 0, math.cos(a) * 3)
            P_ = [(p0[0] - t[0], p0[1], p0[2] - t[2]), (p0[0] + t[0], p0[1], p0[2] + t[2]), (p1[0] + t[0] * 1.6, p1[1], p1[2] + t[2] * 1.6), (p1[0] - t[0] * 1.6, p1[1], p1[2] - t[2] * 1.6)]; b.q(P_, 'pera', .0, .16, .3, 1); b.q(P_[::-1], 'pera', .0, .16, .3, 1)
        lice(b, [(-70.0, 17, 80.4), (10.0, 17, 80.4), (10.0, 30, 80.4), (-70.0, 30, 80.4)], 'tabela', (-30.0, 80.4), (1, 0), 80, 17, 13); kutia(b, (-71.0, 11.0, 79.2, 80.3), 16, 31, 'rozovo', 'rozovo')
        # градината с лагуната и птиците отзад
        E = sam_orient(krag(40, 18, (40.0, -170.0), .6)); plocha(b, E, .3, 'voda')
        for k in range(14): a = 2 * PI * k / 14; ptica(b, 40 + 30 * math.cos(a) * random.uniform(.6, .95), -170 + 20 * math.sin(a) * random.uniform(.6, .95), random.uniform(0, 2 * PI))
        for k in range(12): a = 2 * PI * k / 12; palma(b, 40 + 48 * math.cos(a), -170 + 30 * math.sin(a), random.uniform(8, 11))
        palmi(b, -220, 220, 150, 14, ((90, 150),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 80, 460), (0, 45, 0), 32, 1400, 800), 'rotonda': ((170, 25, 200), (110, 28, 90), 32, 1400, 800), 'bok': ((440, 140, -60), (0, 40, -40), 32, 1400, 800), 'otgore': ((-300, 340, -300), (0, 30, -20), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'rotonda'], None, sila=1.1)
