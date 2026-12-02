# НАШИТЕ ГРАДСКИ СГРАДИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от assets/heavy/blocks2
# (pp-townhouse, pp-brown, pp-green, pp-redcorner, pp-burhouse, pp-sfhouse, pp-apart, pp-bigbld, townhouse, brickshop, midwest, brooklyn,
#  lenox, n1st, washst, montgomery, hirise, nyhirise, office1, office3, office4, oldbank).
# Нов модул по образеца на nash_panelki.py / nash_tyrg_sgradi.py / nashi_kashti.py: параметри + сийд, един атлас (nash_atlas_gradski.py)
# → един материал „nash_gradski“ (нощем — нощната карта, userData.winK в играта). Детайлите са в текстурата; геометрията — кутии и
# стени от модули „ос × етаж“ (гледа се отвисоко: LOD0 500–3 000 △, високите до ~4 000; LOD1 150–800 △ — блокове 4 оси × 4 етажа).
# Стените се строят по многоъгълник (основата) → ъглови сгради със скосен ъгъл, еркери, отстъпени етажи.
# Координати като в three (Y нагоре, входът към +Z); износ export_yup → в Blender входът е към −Y. Основата — в (0,0,0), центърът на габарита.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_gradski -- blender -b --factory-startup --python nash_gradski.py -- \
#       --atlas out/gradski/atlas_gradski.json --out out/gradski/raw [--jobs all|име,име…] [--json gradski.json]
#   (целият ред: ./nash_gradski.sh — атлас → Blender → meshopt → webp → assets/nashi/gradski)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/gradski/atlas_gradski.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/gradski/raw')); os.makedirs(OUT, exist_ok=True)
SZ = A['size']; R = A['rects']

