# НАШАТА „ПЧЕЛНА ПИТА“ ОТ СТЪЛБИЩА (12.12.2026, по Vessel в Хъдсън Ярдс, Ню Йорк; без надписи/марки) — 46 м, ∅ 15 м долу → ∅ 46 м горе.
#   Решетка от N площадки на ред × 16 реда; от всяка площадка две стълбища нагоре (наляво и надясно) към съседните площадки от реда отгоре → шестоъгълни отвори.
#   Сечението на стълбището: медна външна страна до парапета, стъпала, вътрешна страна с LED под ръкохватката, огледално медно дъно. Кръгъл площад ∅ 70 м.
#   ./uni.sh vessel
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('vessel', seed=2019, grub=.45, metal=.3); b, l = B(), B()
H, K, N = 46.0, 16, 6; HR = H / K; W = 1.5; PI2 = 2 * math.pi
r = lambda y: 7.5 + 15.5 * (y / H) ** 1.3
def L(j): s = PI2 * r(j * HR) / N; return max(1.4, s / 2 - HR / math.tan(math.radians(40)))      # дължината на площадката на ред j
def F(q, pts, cell, uvs, n):
    p = [Vector(x) for x in pts]; m = Vector((0, 0, 0))
    for a, c in zip(p, p[1:] + p[:1]): m += a.cross(c)
    if m.dot(Vector(n)) < 0: pts, uvs = pts[::-1], uvs[::-1]
    q.face(pts, [uvp(cell, *uv) for uv in uvs])
def tochka(th, j):
    y = j * HR; R0 = r(y); return (Vector((R0 * math.cos(th), y, R0 * math.sin(th))), Vector((math.cos(th), 0, math.sin(th))))
def lenta(q, A_, C_, d, tread='stapala'):
    """Сечение по пътя от A_ = (точка, радиален вектор) до C_; d — подробно (LOD0)."""
    (p0, n0), (p1, n1) = A_, C_; up = Vector((0, 1, 0)); dm = (p1 - p0); dm.y = 0
    pt = lambda p, n, a, bb: tuple(p + n * a + up * (max(bb, -p.y) if bb < 0 else bb))
    def lice(a0, b0, a1, b1, cell, nor, v=(0, 1)):
        pts = [pt(p0, n0, a0, b0), pt(p1, n1, a0, b0), pt(p1, n1, a1, b1), pt(p0, n0, a1, b1)]; F(q, pts, cell, [(0, v[0]), (1, v[0]), (1, v[1]), (0, v[1])], nor)
    nm = (n0 + n1).normalized(); w2 = W / 2
    lice(w2, -.9, w2, 1.15, 'med', nm)                                      # външната страна
    lice(-w2, 0, w2 - .12, 0, tread, up)                                     # стъпалата / подът
    lice(-w2, -.9, w2, -.9, 'med_d', -up)                                    # дъното
    lice(-w2, -.9, -w2, 0, 'med', -nm)                                       # вътрешният ръб
    if d:
        lice(w2 - .12, 1.15, w2, 1.15, 'med', up); lice(w2 - .12, 0, w2 - .12, 1.15, 'med_v', -nm, (0, 1))
        lice(-w2, .92, -w2, 1.06, 'med_v', -nm, (.82, .9))                    # ръкохватката с LED отвътре
for q, d in ((b, True), (l, False)):
    for j in range(K + 1):
        R0 = r(j * HR); a = L(j) / 2 / R0
        for i in range(N):
            th = PI2 * (i + .5 * (j % 2)) / N; m = (2 if L(j) > 4 else 1) if d else 1
            for k in range(m): lenta(q, tochka(th - a + 2 * a * k / m, j), tochka(th - a + 2 * a * (k + 1) / m, j), d, 'plosht')
            if j < K:
                a1 = L(j + 1) / 2 / r((j + 1) * HR)
                lenta(q, tochka(th + a, j), tochka(th + PI2 / N / 2 - a1, j + 1), d)          # нагоре надясно
                lenta(q, tochka(th - PI2 / N / 2 + a1, j + 1), tochka(th - a, j), d)          # нагоре наляво (от горе надолу по ред)
    # площадът
    n = 48 if d else 24; RP = 35.0
    for k in range(n):
        a0, a1 = PI2 * k / n, PI2 * (k + 1) / n; P0, P1 = (RP * math.cos(a0), .05, RP * math.sin(a0)), (RP * math.cos(a1), .05, RP * math.sin(a1))
        F(q, [(0, .05, 0), P0, P1], 'ploshtad', [(.5, .5), (.5 + P0[0] / 70, .5 - P0[2] / 70), (.5 + P1[0] / 70, .5 - P1[2] / 70)], (0, 1, 0))
    konus(q, RP + .4, -.5, RP + .4, .2, n, 'kamak', 0, 8)
    if d:
        for k in range(8):
            a0 = PI2 * (k + .5) / 8; x, z = 29 * math.cos(a0), 29 * math.sin(a0); konus(q, 1.6, .05, 1.6, .8, 8, 'korito', 0, 2, (x, z)); dyrvo(q, x, z, 8.0, .8, 'treva', 'korito', 7)
o0, o1 = kraj(b, l, None)
if '--render' in ARGV:
    V = {'cyala': ((58, 22, 74), (0, 21, 0), 30, 1000, 1200), 'blizo': ((14, 4, 22), (0, 16, 0), 22, 1000, 1200), 'vytre': ((.5, 1.7, .3), (1.5, 46, 0), 14, 1100, 1100),
         'otgore': ((60, 80, 60), (0, 18, 0), 30, 1100, 1100), 'daleko': ((170, 50, 180), (0, 23, 0), 50, 1000, 1200)}
    snimki(o0, o1, V, ['cyala', 'blizo', 'vytre'], None, sila=1.6)
