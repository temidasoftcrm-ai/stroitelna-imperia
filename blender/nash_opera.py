# НАШАТА ОПЕРА В СИДНИ (11.12.2026) вместо assets/heavy/lm/opera2.glb: 143 × 181 м, 67 м; двете зали с по четири двойки черупки, стъклени стени, ресторантът, подиумът с голямото стълбище към −Z.
#   ./uni.sh opera
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('opera', seed=1973, grub=.45); b, l = B(), B(); PI = math.pi
def cherupka(zala, zf, w, yf, za, ya, zb, yb, izp=.17, gl=True):
    """Двойка черупки: пета (±w, yf, zf), връх на отвора (0, ya, za), край на билото (0, yb, zb). Ребрата излизат от петата."""
    cx, cz, ug, m = zala; co, si = math.cos(ug), math.sin(ug); G = lambda x, y, z: (cx + (x * co + z * si) * m, 12.0 + (y - 12.0) * m, cz + (-x * si + z * co) * m); pos = za > zf
    for q in (b, l):
        ns, nt = (9, 9) if q is b else (3, 3)
        def pt(s, i, j, d=0.0):
            u, t = i / ns, j / nt; y = ya + (yb - ya) * (u ** 1.35) + 0.10 * (ya - yb) * math.sin(PI * u); z = za + (zb - za) * u; D = math.dist((w, yf, zf), (0, y, z)); k = math.sin(PI * t) * D * izp * (1.0 - .12 * u)
            fx, fy, fz = w, yf, zf; n = Vector((y - fy, w, 0)).normalized(); x = fx * (1 - t) + n.x * k; yy = fy + (y - fy) * t + n.y * k * .9; zz = fz + (z - fz) * t + (k * .30 if pos else -k * .30) * (1 - u); return (s * x * (1 - d), yy - d * 14, zz)
        for s in (-1, 1):
            for i in range(ns):
                for j in range(nt):
                    p = [pt(s, i, j), pt(s, i + 1, j), pt(s, i + 1, j + 1), pt(s, i, j + 1)]; uv = [(i / ns, j / nt), ((i + 1) / ns, j / nt), ((i + 1) / ns, (j + 1) / nt), (i / ns, (j + 1) / nt)]
                    if j == 0: p, uv = [p[0], p[2], p[3]], [uv[0], uv[2], uv[3]]
                    if (s > 0) != pos: p, uv = p[::-1], uv[::-1]
                    q.face([G(*x) for x in p], [uvp('plochki', *x) for x in uv])
            # ръбът на отвора: дебелина навътре и стъклото
            dz = -1.8 if pos else 1.8; th = .045
            for j in range(nt):
                a, c = pt(s, 0, j), pt(s, 0, j + 1); ai, ci = pt(s, 0, j, th), pt(s, 0, j + 1, th); a2, c2 = (ai[0], ai[1], ai[2] + dz * 3), (ci[0], ci[1], ci[2] + dz * 3)
                for p, ce in (([a, c, ci, ai], 'rab'), ([ai, ci, c2, a2], 'vytre')): p = p if (s > 0) == pos else p[::-1]; q.q([G(*x) for x in p], ce)
        for j in range(nt):      # задното затваряне под края на билото
            L0, L1 = pt(1, ns, j, .01), pt(1, ns, j + 1, .01); e = lambda L, s_: G(s_ * L[0], L[1], L[2] + (.3 if pos else -.3)); p = [e(L0, 1), e(L0, -1), e(L1, -1), e(L1, 1)]; uv = [(.5 + .5 * L0[0] / w * .8, j / nt), (.5 - .5 * L0[0] / w * .8, j / nt), (.5 - .5 * L1[0] / w * .8, (j + 1) / nt), (.5 + .5 * L1[0] / w * .8, (j + 1) / nt)]; uv = [(min(1, max(0, a_)), b_) for a_, b_ in uv]
            if not pos: p = [p[1], p[0], p[3], p[2]]
            if abs(L1[0]) < 1e-3: p, uv = p[:3], uv[:3]
            q.face(p, [uvp('plochki', *x) for x in uv])
        if gl:
            dz = -4.4 if pos else 4.4
            for j in range(nt):
                L0, L1 = pt(1, 0, j, .05), pt(1, 0, j + 1, .05); nar = (lambda y: (1 - (y - yf) / (ya - yf)) ** 1.0 * (6.5 if pos else -6.5)); e = lambda L, s_: G(s_ * L[0], L[1], L[2] + dz); p = [e(L0, -1), e(L0, 1), e(L1, 1), e(L1, -1)]; v0, v1 = j / nt, (j + 1) / nt; uv = [(.5 - .5 * L0[0] / w * .9, v0), (.5 + .5 * L0[0] / w * .9, v0), (.5 + .5 * L1[0] / w * .9, v1), (.5 - .5 * L1[0] / w * .9, v1)]; uv = [(min(1, max(0, a_)), b_) for a_, b_ in uv]
                if not pos: p = [p[1], p[0], p[3], p[2]]
                if abs(L1[0]) < 1e-3: p, uv = p[:3], uv[:3]
                q.face([G_ for G_ in p], [uvp('staklo', *x) for x in uv])
