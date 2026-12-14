# НАШИЯТ УУЛУЪРТ (12.12.2026, Ню Йорк, 1913): неоготически небостъргач, 241 м. Основа 46 × 60 м, 28 етажа (~108 м), U-образна с двор отзад (−Z);
#   кулата 26 м квадрат над входа към Бродуей (+Z) до 178 м, отстъпи 21 и 17 м, готически корони с пинакли, меден (патиниран) шатър с капандури,
#   фенер и шпил. Бяла теракота, непрекъснати пиластри.   ./uni.sh woolworth
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('woolworth', seed=1913, grub=.75); b, l = B(), B(); PI = math.pi
BX, BZ, CX, CZ = 23.2, 30.0, 9.2, 4.0; HB = 107.8; BAY, FH = 2.6, 3.9; TC = (0.0, 17.3)
F = lambda q, sd, r, y0, y1, c='fas', **k: stena(q, r, sd, y0, y1, c, 4, 6, BAY, FH, sluch=False, **k)
def korona(q, d, r, y, h, pin=True, ph=None):
    """Готически парапет около r на височина y, пинакли по ъглите."""
    for sd in ALL: stena(q, r, sd, y, y + h, 'gotika', 8, 1, 1.3, h, sluch=False)
    pr(q, r, 0, y + h, -.6, y + h, 'kap') if d else None
    pr(q, r, .25, y - .5, .25, y, 'kap') if d else None
    if pin and d:
        ph = ph or h * 2.2
        for sx in (0, 1):
            for sz in (2, 3): pinakyl(b, (r[sx], r[sz]), 1.1, y - 6, y + h + 2.5, y + h + 2.5 + ph, 'pinakyl', 'kap', 8)
def stage(q, d, hw, y0, y1, cell='fas', rib=True):
    r = R_(hw, hw + .3, *TC)
    for sd in ALL: F(q, sd, r, y0, y1, cell) if cell == 'fas' else stena(q, r, sd, y0, y1, cell, 3, 1, 2 * hw / 3, y1 - y0, sluch=False)
    if d and rib:
        for sd in ALL:
            L = strana(r, sd)[3]; [rebro(b, r, sd, a - .3, a + .3, y0, y1, .35, 'kap') for a in [L * k / 5 for k in range(1, 5)]]
            rebro(b, r, sd, 0, 1.1, y0, y1, .6, 'pinakyl', 'kap'); rebro(b, r, sd, L - 1.1, L, y0, y1, .6, 'pinakyl', 'kap')
    return r
