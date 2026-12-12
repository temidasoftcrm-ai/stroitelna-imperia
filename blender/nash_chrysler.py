# НАШИЯТ КРАЙСЛЕР (11.12.2026) вместо Meshy assets/heavy/lm/chrysler3.glb: 319 м, 77 ет., квадратен план 59 м, 7 стоманени арки с триъгълни прозорци, орли, фриз с колела.
#   blender -b --factory-startup --python nash_chrysler.py -- [--render]
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uni_geo as U
from uni_geo import *
U.nachalo('chrysler'); b, l = B(), B(); BAY, FH = 3.3, 3.7
def telo(r, y0, y1, cell='fas', bays=8, reb=True, sides=ALL):
    for sd in sides:
        for q in (b, l): stena(q, r, sd, y0, y1, cell, bays, 24, BAY, FH)
        L = strana(r, sd)[3]; n = max(1, round(L / BAY)); bw = L / n
        if reb: [rebro(b, r, sd, max(0, k * bw - 0.45), min(L, k * bw + 0.45), y0, y1 + 0.9, 0.3, 'tuhla') for k in range(0, n + 1, 2)]
        b.q([P(r, sd, 0, y1 - 1.6, 0.12), P(r, sd, L, y1 - 1.6, 0.12), P(r, sd, L, y1, 0.12), P(r, sd, 0, y1, 0.12)], 'okr')
    for q in (b, l): pokriv(q, r, y1, 'terasa')
    bord(b, r, y1, 1.1, 'tuhla')
# ---- основата и отстъпите
r = R_(29.5, 29.5)
for sd in ALL:
    for q in (b, l): stena(q, r, sd, 0, 20, 'baza', 4, 1, 6.6, 20)
    L = 59.0; n = 9; [rebro(b, r, sd, max(0, k * L / n - 0.5), min(L, k * L / n + 0.5), 10, 20.9, 0.3, 'tuhla') for k in range(n + 1)]
    a0, a1, H, dp = L / 2 - 6.5, L / 2 + 6.5, 19.0, 1.0      # порталите
    rebro(b, r, sd, a0, a1, 0, H, dp, 'cherna', 'cherna', 'portal')
for q in (b, l): pokriv(q, r, 20, 'terasa')
bord(b, r, 20, 1.2, 'tuhla')
for sx in (1, -1):
    for sz in (1, -1): telo(R_(8.4, 8.4, sx * 20.6, sz * 20.6), 20, 62)
telo(R_(26.4, 12.2), 20, 76, sides=('+x', '-x')); telo(R_(12.2, 26.4), 20, 76.5, sides=('+z', '-z'))
telo(R_(23.1, 23.1), 20, 88); telo(R_(19.8, 19.8), 88, 104)
# ---- 31-ви етаж: фризът с колелата и крилатите капачки на радиатор
W = 16.5; r = R_(W, W); rf = R_(17.6, 17.6)
for sd in ALL:
    for q in (b, l): stena(q, rf, sd, 104, 112, 'friz', 4, 1, 4.4, 8)
for q in (b, l): pokriv(q, rf, 112, 'terasa')
bord(b, rf, 112, 1.0, 'tuhla', 0.5, 0.5)
for sx in (1, -1):
    for sz in (1, -1):
        c = (sx * 18.2, sz * 18.2); konus(b, 1.3, 109.5, 1.7, 111.5, 8, 'orel', 0, 1, c); konus(b, 1.7, 111.5, 0.5, 113.4, 8, 'orel', 0, 1, c); konus(b, 0.5, 113.4, 0.0, 114.6, 6, 'orel', 0, 1, c)
        for dx, dz in ((-sx, 0), (0, -sz)):          # крилата назад по двете фасади
            n_ = (sx, 0) if dx == 0 else (0, sz); p0 = (c[0] + n_[0] * 0.2, c[1] + n_[1] * 0.2)
            A_ = [(p0[0] + dx * a, y, p0[1] + dz * a) for a, y in ((0.8, 110.2), (5.2, 111.6), (5.8, 113.4), (0.8, 112.6))]; b.q(A_, 'orel'); b.q(A_[::-1], 'orel')
