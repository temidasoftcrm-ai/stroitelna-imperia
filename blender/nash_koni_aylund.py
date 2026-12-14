# НАШИЯТ КОНИ АЙЛЪНД (12.12.2026, част 10) — сглобка-парче ~250 × 150 м за „Строителна империя“, една забележителност:
#   ретро виенско колело TEMIDA STAR WHEEL (46 м, Ø43, 8 неподвижни + 16 люлеещи се кабини на извити релси), дървено влакче THE THUNDER (26 м, бяла решетка,
#   червени релси, 4 вагончета), червена кула-парашут SKY DROP (~82 м), дъсчена алея, плаж и вода, павилиони (HAMI'S HOTDOGS, SUGAR CLOUD, POP! ARCADE,
#   LUCKY RING TOSS, DRAKO BOP ICE CREAM). Всички надписи — наши. Морето е към +Z, алеята върви по X.
#   ОТДЕЛНИ ОБЕКТИ (за анимация): koni_aylund_kolelo — въртящата се част, началото е в оста (въртене около локалната ос Z);
#   koni_aylund_vagoni — влакчето, началото е в средата му на гарата (и двата са празни възли-родители; мрежата е дете *_mesh, за да не мести опората meshopt); пътят на влакчето → out/koni_aylund/vlakche_pyt.json.
#   ./uni.sh koni_aylund     (тежко: kl_tezhko.sh blender koni -- blender -b --factory-startup --python nash_koni_aylund.py -- --render)
import math, random, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo10v import *
U.nachalo('koni_aylund', alfa=True, dvustr=True, seed=1927, grub=.6, metal=.05)
b, l = B(), B(); kb, kl = B(), B(); vb, vl = B(), B(); PI = math.pi
# =============================== КОЛЕЛОТО ===============================
WX, WZ, HY, RV = -78.0, -42.0, 24.5, 21.5; WC = (WX, HY, WZ)
Wp = lambda R, a, z=0.0: (WX + R * math.cos(a), HY + R * math.sin(a), WZ + z)
def kabina(q, top, k, det, w=2.3, d=2.0, h=2.25):
    """Кабина-клетка, окачена под точката top; k — цвят (0…3)."""
    x, y, z = top; y1 = y - .45; y0 = y1 - h; r = (x - w / 2, x + w / 2, z - d / 2, z + d / 2); u0, u1 = k / 4, (k + 1) / 4
    for sd in ALL: L = strana(r, sd)[3]; q.q([P(r, sd, 0, y0), P(r, sd, L, y0), P(r, sd, L, y1), P(r, sd, 0, y1)], 'kabina', u0, u1)
    pokriv(q, r, y0, 'kabina', dolu=True) if det else None
    e = [(r[0] - .15, y1, r[3] + .15), (r[1] + .15, y1, r[3] + .15), (r[1] + .15, y1, r[2] - .15), (r[0] - .15, y1, r[2] - .15)]
    for a_, c_ in zip(e, e[1:] + e[:1]): q.t([a_, c_, (x, y - .05, z)], 'krov_kab', ((u0, 0), (u1, 0), ((u0 + u1) / 2, 1)))
    if det: greda(q, (x, y - .1, z), (x, y + .35, z), .16, 'byalo')
for q in (kb, kl):
    d = q is kb; F = lambda a, c: a if d else c
    disk(q, WC, 22.0, 1.9, F(48, 32), 'disk'); disk(q, WC, 22.0, -1.9, F(48, 32), 'disk', obr=True)
    for z in (-1.9, 1.9): obruch(q, WC, RV, z, .3, F(48, 24), 'obruch', F(4, 3)); d and obruch(q, WC, 12.6, z, .24, 32, 'byalo', 3)
    if d:
        for k in range(24): a = 2 * PI * k / 24; greda(q, Wp(RV, a, -1.9), Wp(RV, a, 1.9), .22, 'byalo'); k % 2 or greda(q, Wp(12.6, a, -1.9), Wp(12.6, a, 1.9), .18, 'byalo')
    trba(q, [Wp(0, 0, -2.3), Wp(0, 0, 2.3)], 2.3, F(14, 6), 'glavina', 1, kapc='byalo'); d and [trba(q, [Wp(0, 0, z - .3), Wp(0, 0, z + .3)], 3.0, 14, 'byalo', 1) for z in (-1.9, 1.9)]
    for k in range(8): a = 2 * PI * k / 8 + PI / 8; kabina(q, Wp(20.1, a), k % 4, d)      # неподвижните кабини на външния обръч
    for k in range(16): a = 2 * PI * (k + .5) / 16 + .26 * (1 if k % 2 else -1); kabina(q, Wp(16.3, a), (k + 1) % 4, d)      # люлеещите се — по средата на извитите релси
