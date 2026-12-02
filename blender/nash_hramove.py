# НАШИТЕ храмове за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените в assets/heavy/churches/
# (boyana, bojidarkn, karelian) + нови за Европа (католическа), САЩ (протестантска бяла дървена) и Близкия изток (джамия).
# Образец: nash_neboster.py / nash_gradski.py — параметри + сийд, един атлас (nash_atlas_hramove.py) → един материал „nash_hramove“
# (нощем — нощната карта: прожектори отдолу, куполи, кръстове/полумесец светят винаги; прозорците/витражите — по групи в алфата).
# Гледа се отвисоко → детайлите са в атласа; куполите — ниско-полигонно приближение (8–16 дольки). LOD0 ~700–2 500 △, LOD1 ~150–500 △.
# Мерки в метри, Y нагоре, входът към +Z (в Blender −Y), основата в (0,0,0), центрирано по габарита. Обекти LOD0 и LOD1 (отделни GLB).
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_hramove -- blender -b --factory-startup --python nash_hramove.py -- \
#       <atlas.json> <изходна папка> [име[,име…]|all] [--seed N]
#   (целият ред: ./nash_hramove.sh — атлас → Blender → meshopt → webp → assets/nashi/hramove)
import bpy, sys, os, json, math, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo as G
from ulica_geo import L, uvr

argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; JOBS = argv[2] if len(argv) > 2 and not argv[2].startswith('--') else 'all'
SEED = int(argv[argv.index('--seed') + 1]) if '--seed' in argv else 0
os.makedirs(OUT, exist_ok=True)
PI = math.pi

# ================================================================== основни лица
def F(b, q, cl, u0=0, u1=1, v0=0, v1=1):
    U0, U1, V0, V1 = uvr(cl, u0, u1, v0, v1); b.face(q, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], 0)
def Fuv(b, q, cl, uvs):
    out = []
    for (u, v) in uvs:
        U0, U1, V0, V1 = uvr(cl, u, u, v, v); out.append((U0, V0))
    b.face(q, out, 0)
class Tr:   # завъртане около Y (ъгъл ang) + отместване — за да се строи „по z“ и после да се обърне по x
    def __init__(s, b, ang=0.0, ox=0.0, oz=0.0): s.b, s.c, s.s, s.ox, s.oz = b, math.cos(ang), math.sin(ang), ox, oz
    def face(s, pts, uvs, mat=0): s.b.face([(s.ox + x * s.c + z * s.s, y, s.oz - x * s.s + z * s.c) for x, y, z in pts], uvs, mat)
class TrZ:   # завъртане около Z (в равнината x-y) около точка — наклонената долна греда на кръста
    def __init__(s, b, ang, px, py): s.b, s.c, s.s, s.px, s.py = b, math.cos(ang), math.sin(ang), px, py
    def face(s, pts, uvs, mat=0): s.b.face([(s.px + (x - s.px) * s.c - (y - s.py) * s.s, s.py + (x - s.px) * s.s + (y - s.py) * s.c, z) for x, y, z in pts], uvs, mat)
def box6(b, x0, x1, y0, y1, z0, z1, c, top=None, bottom=False, sides=None, front=None):
    P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); s = sides or c
    F(b, [P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], top or c)
    F(b, [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], front or s); F(b, [P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], s)
    F(b, [P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], s); F(b, [P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], s)
    if bottom: F(b, [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], c)
def grid(b, p0, p1, p2, p3, cl, nu, nv):   # четириъгълник, разделен nu × nv (всяко парче — цялата клетка: керемидите не се разтеглят)
    def P(u, v): return tuple(p0[i] * (1 - u) * (1 - v) + p1[i] * u * (1 - v) + p2[i] * u * v + p3[i] * (1 - u) * v for i in range(3))
    for i in range(nu):
        for j in range(nv): F(b, [P(i / nu, j / nv), P((i + 1) / nu, j / nv), P((i + 1) / nu, (j + 1) / nv), P(i / nu, (j + 1) / nv)], cl)

# ================================================================== очертания (x, z): лице → дясно → гръб → ляво
def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def circ(r, n, cx=0.0, cz=0.0): return [(cx + r * math.cos(PI / 2 + PI / n - 2 * PI * k / n), cz + r * math.sin(PI / 2 + PI / n - 2 * PI * k / n)) for k in range(n)]
def elen(p, q): return math.hypot(q[0] - p[0], q[1] - p[1])
def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

# ================================================================== стени, покриви, куполи
def walls(b, poly, y0, y1, pick, bayw=4.0, edges=None, closed=True):
    # стени по очертанието; всяко ребро — на оси ~bayw; pick(ребро, ос, брой оси) → клетка или (клетка, v0, v1)
    n = len(poly)
    for k in (edges if edges is not None else range(n if closed else n - 1)):
        a, c = poly[k], poly[(k + 1) % n]; nb = max(1, round(elen(a, c) / bayw))
        for j in range(nb):
            p, q = lerp(a, c, j / nb), lerp(a, c, (j + 1) / nb); r = pick(k, j, nb); cl, v0, v1 = (r, 0, 1) if isinstance(r, str) else r
            F(b, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], cl, 0, 1, v0, v1)
