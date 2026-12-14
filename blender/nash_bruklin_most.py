# НАШИЯТ БРУКЛИНСКИ МОСТ (12.12.2026, Ню Йорк) — висящ мост по Z в реален мащаб: гранитните кули (84 м, по две готически арки) на z = ±243, главен отвор 486 м,
#   странични 283 м до анкерите, подходите с каменни арки до 1825 м общо (Манхатън в −Z, Бруклин в +Z). Четири главни кабела, висящите и ветрилните въжета —
#   прозрачна лента по равнината на всеки кабел (атласът рисува въжетата), фермите на платното, пешеходната дървена алея по средата над платната.
#   ./uni.sh bruklin_most   (размерите: bruklin_dim.py; атлас: nash_atlas_bruklin_most.py)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
import bruklin_dim as D
U.nachalo('bruklin_most', alfa=True, dvustr=True, seed=1883, grub=.75); b, l = B(), B()
def F(q, pts, cell, uvs, n):
    """Лице с UV в клетката; подрежда върховете така, че нормалата да сочи към n."""
    p = [Vector(x) for x in pts]; m = Vector((0, 0, 0))
    for a, c in zip(p, p[1:] + p[:1]): m += a.cross(c)
    if m.dot(Vector(n)) < 0: pts, uvs = pts[::-1], uvs[::-1]
    q.face(pts, [uvp(cell, *uv) for uv in uvs])
def FP(q, pts, cell, f, n): F(q, pts, cell, [f(p) for p in pts], n)
uf = lambda p: ((p[0] + D.XT) / (2 * D.XT), (p[1] - 30) / (D.YTOP - 30))
ud = lambda p: ((p[0] + 23) / 46, max(0, p[1]) / 30)
def kula(q, zc, d):
    us = lambda p: ((p[2] - zc) / 22 + .5, max(0, p[1]) / D.YTOP)
    # долната част (до y = 30) и цокълът във водата
    for y0, y1, hx, hz in ((-2, 30, 22.5, 10.5),):
        for s in (-1, 1):
            zf = zc + s * hz; FP(q, [(-hx, y0, zf), (hx, y0, zf), (hx, y1, zf), (-hx, y1, zf)], 'kula_dolu', ud, (0, 0, s))
            FP(q, [(s * hx, y0, zc - hz), (s * hx, y0, zc + hz), (s * hx, y1, zc + hz), (s * hx, y1, zc - hz)], 'kula_strana', us, (s, 0, 0))
        F(q, [(-hx, y1, zc - hz), (hx, y1, zc - hz), (hx, y1, zc + hz), (-hx, y1, zc + hz)], 'kula_s', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0))
    if d: kutia(q, R_(24.0, 12.0, 0, zc), -2, 2.5, 'kamak', 'kamak')
    # горната част: три стълба, две остри арки, плътно над тях до корниза
    XT, KD, YS, YK_ = D.XT, D.KD, D.YS, D.YKOR; ns = 8 if d else 3
    xs = [-XT] + [a + (bb - a) * k / (2 * ns) for a, bb in D.ARKI for k in range(2 * ns + 1)] + [XT]
    def dol(x):
        for a, bb in D.ARKI:
            if a < x < bb: return D.arka_y(x, a, bb)
        return YS
    for s in (-1, 1):
        zf = zc + s * KD
        for x0, x1 in ((-XT, -15.0), (-3.0, 3.0), (15.0, XT)): FP(q, [(x0, 30, zf), (x1, 30, zf), (x1, YS, zf), (x0, YS, zf)], 'kula_front', uf, (0, 0, s))
        for x0, x1 in zip(xs, xs[1:]):
            if x1 - x0 < 1e-4: continue
            FP(q, [(x0, dol(x0), zf), (x1, dol(x1), zf), (x1, YK_, zf), (x0, YK_, zf)], 'kula_front', uf, (0, 0, s))
        FP(q, [(s * XT, 30, zc - KD), (s * XT, 30, zc + KD), (s * XT, YK_, zc + KD), (s * XT, YK_, zc - KD)], 'kula_strana', us, (s, 0, 0))
    for a, bb in D.ARKI:
        m = (a + bb) / 2; ui = lambda p: ((p[2] - zc) / (2 * KD) + .5, (p[1] - 30) / 41)
        FP(q, [(a, 30, zc - KD), (a, 30, zc + KD), (a, YS, zc + KD), (a, YS, zc - KD)], 'kula_s', ui, (1, 0, 0))
        FP(q, [(bb, 30, zc - KD), (bb, 30, zc + KD), (bb, YS, zc + KD), (bb, YS, zc - KD)], 'kula_s', ui, (-1, 0, 0))
        A_ = [a + (bb - a) * k / (2 * ns) for k in range(2 * ns + 1)]
        for x0, x1 in zip(A_, A_[1:]):
            y0, y1 = D.arka_y(x0, a, bb), D.arka_y(x1, a, bb); xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            FP(q, [(x0, y0, zc - KD), (x1, y1, zc - KD), (x1, y1, zc + KD), (x0, y0, zc + KD)], 'kula_s', ui, (m - xm, YS - 8 - ym, 0))
    # корнизът и короната
    kutia(q, R_(XT + .8, KD + .8, 0, zc), YK_, YK_ + 2, 'kornij', 'kula_s', dolu='kula_s' if d else None)
    for s in (-1, 1):
        zf = zc + s * (KD + .2); FP(q, [(-XT - .2, YK_ + 2, zf), (XT + .2, YK_ + 2, zf), (XT + .2, D.YTOP, zf), (-XT - .2, D.YTOP, zf)], 'kula_front', uf, (0, 0, s))
        FP(q, [(s * (XT + .2), YK_ + 2, zc - KD - .2), (s * (XT + .2), YK_ + 2, zc + KD + .2), (s * (XT + .2), D.YTOP, zc + KD + .2), (s * (XT + .2), D.YTOP, zc - KD - .2)], 'kula_strana', us, (s, 0, 0))
    pokriv(q, R_(XT + .2, KD + .2, 0, zc), D.YTOP, 'kula_s')
    if d:
        bord(q, R_(XT + .2, KD + .2, 0, zc), D.YTOP, .9, 'kornij', .6)
        for x in (-D.XK[0], -D.XK[1], D.XK[1], D.XK[0]): kutia(q, R_(1.6, 3.0, x, zc), D.YTOP, D.YTOP + 1.6, 'kula_s', 'kula_s')
        for s in (-1, 1): konus(q, .5, D.YTOP + .9, .5, D.YTOP + 1.8, 4, 'avia', 0, 1, (s * 19.5, zc))