def kapandura(q, ax, s, hw, y0, ya, ytop, apex, w=1.4):
    """Капандура върху стената на шатъра (основа hw на y0, връх apex): лице на разстояние h(ya) от центъра."""
    h = lambda y: hw * (apex - y) / (apex - y0); dd = h(ya); yb = ya + 3.0
    if ax == 'x': p = lambda lat, y, dep: (TC[0] + s * dep, y, TC[1] - s * lat)
    else: p = lambda lat, y, dep: (TC[0] + s * lat, y, TC[1] + s * dep)
    q.q([p(-w, ya, dd), p(w, ya, dd), p(w, yb, dd), p(-w, yb, dd)], 'kapandura', 0, 1, 0, .78); q.t([p(-w, yb, dd), p(w, yb, dd), p(0, ytop, dd)], 'kapandura', ((0, .78), (1, .78), (.5, 1)))
    q.t([p(w, ya, dd), p(w, yb, h(yb)), p(w, yb, dd)], 'med'); q.t([p(-w, yb, dd), p(-w, yb, h(yb)), p(-w, ya, dd)], 'med')
    q.q([p(w, yb, dd), p(w, yb, h(yb)), p(0, ytop, h(ytop)), p(0, ytop, dd)], 'med'); q.q([p(0, ytop, dd), p(0, ytop, h(ytop)), p(-w, yb, h(yb)), p(-w, yb, dd)], 'med')
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c
    # --- основата: предният блок и двете крила (двор между тях отзад)
    r1 = (-BX, BX, CZ, BZ); rL = (-BX, -CX, -BZ, CZ); rR = (CX, BX, -BZ, CZ)
    for sd, r in (('+x', r1), ('-x', r1), ('-x', rL), ('-z', rL), ('+x', rR), ('-z', rR), ('+z', r1)):
        L = strana(r, sd)[3]
        if sd == '+z': [(stena(q, r, sd, 0, 10, 'partr', 4, 1, BAY, 10, sluch=False, a0=a0, a1=a1), F(q, sd, r, 10, HB, a0=a0, a1=a1)) for a0, a1 in ((0, 10.2), (L - 10.2, L))]
        else: stena(q, r, sd, 0, 10, 'partr', 4, 1, BAY, 10, sluch=False); F(q, sd, r, 10, HB)
    for sd, r in (('+x', rL), ('-x', rR), ('-z', (-CX, CX, CZ, CZ + 1))): F(q, sd, r, 0, HB, 'dvor')
    for r in (r1, rL, rR): pokriv(q, r, HB, 'pokriv', N(12, None))
    if d:
        for r in (r1, rL, rR): pr(b, r, .3, 10, .3, 10.8, 'cokal', 8); pr(b, r, 0, 10, .3, 10, 'kap'); pr(b, r, .3, 10.8, 0, 10.8, 'kap')
    # корона на основата (по външния контур) с пинакли по ъглите
    for r in (r1, rL, rR):
        for sd in ALL: stena(q, r, sd, HB, HB + N(4.5, 3), 'gotika', 8, 1, 1.3, 4.5, sluch=False)
        if d:
            pr(b, r, 0, HB + 4.5, -.5, HB + 4.5, 'kap')
            for sx in (0, 1):
                for sz in (2, 3): pinakyl(b, (r[sx], r[sz]), 1.0, HB - 4, HB + 6, HB + 11, 'pinakyl', 'kap', 8)
    # --- кулата: изпъква 0,6 м пред основата, лице от земята до 178 м
    rt = R_(13.0, 13.3, *TC)
    stena(q, rt, '+z', 0, 10, 'partr', 4, 1, BAY, 10, sluch=False, a0=0, a1=6.5); stena(q, rt, '+z', 0, 10, 'partr', 4, 1, BAY, 10, sluch=False, a0=19.5, a1=26)
    stena(q, rt, '+z', 0, 13.9, 'portal', 1, 1, 13, 13.9, sluch=False, a0=6.5, a1=19.5); F(q, '+z', rt, 10, 178, a0=0, a1=6.5); F(q, '+z', rt, 10, 178, a0=19.5, a1=26); F(q, '+z', rt, 13.9, 178, a0=6.5, a1=19.5)
    stena(q, rt, '+x', 0, HB, 'partr', 1, 1, .6, 10, sluch=False, a0=0, a1=.6); stena(q, rt, '-x', 0, HB, 'partr', 1, 1, .6, 10, sluch=False, a0=26.0, a1=26.6)
    for sd in ('+x', '-x', '-z'): F(q, sd, rt, HB, 178)
    if d:
        for sd in ALL:
            L = strana(rt, sd)[3]; y0 = 0 if sd == '+z' else HB
            [rebro(b, rt, sd, a - .3, a + .3, max(y0, 13.9 if 6 < a < 20 and sd == '+z' else y0), 178, .35, 'kap') for a in [L * k / 5 for k in range(1, 5)]]
            rebro(b, rt, sd, 0, 1.2, y0, 178, .7, 'pinakyl', 'kap'); rebro(b, rt, sd, L - 1.2, L, y0, 178, .7, 'pinakyl', 'kap')
    pokriv(q, rt, 178, 'pokriv'); korona(q, d, rt, 178, N(5, 4))
    # --- отстъпите
    r2 = stage(q, d, 10.5, 178, 196); pokriv(q, r2, 196, 'pokriv'); korona(q, d, r2, 196, N(4, 3))
    r3 = stage(q, d, 8.5, 196, 210, 'fener', rib=False); pokriv(q, r3, 210, 'pokriv'); korona(q, d, r3, 210, 3.0, ph=5)
    # --- медният шатър, капандури, фенер, шпил
    AP = 236.0; konus(q, 8.6 * math.sqrt(2), 213, 0, AP, 4, 'med', PI / 4, 4, TC)
    if d:
        for ax, s in (('x', 1), ('x', -1), ('z', 1), ('z', -1)):
            kapandura(b, ax, s, 8.6, 213, 216.5, 221.3, AP); kapandura(b, ax, s, 8.6, 213, 224.5, 228.6, AP, 1.0)
    n = N(8, 4); konus(q, 2.9, 228.5, 2.9, 234.5, n, 'fener', PI / n, n // 2, TC); konus(q, 3.3, 234.5, 2.6, 235.3, n, 'kap', PI / n, n, TC); konus(q, 2.6, 235.3, 0, 241.3, n, 'vrah_med', PI / n, n, TC)
    if d:
        konus(b, .14, 241.0, .03, 242.2, 4, 'zlato', 0, 1, TC)
        for k in range(4): a = PI / 4 + k * PI / 2; pinakyl(b, (TC[0] + 3.0 * math.cos(a), TC[1] + 3.0 * math.sin(a)), .35, 230, 235.5, 238, 'pinakyl', 'vrah_med', 6)
    # --- тротоарът
    rs = (-BX - 4, BX + 4, -BZ - 4, BZ + 4); prosto(q, rs, 0, .15, 'kap'); pokriv(q, rs, .15, 'trotoar', N(6, None))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((170, 120, 300), (0, 112, 0), 30, 900, 1200), 'kruna': ((-48, 228, 85), (0, 214, 17), 34, 900, 1200), 'vhod': ((30, 14, 95), (0, 16, 30), 32, 900, 1200), 'dvor': ((-140, 160, -230), (0, 100, 0), 30, 900, 1200),
         'otgore': ((-220, 360, 200), (0, 110, 0), 30, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'kruna'], None, sila=1.1)
