# НАШИТЕ ОБЩЕСТВЕНИ СГРАДИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от
# assets/heavy/civic (cityhall, court, fire, hall-gilded, museum, opera, police, school, theatre-eu, theatre-us, water; bridge НЕ),
# assets/heavy/civic2 (fire-*, hosp-*, police-* — службите по размер) и assets/heavy/hospital/hospital.glb. 18 сгради.
# По образеца на nash_gradski.py / nash_neboster.py: параметри + сийд, един атлас (nash_atlas_obshtestveni.py) → един материал
# „nash_obshtestveni“ (нощем — нощната карта RGBA, alpha = група за гасене; nashigrad.js група obshtestveni). Детайлите са в текстурата,
# геометрията — стени от модули „ос × етаж“, колонади, фронтони, куполи, кули (гледа се отвисоко: LOD0 ~500–3 000 △; LOD1 ~150–800 △).
# Нощ: прозорците — 6 групи (m0…m5), подредени ПО ЕТАЖИ И БЛОКОВЕ от съседни оси според ролята (болница/пожарна/полиция — 24 ч,
# повечето светят до сутринта; кметство/съд/музей/училище — гаснат рано); табели, входове, гаражни врати, спешен вход, прожекторите
# по класическите фасади — винаги (alpha 1). avia_* — мигащи червени светлини (антени на кулите).
# Координати като в three (Y нагоре, входът към +Z); износ export_yup → в Blender входът е към −Y. Основата — в (0,0,0), центърът на габарита.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_obshtestveni -- blender -b --factory-startup --python nash_obshtestveni.py -- \
#       --atlas out/obshtestveni/atlas_obshtestveni.json --out out/obshtestveni/raw [--jobs all|име,име…] [--json obshtestveni.json]
#   (целият ред: ./nash_obshtestveni.sh — атлас → Blender → meshopt → webp → assets/nashi/obshtestveni)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/obshtestveni/atlas_obshtestveni.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/obshtestveni/raw')); os.makedirs(OUT, exist_ok=True)
SZ = A['size']; R = A['rects']

