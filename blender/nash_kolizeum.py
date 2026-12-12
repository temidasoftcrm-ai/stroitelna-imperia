# НАШИЯТ КОЛИЗЕУМ (11.12.2026) вместо Meshy assets/heavy/lm/colosseo3.glb: елипса 188 × 156 м, 80 арки; външната стена (48,5 м, 3 аркади + атик) е запазена
# само отпред (+Z, 37 арки) с двата тухлени контрафорса, отзад — вътрешният пръстен и руините; седалки, арена и подземията. Истински отвори на арките.
#   blender -b --factory-startup --python nash_kolizeum.py -- [--render]
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uni_geo as U
from uni_geo import *
U.nachalo('kolizeum', seed=80, grub=0.95); b, l = B(), B(); A0, B0, N = 94.0, 78.0, 80
# равни дъги по елипсата; индекс 0 е срещу +Z, расте надясно (гледано отвън x расте)
TT = [0.0]; M = 7200; dl = [math.hypot(A0 * math.cos(2 * math.pi * k / M), B0 * math.sin(2 * math.pi * k / M)) for k in range(M)]; S = sum(dl); ac = 0.0; j = 1
for k in range(M):
    ac += dl[k]
    if j < N * 2 and ac >= S * j / (2 * N): TT.append(2 * math.pi * (k + 1) / M); j += 1
def E(u, off, y):      # u в оси (0…80, дробно); off — навътре (м)
    u = u % N * 2; i = int(u); f = u - i; t0 = TT[i % (2 * N)]; t1 = TT[(i + 1) % (2 * N)] + (2 * math.pi if i + 1 >= 2 * N else 0); t = t0 + (t1 - t0) * f
    x, z = A0 * math.sin(t), B0 * math.cos(t); nx, nz = math.sin(t) * B0, math.cos(t) * A0; L = math.hypot(nx, nz); return (x - nx / L * off, y, z - nz / L * off)
def arka(q, u, off, y0, y1, ot, ya, dl, n, cell, sv='svod', wu=1.0, gryb=False):
    """Една ос: стена с отвор-арка. ot — полуширина на отвора (в оси), ya — височина на петата, dl — дебелина навътре. Центърът е u."""
    h = wu / 2; e = lambda a, y, o=0.0: E(u + a, off + o, y); V = lambda y: (y - y0) / (y1 - y0); Uu = lambda a: (a + h) / wu
    R = ot * 6.75; pr = [(-ot * math.cos(math.pi * k / n), ya + R * math.sin(math.pi * k / n)) for k in range(n + 1)]
    def lice(o, obr):
        g = lambda p: q.face([e(a, y, o) for a, y in (p[::-1] if obr else p)], [uvp(cell, Uu(a), V(y)) for a, y in (p[::-1] if obr else p)])
        g([(-h, y0), (-ot, y0), (-ot, ya), (-ot, y1), (-h, y1)]); g([(ot, y0), (h, y0), (h, y1), (ot, y1), (ot, ya)])
        for (a0, v0), (a1, v1) in zip(pr, pr[1:]): g([(a0, v0), (a1, v1), (a1, y1), (a0, y1)])
    lice(0.0, False)
    if gryb: lice(dl, True)
    q.q([e(-ot, y0), e(-ot, y0, dl), e(-ot, ya, dl), e(-ot, ya)], sv); q.q([e(ot, y0, dl), e(ot, y0), e(ot, ya), e(ot, ya, dl)], sv)
    for (a0, v0), (a1, v1) in zip(pr, pr[1:]): q.q([e(a0, v0), e(a0, v0, dl), e(a1, v1, dl), e(a1, v1)], sv)
uvp = U.uvp
def lenta(q, u0, u1, off0, y0, off1, y1, cell, st=2, obr=False):
    u = u0
    while u < u1 - 1e-6:
        v = min(u1, u + st); p = [E(u, off0, y0), E(v, off0, y0), E(v, off1, y1), E(u, off1, y1)]; q.q(p[::-1] if obr else p, cell); u = v
