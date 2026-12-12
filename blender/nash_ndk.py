# НАШИЯТ НДК (11.12.2026) вместо свалeния assets/heavy/lm/ndk.glb: 16-стенно тяло 126 м, 4 бели пилона по диагоналите, сгънати бели ребра, слънцето на 4 страни,
# двоен тъмен меден покрив, тераси със зеленина. Входът към +Z.  blender -b --factory-startup --python nash_ndk.py -- [--render]
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uni_geo as U
from uni_geo import *
U.nachalo('ndk', seed=81); b, l = B(), B()
Q1 = [(18.0, 62.0), (40.0, 53.5), (53.5, 40.0), (62.0, 18.0)]        # (x, z) в първия квадрант от +Z към +X
# обхождане отвън: отляво надясно, гледано отвън към +Z → x расте; после +X (z намалява), −Z, −X
PT = [(-18, 62)] + Q1 + [(62, -18), (53.5, -40), (40, -53.5), (18, -62), (-18, -62), (-40, -53.5), (-53.5, -40), (-62, -18), (-62, 18), (-53.5, 40), (-40, 53.5)]
VID = ['c', 's', 'd', 's'] * 4      # център, ребра, диагонал (пилон), ребра
def prast(q, s0, y0, s1, y1, cell, stapka=16.0, only=None, v=(0, 1)):
    """Пръстен между мащаб s0 на y0 и s1 на y1 по контура."""
    for i in range(16):
        if only and VID[i] not in only: continue
        p, r = PT[i], PT[(i + 1) % 16]; L = math.dist(p, r); n = max(1, round(L / stapka)) if stapka else 1; e = lambda t, s, y: ((p[0] + (r[0] - p[0]) * t) * s, y, (p[1] + (r[1] - p[1]) * t) * s)
        for k in range(n): q.q([e(k / n, s0, y0), e((k + 1) / n, s0, y0), e((k + 1) / n, s1, y1), e(k / n, s1, y1)], cell, 0, 1 if stapka else 1, *v)
def kapak(q, s, y, cell, sv=None, yv=None):
    """Плосък (или леко пирамидален) капак от 16 триъгълника."""
    for i in range(16): p, r = PT[i], PT[(i + 1) % 16]; q.t([(p[0] * s, y, p[1] * s), (r[0] * s, y, r[1] * s), (0, yv or y, 0)], cell)
def lokal(i):     # рамка на стена i: начало, посока, нормала, дължина
    p, r = PT[i], PT[(i + 1) % 16]; L = math.dist(p, r); d = ((r[0] - p[0]) / L, (r[1] - p[1]) / L); return p, d, (-d[1], d[0]), L
def W(i, a, y, off=0.0): p, d, n, L = lokal(i); return (p[0] + d[0] * a + n[0] * off, y, p[1] + d[1] * a + n[1] * off)
def blok(q, i, a0, a1, y0, y1, o0, o1, cell, topc=None, lice=None, dolu=True, gryb=False):
    F = lambda a, y, o: W(i, a, y, o); q.q([F(a0, y0, o1), F(a1, y0, o1), F(a1, y1, o1), F(a0, y1, o1)], lice or cell); q.q([F(a1, y0, o1), F(a1, y0, o0), F(a1, y1, o0), F(a1, y1, o1)], cell); q.q([F(a0, y0, o0), F(a0, y0, o1), F(a0, y1, o1), F(a0, y1, o0)], cell)
    q.q([F(a0, y1, o1), F(a1, y1, o1), F(a1, y1, o0), F(a0, y1, o0)], topc or cell)
    if dolu: q.q([F(a0, y0, o0), F(a1, y0, o0), F(a1, y0, o1), F(a0, y0, o1)], cell)
    if gryb: q.q([F(a1, y0, o0), F(a0, y0, o0), F(a0, y1, o0), F(a1, y1, o0)], cell)
