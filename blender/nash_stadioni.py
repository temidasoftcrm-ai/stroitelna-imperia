# НАШИТЕ СТАДИОНИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — 3 модела по размер:
#   stadion_malak  — градски стадион „Искра“ (~6 500 места): лекоатлетическа писта, открити трибуни (главна + срещуположна), клубна
#                    сграда, 4 ниски мачти с прожектори, табло на стълбове;
#   stadion_sreden — национален стадион „Сокол“ (~30 000): 4 отделни покрити трибуни (конзолни покриви с ферми), 4 решетъчни мачти;
#   stadion_golyam — „Дъбрава Арена“ (~70 000): купа (заоблен правоъгълник) на 2 нива, VIP ложи, пръстеновиден покрив с радиални ферми,
#                    прожекторна лента под ръба на покрива, 2 екрана, LED лента по фасадата, 8 входа, площад.
# Заменят само РОДОВОТО ползване на свалените (stadium/stadium „Екана“ — обикновеният национален стадион на търговете и спортният парцел;
# stadium2/sf-alwakrah — общият стадион на световното за домакините без свой); забележителностите (Камп Ноу, Олимпийският в Берлин,
# Бернабеу, Стад дьо Франс, Маракана, Бомбонера, Ацтека) НЕ се заменят — решението е на потребителя.
# Както nash_obshtestveni.py: параметри + сийд, един атлас (nash_atlas_stadioni.py) → един материал „nash_stadioni“; детайлите (маркировка,
# редовете седалки, клубните надписи от седалки, рекламите, таблото, фермите) — в атласа. Нощ: нощната карта RGBA (alpha = група за гасене).
# Прожекторите — отделни обекти prozhektor_* (емисия от клетката „prozhektor“; играта може да ги пали/гаси отделно).
# Координати като в three (Y нагоре, дългата ос на игрището по X, главната трибуна/надписите към −Z); износ export_yup.
# Основата — в (0,0,0), центърът на габарита. 1 единица = 1 м.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_stadioni -- blender -b --factory-startup --python nash_stadioni.py -- \
#       --atlas out/stadioni/atlas_stadioni.json --out out/stadioni/raw [--jobs all|име,име…] [--json stadioni.json]
#   (целият ред: ./nash_stadioni.sh — атлас → Blender → meshopt → webp → assets/nashi/stadioni)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/stadioni/atlas_stadioni.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/stadioni/raw')); os.makedirs(OUT, exist_ok=True)
SZ = A['size']; R = A['rects']

# ================================================================== мрежа с UV в атласа (както в nash_obshtestveni.py)
def uvr(cell, u0=0, u1=1, v0=0, v1=1):
    x, y, w, h = R[cell]; e = 0.5
    return ((x + e + (w - 2 * e) * u0) / SZ, (x + e + (w - 2 * e) * u1) / SZ, 1 - (y + h - e - (h - 2 * e) * v0) / SZ, 1 - (y + h - e - (h - 2 * e) * v1) / SZ)
def T(p): return Vector((p[0], -p[2], p[1]))   # three → Blender
def newell(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)]); n.x += (a.y - b.y) * (a.z + b.z); n.y += (a.z - b.z) * (a.x + b.x); n.z += (a.x - b.x) * (a.y + b.y)
    return n
class M:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def face(s, pts, uvs, out):   # лицето се обръща само → нормалите винаги навън
        if newell(pts).dot(Vector(out)) < 0: pts, uvs = pts[::-1], uvs[::-1]
        f = s.bm.faces.new([s.bm.verts.new(T(p)) for p in pts])
        for lp, uv in zip(f.loops, uvs): lp[s.uv].uv = uv
    def quad(s, pts, cell, out, u0=0, u1=1, v0=0, v1=1):
        U0, U1, V0, V1 = uvr(cell, u0, u1, v0, v1); s.face(pts, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], out)
    def planar(s, pts, cell, out):
        n = Vector(out).normalized()
        if abs(n.y) > 0.9: U, V = Vector((1, 0, 0)), Vector((0, 0, -1 if n.y > 0 else 1))
        else: U = Vector((0, 1, 0)).cross(n).normalized(); V = n.cross(U).normalized()
        cs = [(Vector(p).dot(U), Vector(p).dot(V)) for p in pts]; mu, mv = min(c[0] for c in cs), min(c[1] for c in cs)
        eu, ev = max(1e-6, max(c[0] for c in cs) - mu), max(1e-6, max(c[1] for c in cs) - mv)
        U0, U1, V0, V1 = uvr(cell)
        s.face(pts, [(U0 + (U1 - U0) * (c[0] - mu) / eu, V0 + (V1 - V0) * (c[1] - mv) / ev) for c in cs], out)
    def obj(s, name, mat):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def V2(a, b): return (a[0] - b[0], a[1] - b[1])