# ================================================================== мрежа с UV в атласа (както в nash_gradski.py)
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
    def cyl(s, x, z, y0, y1, r, n, cell, top=None, wrap=1.0):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p0, p1 = (x + r * math.cos(a0), z + r * math.sin(a0)), (x + r * math.cos(a1), z + r * math.sin(a1))
            u0, u1 = (k / n * wrap) % 1, (k / n * wrap) % 1 + wrap / n
            s.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell, (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)), u0, min(1, u1))
        if top: s.planar([(x + r * math.cos(2 * math.pi * k / n), y1, z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], top, (0, 1, 0))
    def cone(s, x, z, y0, y1, r, n, cell):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.planar([(x + r * math.cos(a0), y0, z + r * math.sin(a0)), (x + r * math.cos(a1), y0, z + r * math.sin(a1)), (x, y1, z)], cell, (math.cos(am), 0.6, math.sin(am)))
    def dome(s, x, z, y0, r, h, n, rings, cell):   # полусфера (сплескана до h): пръстени от четириъгълници + връх от триъгълници
        for j in range(rings):
            p0, p1 = math.pi / 2 * j / rings, math.pi / 2 * (j + 1) / rings
            r0, r1, y_0, y_1 = r * math.cos(p0), r * math.cos(p1), y0 + h * math.sin(p0), y0 + h * math.sin(p1)
            for k in range(n):
                a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2; pm = (p0 + p1) / 2
                out = (math.cos(am) * math.cos(pm), math.sin(pm), math.sin(am) * math.cos(pm))
                if j == rings - 1:
                    U0, U1, V0, V1 = uvr(cell, (k % 4) / 4, (k % 4 + 1) / 4, j / rings, 1)
                    s.face([(x + r0 * math.cos(a0), y_0, z + r0 * math.sin(a0)), (x + r0 * math.cos(a1), y_0, z + r0 * math.sin(a1)), (x, y0 + h, z)], [(U0, V0), (U1, V0), ((U0 + U1) / 2, V1)], out)
                else:
                    s.quad([(x + r0 * math.cos(a0), y_0, z + r0 * math.sin(a0)), (x + r0 * math.cos(a1), y_0, z + r0 * math.sin(a1)), (x + r1 * math.cos(a1), y_1, z + r1 * math.sin(a1)), (x + r1 * math.cos(a0), y_1, z + r1 * math.sin(a0))], cell, out, (k % 4) / 4, (k % 4 + 1) / 4, j / rings, (j + 1) / rings)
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
def wslab(m, p0, p1, a0, a1, y0, y1, d0, d1, cell, top=None, sides=True, front=None, bottom=None):
    o = sout(p0, p1); L = slen(p0, p1); t = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    c = [spt(p0, p1, a0, d0), spt(p0, p1, a1, d0), spt(p0, p1, a1, d1), spt(p0, p1, a0, d1)]
    m.quad([(c[3][0], y0, c[3][1]), (c[2][0], y0, c[2][1]), (c[2][0], y1, c[2][1]), (c[3][0], y1, c[3][1])], front or cell, (o[0], 0, o[1]))
    if sides:
        m.quad([(c[0][0], y0, c[0][1]), (c[3][0], y0, c[3][1]), (c[3][0], y1, c[3][1]), (c[0][0], y1, c[0][1])], cell, (-t[0], 0, -t[1]), 0, min(1, (d1 - d0) / 3))
        m.quad([(c[2][0], y0, c[2][1]), (c[1][0], y0, c[1][1]), (c[1][0], y1, c[1][1]), (c[2][0], y1, c[2][1])], cell, (t[0], 0, t[1]), 0, min(1, (d1 - d0) / 3))
    m.planar([(p[0], y1, p[1]) for p in c], top or cell, (0, 1, 0))
    if bottom: m.planar([(p[0], y0, p[1]) for p in c], bottom, (0, -1, 0))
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
PROF = {   # dark — дял на тъмните ленти етажи; v — кои групи (0 гасне последна … 5 първа) с тегла
    '24': dict(dark=0.18, v=[3, 3, 2, 2, 1, 0]),     # болница/пожарна/полиция — светят до сутринта
    'kult': dict(dark=0.3, v=[1, 2, 3, 3, 2, 1]),    # опера/театър/зала/музей — вечер
    'ured': dict(dark=0.42, v=[0, 1, 1, 2, 3, 3]),   # кметство/съд/училище — гаснат рано
}
class B:   # една сграда: LOD0 (m) + LOD1 (l), сийд, облик, профил на нощта
    def __init__(s, name, seed, st, prof, bay=3.6):
        s.name, s.seed, s.st, s.bay, s.prof = name, seed, st, bay, PROF[prof]; s.rng = random.Random(seed * 7919 + 17); s.m, s.l = M(), M(); s.avia = []
    def nb(s, L, bay=None): return max(1, round(L / (bay or s.bay)))
    def pickv(s): return s.rng.choices(range(6), weights=s.prof['v'])[0]
    def plan(s, n, nf):   # [етаж][ос] → 'mV' / 'tK': ленти от 1–2 етажа; във всяка — тъмно, цял етаж, или 1–3 блока съседни оси
        P = []; f = 0
        while f < nf:
            k = min(nf - f, s.rng.choice([1, 1, 2])); r = s.rng.random(); row = [f't{s.rng.randrange(2)}'] * n
            if r < s.prof['dark']:
                if n > 2 and s.rng.random() < 0.3: row[s.rng.randrange(n)] = f'm{s.pickv()}'   # закъснял служител
            elif r < s.prof['dark'] + 0.3: row = [f'm{s.pickv()}'] * n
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
    def fas(s, p0, p1, y0, nf, fh, st=None, cellf=None, bay=None, lod=True, a0=0.0, a1=None, blind=False):
        st = st or s.st; L = (slen(p0, p1) if a1 is None else a1) - a0; n = s.nb(L, bay); bw = L / n; P = s.plan(n, nf)
        for f in range(nf):
            for i in range(n):
                c = cellf(f, i, n) if cellf else None
                if c == '': continue
                if c is None: c = f'{st}_stena' if blind else f'{st}_{P[f][i]}'
                wrect(s.m, p0, p1, a0 + i * bw, a0 + (i + 1) * bw, y0 + f * fh, y0 + (f + 1) * fh, c)
        if lod:
            if blind: wrect(s.l, p0, p1, a0, a0 + L, y0, y0 + nf * fh, f'{st}_stena')
            else:
                for fb in range(0, nf, 4):
                    k = min(4, nf - fb)
                    for ib in range(0, n, 4):
                        j = min(4, n - ib); wrect(s.l, p0, p1, a0 + ib * bw, a0 + (ib + j) * bw, y0 + fb * fh, y0 + (fb + k) * fh, f'{st}_lod', 0, (0, j / 4), (0, k / 4))
        return n, bw
    def parter(s, p0, p1, gh, spec, lodc=None, a0=0.0, a1=None, y0=0.0):   # spec — клетка на ос; '-' — продължение на предишната (2 оси)
        L = (slen(p0, p1) if a1 is None else a1) - a0; n = len(spec); bw = L / n; i = 0
        while i < n:
            c = spec[i]; j = i + 1
            while j < n and spec[j] == '-': j += 1
            wrect(s.m, p0, p1, a0 + i * bw, a0 + j * bw, y0, y0 + gh, c); i = j
        wrect(s.l, p0, p1, a0, a0 + L, y0, y0 + gh, lodc or f'{s.st}_p0')
    def gspec(s, n, door=None, st=None, extra=None):
        st = st or s.st; sp = [f'{st}_p{s.rng.choice([0, 1, 1, 2, 2])}' for _ in range(n)]
        if door is not None: sp[door] = f'{st}_vrata'
        for k, v in (extra or {}).items(): sp[k] = v
        return sp
    def walls(s, P, gh, nf, fh, door_front=None, st=None, y0=0.0, front_spec=None, specs=None):   # всички стени на многоъгълника: партер + етажи
        st = st or s.st
        for k, sg in enumerate(segs(P)):
            n = s.nb(slen(*sg))
            sp = (specs or {}).get(k) or (front_spec if k == 0 and front_spec else s.gspec(n, door=(door_front if k == 0 and door_front is not None else None), st=st))
            s.parter(*sg, gh, sp, lodc=f'{st}_p0', y0=y0); s.fas(*sg, y0 + gh, nf, fh, st=st)
        return y0 + gh + nf * fh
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
    def hip(s, x0, x1, z0, z1, y, pitch, cell, o=0.4, lod=True, gut='korniz_tamen'):   # четирискатен (пирамида при квадрат)
        X0, X1, Z0, Z1 = x0 - o, x1 + o, z0 - o, z1 + o; rx = (X1 - X0) >= (Z1 - Z0)
        sw = (lambda p: p) if rx else (lambda p: (p[2], p[1], p[0]))
        if not rx: X0, X1, Z0, Z1 = Z0, Z1, X0, X1
        hd = (Z1 - Z0) / 2; zc = (Z0 + Z1) / 2; t = math.tan(math.radians(pitch)); yr = y + hd * t
        xa, xb = X0 + hd, X1 - hd
        if xa > xb: xa = xb = (X0 + X1) / 2
        cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        for mm in ((s.m, s.l) if lod else (s.m,)):
            for sg in (1, -1):
                ze = zc + sg * hd; pts = [sw((X0, y, ze)), sw((X1, y, ze)), sw((xb, yr, zc)), sw((xa, yr, zc))]
                if xa == xb: pts = pts[:3]
                mm.planar(pts, cell, sw((0, cp, sg * sp_)), ref=10.0)
                xe = X0 if sg < 0 else X1; xr = xa if sg < 0 else xb
                mm.planar([sw((xe, y, Z0)), sw((xe, y, Z1)), sw((xr, yr, zc))], cell, sw((sg * sp_, cp, 0)), ref=10.0)
        if o > 0.05: prism(s.m, rect(x0 - o, x1 + o, z0 - o, z1 + o), y - 0.3, y, gut)
        return yr
    def gable(s, x0, x1, z0, z1, y, h, cell, endc, lod=True):   # двускатен покрив с било по Z (фронтонът — към +Z)
        xm = (x0 + x1) / 2; k = math.atan2(h, (x1 - x0) / 2)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            mm.planar([(x0, y, z1), (x0, y, z0), (xm, y + h, z0), (xm, y + h, z1)], cell, (-math.sin(k), math.cos(k), 0), ref=10.0)
            mm.planar([(x1, y, z0), (x1, y, z1), (xm, y + h, z1), (xm, y + h, z0)], cell, (math.sin(k), math.cos(k), 0), ref=10.0)
            mm.planar([(x0, y, z1), (x1, y, z1), (xm, y + h, z1)], endc, (0, 0, 1)); mm.planar([(x1, y, z0), (x0, y, z0), (xm, y + h, z0)], endc, (0, 0, -1))
    def portico(s, xc, w, zf, d, y0, hc, ncol, roof='med', sign=None, steps=3, gold=False, ped=True):   # колонада + антаблемент (+ надпис) + фронтон, стъпала
        x0, x1 = xc - w / 2, xc + w / 2; ze = zf + d; r = min(0.6, w / ncol * 0.17)
        for k in range(steps):   # стъпалата отпред (по цялата ширина)
            sd = 0.45; s.m.box(x0 - 0.6, x1 + 0.6, 0, y0 * (k + 1) / steps, zf, ze + (steps - k) * sd, 'stalbi', skip='ny', ref=3.0)
        s.l.box(x0 - 0.6, x1 + 0.6, 0, y0, zf, ze + steps * 0.45, 'stalbi', skip='ny')
        for i in range(ncol):
            x = x0 + r + 0.3 + (w - 2 * r - 0.6) * i / (ncol - 1); s.m.cyl(x, ze - r - 0.2, y0, y0 + hc, r, 8, 'kolona')
        s.l.box(x0, x1, y0, y0 + hc, ze - 0.6, ze - 0.4, 'kolona', skip='nynzpy')
        ye = y0 + hc; eh = 1.6
        for mm in (s.m, s.l): mm.box(x0, x1, ye, ye + eh, zf, ze, 'korniz_zlato' if gold else 'friz', skip='', pz=sign or ('korniz_zlato' if gold else 'friz'), ny='kamak_svetal')
        if ped: s.gable(x0, x1, zf, ze, ye + eh, w * 0.16, roof, 'frontone')
        else:
            for mm in (s.m, s.l): mm.box(x0, x1, ye + eh, ye + eh + 0.01, zf, ze, roof, skip='nypxnxpznz')
        return ye + eh + (w * 0.16 if ped else 0)
    def sign(s, p0, p1, a0, a1, y0, y1, cell, off=0.08, lod=True):   # табела на стената (малко пред нея)
        for mm in ((s.m, s.l) if lod else (s.m,)): wrect(mm, p0, p1, a0, a1, y0, y1, cell, off)
    def roofsign(s, x0, x1, z, y, h, cell, back=True):   # табела-кутия на покрива (лицето към +Z, гърбът — към −Z)
        for mm in (s.m, s.l): mm.box(x0, x1, y, y + h, z - 0.3, z, 'metal_tamen', skip='ny', pz=cell, nz=cell if back else 'metal_tamen')
    def avia_light(s, x, y, z, r=0.35):   # отделен обект avia_* (в играта мига)
        a = M(); a.box(x - r, x + r, y, y + 2 * r, z - r, z + r, 'svet_cherv'); s.avia.append(a)
    def mast(s, x, z, y, h):
        s.m.box(x - 0.2, x + 0.2, y, y + h, z - 0.2, z + 0.2, 'metal_svetal', skip='ny'); s.avia_light(x, y + h, z)
    def bulkhead(s, x0, x1, z0, z1, y, h, st=None):
        st = st or s.st
        for mm in (s.m, s.l): mm.box(x0, x1, y, y + h, z0, z1, f'{st}_stena', ref=3.5, skip='ny', py='krov_bitum')
    def klima(s, x, z, y, n=3, dx=1.8):
        for k in range(n): s.m.box(x + k * dx, x + k * dx + 1.2, y, y + 0.9, z, z + 1.0, 'metal_svetal', skip='ny', py='klima')
    def canopy(s, x0, x1, zf, d, y, cell='beton', posts=True, lit='svet_bql'):   # козирка над вход (отдолу — светеща)
        s.m.box(x0, x1, y, y + 0.35, zf, zf + d, cell, ny=lit); s.l.box(x0, x1, y, y + 0.35, zf, zf + d, cell, skip='ny')
        if posts:
            for x in (x0 + 0.3, x1 - 0.3): s.m.cyl(x, zf + d - 0.3, 0, y, 0.15, 6, 'metal_svetal')
    def done(s, meta):
        mat = bpy.data.materials.get('nash_obshtestveni') or bpy.data.materials.new('nash_obshtestveni')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat); av = [a.obj(f'avia_{k}', mat) for k, a in enumerate(s.avia)]
        vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        for o in [o0, o1] + av: o.data.transform(Matrix.Translation((-cx_, -cy_, -mz)))
        vs = [v.co for v in o0.data.vertices] + [v.co for o in av for v in o.data.vertices]
        meta.update(name=s.name, seed=s.seed, stil=s.st, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2))
        return o0, o1, av, meta