def kolona(q, u, off, y0, y1, r=0.75):
    pts = [(-r / 6.75, 0.0), (-r * 0.6 / 6.75, -r * 0.8), (r * 0.6 / 6.75, -r * 0.8), (r / 6.75, 0.0)]
    for i, ((a0, o0), (a1, o1)) in enumerate(zip(pts, pts[1:])): q.q([E(u + a0, off + o0, y0), E(u + a1, off + o1, y0), E(u + a1, off + o1, y1), E(u + a0, off + o0, y1)], 'kolona', i / 3, (i + 1) / 3)
def korniz(q, u0, u1, off, y, h=1.1, iz=0.9, st=1): lenta(q, u0, u1, off, y - 0.35, off - iz, y, 'korniz', st); lenta(q, u0, u1, off - iz, y, off - iz, y + h * 0.5, 'korniz', st); lenta(q, u0, u1, off - iz, y + h * 0.5, off, y + h * 0.5 + 0.02, 'trav', st)
# ---- външната стена: оси −18.5 … 18.5 (37 арки)
H = 18; LV = [(0.0, 10.6, 6.0), (10.6, 22.4, 5.8), (22.4, 34.0, 5.6)]; D = 2.6
for q, n in ((b, 7), (l, 3)):
    for (y0, y1, hp) in LV:
        for i in range(-H, H + 1): arka(q, i, 0, y0, y1, 0.31, y0 + hp - 1.2, D, n, 'trav', gryb=(q is b))
    st = 1 if q is b else 4
    for i in range(-H, H + 1, 2 if q is b else 4): v = min(i + (2 if q is b else 4), H + 1); lenta(q, i - 0.5, v - 0.5, 0.15, 34.0, 0.15, 48.5, 'atik', v - i); lenta(q, i - 0.5, v - 0.5, D, 34.0, D, 48.5, 'tuhla', v - i, True)
    lenta(q, -H - 0.5, H + 0.5, 0.15, 48.5, D, 48.5, 'trav', 1 if q is b else 4)
    for s in (-1, 1): u = s * (H + 0.5); p = [E(u, 0, 0), E(u, D, 0), E(u, D, 48.5), E(u, 0, 48.5)]; q.q(p if s > 0 else p[::-1], 'tuhla')
for (y0, y1, hp) in LV:
    for i in range(-H, H + 2): kolona(b, i - 0.5, 0, y0, y1 - 1.5)
    korniz(b, -H - 0.5, H + 0.5, 0, y1 - 1.0)
    lenta(b, -H - 0.5, H + 0.5, -0.12, y1 - 1.9, -0.12, y1 - 1.35, 'korniz', 2)
korniz(b, -H - 0.5, H + 0.5, 0.15, 47.3, 1.4, 1.1)
# контрафорсите (тухлени клинове) в двата края
for s in (-1, 1):
    for q in (b, l):
        u0, st_ = s * (H + 0.5), 5; pr = [(0, 47.5), (0.6, 43), (1.3, 34), (2.1, 23), (2.9, 11), (3.4, 0)]
        for (a0, y0), (a1, y1) in zip(pr, pr[1:]):
            f = lambda a, o, y: E(u0 + s * a, o, y)
            for o, ob in ((0.2, s < 0), (D, s > 0)): p = [f(0, o, y1), f(a1, o, y1), f(a0, o, y0), f(0, o, y0)]; q.q(p[::-1] if ob else p, 'tuhla', 0, 1, y1 / 48, y0 / 48)
            p = [f(a1, 0.2, y1), f(a1, D, y1), f(a0, D, y0), f(a0, 0.2, y0)]; q.q(p if s > 0 else p[::-1], 'tuhla')