def cap(b, poly, y, cl):
    xs = [p[0] for p in poly]; zs = [p[1] for p in poly]; x0, z0 = min(xs), min(zs); sx, sz = max(max(xs) - x0, 1e-3), max(max(zs) - z0, 1e-3)
    Fuv(b, [(x, y, z) for x, z in poly], cl, [((x - x0) / sx, (z - z0) / sz) for x, z in poly])
def pyramid(b, poly, y0, apex, cl, rep=1):   # пирамида/конус/шпил към върха apex (x, y, z); rep — колко клетки по обиколката
    n = len(poly)
    for k in range(n):
        a, c = poly[k], poly[(k + 1) % n]; u0 = (k % rep) / rep if rep > 1 else 0; u1 = u0 + 1 / rep if rep > 1 else 1
        Fuv(b, [(a[0], y0, a[1]), (c[0], y0, c[1]), apex], cl, [(u0, 0), (u1, 0), ((u0 + u1) / 2, 1)])
def gable_z(b, x0, x1, z0, z1, ye, yr, roof, gf=None, gb=None, ov=0.35, tile=4.0):
    # двускатен покрив, било по z (x = средата); gf/gb — клетка на предния/задния фронтон (None — няма)
    xm = (x0 + x1) / 2; Z0, Z1 = z0 - ov, z1 + ov; X0, X1 = x0 - ov, x1 + ov; dy = ov * (yr - ye) / max(0.1, xm - x0); E = ye - dy
    nu = max(1, round((Z1 - Z0) / tile)); nv = max(1, round(math.hypot(xm - X0, yr - E) / tile))
    grid(b, (X0, E, Z0), (X0, E, Z1), (xm, yr, Z1), (xm, yr, Z0), roof, nu, nv)
    grid(b, (X1, E, Z1), (X1, E, Z0), (xm, yr, Z0), (xm, yr, Z1), roof, nu, nv)
    if gf: Fuv(b, [(x0, ye, z1), (x1, ye, z1), (xm, yr, z1)], gf, [(0, 0), (1, 0), (0.5, 1)])
    if gb: Fuv(b, [(x1, ye, z0), (x0, ye, z0), (xm, yr, z0)], gb, [(0, 0), (1, 0), (0.5, 1)])
def gable_x(b, x0, x1, z0, z1, ye, yr, roof, gr=None, gl=None, ov=0.35, tile=4.0):   # било по x; gr — фронтонът отдясно (+x), gl — отляво
    gable_z(Tr(b, PI / 2), -z1, -z0, x0, x1, ye, yr, roof, gr, gl, ov, tile)   # завъртане на 90°: z → x, x → −z
def apse(b, cz, r, n, y0, y1, yr, wall, roof, x=0.0):   # полукръгла (многостенна) апсида зад стената z = cz, покрив — полуконус
    pts = [(x + r * math.cos(PI * t / n), cz - r * math.sin(PI * t / n)) for t in range(n + 1)]
    walls(b, pts, y0, y1, lambda k, j, nb: wall, 99, closed=False)
    for k in range(n):
        a, c = pts[k], pts[k + 1]; Fuv(b, [(a[0], y1, a[1]), (c[0], y1, c[1]), (x, yr, cz)], roof, [(0, 0), (1, 0), (0.5, 1)])
