# НАШИЯТ ПАРТЕНОН (11.12.2026) вместо Meshy assets/heavy/lm/parthenon.glb: 69,5 × 30,9 м, 8 × 17 дорийски колони, руина — средата на дългите страни е паднала, фронтоните са запазени наполовина.
#   ./uni.sh partenon     (дългата страна по X)
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo2 import *
U.nachalo('partenon', seed=447, grub=0.92); b, l = B(), B()
ST = R_(34.75, 15.45); AX = R_(33.65, 14.35); Y0, YC = 2.2, 12.6; YA, YF, YK = 13.95, 15.3, 15.95; D = 1.0
for q in (b, l):
    pr(q, ST, 3.6, 0, 2.2, 0.55, 'skala', 9 if q is b else 35)
    for k in range(3): o = 2.1 - 0.7 * k; pr(q, ST, o, 0.55 * (k + 1), o, 0.55 * (k + 2), 'stapalo', 10 if q is b else 35); pr(q, ST, o, 0.55 * (k + 2), o - 0.7, 0.55 * (k + 2) + 0.005, 'kap', 10 if q is b else 35)
    x0, x1, z0, z1 = ST; nx, nz = (14, 6) if q is b else (4, 2)
    for i in range(nx):
        for j in range(nz):
            u0, u1, w0, w1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; vt = 2 < i < 11 and 0 < j < nz - 1; q.q([(u0, Y0, w1), (u1, Y0, w1), (u1, Y0, w0), (u0, Y0, w0)], random.choice(('podtreva', 'podtreva', 'pod')) if vt and q is b else 'pod')
# ---- колоните: 1 цяла; < 1 отчупена; 0 липсва
ST_ = {'+z': [1] * 6 + [0.62, 0.30, 0, 0.22, 0.45] + [1] * 6, '-z': [1] * 7 + [0.5, 0, 0.35] + [1] * 7, '+x': [1] * 8, '-x': [1] * 8}
def chupena(q, c, h, n):
    r = 0.95; y1 = Y0 + (YC - Y0) * h; konus(q, r, Y0, r * 0.95, y1, n, 'kolona', 0, 2, c, (0, h)); t = [(c[0] + r * 0.95 * math.cos(-2 * math.pi * k / n), y1, c[1] + r * 0.95 * math.sin(-2 * math.pi * k / n)) for k in range(n)]; m = (c[0] + 0.2, y1 + 0.45, c[1])
    for k in range(n): q.t([t[k], t[(k + 1) % n], m], 'chupka')
for sd in ALL:
    S = ST_[sd]; L = strana(AX, sd)[3]; n = len(S)
    for i, h in enumerate(S):
        if sd in ('+x', '-x') and i in (0, n - 1): continue
        p = P(AX, sd, L * i / (n - 1), 0); c = (p[0], p[2])
        for q, m in ((b, 12), (l, 6)):
            if h == 1: kolona(q, c, Y0, YC, 0.95, m, baza=0, ent=0.78, abak=1.05, hk=0.75)
            elif h: chupena(q, c, h, m)
def seg(q, sd, a0, a1, y0, y1, o, cell, kr0, kr1, gor='chupka', u=(0, 1), v=(0, 1), dol=True):
    e = lambda a, y, f: P(AX, sd, a, y, f); q.q([e(a0, y0, o), e(a1, y0, o), e(a1, y1, o), e(a0, y1, o)], cell, *u, *v); q.q([e(a1, y0, -D), e(a0, y0, -D), e(a0, y1, -D), e(a1, y1, -D)], 'arhitrav'); q.q([e(a0, y1, o), e(a1, y1, o), e(a1, y1, -D), e(a0, y1, -D)], gor)
    if dol: q.q([e(a0, y0, -D), e(a1, y0, -D), e(a1, y0, o), e(a0, y0, o)], 'kap')
    if kr0: q.q([e(a0, y0, -D), e(a0, y0, o), e(a0, y1, o), e(a0, y1, -D)], 'chupka')
    if kr1: q.q([e(a1, y0, o), e(a1, y0, -D), e(a1, y1, -D), e(a1, y1, o)], 'chupka')
