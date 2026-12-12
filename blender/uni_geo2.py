# uni_geo2.py — класически детайли върху uni_geo.py: стени с истински арки, архиволти, корнизи-пръстени, колони, фигури, пътеки (заоблени ъгли).
import math
import uni_geo as U
from uni_geo import *
uvp = U.uvp
def pr(q, r, o0, y0, o1, y1, cell, tile=None, sides=ALL, v=(0, 1), obr=False):
    """Пръстен около правоъгълник: издаване o0 на y0 → o1 на y1 (корниз, фриз, цокъл, стряха)."""
    for sd in sides:
        L = strana(r, sd)[3]; n = max(1, round(L / tile)) if tile else 1; e = lambda t, o, y: P(r, sd, -o + (L + 2 * o) * t, y, o)
        for k in range(n): p = [e(k / n, o0, y0), e((k + 1) / n, o0, y0), e((k + 1) / n, o1, y1), e(k / n, o1, y1)]; q.q(p[::-1] if obr else p, cell, 0, 1, *v)
def korniz(q, r, y0, y1, iz, cell, gor, tile=8, sides=ALL, o=0.0): h = y1 - y0; pr(q, r, o, y0, o + iz, y0 + h * 0.45, cell, tile, sides, (0, 0.45)); pr(q, r, o + iz, y0 + h * 0.45, o + iz, y1, cell, tile, sides, (0.45, 1)); pr(q, r, o + iz, y1, o - 0.4, y1 + 0.05, gor, None, sides)
def arkada(q, r, sd, y0, y1, ots, cell, tw, n=10, dep=1.0, sv='svod', stuklo=None, off=0.0, strani=True, stc=None, A=(None, None), prag=None):
    """Стена с арки. ots: [(център, полуширина, пета, долу)]; cell е широка tw метра и висока y1−y0; stuklo — клетка на дълбочина dep."""
    L = strana(r, sd)[3]; a_, b_ = A[0] or 0.0, L if A[1] is None else A[1]; e = lambda a, y, o=0.0: P(r, sd, a, y, off - o)
    def g(p):
        m0, m1 = min(a for a, _ in p), max(a for a, _ in p); bs_ = math.floor(m0 / tw + 1e-6) * tw
        if m1 > bs_ + tw: bs_ = m1 - tw
        q.face([e(a, y) for a, y in p], [uvp(cell, (a - bs_) / tw, (y - y0) / (y1 - y0)) for a, y in p])
    def zid(a0, a1, v0, v1):
        while a0 < a1 - 1e-5: c = min(a1, (math.floor(a0 / tw + 1e-6) + 1) * tw); g([(a0, v0), (c, v0), (c, v1), (a0, v1)]); a0 = c
    x = a_
    for (c, R, yp, yd) in sorted(ots):
        zid(x, c - R, y0, y1); x = c + R
        if yd > y0 + 1e-4: zid(c - R, c + R, y0, yd); q.q([e(c - R, yd), e(c + R, yd), e(c + R, yd, dep), e(c - R, yd, dep)], prag or sv)
        a = [(c - R * math.cos(math.pi * k / n), yp + R * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (a0, v0), (a1, v1) in zip(a, a[1:]): g([(a0, v0), (a1, v1), (a1, y1), (a0, y1)])
        if dep:
            if strani: q.q([e(c - R, yd), e(c - R, yd, dep), e(c - R, yp, dep), e(c - R, yp)], stc or sv); q.q([e(c + R, yd, dep), e(c + R, yd), e(c + R, yp), e(c + R, yp, dep)], stc or sv)
            for k, ((a0, v0), (a1, v1)) in enumerate(zip(a, a[1:])): q.q([e(a0, v0), e(a0, v0, dep), e(a1, v1, dep), e(a1, v1)], sv, 0, 1, (k % 4) / 4, (k % 4 + 1) / 4)
        if stuklo: F = [(c - R, yd), (c + R, yd)] + a[::-1]; q.face([e(u, y, dep) for u, y in F], [uvp(stuklo, (u - c + R) / (2 * R), (y - yd) / (yp + R - yd)) for u, y in F])
    zid(x, b_, y0, y1)
def arhivolt(q, r, sd, c, yp, R0, R1, off, n, cell):
    e = lambda R, k, o: P(r, sd, c - R * math.cos(math.pi * k / n), yp + R * math.sin(math.pi * k / n), o)
    for k in range(n): q.q([e(R0, k, off), e(R0, k + 1, off), e(R1, k + 1, off), e(R1, k, off)], cell); q.q([e(R1, k, off), e(R1, k + 1, off), e(R1, k + 1, 0), e(R1, k, 0)], cell); q.q([e(R0, k, 0), e(R0, k + 1, 0), e(R0, k + 1, off), e(R0, k, off)], cell)
def kolona(q, c, y0, y1, r, n, cell='kolona', kap='kap', baza=0.5, ent=0.83, abak=1.35, hk=None, reps=2):
    hk = hk or 1.1 * r; yb = y0 + baza * r; yk = y1 - hk - 0.45 * r; ym = yb + (yk - yb) * 0.4
    if baza: kutia(q, R_(r * 1.3, r * 1.3, *c), y0, yb, kap, kap)
    konus(q, r, yb, r * 0.97, ym, n, cell, 0, reps, c, (0, 0.4)); konus(q, r * 0.97, ym, r * ent, yk, n, cell, 0, reps, c, (0.4, 1)); konus(q, r * ent, yk, r * 1.22, yk + hk, n, kap, 0, reps, c); kutia(q, R_(r * abak, r * abak, *c), yk + hk, y1, kap, kap, dolu=kap)
def figura(q, c, y, h, cell, n=6, gl=0.0, krila=False, ryka=None, sed=False):
    """Стилизирана статуя; gl — посока на лицето (0 = +Z), ryka — (наляво, нагоре) за вдигната ръка."""
    f = (math.sin(gl), math.cos(gl)); s = (f[1], -f[0]); w = lambda a, b, yy: (c[0] + s[0] * a * h + f[0] * b * h, y + yy * h, c[1] + s[1] * a * h + f[1] * b * h); o = lambda r0, y0, r1, y1, b=0.0: konus(q, r0 * h, y + y0 * h, r1 * h, y + y1 * h, n, cell, 0, 1, (c[0] + f[0] * b * h, c[1] + f[1] * b * h))
    if sed: kutia(q, R_(0.17 * h, 0.17 * h, *c), y, y + 0.32 * h, cell, cell); [greda(q, w(a, 0.05, 0.36), w(a * 1.1, 0.34, 0.33), 0.13 * h, cell) for a in (-0.08, 0.08)]; [greda(q, w(a * 1.1, 0.32, 0.36), w(a * 1.1, 0.34, 0.0), 0.11 * h, cell) for a in (-0.08, 0.08)]; o(0.14, 0.30, 0.12, 0.5)
    else: o(0.185, 0, 0.15, 0.22); o(0.15, 0.22, 0.10, 0.54)
    o(0.10, 0.54 if not sed else 0.48, 0.135, 0.72); o(0.135, 0.72, 0.13, 0.79); o(0.13, 0.79, 0.04, 0.845); o(0.04, 0.84, 0.062, 0.89); o(0.062, 0.89, 0.062, 0.945); o(0.062, 0.945, 0.035, 0.985); o(0.035, 0.985, 0, 1.0)
    for sd in (-1, 1):
        if ryka and sd == 1: greda(q, w(0.14, 0, 0.77), w(0.14 + ryka[0], 0.04, 0.77 + ryka[1]), 0.06 * h, cell, kapaci=True)
        else: greda(q, w(sd * 0.12, 0, 0.76), w(sd * 0.19, 0.03, 0.56), 0.06 * h, cell, 0.05 * h); greda(q, w(sd * 0.19, 0.03, 0.57), w(sd * 0.12, 0.16, 0.48), 0.05 * h, cell, kapaci=True)
        if krila: p = [w(sd * 0.06, -0.12, 0.80), w(sd * 0.40, -0.22, 1.08), w(sd * 0.46, -0.22, 0.62), w(sd * 0.12, -0.14, 0.42)]; q.q(p, cell); q.q(p[::-1], cell)
def pateka(q, pts, y0, y1, cell, tile, v=(0, 1), zatv=False, pts1=None, s0=0.0):
    """Вертикална лента по пътека (x, z), гледана отвън отляво надясно; текстурата тече по дължината. pts1 — друга пътека за горния ръб."""
    A = list(pts) + ([pts[0]] if zatv else []); C = list(pts1 or pts) + ([(pts1 or pts)[0]] if zatv else []); s = s0
    for i in range(len(A) - 1):
        L = math.dist(A[i], A[i + 1])
        if L < 1e-4: continue
        a = 0.0
        while a < L - 1e-4:
            u = (s / tile) % 1.0; u = 0.0 if u > 0.9999 else u; m = min(L - a, (1 - u) * tile); e = lambda K, t, y: (K[i][0] + (K[i + 1][0] - K[i][0]) * t, y, K[i][1] + (K[i + 1][1] - K[i][1]) * t)
            q.q([e(A, a / L, y0), e(A, (a + m) / L, y0), e(C, (a + m) / L, y1), e(C, a / L, y1)], cell, u, u + m / tile, *v); a += m; s += m
    return s
def plocha(q, pts, y, cell, dolu=False):      # плосък многоъгълник (изпъкнал) — ветрило от центъра
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for a, c in zip(pts, list(pts[1:]) + [pts[0]]): p = [(a[0], y, a[1]), (c[0], y, c[1]), (cx, y, cz)]; q.t(p[::-1] if dolu else p, cell)
