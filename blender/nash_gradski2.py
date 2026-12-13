# НАШИТЕ ГРАДСКИ СГРАДИ, група „gradski2“ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените
# shops/cafe-corner(2) → kafene_aglovo_eu, shops/cafe-prosa → kafene_nisko, blocks/stalin → stalinska_kula (zamenya в gradski2.json).
# По образеца на nash_gradski.py (помощниците M / wrect / prism / offset са копие оттам): един атлас (nash_atlas_gradski2.py)
# → един материал „nash_gradski2“ (в играта — nashigrad.js, група gradski2; нощем — нощната карта, alpha = група за гасене).
# Детайлите са в текстурата; геометрията — стени от модули „ос × етаж“, корнизи, сенници, капандури, масички (ниско-полигонални).
# Координати като в three (Y нагоре, входът към +Z); износ export_yup → в Blender входът е към −Y. Основата — в (0,0,0), центърът на габарита.
# Бюджет: кафенетата — градска сграда (≤ 3 000 / 800 и ≤ 1 500 / 500 △); сталинската кула ≤ 6 000 / 1 500 △ — над бюджета за градска
# сграда, защото е забележима доминанта (~95 м, вижда се от целия град и отблизо: стъпала, пинакли, шпил със звезда).
# Проверка на нормалите: лъч от всяко лице навън — ако удари задната страна на друго лице, лицето е обърнато (поле obr в json, %).
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_gradski2 -- blender -b --factory-startup --python nash_gradski2.py -- \
#       --atlas out/gradski2/atlas_gradski2.json --out out/gradski2/raw [--jobs all|име,име…] [--json gradski2.json]
#   (целият ред: ./nash_gradski2.sh — атлас → Blender → meshopt → webp → assets/nashi/gradski2)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/gradski2/atlas_gradski2.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/gradski2/raw')); os.makedirs(OUT, exist_ok=True)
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

# ================================================================== общи части за трите сгради
def rot(cx, cz, ang, lx, lz): return (cx + lx * math.cos(ang) - lz * math.sin(ang), cz + lx * math.sin(ang) + lz * math.cos(ang))
def rbox(m, cx, cz, ang, hx, hz, y0, y1, cell, top=None, bottom=False):   # завъртяна кутия (мебели): страни + горе (+ долу)
    poly = [rot(cx, cz, ang, *p) for p in ((-hx, hz), (hx, hz), (hx, -hz), (-hx, -hz))]
    prism(m, poly, y0, y1, cell, top=top or cell)
    if bottom: m.planar([(p[0], y0, p[1]) for p in poly], top or cell, (0, -1, 0))
def ring(m, l, poly, y0, y1, o, cell, lod=False):   # корниз/пояс: изтеглен многоъгълник, изнесен с o, горе — ивици по сегментите
    pp = offset(poly, o); prism(m, pp, y0, y1, cell)
    for i, (p0, p1) in enumerate(segs(poly)):
        i0, i1 = pp[i], pp[(i + 1) % len(pp)]
        m.planar([(p0[0], y1, p0[1]), (p1[0], y1, p1[1]), (i1[0], y1, i1[1]), (i0[0], y1, i0[1])], cell, (0, 1, 0))
        m.planar([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (i1[0], y0, i1[1]), (i0[0], y0, i0[1])], cell, (0, -1, 0))   # отдолу (гледа се отблизо)
    if lod: prism(l, pp, y0, y1, cell)
def parapet(m, l, poly, y, h, cell, t=0.25, capc='kamak_svetal', lod=True):   # атика/балюстрада: стената продължава над покрива, отгоре — капак
    inn = offset(poly, -t)
    for mm in ((m, l) if lod else (m,)):
        prism(mm, poly, y, y + h, cell)
        for p0, p1 in segs(inn): o = sout(p0, p1); mm.quad([(p1[0], y, p1[1]), (p0[0], y, p0[1]), (p0[0], y + h, p0[1]), (p1[0], y + h, p1[1])], cell, (-o[0], 0, -o[1]))
        for (a, b), (c, d) in zip(segs(poly), segs(inn)): mm.planar([(a[0], y + h, a[1]), (b[0], y + h, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1])], capc, (0, 1, 0))
def flat(m, l, poly, y, cell, ref=12.0):
    for mm in (m, l): mm.planar([(p[0], y, p[1]) for p in poly], cell, (0, 1, 0), ref=ref)