# ---- вътрешният пръстен (2 аркади по цялата обиколка, рушащ се връх)
rv = [22.6 + random.choice((0, 0, 0.8, 1.6, 2.6)) + (3.5 if abs((i + 40) % 80 - 40) < 19 else 0) for i in range(N)]; OF = 14.0
for q, n in ((b, 5), (l, 2)):
    for i in range(N):
        if q is l and i % 1: continue
        arka(q, i, OF, 0, 10.6, 0.29, 4.8, 3.0, n, 'trav'); arka(q, i, OF, 10.6, rv[i], 0.27, 15.2, 3.0, n, 'trav' if i % 5 else 'tuhla'); q.q([E(i - 0.5, OF, rv[i]), E(i + 0.5, OF, rv[i]), E(i + 0.5, OF + 3, rv[i]), E(i - 0.5, OF + 3, rv[i])], 'ruina')
        lenta(q, i - 0.5, i + 0.5, OF + 3.0, 20.5, OF + 3.0, rv[i], 'tuhla', 1, True)
        a, c = rv[i], rv[(i + 1) % N]
        if abs(a - c) > 0.05: lo, hi = min(a, c), max(a, c); p = [E(i + 0.5, OF, lo), E(i + 0.5, OF + 3, lo), E(i + 0.5, OF + 3, hi), E(i + 0.5, OF, hi)]; q.q(p if a > c else p[::-1], 'tuhla')
        if q is b and not -H <= (i + 40) % 80 - 40 <= H: kolona(b, i - 0.5, OF, 0, 9.4, 0.6)
korniz(b, H + 0.5, N - H - 0.5, OF, 9.8, 1.0, 0.7)
# галерията между двата пръстена (сводести подове) и тъмното зад арките
for q, st in ((b, 2), (l, 8)):
    for y in (10.4, 22.2): lenta(q, -H - 0.5, H + 0.5, D, y, OF, y, 'ruina', st); lenta(q, -H - 0.5, H + 0.5, D, y - 0.7, OF, y - 0.7, 'svod', st, True)
    lenta(q, -H - 0.5, H + 0.5, D, 33.6, 7.5, 33.6, 'ruina', st); lenta(q, -H - 0.5, H + 0.5, 7.5, 22.2, 7.5, 33.6, 'tamno', st); lenta(q, -H - 0.5, H + 0.5, 7.5, 22.2, 7.5, 33.6, 'tuhla', st, True)
    for u in range(0, N, st): lenta(q, u, u + st, OF + 3.0, 0, OF + 3.0, 21.5, 'tamno', st)
# ---- трибуните: стъпаловиден срез от y 22 (вътрешния пръстен) до 5 м при арената, с рушене
PRF = [(OF + 3.0, 21.8), (OF + 8.5, 21.4), (OF + 8.5, 18.0), (OF + 16.0, 14.4), (OF + 16.0, 12.6), (OF + 24.5, 8.6), (OF + 24.5, 7.4), (OF + 31.0, 5.2), (OF + 31.0, 4.2), (OF + 35.0, 4.0)]
Z = {}
def dz(i, k): return Z.setdefault((i % N, k), random.uniform(-0.9, 0.7) * (1 if 0 < k < 7 else 0.15))
for q, st in ((b, 2), (l, 8)):
    for u in range(0, N, st):
        for k, ((o0, y0), (o1, y1)) in enumerate(zip(PRF, PRF[1:])):
            p = [E(u, o1, y1 + dz(u, k + 1)), E(u + st, o1, y1 + dz(u + st, k + 1)), E(u + st, o0, y0 + dz(u + st, k)), E(u, o0, y0 + dz(u, k))]
            sed = 34 < u < 46 and k in (5, 6, 7); q.q(p[::-1], 'sedal' if sed else ('tuhla' if o0 == o1 else 'ruina'))
for i in range(0, N):        # радиалните зидове, стърчащи над руините
    if i % 2 == 0 or random.random() < 0.3:
        o0, o1 = OF + 3.0, OF + random.choice((9.5, 13, 16)); h0, h1 = 23.2 + random.uniform(-0.5, 2.2), 18.6 + random.uniform(-1, 1.2)
        for s, ob in ((-0.07, True), (0.07, False)): p = [E(i + s, o0, 10), E(i + s, o1, 10), E(i + s, o1, h1), E(i + s, o0, h0)]; b.q(p[::-1] if ob else p, 'tuhla')
        b.q([E(i - 0.07, o0, h0), E(i + 0.07, o0, h0), E(i + 0.07, o1, h1), E(i - 0.07, o1, h1)], 'ruina'); b.q([E(i + 0.07, o1, 10), E(i - 0.07, o1, 10), E(i - 0.07, o1, h1), E(i + 0.07, o1, h1)], 'tuhla')
