# uni_geo_ny.py — Ню Йорк, част 9 (12.12.2026), върху uni_geo5.py: изпъкнал многоъгълник с обли ъгли и отместване, лофт с клетки от зададена височина, издатина върху ръб.
from uni_geo5 import *
def kontur(V, rad, seg, o=0.0):
    """V — върхове на изпъкнал многоъгълник (x, z); rad[i] — радиус на заобляне в i-тия ъгъл, seg[i] — части на дъгата; o — отместване навън (м).
    Точките са в посоката на rect() (sam_orient) и техният брой не зависи от o — става за lent()/лофт между различни отмествания."""
    n = len(V); cx = sum(p[0] for p in V) / n; cz = sum(p[1] for p in V) / n
    def nor(a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); nx, nz = dz / L, -dx / L
        return (nx, nz) if nx * ((a[0] + b[0]) / 2 - cx) + nz * ((a[1] + b[1]) / 2 - cz) > 0 else (-nx, -nz)
    out = []
    for i in range(n):
        a, p, b = V[i - 1], V[i], V[(i + 1) % n]; n0, n1 = nor(a, p), nor(p, b); re = max(rad[i] + o, .15); r, o = re - o, o
        d0 = n0[0] * p[0] + n0[1] * p[1] - r; d1 = n1[0] * p[0] + n1[1] * p[1] - r; det = n0[0] * n1[1] - n0[1] * n1[0]
        c = ((d0 * n1[1] - d1 * n0[1]) / det, (n0[0] * d1 - n1[0] * d0) / det); a0, a1 = math.atan2(n0[1], n0[0]), math.atan2(n1[1], n1[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; k = seg[i]
        out += [(c[0] + (r + o) * math.cos(a0 + da * j / k), c[1] + (r + o) * math.sin(a0 + da * j / k)) for j in range(k + 1)] if k else [(c[0] + (r + o) * (n0[0] + n1[0]) / max(1e-6, 1 + n0[0] * n1[0] + n0[1] * n1[1]), c[1] + (r + o) * (n0[1] + n1[1]) / max(1e-6, 1 + n0[0] * n1[0] + n0[1] * n1[1]))]
    return sam_orient(out)
def lofty(q, K, y0, y1, cell, H, W=None):
    """Лофт по контура K (списък точки) от y0 до y1; клетката е висока H м и започва от y0 (етажите съвпадат с y0)."""
    y = y0
    while y < y1 - 1e-4: yb = min(y1, y + H); lent(q, K, K, y, yb, cell, H, y, True, W); y = yb
def obrych(q, A, C, ya, yb, cell, v=(0, 1), W=None):
    """Наклонена/хоризонтална лента между контури A (на ya) и C (на yb), v — частта от клетката по височина."""
    n = len(A)
    for i in range(n):
        k = (i + 1) % n; L = max(math.dist(A[i], A[k]), math.dist(C[i], C[k])); m = max(1, math.ceil(L / W - 1e-6)) if W else 1
        for j in range(m):
            t0, t1 = j / m, (j + 1) / m; l = lambda P_, t: (P_[i][0] + (P_[k][0] - P_[i][0]) * t, P_[i][1] + (P_[k][1] - P_[i][1]) * t)
            a, b, c, d = l(A, t0), l(A, t1), l(C, t1), l(C, t0); uu = min(1, L / m / W) if W else 1
            if math.dist(a, b) < 1e-5 and math.dist(c, d) < 1e-5: continue
            q.q([(a[0], ya, a[1]), (b[0], ya, b[1]), (c[0], yb, c[1]), (d[0], yb, d[1])], cell, 0, uu, *v)
def gore(q, pts, y, cell, up=True):
    """Плосък изпъкнал многоъгълник на височина y с лице нагоре (up) или надолу — независимо от реда на точките."""
    s = sum(a[0] * -b[1] - b[0] * -a[1] for a, b in zip(pts, pts[1:] + pts[:1])); P_ = pts if (s > 0) == up else pts[::-1]
    q.face([(p[0], y, p[1]) for p in P_], [uvp(cell, .5 + .5 * math.cos(2 * math.pi * i / len(P_)), .5 + .5 * math.sin(2 * math.pi * i / len(P_))) for i in range(len(P_))])
def izdatina(q, p0, p1, t0, t1, y0, y1, dep, cell, H, W, bok=None, kap='kamyk', dolu=True, c=(0, 0)):
    """Издатина (еркер) върху ръба p0→p1 (в посоката на контура, лицето навън вдясно като в lent) между части t0…t1, дълбочина dep."""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L; nx, nz = uz, -ux
    if nx * ((p0[0] + p1[0]) / 2 - c[0]) + nz * ((p0[1] + p1[1]) / 2 - c[1]) < 0: nx, nz = -nx, -nz
    a = (p0[0] + dx * t0, p0[1] + dz * t0); b = (p0[0] + dx * t1, p0[1] + dz * t1); A_ = (a[0] + nx * dep, a[1] + nz * dep); B_ = (b[0] + nx * dep, b[1] + nz * dep)
    K = [a, A_, B_, b]
    y = y0
    while y < y1 - 1e-4:
        yb = min(y1, y + H); v0, v1 = 0, (yb - y) / H
        for (P0, P1, c, uw) in ((a, A_, bok or cell, dep / W), (A_, B_, cell, None), (B_, b, bok or cell, dep / W)):
            m = 1 if uw else max(1, math.ceil(math.dist(P0, P1) / W - 1e-6)); u1 = min(1, uw) if uw else min(1, math.dist(P0, P1) / m / W)
            for j in range(m):
                s0, s1 = j / m, (j + 1) / m; e = lambda s: (P0[0] + (P1[0] - P0[0]) * s, P0[1] + (P1[1] - P0[1]) * s); p, r_ = e(s0), e(s1)
                q.q([(p[0], y, p[1]), (r_[0], y, r_[1]), (r_[0], yb, r_[1]), (p[0], yb, p[1])], c, 0, u1, v0, v1)
        y = yb
    gore(q, [a, b, B_, A_], y1, kap)
    if dolu: gore(q, [a, b, B_, A_], y0, kap, False)