# ================================================================== мрежа с UV в атласа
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
    def quad(s, pts, cell, out, u0=0, u1=1, v0=0, v1=1):   # долу-ляво, долу-дясно, горе-дясно, горе-ляво (гледано отвън)
        U0, U1, V0, V1 = uvr(cell, u0, u1, v0, v1); s.face(pts, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], out)
    def planar(s, pts, cell, out, ref=None):   # многоъгълник с проекция върху равнината му (покриви, фронтони, скосени стени)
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
    def cyl(s, x, z, y0, y1, r, n, cell, top=None):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p0, p1 = (x + r * math.cos(a0), z + r * math.sin(a0)), (x + r * math.cos(a1), z + r * math.sin(a1))
            s.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell, (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)), k / n, (k + 1) / n)
        if top: s.planar([(x + r * math.cos(2 * math.pi * k / n), y1, z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], top, (0, 1, 0))
    def cone(s, x, z, y0, y1, r, n, cell):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.planar([(x + r * math.cos(a0), y0, z + r * math.sin(a0)), (x + r * math.cos(a1), y0, z + r * math.sin(a1)), (x, y1, z)], cell, (math.cos(am), 0.6, math.sin(am)))
    def obj(s, name, mat):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# ================================================================== стени по многоъгълник
# основата: списък (x, z); обходът p[i] → p[i+1] е отляво надясно, гледано отвън (правоъгълник: (x0,z1),(x1,z1),(x1,z0),(x0,z0))
def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def segs(poly): return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
def slen(p0, p1): return math.hypot(p1[0] - p0[0], p1[1] - p0[1])
def sout(p0, p1): L = slen(p0, p1); return (-(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L)   # навън (вдясно от посоката на обхода)
def spt(p0, p1, a, off=0.0):   # точка на a метра от p0, изнесена навън с off
    L = slen(p0, p1); o = sout(p0, p1); return (p0[0] + (p1[0] - p0[0]) * a / L + o[0] * off, p0[1] + (p1[1] - p0[1]) * a / L + o[1] * off)
def wrect(m, p0, p1, a0, a1, y0, y1, cell, off=0.0, u=(0, 1), v=(0, 1)):
    o = sout(p0, p1); A_, B_ = spt(p0, p1, a0, off), spt(p0, p1, a1, off)
    m.quad([(A_[0], y0, A_[1]), (B_[0], y0, B_[1]), (B_[0], y1, B_[1]), (A_[0], y1, A_[1])], cell, (o[0], 0, o[1]), u[0], u[1], v[0], v[1])
def wslab(m, p0, p1, a0, a1, y0, y1, d0, d1, cell, top=None, sides=True, front=None):   # кутия, долепена до стената (по сегмента), d0..d1 навън
    o = sout(p0, p1); L = slen(p0, p1); t = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    c = [spt(p0, p1, a0, d0), spt(p0, p1, a1, d0), spt(p0, p1, a1, d1), spt(p0, p1, a0, d1)]
    m.quad([(c[3][0], y0, c[3][1]), (c[2][0], y0, c[2][1]), (c[2][0], y1, c[2][1]), (c[3][0], y1, c[3][1])], front or cell, (o[0], 0, o[1]))   # лицето
    if sides:
        m.quad([(c[0][0], y0, c[0][1]), (c[3][0], y0, c[3][1]), (c[3][0], y1, c[3][1]), (c[0][0], y1, c[0][1])], cell, (-t[0], 0, -t[1]), 0, min(1, (d1 - d0) / 3))
        m.quad([(c[2][0], y0, c[2][1]), (c[1][0], y0, c[1][1]), (c[1][0], y1, c[1][1]), (c[2][0], y1, c[2][1])], cell, (t[0], 0, t[1]), 0, min(1, (d1 - d0) / 3))
    m.planar([(p[0], y1, p[1]) for p in c], top or cell, (0, 1, 0))
def prism(m, poly, y0, y1, cell, top=None, ref=None, bottom=False):   # изтеглен многоъгълник (корнизи, кули, атики)
    for p0, p1 in segs(poly):
        o = sout(p0, p1); L = slen(p0, p1)
        m.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell, (o[0], 0, o[1]), 0, min(1, L / ref) if ref else 1, 0, min(1, (y1 - y0) / ref) if ref else 1)
    if top: m.planar([(p[0], y1, p[1]) for p in poly], top, (0, 1, 0), ref=ref)
    if bottom: m.planar([(p[0], y0, p[1]) for p in poly], top or cell, (0, -1, 0))
def offset(poly, d):   # изместване на изпъкнал многоъгълник навън с d (по ъглополовящите)
    out = []; n = len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        o1 = sout(a, b); o2 = sout(b, c); bx, bz = o1[0] + o2[0], o1[1] + o2[1]; bl = math.hypot(bx, bz)
        cs = (o1[0] * bx + o1[1] * bz) / bl; k = d / max(0.2, cs); out.append((b[0] + bx / bl * k, b[1] + bz / bl * k))
    return out

class B:   # една сграда: LOD0 (m) + LOD1 (l), сийд, облик
    def __init__(s, name, seed, st, bay=3.0):
        s.name, s.seed, s.st, s.bay = name, seed, st, bay; s.rng = random.Random(seed * 7919 + 17); s.m, s.l = M(), M(); s.top = 0.0
    def mod(s, st=None): return f'{st or s.st}_m{s.rng.randrange(5)}'
    def nb(s, L, bay=None): return max(1, round(L / (bay or s.bay)))
    # фасада на сегмент: етажите [f0, f1) от y0 с височина fh; cellf(f, i, n) → клетка / '' (празно) / None (модул)
    def fas(s, p0, p1, y0, nf, fh, st=None, cellf=None, bay=None, lod=True, a0=0.0, a1=None, blind=False):
        st = st or s.st; L = (slen(p0, p1) if a1 is None else a1) - a0; n = s.nb(L, bay); bw = L / n
        for f in range(nf):
            for i in range(n):
                c = cellf(f, i, n) if cellf else None
                if c == '': continue
                if c is None: c = f'{st}_stena' if blind else s.mod(st)
                wrect(s.m, p0, p1, a0 + i * bw, a0 + (i + 1) * bw, y0 + f * fh, y0 + (f + 1) * fh, c)
        if lod:   # LOD1: блокове 4 × 4 (частичните — част от клетката → верният брой прозорци)
            if blind: wrect(s.l, p0, p1, a0, a0 + L, y0, y0 + nf * fh, f'{st}_stena', 0, (0, 1), (0, 1))
            else:
                for fb in range(0, nf, 4):
                    k = min(4, nf - fb)
                    for ib in range(0, n, 4):
                        j = min(4, n - ib); wrect(s.l, p0, p1, a0 + ib * bw, a0 + (ib + j) * bw, y0 + fb * fh, y0 + (fb + k) * fh, f'{st}_lod', 0, (0, j / 4), (0, k / 4))
        return n, bw
    # партер на сегмента: spec — списък клетки по оси; 'M:<клетка>' заема 2 оси (витрина), '-' — продължение; lodc — една клетка за LOD1
    def parter(s, p0, p1, gh, spec, lodc=None, a0=0.0, a1=None, y0=0.0):
        L = (slen(p0, p1) if a1 is None else a1) - a0; n = len(spec); bw = L / n; i = 0
        while i < n:
            c = spec[i]
            if c.startswith('M:'): wrect(s.m, p0, p1, a0 + i * bw, a0 + (i + 2) * bw, y0, y0 + gh, c[2:]); i += 2; continue
            if c != '-': wrect(s.m, p0, p1, a0 + i * bw, a0 + (i + 1) * bw, y0, y0 + gh, c)
            i += 1
        wrect(s.l, p0, p1, a0, a0 + L, y0, y0 + gh, lodc or (spec[0][2:] if spec[0].startswith('M:') else spec[0]))   # LOD1: една клетка, разтеглена
    def gspec(s, n, door=None, shops=(), st=None, region='eu', blindp=False):   # спецификация на партера: врата, витрини (по 2 оси), прозорци
        st = st or s.st; sp = [None] * n
        if door is not None: sp[door] = f'{st}_vrata'
        for k, a in enumerate(shops):
            if a + 1 < n and sp[a] is None and sp[a + 1] is None: sp[a] = f'M:mag_{region}{s.rng.randrange(4)}'; sp[a + 1] = '-'
        return [c or (f'{st}_stena' if blindp else f'{st}_p{s.rng.randrange(3)}') for c in sp]
    def flat(s, poly, y, cell='krov_bitum', ref=12.0, lod=True):
        s.m.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
        if lod: s.l.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
    def ring(s, poly, y0, y1, o, cell, lod=False):   # корниз/пояс: изтеглен многоъгълник, изнесен с o, горе — същата клетка
        pp = offset(poly, o); prism(s.m, pp, y0, y1, cell, top=None)
        for p0, p1 in segs(poly):   # горната страна — ивици по сегментите (без да се покрива покривът)
            a, b = spt(p0, p1, 0, 0), spt(p0, p1, slen(p0, p1), 0); i0 = pp[poly.index(p0)]; i1 = pp[(poly.index(p0) + 1) % len(poly)]
            s.m.planar([(a[0], y1, a[1]), (b[0], y1, b[1]), (i1[0], y1, i1[1]), (i0[0], y1, i0[1])], cell, (0, 1, 0))
        if lod: prism(s.l, pp, y0, y1, cell)
    def parapet(s, poly, y, h, cell, t=0.25, capc='kamak_svetal', lod=True):   # атика: стената продължава над покрива, отгоре — капак
        inn = offset(poly, -t)
        for mm in ((s.m, s.l) if lod else (s.m,)):
            prism(mm, poly, y, y + h, cell, ref=None)
            for p0, p1 in segs(inn): o = sout(p0, p1); mm.quad([(p1[0], y, p1[1]), (p0[0], y, p0[1]), (p0[0], y + h, p0[1]), (p1[0], y + h, p1[1])], cell, (-o[0], 0, -o[1]), 0, 1, 0, 0.3)
            for (a, b), (c, d) in zip(segs(poly), segs(inn)): mm.planar([(a[0], y + h, a[1]), (b[0], y + h, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1])], capc, (0, 1, 0))
        s.top = max(s.top, y + h)
    def mansard(s, x0, x1, z0, z1, y, h, ins, cell, dorm=(0, 0), topc='krov_bitum'):   # мансарден покрив; dorm — капандури отпред/отзад
        O = rect(x0, x1, z0, z1); I = rect(x0 + ins, x1 - ins, z0 + ins, z1 - ins); k = math.atan2(h, ins)
        for mm in (s.m, s.l):
            for (a, b), (c, d) in zip(segs(O), segs(I)):
                o = sout(a, b); mm.planar([(a[0], y, a[1]), (b[0], y, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1])], cell, (o[0] * math.sin(k), math.cos(k), o[1] * math.sin(k)), ref=8.0)
            mm.planar([(p[0], y + h, p[1]) for p in I], topc, (0, 1, 0), ref=12.0)
        for side, nd in (('f', dorm[0]), ('b', dorm[1])):
            if not nd: continue
            W = x1 - x0 - 2 * ins
            for j in range(nd):
                xc = x0 + ins + W * (j + 0.5) / nd; dh = min(1.9, h - 0.4); yb = y + 0.35; dz = ins * (0.35 / h)
                if side == 'f': s.m.box(xc - 0.7, xc + 0.7, yb, yb + dh, z1 - ins, z1 - dz, cell, skip='nyny', pz=f'mansarda{s.rng.randrange(3)}', nz=cell)
                else: s.m.box(xc - 0.7, xc + 0.7, yb, yb + dh, z0 + dz, z0 + ins, cell, skip='ny', nz=f'mansarda{s.rng.randrange(3)}')
        s.top = max(s.top, y + h)
    def hip(s, x0, x1, z0, z1, y, pitch, cell, o=0.4, lod=True, gut='korniz_svetal'):   # четирискатен (пирамида при квадрат)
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
        s.m.planar([sw((X0, y, Z1)), sw((X1, y, Z1)), sw((X1, y, Z0)), sw((X0, y, Z0))], gut, (0, -1, 0))   # стряхата отдолу
        prism(s.m, rect(x0 - o, x1 + o, z0 - o, z1 + o), y - 0.25, y, gut)   # челото
        s.top = max(s.top, yr); return yr
    def tank(s, x, z, y):   # водна кула на покрива (Ню Йорк)
        for dx in (-0.9, 0.9):
            for dz in (-0.9, 0.9): s.m.box(x + dx - 0.08, x + dx + 0.08, y, y + 2.2, z + dz - 0.08, z + dz + 0.08, 'metal_tamen', skip='nypy')
        s.m.box(x - 1.2, x + 1.2, y + 2.2, y + 2.35, z - 1.2, z + 1.2, 'metal_tamen', skip='ny')
        s.m.cyl(x, z, y + 2.35, y + 5.2, 1.35, 8, 'voda'); s.m.cone(x, z, y + 5.2, y + 6.3, 1.45, 8, 'metal_tamen')
        s.l.box(x - 1.3, x + 1.3, y + 2.2, y + 5.6, z - 1.3, z + 1.3, 'voda', skip='ny'); s.top = max(s.top, y + 6.3)
    def bulkhead(s, x0, x1, z0, z1, y, h, st=None, door=True):   # стълбищна/асансьорна надстройка
        st = st or s.st
        for mm in (s.m, s.l): mm.box(x0, x1, y, y + h, z0, z1, f'{st}_stena', ref=3.25, skip='ny', py='krov_bitum')
        if door: wrect(s.m, (x0, z1), (x1, z1), 0.3, 1.3, y, y + 2.2, 'metal_svetal', 0.02)
        s.top = max(s.top, y + h)
    def klima(s, x, z, y, n=3, dx=1.8):
        for k in range(n): s.m.box(x + k * dx, x + k * dx + 1.2, y, y + 0.9, z, z + 1.0, 'metal_svetal', skip='ny', py='klima')
    def pozharna(s, p0, p1, a0, a1, f0, nf, fh, d=1.1, y00=0.0):   # пожарна стълба (Ню Йорк): площадки, парапет, стълбички
        for f in range(nf):
            yb = y00 + (f0 + f) * fh + 0.05
            wslab(s.m, p0, p1, a0, a1, yb - 0.08, yb, 0.0, d, 'metal_tamen')
            wrect(s.m, p0, p1, a0, a1, yb, yb + 1.0, 'ograda_metal', d)
            if f > 0:   # стълбичката до долната площадка
                o = sout(p0, p1); A0, A1 = spt(p0, p1, a1 - 1.0, d * 0.55), spt(p0, p1, a1 - 0.4, d * 0.55); B0, B1 = spt(p0, p1, a0 + 0.4, d * 0.55), spt(p0, p1, a0 + 1.0, d * 0.55)
                s.m.quad([(A0[0], yb - fh, A0[1]), (A1[0], yb - fh, A1[1]), (B1[0], yb, B1[1]), (B0[0], yb, B0[1])], 'stalba_metal', (o[0], 0.3, o[1]))
        wrect(s.l, p0, p1, a0, a1, y00 + f0 * fh, y00 + (f0 + nf) * fh, 'ograda_metal', d * 0.8)
    def stoop(s, xc, w, zf, ytop, n=6, run=0.32, land=1.2, rail=True):   # външни стълби (бруклински „stoop“) към вратата на +Z
        s.m.box(xc - w / 2, xc + w / 2, 0, ytop, zf, zf + land, 'bs_stena', skip='nyny', py='stalbi', ref=3.0)
        for k in range(n):
            yk = ytop * (n - k) / (n + 1); z0 = zf + land + k * run
            s.m.box(xc - w / 2, xc + w / 2, 0, yk, z0, z0 + run, 'stalbi', skip='nynz', ref=1.0)
        s.l.box(xc - w / 2, xc + w / 2, 0, ytop, zf, zf + land + n * run, 'stalbi', skip='ny')
        if rail:
            ze = zf + land + n * run
            for x in (xc - w / 2 - 0.04, xc + w / 2 + 0.04):
                pts = [(x, 0, zf), (x, 0, ze), (x, 0.95, ze), (x, ytop + 0.95, zf + land), (x, ytop + 0.95, zf)]
                s.m.planar(pts, 'par_kovan', (1 if x > xc else -1, 0, 0))
    def balkon(s, p0, p1, a0, a1, y, d, cell='par_staklo', slab='beton'):   # балкон: плоча + парапет (лице и страни)
        wslab(s.m, p0, p1, a0, a1, y - 0.18, y, 0.0, d, slab)
        o = sout(p0, p1); L = slen(p0, p1); t = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
        wrect(s.m, p0, p1, a0, a1, y, y + 1.05, cell, d)
        for a, sg in ((a0, -1), (a1, 1)):
            q0, q1 = spt(p0, p1, a, 0.0), spt(p0, p1, a, d)
            s.m.quad([(q1[0], y, q1[1]), (q0[0], y, q0[1]), (q0[0], y + 1.05, q0[1]), (q1[0], y + 1.05, q1[1])] if sg > 0 else [(q0[0], y, q0[1]), (q1[0], y, q1[1]), (q1[0], y + 1.05, q1[1]), (q0[0], y + 1.05, q0[1])], cell, (sg * t[0], 0, sg * t[1]), 0, min(1, d / 2.5))
    def tenta(s, p0, p1, a0, a1, y, d=1.4, k=None):   # наклонена тента над витрина
        k = s.rng.randrange(3) if k is None else k; o = sout(p0, p1)
        A0, A1 = spt(p0, p1, a0, 0.02), spt(p0, p1, a1, 0.02); B0, B1 = spt(p0, p1, a0, d), spt(p0, p1, a1, d)
        s.m.quad([(B0[0], y - 0.7, B0[1]), (B1[0], y - 0.7, B1[1]), (A1[0], y, A1[1]), (A0[0], y, A0[1])], f'tenta{k}', (o[0], 0.8, o[1]))
        s.m.quad([(B0[0], y - 0.95, B0[1]), (B1[0], y - 0.95, B1[1]), (B1[0], y - 0.7, B1[1]), (B0[0], y - 0.7, B0[1])], f'tenta{k}', (o[0], 0, o[1]), 0, 1, 0, 0.3)
    def done(s, meta):
        mat = bpy.data.materials.get('nash_gradski') or bpy.data.materials.new('nash_gradski')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat)
        vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        from mathutils import Matrix
        for o in (o0, o1): o.data.transform(Matrix.Translation((-cx_, -cy_, -mz)))
        vs = [v.co for v in o0.data.vertices]
        meta.update(name=s.name, seed=s.seed, stil=s.st, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2))
        return o0, o1, meta