# ---- кулата 112–222 м: ъгли с хоризонтални прозорци, среда с вертикални ивици
L = 2 * W
for sd in ALL:
    for q in (b, l):
        stena(q, r, sd, 112, 211, 'ugal', 2, 24, BAY, FH, a0=0, a1=6.6, b0=0); stena(q, r, sd, 112, 211, 'ugal', 2, 24, BAY, FH, a0=L - 6.6, a1=L, b0=0)
        stena(q, r, sd, 112, 211, 'kula', 6, 24, BAY, FH, a0=6.6, a1=L - 6.6, b0=0); stena(q, r, sd, 211, 222, 'gore', 10, 1, BAY, 11, sluch=False)
    for k in range(7): a = 6.6 + k * 3.3; rebro(b, r, sd, a - 0.5, a + 0.5, 112, 211.6, 0.32, 'tuhla')
    for k in range(11): a = k * 3.3; rebro(b, r, sd, max(0, a - 0.45), min(L, a + 0.45), 211.6, 222.4, 0.5, 'tuhla')
for q in (b, l): pokriv(q, r, 222, 'terasa')
bord(b, r, 221.6, 1.3, 'stoman', 0.5, 0.9)
# орлите (по един на ъгъл, навън по диагонала)
def orel(sx, sz):
    d = (sx * 0.7071, sz * 0.7071); n = (-d[1], d[0]); S = [(-1.5, 221.8, 1.5, 1.4), (1.8, 222.2, 1.25, 1.25), (3.8, 222.9, 0.8, 0.85), (5.0, 223.1, 0.62, 0.6), (5.9, 222.6, 0.16, 0.2)]      # (навън, y, полуширина, полувисочина)
    R0 = [[(sx * W + d[0] * o + n[0] * w * u, y + h * v, sz * W + d[1] * o + n[1] * w * u) for u, v in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for o, y, w, h in S]
    for A_, C in zip(R0, R0[1:]):
        for i in range(4): j = (i + 1) % 4; b.q([A_[i], A_[j], C[j], C[i]], 'orel'); 
    b.q(R0[-1], 'orel')
    for s in (1, -1):       # крилата
        q = [(sx * W + d[0] * o + n[0] * w * s, y, sz * W + d[1] * o + n[1] * w * s) for o, y, w in ((1.6, 222.4, 1.2), (-1.8, 222.4, 2.9), (-2.4, 225.4, 2.9), (0.6, 224.0, 1.1))]; b.q(q, 'orel'); b.q(q[::-1], 'orel')
[orel(sx, sz) for sx in (1, -1) for sz in (1, -1)]
# ---- короната
rk = R_(12.6, 12.6)
for sd in ALL:
    for q in (b, l): stena(q, rk, sd, 222, 233.4, 'fas', 8, 24, BAY, FH)
N = 14
def arka(q, w, y0, yv, cell, dol=0.0, n=N, rr=None, dl='stoman', p=2.3):
    """Кръстосан свод: две изтеглени арки с полуширина w (челата на ±w), стъпка y0, връх yv; dol — права част надолу."""
    xs = [math.cos(math.pi * k / n) for k in range(n + 1)]; xs = [math.copysign(abs(x) ** 0.8, x) for x in xs]; pr = [(x * w, y0 + (yv - y0) * (1 - abs(x) ** p)) for x in xs]; r = rr or R_(w, w); L = strana(r, '+z')[3]
    for sd in ALL:
        L = strana(r, sd)[3]; m = L / 2; q.face([P(r, sd, m + a, y) for a, y in pr][::1], [U.uvp(cell, (a / w + 1) / 2, (y - y0) / (yv - y0)) for a, y in pr])
        if dol: q.q([P(r, sd, m - w, y0 - dol), P(r, sd, m + w, y0 - dol), P(r, sd, m + w, y0), P(r, sd, m - w, y0)], dl)
    for (a0, ya), (a1, yb) in zip(pr, pr[1:]):      # сводовете (двете посоки)
        q.q([(a0, ya, w), (a0, ya, -w), (a1, yb, -w), (a1, yb, w)], 'stoman'); q.q([(-w, ya, a0), (w, ya, a0), (w, yb, a1), (-w, yb, a1)], 'stoman')
SH = [(13.3, 232.5, 252.0), (12.2, 239.5, 258.5), (10.9, 246.5, 264.5), (9.4, 253.0, 270.0), (7.7, 259.5, 275.2), (5.9, 265.5, 280.0), (4.1, 271.0, 284.2)]
for i, (w, y0, yv) in enumerate(SH): arka(b, w, y0, yv, 'luk', 9.5); arka(l, w, y0, yv, 'luk', 9.5, 6)
# тухлените еркери с арка (четирите страни)
for sd in ALL:
    for q, n in ((b, 12), (l, 6)):
        r = R_(14.6, 14.6); L = strana(r, sd)[3]; m = L / 2; w = 7.6; yb, ys, yv = 222, 237.2, 244.0; pr = [(w * math.cos(math.pi * k / n), ys + (yv - ys) * math.sin(math.pi * k / n)) for k in range(n + 1)]; F = [(-w, yb), (w, yb)] + pr
        q.face([P(r, sd, m + a, y) for a, y in F], [U.uvp('luk_t', (a / w + 1) / 2, (y - yb) / (yv - yb)) for a, y in F])
        E = [(w, yb)] + pr + [(-w, yb)]
        for (a0, y0), (a1, y1) in zip(E, E[1:]): q.q([P(r, sd, m + a0, y0), P(r, sd, m + a0, y0, -4.5), P(r, sd, m + a1, y1, -4.5), P(r, sd, m + a1, y1)], 'tuhla' if abs(a0 - a1) < 0.01 else 'stoman')
# ---- шпилът (вдлъбнат, четиристенен + ребра)
pr = [(3.3, 276.0), (2.5, 283.0), (1.75, 289.0), (1.15, 296.0), (0.65, 304.5), (0.28, 313.0), (0.0, 319.0)]
for (r0, y0), (r1, y1) in zip(pr, pr[1:]): konus(b, r0, y0, r1, y1, 8, 'shpil', math.pi / 8)
konus(l, 3.0, 276, 1.15, 296, 4, 'shpil', math.pi / 4); konus(l, 1.15, 296, 0, 319, 4, 'shpil', math.pi / 4)
kutia(b, R_(0.35, 0.35), 318.9, 319.6, 'avia', 'avia')
for x, z, hx, hz, yy, h in ((25.5, 20, 2.4, 3, 62, 3), (-20, -25, 3, 2.2, 62, 3.2), (-26, 18, 2, 3, 62, 2.6), (20, -26, 3, 1.8, 62, 2.8), (21.4, 0, 1.2, 5, 88, 2.6), (0, -21.4, 5, 1.2, 88, 2.6), (-21.4, 4, 1.2, 4, 88, 2.4)): kutia(b, R_(hx, hz, x, z), yy, yy + h, 'tuhla', 'pokriv')
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((300, 150, 420), (0, 158, 0), 50, 700, 1300), 'cyala2': ((-430, 260, 260), (0, 152, 0), 52, 700, 1300), 'korona': ((62, 290, 108), (0, 258, 0), 40, 900, 1300), 'orli': ((46, 246, 46), (3, 228, 3), 34, 900, 1300), 'sreda': ((75, 120, 110), (0, 78, 0), 30, 900, 1300), 'vhod': ((46, 12, 78), (2, 17, 29), 34, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'korona'], ('chrysler3', 319 / 1.9, 0, ['cyala', 'korona']), sila=1.3)
