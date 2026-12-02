# НАШИЯТ ОФИС НА ФИРМАТА НА ИГРАЧА по нива (1–10) за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените
# assets/heavy/office/office-l1…l10.glb (Sketchfab, флаг office-levels2, game.js OFFICE2). Една марка „СТРОИТЕЛНА ИМПЕРИЯ“, която расте:
# синьо стъкло + светъл камък + златист акцент, табела/лого на фасадата; от фургон-контейнер до 92-метров небостъргач с осветен връх и хеликоптерна площадка.
# По образеца на nash_obshtestveni.py: параметри + сийд, един атлас (nash_atlas_ofis_firma.py) → един материал „nash_ofis_firma“
# (нощем — нощната карта RGBA, alpha = група за гасене). Геометрията — стени от модули „ос × етаж“ (гледа се отвисоко: LOD0 ~300–3 000 △; LOD1).
# Височини: 1–5 по OFFICE2 (2,9 / 7,5 / 11 / 15 / 20 м → office2Fit дава k = 1); 6–10 — ТЪНКИ КУЛИ за hq-levels3 (60 / 90 / 130 / 170 / 220 м,
# основа ≤ 14 × 18 м за 6–7 и ≤ 18 × 22 м за 8–10, етаж ~3,5 м; подиумът/площадът е на играта — towerCampus). 1–5: шир (X) > дълбочина (Z) за половината парцел.
# Лицето (входът) — към +Z (улицата).
# Отделни обекти: avia_* (мигащи червени, нива ≥ 7), koruna (осветеният връх на 8–10 — за мигане/цвят в играта; свети винаги от нощната карта).
# Координати като в three (Y нагоре, входът към +Z); износ export_yup → в Blender входът е към −Y. Основата — в (0,0,0), центърът на габарита.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_ofis -- blender -b --factory-startup --python nash_ofis.py -- \
#       --atlas out/ofis/atlas_ofis.json --out out/ofis/raw [--jobs all|ofis_l1,…] [--json ofis.json]
#   (целият ред: ./nash_ofis.sh — атлас → Blender → meshopt → webp → assets/nashi/ofis)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/ofis/atlas_ofis.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/ofis/raw')); os.makedirs(OUT, exist_ok=True)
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
    def planar(s, pts, cell, out, ref=None):
        n = Vector(out).normalized()
        if abs(n.y) > 0.9: U, V = Vector((1, 0, 0)), Vector((0, 0, -1 if n.y > 0 else 1))
        else: U = Vector((0, 1, 0)).cross(n).normalized(); V = n.cross(U).normalized()
        cs = [(Vector(p).dot(U), Vector(p).dot(V)) for p in pts]; mu, mv = min(c[0] for c in cs), min(c[1] for c in cs)
        eu, ev = max(1e-6, max(c[0] for c in cs) - mu), max(1e-6, max(c[1] for c in cs) - mv)
        fu, fv = (min(1, eu / ref), min(1, ev / ref)) if ref else (1, 1)
        U0, U1, V0, V1 = uvr(cell, 0, fu, 0, fv)
        s.face(pts, [(U0 + (U1 - U0) * (c[0] - mu) / eu, V0 + (V1 - V0) * (c[1] - mv) / ev) for c in cs], out)
    def box(s, x0, x1, y0, y1, z0, z1, cell, ref=None, skip='', **ov):
        def fr(a, b): return 1 if not ref else min(1, abs(b - a) / ref)
        P = {'pz': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), fr(x0, x1), fr(y0, y1)),
             'nz': ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1), fr(x0, x1), fr(y0, y1)),
             'px': ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0), fr(z0, z1), fr(y0, y1)),
             'nx': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0), fr(z0, z1), fr(y0, y1)),
             'py': ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0), fr(x0, x1), fr(z0, z1)),
             'ny': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0), fr(x0, x1), fr(z0, z1))}
        for k, (pts, out, fu, fv) in P.items():
            if k in skip: continue
            s.quad(pts, ov.get(k, cell), out, 0, fu, 0, fv)
    def cone(s, x, z, y0, y1, rx, rz, n, cell, rot=0.0):   # пирамида/конус (n страни), основа rx × rz
        for k in range(n):
            a0, a1 = rot + 2 * math.pi * k / n, rot + 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.planar([(x + rx * math.cos(a0), y0, z + rz * math.sin(a0)), (x + rx * math.cos(a1), y0, z + rz * math.sin(a1)), (x, y1, z)], cell, (math.cos(am), 0.6, math.sin(am)))
    def obj(s, name, mat):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]   # първият сегмент — лицето (+Z)
def segs(poly): return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
def slen(p0, p1): return math.hypot(p1[0] - p0[0], p1[1] - p0[1])
def sout(p0, p1): L = slen(p0, p1); return (-(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L)
def spt(p0, p1, a, off=0.0):
    L = slen(p0, p1); o = sout(p0, p1); return (p0[0] + (p1[0] - p0[0]) * a / L + o[0] * off, p0[1] + (p1[1] - p0[1]) * a / L + o[1] * off)
def wrect(m, p0, p1, a0, a1, y0, y1, cell, off=0.0, u=(0, 1), v=(0, 1)):
    o = sout(p0, p1); A_, B_ = spt(p0, p1, a0, off), spt(p0, p1, a1, off)
    m.quad([(A_[0], y0, A_[1]), (B_[0], y0, B_[1]), (B_[0], y1, B_[1]), (A_[0], y1, A_[1])], cell, (o[0], 0, o[1]), u[0], u[1], v[0], v[1])
def prism(m, poly, y0, y1, cell, top=None, ref=None):
    for p0, p1 in segs(poly):
        o = sout(p0, p1); L = slen(p0, p1)
        m.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell, (o[0], 0, o[1]), 0, min(1, L / ref) if ref else 1, 0, min(1, (y1 - y0) / ref) if ref else 1)
    if top: m.planar([(p[0], y1, p[1]) for p in poly], top, (0, 1, 0), ref=ref)
