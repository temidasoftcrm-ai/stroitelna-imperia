# НАШЕТО ЛОНДОНСКО ОКО (11.12.2026) вместо assets/heavy/lm/londoneye2.glb: 135 м, обръч Ø120, 32 стъклени кабини отвън, А-образна опора от страната на брега (−Z), реката е към +Z; оста на колелото е z, центърът му (0, 69, 0).
#   ./uni.sh oko
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('oko', seed=2000, grub=.45, metal=.05); b, l = B(), B(); PI = math.pi; HY, RV, RN = 69.0, 60.0, 55.6
W = lambda R, a, z: (R * math.cos(a), HY + R * math.sin(a), z)
def obr(q, R, z, r, n, cell, s=6):      # обръч от тръби без капаци
    K = []
    for k in range(n): a = 2 * PI * k / n; K.append([W(R + r * math.cos(2 * PI * j / s), a, z + r * math.sin(2 * PI * j / s)) for j in range(s)])
    for k in range(n):
        A_, C = K[k], K[(k + 1) % n]
        for j in range(s): i = (j + 1) % s; q.q([A_[i], A_[j], C[j], C[i]], cell, j / s, (j + 1) / s)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    nr = F(64, 24); [obr(q, RV, z, .48, nr, 'rim', F(6, 3)) for z in (-3.4, 3.4)]; obr(q, RN, 0, .55, nr, 'rim', F(6, 3))
    for k in range(F(64, 16)):      # решетката на обръча
        a0, a1 = 2 * PI * k / F(64, 16), 2 * PI * (k + 1) / F(64, 16); am = (a0 + a1) / 2
        for z in (-3.4, 3.4): trba(q, [W(RV, a0, z), W(RN, am, 0)], F(.2, .4), 3, 'rim', kap=False); d and trba(b, [W(RN, am, 0), W(RV, a1, z)], .2, 3, 'rim', kap=False)
        d and trba(b, [W(RV, a0, -3.4), W(RV, a1 if k % 2 else a0, 3.4)], .2, 3, 'rim', kap=False)
    for k in range(F(64, 24)): a = 2 * PI * (k + .5) / F(64, 24); s = 1 if k % 2 else -1; trba(q, [(2.9 * math.cos(a + s * .35), HY + 2.9 * math.sin(a + s * .35), s * 4.4), W(RN, a, 0)], F(.1, .2), 3, 'zhica', kap=False)      # жиците
    # главината и оста
    trba(q, [(0, HY, -15), (0, HY, -5.6), (0, HY, 6.6)], [1.7, 1.75, 1.5], F(14, 6), 'glavina', 2); [trba(q, [(0, HY, z - .55), (0, HY, z + .55)], 3.3, F(20, 8), 'glavina', 2) for z in (-4.4, 4.4)]; trba(q, [(0, HY, -4.4), (0, HY, 4.4)], 2.4, F(16, 6), 'glavina', 2, kap=False); trba(q, [(0, HY, 6.6), (0, HY, 7.4)], [1.5, .5], F(14, 6), 'cherven')
    # ---- 32 кабини: яйцевидни, с две обхващащи халки и рамена
    nk = 32
    for k in range(nk):
        a = 2 * PI * (k + .5) / nk; c = W(RV + 3.3, a, 0); Zs, Rs = ((-4.0, -3.5, -2.3, 0, 2.3, 3.5, 4.0), (.55, 1.35, 1.95, 2.1, 1.95, 1.35, .55)) if d else ((-3.9, 0, 3.9), (1.2, 2.1, 1.2))
        trba(q, [(c[0], c[1], z) for z in Zs], list(Rs), F(10, 5), 'kabina', 1, rot=PI / 2, kapc='byalo')
        if d:
            trba(b, [(c[0], c[1] - 1.02, z) for z in (-3.3, -2.2, 2.2, 3.3)], [.75, 1.32, 1.32, .75], 5, 'dyno', el=.82)      # подът с климатиците
            for z in (-1.55, 1.55): K_ = [(2.24 * math.cos(2 * PI * j / 10), 2.24 * math.sin(2 * PI * j / 10)) for j in range(11)]; [b.q([(c[0] + m[0], c[1] + m[1], z + .2), (c[0] + m[0], c[1] + m[1], z - .2), (c[0] + n_[0], c[1] + n_[1], z - .2), (c[0] + n_[0], c[1] + n_[1], z + .2)], 'prasten') for m, n_ in zip(K_, K_[1:])]; trba(b, [W(RV + 1.15, a, z), W(RV, a, 3.4 if z > 0 else -3.4)], .26, 4, 'byalo', kap=False)
    # ---- А-образната опора и въжетата назад
    for s in (-1, 1): trba(q, [(s * 1.6, HY - .4, -12.5), (s * 8.5, HY * .66, -19.2), (s * 17.5, HY * .30, -28.0), (s * 24.5, 2.0, -34.6)], [1.15, 1.75, 1.7, 1.0], F(12, 5), 'pilon', 1); kutia(q, R_(3.4, 3.4, s * 24.7, -34.8), 1.8, 3.0, 'beton', 'beton')
    trba(q, [(-2.4, HY - .6, -13), (2.4, HY - .6, -13)], 1.25, F(10, 5), 'pilon')
    for x0, x1 in ((-1.3, -5), (-.5, -2), (.5, 2), (1.3, 5)): trba(q, [(x0, HY + .6, -14.6), (x1, 3, -66)], F(.22, .35), F(5, 3), 'byalo', kap=False)
    kutia(q, R_(8, 3.4, 0, -66.5), 1.8, 4.2, 'beton', 'beton')
    # ---- брегът: плочи, трева, стената към реката
    r = (-62, 62, -76, -13); prosto(q, r, 0, 1.8, 'stena') if not d else pr(b, r, 0, 0, 0, 1.8, 'stena', 14); pokriv(q, r, 1.8, 'ploch', F(12, None)); pr(q, r, 0, 1.8, 0, 3.0, 'stena', F(14, None), ('+z',), (.5, 1)); pr(q, r, -.6, 1.8, -.6, 3.0, 'stena', F(14, None), ('+z',), (.5, 1), obr=True); q.q([(-62, 3.0, -13), (62, 3.0, -13), (62, 3.0, -13.6), (-62, 3.0, -13.6)], 'beton')
    for s in (-1, 1): kutia(q, (*sorted((s * 33, s * 59)), -72, -44), 1.8, 2.1, 'beton', 'treva'); kutia(q, (*sorted((s * 10, s * 22)), -72, -50), 1.8, 2.1, 'beton', 'treva')
    # ---- кеят под колелото
    for r in ((-34, 34, -8.5, -3.6), (-34, 34, 3.6, 8.5), (-15, 15, -3.6, 3.6)): kutia(q, r, 1.1, 1.75, 'beton', 'ploch' if r[1] == 15 else 'paluba', dolu='beton')
    for x in (-30, 30, -10, 10): kutia(q, R_(1.4, 2.6, x, -10.8), 1.75, 2.0, 'paluba', 'paluba', dolu='beton') if abs(x) > 20 else kutia(q, R_(1.6, 2.6, x, -10.8), 1.5, 2.2, 'byalo', 'paluba', dolu='byalo')
    for r in ((-34, 34, -8.5, 8.5),): pr(q, r, -.15, 1.75, -.15, 2.95, 'ograda', F(9, None), ('+z', '+x', '-x')); pr(q, r, -.2, 1.75, -.2, 2.95, 'ograda', F(9, None), ('+z', '+x', '-x'), obr=True)
    for x in (-31, -20, -8, 8, 20, 31): [konus(q, .75, 0, .75, 1.1, F(8, 4), 'beton', 0, 1, (x, z)) for z in (-6, 6)]
    for s in (-1, 1):      # буферните рами с гумите, които въртят обръча
        for z in (-5.6, 5.6): trba(q, [(s * 22, 1.7, z), (s * 25.5, 14.6, z)], [.6, .42], F(8, 4), 'pilon'); trba(q, [(s * 30, 1.7, z), (s * 25.5, 14.6, z)], [.5, .36], F(8, 4), 'pilon'); d and trba(b, [(s * 25.5, 14.6, z - .9 * (1 if z > 0 else -1) * 1.3), (s * 25.5, 14.6, z)], .75, 10, 'cherven')
    # билетната будка, навесът
    k_ = (-9, 9, -30, -22); kutia(q, k_, 1.8, 6.2, 'budka', 'pokriv'); pr(q, k_, 0, 6.2, 1.2, 6.3, 'byalo'); pr(q, k_, 1.2, 6.3, 1.2, 6.8, 'byalo'); pokriv(q, (-10.2, 10.2, -31.2, -20.8), 6.8, 'pokriv')
