# НАШАТА СКАЙТРИ (11.12.2026, Токио): 634 м; основата е триъгълник (страна 68 м), който нагоре става кръг; две стъклени наблюдателни площадки (350 и 450 м), антенна кула, комплекс в основата и реката.
#   ./uni.sh skytree
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('skytree', seed=634, grub=.5); b, l = B(), B(); PI = math.pi; c = (0.0, 0.0)
def kontur(y, n):
    """Сечение: триъгълник (със заоблени ъгли) → кръг на 340 м; радиусът намалява вдлъбнато."""
    t = min(1.0, y / 340.0) ** .8; Rc = 17 + 22 * (1 - min(1, y / 340.0)) ** 1.6; pts = []
    for k in range(n):
        a = 2 * PI * k / n; ap = (a + PI / 2) % (2 * PI / 3) - PI / 3; rt = Rc * .5 / math.cos(ap) * 1.0; rt = min(rt, Rc * 1.08)
        R = (1 - t) * rt + t * Rc * .86; pts.append((R * math.sin(a), R * math.cos(a)))
    return pts
for q in (b, l):
    d = q is b; n = 36 if d else 12
    ys = [0, 40, 80, 120, 160, 200, 240, 280, 320, 340]
    loft(q, lambda y: kontur(y, n), ys, 'resh', 40, W=20)
    # първата площадка (3 пръстена) 340–375 м
    vyrt(q, c, [(14.6, 340), (22, 344)], n, 'bial', 6); vyrt(q, c, [(22, 344), (22, 352), (23, 353), (23, 361), (24, 362), (24, 371)], n, 'staklo', 8); vyrt(q, c, [(24, 371), (14, 375)], n, 'bial', 6)
    vyrt(q, c, [(13, 375), (12, 445)], n, 'resh', 6, v=(0, 1))
    vyrt(q, c, [(12, 445), (17.5, 447), (17.5, 456), (11, 458)], n, 'staklo', 6)       # втората (галерията)
    vyrt(q, c, [(10, 458), (8.5, 495)], n, 'resh', 4); vyrt(q, c, [(8.5, 495), (8.5, 497)], n, 'bial', 4)
    vyrt(q, c, [(5.5, 497), (3.2, 600)], 12 if d else 6, 'resh', 2); vyrt(q, c, [(3.2, 600), (1.8, 625), (.6, 634)], 8 if d else 4, 'bial', 1)
    if d:
        for y in (497, 540, 580): vyrt(b, c, [(6.2 - (y - 497) * .025, y), (6.2 - (y - 497) * .025, y + 2)], 12, 'bial', 2)
    # комплексът в основата (по X, на юг) и площадът; реката на север
    r = (-200.0, 200.0, -140.0, 140.0); prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', 30 if d else None)
    for r_, H in (((-190.0, -45.0, 50.0, 90.0), 32), ((45.0, 190.0, 50.0, 90.0), 32), ((-45.0, 45.0, 60.0, 90.0), 18)): [stena(q, r_, sd, 0, H, 'kompleks', 8, 4, 8, 8, sluch=False) for sd in ALL]; pokriv(q, r_, H, 'pokriv', 20 if d else None)
    pokriv(q, (-200.0, 200.0, -140.0, -110.0), .05, 'voda', 30 if d else None); pokriv(q, (-200.0, 200.0, 110.0, 140.0), .05, 'asf', 30 if d else None)
    if d:
        for x in range(-180, 181, 16): dyrvo(b, x, -100, random.uniform(7, 10)); dyrvo(b, x + 8, 100, random.uniform(7, 10))
kutia(b, R_(.6, .6), 633.6, 634.8, 'avia', 'avia')
for y in (375, 458, 497): [kutia(b, R_(.4, .4, 13 * math.cos(a) if y < 400 else 9 * math.cos(a), 13 * math.sin(a) if y < 400 else 9 * math.sin(a)), y, y + .8, 'avia', 'avia') for a in (0, 2 * PI / 3, 4 * PI / 3)]
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((420, 220, 900), (0, 310, 0), 40, 700, 1300), 'ploshtadki': ((110, 400, 150), (0, 400, 0), 34, 900, 1300), 'osnova': ((160, 60, 230), (0, 60, 0), 32, 900, 1300), 'otgore': ((-500, 800, -600), (0, 300, 0), 32, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'ploshtadki'], None, sila=1.1)