def L2(a): return math.hypot(a[0], a[1])
def nrm(a): l = L2(a) or 1; return (a[0] / l, a[1] / l)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def mv(p, n, d): return (p[0] + n[0] * d, p[1] + n[1] * d)
def textorder(A_, B_, n):   # надписът се чете отляво надясно за зрителя пред лицето (n — хоризонталната нормала към зрителя)
    return (B_[0] - A_[0]) * n[1] - (B_[1] - A_[1]) * n[0] >= 0
def tq(m, A_, B_, y0, y1, cell, n, u=(0, 1), v=(0, 1)):   # вертикален четириъгълник между точките A, B (x, z) на земята
    if not textorder(A_, B_, n): A_, B_ = B_, A_
    m.quad([(A_[0], y0, A_[1]), (B_[0], y0, B_[1]), (B_[0], y1, B_[1]), (A_[0], y1, A_[1])], cell, (n[0], 0, n[1]), u[0], u[1], v[0], v[1])
def sq(m, A_, B_, ya, A2, B2, yb, cell, n, u=(0, 1), v=(0, 1), down=False):   # наклонен: предният ръб A–B (ya), задният A2–B2 (yb); n — към зрителя
    if not textorder(A_, B_, n): A_, B_, A2, B2 = B_, A_, B2, A2
    m.quad([(A_[0], ya, A_[1]), (B_[0], ya, B_[1]), (B2[0], yb, B2[1]), (A2[0], yb, A2[1])], cell, (n[0] * 0.4, -1 if down else 1, n[1] * 0.4), u[0], u[1], v[0], v[1])
def hq(m, pts, y, cell, down=False, u=(0, 1), v=(0, 1)):   # хоризонтален (pts — 4 точки x, z)
    m.quad([(p[0], y, p[1]) for p in pts], cell, (0, -1 if down else 1, 0), u[0], u[1], v[0], v[1])
def tiles(m, x0, x1, z0, z1, y, cell, step):
    nx, nz = max(1, round((x1 - x0) / step)), max(1, round((z1 - z0) / step))
    for i in range(nx):
        for j in range(nz):
            a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx; b0, b1 = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            hq(m, [(a0, b1), (a1, b1), (a1, b0), (a0, b0)], y, cell)
def obox(m, c, f, w, h, dep, front, other, skip=''):   # ориентирана кутия: лицето (front) към f, надписът — изправен
    c = Vector(c); f = Vector(f).normalized(); up = Vector((0, 1, 0))
    r = up.cross(f).normalized(); u = f.cross(r).normalized()
    def P(a, b, e): return tuple(c + r * (a * w / 2) + u * (b * h / 2) + f * (e * dep / 2))
    m.quad([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], front, tuple(f))
    if 'b' not in skip: m.quad([P(1, -1, -1), P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1)], other, tuple(-f))
    m.quad([P(1, -1, 1), P(1, -1, -1), P(1, 1, -1), P(1, 1, 1)], other, tuple(r)); m.quad([P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, -1)], other, tuple(-r))
    m.quad([P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1), P(-1, 1, -1)], other, tuple(u))
    if 'd' not in skip: m.quad([P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)], other, tuple(-u))
def box(m, x0, x1, y0, y1, z0, z1, cell, top=None, skip='ny'):
    P = {'pz': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), 'nz': ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1)),
         'px': ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0)), 'nx': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
         'py': ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0)), 'ny': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0))}
    for k, (pts, out) in P.items():
        if k not in skip: m.quad(pts, (top or cell) if k == 'py' else cell, out)

CELLM = {'sed': 20.0, 'sed_n': 30.0, 'reklami': 40.0, 'fasada_beton': 20.0, 'fasada_rebra': 20.0, 'fasada_led': 24.0, 'fasada_parter': 20.0, 'krov_membrana': 20.0,
         'krov_dolu': 20.0, 'krov_lamarina': 12.0, 'ferma': 12.0, 'plochki': 16.0, 'beton': 8.0}
