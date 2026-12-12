# НАШИЯТ ONE WTC (11.12.2026) вместо assets/heavy/lm/onewtc.glb: подиум 61×61 м (57 м) с перки, стволът от 8 триъгълника (квадратът се завърта на 45°), покрив 417 м, корона, игла до 541 м, площад с дървета.
#   ./uni.sh onewtc
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('onewtc', seed=1776, grub=0.35, metal=0.1); b, l = B(), B(); PI = math.pi
HB, Y0, Y1, HF = 30.5, 57.0, 417.0, 40.0          # полустрана, подиум, покрив, височина на клетката 'fas'
pol_ = lambda R, deg: (R * math.sin(math.radians(deg)), R * math.cos(math.radians(deg)))
Bc = [pol_(HB * math.sqrt(2), 45 + 90 * k) for k in range(4)]          # ъглите долу
Tc = [pol_(30.8, 90 * k) for k in range(4)]                             # ъглите горе (завъртян квадрат)
def lerp(a, c, t): return (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t)
def oct_(t):      # сечението на височина t (0…1): 8 точки по ръбовете Bk→Tk, Bk→Tk+1
    P_ = []
    for k in range(4): P_ += [lerp(Bc[k], Tc[k], t), lerp(Bc[k], Tc[(k + 1) % 4], t)]
    return P_
def lice(q, pts, cell, o, ax, W, y0, H):
    """Плоско лице: u по хоризонталната ос ax (ширина W, център o), v по височината (H м на клетка)."""
    q.face(pts, [uvp(cell, .5 + ((p[0] - o[0]) * ax[0] + (p[2] - o[1]) * ax[1]) / W, (p[1] - y0) / H) for p in pts])
def stvol(q, nb):
    for j in range(nb):
        ya, yb = Y0 + (Y1 - Y0) * j / nb, Y0 + (Y1 - Y0) * (j + 1) / nb; A_, C_ = oct_(j / nb), oct_((j + 1) / nb); y0c = Y0 + math.floor((ya - Y0) / HF + 1e-6) * HF
        for i in range(8):
            k = (i + 1) % 8; ref = (Bc[i // 2], Bc[(i // 2 + 1) % 4]) if i % 2 else (Tc[i // 2], Tc[(i // 2 + 1) % 4])
            o = ((ref[0][0] + ref[1][0]) / 2, (ref[0][1] + ref[1][1]) / 2); dx, dz = ref[1][0] - ref[0][0], ref[1][1] - ref[0][1]; L = math.hypot(dx, dz)
            pts = [(A_[i][0], ya, A_[i][1]), (A_[k][0], ya, A_[k][1]), (C_[k][0], yb, C_[k][1]), (C_[i][0], yb, C_[i][1])]
            if math.dist(A_[i], A_[k]) < 1e-3: pts = pts[1:]
            elif math.dist(C_[i], C_[k]) < 1e-3: pts = pts[:3]
            lice(q, pts, 'fas', o, (dx / L, dz / L), 2 * HB, y0c, (yb - ya) if False else HF)
for q in (b, l):
    d = q is b
    # подиумът: 61×61, перки по 4-те страни, стъклено лоби долу
    r = R_(HB, HB); stena(q, r, '+z', 0, 0, 'vhod', 1, 1, 8, 1) if False else None
    for sd in ALL: stena(q, r, sd, .6, 15, 'vhod', 8, 1, 7.6, 14.4, sluch=False); stena(q, r, sd, 15, Y0, 'pod', 1, 1, 15.25, 42, sluch=False)
    pr(q, r, 0, 15, .8, 15.3, 'stoman'); pr(q, r, .8, 15.3, 0, 15.6, 'stoman')
    stvol(q, 9 if d else 9)
    # покривът, короната (стъклен парапет), машинното
    T_ = [(x, z) for x, z in Tc]; pol(q, T_[::-1], Y1, 'krov') if False else plocha(q, T_[::-1], Y1, 'krov')
    if d:
        T2 = [(x * 1.004, z * 1.004) for x, z in Tc]; pateka(b, T2[::-1], Y1, Y1 + 6, 'korona', 11, (0, 1), True)
        T3 = [(x * .96, z * .96) for x, z in Tc]; pateka(b, T3, Y1, Y1 + 6, 'korona', 11, (0, 1), True)
        pateka(b, T2[::-1], Y1 + 6, Y1 + 6.2, 'stoman', 11, (0, 1), True, T3[::-1])
    # иглата: пръстен-основа, кръгли степени, антена
    n = 16 if d else 6; c = (0, 0)
    konus(q, 9, Y1, 8, Y1 + 9, n, 'stoman', 0, 4, c); konus(q, 8, Y1 + 9, 4, Y1 + 11, n, 'stoman', 0, 4, c)
    if d:
        for k in range(8): a = 2 * PI * k / 8; greda(b, (9 * math.cos(a), Y1 + 9.5, 9 * math.sin(a)), (2.2 * math.cos(a), Y1 + 26, 2.2 * math.sin(a)), .5, 'igla')
        for y, R in ((Y1 + 22, 3.4), (Y1 + 46, 2.6), (Y1 + 74, 2.0)): konus(b, R + 1.2, y, R + 1.2, y + 1.2, 12, 'stoman', 0, 2, c); konus(b, R, y - .4, R + 1.2, y, 12, 'stoman', 0, 2, c)
    konus(q, 2.6, Y1 + 11, 1.8, Y1 + 60, n // 2 + 2, 'igla', 0, 1, c); konus(q, 1.8, Y1 + 60, 1.1, Y1 + 104, n // 2 + 2, 'igla', 0, 1, c); konus(q, 1.1, Y1 + 104, .25, 541, 6, 'igla', 0, 1, c)
    # площадът: гранитен цокъл, павета, дървета от двете страни
    r = R_(64, 64); prosto(q, r, 0, .6, 'granit'); pokriv(q, r, .6, 'plaza', 16 if d else None)
    if d:
        for x in range(-56, 57, 14):
            for z in (-52, 52): dyrvo(b, x + random.uniform(-1, 1), z + random.uniform(-1, 1), random.uniform(8, 11), .6)
        for z in range(-38, 39, 14):
            for x in (-52, 52): dyrvo(b, x, z, random.uniform(8, 11), .6)
kutia(b, R_(.5, .5), 540.4, 541.4, 'avia', 'avia')
for x, z in Tc: kutia(b, R_(.5, .5, x * .98, z * .98), Y1 + 6.2, Y1 + 7.0, 'avia', 'avia')
o0, o1 = kraj(b, l, 4)
if '--render' in ARGV:
    V = {'cyala': ((300, 170, 640), (0, 270, 0), 40, 700, 1300), 'osnova': ((110, 40, 170), (0, 30, 0), 30, 900, 1300), 'varh': ((90, 420, 130), (0, 460, 0), 32, 900, 1300), 'otdolu': ((40, 4, 120), (0, 250, 0), 22, 700, 1300), 'otgore': ((-260, 640, -300), (0, 300, 0), 34, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'osnova'], None, sila=1.1)
