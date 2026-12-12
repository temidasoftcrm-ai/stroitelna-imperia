# НАШАТА САГРАДА ФАМИЛИЯ (11.12.2026) вместо assets/heavy/lm/sagrada.glb: средната кула 172,5 м с кръста, 5 кули 135–138 м, 12 камбанарии; „Рождество“ към −X, „Страсти“ към +X, „Слава“ към +Z, абсида към −Z.
#   ./uni.sh sagrada
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('sagrada', seed=1882); b, l = B(), B(); PI = math.pi; CZ = -6.0
def kambanaria(q, c, R, y0, H, cv='keram'):
    """Камбанария с параболичен профил и керамичен връх."""
    d = q is b; n = 12 if d else 6; T_ = H - 13; pr_ = [(R * (1 - .10 * t - .62 * t ** 2.6), y0 + (T_ - y0) * t) for t in ((0, .2, .4, .6, .78, .9, 1) if d else (0, .5, 1))]; vyrt(q, c, pr_, n, 'kula', 2)
    r = pr_[-1][0]; konus(q, r * 1.15, T_, r * .8, T_ + 1.2, n, 'kap', 0, 1, c); konus(q, r * .75, T_ + 1.2, .45, T_ + 8, n, cv, 0, 2, c)
    if d:
        for k in range(4): a = k * PI / 2; kupol(b, (c[0] + r * .95 * math.cos(a), c[1] + r * .95 * math.sin(a)), .38, T_ + .8, 1.3, 5, 'bqlo', 1, SFERA[::2])
        vyrt(b, c, [(.4, T_ + 7.6), (1.35, T_ + 9.2), (1.35, T_ + 10.2), (.35, T_ + 11.6)], 8, 'keram2', 2); kupol(b, c, .55, T_ + 11.4, 1.4, 6, 'bqlo', 1, SFERA[::2]); [greda(b, (c[0] - 1.5 * math.cos(a), T_ + 9.7, c[1] - 1.5 * math.sin(a)), (c[0] + 1.5 * math.cos(a), T_ + 9.7, c[1] + 1.5 * math.sin(a)), .5, 'bqlo', kapaci=True) for a in (PI / 4, 3 * PI / 4)]
def golyama(q, c, R, y0, H, vr):      # централните кули с триъгълните прозорци
    d = q is b; n = 12 if d else 6; pr_ = [(R * (1 - .30 * t - .42 * t ** 3), y0 + (H - y0) * t) for t in ((0, .25, .5, .75, .9, 1) if d else (0, .6, 1))]; vyrt(q, c, pr_, n, 'evang', 3); r = pr_[-1][0]; konus(q, r * 1.12, H, r * .8, H + 1.5, n, 'kap', 0, 1, c); konus(q, r * .8, H + 1.5, r * .34, H + vr, n, 'bqlo', 0, 3, c); return r
def shtit(q, p0, p1, y, h, cell, cplod=None, dz=.4):      # триъгълен фронтон над ос + плод на върха
    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); q.t([(p0[0], y, p0[1]), (p1[0], y, p1[1]), (m[0], y + h, m[1])], cell, ((0, .02), (1, .02), (.5, .95)))
    L = math.dist(p0, p1); nx, nz = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L; nx, nz = -nx, -nz; bk = lambda p, yy: (p[0] + nx * 5, yy, p[1] + nz * 5)
    q.t([(p1[0], y, p1[1]), bk(m, y), (m[0], y + h, m[1])], 'pokriv'); q.t([bk(m, y), (p0[0], y, p0[1]), (m[0], y + h, m[1])], 'pokriv')
    if cplod and q is b: konus(b, .25, y + h - .6, .5, y + h + .6, 5, 'kap', 0, 1, m); kupol(b, m, 1.0, y + h + .5, 2.2, 6, cplod, 1, [(.5, 0), (1, .3), (.8, .65), (.03, 1)])
