# НАШИЯТ СЕНТРАЛ ПАРК (12.12.2026, Ню Йорк, част 10) — парче от парка като една забележителност, 300 × 250 м, лицето (фасадата на терасата) към +Z (север = +Z, запад = +X).
#   Терасата Бетезда (горна тераса 6 м над долната, аркада с 3 арки и таван от плочки Минтън, двете големи стълбища с резбовани бузи), фонтанът Бетезда с бронзовия ангел
#   (глава от нашата Ева + воксел, крила), езерото „The Lake“ с 5 гребни лодки, Bow Bridge (плитка чугунена дъга, решетка с кръгове, урни) и каменно мостче с арка над източния залив,
#   алеята The Mall с двойните редици брястове, алеи с шестоъгълни плочки, морави, шистови скали, пейки, лампи (нощем — светли петна), каменна ограда наоколо.
#   Дърветата — импостори на готовите дървета от ~/3D_biblioteka/nashi/priroda/darveta (nash_darveta_imp.py), НЕ нови.
#   ./uni.sh sentral_park   (атлас: nash_atlas_sentral_park.py; общ код: uni_geo10b.py, uni_atlas10b.py)
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo10b import *
U.nachalo('sentral_park', alfa=True, dvustr=True, seed=1858, grub=.85); b, l = B(), B(); imp_zaredi('sentral_park'); rnd = random.Random(1858)
Y0, YW, YT = .4, .12, 6.4            # моравата, водата, горната тераса
XP, ZP = 149.4, 124.4                 # вътрешният ръб на оградата
# ---------------- езерото (север = +Z), площадът долу (z −46…2), платото с горната тераса и The Mall (z −124…−46)
EZ = [(62, 6), (78, 14), (92, 18), (100, 24), (118, 20), (132, 24), (140, 34), (136, 48), (120, 54), (100, 50), (86, 56), (80, 72), (82, 92), (70, 108), (50, 114), (20, 112), (-10, 116), (-40, 110), (-62, 98), (-78, 86),
      (-92, 82), (-112, 86), (-128, 92), (-136, 84), (-128, 70), (-110, 64), (-92, 62), (-80, 52), (-70, 34), (-62, 16), (-55, 6)]
BREG = gladko([(50, 2)] + EZ + [(-50, 2)], 3)                     # бреговата линия от площада на запад, около езерото и обратно
EZERO = BREG                                                     # езерото = бреговата линия, затворена по ръба на площада
DUPKA = [(-68, -124), (68, -124), (68, -46), (50, -46)] + BREG + [(-50, -46), (-68, -46)]
BREG1 = [(50, 2)] + EZ + [(-50, 2)]; DUPKA1 = DUPKA[:4] + BREG1 + DUPKA[-2:]      # LOD1 — без загладяне
def H(x, z):      # височината на платото със скатовете (за дърветата и пейките)
    if not (-124 <= z <= -46 and abs(x) <= 68): return Y0
    return Y0 + (YT - Y0) * min(1, (68 - abs(x)) / 16, (z + 124) / 14)
def pt_dist(p, L): return min(math.dist(p, a) for a in L)
def lenta_v(q, p0, p1, h, cell, tile):      # вертикална лента (балюстрада) от p0 до p1, висока h, на парчета от tile м
    n = max(1, round(math.dist(p0, p1) / tile)); e = lambda t, dy: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + dy, p0[2] + (p1[2] - p0[2]) * t)
    for i in range(n): q.q([e(i / n, 0), e((i + 1) / n, 0), e((i + 1) / n, h), e(i / n, h)], cell)
# ---------------- алеите (x, z), ширина
ALEI = dict(w=([(50, -20), (60, -18), (72, -8), (86, 4), (96, 12), (100, 16.5)], 5), bow_n=([(100, 57.5), (98, 70), (92, 84), (96, 100), (106, 114), (112, 124.4)], 4),
            arm=([(100, 16.5), (112, 10), (128, 11), (140, 15), (149.4, 17)], 4), e=([(-50, -20), (-62, -14), (-74, 0), (-84, 22), (-94, 44), (-104, 48.5), (-110, 52)], 5),
            e_n=([(-110, 98), (-108, 106), (-98, 116), (-92, 124.4)], 4), xw=([(-80, -124.4), (-82, -90), (-80, -60), (-73, -34), (-62, -14)], 4), xe=([(80, -124.4), (82, -90), (80, -60), (73, -34), (60, -18)], 4))
