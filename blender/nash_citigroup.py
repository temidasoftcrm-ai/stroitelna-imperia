# НАШИЯТ СИТИГРУП (601 Лексингтън, 12.12.2026, Ню Йорк, част 10; 1977): квадратна кула 47,9 × 47,9 м, 279 м; покривът срязан на 45° към юг
#   (от 231 м на южния ръб до 279 м на северния); кулата стъпва на 4 колони (7,3 м, 34,7 м високи) в средата на страните + ядрото — ъглите висят
#   по 20 м; бяла алуминиева обвивка с хоризонтални ленти прозорци. Ниската сграда с атриума на изток, църквата от сив гранит в СЗ ъгъл
#   (под конзолата), потопеният площад в ЮЗ ъгъл.   Ориентация: юг (53-та улица) → +Z, Лексингтън (запад) → −X.   ./uni.sh citigroup
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('citigroup', seed=1977, grub=.4, metal=.1); b, l = B(), B(); PI = math.pi
S, YC, YN, FH = 23.95, 34.7, 279.0, 3.93; YS = YN - 2 * S          # полустрана, колони, север, етаж; южният ръб 231,1
BAY = 2 * S / 8; rT = R_(S, S); HK = 4 * FH                          # ос ~6 м; лента на короната (4 етажа)
def kula(q, d):
    for sd in ALL: stena(q, rT, sd, YC, YS, 'fas', 4, 8, BAY, FH, sluch=True)
    stena(q, rT, '-z', YS, YN, 'krona', 1, 4, 2 * S, FH, sluch=False)
    L = 2 * S; y = YS                                                  # източната и западната страна над 231 м: трапеци под наклона
    while y < YN - 1e-4:
        yb = min(YN, y + HK); va, vb = 0, (yb - y) / HK
        for sd in ('+x', '-x'):
            if sd == '+x': a0, a1 = (y - YS, L), (yb - YS, L)          # видимото: от среза до северния ръб
            else: a0, a1 = (0, L - (y - YS)), (0, L - (yb - YS))
            p = [P(rT, sd, a0[0], y), P(rT, sd, a0[1], y), P(rT, sd, a1[1], yb), P(rT, sd, a1[0], yb)]; uv = [(a0[0] / L, va), (a0[1] / L, va), (a1[1] / L, vb), (a1[0] / L, vb)]
            if math.dist(p[2], p[3]) < 1e-3: p, uv = p[:3], uv[:3]
            q.face(p, [uvp('krona', u, v) for u, v in uv])
        y = yb
    n = 3 if d else 1                                                  # наклоненият покрив
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; e = lambda x, t: (x, YS + 2 * S * t, S - 2 * S * t)
        for j in range(2 if d else 1):
            x0, x1 = -S + 2 * S * j / (2 if d else 1), -S + 2 * S * (j + 1) / (2 if d else 1); q.q([e(x0, t0), e(x1, t0), e(x1, t1), e(x0, t1)], 'kos')
    pokriv(q, rT, YC, 'dolu', 2 * S / 4 if d else None, dolu=True)
    # колоните в средата на страните и ядрото
    for sd in ALL:
        o, dv, nv, _ = strana(rT, sd); cx, cz = o[0] + dv[0] * S - nv[0] * 3.65, o[1] + dv[1] * S - nv[1] * 3.65
        prosto(q, R_(3.65, 3.65, cx, cz), 0, YC, 'kolona', [s for s in ALL if s != {'+z': '-z', '-z': '+z', '+x': '-x', '-x': '+x'}[sd]] if d else ALL)
    stena(q, R_(10, 10), '+z', 0, YC, 'jadro', 1, 1, 20, YC, sluch=False)
    for sd in ('+x', '-x', '-z'): stena(q, R_(10, 10), sd, 0, YC, 'jadro', 1, 1, 20, YC, sluch=False)
