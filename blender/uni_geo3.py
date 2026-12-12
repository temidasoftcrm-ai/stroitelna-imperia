# uni_geo3.py — куполи, луковици, двускатни покриви, пинакли, кокошници, кръстове (11.12.2026, върху uni_geo2.py).
from uni_geo2 import *
LUK = [(0.60, 0), (0.84, 0.09), (0.98, 0.22), (1.0, 0.32), (0.90, 0.46), (0.68, 0.60), (0.42, 0.73), (0.20, 0.85), (0.07, 0.95), (0.03, 1.0)]
SFERA = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 18, 36, 54, 70, 82)] + [(0.03, 1.0)]
def vyrt(q, c, prof, n, cell, reps=1, rot=0.0, tw=0.0, arc=1.0, v=(0, 1)):
    """Ротационно тяло по профил [(радиус, y)]; tw — усукване (радиани) от долу до горе, arc — част от кръга (започва от rot и върви надясно, гледано отвън)."""
    S = [0.0]; [S.append(S[-1] + math.dist(a, b)) for a, b in zip(prof, prof[1:])]; e = lambda i, k: (lambda a: (c[0] + prof[i][0] * math.cos(a), prof[i][1], c[1] + prof[i][0] * math.sin(a)))(rot - 2 * math.pi * arc * k / n + tw * S[i] / S[-1])
    for i in range(len(prof) - 1):
        v0, v1 = (v[0] + (v[1] - v[0]) * S[j] / S[-1] for j in (i, i + 1))
        for k in range(n):
            u0 = (k * reps / n) % 1; u0 = 0 if u0 > 0.9999 else u0; u1 = min(1, u0 + reps / n)
            if prof[i + 1][0] < 1e-3: q.t([e(i, k), e(i, k + 1), (c[0], prof[i + 1][1], c[1])], cell, ((u0, v0), (u1, v0), ((u0 + u1) / 2, v1)))
            else: q.q([e(i, k), e(i, k + 1), e(i + 1, k + 1), e(i + 1, k)], cell, u0, u1, v0, v1)
def kupol(q, c, R, y, h, n, cell, reps=1, prof=SFERA, **k): vyrt(q, c, [(R * r, y + h * t) for r, t in prof], n, cell, reps, **k)
def kryst(q, c, y, h, cell, w=0.16, os='x'):
    w *= h * 0.45; greda(q, (c[0], y, c[1]), (c[0], y + h, c[1]), w, cell, kapaci=True); d = 0.28 * h; p = (c[0] - d, y + h * 0.66, c[1]), (c[0] + d, y + h * 0.66, c[1])
    if os == 'z': p = (c[0], y + h * 0.66, c[1] - d), (c[0], y + h * 0.66, c[1] + d)
    greda(q, *p, w, cell, kapaci=True)
def dvuskat(q, r, y0, y1, os, cell, tile, fr=None, hip=(0, 0)):
    """Двускатен покрив; os — билото ('x'/'z'), fr — клетка за фронтоните, hip — скосяване на билото в началото/края."""
    x0, x1, z0, z1 = r; xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; A, C = (x0, x1) if os == 'x' else (z0, z1); n = max(1, round((C - A) / tile)); h = lambda a: min(max(a, A + hip[0]), C - hip[1])
    for k in range(n):
        a, b = A + (C - A) * k / n, A + (C - A) * (k + 1) / n
        if os == 'x': p = [(a, y0, z1), (b, y0, z1), (h(b), y1, zm), (h(a), y1, zm)]; s = [(b, y0, z0), (a, y0, z0), (h(a), y1, zm), (h(b), y1, zm)]
        else: p = [(x1, y0, b), (x1, y0, a), (xm, y1, h(a)), (xm, y1, h(b))]; s = [(x0, y0, a), (x0, y0, b), (xm, y1, h(b)), (xm, y1, h(a))]
        q.q(p, cell); q.q(s, cell)
    K = [[(x1, y0, z1), (x1, y0, z0), (x1 - hip[1], y1, zm)], [(x0, y0, z0), (x0, y0, z1), (x0 + hip[0], y1, zm)]] if os == 'x' else [[(x0, y0, z1), (x1, y0, z1), (xm, y1, z1 - hip[1])], [(x1, y0, z0), (x0, y0, z0), (xm, y1, z0 + hip[0])]]
    for p, hh in zip(K, (hip[1], hip[0])): q.t(p, cell if hh else (fr or cell))
def pinakyl(q, c, w, y0, y1, y2, cell, vr=None, n=4):
    """Пинакъл: призма с полуширина w до y1 и пирамида до y2."""
    if n == 4: prosto(q, R_(w, w, *c), y0, y1, cell)
    else: konus(q, w, y0, w, y1, n, cell, math.pi / n, n, c)
    konus(q, w * (1.62 if n == 4 else 1.2), y1, 0, y2, n, vr or cell, math.pi / n, n, c); konus(q, w, y1 - 0.02, w * (1.62 if n == 4 else 1.2), y1, n, vr or cell, math.pi / n, n, c)
def oko(q, r, sd, a, y, R, n, cell, off, ram=None, dt=0.6):
    """Кръгъл прозорец/розета/циферблат върху стена; ram — клетка за изпъкнала рамка с ширина dt."""
    e = lambda k, RR, o: P(r, sd, a + RR * math.cos(2 * math.pi * k / n), y + RR * math.sin(2 * math.pi * k / n), o)
    q.face([e(k, R, off) for k in range(n)], [uvp(cell, .5 + .5 * math.cos(2 * math.pi * k / n), .5 + .5 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    if ram:
        for k in range(n): q.q([e(k + 1, R, off + 0.25), e(k, R, off + 0.25), e(k, R + dt, off + 0.25), e(k + 1, R + dt, off + 0.25)], ram); q.q([e(k, R + dt, 0), e(k + 1, R + dt, 0), e(k + 1, R + dt, off + 0.25), e(k, R + dt, off + 0.25)], ram); q.q([e(k + 1, R, off), e(k, R, off), e(k, R, off + 0.25), e(k + 1, R, off + 0.25)], ram)
def kokosh(q, c, R, n, y, w, h, cell, rot=0.0, naklon=0.0, s=6, ostar=1.0):
    """Ред кокошници (полукръгли щитове с остър връх) около кула."""
    for k in range(n):
        a = rot - 2 * math.pi * k / n; d, t = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); o = []
        for i in range(s + 1): g = math.pi * i / s; u, v = math.cos(g), math.sin(g) ** (0.8 if ostar == 1 else 0.6); o.append((u * 0.5, v * (1 + (0.18 if i == s // 2 else 0)) / 1.18))
        pt = lambda u, v, z=0.0: (c[0] + d[0] * (R - naklon * v + z) + t[0] * u * w, y + v * h, c[1] + d[1] * (R - naklon * v + z) + t[1] * u * w)
        q.face([pt(u, v) for u, v in o], [uvp(cell, 0.5 + u, v) for u, v in o])
        for (u0, v0), (u1, v1) in zip(o, o[1:]): q.q([pt(u0, v0), pt(u0, v0, -0.5), pt(u1, v1, -0.5), pt(u1, v1)], cell, 0.46, 0.54, 0.9, 0.98)
