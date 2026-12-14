# НАШИЯТ КУРОРТ „GOLDEN LOTUS“ (13.12.2026; по Mandalay Bay, без имена и лога): златна стъклена кула „Y“ (43 етажа, 145 м) със стъпаловидни краища на крилата,
#   втора златна плоча вдясно, подиум с табела „GOLDEN LOTUS“ (НАШЕ име) към булеварда (+Z), плаж с вълнов басейн и палми отзад.   ./vegas2.sh mandalay_bay
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('mandalay_bay', seed=1999, grub=.25, metal=.15); b, l = B(), B()
TC = (-30.0, -40.0)
ST = [(0, 46, 145), (46, 54, 136), (54, 62, 125), (62, 70, 112), (70, 78, 96)]
for q in (b, l):
    d = q is b
    teren(q, d, (-240.0, 240.0, -240.0, 200.0), 172.0)
    kula_y(q, TC, PI / 2 + PI / 3, ST if d else [(0, 78, 145)], 13.0, HF=12.0, W=24, krona=4.0)
    C = sam_orient(rot_rect((150.0, -80.0), PI / 2 + .15, -55, 55, 11)); blok(q, C, 128, 12.0, 24, 4.0, 'pokriv', 'fas3')
    r = (-200.0, 210.0, 50.0, 120.0); [stena(q, r, sd, 0, 18, 'podium', 1, 1, 30, 18, sluch=False) for sd in ALL]; pokriv(q, r, 18, 'pokriv', 30 if d else None)
    if d:
        pr(b, r, 0, 18, 1.2, 19.5, 'zlato'); r2 = (-40.0, 40.0, 120.0, 132.0); kutia(b, r2, 0, 9, 'vhod', 'zlato'); konus(b, 50, 9, 0, 16, 4, 'krov_tr', PI / 4, 4, (0.0, 126.0), kx=.6, kz=.18)
        lice(b, [(-30.0, 19.5, 120.3), (30.0, 19.5, 120.3), (30.0, 31.5, 120.3), (-30.0, 31.5, 120.3)], 'tabela', (0, 120.3), (1, 0), 60, 19.5, 12); kutia(b, (-31.0, 31.0, 119.0, 120.2), 19, 32, 'zlato', 'zlato')
        # плажът с вълновия басейн отзад
        E = sam_orient(krag(60, 20, (60.0, -190.0), .5)); plocha(b, sam_orient(krag(78, 20, (60.0, -190.0), .55)), .05, 'pyasak'); plocha(b, E, .25, 'voda')
        for k in range(14): a = 2 * PI * k / 14; palma(b, 60 + 86 * math.cos(a), -190 + 50 * math.sin(a), random.uniform(9, 12))
        palmi(b, -230, 230, 150, 14, ((-45, 45),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 100, 520), (0, 70, 0), 32, 1400, 800), 'vhod': ((60, 25, 240), (0, 30, 110), 32, 1400, 800), 'bok': ((460, 150, -100), (0, 70, -40), 32, 1400, 800), 'otgore': ((-300, 380, -320), (0, 40, -40), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'vhod'], None, sila=1.1)