# ---- арената: подземия (стени по дължината) + пясъчен под в единия край
OA = OF + 35.0; aa, bb = A0 - OA, B0 - OA
for q, n in ((b, 40), (l, 10)):
    el = [(aa * math.sin(2 * math.pi * k / n), bb * math.cos(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n): p, r = el[k], el[(k + 1) % n]; q.q([(r[0], 0.1, r[1]), (p[0], 0.1, p[1]), (p[0], 4.0, p[1]), (r[0], 4.0, r[1])], 'jama'); q.t([(p[0], 0.12, p[1]), (r[0], 0.12, r[1]), (0, 0.12, 0)], 'jama')
xe = lambda z, k=1.0: aa * k * math.sqrt(max(0, 1 - (z / (bb * k)) ** 2)); gr = -aa * 0.35        # подът е от x < gr
for z in [-bb * 0.86 + i * bb * 1.72 / 12 for i in range(13)]:
    x1 = xe(z) - 0.6; x0 = max(gr, -x1)
    if x1 - x0 > 3: kutia(b, (x0, x1, z - 0.45, z + 0.45), 0.1, 3.4 + random.uniform(-0.5, 0.4), 'jama', 'tuhla')
for x in [gr + 5 + i * 7.2 for i in range(8)]:
    if x < aa * 0.9: zz = bb * math.sqrt(max(0, 1 - (x / aa) ** 2)) - 1; kutia(b, (x - 0.4, x + 0.4, -zz, zz), 0.1, 2.7, 'jama', 'ruina')
for q, n in ((b, 12), (l, 4)):
    zs = [bb * math.sqrt(1 - 0.35 ** 2) * (1 - 2 * k / n) for k in range(n + 1)]
    for z0, z1 in zip(zs, zs[1:]): q.q([(-xe(z0), 4.0, z0), (gr, 4.0, z0), (gr, 4.0, z1), (-xe(z1), 4.0, z1)], 'pyasak')
    q.q([(gr, 0.1, zs[0]), (gr, 0.1, zs[-1]), (gr, 4.0, zs[-1]), (gr, 4.0, zs[0])], 'tuhla')
# ---- плочникът наоколо, паднали блокове
for q, st in ((b, 2), (l, 8)): lenta(q, 0, N, -6.0, 0.02, 0, 0.12, 'pat', st); lenta(q, 0, N, 0, 0.12, OF, 0.12, 'pat', st); lenta(q, 0, N, OF, 0.12, OF + 3.2, 0.12, 'pat', st)
for _ in range(34):
    u = random.uniform(H + 4, N - H - 4); o = random.uniform(-3, OF - 2); c = E(u, o, 0); s = random.uniform(0.5, 1.3); kutia(b, R_(s, s * random.uniform(0.6, 1), c[0], c[2]), 0.1, 0.1 + s * random.uniform(0.6, 1.3), 'trav', 'ruina')
for i in range(int(H + 5), N - H - 4, 1): c = E(i, 2.0, 0); kutia(b, R_(0.7, 0.7, c[0], c[2]), 0.1, 0.9, 'trav', 'trav')        # основите на изчезналата стена
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((120, 75, 190), (0, 14, 0), 40, 1200, 800), 'otzad': ((-110, 85, -190), (0, 10, 0), 40, 1200, 800), 'arki': ((34, 9, 128), (2, 22, 70), 34, 1200, 800), 'vatre': ((62, 40, -30), (-30, 4, 20), 26, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'arki'], ('colosseo3', 1.0, 0, ['cyala', 'arki']), sila=1.1, zemya=(0.22, 0.21, 0.16), nebe=0.8)
