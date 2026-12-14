# НАШИЯТ КУРОРТ „BELLE ÉPOQUE“ (13.12.2026; по Paris Las Vegas, без имена и лога): кремава кула „Y“ с мансарди (33 етажа, 106 м), половин Айфелова кула (1:2, 165 м)
#   с бронзова ажурна решетка (алфа, двустранна), чиито крака минават през казиното, Триумфална арка (2/3, 33 м), балон-табела с НАШЕТО измислено име „BELLE ÉPOQUE“,
#   фасада тип Лувър/Опера към булеварда (+Z), фонтан.   ./vegas2.sh paris
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('paris', alfa=True, dvustr=True, seed=1999, grub=.7); b, l = B(), B()
TC = (0.0, -125.0); EC = (55.0, 30.0)
def ayfel(q, d, c):
    """Половин Айфелова кула: 4 крака до 58 м, две платформи, ствол до 138 м, шпил до 165 м; решетката е клетка 'resh' (алфа)."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            K = lambda y, sx=sx, sz=sz: kvadrat((c[0] + sx * (25 - 17.5 * y / 58), c[1] + sz * (25 - 17.5 * y / 58)), 6.5 - 3 * y / 58, 6.5 - 3 * y / 58)
            loft(q, K, list(range(0, 58, 6)) + [58] if d else [0, 29, 58], 'resh', 6 if d else 29)
    for y0, y1, hw in ((27.5, 30.5, 19.5), (56.5, 59, 11)): kutia(q, R_(hw, hw, *c), y0, y1, 'resh', 'pokriv', dolu='pokriv')
    H = [58] + list(range(60, 138, 6)) + [138] if d else [58, 100, 138]; K = lambda y: kvadrat(c, 4.2 + 6 * math.exp(-(y - 58) / 30), 4.2 + 6 * math.exp(-(y - 58) / 30)); loft(q, K, H, 'resh', 6 if d else 200)
    kutia(q, R_(5.5, 5.5, *c), 138, 141, 'resh', 'pokriv', dolu='pokriv'); konus(q, 2.4, 141, 1.2, 150, 4, 'resh', PI / 4, 1, c); konus(q, .8, 150, .15, 165, 4, 'zlato', PI / 4, 1, c)
    if d:      # арките между краката под първата платформа
        for sd in range(4):
            a = sd * PI / 2; ca, sa = math.cos(a), math.sin(a); N = 10; P_ = []
            for k in range(N + 1):
                t = k / N; u = -17 + 34 * t; y = 9 + 15 * math.sin(PI * t); r = 20.5 - 5 * math.sin(PI * t) * 0
                P_.append((c[0] + u * -sa + r * ca, y, c[1] + u * ca + r * sa))
            for p0, p1 in zip(P_, P_[1:]): q.q([p0, p1, (p1[0], p1[1] + 2.2, p1[2]), (p0[0], p0[1] + 2.2, p0[2])], 'resh', 0, 1, 0, .4)
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -220.0, 215.0), 182.0)
    # кулата: три крила с мансарден покрив и пирамидки в краищата
    for i in range(3):
        a = -PI / 2 + i * 2 * PI / 3; C = sam_orient(rot_rect(TC, a, 0, 62, 13)); blok(q, C, 96, 12.0, 24, 2.0, 'pokriv', 'fas')
        C2 = sam_orient(rot_rect(TC, a, 0, 61, 12)); loft(q, lambda y, C2=C2: C2, [96, 104], 'mansard', 8, W=24); plocha(q, C2, 104, 'pokriv')
        if d: c = (TC[0] + 56 * math.cos(a), TC[1] + 56 * math.sin(a)); konus(b, 9, 104, 0, 112, 4, 'mansard', a + PI / 4, 4, c); kupol(b, c, .4, 112, 1.5, 4, 'zlato', 1, SFERA[::2])
    # казиното с фасада тип Лувър/Опера и централен павилион с купол
    r = (-160.0, 170.0, -45.0, 80.0); [stena(q, r, sd, 0, 20, 'luvr' if sd == '+z' else 'podium', 1, 1, 28, 20, sluch=False) for sd in ALL]; pokriv(q, r, 20, 'pokriv', 30 if d else None)
    if d: pr(b, r, 0, 20, 1.0, 21.5, 'mansard')
    r = (-130.0, -70.0, 80.0, 92.0); prosto(q, r, 0, 26, 'luvr', ('+z', '+x', '-x')); pokriv(q, r, 26, 'pokriv')
    if d: kupol(b, (-100.0, 72.0), 16, 26, 14, 12, 'mansard', 3); kupol(b, (-100.0, 72.0), .8, 40, 3, 4, 'zlato', 1, SFERA[::2]); lice(b, [(-120.0, 20.5, 92.2), (-80.0, 20.5, 92.2), (-80.0, 25.5, 92.2), (-120.0, 25.5, 92.2)], 'tabela', (-100.0, 92.2), (1, 0), 40, 20.5, 5)
    ayfel(q, d, EC)
    # Триумфалната арка (2/3): 30 × 15 м, 33 м, голяма арка напред-назад, малки встрани
    ax, az = -150.0, 130.0; r = R_(15, 7.5, ax, az)
    if d:
        for sd in ('+z', '-z'): arkada(b, r, sd, 0, 33, [(15, 6, 19, 0)], 'bial', 30, 14, 15, 'bial', None, 0, True, None)
        for sd in ('+x', '-x'): arkada(b, r, sd, 0, 33, [(7.5, 3.2, 11, 0)], 'bial', 15, 10, 30, 'bial', None, 0, True, None)
        pr(b, r, 0, 22, .6, 27, 'arka_k'); pr(b, r, 0, 27, .9, 28, 'bial'); kutia(b, r, 28, 33, 'arka_k', 'pokriv')
    else: kutia(q, r, 0, 33, 'bial', 'pokriv')
    # балон-табела на стълб: НАШЕТО измислено име „BELLE ÉPOQUE“
    bx, bz = 150.0, 150.0
    if d:
        konus(b, 1.2, 0, .9, 10, 6, 'zlato', 0, 1, (bx, bz)); kutia(b, R_(3, 3, bx, bz), 10, 13, 'chervena', 'chervena')
        for s1 in (-1, 1):
            for s2 in (-1, 1): greda(b, (bx + s1 * 2.8, 13, bz + s2 * 2.8), (bx + s1 * 5, 17, bz + s2 * 5), .3, 'zlato')
        vyrt(b, (bx, bz), [(4.5, 16), (8, 19), (11.5, 24), (12.8, 29), (12.6, 33), (11, 37.5), (8, 40.8), (4, 42.6), (.1, 43.2)], 16, 'balon', 2)
    else: konus(q, 1, 0, 1, 13, 4, 'zlato', 0, 1, (bx, bz)); vyrt(q, (bx, bz), [(5, 16), (12.5, 29), (8, 41), (.1, 43)], 6, 'balon', 2)
    if d:      # фонтан и палми
        r = (-50.0, 10.0, 105.0, 135.0); prosto(b, r, .02, .8, 'bial'); pokriv(b, r, .6, 'voda')
        for x in range(-44, 6, 8): fontan(b, x, 120, random.uniform(5, 8))
        palmi(b, -220, 220, 168, 16, ((-170, -130), (130, 170)))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((30, 90, 560), (0, 70, 0), 32, 1400, 800), 'kula': ((150, 40, 190), (55, 70, 30), 28, 900, 1200), 'arka': ((-90, 20, 220), (-140, 25, 120), 32, 1400, 800),
         'bok': ((460, 150, -100), (0, 60, -20), 32, 1400, 800), 'otgore': ((-300, 360, -300), (0, 40, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'kula'], None, sila=1.1)
