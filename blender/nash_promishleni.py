# НАШИТЕ ПРОМИШЛЕНИ СГРАДИ И СКЛАДОВЕ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от
# assets/heavy/industry (sf-indbuilding, sf-indset, sf-oldwarehouse, sf-solar, sf-warehouses, sf-watertower, sf-windturbine),
# assets/heavy/ind (factory, ind-decay, ind-heritage — НЕ crane-swan, crane-yellow, forklift: техниката остава) и assets/heavy/wh2
# (wh-l1 … wh-l10 — складът на играча по нива: 5 наши размера, всяко ниво → наш склад по растящ размер).
# По образеца на nash_obshtestveni.py: параметри + сийд, един атлас (nash_atlas_promishleni.py) → един материал „nash_promishleni“
# (нощем — нощната карта RGBA, alpha = група за гасене). Детайлите са в текстурата; геометрията — стени от модули „ос × етаж“,
# назъбени/сводести покриви, комини, силози, цистерни, рампи (гледа се отвисоко: LOD0 ~500–3 000 △; LOD1 ~150–800 △).
# Нощ: прозорците на цеховете — 6 групи (m0…m5) по етажи и блокове според ролята (заводът — на смени, светят до сутринта; складовете —
# повечето тъмни; изоставеният — почти всичко тъмно); прожекторите по рампите/дворовете, лампите над вратите, табелите и логото —
# винаги (alpha 255). avia_* — червени мигащи (комини, турбината, водните кули, силозите).
# Подвижни/служебни части: `perki` (перките на турбината, отделен обект с pivot в главината — оста е Z в three, играта ги върти),
# празни възли `Smoke_<i>` на върха на комините на завода (factory.js пуска дима от тях — както при свалената factory.glb).
# Координати като в three (Y нагоре, лицето към +Z); износ export_yup → в Blender лицето е към −Y. Основата — в (0,0,0), центърът на габарита.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_promishleni -- blender -b --factory-startup --python nash_promishleni.py -- \
#       --atlas out/promishleni/atlas_promishleni.json --out out/promishleni/raw [--jobs all|име,име…] [--json promishleni.json]
#   (целият ред: ./nash_promishleni.sh — атлас → Blender → meshopt → webp → assets/nashi/promishleni)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/promishleni/atlas_promishleni.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/promishleni/raw')); os.makedirs(OUT, exist_ok=True)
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
    def frustum(s, x, z, y0, y1, r0, r1, n, cell, wrap=1.0, top=None, v=(0, 1)):   # пресечен конус (комини, кули); r0 = r1 → цилиндър
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            u0 = (k / n * wrap) % 1; u1 = u0 + wrap / n
            s.quad([(x + r0 * math.cos(a0), y0, z + r0 * math.sin(a0)), (x + r0 * math.cos(a1), y0, z + r0 * math.sin(a1)), (x + r1 * math.cos(a1), y1, z + r1 * math.sin(a1)), (x + r1 * math.cos(a0), y1, z + r1 * math.sin(a0))],
                   cell, (math.cos(am), (r0 - r1) / max(0.01, y1 - y0), math.sin(am)), u0, min(1, u1), v[0], v[1])
        if top: s.planar([(x + r1 * math.cos(2 * math.pi * k / n), y1, z + r1 * math.sin(2 * math.pi * k / n)) for k in range(n)], top, (0, 1, 0))
    def cyl(s, x, z, y0, y1, r, n, cell, top=None, wrap=1.0): s.frustum(x, z, y0, y1, r, r, n, cell, wrap, top)
    def cone(s, x, z, y0, y1, r, n, cell):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.planar([(x + r * math.cos(a0), y0, z + r * math.sin(a0)), (x + r * math.cos(a1), y0, z + r * math.sin(a1)), (x, y1, z)], cell, (math.cos(am), 0.6, math.sin(am)))
    def diskz(s, cx, cy, z0, z1, r, n, cell, cap=None):   # цилиндър с ос по Z (колела на шахтовата кула, главината)
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.quad([(cx + r * math.cos(a0), cy + r * math.sin(a0), z0), (cx + r * math.cos(a1), cy + r * math.sin(a1), z0), (cx + r * math.cos(a1), cy + r * math.sin(a1), z1), (cx + r * math.cos(a0), cy + r * math.sin(a0), z1)], cell, (math.cos(am), math.sin(am), 0))
        for z, o in ((z0, -1), (z1, 1)): s.planar([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n)], cap or cell, (0, 0, o))
    def beam(s, a, b, t, cell, caps=False):   # греда с квадратно сечение t × t от a до b (крака, подпори, конвейер)
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); up = Vector((0, 1, 0)) if abs(d.y) < 0.95 else Vector((1, 0, 0))
        u = d.cross(up).normalized() * t / 2; v = d.cross(u).normalized() * t / 2
        C = [u + v, -u + v, -u - v, u - v]
        for i in range(4):
            p, q = C[i], C[(i + 1) % 4]; out = (p + q).normalized()
            s.quad([tuple(a + p), tuple(a + q), tuple(b + q), tuple(b + p)], cell, tuple(out), 0, 1, 0, min(1, (b - a).length / 8))
        if caps: s.planar([tuple(b + c) for c in C], cell, tuple(d))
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
PROF = {   # dark — дял на тъмните ленти етажи; v — кои групи (0 гасне последна … 5 първа) с тегла
    '24': dict(dark=0.15, v=[3, 3, 2, 2, 1, 0]),       # заводът — на смени, светят до сутринта
    'stari': dict(dark=0.4, v=[1, 1, 2, 2, 2, 2]),     # старият завод/склад (ателиета, офиси) — вечер
    'sklad': dict(dark=0.5, v=[0, 1, 1, 2, 3, 3]),     # складовете — повечето тъмни, гаснат рано
    'ruina': dict(dark=0.93, v=[0, 0, 0, 0, 1, 1]),    # изоставеният — почти всичко тъмно (пазачът)
}
class B:   # една сграда: LOD0 (m) + LOD1 (l), сийд, облик, профил на нощта; avia_*, perki, празни възли
    def __init__(s, name, seed, st, prof, bay=6.0):
        s.name, s.seed, s.st, s.bay, s.prof = name, seed, st, bay, PROF[prof]; s.rng = random.Random(seed * 7919 + 17); s.m, s.l = M(), M(); s.avia = []; s.empties = []; s.perki = None; s.hub = None
    def nb(s, L, bay=None): return max(1, round(L / (bay or s.bay)))
    def pickv(s): return s.rng.choices(range(6), weights=s.prof['v'])[0]
    def plan(s, n, nf):   # [етаж][ос] → 'mV' / 'tK': ленти от 1–2 етажа; във всяка — тъмно, цял етаж, или 1–3 блока съседни оси
        P = []; f = 0
        while f < nf:
            k = min(nf - f, s.rng.choice([1, 1, 2])); r = s.rng.random(); row = [f't{s.rng.randrange(2)}'] * n
            if r < s.prof['dark']:
                if n > 2 and s.rng.random() < 0.3: row[s.rng.randrange(n)] = f'm{s.pickv()}'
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
    def parter(s, p0, p1, gh, spec, lodc=None, a0=0.0, a1=None, y0=0.0):   # spec — клетка на ос; '-' — продължение на предишната
        L = (slen(p0, p1) if a1 is None else a1) - a0; n = len(spec); bw = L / n; i = 0
        while i < n:
            c = spec[i]; j = i + 1
            while j < n and spec[j] == '-': j += 1
            wrect(s.m, p0, p1, a0 + i * bw, a0 + j * bw, y0, y0 + gh, c); i = j
        wrect(s.l, p0, p1, a0, a0 + L, y0, y0 + gh, lodc or f'{s.st}_p2')
    def gspec(s, n, door=None, st=None, extra=None):
        st = st or s.st; sp = [f'{st}_p{s.rng.choice([0, 1, 2, 2])}' for _ in range(n)]
        if door is not None: sp[door] = f'{st}_vrata'
        for k, v in (extra or {}).items(): sp[k % n] = v
        return sp
    def walls(s, P, gh, nf, fh, st=None, y0=0.0, specs=None, bay=None, upper=None):   # всички стени: партер + етажи; specs {сегмент: списък}; upper {сегмент: cellf}
        st = st or s.st
        for k, sg in enumerate(segs(P)):
            n = s.nb(slen(*sg), bay)
            sp = (specs or {}).get(k) or s.gspec(n, st=st)
            s.parter(*sg, gh, sp, lodc=f'{st}_p2', y0=y0)
            if nf: s.fas(*sg, y0 + gh, nf, fh, st=st, bay=bay, cellf=(upper or {}).get(k))
        return y0 + gh + nf * fh
    def flat(s, poly, y, cell='krov_bitum', ref=12.0, lod=True):
        s.m.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
        if lod: s.l.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
    def ring(s, poly, y0, y1, o, cell, lod=False):   # корниз/пояс
        pp = offset(poly, o); prism(s.m, pp, y0, y1, cell)
        for i, (p0, p1) in enumerate(segs(poly)):
            i0, i1 = pp[i], pp[(i + 1) % len(pp)]; s.m.planar([(p0[0], y1, p0[1]), (p1[0], y1, p1[1]), (i1[0], y1, i1[1]), (i0[0], y1, i0[1])], cell, (0, 1, 0))
        if lod: prism(s.l, pp, y0, y1, cell)
    def parapet(s, poly, y, h, cell, t=0.3, capc='metal_svetal', lod=True):
        inn = offset(poly, -t)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            prism(mm, poly, y, y + h, cell)
            if mm is s.m:
                for p0, p1 in segs(inn): o = sout(p0, p1); mm.quad([(p1[0], y, p1[1]), (p0[0], y, p0[1]), (p0[0], y + h, p0[1]), (p1[0], y + h, p1[1])], cell, (-o[0], 0, -o[1]), 0, 1, 0, 0.3)
                for (a, b), (c, d) in zip(segs(poly), segs(inn)): mm.planar([(a[0], y + h, a[1]), (b[0], y + h, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1])], capc, (0, 1, 0))
    def gable(s, x0, x1, z0, z1, y, h, cell, endc, lod=True, o=0.3):   # двускатен, било по Z (фронтонът — към +Z)
        xm = (x0 + x1) / 2; k = math.atan2(h, (x1 - x0) / 2); X0, X1 = x0 - o, x1 + o; yo = y - o * math.tan(k)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            mm.planar([(X0, yo, z1 + o), (X0, yo, z0 - o), (xm, y + h, z0 - o), (xm, y + h, z1 + o)], cell, (-math.sin(k), math.cos(k), 0), ref=10.0)
            mm.planar([(X1, yo, z0 - o), (X1, yo, z1 + o), (xm, y + h, z1 + o), (xm, y + h, z0 - o)], cell, (math.sin(k), math.cos(k), 0), ref=10.0)
            mm.planar([(x0, y, z1), (x1, y, z1), (xm, y + h, z1)], endc, (0, 0, 1)); mm.planar([(x1, y, z0), (x0, y, z0), (xm, y + h, z0)], endc, (0, 0, -1))
    def gable_x(s, x0, x1, z0, z1, y, h, cell, endc, lod=True, o=0.3):   # двускатен, било по X (стрехите към ±Z)
        zm = (z0 + z1) / 2; k = math.atan2(h, (z1 - z0) / 2); Z0, Z1 = z0 - o, z1 + o; yo = y - o * math.tan(k)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            mm.planar([(x0 - o, yo, Z1), (x1 + o, yo, Z1), (x1 + o, y + h, zm), (x0 - o, y + h, zm)], cell, (0, math.cos(k), math.sin(k)), ref=10.0)
            mm.planar([(x1 + o, yo, Z0), (x0 - o, yo, Z0), (x0 - o, y + h, zm), (x1 + o, y + h, zm)], cell, (0, math.cos(k), -math.sin(k)), ref=10.0)
            mm.planar([(x1, y, z1), (x1, y, z0), (x1, y + h, zm)], endc, (1, 0, 0)); mm.planar([(x0, y, z0), (x0, y, z1), (x0, y + h, zm)], endc, (-1, 0, 0))
    def shed(s, x0, x1, z0, z1, y, n, h, roofc='lamarina', glassc='shed_staklo', endc='pa_stena'):   # назъбен покрив (shed): стъклата към +Z; LOD1 — плосък на y + h/2
        d = (z1 - z0) / n
        for k in range(n):
            za, zb = z0 + k * d, z0 + (k + 1) * d
            s.m.planar([(x0, y, za), (x1, y, za), (x1, y + h, zb), (x0, y + h, zb)], roofc, (0, d, -h), ref=10.0)
            s.m.quad([(x0, y, zb), (x1, y, zb), (x1, y + h, zb), (x0, y + h, zb)], glassc, (0, 0, 1), 0, min(1, (x1 - x0) / 16))
            s.m.planar([(x0, y, za), (x0, y, zb), (x0, y + h, zb)], endc, (-1, 0, 0)); s.m.planar([(x1, y, zb), (x1, y, za), (x1, y + h, zb)], endc, (1, 0, 0))
        s.l.planar([(x0, y + h / 2, z1), (x1, y + h / 2, z1), (x1, y + h / 2, z0), (x0, y + h / 2, z0)], roofc, (0, 1, 0), ref=10.0)
        for mm in (s.l,): prism(mm, rect(x0, x1, z0, z1), y, y + h / 2, endc)
    def barrel(s, x0, x1, z0, z1, y, h, n, cell, endc, lod=True):   # сводест покрив по X
        zm, r = (z0 + z1) / 2, (z1 - z0) / 2
        for mm, nn in ((s.m, n), (s.l, max(2, n // 2))) if lod else ((s.m, n),):
            pts = [(zm + r * math.cos(math.pi * k / nn), y + h * math.sin(math.pi * k / nn)) for k in range(nn + 1)]
            for (za, ya), (zb, yb) in zip(pts, pts[1:]):
                mm.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], cell, (0, (ya + yb) / 2 - y + 0.01, ((za + zb) / 2 - zm) / r * h), 0, min(1, (x1 - x0) / 12))
            mm.planar([(x1, p[1], p[0]) for p in pts], endc, (1, 0, 0)); mm.planar([(x0, p[1], p[0]) for p in pts], endc, (-1, 0, 0))
    def sign(s, p0, p1, a0, a1, y0, y1, cell, off=0.08, lod=True):   # табела на стената (малко пред нея)
        for mm in ((s.m, s.l) if lod else (s.m,)): wrect(mm, p0, p1, a0, a1, y0, y1, cell, off)
    def roofsign(s, x0, x1, z, y, h, cell, back=True):   # табела-кутия на покрива (лицето към +Z)
        for mm in (s.m, s.l): mm.box(x0, x1, y, y + h, z - 0.3, z, 'metal_tamen', skip='ny', pz=cell, nz=cell if back else 'metal_tamen')
        for x in (x0 + 0.5, x1 - 0.5): s.m.beam((x, y - 0.01, z - 0.15), (x, y - 0.01 - 0.0, z - 1.6), 0.15, 'metal_tamen')
    def avia_light(s, x, y, z, r=0.35):   # отделен обект avia_* (в играта мига)
        a = M(); a.box(x - r, x + r, y, y + 2 * r, z - r, z + r, 'svet_cherv'); s.avia.append(a)
    def klima(s, x, z, y, n=3, dx=1.8):
        for k in range(n): s.m.box(x + k * dx, x + k * dx + 1.2, y, y + 0.9, z, z + 1.0, 'metal_svetal', skip='ny', py='klima')
    def canopy(s, x0, x1, zf, d, y, cell='metal_svetal', lit='svet_bql', posts=False):   # козирка над рампите (отдолу — светеща)
        s.m.box(x0, x1, y, y + 0.35, zf, zf + d, cell, ny=lit); s.l.box(x0, x1, y, y + 0.35, zf, zf + d, cell, skip='ny')
        if posts:
            for x in (x0 + 0.3, x1 - 0.3): s.m.beam((x, 0, zf + d - 0.3), (x, y, zf + d - 0.3), 0.25, 'metal_tamen')
    def wall_lamp(s, x, y, z, nz=(0, 0, 1)):   # прожектор на стената (лицето — към двора, светещо)
        s.m.box(x - 0.4, x + 0.4, y, y + 0.35, z, z + 0.6, 'metal_tamen', skip='', ny='svet_natrii')
    def pole(s, x, z, h=10.0, lods=False, r=7.0):   # стълб с два прожектора + петно светлина на асфалта (alpha 255)
        s.m.beam((x, 0, z), (x, h, z), 0.3, 'metal_svetal')
        for dx in (-0.8, 0.8): s.m.box(x + dx - 0.45, x + dx + 0.45, h - 0.1, h + 0.35, z - 0.35, z + 0.35, 'metal_tamen', ny='svet_natrii')
        s.ground(x - r, x + r, z - r, z + r, 'dvor_svet', lod=lods)
    def ground(s, x0, x1, z0, z1, cell, y=0.08, lod=False):
        for mm in ((s.m, s.l) if lod else (s.m,)): mm.planar([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], cell, (0, 1, 0))
    def empty(s, name, x, y, z): s.empties.append((name, (x, y, z)))
    def done(s, meta):
        mat = bpy.data.materials.get('nash_promishleni') or bpy.data.materials.new('nash_promishleni')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat); av = [a.obj(f'avia_{k}', mat) for k, a in enumerate(s.avia)]
        pk = s.perki.obj('perki', mat) if s.perki else None
        vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        sh = Vector((-cx_, -cy_, -mz))
        for o in [o0, o1] + av: o.data.transform(Matrix.Translation(sh))
        ex = []
        if pk:   # pivot в главината: мрежата — около началото, обектът — в главината
            hb = T(s.hub) + sh; pk.data.transform(Matrix.Translation(-T(s.hub))); pk.location = hb
        for nm, p in s.empties:
            e = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(e); e.location = T(p) + sh; e.empty_display_size = 1.0; ex.append(e)
        vs = [v.co for v in o0.data.vertices] + [v.co for o in av for v in o.data.vertices] + ([pk.location + v.co for v in pk.data.vertices] if pk else [])
        meta.update(name=s.name, seed=s.seed, stil=s.st, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2))
        if pk: meta['perki'] = dict(pivot=[round(pk.location.x, 2), round(pk.location.z, 2), round(-pk.location.y, 2)], os='z')   # в координатите на three
        if ex: meta['dim'] = [dict(name=e.name, pos=[round(e.location.x, 2), round(e.location.z, 2), round(-e.location.y, 2)]) for e in ex]
        return o0, o1, av + ([pk] if pk else []) + ex, meta