# ================================================================== 20-те сгради
def kashta_eu_01():   # европейска градска къща: 3 етажа + червена мансарда с капандури (замества pp-townhouse)
    b = B('gradska_kashta_eu_01', 1, 'me', 2.7); W, D, gh, fh, nf = 13.5, 11.0, 3.8, 3.25, 2
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, b.gspec(5, door=2)); [b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)))) for s_ in (r, k, l_)]
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    b.ring(P, gh - 0.15, gh + 0.1, 0.12, 'korniz_svetal'); yt = gh + nf * fh; b.ring(P, yt - 0.2, yt + 0.25, 0.35, 'korniz_svetal', lod=True)
    b.mansard(-W / 2, W / 2, -D / 2, D / 2, yt + 0.25, 3.2, 1.7, 'keremidi', dorm=(4, 3), topc='keremidi')
    for x in (-W / 2 + 1.5, W / 2 - 1.5): b.m.box(x - 0.4, x + 0.4, yt + 3.0, yt + 4.4, -0.6, 0.6, 'tc_stena', skip='ny', py='metal_tamen')   # комини
    b.top = yt + 4.4
    return b.done(dict(rol='gradska_kashta', region='eu', floors=4, zamenya=['pp-townhouse']))

def kashta_eu_02():   # тясна европейска къща (в ред): витрина на партера, 4 етажа, френски балкони, четирискатен покрив
    b = B('gradska_kashta_eu_02', 2, 'mp', 2.4); W, D, gh, fh, nf = 7.2, 12.0, 4.0, 3.25, 3
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['M:mag_eu1', '-', 'mp_vrata']); b.parter(*k, gh, b.gspec(3, door=1))
    for s_ in (r, l_): b.parter(*s_, gh, ['mp_stena'] * 4); b.fas(*s_, gh, nf, fh, blind=True, bay=3.0)
    for s_ in (f, k): b.fas(*s_, gh, nf, fh)
    for i in range(3): b.balkon(*f, i * 2.4 + 0.3, i * 2.4 + 2.1, gh + 0.05, 0.4, 'par_kovan', 'kamak_svetal')
    b.tenta(*f, 0.2, 4.6, gh - 0.55, 1.3)
    b.ring(P, gh - 0.2, gh + 0.05, 0.15, 'korniz_svetal'); yt = gh + nf * fh; b.ring(P, yt - 0.25, yt + 0.2, 0.4, 'korniz_svetal', lod=True)
    b.hip(-W / 2, W / 2, -D / 2, D / 2, yt + 0.2, 28, 'keremidi', o=0.3)
    return b.done(dict(rol='gradska_kashta', region='eu', floors=4, zamenya=['pp-townhouse', 'pp-green']))

