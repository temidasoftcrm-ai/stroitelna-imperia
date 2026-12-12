# НАШИЯТ MARINA BAY SANDS (11.12.2026) вместо assets/heavy/lm/mbs3.glb: три кули по 55 етажа (194 м), всяка от два крака (предният се извива към задния и се слива на 23-ия етаж), „корабът“ 340 м отгоре с конзола 67 м, басейн, подиум към залива (+Z).
#   ./uni.sh mbs
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('mbs', seed=2010, grub=.45, metal=.05); b, l = B(), B(); PI = math.pi
H, HJ, HF, TW = 194.0, 76.0, 15.0, 38.0            # височина, сливане, клетка 'fas' (5 етажа), ширина на кулата
XS = (-110.0, 0.0, 110.0)
zb_o = lambda y: 26 - 9 * (y / H) ** 1.5                      # външният ръб на предния крак (извит)
zb_i = lambda y: -3 + 8 * max(0.0, 1 - y / HJ) ** 1.3        # вътрешният ръб на предния крак (до сливането)
def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def kula(q, cx, d):
    x0, x1 = cx - TW / 2, cx + TW / 2; ys = [k * HF for k in range(int(H // HF) + 1)] + ([H] if H % HF else []); yj = [y for y in ys if y <= HJ] + [HJ]; yj = sorted(set(yj)); yg = sorted(set([HJ] + [y for y in ys if y > HJ]))
    zad = lambda y: (-26.0, -3.0); pred = lambda y: (zb_i(y), zb_o(y))
    # задният крак (вертикален) и предният (извит) до сливането; над него — едно тяло
    for ya, yb in zip(yj, yj[1:]):
        y0 = math.floor(ya / HF + 1e-6) * HF
        for f in (zad, pred):
            (a0, a1), (c0, c1) = f(ya), f(yb)
            lent(q, rect(x0, x1, a0, a1), rect(x0, x1, c0, c1), ya, yb, 'fas', HF, y0, True) if False else None
            for (pa, pb, ca, cb, cell, ww) in (((x0, a1), (x1, a1), (x1, c1), (x0, c1), 'fas', TW), ((x1, a0), (x0, a0), (x0, c0), (x1, c0), 'fas', TW), ((x1, a1), (x1, a0), (x1, c0), (x1, c1), 'torec', 0), ((x0, a0), (x0, a1), (x0, c1), (x0, c0), 'torec', 0)):
                v0, v1 = (ya - y0) / HF, (yb - y0) / HF
                if cell == 'fas': uu = lambda p: (p[0] - x0) / TW if pa[1] == a1 else (x1 - p[0]) / TW
                else: uu = lambda p: (p[1] + 30) / 60 if pa[0] == x1 and False else (30 - p[1]) / 60 if pa[0] == x1 else (p[1] + 30) / 60
                P_ = [(pa[0], ya, pa[1]), (pb[0], ya, pb[1]), (ca[0], yb, ca[1]), (cb[0], yb, cb[1])]
                P_ = [P_[0], P_[1], P_[2], P_[3]]; q.face(P_, [uvp(cell, uu((p[0], p[2])), v0 if p[1] == ya else v1) for p in P_])
    for ya, yb in zip(yg, yg[1:]):
        y0 = math.floor(ya / HF + 1e-6) * HF; a0, a1, c0, c1 = -26.0, zb_o(ya), -26.0, zb_o(yb); v0, v1 = (ya - y0) / HF, (yb - y0) / HF
        q.face([(x0, ya, a1), (x1, ya, a1), (x1, yb, c1), (x0, yb, c1)], [uvp('fas', u, v) for u, v in ((0, v0), (1, v0), (1, v1), (0, v1))])
        q.face([(x1, ya, a0), (x0, ya, a0), (x0, yb, c0), (x1, yb, c0)], [uvp('fas', u, v) for u, v in ((0, v0), (1, v0), (1, v1), (0, v1))])
        q.face([(x1, ya, a1), (x1, ya, a0), (x1, yb, c0), (x1, yb, c1)], [uvp('torec', (30 - z) / 60, v) for z, v in ((a1, v0), (a0, v0), (c0, v1), (c1, v1))])
        q.face([(x0, ya, a0), (x0, ya, a1), (x0, yb, c1), (x0, yb, c0)], [uvp('torec', (z + 30) / 60, v) for z, v in ((a0, v0), (a1, v0), (c1, v1), (c0, v1))])
    # таванът на атриума между краката
    q.q([(x0, HJ - .01, -3), (x1, HJ - .01, -3), (x1, HJ - .01, -3.01), (x0, HJ - .01, -3.01)], 'beton') if False else None
    q.q([(x1, .6, 5.0), (x0, .6, 5.0), (x0, .6, -3), (x1, .6, -3)], 'plaza')
# „корабът“: план като дълга лодка (по X), по-тесен отдолу
KX0, KX1, KZ, KW = -188.0, 188.0, -2.0, 21.0
def plan(k, s=1.0, n=28):
    """Контур на кораба: заострени краища; k — свиване в краищата, s — ширина."""
    pts = []
    for i in range(n + 1): t = i / n; x = KX0 + (KX1 - KX0) * t; w = KW * s * min(1, (min(t, 1 - t) / .07) ** .5 if min(t, 1 - t) < .07 else 1); pts.append((x, KZ + w))
    for i in range(n, -1, -1): t = i / n; x = KX0 + (KX1 - KX0) * t; w = KW * s * min(1, (min(t, 1 - t) / .07) ** .5 if min(t, 1 - t) < .07 else 1); pts.append((x, KZ - w * .9))
    return pts
def kontur_cw(p): return p[::-1]
for q in (b, l):
    d = q is b
    for cx in XS: kula(q, cx, d)
    n = 28 if d else 8; Ab, At = plan(1, .62, n), plan(1, 1.0, n)
    # корпусът: отдолу тесен (y 189), горе широк (y 197), палубата
    _lent = lambda A_, C_, ya, yb, cell: lent(q, A_[::-1], C_[::-1], ya, yb, cell, 8, ya, True, 32)
    _lent(At, At, 194, 198.2, 'korab'); Ab = At; plocha(q, Ab, 189, 'korab', dolu=False) if False else None
    for A_ in (Ab,): q_ = A_; cx_ = sum(p[0] for p in q_) / len(q_)
    # дъното (отдолу) — плоско
    pol(q, Ab, 189, 'korab') if False else None
    bot = Ab; [q.t([(bot[i][0], 189, bot[i][1]), (bot[(i + 1) % len(bot)][0], 189, bot[(i + 1) % len(bot)][1]), (bot[len(bot) - 1 - i][0], 189, bot[len(bot) - 1 - i][1])], 'korab') for i in range(0)]
    for i in range(n):
        a, c_ = Ab[i], Ab[i + 1]; e, f = Ab[2 * n + 1 - i], Ab[2 * n - i]; q.q([(a[0], 189, a[1]), (e[0], 189, e[1]), (f[0], 189, f[1]), (c_[0], 189, c_[1])], 'korab', 0, .1, 0, .1) if False else q.q([(a[0], 194, a[1]), (e[0], 194, e[1]), (f[0], 194, f[1]), (c_[0], 194, c_[1])], 'korab', 0, .1, 0, .1)
        a, c_ = At[i], At[i + 1]; e, f = At[2 * n + 1 - i], At[2 * n - i]; q.q([(a[0], 198.2, a[1]), (e[0], 198.2, e[1]), (f[0], 198.2, f[1]), (c_[0], 198.2, c_[1])][::-1], 'paluba')
    # басейнът по ръба към залива
    if d:
        x0, x1 = -116.0, 116.0; z = KZ + KW - 1.5; q.q([(x0, 198.5, z), (x1, 198.5, z), (x1, 198.5, z - 9), (x0, 198.5, z - 9)], 'basein'); q.q([(x0, 198.2, z), (x1, 198.2, z), (x1, 198.5, z), (x0, 198.5, z)], 'basein', 0, 1, 0, .1)
        for x in range(-176, 180, 12):
            if not -120 < x < 120: dyrvo(b, x, KZ + random.uniform(-6, 6), random.uniform(4, 6), 198.2, 'palma')
            else: dyrvo(b, x, KZ - 9 + random.uniform(-3, 3), random.uniform(4, 5.5), 198.2, 'palma')
        for x in (-140, 196): pass
    # подиумът към залива (+Z): 3 етажа стъкло, тревен покрив, кейът и водата
    r = (-140.0, 140.0, 30.0, 70.0); [stena(q, r, sd, .6, 18, 'stuklo', 8, 1, 8, 17.4, sluch=False) for sd in ALL]; pokriv(q, r, 18, 'treva', 20 if d else None); pr(q, r, 0, 18, .6, 18.8, 'beton')
    r = (-170.0, 200.0, -60.0, 70.0); prosto(q, r, 0, .6, 'beton'); pokriv(q, r, .6, 'plaza', 20 if d else None)
    r = (-170.0, 200.0, 70.0, 84.0); pokriv(q, r, .6, 'plaza', 14 if d else None); prosto(q, (-170.0, 200.0, 84.0, 84.0 + 0.001), -2, .6, 'beton', ('+z',))
    pokriv(q, (-300.0, 330.0, 84.0, 260.0), -.8, 'voda', 40 if d else None)
    if d:
        for x in range(-160, 196, 14): dyrvo(b, x, 77, random.uniform(6, 8), .6, 'palma')
o0, o1 = kraj(b, l, 4)
if '--render' in ARGV:
    V = {'cyala': ((40, 150, 560), (30, 100, 0), 32, 1400, 800), 'bok': ((560, 160, 140), (40, 110, 0), 30, 1200, 800), 'kraka': ((180, 30, 120), (110, 70, 0), 30, 900, 1100), 'gore': ((260, 300, 160), (20, 195, 0), 30, 1400, 800), 'zad': ((-300, 120, -420), (20, 100, 0), 32, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'bok'], None, sila=1.1)