# ================================================================== сградите
def zavod_komini():   # завод: цех с назъбен покрив, администрация „ЗАВОД“, котелно с два червено-бели комина 52 м, цистерни, тръбен мост (ind/factory, sf-indset)
    b = B('zavod_komini', 1, 'pa', '24', 6.0); gh, fh = 5.0, 4.5
    HP = rect(-31, 17, -30, 14); n = b.nb(48)
    front = b.gspec(n, extra={4: 'rolna_siva', 5: 'rolna_siva'}); side = b.gspec(b.nb(44), extra={1: 'rolna_siva', 4: 'pa_vrata'})
    yt = b.walls(HP, gh, 2, fh, specs={0: front, 3: side}); b.parapet(HP, yt, 0.6, 'pa_stena', lod=False)
    b.shed(-31, 17, -30, 14, yt, 6, 3.4)
    AP = rect(-31, -9, 14, 26); ya = b.walls(AP, 4.0, 3, 3.5, st='bt', specs={0: b.gspec(b.nb(22), st='bt', door=1, extra={0: 'bt_p0', 2: 'bt_p0'})})   # администрацията
    b.flat(AP, ya); b.parapet(AP, ya, 0.9, 'bt_stena'); b.roofsign(-28, -12, 25.7, ya + 0.9, 2.7, 'n_zavod'); b.klima(-27, 16, ya, 3)
    BP = rect(6.5, 31, 14, 26); yb = b.walls(BP, 5.0, 3, 4.5, specs={0: b.gspec(b.nb(24.5), extra={1: 'rolna_siva'})})   # котелното
    b.flat(BP, yb, 'krov_beton'); b.parapet(BP, yb, 0.6, 'pa_stena')
    SP = rect(17, 31, -30, 14)   # двор с цистерните (зад котелното)
    for (tx, tz) in ((24, -22), (24, -9)):
        b.m.cyl(tx, tz, 0, 13, 5.0, 12, 'tsisterna', wrap=2); b.m.cone(tx, tz, 13, 14.6, 5.0, 12, 'metal_svetal'); b.l.cyl(tx, tz, 0, 13, 5.0, 6, 'tsisterna', top='metal_svetal')
        b.m.box(tx - 5.6, tx + 5.6, 0, 0.6, tz - 5.6, tz + 5.6, 'beton', skip='ny')
    b.m.beam((17, 11, -22), (19.2, 11, -22), 0.8, 'metal_svetal'); b.m.beam((17, 11, -9), (19.2, 11, -9), 0.8, 'metal_svetal')   # тръбите към цеха
    b.m.beam((24, 14.6, -9), (24, 16.5, 9), 0.7, 'metal_svetal'); b.m.beam((24, 14.6, -22), (24, 14.6, -9), 0.7, 'metal_svetal')
    for k, (kx, kz) in enumerate(((13.0, 20.0), (25.0, 20.0))):   # комините: от покрива на котелното до 52 м, конус, 2 площадки, avia, Smoke_
        b.m.frustum(kx, kz, yb, 52.0, 2.5, 1.6, 12, 'komin_cb', wrap=2); b.l.frustum(kx, kz, yb, 52.0, 2.5, 1.6, 6, 'komin_cb', wrap=2)
        for yy in (38.0, 49.0): b.m.frustum(kx, kz, yy, yy + 0.5, 2.8 - (yy - yb) / (52 - yb) * 0.9, 2.8 - (yy - yb) / (52 - yb) * 0.9, 12, 'metal_tamen')
        b.m.cyl(kx, kz, 51.9, 52.2, 1.6, 12, 'metal_tamen', top='metal_tamen')
        b.avia_light(kx + 1.7, 50.0, kz, 0.3); b.avia_light(kx - 1.6, 38.6, kz, 0.3); b.empty(f'Smoke_{k}', kx, 52.4, kz)
    for x in (-24, -12, 0, 10): b.m.box(x, x + 2.4, yt + 3.4, yt + 4.6, -20, -17.6, 'metal_svetal', skip='ny', py='klima')   # вентилацията на цеха
    b.ground(-8.5, 6, 14.2, 22, 'dvor_svet'); b.wall_lamp(-1.0, 5.6, 14.0); b.wall_lamp(-6.0, 5.6, 14.0)
    return b.done(dict(rol='завод с комини (цехове, котелно)', floors=3, zamenya=['ind/factory', 'industry/sf-indset']))