def zhil_eu_01():   # европейска тухлена жилищна, 5 етажа, сводести прозорци, мансарда от шисти (замества townhouse, pp-burhouse)
    b = B('zhilishtna_eu_01', 3, 'tk', 3.0); W, D, gh, fh, nf = 18.0, 14.0, 3.8, 3.25, 4
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, b.gspec(6, door=3, shops=(0,), region='eu'), lodc='tk_p0'); [b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)))) for s_ in (r, k, l_)]
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    b.ring(P, gh - 0.1, gh + 0.2, 0.15, 'korniz_svetal'); b.ring(P, gh + 2 * fh - 0.08, gh + 2 * fh + 0.08, 0.1, 'korniz_svetal')
    yt = gh + nf * fh; b.ring(P, yt - 0.2, yt + 0.35, 0.45, 'korniz_svetal', lod=True)
    b.mansard(-W / 2, W / 2, -D / 2, D / 2, yt + 0.35, 3.0, 1.6, 'shist', dorm=(5, 4))
    for x in (-5.0, 5.0): b.m.box(x - 0.5, x + 0.5, yt + 2.8, yt + 4.3, -1.2, -0.2, 'tk_stena', skip='ny', py='metal_tamen')
    return b.done(dict(rol='zhilishtna_tuhlena', region='eu', floors=5, zamenya=['townhouse', 'pp-burhouse', 'pp-bigbld']))

def zhil_eu_02():   # европейска класическа жилищна, 6 етажа: рустика, пояси, балкон с кован парапет, керемиден покрив
    b = B('zhilishtna_eu_02', 4, 'me', 3.0); W, D, gh, fh, nf = 21.0, 15.0, 4.2, 3.25, 5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, b.gspec(7, door=3), lodc='me_p0'); [b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)))) for s_ in (r, k, l_)]
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    b.ring(P, gh - 0.15, gh + 0.25, 0.2, 'korniz_svetal'); yt = gh + nf * fh
    b.balkon(*f, 2 * 3.0 + 0.2, 5 * 3.0 - 0.2, gh + fh + 0.02, 0.9, 'par_kovan', 'kamak_svetal')   # балконът на „белетажа“
    for i in (0, 6): b.balkon(*f, i * 3.0 + 0.4, (i + 1) * 3.0 - 0.4, gh + 2 * fh + 0.02, 0.5, 'par_kovan', 'kamak_svetal')
    b.ring(P, yt - 0.3, yt + 0.35, 0.55, 'korniz_svetal', lod=True)
    b.hip(-W / 2, W / 2, -D / 2, D / 2, yt + 0.35, 24, 'keremidi', o=0.2)
    return b.done(dict(rol='zhilishtna_tuhlena', region='eu', floors=6, zamenya=['townhouse', 'pp-townhouse']))

def aglova_eu_01():   # ъглова сграда със скосен ъгъл и магазини на партера, 5 етажа, атика и кула над ъгъла
    b = B('aglova_eu_01', 5, 'mp', 3.0); W, D, c, gh, fh, nf = 18.0, 16.0, 3.0, 4.2, 3.25, 4
    P = [(-W / 2, D / 2), (W / 2 - c, D / 2), (W / 2, D / 2 - c), (W / 2, -D / 2), (-W / 2, -D / 2)]; S_ = segs(P)
    b.parter(*S_[0], gh, ['M:mag_eu2', '-', 'mp_vrata', 'M:mag_eu0', '-'])
    b.parter(*S_[1], gh, ['mp_vrata']); b.parter(*S_[2], gh, ['M:mag_eu1', '-', 'mp_p1', 'mp_p2'])
    for s_ in S_[3:]: b.parter(*s_, gh, b.gspec(b.nb(slen(*s_))))
    for s_ in S_: b.fas(*s_, gh, nf, fh)
    for i in range(nf - 1): b.balkon(*S_[1], 0.4, slen(*S_[1]) - 0.4, gh + (i + 1) * fh + 0.02, 0.7, 'par_kovan', 'kamak_svetal')   # балкони на ъгъла
    b.tenta(*S_[0], 0.3, 5.7, gh - 0.5); b.tenta(*S_[2], 0.3, 5.7, gh - 0.5)
    b.ring(P, gh - 0.15, gh + 0.2, 0.18, 'korniz_svetal'); yt = gh + nf * fh; b.ring(P, yt - 0.2, yt + 0.25, 0.4, 'korniz_svetal', lod=True)
    b.flat(P, yt); b.parapet(P, yt, 1.0, 'mp_stena')
    cx_, cz_ = W / 2 - 2.8, D / 2 - 2.8; TP = rect(cx_ - 1.8, cx_ + 1.8, cz_ - 1.8, cz_ + 1.8)   # кулата над ъгъла
    [b.fas(*s_, yt, 1, 3.0, blind=(k_ > 1)) for k_, s_ in enumerate(segs(TP))]
    for mm in (b.m, b.l): mm.planar([(p[0], yt + 3.0, p[1]) for p in TP], 'kamak_svetal', (0, 1, 0))
    b.hip(cx_ - 1.8, cx_ + 1.8, cz_ - 1.8, cz_ + 1.8, yt + 3.0, 45, 'shist', o=0.25)   # шатрата над ъгъла
    b.bulkhead(-W / 2 + 1.5, -W / 2 + 4.5, -D / 2 + 1.5, -D / 2 + 4.5, yt, 2.8)
    return b.done(dict(rol='aglova_magazin', region='all', floors=5, zamenya=['pp-redcorner', 'n1st', 'pp-green']))

def kashta_us_01():   # тясна американска тухлена къща в ред, 3 етажа, плосък покрив и тъмен метален корниз
    b = B('gradska_kashta_us_01', 6, 'tc', 3.2); W, D, gh, fh, nf, yb = 6.4, 14.0, 3.6, 3.25, 2, 0.6
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['tc_vrata', 'tc_p0'], y0=0); b.parter(*k, gh, ['tc_p1', 'tc_p2'])
    for s_ in (r, l_): b.parter(*s_, gh, ['tc_stena'] * 4); b.fas(*s_, gh, nf, fh, blind=True)
    for s_ in (f, k): b.fas(*s_, gh, nf, fh)
    b.stoop(-W / 4, 1.5, D / 2, yb, n=2, run=0.3, land=0.0 + 0.01, rail=False)
    b.ring(P, gh - 0.15, gh + 0.05, 0.1, 'kamak_svetal'); yt = gh + nf * fh
    b.flat(P, yt); b.parapet(P, yt, 0.5, 'tc_stena', lod=True); wslab(b.m, *f, -0.1, W + 0.1, yt - 0.2, yt + 0.8, 0.0, 0.5, 'korniz_tamen')
    b.m.box(-1.2, -0.2, yt, yt + 0.6, -3, -2, 'metal_svetal', skip='ny', py='klima')
    return b.done(dict(rol='gradska_kashta', region='us', floors=3, zamenya=['pp-brown', 'pp-redcorner']))