for sd in ALL:
    S = ST_[sd]; n = len(S); L = strana(AX, sd)[3]; sp = L / (n - 1); ima = [S[i] == 1 and S[i + 1] == 1 for i in range(n - 1)]; kon_ = sd in ('+x', '-x')
    fr = [ima[i] and (kon_ or i in (0, n - 2) or random.random() > 0.12) and not (not kon_ and ((i > 0 and not ima[i - 1]) or (i < n - 2 and not ima[i + 1]))) for i in range(n - 1)]; ko = [fr[i] and (kon_ or i in (0, n - 2) or random.random() > 0.42) for i in range(n - 1)]
    for q in (b, l):
        for M, y0, y1, o, cell in ((ima, YC, YA, D, 'arhitrav'), (fr, YA, YF, D, 'metopi'), (ko, YF, YK, D + 0.75, 'korniz')):
            for i in range(n - 1):
                if not M[i]: continue
                a0, a1 = sp * i - (o if i == 0 else 0), sp * (i + 1) + (o if i == n - 2 else 0); seg(q, sd, a0, a1, y0, y1, o, cell, i and not M[i - 1], i < n - 2 and not M[i + 1], dol=cell != 'metopi')
# ---- фронтоните по късите страни (на ивици, за да са отчупени)
for sd, M in (('-x', '11111111101111'), ('+x', '11111000001111')):
    W = strana(AX, sd)[3] + 2 * (D + 0.75); N = len(M); HF = 4.1; hy = lambda a: HF * (1 - abs(2 * a / W - 1)); e = lambda a, y, o: P(AX, sd, a - D - 0.75, YK + y, o)
    for q in (b, l):
        for i in range(N):
            if M[i] == '0': continue
            a0, a1 = W * i / N, W * (i + 1) / N; h0, h1 = hy(a0), hy(a1); T_ = lambda a, y: U.uvp('timpan', a / W, y / HF)
            if i + 1 == N // 2 + 0 and N % 2: pass
            F = [(a0, 0), (a1, 0), (a1, h1), (a0, h0)]; F = [p for k, p in enumerate(F) if not (k == 3 and h0 < 0.01) and not (k == 2 and h1 < 0.01)]
            q.face([e(a, y, 0.2) for a, y in F], [T_(a, y) for a, y in F]); G_ = F[::-1]; q.face([e(a, y, -0.8) for a, y in G_], [U.uvp('zid', a / W, y / HF * 0.3) for a, y in G_])
            q.q([e(a0, h0, 1.75), e(a1, h1, 1.75), e(a1, h1 + 0.75, 1.75), e(a0, h0 + 0.75, 1.75)], 'korniz'); q.q([e(a0, h0 + 0.75, 1.75), e(a1, h1 + 0.75, 1.75), e(a1, h1 + 0.75, -0.9), e(a0, h0 + 0.75, -0.9)], 'kap'); q.q([e(a0, h0, 0.2), e(a1, h1, 0.2), e(a1, h1, 1.75), e(a0, h0, 1.75)], 'kap'); q.q([e(a1, h1, -0.9), e(a0, h0, -0.9), e(a0, h0 + 0.75, -0.9), e(a1, h1 + 0.75, -0.9)], 'chupka')
            for a, h, j in ((a0, h0, i - 1), (a1, h1, i + 1)):
                if not (0 <= j < N) or M[j] == '0':
                    for o0, o1, v0, v1 in ((0.2, -0.8, 0, h), (1.75, -0.9, h, h + 0.75)):
                        if v1 - v0 > 0.02: p = [e(a, v0, o0), e(a, v0, o1), e(a, v1, o1), e(a, v1, o0)]; q.q(p if j > i else p[::-1], 'chupka')
