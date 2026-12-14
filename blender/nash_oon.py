# НАШЕТО СЕДАЛИЩЕ НА ООН (12.12.2026, Ню Йорк, част 9): Секретариатът — тясна плоча 88 × 22 × 154 м (зелено-синкаво стъкло по дългите страни,
#   бял мрамор по тесните, решетки на техническите етажи), Генералната асамблея — ниска, с вдлъбнати страни, седловиден покрив и малък купол,
#   конферентната сграда към реката, площадът с алея от пилони с неутрални едноцветни флагове (без държави и без лого), фонтанът, тревните площи.
#   Ориентация: лицето (запад, Първо авеню) към +Z; север → +X (Асамблеята), реката → −Z.   ./uni.sh oon
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('oon', seed=1952, grub=.45, metal=.05); b, l = B(), B(); PI = math.pi
SX, SZ, SH, FH = 44.0, 11.0, 154.0, 3.66
def sekretariat(q, d):
    r = (-SX, SX, -SZ, SZ)
    PASI = [(0, 7.3, 'lobi', 1, 7.3), (7.3, 22.0, 'stuklo', 4, FH), (22.0, 29.3, 'resh', 2, FH), (29.3, 58.6, 'stuklo', 4, FH), (58.6, 62.3, 'resh', 2, FH), (62.3, 102.6, 'stuklo', 4, FH),
            (102.6, 109.9, 'resh', 2, FH), (109.9, 142.8, 'stuklo', 4, FH), (142.8, SH, 'krona', 1, 5.6)]
    for sd in ('+z', '-z'):
        for y0, y1, c, fl, fh in PASI: stena(q, r, sd, y0, y1, c, 8, fl, 2.75, fh, sluch=c == 'stuklo')
    for sd in ('+x', '-x'): stena(q, r, sd, 0, SH, 'mramor', 1, 1, 22.0, 22.0, sluch=False)
    pokriv(q, r, SH, 'krov')
    if d:
        for sd in ('+z', '-z'):      # мраморните рамки на тесните страни се подават над стъклото
            rebro(q, r, sd, 0, 1.0, 7.3, SH + .6, .5, 'mramor', 'bord'); rebro(q, r, sd, 2 * SX - 1.0, 2 * SX, 7.3, SH + .6, .5, 'mramor', 'bord')
        bord(q, r, SH, .6, 'bord', .4); kutia(q, (-14.0, 14.0, -6.0, 6.0), SH, SH + 4.5, 'resh', 'krov')
        pr(q, r, 0, 7.3, .9, 7.5, 'bord'); pr(q, r, .9, 7.5, 0, 7.7, 'bord')       # козирка над лобито