def red(q, A_, C_, n, y0, y1, hs, cell='proz', plod=True):      # стена от n оси с фронтони отгоре
    for k in range(n):
        f = lambda t: (A_[0] + (C_[0] - A_[0]) * t, A_[1] + (C_[1] - A_[1]) * t); p0, p1 = f(k / n), f((k + 1) / n); q.q([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell); hs and shtit(q, p0, p1, y1, hs, 'zid', ('plod', 'plod2')[k % 2] if plod else None)
def rp(r, sd): L = strana(r, sd)[3]; a, c = P(r, sd, 0, 0), P(r, sd, L, 0); return (a[0], a[2]), (c[0], c[2])
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c
    # корабът
    for r, y0, y1, hs, nz, nx in (((-23, 23, 5, 42), 0, 27, 6, 5, 6), ((-11.5, 11.5, 5, 42), 27, 43, 6.5, 5, 3)):
        for sd in ('+x', '-x'): red(q, *rp(r, sd), nz, y0, y1, hs)
        pokriv(q, r, y1, 'pokriv', 12 if d else None)
    # трансептът и кръстовището
    r = (-30, 30, -17, 5)
    for sd in ('+z', '-z'): [red(q, (P(r, sd, a, 0)[0], P(r, sd, a, 0)[2]), (P(r, sd, c, 0)[0], P(r, sd, c, 0)[2]), N(3, 3), y0, y1, hs) for a, c in ((0, 19), (41, 60)) for y0, y1, hs in ((0, 24, 0), (24, 43, 6))]
    pokriv(q, r, 43, 'pokriv', 14 if d else None); prosto(q, r, 0, 43, 'zid', ('+x', '-x')); k_ = (-14, 14, -20, 8); prosto(q, k_, 40, 54, 'zid'); pokriv(q, k_, 54, 'pokriv'); d and [shtit(b, *[(P(k_, sd, a + t, 0)[0], P(k_, sd, a + t, 0)[2]) for t in (0, 14)], 54, 7, 'zid', 'plod') for sd in ALL for a in (0, 14)]
    # абсидата
    for R, y0, y1, hs, n in ((21, 0, 30, 6.5, 7), (12, 30, 48, 6.5, 5)):
        pt = [(R * math.cos(-PI * k / n), -17 + R * math.sin(-PI * k / n)) for k in range(n + 1)]; [red(q, pt[k], pt[k + 1], 1, y0, y1, hs) for k in range(n)]; plocha(q, pt, y1, 'pokriv')
        if d: [pinakyl(b, p, .7, 0 if y0 == 0 else y0, y1 + 2, y1 + 8, 'kolona', 'kap') for p in pt]
    # централните кули
    c = (0, CZ); r_ = golyama(q, c, 9.2, 54, 146, 12)
    for sx in (-1, 1):
        for sz in (-1, 1): c = (sx * 12.5, CZ + sz * 12.5); golyama(q, c, 5.6, 43, 122, 8); d and (vyrt(b, c, [(.9, 129.5), (2.0, 131), (1.4, 133.4), (.3, 135)], 6, 'bqlo', 1), [b.q(p, 'bqlo') for s in (-1, 1) for p in (lambda P_: (P_, P_[::-1]))([(c[0] + s * .6, 129.6, c[1]), (c[0] + s * 3.6, 132.2, c[1] + .5), (c[0] + s * 2.8, 134.4, c[1] + .5), (c[0] + s * .5, 132.4, c[1])])])
    c = (0, -27); golyama(q, c, 6.6, 44, 124, 8)
    # кръстът на средната кула: четирираменен, бяло стъкло
    c = (0, CZ); konus(q, 1.9, 157, 1.5, 172.5, 8, 'bqlo', PI / 8, 2, c); y = 166
    for k in range(4 if d else 2): a = k * PI / 2; v = (math.cos(a), math.sin(a)); s0 = 0 if d else -1; greda(q, (s0 * 6.6 * v[0], y, CZ + s0 * 6.6 * v[1]), (6.6 * v[0], y, CZ + 6.6 * v[1]), 2.0, 'bqlo', 3.0, kapaci=True)
    # камбанариите: по четири на фасадата
    for s in (-1, 1):
        for z, R, H in ((-19, 3.9, 98), (-10.5, 4.4, 107), (-1.5, 4.4, 107), (7, 3.9, 98)): kambanaria(q, (s * 33, z), R, 0, H, 'keram' if s < 0 else 'keram2')
    for x, R, H in ((-15.5, 4.3, 106), (-5.3, 4.8, 117), (5.3, 4.8, 117), (15.5, 4.3, 106)): kambanaria(q, (x, 45), R, 0, H)
    # „Рождество“ (−X): три портала с високи щитове, кипарисът
    X = -36.6; F = lambda z0, z1, h, hh, ce='rojd', o=0.0: (q.q([(X - o, 0, z0), (X - o, 0, z1), (X - o, h, z1), (X - o, h, z0)], ce), q.face([(X - o, h, z0), (X - o, h, z1), (X - o, hh, (z0 + z1) / 2)], [uvp(ce, 0, .3), uvp(ce, 1, .3), uvp(ce, .5, 1)]), q.q([(X - o, 0, z1), (X + 5, 0, z1), (X + 5, h, z1), (X - o, h, z1)], 'zid'), q.q([(X + 5, 0, z0), (X - o, 0, z0), (X - o, h, z0), (X + 5, h, z0)], 'zid'), q.q([(X - o, h, z1), (X + 5, h, z1), (X + 5, hh, (z0 + z1) / 2), (X - o, hh, (z0 + z1) / 2)], 'pokriv'), q.q([(X + 5, h, z0), (X - o, h, z0), (X - o, hh, (z0 + z1) / 2), (X + 5, hh, (z0 + z1) / 2)], 'pokriv'))
    F(-23, -12.5, 22, 36); F(.5, 11, 22, 36); F(-13, 1, 32, 50, o=1.6)
    for z0, z1, o, hh in ((-20.6, -15, .1, 9), (3, 8.6, .1, 9), (-9.8, -2.2, 1.7, 13)): q.q([(X - o, 0, z0), (X - o, 0, z1), (X - o, hh, z1), (X - o, hh, z0)], 'vrata')
    konus(q, 1.2, 46, 2.5, 52, N(8, 5), 'kiparis', 0, 2, (X + .6, CZ)); konus(q, 2.5, 52, .2, 64, N(8, 5), 'kiparis', 0, 2, (X + .6, CZ)); d and kryst(b, (X + .6, CZ), 63.6, 2.6, 'keram', .2, 'z')
    # „Страсти“ (+X): стена, навес върху наклонени колони, горната колонада
    X = 37.4; r = (30, X, -22, 10); prosto(q, r, 0, 26, 'strasti', ('+x',)); prosto(q, r, 0, 26, 'zid', ('+z', '-z')); pokriv(q, r, 26, 'pokriv')
    p = [(X + 15, 20.5, 11), (X + 15, 20.5, -23), (X - 1, 27, -19), (X - 1, 27, 7)]; q.q(p, 'kap'); q.q([(x, y - 1.2, z) for x, y, z in p][::-1], 'kap'); q.q([(X + 15, 19.3, 11), (X + 15, 19.3, -23), (X + 15, 20.5, -23), (X + 15, 20.5, 11)], 'kap')
    for s in (-1, 1): e = [p[0], p[3]] if s > 0 else [p[2], p[1]]; q.q([(e[1][0], e[1][1] - 1.2, e[1][2]), (e[0][0], e[0][1] - 1.2, e[0][2]), e[0], e[1]], 'kap')
    for z0, z1 in zip((-20, -14, -8.6, -3.4, 2, 8), (-17.5, -12.5, -8, -4, .5, 5.5)): greda(q, (X + 19, .3, z0), (X + 11, 20.6, z1), 2.0 if d else 2.4, 'kolona', 1.1)
    q.t([(X - 2, 27, 9), (X - 2, 27, -21), (X - 2, 44, CZ)], 'strasti', ((0, .4), (1, .4), (.5, 1))); d and [greda(b, (X + 4.5, 26, CZ + k * 1.7), (X - .5, 44 - abs(k) * 1.95, CZ + k * 1.5), .7, 'kolona', .5) for k in range(-7, 8)]; [greda(q, (X + .5, 27.5, CZ + s * 15), (X - .3, 45, CZ), 1.5, 'kap') for s in (-1, 1)]; d and kryst(b, (X - .2, CZ), 45, 4.5, 'bqlo', .22, 'z')
    # „Слава“ (+Z): портикът с хиперболоидните фенери
    r = (-24, 24, 42, 52); prosto(q, r, 0, 20, 'slava', ('+z',)) if not d else stena(b, r, '+z', 0, 20, 'slava', 1, 1, 12, 20, sluch=False); prosto(q, r, 0, 20, 'zid', ('+x', '-x')); pokriv(q, r, 20, 'pokriv'); prosto(q, (-20, 20, 42, 46), 20, 52, 'zid'); pokriv(q, (-20, 20, 42, 46), 52, 'pokriv')
    for k in range(7 if d else 4): x = -21 + k * (7 if d else 14); hk = 18 + 10 * (1 - abs(x) / 24); vyrt(q, (x, 50), [(3.4, 18), (2.0, 22), (1.5, 18 + hk * .75), (.15, 20 + hk)], N(8, 5), 'zid', 1); d and kupol(b, (x, 50), .7, 19.6 + hk, 1.5, 5, 'keram2', 1, SFERA[::2])
    # манастирът по периметъра и сакристиите
    for r, sds in (((-45, -40, -44, 46), ('-x', '+x')), ((40, 45, -44, 46), ('-x', '+x')), ((-45, 45, -46, -41), ('+z', '-z')),):
        for seg in ((((r[0], r[1], r[2], -24), (r[0], r[1], 12, r[3])) if r[3] - r[2] > 20 else (r,))):
            for sd in ALL: stena(q, seg, sd, 0, 9.5, 'manastir', 6, 1, 5, 9.5, sluch=False)
            dvuskat(q, (seg[0] - .4, seg[1] + .4, seg[2] - .4, seg[3] + .4), 9.5, 12.5, 'z' if seg[3] - seg[2] > 10 else 'x', 'pokriv', N(12, 60), 'zid')
    for s in (-1, 1): c = (s * 35, -37); vyrt(q, c, [(8, 0), (8, 16), (7, 26), (4.6, 35), (1.4, 41)], N(12, 6), 'evang', 4 if d else 3, v=(0, .45)); konus(q, 1.4, 41, .2, 48, 6, 'bqlo', 0, 1, c)
    r = R_(64, 62); prosto(q, r, -.0, .2, 'kap'); pokriv(q, r, .2, 'ploch', 15 if d else None)
# звездата на Дева Мария
for k in range(6): a = k * PI / 3; v = (math.cos(a), math.sin(a)); konus(b, 1.0, 0, 0, 1, 3, 'bqlo') if False else greda(b, (0, 135, -27), (4.2 * v[0], 135 + 4.2 * v[1], -27), 1.3, 'bqlo', .12)
[greda(b, (0, 135, -27), (0, 135, -27 + s * 3.6), 1.3, 'bqlo', .12) for s in (-1, 1)]
# пинакли по трансепта, дръвчета
for s in (-1, 1):
    for z in (-17, 5): pinakyl(b, (s * 29, z), .9, 0, 46, 54, 'kolona', 'kap'); kupol(b, (s * 29, z), .9, 53.4, 2, 6, 'plod', 1, SFERA[::2])
    for x in (30, 38, 46, 54): h = random.uniform(6, 9); c = (s * x, 56); konus(b, .3, .2, .22, h * .35, 5, 'kolona', 0, 1, c); konus(b, h * .12, h * .3, h * .33, h * .6, 7, 'zelen', x, 2, c); kupol(b, c, h * .33, h * .6, h * .4, 7, 'zelen', 2, SFERA[::2], rot=x)
for k in range(4): kutia(b, (-26, 26, 52, 59 - k * 1.4), .2, .5 + k * .3, 'kap', 'kap', ('+z', '+x', '-x'))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((170, 80, 200), (4, 74, 0), 36, 900, 1100), 'rojdestvo': ((-200, 60, 60), (-4, 72, 0), 36, 900, 1100), 'zad': ((-110, 120, -220), (0, 72, 0), 36, 900, 1100), 'strasti': ((106, 20, 26), (36, 30, -6), 32, 900, 1100), 'varhove': ((90, 130, 110), (0, 118, 0), 38, 900, 1100), 'portali': ((-92, 18, 14), (-36, 27, -6), 30, 900, 1100)}
    snimki(o0, o1, V, ['cyala', 'strasti'], ('sagrada', 172.5 / 2.952, 0, ['cyala']), sila=1.1, nebe=.8)