def kashta_us_02():   # тясна американска къща с магазин, 4 етажа, покривна градина (pp-burhouse/pp-green)
    b = B('gradska_kashta_us_02', 7, 'tc', 2.5); W, D, gh, fh, nf = 7.5, 15.0, 4.0, 3.25, 3
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['M:mag_us0', '-', 'tc_vrata']); b.parter(*k, gh, b.gspec(3, door=1))
    for s_ in (r, l_): b.parter(*s_, gh, ['tc_stena'] * 5); b.fas(*s_, gh, nf, fh, blind=True, bay=3.0)
    for s_ in (f, k): b.fas(*s_, gh, nf, fh)
    b.tenta(*f, 0.15, 4.85, gh - 0.4, 1.2, 0)
    wslab(b.m, *f, -0.1, W + 0.1, gh - 0.4, gh + 0.05, 0.0, 0.25, 'korniz_tamen')
    yt = gh + nf * fh; b.flat(P, yt, 'deck', ref=6.0); b.parapet(P, yt, 1.0, 'tc_stena'); wslab(b.m, *f, -0.1, W + 0.1, yt + 0.3, yt + 1.2, 0.0, 0.45, 'korniz_tamen')
    for (x0, x1, z0, z1) in ((-W / 2 + 0.3, -W / 2 + 1.2, -D / 2 + 0.3, D / 2 - 4), (W / 2 - 1.2, W / 2 - 0.3, -D / 2 + 0.3, D / 2 - 4), (-W / 2 + 1.2, W / 2 - 1.2, -D / 2 + 0.3, -D / 2 + 1.2)):   # сандъци с растения
        b.m.box(x0, x1, yt, yt + 0.6, z0, z1, 'deck', skip='ny', py='zelenina', ref=2.0)
    for (x, z) in ((-1.5, -3.0), (1.6, -5.0)): b.m.box(x - 0.7, x + 0.7, yt + 0.6, yt + 2.0, z - 0.7, z + 0.7, 'zelenina', skip='ny', ref=1.4)   # храстите
    b.bulkhead(0.6, 2.8, D / 2 - 3.6, D / 2 - 1.2, yt, 2.6)
    return b.done(dict(rol='gradska_kashta', region='us', floors=4, zamenya=['pp-green', 'pp-burhouse']))

def brownstone_01():   # бруклински brownstone: висок сутерен, 3 етажа над него, външни стълби към вратата
    b = B('brownstone_01', 8, 'bs', 2.2); W, D, gb, fh, nf = 6.6, 15.0, 1.7, 3.4, 3
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gb, ['bs_p0', 'bs_p1', 'bs_stena']); b.parter(*k, gb, ['bs_stena'] * 3)
    for s_ in (r, l_): b.parter(*s_, gb, ['bs_stena'] * 5); b.fas(*s_, gb, nf, fh, blind=True, bay=3.0)
    b.fas(*f, gb, nf, fh, cellf=lambda f_, i, n: 'bs_vrata' if (f_ == 0 and i == 2) else None); b.fas(*k, gb, nf, fh)
    b.stoop(W / 2 - 1.1, 1.7, D / 2, gb, n=6)
    yt = gb + nf * fh; b.flat(P, yt); b.parapet(P, yt, 0.4, 'bs_stena'); wslab(b.m, *f, -0.1, W + 0.1, yt - 0.3, yt + 0.8, 0.0, 0.55, 'korniz_bs')
    b.m.box(-2.0, -1.2, yt, yt + 1.1, -4.0, -3.2, 'tc_stena', skip='ny', py='metal_tamen')
    return b.done(dict(rol='brownstone', region='us', floors=4, zamenya=['brooklyn', 'pp-sfhouse']))

def brownstone_02():   # brownstone с еркер (3-странен) и стълби; 3 етажа + сутерен
    b = B('brownstone_02', 9, 'bs', 2.5); W, D, gb, fh, nf = 7.5, 15.0, 1.5, 3.4, 3
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gb, ['bs_stena', 'bs_p1', 'bs_p0']); b.parter(*k, gb, ['bs_stena'] * 3)
    for s_ in (r, l_): b.parter(*s_, gb, ['bs_stena'] * 5); b.fas(*s_, gb, nf, fh, blind=True, bay=3.0)
    b.fas(*f, gb, nf, fh, cellf=lambda f_, i, n: 'bs_vrata' if (f_ == 0 and i == 0) else ('' if i > 0 else None)); b.fas(*k, gb, nf, fh)
    ex0, ex1, dp = -W / 2 + 2.7, W / 2 - 0.3, 1.0   # еркерът (полу-осмоъгълник) от земята до покрива
    EP = [(ex0, D / 2), (ex0 + 1.0, D / 2 + dp), (ex1 - 1.0, D / 2 + dp), (ex1, D / 2)]
    wrect(b.m, *f, 2.5, 2.7, gb, gb + nf * fh, 'bs_stena'); wrect(b.m, *f, W - 0.3, W, gb, gb + nf * fh, 'bs_stena')
    for i in range(3):
        p0, p1 = EP[i], EP[i + 1]; b.parter(p0, p1, gb, ['bs_p0' if i == 1 else 'bs_stena'])
        b.fas(p0, p1, gb, nf, fh, bay=1.5 if i != 1 else 2.4)
    yt = gb + nf * fh; Pall = [(-W / 2, D / 2), EP[0], EP[1], EP[2], EP[3], (W / 2, D / 2), (W / 2, -D / 2), (-W / 2, -D / 2)]
    b.flat(Pall, yt); prism(b.m, offset(Pall, 0.0), yt, yt + 0.4, 'bs_stena')
    wslab(b.m, (-W / 2, D / 2), (ex0, D / 2), -0.1, ex0 + W / 2, yt - 0.3, yt + 0.8, 0.0, 0.5, 'korniz_bs')
    for i in range(3): wslab(b.m, EP[i], EP[i + 1], -0.05, slen(EP[i], EP[i + 1]) + 0.05, yt - 0.3, yt + 0.8, 0.0, 0.5, 'korniz_bs', sides=False)
    b.stoop(-W / 2 + 1.25, 1.6, D / 2, gb, n=5)
    return b.done(dict(rol='brownstone', region='us', floors=4, zamenya=['brooklyn']))

def walkup_us_01():   # нюйоркски walk-up: 5 етажа червена тухла, пожарна стълба отпред, водна кула (pp-apart, pp-sfhouse, lenox)
    b = B('walkup_us_01', 10, 'tc', 3.0); W, D, gh, fh, nf = 12.0, 18.0, 3.6, 3.25, 4
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['tc_p0', 'tc_vrata', 'tc_p1', 'tc_p2']); b.parter(*k, gh, b.gspec(4))
    for s_ in (r, l_): b.parter(*s_, gh, ['tc_stena'] * 6); b.fas(*s_, gh, nf, fh, cellf=lambda f_, i, n: None if i in (2, 3) else 'tc_stena')
    for s_ in (f, k): b.fas(*s_, gh, nf, fh)
    b.stoop(-W / 2 + 4.5, 2.0, D / 2, 0.75, n=3, land=0.4, rail=True)
    b.pozharna(*f, W / 2 + 0.2, W - 0.4, 0, nf, fh, y00=gh)
    b.ring(P, gh - 0.1, gh + 0.15, 0.12, 'kamak_svetal'); yt = gh + nf * fh
    b.flat(P, yt); b.parapet(P, yt, 0.9, 'tc_stena'); wslab(b.m, *f, -0.15, W + 0.15, yt + 0.1, yt + 1.4, 0.0, 0.6, 'korniz_tamen')
    b.tank(-2.2, -4.0, yt); b.bulkhead(1.0, 3.6, -1.5, 1.5, yt, 2.8)
    return b.done(dict(rol='walkup', region='us', floors=5, zamenya=['pp-apart', 'pp-sfhouse', 'lenox']))

