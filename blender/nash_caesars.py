# НАШИЯТ КУРОРТ „РИМСКИЯТ ДВОРЕЦ“ (11.12.2026; по Caesars Palace, без имена и лога): две бели кули под ъгъл (V) и трета наклонена, корони с арки, храмов портик с фронтон, колонада по дъга, фонтани, кипариси и статуи.
#   ./uni.sh caesars
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('caesars', seed=1966, grub=.7); b, l = B(), B(); PI = math.pi
for q in (b, l):
    d = q is b
    # кулите: „V“ от две крила зад входа + трета кула вдясно
    for a, L, H in ((PI * .82, 92, 112), (PI * .18, 92, 112)):
        C = sam_orient(rot_rect((0.0, -40.0), a, -8, L, 12)); blok(q, C, H, 12, 24, 6, 'pokriv')
        if d: C2 = sam_orient(rot_rect((0.0, -40.0), a, 6, L - 14, 7)); blok(q, C2, H + 7, 7, 24, 7, 'pokriv', y0=H) if False else loft(b, lambda y, C2=C2: C2, [H, H + 7], 'krona', 7, kapak='pokriv', W=12)
    C = sam_orient(rot_rect((150.0, -30.0), PI * .62, -50, 50, 13)); blok(q, C, 128, 12, 24, 7, 'pokriv')
    C = sam_orient(rot_rect((-150.0, -50.0), PI * .40, -40, 40, 12)); blok(q, C, 96, 12, 24, 6, 'pokriv')
    # подиумът (казиното) и храмовият портик към +Z
    r = (-200.0, 210.0, -10.0, 40.0); [stena(q, r, sd, 0, 18, 'podium', 1, 1, 30, 18, sluch=False) for sd in ALL]; pokriv(q, r, 18, 'pokriv', 30 if d else None); pr(q, r, 0, 18, 1.0, 19.2, 'bial')
    W_, z0, z1 = 26.0, 40.0, 58.0; r = (-W_, W_, z0, z1); pokriv(q, r, 1.2, 'bial'); prosto(q, r, 0, 1.2, 'bial', ('+z', '+x', '-x'))
    for k in range(8 if d else 4): x = -W_ + 2.5 + k * (2 * W_ - 5) / ((8 if d else 4) - 1); kolona(q, (x, z1 - 2.5), 1.2, 22, 1.1, 10, kap='bial') if d else prosto(q, R_(1, 1, x, z1 - 2.5), 1.2, 22, 'kolona')
    kutia(q, (-W_ - 1, W_ + 1, z0, z1 + 1), 22, 24.5, 'bial', 'bial', dolu='bial'); dvuskat(q, (-W_ - 1.5, W_ + 1.5, z0 - 2, z1 + 1.5), 24.5, 33, 'z', 'pokriv', 10 if d else 60, 'fronton')
    # колонадата по дъга пред фонтаните
    if d:
        for s in (-1, 1):
            for k in range(9): a = PI / 2 + s * (.35 + k * .1); kolona(b, (120 * math.cos(a), -40 + 120 * math.sin(a)), 0, 9, .5, 8, kap='bial')
            P_ = [(120 * math.cos(PI / 2 + s * (.3 + k * .1)), -40 + 120 * math.sin(PI / 2 + s * (.3 + k * .1))) for k in range(10)]
            pateka(b, sam_orient(P_ + [(x * .985, -40 + (z + 40) * .985) for x, z in P_[::-1]]) if False else P_[::-1] if s > 0 else P_, 9, 10.2, 'bial', 10, (0, 1)) 
    # площадът, фонтаните, кипарисите, статуите
    r = (-260.0, 260.0, -150.0, 150.0); prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', 30 if d else None); pokriv(q, (-260.0, 260.0, 122.0, 150.0), .05, 'asf', 30 if d else None)
    for x0, x1 in ((-110.0, -40.0), (40.0, 110.0)):
        r = (x0, x1, 70.0, 100.0); prosto(q, r, .02, .8, 'bial'); pokriv(q, r, .6, 'voda')
        if d:
            for x in range(int(x0) + 6, int(x1) - 3, 8):
                for z in (78, 92): fontan(b, x, z, random.uniform(5, 8), .6, .3)
            for x in range(int(x0), int(x1) + 1, 7): kiparis(b, x, 66, random.uniform(10, 13)); kiparis(b, x, 104, random.uniform(10, 13))
    if d:
        for x in (-30, -14, 14, 30): kutia(b, R_(1.4, 1.4, x, 64), 0, 3, 'bial', 'bial'); figura(b, (x, 64), 3, 4.2, 'statuya', 6, 0, ryka=(.1, .3) if x > 0 else None)
        kutia(b, R_(3, 3, 0, 84), 0, 4, 'bial', 'bial'); konus(b, 6, .02, 6, 1, 12, 'bial', 0, 2, (0, 84)) if False else None; figura(b, (0, 84), 4, 7, 'statuya', 8, 0, ryka=(.05, .4))
        for x in range(-250, 251, 14):
            if abs(x) > 120: palma(b, x, 116, random.uniform(9, 12))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((0, 110, 480), (0, 55, 0), 32, 1400, 800), 'portik': ((40, 22, 150), (0, 18, 50), 32, 1200, 800), 'bok': ((420, 150, 100), (0, 50, -20), 32, 1400, 800), 'otgore': ((-260, 340, -300), (0, 40, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'portik'], None, sila=1.1)