# ---- целата: стени, които се стъпаловидно рушат към средата, и 6-те вътрешни колони в двата края
HC = [10.4, 10.4, 10.4, 9.2, 7.4, 5.2, 3.4, 1.6, 0, 0, 1.2, 2.6, 4.6, 6.8, 8.6, 10.4, 10.4, 10.4]
for q in (b, l):
    for s in (1, -1):
        for i, h in enumerate(HC if s > 0 else HC[::-1]):
            if h: x0 = -23.4 + 46.8 * i / 18; hh = h * (1 if q is l else random.uniform(0.95, 1.04) if h < 10 else 1); r = (x0, x0 + 2.6, *sorted((s * 9.4, s * 10.6))); [q.q([P(r, sd, 0, Y0), P(r, sd, strana(r, sd)[3], Y0), P(r, sd, strana(r, sd)[3], Y0 + hh), P(r, sd, 0, Y0 + hh)], 'zid', i % 4 / 4 if sd in ('+z', '-z') else 0, i % 4 / 4 + 0.25 if sd in ('+z', '-z') else 0.12, 0, hh / 10.4) for sd in ALL]; pokriv(q, r, Y0 + hh, 'chupka')
        for a in (-1, 1): r = (*sorted((s * 22.2, s * 23.4)), *sorted((a * 3.2, a * 9.5))); kutia(q, r, Y0, Y0 + 10.4, 'zid', 'chupka')
        kutia(q, (*sorted((s * 22.2, s * 23.4)), -3.2, 3.2), Y0 + 8.6, Y0 + 10.4, 'arhitrav', 'chupka', dolu='kap')
        for k in range(6): kolona(q, (s * 27.8, -9.6 + k * 3.84), Y0, 12.2, 0.82, 12 if q is b else 5, baza=0, ent=0.8, abak=1.05, hk=0.7)
        r = (*sorted((s * 26.9, s * 28.7)), -10.6, 10.6); kutia(q, r, 12.2, 13.5, 'arhitrav', 'chupka', dolu='kap'); [q.q([P(r, sd, 0, 12.3, 0.05), P(r, sd, strana(r, sd)[3], 12.3, 0.05), P(r, sd, strana(r, sd)[3], 13.45, 0.05), P(r, sd, 0, 13.45, 0.05)], 'friz') for sd in (('+x',) if s > 0 else ('-x',))]
# ---- паднали барабани и блокове
def baraban(c, rr, L, an, y):
    d = (math.cos(an), math.sin(an)); s = (-d[1], d[0]); n = 10; R = [[(c[0] + d[0] * t + s[0] * rr * math.cos(2 * math.pi * k / n), y + rr + rr * math.sin(2 * math.pi * k / n), c[1] + d[1] * t + s[1] * rr * math.cos(2 * math.pi * k / n)) for k in range(n)] for t in (-L / 2, L / 2)]
    for k in range(n): j = (k + 1) % n; b.q([R[0][j], R[0][k], R[1][k], R[1][j]], 'kolona', k / n, (k + 1) / n, 0, 0.12)
    b.face(R[0], [U.uvp('chupka', 0.5 + 0.5 * math.cos(2 * math.pi * k / n), 0.5 + 0.5 * math.sin(2 * math.pi * k / n)) for k in range(n)]); b.face(R[1][::-1], [U.uvp('chupka', 0.5 + 0.5 * math.cos(2 * math.pi * k / n), 0.5 + 0.5 * math.sin(2 * math.pi * k / n)) for k in range(n)])
for x, z, rr, L, an, y in ((-3, 11.2, .9, 1.6, .4, Y0), (3.4, 10.0, .9, 1.8, 1.2, Y0), (7.2, 6.4, .85, 1.4, 2.4, Y0), (-1, -10.6, .9, 1.7, .2, Y0), (4.4, -8, .9, 1.5, 1.0, Y0), (-9, 4, .8, 1.4, 2.0, Y0), (2, 21.0, .9, 1.6, .3, 0), (-6, 21.8, .9, 1.5, 1.4, 0), (9, 20.6, .9, 1.7, 2.6, 0)): baraban((x, z), rr, L, an, y)
for _ in range(40):
    x, z = random.uniform(-19, 19), random.choice((-1, 1)) * random.uniform(0, 8.2); s = random.uniform(0.35, 1.0); kutia(b, R_(s, s * random.uniform(0.5, 1), x, z), Y0, Y0 + s * random.uniform(0.5, 1.1), 'zid', 'chupka')
o0, o1 = kraj(b, l, 50)
if '--render' in ARGV:
    V = {'cyala': ((46, 24, 80), (0, 6, 0), 36, 1200, 800), 'front': ((-74, 14, 24), (-18, 9, 0), 36, 1200, 800), 'otgore': ((30, 62, 46), (0, 4, 0), 34, 1200, 800), 'koloni': ((24, 5, 27), (34, 9.5, 8), 26, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'front'], ('parthenon', 73.7 / 1.904, 0, ['cyala', 'koloni']), sila=1.2, zemya=(0.24, 0.22, 0.15), nebe=0.75)