def zhil_us_01():   # американска кафява тухлена жилищна, 6 етажа, магазини, пожарна стълба отстрани, водна кула (lenox, n1st, midwest)
    b = B('zhilishtna_us_01', 11, 'tk', 3.0); W, D, gh, fh, nf = 21.0, 20.0, 4.0, 3.25, 5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['M:mag_us2', '-', 'tk_p0', 'tk_vrata', 'tk_p1', 'M:mag_us3', '-'], lodc='tk_p0')
    b.parter(*r, gh, b.gspec(7, shops=(0,), region='us')); [b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)))) for s_ in (k, l_)]
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    for a in (0.3, 15.3): b.tenta(*f, a, a + 5.4, gh - 0.45, 1.3)
    b.pozharna(*r, 6.2, 9.8, 0, nf, fh, y00=gh)
    wslab(b.m, *f, -0.1, W + 0.1, gh - 0.35, gh + 0.1, 0.0, 0.3, 'korniz_tamen')
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 0.9, 'tk_stena')
    for s_ in (f, r): wslab(b.m, *s_, -0.2, slen(*s_) + 0.2, yt + 0.1, yt + 1.4, 0.0, 0.6, 'korniz_tamen', sides=False)
    b.tank(5.5, -5.0, yt); b.bulkhead(-6.0, -2.5, -2.0, 1.0, yt, 3.0); b.klima(-8.0, 4.0, yt)
    return b.done(dict(rol='zhilishtna_tuhlena', region='us', floors=6, zamenya=['lenox', 'n1st', 'midwest']))

def aglova_us_01():   # ниска американска тухлена сграда на ъгъла с магазини и тенти, 3 етажа (brickshop, pp-redcorner)
    b = B('aglova_us_01', 12, 'tc', 3.0); W, D, c, gh, fh, nf = 24.0, 12.0, 2.0, 4.4, 3.25, 2
    P = [(-W / 2, D / 2), (W / 2 - c, D / 2), (W / 2, D / 2 - c), (W / 2, -D / 2), (-W / 2, -D / 2)]; S_ = segs(P)
    b.parter(*S_[0], gh, ['tc_vrata', 'M:mag_us1', '-', 'tc_p0', 'M:mag_us3', '-', 'M:mag_us0', '-'], lodc='mag_us1')
    b.parter(*S_[1], gh, ['tc_vrata']); b.parter(*S_[2], gh, ['M:mag_us2', '-', 'tc_p1']); [b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)), blindp=True)) for s_ in S_[3:]]
    for s_ in S_: b.fas(*s_, gh, nf, fh)
    for a in (3.1, 12.1, 18.1): b.tenta(*S_[0], a, a + 5.6, gh - 0.4, 1.4)
    b.tenta(*S_[2], 0.2, 5.6, gh - 0.4, 1.4)
    for s_ in S_[:3]: wslab(b.m, *s_, -0.05, slen(*s_) + 0.05, gh - 0.2, gh + 0.25, 0.0, 0.3, 'korniz_tamen', sides=False)
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 1.1, 'tc_stena')
    for s_ in S_[:3]: wslab(b.m, *s_, -0.05, slen(*s_) + 0.05, yt + 0.2, yt + 1.5, 0.0, 0.55, 'korniz_tamen', sides=False)
    b.klima(-9.0, -3.0, yt, 4); b.bulkhead(4.0, 7.0, -4.5, -1.5, yt, 2.6)
    return b.done(dict(rol='aglova_magazin', region='us', floors=3, zamenya=['brickshop', 'pp-redcorner', 'n1st']))