def crkva(q, d):
    x0, x1, z0, z1 = -48.0, -20.0, -31.0, -6.0; xa, xb = -35.0, -33.0; yw, yr0, yr1, ye = 12.0, 24.0, 20.0, 9.0
    r = (x0, x1, z0, z1)
    stena(q, r, '-x', 0, yw, 'crkva', 1, 1, z1 - z0, 24, sluch=False); stena(q, r, '+x', 0, ye, 'crkva', 1, 1, z1 - z0, 24, sluch=False)
    for sd, z, rev in (('+z', z1, False), ('-z', z0, True)):           # фронтоните: петоъгълни, гранит
        pts = [(x0, 0, z), (x1, 0, z), (x1, ye, z), (xb, yr1, z), (xa, yr1, z), (xa, yr0, z), (x0, yw, z)]
        pts = pts[::-1] if rev else pts
        lice(q, pts, 'crkva', ((x0 + x1) / 2, z), (1, 0), x1 - x0 + .01, 0, 24.01)
    q.q([(x0, yw, z0), (x0, yw, z1), (xa, yr0, z1), (xa, yr0, z0)], 'crkva_krov')
    q.q([(x1, ye, z1), (x1, ye, z0), (xb, yr1, z0), (xb, yr1, z1)], 'crkva_krov')
    q.q([(xa, yr1, z1), (xa, yr1, z0), (xa, yr0, z0), (xa, yr0, z1)], 'crkva_st')     # стъклената цепнатина (гледа на изток)
    q.q([(xb, yr1, z1), (xb, yr1, z0), (xa, yr1, z0), (xa, yr1, z1)], 'crkva_krov')
def nisko(q, d):
    r = (30.0, 72.0, -31.0, 31.0); hn = 8 + 5 * 4.0
    for sd in ALL: stena(q, r, sd, 0, hn, 'nisko', 4, 3, 6, 4, sluch=True)
    pokriv(q, r, hn, 'krov', 14 if d else None)
    ra = (40.0, 62.0, -20.0, 20.0); dvuskat(q, ra, hn, hn + 7, 'z', 'stuklo', 10) if d else kutia(q, ra, hn, hn + 3, 'stuklo', 'stuklo')
    d and bord(q, r, hn, .6, 'kolona', .3)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    kula(q, d); crkva(q, d); nisko(q, d)
    # земята: площад, потопеният площад (ЮЗ), тротоари, 53-та улица (+Z) и Лексингтън (−X)
    for r in ((-50.0, 72.0, -31.0, 6.0), (-50.0, 72.0, 29.0, 31.0), (-50.0, -48.0, 6.0, 29.0), (-26.0, 72.0, 6.0, 29.0)): pokriv(q, r, .1, 'plaza', F(8, None))
    pokriv(q, (-48.0, -33.0, 6.0, 29.0), -4.5, 'plaza', F(8, None)); pr(q, (-48.0, -26.0, 6.0, 29.0), 0, -4.5, 0, .1, 'granit', None, ('+z', '-z', '-x'), obr=True)
    q.q([(-33.0, -4.5, 29.0), (-26.0, .1, 29.0), (-26.0, .1, 6.0), (-33.0, -4.5, 6.0)][::-1], 'stapala', 0, 1, 0, 1)
    if d:
        for z in (10.0, 17.5, 25.0): dyrvo(q, -44.0, z, 6.5, -4.5)
        for x in range(-40, 70, 12): dyrvo(q, x + 2.0, 33.5, random.uniform(7, 8.5), .15)
    pokriv(q, (-55.0, 80.0, 31.0, 36.0), .15, 'trotoar', F(6, None)); pokriv(q, (-70.0, 80.0, 36.0, 50.0), .02, 'asfalt', F(14, None))
    pokriv(q, (-55.0, -50.0, -31.0, 31.0), .15, 'trotoar', F(6, None)); pokriv(q, (-70.0, -55.0, -31.0, 36.0), .02, 'asfalt', F(14, None))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((-120, 80, 300), (0, 138, 0), 38, 800, 1300), 'istok': ((110, 8, 95), (0, 22, 0), 22, 1000, 1300), 'osnova': ((-40, 6, 110), (0, 24, 0), 24, 1000, 1300), 'varh': ((-120, 240, 200), (0, 252, 0), 36, 900, 1300),
         'sever': ((180, 130, -360), (0, 140, 0), 38, 800, 1300), 'crkva': ((-100, 14, -70), (-30, 14, -10), 30, 1400, 900), 'otgore': ((260, 420, 320), (0, 150, 0), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'osnova'], None, sila=1.1)
