# НАШИТЕ ХОТЕЛИ И КУРОРТИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените обикновени:
#   assets/heavy/hotels5: hotel5-marriott, hotel5-paris, hotel5-ostriv, hotel5-rosa (5★/Гранд хотел в града по региона, game.js hotel5Of)
#   assets/heavy/resort: aframe, sf-cabin2, sf-cabin3, sf-chalet (зимните вили в ски курортите, resortview.js)
#   НЕ заменят забележителностите: hotel5-burj (Дубай, landmarks.js burjarab), hotel5-mbs (Сингапур, mbs2), resort/dubrovnik и
#   resort/grebeni (декорът на курорта Дубровник, resortview.js RESORT_LM).
# 8 сгради: 4 градски (модерна кула, гранд хотел, бутиков, подиум с казино) + 4 курортни (морски с тераси и басейн, бунгало/вила,
# шале-хотел, A-образна хижа). По образеца на nash_obshtestveni.py: параметри + сийд, един атлас (nash_atlas_hoteli.py) → един материал
# „nash_hoteli“ (нощем — нощната карта RGBA, alpha = група за гасене). Детайлите са в текстурата; гледа се отвисоко.
# Нощ: стаите — 6 групи (m0…m5) ПО ЕТАЖИ И БЛОКОВЕ; лоби, неон с имената, маркизата, басейните, гирляндите, прожекторите — винаги.
# avia_* — мигащи червени светлини (по високите). Координати като в three (Y нагоре, входът към +Z); износ export_yup → в Blender
# входът е към −Y. Основата — в (0,0,0), центърът на габарита. 1 единица = 1 м.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_hoteli -- blender -b --factory-startup --python nash_hoteli.py -- \
#       --atlas <atlas_hoteli.json> --out <raw папка> [--jobs all|име,име…] [--json hoteli.json]
#   (целият ред: ./nash_hoteli.sh — атлас → Blender → meshopt → webp → assets/nashi/hoteli)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/hoteli/atlas_hoteli.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/hoteli/raw')); os.makedirs(OUT, exist_ok=True)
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
    'hotel': dict(dark=0.22, v=[1, 2, 3, 3, 2, 1]),    # градски хотел: светят вечер, част — до късно
    'kurort': dict(dark=0.28, v=[1, 3, 3, 2, 2, 1]),   # курорт: вечерта на терасите, после гаснат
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
        mat = bpy.data.materials.get('nash_hoteli') or bpy.data.materials.new('nash_hoteli')
        o0 = s.m.obj('LOD0', mat); o1 = s.l.obj('LOD1', mat); av = [a.obj(f'avia_{k}', mat) for k, a in enumerate(s.avia)]
        vs = [o0.matrix_world @ v.co for v in o0.data.vertices]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        for o in [o0, o1] + av: o.data.transform(Matrix.Translation((-cx_, -cy_, -mz)))
        vs = [v.co for v in o0.data.vertices] + [v.co for o in av for v in o.data.vertices]
        meta.update(name=s.name, seed=s.seed, stil=s.st, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2))
        return o0, o1, av, meta


# ================================================================== допълнителни части за хотелите
def vsign(mm, x, z, y0, y1, d, cell, t=0.35):   # вертикална табела („нож“) перпендикулярно на лицето: текстът — отгоре надолу, от двете страни
    U0, U1, V0, V1 = uvr(cell)
    for sx in (1, -1):
        xx = x + sx * t / 2
        pts = [(xx, y1, z), (xx, y1, z + d), (xx, y0, z + d), (xx, y0, z)]
        uvs = [(U0, V1), (U0, V0), (U1, V0), (U1, V1)] if sx > 0 else [(U0, V0), (U0, V1), (U1, V1), (U1, V0)]
        mm.face(pts, uvs, (sx, 0, 0))
    mm.box(x - t / 2, x + t / 2, y0, y1, z, z + d, 'metal_tamen', skip='pxnx')