for s in (-1, 1):
    for x, z in ((36, -70), (44, -68), (52, -70), (57, -60), (40, -58), (49, -56), (56, -48), (37, -47), (13, -69), (19, -62), (14, -54)): dyrvo(b, s * x, z, random.uniform(7.5, 11), 2.1)
    for x in (12, 26, 40, 54): p = (s * x, -15.6); konus(b, .2, 1.8, .1, 3, 6, 'stvol', 0, 1, p); konus(b, .09, 3, .07, 6, 5, 'stvol', 0, 1, p); kupol(b, p, .42, 5.9, .9, 7, 'fener', 1, SFERA[::2])
    for x in (30, 44): greda(b, (s * x - 1.2, 2.3, -18), (s * x + 1.2, 2.3, -18), .6, 'paluba', h=.16, kapaci=True); [kutia(b, R_(.1, .25, s * x + o, -18), 1.8, 2.25, 'stvol', 'stvol') for o in (-.9, .9)]
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((105, 52, 215), (0, 64, -8), 38, 900, 1100), 'zad': ((-125, 64, -215), (0, 62, -14), 38, 900, 1100), 'kabini': ((34, 126, 40), (4, 125, 0), 38, 900, 1100), 'glavina': ((18, 76, 34), (0, 66, -5), 34, 900, 1100), 'kei': ((34, 11, 54), (0, 11, -4), 32, 900, 1100), 'lice': ((6, 62, 245), (0, 67, 0), 43, 900, 1100)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('londoneye2', 119, .676 * 119, ['cyala']), sila=1.15, zemya=(.10, .19, .25))
