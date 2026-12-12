# НАШИТЕ КУЛИ „БРОНЗ“ (11.12.2026; по Wynn и Encore, без имена и лога): две извити плочи от бронзово стъкло (187 и 192 м), подиуми, „планината“ с водопад и езерото, палми.
#   ./uni.sh wynn
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('wynn', seed=2005, grub=.35, metal=.1); b, l = B(), B(); PI = math.pi; HF = 12.0
def plocha_dyga(c, R, a0, a1, t, n):
    """Извита плоча: дъга с радиус R (вдлъбната към центъра c), от ъгъл a0 до a1, дебелина t."""
    out = [(c[0] + (R + t / 2) * math.cos(a0 + (a1 - a0) * k / n), c[1] + (R + t / 2) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inn = [(c[0] + (R - t / 2) * math.cos(a0 + (a1 - a0) * k / n), c[1] + (R - t / 2) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    return sam_orient(out + inn[::-1])
def kula(q, d, c, R, a0, a1, H, napis=None):
    n = 10 if d else 4; C = plocha_dyga(c, R, a0, a1, 22, n); ys = [0.0] + list(range(12, int(H - 6), 12)) + [H - 6]
    loft(q, lambda y: C, ys, 'fas', HF, W=24); loft(q, lambda y: C, [H - 6, H], 'krona', 6, W=24); C2 = plocha_dyga(c, R, a0, a1, 18, n); plocha(q, C2, H - 3, 'pokriv') if False else None
    # покривът: ленти между вътрешния и външния ръб
    m = len(C) // 2
    for i in range(m - 1): a, e = C[i], C[i + 1]; f, g = C[len(C) - 2 - i], C[len(C) - 1 - i]; q.q([(a[0], H, a[1]), (e[0], H, e[1]), (f[0], H, f[1]), (g[0], H, g[1])], 'pokriv') if True else None
    # подиум
    Pd = plocha_dyga(c, R - 34, a0 - .05, a1 + .05, 44, n); loft(q, lambda y: Pd, [0, 14], 'podium', 14, kapak='treva', W=28)
    if d and napis:      # златният надпис горе на изпъкналата страна (към улицата)
        am = (a0 + a1) / 2; rr = R + 11.5; da = 36 / rr; m = 8; e = lambda k, y: (c[0] + rr * math.cos(am - da + 2 * da * k / m), y, c[1] + rr * math.sin(am - da + 2 * da * k / m))
        for k in range(m): q.face([e(k + 1, H - 26), e(k, H - 26), e(k, H - 11), e(k + 1, H - 11)], [uvp(napis, 1 - (k + 1) / m, 0), uvp(napis, 1 - k / m, 0), uvp(napis, 1 - k / m, 1), uvp(napis, 1 - (k + 1) / m, 1)])
for q in (b, l):
    d = q is b
    kula(q, d, (-150.0, -210.0), 180, PI / 2 - .40, PI / 2 + .40, 187, 'napis1')          # „Бронз 1“ — изпъкналата страна към булеварда (+Z)
    kula(q, d, (170.0, -210.0), 180, PI / 2 - .42, PI / 2 + .38, 192, 'napis2')           # „Бронз 2“
    # теренът, булевардът, езерото с „планината“ и водопада
    r = (-260.0, 300.0, -120.0, 150.0); prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', 30 if d else None); pokriv(q, (-260.0, 300.0, 120.0, 150.0), .05, 'asf', 30 if d else None)
    E = sam_orient(krag(34, 16 if d else 6, (-150.0, 62.0), .7)); plocha(q, E, .4, 'voda'); pateka(q, E, .02, .6, 'skala', 14, (0, .2), True) if False else None
    if d:
        M = [(-150.0 + 30 * math.cos(a), 34.0 + 16 * math.sin(a)) for a in [k * 2 * PI / 12 for k in range(12)]]
        konus(b, 32, .4, 14, 22, 12, 'skala', 0, 3, (-150.0, 30.0), kz=.5); kupol(b, (-150.0, 30.0), 14, 22, 8, 8, 'skala', 2, SFERA[::2], kz=.5) if False else konus(b, 14, 22, 0, 30, 8, 'skala', 0, 2, (-150.0, 30.0), kz=.5)
        b.q([(-154.0, .5, 46.2), (-146.0, .5, 46.2), (-146.0, 18, 39.5), (-154.0, 18, 39.5)], 'fontan')
        for a in range(0, 360, 30): dyrvo(b, -150 + 24 * math.cos(math.radians(a)), 30 + 10 * math.sin(math.radians(a)), random.uniform(8, 12), 10, 'treva')
        for x in range(-250, 291, 14):
            if not -200 < x < -100: palma(b, x, 112, random.uniform(9, 12))
        for x in range(120, 230, 12): palma(b, x, 60, random.uniform(8, 11))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((0, 110, 560), (10, 90, 0), 32, 1400, 800), 'lice': ((-60, 30, 230), (-150, 80, 40), 32, 900, 1200), 'bok': ((480, 140, -120), (0, 90, 20), 32, 1400, 800), 'otgore': ((-300, 400, -350), (0, 60, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