def banka_01():   # стара класическа банка: портик с 6 колони, фронтон, стъпала, надпис (oldbank, pp-bigbld)
    b = B('banka_01', 13, 'ka', 3.4); W, D, fh, nf, pd = 20.0, 22.0, 5.0, 2, 3.6
    z1 = D / 2; P = rect(-W / 2, W / 2, -D / 2, z1); (f, r, k, l_) = segs(P); H = nf * fh + 0.9
    b.m.box(-W / 2 - 0.3, W / 2 + 0.3, 0, 0.9, -D / 2 - 0.3, z1 + 0.01, 'kamak_svetal', skip='ny', ref=3.0)   # подиумът
    b.fas(*f, 0.9, nf, fh, cellf=lambda f_, i, n: 'banka_vrata' if (f_ == 0 and i == n // 2) else None)
    for s_ in (r, k, l_): b.fas(*s_, 0.9, nf, fh)
    b.m.box(-W / 2, W / 2, 0, 0.9, z1, z1 + pd, 'kamak_svetal', skip='nynz', ref=3.0)   # площадката на портика
    for k_ in range(3): b.m.box(-W / 2 + 1.0, W / 2 - 1.0, 0, 0.9 - 0.3 * (k_ + 1), z1 + pd + k_ * 0.45, z1 + pd + (k_ + 1) * 0.45, 'kamak_svetal', skip='nynz', ref=3.0)
    b.l.box(-W / 2, W / 2, 0, 0.9, z1, z1 + pd + 1.35, 'kamak_svetal', skip='ny')
    yc = 0.9 + nf * fh - 1.2; zc = z1 + pd - 0.7
    for i in range(6):   # колоните (бази и капители — кутии)
        x = -W / 2 + 1.6 + i * (W - 3.2) / 5
        b.m.box(x - 0.6, x + 0.6, 0.9, 1.25, zc - 0.6, zc + 0.6, 'kamak_svetal', skip='ny'); b.m.cyl(x, zc, 1.25, yc - 0.35, 0.45, 8, 'kolona'); b.m.box(x - 0.65, x + 0.65, yc - 0.35, yc, zc - 0.65, zc + 0.65, 'kamak_svetal', skip='ny')
        b.l.box(x - 0.45, x + 0.45, 0.9, yc, zc - 0.45, zc + 0.45, 'kolona', skip='nypy')
    for mm in (b.m, b.l): mm.box(-W / 2, W / 2, yc, H, z1 - 0.1, z1 + pd, 'kamak_svetal', skip='ny', pz='nadpis_banka', ref=6.0)   # антаблементът с надписа
    pt = H + 3.2; zf = z1 + pd
    for mm in (b.m, b.l):   # фронтонът и покривът над портика
        mm.planar([(-W / 2 - 0.2, H, zf + 0.05), (W / 2 + 0.2, H, zf + 0.05), (0, pt, zf + 0.05)], 'frontone', (0, 0, 1))
        for sg in (-1, 1):
            xe = sg * (W / 2 + 0.3); mm.planar([(xe, H, zf + 0.3), (0, pt + 0.1, zf + 0.3), (0, pt + 0.1, -D / 2 + 2.0), (xe, H, -D / 2 + 2.0)], 'med', (sg * 0.5, 0.8, 0), ref=10.0)
        mm.planar([(-W / 2 - 0.3, H, -D / 2 + 2.0), (W / 2 + 0.3, H, -D / 2 + 2.0), (0, pt + 0.1, -D / 2 + 2.0)], 'kamak_svetal', (0, 0, -1), ref=8.0)
    b.flat(rect(-W / 2, W / 2, -D / 2, -D / 2 + 2.0), H, 'krov_chakal')
    b.ring(P, H - 0.5, H, 0.35, 'korniz_svetal', lod=False); b.top = pt
    return b.done(dict(rol='banka_obshtestvena', region='all', floors=2, zamenya=['oldbank', 'pp-bigbld']))

def obsht_01():   # обществена сграда: 3 етажа камък, ризалит с фронтон, кула с часовник (washst, montgomery, pp-bigbld)
    b = B('obshtestvena_01', 14, 'ka', 3.0); W, D, gh, fh, nf, rz = 27.0, 16.0, 4.4, 4.0, 2, 9.0
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P); RZ = rect(-rz / 2, rz / 2, D / 2 - 0.1, D / 2 + 1.2); (rf, rr, rk, rl) = segs(RZ)
    b.parter(*f, gh, b.gspec(3), lodc='ka_p0', a1=(W - rz) / 2); b.parter(*f, gh, b.gspec(3), a0=(W + rz) / 2, a1=W)
    b.parter(*rf, gh, ['ka_p0', 'ka_vrata', 'ka_p1']); b.parter(*rr, gh, ['ka_stena']); b.parter(*rl, gh, ['ka_stena'])
    for s_ in (r, k, l_): b.parter(*s_, gh, b.gspec(b.nb(slen(*s_))))
    b.fas(*f, gh, nf, fh, a1=(W - rz) / 2); b.fas(*f, gh, nf, fh, a0=(W + rz) / 2, a1=W)
    for s_ in (r, k, l_): b.fas(*s_, gh, nf, fh)
    b.fas(*rf, gh, nf, fh); b.fas(*rr, gh, nf, fh, blind=True); b.fas(*rl, gh, nf, fh, blind=True)
    yt = gh + nf * fh
    for PP in (P, RZ): b.ring(PP, gh - 0.2, gh + 0.2, 0.15, 'korniz_svetal'); b.ring(PP, yt - 0.3, yt + 0.4, 0.45, 'korniz_svetal', lod=(PP is P))
    for mm in (b.m, b.l): mm.box(-rz / 2 + 0.6, rz / 2 - 0.6, yt + 0.4, yt + 1.3, D / 2 + 1.0, D / 2 + 1.3, 'kamak_svetal', pz='nadpis_dom', skip='ny')
    for mm in (b.m, b.l): mm.planar([(-rz / 2 - 0.4, yt + 1.3, D / 2 + 1.35), (rz / 2 + 0.4, yt + 1.3, D / 2 + 1.35), (0, yt + 3.6, D / 2 + 1.35)], 'frontone', (0, 0, 1))
    b.hip(-W / 2, W / 2, -D / 2, D / 2 + 1.2, yt + 0.4, 22, 'shist', o=0.1)
    tw, th = 4.4, 7.5; ty = yt + 0.4; TP = rect(-tw / 2, tw / 2, -tw / 2 + 1.0, tw / 2 + 1.0)   # кулата с часовника
    for s_ in segs(TP):
        wrect(b.m, *s_, 0, tw, ty, ty + th - 4.4, 'ka_stena', 0, (0, 1), (0, 1)); wrect(b.m, *s_, 0, tw, ty + th - 4.4, ty + th, 'chasovnik')
        wrect(b.l, *s_, 0, tw, ty, ty + th, 'chasovnik', 0, (0, 1), (0, 1))
    b.ring(TP, ty + th, ty + th + 0.4, 0.3, 'korniz_svetal'); b.hip(-tw / 2, tw / 2, -tw / 2 + 1.0, tw / 2 + 1.0, ty + th + 0.4, 55, 'med', o=0.3)
    return b.done(dict(rol='banka_obshtestvena', region='all', floors=3, zamenya=['washst', 'montgomery', 'pp-bigbld']))

def sredna_01():   # средноетажна модерна жилищна, 9 етажа, балкони (ЕС)
    b = B('sredna_01', 15, 'mo', 3.0); W, D, gh, fh, nf = 24.0, 13.0, 3.6, 3.0, 8
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['mo_p0', 'mo_p1', 'mo_vrata', 'mo_p2', 'mo_p0', 'mo_vrata', 'mo_p1', 'mo_p2'], lodc='mo_p0')
    for s_ in (r, k, l_): b.parter(*s_, gh, b.gspec(b.nb(slen(*s_))))
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    for fl in range(nf):
        for i in (0, 3, 4, 7): b.balkon(*f, i * 3.0 + 0.15, (i + 1) * 3.0 - 0.15, gh + fl * fh + 0.02, 1.3)
        for i in (1, 6): b.balkon(*k, i * 3.0 + 0.15, (i + 1) * 3.0 - 0.15, gh + fl * fh + 0.02, 1.1)
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 0.8, 'mo_stena', capc='metal_svetal')
    wslab(b.m, *f, 5.6, 9.4, gh, gh + 0.25, 0.0, 1.6, 'beton'); wslab(b.m, *f, 14.6, 18.4, gh, gh + 0.25, 0.0, 1.6, 'beton')   # козирките над входовете
    b.bulkhead(-7.5, -4.5, -2.5, 1.5, yt, 3.0); b.bulkhead(4.5, 7.5, -2.5, 1.5, yt, 3.0); b.klima(-1.5, -4.5, yt, 2)
    return b.done(dict(rol='sredna_moderna', region='eu', floors=9, zamenya=['hirise', 'nyhirise', 'montgomery']))

def sredna_02():   # средноетажна модерна тъмна, 12 етажа, отстъпен последен етаж с тераса
    b = B('sredna_02', 16, 'mt', 3.0); W, D, gh, fh, nf = 18.0, 18.0, 4.0, 3.1, 10
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['M:mag_eu2', '-', 'mt_vrata', 'mt_p0', 'M:mag_eu1', '-'], lodc='mt_p0')
    for s_ in (r, k, l_): b.parter(*s_, gh, b.gspec(b.nb(slen(*s_))))
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    for fl in range(1, nf):
        for s_ in (f, r): b.balkon(*s_, slen(*s_) - 3.0 + 0.15, slen(*s_) - 0.15, gh + fl * fh + 0.02, 1.2, 'par_staklo', 'beton')   # ъгловите балкони
    y1 = gh + nf * fh; b.flat(P, y1, 'deck', ref=6.0); b.parapet(P, y1, 1.1, 'mt_stena', capc='metal_svetal', t=0.15)
    TP = rect(-W / 2 + 3.0, W / 2 - 3.0, -D / 2 + 1.5, D / 2 - 3.0)
    for s_ in segs(TP): b.fas(*s_, y1, 1, 3.3, st='st')
    b.flat(TP, y1 + 3.3); b.parapet(TP, y1 + 3.3, 0.6, 'mt_stena', capc='metal_svetal')
    b.bulkhead(-2.0, 1.0, -D / 2 + 2.0, -D / 2 + 4.5, y1 + 3.3, 2.5, st='mt'); b.klima(1.5, -2.0, y1 + 3.3, 2)
    return b.done(dict(rol='sredna_moderna', region='all', floors=12, zamenya=['montgomery', 'office1', 'nyhirise']))