# ---- подиум и тяло
for q in (b, l):
    prast(q, 1.10, 0, 1.09, 3.2, 'kamak', 20 if q is b else None); kapak(q, 1.09, 3.2, 'plochi'); prast(q, 1.0, 3.2, 1.0, 33.0, 'stuklo', 36 if q is b else None)
    prast(q, 1.0, 33.0, 0.985, 34.2, 'kamak', 24 if q is b else None); kapak(q, 0.985, 34.2, 'medpl')
    prast(q, 0.90, 34.2, 0.90, 37.2, 'okna', 40 if q is b else None)          # прозоречният пояс под козирката
    prast(q, 0.90, 37.0, 0.965, 37.4, 'tamen', None); prast(q, 0.965, 37.4, 0.95, 39.0, 'med', 20 if q is b else None); prast(q, 0.95, 39.0, 0.83, 44.2, 'med', 14 if q is b else None); kapak(q, 0.83, 44.2, 'medpl')
    prast(q, 0.76, 44.2, 0.78, 45.4, 'med', 14 if q is b else None); prast(q, 0.78, 45.4, 0.68, 49.2, 'med', 14 if q is b else None); kapak(q, 0.68, 49.2, 'medpl', yv=51.0)
prast(b, 1.112, 2.6, 1.112, 3.2, 'kamak', 24); prast(b, 1.112, 3.2, 1.09, 3.21, 'kamak', None)
# цокълът на стъклото и каменни пояси
prast(b, 1.004, 3.2, 1.004, 4.6, 'kamak', 24); prast(b, 1.004, 4.6, 1.0, 4.61, 'kamak', None)
for i in range(16):
    L = lokal(i)[3]
    if VID[i] == 's':       # сгънатите бели ребра: зигзаг с различна дължина
        n = 9
        for k in range(n):
            t = k / (n - 1) if i % 4 == 1 else 1 - k / (n - 1); a = 0.6 + k * (L - 1.2) / n; bw = (L - 1.2) / n; y0 = 14.5 - 4.5 * t + (1.6 if k % 2 else 0); y1 = 33.6 + 1.5 * math.sin(k * 1.7) + 1.4 * t; o = 2.3 if k % 2 else 1.5
            F = lambda a_, y, o_: W(i, a_, y, o_); m = a + bw * 0.5
            b.q([F(a, y0, 0.2), F(m, y0, o), F(m, y1, o), F(a, y1, 0.2)], 'rebro'); b.q([F(m, y0, o), F(a + bw, y0, 0.2), F(a + bw, y1, 0.2), F(m, y1, o)], 'rebro')
            b.t([F(a, y1, 0.2), F(m, y1, o), F(a + bw, y1, 0.2)], 'kamak'); b.t([F(a + bw, y0, 0.2), F(m, y0, o), F(a, y0, 0.2)], 'kamak')
        blok(l, i, 0.6, L - 0.6, 12, 34.5, 0, 1.6, 'rebro')
    if VID[i] == 'c':       # слънцето, балконът, козирката и входът
        c = L / 2
        for q in (b, l): blok(q, i, c - 6.6, c + 6.6, 20.0, 33.2, 0, 1.2, 'kamak', lice='slance')
        blok(b, i, c - 7.4, c + 7.4, 11.4, 13.4, 0, 2.6, 'kamak', 'plochi'); blok(b, i, c - 15, c + 15, 3.2, 8.2, 0, 1.0, 'vhod', 'kamak'); blok(b, i, c - 16, c + 16, 8.2, 9.2, 0, 4.2, 'kamak', 'medpl')
        for a in (-13, -4.5, 4.5, 13): blok(b, i, c + a - 0.4, c + a + 0.4, 3.2, 8.2, 3.0, 3.8, 'kamak', gryb=True)
        for a in (-17.2, 16.2): blok(b, i, c + a, c + a + 1.0, 4.6, 35.2, 0, 1.4, 'rebro')
        for k in range(1, 8):
            a = c - 15.5 + k * 31 / 8
            if abs(a - c) > 7: blok(b, i, a - 0.18, a + 0.18, 9.2, 33, 0, 0.45, 'tamen')
        for k in range(4): blok(b, i, c - 17 - k * 0.8, c + 17 + k * 0.8, 0, 3.0 - k * 0.78, 5.0, 8.2 + k * 1.5, 'stapala', 'plochi', dolu=False)      # стълбището
        blok(l, i, c - 17, c + 17, 0, 3.0, 3, 9, 'stapala', 'plochi', dolu=False)
    if VID[i] == 'd':       # пилонът: бяла кутия с тъмен прорез, скосена патинирана шапка и ръкав към покрива
        c = L / 2; h = 8.2
        for q in (b, l): blok(q, i, c - h, c - 2.6, 3.2, 46.5, -6, 6.2, 'kamak', dolu=False); blok(q, i, c + 2.6, c + h, 3.2, 46.5, -6, 6.2, 'kamak', dolu=False); blok(q, i, c - 2.6, c + 2.6, 3.2, 45.2, -6, 4.4, 'slot', dolu=False)
        for q in (b, l):
            F = lambda a, y, o: W(i, a, y, o); q.q([F(c - h, 46.5, 6.2), F(c + h, 46.5, 6.2), F(c + h, 50.4, -1.5), F(c - h, 50.4, -1.5)], 'patina'); q.q([F(c - h, 50.4, -1.5), F(c + h, 50.4, -1.5), F(c + h, 50.4, -9), F(c - h, 50.4, -9)], 'patina')
            for a, s in ((c + h, 1), (c - h, -1)): z = [F(a, 46.5, 6.2), F(a, 46.5, -9), F(a, 50.4, -9), F(a, 50.4, -1.5)]; q.q(z if s > 0 else z[::-1], 'kamak'); z = [F(a, 34, -6), F(a, 34, -20), F(a, 47.5, -20), F(a, 46.5, -6)]; q.q(z if s > 0 else z[::-1], 'kamak')
            z = [F(c + h, 50.4, -9), F(c - h, 50.4, -9), F(c - h * 0.8, 49.0, -22), F(c + h * 0.8, 49.0, -22)]; q.q([z[1], z[0], z[3], z[2]], 'medpl'); [q.q(m, 'kamak') for m in ([F(c + h, 44, -9), F(c + h * 0.8, 44, -22), z[3], z[0]], [F(c - h * 0.8, 44, -22), F(c - h, 44, -9), z[1], z[2]], [F(c + h * 0.8, 44, -22), F(c - h * 0.8, 44, -22), z[2], z[3]])]
        blok(b, i, c - h - 0.5, c + h + 0.5, 44.6, 45.6, -5, 6.7, 'kamak'); blok(b, i, c - 0.25, c + 0.25, 3.2, 45.2, 0, 4.9, 'tamen', dolu=False)
        # терасите по диагонала: саксии със зеленина, площадка, рампи
        for q in (b, l): blok(q, i, c - 13, c + 13, 0, 6.0, 0, 13.5, 'kamak', 'plochi', dolu=False)
        blok(b, i, c - 11.6, c + 11.6, 6.0, 6.9, 6.8, 12.6, 'kamak', 'zelen', dolu=False)
        for q in (b, l): blok(q, i, c - 19, c + 19, 0, 3.8, 0, 22, 'kamak', 'plochi', dolu=False); blok(q, i, c - 10, c + 10, 0, 2.0, 0, 33, 'kamak', 'plochi', dolu=False)
        for s in (-1, 1): blok(b, i, c + s * 15.6 - 2.6, c + s * 15.6 + 2.6, 3.8, 4.8, 4, 20, 'kamak', 'zelen', dolu=False); blok(b, i, c + s * 8 - 1.6, c + s * 8 + 1.6, 2.0, 3.0, 24, 31.5, 'kamak', 'zelen', dolu=False)
        for k in range(4): blok(b, i, c - 5, c + 5, 0, 1.6 - k * 0.42, 33, 34.4 + k * 1.2, 'stapala', 'plochi', dolu=False); blok(b, i, c - 5, c + 5, 2.0, 3.5 - k * 0.42, 22, 23.2 + k * 1.0, 'stapala', 'plochi', dolu=False)
# покривът: ребра по ъглите и техника
for i in range(16):
    p = PT[i]; greda(b, (p[0] * 0.95, 39.1, p[1] * 0.95), (p[0] * 0.83, 44.4, p[1] * 0.83), 0.5, 'tamen'); greda(b, (p[0] * 0.68, 49.3, p[1] * 0.68), (p[0] * 0.05, 51.0, p[1] * 0.05), 0.4, 'med')
prast(b, 0.30, 50.0, 0.28, 51.8, 'med', 12); kapak(b, 0.28, 51.8, 'medpl', yv=52.4)
[kutia(b, R_(0.35, 0.35, x, z), 52.2, 52.9, 'avia', 'avia') for x, z in ((0, 0),)]
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((95, 62, 190), (0, 18, 0), 40, 1200, 800), 'ugal': ((165, 48, 165), (0, 18, 0), 44, 1200, 800), 'otgore': ((60, 190, 120), (0, 10, 0), 38, 1200, 800), 'vhod': ((26, 10, 118), (0, 18, 58), 36, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'vhod'], ('ndk', 81.5, 0, ['cyala', 'otgore']), sila=1.2)
