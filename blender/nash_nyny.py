# НАШИЯТ КУРОРТ „LIBERTY HEIGHTS“ (13.12.2026; по New York-New York, без имена и лога): силует от кули в малко — висока стъпаловидна кула със шпил (160 м),
#   кула с хромирана корона (140 м), тухлени и стъклени кули; Статуята (46 м с постамента, патина) и мост с готически кули пред тях,
#   влакче (американски хълмове) около кулите, ниски нюйоркски сгради с витрини към булеварда (+Z).   ./vegas2.sh nyny
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('nyny', seed=1997, grub=.6); b, l = B(), B()
# кулите: (център, [(полуширина x, полуширина z, до височина)], клетка, връх)
KULI = [((-10.0, -90.0), [(20, 16, 96), (15, 12, 120), (11, 9, 136), (7, 7, 146)], 'fas', 'shpil'),
        ((40.0, -70.0), [(16, 16, 84), (12, 12, 104), (9, 9, 118)], 'fas', 'korona'),
        ((-60.0, -60.0), [(18, 14, 70), (14, 11, 88)], 'fas_ny2', 'pir'),
        ((85.0, -100.0), [(16, 13, 92)], 'fas_ny3', None),
        ((-100.0, -100.0), [(18, 14, 64), (13, 10, 78)], 'fas_ny2', 'pir'),
        ((-25.0, -40.0), [(14, 12, 60), (10, 9, 72)], 'fas', None),
        ((105.0, -50.0), [(14, 12, 56)], 'fas_ny2', None),
        ((15.0, -130.0), [(22, 14, 72)], 'fas_ny3', None)]
for q in (b, l):
    d = q is b
    teren(q, d, (-200.0, 200.0, -200.0, 200.0), 172.0)
    for c, St, cell, vrah in KULI:
        zikurat(q, c, St if d or len(St) < 3 else [St[0], St[-1]], cell, 12.0, 24, 2.0); H = St[-1][2]; w = min(St[-1][0], St[-1][1])
        if vrah == 'shpil': kutia(q, R_(4, 4, *c), H, H + 6, 'krona', 'pokriv'); konus(q, 2.6, H + 6, .5, H + 14, 8 if d else 4, 'hrom', 0, 1, c); konus(q, .5, H + 14, .1, 160, 4, 'kabeli', 0, 1, c)
        elif vrah == 'korona':
            if d:
                for k in range(5): konus(b, w * (1 - k * .18), H + k * 4.5, w * (1 - (k + 1) * .18), H + (k + 1) * 4.5, 8, 'hrom', PI / 8, 4, c)
                konus(b, w * .1, H + 22.5, .1, 140, 4, 'hrom', 0, 1, c)
            else: konus(q, w, H, .1, 140, 4, 'hrom', PI / 4, 1, c)
        elif vrah == 'pir': konus(q, w * 1.3, H, 0, H + w * 1.2, 4, 'pokriv', PI / 4, 1, c)
    # ниските нюйоркски сгради към булеварда (казиното)
    r = (-150.0, 150.0, -30.0, 70.0); [stena(q, r, sd, 0, 22, 'ulica' if sd in ('+z', '+x', '-x') else 'podium', 6, 1, 18, 22, sluch=False) for sd in ALL]; pokriv(q, r, 22, 'pokriv', 30 if d else None)
    # езерото-пристанище отпред, Статуята и мостът
    r = (-170.0, 60.0, 92.0, 150.0); pokriv(q, r, .3, 'voda', 40 if d else None)
    sx, sz = -120.0, 125.0
    kutia(q, R_(9, 9, sx, sz), 0, 4, 'most_k', 'most_k'); kutia(q, R_(6, 6, sx, sz), 4, 20, 'most_k', 'bial'); kutia(q, R_(4.5, 4.5, sx, sz), 20, 22, 'bial', 'bial')
    if d: figura(b, (sx, sz), 22, 24, 'patina', 8, 0, ryka=(.04, .5)); konus(b, .9, 22 + 24 * 1.27, 1.4, 22 + 24 * 1.32, 6, 'zlato', 0, 1, (sx + 24 * .14 * -1 * 0 + 24 * .18, sz + 24 * .04)); kupol(b, (sx + 24 * .18, sz + 24 * .04), 1.0, 22 + 24 * 1.32, 2.2, 6, 'fakla', 1, LUK)
    else: konus(q, 4, 22, 1, 46, 4, 'patina', 0, 1, (sx, sz))
    # мостът (90 м) с две готически кули — пешеходен, от езерото към булеварда
    mz = 105.0; kutia(q, (-40.0, 50.0, mz - 4, mz + 4), 7, 8.2, 'bial', 'pokriv', dolu='bial')
    for tx in (-20.0, 30.0):
        r = R_(3.5, 6, tx, mz)
        if d:
            for sd in ('+x', '-x'): arkada(b, r, sd, 0, 26, [(6, 3, 16, 8.2)], 'most_k', 12, 8, 7, 'most_k', None, 0, True, None)
            prosto(b, r, 0, 26, 'most_k', ('+z', '-z')); pokriv(b, r, 26, 'most_k')
        else: kutia(q, r, 0, 26, 'most_k', 'most_k')
    if d:
        for s in (-1, 1):
            z = mz + s * 3.6; P_ = [(-40.0, 8.2), (-20.0, 25.5), (5.0, 10.5), (30.0, 25.5), (50.0, 8.2)]
            ky = lambda x: next(y0 + (y1 - y0) * (x - x0) / (x1 - x0) - 2.5 * math.sin(PI * (x - x0) / (x1 - x0)) for (x0, y0), (x1, y1) in zip(P_, P_[1:]) if x0 <= x <= x1)
            X = [x * 2.5 - 40 for x in range(37)]; [greda(b, (x0, ky(x0), z), (x1, ky(x1), z), .35, 'kabeli') for x0, x1 in zip(X, X[1:])]      # носещите въжета
            for x in range(-36, 50, 4): greda(b, (x, 8.2, z), (x, ky(x), z), .12, 'kabeli')      # окачвачите
    # влакчето: затворена пътека около кулите, хълмове до 62 м, подпори
    if d:
        N = 120; P_ = []
        for k in range(N):
            t = 2 * PI * k / N; x = 150 * math.cos(t); z = -70 + 95 * math.sin(t) + 18 * math.sin(3 * t)
            y = 24 + 18 * math.sin(4 * t) + 20 * max(0, math.sin(t + 2.0)) ** 3; P_.append((x, y, z))
        P_.append(P_[0]); trba(b, P_, .9, 4, 'vlakche', 1, kap=False, el=.5)
        for k in range(0, N, 4): x, y, z = P_[k]; greda(b, (x, 0, z), (x, y - .5, z), .6, 'kabeli')
        for k in (10, 11, 12, 13): x, y, z = P_[k]; kutia(b, R_(1.2, 1.2, x, z), y + .4, y + 2, 'vlakche', 'vlakche')      # вагоните
        palmi(b, -190, 190, 162, 16, ((-175, 65),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 80, 480), (0, 60, -30), 32, 1400, 800), 'statuya': ((-60, 30, 230), (-100, 30, 110), 32, 1400, 800), 'silue': ((-60, 40, 300), (0, 80, -60), 30, 900, 1200),
         'bok': ((420, 150, -40), (0, 60, -40), 32, 1400, 800), 'otgore': ((-300, 360, -300), (0, 40, -40), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'statuya'], None, sila=1.1)