# неподвижно: два А-образни крака от всяка страна, ос, бетонна основа, площадка, вход с табела
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    for zs in (-1, 1):
        for sx in (-1, 1): trba(q, [(WX + sx * 15.5, .8, WZ + zs * 5.2), (WX + sx * 1.1, HY - 1.2, WZ + zs * 3.4)], [.6, .42], F(8, 4), 'byalo', 1)
        for yy in (8.0, 15.5):
            t = (yy - .8) / (HY - 2); xx = 15.5 + (1.1 - 15.5) * t; zz = 5.2 + (3.2 - 5.2) * t; greda(q, (WX - xx, yy, WZ + zs * zz), (WX + xx, yy, WZ + zs * zz), F(.36, .5), 'byalo')
        d and [greda(q, (WX + sx * 15.5 * .97, 1.2, WZ + zs * 5.1), (WX + sx * (15.5 + (1.1 - 15.5) * .32), 8.0, WZ + zs * (5.2 - 2 * .32)), .26, 'byalo') for sx in (-1, 1)]
        kutia(q, R_(1.4, .7, WX, WZ + zs * 3.4), HY - 2.4, HY - .6, 'byalo', 'byalo')
    trba(q, [(WX, HY - 1.4, WZ - 3.6), (WX, HY - 1.4, WZ + 3.6)], .9, F(10, 5), 'byalo')
    kutia(q, (WX - 19, WX + 19, WZ - 8, WZ + 8), 0, .8, 'beton', 'beton'); kutia(q, (WX - 6.5, WX + 6.5, WZ - 3.4, WZ + 3.4), .8, 1.3, 'beton', 'duski')
    for sx in (-1, 1): kutia(q, R_(.35, .35, WX + sx * 7.5, WZ + 13), 0, 7.6, 'byalo', 'byalo')
    q.q([(WX - 7.5, 5.0, WZ + 13.2), (WX + 7.5, 5.0, WZ + 13.2), (WX + 7.5, 8.75, WZ + 13.2), (WX - 7.5, 8.75, WZ + 13.2)], 's_kolelo'); q.q([(WX + 7.5, 5.0, WZ + 12.95), (WX - 7.5, 5.0, WZ + 12.95), (WX - 7.5, 8.75, WZ + 12.95), (WX + 7.5, 8.75, WZ + 12.95)], 'stena')
    k_ = (WX + 9, WX + 14, WZ + 9, WZ + 13); prosto(q, k_, 0, 3.2, 'stena', ('+x', '-z', '-x')); q.q([P(k_, '+z', 0, 0), P(k_, '+z', 5, 0), P(k_, '+z', 5, 3.2), P(k_, '+z', 0, 3.2)], 'fas_pav', 0, .5); pokriv(q, (WX + 8.6, WX + 14.4, WZ + 8.6, WZ + 13.6), 3.2, 'krov')
# =============================== ВЛАКЧЕТО THE THUNDER ===============================
CW, CE, RT, ZN, ZF = (25.0, -42.0), (95.0, -42.0), 14.0, -28.0, -56.0
L1, LT, L2, L3 = 60.0, PI * RT, 70.0, 10.0; LL = L1 + LT + L2 + LT + L3
def pyt(s):
    """Точка (x, z) и посока на пътя по дължината s (затворен контур: близката лента +x, завой на изток, далечната −x, завой на запад)."""
    s %= LL
    if s < L1: return (35 + s, ZN), (1, 0)
    s -= L1
    if s < LT: t = PI / 2 - s / RT; return (CE[0] + RT * math.cos(t), CE[1] + RT * math.sin(t)), (math.sin(t), -math.cos(t))
    s -= LT
    if s < L2: return (95 - s, ZF), (-1, 0)
    s -= L2
    if s < LT: t = -PI / 2 - s / RT; return (CW[0] + RT * math.cos(t), CW[1] + RT * math.sin(t)), (math.sin(t), -math.cos(t))
    s -= LT; return (25 + s, ZN), (1, 0)