# ================================================================== 18-те сгради
def kmetstvo():   # кметство: охра, 3 етажа, ризалит с атика „КМЕТСТВО“ и фронтон, часовникова кула с медна шатра (civic/cityhall)
    b = B('kmetstvo', 1, 'ko', 'ured'); W, D, gh, fh, nf, rz, rd = 40.0, 24.0, 4.8, 4.0, 2, 7.0, 1.6
    P = [(-W / 2, D / 2), (-rz, D / 2), (-rz, D / 2 + rd), (rz, D / 2 + rd), (rz, D / 2), (W / 2, D / 2), (W / 2, -D / 2), (-W / 2, -D / 2)]; S_ = segs(P)
    for k, sg in enumerate(S_):
        n = b.nb(slen(*sg)); b.parter(*sg, gh, b.gspec(n, door=(n // 2 if k == 2 else None)), lodc='ko_p0')
        b.fas(*sg, gh, nf, fh, cellf=(lambda f, i, n: 'ko_m0' if (f == 0 and i == n // 2) else None) if k == 2 else None)
    b.ring(P, gh - 0.15, gh + 0.25, 0.2, 'korniz_bql'); yt = gh + nf * fh; b.ring(P, yt - 0.2, yt + 0.4, 0.5, 'korniz_bql', lod=True)
    b.hip(-W / 2, W / 2, -D / 2, D / 2, yt + 0.4, 30, 'keremidi', o=0.3)
    RP = rect(-rz, rz, D / 2 - 2.0, D / 2 + rd)   # атиката на ризалита с надписа, после фронтон
    for mm in (b.m, b.l): prism(mm, RP, yt + 0.4, yt + 2.4, 'ko_stena')
    b.sign((-rz, D / 2 + rd), (rz, D / 2 + rd), 1.5, 2 * rz - 1.5, yt + 0.7, yt + 2.1, 'n_kmetstvo')
    b.gable(-rz - 0.2, rz + 0.2, D / 2 - 2.0, D / 2 + rd + 0.2, yt + 2.4, 3.2, 'keremidi', 'frontone')
    for mm in (b.m,): mm.box(-1.0, 1.0, yt + 2.9, yt + 4.4, D / 2 + rd + 0.21, D / 2 + rd + 0.25, 'e_gerb', skip='ny')
    tz = 0.0; TP = rect(-3.5, 3.5, tz - 3.5, tz + 3.5); y = yt + 0.4   # кулата (зад ризалита, по средата)
    for sg in segs(TP): b.fas(*sg, y, 3, 4.2, st='ko', bay=3.5)
    y += 12.6; b.ring(TP, y - 0.1, y + 0.4, 0.3, 'korniz_bql', lod=True); y += 0.4
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, 7.0, y, y + 4.5, 'ko_stena')
        b.sign(*sg, 1.4, 5.6, y + 0.15, y + 4.35, 'chasovnik', off=0.06)   # 4,2 × 4,2 м — квадрат (клетката е 96 × 96 → кръгъл часовник)
    y += 4.5; b.ring(TP, y - 0.1, y + 0.4, 0.4, 'korniz_bql', lod=True); y += 0.4
    b.m.cyl(0, tz, y, y + 2.5, 2.6, 8, 'ko_stena'); b.m.cone(0, tz, y + 2.5, y + 11.0, 3.0, 8, 'med'); b.m.box(-0.08, 0.08, y + 11.0, y + 13.0, tz - 0.08, tz + 0.08, 'zlato', skip='ny')
    b.l.box(-2.6, 2.6, y, y + 2.5, tz - 2.6, tz + 2.6, 'ko_stena', skip='ny'); b.l.cone(0, tz, y + 2.5, y + 11.0, 3.0, 4, 'med')
    for x in (-W / 2 + 4, W / 2 - 4): b.m.box(x - 0.5, x + 0.5, yt + 2.5, yt + 5.0, -D / 2 + 3, -D / 2 + 4, 'ko_stena', skip='ny', py='metal_tamen')
    return b.done(dict(rol='кметство', floors=3, zamenya=['civic/cityhall']))

def sad():   # съдебна палата: варовик, 3 етажа, колонада от 8 колони с фронтон и надпис, атика (civic/court)
    b = B('sad', 2, 'kl', 'ured', 3.8); W, D, gh, fh, nf = 56.0, 44.0, 5.2, 4.4, 2
    P = rect(-W / 2, W / 2, -D / 2, D / 2); yt = b.walls(P, gh, nf, fh, door_front=7)
    b.ring(P, gh - 0.2, gh + 0.3, 0.25, 'friz'); b.ring(P, yt - 0.3, yt + 0.5, 0.6, 'friz', lod=True)
    b.flat(P, yt + 0.5, 'krov_chakal'); b.parapet(P, yt + 0.5, 1.4, 'kl_stena', capc='kamak_svetal')
    ytop = b.portico(0, 30.0, D / 2, 4.5, 1.6, yt - 1.6 - 1.6 + 0.5, 8, roof='med', sign='n_sad')
    IP = rect(-9, 9, -8, 6); prism(b.m, IP, yt + 0.5, yt + 2.5, 'kl_stena'); prism(b.l, IP, yt + 0.5, yt + 2.5, 'kl_stena')   # светлинник над залата
    b.hip(-9, 9, -8, 6, yt + 2.5, 22, 'kupol_staklo', o=0.0)
    b.klima(-20, -16, yt + 0.5, 3)
    return b.done(dict(rol='съд (колони)', floors=3, zamenya=['civic/court']))

def muzei():   # музей: варовик, 2 високи етажа, колонада 6 колони, медно кубе на барабан с фенер (civic/museum)
    b = B('muzei', 3, 'kl', 'kult', 4.2); W, D, gh, fh, nf = 60.0, 58.0, 6.0, 6.0, 1
    P = rect(-W / 2, W / 2, -D / 2, D / 2); yt = b.walls(P, gh, nf, fh, door_front=7)
    b.ring(P, gh - 0.2, gh + 0.3, 0.3, 'friz'); b.ring(P, yt - 0.3, yt + 0.5, 0.7, 'friz', lod=True)
    b.flat(P, yt + 0.5, 'med'); b.parapet(P, yt + 0.5, 1.6, 'kl_stena')
    b.portico(0, 22.0, D / 2, 5.0, 1.8, yt - 1.8 - 1.6 + 0.5, 6, roof='med', sign='n_muzei')
    yd = yt + 0.5; b.m.cyl(0, -2, yd, yd + 4.5, 9.5, 16, 'kl_m1', wrap=8); b.l.cyl(0, -2, yd, yd + 4.5, 9.5, 8, 'kl_lod', wrap=2)
    b.ring(offset([(9.5 * math.cos(a), -2 + 9.5 * math.sin(a)) for a in [-2 * math.pi * k / 16 for k in range(16)]], 0), yd + 4.5, yd + 5.1, 0.5, 'friz')
    b.m.dome(0, -2, yd + 5.1, 9.6, 8.0, 16, 4, 'kupol_med'); b.l.dome(0, -2, yd + 5.1, 9.6, 8.0, 8, 2, 'kupol_med')
    b.m.cyl(0, -2, yd + 13.0, yd + 15.0, 1.6, 8, 'kl_m3'); b.m.cone(0, -2, yd + 15.0, yd + 16.5, 1.9, 8, 'med')
    return b.done(dict(rol='музей', floors=2, zamenya=['civic/museum']))

def opera():   # опера: фоайе с аркада „ОПЕРА“, зала с медно кубе, сценична кула, служебен блок отзад (civic/opera)
    b = B('opera', 4, 'kl', 'kult', 4.0); W = 84.0
    FP = rect(-30, 30, 22, 42)   # фоайето отпред (2 етажа: партер + висока аркада)
    for k, sg in enumerate(segs(FP)):
        n = b.nb(slen(*sg)); b.parter(*sg, 6.0, b.gspec(n, door=(n // 2 if k == 0 else None), extra={n // 2 - 2: 'kl_vrata', n // 2 + 2: 'kl_vrata'} if k == 0 else None))
        b.fas(*sg, 6.0, 1, 10.0, cellf=(lambda f, i, n: 'arka' if i % 3 else 'arka_t') if k == 0 else None, st='kl')
    b.ring(FP, 5.8, 6.3, 0.3, 'friz'); b.ring(FP, 15.7, 16.4, 0.7, 'friz', lod=True)
    b.flat(FP, 16.4, 'med'); for_ = segs(FP)[0]
    for mm in (b.m, b.l): prism(mm, rect(-12, 12, 37.5, 42), 16.4, 19.4, 'kl_stena')
    b.sign((-12, 42), (12, 42), 2.0, 22.0, 16.8, 19.0, 'n_opera'); b.gable(-12.2, 12.2, 37.5, 42.2, 19.4, 3.6, 'med', 'frontone')
    for x in (-27, 27): b.m.box(x - 1.4, x + 1.4, 16.4, 19.0, 39, 42, 'kl_stena', skip='ny', py='kamak_svetal'); b.m.box(x - 1.0, x + 1.0, 19.0, 20.6, 40.5, 41.5, 'zlato', skip='ny')   # статуи-стълбове
    AP = rect(-33, 33, -14, 22); yt = b.walls(AP, 6.0, 2, 6.0)   # залата
    b.ring(AP, 17.7, 18.4, 0.6, 'friz', lod=True); b.flat(AP, 18.4, 'med'); b.parapet(AP, 18.4, 1.0, 'kl_stena')
    b.m.cyl(0, 6, 18.4, 21.0, 15.0, 16, 'kl_m2', wrap=8); b.m.dome(0, 6, 21.0, 15.2, 7.0, 16, 3, 'kupol_med')
    b.l.cyl(0, 6, 18.4, 21.0, 15.0, 8, 'kl_stena'); b.l.dome(0, 6, 21.0, 15.2, 7.0, 8, 2, 'kupol_med')
    TP = rect(-18, 18, -30, -10)   # сценичната кула
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, slen(*sg), 12.6, 32.0, 'kl_stena')
    b.flat(TP, 32.0, 'lamarina'); b.parapet(TP, 32.0, 0.8, 'kl_stena')
    SP = rect(-42, 42, -46, -14); b.walls(SP, 4.6, 2, 4.0, st='kl')   # служебният блок (гримьорни, ателиета)
    b.flat(SP, 12.6, 'krov_bitum'); b.parapet(SP, 12.6, 0.8, 'kl_stena'); b.klima(-36, -40, 12.6, 4); b.klima(24, -40, 12.6, 4)
    return b.done(dict(rol='опера', floors=3, zamenya=['civic/opera']))

def teatar_eu():   # европейски театър: охра, колонада 6 колони с фронтон, червен ламаринен покрив, сценична кула (civic/theatre-eu)
    b = B('teatar_eu', 5, 'ko', 'kult', 3.8); W, D, gh, fh, nf = 60.0, 30.0, 5.4, 4.6, 2
    P = rect(-W / 2, W / 2, -D / 2, D / 2); yt = b.walls(P, gh, nf, fh, door_front=8)
    b.ring(P, gh - 0.2, gh + 0.3, 0.25, 'korniz_bql'); b.ring(P, yt - 0.3, yt + 0.5, 0.6, 'korniz_bql', lod=True)
    b.hip(-W / 2, W / 2, -D / 2, D / 2, yt + 0.5, 26, 'lamarina_cherv', o=0.3)
    b.portico(0, 20.0, D / 2, 5.0, 1.4, yt - 1.4 - 1.6 + 0.5, 6, roof='lamarina_cherv', sign='n_teatar')
    TP = rect(-11, 11, -13, 1)
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, slen(*sg), yt, 20.0, 'ko_stena')
    b.ring(TP, 19.7, 20.3, 0.4, 'korniz_bql', lod=True); b.hip(-11, 11, -13, 1, 20.3, 18, 'lamarina_cherv', o=0.2)
    return b.done(dict(rol='театър (европейски)', floors=3, zamenya=['civic/theatre-eu']))

def teatar_us():   # американски театър: червена тухла, 8 етажа, маркиза с крушки, вертикална табела „ТЕАТЪР“ (civic/theatre-us)
    b = B('teatar_us', 6, 'tu', 'kult', 3.4); W, D, gh, fh, nf = 45.0, 36.0, 5.4, 3.4, 7
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    n = b.nb(W); fs = b.gspec(n, extra={n // 2 - 1: 'tu_vrata', n // 2: 'tu_vrata', n // 2 + 1: 'tu_vrata'})
    yt = b.walls(P, gh, nf, fh, front_spec=fs)
    b.ring(P, gh - 0.1, gh + 0.3, 0.2, 'kamak_svetal'); b.ring(P, gh + 2 * fh - 0.1, gh + 2 * fh + 0.15, 0.15, 'kamak_svetal')
    b.flat(P, yt); b.parapet(P, yt, 1.2, 'tu_stena', capc='kamak_svetal')
    wslab(b.m, *f, -0.2, W + 0.2, yt - 0.4, yt + 1.4, 0.0, 0.8, 'korniz_tamen', sides=True)
    mx0, mx1 = -9.0, 9.0   # маркизата
    b.m.box(mx0, mx1, 4.0, 5.8, D / 2, D / 2 + 3.2, 'markiza', ny='svet_topl', py='metal_tamen', nz='metal_tamen'); b.l.box(mx0, mx1, 4.0, 5.8, D / 2, D / 2 + 3.2, 'markiza', skip='nz')
    b.m.box(mx0 + 1, mx1 - 1, 5.8, 7.4, D / 2 + 2.6, D / 2 + 3.0, 'metal_tamen', pz='n_teatar_us', skip='ny'); b.l.box(mx0 + 1, mx1 - 1, 5.8, 7.4, D / 2 + 2.6, D / 2 + 3.0, 'n_teatar_us', skip='nynz')
    bx = W / 2 - 4.5; b.m.box(bx - 0.35, bx + 0.35, 8.0, 21.0, D / 2, D / 2 + 3.0, 'svet_topl', px='tabela_v', nx='tabela_v', ny='metal_tamen')
    b.l.box(bx - 0.35, bx + 0.35, 8.0, 21.0, D / 2, D / 2 + 3.0, 'tabela_v', skip='ny')
    for x in (-12.0, 8.0): b.bulkhead(x, x + 4, -10, -6, yt, 3.0)
    b.m.cyl(-14, 8, yt, yt + 2.2, 0.15, 4, 'metal_tamen'); b.m.cyl(-14, 8, yt + 2.2, yt + 5.0, 1.4, 8, 'tu_stena', top='metal_tamen')   # водна кула
    return b.done(dict(rol='театър (американски)', floors=8, zamenya=['civic/theatre-us']))

def zala_zlatna():   # концертна зала „позлатена“: варовик, високи сводести прозорци, позлатено кубе с фенер, 4 ъглови кули със златни кубета (civic/hall-gilded)
    b = B('zala_zlatna', 7, 'kl', 'kult', 4.2); W, D, gh = 70.0, 58.0, 6.0
    P = rect(-W / 2, W / 2, -D / 2, D / 2)
    for k, sg in enumerate(segs(P)):
        n = b.nb(slen(*sg)); b.parter(*sg, gh, b.gspec(n, door=(n // 2 if k == 0 else None)))
        b.fas(*sg, gh, 1, 10.0, cellf=lambda f, i, n: 'arka' if (i + k) % 4 else 'arka_t')
    yt = gh + 10.0; b.ring(P, gh - 0.2, gh + 0.4, 0.3, 'korniz_zlato'); b.ring(P, yt - 0.3, yt + 0.6, 0.8, 'korniz_zlato', lod=True)
    b.flat(P, yt + 0.6, 'med'); b.parapet(P, yt + 0.6, 1.8, 'kl_stena', capc='zlato')
    b.portico(0, 30.0, D / 2, 5.5, 1.8, yt - 1.8 - 1.6 + 0.6, 8, roof='med', sign='n_zala', gold=True)
    yd = yt + 0.6; drum = [(15 * math.cos(-2 * math.pi * k / 16), 15 * math.sin(-2 * math.pi * k / 16)) for k in range(16)]
    for p0, p1 in segs(drum): wrect(b.m, p0, p1, 0, slen(p0, p1), yd, yd + 6.0, 'arka')
    b.l.cyl(0, 0, yd, yd + 6.0, 15, 8, 'kl_stena')
    b.ring(drum, yd + 6.0, yd + 6.6, 0.6, 'korniz_zlato'); b.m.dome(0, 0, yd + 6.6, 15.2, 11.0, 16, 4, 'kupol_zlato'); b.l.dome(0, 0, yd + 6.6, 15.2, 11.0, 8, 2, 'kupol_zlato')
    yl = yd + 17.6; b.m.cyl(0, 0, yl - 0.2, yl + 3.0, 2.4, 8, 'arka'); b.m.dome(0, 0, yl + 3.0, 2.6, 2.0, 8, 2, 'kupol_zlato'); b.m.box(-0.1, 0.1, yl + 5.0, yl + 7.0, -0.1, 0.1, 'zlato', skip='ny')
    b.l.box(-2.4, 2.4, yl - 0.2, yl + 4.5, -2.4, 2.4, 'zlato', skip='ny')
    for sx in (-1, 1):   # ъгловите кули
        for sz in (-1, 1):
            cx_, cz_ = sx * 36.5, sz * 30.5; TP = rect(cx_ - 3.5, cx_ + 3.5, cz_ - 3.5, cz_ + 3.5)
            for sg in segs(TP):
                for mm in (b.m, b.l): wrect(mm, *sg, 0, 7.0, 0, gh, 'kl_p0' if mm is b.m else 'kl_p0')
                b.fas(*sg, gh, 1, 14.0, cellf=lambda f, i, n: 'arka', bay=3.5)
            b.ring(TP, 19.8, 20.5, 0.5, 'korniz_zlato', lod=True); b.m.cyl(cx_, cz_, 20.5, 22.0, 3.0, 8, 'kl_stena')
            b.m.dome(cx_, cz_, 22.0, 3.2, 4.5, 8, 3, 'kupol_zlato'); b.l.cone(cx_, cz_, 20.5, 26.0, 3.4, 4, 'kupol_zlato')
            b.m.box(cx_ - 0.08, cx_ + 0.08, 26.5, 28.0, cz_ - 0.08, cz_ + 0.08, 'zlato', skip='ny')
    return b.done(dict(rol='концертна зала (позлатена)', floors=2, zamenya=['civic/hall-gilded']))

def uchilishte():   # училище: модерно бяло, Г-образно, 3 етажа + физкултурен салон, вход с козирка „УЧИЛИЩЕ“ (civic/school)
    b = B('uchilishte', 8, 'mb', 'ured', 3.6); gh, fh, nf = 4.0, 3.6, 2
    FP = rect(-30, 30, 11, 25); yt = b.walls(FP, gh, nf, fh, door_front=8)
    b.flat(FP, yt); b.parapet(FP, yt, 0.9, 'mb_stena', capc='metal_svetal')
    WP = rect(-30, -16, -25, 11)
    for k, sg in enumerate(segs(WP)):
        if k == 0: continue   # долепено до фронталното крило
        n = b.nb(slen(*sg)); b.parter(*sg, gh, b.gspec(n)); b.fas(*sg, gh, nf, fh)
    b.flat(WP, yt); b.parapet(WP, yt, 0.9, 'mb_stena', capc='metal_svetal')
    GP = rect(2, 30, -25, -3)   # салонът: висока лента прозорци горе
    for sg in segs(GP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, slen(*sg), 0, 5.5, 'mb_stena')
        b.fas(*sg, 5.5, 1, 3.0, st='ms', bay=4.0)
    b.flat(GP, 8.5, 'lamarina'); b.ring(GP, 8.3, 8.7, 0.3, 'tirkoaz')
    b.canopy(-6.0, 6.0, 25, 3.2, 3.6, cell='tirkoaz'); b.sign((-30, 25), (30, 25), 21.0, 39.0, yt - 0.2, yt + 1.6, 'n_uchilishte', off=0.12)
    for x in (-24, 10): b.klima(x, 16, yt, 3)
    b.bulkhead(-26, -21, -10, -5, yt, 3.0)
    return b.done(dict(rol='училище', floors=3, zamenya=['civic/school']))

def vodna_stancia():   # пречиствателна станция + водна кула: админ. сграда, 2 утаителя, аерационни басейни, помпена (civic/water)
    b = B('vodna_stancia', 9, 'ko', 'ured', 3.6); gh, fh = 4.2, 3.6
    AP = rect(-21, 1, 38, 53); yt = b.walls(AP, gh, 1, fh, door_front=3)
    b.ring(AP, yt - 0.2, yt + 0.3, 0.4, 'korniz_bql', lod=True); b.hip(-21, 1, 38, 53, yt + 0.3, 28, 'keremidi', o=0.3)
    b.sign((-21, 53), (1, 53), 8.0, 21.0, gh - 0.1, gh + 1.1, 'n_voda', off=0.1)
    tx, tz = 14.0, 45.0   # водната кула
    b.m.cyl(tx, tz, 0, 11.5, 1.8, 8, 'beton'); b.l.box(tx - 1.8, tx + 1.8, 0, 11.5, tz - 1.8, tz + 1.8, 'beton', skip='ny')
    b.m.cone(tx, tz, 11.5, 13.0, 5.0, 8, 'beton_tamen'); b.m.cyl(tx, tz, 13.0, 17.0, 5.2, 12, 'beton', wrap=3); b.m.cone(tx, tz, 17.0, 18.6, 5.4, 12, 'lamarina')
    b.m.cyl(tx, tz, 16.0, 16.4, 5.25, 12, 'svet_topl'); b.l.box(tx - 5.2, tx + 5.2, 12.0, 17.5, tz - 5.2, tz + 5.2, 'beton', skip='ny'); b.l.cone(tx, tz, 17.5, 18.6, 5.4, 4, 'lamarina')
    b.avia_light(tx, 18.6, tz, 0.25)
    for (x, z) in ((-10.5, 14.0), (11.0, 14.0)):   # утаителите
        b.m.cyl(x, z, 0, 2.4, 9.5, 16, 'beton', top='voda_kragla', wrap=4); b.l.cyl(x, z, 0, 2.4, 9.5, 8, 'beton', top='voda_kragla')
    BP = rect(-21, 21, -52, -6)   # аерационните басейни (3 коридора)
    for mm in (b.m, b.l): prism(mm, BP, 0, 2.2, 'beton')
    for k in range(3):
        x0 = -21 + k * 14
        for mm in (b.m, b.l): mm.planar([(x0 + 0.4, 2.0, -6.4), (x0 + 13.6, 2.0, -6.4), (x0 + 13.6, 2.0, -51.6), (x0 + 0.4, 2.0, -51.6)], 'voda_basein', (0, 1, 0))
        b.m.box(x0 + 13.6, x0 + 14.4, 0, 2.2, -51.6, -6.4, 'beton', skip='nynz')
    b.m.box(-21, 21, 2.2, 2.5, -24, -22, 'metal_svetal', ny='metal_tamen')   # пасарелката
    b.walls(rect(6, 18, 30, 37), 3.6, 0, 3.0, st='mp', door_front=1); b.flat(rect(6, 18, 30, 37), 3.6, 'lamarina')   # помпената
    return b.done(dict(rol='пречиствателна станция + водна кула', floors=2, zamenya=['civic/water']))

def pozharna_malka():   # малка пожарна: тухла, 2 гаража, керемиден покрив, кула за маркучи (civic2/fire-s1, fire-s2)
    b = B('pozharna_malka', 10, 'tu', '24', 3.4); W, D, gh, fh = 20.0, 16.0, 5.0, 3.6
    P = rect(-W / 2, W / 2, -D / 2, D / 2); yt = b.walls(P, gh, 1, fh, front_spec=['tu_vrata', 'gar_cherv', 'gar_cherv', 'tu_p0'])
    b.sign((-W / 2, D / 2), (W / 2, D / 2), 5.4, 14.6, gh + 0.05, gh + 1.0, 'n_pozharna', off=0.1)
    b.sign((-W / 2, D / 2), (W / 2, D / 2), 15.6, 17.4, gh + 1.3, gh + 3.1, 'e_pozhar', off=0.08)
    b.ring(P, yt - 0.2, yt + 0.3, 0.35, 'kamak_svetal', lod=True); b.hip(-W / 2, W / 2, -D / 2, D / 2, yt + 0.3, 28, 'keremidi', o=0.3)
    TP = rect(-W / 2 - 4, -W / 2, -D / 2, -D / 2 + 4)   # кулата за маркучи (до сградата, отзад вляво)
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, 4.0, 0, 15.0, 'kula_prozorci' if mm is b.m else 'tu_stena')
    b.ring(TP, 14.8, 15.3, 0.3, 'kamak_svetal'); b.hip(-W / 2 - 4, -W / 2, -D / 2, -D / 2 + 4, 15.3, 40, 'lamarina_cherv', o=0.3)
    b.m.box(W / 2 - 0.6, W / 2 - 0.2, 3.2, 3.8, D / 2, D / 2 + 0.4, 'svet_cherv')
    return b.done(dict(rol='пожарна малка', floors=2, zamenya=['civic2/fire-s1', 'civic2/fire-s2']))

def pozharna_sredna():   # средна пожарна: бетон, гаражна зала с 4 врати + администрация 3 етажа + кула (civic2/fire-m1, civic/fire)
    b = B('pozharna_sredna', 11, 'mp', '24', 3.6); D = 24.0
    GP = rect(-16, 6, -D / 2, D / 2)
    b.parter(*segs(GP)[0], 6.0, ['gar_cherv'] * 4, lodc='gar_cherv')
    for sg in segs(GP)[1:]:
        for mm in (b.m, b.l): wrect(mm, *sg, 0, slen(*sg), 0, 6.0, 'mp_stena')
    for mm in (b.m, b.l): wrect(mm, *segs(GP)[2], 0, slen(*segs(GP)[2]), 6.0, 7.6, 'mp_stena')
    for sg in (segs(GP)[0], segs(GP)[1], segs(GP)[3]):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, slen(*sg), 6.0, 7.6, 'cherven')
    b.flat(GP, 7.6, 'krov_bitum'); b.parapet(GP, 7.6, 0.6, 'cherven', capc='metal_svetal')
    b.sign(*segs(GP)[0], 4.0, 18.0, 6.2, 7.4, 'n_pozharna', off=0.06)
    AP = rect(6, 16, -D / 2, D / 2); yt = b.walls(AP, 4.0, 2, 3.5, door_front=1)
    b.flat(AP, yt); b.parapet(AP, yt, 0.9, 'mp_stena', capc='metal_svetal'); b.sign(*segs(AP)[0], 2.5, 7.5, yt - 0.2, yt + 0.8 + 1.2, 'e_pozhar', off=0.08)
    TP = rect(12, 16, -D / 2, -D / 2 + 4)
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, 4.0, yt, 17.0, 'mp_stena')
    b.flat(TP, 17.0, 'cherven'); b.parapet(TP, 17.0, 0.6, 'cherven')
    b.m.box(-16, 6, 6.2, 6.4, D / 2, D / 2 + 1.6, 'cherven', ny='svet_bql')
    b.klima(-12, -6, 7.6, 3)
    return b.done(dict(rol='пожарна средна', floors=3, zamenya=['civic2/fire-m1', 'civic/fire']))

def pozharna_golyama():   # голяма пожарна: тухла, 6 гаража, 2 етажа над тях, кула за маркучи 22 м (civic2/fire-l1b)
    b = B('pozharna_golyama', 12, 'tu', '24', 3.6); W, D, gh, fh, nf = 40.0, 28.0, 5.6, 3.6, 2
    P = rect(-W / 2, W / 2, -D / 2, D / 2)
    yt = b.walls(P, gh, nf, fh, front_spec=['tu_vrata'] + ['gar_cherv'] * 6 + ['tu_vrata'])
    b.ring(P, gh - 0.1, gh + 0.4, 0.3, 'kamak_svetal'); b.ring(P, yt - 0.2, yt + 0.4, 0.45, 'kamak_svetal', lod=True)
    b.flat(P, yt + 0.4, 'krov_bitum'); b.parapet(P, yt + 0.4, 1.0, 'tu_stena', capc='kamak_svetal')
    b.sign(*segs(P)[0], 11.0, 29.0, yt + 0.5, yt + 1.4, 'n_pozharna', off=0.12); b.sign(*segs(P)[0], 18.6, 21.4, yt - 3.0, yt - 0.2, 'e_pozhar', off=0.08)
    b.m.box(-W / 2, W / 2, gh + 0.05, gh + 0.25, D / 2, D / 2 + 1.4, 'kamak_svetal', ny='svet_bql')
    TP = rect(W / 2 - 6, W / 2, -D / 2, -D / 2 + 6)
    for sg in segs(TP):
        for mm in (b.m, b.l): wrect(mm, *sg, 0, 6.0, yt + 0.4, 21.0, 'kula_prozorci' if mm is b.m else 'tu_stena')
    b.ring(TP, 20.8, 21.4, 0.35, 'kamak_svetal'); b.hip(W / 2 - 6, W / 2, -D / 2, -D / 2 + 6, 21.4, 38, 'lamarina_cherv', o=0.3)
    b.bulkhead(-14, -9, -8, -3, yt + 0.4, 3.0); b.klima(-4, -10, yt + 0.4, 4)
    return b.done(dict(rol='пожарна голяма', floors=3, zamenya=['civic2/fire-l1b']))

def bolnica(name, seed, W, D, nf, wing=None, tower=None, zam=(), rol=''):   # болница: бяло, спешен вход с козирка, червен кръст, „БОЛНИЦА“
    b = B(name, seed, 'mb', '24', 3.6); gh, fh = 4.6, 3.5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W); fs = b.gspec(n, door=n // 3, extra={n - 3: 'spesh', n - 2: '-'})
    yt = b.walls(P, gh, nf, fh, front_spec=fs)
    b.flat(P, yt); b.parapet(P, yt, 1.0, 'mb_stena', capc='metal_svetal')
    bw = W / n; b.canopy(-W / 2 + (n - 3) * bw - 0.5, -W / 2 + (n - 1) * bw + 0.5, D / 2, 5.0, 3.8, cell='bql', lit='svet_bql')
    b.m.box(-W / 2 + (n - 3) * bw - 0.5, -W / 2 + (n - 1) * bw + 0.5, 4.15, 4.9, D / 2 + 4.9, D / 2 + 5.0, 'cherven', pz='svet_cherv', skip='ny')
    if wing:
        WP = rect(*wing); yw = b.walls(WP, gh, nf - 2, fh); b.flat(WP, yw); b.parapet(WP, yw, 1.0, 'mb_stena', capc='metal_svetal')
    top = yt
    if tower:
        TP = rect(*tower[:4]); y2 = yt
        for sg in segs(TP): b.fas(*sg, yt, tower[4], 3.6, st='ms')
        y2 = yt + tower[4] * 3.6; b.flat(TP, y2, 'krov_chakal'); b.parapet(TP, y2, 1.2, 'ms_stena', capc='metal_svetal'); top = y2
        hx, hz = (tower[0] + tower[1]) / 2, (tower[2] + tower[3]) / 2 - 1.0
        for mm in (b.m, b.l): mm.box(hx - 6.5, hx + 6.5, y2 + 1.2, y2 + 1.6, hz - 6.5, hz + 6.5, 'beton', py='heli')
        b.avia_light(tower[1] - 0.6, y2 + 1.2, tower[3] - 0.6); b.avia_light(tower[0] + 0.6, y2 + 1.2, tower[2] + 0.6)
        b.roofsign(tower[0] + 4, tower[1] - 4, tower[3] - 0.4, y2 - 0.6 + 2.6, 2.2, 'n_bolnica')
        b.sign((tower[0], tower[3]), (tower[1], tower[3]), (tower[1] - tower[0]) / 2 - 1.8, (tower[1] - tower[0]) / 2 + 1.8, y2 - 4.6, y2 - 1.0, 'e_krast', off=0.1)
    else:
        b.roofsign(-W / 4, W / 4, D / 2 - 0.4, yt + 1.0, 1.8, 'n_bolnica')
        b.sign(*segs(P)[0], W - 3.6, W - 0.6, yt - 3.2, yt - 0.2, 'e_krast', off=0.1)
    b.klima(-W / 2 + 2, -D / 2 + 2, yt, 3); b.bulkhead(W / 2 - 7, W / 2 - 3, -D / 2 + 2, -D / 2 + 6, yt, 3.0)
    return b.done(dict(rol=rol, floors=nf + 1 + (tower[4] if tower else 0), zamenya=list(zam)))
def bolnica_malka(): return bolnica('bolnica_malka', 13, 28.0, 16.0, 2, zam=['civic2/hosp-s1', 'civic2/hosp-s2'], rol='болница малка')
def bolnica_sredna(): return bolnica('bolnica_sredna', 14, 40.0, 20.0, 4, wing=(-20, -6, -30, -10), zam=['civic2/hosp-m1', 'civic2/hosp-m2'], rol='болница средна')
def bolnica_golyama(): return bolnica('bolnica_golyama', 15, 48.0, 40.0, 2, tower=(-14, 10, -14, 8, 7), zam=['civic2/hosp-l1', 'civic2/hosp-l2', 'hospital/hospital'], rol='болница голяма')

def policia_malka():   # малък участък: бетон, 2 етажа, синя лента, „ПОЛИЦИЯ“ + емблема, синя лампа (civic2/police-s1, police-s2)
    b = B('policia_malka', 16, 'mp', '24', 3.6); W, D, gh, fh = 22.0, 16.0, 4.2, 3.4
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W); yt = b.walls(P, gh, 1, fh, front_spec=b.gspec(n, door=n // 2, extra={0: 'gar_sin'}))
    for mm in (b.m, b.l): prism(mm, P, yt, yt + 1.2, 'sin')
    b.flat(P, yt + 1.2); b.ring(P, yt + 1.1, yt + 1.4, 0.1, 'metal_svetal')
    b.sign(*segs(P)[0], 6.5, 15.5, yt + 0.1, yt + 1.1, 'n_policia', off=0.06); b.sign(*segs(P)[0], 16.2, 18.0, gh + 1.0, gh + 2.8, 'e_policia', off=0.08)
    bw = W / n; b.canopy(-W / 2 + (n // 2) * bw - 1.0, -W / 2 + (n // 2 + 1) * bw + 1.0, D / 2, 2.4, 3.4, cell='sin', posts=False)
    b.m.box(-W / 2 + (n // 2 + 1) * bw + 0.6, -W / 2 + (n // 2 + 1) * bw + 1.1, 2.4, 3.0, D / 2, D / 2 + 0.5, 'svet_sin')
    b.klima(-6, -5, yt + 1.2, 3); b.mast(W / 2 - 2, -D / 2 + 2, yt + 1.2, 6.0)
    return b.done(dict(rol='полиция малка', floors=2, zamenya=['civic2/police-s1', 'civic2/police-s2']))

def policia_sredna():   # среден участък: класически, варовик, 3 етажа, ъглови павилиони с шистови покриви, „ПОЛИЦИЯ“ на атиката (civic2/police-m1, civic/police)
    b = B('policia_sredna', 17, 'kl', '24', 3.8); W, D, gh, fh, nf = 42.0, 26.0, 5.0, 4.0, 2
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W); yt = b.walls(P, gh, nf, fh, front_spec=b.gspec(n, door=n // 2), specs={1: b.gspec(b.nb(D), extra={1: 'gar_sin', 2: 'gar_sin'})})
    b.ring(P, gh - 0.2, gh + 0.3, 0.25, 'friz'); b.ring(P, yt - 0.3, yt + 0.4, 0.55, 'friz', lod=True)
    b.hip(-W / 2 + 6, W / 2 - 6, -D / 2, D / 2, yt + 0.4, 32, 'shist', o=0.2)
    for sx in (-1, 1):   # ъгловите павилиони (по-високи с 1,6 м, пирамидални покриви)
        x0, x1 = (W / 2 - 6, W / 2) if sx > 0 else (-W / 2, -W / 2 + 6); PP = rect(x0, x1, -D / 2, D / 2)
        for mm in (b.m, b.l): prism(mm, PP, yt + 0.4, yt + 2.0, 'kl_stena')
        b.ring(PP, yt + 1.9, yt + 2.4, 0.4, 'friz'); b.hip(x0, x1, -D / 2, D / 2, yt + 2.4, 40, 'shist', o=0.3)
    CP = rect(-6, 6, D / 2 - 1, D / 2 + 0.6)   # средата: атика с надписа и емблема
    for mm in (b.m, b.l): prism(mm, CP, yt + 0.4, yt + 3.0, 'kl_stena')
    b.sign((-6, D / 2 + 0.6), (6, D / 2 + 0.6), 1.0, 11.0, yt + 0.8, yt + 2.6, 'n_policia'); b.m.box(-6, 6, yt + 3.0, yt + 3.2, D / 2 - 1, D / 2 + 0.8, 'kamak_svetal', skip='ny')
    b.sign(*segs(P)[0], W / 2 - 1.0, W / 2 + 1.0, gh + 0.6, gh + 2.6, 'e_policia', off=0.08)
    b.m.box(2.3, 2.8, 2.6, 3.2, D / 2, D / 2 + 0.5, 'svet_sin'); b.m.box(-2.8, -2.3, 2.6, 3.2, D / 2, D / 2 + 0.5, 'svet_sin')
    return b.done(dict(rol='полиция средна', floors=3, zamenya=['civic2/police-m1', 'civic/police']))

def policia_golyama():   # главна дирекция: бетонен подиум 2 етажа с гаражи + стъклена кула 7 етажа, надпис на короната, антена (civic2/police-l1b, police-l2)
    b = B('policia_golyama', 18, 'mp', '24', 3.6); W, D, gh, fh = 46.0, 34.0, 4.6, 3.6
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W)
    yt = b.walls(P, gh, 1, fh, front_spec=b.gspec(n, door=n // 2, extra={n // 2 - 1: 'mp_p0', n // 2 + 1: 'mp_p0'}), specs={1: ['gar_sin'] * 4 + b.gspec(b.nb(D) - 4)})
    b.flat(P, yt, 'zelen_krov'); b.parapet(P, yt, 1.0, 'mp_stena', capc='metal_svetal')
    b.canopy(-8, 8, D / 2, 4.0, 4.0, cell='sin', posts=True); b.sign(*segs(P)[0], 15.0, 31.0, gh + 0.2, gh + 1.4, 'n_policia', off=0.1)
    TP = rect(-14, 10, -14, 8); y2 = yt + 7 * 3.6
    for sg in segs(TP): b.fas(*sg, yt, 7, 3.6, st='ms')
    b.flat(TP, y2, 'krov_chakal'); b.parapet(TP, y2, 1.4, 'ms_stena', capc='metal_svetal')
    b.roofsign(-9, 5, 7.6, y2 + 1.4, 2.4, 'n_policia'); b.sign((-14, 8), (10, 8), 10.5, 13.5, yt + 1.0, yt + 4.0, 'e_policia', off=0.1)
    b.m.box(-14, 10, y2 - 0.4, y2 - 0.1, 8, 8.3, 'svet_sin', skip='ny')   # синя светеща лента по короната
    b.mast(-11, -11, y2, 9.0); b.bulkhead(0, 6, -12, -7, y2, 3.0, st='ms'); b.klima(-8, -12, y2, 3)
    return b.done(dict(rol='полиция голяма', floors=9, zamenya=['civic2/police-l1b', 'civic2/police-l2']))

SGRADI = {f.__name__: f for f in (kmetstvo, sad, muzei, opera, teatar_eu, teatar_us, zala_zlatna, uchilishte, vodna_stancia, pozharna_malka, pozharna_sredna,
                                  pozharna_golyama, bolnica_malka, bolnica_sredna, bolnica_golyama, policia_malka, policia_sredna, policia_golyama)}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(SGRADI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o0, o1, av, meta = SGRADI[j](); name = meta['name']
    meta.update(tris=tris(o0) + sum(tris(a) for a in av), lod1=tris(o1) + sum(tris(a) for a in av), avia=len(av))
    export([o0] + av, os.path.join(OUT, name + '.glb')); export([o1] + av, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'obshtestveni.json')), 'w'), ensure_ascii=False, indent=1)
