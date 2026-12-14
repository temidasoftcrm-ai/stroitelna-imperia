# НАШИЯТ КУРОРТ „CAMELOT CASTLE“ (13.12.2026; по Excalibur, без имена и лога): четири бели хотелски крила (28 етажа, 81 м) по две под прав ъгъл,
#   със зъбери и ъглови кули; отпред замък — каменна стена със зъбери, порта с подвижен мост над ров, много кули с конични покриви в червено, синьо и злато, знамена.
#   Лицето към булеварда (+Z).   ./vegas2.sh excalibur
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('excalibur', seed=1990, grub=.7); b, l = B(), B()
KP = ('k_cherven', 'k_sin', 'k_zlat')
def kula(q, d, c, r, H, kp, n=10):
    konus(q, r, 0, r, H, n if d else 6, 'kula_st', 0, 2, c); konus(q, r * 1.18, H, r * 1.18, H + r * .5, n if d else 6, 'zabci', 0, 3, c) if d else None
    konus(q, r * 1.22, H + (r * .5 if d else 0), 0, H + r * (2.6 if d else 2.1), n if d else 6, kp, 0, 2, c)
    if d: konus(b, .12, H + r * 2.6, .12, H + r * 2.6 + 4, 3, 'kabeli' if False else 'bial', 0, 1, c); b.q([(c[0], H + r * 2.6 + 2.2, c[1]), (c[0] + 2.8, H + r * 2.6 + 2.6, c[1]), (c[0] + 2.8, H + r * 2.6 + 4, c[1]), (c[0], H + r * 2.6 + 4, c[1])], 'zname'); b.q([(c[0], H + r * 2.6 + 4, c[1]), (c[0] + 2.8, H + r * 2.6 + 4, c[1]), (c[0] + 2.8, H + r * 2.6 + 2.6, c[1]), (c[0], H + r * 2.6 + 2.2, c[1])], 'zname')
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -230.0, 210.0), 182.0)
    # хотелските крила: две „L“ (ляво и дясно), всяко от две крила по 110 м
    for s in (-1, 1):
        cx = s * 40.0
        for a, L in ((PI if s < 0 else 0.0, 120), (-PI / 2, 120)):
            C = sam_orient(rot_rect((cx, -60.0), a, -10, L, 10)); blok(q, C, 81, 12.0, 24, 3.0, 'pokriv', 'fas')
            if d:
                e = (cx + (L - 4) * math.cos(a), -60.0 + (L - 4) * math.sin(a)); kula(b, d, e, 8, 86, KP[(s + 1) // 2])
        if d: kula(b, d, (cx, -60.0), 9, 88, 'k_cherven')
    # замъкът отпред: стена 220 × 50 м, зъбери, порта с ров
    r = (-110.0, 110.0, 30.0, 85.0); [stena(q, r, sd, 0, 24, 'kamak', 1, 1, 24, 24, sluch=False) for sd in ('-z', '+x', '-x')]; pokriv(q, r, 24, 'pokriv', 30 if d else None)
    if d:
        stena(b, r, '+z', 0, 24, 'kamak', 1, 1, 24, 24, sluch=False, a0=0, a1=95); stena(b, r, '+z', 0, 24, 'kamak', 1, 1, 24, 24, sluch=False, a0=125, a1=220); kutia(b, (-15.0, 15.0, 85.0, 86.0), 0, 24, 'vrata', 'kamak')
        prosto(b, r, 24, 28, 'zabci', ALL, .3)
        # кулите на замъка в червено, синьо и злато
        T = [(-110, 30, 9, 34), (110, 30, 9, 34), (-110, 85, 10, 40), (110, 85, 10, 40), (-20, 87, 6, 36), (20, 87, 6, 36), (-60, 86, 6, 30), (60, 86, 6, 30),
             (-40, 50, 7, 46), (40, 50, 7, 46), (0, 45, 9, 56), (-80, 55, 6, 38), (80, 55, 6, 38), (-20, 40, 5, 44), (20, 40, 5, 44)]
        for i, (x, z, rr, H) in enumerate(T): kula(b, d, (float(x), float(z)), rr, H, KP[i % 3])
        # ровът и подвижният мост
        r2 = (-120.0, 120.0, 92.0, 104.0); pokriv(b, r2, .3, 'voda', 30); prosto(b, r2, -.4, .3, 'kamak', ('+z', '-z'))
        greda(b, (0, 1, 86), (0, 1, 108), 14, 'vrata', h=.8)
        palmi(b, -220, 220, 160, 16, ((-30, 30),))
    else:
        for x, z, rr, H in ((-110, 85, 10, 40), (110, 85, 10, 40), (0, 45, 9, 56)): kula(q, d, (float(x), float(z)), rr, H, 'k_cherven')
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 90, 480), (0, 45, 0), 32, 1400, 800), 'zamak': ((70, 25, 220), (0, 35, 70), 32, 1400, 800), 'bok': ((440, 150, -40), (0, 40, -20), 32, 1400, 800), 'otgore': ((-300, 340, -300), (0, 30, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'zamak'], None, sila=1.1)