# залите: (x, z, завъртане, мащаб)
ZA, ZB = (-29, 2, math.radians(-4), 1.0), (29, 4, math.radians(5), .86)
for Z in (ZA, ZB):
    cherupka(Z, 40, 21, 13, 63, 34, 30, 25); cherupka(Z, 16, 23, 13, 41, 52, 4, 32); cherupka(Z, -14, 24, 13, 17, 67, -26, 33); cherupka(Z, -34, 19, 13, -62, 42, -22, 30)
cherupka((-50, -62, math.radians(14), .42), 4, 20, 13, 26, 38, -6, 22); cherupka((-50, -62, math.radians(14), .42), -12, 18, 13, -36, 34, -2, 22)
# подиумът
def obl(x0, x1, z0, z1, R, n): return [(x0, z1 - R)] + [(x0 + R - R * math.cos(PI / 2 * k / n), z1 - R + R * math.sin(PI / 2 * k / n)) for k in range(1, n + 1)] + [(x1 - R + R * math.sin(PI / 2 * k / n), z1 - R + R * math.cos(PI / 2 * k / n)) for k in range(0, n + 1)] + [(x1, z0), (x0, z0)]
for q, n in ((b, 10), (l, 3)):
    d = q is b; A0 = obl(-71, 71, -90, 91, 46, n); pateka(q, A0, 0, 4.0, 'granit', 24, (0, .6), True); A0i = obl(-69.8, 69.8, -88.8, 89.8, 45, n)
    cx, cz = 0, 0      # плоча: ивици (за UV)
    for i in range(len(A0)): a, c = A0[i], A0[(i + 1) % len(A0)]; m = 4 if d else 1; [q.q([(a[0] * (1 - k / m * .999), 4.0, a[1] * (1 - k / m * .999)), (c[0] * (1 - k / m * .999), 4.0, c[1] * (1 - k / m * .999)), (c[0] * (1 - (k + 1) / m * .999), 4.0, c[1] * (1 - (k + 1) / m * .999)), (a[0] * (1 - (k + 1) / m * .999), 4.0, a[1] * (1 - (k + 1) / m * .999))], 'terasa') for k in range(m)]
    for (x0, x1, z0, z1, R, y1) in ((-56, -4, -46, 66, 22, 12.4), (6, 53, -42, 58, 20, 12.0)):
        B0 = obl(x0, x1, z0, z1, R, n); pateka(q, B0, 4, 8.4, 'procep', 26, (0, 1), True); B1 = obl(x0 - 1.2, x1 + 1.2, z0, z1 + 1.2, R + 1.2, n); pateka(q, B0, 8.4, 8.6, 'granit', 24, (0, .1), True, B1); pateka(q, B1, 8.6, 10.2, 'granit', 24, (0, .4), True); B2 = obl(x0 + 2, x1 - 2, z0, z1 - 4, R - 2, n); pateka(q, B1, 10.2, 10.25, 'terasa', 24, (0, .2), True, B2); pateka(q, B2, 10.2, y1, 'foaye', 22, (0, .8), True); plocha(q, B2, y1, 'terasa')
        # ниските стъклени козирки в основата на залите
        B3 = obl(x0 + 5, x1 - 5, -30, z1 - 9, R - 5, n); pateka(q, B3, y1, y1 + 3.4, 'foaye', 22, (0, 1), True); B4 = obl(x0 + 7.5, x1 - 7.5, -28, z1 - 12, R - 7, n); pateka(q, B3, y1 + 3.4, y1 + 5.2, 'plochki', 60, (0, .12), True, B4); plocha(q, B4, y1 + 5.2, 'terasa')
    # долният павилион между залите и южният подиум със стълбището
    kutia(q, (-64, 62, -62, -40), 4, 11.6, 'procep', 'terasa') if not d else (stena(b, (-64, 62, -62, -40), '+z', 4, 11.6, 'procep', 1, 1, 26, 7.6, sluch=False), stena(b, (-64, 62, -62, -40), '+x', 4, 11.6, 'procep', 1, 1, 22, 7.6, sluch=False), stena(b, (-64, 62, -62, -40), '-x', 4, 11.6, 'procep', 1, 1, 22, 7.6, sluch=False), pokriv(b, (-64, 62, -62, -40), 11.6, 'terasa', 22))
    N = 5 if d else 2
    for k in range(N): xa, xb = -44 + 92 * k / N, -44 + 92 * (k + 1) / N; q.q([(xb, 4, -86), (xa, 4, -86), (xa, 11.6, -62), (xb, 11.6, -62)], 'stap')
    for s, x0, x1 in ((-1, -64, -44), (1, 48, 62)): kutia(q, (x0, x1, -72, -62), 4, 11.6, 'granit', 'terasa', ('+x', '-x', '-z'))
    for x, sd in ((-44, 0), (48, 1)): p = [(x, 4, -86), (x, 4, -62), (x, 11.6, -62)]; q.t(p[::-1] if sd == 0 else p, 'granit') ; q.t(p if sd == 0 else p[::-1], 'granit')