def cellm(c):
    if c.startswith('sed_'): return CELLM['sed_n'] if c.endswith('_n') else CELLM['sed']
    return CELLM.get(c, 12.0)
def runs_u(lens, cells):   # u по ред сегменти с една клетка: повтаря клетката през cellm метра; надписите (_n) — точно веднъж на серия
    out = [None] * len(lens); i = 0
    while i < len(lens):
        j = i
        while j + 1 < len(lens) and cells[j + 1] == cells[i]: j += 1
        Ltot = sum(lens[i:j + 1]); rep = 1 if cells[i].endswith('_n') or cells[i] in ('vhod', 'tablo') else max(1, round(Ltot / cellm(cells[i]))); acc = 0.0
        for k in range(i, j + 1):
            u0, u1 = acc / Ltot * rep, (acc + lens[k]) / Ltot * rep; f0 = math.floor(u0 + 1e-6)
            out[k] = (u0 - f0, min(1.0, u1 - f0)); acc += lens[k]
        i = j + 1
    return out

class St:   # един стадион: LOD0 (m) + LOD1 (l), прожекторите (отделни обекти), места
    def __init__(s, name, seed):
        s.name, s.seed = name, seed; s.rng = random.Random(seed * 7919 + 17); s.m, s.l = M(), M(); s.proz = []; s.mesta = 0.0
    def seats(s, depth, length, lo):
        if not lo: s.mesta += (length / 0.5) * (depth / 0.8)
    def head(s, pos, target, w, h, lo):   # прожекторът на мачта: панел, обърнат към центъра на терена (наклонен надолу)
        if lo: return
        p = M(); f = (Vector(target) - Vector(pos)).normalized(); obox(p, pos, f, w, h, 0.9, 'prozhektor', 'metal_tamen'); s.proz.append(p)
    def mast(s, m, x, z, h, b0, b1, lo, target, hw, hh):   # решетъчна мачта (пресечена пирамида) + глава с прожектори
        ns = 1 if lo else 4
        for k in range(ns):
            y0, y1 = h * k / ns, h * (k + 1) / ns; r0, r1 = (b0 + (b1 - b0) * k / ns) / 2, (b0 + (b1 - b0) * (k + 1) / ns) / 2
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                tx, tz = -dz, dx
                P = [(x + dx * r0 - tx * r0, y0, z + dz * r0 - tz * r0), (x + dx * r0 + tx * r0, y0, z + dz * r0 + tz * r0), (x + dx * r1 + tx * r1, y1, z + dz * r1 + tz * r1), (x + dx * r1 - tx * r1, y1, z + dz * r1 - tz * r1)]
                m.quad(P, 'machta', (dx, 0, dz))
        if not lo:   # площадка под главата
            box(m, x - b1, x + b1, h - 0.3, h, z - b1, z + b1, 'metal_tamen', skip='')
        d = nrm(V2((target[0], target[2]), (x, z))); s.head((x + d[0] * 1.2, h + hh / 2 + 0.4, z + d[1] * 1.2), target, hw, hh, lo)
    def done(s, meta):
        mat = bpy.data.materials.get('nash_stadioni') or bpy.data.materials.new('nash_stadioni')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat); pr = [p.obj(f'prozhektor_{k}', mat) for k, p in enumerate(s.proz)]
        vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        for o in [o0, o1] + pr: o.data.transform(Matrix.Translation((-cx_, -cy_, -mz)))
        vs = [v.co for v in o0.data.vertices] + [v.co for o in pr for v in o.data.vertices]
        meta.update(name=s.name, seed=s.seed, mesta=int(round(s.mesta, -2)), w=round(max(v.x for v in vs) - min(v.x for v in vs), 2),
                    d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2), prozhektori=len(pr))
        return o0, o1, pr, meta