def offset(poly, d):
    out = []; n = len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        o1 = sout(a, b); o2 = sout(b, c); bx, bz = o1[0] + o2[0], o1[1] + o2[1]; bl = math.hypot(bx, bz)
        cs = (o1[0] * bx + o1[1] * bz) / bl; k = d / max(0.2, cs); out.append((b[0] + bx / bl * k, b[1] + bz / bl * k))
    return out

# ================================================================== нощният план: по етажи и блокове (не шахматна дъска)
PROF = dict(dark=0.24, v=[1, 2, 3, 3, 2, 1])   # строителната фирма работи до късно: повечето гаснат към полунощ, част — до сутринта
class B:   # една сграда: LOD0 (m) + LOD1 (l), сийд, профил на нощта; avia_* и koruna — отделни
    def __init__(s, name, seed, H, bay=3.2):
        s.name, s.seed, s.H, s.bay = name, seed, H, bay; s.rng = random.Random(seed * 7919 + 17); s.m, s.l = M(), M(); s.avia = []; s.kor = None
    def nb(s, L, bay=None): return max(1, round(L / (bay or s.bay)))
    def pickv(s): return s.rng.choices(range(6), weights=PROF['v'])[0]
    def plan(s, n, nf):   # [етаж][ос] → 'mV' / 'tK': ленти от 1–2 етажа; във всяка — тъмно, цял етаж, или 1–3 блока съседни оси
        P = []; f = 0
        while f < nf:
            k = min(nf - f, s.rng.choice([1, 1, 2])); r = s.rng.random(); row = [f't{s.rng.randrange(2)}'] * n
            if r < PROF['dark']:
                if n > 2 and s.rng.random() < 0.3: row[s.rng.randrange(n)] = f'm{s.pickv()}'   # закъснял инженер
            elif r < PROF['dark'] + 0.3: row = [f'm{s.pickv()}'] * n
            else:
                cuts = sorted(s.rng.sample(range(1, n), min(n - 1, s.rng.choice([1, 2, 2, 3])))) if n > 1 else []
                b0 = 0
                for b1 in cuts + [n]:
                    c = f'm{s.pickv()}' if s.rng.random() < 0.72 else f't{s.rng.randrange(2)}'
                    for i in range(b0, b1): row[i] = c
                    b0 = b1
            for _ in range(k): P.append(list(row))
            f += k
        return P
    def fas(s, p0, p1, y0, nf, fh, st, cellf=None, bay=None, lod=True):
        L = slen(p0, p1); n = s.nb(L, bay); bw = L / n; P = s.plan(n, nf)
        for f in range(nf):
            for i in range(n):
                c = cellf(f, i, n, P[f][i]) if cellf else None
                if c == '': continue
                wrect(s.m, p0, p1, i * bw, (i + 1) * bw, y0 + f * fh, y0 + (f + 1) * fh, c or f'{st}_{P[f][i]}')
        if lod:
            for fb in range(0, nf, 4):
                k = min(4, nf - fb)
                for ib in range(0, n, 4):
                    j = min(4, n - ib); wrect(s.l, p0, p1, ib * bw, (ib + j) * bw, y0 + fb * fh, y0 + (fb + k) * fh, f'{st}_lod', 0, (0, j / 4), (0, k / 4))
        return n, bw
    def parter(s, p0, p1, gh, spec, lodc, y0=0.0):   # spec — клетка на ос; '-' — продължение на предишната
        L = slen(p0, p1); n = len(spec); bw = L / n; i = 0
        while i < n:
            c = spec[i]; j = i + 1
            while j < n and spec[j] == '-': j += 1
            wrect(s.m, p0, p1, i * bw, j * bw, y0, y0 + gh, c); i = j
        wrect(s.l, p0, p1, 0, L, y0, y0 + gh, lodc)
    def gspec(s, n, st, door=None, lobby=False):
        sp = [f'{st}_p{s.rng.choice([0, 1, 1, 2] if not lobby else [0, 0, 1])}' for _ in range(n)]
        if door is not None: sp[door] = f'{st}_vrata'
        return sp
    def ground(s, P, gh, st, door=True, y0=0.0, lobby=False, front_only=False, back=None):   # партерът по целия многоъгълник (вратата — на лицето, в средата)
        for k, sg in enumerate(segs(P)):
            n = s.nb(slen(*sg)); sp = s.gspec(n, st, door=(n // 2 if (k == 0 and door) else None), lobby=lobby and k == 0)
            if k and back: sp = [back] * n
            s.parter(*sg, gh, sp, f'{st}_p0', y0=y0)
    def floors(s, P, y0, nf, fh, st, cellf=None, top_kv=0):   # етажите по всички страни; top_kv — горните етажи с осветен камък (kv)
        for k, sg in enumerate(segs(P)):
            if top_kv:
                s.fas(*sg, y0, nf - top_kv, fh, st, cellf=(lambda f, i, n, c, k=k: cellf(f, i, n, c, k)) if cellf else None)
                s.fas(*sg, y0 + (nf - top_kv) * fh, top_kv, fh, 'kv')
            else: s.fas(*sg, y0, nf, fh, st, cellf=(lambda f, i, n, c, k=k: cellf(f, i, n, c, k)) if cellf else None)
        return y0 + nf * fh
    def flat(s, poly, y, cell='krov_bitum', ref=12.0, lod=True):
        s.m.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
        if lod: s.l.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
    def ring(s, poly, y0, y1, o, cell, lod=False):   # корниз/пояс
        pp = offset(poly, o); prism(s.m, pp, y0, y1, cell)
        for i, (p0, p1) in enumerate(segs(poly)):
            i0, i1 = pp[i], pp[(i + 1) % len(pp)]; s.m.planar([(p0[0], y1, p0[1]), (p1[0], y1, p1[1]), (i1[0], y1, i1[1]), (i0[0], y1, i0[1])], cell, (0, 1, 0))
        if lod: prism(s.l, pp, y0, y1, cell)
    def parapet(s, poly, y, h, cell, t=0.3, capc='kamak_svetal', lod=True):
        inn = offset(poly, -t)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            prism(mm, poly, y, y + h, cell)
            if mm is s.m:
                for p0, p1 in segs(inn): o = sout(p0, p1); mm.quad([(p1[0], y, p1[1]), (p0[0], y, p0[1]), (p0[0], y + h, p0[1]), (p1[0], y + h, p1[1])], cell, (-o[0], 0, -o[1]), 0, 1, 0, 0.3)
                for (a, b), (c, d) in zip(segs(poly), segs(inn)): mm.planar([(a[0], y + h, a[1]), (b[0], y + h, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1])], capc, (0, 1, 0))
    def sign(s, p0, p1, a0, a1, y0, y1, cell, off=0.08, lod=True):   # табела на стената (малко пред нея)
        for mm in ((s.m, s.l) if lod else (s.m,)): wrect(mm, p0, p1, a0, a1, y0, y1, cell, off)
    def csign(s, p0, p1, y0, h, cell, off=0.08, w=None):   # табела в средата на стената; ширината — по пропорцията на клетката
        x_, y_, cw, ch = R[cell]; w = w or h * cw / ch; L = slen(p0, p1); s.sign(p0, p1, (L - w) / 2, (L + w) / 2, y0, y0 + h, cell, off)
    def avia_light(s, x, y, z, r=0.25):   # отделен обект avia_* (в играта мига); y — долу
        a = M(); a.box(x - r, x + r, y, y + 2 * r, z - r, z + r, 'svet_cherv'); s.avia.append(a)
    def klima(s, x, z, y, n=3, dx=1.6, h=0.8):
        for k in range(n): s.m.box(x + k * dx, x + k * dx + 1.1, y, y + h, z, z + 0.9, 'metal_svetal', skip='ny', py='klima')
    def bulkhead(s, x0, x1, z0, z1, y, h):   # изходът на стълбището / техническа надстройка
        for mm in (s.m, s.l): mm.box(x0, x1, y, y + h, z0, z1, 'reshetka', skip='ny', py='krov_bitum', pz='ks_stena', nz='ks_stena')
    def canopy(s, x0, x1, zf, d, y, t=0.4, posts=False):   # козирка над входа: тъмносиня, златен ръб отпред, отдолу — светеща
        s.m.box(x0, x1, y, y + t, zf, zf + d, 'tamnosin', ny='svet_bql', pz='korniz_zlato'); s.l.box(x0, x1, y, y + t, zf, zf + d, 'tamnosin', skip='ny', pz='korniz_zlato')
        if posts:
            for x in (x0 + 0.3, x1 - 0.3): s.m.box(x - 0.1, x + 0.1, 0, y, zf + d - 0.4, zf + d - 0.2, 'metal_svetal', skip='ny')
    def fins(s, poly, y0, y1, r=0.18):   # светещите ленти по ъглите на кулата (прожектори/LED, винаги)
        for (x, z) in poly:
            for mm in (s.m, s.l): mm.box(x - r, x + r, y0, y1, z - r, z + r, 'svet_zlato', skip='ny')
    def koruna(s): s.kor = s.kor or M(); return s.kor
    def done(s, meta):
        mat = bpy.data.materials.get('nash_ofis_firma') or bpy.data.materials.new('nash_ofis_firma')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat); av = [a.obj(f'avia_{k}', mat) for k, a in enumerate(s.avia)]
        kr = [s.kor.obj('koruna', mat)] if s.kor else []
        ex = av + kr; vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        for o in [o0, o1] + ex: o.data.transform(Matrix.Translation((-cx_, -cy_, -mz)))
        vs = [v.co for v in o0.data.vertices] + [v.co for o in ex for v in o.data.vertices]
        h = max(v.z for v in vs); assert abs(h - s.H) < 0.02, f'{s.name}: височина {h:.3f} ≠ {s.H}'
        meta.update(name=s.name, seed=s.seed, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(h, 2))
        return o0, o1, ex, meta