VIS = [(0, 2.5), (16, 2.5), (24, 3.4), (58, 25.2), (66, 26.3), (76, 24.6), (86, 15), (96, 4.2), (106, 3.4), (118, 15.5), (130, 4.6), (142, 12.5), (154, 4.2), (166, 9.5), (178, 5.5), (194, 8.5), (208, 3.6), (220, 2.6)]
hs = lambda s: gladka(VIS, s, LL)
def vlakche(q, step, det):
    n = round(LL / step); S = [LL * i / n for i in range(n + 1)]; Pp = [pyt(s) for s in S]; H = [hs(s) for s in S]
    A_ = [p for p, _ in Pp]; N_ = [(-t[1], t[0]) for _, t in Pp]; u = [(i % 2) * (.5 if det else 1.0) for i in range(n + 1)]
    for i in range(n):      # коловозът: горе дъски и релси, отстрани червените ленти с крушки
        a, c, na, nc, ha, hc = A_[i], A_[i + 1], N_[i], N_[i + 1], H[i], H[i + 1]; u0 = (i % 2) * .5
        e = lambda p, nn, o, y: (p[0] + nn[0] * o, y, p[1] + nn[1] * o)
        q.q([e(a, na, 1.3, ha), e(c, nc, 1.3, hc), e(c, nc, -1.3, hc), e(a, na, -1.3, ha)], 'koloseg', u0, u0 + .5)
        for o in (1.3, -1.3): q.q([e(a, na, o, ha - .75), e(c, nc, o, hc - .75), e(c, nc, o, hc + .08), e(a, na, o, ha + .08)], 'relsi', u0, u0 + .5)
        det and q.q([e(a, na, 1.3, ha - .75), e(c, nc, 1.3, hc - .75), e(c, nc, -1.3, hc - .75), e(a, na, -1.3, ha - .75)][::-1], 'krov')
    top = [h_ - .75 for h_ in H]
    for sg in (1, -1):      # решетъчните стени — разтворени в основата (2,7 м) към коловоза (1,3 м)
        off = lambda j, y, sg=sg: (lambda o: (N_[j][0] * o * sg, N_[j][1] * o * sg))(1.3 + 1.4 * max(0, 1 - y / max(top[j], .1)))
        zavesa(q, A_, top, 'resh', 6.0, u, 0, off)
    for i in range(0, n + 1, 1 if det else 2):      # напречните рамки („бентове“)
        if top[i] < .3: continue
        o = lambda y: 1.3 + 1.4 * max(0, 1 - y / top[i]); y = 0.0
        while y < top[i] - 1e-4:
            yb = min(top[i], y + 6.0); p = lambda s_, yy: (A_[i][0] + N_[i][0] * s_ * o(yy), yy, A_[i][1] + N_[i][1] * s_ * o(yy))
            q.q([p(-1, y), p(1, y), p(1, yb), p(-1, yb)], 'bent', 0, 1, 0, (yb - y) / 6.0); y = yb
    return S, A_, H
_, _, _ = vlakche(l, 6.0, False); S, AP, HP = vlakche(b, 2.5, True)
json.dump(dict(opisanie='Пътят на THE THUNDER (три): точки по горния ръб на коловоза, затворен контур; вагончетата тръгват от гарата (s = 5…17 м)', dylzhina=round(LL, 2),
               tochki=[[round(p[0], 2), round(h_, 2), round(p[1], 2)] for p, h_ in zip(AP, HP)]), open(os.path.join(U.OUT, 'vlakche_pyt.json'), 'w'), ensure_ascii=False)
# гарата
for q in (b, l):
    d = q is b
    kutia(q, (36, 54, ZN + 1.6, ZN + 5.6), 0, 2.2, 'beton', 'duski'); kutia(q, (36, 54, ZN - 5.0, ZN - 1.6), 0, 2.2, 'beton', 'duski')
    for x in (36.4, 45, 53.6):
        for z in (ZN + 5.2, ZN - 4.6): kutia(q, R_(.22, .22, x, z), 2.2, 6.2, 'byalo', 'byalo') if d or x != 45 else None
    kutia(q, (35, 55, ZN - 5.6, ZN + 6.2), 6.2, 6.7, 'stena', 'krov', dolu='krov'); dvuskat(q, (35, 55, ZN - 5.6, ZN + 6.2), 6.7, 8.4, 'x', 'krov', 20, 'stena')
    q.q([(36, 2.2, ZN - 5.0), (54, 2.2, ZN - 5.0), (54, 6.2, ZN - 5.0), (36, 6.2, ZN - 5.0)][::-1], 'stanc')
    q.q([(37, 6.7, ZN + 6.4), (53, 6.7, ZN + 6.4), (53, 10.9, ZN + 6.4), (37, 10.9, ZN + 6.4)], 's_thunder'); q.q([(53, 6.7, ZN + 6.2), (37, 6.7, ZN + 6.2), (37, 10.9, ZN + 6.2), (53, 10.9, ZN + 6.2)], 'stena')
    kutia(q, (40, 50, ZN + 5.6, ZN + 9.0), 0, 1.1, 'beton', 'duski'); kutia(q, (40, 50, ZN + 5.6, ZN + 7.3), 1.1, 2.2, 'beton', 'duski')
