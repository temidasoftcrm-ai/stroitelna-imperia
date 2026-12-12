# uni_geo5.py — плоско лице с UV по света, плоча с извити страни (лофт по височина), профил по план (11.12.2026, върху uni_geo4.py).
from uni_geo4 import *
def lice(q, pts, cell, o, ax, W, y0, H):
    """Плоско лице: u = .5 + (p−o)·ax / W (ax — хоризонтална ос), v = (y − y0) / H."""
    q.face(pts, [uvp(cell, .5 + ((p[0] - o[0]) * ax[0] + (p[2] - o[1]) * ax[1]) / W, (p[1] - y0) / H) for p in pts])
def lent(q, A, C, ya, yb, cell, H, y0=None, zatv=True, W=None):
    """Лента между два контура A (на ya) и C (на yb) с еднакъв брой точки; u по дължината (W м на клетка, иначе 1 клетка на ръб), v по височина."""
    n = len(A); y0 = ya if y0 is None else y0
    for i in range(n if zatv else n - 1):
        k = (i + 1) % n; L = math.dist(A[i], A[k]) or math.dist(C[i], C[k]) or 1.0; Wc = W or L
        if W and L > W + 1e-3:
            m = math.ceil(L / W - 1e-6)
            for j in range(m): t0, t1 = j / m, (j + 1) / m; l = lambda P_, t: (P_[i][0] + (P_[k][0] - P_[i][0]) * t, P_[i][1] + (P_[k][1] - P_[i][1]) * t); _q(q, l(A, t0), l(A, t1), l(C, t1), l(C, t0), ya, yb, cell, (ya - y0) / H, (yb - y0) / H, 0, min(1, L / m / W))
            continue
        _q(q, A[i], A[k], C[k], C[i], ya, yb, cell, (ya - y0) / H, (yb - y0) / H, 0, min(1, L / Wc))
def _q(q, a, b, c, d, ya, yb, cell, v0, v1, u0, u1):
    P_ = [(a[0], ya, a[1]), (b[0], ya, b[1]), (c[0], yb, c[1]), (d[0], yb, d[1])]; U_ = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if math.dist(a, b) < 1e-4: P_, U_ = P_[1:], U_[1:]
    elif math.dist(c, d) < 1e-4: P_, U_ = P_[:3], U_[:3]
    q.face(P_, [uvp(cell, *x) for x in U_])
def loft(q, kontur, ys, cell, H, kapak=None, W=None, dolu=None):
    """kontur(y) → точки (x, z) отвън отляво надясно; ys — нивата; H — височина на клетката (v се повтаря през H)."""
    for ya, yb in zip(ys, ys[1:]): y0 = math.floor(ya / H + 1e-6) * H; lent(q, kontur(ya), kontur(yb), ya, yb, cell, H, y0, True, W)
    if kapak: plocha(q, kontur(ys[-1]), ys[-1], kapak)
    if dolu: plocha(q, kontur(ys[0]), ys[0], dolu, dolu=True)
def rot_rect(c, a, x0, x1, hw):
    """Правоъгълник по оста с ъгъл a (радиани, 0 = +X) от разстояние x0 до x1, полуширина hw; ред като rect()."""
    ca, sa = math.cos(a), math.sin(a); p = lambda u, v: (c[0] + u * ca - v * sa, c[1] + u * sa + v * ca)
    pts = [p(x0, hw), p(x1, hw), p(x1, -hw), p(x0, -hw)]
    return pts if ca * 0 + 1 else pts
def sam_orient(pts):
    """Подрежда контура в посоката на rect() (по часовника, гледано отгоре с Z надолу)."""
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if s < 0 else pts[::-1]
def palma(q, x, z, h, y=0.0, cell='palma', stv='stvol', n=6):
    konus(q, .32, y, .2, y + h, 5, stv, 0, 1, (x, z))
    for k in range(n):
        a = k * 2 * math.pi / n + x * .7; g = lambda R, yy, t: (x + R * math.cos(a) - t * math.sin(a), yy, z + R * math.sin(a) + t * math.cos(a)); p = [g(.1, y + h, -.2), g(2.4, y + h + .7, -.8), g(4.2, y + h - 1.5, 0), g(2.4, y + h + .7, .8)]; q.q(p, cell); q.q(p[::-1], cell)
def fontan(q, x, z, h, y=0.0, r=.35): konus(q, r, y, .06, y + h, 4, 'fontan', 0, 1, (x, z))
def kiparis(q, x, z, h, y=0.0): konus(q, .1, y, .1, y + .6, 4, 'stvol', 0, 1, (x, z)); konus(q, h * .09, y + .5, h * .1, y + h * .35, 6, 'kiparis', 0, 1, (x, z)); konus(q, h * .1, y + h * .35, 0, y + h, 6, 'kiparis', 0, 1, (x, z))
def plocha_dyga(c, R, a0, a1, t, n):
    """Извита плоча: дъга с радиус R около c, от ъгъл a0 до a1, дебелина t (контур като rect())."""
    out = [(c[0] + (R + t / 2) * math.cos(a0 + (a1 - a0) * k / n), c[1] + (R + t / 2) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inn = [(c[0] + (R - t / 2) * math.cos(a0 + (a1 - a0) * k / n), c[1] + (R - t / 2) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    return sam_orient(out + inn[::-1])
def krov_lenta(q, C, y, cell):
    """Покрив над контур от две успоредни линии (външна + обърната вътрешна) — ленти вместо ветрило."""
    m = len(C) // 2
    for i in range(m - 1): a, e = C[i], C[i + 1]; f, g = C[len(C) - 2 - i], C[len(C) - 1 - i]; q.q([(a[0], y, a[1]), (e[0], y, e[1]), (f[0], y, f[1]), (g[0], y, g[1])], cell)
def blok(q, C, H, HF=12.0, W=24, krona=4.0, krov='pokriv', cell='fas', y0=0.0, lenta=False):
    ys = [y0] + [y for y in range(int(y0 // HF + 1) * int(HF), int(H - krona), int(HF))] + [H - krona]
    loft(q, lambda y: C, ys, cell, HF, W=W); loft(q, lambda y: C, [H - krona, H], 'krona', krona, W=W)
    krov_lenta(q, C, H, krov) if lenta else plocha(q, C, H, krov)