ONION = [(1.0, 0.0), (1.22, 0.2), (1.18, 0.42), (0.86, 0.62), (0.45, 0.8), (0.14, 0.93), (0.0, 1.0)]   # (радиус, височина) — луковица
def dome(b, cx, y0, cz, r, n, m, cl, kind='half', hk=1.0, rep=4):
    # купол: n дольки; half — полусфера (m пояса, височина r·hk), onion — луковица (височина 2,2·r). UV: долька = 1/rep от клетката, v отдолу нагоре
    prof = [(math.cos(PI / 2 * j / m), math.sin(PI / 2 * j / m) * hk) for j in range(m + 1)] if kind == 'half' else [(a, h * 2.2) for a, h in ONION]
    ring = lambda j: [(x, y0 + prof[j][1] * r, z) for (x, z) in circ(r * prof[j][0], n, cx, cz)]
    M = len(prof) - 1
    for j in range(M):
        R0, R1 = ring(j), ring(j + 1); v0, v1 = j / M, (j + 1) / M
        for k in range(n):
            k2 = (k + 1) % n; u0 = (k % rep) / rep; u1 = u0 + 1 / rep
            if j == M - 1: Fuv(b, [R0[k], R0[k2], (cx, y0 + prof[M][1] * r, cz)], cl, [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1)])
            else: Fuv(b, [R0[k], R0[k2], R1[k2], R1[k]], cl, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    return y0 + prof[-1][1] * r
def drum(b, cx, cz, r, n, y0, y1, cl, top=None):   # барабан (призма) с клетка на всяка стена
    P = circ(r, n, cx, cz); walls(b, P, y0, y1, lambda k, j, nb: cl, 99)
    if top: cap(b, P, y1, top)
    return P

# ================================================================== символи (светят нощем: zlato_svet)
def cross(b, x, y, z, h, kind='orth', cl='zlato_svet'):
    t = h * 0.075
    box6(b, x - t, x + t, y, y + h, z - t, z + t, cl)
    if kind == 'lite': box6(b, x - h * 0.3, x + h * 0.3, y + h * 0.62, y + h * 0.62 + 2 * t, z - t, z + t, cl); return y + h
    box6(b, x - h * 0.32, x + h * 0.32, y + h * 0.6, y + h * 0.6 + 2 * t, z - t, z + t, cl)   # главната греда
    if kind == 'orth':   # православен: горна къса + долна наклонена
        box6(b, x - h * 0.16, x + h * 0.16, y + h * 0.82, y + h * 0.82 + 1.6 * t, z - t, z + t, cl)
        box6(TrZ(b, -0.38, x, y + h * 0.25), x - h * 0.2, x + h * 0.2, y + h * 0.25 - t * 0.8, y + h * 0.25 + t * 0.8, z - t, z + t, cl)
    return y + h
def alem(b, x, y, z, h, crescent=True):   # финиалът на джамията: прът, две топки, полумесец (рогата нагоре, лице към +z)
    b.cyl(x, y, z, h * 0.04, h * 0.03, h * 0.45, 6, 'zlato_svet', 0); b.ball(x, y + h * 0.2, z, h * 0.09, 8, 4, 'zlato_svet', 0); b.ball(x, y + h * 0.36, z, h * 0.07, 8, 4, 'zlato_svet', 0)
    if crescent:
        R = h * 0.27; cy = y + h * 0.45 + R; N = 12; path = []; rad = []
        for i in range(N + 1):
            t = i / N; a = math.radians(135 + 270 * t); path.append((x + R * math.cos(a), cy + R * math.sin(a), z)); rad.append(h * 0.012 + h * 0.07 * math.sin(PI * t) ** 0.8)
        b.tube(path, rad, 4, 'zlato_svet', 0, True)
    return y + h

# ================================================================== ПРАВОСЛАВНИ (един генератор, три облика)
def pravoslavna_bg(b, c, rs):   # български кръстокуполен храм: наос с кръстовиден покрив, барабан + купол, апсида, притвор, камбанария над входа
    yb = 0.4; S = 'o'
    box6(b, -5.6, 5.6, 0, yb, -5.6, 10.6, 'cokal', sides='cokal_k'); box6(c, -5.6, 5.6, 0, yb, -5.6, 10.6, 'cokal', sides='cokal_k')
    naos = rect(-5, 5, -5, 5)
    walls(b, naos, yb, 7.5, lambda k, j, nb: f'{S}_bay' if (j == 1 and k in (1, 3)) else f'{S}_plain', 3.4)
    gable_z(b, -5, 5, -5, 5, 7.5, 10.5, 'keremidi', f'{S}_gable', f'{S}_gable'); gable_x(b, -5, 5, -5, 5, 7.5, 10.5, 'keremidi', f'{S}_gable', f'{S}_gable')
    drum(b, 0, 0, 2.3, 12, 9.8, 13.2, f'{S}_drum')
    yt = dome(b, 0, 13.1, 0, 2.5, 12, 4, 'kub_med', 'half', 1.0); b.ball(0, yt + 0.25, 0, 0.28, 8, 4, 'zlato_svet', 0); cross(b, 0, yt + 0.45, 0, 2.2)
    apse(b, -5, 3.0, 6, yb, 6.6, 8.2, f'{S}_apse', 'keremidi')
    apse(b, -5, 1.2, 4, yb, 4.6, 5.6, f'{S}_apse', 'keremidi', x=-3.6); apse(b, -5, 1.2, 4, yb, 4.6, 5.6, f'{S}_apse', 'keremidi', x=3.6)   # двете малки апсиди
    nar = rect(-5, 5, 5, 9.6)
    walls(b, nar, yb, 6.0, lambda k, j, nb: f'{S}_bay' if k in (1, 3) or j != 1 else f'{S}_plain', 3.4, edges=[0, 1, 3])
    gable_z(b, -5, 5, 5, 9.6, 6.0, 8.6, 'keremidi', f'{S}_gable', None)
    tw = rect(-1.8, 1.8, 7.0, 10.4)   # камбанарията: долу вход, горе отворена арка, керемидена пирамида
    walls(b, tw, yb, 6.4, lambda k, j, nb: f'{S}_door' if k == 0 else f'{S}_plain', 9)
    walls(b, tw, 6.4, 10.4, lambda k, j, nb: (f'{S}_plain', 0, 0.5), 9); walls(b, tw, 10.4, 14.2, lambda k, j, nb: f'{S}_belfry', 9)
    pyramid(b, [(x + (0.25 if x > 0 else -0.25), z + (0.25 if z > 8.7 else -0.25)) for x, z in tw], 14.2, (0, 16.8, 8.7), 'keremidi')   # стреха 0,25 м
    b.ball(0, 16.9, 8.7, 0.2, 6, 3, 'zlato_svet', 0); cross(b, 0, 17.0, 8.7, 1.6)
    # LOD1: кутии, кръстовиден покрив, барабан 8, купол 2 пояса, кула + пирамида
    walls(c, naos, yb, 7.5, lambda k, j, nb: f'{S}_plain', 99); gable_z(c, -5, 5, -5, 5, 7.5, 10.5, 'keremidi', f'{S}_gable', f'{S}_gable', tile=99); gable_x(c, -5, 5, -5, 5, 7.5, 10.5, 'keremidi', f'{S}_gable', f'{S}_gable', tile=99)
    drum(c, 0, 0, 2.3, 8, 9.8, 13.2, f'{S}_drum'); yt1 = dome(c, 0, 13.1, 0, 2.5, 8, 2, 'kub_med', rep=2); cross(c, 0, yt1 + 0.3, 0, 2.2, 'lite')
    apse(c, -5, 3.0, 3, yb, 6.6, 8.2, f'{S}_apse', 'keremidi')
    walls(c, nar, yb, 6.0, lambda k, j, nb: f'{S}_bay', 99, edges=[0, 1, 3]); gable_z(c, -5, 5, 5, 9.6, 6.0, 8.6, 'keremidi', f'{S}_gable', None, tile=99)
    walls(c, tw, yb, 14.2, lambda k, j, nb: (f'{S}_belfry' if k == 0 else f'{S}_plain'), 9); pyramid(c, tw, 14.2, (0, 16.8, 8.7), 'keremidi'); cross(c, 0, 16.8, 8.7, 1.6, 'lite')
    return dict(rol='православна църква (български кръстокуполен храм)', region='bg', zamenya=['churches/boyana'], obl=S)

def pravoslavna_malka(b, c, rs):   # малка стара църква от ломен камък: еднокорабна, апсида, малък купол, камбанария-фронтон над входа
    yb = 0.3; S = 'm'
    box6(b, -4.0, 4.0, 0, yb, -6.0, 6.0, 'cokal', sides='cokal_k'); box6(c, -4.0, 4.0, 0, yb, -6.0, 6.0, 'cokal', sides='cokal_k')
    nave = rect(-3.5, 3.5, -5.5, 5.5)
    walls(b, nave, yb, 5.6, lambda k, j, nb: (f'{S}_door' if j == 1 else f'{S}_plain') if k == 0 else (f'{S}_bay' if j != 1 else f'{S}_plain') if k in (1, 3) else f'{S}_plain', 2.6)
    gable_z(b, -3.5, 3.5, -5.5, 5.5, 5.6, 8.0, 'keremidi_tamni', f'{S}_gable', f'{S}_gable', 0.4, 3.0)
    apse(b, -5.5, 2.3, 5, yb, 4.8, 6.4, f'{S}_apse', 'keremidi_tamni')
    drum(b, 0, -1.2, 1.3, 8, 7.4, 9.3, f'{S}_drum'); yt = dome(b, 0, 9.25, -1.2, 1.45, 8, 3, 'kub_olovo', rep=2); cross(b, 0, yt, -1.2, 1.5)
    # камбанарията-фронтон: стена над предния фронтон с арка и камбана
    box6(b, -1.4, 1.4, 7.0, 10.0, 5.1, 5.8, f'{S}_plain', sides=f'{S}_plain', front=f'{S}_belfry')
    gable_z(b, -1.6, 1.6, 5.0, 5.9, 10.0, 10.9, 'keremidi_tamni', f'{S}_plain', f'{S}_plain', 0.15, 9)
    cross(b, 0, 10.9, 5.45, 1.1)
    walls(c, nave, yb, 5.6, lambda k, j, nb: f'{S}_door' if k == 0 else f'{S}_bay', 99); gable_z(c, -3.5, 3.5, -5.5, 5.5, 5.6, 8.0, 'keremidi_tamni', f'{S}_gable', f'{S}_gable', 0.4, 99)
    apse(c, -5.5, 2.3, 3, yb, 4.8, 6.4, f'{S}_apse', 'keremidi_tamni'); drum(c, 0, -1.2, 1.3, 6, 7.4, 9.3, f'{S}_drum'); yt1 = dome(c, 0, 9.25, -1.2, 1.45, 6, 2, 'kub_olovo', rep=2)
    box6(c, -1.4, 1.4, 7.0, 10.6, 5.1, 5.8, f'{S}_plain', front=f'{S}_belfry'); cross(c, 0, yt1, -1.2, 1.5, 'lite')
    return dict(rol='малка стара православна църква (ломен камък)', region='bg', zamenya=['churches/bojidarkn'], obl=S)

def pravoslavna_ru(b, c, rs):   # руска/украинска: бял куб, пет луковици (златна + сини със звезди), апсида, трапезария, шатрова камбанария
    yb = 0.4; S = 'r'
    box6(b, -5.2, 5.2, 0, yb, -5.2, 12.2, 'cokal', sides='cokal_k'); box6(c, -5.2, 5.2, 0, yb, -5.2, 12.2, 'cokal', sides='cokal_k')
    cub = rect(-4.5, 4.5, -4.5, 4.5)
    walls(b, cub, yb, 8.6, lambda k, j, nb: f'{S}_bay' if j == 1 else f'{S}_plain', 3.0)
    pyramid(b, rect(-4.8, 4.8, -4.8, 4.8), 8.5, (0, 10.6, 0), 'kub_zelen')
    drum(b, 0, 0, 1.9, 12, 9.4, 12.4, f'{S}_drum'); yt = dome(b, 0, 12.35, 0, 1.95, 12, 0, 'kub_zlato', 'onion', rep=3); cross(b, 0, yt, 0, 1.9)
    for sx, sz in ((-2.7, -2.7), (2.7, -2.7), (-2.7, 2.7), (2.7, 2.7)):
        drum(b, sx, sz, 0.85, 8, 9.0, 10.8, f'{S}_drum'); y2 = dome(b, sx, 10.75, sz, 0.95, 8, 0, 'kub_sin', 'onion', rep=2); cross(b, sx, y2, sz, 1.1)
    apse(b, -4.5, 3.0, 6, yb, 6.6, 7.9, f'{S}_apse', 'kub_zelen')
    tr_ = rect(-3.5, 3.5, 4.5, 8.4)   # трапезарията
    walls(b, tr_, yb, 5.6, lambda k, j, nb: f'{S}_bay', 3.6, edges=[1, 3]); walls(b, tr_, yb, 5.6, lambda k, j, nb: f'{S}_plain', 3.6, edges=[0])
    gable_z(b, -3.5, 3.5, 4.5, 8.4, 5.6, 7.6, 'kub_zelen', f'{S}_gable', None)
    tw = rect(-1.8, 1.8, 8.4, 12.0)   # камбанарията: квадрат с вход, осмоъгълник с арки, шатър, малка луковица
    walls(b, tw, yb, 6.4, lambda k, j, nb: f'{S}_door' if k == 0 else f'{S}_plain', 9); cap(b, rect(-1.9, 1.9, 8.3, 12.1), 6.4, 'kub_zelen')
    o8 = drum(b, 0, 10.2, 1.75, 8, 6.4, 9.6, f'{S}_belfry'); pyramid(b, [(x + (x) * 0.08, z + (z - 10.2) * 0.08) for x, z in o8], 9.6, (0, 15.6, 10.2), 'kub_zelen', 2)
    y3 = dome(b, 0, 15.3, 10.2, 0.45, 8, 0, 'kub_zlato', 'onion', rep=2); cross(b, 0, y3, 10.2, 1.0)
    walls(c, cub, yb, 8.6, lambda k, j, nb: f'{S}_bay', 99); pyramid(c, rect(-4.8, 4.8, -4.8, 4.8), 8.5, (0, 10.6, 0), 'kub_zelen')
    drum(c, 0, 0, 1.9, 8, 9.4, 12.4, f'{S}_drum'); yt1 = dome(c, 0, 12.35, 0, 1.95, 8, 0, 'kub_zlato', 'onion', rep=2); cross(c, 0, yt1, 0, 1.9, 'lite')
    for sx, sz in ((-2.7, -2.7), (2.7, -2.7), (-2.7, 2.7), (2.7, 2.7)): box6(c, sx - 0.8, sx + 0.8, 9.0, 10.8, sz - 0.8, sz + 0.8, f'{S}_drum', top='kub_sin'); pyramid(c, rect(sx - 0.9, sx + 0.9, sz - 0.9, sz + 0.9), 10.8, (sx, 12.8, sz), 'kub_sin')
    apse(c, -4.5, 3.0, 3, yb, 6.6, 7.9, f'{S}_apse', 'kub_zelen'); walls(c, tr_, yb, 5.6, lambda k, j, nb: f'{S}_bay', 99, edges=[0, 1, 3]); gable_z(c, -3.5, 3.5, 4.5, 8.4, 5.6, 7.6, 'kub_zelen', None, None, tile=99)
    walls(c, tw, yb, 9.6, lambda k, j, nb: f'{S}_door' if k == 0 else f'{S}_belfry', 9); pyramid(c, tw, 9.6, (0, 16.4, 10.2), 'kub_zelen'); cross(c, 0, 16.4, 10.2, 1.0, 'lite')
    return dict(rol='православна църква (руска: бял куб, пет луковици, шатрова камбанария)', region='bg', zamenya=['churches/karelian'], obl=S)

# ================================================================== КАТОЛИЧЕСКА (готическа базилика)
def katolicheska(b, c, rs):   # кораб + два странични кораба (контрафорси), горен ред витражи, апсида, кула-фасада: портал, розетка, камбанария, шпил
    yb = 0.4
    box6(b, -9.6, 9.6, 0, yb, -16.6, 20.8, 'cokal', sides='cokal_k'); box6(c, -9.6, 9.6, 0, yb, -16.6, 20.8, 'cokal', sides='cokal_k')
    for sgn in (1, -1):   # страничните кораби
        x0, x1 = (4, 8) if sgn > 0 else (-8, -4); ai = rect(x0, x1, -12, 12)
        walls(b, ai, yb, 8.2, lambda k, j, nb: 'k_aisle' if k == (1 if sgn > 0 else 3) else 'k_plain', 4.8, edges=[1 if sgn > 0 else 3, 0, 2])
        xo, xi = 8.35 * sgn, 4 * sgn
        if sgn > 0: grid(b, (xo, 8.0, 12.3), (xo, 8.0, -12.3), (xi, 10.9, -12.3), (xi, 10.9, 12.3), 'shisti', 6, 1)
        else: grid(b, (xo, 8.0, -12.3), (xo, 8.0, 12.3), (xi, 10.9, 12.3), (xi, 10.9, -12.3), 'shisti', 6, 1)
        for zz, back in ((12, False), (-12, True)):   # триъгълните челни стени на скосения покрив
            pts = [(min(x0, x1), 8.2, zz), (max(x0, x1), 8.2, zz), (xi, 10.9, zz)] if sgn > 0 else [(min(x0, x1), 8.2, zz), (max(x0, x1), 8.2, zz), (xi, 10.9, zz)]
            if back: pts = pts[::-1]
            Fuv(b, pts, 'k_plain', [(0, 0), (1, 0), (0 if sgn > 0 else 1, 0.35)] if not back else [(0 if sgn > 0 else 1, 0.35), (1, 0), (0, 0)])
        for j in range(6):   # контрафорсите между осите
            zz = -12 + 4.8 * j; xa, xb = sorted((8 * sgn, 9.1 * sgn)); box6(b, xa, xb, yb, 7.6, zz - 0.45, zz + 0.45, 'kamak_svetal', top='shisti')
            xa, xb = sorted((8 * sgn, 8.6 * sgn)); box6(b, xa, xb, 7.6, 9.0, zz - 0.35, zz + 0.35, 'kamak_svetal', top='shisti')
    nv = rect(-4, 4, -12, 12)
    walls(b, nv, 10.6, 16.2, lambda k, j, nb: 'k_clere', 4.8, edges=[1, 3]); walls(b, nv, yb, 16.2, lambda k, j, nb: 'k_plain', 9, edges=[2])
    gable_z(b, -4, 4, -12, 12, 16.2, 23.0, 'shisti', None, 'k_plain', 0.35, 4.8)
    apse(b, -12, 4.0, 4, yb, 14.0, 20.0, 'k_apse', 'shisti')
    tw = rect(-4, 4, 12, 20)   # кулата-фасада
    walls(b, tw, yb, 10.5, lambda k, j, nb: 'k_portal' if k == 0 else 'k_plain', 9, edges=[0, 1, 3])
    walls(b, tw, 10.5, 18.5, lambda k, j, nb: 'k_roza' if k == 0 else 'k_tower', 9, edges=[0, 1, 3]); walls(b, tw, 16.2, 18.5, lambda k, j, nb: ('k_tower', 0.7, 1), 9, edges=[2])
    walls(b, tw, 18.5, 26.5, lambda k, j, nb: 'k_belfry', 9)
    ring = rect(-4.3, 4.3, 11.7, 20.3); walls(b, ring, 26.5, 27.3, lambda k, j, nb: 'kamak_svetal', 99); cap(b, ring, 27.3, 'olovo')
    sp = circ(3.5, 8, 0, 16); pyramid(b, sp, 27.3, (0, 50.0, 16), 'spire_k')
    for px, pz in ((-3.6, 12.4), (3.6, 12.4), (-3.6, 19.6), (3.6, 19.6)):   # фиалите по ъглите
        box6(b, px - 0.5, px + 0.5, 27.3, 28.6, pz - 0.5, pz + 0.5, 'kamak_svetal'); pyramid(b, rect(px - 0.5, px + 0.5, pz - 0.5, pz + 0.5), 28.6, (px, 32.0, pz), 'spire_k')
    for px in (-4.6, 4.6):   # контрафорсите на фасадата
        box6(b, px - 0.6, px + 0.6, yb, 17.0, 19.0, 20.9, 'kamak_svetal', top='shisti')
    cross(b, 0, 50.0, 16, 2.6, 'lat')
    # LOD1
    for sgn in (1, -1):
        x0, x1 = (4, 8) if sgn > 0 else (-8, -4); ai = rect(x0, x1, -12, 12); walls(c, ai, yb, 8.2, lambda k, j, nb: 'k_aisle', 99, edges=[1 if sgn > 0 else 3])
        xo, xi = 8.35 * sgn, 4 * sgn
        if sgn > 0: grid(c, (xo, 8.0, 12.3), (xo, 8.0, -12.3), (xi, 10.9, -12.3), (xi, 10.9, 12.3), 'shisti', 1, 1)
        else: grid(c, (xo, 8.0, -12.3), (xo, 8.0, 12.3), (xi, 10.9, 12.3), (xi, 10.9, -12.3), 'shisti', 1, 1)
        walls(c, ai, yb, 8.2, lambda k, j, nb: 'k_plain', 99, edges=[2])
    walls(c, nv, 8.2, 16.2, lambda k, j, nb: 'k_clere', 99, edges=[1, 3]); gable_z(c, -4, 4, -12, 12, 16.2, 23.0, 'shisti', None, 'k_plain', 0.35, 99)
    apse(c, -12, 4.0, 2, yb, 14.0, 20.0, 'k_apse', 'shisti')
    walls(c, tw, yb, 26.5, lambda k, j, nb: 'k_roza' if k == 0 else 'k_belfry', 9); pyramid(c, rect(-4, 4, 12, 20), 26.5, (0, 50.0, 16), 'spire_k'); cross(c, 0, 50.0, 16, 2.6, 'lite')
    return dict(rol='католическа църква (готическа базилика с кула и шпил)', region='eu', zamenya=[], obl='k')

# ================================================================== ПРОТЕСТАНТСКА (американска бяла дървена)
def protestantska(b, c, rs):   # бял дървен кораб с високи прозорци и капаци, кула на входа: часовник, камбанария с жалузи, осмоъгълен шпил
    yb = 0.6
    box6(b, -5.8, 5.8, 0, yb, -9.3, 9.3, 'cokal', sides='cokal_k'); box6(b, -1.6, 1.6, 0, yb, 13.0, 14.3, 'cokal', sides='cokal_k')   # основата + стъпалата
    box6(c, -5.8, 5.8, 0, yb, -9.3, 9.3, 'cokal', sides='cokal_k')
    nv = rect(-5.5, 5.5, -9, 9)
    walls(b, nv, yb, 7.1, lambda k, j, nb: 'p_plain' if (k == 0 and j == 1) or (k == 2 and j != 1) else 'p_bay', 4.0)
    gable_z(b, -5.5, 5.5, -9, 9, 7.1, 12.6, 'shindle', 'p_gable', 'p_gable', 0.45, 4.0)
    tw = rect(-2, 2, 9, 13)
    walls(b, tw, yb, 7.1, lambda k, j, nb: 'p_door' if k == 0 else 'p_plain', 9, edges=[0, 1, 3]); walls(b, tw, 7.1, 13.1, lambda k, j, nb: 'p_tower', 9)
    r1 = rect(-2.2, 2.2, 8.8, 13.2); walls(b, r1, 13.1, 13.5, lambda k, j, nb: 'bql', 99); cap(b, r1, 13.5, 'shindle')
    bf = rect(-1.6, 1.6, 9.4, 12.6); walls(b, bf, 13.5, 17.3, lambda k, j, nb: 'p_belfry', 9)
    r2 = rect(-1.8, 1.8, 9.2, 12.8); walls(b, r2, 17.3, 17.7, lambda k, j, nb: 'bql', 99); cap(b, r2, 17.7, 'shindle')
    for px, pz in ((-1.6, 9.4), (1.6, 9.4), (-1.6, 12.6), (1.6, 12.6)): pyramid(b, rect(px - 0.18, px + 0.18, pz - 0.18, pz + 0.18), 17.7, (px, 18.9, pz), 'bql')   # малки пирамидки по ъглите
    sp = circ(1.45, 8, 0, 11); pyramid(b, sp, 17.7, (0, 30.0, 11), 'spire_p', 1)
    cross(b, 0, 30.0, 11, 1.3, 'lat')
    walls(c, nv, yb, 7.1, lambda k, j, nb: 'p_bay', 99); gable_z(c, -5.5, 5.5, -9, 9, 7.1, 12.6, 'shindle', 'p_gable', 'p_gable', 0.45, 99)
    walls(c, tw, yb, 13.1, lambda k, j, nb: 'p_door' if k == 0 else 'p_tower', 9, edges=[0, 1, 3]); walls(c, bf, 13.1, 17.3, lambda k, j, nb: 'p_belfry', 9)
    pyramid(c, rect(-1.6, 1.6, 9.4, 12.6), 17.3, (0, 30.0, 11), 'spire_p')
    return dict(rol='протестантска бяла дървена църква (САЩ) с кула и шпил', region='us', zamenya=[], obl='p')

# ================================================================== ДЖАМИЯ (османски тип)
def dzhamiya(b, c, rs):   # молитвена зала с купол на барабан, кулички по ъглите, портик с арки и малки куполи, портал (пищак), минаре с балкон
    yb = 0.5
    box6(b, -10.0, 12.6, 0, yb, -10.0, 16.0, 'plochi', sides='cokal_k'); box6(c, -10.0, 12.6, 0, yb, -10.0, 16.0, 'plochi', sides='cokal_k')
    hall = rect(-9, 9, -9, 9)
    walls(b, hall, yb, 10.0, lambda k, j, nb: 'd_plain' if k == 0 else 'd_bay', 4.5); cap(b, hall, 10.0, 'olovo')
    walls(b, rect(-9.2, 9.2, -9.2, 9.2), 10.0, 10.6, lambda k, j, nb: 'd_friz', 4.5)
    for px, pz in ((-9, -9), (9, -9), (-9, 9), (9, 9)):   # куличките (тежестни кули) по ъглите
        drum(b, px, pz, 0.75, 8, 10.0, 12.2, 'kamak_svetal'); pyramid(b, circ(0.85, 8, px, pz), 12.2, (px, 13.8, pz), 'kub_olovo', 2)
    drum(b, 0, 0, 6.7, 16, 10.0, 10.8, 'kamak_svetal'); drum(b, 0, 0, 6.4, 16, 10.8, 13.8, 'd_drum')
    yt = dome(b, 0, 13.75, 0, 6.7, 16, 5, 'kub_olovo', 'half', 0.95); alem(b, 0, yt - 0.05, 0, 3.4)
    po = rect(-9, 9, 9, 14.5)   # портикът
    walls(b, po, yb, 5.6, lambda k, j, nb: 'd_arch', 3.6, edges=[0, 1, 3]); walls(b, rect(-9.15, 9.15, 8.9, 14.65), 5.6, 6.3, lambda k, j, nb: 'd_friz', 4.5, edges=[0, 1, 3])
    cap(b, rect(-9.15, 9.15, 8.9, 14.65), 6.3, 'olovo')
    for px in (-7.2, -3.6, 0, 3.6, 7.2):
        drum(b, px, 11.75, 1.45, 10, 6.3, 6.8, 'kamak_svetal'); dome(b, px, 6.78, 11.75, 1.55, 10, 2, 'kub_olovo', rep=2)
    box6(b, -2.7, 2.7, yb, 8.6, 14.0, 15.3, 'kamak_svetal', top='plochi', front='d_portal')   # пищакът
    mx, mz = 10.3, 9.0   # минарето
    box6(b, mx - 1.3, mx + 1.3, yb, 11.0, mz - 1.3, mz + 1.3, 'd_plain', top='olovo')
    pyramid(b, rect(mx - 1.3, mx + 1.3, mz - 1.3, mz + 1.3), 11.0, (mx, 12.4, mz), 'kamak_svetal')
    b.cyl(mx, 11.4, mz, 1.15, 1.1, 15.6, 12, 'd_minare', 0); b.cyl(mx, 27.0, mz, 1.75, 1.75, 0.9, 12, 'd_balkon', 0)
    b.cyl(mx, 27.9, mz, 0.95, 0.95, 4.3, 12, 'd_minare', 0); b.cyl(mx, 32.2, mz, 1.15, 1.15, 0.35, 12, 'kamak_svetal', 0)
    pyramid(b, circ(1.05, 12, mx, mz), 32.55, (mx, 38.2, mz), 'kub_olovo', 3); alem(b, mx, 38.15, mz, 2.0)
    # LOD1
    walls(c, hall, yb, 10.6, lambda k, j, nb: 'd_bay', 99); cap(c, hall, 10.6, 'olovo')
    drum(c, 0, 0, 6.4, 8, 10.6, 13.8, 'd_drum'); yt1 = dome(c, 0, 13.75, 0, 6.7, 8, 2, 'kub_olovo', 'half', 0.95, rep=2); alem(c, 0, yt1, 0, 3.4, False)
    walls(c, po, yb, 6.3, lambda k, j, nb: 'd_arch', 3.6, edges=[0, 1, 3]); cap(c, po, 6.3, 'olovo'); box6(c, -2.7, 2.7, yb, 8.6, 14.0, 15.3, 'kamak_svetal', top='plochi', front='d_portal')
    box6(c, mx - 1.3, mx + 1.3, yb, 11.0, mz - 1.3, mz + 1.3, 'd_plain', top='olovo')
    mn = circ(1.1, 6, mx, mz); walls(c, mn, 11.0, 32.5, lambda k, j, nb: 'd_minare', 99); pyramid(c, mn, 32.5, (mx, 38.2, mz), 'kub_olovo')
    return dict(rol='джамия (купол на барабан, минаре с балкон, портик с арки)', region='mid-east', zamenya=[], obl='d')

HRAMOVE = {'pravoslavna_bg': pravoslavna_bg, 'pravoslavna_malka': pravoslavna_malka, 'pravoslavna_ru': pravoslavna_ru,
           'katolicheska': katolicheska, 'protestantska': protestantska, 'dzhamiya': dzhamiya}

# ================================================================== износ (както nash_neboster.py)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
def normals_check(o):   # нормали навън (стените): обърната = лъчът навън удря гръб И лъчът навътре излиза/удря лице
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]); bad = tot = 0
    def ray(c, d):
        h = bvh.ray_cast(c + d * 0.05, d, 500)
        return None if h[0] is None else h[1].dot(d)
    for p in o.data.polygons:
        n = p.normal
        if abs(n.z) > 0.5: continue
        tot += 1; out_ = ray(p.center, n); in_ = ray(p.center, -n)
        if (out_ is not None and out_ > 0.05) and (in_ is None or in_ < -0.05): bad += 1
    return round(100 * bad / max(1, tot), 1)