# ── платното ──
def segment(q, z0, z1, vid, d, prom=True):
    y0, y1 = D.py(z0), D.py(z1)
    for s in (-1, 1):
        xo, xi = s * 13.0, s * 3.0
        F(q, [(xo, y0, z0), (xi, y0, z0), (xi, y1, z1), (xo, y1, z1)], 'pat', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0))
        if vid == 'zid':
            H = 30.0; f = lambda p, yt: ((p[2] - z0) / (z1 - z0), 1 - (yt - p[1]) / H)
            A_ = [(xo, D.ZEM, z0), (xo, D.ZEM, z1), (xo, y1 + 1, z1), (xo, y0 + 1, z0)]; F(q, A_, 'arkada', [f(A_[0], y0 + 1), f(A_[1], y1 + 1), (1, 1), (0, 1)], (s, 0, 0))
        else:
            F(q, [(xo, y0 - 5, z0), (xo, y1 - 5, z1), (xo, y1 + 1, z1), (xo, y0 + 1, z0)], 'resetka', [(0, 0), (1, 0), (1, 1), (0, 1)], (s, 0, 0))
        if prom: F(q, [(s * 2.8, y0, z0), (s * 2.8, y1, z1), (s * 2.8, y1 + 5.5, z1), (s * 2.8, y0 + 5.5, z0)], 'resetka', [(0, 0), (1, 0), (1, .55), (0, .55)], (s, 0, 0))
        if prom and d: F(q, [(s * 2.8, y0 + 5.5, z0), (s * 2.8, y1 + 5.5, z1), (s * 2.8, y1 + 6.6, z1), (s * 2.8, y0 + 6.6, z0)], 'parapet', [(0, 0), (1, 0), (1, 1), (0, 1)], (s, 0, 0))
    F(q, [(-3, y0, z0), (3, y0, z0), (3, y1, z1), (-3, y1, z1)], 'dyno', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0))
    if prom: F(q, [(-2.8, y0 + 5.5, z0), (2.8, y0 + 5.5, z0), (2.8, y1 + 5.5, z1), (-2.8, y1 + 5.5, z1)], 'aleya', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0))
    if vid != 'zid': F(q, [(-13, y0 - 5, z0), (13, y0 - 5, z0), (13, y1 - 5, z1), (-13, y1 - 5, z1)], 'dyno', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, -1, 0))
