# НАШИТЕ модерни небостъргачи за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените в assets/heavy/sky/.
# 12 модела (роли): стъклени кули в синьо/злато/сребро/виолетово/топло, кула с шпил, двойни кули, стъпаловидна свръхвисока, усукана,
# кръгла с корона, жилищна с балкони, офис с вертикални ребра. Гледа се отвисоко → детайлите са в атласа (nash_atlas_neboster.py), 1 материал.
# Мерки в метри (етаж 3,8 м, ос 3 м), Y нагоре, лицето — към +Z (в Blender −Y), основата в (0,0,0). Обекти LOD0 и LOD1 (и отделни GLB).
#   blender -b --factory-startup --python nash_neboster.py -- <atlas.json> <изходна папка> [име[,име…]|all] [--seed N]
import bpy, sys, os, json, math, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo as G
from ulica_geo import L, uvr

argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; JOBS = argv[2] if len(argv) > 2 and not argv[2].startswith('--') else 'all'
SEED = int(argv[argv.index('--seed') + 1]) if '--seed' in argv else 0
os.makedirs(OUT, exist_ok=True)
FH = 3.8; BW = 3.0; LOBH = 2 * FH   # етаж, ос, партер (2 етажа)

def F(b, q, cl, u0=0, u1=1, v0=0, v1=1):
    U0, U1, V0, V1 = uvr(cl, u0, u1, v0, v1); b.face(q, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], 0)
def Fuv(b, q, cl, uvs):   # произволни (u, v) в клетката
    out = []
    for (u, v) in uvs:
        U0, U1, V0, V1 = uvr(cl, u, u, v, v); out.append((U0, V0))
    b.face(q, out, 0)
def box6(b, x0, x1, y0, y1, z0, z1, c, top=None, bottom=False, sides=None):
    P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); s = sides or c
    F(b, [P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], top or c)
    F(b, [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], s); F(b, [P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], s)
    F(b, [P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], s); F(b, [P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], s)
    if bottom: F(b, [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], c)

# ---------------------------------------------------------------- очертания (x, z): лице → дясно → гръб → ляво (отгоре — обратно на часовника за +Y)
def rect(w, d, cx=0.0, cz=0.0): return [(cx - w / 2, cz + d / 2), (cx + w / 2, cz + d / 2), (cx + w / 2, cz - d / 2), (cx - w / 2, cz - d / 2)]
def chamf(w, d, c, cx=0.0, cz=0.0):
    hw, hd = w / 2, d / 2
    return [(cx - hw + c, cz + hd), (cx + hw - c, cz + hd), (cx + hw, cz + hd - c), (cx + hw, cz - hd + c), (cx + hw - c, cz - hd), (cx - hw + c, cz - hd), (cx - hw, cz - hd + c), (cx - hw, cz + hd - c)]
def circ(r, n, cx=0.0, cz=0.0, rot=0.0):
    return [(cx + r * math.cos(math.pi / 2 + math.pi / n - 2 * math.pi * k / n + rot), cz + r * math.sin(math.pi / 2 + math.pi / n - 2 * math.pi * k / n + rot)) for k in range(n)]
def stadium(w, d, n=5):   # правоъгълник със заоблени краища (по x)
    r = d / 2; a = w / 2 - r; pts = [(-a, r), (a, r)]
    pts += [(a + r * math.sin(math.pi * k / n), r * math.cos(math.pi * k / n)) for k in range(1, n)]
    pts += [(a, -r), (-a, -r)]; pts += [(-a - r * math.sin(math.pi * k / n), -r * math.cos(math.pi * k / n)) for k in range(1, n)]
    return pts
def rot(poly, ang, cx=0.0, cz=0.0):
    c, s = math.cos(ang), math.sin(ang); return [(cx + (x - cx) * c - (z - cz) * s, cz + (x - cx) * s + (z - cz) * c) for x, z in poly]
def scale(poly, k, cx=0.0, cz=0.0): return [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in poly]
def elen(p, q): return math.hypot(q[0] - p[0], q[1] - p[1])
def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

# ---------------------------------------------------------------- стени
def band(b, ra, rb, ya, yb, cells, period_v, va, vb, bays, per_u, hseed=0):
    # лента между два пръстена (еднакъв брой точки) ra@ya → rb@yb; клетките се сменят (a/b) по сийд; по 4 оси на парче (per_u оси = цяла клетка)
    n = len(ra)
    for k in range(n):
        k2 = (k + 1) % n; nb = bays[k]; j = 0
        while j < nb:
            c = min(per_u, nb - j); t0, t1 = j / nb, (j + c) / nb
            pa0, pa1 = lerp(ra[k], ra[k2], t0), lerp(ra[k], ra[k2], t1); pb0, pb1 = lerp(rb[k], rb[k2], t0), lerp(rb[k], rb[k2], t1)
            cl = cells[zlib.crc32(f'{hseed}:{k}:{j}:{va:.3f}:{ya:.1f}'.encode()) % len(cells)]
            F(b, [(pa0[0], ya, pa0[1]), (pa1[0], ya, pa1[1]), (pb1[0], yb, pb1[1]), (pb0[0], yb, pb0[1])], cl, 0, c / per_u, va, vb)
            j += c