def pyramid(m, poly, y0, apex, cell, ref=None):   # шатра от многоъгълника към върха (x, y, z)
    for p0, p1 in segs(poly):
        o = sout(p0, p1); m.planar([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), apex], cell, (o[0], 0.7, o[1]), ref=ref)

class Var:   # нощните варианти: блокове от съседни оси по етажи (не шахматна дъска) → прозорците гаснат на групи
    def __init__(s, seed, pref, vs=('m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0', 't1')): s.rng = random.Random(seed); s.pref = pref; s.vs = vs; s.c = {}
    def __call__(s, key, f, i, blk=2):
        k = (key, f, i // blk)
        if k not in s.c: s.c[k] = s.rng.choice(s.vs)
        return f'{s.pref}_{s.c[k]}'

def fas(m, l, p0, p1, y0, nf, fh, var, key, lodc, bay=3.0, a0=0.0, a1=None, blind=None, lodrows=4):
    # фасада на сегмент: nf етажа × оси от модули (var), LOD1 — блокове 4 оси × lodrows етажа от клетката lodc
    L = (slen(p0, p1) if a1 is None else a1) - a0; n = max(1, round(L / bay)); bw = L / n
    for f in range(nf):
        for i in range(n): wrect(m, p0, p1, a0 + i * bw, a0 + (i + 1) * bw, y0 + f * fh, y0 + (f + 1) * fh, blind or var(key, f, i))
    if blind: wrect(l, p0, p1, a0, a0 + L, y0, y0 + nf * fh, blind); return n, bw
    for fb in range(0, nf, lodrows):
        k = min(lodrows, nf - fb)
        for ib in range(0, n, 4):
            j = min(4, n - ib); wrect(l, p0, p1, a0 + ib * bw, a0 + (ib + j) * bw, y0 + fb * fh, y0 + (fb + k) * fh, lodc, 0, (0, j / 4), (0, k / lodrows))
    return n, bw
def parter(m, l, p0, p1, y0, gh, spec, lodc, a0=0.0, a1=None, lodu=None):   # партер: една клетка на ос; LOD1 — една клетка, разтеглена
    L = (slen(p0, p1) if a1 is None else a1) - a0; n = len(spec); bw = L / n
    for i, c in enumerate(spec): wrect(m, p0, p1, a0 + i * bw, a0 + (i + 1) * bw, y0, y0 + gh, c)
    wrect(l, p0, p1, a0, a0 + L, y0, y0 + gh, lodc, 0, lodu or (0, min(1, n / 4)))

def tenta(m, l, p0, p1, a0, a1, y, d, drop, top, chelo, dolu, parts=1):   # сенник: наклонена горна страна, чело (на части — надписът не се разтяга), долу, странични триъгълници
    o = sout(p0, p1); L_ = slen(p0, p1); t = ((p1[0] - p0[0]) / L_, (p1[1] - p0[1]) / L_)
    for k in range(parts):
        b0 = a0 + (a1 - a0) * k / parts; b1 = a0 + (a1 - a0) * (k + 1) / parts
        A0, A1 = spt(p0, p1, b0, 0.02), spt(p0, p1, b1, 0.02); B0, B1 = spt(p0, p1, b0, d), spt(p0, p1, b1, d)
        m.quad([(B0[0], y - drop, B0[1]), (B1[0], y - drop, B1[1]), (A1[0], y, A1[1]), (A0[0], y, A0[1])], top, (o[0], 1.2, o[1]))
        m.quad([(B0[0], y - drop - 0.3, B0[1]), (B1[0], y - drop - 0.3, B1[1]), (B1[0], y - drop, B1[1]), (B0[0], y - drop, B0[1])], chelo, (o[0], 0, o[1]))
        m.quad([(A0[0], y - 0.02, A0[1]), (A1[0], y - 0.02, A1[1]), (B1[0], y - drop - 0.3, B1[1]), (B0[0], y - drop - 0.3, B0[1])], dolu, (o[0] * 0.3, -1, o[1] * 0.3))
        l.quad([(B0[0], y - drop - 0.3, B0[1]), (B1[0], y - drop - 0.3, B1[1]), (A1[0], y, A1[1]), (A0[0], y, A0[1])], top, (o[0], 1.2, o[1]))
    for a, sg in ((a0, -1), (a1, 1)):   # страните (триъгълник + ивицата на челото)
        A_, B_ = spt(p0, p1, a, 0.02), spt(p0, p1, a, d)
        m.face([(A_[0], y, A_[1]), (B_[0], y - drop, B_[1]), (B_[0], y - drop - 0.3, B_[1])], [uvr(top, 0, 0)[0::2], uvr(top, 1, 1)[0::2], uvr(top, 1, 1)[1::2]], (sg * t[0], 0, sg * t[1]))

def masa(m, x, z, chairs, umbrella=True, rc=0.62):   # масичка: кръгъл мраморен плот, крак, столове (ратан) и чадър
    m.cyl(x, z, 0.71, 0.75, 0.36, 10, 'metal_tamen', top='plot'); m.planar([(x + 0.36 * math.cos(2 * math.pi * k / 10), 0.71, z + 0.36 * math.sin(2 * math.pi * k / 10)) for k in range(10)], 'metal_tamen', (0, -1, 0))
    m.cyl(x, z, 0.0, 0.71, 0.04, 4, 'metal_tamen'); rbox(m, x, z, 0.4, 0.2, 0.2, 0.0, 0.03, 'metal_tamen')
    for a in chairs:   # a — ъгълът на стола около масата
        cxc, czc = x + rc * math.cos(a), z + rc * math.sin(a); dx, dz = x - cxc, z - czc; ang = math.atan2(-dx, dz)
        rbox(m, cxc, czc, ang, 0.21, 0.21, 0.42, 0.47, 'stol', bottom=True)   # седалка
        bx, bz = rot(cxc, czc, ang, 0, -0.19); rbox(m, bx, bz, ang, 0.21, 0.025, 0.47, 0.92, 'stol')   # облегалка
        for sx in (-0.18, 0.18): lx, lz = rot(cxc, czc, ang, sx, 0); rbox(m, lx, lz, ang, 0.015, 0.19, 0.0, 0.42, 'metal_tamen')   # краката (две рамки)
    if umbrella:
        m.cyl(x, z, 0.75, 2.45, 0.03, 4, 'metal_tamen'); y0, r, n = 2.05, 1.15, 8
        m.cone(x, z, y0, 2.55, r, n, 'chadar')
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            m.planar([(x + r * math.cos(a0), y0, z + r * math.sin(a0)), (x + r * math.cos(a1), y0, z + r * math.sin(a1)), (x, y0 + 0.3, z)], 'chadar', (0, -1, 0))
        m.cyl(x, z, y0 - 0.14, y0, r, n, 'chadar')   # волан (зеленият кант е долу в клетката)

# ================================================================== 1. ъглово европейско кафене (замества shops/cafe-corner, cafe-corner2)
def kafene_aglovo_eu():
    m, l = M(), M(); V = Var(11, 'fr', ('m0', 'm1', 'm2', 'm3', 'm4', 'm5', 't0'))
    W, D, c, gh, fh = 10.0, 10.0, 1.8, 4.2, 3.5
    P = [(-W / 2, D / 2), (W / 2 - c, D / 2), (W / 2, D / 2 - c), (W / 2, -D / 2), (-W / 2, -D / 2)]; S_ = segs(P)   # отсечен ъгъл към кръстовището (+X, +Z)
    parter(m, l, *S_[0], 0, gh, ['fr_vitrina0', 'fr_vitrina1', 'fr_vitrina0'], 'fr_lod_p', lodu=(0, 0.75))
    parter(m, l, *S_[1], 0, gh, ['fr_vrata'], 'fr_vrata', lodu=(0, 1))
    parter(m, l, *S_[2], 0, gh, ['fr_vitrina1', 'fr_vitrina0', 'fr_ulaz'], 'fr_lod_p', lodu=(0, 0.75))
    parter(m, l, *S_[3], 0, gh, ['fr_rustika', 'fr_p0', 'fr_rustika', 'fr_p1'], 'fr_rustika', lodu=(0, 1))
    parter(m, l, *S_[4], 0, gh, ['fr_p1', 'fr_rustika', 'fr_p0', 'fr_rustika'], 'fr_rustika', lodu=(0, 1))
    for k, s_ in enumerate(S_):   # етажът: френски прозорци с капаци; LOD1 — лента 4 оси
        n, bw = fas(m, l, *s_, gh, 1, fh, V, k, 'fr_lod', bay=2.7, lodrows=1)
        if k <= 2:   # сандъчета с цветя под прозорците на уличните фасади
            for i in range(n): wslab(m, *s_, i * bw + bw * 0.27, (i + 1) * bw - bw * 0.27, gh + 0.32, gh + 0.55, 0.0, 0.28, 'fr_cvetya', top='fr_cvetya')
    yt = gh + fh
    ring(m, l, P, gh - 0.12, gh + 0.12, 0.1, 'korniz_svetal'); ring(m, l, P, yt - 0.15, yt + 0.3, 0.35, 'korniz_svetal', lod=True)
    # мансарда: стръмен скат от шисти (на многоъгълника) + ниска шатра горе → било ~14 м; капандури по всички страни
    y0, h, ins = yt + 0.3, 3.5, 1.3; O = offset(P, 0.1); I = offset(P, -ins)
    for mm in (m, l):
        for (a, b), (cc, d) in zip(segs(O), segs(I)): o = sout(a, b); mm.planar([(a[0], y0, a[1]), (b[0], y0, b[1]), (d[0], y0 + h, d[1]), (cc[0], y0 + h, cc[1])], 'shist', (o[0], 0.35, o[1]), ref=8.0)
        cxi, czi = sum(p[0] for p in I) / len(I), sum(p[1] for p in I) / len(I); pyramid(mm, I, y0 + h, (cxi, 14.0, czi), 'shist', ref=8.0)
    dorm = {0: (2.2, 6.0), 1: (None,), 2: (2.2, 6.0), 3: (3.0, 7.0), 4: (3.0, 7.0)}
    for k, s_ in enumerate(segs(P)):
        for j, a in enumerate(dorm[k]):
            if a is None: a = slen(*s_) / 2
            yb, dh = y0 + 0.4, 1.7; a0, a1 = a - 0.6, a + 0.6
            wslab(m, *s_, a0, a1, yb, yb + dh, -(ins + 0.1), 0.02, 'shist', top='metal_tamen', front=f'mansarda{(k + j) % 4}')
            o = sout(*s_); t0, t1, tm = spt(*s_, a0 - 0.08, 0.08), spt(*s_, a1 + 0.08, 0.08), spt(*s_, a, 0.08); r0, r1, rm = spt(*s_, a0 - 0.08, -(ins + 0.1)), spt(*s_, a1 + 0.08, -(ins + 0.1)), spt(*s_, a, -(ins + 0.1))
            yr = yb + dh + 0.55   # двускатно покривче + фронтонче
            m.planar([(t0[0], yb + dh, t0[1]), (t1[0], yb + dh, t1[1]), (tm[0], yr, tm[1])], 'korniz_svetal', (o[0], 0, o[1]))
            tt = ((s_[1][0] - s_[0][0]) / slen(*s_), (s_[1][1] - s_[0][1]) / slen(*s_))
            m.planar([(t0[0], yb + dh, t0[1]), (tm[0], yr, tm[1]), (rm[0], yr, rm[1]), (r0[0], yb + dh, r0[1])], 'shist', (-tt[0], 1, -tt[1]))
            m.planar([(tm[0], yr, tm[1]), (t1[0], yb + dh, t1[1]), (r1[0], yb + dh, r1[1]), (rm[0], yr, rm[1])], 'shist', (tt[0], 1, tt[1]))
    for x, z in ((-2.6, -1.0), (1.6, -2.4)):   # комини (тухла, капак)
        for mm in (m, l): mm.box(x - 0.45, x + 0.45, 11.0, 14.6, z - 0.35, z + 0.35, 'tuhla', skip='ny', py='metal_tamen')
    # тъмнозелените сенници над витрините (двете улични фасади)
    tenta(m, l, *S_[0], 0.15, slen(*S_[0]) - 0.15, gh - 0.3, 1.7, 0.55, 'tenta_zel', 'tenta_zel_chelo', 'tenta_dolu', parts=2)
    tenta(m, l, *S_[2], 0.15, slen(*S_[2]) * 2 / 3 - 0.1, gh - 0.3, 1.7, 0.55, 'tenta_zel', 'tenta_zel_chelo', 'tenta_dolu', parts=1)
    for a in (0.35, slen(*S_[1]) - 0.35):   # лампи до ъгловата врата
        wslab(m, *S_[1], a - 0.12, a + 0.12, 2.5, 2.85, 0.0, 0.16, 'metal_tamen', front='lampa')
    # масичките на тротоара (3 с по 2 стола и чадър)
    masa(m, -3.0, D / 2 + 2.7, (math.pi * 0.0, math.pi)); masa(m, 0.9, D / 2 + 2.7, (math.pi * 0.0, math.pi))
    masa(m, W / 2 + 2.7, -1.6, (math.pi * 0.5, -math.pi * 0.5))
    for x, z in ((-3.0, D / 2 + 2.7), (0.9, D / 2 + 2.7), (W / 2 + 2.7, -1.6)): l.cone(x, z, 2.05, 2.55, 1.15, 6, 'chadar')
    return m, l, dict(rol='kafene', region='eu', floors=2, zamenya=['shops/cafe-corner2', 'shops/cafe-corner'], name='kafene_aglovo_eu', seed=11)

# ================================================================== 2. ниско кафене / бистро (замества shops/cafe-prosa)
def kafene_nisko():
    m, l = M(), M(); W, D, gh = 10.0, 8.0, 4.3
    P = rect(-W / 2, W / 2, -D / 2, D / 2); (f, r, k, l_) = segs(P)
    parter(m, l, *f, 0, gh, ['bi_vitrina0', 'bi_vrata', 'bi_vitrina1'], 'bi_lod', lodu=(0, 1))
    parter(m, l, *r, 0, gh, ['bi_vitrina1', 'bi_vitrina0', 'bi_stena'], 'bi_stena', lodu=(0, 1))
    parter(m, l, *k, 0, gh, ['bi_stena', 'bi_sluzhebna', 'bi_zadna', 'bi_stena'], 'bi_stena', lodu=(0, 1))
    parter(m, l, *l_, 0, gh, ['bi_stena', 'bi_zadna', 'bi_stena'], 'bi_stena', lodu=(0, 1))
    flat(m, l, offset(P, -0.25), gh + 0.1, 'krov_bitum', ref=10.0); parapet(m, l, P, gh, 0.6, 'bi_stena', t=0.25, capc='metal_svetal')   # плосък покрив с борд
    tenta(m, l, *f, 0.15, W - 0.15, 3.55, 1.5, 0.5, 'tenta_ter', 'tenta_ter_chelo', 'tenta_dolu', parts=3)
    tenta(m, l, *r, 0.15, 5.2, 3.55, 1.3, 0.45, 'tenta_ter', 'tenta_ter_chelo', 'tenta_dolu', parts=2)
    for mm in (m, l): mm.box(-2.3, 2.3, 3.62, 4.5, D / 2, D / 2 + 0.14, 'metal_tamen', pz='bi_tabela', skip='nynz')   # табелата „КАФЕ · CAFE“ над сенника
    for x in (-2.2, 2.2): rbox(m, x, D / 2 + 0.45, 0, 0.3, 0.3, 0.0, 0.6, 'beton', top='zelenina'); rbox(m, x, D / 2 + 0.45, 0.6, 0.24, 0.24, 0.6, 1.05, 'zelenina')   # саксии до вратата
    for x, z in ((-1.5, -1.2), (1.4, -1.6)): m.box(x, x + 1.1, gh + 0.1, gh + 0.95, z, z + 0.8, 'metal_svetal', skip='ny', py='klima')   # климатици
    m.box(-3.8, -2.8, gh + 0.1, gh + 0.7, 0.6, 1.6, 'metal_svetal', skip='ny', py='metal_tamen')   # капак/вентилация
    masa(m, W / 2 + 1.0, 2.6, (math.pi * 0.5, -math.pi * 0.5), umbrella=False, rc=0.55); masa(m, W / 2 + 1.0, 0.0, (math.pi * 0.5, -math.pi * 0.5), umbrella=False, rc=0.55)
    return m, l, dict(rol='kafene', region='all', floors=1, zamenya=['shops/cafe-prosa'], name='kafene_nisko', seed=12)

# ================================================================== 3. сталинска висока сграда (обобщена; замества blocks/stalin)
def pinakal(m, x, z, y, s=0.6, h=1.8, hp=2.4):   # пинакъл/обелиск по ъглите на стъпалата
    m.box(x - s, x + s, y, y + h, z - s, z + s, 'sk_pinakal', skip='ny', py='sk_pinakal'); pyramid(m, rect(x - s * 0.8, x + s * 0.8, z - s * 0.8, z + s * 0.8), y + h, (x, y + h + hp, z), 'sk_pinakal')
def zvezda(m, y, R_, r_, th=0.22, cross=True):   # петолъчна звезда на върха (два кръстосани листа → вижда се отвсякъде)
    pts = [((R_ if i % 2 == 0 else r_) * math.sin(i * math.pi / 5), y + (R_ if i % 2 == 0 else r_) * math.cos(i * math.pi / 5)) for i in range(10)]
    U0, U1, V0, V1 = uvr('zvezda', 0.3, 0.7, 0.3, 0.7); uc = ((U0 + U1) / 2, (V0 + V1) / 2); ue = (U0, V0)
    R0 = uvr('zvezda', 0, 0.05, 0, 1)
    for ax in ((0, 1) if cross else (0,)):
        P3 = (lambda a, yy, w: (a, yy, w)) if ax == 0 else (lambda a, yy, w: (w, yy, a))
        for sg in (1, -1):
            out = (0, 0, sg) if ax == 0 else (sg, 0, 0)
            for i in range(10):
                p, q = pts[i], pts[(i + 1) % 10]; m.face([P3(0, y, sg * th / 2), P3(p[0], p[1], sg * th / 2), P3(q[0], q[1], sg * th / 2)], [uc, ue, ue], out)
        for i in range(10):
            p, q = pts[i], pts[(i + 1) % 10]; nx, ny = -(q[1] - p[1]), (q[0] - p[0])   # обходът е по часовника → навън е (−dy, dx)
            o = (nx, ny, 0) if ax == 0 else (0, ny, nx)
            m.face([P3(p[0], p[1], -th / 2), P3(q[0], q[1], -th / 2), P3(q[0], q[1], th / 2), P3(p[0], p[1], th / 2)], [(R0[0], R0[2]), (R0[1], R0[2]), (R0[1], R0[3]), (R0[0], R0[3])], o)

def stalinska_kula():
    m, l = M(), M(); V = Var(13, 'sk'); gh, fh = 7.0, 3.5
    # централният корпус 20 × 30, 9 етажа над двуетажния партер
    C = rect(-10, 10, -15, 15); (cf, cr, ck, cl) = segs(C)
    for k, s_ in enumerate(segs(C)):
        if k in (1, 3):   # страните: до 28 м там са страничните корпуси (z ±12) → само крайните оси; над тях — цялата ширина
            for a0_, a1_ in ((0.0, 3.0), (27.0, 30.0)):
                parter(m, l, *s_, 0, gh, [f'sk_p{k % 3}'], 'sk_lod_p', a0=a0_, a1=a1_); fas(m, l, *s_, gh, 6, fh, V, ('c', k, a0_), 'sk_lod', a0=a0_, a1=a1_)
            fas(m, l, *s_, gh + 6 * fh, 3, fh, V, ('c', k), 'sk_lod'); continue
        n = round(slen(*s_) / 3.0); parter(m, l, *s_, 0, gh, [f'sk_p{(i + k) % 3}' for i in range(n)], 'sk_lod_p', lodu=(0, 1))
        fas(m, l, *s_, gh, 9, fh, V, ('c', k), 'sk_lod')
    yc = gh + 9 * fh   # 38,5
    ring(m, l, C, gh - 0.3, gh + 0.3, 0.3, 'sk_korniz'); ring(m, l, C, yc - 0.4, yc + 0.5, 0.6, 'sk_korniz', lod=True); parapet(m, l, C, yc + 0.5, 1.1, 'sk_balust', t=0.3, capc='sk_pinakal')
    flat(m, l, C, yc + 0.5, 'sk_krov')
    # портал на входа (+Z) и гербът под корниза
    PT = rect(-4.2, 4.2, 15.0, 16.8)
    for mm in (m, l): mm.box(-4.2, 4.2, 0, 9.0, 15.0, 16.8, 'sk_gladka', skip='nynz', pz='sk_vhod', py='sk_krov')
    ring(m, l, PT, 9.0, 9.7, 0.3, 'sk_korniz'); m.box(-4.4, 4.4, 9.7, 10.6, 15.0, 17.0, 'sk_balust', skip='ny', py='sk_pinakal')
    wslab(m, *cf, 6.6, 13.4, yc - 7.2, yc - 0.4, 0.0, 0.2, 'sk_gladka', front='sk_gerb', top='sk_pinakal')
    for x in (-10, 10):   # ъглови пиластри (лизени) по централния корпус
        for z in (-15, 15): m.box(x - 0.5, x + 0.5, gh, yc - 0.4, z - 0.5, z + 0.5, 'sk_gladka', skip='ny')
    # страничните корпуси: 6 етажа + отстъпен 2 етажа, вътрешната страна е долепена до централния
    for sg in (-1, 1):
        x0, x1 = (10, 20) if sg > 0 else (-20, -10); Wg = rect(x0, x1, -12, 12); sw = segs(Wg)
        inner = 3 if sg > 0 else 1   # сегментът към централния корпус (не се вижда)
        for k, s_ in enumerate(sw):
            if k == inner: continue
            n = round(slen(*s_) / 3.0); parter(m, l, *s_, 0, gh, [f'sk_p{(i + k + 1) % 3}' for i in range(n)], 'sk_lod_p', lodu=(0, 1))
            fas(m, l, *s_, gh, 6, fh, V, ('w', sg, k), 'sk_lod')
        yw = gh + 6 * fh   # 28
        ring(m, l, Wg, gh - 0.3, gh + 0.3, 0.3, 'sk_korniz'); ring(m, l, Wg, yw - 0.3, yw + 0.4, 0.5, 'sk_korniz', lod=True); flat(m, l, Wg, yw + 0.4, 'sk_krov')
        parapet(m, l, Wg, yw + 0.4, 1.0, 'sk_balust', t=0.25, capc='sk_pinakal', lod=False)
        xb0, xb1 = (10, 17) if sg > 0 else (-17, -10); Wb = rect(xb0, xb1, -9, 9); sb = segs(Wb)
        for k, s_ in enumerate(sb):
            if k == inner: continue
            fas(m, l, *s_, yw + 0.4, 2, fh, V, ('b', sg, k), 'sk_lod')
        yb = yw + 0.4 + 2 * fh
        ring(m, l, Wb, yb - 0.3, yb + 0.4, 0.45, 'sk_korniz', lod=True); flat(m, l, Wb, yb + 0.4, 'sk_krov')
        xo = x1 if sg > 0 else x0
        for z in (-12, 12): pinakal(m, xo - sg * 0.6, z + (-0.6 if z > 0 else 0.6), yw + 0.4)
        xo = xb1 if sg > 0 else xb0
        for z in (-9, 9): pinakal(m, xo - sg * 0.5, z + (-0.5 if z > 0 else 0.5), yb + 0.4, 0.5, 1.4, 2.0)
    for x in (-10, 10):
        for z in (-15, 15): pinakal(m, x - math.copysign(0.7, x), z - math.copysign(0.7, z), yc + 0.5, 0.7, 2.2, 3.0)
    # кулата: три стъпала (15 × 15 → 11 × 11 → осмоъгълна корона), шпил и звезда
    def stapalo(hw, y0, nf, key, pin=(0.6, 1.8, 2.6)):
        T = rect(-hw, hw, -hw, hw)
        for k, s_ in enumerate(segs(T)): fas(m, l, *s_, y0, nf, fh, V, (key, k), 'sk_lod')
        yt_ = y0 + nf * fh
        for x in (-hw, hw):
            for z in (-hw, hw): m.box(x - 0.45, x + 0.45, y0, yt_, z - 0.45, z + 0.45, 'sk_gladka', skip='ny')   # ъглови лизени
        ring(m, l, T, yt_ - 0.3, yt_ + 0.4, 0.5, 'sk_korniz', lod=True); flat(m, l, T, yt_ + 0.4, 'sk_krov')
        parapet(m, l, T, yt_ + 0.4, 0.9, 'sk_balust', t=0.2, capc='sk_pinakal', lod=False)
        for x in (-hw, hw):
            for z in (-hw, hw): pinakal(m, x - math.copysign(pin[0], x), z - math.copysign(pin[0], z), yt_ + 0.4, *pin)
        return yt_ + 0.4
    y1 = stapalo(7.5, yc + 0.5, 6, 't1')   # ~60
    y2 = stapalo(5.5, y1, 4, 't2', (0.5, 1.5, 2.2))   # ~74,4
    O8 = [(4.0 * math.cos(math.pi / 8 + k * math.pi / 4), -4.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]   # обход по часовника отгоре → лицата навън
    for s_ in segs(O8):
        wrect(m, *s_, 0, slen(*s_), y2, y2 + 7.0, 'sk_kruna'); wrect(l, *s_, 0, slen(*s_), y2, y2 + 7.0, 'sk_kruna')
    y3 = y2 + 7.0
    ring(m, l, O8, y3 - 0.3, y3 + 0.4, 0.4, 'sk_korniz', lod=True); I8 = offset(O8, -2.2)
    for mm in (m, l):   # основата на шпила: пресечена осмостенна пирамида (ламарина) → шпил (позлатен)
        for (a, b), (cc, d) in zip(segs(O8), segs(I8)): o = sout(a, b); mm.planar([(a[0], y3 + 0.4, a[1]), (b[0], y3 + 0.4, b[1]), (d[0], y3 + 4.0, d[1]), (cc[0], y3 + 4.0, cc[1])], 'sk_krov', (o[0], 0.6, o[1]))
        mm.cyl(0, 0, y3 + 4.0, y3 + 5.0, 1.75, 8, 'sk_shpil'); mm.cone(0, 0, y3 + 5.0, 93.0, 1.6, 8, 'sk_shpil')
    m.cyl(0, 0, 92.4, 93.4, 0.12, 4, 'sk_shpil')
    zvezda(m, 94.4, 1.35, 0.55); zvezda(l, 94.4, 1.35, 0.55, cross=True)
    return m, l, dict(rol='stalinska_visoka', region='ru', floors=26, zamenya=['blocks/stalin'], name='stalinska_kula', seed=13,
                      nad_budzheta='забележима доминанта ~95 м: вижда се от целия град и отблизо — стъпала, пинакли, корона, шпил със звезда; затова таван ≤ 6 000 / 1 500 △ вместо 3 000 / 800 (реално ~2 300 / ~420 — детайлите са в атласа)')

SGRADI = {f.__name__: f for f in (kafene_aglovo_eu, kafene_nisko, stalinska_kula)}
BUDGET = {'kafene_aglovo_eu': (3000, 800), 'kafene_nisko': (1500, 500), 'stalinska_kula': (6000, 1500)}

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def obratni(o):   # % обърнати лица по външната обвивка: лъчът по нормалата удря задната страна на друго лице (вътре сме),
    # а лъчът срещу нормалата излиза навън без удар → лицето е отвън, но гледа навътре. Броят се стените/скатовете (|nz| ≤ 0,7);
    # хоризонталните се проверяват на колажа (отгоре/отдолу).
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm); bad = 0; tot = 0
    for fc in bm.faces:
        if fc.calc_area() < 1e-4: continue
        tot += 1; c = fc.calc_center_median(); n = fc.normal
        loc, nrm, idx, dist = bvh.ray_cast(c + n * 0.003, n, 500.0)
        if abs(n.z) > 0.7: continue   # хоризонталните лица (покриви под по-горно стъпало, капаци под седалки) — скрити, не обърнати; виж колажа
        if loc is not None and nrm.dot(n) > 0.2 and bvh.ray_cast(c - n * 0.003, -n, 500.0)[0] is None: bad += 1
    bm.free(); return round(100.0 * bad / max(1, tot), 1)
def done(m, l, meta):
    mat = bpy.data.materials.get('nash_gradski2') or bpy.data.materials.new('nash_gradski2')
    o0 = m.obj('LOD0', mat); o1 = l.obj('LOD1', mat)
    vs = [v.co for v in o0.data.vertices]
    cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
    for o in (o0, o1): o.data.transform(Matrix.Translation((-cx_, -cy_, -mz))); o.data.update()
    vs = [v.co for v in o0.data.vertices]
    meta.update(w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2))
    return o0, o1, meta
def export(o, path):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

jobs = arg('--jobs', 'all'); JOBS = list(SGRADI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m, l, meta = SGRADI[j](); o0, o1, meta = done(m, l, meta); name = meta['name']
    t0, t1 = tris(o0), tris(o1); b0, b1 = BUDGET[name]
    meta = {'name': name, 'rol': meta['rol'], 'w': meta['w'], 'd': meta['d'], 'h': meta['h'], 'tris0': t0, 'tris1': t1, 'zamenya': meta['zamenya'],
            **{k: v for k, v in meta.items() if k not in ('name', 'rol', 'w', 'd', 'h', 'zamenya')}, 'budzhet': [b0, b1], 'obr0': obratni(o0), 'obr1': obratni(o1)}
    if t0 > b0 or t1 > b1: print('Error: над бюджета', name, t0, t1)
    export(o0, os.path.join(OUT, name + '.glb')); export(o1, os.path.join(OUT, name + '_lod1.glb'))
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'gradski2.json')), 'w'), ensure_ascii=False, indent=1)