def gable_ov(b, x0, x1, z0, z1, y, h, ox, oz, cell, endc, lod=True, under='tamno_darvo'):   # двускатен със стрехи (било по Z): скатовете излизат с ox/oz, фронтоните — в равнината на стената
    xm = (x0 + x1) / 2; hw = (x1 - x0) / 2; sl = h / hw; ya = y - ox * sl; k = math.atan2(h, hw)
    for mm in ((b.m, b.l) if lod else (b.m,)):
        mm.planar([(x0 - ox, ya, z1 + oz), (x0 - ox, ya, z0 - oz), (xm, y + h, z0 - oz), (xm, y + h, z1 + oz)], cell, (-math.sin(k), math.cos(k), 0), ref=10.0)
        mm.planar([(x1 + ox, ya, z0 - oz), (x1 + ox, ya, z1 + oz), (xm, y + h, z1 + oz), (xm, y + h, z0 - oz)], cell, (math.sin(k), math.cos(k), 0), ref=10.0)
        mm.planar([(x0, y, z1), (x1, y, z1), (xm, y + h, z1)], endc, (0, 0, 1), ref=6.0); mm.planar([(x1, y, z0), (x0, y, z0), (xm, y + h, z0)], endc, (0, 0, -1), ref=6.0)
    b.m.planar([(x0 - ox, ya, z0 - oz), (x0 - ox, ya, z1 + oz), (xm, y + h - 0.01, z1 + oz), (xm, y + h - 0.01, z0 - oz)], under, (math.sin(k), -math.cos(k), 0))
    b.m.planar([(x1 + ox, ya, z1 + oz), (x1 + ox, ya, z0 - oz), (xm, y + h - 0.01, z0 - oz), (xm, y + h - 0.01, z1 + oz)], under, (-math.sin(k), -math.cos(k), 0))
    for zz, sg in ((z1 + oz, 1), (z0 - oz, -1)):   # челата (дъската по ръба на стрехата)
        b.m.planar([(x0 - ox, ya - 0.25, zz), (xm, y + h - 0.25, zz), (xm, y + h, zz), (x0 - ox, ya, zz)], 'tamno_darvo', (0, 0, sg))
        b.m.planar([(xm, y + h - 0.25, zz), (x1 + ox, ya - 0.25, zz), (x1 + ox, ya, zz), (xm, y + h, zz)], 'tamno_darvo', (0, 0, sg))
def palm(b, x, z, y0=0.0, h=7.0, seed=0):   # палма: ствол (4 страни) + 6 увиснали листа
    r = random.Random(seed); lean = r.uniform(-0.6, 0.6)
    b.m.cyl(x, z, y0, y0 + h, 0.22, 4, 'tamno_darvo'); tx, tz, ty = x + lean, z, y0 + h
    for k in range(6):
        a = k * math.pi / 3 + r.uniform(0, 0.4); L = 3.2; ex, ez = tx + math.cos(a) * L, tz + math.sin(a) * L; px, pz = -math.sin(a) * 0.7, math.cos(a) * 0.7
        b.m.planar([(tx + px * 0.3, ty, tz + pz * 0.3), (tx - px * 0.3, ty, tz - pz * 0.3), (ex - px, ty - 1.4, ez - pz), (ex + px, ty - 1.4, ez + pz)], 'palma', (0, 1, 0))
        b.m.planar([(ex + px, ty - 1.4, ez + pz), (ex - px, ty - 1.4, ez - pz), (tx - px * 0.3, ty - 0.02, tz - pz * 0.3), (tx + px * 0.3, ty - 0.02, tz + pz * 0.3)], 'palma', (0, -1, 0))
def flag(b, x, z, y, h=6.0):
    b.m.box(x - 0.07, x + 0.07, y, y + h, z - 0.07, z + 0.07, 'metal_svetal', skip='ny'); b.m.box(x + 0.07, x + 2.0, y + h - 1.4, y + h - 0.1, z - 0.03, z + 0.03, 'zname', skip='ny')
def tiles(mm, x0, x1, z0, z1, y, cell, tile):   # повтаряща се настилка (по tile м на клетка)
    nx, nz = max(1, round((x1 - x0) / tile)), max(1, round((z1 - z0) / tile))
    for i in range(nx):
        for j in range(nz):
            a0, a1, c0, c1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            mm.quad([(a0, y, c1), (a1, y, c1), (a1, y, c0), (a0, y, c0)], cell, (0, 1, 0))