def doorx(W, bay=3.2):   # средата на оста с вратата (B.ground: ос n // 2)
    n = max(1, round(W / bay)); return -W / 2 + (n // 2 + 0.5) * W / n
def fhs(total, n, lo=2.9, hi=3.6):   # етажната височина, за да излезе точната височина на нивото
    f = total / n; assert lo <= f <= hi, f'етаж {f:.2f} м извън {lo}–{hi}'; return f

# ================================================================== 10-те нива
def ofis_l1():   # фургон: два 40-футови контейнера (бяла ламарина, синя ивица), табела „СТРОИТЕЛНА ИМПЕРИЯ“, стъпало и козирка, климатик
    H = 2.9; b = B('ofis_l1', 1, H, bay=2.44); L_ = 12.2; y0, y1 = 0.15, 2.6
    for zc, front in ((1.3, True), (-1.3, False)):
        z0, z1 = zc - 1.22, zc + 1.22; x0, x1 = -L_ / 2, L_ / 2
        P = rect(x0, x1, z0, z1)
        for k, sg in enumerate(segs(P)):
            if (front and k == 2) or (not front and k == 0): continue   # долепените страни
            if k in (1, 3): wrect(b.m, *sg, 0, slen(*sg), y0, y1, 'kn_stena', u=(0, 1), v=(0, 1)); wrect(b.l, *sg, 0, slen(*sg), y0, y1, 'kn_stena'); continue
            b.fas(*sg, y0, 1, y1 - y0, 'kn', cellf=(lambda f, i, n, c: 'kn_vrata' if i == 1 else None) if front else None, bay=2.44)
        b.flat(P, y1, 'kn_krov', ref=6.0)
        for x in (x0 + 0.2, x1 - 0.6):   # бетонните подложки
            for z in (z0 + 0.1, z1 - 0.5): b.m.box(x, x + 0.4, 0, y0, z, z + 0.4, 'beton', skip='ny')
    fr = segs(rect(-L_ / 2, L_ / 2, 0.08, 2.52))[0]   # лицето на предния контейнер
    b.sign(*fr, 5.3, 9.6, 1.95, 2.5, 'n_firma', off=0.06)   # табелата над прозорците
    b.sign(*segs(rect(-L_ / 2, L_ / 2, 0.08, 2.52))[1], 0.37, 2.07, 0.6, 2.3, 'logo', off=0.06)   # логото — на челото на контейнера
    dx = -L_ / 2 + 2.44 * 1.5   # вратата (втората ос)
    b.m.box(dx - 0.8, dx + 0.8, 0, 0.15, 2.52, 3.3, 'stalbi', skip='ny'); b.l.box(dx - 0.8, dx + 0.8, 0, 0.15, 2.52, 3.3, 'stalbi', skip='ny')
    b.m.box(dx - 0.9, dx + 0.9, 2.3, 2.38, 2.52, 3.3, 'metal_tamen', ny='svet_topl')
    b.klima(3.0, -2.2, y1, n=1, h=0.3)
    return b.done(dict(lv=1, rol='фургон-контейнер с табела', floors=1))

def ofis_l2():   # двуетажна: светъл камък, остъклен партер, вход с козирка, табелата на парапета
    H = 7.5; b = B('ofis_l2', 2, H); W, D, gh, par = 13.0, 8.0, 3.8, 0.6
    P = rect(-W / 2, W / 2, -D / 2, D / 2); fh = fhs(H - gh - par, 1)
    b.ground(P, gh, 'ks'); yt = b.floors(P, gh, 1, fh, 'ks')
    b.ring(P, gh - 0.12, gh + 0.06, 0.12, 'korniz_zlato'); b.flat(P, yt); b.parapet(P, yt, par, 'ks_stena', capc='kamak_svetal')
    fr = segs(P)[0]; b.csign(*fr, yt + 0.05, par - 0.1, 'n_firma', off=0.06)
    dx = doorx(W); b.canopy(dx - 1.9, dx + 1.9, D / 2, 1.6, 3.0, t=0.3)
    b.sign(*segs(P)[1], 2.0, 4.0, gh + 0.6, gh + 2.6, 'logo', off=0.06)   # логото отстрани
    b.klima(-5.0, -3.2, yt, n=2, h=0.55)
    return b.done(dict(lv=2, rol='двуетажна сграда', floors=2))

def ofis_l3():   # триетажна: камък, стъклена стълбищна ос в средата, остъклен вход (вестибюл) с табелата отгоре
    H = 11.0; b = B('ofis_l3', 3, H); W, D, gh, par = 14.0, 9.0, 4.0, 0.6
    P = rect(-W / 2, W / 2, -D / 2, D / 2); fh = fhs(H - gh - par, 2)
    b.ground(P, gh, 'ks')
    mid = lambda f, i, n, c, k: f'sg_{c}' if k == 0 and i == n // 2 else None   # стъклената ос над входа
    yt = b.floors(P, gh, 2, fh, 'ks', cellf=mid)
    b.ring(P, gh - 0.12, gh + 0.06, 0.12, 'korniz_zlato'); b.flat(P, yt); b.parapet(P, yt, par, 'ks_stena')
    vx = 2.3; vz0, vz1 = D / 2, D / 2 + 1.8; dx = doorx(W)   # вестибюлът (пред вратата)
    for mm in (b.m, b.l): mm.box(dx - vx, dx + vx, 0, 3.4, vz0, vz1, 'sg_p0', skip='nzny', pz='sg_vrata', py='metal_tamen')
    for mm in (b.m, b.l): mm.box(dx - vx - 0.05, dx + vx + 0.05, 3.4, 4.0, vz0, vz1 + 0.05, 'tamnosin', skip='nzny', py='metal_tamen')
    b.sign((dx - vx - 0.05, vz1 + 0.05), (dx + vx + 0.05, vz1 + 0.05), 0.1, 2 * vx, 3.42, 3.98, 'n_firma', off=0.03)
    b.sign(*segs(P)[0], 0.6, 2.4, yt - 2.3, yt - 0.5, 'logo', off=0.08)
    b.klima(-5.5, -3.6, yt, n=3, h=0.55)
    return b.done(dict(lv=3, rol='триетажна с остъклен вход', floors=3))

def ofis_l4():   # 4 етажа (свалените: office-l5): камък + стъкло, стъклена стълбищна кула отдясно, атика с табелата
    H = 15.0; b = B('ofis_l4', 4, H); W, D, gh, att = 14.5, 10.0, 4.2, 0.9
    P = rect(-W / 2, W / 2, -D / 2, D / 2); fh = fhs(H - gh - att, 3)
    b.ground(P, gh, 'kg')
    side = lambda f, i, n, c, k: f'sg_{c}' if k == 0 and i == n - 1 else None
    yt = b.floors(P, gh, 3, fh, 'kg', cellf=side)
    b.ring(P, gh - 0.15, gh + 0.08, 0.15, 'korniz_zlato'); b.flat(P, yt); b.parapet(P, yt, att, 'ks_stena', t=0.35)
    b.csign(*segs(P)[0], yt + 0.08, att - 0.16, 'n_firma', off=0.06)
    n = b.nb(W); bw = W / n; dx = -W / 2 + (n // 2 + 0.5) * bw
    b.canopy(dx - 2.0, dx + 2.0, D / 2, 1.8, 3.4)
    b.sign(*segs(P)[1], 3.6, 6.4, gh + 2.0, gh + 4.8, 'logo', off=0.06)
    b.klima(-5.8, -4.0, yt, n=3, h=0.8); b.bulkhead(3.0, 5.2, -4.2, -2.2, yt, 0.85)
    return b.done(dict(lv=4, rol='4 етажа', floors=4))

def ofis_l5():   # 6 етажа (свалените: office-l4): синя стъклена фасада, каменни ъглови пиластри, голяма конзолна козирка, атика с табелата
    H = 20.0; b = B('ofis_l5', 5, H); W, D, gh, att = 15.0, 11.0, 4.2, 1.0
    P = rect(-W / 2, W / 2, -D / 2, D / 2); fh = fhs(H - gh - att, 5, lo=2.9)
    b.ground(P, gh, 'sg', lobby=True); yt = b.floors(P, gh, 5, fh, 'sg')
    for (x, z) in P:   # каменните ъгли
        for mm in (b.m, b.l): mm.box(x - 0.45, x + 0.45, 0, yt, z - 0.45, z + 0.45, 'kamak_svetal', skip='ny', ref=3.0)
    b.flat(P, yt); b.parapet(offset(P, 0.45), yt, att, 'ks_stena', t=0.4); b.ring(P, yt - 0.2, yt, 0.5, 'korniz_zlato')
    b.csign(*segs(offset(P, 0.45))[0], yt + 0.1, att - 0.2, 'n_firma', off=0.06)
    b.canopy(-5.0, 5.0, D / 2, 3.2, 3.5, t=0.55)   # козирката
    b.sign(*segs(P)[1], 4.0, 7.0, yt - 3.6, yt - 0.6, 'logo', off=0.1)
    b.klima(-6.0, -4.6, yt, n=4, h=0.9); b.bulkhead(3.2, 5.6, -4.6, -2.4, yt, 0.95)
    return b.done(dict(lv=5, rol='6 етажа с козирка', floors=6))

# ---- 6–10: ТЪНКИ КУЛИ (hq-levels3: парцел ~13 × 18 м, от 8 — towerCampus с площад; подиумът е на играта). Етаж ~3,5 м, ос 3,6 м.
def tsec(b, P, y0, nf, fh, kv=0, st='kg'):   # секция на кулата: nf етажа, горните kv — осветен камък (прожекторите)
    for sg in segs(P):
        if nf - kv > 0: b.fas(*sg, y0, nf - kv, fh, st)
        if kv: b.fas(*sg, y0 + (nf - kv) * fh, kv, fh, 'kv')
    return y0 + nf * fh
def stepr(b, P, y): b.flat(P, y); b.ring(P, y - 0.35, y, 0.25, 'korniz_zlato', lod=True)   # отстъпът: покрив + златен корниз
def lobby(b, P, gh, D, cw=4.5, cd=2.4):
    b.ground(P, gh, 'sg', lobby=True); b.ring(P, gh - 0.25, gh + 0.1, 0.3, 'korniz_zlato'); b.canopy(-cw, cw, D / 2, cd, 4.6, t=0.55)
def brand(b, P, ytop, band, fh):   # логото в осветената лента отпред, вертикалната табела отдясно под нея
    fr = segs(P)[0]; L = slen(*fr); b.csign(*fr, ytop - band + 0.4, band - 0.8, 'logo', off=0.1)
    b.sign(*fr, L - 2.7, L - 0.7, ytop - band - 11.0, ytop - band - 1.0, 'n_firma_v', off=0.1)
def inset(P, d): return offset(P, -d)

def ofis_l6():   # 60 м, 17 етажа: синьо стъклено лоби, кула камък + стъкло, атика с табелата, логото отпред и на покрива
    H = 60.0; b = B('ofis_l6', 6, H, bay=3.6); W, D, gh, att, av = 13.0, 14.5, 6.0, 1.4, 0.5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); nf = 15; fh = fhs(H - att - av - gh, nf, 3.3, 3.7)
    lobby(b, P, gh, D, 3.6); yt = tsec(b, P, gh, nf, fh)
    b.flat(P, yt); b.parapet(P, yt, att, 'ks_stena', t=0.35); b.ring(P, yt - 0.3, yt, 0.25, 'korniz_zlato')
    for k in (0, 1, 3): b.csign(*segs(P)[k], yt + 0.1, att - 0.2, 'n_firma', off=0.06)
    brand(b, P, yt, 2 * fh, fh)
    b.m.planar([(-3.4, yt + 0.02, -3.0), (3.4, yt + 0.02, -3.0), (3.4, yt + 0.02, 3.8), (-3.4, yt + 0.02, 3.8)], 'logo_pokriv', (0, 1, 0))
    b.klima(-5.6, -6.6, yt, n=2, h=1.0); b.bulkhead(3.2, 5.6, -6.6, -4.2, yt, 1.3)
    for (x, z) in inset(P, 0.4): b.avia_light(x, yt + att, z)
    return b.done(dict(lv=6, rol='тънка кула 60 м', floors=16))

def octp(W, D, c, zc=0.0):   # правоъгълник със скосени ъгли (c); първата страна — лицето (+Z)
    x0, x1, z0, z1 = -W / 2, W / 2, zc - D / 2, zc + D / 2
    return [(x0 + c, z1), (x1 - c, z1), (x1, z1 - c), (x1, z0 + c), (x1 - c, z0), (x0 + c, z0), (x0, z0 + c), (x0, z1 - c)]
def fins_on(b, P, y0, y1, every=2, dep=0.5, wid=0.22, cell='metal_svetal', lod=False):   # вертикални перки/пиластри по правите страни (през every оси)
    for p0, p1 in segs(P):
        o = sout(p0, p1)
        if abs(o[0]) > 0.99 or abs(o[1]) > 0.99:
            L = slen(p0, p1); n = b.nb(L); bw = L / n
            for i in range(every, n, every):
                px, pz = spt(p0, p1, i * bw)
                if abs(o[0]) > 0.99: xa, xb, za, zb = sorted((px, px + o[0] * dep)) + [pz - wid / 2, pz + wid / 2]
                else: xa, xb, za, zb = [px - wid / 2, px + wid / 2] + sorted((pz, pz + o[1] * dep))
                for mm in ((b.m, b.l) if lod else (b.m,)): mm.box(xa, xb, y0, y1, za, zb, cell, skip='ny')
def ribs(b, P, y0, y1, r=0.25, cell='metal_svetal'):   # стъклени ребра по върховете на многоъгълника
    for (x, z) in P: b.m.box(x - r, x + r, y0, y1, z - r, z + r, cell, skip='ny')
def bands(b, P, y0, y1, cell='svet_zlato'):   # светещи ленти по скосените страни
    for p0, p1 in segs(P):
        o = sout(p0, p1)
        if abs(o[0]) < 0.99 and abs(o[1]) < 0.99: L = slen(p0, p1); wrect(b.m, p0, p1, L * 0.3, L * 0.7, y0, y1, cell, off=0.05)

def ofis_l7():   # 90 м, 23 етажа: КАМЕННА кула със скосени ъгли и вертикални каменни пиластри, отстъп горе, осветена горна лента, мачта
    H = 90.0; b = B('ofis_l7', 7, H, bay=3.6); W, D, gh, att, ms = 13.0, 15.0, 6.5, 1.5, 3.5
    P = octp(W, D, 2.0); P2 = octp(W - 2.0, D - 2.0, 1.6); fh = fhs(H - 0.5 - ms - att - gh, 22, 3.3, 3.7)
    lobby(b, P, gh, D, 3.0); y1 = tsec(b, P, gh, 16, fh, st='ks'); fins_on(b, P, gh, y1, every=1, dep=0.35, wid=0.55, cell='kamak_svetal'); stepr(b, P, y1)
    yt = tsec(b, P2, y1, 6, fh, kv=2, st='ks'); fins_on(b, P2, y1, yt, every=1, dep=0.3, wid=0.5, cell='kamak_svetal')
    b.flat(P2, yt); b.parapet(P2, yt, att, 'ks_stena', t=0.35); b.ring(P2, yt - 0.3, yt, 0.25, 'korniz_zlato')
    for k in (0, 2, 6): b.csign(*segs(P2)[k], yt + 0.1, att - 0.2, 'n_firma', off=0.06)
    b.csign(*segs(P2)[0], yt - 2 * fh + 0.4, 2 * fh - 0.8, 'logo', off=0.4)
    b.m.planar([(-3.0, yt + 0.02, -2.0), (3.0, yt + 0.02, -2.0), (3.0, yt + 0.02, 4.0), (-3.0, yt + 0.02, 4.0)], 'logo_pokriv', (0, 1, 0))
    for mm in (b.m, b.l): mm.box(-0.2, 0.2, yt, yt + att + ms, -4.6, -4.2, 'metal_svetal', skip='ny')
    b.avia_light(0, yt + att + ms, -4.4)
    for (x, z) in inset(P2, 0.4)[::2]: b.avia_light(x, yt + att, z)
    return b.done(dict(lv=7, rol='каменна кула 90 м, скосени ъгли и пиластри', floors=23))

def ofis_l8():   # 130 м, 34 етажа: ИЗЦЯЛО СИНЬО СТЪКЛО с вертикални перки, 2 отстъпа, синьо-златна осветена корона (koruna)
    H = 130.0; b = B('ofis_l8', 8, H, bay=3.6); W, D, gh = 16.0, 18.0, 7.0
    P = rect(-W / 2, W / 2, -D / 2 + 1.2, D / 2 - 1.2); D_ = D - 2.4   # козирката влиза в 18 м
    P2, P3 = inset(P, 1.2), inset(P, 2.4); kh, ph = 6.0, 2.5; fh = fhs(H - 0.5 - ph - kh - gh, 33, 3.3, 3.7)
    b.ground(P, gh, 'sg', lobby=True); b.ring(P, gh - 0.25, gh + 0.1, 0.3, 'korniz_zlato'); b.canopy(-4.0, 4.0, D_ / 2, 1.9, 4.6, t=0.55)
    y1 = tsec(b, P, gh, 22, fh, st='sg'); fins_on(b, P, gh, y1); stepr(b, P, y1)
    y2 = tsec(b, P2, y1, 7, fh, st='sg'); fins_on(b, P2, y1, y2); stepr(b, P2, y2)
    yt = tsec(b, P3, y2, 4, fh, kv=2, st='sg'); fins_on(b, P3, y2, yt, cell='svet_sin'); stepr(b, P3, yt)
    brand(b, P2, y2, 3 * fh, fh)
    k = b.koruna(); kx, kz = 4.4, 5.2
    k.box(-kx, kx, yt, yt + kh, -kz, kz, 'koruna_sin', skip='ny', py='koruna_ram'); k.cone(0, 0, yt + kh, yt + kh + ph, kx * 1.414, kz * 1.414, 4, 'koruna', rot=math.pi / 4)
    for (x, z) in ((-kx, -kz), (kx, -kz), (kx, kz), (-kx, kz)): k.box(x - 0.25, x + 0.25, yt, yt + kh + 0.2, z - 0.25, z + 0.25, 'koruna_ram', skip='ny')
    b.l.box(-kx, kx, yt, yt + kh, -kz, kz, 'koruna_sin', skip='ny')
    b.csign((-kx, kz), (kx, kz), yt + 0.8, kh - 1.6, 'logo', off=0.05)
    b.avia_light(0, yt + kh + ph, 0)
    for (x, z) in inset(P3, 0.4): b.avia_light(x, yt, z)
    return b.done(dict(lv=8, rol='стъклена кула 130 м с перки и синьо-златна корона', floors=34))

def ofis_l9():   # 170 м, 42 етажа: каменен подиум (3 етажа), 3 стъпаловидни отстъпа, СКОСЕН (изрязан) стъклен връх — синьо-златна корона
    H = 170.0; b = B('ofis_l9', 9, H, bay=3.6); PW, PD, gh, pf = 17.4, 19.6, 6.0, 4.0
    PP = rect(-PW / 2, PW / 2, -PD / 2, PD / 2); zc = -1.0
    b.ground(PP, gh, 'sg', lobby=True); yp = tsec(b, PP, gh, 2, pf, st='ks'); b.ring(PP, gh - 0.2, gh + 0.1, 0.25, 'korniz_zlato')
    b.flat(PP, yp, 'terasa', ref=6.0); b.parapet(PP, yp, 1.0, 'parapet_staklo', t=0.1, capc='metal_svetal'); b.ring(PP, yp - 0.35, yp, 0.25, 'korniz_zlato')
    b.csign(*segs(PP)[0], yp - 1.5, 1.3, 'n_firma', off=0.1); b.canopy(-4.5, 4.5, PD / 2, 2.0, 4.4, t=0.5)
    P = rect(-7.5, 7.5, zc - 8.5, zc + 8.5); P2, P3 = inset(P, 1.0), inset(P, 2.0)
    yt = 152.0; fh = fhs(yt - yp, 39, 3.3, 3.7)
    y1 = tsec(b, P, yp, 22, fh); stepr(b, P, y1); y2 = tsec(b, P2, y1, 10, fh); stepr(b, P2, y2)
    yt = tsec(b, P3, y2, 7, fh, kv=2); b.fins(P3, y2, yt)
    brand(b, P2, y2, 2 * fh, fh)
    x0, x1, z0, z1 = P3[0][0], P3[1][0], P3[2][1], P3[0][1]; hf, hb = 4.0, H - 0.5 - yt   # скосеният връх: отпред ниско, отзад високо
    k = b.koruna(); A0, A1, B0, B1 = (x0, yt + hf, z1), (x1, yt + hf, z1), (x0, yt + hb, z0), (x1, yt + hb, z0)
    k.planar([(x0, yt, z1), (x1, yt, z1), A1, A0], 'koruna', (0, 0, 1)); k.planar([(x1, yt, z0), (x0, yt, z0), B0, B1], 'koruna', (0, 0, -1))
    k.planar([(x1, yt, z1), (x1, yt, z0), B1, A1], 'koruna', (1, 0, 0)); k.planar([(x0, yt, z0), (x0, yt, z1), A0, B0], 'koruna', (-1, 0, 0))
    sl = math.atan2(hb - hf, z1 - z0); k.planar([A0, A1, B1, B0], 'koruna_sin', (0, math.cos(sl), math.sin(sl)))
    for (x, y_, z) in ((x0, hf, z1), (x1, hf, z1), (x0, hb, z0), (x1, hb, z0)): k.box(x - 0.25, x + 0.25, yt, yt + y_, z - 0.25, z + 0.25, 'koruna_ram', skip='ny')
    for mm in (b.l,):
        mm.planar([(x0, yt, z1), (x1, yt, z1), A1, A0], 'koruna', (0, 0, 1)); mm.planar([(x1, yt, z1), (x1, yt, z0), B1, A1], 'koruna', (1, 0, 0)); mm.planar([(x0, yt, z0), (x0, yt, z1), A0, B0], 'koruna', (-1, 0, 0)); mm.planar([A0, A1, B1, B0], 'koruna_sin', (0, math.cos(sl), math.sin(sl)))
    for (x, z) in ((x0, z0), (x1, z0)): b.avia_light(x, yt + hb, z)
    for (x, z) in ((x0, z1), (x1, z1)): b.avia_light(x, yt + hf, z)
    return b.done(dict(lv=9, rol='кула 170 м с подиум и скосен стъклен връх', floors=42))

def ofis_l10():   # 220 м — ШЕДЬОВЪРЪТ: широк каменен подиум ~24 × 28 (с козирката), кула със скосени ъгли (4 стъпала), стъклени ребра и златни ленти по ъглите,
    #               голяма стъпаловидна синьо-златна корона-фенер (koruna), голямо лого отстрани, висок златен шпил, avia
    H = 220.0; b = B('ofis_l10', 10, H, bay=3.6); PW, PD, gh, pf = 23.2, 25.0, 6.5, 4.5
    PP = rect(-PW / 2, PW / 2, -PD / 2, PD / 2); zc = -2.0
    b.ground(PP, gh, 'sg', lobby=True); yp = tsec(b, PP, gh, 1, pf, st='ks'); b.ring(PP, gh - 0.25, gh + 0.1, 0.3, 'korniz_zlato')
    b.flat(PP, yp, 'terasa', ref=6.0); b.parapet(PP, yp, 1.0, 'parapet_staklo', t=0.1, capc='metal_svetal'); b.ring(PP, yp - 0.4, yp, 0.3, 'korniz_zlato', lod=True)
    b.csign(*segs(PP)[0], yp - 1.6, 1.4, 'n_firma', off=0.12); b.canopy(-6.0, 6.0, PD / 2, 2.0, 4.8, t=0.6)
    for k_ in (1, 3): b.csign(*segs(PP)[k_], gh + 0.6, 1.6, 'n_firma', off=0.08)
    S_ = [octp(18.0, 22.0, 3.0, zc), octp(15.8, 19.4, 2.6, zc), octp(13.4, 16.6, 2.2, zc), octp(11.0, 13.6, 1.8, zc)]
    NF = [24, 13, 8, 5]; yt0 = 188.0; fh = fhs(yt0 - yp, sum(NF), 3.3, 3.7); y = yp; tops = []
    for i, (P, nf) in enumerate(zip(S_, NF)):
        y0 = y; y = tsec(b, P, y0, nf, fh, kv=(1 if i < 3 else 3), st='sg' if i < 3 else 'kg')
        ribs(b, P, y0, y); bands(b, P, y0 + fh, y - fh); stepr(b, P, y); tops.append(y)
    yt = y; P3 = S_[2]
    ym = (tops[0] + tops[1]) / 2
    for k_ in (2, 6): b.csign(*segs(S_[1])[k_], ym - 5.5, 11.0, 'logo', off=0.35)   # голямото лого отстрани (11 × 11 м, по 2 страни)
    b.csign(*segs(P3)[0], (tops[1] + tops[2]) / 2 - 3.8, 7.6, 'logo', off=0.35)   # и отпред, по-горе
    fr = segs(S_[0])[0]; L = slen(*fr); b.sign(*fr, L / 2 - 1.2, L / 2 + 1.2, yp + 30.0, yp + 42.0, 'n_firma_v', off=0.1)
    k = b.koruna(); yk = yt; prev = S_[3]   # короната: 4 стъпаловидни осмоъгълни фенера, синьо и злато
    for (w, d, c, hh, cl) in ((9.4, 11.4, 1.6, 6.0, 'koruna_sin'), (7.6, 9.2, 1.3, 5.0, 'koruna'), (5.8, 7.0, 1.0, 4.5, 'koruna_sin'), (4.0, 4.8, 0.7, 3.5, 'koruna')):
        KP = octp(w, d, c, zc); prism(k, KP, yk, yk + hh, cl); k.planar([(p[0], yk + hh, p[1]) for p in KP], 'koruna_ram', (0, 1, 0)); prism(b.l, KP, yk, yk + hh, cl)
        RP = offset(KP, 0.25); prism(k, RP, yk + hh - 0.4, yk + hh, 'koruna_ram')   # златният пръстен
        yk += hh
    ph = 4.0; k.cone(0, zc, yk, yk + ph, 2.0, 2.4, 8, 'koruna', rot=math.pi / 8); yk += ph
    sh = H - 0.5 - yk
    for mm in (b.m, b.l): mm.box(-0.25, 0.25, yk - 0.5, yk + sh, zc - 0.25, zc + 0.25, 'zlato', skip='ny')   # шпилът
    b.avia_light(0, yk + sh, zc)
    for (x, z) in S_[3][::2]: b.avia_light(x, yt, z)
    for (x, z) in S_[2][1::2]: b.avia_light(x, tops[2], z)
    return b.done(dict(lv=10, rol='небостъргач 220 м — шедьовърът: подиум, 4 стъпала, синьо-златна корона, шпил', floors=55))

NIVA = {f.__name__: f for f in (ofis_l1, ofis_l2, ofis_l3, ofis_l4, ofis_l5, ofis_l6, ofis_l7, ofis_l8, ofis_l9, ofis_l10)}
# OFFICE2 в game.js: ниво → файл (4 и 5 са разменени): ниво 4 ползва office-l5, ниво 5 — office-l4; височината на нашия е по НИВОТО
FILE_OF_LV = {1: 1, 2: 2, 3: 3, 4: 5, 5: 4, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(NIVA) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o0, o1, ex, meta = NIVA[j](); name = meta['name']
    av = [o for o in ex if o.name.startswith('avia')]; kr = [o for o in ex if o.name.startswith('koruna')]
    meta.update(tris=tris(o0) + sum(tris(a) for a in ex), lod1=tris(o1) + sum(tris(a) for a in ex), avia=len(av), koruna=bool(kr),
                zamenya=[f"office/office-l{FILE_OF_LV[meta['lv']]}"], orient='+Z = входът (улицата), основата в (0,0,0), 1 = 1 м')
    export([o0] + ex, os.path.join(OUT, name + '.glb')); export([o1] + ex, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'ofis.json')), 'w'), ensure_ascii=False, indent=1)
