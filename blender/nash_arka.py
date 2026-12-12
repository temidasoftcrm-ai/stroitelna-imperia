# НАШАТА ТРИУМФАЛНА АРКА (11.12.2026) вместо Meshy assets/heavy/lm/arc2.glb: 45 × 22 × 50 м; истински проходи и в двете посоки, релефи, 4 скулптурни групи.
#   ./uni.sh arka     (лице към ±Z, дългата страна по X)
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo2 import *
U.nachalo('arka', seed=36, grub=0.9); b, l = B(), B(); r = R_(22.5, 11.0); X0, Z0 = 7.3, 4.2; H = 33.0
for q, n in ((b, 18), (l, 8)):
    for sd in ('+z', '-z'): arkada(q, r, sd, 0, H, [(22.5, X0, 21.9, 0)], 'zid', 15.0, n, 11.0, strani=False)
    for sd in ('+x', '-x'): arkada(q, r, sd, 0, H, [(11.0, Z0, 14.5, 0)], 'strana', 11.0, n * 2 // 3, 22.5 - X0, stc='kap')
    arkada(q, (X0, 22, -11, 11), '-x', 0, 21.9, [(11.0, Z0, 14.5, 0)], 'strana', 11.0, n * 2 // 3, 0); arkada(q, (-22, -X0, -11, 11), '+x', 0, 21.9, [(11.0, Z0, 14.5, 0)], 'strana', 11.0, n * 2 // 3, 0)
    pr(q, r, 0.3, 30.4, 0.3, 32.8, 'friz', 13 if q is b else 45); pr(q, r, 0.3, 30.4, 0, 30.1, 'kap', None, obr=True)
    korniz(q, r, 32.8, 35.2, 1.7, 'korniz', 'kap', 10 if q is b else 45, o=0.3); ra = R_(21.6, 10.1); pr(q, ra, 0, 35.2, 0, 45.2, 'atik', 21.6); korniz(q, ra, 45.0, 46.8, 1.1, 'golqm', 'kap', 9 if q is b else 43); pokriv(q, ra, 46.6, 'pokriv', 8 if q is b else None)
    for sd in ('+z', '-z'):
        for a0, a1 in ((0, 22.5 - X0), (22.5 + X0, 45)):
            m = (a0 + a1) / 2; rebro(q, r, sd, m - 5.4, m + 5.4, 23.3, 29.0, 0.35, 'kap', 'kap', 'pano')
            rebro(q, r, sd, m - 3.6, m + 3.6, 7.0, 19.4, 0.5, 'kap', 'kap', 'grupa'); rebro(q, r, sd, m - 4.3, m + 4.3, 0, 6.9, 2.6, 'kap')
    for sd in ('+x', '-x'): rebro(q, r, sd, 3.6, 18.4, 22.9, 29.2, 0.35, 'kap', 'kap', 'pano2')
# цокъл и импостен корниз около 4-те пилона
for sx in (1, -1):
    for sz in (1, -1):
        rp = (*sorted((sx * X0, sx * 22.5)), *sorted((sz * Z0, sz * 11.0)))
        pr(b, rp, 0.6, 0, 0.6, 1.7, 'kap', 6); pr(b, rp, 0.6, 1.7, 0.0, 2.3, 'kap', 6)
        korniz(b, rp, 19.9, 21.6, 0.65, 'korniz', 'kap', 8, sides=('+z' if sz > 0 else '-z',)); korniz(b, rp, 13.4, 14.6, 0.4, 'korniz', 'kap', 8, sides=('+z' if sz < 0 else '-z',)); korniz(b, rp, 19.9, 21.6, 0.65, 'korniz', 'kap', 8, sides=('+x' if sx > 0 else '-x',)); korniz(b, rp, 20.4, 21.7, 0.4, 'korniz', 'kap', 8, sides=('+x' if sx < 0 else '-x',))
# архиволти, ключове, крилатите победи
for sd in ALL:
    wide = sd in ('+z', '-z'); c, R, yp = (22.5, X0, 21.9) if wide else (11.0, Z0, 14.5); arhivolt(b, r, sd, c, yp, R, R + (1.3 if wide else 0.9), 0.35, 18 if wide else 12, 'arhiv')
    rebro(b, r, sd, c - 0.9, c + 0.9, yp + R - 0.5, yp + R + (1.5 if wide else 1.6), 0.9, 'kap')
    if wide:
        for s in (-1, 1):
            R1 = R + 1.35; pts = [(c + s * R1 * math.cos(t), yp + R1 * math.sin(t)) for t in [math.pi / 2 * k / 6 for k in range(1, 6)]]
            for (a0, y0), (a1, y1) in zip(pts, pts[1:]):
                F = [(a0, y0), (a1, y1), (a1, 30.0), (a0, 30.0)]; F = F[::-1] if s > 0 else F; F = F if s < 0 else [(a1, y1), (a0, y0), (a0, 30.0), (a1, 30.0)]
                b.face([P(r, sd, a, y, 0.12) for a, y in F], [U.uvp('spandr', ((a - c) / (R1 * 1.0) * s) if s > 0 else 1 - (c - a) / R1 * 1.0, (y - 22.5) / 7.6) for a, y in F])
    else:
        for a in (2.6, 19.4): rebro(b, r, sd, a - 1.5, a + 1.5, 16.0, 19.0, 0.25, 'kap', 'kap', 'medal')
# скулптурните групи (истински фигури пред релефа)
for sd in ('+z', '-z'):
    gl = 0 if sd == '+z' else math.pi
    for m in (7.6, 37.4):
        k = lambda a, o: (P(r, sd, m + a, 0, o)[0], P(r, sd, m + a, 0, o)[2])
        kutia(b, R_(2.7, 0.6, *k(0, 1.5)), 6.9, 8.6, 'kap', 'kap'); kutia(b, R_(1.3, 0.6, *k(0, 1.2)), 8.6, 11.6, 'kap', 'kap'); figura(b, k(0, 1.6), 11.6, 6.6, 'figura', 8, gl, True, (0.16, 0.22)); greda(b, (k(1.2, 1.9)[0], 17.2, k(1.2, 1.9)[1]), (k(1.5, 2.0)[0], 20.2, k(1.5, 2.0)[1]), 0.16, 'kap')
        for a, o, y, h in ((-1.75, 1.75, 8.6, 5.0), (0.1, 2.2, 8.0, 5.3), (1.85, 1.75, 8.6, 4.8), (-3.1, 1.9, 6.9, 4.5), (3.1, 1.9, 6.9, 4.3)): (figura(b, k(a, o), y, h, 'figura', 8, gl + a * 0.2, False, (0.12, 0.2) if a in (-1.75, 3.1) else None), greda(b, P(r, sd, m + a * 1.28, y, o + 0.5), P(r, sd, m + a * 1.34, y + h * 1.25, o + 0.4), 0.12, 'kap') if a in (-3.1, 1.85) else None)
# палметите по върха, площадката, вечният огън
for sd in ALL:
    L = strana(ra, sd)[3]; n = round(L / 1.9)
    for i in range(n): p = P(ra, sd, (i + 0.5) * L / n, 46.8, 0.5); konus(b, 0.62, 46.8, 0.75, 47.7, 4, 'kap', math.pi / 4, 1, (p[0], p[2])); konus(b, 0.75, 47.7, 0, 49.4, 4, 'kap', math.pi / 4, 1, (p[0], p[2]))
pr(l, ra, 0.6, 46.8, 0.5, 48.3, 'golqm', 9); kutia(b, R_(2.6, 2.0, 13, 2), 46.6, 49.0, 'kap', 'pokriv')
for q in (b, l): pr(q, r, 4.0, 0, 4.0, 0.25, 'kap', None); pokriv(q, R_(26.5, 15.0), 0.25, 'pod', 8 if q is b else None)
konus(b, 1.6, 0.25, 1.5, 0.6, 12, 'kap', 0, 1, (0, 7.5)); konus(b, 1.5, 0.6, 0, 0.62, 12, 'figura', 0, 1, (0, 7.5)); konus(b, 0.35, 0.6, 0.45, 1.0, 5, 'ogan', 0, 1, (0, 7.5)); konus(b, 0.45, 1.0, 0, 2.1, 5, 'ogan', 0, 1, (0, 7.5))
o0, o1 = kraj(b, l, 50)
if '--render' in ARGV:
    V = {'cyala': ((44, 18, 92), (0, 23.5, 0), 36, 1200, 800), 'ugal': ((-78, 46, 66), (0, 22, 0), 38, 1200, 800), 'grupa': ((24, 12, 34), (15, 15, 11), 38, 1200, 800), 'prohod': ((6, 4, 33), (-2, 16, 0), 24, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'prohod'], ('arc2', 49.5 / 1.761, 0.881 * 49.5 / 1.761, ['cyala', 'grupa']), sila=1.2, nebe=0.75)
