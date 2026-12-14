# НАШИЯТ КУРОРТ „BIG TOP“ (13.12.2026; по Circus Circus, без имена, клоун и лога): цирковата шатра (Ø90 м, 38 м) в розово-бели ивици със зъбчат ръб и флагчета,
#   бели хотелски кули с розови ленти (до 35 етажа, 120 м), стълб с табела „BIG TOP“ (НАШЕ име) към булеварда (+Z).   ./vegas2.sh circus_circus
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('circus_circus', seed=1968, grub=.6); b, l = B(), B()
SC = (0.0, 70.0)
for q in (b, l):
    d = q is b; n = 24 if d else 8
    teren(q, d, (-230.0, 230.0, -240.0, 220.0), 192.0)
    for c, a, L, H, cell in (((-100.0, -120.0), PI / 2 + .3, 55, 120, 'fas_r'), ((60.0, -140.0), 0.0, 70, 96, 'fas'), ((150.0, -60.0), PI / 2, 50, 84, 'fas_r')):
        blok(q, sam_orient(rot_rect(c, a, -L, L, 11)), H, 12.0, 24, 4.0, 'pokriv', cell)
    r = (-180.0, 180.0, -90.0, 20.0); [stena(q, r, sd, 0, 16, 'podium', 1, 1, 30, 16, sluch=False) for sd in ALL]; pokriv(q, r, 16, 'pokriv', 30 if d else None)
    # шатрата: ниска стена, наклонен покрив, вдлъбнат връх, зъбчат ръб, флагчета
    konus(q, 45, 0, 45, 10, n, 'shatra2', 0, n // 2, SC)
    if d:
        vyrt(b, SC, [(46, 10), (36, 18), (24, 26), (14, 32), (6, 36), (.2, 38)], n, 'shatra', n // 2)
        for k in range(n): a0 = -2 * PI * k / n; konus(b, .2, 10, .15, 13, 3, 'bial2', 0, 1, (SC[0] + 46 * math.cos(a0), SC[1] + 46 * math.sin(a0)))
        konus(b, .4, 38, .2, 46, 4, 'bial2', 0, 1, SC); b.q([(SC[0], 43, SC[1]), (SC[0] + 5, 44, SC[1]), (SC[0] + 5, 46, SC[1]), (SC[0], 46, SC[1])], 'rozovo'); b.q([(SC[0], 46, SC[1]), (SC[0] + 5, 46, SC[1]), (SC[0] + 5, 44, SC[1]), (SC[0], 43, SC[1])], 'rozovo')
        for k in range(6): a0 = 2 * PI * k / 6 + .3; c = (SC[0] + 24 * math.cos(a0), SC[1] + 24 * math.sin(a0)); konus(b, .25, 25, .15, 31, 3, 'bial2', 0, 1, c); b.q([(c[0], 29, c[1]), (c[0] + 3, 30, c[1]), (c[0] + 3, 31, c[1]), (c[0], 31, c[1])], 'rozovo'); b.q([(c[0], 31, c[1]), (c[0] + 3, 31, c[1]), (c[0] + 3, 30, c[1]), (c[0], 29, c[1])], 'rozovo')
        kutia(b, (-12.0, 12.0, 112.0, 126.0), 0, 9, 'vhod', 'rozovo')
        # стълбът с табелата
        sx, sz = 150.0, 180.0; konus(b, 1.6, 0, 1.6, 20, 8, 'rozovo', 0, 2, (sx, sz)); lice(b, [(sx - 20, 20, sz + 1.0), (sx + 20, 20, sz + 1.0), (sx + 20, 34, sz + 1.0), (sx - 20, 34, sz + 1.0)], 'tabela', (sx, sz + 1.0), (1, 0), 40, 20, 14)
        kutia(b, (sx - 21, sx + 21, sz - .9, sz + .9), 19.5, 34.5, 'rozovo', 'rozovo'); konus(b, 6, 34.5, 0, 42, 8, 'shatra', 0, 4, (sx, sz))
        palmi(b, -220, 220, 170, 16, ((120, 180),))
    else: konus(q, 46, 10, 0, 38, n, 'shatra', 0, n // 2, SC)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 80, 480), (0, 50, -20), 32, 1400, 800), 'shatra': ((60, 25, 220), (0, 20, 70), 32, 1400, 800), 'bok': ((440, 150, -60), (0, 50, -40), 32, 1400, 800), 'otgore': ((-300, 340, -300), (0, 30, -20), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'shatra'], None, sila=1.1)