# вагончетата (отделен обект) — 4 по 2,8 м на гарата
VX0, VK = 39.5, 4
for q in (vb, vl):
    d = q is vb
    for k in range(VK):
        x0 = VX0 + k * 3.1; x1 = x0 + 2.8; y0, y1 = 2.6, 3.65; r = (x0, x1, ZN - .9, ZN + .9); c = k % 2; u0, u1 = c * .5, c * .5 + .5
        for sd in ALL: L = strana(r, sd)[3]; q.q([P(r, sd, 0, y0), P(r, sd, L, y0), P(r, sd, L, y1), P(r, sd, 0, y1)], 'vagon', u0, u1, .25, 1)
        pokriv(q, r, y1, 'sedalka'); d and pokriv(q, r, y0, 'vagon', dolu=True)
        if d: kutia(q, (x0 + .3, x1 - .3, ZN - .75, ZN + .75), y1, y1 + .45, 'sedalka', 'sedalka'); k == VK - 1 and q.q([(x1, y1, ZN + .9), (x1, y1, ZN - .9), (x1 + .5, y1 - .55, ZN - .9), (x1 + .5, y1 - .55, ZN + .9)], 'vagon', u0, u1, .25, .4)
VOP = ((VX0 + VX0 + (VK - 1) * 3.1 + 2.8) / 2, 2.6, ZN)
# =============================== КУЛАТА-ПАРАШУТ SKY DROP ===============================
PX, PZ = -30.0, -46.0
hw = lambda y: 4.6 - 2.8 * min(y, 62) / 62
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    Y = [0, 10, 20, 30, 40, 51, 62, 71] if d else [0, 31, 62, 71]
    for y0, y1 in zip(Y, Y[1:]):
        r0, r1 = R_(hw(y0), hw(y0), PX, PZ), R_(hw(y1), hw(y1), PX, PZ)
        for sd in ALL: L0, L1_ = 2 * hw(y0), 2 * hw(y1); q.q([P(r0, sd, 0, y0), P(r0, sd, L0, y0), P(r1, sd, L1_, y1), P(r1, sd, 0, y1)], 'kula', 0, 1, 0, min(1, (y1 - y0) / 10) if d else 1)
        if d:
            for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1)): greda(q, (PX + sx * hw(y0), y0, PZ + sz * hw(y0)), (PX + sx * hw(y1), y1, PZ + sz * hw(y1)), .45, 'greda')
    kutia(q, R_(2.6, 2.6, PX, PZ), 71, 72, 'greda', 'greda', dolu='greda')
    for k in range(12):
        a = 2 * PI * k / 12; e = lambda R, y: (PX + R * math.cos(a), y, PZ + R * math.sin(a)); greda(q, e(2.2, 72.4), e(12.5, 74.6), F(.42, .6), 'greda', h=F(.7, .6))
        d and greda(q, e(2.0, 64), e(10.5, 74.2), .3, 'greda'); d and q.q([e(3.2, 72.0), e(12.2, 74.0), e(12.2, 74.3), e(3.2, 72.3)], 'krushki'); d and trba(q, [e(12.3, 74.2), e(12.3 + .4, .3)], .05, 3, 'greda', kap=False)
    if d:
        for k in range(36): a0, a1 = 2 * PI * k / 36, 2 * PI * (k + 1) / 36; greda(q, (PX + 12.4 * math.cos(a0), 74.7, PZ + 12.4 * math.sin(a0)), (PX + 12.4 * math.cos(a1), 74.7, PZ + 12.4 * math.sin(a1)), .35, 'krushki')
    konus(q, 1.3, 72, .5, 79, F(8, 4), 'greda', 0, 1, (PX, PZ)); konus(q, .5, 79, .15, 82, 6, 'cherven', 0, 1, (PX, PZ))
    k_ = R_(6.5, 6.5, PX, PZ); prosto(q, k_, 0, 3.6, 'stena'); pokriv(q, k_, 3.6, 'krov')
    q.q([(PX - 4, 3.7, PZ + 6.6), (PX + 4, 3.7, PZ + 6.6), (PX + 4, 5.45, PZ + 6.6), (PX - 4, 5.45, PZ + 6.6)], 's_kula'); q.q([(PX + 4, 3.7, PZ + 6.45), (PX - 4, 3.7, PZ + 6.45), (PX - 4, 5.45, PZ + 6.45), (PX + 4, 5.45, PZ + 6.45)], 'stena')
