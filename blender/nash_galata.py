# НАШАТА КУЛА ГАЛАТА (11.12.2026, Истанбул): каменен цилиндър (Ø 16,5 м), галерия с арки и балкон на 51 м, оловен конус до 67 м, малкият площад и къщите наоколо.
#   ./uni.sh galata
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('galata', seed=1348); b, l = B(), B(); PI = math.pi; c = (0.0, 0.0)
for q in (b, l):
    d = q is b; n = 24 if d else 10
    vyrt(q, c, [(9.6, 0), (9.6, 3.0)], n, 'kam', 4); vyrt(q, c, [(9.6, 3.0), (8.6, 3.6)], n, 'kam', 4)
    vyrt(q, c, [(8.25, 3.6), (8.25, 33.6)], n, 'zid', 4); vyrt(q, c, [(8.25, 33.6), (8.2, 47.0)], n, 'zid', 4, v=(0, .45))
    vyrt(q, c, [(8.2, 47.0), (8.9, 47.8), (8.9, 48.6)], n, 'kam', 4)
    vyrt(q, c, [(8.0, 48.6), (8.0, 55.4)], n, 'galeria', 4)
    if d:
        vyrt(b, c, [(10.4, 48.0), (10.4, 48.6), (8.0, 48.62)], n, 'kam', 4); vyrt(b, c, [(10.4, 48.6), (10.4, 49.8)], n, 'arki', 6) if False else None
        for k in range(n): a = 2 * PI * k / n; konus(b, .09, 48.6, .09, 49.8, 4, 'kam', 0, 1, (10.2 * math.cos(a), 10.2 * math.sin(a)))
        vyrt(b, c, [(10.3, 49.8), (10.3, 50.0), (10.1, 50.0)], n, 'kam', 4)
        for k in range(n): a, e = 2 * PI * k / n, 2 * PI * (k + 1) / n; greda(b, (10.2 * math.cos(a), 49.9, 10.2 * math.sin(a)), (10.2 * math.cos(e), 49.9, 10.2 * math.sin(e)), .12, 'kam')
    vyrt(q, c, [(8.0, 55.4), (8.8, 56.0), (8.8, 56.6), (8.2, 56.8)], n, 'kam', 4)
    vyrt(q, c, [(8.3, 56.8), (5.2, 61.5), (1.2, 66.0), (.2, 67.0)], n, 'konus', 6)
    kupol(q, c, .35, 66.6, 1.0, 6 if d else 4, 'zlato', 1, SFERA[::2]); konus(q, .08, 67.4, .03, 69.6, 4, 'zlato', 0, 1, c)
    # площадът и къщите (ниски, с керемиди), стръмна улица
    r = (-60.0, 60.0, -60.0, 60.0); prosto(q, r, -.6, .02, 'kam'); P_ = krag(24, 24 if d else 8); pol(q, P_[::-1] if False else P_, .03, 'plocha') if False else pokriv(q, r, .02, 'plocha', 12 if d else None)
    random.seed(13)
    for k in range(10 if d else 10):
        a = 2 * PI * k / 10 + .2; R = random.uniform(30, 44); cx, cz = R * math.cos(a), R * math.sin(a); hw, hz, H = random.uniform(5, 8), random.uniform(4, 6), random.choice((11.0, 14.0, 17.0))
        C = sam_orient(rot_rect((cx, cz), a + PI / 2, -hw, hw, hz)); loft(q, lambda y, C=C: C, [0, H], 'kashta' if k % 2 else 'kashta2', H, W=2 * hw)
        dvuskat(q, (cx - max(hw, hz) * .72, cx + max(hw, hz) * .72, cz - max(hw, hz) * .72, cz + max(hw, hz) * .72), H, H + 3.2, 'x', 'keremida', 8 if d else 40, 'keremida', (2.5, 2.5)) if False else konus(q, max(hw, hz) * 1.05, H, 0, H + 3.6, 4, 'keremida', a + PI / 4 + PI / 2, 4, (cx, cz), kx=1.0, kz=1.0)
    if d:
        for k in range(8): a = 2 * PI * k / 8 + .6; dyrvo(b, 22 * math.cos(a), 22 * math.sin(a), random.uniform(6, 8), .02)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((60, 30, 110), (0, 30, 0), 32, 900, 1200), 'varh': ((26, 58, 30), (0, 54, 0), 34, 900, 1100), 'otgore': ((-90, 90, -110), (0, 20, 0), 30, 1200, 900), 'nosht': ((-40, 14, 90), (0, 34, 0), 32, 900, 1200)}
    snimki(o0, o1, V, ['cyala', 'nosht'], None, sila=1.1)
