# НАШАТА ГОЛЯМА ПИРАМИДА (Хеопс, 11.12.2026) вместо assets/heavy/lm/pyramid-giza.glb: 230 м основа, 138,5 м (пресечена, мачтата бележи 146,6), 46 стъпала с изронени ъгли, входът с шевроните към +Z (север), площадка, храмът и пътят на изток (+X).
#   ./uni.sh piramida
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('piramida', seed=2560, grub=.9); b, l = B(), B(); A0, HT, YV, N = 115.2, 146.6, 138.5, 46
a = lambda y: A0 * (1 - y / HT)
def stypala(q, N, det):
    hs = YV / N; pr_ = None
    for i in range(N + 1):
        y0, y1 = i * hs, min(YV, (i + 1) * hs); r = a(y0 + hs * .5) if i < N else a(YV); r = min(r, A0)
        ch = [min(r * .25, random.uniform(.6, 3.0) * (1 + .6 * (i > N * .7))) for _ in range(4)] if det else [1.5] * 4
        # осмоъгълник (x, z) за това стъпало: страните N(+z), E(+x), S, W; с изронени ъгли
        o = []
        for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): c = ch[k]; o += [(sx * r, sz * (r - c)), (sx * (r - c), sz * r)] if sx * sz > 0 else [(sx * (r - c), sz * r), (sx * r, sz * (r - c))]
        if i < N:
            cl = random.randrange(6)
            for k in range(8):
                p0, p1 = o[k], o[(k + 1) % 8]; L = math.dist(p0, p1); u0 = .5 - L / (4 * A0); u1 = .5 + L / (4 * A0); ce = f'k{(cl + k) % 6}' if L > 6 else 'blok'
                q.q([(p1[0], y0, p1[1]), (p0[0], y0, p0[1]), (p0[0], y1, p0[1]), (p1[0], y1, p1[1])], ce, *( (u0, u1) if L > 6 else (0, 1)), 0, 1)
        if pr_ is not None:
            yy = y0; gc = f'g{i % 3}'
            for k in range(8):
                p0, p1, i0, i1 = pr_[k], pr_[(k + 1) % 8], o[k], o[(k + 1) % 8]
                q.q([(p1[0], yy, p1[1]), (p0[0], yy, p0[1]), (i0[0], yy, i0[1]), (i1[0], yy, i1[1])], gc, .5 - math.dist(p0, p1) / (4 * A0), .5 + math.dist(p0, p1) / (4 * A0), 0, 1)
        pr_ = o
    pol(q, pr_[::-1], YV, 'g0', None, (0, 0))
stypala(b, N, True); stypala(l, 12, False)
for q in (b, l): r = R_(310, 290, 20, 0); prosto(q, r, -3, 0, 'skala'); pokriv(q, r, 0, 'pyasak', 24 if q is b else None)
# входът (север, +Z), на 17 м, 7 м източно от оста
zv = a(17) + .4; x0 = 7
for (xa, xb, ya, yb) in ((-6, 6, 12.5, 23.5),): b.q([(x0 + xa, ya, zv + 1.2), (x0 + xb, ya, zv + 1.2), (x0 + xb, yb, zv + 1.2), (x0 + xa, yb, zv + 1.2)], 'vhod')
for s in (-1, 1): greda(b, (x0 + s * 5.6, 19.5, zv + .8), (x0, 24.2, zv + .8), 1.6, 'blok', h=1.2); greda(b, (x0 + s * 4.6, 18.5, zv + 1.8), (x0, 22.6, zv + 1.8), 1.2, 'blok', h=1.0)
# пробивът на ал-Мамун (по-долу) и стълбата към него
x1 = -2; zt = a(7) + .2; b.q([(x1 - 1.6, 5.5, zt + .1), (x1 + 1.6, 5.5, zt + .1), (x1 + 1.6, 8.6, zt + .1), (x1 - 1.6, 8.6, zt + .1)], 'vhod', .36, .64, .02, .40)
for k in range(5): kutia(b, (x1 - 3, x1 + 3, zt + 2.5 * k - 1, zt + 2.5 * k + 1.5), 0, 5.5 - k * 1.1, 'blok', 'g1')
# мачтата на върха (бележи първоначалната височина)
trba(b, [(0, YV, 0), (0, HT, 0)], .25, 5, 'kap'); [trba(b, [(math.cos(t) * 3.2, YV, math.sin(t) * 3.2), (0, YV + 5.5, 0)], .14, 4, 'kap') for t in (0, 2.1, 4.2)]
konus(l, .3, YV, .2, HT, 4, 'kap')
# храмът и пътят на изток, разпилени блокове
for q in (b, l): kutia(q, (122, 166, -26, 26), 0, .6, 'bazalt', 'bazalt'); kutia(q, (166, 175, -5, 5), 0, .4, 'pat', 'pat')
for _ in range(60):
    ang = random.uniform(0, 2 * math.pi); d = random.uniform(122, 138); x, z = math.cos(ang) * d, math.sin(ang) * d
    if abs(x) > 140 or abs(z) > 135 or (x > 118 and abs(z) < 30): continue
    s = random.uniform(1, 2.2); kutia(b, (x - s, x + s, z - s * .7, z + s * .7), 0, s * random.uniform(.6, 1.1), 'blok', 'g2')
for x, z in ((-150, 80), (-148, -60), (40, -142), (-60, 142)): kutia(b, (x - 9, x + 9, z - 4, z + 4), 0, 2.5, 'skala', 'pyasak')
o0, o1 = kraj(b, l, 38)
if '--render' in ARGV:
    V = {'cyala': ((300, 170, 380), (0, 45, 0), 34, 1000, 1000), 'vhod': ((40, 30, 190), (2, 18, 100), 34, 1000, 1000), 'vrah': ((40, 160, 52), (0, 134, 0), 34, 1000, 1000), 'ygyl': ((175, 25, 175), (100, 20, 100), 30, 1000, 1000), 'otgore': ((-260, 360, 180), (0, 20, 0), 32, 1000, 1000)}
    snimki(o0, o1, V, ['cyala', 'vhod'], ('pyramid-giza', 230.4, 0, ['cyala']), sila=1.4, az=120)
