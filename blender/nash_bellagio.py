# НАШИЯТ КУРОРТ „ЕЗЕРОТО“ v2 (11.12.2026; по Bellagio, без имена и лога): извита кремава кула (36 етажа, 155 м) с 4 стъпала, горни етажи с арки, теракотени шатри на всеки ъгъл на стъпалата, втората (спа) кула отзад, италиански аркади по брега, голямо езеро до булеварда (+Z) с дъги от фонтани, балюстрада, кипариси и лампи.
#   ./uni.sh bellagio
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('bellagio', seed=1998, grub=.75); b, l = B(), B(); PI = math.pi
C0 = (0.0, 120.0); R0 = 175.0; T0 = 26.0
SEG = ((-.07, .07, 155), (.07, .17, 146), (-.17, -.07, 146), (.17, .27, 136), (-.27, -.17, 136), (.27, .37, 124), (-.37, -.27, 124), (.37, .46, 110), (-.46, -.37, 110), (.46, .54, 92), (-.54, -.46, 92))
def kula(q, d, C, H):
    ys = [0.0] + list(range(12, int(H - 14), 12)) + [H - 14]
    loft(q, lambda y: C, ys, 'fas', 12, W=24); loft(q, lambda y: C, [H - 14, H - 4], 'fasg', 10, W=24); loft(q, lambda y: C, [H - 4, H], 'krona', 4, W=24); krov_lenta(q, C, H, 'pokriv')
def shatra(q, c, a, H, r=7.5, h=7.0):
    konus(q, r, H, r, H + 2.5, 4, 'shtuk', a + PI / 4, 4, c); konus(q, r * 1.15, H + 2.5, 0, H + 2.5 + h, 4, 'keremida', a + PI / 4, 4, c)
for q in (b, l):
    d = q is b
    for a0, a1, H in SEG:
        A0, A1 = -PI / 2 + a0, -PI / 2 + a1; C = plocha_dyga(C0, R0 - (5 if abs(a0 + a1) < .01 else 0), A0, A1, T0 + (12 if abs(a0 + a1) < .01 else 8), 3 if d else 1); kula(q, d, C, H)
        if d:
            for a in ((A0, A1) if abs(a0 + a1) > .01 else ((A0 + A1) / 2,)):
                for rr in (R0 - T0 / 2 + 5, R0 + T0 / 2 - 5): shatra(b, (C0[0] + rr * math.cos(a), C0[1] + rr * math.sin(a)), a, H, 5.5, 6)
            if abs(a0 + a1) < .01: am = -PI / 2; c = (C0[0] + R0 * math.cos(am), C0[1] + R0 * math.sin(am)); shatra(b, c, am, H, 9, 10); kupol(b, c, .5, H + 12.5, 1.4, 4, 'zlato', 1, SFERA[::2])
    # спа кулата отзад (по-ниска, права)
    C = sam_orient(rot_rect((0.0, -110.0), 0, -60, 60, 13)); kula(q, d, C, 104)
    if d: [shatra(b, (x, -110.0), 0, 104, 6, 6) for x in (-52, 0, 52)]
    # подиумът зад кулата (казиното) и аркадите по брега
    P_ = plocha_dyga(C0, R0 + 44, -PI / 2 - .58, -PI / 2 + .58, 58, 8 if d else 3); loft(q, lambda y: P_, [0, 20], 'shtuk', 20, W=28); krov_lenta(q, P_, 20, 'pokriv')
    P2 = plocha_dyga(C0, R0 - 30, -PI / 2 - .60, -PI / 2 + .60, 26, 12 if d else 3); loft(q, lambda y: P2, [0, 14], 'arkadi', 14, W=26)
    m = len(P2) // 2; vy = [(x, z) for x, z in P2]
    for i in range(m - 1):      # керемиден покрив с наклон към езерото
        a, e = P2[i], P2[i + 1]; f, g = P2[len(P2) - 2 - i], P2[len(P2) - 1 - i]
        q.q([(a[0], 14, a[1]), (e[0], 14, e[1]), (f[0], 19, f[1]), (g[0], 19, g[1])], 'keremida')
    # площадът, булевардът
    r = (-260.0, 260.0, -170.0, 210.0); prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', 30 if d else None); pokriv(q, (-260.0, 260.0, 180.0, 210.0), .05, 'asf', 30 if d else None)
    # езерото: от аркадите до тротоара
    N = 24 if d else 8; E = [(195 * math.cos(PI * k / N), 120 - 175 * .0 + 46 * math.sin(PI * k / N) + 0) for k in range(N + 1)]
    E = sam_orient([(-230.0, 165.0)] + [] + [(230.0, 165.0)] + [(x, z) for x, z in [((R0 - 46) * math.cos(-PI / 2 + t), C0[1] + (R0 - 46) * math.sin(-PI / 2 + t)) for t in [ .64 - 1.28 * k / N for k in range(N + 1)]]])
    plocha(q, E, .35, 'voda')
    if d:
        pateka(b, E, .02, .5, 'shtuk', 10, (0, .2), True)
        L = [(-230.0, 166.5), (230.0, 166.5)]; pateka(b, L, .5, 1.6, 'balust', 3, (0, 1)); pateka(b, L[::-1], .5, 1.6, 'balust', 3, (0, 1))
        for k in range(4):      # дъги от фонтани
            Rk = (R0 - 60) - 0 + k * 0; zk = [150, 138, 124, 108][k]; nk = [34, 28, 20, 12][k]; hk = [10, 18, 26, 40][k]
            for j in range(nk): x = -200 + 400 * (j + .5) / nk; zz = zk - 0.0012 * x * x * (k + 1) * .4; fontan(b, x, zz, hk * random.uniform(.85, 1.1), .35, .35 + .05 * k)
        for x in range(-220, 221, 20): konus(b, .14, 1.6, .1, 6.5, 4, 'shtuk', 0, 1, (x, 167.2)); kupol(b, (x, 167.2), .45, 6.5, .9, 5, 'svetlo', 1, SFERA[::2])
        for x in range(-220, 221, 10):
            if abs(x) > 6: kiparis(b, x + 5, 172, random.uniform(9, 12))
        for k in range(14): t = -.56 + 1.12 * k / 13; kiparis(b, (R0 - 49) * math.cos(-PI / 2 + t), C0[1] + (R0 - 49) * math.sin(-PI / 2 + t), random.uniform(8, 10))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((0, 110, 520), (0, 75, 0), 32, 1400, 800), 'ezero': ((170, 34, 260), (0, 40, 60), 32, 1400, 800), 'bok': ((420, 160, -140), (0, 70, -20), 32, 1400, 800), 'blizo': ((60, 120, 120), (0, 120, -40), 32, 1200, 900), 'otgore': ((-260, 360, -300), (0, 60, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'ezero'], None, sila=1.1)