info = []
names = list(HRAMOVE) if JOBS == 'all' else JOBS.split(',')
for name in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A); bpy.data.materials['atlas'].name = 'nash_hramove'
    rs = random.Random(zlib.crc32(name.encode()) + SEED)
    b, c = L(), L(); meta = HRAMOVE[name](b, c, rs)
    o0 = b.obj('LOD0'); o1 = c.obj('LOD1')
    for o in (o0, o1):
        while len(o.data.materials) > 1: o.data.materials.pop()
    xs = [v.co.x for v in o0.data.vertices]; ys = [v.co.y for v in o0.data.vertices]; zs = [v.co.z for v in o0.data.vertices]
    dx, dy = -(max(xs) + min(xs)) / 2, -(max(ys) + min(ys)) / 2   # центриране по габарита (x, z в играта)
    for o in (o0, o1):
        for v in o.data.vertices: v.co.x += dx; v.co.y += dy
        o.data.update()
    m = dict(name=name, rol=meta['rol'], region=meta['region'], w=round(max(xs) - min(xs), 1), d=round(max(ys) - min(ys), 1), h=round(max(zs), 1),
             tris=tris(o0), lod1=tris(o1), zamenya=meta['zamenya'], oblik=meta['obl'], seed=SEED, obratni_pct=normals_check(o0), min_y=round(min(zs), 3))
    export([o0], os.path.join(OUT, name + '.glb')); export([o1], os.path.join(OUT, name + '_lod1.glb'))
    info.append(m); print('OK', json.dumps(m, ensure_ascii=False))
p = os.path.join(OUT, 'hramove.json')
if JOBS != 'all' and os.path.exists(p):
    old = {x['name']: x for x in json.load(open(p))}; old.update({x['name']: x for x in info}); info = [old[k] for k in HRAMOVE if k in old]
json.dump(info, open(p, 'w'), ensure_ascii=False, indent=1)