def visoka_01():   # висока жилищна кула, 16 етажа, светла, балкони по ъглите (hirise, nyhirise)
    b = B('visoka_01', 17, 'mo', 3.0); W, D, gh, fh, nf = 18.0, 18.0, 4.5, 3.0, 15
    PD = rect(-12.0, 12.0, -11.0, 11.0); P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    pf = segs(PD)   # подиумът (1 етаж, магазини/фоайе)
    b.parter(*pf[0], gh, ['st_p0', 'M:mag_eu3', '-', 'mo_vrata', 'mo_vrata', 'M:mag_eu0', '-', 'st_p1'], lodc='st_p0')
    for s_ in pf[1:]: b.parter(*s_, gh, ['st_p0', 'st_p1', 'st_p2'] * 2 + ['st_p0'] + (['st_p1'] if slen(*s_) > 23 else []))
    b.flat(PD, gh, 'krov_chakal'); b.parapet(PD, gh, 0.7, 'mo_stena', capc='metal_svetal')
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    for fl in range(1, nf, 1):
        for s_ in (f, k): b.balkon(*s_, 0.15, 2.85, gh + fl * fh + 0.02, 1.3); b.balkon(*s_, W - 2.85, W - 0.15, gh + fl * fh + 0.02, 1.3)
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 1.2, 'mo_stena', capc='metal_svetal')
    b.bulkhead(-4.0, 4.0, -3.0, 3.0, yt, 4.0, door=False); b.ring(rect(-4.0, 4.0, -3.0, 3.0), yt + 4.0, yt + 4.6, 0.6, 'metal_svetal')
    return b.done(dict(rol='visoka', region='all', floors=16, zamenya=['hirise', 'nyhirise']))

def visoka_02():   # висока стъклена кула, 20 етажа, отстъп горе, корона с надпис (nyhirise, office4, hirise)
    b = B('visoka_02', 18, 'st', 3.0); W, gh, fh, nf, ns = 21.0, 5.0, 3.4, 14, 5
    P = rect(-W / 2, W / 2, -W / 2, W / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['ka_p0', 'ka_p1', 'M:of_vhod1', '-', 'ka_p2', 'ka_p0', 'ka_p1'], lodc='of_vhod1')
    for s_ in (r, k, l_): b.parter(*s_, gh, b.gspec(7, st='ka'))
    b.ring(P, gh - 0.3, gh + 0.2, 0.3, 'kamak_svetal')
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    y1 = gh + nf * fh; b.flat(P, y1, 'krov_chakal'); b.parapet(P, y1, 1.1, 'st_stena', capc='metal_svetal', t=0.15)
    TP = rect(-7.5, 7.5, -7.5, 7.5)
    for s_ in segs(TP): b.fas(*s_, y1, ns, fh)
    y2 = y1 + ns * fh; b.flat(TP, y2); b.parapet(TP, y2, 1.4, 'st_stena', capc='metal_svetal', t=0.15)
    for mm in (b.m, b.l): mm.box(-6.0, 6.0, y2 + 1.4, y2 + 3.0, 7.3, 7.5, 'metal_tamen', pz='nadpis_krov1', skip='ny')   # надписът (измислен)
    for sx in (-1, 1):
        for sz in (-1, 1): b.m.box(sx * 7.5 - 0.25, sx * 7.5 + 0.25, y2, y2 + 5.0, sz * 7.5 - 0.25, sz * 7.5 + 0.25, 'metal_svetal', skip='ny')
    b.ring(rect(-7.3, 7.3, -7.3, 7.3), y2 + 4.6, y2 + 5.0, 0.4, 'metal_svetal'); b.bulkhead(-3.0, 3.0, -4.0, 0.0, y2, 3.5, door=False, st='st')
    return b.done(dict(rol='visoka', region='us', floors=20, zamenya=['nyhirise', 'hirise', 'office4']))

def ofis_01():   # малък офис, 6 етажа, хоризонтални ленти, вход с козирка (office1, office3)
    b = B('ofis_01', 19, 'ol', 3.0); W, D, gh, fh, nf = 21.0, 15.0, 4.2, 3.6, 5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    b.parter(*f, gh, ['ol_p0', 'ol_p1', 'M:of_vhod0', '-', 'ol_p2', 'ol_p0', 'ol_p1'], lodc='of_vhod0')
    for s_ in (r, k, l_): b.parter(*s_, gh, b.gspec(b.nb(slen(*s_))))
    for s_ in segs(P): b.fas(*s_, gh, nf, fh)
    wslab(b.m, *f, 5.6, 12.4, gh - 0.1, gh + 0.2, 0.0, 2.6, 'metal_svetal')   # козирката
    for x in (-4.6, 1.4): b.m.cyl(x, D / 2 + 2.3, 0, gh - 0.1, 0.12, 6, 'metal_svetal')
    for i in range(1, nf): b.ring(P, gh + i * fh - 0.06, gh + i * fh + 0.06, 0.06, 'metal_svetal')
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 1.0, 'ol_stena', capc='metal_svetal')
    for mm in (b.m, b.l): mm.box(-5.0, 5.0, yt + 1.0, yt + 2.2, D / 2 - 0.4, D / 2 - 0.2, 'metal_tamen', pz='nadpis_krov0', skip='ny')
    b.bulkhead(-W / 2 + 1.2, -W / 2 + 4.6, -D / 2 + 1.2, -D / 2 + 4.4, yt, 3.0, st='ol'); b.klima(-3.0, -4.0, yt, 4)
    return b.done(dict(rol='ofis', region='all', floors=6, zamenya=['office1', 'office3']))

def ofis_02():   # офис 8 етажа, стъклена фасада над каменен партер, скосен ъгъл (office3, office4)
    b = B('ofis_02', 20, 'st', 3.0); W, D, c, gh, fh, nf = 24.0, 21.0, 4.2, 4.6, 3.6, 7
    P = [(-W / 2, D / 2), (W / 2 - c, D / 2), (W / 2, D / 2 - c), (W / 2, -D / 2), (-W / 2, -D / 2)]; S_ = segs(P)
    b.parter(*S_[0], gh, ['ka_p0', 'ka_p1', 'ka_p2', 'M:of_vhod1', '-', 'ka_p0'], lodc='ka_p0'); b.parter(*S_[1], gh, ['ka_vrata', 'ka_p1'])
    for s_ in S_[2:]: b.parter(*s_, gh, b.gspec(b.nb(slen(*s_)), st='ka'))
    b.ring(P, gh - 0.3, gh + 0.25, 0.3, 'kamak_svetal')
    for s_ in S_: b.fas(*s_, gh, nf, fh)
    yt = gh + nf * fh; b.flat(P, yt); b.parapet(P, yt, 1.2, 'st_stena', capc='metal_svetal', t=0.15)
    b.bulkhead(-W / 2 + 2, -W / 2 + 7, -D / 2 + 2, -D / 2 + 6, yt, 3.5, st='ol'); b.klima(0.0, -6.0, yt, 4); b.klima(0.0, -2.0, yt, 4)
    return b.done(dict(rol='ofis', region='all', floors=8, zamenya=['office3', 'office4', 'office1']))

SGRADI = {f.__name__: f for f in (kashta_eu_01, kashta_eu_02, zhil_eu_01, zhil_eu_02, aglova_eu_01, kashta_us_01, kashta_us_02, brownstone_01, brownstone_02,
                                  walkup_us_01, zhil_us_01, aglova_us_01, banka_01, obsht_01, sredna_01, sredna_02, visoka_01, visoka_02, ofis_01, ofis_02)}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def export(o, path):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(SGRADI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o0, o1, meta = SGRADI[j](); name = meta['name']
    meta.update(tris=tris(o0), lod1=tris(o1))
    export(o0, os.path.join(OUT, name + '.glb')); export(o1, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'gradski.json')), 'w'), ensure_ascii=False, indent=1)