def tapa(q, z, s, y0, y1, cell='kamak'): F(q, [(-13, y0, z), (13, y0, z), (13, y1, z), (-13, y1, z)], cell, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, s))
def razdeli(a, c, st): n = max(1, round(abs(c - a) / st)); return [a + (c - a) * k / n for k in range(n + 1)]
STOMAN = ((-700.0, -660.0), (-610.0, -585.0), (590.0, 615.0))       # стоманени отвори над улиците
def platno(q, d):
    st = 16 if d else 64
    zz = razdeli(-(D.ZA - 10), -D.ZT - D.KD, st) + razdeli(-D.ZT - D.KD, D.ZT + D.KD, st)[1:] + razdeli(D.ZT + D.KD, D.ZA - 10, st)[1:]
    zz = sorted(set(zz + [-D.ZT + D.KD, D.ZT - D.KD]))
    for z0, z1 in zip(zz, zz[1:]): segment(q, z0, z1, 'most', d, not (abs((z0 + z1) / 2) > D.ZT - D.KD and abs((z0 + z1) / 2) < D.ZT + D.KD))
    for s, L in ((-1, D.ZM), (1, D.ZB)):
        gr = sorted({D.ZA - 10, L} | {abs(v) for a_, b_ in STOMAN if (a_ > 0) == (s > 0) for v in (a_, b_)})
        for a_, c_ in zip(gr, gr[1:]):
            vid = 'most' if any((x0 > 0) == (s > 0) and {abs(x0), abs(x1)} == {a_, c_} for x0, x1 in STOMAN) else 'zid'
            for z0, z1 in zip(razdeli(a_, c_, 40 if d else 200), razdeli(a_, c_, 40 if d else 200)[1:]): segment(q, *sorted((s * z0, s * z1)), vid, d)
            if vid == 'most':
                for zq in (a_, c_): tapa(q, s * zq, s if zq == a_ else -s, D.ZEM, D.py(s * zq) - 5)
                for zq in (a_, c_): kutia(q, R_(14.0, 1.2, 0, s * (zq + (1.2 if zq == a_ else -1.2))), D.ZEM, D.py(s * zq) - 5, 'kamak', 'kamak') if d else None
        tapa(q, s * L, s, D.ZEM, D.py(s * L) + 6.6, 'kamak')
def anker(q, s, d):
    z0, z1 = sorted((s * (D.ZA - 10), s * (D.ZA + 30)))
    for sd in ALL:
        r = (-20.0, 20.0, z0, z1); L = strana(r, sd)[3]
        for k in range(max(1, round(L / 40))):
            a0, a1 = L * k / max(1, round(L / 40)), L * (k + 1) / max(1, round(L / 40))
            q.q([P(r, sd, a0, D.ZEM), P(r, sd, a1, D.ZEM), P(r, sd, a1, 26.8), P(r, sd, a0, 26.8)], 'anker', 0, 1, 0, (26.8 - D.ZEM) / 30)
    pokriv(q, (-20.0, 20.0, z0, z1), 26.8, 'kula_s')
    for sx in (-1, 1):
        kutia(q, (*sorted((sx * 13.2, sx * 20.0)), z0, z1), 26.8, 31.5, 'anker', 'kula_s')
        if d: kutia(q, (*sorted((sx * 3.3, sx * 4.7)), *sorted((s * (D.ZA - 10), s * (D.ZA - 4)))), 27.0, 31.0, 'kula_s', 'kula_s')