# =============================== ПАВИЛИОНИТЕ ПО АЛЕЯТА ===============================
def pav(q, x0, x1, z0, z1, h, sign, sw, sh, front='fas_pav', det=True):
    r = (x0, x1, z0, z1); prosto(q, r, 0, h, 'stena', ('+x', '-z', '-x')); q.q([P(r, '+z', 0, 0), P(r, '+z', x1 - x0, 0), P(r, '+z', x1 - x0, h), P(r, '+z', 0, h)], front)
    pokriv(q, (x0 - .3, x1 + .3, z0 - .3, z1 + .3), h + .4, 'krov'); prosto(q, (x0 - .3, x1 + .3, z0 - .3, z1 + .3), h, h + .4, 'stena')
    if det: q.q([(x0, h - .5, z1), (x1, h - .5, z1), (x1, h - 1.5, z1 + 2.2), (x0, h - 1.5, z1 + 2.2)][::-1], 'tenta'); [greda(q, (x, 0, z1 + 2.1), (x, h - 1.5, z1 + 2.1), .14, 'byalo') for x in (x0 + .2, x1 - .2)]
    cx = (x0 + x1) / 2; zz = z1 - .2
    q.q([(cx - sw / 2, h + .4, zz), (cx + sw / 2, h + .4, zz), (cx + sw / 2, h + .4 + sh, zz), (cx - sw / 2, h + .4 + sh, zz)], sign); q.q([(cx + sw / 2, h + .4, zz - .15), (cx - sw / 2, h + .4, zz - .15), (cx - sw / 2, h + .4 + sh, zz - .15), (cx + sw / 2, h + .4 + sh, zz - .15)], 'stena')
PAV = [(-121, -107, -12, -3, 4.4, 's_zahar', 12, 3.1), (-60, -40, -13, -3, 5.4, 's_hotdog', 16, 4.0), (-8, 24, -17, -3, 7.0, 's_arcade', 22, 5.5, 'fas_arcade'), (62, 77, -12, -3, 4.2, 's_igri', 12, 3.1),
       (84, 95, -11, -3, 4.0, 's_sladol', 10, 1.9), (103, 121, -12, -3, 5.0, 's_hotdog', 15, 3.75)]
for q in (b, l):
    for p_ in PAV: pav(q, *p_[:8], *(p_[8:] or ('fas_pav',)), det=q is b)
# =============================== ПЛОЩАДЪТ, АЛЕЯТА, ПЛАЖЪТ, ВОДАТА ===============================
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    pokriv(q, (-125, 125, -75, -2), .02, 'plocha', F(16.7, None))
    pokriv(q, (-125, 125, -2, 14), 1.2, 'duski', F(8.33, None)); pr(q, (-125, 125, -2, 14), 0, 0, 0, 1.2, 'pilon', F(16.7, None), ('+z', '-z', '+x', '-x'))
    for i in range(F(30, 1)):      # парапетът към плажа (решетка с алфа), прекъснат при стълбите
        xa, xb = -125 + 250 * i / F(30, 1), -125 + 250 * (i + 1) / F(30, 1)
        if d and any(xa < sx + 3 and xb > sx - 3 for sx in (-62, 0.5, 62)): continue
        q.q([(xa, 1.2, 13.8), (xb, 1.2, 13.8), (xb, 2.3, 13.8), (xa, 2.3, 13.8)], 'parapet')
    ZS = [14, 28, 42, 56]; ys = lambda z: .45 * (56 - z) / 42 + .02
    for za, zb in zip(ZS[:-1], ZS[1:]) if d else ((14, 56),):
        for i in range(F(15, 1)): xa, xb = -125 + 250 * i / F(15, 1), -125 + 250 * (i + 1) / F(15, 1); q.q([(xa, ys(za), za), (xa, ys(zb), zb), (xb, ys(zb), zb), (xb, ys(za), za)], 'pyasak')
    pokriv(q, (-125, 125, 49, 75), .08, 'voda', F(16.7, None))