# парапет, лампи, хора по стълбите и кея
P0 = obl(-70.2, 70.2, -89.2, 90.2, 45.2, 10); s = 0
for a, c in zip(P0, P0[1:] + P0[:1]):
    L = math.dist(a, c); m = max(1, round(L / 14))
    for k in range(m): t = (k + .5) / m; x, z = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t; konus(b, .12, 4, .1, 7.4, 5, 'hora', 0, 1, (x, z)); konus(b, .35, 7.3, .5, 7.8, 6, 'lampa', 0, 1, (x, z)); konus(b, .5, 7.8, 0, 8.3, 6, 'lampa', 0, 1, (x, z))
    greda(b, (a[0], 5.1, a[1]), (c[0], 5.1, c[1]), .14, 'hora')
o0, o1 = kraj(b, l, 60)
if '--render' in ARGV:
    V = {'cyala': ((150, 62, 176), (2, 22, 2), 36, 1200, 800), 'strani': ((190, 44, -30), (0, 24, -2), 36, 1200, 800), 'stylbi': ((60, 40, -190), (0, 24, -10), 36, 1200, 800), 'otvor': ((-18, 17, 130), (-18, 30, 40), 32, 1200, 800), 'otgore': ((-90, 170, 120), (0, 8, 0), 36, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'otvor'], ('opera2', 1.0, 0, ['cyala', 'strani']), zemya=(.05, .12, .18), sila=1.15, nebe=.75)