def nbays(poly, bw=BW): return [max(1, round(elen(poly[k], poly[(k + 1) % len(poly)]) / bw)) for k in range(len(poly))]
def shaft(b, ring, f0, f1, st, seg=8, bays=None, ybase=LOBH, hseed=0):
    # кула от етаж f0 до f1 (етаж 0 = над партера, на ybase); ring(y) → очертание; режe на всеки 8 етажа (клетката) и на seg етажа (усукване/стесняване)
    bays = bays or nbays(ring(ybase + f0 * FH)); f = f0
    while f < f1:
        g = min(f1, (f // 8 + 1) * 8, f + seg); ya, yb = ybase + f * FH, ybase + g * FH
        band(b, ring(ya), ring(yb), ya, yb, [f'f_{st}_a', f'f_{st}_b'], 8, (f % 8) / 8, ((g - 1) % 8 + 1) / 8, bays, 4, hseed)
        f = g
    return ybase + f1 * FH
def lobby(b, poly, y0, y1, cl, front=None):   # партерът: 4 оси на клетка; лицевата стена (k == 0) — с главния вход
    bays = nbays(poly); n = len(poly)
    for k in range(n):
        k2 = (k + 1) % n; nb = bays[k]; j = 0
        while j < nb:
            c = min(4, nb - j); p0, p1 = lerp(poly[k], poly[k2], j / nb), lerp(poly[k], poly[k2], (j + c) / nb)
            use = front if (front and k == 0 and abs((j + c / 2) - nb / 2) < 2.5) else cl
            F(b, [(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], use, 0, 1 if use == front else c / 4, 0, (y1 - y0) / LOBH)
            j += c
def cap(b, poly, y, cl, down=False):   # покрив (n-ъгълник), UV — отгоре в клетката
    xs = [p[0] for p in poly]; zs = [p[1] for p in poly]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs); sx, sz = max(x1 - x0, 1e-3), max(z1 - z0, 1e-3)
    pts = [(x, y, z) for x, z in poly]; uvs = [((x - x0) / sx, (z - z0) / sz) for x, z in poly]
    if down: pts, uvs = pts[::-1], uvs[::-1]
    Fuv(b, pts, cl, uvs)
def ring_band(b, poly, y0, y1, cl, out=0.0):   # плътна лента (пояс, корона, парапет) около очертанието, по желание изнесена навън
    p = scale(poly, 1 + out / max(1.0, max(math.hypot(x, z) for x, z in poly))) if out else poly; n = len(p)
    for k in range(n):
        a, c = p[k], p[(k + 1) % n]; F(b, [(a[0], y0, a[1]), (c[0], y0, c[1]), (c[0], y1, c[1]), (a[0], y1, a[1])], cl, 0, min(1, elen(a, c) / 12))
def parapet(b, poly, y, h, cl, top='metal', t=0.5):   # борд на покрива: външна стена + горна ивица (вътрешната не се вижда отвисоко, бордът е нисък)
    ring_band(b, poly, y, y + h, cl); inner = scale(poly, 1 - t / max(1.0, max(math.hypot(x, z) for x, z in poly)))
    n = len(poly)
    for k in range(n):
        a, c = poly[k], poly[(k + 1) % n]; ia, ic = inner[k], inner[(k + 1) % n]
        F(b, [(a[0], y + h, a[1]), (c[0], y + h, c[1]), (ic[0], y + h, ic[1]), (ia[0], y + h, ia[1])], top)
        F(b, [(ic[0], y, ic[1]), (ia[0], y, ia[1]), (ia[0], y + h, ia[1]), (ic[0], y + h, ic[1])], cl, 0, 0.2)   # вътрешната страна (отгоре се вижда)
AV = []   # авиационните светлини — ОТДЕЛНИ малки обекти avia_<n> (играта ги кара да мигат); точки (x, y, z) в three
def avia(x, y, z, s=0.5): AV.append((x, y, z, s))
def avia_objs():
    out = []
    for i, (x, y, z, s) in enumerate(AV):
        a = L(); box6(a, x - s, x + s, y, y + 2 * s, z - s, z + s, 'avia'); o = a.obj(f'avia_{i}'); out.append(o)
    return out
def mast(b, x, y, z, h, r=0.6, cell='metal', av=True):
    b.cyl(x, y, z, r, r * 0.35, h, 6, cell)
    if av: avia(x, y + h, z)
def roof_stuff(b, rs, y, hw, hd, n=3):   # климатици/техника на покрива
    for k in range(n):
        x = rs.uniform(-hw * 0.6, hw * 0.6); z = rs.uniform(-hd * 0.6, hd * 0.6); s = rs.uniform(2.0, 3.5)
        box6(b, x - s, x + s, y, y + rs.uniform(1.5, 3.0), z - s * 0.6, z + s * 0.6, 'metal', top='klima')
def sign(b, cl, x0, x1, y0, y1, z):   # надпис на лицето (+z), леко изнесен
    box6(b, x0, x1, y0, y1, z, z + 0.3, 'tamen', sides='tamen'); F(b, [(x0, y0, z + 0.31), (x1, y0, z + 0.31), (x1, y1, z + 0.31), (x0, y1, z + 0.31)], cl)
def podium(b, c, poly, fl, st_lob, front='vhod', roofc='zelen', cl_up=None):   # подиум: партер (+ горни етажи с фасада), покрив-градина
    lobby(b, poly, 0, LOBH, st_lob, front); y = LOBH
    if fl > 2:
        y = shaft(b, lambda _y: poly, 0, fl - 2, cl_up, ybase=LOBH)
    parapet(b, poly, y, 1.1, cl_up and f'lod_{cl_up}' or 'beton', 'beton', 0.4) if False else ring_band(b, poly, y, y + 1.1, 'beton')
    cap(b, poly, y + 0.05, roofc)
    lod_shaft(c, poly, 0, y + 1.1, cl_up or 'kamak', roofc)
    return y

# ---------------------------------------------------------------- LOD1: силует — по една лента на 24 етажа с „lod_<облик>“
def lod_shaft(c, poly, y0, y1, st, top='pokriv', ring=None):
    bays = nbays(poly); h = y1 - y0; nseg = max(1, math.ceil(h / (24 * FH)))
    for s in range(nseg):
        ya, yb = y0 + h * s / nseg, y0 + h * (s + 1) / nseg; ra = ring(ya) if ring else poly; rb = ring(yb) if ring else poly
        band(c, ra, rb, ya, yb, [f'lod_{st}'], 24, 0, min(1, (yb - ya) / (24 * FH)), bays, 8)
    if top: cap(c, ring(y1) if ring else poly, y1, top)

# ================================================================ 12-те кули
def k_sin(b, c, rs):   # 1. синя стъклена кула (скосени ъгли), подиум с вход, корона с бели перки, хеликоптерна площадка
    P = chamf(32, 32, 4); ytop = 0
    podium(b, c, chamf(46, 40, 3, 0, 1), 3, 'lob_a', cl_up='sin')
    y = shaft(b, lambda _y: P, 1, 46, 'sin'); lobby(b, P, LOBH + 3 * FH - FH * 2, LOBH + FH, 'lob_a') if False else None
    ring_band(b, P, y, y + 2 * FH, 'kr_sin'); cap(b, P, y + 2 * FH, 'heli'); ring_band(b, P, y + 2 * FH, y + 2 * FH + 0.6, 'svet_sin', 0.2)
    sign(b, 'nad_1', -9, 9, y - 4.5, y - 0.6, 16)
    for k in range(0, 8, 2):   # неонови ленти по четирите скосени ъгъла
        a, q = P[(k + 7) % 8], P[k]; mx, mz = (a[0] + q[0]) / 2 * 1.01, (a[1] + q[1]) / 2 * 1.01
        box6(b, mx - 0.25, mx + 0.25, LOBH + FH, y + 2 * FH, mz - 0.25, mz + 0.25, 'svet_sin')
    mast(b, 12, y + 2 * FH, -12, 14)
    lod_shaft(c, P, LOBH + 3 * FH - 2 * FH, y + 2 * FH, 'sin', 'heli')
    return dict(rol='стъклена кула (синьо)', floors=48, H=y + 2 * FH + 15, st='sin')
def k_zlato(b, c, rs):   # 2. златна кула със стъпаловиден връх (3 отстъпа) и фенер
    tiers = [(36, 36, 5, 0, 26), (30, 30, 4, 26, 32), (24, 24, 3, 32, 36)]
    lobby(b, chamf(36, 36, 5), 0, LOBH, 'lob_d', 'vhod'); yb = LOBH
    for (w, d, ch, f0, f1) in tiers:
        P = chamf(w, d, ch); y = shaft(b, lambda _y, P=P: P, f0, f1, 'zlato')
        ring_band(b, P, y, y + 0.8, 'rebro_zlato', 0.15); cap(b, P, y + 0.8, 'pokriv_t'); lod_shaft(c, P, yb, y + 0.8, 'zlato', 'pokriv_t'); yb = y + 0.8
    L_ = chamf(14, 14, 2); ring_band(b, L_, y + 0.8, y + 0.8 + 2 * FH, 'kr_zlato'); cap(b, L_, y + 0.8 + 2 * FH, 'zlaten_m'); lod_shaft(c, L_, y + 0.8, y + 0.8 + 2 * FH, 'zlato', 'zlaten_m')
    for (x, z) in ((-10.5, 10.5), (10.5, 10.5), (10.5, -10.5), (-10.5, -10.5)): box6(b, x - 0.6, x + 0.6, y - 2 * FH, y + 0.8 + 2.5, z - 0.6, z + 0.6, 'rebro_zlato')   # ъгловите обелиски на отстъпа
    yt = y + 0.8 + 2 * FH; mast(b, 0, yt, 0, 16, 0.8, 'zlaten_m')
    sign(b, 'nad_2', -9, 9, LOBH + 0.4, LOBH + 3.4, 18)
    return dict(rol='стъклена кула (злато) със стъпаловиден връх', floors=38, H=yt + 17, st='zlato')
def k_srebro(b, c, rs):   # 3. сребърна плоча с вдлъбнат гръбнак отпред (прорез) и наклонен покрив над техниката
    W, D, S = 46, 22, 6; hw, hd = W / 2, D / 2
    P = [(-hw, hd), (-S / 2, hd), (-S / 2, hd - 2.5), (S / 2, hd - 2.5), (S / 2, hd), (hw, hd), (hw, -hd), (-hw, -hd)]
    lobby(b, rect(W, D), 0, LOBH, 'lob_c', 'vhod')
    y = shaft(b, lambda _y: P, 0, 50, 'srebro')
    ring_band(b, P, y, y + 2 * FH, 'kr_bql'); yt = y + 2 * FH; cap(b, P, yt, 'pokriv'); ring_band(b, rect(W, D), yt, yt + 0.5, 'svet_bql', 0.15)
    box6(b, -hw + 4, hw - 4, yt, yt + 4, -hd + 3, hd - 4, 'srebro_tech' if False else 'metal', top='pokriv_t')
    for x in (-S / 2 + 0.3, S / 2 - 0.3): box6(b, x - 0.3, x + 0.3, LOBH, yt + 6, hd - 2.4, hd - 2.0, 'svet_bql')   # светещите ръбове на прореза
    avia(-hw + 4.5, yt + 4, -hd + 3.5); avia(hw - 4.5, yt + 4, -hd + 3.5)
    sign(b, 'nad_3', -10, 10, yt - 3.5, yt - 0.3, hd + 0.05)
    lod_shaft(c, rect(W, D), 0, yt, 'srebro', 'pokriv'); box6(c, -hw + 4, hw - 4, yt, yt + 4, -hd + 3, hd - 4, 'metal', top='pokriv_t')
    return dict(rol='стъклена плоча (сребро)', floors=52, H=yt + 6, st='srebro')
def k_violet(b, c, rs):   # 4. виолетов кристал: скосени ъгли, скосен стъклен връх (8 етажа наклон), светещи ръбове
    P = chamf(30, 30, 6); n = len(P)
    lobby(b, P, 0, LOBH, 'lob_a', 'vhod')
    y = shaft(b, lambda _y: P, 0, 44, 'violet'); H8 = 8 * FH
    zs = [p[1] for p in P]; z0, z1 = min(zs), max(zs)
    top = lambda p: y + H8 * (z1 - p[1]) / (z1 - z0)   # отпред — ниско, отзад — високо
    bays = nbays(P)
    for k in range(n):   # стените на скосения връх (трапци; v ∝ y → прозорците остават хоризонтални)
        k2 = (k + 1) % n; nb = bays[k]; j = 0
        while j < nb:
            cc = min(4, nb - j); p0, p1 = lerp(P[k], P[k2], j / nb), lerp(P[k], P[k2], (j + cc) / nb)
            t0, t1 = top(p0), top(p1)
            if t0 - y > 0.05 or t1 - y > 0.05:
                Fuv(b, [(p0[0], y, p0[1]), (p1[0], y, p1[1]), (p1[0], t1, p1[1]), (p0[0], t0, p0[1])], 'f_violet_' + 'ab'[(k + j) % 2], [(0, 0), (cc / 4, 0), (cc / 4, (t1 - y) / H8), (0, (t0 - y) / H8)])
            j += cc
    Fuv(b, [(x, top((x, z)), z) for x, z in P], 'kristal', [((x + 15) / 30, (z + 15) / 30) for x, z in P])   # стъкленият наклонен покрив
    for k in range(n):   # светещите ръбове по наклона
        a, q = P[k], P[(k + 1) % n]
        if abs(a[0] - q[0]) > 0.1 or True:
            ya, yq = top(a), top(q); m = 0.35
            Fuv(b, [(a[0], ya + 0.02, a[1]), (q[0], yq + 0.02, q[1]), (q[0], yq + m, q[1]), (a[0], ya + m, a[1])], 'svet_violet', [(0, 0), (1, 0), (1, 1), (0, 1)])
    for (x, z) in ((-15, 9), (15, 9), (-15, -9), (15, -9)): box6(b, x - 0.25, x + 0.25, LOBH, top((x, z)) + 0.3, z - 0.25, z + 0.25, 'svet_violet')   # ъглите на скосяването
    avia(-9, y + H8 + 0.4, -15); avia(9, y + H8 + 0.4, -15)
    sign(b, 'nad_4', -8, 8, LOBH + 0.4, LOBH + 3.4, 15)
    lod_shaft(c, P, 0, y, 'violet', None); Fuv(c, [(x, top((x, z)), z) for x, z in P], 'kristal', [((x + 15) / 30, (z + 15) / 30) for x, z in P])
    for k in range(n):
        a, q = P[k], P[(k + 1) % n]; F(c, [(a[0], y, a[1]), (q[0], y, q[1]), (q[0], top(q), q[1]), (a[0], top(a), a[1])], 'lod_violet', 0, 0.5, 0, 0.3)
    return dict(rol='стъклена кула (виолетово) със скосен връх', floors=52, H=y + H8 + 0.4, st='violet')
def k_toplo(b, c, rs):   # 5. топла (бронзова) кула — заоблени краища, бели хоризонтални ивици, отворена корона-рамка
    P = stadium(50, 24, 5)
    lobby(b, P, 0, LOBH, 'lob_d', 'vhod')
    y = shaft(b, lambda _y: P, 0, 50, 'toplo')
    ring_band(b, P, y, y + 2 * FH, 'kr_topl'); cap(b, P, y + 0.2, 'zelen')   # покривна тераса зад светещата рамка
    ring_band(b, P, y + 2 * FH, y + 2 * FH + 0.6, 'bql')
    avia(-22, y + 2 * FH + 0.6, 0); avia(22, y + 2 * FH + 0.6, 0)
    sign(b, 'nad_5', -10, 10, y - 4.2, y - 0.4, 12.05)
    lod_shaft(c, P, 0, y + 2 * FH, 'toplo', 'zelen')
    return dict(rol='стъклена кула (топло/бронз)', floors=52, H=y + 2 * FH + 0.6, st='toplo')
def k_shpil(b, c, rs):   # 6. стесняваща се кула с шпил (квадрат, завъртян с 45° → ромб отгоре), подиум с градина
    ring = lambda y: scale(chamf(30, 30, 3), 1 - 0.3 * max(0, (y - 2 * FH - LOBH)) / (34 * FH))
    podium(b, c, rect(44, 40), 3, 'lob_c', cl_up='led')
    y = shaft(b, ring, 1, 36, 'led', seg=4); P = ring(y)
    ring_band(b, P, y, y + FH, 'kr_bql'); cap(b, P, y + FH, 'pokriv')
    yt = y + FH; b.cyl(0, yt, 0, 4.0, 0.25, 48, 8, 'shpil'); avia(0, yt + 48, 0, 0.4)
    for k in range(4): a = k * math.pi / 2 + math.pi / 4; box6(b, 7 * math.cos(a) - 0.4, 7 * math.cos(a) + 0.4, yt, yt + 6, 7 * math.sin(a) - 0.4, 7 * math.sin(a) + 0.4, 'svet_bql')
    sign(b, 'nad_6', -9, 9, LOBH + 3 * FH + 0.5, LOBH + 3 * FH + 4, 20.05)
    lod_shaft(c, P, LOBH + FH, yt, 'led', 'pokriv', ring=ring); c.cyl(0, yt, 0, 4.0, 0.25, 48, 4, 'shpil')
    return dict(rol='кула с шпил', floors=39, H=yt + 49, st='led')
def k_dvoini(b, c, rs):   # 7. двойни кули на общ подиум, небесен мост на 40-ия етаж
    P0 = chamf(22, 22, 2)
    podium(b, c, rect(58, 30), 5, 'lob_b', cl_up='dvoini')
    for sx in (-1, 1):
        P = [(x + sx * 18, z) for x, z in P0]
        y = shaft(b, lambda _y, P=P: P, 3, 50, 'dvoini', hseed=sx)
        ring_band(b, P, y, y + FH, 'kr_bql'); cap(b, P, y + FH, 'pokriv'); roof_stuff(b, rs, y + FH, 6, 6, 0) ; mast(b, sx * 18 + 4, y + FH, -4, 18)
        box6(b, sx * 18 - 5, sx * 18 + 5, y + FH, y + FH + 3, -5, 5, 'metal', top='klima')
        lod_shaft(c, P, LOBH + 3 * FH, y + FH, 'dvoini', 'pokriv')
    ym = LOBH + 38 * FH; box6(b, -7, 7, ym, ym + 2 * FH, -4, 4, 'most', top='metal', bottom=True); box6(c, -7, 7, ym, ym + 2 * FH, -4, 4, 'most', top='metal')
    sign(b, 'nad_7', -9, 9, LOBH + 5 * FH - 3.6, LOBH + 5 * FH - 0.4, 15.05)
    return dict(rol='двойни кули', floors=52, H=y + FH + 19, st='dvoini')
def k_stapala(b, c, rs):   # 8. свръхвисока стъпаловидна кула (4 отстъпа, ребра по ъглите), светеща корона, шпил — ~350 м
    tiers = [(42, 42, 7, 0, 36), (35, 35, 6, 36, 58), (28, 28, 5, 58, 74), (21, 21, 4, 74, 82)]
    lobby(b, chamf(42, 42, 7), 0, LOBH, 'lob_b', 'vhod'); yb = 0
    for i, (w, d, ch, f0, f1) in enumerate(tiers):
        P = chamf(w, d, ch); y = shaft(b, lambda _y, P=P: P, f0, f1, 'kamak')
        ring_band(b, P, y, y + 1.2, 'rebro_kamak', 0.2); cap(b, P, y + 1.2, 'pokriv_t' if i < 3 else 'pokriv')
        for k in range(0, 8, 2):   # ребрата по скосените ъгли: от отстъпа до отстъпа
            a, q = P[(k + 7) % 8], P[k]; mx, mz = (a[0] + q[0]) / 2, (a[1] + q[1]) / 2
            box6(b, mx - 0.7, mx + 0.7, (LOBH + f0 * FH) if i else 0, y + 2.5, mz - 0.7, mz + 0.7, 'rebro_kamak')
        lod_shaft(c, P, yb, y + 1.2, 'kamak', 'pokriv_t'); yb = y + 1.2
    K = chamf(14, 14, 3); ring_band(b, K, yb, yb + 3 * FH, 'kr_zlato'); cap(b, K, yb + 3 * FH, 'zlaten_m'); lod_shaft(c, K, yb, yb + 3 * FH, 'kamak', 'zlaten_m')
    yt = yb + 3 * FH; b.cyl(0, yt, 0, 2.2, 0.2, 26, 8, 'shpil'); avia(0, yt + 26, 0, 0.4); c.cyl(0, yt, 0, 2.2, 0.2, 26, 4, 'shpil')
    sign(b, 'nad_8', -10, 10, LOBH + 0.5, LOBH + 3.5, 21.05)
    return dict(rol='стъпаловидна свръхвисока кула (корона + шпил)', floors=84, H=yt + 27, st='kamak')
def k_usukana(b, c, rs):   # 9. усукана кула (90° по височината, сегмент на 2 етажа), диагрид, светещ пръстен
    N = 56; P0 = chamf(38, 24, 6)
    tw = lambda y: max(0.0, min(1.0, (y - LOBH) / (N * FH)))
    ring = lambda y: scale(rot(P0, math.radians(105) * tw(y)), 1 - 0.12 * tw(y))
    lobby(b, P0, 0, LOBH, 'lob_c', 'vhod')
    y = shaft(b, ring, 0, N, 'diagrid', seg=2); P = ring(y)
    ring_band(b, P, y, y + FH, 'kr_sin'); ring_band(b, P, y + FH, y + FH + 0.5, 'svet_sin', 0.15); cap(b, P, y + FH, 'heli')
    for q in P[::4]: avia(q[0] * 0.9, y + FH + 0.5, q[1] * 0.9)
    sign(b, 'nad_9', -8, 8, LOBH + 0.4, LOBH + 3.4, 12.05)
    lod_shaft(c, P0, 0, LOBH, 'diagrid', None)
    for s in range(7):   # LOD1 — 7 сегмента по 8 етажа (силуетът остава усукан)
        ya, yb = LOBH + s * 8 * FH, LOBH + (s + 1) * 8 * FH; band(c, ring(ya), ring(yb), ya, yb, ['lod_diagrid'], 24, 0, 1 / 3, nbays(P0), 8)
    cap(c, P, y + FH, 'heli'); ring_band(c, P, y, y + FH, 'kr_sin')
    return dict(rol='усукана/закръглена кула', floors=58, H=y + FH + 0.5, st='diagrid')
def k_korona(b, c, rs):   # 10. кръгла кула (16-ъгълник) с отстъп и светеща стъклена корона — ~320 м
    P1, P2, K = circ(20, 16), circ(16.5, 16), circ(12, 16)
    lobby(b, P1, 0, LOBH, 'lob_a', 'vhod')
    y = shaft(b, lambda _y: P1, 0, 60, 'korona')
    for f in (20, 40): yy = LOBH + f * FH; ring_band(b, P1, yy - 0.5, yy + 0.5, 'bql', 0.35); ring_band(b, P1, yy - 0.12, yy + 0.12, 'svet_zelen', 0.4)
    ring_band(b, P1, y, y + 1.0, 'bql', 0.2); cap(b, P1, y + 1.0, 'pokriv_t'); lod_shaft(c, P1, 0, y + 1.0, 'korona', 'pokriv_t')
    y2 = shaft(b, lambda _y: P2, 60, 76, 'korona'); ring_band(b, P2, y2, y2 + 1.0, 'bql', 0.2); cap(b, P2, y2 + 1.0, 'pokriv_t'); lod_shaft(c, P2, y + 1.0, y2 + 1.0, 'korona', 'pokriv_t')
    yk = y2 + 1.0; ring_band(b, K, yk, yk + 4 * FH, 'kr_zelen'); cap(b, K, yk + 4 * FH, 'heli'); ring_band(b, K, yk + 4 * FH, yk + 4 * FH + 0.6, 'svet_zelen', 0.15)
    lod_shaft(c, K, yk, yk + 4 * FH, 'korona', 'heli')
    avia(0, yk + 4 * FH + 0.6, 11.5); avia(0, yk + 4 * FH + 0.6, -11.5); mast(b, 6, yk + 4 * FH, -6, 12)
    sign(b, 'nad_10', -8, 8, LOBH + 0.4, LOBH + 3.4, 20.1)
    return dict(rol='кръгла кула със светеща корона', floors=82, H=yk + 4 * FH + 0.6, st='korona')
def k_jilishte(b, c, rs):   # 11. жилищна кула с балкони (обиколни плочи + стъклен парапет на всеки етаж), покривна градина
    W, D, N = 32, 24, 42; P = rect(W, D); hw, hd = W / 2, D / 2
    lobby(b, P, 0, LOBH, 'lob_b', 'vhod')
    y = shaft(b, lambda _y: P, 0, N, 'jil')
    for f in range(N):   # балконите: плоча 1,6 м (отгоре + челото) и стъклен парапет 1,1 м; на всеки втори етаж — по-къси отстрани (раздвижване)
        yy = LOBH + f * FH; e = 1.6; sx = 0.0 if f % 2 else 4.0
        O = [(-hw - e, hd + e), (hw + e, hd + e), (hw + e, -hd - e), (-hw - e, -hd - e)]
        for k in range(4):
            a, q, ia, iq = O[k], O[(k + 1) % 4], P[k], P[(k + 1) % 4]
            F(b, [(ia[0], yy + 0.25, ia[1]), (iq[0], yy + 0.25, iq[1]), (q[0], yy + 0.25, q[1]), (a[0], yy + 0.25, a[1])][::-1], 'balkon')
            F(b, [(a[0], yy, a[1]), (q[0], yy, q[1]), (q[0], yy + 1.35, q[1]), (a[0], yy + 1.35, a[1])], 'parapet', 0, min(1, elen(a, q) / 8))
    ring_band(b, P, y, y + 1.4, 'beton'); cap(b, P, y + 0.2, 'zelen')
    box6(b, -6, 6, y, y + 2 * FH, -hd + 2, -hd + 9, 'f_jil_a', top='pokriv')   # покривната надстройка (асансьори)
    avia(-5.5, y + 2 * FH, -hd + 2.5); avia(5.5, y + 2 * FH, -hd + 8.5)
    for (x, z) in ((-10, 4), (8, 3), (-3, 6)): box6(b, x - 1.2, x + 1.2, y + 0.2, y + 2.2, z - 1.2, z + 1.2, 'zelen')   # саксии/дръвчета
    sign(b, 'nad_11', -10, 10, LOBH - 0.2, LOBH + 3.0 - 1.4, hd + 1.7) if False else sign(b, 'nad_11', -10, 10, y - 3.3 + 1.4, y + 1.4, hd + 0.05)
    O1 = rect(W + 2.4, D + 2.4); lod_shaft(c, O1, 0, y, 'jil', 'zelen'); box6(c, -6, 6, y, y + 2 * FH, -hd + 2, -hd + 9, 'f_jil_a', top='pokriv')
    return dict(rol='жилищна кула с балкони', floors=44, H=y + 2 * FH, st='jil', w_extra=3.2)
def k_rebra(b, c, rs):   # 12. офис кула с вертикални ребра (перки по всяка ос), тъмно стъкло, ребрата излизат над покрива като корона
    W, D, N = 36, 30, 32; P = rect(W, D); hw, hd = W / 2, D / 2
    lobby(b, P, 0, LOBH, 'lob_a', 'vhod')
    y = shaft(b, lambda _y: P, 0, N, 'tamen'); cap(b, P, y, 'pokriv_t'); roof_stuff(b, rs, y, hw, hd, 4)
    ring_band(b, P, y, y + 1.0, 'tamen')
    nb = nbays(P)
    for k in range(4):   # перките: по една на ос (без ъглите), дълбочина 0,9 м; всяка трета — по-висока (короната), с лента светлина отгоре
        a, q = P[k], P[(k + 1) % 4]; L_ = elen(a, q); dx, dz = (q[0] - a[0]) / L_, (q[1] - a[1]) / L_; nx, nz = -dz, dx
        for j in range(1, nb[k]):
            px, pz = a[0] + dx * L_ * j / nb[k], a[1] + dz * L_ * j / nb[k]; tall = (j % 3 == 0); yt = y + (8.0 if tall else 1.5)
            x0, x1 = sorted((px - dx * 0.25, px + dx * 0.25 + nx * 0.9)); z0, z1 = sorted((pz - dz * 0.25, pz + dz * 0.25 + nz * 0.9))
            x0, x1 = min(px - abs(dx) * 0.25, px + nx * 0.9 - abs(dx) * 0.25), max(px + abs(dx) * 0.25, px + nx * 0.9 + abs(dx) * 0.25)
            z0, z1 = min(pz - abs(dz) * 0.25, pz + nz * 0.9 - abs(dz) * 0.25), max(pz + abs(dz) * 0.25, pz + nz * 0.9 + abs(dz) * 0.25)
            box6(b, x0, x1, LOBH, yt, z0, z1, 'rebro_bql', top='svet_bql' if tall else 'bql')
            if tall: box6(c, x0, x1, y, yt, z0, z1, 'rebro_bql', top='svet_bql')
    avia(-hw, y + 8.0, hd + 0.5); avia(hw, y + 8.0, -hd - 0.5)
    sign(b, 'nad_12', -9, 9, LOBH + 0.3, LOBH + 3.3, hd + 1.0)
    lod_shaft(c, scale(P, 1.02), 0, y, 'tamen', 'pokriv_t')
    return dict(rol='офис кула с вертикални ребра', floors=34, H=y + 8.0, st='tamen')

KULI = {'neb_sin': k_sin, 'neb_zlato': k_zlato, 'neb_srebro': k_srebro, 'neb_violet': k_violet, 'neb_toplo': k_toplo, 'neb_shpil': k_shpil,
        'neb_dvoini': k_dvoini, 'neb_stapala': k_stapala, 'neb_usukana': k_usukana, 'neb_korona': k_korona, 'neb_jilishte': k_jilishte, 'neb_rebra': k_rebra}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
def normals_check(o):   # нормали навън (стените): обърната = лъчът НАВЪН удря гръб (влиза в обем) И лъчът НАВЪТРЕ излиза/удря лице; иначе (пояси, парапети, ребра пред стена) — наред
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
names = list(KULI) if JOBS == 'all' else JOBS.split(',')
for name in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A); bpy.data.materials['atlas'].name = 'nash_neboster'
    rs = random.Random(zlib.crc32(name.encode()) + SEED)
    b, c = L(), L(); AV.clear(); meta = KULI[name](b, c, rs)
    o0 = b.obj('LOD0'); o1 = c.obj('LOD1'); av = avia_objs()
    for o in (o0, o1, *av):
        while len(o.data.materials) > 1: o.data.materials.pop()
    xs = [v.co.x for v in o0.data.vertices]; ys = [v.co.y for v in o0.data.vertices]; zs = [v.co.z for v in o0.data.vertices]
    m = dict(name=name, rol=meta['rol'], w=round(max(xs) - min(xs), 1), d=round(max(ys) - min(ys), 1), h=round(max(zs), 1), floors=meta['floors'],
             tris=tris(o0), lod1=tris(o1), avia=len(av), oblik=meta['st'], obratni_pct=normals_check(o0))
    export([o0, *av], os.path.join(OUT, name + '.glb')); export([o1, *av], os.path.join(OUT, name + '_lod1.glb'))
    info.append(m); print('OK', json.dumps(m, ensure_ascii=False))
p = os.path.join(OUT, 'neboster.json')
if JOBS != 'all' and os.path.exists(p):
    old = {x['name']: x for x in json.load(open(p))}; old.update({x['name']: x for x in info}); info = [old[k] for k in KULI if k in old]
json.dump(info, open(p, 'w'), ensure_ascii=False, indent=1)