for sx in (-62, .5, 62):      # стълби към плажа
    for k in range(3): kutia(b, (sx - 2.5, sx + 2.5, 14 + k * .9, 14.9 + k * .9), 0, 1.2 - .33 * k, 'pilon', 'duski')
for x in range(-120, 121, 20):      # фенери и пейки по алеята
    konus(b, .12, 1.2, .08, 5.6, 4, 'byalo', 0, 1, (x, 13.2)); konus(b, .05, 5.5, .32, 5.9, 6, 'fener', 0, 1, (x, 13.2)); konus(b, .32, 5.9, .05, 6.4, 6, 'fener', 0, 1, (x, 13.2))
    xb_ = x + 10
    if xb_ < 122 and all(abs(xb_ - s_) > 5 for s_ in (-62, .5, 62)): kutia(b, (xb_ - 1.0, xb_ + 1.0, 11.9, 12.5), 1.2, 1.65, 'duski', 'duski'); b.q([(xb_ + 1, 1.65, 11.9), (xb_ - 1, 1.65, 11.9), (xb_ - 1, 2.3, 11.75), (xb_ + 1, 2.3, 11.75)], 'duski')
random.seed(66)
for k in range(14):      # чадъри и кърпи
    x, z = -115 + k * 17 + random.uniform(-4, 4), random.uniform(22, 42); y = .45 * (56 - z) / 42 + .02
    konus(b, .04, y, .04, y + 2.2, 3, 'byalo', 0, 1, (x, z)); konus(b, 1.4, y + 2.0, 0, y + 2.6, 8, 'chadyr', k * .4, 1, (x, z)); b.q([(x + .6, y + .03, z + .8), (x + 1.4, y + .03, z + .8), (x + 1.4, y + .03, z - 1.1), (x + .6, y + .03, z - 1.1)], 'chadyr', (k % 4) / 4 + .02, (k % 4) / 4 + .2)
for x in (-40, 70):      # спасителни кули
    y = .45 * (56 - 38) / 42; [greda(b, (x + sx, y, 38 + sz), (x + sx * .6, y + 2.6, 38 + sz * .6), .14, 'byalo') for sx in (-.9, .9) for sz in (-.9, .9)]; kutia(b, R_(.9, .9, x, 38), y + 2.6, y + 4.2, 'spasitel', 'cherven')
for x, z in ((-100, -66), (-100, -22), (-56, -66), (-8, -66), (0, -30), (-120, -40), (115, -70), (118, -30), (52, -14)): dyrvo(b, x, z, random.uniform(7, 9.5), .02)
for x, z in ((-110, -30), (-50, -24), (-10, -24), (30, -14), (80, -16), (110, -40), (-110, -66), (60, -66)):      # фенери на площада
    konus(b, .14, 0, .09, 4.6, 4, 'byalo', 0, 1, (x, z)); konus(b, .05, 4.5, .36, 4.9, 6, 'fener', 0, 1, (x, z)); konus(b, .36, 4.9, .05, 5.4, 6, 'fener', 0, 1, (x, z))
# =============================== КРАЙ ===============================
o0, o1 = kraj_mnogo([('', b, l, None), ('_kolelo', kb, kl, WC), ('_vagoni', vb, vl, VOP)], 35)
if '--render' in ARGV:
    V = {'cyala': ((95, 105, 190), (-5, 8, -30), 30, 1500, 1000), 'kolelo': ((-100, 16, 16), (-78, 23, -42), 30, 1500, 1000), 'vlakche': ((108, 28, 8), (62, 10, -42), 30, 1500, 1000),
         'aleya': ((-6, 4.2, 24), (-48, 7, -8), 26, 1500, 1000), 'kula': ((10, 30, 30), (-30, 52, -46), 28, 1500, 1000), 'otgore': ((0, 330, 60), (0, 0, 0), 35, 1500, 1000), 'zad': ((-60, 80, -220), (5, 12, -25), 30, 1500, 1000)}
    snimki(o0, o1, V, ['cyala', 'kolelo', 'aleya'], None, sila=1.25, zemya=(.12, .2, .26))