# ================================================================== 8-те сгради
def hotel_kula():   # модерна хотелска кула: подиум (лоби + ресторант), кула 20 етажа стъкло с бели балкони, корона със „ARENTA“ (вместо hotel5-marriott)
    b = B('hotel_kula', 101, 'sb', 'hotel', 3.6); gh, fh = 5.6, 3.2
    P0 = rect(-19, 19, -14, 14); n = b.nb(38)
    y1 = b.walls(P0, gh, 1, 4.4, st='st', front_spec=b.gspec(n, door=n // 2, st='st', extra={n // 2 - 1: 'st_p0', n // 2 + 1: 'st_p0', 1: 'st_p1', 2: 'st_p1'}))
    b.flat(P0, y1, 'zelen_krov'); b.parapet(P0, y1, 1.1, 'parapet_staklo', capc='metal_svetal')
    b.canopy(-6, 6, 14, 6.0, 4.6, cell='cheren', lit='svet_topl'); b.sign(*segs(P0)[0], 13.0, 25.0, gh + 1.4, gh + 3.6, 'n_arenta', off=0.1)
    TP = rect(-12, 12, -10, 6); NF = 20; yt = y1
    for sg in segs(TP): b.fas(*sg, y1, NF, fh)
    yt = y1 + NF * fh; b.ring(TP, yt - 0.1, yt + 0.5, 0.3, 'metal_svetal', lod=True)
    CP = rect(-11, 11, -9, 5)   # короната: стъклена (скай бар), над нея плоча и табела от двете страни
    for sg in segs(CP): b.fas(*sg, yt + 0.5, 1, 4.4, st='st', bay=4.4)
    yc = yt + 4.9; b.ring(CP, yc, yc + 0.6, 0.6, 'bql', lod=True); b.flat(CP, yc + 0.6, 'krov_chakal')
    b.m.box(-11.6, 11.6, yc + 0.6, yc + 0.8, 5.55, 5.7, 'svet_bql', skip='ny')
    b.roofsign(-8, 8, 4.4, yc + 0.6, 3.2, 'n_arenta'); b.bulkhead(-9, -4, -8, -3, yc + 0.6, 2.6, st='st'); b.klima(2, -8, yc + 0.6, 3)
    b.mast(9, -7, yc + 0.6, 7.0); b.avia_light(-10.6, yc + 0.6, 4.4); b.avia_light(10.6, yc + 0.6, -8.4)
    for x in (-15, -10): flag(b, x, 17.5, 0.0, 9.0)
    for x in (10, 15): flag(b, x, 17.5, 0.0, 9.0)
    return b.done(dict(rol='градски: модерна хотелска кула', region='град (Америка; и навсякъде)', floors=NF + 3, zamenya=['hotels5/hotel5-marriott']))

def grand_hotel():   # класически гранд хотел: варовик, рустика, 5 етажа с ковани балкончета, мансарда с капандури, ъглови ротонди с куполи, козирка, знамена (вместо hotel5-paris)
    b = B('grand_hotel', 102, 'ka', 'hotel', 3.8); W, D, gh, fh, nf = 52.0, 26.0, 6.0, 3.8, 5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W)
    yt = b.walls(P, gh, nf, fh, front_spec=b.gspec(n, door=n // 2, extra={n // 2 - 1: 'ka_p0', n // 2 + 1: 'ka_p0', 2: 'ka_p1', 3: 'ka_p1', n - 3: 'ka_p1', n - 4: 'ka_p1'}))
    b.ring(P, gh - 0.2, gh + 0.3, 0.3, 'friz'); b.ring(P, yt - 0.3, yt + 0.4, 0.6, 'korniz_bql', lod=True)
    y0 = yt + 0.4; inn = offset(P, -2.2); ym = y0 + 4.6   # мансардата: стръмни скатове с капандури по осите
    for i, (p0, p1) in enumerate(segs(P)):
        i0, i1 = inn[i], inn[(i + 1) % 4]; o = sout(p0, p1); L = slen(p0, p1); nb_ = b.nb(L)
        for k in range(nb_):
            a, c = k / nb_, (k + 1) / nb_; lp = lambda P_, Q_, t: (P_[0] + (Q_[0] - P_[0]) * t, P_[1] + (Q_[1] - P_[1]) * t)
            A0, A1, B0, B1 = lp(p0, p1, a), lp(p0, p1, c), lp(i0, i1, a), lp(i0, i1, c)
            b.m.quad([(A0[0], y0, A0[1]), (A1[0], y0, A1[1]), (B1[0], ym, B1[1]), (B0[0], ym, B0[1])], f'mansarda_m{b.rng.choice([0, 0, 1, 1, 2])}', (o[0], 0.45, o[1]))
        b.l.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (i1[0], ym, i1[1]), (i0[0], ym, i0[1])], 'shist', (o[0], 0.45, o[1]))
    xs = [p[0] for p in inn]; zs = [p[1] for p in inn]
    b.hip(min(xs), max(xs), min(zs), max(zs), ym, 16, 'shist', o=0.0)
    for sx in (-1, 1):   # ъгловите ротонди
        cx_, cz_ = sx * W / 2, D / 2; r = 4.6
        b.m.cyl(cx_, cz_, 0, gh, r, 10, 'ka_p0' if sx < 0 else 'ka_p1', wrap=1.0)
        for f in range(nf): b.m.cyl(cx_, cz_, gh + f * fh, gh + (f + 1) * fh, r, 10, f'ka_m{b.rng.randrange(6)}')
        b.m.cyl(cx_, cz_, yt, yt + 0.8, r + 0.5, 10, 'korniz_bql'); b.m.dome(cx_, cz_, yt + 0.8, r + 0.2, 6.0, 10, 3, 'shist')
        b.m.box(cx_ - 0.1, cx_ + 0.1, yt + 6.8, yt + 9.0, cz_ - 0.1, cz_ + 0.1, 'zlato', skip='ny')
        b.l.box(cx_ - r, cx_ + r, 0, yt + 0.8, cz_ - r, cz_ + r, 'ka_lod', skip='ny', py='shist'); b.l.cone(cx_, cz_, yt + 0.8, yt + 6.8, r + 0.2, 4, 'shist')
    b.canopy(-7, 7, D / 2, 5.5, 4.4, cell='korniz_zlato', posts=True, lit='svet_topl')
    b.sign(*segs(P)[0], W / 2 - 9.0, W / 2 + 9.0, gh + 0.5, gh + 2.9, 'n_alberia', off=0.15)
    for x in (-5, 0, 5): flag(b, x, D / 2 + 5.4, 4.8, 3.5)
    for x in (-W / 2 + 10, W / 2 - 10): b.m.box(x - 0.6, x + 0.6, ym - 0.2, ym + 2.6, -1, 1, 'komin', skip='ny')
    return b.done(dict(rol='градски: класически гранд хотел', region='град (Западна Европа)', floors=nf + 2, zamenya=['hotels5/hotel5-paris']))

def butikov_hotel():   # бутиков хотел: тухла, 5 етажа, тента над ресторанта, „Lira“ + вертикално „HOTEL“, бар на покрива с гирлянди и пергола (нов вариант)
    b = B('butikov_hotel', 103, 'tu', 'hotel', 3.6); W, D, gh, fh, nf = 18.0, 16.0, 4.6, 3.4, 5
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W)
    yt = b.walls(P, gh, nf, fh, front_spec=b.gspec(n, door=n // 2, extra={0: 'tu_p1', 1: 'tu_p1', n - 1: 'tu_p0'}))
    b.ring(P, gh - 0.1, gh + 0.25, 0.2, 'korniz_tamen'); b.ring(P, yt - 0.2, yt + 0.5, 0.45, 'korniz_tamen', lod=True)
    b.flat(P, yt + 0.5, 'krov_bitum'); b.parapet(P, yt + 0.5, 1.1, 'tu_stena', capc='kamak_svetal')
    y = yt + 0.5; tiles(b.m, -W / 2 + 0.4, W / 2 - 0.4, -1, D / 2 - 0.4, y + 0.05, 'paluba', 4.0)   # барът на покрива: палуба, пергола, гирлянди
    for x in (-W / 2 + 1, 0, W / 2 - 1):
        for z in (-0.5, D / 2 - 1): b.m.box(x - 0.1, x + 0.1, y, y + 2.8, z - 0.1, z + 0.1, 'cheren', skip='ny')
    for z in (-0.5, D / 2 - 1, (D / 2 - 1.5) / 2): b.m.box(-W / 2 + 1, W / 2 - 1, y + 2.6, y + 2.8, z - 0.25, z + 0.25, 'girlyanda', skip='ny', ny='svet_topl')
    b.m.box(-6, 6, y + 1.1, y + 1.4, D / 2 - 1.2, D / 2 - 0.7, 'girlyanda', skip='ny')
    for mm in (b.m, b.l): mm.box(-W / 2 + 0.5, -3, y, y + 3.0, -D / 2 + 0.5, -3, 'tu_stena', skip='ny', py='krov_bitum')
    bw = W / n; b.m.box(-W / 2, -W / 2 + 2 * bw, gh - 1.4, gh - 0.9, D / 2, D / 2 + 2.2, 'tenta_zelena', ny='svet_topl')
    b.sign(*segs(P)[0], W / 2 - 4.0, W / 2 + 4.0, gh + 0.4, gh + 2.6, 'n_lira', off=0.1)
    vsign(b.m, W / 2 - 1.2, D / 2, gh + 1.0, gh + 1.0 + 4 * fh - 1.0, 1.6, 'n_hotel_v'); vsign(b.l, W / 2 - 1.2, D / 2, gh + 1.0, gh + 1.0 + 4 * fh - 1.0, 1.6, 'n_hotel_v')
    b.canopy(-1.6, 1.6, D / 2, 1.6, 3.4, cell='cheren', posts=False, lit='svet_topl')
    return b.done(dict(rol='градски: бутиков хотел', region='град (стар център)', floors=nf + 1, zamenya=[]))

def hotel_kazino():   # хотел на подиум с казино: подиум 3 етажа (LED фасада, маркиза, „CASINO“), басейн на покрива, две стъклени кули 16/22 етажа, „NOVA PALMA“ (вместо hotel5-ostriv)
    b = B('hotel_kazino', 104, 'st', 'hotel', 3.8); W, D, gh = 56.0, 40.0, 6.4
    P = rect(-W / 2, W / 2, -D / 2, D / 2); S_ = segs(P); n = b.nb(W)
    for k, sg in enumerate(S_):
        nn = b.nb(slen(*sg)); b.parter(*sg, gh, b.gspec(nn, door=(nn // 2 if k == 0 else None)), lodc='st_p0')
        if k == 0:
            for a0, a1, c in ((0, 22, 'led'), (22, 34, None), (34, 56, 'led')):
                if c:
                    for mm in (b.m, b.l): wrect(mm, *sg, a0, a1, gh, gh + 8.0, c)
                else:
                    for f in range(2):
                        for i in range(4): wrect(b.m, *sg, a0 + i * 3, a0 + (i + 1) * 3, gh + f * 4.0, gh + (f + 1) * 4.0, f'st_m{b.rng.randrange(6)}')
                    wrect(b.l, *sg, a0, a1, gh, gh + 8.0, 'st_lod', u=(0, 1), v=(0, 0.5))
        else: b.fas(*sg, gh, 2, 4.0)
    yt = gh + 8.0; b.ring(P, yt - 0.1, yt + 0.4, 0.4, 'korniz_zlato', lod=True)
    b.flat(P, yt + 0.4, 'plochki', ref=8.0); b.parapet(P, yt + 0.4, 1.1, 'parapet_staklo', capc='metal_svetal')
    y = yt + 0.4
    for mm in (b.m, b.l): mm.box(-14, 10, y, y + 0.3, 3, 15, 'bql', skip='ny', py='basein')
    for x0 in (-14, -6, 2): b.m.planar([(x0, y + 0.03, 19), (x0 + 8, y + 0.03, 19), (x0 + 8, y + 0.03, 16), (x0, y + 0.03, 16)], 'shezlongi', (0, 1, 0))
    for x in (-18, 14): palm(b, x, 17, y, 5.0, seed=x)
    b.m.box(-W / 2, W / 2, y + 1.15, y + 1.35, D / 2 - 0.1, D / 2 + 0.1, 'girlyanda', skip='ny')
    b.m.box(-8, 8, 5.0, 6.2, D / 2, D / 2 + 5.0, 'markiza', ny='svet_zlato', py='metal_tamen'); b.l.box(-8, 8, 5.0, 6.2, D / 2, D / 2 + 5.0, 'markiza', skip='ny')
    for x in (-7.6, 7.6): b.m.cyl(x, D / 2 + 4.6, 0, 5.0, 0.2, 6, 'zlato')
    vsign(b.m, -W / 2 + 1.0, D / 2, 2.0, yt - 0.5, 2.0, 'n_casino_v'); vsign(b.l, -W / 2 + 1.0, D / 2, 2.0, yt - 0.5, 2.0, 'n_casino_v')
    tops = []
    for (x0, x1, z0, z1, nf) in ((-24, -6, -17, -3, 16), (6, 24, -19, -5, 22)):   # кулите
        TP = rect(x0, x1, z0, z1)
        for sg in segs(TP): b.fas(*sg, y, nf, 3.3)
        y2 = y + nf * 3.3; b.ring(TP, y2 - 0.1, y2 + 0.5, 0.35, 'korniz_zlato', lod=True); b.flat(TP, y2 + 0.5, 'krov_chakal')
        b.m.box(x0 - 0.35, x1 + 0.35, y2 - 0.6, y2 - 0.1, z1, z1 + 0.4, 'svet_zlato', skip='ny'); tops.append((x0, x1, z0, z1, y2 + 0.5))
        b.avia_light(x0 + 0.6, y2 + 0.5, z0 + 0.6); b.avia_light(x1 - 0.6, y2 + 0.5, z1 - 0.6); b.klima(x0 + 2, z0 + 2, y2 + 0.5, 3)
    x0, x1, z0, z1, y2 = tops[1]; b.roofsign(x0 + 0.5, x1 - 0.5, z1 - 0.4, y2, 4.0, 'n_novapalma')
    x0, x1, z0, z1, y2 = tops[0]; b.roofsign(x0 + 1.5, x1 - 1.5, z1 - 0.4, y2, 3.0, 'n_novapalma')
    return b.done(dict(rol='градски: хотел на подиум с казино и басейн на покрива', region='град (България и Източна Европа; и курорти)', floors=25, zamenya=['hotels5/hotel5-ostriv']))

def morski_hotel():   # морски хотел: бял, 8 етажа, стъпаловидни тераси към морето (+Z), теракотени стълбищни кули, басейн с шезлонги и палми пред него (вместо hotel5-rosa)
    b = B('morski_hotel', 105, 'bl', 'kurort', 3.6); W, D, gh, fh, NF, st = 60.0, 24.0, 5.0, 3.2, 7, 2.4
    z1 = D / 2; P0 = rect(-W / 2, W / 2, -D / 2, z1); n = b.nb(W)
    b.walls(P0, gh, 0, fh, front_spec=b.gspec(n, door=n // 2, extra={n // 2 - 1: 'bl_p0', n // 2 + 1: 'bl_p0', 2: 'bl_p1', 3: 'bl_p1', 4: 'bl_p1'}))
    y = gh
    for k in range(1, NF + 1):   # етажите: всеки отстъпва назад → тераса отпред
        zf = z1 - k * st; zp = z1 - (k - 1) * st
        tiles(b.m, -W / 2, W / 2, zf, zp, y + 0.01, 'plochki', 6.0); tiles(b.l, -W / 2, W / 2, zf, zp, y + 0.01, 'plochki', 30.0)
        for mm in (b.m,): wrect(mm, (-W / 2, zp), (W / 2, zp), 0, W, y, y + 1.1, 'parapet_staklo')
        b.m.box(-W / 2, W / 2, y - 0.25, y + 0.05, zp - 0.05, zp + 0.12, 'teracota', skip='ny')
        F = [(-W / 2, zf), (W / 2, zf)]; b.fas(*F, y, 1, fh)
        for sg in (((W / 2, zf), (W / 2, -D / 2)), ((-W / 2, -D / 2), (-W / 2, zf))): b.fas(*sg, y, 1, fh, bay=3.0)
        y += fh
    b.fas((W / 2, -D / 2), (-W / 2, -D / 2), gh, NF, fh)   # гърбът — наведнъж
    zt = z1 - NF * st; PT = rect(-W / 2, W / 2, -D / 2, zt); b.flat(PT, y, 'krov_chakal'); b.parapet(PT, y, 1.0, 'bl_stena', capc='teracota')
    b.roofsign(-12, 12, zt - 0.4, y + 1.0, 3.4, 'n_azurella')
    for sx in (-1, 1):   # теракотените стълбищни кули в краищата
        x0, x1 = (W / 2, W / 2 + 5) if sx > 0 else (-W / 2 - 5, -W / 2); TP = rect(x0, x1, -D / 2, -D / 2 + 9)
        yy = b.walls(TP, gh, NF, fh, st='te'); b.flat(TP, yy + 1.5); b.hip(x0, x1, -D / 2, -D / 2 + 9, yy + 0.2, 26, 'keremidi', o=0.4)
        for mm in (b.m, b.l): prism(mm, TP, yy, yy + 0.2, 'te_stena')
    # пред хотела: тераса с плочки, басейн (свети нощем), шезлонги, палми, гирлянд по ръба
    zd0, zd1 = z1, z1 + 22
    b.l.box(-W / 2 - 5, W / 2 + 5, 0, 0.3, zd0, zd1, 'stalbi', skip='ny', py='plochki')
    tiles(b.m, -W / 2 - 5, W / 2 + 5, zd0, zd1, 0.3, 'plochki', 7.0); b.m.box(-W / 2 - 5, W / 2 + 5, 0, 0.3, zd0, zd1, 'stalbi', skip='nypy')
    for mm in (b.m, b.l): mm.box(-16, 16, 0.3, 0.42, zd0 + 5, zd0 + 15, 'bql', skip='ny', py='basein')
    for mm in (b.m, b.l): mm.box(19, 27, 0.3, 0.42, zd0 + 6, zd0 + 12, 'bql', skip='ny', py='basein')
    for x0 in range(-32, 32, 8): b.m.planar([(x0, 0.32, zd0 + 20), (x0 + 8, 0.32, zd0 + 20), (x0 + 8, 0.32, zd0 + 17), (x0, 0.32, zd0 + 17)], 'shezlongi', (0, 1, 0))
    for k, x in enumerate((-30, -22, 22, 30, -26, 26)): palm(b, x, zd0 + (4 if k < 4 else 14), 0.3, 6.5 + (k % 3), seed=k + 5)
    b.m.box(-W / 2 - 5, W / 2 + 5, 0.3, 0.6, zd1 - 0.3, zd1, 'girlyanda', skip='ny')
    b.canopy(-5, 5, z1, 3.5, 3.6, cell='teracota', posts=False, lit='svet_topl')
    return b.done(dict(rol='курортен: морски хотел с тераси и басейн', region='море (и курортният 5★ в града)', floors=NF + 1, zamenya=['hotels5/hotel5-rosa']))

def bungalo():   # дървено бунгало/вила: на колове, веранда с парапет, двускатен покрив от шинди със стрехи, фенер (вместо resort/sf-cabin2, sf-cabin3)
    b = B('bungalo', 106, 'dv', 'kurort', 2.6); W, D, y0, fh = 9.0, 7.0, 0.8, 3.0
    P = rect(-W / 2, W / 2, -D / 2, D / 2)
    for x in (-W / 2 + 0.3, 0, W / 2 - 0.3):   # коловете
        for z in (-D / 2 + 0.3, D / 2 + 2.5): b.m.box(x - 0.15, x + 0.15, 0, y0, z - 0.15, z + 0.15, 'tamno_darvo', skip='nypy')
    for mm in (b.m, b.l): mm.box(-W / 2 - 0.3, W / 2 + 0.3, y0 - 0.25, y0, -D / 2 - 0.3, D / 2 + 2.8, 'tamno_darvo', skip='ny', py='paluba')
    n = b.nb(W); b.parter(*segs(P)[0], fh, ['dv_m1', 'dv_vrata', 'dv_m3'] if n == 3 else ['dv_m1'] + ['dv_vrata'] + ['dv_m3'] * (n - 2), lodc='dv_stena', y0=y0)
    for sg in segs(P)[1:]: b.fas(*sg, y0, 1, fh)
    for z in (D / 2 + 2.75,):   # парапетът на верандата
        b.m.box(-W / 2 - 0.3, -1.0, y0, y0 + 1.0, z - 0.05, z + 0.05, 'parapet_darvo', skip='ny'); b.m.box(1.0, W / 2 + 0.3, y0, y0 + 1.0, z - 0.05, z + 0.05, 'parapet_darvo', skip='ny')
    for sx in (-1, 1): b.m.box(sx * (W / 2 + 0.25) - 0.05, sx * (W / 2 + 0.25) + 0.05, y0, y0 + 1.0, D / 2, D / 2 + 2.8, 'parapet_darvo', skip='ny')
    for x in (-W / 2 + 0.2, W / 2 - 0.2): b.m.box(x - 0.12, x + 0.12, y0, y0 + fh + 0.6, D / 2 + 2.5, D / 2 + 2.74, 'tamno_darvo', skip='ny')   # колоните на верандата
    b.m.box(-0.8, 0.8, 0, y0, D / 2 + 2.8, D / 2 + 3.8, 'tamno_darvo', skip='ny', py='paluba')   # стъпала
    gable_ov(b, -W / 2, W / 2, -D / 2, D / 2, y0 + fh, 2.6, 0.6, 0.4, 'shindla', 'dv_stena')
    b.m.planar([(-W / 2 - 0.3, y0 + fh + 0.3, D / 2 + 2.8), (W / 2 + 0.3, y0 + fh + 0.3, D / 2 + 2.8), (W / 2 + 0.3, y0 + fh, D / 2 + 0.4), (-W / 2 - 0.3, y0 + fh, D / 2 + 0.4)], 'shindla', (0, 1, 0.1))   # навесът над верандата
    b.m.box(-W / 2 - 0.3, W / 2 + 0.3, y0 + fh - 0.05, y0 + fh + 0.3, D / 2 + 2.6, D / 2 + 2.8, 'girlyanda', skip='ny')
    b.m.box(1.1, 1.4, y0 + 2.1, y0 + 2.5, D / 2, D / 2 + 0.15, 'svet_topl')
    b.m.box(W / 2 - 2.0, W / 2 - 1.2, y0 + fh + 1.0, y0 + fh + 3.4, -1.0, -0.2, 'komin', skip='ny')
    return b.done(dict(rol='курортен: дървено бунгало/вила', region='плаж и планина (вилите в курортите)', floors=1, zamenya=['resort/sf-cabin2', 'resort/sf-cabin3']))

def shale():   # шале-хотел: каменен цокъл, 2 дървени етажа с балкони по лицето, широк покрив от шинди, „CHALET EDELVIA“, комин (вместо resort/sf-chalet)
    b = B('shale', 107, 'dv', 'kurort', 2.8); W, D, gh, fh = 13.0, 10.0, 3.2, 3.0
    P = rect(-W / 2, W / 2, -D / 2, D / 2); n = b.nb(W)
    sp = b.gspec(n, door=n // 2, st='km'); y = gh
    for k, sg in enumerate(segs(P)): b.parter(*sg, gh, sp if k == 0 else ['km_m' + str(b.rng.randrange(6)) if i % 2 else 'km_stena' for i in range(b.nb(slen(*sg)))], lodc='km_stena')
    for sg in segs(P): b.fas(*sg, gh, 2, fh)
    yt = gh + 2 * fh
    for f in range(2):   # балконите по лицето (дървен парапет, отдолу — лампички)
        yb = gh + f * fh
        b.m.box(-W / 2 - 0.4, W / 2 + 0.4, yb - 0.2, yb, D / 2, D / 2 + 1.4, 'tamno_darvo', ny='balkon_dolu', py='paluba'); b.l.box(-W / 2 - 0.4, W / 2 + 0.4, yb - 0.2, yb, D / 2, D / 2 + 1.4, 'tamno_darvo', skip='ny', py='paluba')
        b.m.box(-W / 2 - 0.4, W / 2 + 0.4, yb, yb + 1.0, D / 2 + 1.3, D / 2 + 1.4, 'parapet_darvo', skip='ny')
        for sx in (-1, 1): b.m.box(sx * (W / 2 + 0.35) - 0.05, sx * (W / 2 + 0.35) + 0.05, yb, yb + 1.0, D / 2, D / 2 + 1.4, 'parapet_darvo', skip='ny')
    gable_ov(b, -W / 2, W / 2, -D / 2, D / 2, yt, 4.4, 1.2, 1.8, 'shindla', 'dv_stena')
    b.m.planar([(-1.4, yt + 0.6, D / 2 + 0.02), (1.4, yt + 0.6, D / 2 + 0.02), (1.4, yt + 2.6, D / 2 + 0.02), (-1.4, yt + 2.6, D / 2 + 0.02)], 'dv_m0', (0, 0, 1))   # таванската стая
    b.sign(*segs(P)[0], W / 2 - 4.2, W / 2 + 4.2, gh - 1.2, gh - 0.3, 'n_edelvia', off=0.12)
    b.m.box(2.6, 3.6, yt + 1.6, yt + 5.6, -2.5, -1.5, 'komin', skip='ny'); b.l.box(2.6, 3.6, yt + 1.6, yt + 5.6, -2.5, -1.5, 'komin', skip='ny')
    for x in (-1.6, 1.6): b.m.box(x - 0.15, x + 0.15, 2.0, 2.4, D / 2, D / 2 + 0.2, 'svet_topl')
    return b.done(dict(rol='курортен: планински хотел/шале', region='планина (зимните курорти)', floors=4, zamenya=['resort/sf-chalet']))

def hizha_aframe():   # A-образна хижа: покривът до земята (тъмна ламарина), остъклен фронтон, веранда, каменен комин (вместо resort/aframe)
    b = B('hizha_aframe', 108, 'dv', 'kurort', 2.6); W, D, y0, H = 8.0, 9.0, 0.5, 8.4
    for mm in (b.m, b.l): mm.box(-W / 2 - 0.4, W / 2 + 0.4, 0, y0, -D / 2 - 0.4, D / 2 + 3.2, 'beton_tamen', skip='ny', py='paluba')
    gable_ov(b, -W / 2, W / 2, -D / 2, D / 2, y0, H, 0.3, 0.7, 'lamarina_tamna', 'dv_stena')
    xm = 0.0
    for zz, sg in ((D / 2 + 0.02, 1),):   # остъкленият триъгълник и вратата
        b.m.planar([(-2.9, y0 + 2.6, zz), (2.9, y0 + 2.6, zz), (0, y0 + 7.4, zz)], 'st_m1', (0, 0, sg))
        for k, x in enumerate((-2.9, -0.9, 0.9)): b.m.quad([(x, y0, zz), (x + 2.0 if x < 0.9 else 2.9, y0, zz), (x + 2.0 if x < 0.9 else 2.9, y0 + 2.6, zz), (x, y0 + 2.6, zz)], ['st_m3', 'dv_vrata', 'st_m0'][k], (0, 0, 1))
        b.l.planar([(-2.9, y0, zz), (2.9, y0, zz), (0, y0 + 7.4, zz)], 'st_m1', (0, 0, sg))
    b.m.box(-W / 2 - 0.4, W / 2 + 0.4, y0, y0 + 1.0, D / 2 + 3.1, D / 2 + 3.2, 'parapet_darvo', skip='ny')
    b.m.box(-W / 2 - 0.4, W / 2 + 0.4, y0 + 0.85, y0 + 1.05, D / 2 + 3.0, D / 2 + 3.25, 'girlyanda', skip='ny')
    b.m.box(2.0, 3.0, 0, y0 + H + 0.6, -2.0, -1.0, 'komin', skip='ny'); b.l.box(2.0, 3.0, y0 + 4, y0 + H + 0.6, -2.0, -1.0, 'komin', skip='ny')
    b.m.box(-0.2, 0.2, y0 + 2.8, y0 + 3.1, D / 2 + 0.05, D / 2 + 0.3, 'svet_topl')
    b.m.box(-W / 2 - 0.2, -W / 2 + 1.2, y0, y0 + 0.9, D / 2 + 1.0, D / 2 + 2.6, 'svetlo_darvo', skip='ny')   # дървата за огрев
    return b.done(dict(rol='курортен: хижа A-образна', region='планина (зимните вили)', floors=2, zamenya=['resort/aframe']))

SGRADI = {f.__name__: f for f in (hotel_kula, grand_hotel, butikov_hotel, hotel_kazino, morski_hotel, bungalo, shale, hizha_aframe)}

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
json.dump(info, open(os.path.join(OUT, arg('--json', 'hoteli.json')), 'w'), ensure_ascii=False, indent=1)