# ================================================================== права трибуна (малкия и средния)
def stand(s, m, lo, F0, F1, n, depth, y0, y1, cells, roof=None, back='fasada_beton', vhod=(), podium='reklami', sides=True, sign=None):
    # F0–F1 — предният ръб (на земята); n — хоризонталната посока към терена; cells — клетките на сегментите седалки (по ред F0→F1)
    # roof = (дълбочина на покрива от гърба, височина отзад, височина отпред) или None
    L = L2(V2(F1, F0)); nb = (-n[0], -n[1]); B0, B1 = mv(F0, nb, depth), mv(F1, nb, depth)
    ns = len(cells); seg = [L / ns] * ns; uu = runs_u(seg, cells)
    for k in range(ns):
        a, b = lerp(F0, F1, k / ns), lerp(F0, F1, (k + 1) / ns)
        sq(m, a, b, y0, mv(a, nb, depth), mv(b, nb, depth), y1, cells[k], n, u=uu[k], v=(0, min(1, depth / 25.6)))
    s.seats(depth, L, lo)
    if podium and not lo:
        nr = max(1, round(L / 40))
        for k in range(nr): tq(m, lerp(F0, F1, k / nr), lerp(F0, F1, (k + 1) / nr), 0, y0, podium, n)
    elif podium: tq(m, F0, F1, 0, y0, 'beton', n)
    ytop = roof[1] if roof else y1 + 1.2
    if not roof: sq(m, B0, B1, y1, mv(B0, nb, 1.0), mv(B1, nb, 1.0), y1, 'beton', n)   # пътека горе
    Bo0, Bo1 = (mv(B0, nb, 1.0), mv(B1, nb, 1.0)) if not roof else (B0, B1)
    if sides:   # страничните стени
        t = nrm(V2(F1, F0))
        for P0, Pb, sg in ((F0, Bo0, -1), (F1, Bo1, 1)):
            m.planar([(P0[0], 0, P0[1]), (P0[0], y0, P0[1]), (Pb[0], ytop, Pb[1]), (Pb[0], 0, Pb[1])], 'beton', (t[0] * sg, 0, t[1] * sg))
    nbk = max(1, round(L / (40 if lo else 20)))   # гърбът: партер (входове) + фасада
    for k in range(nbk):
        a, b = lerp(Bo0, Bo1, k / nbk), lerp(Bo0, Bo1, (k + 1) / nbk)
        if lo: tq(m, a, b, 0, ytop, back, nb); continue
        tq(m, a, b, 0, 4.5, 'vhod' if k in vhod else 'beton_tamen', nb); tq(m, a, b, 4.5, ytop, back, nb, v=(0, min(1, (ytop - 4.5) / 10)))
    if roof:
        rd, yb, yf = roof; RF0, RF1 = mv(B0, n, rd), mv(B1, n, rd); th = 1.2; nr = max(1, round(L / (40 if lo else 20)))
        for k in range(nr):
            a, b = lerp(RF0, RF1, k / nr), lerp(RF0, RF1, (k + 1) / nr); a2, b2 = lerp(B0, B1, k / nr), lerp(B0, B1, (k + 1) / nr)
            sq(m, a, b, yf + th, a2, b2, yb + th, 'krov_lamarina', n, v=(0, 1))
            if not lo:
                sq(m, a, b, yf, a2, b2, yb, 'krov_dolu', n, down=True, v=(0, min(1, rd / 20)))
                tq(m, a, b, yf, yf + th, sign if (sign and k == nr // 2) else 'metal_svetal', n)
        if lo: tq(m, RF0, RF1, yf, yf + th, 'metal_svetal', n)
        if not lo:   # фермите: надлъжна по предния ръб + напречни на всеки сегмент
            fh = 3.0; FT0, FT1 = mv(RF0, nb, 0.6), mv(RF1, nb, 0.6)
            nf = max(1, round(L / 12))
            for k in range(nf):
                a, b = lerp(RF0, RF1, k / nf), lerp(RF0, RF1, (k + 1) / nf); a2, b2 = lerp(FT0, FT1, k / nf), lerp(FT0, FT1, (k + 1) / nf)
                tq(m, a, b, yf + th, yf + th + fh, 'ferma', n); tq(m, a2, b2, yf + th, yf + th + fh, 'ferma', nb)
            hq(m, [RF0, RF1, FT1, FT0], yf + th + fh, 'bql')
            t = nrm(V2(F1, F0))
            for k in range(nr + 1):
                c0, c1 = lerp(RF0, RF1, k / nr), lerp(B0, B1, k / nr); c0 = mv(c0, t, -0.4 if k == nr else (0.4 if k == 0 else 0)); c1 = mv(c1, t, -0.4 if k == nr else (0.4 if k == 0 else 0))
                for sg in (-1, 1):
                    p0, p1 = mv(c0, t, 0.4 * sg), mv(c1, t, 0.4 * sg)
                    m.quad([(p0[0], yf + th, p0[1]), (p1[0], yb + th, p1[1]), (p1[0], yb + th + 2.0, p1[1]), (p0[0], yf + th + fh, p0[1])], 'ferma', (t[0] * sg, 0, t[1] * sg))
                q0, q1, q2, q3 = mv(c0, t, -0.4), mv(c0, t, 0.4), mv(c1, t, 0.4), mv(c1, t, -0.4)
                m.quad([(q0[0], yf + th + fh, q0[1]), (q1[0], yf + th + fh, q1[1]), (q2[0], yb + th + 2.0, q2[1]), (q3[0], yb + th + 2.0, q3[1])], 'bql', (0, 1, 0))
    return B0, B1

# ================================================================== 1) малък — градски стадион „Искра“ (писта, открити трибуни)
def stadion_malak(lo, s):
    m = s.l if lo else s.m
    hq(m, [(-104, 76), (104, 76), (104, -86), (-104, -86)], 0, 'trava')                        # тревата около
    hq(m, [(-91.5, 48.8), (91.5, 48.8), (91.5, -48.8), (-91.5, -48.8)], 0.05, 'igrishte_pista')   # терен + писта 400 м
    # главната трибуна (север, −Z): 120 м, 17 реда, надписът „ИСКРА“ от седалките в средата
    cells = ['sed_iskra'] * 2 + ['sed_iskra_n'] + ['sed_iskra'] * 2 if not lo else ['sed_iskra'] * 3
    stand(s, m, lo, (-60, -50), (60, -50), (0, 1), 14.0, 1.2, 8.6, cells, vhod=(0, 5), podium='reklami' if not lo else 'beton')
    if not lo:   # табела над последния ред (към терена) и навес над средата
        tq(m, (-16, -65.2), (16, -65.2), 9.8, 12.2, 'n_iskra', (0, 1))
        box(m, -16.2, 16.2, 8.6, 12.4, -65.6, -65.2, 'beton_tamen', skip='nypz')
    # клубната сграда зад главната трибуна (съблекални, офиси) + площад отпред
    box(m, -22, 22, 0, 7.8, -76, -65, 'klub', top='beton_tamen', skip='nypz')   # гърбът ѝ е стената на трибуната
    if not lo:
        tq(m, (-9, -76.1), (9, -76.1), 5.6, 7.4, 'n_iskra', (0, -1))
        tiles(m, -30, 30, -86, -76, 0.03, 'plochki', 16)
    # срещуположната трибуна (юг, +Z): 100 м, 12 реда; краищата — гостите (бяло-сини)
    cells = ['sed_gosti'] + ['sed_iskra'] * 3 + ['sed_gosti'] if not lo else ['sed_iskra'] * 2
    stand(s, m, lo, (50, 50), (-50, 50), (0, -1), 9.6, 1.0, 5.8, cells, vhod=(1, 3), podium='beton')
    # табло на стълбове зад източния завой (към терена)
    if not lo:
        for z in (-5.5, 5.5): box(m, 96.5, 97.3, 0, 4.0, z - 0.4, z + 0.4, 'metal_tamen')
    obox(m, (96.9, 7.2, 0), (-1, 0, 0), 14, 6.4, 1.0, 'tablo', 'metal_tamen', skip='' if not lo else 'bd')
    # 4 ниски мачти (32 м) в ъглите
    for sx in (-1, 1):
        for sz in (-1, 1): s.mast(m, sx * 86, sz * 58, 30.0, 1.8, 0.9, lo, (sx * 30, 0, sz * 12), 8.0, 4.0)
    return dict(rol='малък градски стадион (открити трибуни, писта)', zamenya=[])

# ================================================================== 2) среден — национален стадион „Сокол“ (покрити трибуни, мачти)
def stadion_sreden(lo, s):
    m = s.l if lo else s.m
    hq(m, [(-91, 75), (91, 75), (91, -75), (-91, -75)], 0, 'beton')                                    # подът между трибуните
    hq(m, [(-56.5, 37.65), (56.5, 37.65), (56.5, -37.65), (-56.5, -37.65)], 0.05, 'igrishte')          # терен + 4 м
    if not lo:   # площадът около (8 м)
        tiles(m, -99, 99, -83, -75, 0.02, 'plochki', 16); tiles(m, -99, 99, 75, 83, 0.02, 'plochki', 16)
        tiles(m, -99, -91, -75, 75, 0.02, 'plochki', 16); tiles(m, 91, 99, -75, 75, 0.02, 'plochki', 16)
    RF = lambda d: (d * 0.86, 25.0, 21.5)
    # северната (−Z, главна, към камерата отгоре): 116 м, 42 реда; надпис „СОКОЛ“ в средата; на покрива — името на стадиона
    cells = ['sed_sokol'] * 2 + ['sed_sokol_n'] + ['sed_sokol'] * 2 if not lo else ['sed_sokol'] * 3
    stand(s, m, lo, (-58, -40), (58, -40), (0, 1), 34.0, 1.6, 20.0, cells, roof=RF(34.0), vhod=(1, 4), sign='n_sokol')
    # южната (+Z): VIP в средата (бяло-сини)
    cells = ['sed_sokol'] * 2 + ['sed_gosti_n'] + ['sed_sokol'] * 2 if not lo else ['sed_sokol'] * 3
    stand(s, m, lo, (58, 40), (-58, 40), (0, -1), 34.0, 1.6, 20.0, cells, roof=RF(34.0), vhod=(1, 4))
    # западната (−X): домакините; източната (+X): гостите (жълто)
    stand(s, m, lo, (-60, 36), (-60, -36), (1, 0), 30.0, 1.6, 18.0, ['sed_sokol'] * (4 if not lo else 2), roof=RF(30.0), vhod=(1,))
    stand(s, m, lo, (60, -36), (60, 36), (-1, 0), 30.0, 1.6, 18.0, ['sed_zhalt'] * (4 if not lo else 2), roof=RF(30.0), vhod=(2,))
    # таблото — на покрива на източната трибуна, към терена
    obox(m, (68, 33.0, 0), (-1, 0, 0), 20, 7.5, 1.4, 'tablo', 'metal_tamen', skip='' if not lo else 'bd')
    if not lo:
        for z in (-6, 6): box(m, 68.3, 69.1, 26.2, 29.3, z - 0.4, z + 0.4, 'metal_tamen')
    # 4 решетъчни мачти в ъглите (52 м)
    for sx in (-1, 1):
        for sz in (-1, 1): s.mast(m, sx * 76, sz * 60, 50.0, 3.0, 1.4, lo, (sx * 20, 0, sz * 8), 13.0, 6.5)
    return dict(rol='среден национален стадион (покрити трибуни, мачти)', zamenya=['stadium/stadium'])

# ================================================================== 3) голям — „Дъбрава Арена“ (купа на 2 нива, пръстеновиден покрив, LED фасада)
AH, BH, RC = 58.0, 41.0, 22.0   # вътрешният ръб на долното ниво: полуоси и радиус на ъглите (заоблен правоъгълник)
def ring(d, nl, ne, nc):   # точките на пръстена на разстояние d (в посока обратна на часовника: x, z) + етикет на всеки сегмент
    hx, hz, r = AH - RC, BH - RC, RC + d; P, tag = [], []
    def add(p, t): P.append(p); tag.append(t)
    for i in range(ne): add((AH + d, -hz + 2 * hz * i / ne), 'kpx')
    for i in range(nc): a = math.pi / 2 * i / nc; add((hx + r * math.cos(a), hz + r * math.sin(a)), 'agal')
    for i in range(nl): add((hx - 2 * hx * i / nl, BH + d), 'spz')
    for i in range(nc): a = math.pi / 2 + math.pi / 2 * i / nc; add((-hx + r * math.cos(a), hz + r * math.sin(a)), 'agal')
    for i in range(ne): add((-AH - d, hz - 2 * hz * i / ne), 'knx')
    for i in range(nc): a = math.pi + math.pi / 2 * i / nc; add((-hx + r * math.cos(a), -hz + r * math.sin(a)), 'agal')
    for i in range(nl): add((-hx + 2 * hx * i / nl, -BH - d), 'snz')
    for i in range(nc): a = 1.5 * math.pi + math.pi / 2 * i / nc; add((hx + r * math.cos(a), -hz + r * math.sin(a)), 'agal')
    return P, tag
def stadion_golyam(lo, s):
    m = s.l if lo else s.m
    nl, ne, nc = (2, 1, 3) if lo else (4, 2, 9)
    D = {k: ring(k, nl, ne, nc)[0] for k in (0, 8, 9.5, 14, 26, 54, 57, 58, 66)}
    tags = ring(0, nl, ne, nc)[1]; N = len(tags)
    seg = lambda d, k: (D[d][k], D[d][(k + 1) % N])
    def outn(k, d=26):   # хоризонталната нормала навън за сегмент k
        a, b = seg(d, k); t = nrm(V2(b, a)); o = (t[1], -t[0]); mid = lerp(a, b, 0.5)
        return o if o[0] * mid[0] + o[1] * mid[1] > 0 else (-o[0], -o[1])
    hq(m, [(-AH, BH), (AH, BH), (AH, -BH), (-AH, -BH)], 0, 'trava')
    hq(m, [(-56.5, 37.65), (56.5, 37.65), (56.5, -37.65), (-56.5, -37.65)], 0.05, 'igrishte')
    lens = lambda d: [L2(V2(*seg(d, k)[::-1])) for k in range(N)]
    # клетките по сектори: долу — зелено, краищата жълто, гостите — ъгълът (+X, −Z); горе — надпис „ДЪБРАВА“ в средата на северната страна
    mid_s = [k for k in range(N) if tags[k] == 'snz']; mid_s = mid_s[len(mid_s) // 2 - 1: len(mid_s) // 2 + 1] if len(mid_s) >= 2 else mid_s
    low, up = [], []
    for k in range(N):
        t = tags[k]; mx = lerp(*seg(0, k), 0.5)
        low.append('sed_zhalt' if t[0] == 'k' else ('sed_gosti' if (t == 'agal' and mx[0] > 0 and mx[1] < 0) else 'sed_dabrava'))
        up.append('sed_zhalt_n' if t[0] == 'k' else ('sed_dabrava_n' if (k in mid_s and not lo) else ('sed_zhalt' if t == 'agal' else 'sed_dabrava')))
    uL, uU = runs_u(lens(14), low), runs_u(lens(26), up)
    uA = runs_u(lens(57), ['fasada_rebra'] * N); uP = runs_u(lens(66), ['plochki'] * N)
    uR = runs_u(lens(26), ['krov_membrana'] * N)
    vh = set()   # 8 входа: средата на страните и краищата + ъглите
    for t_ in ('spz', 'snz', 'kpx', 'knx'):
        ks = [k for k in range(N) if tags[k] == t_]; vh.add(ks[len(ks) // 2])
    ag = [k for k in range(N) if tags[k] == 'agal']
    for q in range(4): vh.add(ag[q * nc + nc // 2])
    for k in range(N):
        o = outn(k); n = (-o[0], -o[1])
        a0, b0 = seg(0, k); a26, b26 = seg(26, k); a54, b54 = seg(54, k); a57, b57 = seg(57, k); a58, b58 = seg(58, k); a8, b8 = seg(8, k); a66, b66 = seg(66, k)
        # долното ниво (1,6 → 13 м), ложите (13 → 17), горното ниво (17 → 38), горната пътека
        if not lo: tq(m, a0, b0, 0, 1.6, 'reklami', n)
        sq(m, a0, b0, 1.6 if not lo else 0.0, a26, b26, 13.0, low[k], n, u=uL[k], v=(0, 1))
        tq(m, a26, b26, 13.0, 17.0, 'fasada_parter', n, u=(0, min(1, L2(V2(b26, a26)) / 20)))
        sq(m, a26, b26, 17.0, a54, b54, 38.0, up[k], n, u=uU[k], v=(0, 1))
        s.seats(26.0, (L2(V2(b0, a0)) + L2(V2(b26, a26))) / 2, lo); s.seats(28.0, (L2(V2(b26, a26)) + L2(V2(b54, a54))) / 2, lo)
        if not lo: sq(m, a54, b54, 38.0, a57, b57, 38.0, 'beton', n)
        # фасадата: партер (входове), бели ребра над стъкло, LED лентата; покривът (мембрана, отдолу ферми и лампи)
        if lo:
            tq(m, a57, b57, 0, 35.0, 'fasada_rebra', o, u=uA[k], v=(0, 1)); tq(m, a57, b57, 35.0, 41.0, 'fasada_led', o, u=(0, 1))
        else:
            tq(m, a57, b57, 0, 6.0, 'vhod' if k in vh else 'fasada_parter', o, u=(0, 1) if k in vh else uA[k])
            tq(m, a57, b57, 6.0, 20.5, 'fasada_rebra', o, u=uA[k]); tq(m, a57, b57, 20.5, 35.0, 'fasada_rebra', o, u=uA[k])
            tq(m, a57, b57, 35.0, 41.0, 'fasada_led', o, u=(0, 1))
            tq(m, a58, b58, 41.0, 45.5, 'metal_svetal', o)
            sq(m, a8, b8, 41.0, a58, b58, 41.0, 'krov_dolu', n, down=True, u=uR[k], v=(0, 1))
            tq(m, a8, b8, 41.0, 43.0, 'metal_tamen', n)
        sq(m, a8, b8, 43.0, a58, b58, 45.5, 'krov_membrana', n, u=uR[k], v=(0, 1))
        hq(m, [a57, b57, b66, a66], 0.03, 'plochki', u=uP[k], v=(0, 0.6))
    if not lo:
        # прожекторите: лента под вътрешния ръб на покрива, 4 обекта (по четвъртини)
        for q in range(4):
            p = M()
            for k in range(N):
                mx = lerp(*seg(0, k), 0.5)
                if (0 if mx[0] >= 0 else 1) + (0 if mx[1] >= 0 else 2) != q: continue
                o = outn(k); n = (-o[0], -o[1]); a8, b8 = seg(8, k); a9, b9 = seg(9.5, k)
                sq(p, a8, b8, 40.2, a9, b9, 41.0, 'prozhektor', n, down=True)
            s.proz.append(p)
        # фермите на покрива: радиални (през един връх) + вътрешният пръстен
        rf = lambda d: 43.0 + (d - 8) / 50 * 2.5
        for k in range(0, N, 2):
            p8, p58 = D[8][k], D[58][k]; t = nrm(V2(D[8][(k + 1) % N], D[8][k - 1]))
            for sg in (-1, 1):
                q0, q1 = mv(p8, t, 0.5 * sg), mv(p58, t, 0.5 * sg)
                m.quad([(q0[0], rf(8), q0[1]), (q1[0], rf(58), q1[1]), (q1[0], rf(58) + 1.2, q1[1]), (q0[0], rf(8) + 3.5, q0[1])], 'ferma', (t[0] * sg, 0, t[1] * sg))
            c = [mv(p8, t, -0.5), mv(p8, t, 0.5), mv(p58, t, 0.5), mv(p58, t, -0.5)]
            m.quad([(c[0][0], rf(8) + 3.5, c[0][1]), (c[1][0], rf(8) + 3.5, c[1][1]), (c[2][0], rf(58) + 1.2, c[2][1]), (c[3][0], rf(58) + 1.2, c[3][1])], 'bql', (0, 1, 0))
        for k in range(N):
            o = outn(k); n = (-o[0], -o[1]); a8, b8 = seg(8, k); a9, b9 = seg(9.5, k)
            tq(m, a8, b8, 43.0, 46.5, 'ferma', n, u=(0, min(1, L2(V2(b8, a8)) / 12))); hq(m, [a8, b8, b9, a9], 46.5, 'bql')
        # двата екрана под покрива на краищата (към терена) с окачването
        for sx in (-1, 1):
            obox(m, (sx * (AH + 15), 32.0, 0), (-sx, 0, 0), 24, 7.5, 1.6, 'tablo', 'metal_tamen')
            for z in (-8, 8): box(m, sx * (AH + 15) - 0.2, sx * (AH + 15) + 0.2, 35.75, 41.0, z - 0.2, z + 0.2, 'metal_tamen', skip='nypy')
    return dict(rol='голям стадион (купа, покрив, LED фасада)', zamenya=['stadium2/sf-alwakrah'])

STADIONI = {'stadion_malak': (stadion_malak, 1), 'stadion_sreden': (stadion_sreden, 2), 'stadion_golyam': (stadion_golyam, 3)}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(STADIONI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fn, seed = STADIONI[j]; s = St(j, seed); meta = fn(False, s); fn(True, s)
    o0, o1, pr, meta2 = s.done(meta); name = meta2['name']
    meta2.update(tris=tris(o0) + sum(tris(a) for a in pr), lod1=tris(o1) + sum(tris(a) for a in pr))
    export([o0] + pr, os.path.join(OUT, name + '.glb')); export([o1] + pr, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta2); print('OK', json.dumps(meta2, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'stadioni.json')), 'w'), ensure_ascii=False, indent=1)