ALEI = {k: (gladko(p, 4), w) for k, (p, w) in ALEI.items()}
MALL = [(0, -124.4), (0, -110), (0, -70)]
yMall = lambda x, z: H(0, z) + .05
LAMPI = []
for k, (p, w) in ALEI.items():
    L = dylzhina(p); n = int(L // 24)
    for i in range(n): (x, z), a = po_pateka(p, 12 + i * 24); s = 1 if i % 2 else -1; nx, nz = math.sin(a), math.cos(a); LAMPI.append((x + nx * s * (w / 2 + .5), z + nz * s * (w / 2 + .5), x, z, a, w))
for z in range(-104, -71, 16):
    for s in (-1, 1): LAMPI.append((s * 6.6, z, s * 3.2, z, PI / 2, 5))
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # земята
    plosht(q, [[(-XP, -ZP), (XP, -ZP), (XP, ZP), (-XP, ZP)], F(DUPKA, DUPKA1)], Y0, 'treva', F(25, 80))
    plosht(q, [F(EZERO, BREG1)], YW, 'voda', F(40, 120))
    pateka(q, F(BREG, BREG1), YW - .35, Y0, 'breg', F(6, 30))
    plosht(q, [[(-50, -46), (50, -46), (50, 2), (-50, 2)]], Y0, 'plocha', F(8, 50))
    kutia(q, (-50, 50, .8, 2.6), YW - .3, Y0 + .3, 'kap', 'kap')      # каменният ръб към езерото
    # платото: горната тераса, моравите, скатовете
    plosht(q, [[(-52, -70), (52, -70), (52, -46), (-52, -46)]], YT, 'plocha', F(8, 50)); plosht(q, [[(-52, -110), (52, -110), (52, -70), (-52, -70)]], YT, 'treva_g', F(25, 80))
    for s in (-1, 1): plosht(q, [[(s * 52, -110), (s * 68, -110), (s * 68, -46), (s * 52, -46)]], 0, 'treva_g', F(25, 80), lambda x, z: H(x, z))
    plosht(q, [[(-52, -124), (52, -124), (52, -110), (-52, -110)]], 0, 'treva_g', F(25, 80), lambda x, z: H(x, z))
    for s in (-1, 1): plosht(q, [[(s * 52, -124), (s * 68, -124), (s * 68, -110), (s * 52, -110)]], 0, 'treva_g', F(8, 80), lambda x, z: H(x, z)); p = [(s * 52, Y0, -46), (s * 68, Y0, -46), (s * 52, YT, -46)]; q.face(p if s > 0 else p[::-1], [uvp('teraca_zid', *t) for t in ((0, 0), (1, 0), (0, 1))])
    alea(q, MALL, 12, 'alea', 10, yf=yMall)
    for k, (p, w) in ALEI.items(): alea(q, p if d else p[::3] + [p[-1]], w, 'alea', 10, Y0 + .05)
    # оградата от камък около парка, с отвори за алеите
    OTV = {'-z': [(-6.5, 6.5), (-82.5, -77.5), (77.5, 82.5)], '+z': [(109.5, 114.5), (-95, -89)], '+x': [(14.5, 19.5)], '-x': []}
    for sd, (a0, a1, c0, c1, ax) in {'-z': (-150, 150, -125, -124.4, 'x'), '+z': (-150, 150, 124.4, 125, 'x'), '+x': (-124.4, 124.4, 149.4, 150, 'z'), '-x': (-124.4, 124.4, -150, -149.4, 'z')}.items():
        g = sorted(OTV[sd]); xs = [a0] + [v for gg in g for v in gg] + [a1]
        for u0, u1 in zip(xs[::2], xs[1::2]): kutia(q, (u0, u1, c0, c1) if ax == 'x' else (c0, c1, u0, u1), 0, 1.1, 'kap', 'kap')
        for u0, u1 in g: kutia(q, (u0, u1, c0, c1) if ax == 'x' else (c0, c1, u0, u1), 0, Y0 + .05, 'kap', 'alea')
    # ---------------- терасата Бетезда: стената с аркадата, балюстрадата, двете стълбища
    rT = (-52.0, 52.0, -60.0, -46.0)
    for a0, a1 in ((0, 36), (68, 104)): arkada(q, rT, '+z', Y0, YT, [], 'teraca_zid', 16, A=(a0, a1))
    arkada(q, rT, '+z', Y0, YT, [(52 + xc, 2.7, Y0 + 2.5, Y0) for xc in (-9, 0, 9)] if d else [], 'arkada', 16, F(10, 4), 14 if d else 0, 'svod', 'vytre' if d else None, stc='kap', A=(36, 68))
    pr(q, rT, 0, YT, .5, YT + .3, 'kap', None, ('+z',)); pr(q, rT, .5, YT + .3, .5, YT + .55, 'kap', None, ('+z',))
    for x0, x1 in ((-52, -34), (-20, 20), (34, 52)):
        lenta_v(q, (x0, YT + .55, -46.2), (x1, YT + .55, -46.2), 1.05, 'balust', F(3, 12))
    n_st = 24; rz, tr = (YT - Y0) / n_st, .55; Lst = n_st * tr
    for s in (-1, 1):
        x0, x1 = sorted((s * 20.6, s * 33.4))
        if d:
            for k in range(n_st):
                zk, yk = -46 + k * tr, YT - (k + 1) * rz; q.q([(x0, yk, zk), (x1, yk, zk), (x1, yk + rz, zk), (x0, yk + rz, zk)], 'stapalo', 0, 1, 0, .3)
                if k < n_st - 1: pokriv(q, (x0, x1, zk, zk + tr), yk, 'stapalo')
        else: q.q([(x0, Y0, -46 + Lst), (x1, Y0, -46 + Lst), (x1, YT, -46), (x0, YT, -46)], 'stapalo')
        for xa, xb in ((x0 - .9, x0), (x1, x1 + .9)):      # бузите (резбовани панели) с балюстрада по наклона
            zt, zb = -46.0, -46 + Lst
            for xx, sg in ((xa, -1), (xb, 1)):
                pts = [(xx, Y0, zt), (xx, Y0, zb + 1.2), (xx, Y0 + 1.1, zb + 1.2), (xx, Y0 + 1.1, zb), (xx, YT + 1.1, zt)]; uv = [((p[2] - zt) / (Lst + 1.2), (p[1] - Y0) / (YT + 1.1 - Y0)) for p in pts]
                pts, uv = (pts, uv) if sg > 0 else (pts[::-1], uv[::-1]); q.face(pts, [uvp('panel', *t) for t in uv])
            q.q([(xa, YT + 1.1, zt), (xb, YT + 1.1, zt), (xb, Y0 + 1.1, zb), (xa, Y0 + 1.1, zb)][::-1], 'kap'); pokriv(q, (xa, xb, zb, zb + 1.2), Y0 + 1.1, 'kap')
            if d:
                xm = (xa + xb) / 2; lenta_v(q, (xm, YT + 1.1, zt), (xm, Y0 + 1.1, zb), .9, 'balust', 3)
                kutia(q, R_(.75, .75, xm, zb + .6), Y0, Y0 + 2.6, 'kap', 'kap'); konus(q, .3, Y0 + 2.6, .38, Y0 + 3.4, 5, 'fener', 0, 1, (xm, zb + .6)); konus(q, .42, Y0 + 3.4, 0, Y0 + 3.75, 5, 'stvol', 0, 1, (xm, zb + .6))
                kutia(q, R_(.6, .6, xm, zt - .3), YT, YT + 1.9, 'kap', 'kap')
    # ---------------- фонтанът Бетезда
    FC = (0.0, -18.0); n = F(40, 14)
    bazen(q, FC, 14.5, Y0 + .75, .6, 'fontan_kam', 'voda_f', n, Y0 + .5)
    vyrt(q, FC, [(4.3, Y0 + .5), (4.3, Y0 + 1.0), (3.9, Y0 + 1.1), (1.7, Y0 + 1.35), (1.25, Y0 + 2.0), (1.05, Y0 + 2.6)], F(20, 8), 'fontan_kam', F(3, 1))
    vyrt(q, FC, [(1.05, Y0 + 2.6), (2.6, Y0 + 3.0), (4.2, Y0 + 3.45), (4.45, Y0 + 3.75), (4.0, Y0 + 3.8)], F(28, 10), 'fontan_kam', F(4, 1)); konus(q, 4.0, Y0 + 3.62, 0, Y0 + 3.62, F(24, 8), 'voda_f', 0, 1, FC)
    konus(q, 4.47, Y0 + 3.62, 4.75, Y0 + .5, F(28, 10), 'voda_pad', 0, F(3, 1), FC)      # водната завеса от горната чаша
    vyrt(q, FC, [(.95, Y0 + 3.62), (.62, Y0 + 4.0), (.5, Y0 + 4.85), (.78, Y0 + 5.2), (.88, Y0 + 5.35), (0, Y0 + 5.36)], F(12, 6), 'fontan_kam', 1)
    if d:
        for k in range(4): a = PI / 4 + k * PI / 2; figura(q, (FC[0] + .95 * math.sin(a), FC[1] + .95 * math.cos(a)), Y0 + 3.62, .95, 'bronz', 5, a)      # херувимите
for q, T in zip((b, l), angel_tela(2.55)): slozhi(q, T, (0.0, -18.0), Y0 + 5.36, 'bronz')
# ---------------- Bow Bridge: плитка чугунена дъга над западния ръкав (ос по Z, x = 100)
def bow(q, d):
    r = RT(q, -PI / 2, 100.0, 37.0); Ls, S, W = 17.0, 13.0, 2.2; N = 16 if d else 4; yd = lambda u: Y0 + .1 + 2.3 * (1 - (u / Ls) ** 2); yb = lambda u: yd(u) - .55 - 1.6 * (abs(u) / S) ** 2.2 if abs(u) < S else YW - .4
    us = [-Ls + 2 * Ls * i / N for i in range(N + 1)]
    for u0, u1 in zip(us, us[1:]):
        r.q([(u0, yd(u0), W), (u1, yd(u1), W), (u1, yd(u1), -W), (u0, yd(u0), -W)][::-1], 'most_pod')
        for s in (-1, 1):
            p = [(u0, yb(u0), s * W), (u1, yb(u1), s * W), (u1, yd(u1) + .12, s * W), (u0, yd(u0) + .12, s * W)]; r.q(p if s > 0 else [p[1], p[0], p[3], p[2]], 'most_bok')
            if d: p = [(u0, yd(u0) + .12, s * (W - .1)), (u1, yd(u1) + .12, s * (W - .1)), (u1, yd(u1) + 1.25, s * (W - .1)), (u0, yd(u0) + 1.25, s * (W - .1))]; r.q(p, 'parapet', 0, min(1, (u1 - u0) / 2.2))
        if abs(u0) < S and abs(u1) <= S + 1e-6: r.q([(u0, yb(u0), -W), (u1, yb(u1), -W), (u1, yb(u1), W), (u0, yb(u0), W)][::-1], 'most_bok', 0, 1, .4, .6)
    for s in (-1, 1):
        kutia(r, (*sorted((s * S, s * (Ls + .6))), -W - .6, W + .6), YW - .4, Y0 + .1, 'kamak', 'kamak')
        if d:
            for v in (-1, 1): kutia(r, R_(.35, .35, s * Ls, v * (W + .1)), yd(Ls), yd(Ls) + 1.5, 'most_bok', 'most_bok'); konus(r, .25, yd(Ls) + 1.5, .55, yd(Ls) + 2.1, 6, 'most_bok', 0, 1, (s * Ls, v * (W + .1))); konus(r, .5, yd(Ls) + 2.05, .5, yd(Ls) + 2.1, 6, 'urna', 0, 1, (s * Ls, v * (W + .1)))
# ---------------- каменното мостче с арка над източния залив (ос по Z, x = −110)
def kamenen(q, d):
    r = RT(q, -PI / 2, -110.0, 75.0); B_ = 12.0; rb = (-B_, B_, -3.2, 3.2); yt = Y0 + 4.9; R0, yp = 4.4, YW - .1; Lr = 10.0      # гърбица: арка 8,8 м, темето на 4,4 м над водата
    for sd, dep in (('+z', 6.4 if d else 0), ('-z', 0)): arkada(r, rb, sd, YW - .6, yt, [(B_, R0, yp, YW - .6)] if d else [], 'kamak', 4, 12 if d else 4, dep, 'kamak', stc='kamak')
    if d: [arhivolt(r, rb, sd, B_, yp, R0, R0 + .7, .18, 12, 'kap') for sd in ('+z', '-z')]
    pokriv(r, rb, yt, 'alea'); [kutia(r, (-B_, B_, *sorted((s * 3.2, s * 2.6))), yt, yt + 1.0, 'kamak', 'kap') for s in (-1, 1)]
    for s in (-1, 1):
        u0, u1 = s * B_, s * (B_ + Lr); p = [(u0, yt, -2.6), (u1, Y0 + .05, -2.6), (u1, Y0 + .05, 2.6), (u0, yt, 2.6)]; r.q(p if s < 0 else p[::-1], 'alea')
        for v in (-3.2, 3.2):
            p = [(u0, Y0, v), (u1, Y0, v), (u1, Y0 + 1.0, v), (u0, yt + 1.0, v)]; r.face(p if (v > 0) == (s > 0) else p[::-1], [uvp('kamak', *t) for t in ((0, 0), (1, 0), (1, .2), (0, 1))])
            p = [(u0, yt + 1.0, v), (u1, Y0 + 1.0, v), (u1, Y0 + 1.0, v * .81), (u0, yt + 1.0, v * .81)]; r.q(p if (v > 0) == (s > 0) else p[::-1], 'kap')
for q in (b, l): bow(q, q is b); kamenen(q, q is b)
# ---------------- лодките
LODKI = [(-18, 52, .6), (28, 74, 2.2), (-52, 80, -.4), (58, 38, 1.1), (8, 96, 3.0), (118, 36, .2)]
for i, (x, z, a) in enumerate(LODKI): lodka(b, x, z, a, YW + .02, faza=i * 1.7); lodka(l, x, z, a, YW + .02, lod=1)
# ---------------- скалите (манхатънски шист): по брега и големи издатини
mosti = lambda x, z: (abs(x - 100) < 9 and 10 < z < 64) or (abs(x + 110) < 9 and 46 < z < 104)
for i, (x, z) in enumerate(BREG[1:-1]):
    if (abs(x) < 54 and z < 8) or mosti(x, z) or i % 3: continue
    cx, cz = sum(p[0] for p in BREG) / len(BREG), 60.0; dx, dz = x - cx, z - cz; L = math.hypot(dx, dz) or 1; sk = rnd.uniform(-.6, 1.4)
    skala(b, x + dx / L * sk, z + dz / L * sk, rnd.uniform(1.0, 2.0), rnd.uniform(.6, 1.3), n=5, y=YW, rot=rnd.uniform(0, 6), rnd=rnd)
GOLEMI = [(-40, 117.5, 5, 3.0), (-20, 119, 4.5, 2.4), (30, 118.5, 5, 2.8), (60, 118, 4, 2.2), (92, -22, 5.5, 2.6), (100, -40, 4, 1.8), (-140, 40, 5, 2.4), (-128, 106, 6, 3.0), (126, 62, 5, 2.4), (138, -12, 7, 3.4), (-132, -30, 6, 2.8), (118, -80, 5, 2.2), (-110, -100, 6, 2.6), (92, 112, 4.5, 2.6)]
for x, z, r_, h in GOLEMI: skala(b, x, z, r_, h, n=7, y=Y0, kz=rnd.uniform(.6, .9), rot=rnd.uniform(0, 6), rnd=rnd); skala(l, x, z, r_, h, n=5, y=Y0, kz=.75, rnd=rnd)
# ---------------- пейки
PEJKI = [(s * 7.4, z, -s * PI / 2, YT) for s in (-1, 1) for z in range(-106, -72, 6)] + [(x, -.6, 0.0, Y0) for x in (-44, -36, -28, -20, 20, 28, 36, 44)] + [(s * 48.6, z, -s * PI / 2, Y0) for s in (-1, 1) for z in (-40, -32, -8, 0)]
for k, (p, w) in ALEI.items():
    L = dylzhina(p)
    for i in range(int(L // 30)): (x, z), a = po_pateka(p, 22 + i * 30); s = -1 if i % 2 else 1; nx, nz = math.sin(a), math.cos(a); PEJKI.append((x + nx * s * (w / 2 + 1.0), z + nz * s * (w / 2 + 1.0), a + (PI if s > 0 else 0), Y0))
for x, z, a, y in PEJKI: pejka(b, x, z, a, y)
# ---------------- лампите и светлите петна
for x, z, px, pz, a, w in LAMPI:
    y = H(x, z) if abs(x) < 10 else Y0; lampa(b, x, z, 4.0, y); petno(b, px, pz, a, min(w, 4.6), y + .07)
for x, z in ((-46, -42), (46, -42), (-46, -2), (46, -2), (-40, -50), (40, -50), (-10, -50), (10, -50)): lampa(b, x, z, 4.0, YT if z < -46 else Y0)
# ---------------- дърветата (импостори от библиотеката)
DARVETA = [('buk_0', s * xx, z, rnd.uniform(16.5, 19), YT) for s in (-1, 1) for xx in (10.5, 16.5) for z in range(-106, -73, 8)]
for s in (-1, 1): DARVETA += [(rnd.choice(['dab_1', 'dab_5', 'dab_3']), s * rnd.uniform(26, 48), rnd.uniform(-106, -76), rnd.uniform(11, 14), YT) for _ in range(4)]
pat = [(p, w) for p, w in ALEI.values()] + [(MALL, 12)]; tochki = [(gladko(p, 2), w) for p, w in pat]
def svobodno(x, z, m=9.0):
    if abs(x) > XP - 7 or abs(z) > ZP - 7 or (-54 < x < 54 and -50 < z < 6) or (abs(x) < 70 and -126 < z < -44) or vytre((x, z), EZERO) or mosti(x, z): return False
    if any(pt_dist((x, z), p) < w / 2 + 2.5 for p, w in tochki) or any(math.hypot(x - t[1], z - t[2]) < m for t in DARVETA): return False
    return not any(math.hypot(x - g[0], z - g[1]) < g[2] + 2 for g in GOLEMI)
for gx in range(-144, 145, 10):
    for gz in range(-120, 121, 10):
        x, z = gx + rnd.uniform(-4, 4), gz + rnd.uniform(-4, 4); br = pt_dist((x, z), BREG)
        if rnd.random() > (.75 if z > 100 or br < 14 else .42) or not svobodno(x, z) or br < 3.0: continue
        v = 'varba_0' if br < 9 and rnd.random() < .7 else rnd.choice(['dab_1', 'dab_5', 'dab_3', 'dab_1', 'buk_0', 'breza_2']); hh = {'buk_0': (15, 19), 'varba_0': (10, 13), 'breza_2': (12, 15)}.get(v, (11, 15))
        DARVETA.append((v, x, z, rnd.uniform(*hh), Y0))
for v, x, z, h, y in DARVETA: rot = rnd.uniform(0, PI); darvo(b, x, z, v, h, rot, y); darvo(l, x, z, v, h, rot, y, lod=1)
print('ДЪРВЕТА', len(DARVETA), 'ПЕЙКИ', len(PEJKI), 'ЛАМПИ', len(LAMPI) + 8)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((70, 150, 300), (0, 0, -15), 30, 1500, 1000), 'tera': ((26, 16, 26), (0, 4.5, -38), 32, 1500, 1000), 'angel': ((7, 8.6, -6.5), (0, 7.6, -18), 50, 1200, 1000),
         'most': ((62, 9, 44), (100, 2.5, 37), 34, 1500, 1000), 'kamenen': ((-82, 9, 58), (-110, 2, 76), 34, 1500, 1000), 'otgore': ((0, 430, 60), (0, 0, -2), 34, 1500, 1000), 'lodki': ((-10, 24, 140), (10, 1, 70), 32, 1500, 1000)}
    snimki(o0, o1, V, ['cyala', 'tera', 'otgore'], None, sila=1.2, zemya=(.2, .22, .2))