def kabeli(q, d):
    st, n = (16, 5) if d else (64, 4)
    zz = razdeli(-(D.ZA - 10), -D.ZT, st) + razdeli(-D.ZT, D.ZT, st)[1:] + razdeli(D.ZT, D.ZA - 10, st)[1:]
    for x in (-D.XK[0], -D.XK[1], D.XK[1], D.XK[0]):
        for z0, z1 in zip(zz, zz[1:]):
            if abs(z0) < D.ZT - D.KD - .1 or abs(z1) < D.ZT - D.KD - .1 or abs(z0) > D.ZT + D.KD or abs(z1) > D.ZT + D.KD: trba(q, [(x, D.ky(z0), z0), (x, D.ky(z1), z1)], .6 if d else .8, n, 'kabel', kap=False, up=(1, 0, 0))
def mreja(q, d):
    """Висящите и ветрилните въжета: прозрачна лента между пътя и кабела, UV по света в клетките mreja_g / mreja_s."""
    st = 8 if d else 32
    for x in (-D.XK[0], -D.XK[1], D.XK[1], D.XK[0]):
        for s in (-1, 1):
            for cell, a, c in (('mreja_g', 0.0, D.ZT - D.KD), ('mreja_s', D.ZT + D.KD, D.ZA - 10)):
                zs = razdeli(a, c, st)
                if cell == 'mreja_g': uv = lambda z, y: ((D.ZT - abs(z)) / D.ZT, (y - D.MG['y'][0]) / (D.MG['y'][1] - D.MG['y'][0]))
                else: uv = lambda z, y: ((abs(z) - D.MS['u'][0]) / (D.MS['u'][1] - D.MS['u'][0]), (y - D.MS['y'][0]) / (D.MS['y'][1] - D.MS['y'][0]))
                for z0, z1 in zip(zs, zs[1:]):
                    z0, z1 = s * z0, s * z1; yb0, yb1, yt0, yt1 = D.py(z0) + .3, D.py(z1) + .3, D.ky(z0), D.ky(z1)
                    pts = [(x, yb0, z0), (x, yb1, z1), (x, yt1, z1), (x, yt0, z0)]; F(q, pts, cell, [uv(p[2], p[1]) for p in pts], (1, 0, 0))
def zemya(q, d):
    for s, L in ((-1, D.ZM), (1, D.ZB)):
        r = (-70.0, 70.0, *sorted((s * 330.0, s * (L + 40)))); prosto(q, r, -2, D.ZEM, 'kamak'); pokriv(q, r, D.ZEM, 'zemya', 40 if d else None)
    pokriv(q, (-140.0, 140.0, -330.0, 330.0), 0, 'voda', 110 if d else None)
for q, d in ((b, True), (l, False)):
    for zc in (-D.ZT, D.ZT): kula(q, zc, d)
    platno(q, d); kabeli(q, d); mreja(q, d); zemya(q, d)
    for s in (-1, 1): anker(q, s, d)
for z in range(-int(D.ZM) + 20, int(D.ZB) - 10, 32):
    if abs(abs(z) - D.ZT) < 14: continue
    for sx in (-1, 1): konus(b, .22, D.py(z) + 6.6, .22, D.py(z) + 9.4, 4, 'kabel', 0, 1, (sx * 2.6, z)); konus(b, .45, D.py(z) + 9.4, .2, D.py(z) + 10.2, 4, 'lampa', 0, 1, (sx * 2.6, z))
o0, o1 = kraj(b, l, None)
if '--render' in ARGV:
    V = {'cyala': ((900, 300, 760), (0, 30, -90), 26, 1600, 900), 'kula': ((60, 70, 330), (0, 62, 243), 30, 1000, 1300), 'pat': ((0, 47.0, -120), (0, 62, -243), 30, 1300, 900),
         'otdolu': ((150, 14, -40), (0, 50, -200), 30, 1300, 900), 'daleko': ((1700, 160, 240), (0, 48, 0), 55, 1400, 800), 'podhod': ((110, 25, 780), (0, 18, 600), 32, 1300, 900)}
    snimki(o0, o1, V, ['cyala', 'kula', 'pat'], None, sila=1.4, zemya=(.3, .32, .3))