def asambleya(q, d):
    n = 10 if d else 4; X0, X1, XC = 70.0, 180.0, 125.0
    xs = [X0 + (X1 - X0) * k / n for k in range(n + 1)]; zp = lambda x: 26 - 6 * math.sin(PI * (x - X0) / (X1 - X0)); yr = lambda x: 15 + 13 * ((x - XC) / 55) ** 2
    for a, c in zip(xs, xs[1:]):
        u0, u1 = 0, min(1, (c - a) / 22)
        q.face([(a, 0, zp(a)), (c, 0, zp(c)), (c, yr(c), zp(c)), (a, yr(a), zp(a))], [uvp('ga_zid', u0, 0), uvp('ga_zid', u1, 0), uvp('ga_zid', u1, yr(c) / 28), uvp('ga_zid', u0, yr(a) / 28)])
        q.face([(c, 0, -zp(c)), (a, 0, -zp(a)), (a, yr(a), -zp(a)), (c, yr(c), -zp(c))], [uvp('ga_zid', u0, 0), uvp('ga_zid', u1, 0), uvp('ga_zid', u1, yr(a) / 28), uvp('ga_zid', u0, yr(c) / 28)])
        q.q([(a, yr(a), zp(a)), (c, yr(c), zp(c)), (c, yr(c), -zp(c)), (a, yr(a), -zp(a))], 'ga_krov', 0, (c - a) / 20)
    q.q([(X1, 0, 26), (X1, 0, -26), (X1, 28, -26), (X1, 28, 26)], 'ga_stuklo'); q.q([(X0, 0, -26), (X0, 0, 26), (X0, 28, 26), (X0, 28, -26)], 'ga_stuklo')
    if d:      # корнизът по ръба на покрива — тънка бяла лента
        for a, c in zip(xs, xs[1:]):
            for s in (1, -1):
                p = [(a, yr(a), s * zp(a)), (c, yr(c), s * zp(c)), (c, yr(c) + .8, s * zp(c)), (a, yr(a) + .8, s * zp(a))]; q.q(p if s > 0 else [p[1], p[0], p[3], p[2]], 'bord')
    m = 16 if d else 6
    konus(q, 11.5, 14.0, 11.0, 17.0, m, 'ga_krov', 0, 4, (XC, 0)); kupol(q, (XC, 0), 11.0, 17.0, 5.0, m, 'kupol', 4, SFERA if d else SFERA[::3])
    if d: konus(b, .5, 21.9, .1, 25.5, 6, 'pilon', 0, 1, (XC, 0))
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    sekretariat(q, d); asambleya(q, d)
    rv = (44.0, 70.0, -16.0, 8.0)            # ниската връзка Секретариат—Асамблея
    for sd in ('+z', '-z'): stena(q, rv, sd, 0, 9.0, 'konf', 24, 3, 2.0, 3.0, sluch=False)
    pokriv(q, rv, 9.0, 'krov')
    rk = (-30.0, 110.0, -50.0, -16.0)        # конферентната сграда (към реката)
    for sd in ALL: stena(q, rk, sd, 0, 13.0, 'konf', 24, 3, 2.0, 13 / 3, sluch=False)
    pokriv(q, rk, 13.0, 'krov', F(20, None)); d and bord(q, rk, 13.0, .5, 'bord', .3)
    # земята: площадът, Първо авеню, реката
    prosto(q, (-80.0, 200.0, -80.0, 72.0), -.6, .05, 'granit')
    pokriv(q, (-80.0, 200.0, -58.0, 56.0), .05, 'plocha', F(16, None)); pokriv(q, (-80.0, 200.0, 56.0, 72.0), .05, 'asfalt', F(16, None)); pokriv(q, (-80.0, 200.0, -80.0, -58.0), .0, 'voda', F(30, None))
    pokriv(q, (75.0, 185.0, 32.0, 50.0), .12, 'treva', F(22, None)); pokriv(q, (-76.0, -50.0, -54.0, 40.0), .12, 'treva', F(20, None))
    d and [prosto(q, rr, .05, .12, 'bord') for rr in ((75.0, 185.0, 32.0, 50.0), (-76.0, -50.0, -54.0, 40.0))]
    if d:
        E = sam_orient(krag(9, 16, (0.0, 36.0))); plocha(q, E, .25, 'voda'); pateka(q, E, .05, .6, 'bord', 6, zatv=True)
        fontan(q, 0, 36, 4.0, .25, .5)
        # алеята от пилони: неутрални едноцветни флагове
        for i, x in enumerate([-66 + 6.4 * k for k in range(40)]):
            z = 52.5; konus(q, .14, .05, .07, 11.0, 4, 'pilon', PI / 4, 1, (x, z)); kutia(q, R_(.12, .12, x, z), 11.0, 11.25, 'pilon', 'pilon')
            c = (i * 3) % 8; p = [(x + .1, 9.0, z), (x + 2.5, 9.0, z), (x + 2.5, 10.7, z), (x + .1, 10.7, z)]; q.q(p, 'flagi', c / 8, (c + 1) / 8); q.q([p[1], p[0], p[3], p[2]], 'flagi', c / 8, (c + 1) / 8)
        for x in range(-72, -52, 7):
            for z in range(-48, 38, 11): dyrvo(q, x + random.uniform(-1, 1), z + random.uniform(-1, 1), random.uniform(8, 11), .12)
        for x in range(82, 181, 12): dyrvo(q, x, 41.0, random.uniform(8, 10), .12)
        for x in range(-60, 191, 25): konus(q, .1, .05, .08, 6.0, 4, 'pilon', 0, 1, (x, 55.2)); kutia(q, R_(.35, .35, x, 55.2), 6.0, 6.5, 'fener', 'fener')
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((-190, 95, 270), (45, 55, 0), 30, 1400, 900), 'lice': ((70, 22, 150), (0, 75, 0), 30, 900, 1300), 'asambleya': ((250, 45, 140), (125, 14, 0), 32, 1400, 900),
         'plosht': ((-35, 7, 92), (35, 12, 50), 26, 1400, 900), 'otgore': ((330, 300, 260), (60, 10, 0), 32, 1400, 900), 'reka': ((40, 60, -260), (40, 60, 0), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'lice', 'asambleya'], None, sila=1.1)
