# НАШАТА КУЛА „SKYNEEDLE“ (13.12.2026; по The STRAT / Stratosphere, без имена и лога): 350 м — бетонен ствол с три ребра-крака, многоетажна капсула (255–292 м)
#   със стъклени пояси, „шушулка“-мачта до 350 м с кулата на атракцията за изстрелване, две въртящи се рамена встрани, червени сигнални светлини;
#   отдолу казино с табела „SKYNEEDLE“ (НАШЕ име) към булеварда (+Z) и две хотелски кули.   ./vegas2.sh stratosphere
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('stratosphere', seed=1996, grub=.6); b, l = B(), B()
C = (0.0, 30.0)
for q in (b, l):
    d = q is b; n = 16 if d else 8
    teren(q, d, (-200.0, 200.0, -200.0, 200.0), 172.0)
    # стволът: кръгло ядро + три ребра, които се стесняват нагоре
    konus(q, 9, 0, 8, 256, n, 'beton', 0, 4, C)
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3; Lf = lambda y: 26 - 15 * (y / 250) ** .7
        loft(q, lambda y, a=a: sam_orient(rot_rect(C, a, 4, Lf(y), 3.2 - 1.2 * y / 250)), [0, 30, 70, 130, 190, 250] if d else [0, 120, 250], 'beton', 260, kapak='beton')
    # капсулата: (радиус долу, y долу, радиус горе, y горе, клетка)
    POD = [(8.5, 250, 20, 260, 'beton'), (22, 260, 24, 268, 'pod_st'), (24, 268, 24.5, 271, 'beton'), (25, 271, 25, 279, 'pod_st'), (25, 279, 21, 282, 'beton'), (21, 282, 21, 287, 'pod_st2'), (21, 287, 17, 289, 'beton'), (16, 289, 16, 291, 'rampa'), (16, 291, 7, 294, 'beton')]
    for r0, y0, r1, y1, c in (POD if d else [(8.5, 250, 24, 262, 'beton'), (24, 262, 24, 288, 'pod_st'), (24, 288, 6, 294, 'beton')]): konus(q, r0, y0, r1, y1, n * 2 if d else n, c, 0, 6 if c.startswith('pod') else 3, C)
    # „шушулката“: мачтата до 350 м с кулата на атракцията (решетка) и червени светлини
    konus(q, 3.2, 294, 2.2, 340, 8 if d else 4, 'bial', 0, 1, C); konus(q, 2.2, 340, .2, 350, 8 if d else 4, 'chervena', 0, 1, C)
    if d:
        konus(b, 6, 294, 6, 336, 6, 'resh', 0, 6, C); konus(b, 6, 336, 3, 338, 6, 'atrakcia', 0, 6, C)
        for i in range(6): a = i * PI / 3; kutia(b, R_(.9, .9, C[0] + 6.6 * math.cos(a), C[1] + 6.6 * math.sin(a)), 300 + (i % 3) * 10, 303 + (i % 3) * 10, 'atrakcia', 'atrakcia')      # седалките
        for y in (258, 300, 320, 345): kupol(b, (C[0], C[1] + (2.4 if y > 300 else 21)), .7, y, 1.2, 4, 'chervena', 1, SFERA[::2])
        # двете рамена над ръба (люлка и въртележка)
        greda(b, (C[0] + 12, 292, C[1]), (C[0] + 36, 296, C[1]), 2.2, 'atrakcia', h=1.6); kutia(b, R_(2.5, 3, C[0] + 36, C[1]), 291, 294, 'chervena', 'chervena')
        greda(b, (C[0] - 8, 292, C[1] - 8), (C[0] - 26, 300, C[1] - 26), 1.8, 'atrakcia'); konus(b, 5, 296, 5, 297.5, 8, 'chervena', 0, 2, (C[0] - 26, C[1] - 26))
    # основата: казино (кръгло) с табела и две хотелски кули отзад
    konus(q, 46, 0, 44, 18, 24 if d else 8, 'podium', 0, 8, C); plocha(q, krag(44, 24 if d else 8, C), 18, 'pokriv')
    if d: lice(b, [(-22.0, 19, 80.5), (22.0, 19, 80.5), (22.0, 29, 80.5), (-22.0, 29, 80.5)], 'tabela', (0, 80.5), (1, 0), 44, 19, 10); kutia(b, (-22.5, 22.5, 79.6, 80.4), 18.5, 29.5, 'chervena', 'chervena'); r = (-30.0, 30.0, 70.0, 92.0); kutia(b, r, 0, 8, 'vhod', 'pokriv')
    for x in (-110.0, 110.0): Ct = sam_orient(rot_rect((x, -90.0), PI / 2 + (.35 if x < 0 else -.35), -50, 50, 12)); blok(q, Ct, 96 if x < 0 else 84, 12.0, 24, 4.0, 'pokriv', 'fas')
    r = (-150.0, 150.0, -140.0, -30.0); kutia(q, r, 0, 16, 'podium', 'pokriv')
    if d: palmi(b, -190, 190, 160, 14, ((-35, 35),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((0, 150, 760), (0, 175, 0), 30, 900, 1400), 'kapsula': ((140, 320, 200), (0, 285, 30), 30, 1400, 900), 'baza': ((80, 40, 320), (0, 40, 0), 32, 1400, 800),
         'otgore': ((-260, 420, -260), (0, 120, 0), 26, 1000, 1200)}
    snimki(o0, o1, V, ['cyala', 'kapsula'], None, sila=1.1)