def zavod_tuhlen():   # стар тухлен завод (наследство): дълго хале с високи прозорци, керемиден покрив с фенер, машинна зала + шахтова кула с колела, тухлен комин (ind/ind-heritage, sf-indbuilding)
    b = B('zavod_tuhlen', 2, 'tu', 'stari', 4.6); gh, fh = 5.0, 5.0
    HP = rect(-31, 15, -13, 13); n = b.nb(46)
    yt = b.walls(HP, gh, 2, fh, specs={0: b.gspec(n, extra={n // 2: 'tu_porta', 2: 'tu_vrata'}), 2: b.gspec(n, extra={3: 'tu_porta'})})
    b.ring(HP, yt - 0.3, yt + 0.2, 0.25, 'beton_tamen', lod=True)
    b.gable_x(-31, 15, -13, 13, yt + 0.2, 6.5, 'keremidi_star', 'tu_stena')
    LP = rect(-24, 8, -2.2, 2.2); y2 = yt + 0.2 + 6.5 * (1 - 2.2 / 13) - 0.2   # фенерът по билото
    for sg in segs(LP): b.fas(*sg, y2, 1, 2.4, bay=4.0)
    b.gable_x(-24, 8, -2.2, 2.2, y2 + 2.4, 1.0, 'lamarina', 'tu_stena')
    b.sign(*segs(HP)[0], 17.0, 31.0, 13.4, 15.0, 'n_fabrika', off=0.06)
    EP = rect(17, 31, -13, -1); ye = b.walls(EP, 4.0, 1, 5.0, specs={0: b.gspec(b.nb(14), door=1)})   # машинната зала (отзад)
    b.ring(EP, ye - 0.2, ye + 0.2, 0.2, 'beton_tamen'); b.gable_x(17, 31, -13, -1, ye + 0.2, 3.0, 'keremidi_star', 'tu_stena')
    hx, hz, top = 24.0, 6.0, 30.0   # шахтовата кула (отпред): стоманено А от 4 крака, хоризонтални връзки, подпора към залата, площадка, два колела
    for dz in (-3.0, 3.0):
        for sx in (-1, 1):
            b.m.beam((hx + sx * 5, 0, hz + dz), (hx + sx * 1.2, top, hz + dz * 0.5), 0.6, 'metal_tamen'); b.l.beam((hx + sx * 5, 0, hz + dz), (hx + sx * 1.2, top, hz + dz * 0.5), 0.8, 'metal_tamen')
        for yy in (8.0, 16.0, 23.0): f_ = yy / top; b.m.beam((hx - 5 + 3.8 * f_, yy, hz + dz * (1 - 0.5 * f_)), (hx + 5 - 3.8 * f_, yy, hz + dz * (1 - 0.5 * f_)), 0.3, 'metal_tamen')
    b.m.beam((hx, top - 1, hz - 1.2), (hx, ye + 2.2, -4.0), 0.6, 'metal_tamen')
    b.m.box(hx - 2.0, hx + 2.0, top - 0.3, top + 0.4, hz - 2.4, hz + 2.4, 'metal_tamen'); b.l.box(hx - 2.0, hx + 2.0, top - 0.3, top + 0.4, hz - 2.4, hz + 2.4, 'metal_tamen', skip='ny')
    for z in (-1.3, 1.3): b.m.diskz(hx, top + 2.6, hz + z - 0.25, hz + z + 0.25, 2.6, 12, 'cherven', cap='ruzhda')
    b.l.diskz(hx, top + 2.6, hz - 1.6, hz + 1.6, 2.6, 6, 'cherven', cap='ruzhda')
    b.avia_light(hx, top + 5.3, hz, 0.3)
    b.m.box(hx - 1.6, hx + 1.6, 0, 3.2, hz - 1.6, hz + 1.6, 'tu_stena', skip='ny', py='krov_beton')   # устието на шахтата
    b.m.frustum(-26, -9.5, 0, 36.0, 1.9, 1.15, 10, 'komin_tuhla', wrap=2); b.l.frustum(-26, -9.5, 0, 36.0, 1.9, 1.15, 5, 'komin_tuhla', wrap=2)   # тухленият комин
    b.m.frustum(-26, -9.5, 35.0, 36.0, 1.35, 1.35, 10, 'beton_tamen', top='metal_tamen'); b.avia_light(-26, 36.0, -9.5, 0.28)
    return b.done(dict(rol='стар тухлен завод (наследство, шахтова кула)', floors=3, zamenya=['ind/ind-heritage', 'industry/sf-indbuilding']))

def zavod_ruina():   # изоставен завод: занемарена тухла, счупени стъкла, ръждив покрив с дупки, пропаднал покрив на пристройката, полусрутена стена, отломки, трева (ind/ind-decay)
    b = B('zavod_ruina', 3, 'dz', 'ruina', 5.6); gh, fh = 5.0, 6.0
    HP = rect(-18, 10, -15, 15)
    yt = b.walls(HP, gh, 1, fh, specs={0: b.gspec(b.nb(28), extra={1: 'rolna_ruzhda', 3: 'dz_vrata'}), 1: b.gspec(b.nb(30), extra={2: 'rolna_ruzhda'})})
    b.gable(-18, 10, -15, 15, yt, 4.5, 'lamarina_ruzhda', 'dz_stena')
    AX0, AX1, AZ0, AZ1, ah = 10.0, 18.0, -15.0, 6.0, 8.0   # пристройката: покривът е пропаднал (две плоскости към ниско било), предната стена — назъбена
    for sg in segs(rect(AX0, AX1, AZ0, AZ1))[1:3]: b.parter(*sg, 4.0, b.gspec(b.nb(slen(*sg))), y0=0.0); b.fas(*sg, 4.0, 1, ah - 4.0)
    fz = AZ1; jag = [(AX1, 0), (AX1, ah - 0.5), (16.4, ah - 2.2), (15.0, ah - 1.4), (13.6, 3.2), (12.0, 4.4), (AX0, 3.0), (AX0, 0)]
    for mm in (b.m, b.l): mm.planar([(p[0], p[1], fz) for p in jag], 'dz_stena', (0, 0, 1))
    mz = (AZ0 + AZ1) / 2; b.m.planar([(AX0, ah - 0.4, AZ0), (AX1, ah, AZ0), (AX1, ah - 3.4, mz), (AX0, ah - 3.0, mz)], 'lamarina_ruzhda', (0, 1, 0.6))
    b.m.planar([(AX0, ah - 3.0, mz), (AX1, ah - 3.4, mz), (AX1, ah - 1.8, fz - 2.0), (AX0, 3.0, fz - 2.0)], 'lamarina_ruzhda', (0, 1, -0.4))
    b.l.planar([(AX0, ah - 2, AZ0), (AX1, ah - 2, AZ0), (AX1, ah - 2, fz), (AX0, ah - 2, fz)], 'lamarina_ruzhda', (0, 1, 0))
    b.m.planar([(AX0, 0.05, fz - 2.0), (AX1, 0.05, fz - 2.0), (AX1, 0.05, AZ0 + 0.1), (AX0, 0.05, AZ0 + 0.1)], 'kupchina', (0, 1, 0))   # пода вътре (вижда се през срутеното)
    sx = AX1 - 0.01; b.m.planar([(sx, 0, fz), (sx, 0, AZ0), (sx, ah - 0.4, AZ0), (sx, ah - 0.6, fz)], 'dz_stena', (-1, 0, 0))   # вътрешната страна на стената (през дупката)
    b.m.planar([(AX0, 0, AZ0 + 0.01), (AX1, 0, AZ0 + 0.01), (AX1, ah, AZ0 + 0.01), (AX0, ah - 0.4, AZ0 + 0.01)], 'dz_stena', (0, 0, 1))
    for (px, pz, r, hh) in ((14.5, 8.5, 3.4, 1.6), (12.0, 10.5, 2.0, 0.9), (-8.0, 17.0, 1.6, 0.6)):   # купчините отломки
        b.m.cone(px, pz, 0, hh, r, 6, 'kupchina')
    b.m.frustum(-13, -11, yt, 26.0, 1.3, 1.0, 8, 'komin_tuhla', wrap=1, v=(0.25, 1)); b.l.frustum(-13, -11, yt, 26.0, 1.3, 1.0, 4, 'komin_tuhla', v=(0.25, 1))   # счупеният комин (без шапка, назъбен връх)
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8; y_ = 26.0 + (0.9 if k % 3 == 0 else 0.3 if k % 2 else -0.4)
        b.m.planar([(-13 + 1.0 * math.cos(a0), 26.0, -11 + 1.0 * math.sin(a0)), (-13 + 1.0 * math.cos(a1), 26.0, -11 + 1.0 * math.sin(a1)), (-13 + 1.0 * math.cos((a0 + a1) / 2), y_, -11 + 1.0 * math.sin((a0 + a1) / 2))], 'komin_tuhla', (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)))
    for (x0, x1, z0, z1) in ((-18.5, -12, 15.2, 19), (2, 9, 15.2, 18), (18.2, 21, -14, -2), (-21, -18.2, -10, 6)): b.ground(x0, x1, z0, z1, 'treva', y=0.07)   # трева/бурени
    b.sign(*segs(HP)[0], 8.5, 19.5, 11.4, 13.25, 'n_tekstil', off=0.05)   # избелелият надпис — на фронтона
    b.m.beam((-17, 0, 18), (-14, 1.2, 18.4), 0.12, 'ruzhda'); b.m.beam((-14, 1.2, 18.4), (-9, 0.4, 18.2), 0.12, 'ruzhda')   # паднала ограда
    return b.done(dict(rol='изоставен завод (рушащ се)', floors=2, zamenya=['ind/ind-decay']))

def kompleks():   # промишлен комплекс: 3 халета (сводесто, назъбено, ниско), офис „МАШИНОСТРОИТЕЛЕН КОМБИНАТ“, 3 силоза с конвейер (sf-indset)
    b = B('kompleks', 4, 'pa', '24', 6.0)
    AP = rect(-36, -6, -26, 4); ya = b.walls(AP, 5.0, 1, 6.0, specs={0: b.gspec(5, extra={1: 'rolna_siva', 3: 'rolna_siva'})}); b.barrel(-36.3, -5.7, -26.3, 4.3, ya, 6.0, 10, 'lamarina', 'pa_stena')
    BP = rect(-6, 24, -26, 4); yb = b.walls(BP, 5.0, 1, 4.0, specs={0: b.gspec(5, extra={2: 'rolna_siva'})}); b.shed(-6, 24, -26, 4, yb, 5, 3.0)
    CP = rect(-36, 4, 4, 22); yc = b.walls(CP, 5.0, 1, 3.2, specs={0: b.gspec(7, extra={1: 'rolna_siva', 4: 'pa_vrata'})}); b.flat(CP, yc, 'lamarina_svetl'); b.parapet(CP, yc, 0.5, 'pa_stena')
    OP = rect(4, 24, 10, 22); yo = b.walls(OP, 4.0, 2, 3.5, st='bt', specs={0: b.gspec(b.nb(20), st='bt', door=1, extra={0: 'bt_p0', 2: 'bt_p0'})})
    b.flat(OP, yo); b.parapet(OP, yo, 0.9, 'bt_stena'); b.roofsign(5.5, 22.5, 21.7, yo + 0.9, 3.0, 'n_kombinat'); b.klima(8, 12, yo, 3)
    for k, sz in enumerate((-21.0, -13.0, -5.0)):   # силозите
        b.m.cyl(30, sz, 3.0, 26.0, 3.6, 12, 'tsisterna', wrap=2); b.m.frustum(30, sz, 0.6, 3.0, 1.0, 3.6, 12, 'metal_svetal'); b.m.cone(30, sz, 26.0, 28.0, 3.6, 12, 'metal_svetal')
        b.l.cyl(30, sz, 0.6, 26.0, 3.6, 6, 'tsisterna', top='metal_svetal')
        for dx, dz in ((-2.5, -2.5), (2.5, -2.5), (-2.5, 2.5), (2.5, 2.5)): b.m.beam((30 + dx, 0, sz + dz), (30 + dx, 3.2, sz + dz), 0.4, 'metal_tamen')
    b.m.box(28.8, 31.2, 28.0, 30.2, -24, -2, 'pa_stena', skip='ny', py='lamarina'); b.l.box(28.8, 31.2, 28.0, 30.2, -24, -2, 'pa_stena', skip='ny')   # галерията над силозите
    b.m.beam((29, 29.0, -13), (24.5, yb + 3.4, -13), 1.6, 'pa_stena'); b.l.beam((29, 29.0, -13), (24.5, yb + 3.4, -13), 1.6, 'pa_stena')   # конвейерът към цеха
    b.avia_light(30, 30.2, -13, 0.3)
    for x in (-30, -18): b.m.box(x, x + 2.2, ya + 5.6, ya + 6.8, -12, -9.8, 'metal_svetal', skip='ny', py='klima')
    b.m.beam((4, 7.0, 6), (24, 7.0, 6), 0.6, 'metal_svetal')   # тръбите
    b.ground(-30, -14, 22.2, 30, 'dvor_svet'); b.wall_lamp(-29.0, 5.6, 22.0); b.wall_lamp(-15.0, 5.6, 22.0)
    return b.done(dict(rol='промишлен комплекс (няколко халета, силози)', floors=2, zamenya=['industry/sf-indset']))

def sklad_star():   # стара складова сграда: тухла, 6 етажа, стълб от товарни врати с макара, корниз, дървена водна цистерна на покрива, надпис „СКЛАД № 3“ (sf-oldwarehouse)
    b = B('sklad_star', 5, 'tu', 'stari', 4.0); gh, fh, nf = 4.5, 3.8, 5
    W, D = 24.0, 36.0; P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W); mid = n // 2
    yt = b.walls(P, gh, nf, fh, specs={0: b.gspec(n, extra={mid: 'tu_porta', 0: 'tu_vrata'}), 1: b.gspec(b.nb(D), extra={2: 'tu_porta', 6: 'tu_porta'})},
                 upper={0: lambda f, i, n_: 'tu_tovar' if i == mid else None})
    b.ring(P, gh - 0.15, gh + 0.2, 0.15, 'beton_tamen'); b.ring(P, yt - 0.3, yt + 0.6, 0.6, 'beton_tamen', lod=True)
    b.flat(P, yt + 0.6); b.parapet(P, yt + 0.6, 1.0, 'tu_stena', capc='beton')
    bw = W / n; xm = -W / 2 + (mid + 0.5) * bw; b.m.beam((xm, yt - 0.6, D / 2), (xm, yt - 0.6, D / 2 + 2.2), 0.35, 'metal_tamen', caps=True)   # гредата на макарата
    b.m.beam((xm, yt - 0.6, D / 2 + 2.0), (xm, yt - 4.0, D / 2 + 2.0), 0.05, 'metal_tamen')
    b.sign(*segs(P)[1], 6.0, 30.0, yt - 4.0, yt - 0.6, 'n_sklad3', off=0.05)
    tx, tz, ty = 4.0, -8.0, yt + 1.6   # дървената цистерна
    for dx in (-1.6, 1.6):
        for dz in (-1.6, 1.6): b.m.beam((tx + dx, yt + 0.6, tz + dz), (tx + dx, ty + 2.4, tz + dz), 0.3, 'metal_tamen')
    b.m.cyl(tx, tz, ty + 2.4, ty + 6.2, 2.6, 10, 'darvo', wrap=2); b.m.cone(tx, tz, ty + 6.2, ty + 7.8, 2.8, 10, 'metal_tamen')
    b.l.cyl(tx, tz, ty + 2.4, ty + 6.2, 2.6, 5, 'darvo'); b.l.cone(tx, tz, ty + 6.2, ty + 7.8, 2.8, 5, 'metal_tamen')
    b.m.box(-8, -4, yt + 0.6, yt + 3.2, 10, 14, 'tu_stena', skip='ny', py='krov_bitum'); b.l.box(-8, -4, yt + 0.6, yt + 3.2, 10, 14, 'tu_stena', skip='ny', py='krov_bitum')   # стълбищната будка
    for z in (D / 2 - 0.05,): b.wall_lamp(xm - 3.0, gh - 0.4, z); b.wall_lamp(xm + 3.0, gh - 0.4, z)
    return b.done(dict(rol='стара складова сграда (тухлена, 6 етажа)', floors=6, zamenya=['industry/sf-oldwarehouse']))

def logistichen():   # логистичен склад: дълго ниско хале, 12 товарни рампи с козирка и прожектори, ролетни врати отзад, остъклен офис, табела „ЛОГИСТИЧЕН ЦЕНТЪР“ (sf-warehouses)
    b = B('logistichen', 6, 'sk', 'sklad', 6.0); H, gh = 12.0, 5.0
    P = rect(-48, 48, -17, 17); n = b.nb(96)
    fr = [('rampa_otv' if b.rng.random() < 0.35 else 'rampa') if 1 <= i <= 12 else 'sk_p2' for i in range(n)]
    bk = ['rolna_sin' if i % 4 == 1 else 'sk_p2' for i in range(n)]
    yt = b.walls(P, gh, 1, H - gh, specs={0: fr, 2: bk, 1: b.gspec(b.nb(34), extra={3: 'rolna_sin'}), 3: b.gspec(b.nb(34), extra={2: 'sk_vrata'})})
    b.flat(P, yt, 'lamarina_svetl', ref=16.0); b.parapet(P, yt, 0.8, 'sk_stena')
    b.canopy(-42, 32, 17, 3.6, gh + 0.2)
    for x in range(-40, 33, 12): b.wall_lamp(x, gh + 1.6, 17.0)
    OP = rect(34, 48, 17, 24); yo = b.walls(OP, 4.0, 1, 3.6, st='bt', specs={0: ['bt_p0', 'bt_vrata', 'bt_p0'], 1: ['bt_p0'], 3: ['bt_p1']})   # офисът
    b.flat(OP, yo); b.parapet(OP, yo, 0.8, 'bt_stena')
    b.roofsign(-22, 0, 16.6, yt + 0.8, 3.7, 'n_logistika'); b.sign(*segs(OP)[0], 4.0, 10.0, yo - 2.6, yo + 0.4, 'logo', off=0.06)
    for x in (-32, -8, 16): b.klima(x, -6, yt, 3)
    for x in (-36, -12, 12): b.pole(x, 27.0, 10.0, r=6.0)   # стълбовете с прожекторите пред рампите (петната — на асфалта)
    return b.done(dict(rol='логистичен склад (рампи, камионни врати)', floors=2, zamenya=['industry/sf-warehouses']))

# ---------------------------------------------------------------- складът на играча: 5 размера (нивата 1–10 → по растящ размер)
def sklad_1():   # ниво 1: контейнер 20 фута, превърнат в склад (врати отпред, лого, лампа)
    b = B('sklad_1', 21, 'sk', 'sklad'); W, D, H = 6.1, 2.44, 2.6
    for mm in (b.m, b.l):
        mm.box(-W / 2, W / 2, 0, H, -D / 2, D / 2, 'kont_str', skip='ny', px='kont_vrata', nx='kont_vrata', py='metal_svetal')
    b.m.box(-W / 2 + 0.1, W / 2 - 0.1, H, H + 0.08, -D / 2 + 0.1, D / 2 - 0.1, 'kont_str', skip='ny', py='metal_tamen')
    b.sign(*segs(rect(-W / 2, W / 2, -D / 2, D / 2))[0], 1.9, 4.2, 0.5, 2.3, 'logo', off=0.03)
    b.m.box(-1.0, 1.0, 0, 0.14, D / 2, D / 2 + 1.2, 'beton', skip='ny')   # прагът
    b.ground(-2.6, 2.6, D / 2 + 0.1, D / 2 + 3.2, 'dvor_svet')
    return b.done(dict(rol='склад ниво 1 (контейнер)', floors=1, nivo=[1], zamenya=['wh2/wh-l1']))

def sklad(name, seed, W, D, H, docks, rolls, office, nivo, zam, rol, roof='gable', logo=2.4, sign=False):   # нивата 2–10: светли панели, ролетки/рампи, офис, лого
    b = B(name, seed, 'sk', 'sklad'); gh = min(5.0, H - 1.2); P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W)
    fr = ['sk_p2'] * n
    for i in rolls: fr[i % n] = 'rolna_sin'
    for i in docks: fr[i % n] = 'rampa' if (i + seed) % 3 else 'rampa_otv'
    if office: fr[0] = 'sk_vrata'; fr[1 % n] = 'sk_p0' if fr[1 % n] == 'sk_p2' else fr[1 % n]
    side = b.gspec(b.nb(D), extra={0: 'sk_p0'} if office else None)
    fh = H - gh; up = (lambda f, i, n_: 'sk_stena') if fh < 3.0 else None
    yt = b.walls(P, gh, 1, fh, specs={0: fr, 1: side, 3: side, 2: ['sk_p2'] * b.nb(W)}, upper={0: up, 1: up, 2: up, 3: up})
    if roof == 'gable': b.gable_x(-W / 2, W / 2, -D / 2, D / 2, yt, D * 0.08, 'lamarina', 'sk_stena')
    else: b.flat(P, yt, 'lamarina_svetl' if W > 30 else 'lamarina', ref=14.0); b.parapet(P, yt, 0.7, 'sk_stena')
    f0 = segs(P)[0]
    if logo:   # мястото за логото (светеща кутия): горе на фасадата, вдясно
        ly = yt - logo - 0.4 if fh >= 3 else gh + 0.2; b.sign(*f0, W - logo - 1.0, W - 1.0, max(gh + 0.1, ly), max(gh + 0.1, ly) + logo, 'logo', off=0.08)
    if sign: b.sign(*f0, 1.0, 1.0 + sign * 6, yt - sign - 0.3, yt - 0.3, 'n_sklad', off=0.08)
    if docks: b.canopy(-W / 2 + (min(docks) % n) * W / n - 0.6, -W / 2 + (max(docks) % n + 1) * W / n + 0.6, D / 2, 3.2, gh + 0.2)
    for i in list(docks) + list(rolls): b.wall_lamp(-W / 2 + ((i % n) + 0.5) * W / n, gh + (0.9 if docks and i in docks else 0.4), D / 2)
    if office and W > 30:   # офисен блок на 2 етажа в предния ляв ъгъл (по-нисък от халето)
        OP = rect(-W / 2 - 7, -W / 2, D / 2 - 10, D / 2); yo = b.walls(OP, 3.6, 1, 3.4, st='bt', specs={0: ['bt_vrata', 'bt_p0'], 3: ['bt_p0', 'bt_p1']}); b.flat(OP, yo); b.parapet(OP, yo, 0.6, 'bt_stena')
    if W > 20: b.klima(-W / 4, -D / 4, yt + (0 if roof != 'gable' else D * 0.04), 2 if W < 40 else 4)
    b.ground(-W / 2 + 1, W / 2 - 1, D / 2 + 0.1, D / 2 + min(6, 1 + W / 8), 'dvor_svet', lod=False)
    return b.done(dict(rol=rol, floors=1, nivo=nivo, zamenya=zam))
def sklad_2(): return sklad('sklad_2', 22, 14.0, 8.0, 6.0, [], [1], True, [2, 3], ['wh2/wh-l2', 'wh2/wh-l3'], 'склад ниво 2–3 (малък)', logo=2.0)
def sklad_3(): return sklad('sklad_3', 23, 22.0, 13.0, 8.5, [], [1, 2], True, [4], ['wh2/wh-l4'], 'склад ниво 4 (среден)', logo=2.8, sign=1.4)
def sklad_4(): return sklad('sklad_4', 24, 34.0, 18.0, 10.0, [2, 3, 4], [1], True, [5, 6, 7], ['wh2/wh-l5', 'wh2/wh-l6', 'wh2/wh-l7'], 'склад ниво 5–7 (голям, рампи)', roof='flat', logo=3.6, sign=1.8)
def sklad_5(): return sklad('sklad_5', 25, 50.0, 22.0, 12.0, [2, 3, 4, 5, 6], [1, 7], True, [8, 9, 10], ['wh2/wh-l8', 'wh2/wh-l9', 'wh2/wh-l10'], 'склад ниво 8–10 (разпределителен център)', roof='flat', logo=5.0, sign=2.2)

# ---------------------------------------------------------------- енергетика и вода
def _solar_table(b, x, z, w=10.0, d=4.2, tilt=25.0, y0=0.8, lod=True):   # маса с модули, наклонена към +Z
    t = math.radians(tilt); dz = d * math.cos(t); y1 = y0 + d * math.sin(t); z0, z1 = z - dz / 2, z + dz / 2
    for mm, full in ((b.m, True), (b.l, False)) if lod else ((b.m, True),):
        mm.quad([(x - w / 2, y1, z0), (x + w / 2, y1, z0), (x + w / 2, y0, z1), (x - w / 2, y0, z1)], 'solar', (0, math.cos(t), math.sin(t)), 0, 1, 0, 1)
        if full:
            mm.quad([(x - w / 2, y1 - 0.12, z0), (x + w / 2, y1 - 0.12, z0), (x + w / 2, y0 - 0.12, z1), (x - w / 2, y0 - 0.12, z1)], 'metal_svetal', (0, -math.cos(t), -math.sin(t)))
            mm.quad([(x - w / 2, y1 - 0.12, z0), (x + w / 2, y1 - 0.12, z0), (x + w / 2, y1, z0), (x - w / 2, y1, z0)], 'metal_svetal', (0, 0, -1))
            for px in (x - w / 2 + 0.8, x + w / 2 - 0.8): mm.beam((px, 0, z0 + 0.3), (px, y1 - 0.2, z0 + 0.3), 0.14, 'metal_tamen'); mm.beam((px, 0, z1 - 0.3), (px, y0 - 0.2, z1 - 0.3), 0.14, 'metal_tamen')
def solaren_panel():   # една маса соларни модули (8 × 2) на стойки — играта ги нарежда на редици (sf-solar)
    b = B('solaren_panel', 31, 'sk', 'sklad'); _solar_table(b, 0, 0)
    return b.done(dict(rol='соларна маса (модули на стойки)', floors=0, zamenya=['industry/sf-solar']))
def solaren_park():   # соларен парк: 5 реда × 3 маси, инвертор, ограда (за индустриалните зони — нов, не заменя свален)
    b = B('solaren_park', 32, 'sk', 'sklad')
    for r in range(5):
        for c in range(3): _solar_table(b, -11.0 + c * 11.0, -14.0 + r * 7.0)
    b.m.box(14.5, 17.5, 0, 2.4, -2, 1.5, 'bt_stena', skip='ny', py='metal_svetal', pz='rolna_siva'); b.l.box(14.5, 17.5, 0, 2.4, -2, 1.5, 'bt_stena', skip='ny')   # инверторът
    FP = rect(-17.5, 19, -18, 15.5)
    for p0, p1 in segs(FP):   # оградата — двустранна (вижда се и отвътре)
        for sgn in (1, -1): a_, b_ = (p0, p1) if sgn > 0 else (p1, p0); wrect(b.m, a_, b_, 0, slen(a_, b_), 0, 2.0, 'ograda')
    b.ground(-17.5, 19, -18, 15.5, 'chakal', y=0.05)
    b.pole(17.0, 13.5, 6.0)
    return b.done(dict(rol='соларен парк (5 реда маси, ограда)', floors=0, zamenya=[]))

def vyatarna_turbina():   # вятърна турбина: кула 70 м, гондола, перки 3 × 28 м (обект `perki`, pivot в главината, ос Z), 2 avia на гондолата (sf-windturbine)
    b = B('vyatarna_turbina', 33, 'sk', 'sklad'); hub = (0.0, 70.0, 3.4)
    b.m.frustum(0, 0, 0, 68.6, 2.3, 1.35, 12, 'turbina', wrap=2); b.l.frustum(0, 0, 0, 68.6, 2.3, 1.35, 6, 'turbina', wrap=2)
    b.m.cyl(0, 0, 0, 0.6, 3.4, 12, 'beton', top='beton'); b.m.frustum(0, 0, 0.6, 3.2, 2.32, 2.3, 12, 'zhalt_cheren')
    for mm in (b.m, b.l): mm.box(-1.7, 1.7, 68.4, 71.9, -6.5, 2.6, 'turbina', skip='')
    b.m.box(-1.0, 1.0, 66.6, 68.4, 1.0, 1.5, 'metal_tamen', skip='ny')
    b.avia_light(-1.0, 71.9, -5.5, 0.3); b.avia_light(1.0, 71.9, -5.5, 0.3)
    pk = M(); hx, hy, hz = hub
    pk.diskz(hx, hy, 2.6, 4.4, 1.5, 10, 'turbina')
    for k in range(10):   # носът на главината (конус напред, +Z)
        a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        pk.planar([(hx + 1.5 * math.cos(a0), hy + 1.5 * math.sin(a0), 4.4), (hx + 1.5 * math.cos(a1), hy + 1.5 * math.sin(a1), 4.4), (hx, hy, 6.4)], 'turbina', (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.8))
    for k in range(3):   # перките: заострени плоски греди в равнината XY (z ≈ 3,4), леко усукани
        a = math.pi / 2 + 2 * math.pi * k / 3; ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        L, r0 = 28.0, 1.2; root = [(hx + ux * r0, hy + uy * r0)]; tip = (hx + ux * (r0 + L), hy + uy * (r0 + L))
        wr, wt, mid = 1.1, 0.25, 0.3   # полуширина в основата/върха; задният ръб е по-широк в първата третина
        P0 = (hx + ux * r0 + px * wr * 0.6, hy + uy * r0 + py * wr * 0.6); P1 = (hx + ux * (r0 + L * mid) + px * wr * 1.4, hy + uy * (r0 + L * mid) + py * wr * 1.4)
        P2 = (tip[0] + px * wt, tip[1] + py * wt); P3 = (tip[0] - px * wt * 0.6, tip[1] - py * wt * 0.6); P4 = (hx + ux * (r0 + L * mid) - px * wr * 0.6, hy + uy * (r0 + L * mid) - py * wr * 0.6)
        P5 = (hx + ux * r0 - px * wr * 0.6, hy + uy * r0 - py * wr * 0.6)
        outline = [P0, P1, P2, P3, P4, P5]
        for zz, o in ((3.6, 1), (3.2, -1)): pk.planar([(p[0], p[1], zz) for p in outline], 'turbina', (0, 0, o))
        cxb, cyb = sum(p[0] for p in outline) / 6, sum(p[1] for p in outline) / 6
        for p, q in segs(outline): pk.quad([(p[0], p[1], 3.2), (q[0], q[1], 3.2), (q[0], q[1], 3.6), (p[0], p[1], 3.6)], 'turbina', ((p[0] + q[0]) / 2 - cxb, (p[1] + q[1]) / 2 - cyb, 0))
    b.perki = pk; b.hub = hub
    return b.done(dict(rol='вятърна турбина (перки — обект perki)', floors=0, zamenya=['industry/sf-windturbine']))

def vodna_kula_metal():   # стоманена водна кула: 4 наклонени крака с кръстосани връзки, цилиндричен резервоар с конусен покрив, площадка, avia (sf-watertower)
    b = B('vodna_kula_metal', 34, 'sk', 'sklad'); ty = 22.0
    C = [(-5, -5), (5, -5), (5, 5), (-5, 5)]; Ct = [(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)]
    for (x0, z0), (x1, z1) in zip(C, Ct): b.m.beam((x0, 0, z0), (x1, ty, z1), 0.6, 'metal_tamen'); b.l.beam((x0, 0, z0), (x1, ty, z1), 0.8, 'metal_tamen')
    lv = [0.0, 7.5, 15.0, ty]
    for i in range(4):
        (a0, c0), (a1, c1) = (C[i], Ct[i]), (C[(i + 1) % 4], Ct[(i + 1) % 4])
        P = lambda c, ct, y: (c[0] + (ct[0] - c[0]) * y / ty, y, c[1] + (ct[1] - c[1]) * y / ty)
        for y_a, y_b in zip(lv, lv[1:]):
            b.m.beam(P(a0, c0, y_a), P(a1, c1, y_b), 0.22, 'metal_tamen'); b.m.beam(P(a1, c1, y_a), P(a0, c0, y_b), 0.22, 'metal_tamen')
        b.m.beam(P(a0, c0, 15.0), P(a1, c1, 15.0), 0.3, 'metal_tamen')
    b.m.cyl(0, 0, 0, ty, 0.6, 6, 'metal_svetal')   # тръбата
    b.m.cyl(0, 0, ty - 0.4, ty, 6.2, 16, 'metal_tamen', top='metal_tamen'); b.m.cyl(0, 0, ty, ty + 7.5, 5.4, 16, 'tsisterna', wrap=3)
    b.m.cone(0, 0, ty + 7.5, ty + 10.0, 5.6, 16, 'lamarina'); b.m.frustum(0, 0, ty - 2.2, ty, 2.0, 5.4, 16, 'tsisterna')
    b.l.cyl(0, 0, ty - 0.4, ty + 7.5, 5.6, 8, 'tsisterna'); b.l.cone(0, 0, ty + 7.5, ty + 10.0, 5.6, 8, 'lamarina')
    b.m.cyl(0, 0, ty + 0.4, ty + 0.7, 5.42, 16, 'svet_natrii')   # лампите под ръба на резервоара (светят винаги)
    b.avia_light(0, ty + 10.0, 0, 0.3)
    b.ground(-6.5, 6.5, -6.5, 6.5, 'dvor_svet')
    return b.done(dict(rol='водна кула (стоманена, на крака)', floors=0, zamenya=['industry/sf-watertower']))
def vodna_kula_beton():   # бетонна водна кула „гъба“: стълб, разширяваща се чаша, резервоар с пояс прозорчета, avia (sf-watertower — 2-ри вариант)
    b = B('vodna_kula_beton', 35, 'bt', 'sklad'); y0 = 24.0
    b.m.cyl(0, 0, 0, y0, 2.4, 12, 'komin_beton', wrap=2); b.l.cyl(0, 0, 0, y0, 2.4, 6, 'komin_beton')
    b.m.box(-0.9, 0.9, 0, 2.4, 2.3, 2.7, 'beton', pz='bt_vrata', skip='ny')
    b.m.frustum(0, 0, y0, y0 + 4.0, 2.4, 7.2, 16, 'beton'); b.m.cyl(0, 0, y0 + 4.0, y0 + 9.5, 7.2, 16, 'beton', wrap=4)
    b.m.cyl(0, 0, y0 + 6.4, y0 + 7.2, 7.25, 16, 'svet_topl'); b.m.frustum(0, 0, y0 + 9.5, y0 + 11.2, 7.4, 3.0, 16, 'beton_tamen', top='beton_tamen')
    b.l.frustum(0, 0, y0, y0 + 4.0, 2.4, 7.2, 8, 'beton'); b.l.cyl(0, 0, y0 + 4.0, y0 + 9.5, 7.2, 8, 'beton'); b.l.frustum(0, 0, y0 + 9.5, y0 + 11.2, 7.4, 3.0, 8, 'beton_tamen', top='beton_tamen')
    b.m.beam((0, y0 + 11.2, 0), (0, y0 + 14.0, 0), 0.2, 'metal_svetal'); b.avia_light(0, y0 + 14.0, 0, 0.3)
    b.ground(-5, 5, -5, 5, 'dvor_svet')
    return b.done(dict(rol='водна кула (бетонна „гъба“)', floors=0, zamenya=['industry/sf-watertower']))

SGRADI = {f.__name__: f for f in (zavod_komini, zavod_tuhlen, zavod_ruina, kompleks, sklad_star, logistichen, sklad_1, sklad_2, sklad_3, sklad_4, sklad_5,
                                  solaren_panel, solaren_park, vyatarna_turbina, vodna_kula_metal, vodna_kula_beton)}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else 0
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(SGRADI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o0, o1, extra, meta = SGRADI[j](); name = meta['name']
    ex = sum(tris(a) for a in extra)
    meta.update(tris=tris(o0) + ex, lod1=tris(o1) + ex, avia=sum(1 for a in extra if a.name.startswith('avia')))
    export([o0] + extra, os.path.join(OUT, name + '.glb')); export([o1] + extra, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'promishleni.json')), 'w'), ensure_ascii=False, indent=1)
