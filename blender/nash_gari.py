# НАШИТЕ ЖП ГАРИ + ПРЕЛЕЗ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от
# assets/heavy/station (small, big, lv1, lv2, lv3, lv4 — 4,7 MB). 5 гари (5 етапа на растеж на гарата в града) + модел на прелеза.
# По образеца на nash_letishte.py: параметри + сийд, един атлас (nash_atlas_gari.py) → един материал „nash_gari“
# (нощем — нощната карта RGBA, alpha = група за гасене; 1 = винаги: часовниците, табелите „ГАРА …“, навесите/лампите на пероните, касите).
# Детайлите са в текстурата (прозорци с арки, врати, каса „БИЛЕТИ“, часовник, стъкленото хале), геометрията — кутии/покриви/свод.
# Гарите са измислени: спирка „Явора“, гара „Лазурен дол“, „Сребърни извори“, „Каменна река“, Централна гара „Звездоград“.
# ОРИЕНТАЦИЯ (за station.js — stationBuilding): дългата ос — X (по коловозите), градът/входът — към +Z, пероните/коловозите — към −Z.
#   station.js завърта модела на +90° (sz.x > sz.z → inner.rotation.y = π/2): +Z на модела → +X на света (към града, гарата е източно
#   от главния коловоз), −Z (пероните) → −X (към коловозите). Мащаб: 1 единица = 1 м; размерите са близо до кутиите ST_SPEC2 → мащаб ~1.
# ПРЕЛЕЗЪТ (prelez): като crossingPost() в railx.js — основата на стълба в (0,0,0), лампите и кръстът гледат към +Z;
#   bariera_ramo — рамото (4 м по −X при rotation 0 = спуснато), pivot (0,45; 1,0; −0,5); вдигнато: rotation.z = −π/2 + 0,05 (както railx.js);
#   svetlina_L / svetlina_R — двете червени лампи (отделни обекти за мигане), звънецът — на върха на стълба.
# Координати като в three (Y нагоре); износ export_yup. Основата — в (0,0,0), центърът на габарита — в x = z = 0 (гарите).
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_gari -- blender -b --factory-startup --python nash_gari.py -- \
#       --atlas <…>/atlas_gari.json --out <…>/raw [--jobs all|име,име…] [--json gari.json]
#   (целият ред: ./nash_gari.sh — атлас → Blender → meshopt → webp → assets/nashi/gari)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/gari/atlas_gari.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/gari/raw')); os.makedirs(OUT, exist_ok=True)
SZ = A['size']; R = A['rects']

# ================================================================== мрежа с UV в атласа (както в nash_letishte.py / nash_obshtestveni.py)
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
    def box(s, x0, x1, y0, y1, z0, z1, cell, skip='', **ov):
        P = {'pz': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
             'nz': ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1)),
             'px': ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0)),
             'nx': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
             'py': ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0)),
             'ny': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0))}
        for k, (pts, out) in P.items():
            if k in skip: continue
            s.quad(pts, ov.get(k, cell), out)
    def girder(s, ax, a0, a1, c0, c1, y0, y1, cell, side, seg=12.0, ends=True, **ov):   # греда по оста ax ('x'/'z'), разделена на парчета ~seg (фермата не се разтяга)
        n = max(1, round((a1 - a0) / seg)); L = (a1 - a0) / n
        for i in range(n):
            b0, b1 = a0 + i * L, a0 + (i + 1) * L
            sk = ('' if (ends and i == 0) else ('nz' if ax == 'z' else 'nx')) + ('' if (ends and i == n - 1) else ('pz' if ax == 'z' else 'px'))
            if ax == 'z': s.box(c0, c1, y0, y1, b0, b1, cell, skip=sk, **{**dict(px=side, nx=side), **ov})
            else: s.box(b0, b1, y0, y1, c0, c1, cell, skip=sk, **{**dict(pz=side, nz=side), **ov})
    def beam(s, p0, p1, w, h, cell, ends=True):   # греда между две точки (правоъгълно сечение w × h)
        p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
        up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0)); u = d.cross(up).normalized(); v = u.cross(d).normalized()
        C = [u * (w / 2) + v * (h / 2), -u * (w / 2) + v * (h / 2), -u * (w / 2) - v * (h / 2), u * (w / 2) - v * (h / 2)]
        for k in range(4):
            a, b = C[k], C[(k + 1) % 4]; out = (a + b).normalized()
            s.quad([tuple(p0 + a), tuple(p1 + a), tuple(p1 + b), tuple(p0 + b)], cell, tuple(out))
        if ends:
            s.planar([tuple(p1 + c) for c in C], cell, tuple(d)); s.planar([tuple(p0 + c) for c in C], cell, tuple(-d))
    def frustum(s, x, z, y0, y1, r0, r1, n, cell, wrap=1.0, top=None, a0=0.0):   # пресечен конус (цилиндър при r0 = r1)
        for k in range(n):
            t0, t1 = a0 + 2 * math.pi * k / n, a0 + 2 * math.pi * (k + 1) / n; tm = (t0 + t1) / 2
            u0 = (k / n * wrap) % 1; u1 = u0 + wrap / n
            s.quad([(x + r0 * math.cos(t0), y0, z + r0 * math.sin(t0)), (x + r0 * math.cos(t1), y0, z + r0 * math.sin(t1)), (x + r1 * math.cos(t1), y1, z + r1 * math.sin(t1)), (x + r1 * math.cos(t0), y1, z + r1 * math.sin(t0))],
                   cell, (math.cos(tm), (r0 - r1) / max(0.01, y1 - y0), math.sin(tm)), u0, min(1, u1))
        if top: s.planar([(x + r1 * math.cos(a0 + 2 * math.pi * k / n), y1, z + r1 * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)], top, (0, 1, 0))
    def cyl(s, x, z, y0, y1, r, n, cell, top=None, wrap=1.0): s.frustum(x, z, y0, y1, r, r, n, cell, wrap, top)
    def cone(s, x, z, y0, y1, r, n, cell):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            s.planar([(x + r * math.cos(a0), y0, z + r * math.sin(a0)), (x + r * math.cos(a1), y0, z + r * math.sin(a1)), (x, y1, z)], cell, (math.cos(am), 0.6, math.sin(am)))
    def wheel(s, x, y, z, r, wd, n, tread, side):   # колело с ос по Z
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
            p = lambda a, zz: (x + r * math.cos(a), y + r * math.sin(a), zz)
            s.quad([p(a0, z - wd / 2), p(a1, z - wd / 2), p(a1, z + wd / 2), p(a0, z + wd / 2)], tread, (math.cos(am), math.sin(am), 0), 0, 1, k / n, (k + 1) / n)
        for sg in (-1, 1): s.planar([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z + sg * wd / 2) for k in range(n)], side, (0, 0, sg))
    def strip_x(s, x0, x1, y, z0, z1, cell):   # хоризонтална лента по X с клетка, чиято дълга страна е вертикална (релсите)
        U0, U1, V0, V1 = uvr(cell); s.face([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], [(U0, V0), (U0, V1), (U1, V1), (U1, V0)], (0, 1, 0))
    def mesh(s, name, mat, off):
        bm = s.bm.copy(); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(off)); me.materials.append(mat); return me
    def nverts(s): return [v.co.copy() for v in s.bm.verts]

def wrect(m, x0, x1, y0, y1, z, cell, out=1):   # правоъгълник във вертикалната равнина z (лицето към ±Z)
    m.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] if out > 0 else [(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], cell, (0, 0, out))
def wrectx(m, z0, z1, y0, y1, x, cell, out=1):   # правоъгълник в равнината x (лицето към ±X)
    m.quad([(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)] if out > 0 else [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], cell, (out, 0, 0))

# ================================================================== модел: статичен LOD0/LOD1 + подвижни части (pivot) + avia
class P_:   # подвижна част
    def __init__(s, name, pivot, parent, empty): s.name, s.pivot, s.parent, s.empty = name, Vector(pivot), parent, empty; s.m, s.l = M(), M()
class Mod:
    def __init__(s, name, seed, center='bbox'):
        s.name, s.seed, s.center = name, seed, center; s.rng = random.Random(seed * 7919 + 31); s.m, s.l = M(), M(); s.parts = {}; s.avia = []
    def part(s, name, pivot, parent=None, empty=False): p = P_(name, pivot, parent, empty); s.parts[name] = p; return p
    def avia_light(s, x, y, z, parent=None, r=0.35): s.avia.append(((x, y, z), parent, r))
    def both(s, *parts): return [s.m, s.l] + [q for p in parts for q in (p.m, p.l)]
    def fas(s, mm, ml, x0, x1, z, y0, nf, fh, out=1, bay=3.5, pre='ku'):   # фасада от модули (по етажи и блокове) по равнина z; LOD1 — блокове 4 × 4
        n = max(1, round((x1 - x0) / bay)); bw = (x1 - x0) / n
        for f in range(nf):
            r = s.rng.random(); row = [f'{pre}_t{s.rng.randrange(2)}'] * n
            if r > 0.3:
                v = s.rng.randrange(6); row = [f'{pre}_m{v}'] * n
                if n > 2 and s.rng.random() < 0.5: c = s.rng.randrange(1, n); row[c:] = [f'{pre}_m{s.rng.randrange(6)}'] * (n - c)
            for i in range(n):
                a, b = (x0 + i * bw, x0 + (i + 1) * bw) if out > 0 else (x1 - (i + 1) * bw, x1 - i * bw)
                wrect(mm, a, b, y0 + f * fh, y0 + (f + 1) * fh, z, row[i], out)
        for fb in range(0, nf, 4):
            k = min(4, nf - fb)
            for ib in range(0, n, 4):
                j = min(4, n - ib); a, b = (x0 + ib * bw, x0 + (ib + j) * bw)
                ml.quad([(a, y0 + fb * fh, z), (b, y0 + fb * fh, z), (b, y0 + (fb + k) * fh, z), (a, y0 + (fb + k) * fh, z)], f'{pre}_lod', (0, 0, out), 0, j / 4, 0, k / 4)
    def fasx(s, mm, ml, z0, z1, x, y0, nf, fh, out=1, bay=3.5, pre='ku'):   # същото по равнина x (чрез завъртане на точките)
        tmp_m, tmp_l = M(), M(); s.fas(tmp_m, tmp_l, z0, z1, 0.0, y0, nf, fh, 1, bay, pre)
        for src, dst in ((tmp_m, mm), (tmp_l, ml)):   # (x, y, 0) → (x_plane, y, ±x)
            uvl = src.uv
            for f in src.bm.faces:
                pts = []; uvs = []
                for lp in f.loops:
                    co = lp.vert.co; tx, ty = co.x, co.z   # обратно в three: x = co.x, y = co.z
                    pts.append((x, ty, (z0 + z1) - tx if out > 0 else tx)); uvs.append(tuple(lp[uvl].uv))   # гледан от +X, дясното е −Z
                dst.face(pts, uvs, (out, 0, 0))
            src.bm.free()

    # ---------------------------------------------------------------- износ
    def build(s, lod, mat):
        """Обектите на едно ниво (0/1): статичното тяло (LOD0/LOD1), частите (по-рано — родителите), avia_*."""
        objs = []; sc = bpy.context.scene.collection; O = {}
        st = bpy.data.objects.new(f'LOD{lod}', (s.m if lod == 0 else s.l).mesh(f'LOD{lod}', mat, s.off)); sc.objects.link(st); objs.append(st)
        for p in s.parts.values():   # родителите са създадени преди децата (речникът пази реда)
            wp = T(p.pivot) + s.off   # pivot в Blender (след центрирането)
            if p.empty: o = bpy.data.objects.new(p.name, None); o.empty_display_size = 0.5
            else: o = bpy.data.objects.new(p.name, (p.m if lod == 0 else p.l).mesh(p.name, mat, s.off - wp))
            sc.objects.link(o)
            if p.parent: o.parent = O[p.parent]; o.location = wp - (T(s.parts[p.parent].pivot) + s.off)
            else: o.location = wp
            O[p.name] = o; objs.append(o)
        for k, (pos, par, r) in enumerate(s.avia):
            a = M(); x, y, z = pos; a.box(x - r, x + r, y, y + 2 * r, z - r, z + r, 'svet_cherv'); wp = T(pos) + s.off
            o = bpy.data.objects.new(f'avia_{k}', a.mesh(f'avia_{k}', mat, s.off - wp)); sc.objects.link(o)
            if par: o.parent = O[par]; o.location = wp - (T(s.parts[par].pivot) + s.off)
            else: o.location = wp
            objs.append(o)
        return objs
    def done(s, meta):
        vs = s.m.nverts() + [v for p in s.parts.values() for v in p.m.nverts()]
        cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy_ = (min(v.y for v in vs) + max(v.y for v in vs)) / 2; mz = min(v.z for v in vs)
        s.off = Vector((-cx_, -cy_, -mz)) if s.center == 'bbox' else Vector((0, 0, -mz))
        vs = [v + s.off for v in vs] + [T(a[0]) + s.off for a in s.avia]
        meta.update(name=s.name, seed=s.seed, w=round(max(v.x for v in vs) - min(v.x for v in vs), 2), d=round(max(v.y for v in vs) - min(v.y for v in vs), 2), h=round(max(v.z for v in vs), 2),
                    chasti=list(s.parts), avia=len(s.avia),
                    pivoti={p.name: [round(c, 2) for c in (lambda w: (w.x, w.z, -w.y))(T(p.pivot) + s.off)] for p in s.parts.values()})   # pivot в координатите на three (свят на модела)
        global CUR; CUR = s
        return meta

def AXM(axis):   # (a — по оста на вълната, y, c — напречно) → three (x, y, z); нормала също
    if axis == 'x': return (lambda a, y, c: (a, y, c)), (lambda na, ny, nc: (na, ny, nc))
    return (lambda a, y, c: (c, y, a)), (lambda na, ny, nc: (nc, ny, na))
def fas_ax(b, mm, ml, axis, a0, a1, c, out, y0, nf, fh, pre, bay=3.5, special=None):
    """Фасада от модули по равнина c (лице ±): по оста x — Mod.fas, по z — Mod.fasx; special = {(етаж, ос): клетка} — входове/изходи."""
    if axis == 'x': b.fas(mm, ml, a0, a1, c, y0, nf, fh, out, bay, pre)
    else: b.fasx(mm, ml, a0, a1, c, y0, nf, fh, out, bay, pre)
    if special:
        P, N = AXM(axis); n = max(1, round((a1 - a0) / bay)); bw = (a1 - a0) / n; d = 0.04 * out
        for (f, i), cl in special.items():
            s0, s1 = a0 + i * bw, a0 + (i + 1) * bw
            L_, R_ = (s0, s1) if ((out > 0) if axis == 'x' else (out < 0)) else (s1, s0)   # отляво надясно, гледано отвън (надписите не са огледални)
            mm.quad([P(L_, y0 + f * fh, c + d), P(R_, y0 + f * fh, c + d), P(R_, y0 + (f + 1) * fh, c + d), P(L_, y0 + (f + 1) * fh, c + d)], cl, N(0, 0, out))
def sign(m, x0, x1, y0, y1, c, out, cell, axis='x', th=0.2, back='metal_tamen'):   # табела (дъска): лицето към ±c
    if axis == 'x': z0, z1 = (c, c + th) if out > 0 else (c - th, c); m.box(x0, x1, y0, y1, z0, z1, back, **{('pz' if out > 0 else 'nz'): cell})
    else: X0, X1 = (c, c + th) if out > 0 else (c - th, c); m.box(X0, X1, y0, y1, x0, x1, back, **{('px' if out > 0 else 'nx'): cell})

# ================================================================== общи части на гарите
def _clip(poly, ax, val, ge):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; ia = a[ax] >= val - 1e-9 if ge else a[ax] <= val + 1e-9; ib = b[ax] >= val - 1e-9 if ge else b[ax] <= val + 1e-9
        if ia: out.append(a)
        if ia != ib:
            t = (val - a[ax]) / (b[ax] - a[ax]); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out
def ptile(mm, pts, cell, out, tu=6.0, tv=6.0):
    """Равнинен многоъгълник, нарязан на плочки ~tu × tv м; всяка плочка — цялата клетка (керемидите/ламарината не се разтягат)."""
    P = [Vector(p) for p in pts]; n = newell(pts)
    if n.length < 1e-9: return
    n = n.normalized()
    if n.dot(Vector(out)) < 0: n = -n
    if abs(n.y) > 0.9: U, V = Vector((1, 0, 0)), Vector((0, 0, -1 if n.y > 0 else 1))
    else: U = Vector((0, 1, 0)).cross(n).normalized(); V = n.cross(U).normalized()
    c2 = [(p.dot(U), p.dot(V)) for p in P]; d = P[0].dot(n)
    u0, u1, v0, v1 = min(c[0] for c in c2), max(c[0] for c in c2), min(c[1] for c in c2), max(c[1] for c in c2)
    nu, nv = max(1, math.ceil((u1 - u0) / tu - 0.25)), max(1, math.ceil((v1 - v0) / tv - 0.25)); su, sv = (u1 - u0) / nu, (v1 - v0) / nv
    U0, U1, V0, V1 = uvr(cell)
    for i in range(nu):
        for j in range(nv):
            a0, a1, b0, b1 = u0 + i * su, u0 + (i + 1) * su, v0 + j * sv, v0 + (j + 1) * sv
            q = _clip(_clip(_clip(_clip(c2, 0, a0, True), 0, a1, False), 1, b0, True), 1, b1, False)
            q2 = []
            for p in q:
                if not q2 or (abs(p[0] - q2[-1][0]) > 1e-6 or abs(p[1] - q2[-1][1]) > 1e-6): q2.append(p)
            if len(q2) > 2 and abs(q2[0][0] - q2[-1][0]) < 1e-6 and abs(q2[0][1] - q2[-1][1]) < 1e-6: q2.pop()
            if len(q2) < 3: continue
            mm.face([tuple(U * a + V * b_ + n * d) for a, b_ in q2], [(U0 + (U1 - U0) * (a - a0) / su, V0 + (V1 - V0) * (b_ - b0) / sv) for a, b_ in q2], tuple(n))
def hip(mm, x0, x1, z0, z1, y0, h, cell, t=6.0):
    """Четирискатен покрив (билото по по-дългата страна); при квадрат — пирамида."""
    dx, dz = x1 - x0, z1 - z0; xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; yt = y0 + h
    if dx >= dz:
        r = min(dz / 2, dx / 2); A, B = (x0 + r, yt, zm), (x1 - r, yt, zm)
        faces = [([(x0, y0, z1), (x1, y0, z1), B, A], (0, 1, 1)), ([(x1, y0, z0), (x0, y0, z0), A, B], (0, 1, -1)), ([(x0, y0, z0), (x0, y0, z1), A], (-1, 1, 0)), ([(x1, y0, z1), (x1, y0, z0), B], (1, 1, 0))]
    else:
        r = dx / 2; A, B = (xm, yt, z0 + r), (xm, yt, z1 - r)
        faces = [([(x1, y0, z0), (x1, y0, z1), B, A], (1, 1, 0)), ([(x0, y0, z1), (x0, y0, z0), A, B], (-1, 1, 0)), ([(x0, y0, z0), (x1, y0, z0), A], (0, 1, -1)), ([(x1, y0, z1), (x0, y0, z1), B], (0, 1, 1))]
    for pts, out in faces:
        q = []
        for p in pts:
            if not q or Vector(p) != Vector(q[-1]): q.append(p)
        if len(q) > 3 and Vector(q[0]) == Vector(q[-1]): q.pop()
        if len(q) >= 3: ptile(mm, q, cell, out, t, t)
def peron(mm, x0, x1, z0, z1, h, edge='-z', seg=6.0):
    """Перон: страните (ръб), отгоре — плочи на парчета; жълтата ивица — към коловоза (edge: '-z', '+z', 'both' — островен)."""
    mm.box(x0, x1, 0, h, z0, z1, 'peron_rab', skip='nypy')
    n = max(1, round((x1 - x0) / seg)); zm = (z0 + z1) / 2
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        if edge == 'both':
            mm.quad([(a, h, zm), (b, h, zm), (b, h, z0), (a, h, z0)], 'peron', (0, 1, 0)); mm.quad([(a, h, zm), (b, h, zm), (b, h, z1), (a, h, z1)], 'peron', (0, 1, 0))
        elif edge == '-z': mm.quad([(a, h, z1), (b, h, z1), (b, h, z0), (a, h, z0)], 'peron', (0, 1, 0))
        else: mm.quad([(a, h, z0), (b, h, z0), (b, h, z1), (a, h, z1)], 'peron', (0, 1, 0))
def track(mm, x0, x1, z0, z1, seg=4.0):   # коловоз (баласт, траверси, релси — в текстурата), по X
    n = max(1, round((x1 - x0) / seg))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        mm.quad([(a, 0.03, z1), (a, 0.03, z0), (b, 0.03, z0), (b, 0.03, z1)], 'relsi', (0, 1, 0))
def canopy(b, x0, x1, z0, z1, y, colz, yb=0.8, step=6.0, lod=True):   # навес над перона: плоча (горе — ламарина, долу — летви с лампи), колони
    for mm in ((b.m, b.l) if lod else (b.m,)): mm.girder('x', x0, x1, z0, z1, y, y + 0.25, 'zelen_metal', 'zelen_metal', seg=7.0, py='navec_gore', ny='navec_dolu')
    n = max(1, round((x1 - x0 - 2) / step))
    for i in range(n + 1):
        x = x0 + 1 + (x1 - x0 - 2) * i / n
        for cz in colz: b.m.box(x - 0.12, x + 0.12, yb, y, cz - 0.12, cz + 0.12, 'zelen_metal', skip='nypy')
def lamp(m, x, z, yb, h=4.2):   # перонна лампа (главата свети винаги)
    m.box(x - 0.06, x + 0.06, yb, yb + h, z - 0.06, z + 0.06, 'metal_tamen', skip='nypy')
    m.box(x - 0.28, x + 0.28, yb + h, yb + h + 0.22, z - 0.28, z + 0.28, 'lampa', px='metal_tamen', nx='metal_tamen', pz='metal_tamen', nz='metal_tamen')
def bench(m, x, z, yb, ax='x'):
    if ax == 'x': m.box(x - 0.9, x + 0.9, yb, yb + 0.45, z - 0.22, z + 0.22, 'darvo', skip='ny')
    else: m.box(x - 0.22, x + 0.22, yb, yb + 0.45, z - 0.9, z + 0.9, 'darvo', skip='ny')
def board2(mm, x0, x1, y0, y1, z, cell, th=0.16):   # двустранна табела (лице към +Z и −Z)
    mm.box(x0, x1, y0, y1, z - th / 2, z + th / 2, 'metal_tamen', pz=cell, nz=cell, skip='ny')
def post_sign(m, x, z, yb, cell, w=0.9, hh=0.65, H=2.6):   # табелка на стълб (номер на перона, „подлез“)
    m.box(x - 0.05, x + 0.05, yb, yb + H, z - 0.05, z + 0.05, 'metal_tamen', skip='nypy'); board2(m, x - w / 2, x + w / 2, yb + H, yb + H + hh, z, cell, 0.08)
def bldg(b, x0, x1, z0, z1, nf, pre, fh=4.0, roof='hip', rh=3.0, roofc='keremida', sf=None, sb=None, bay=3.5, sx=True):
    """Сграда: фасади от модули (пред +Z / зад −Z / челата ±X), корниз, покрив ('hip', 'flat'). Връща горната кота на корниза."""
    m, l = b.m, b.l
    fas_ax(b, m, l, 'x', x0, x1, z1, 1, 0, nf, fh, pre, bay, sf); fas_ax(b, m, l, 'x', x0, x1, z0, -1, 0, nf, fh, pre, bay, sb)
    if sx:
        for x, sg in ((x0, -1), (x1, 1)): fas_ax(b, m, l, 'z', z0, z1, x, sg, 0, nf, fh, pre, bay)
    top = nf * fh
    for mm in (m, l): mm.box(x0 - 0.3, x1 + 0.3, top, top + 0.5, z0 - 0.3, z1 + 0.3, 'kornizh', skip='ny' + ('py' if roof == 'hip' else ''), py='pokriv_ploski')
    if roof == 'hip': hip(m, x0 - 0.5, x1 + 0.5, z0 - 0.5, z1 + 0.5, top + 0.5, rh, roofc, 6.0); hip(l, x0 - 0.5, x1 + 0.5, z0 - 0.5, z1 + 0.5, top + 0.5, rh, roofc, 1e9)
    return top + 0.5
def tower(b, x0, x1, z0, z1, y0, yc, cw, rh, wall='kula_jaluzi', roofc='lamarina_zel'):
    """Часовникова кула: стени y0…yc (модули с жалузи), часовников пояс (4 лица), корниз, пирамидален покрив."""
    m, l = b.m, b.l
    for mm, t in ((m, 1.0), (l, 1e9)):
        for pts, out in (([(x0, y0, z1), (x1, y0, z1), (x1, yc, z1), (x0, yc, z1)], (0, 0, 1)), ([(x1, y0, z0), (x0, y0, z0), (x0, yc, z0), (x1, yc, z0)], (0, 0, -1)),
                         ([(x1, y0, z1), (x1, y0, z0), (x1, yc, z0), (x1, yc, z1)], (1, 0, 0)), ([(x0, y0, z0), (x0, y0, z1), (x0, yc, z1), (x0, yc, z0)], (-1, 0, 0))):
            ptile(mm, pts, wall, out, 3.0 * t, 4.0 * t)
        mm.box(x0 - 0.15, x1 + 0.15, yc, yc + cw, z0 - 0.15, z1 + 0.15, 'mazilka', skip='nypy')   # часовниковият пояс
        cs = min(x1 - x0, z1 - z0, cw) * 0.92; xm, zm, ym = (x0 + x1) / 2, (z0 + z1) / 2, yc + cw / 2   # циферблатът — КВАДРАТ cs × cs (кръгъл часовник; клетката е квадратна)
        wrect(mm, xm - cs / 2, xm + cs / 2, ym - cs / 2, ym + cs / 2, z1 + 0.18, 'chasovnik', 1); wrect(mm, xm - cs / 2, xm + cs / 2, ym - cs / 2, ym + cs / 2, z0 - 0.18, 'chasovnik', -1)
        wrectx(mm, zm - cs / 2, zm + cs / 2, ym - cs / 2, ym + cs / 2, x1 + 0.18, 'chasovnik', 1); wrectx(mm, zm - cs / 2, zm + cs / 2, ym - cs / 2, ym + cs / 2, x0 - 0.18, 'chasovnik', -1)
        mm.box(x0 - 0.4, x1 + 0.4, yc + cw, yc + cw + 0.4, z0 - 0.4, z1 + 0.4, 'kornizh', skip='nypy')
        hip(mm, x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.4, yc + cw + 0.4, rh, roofc, 1e9)
    return yc + cw + 0.4 + rh

# ================================================================== 1. спирка (ниво 1): будка за билети, навес, пейка, табела, часовник, лампа
def gara_spirka():
    b = Mod('gara_spirka', 21); m, l = b.m, b.l
    for mm in (m, l): peron(mm, -3.2, 3.2, -2.2, 2.2, 0.25, '-z', 3.2)
    for mm in (m, l):
        mm.box(0.6, 3.0, 0.25, 2.85, -0.6, 1.6, 'kiosk_strana', pz='kiosk', nz='kiosk', skip='nypy')   # будката: прозорчето „БИЛЕТИ“ — към града и към перона
        mm.box(0.4, 3.2, 2.85, 3.05, -0.8, 1.8, 'metal_tamen', py='lamarina')
        mm.box(-3.0, 0.6, 2.7, 2.9, -1.7, 1.5, 'zelen_metal', py='navec_gore', ny='navec_dolu')   # навесът
        board2(mm, -2.8, 0.4, 2.9, 3.55, -0.1, 'n_yavora')
    for x, z in ((-2.75, -1.45), (-2.75, 1.25), (0.35, -1.45), (0.35, 1.25)): m.box(x - 0.07, x + 0.07, 0.25, 2.7, z - 0.07, z + 0.07, 'zelen_metal', skip='nypy')
    m.box(1.45, 2.15, 3.05, 3.75, 0.45, 0.6, 'metal_tamen', pz='chasovnik', nz='chasovnik')   # часовникът на будката
    bench(m, -1.3, 0.8, 0.25); lamp(m, 2.95, -1.9, 0.25, 3.6)
    return b.done(dict(rol='спирка (ниво 1): будка за билети, навес, пейка', zamenya=['station/lv1'], ime='Спирка „Явора“',
                       orient='дългата ос — X; прозорчето на будката — към +Z (градът) и −Z (перонът, жълтата ивица); station.js: +90° → +Z към града (+X)'))

# ================================================================== 2. малка гара (ниво 2): тухлена сграда с часовник, перон с навес, будка за билети
def gara_malka():
    b = Mod('gara_malka', 22); m, l = b.m, b.l
    for mm in (m, l): peron(mm, -12.0, 12.0, -6.0, -2.5, 0.8, '-z')
    top = bldg(b, -7.0, 7.0, -2.5, 4.5, 1, 'tu', fh=4.4, rh=3.0, bay=2.8, sf={(0, 2): 'tu_vrata'}, sb={(0, 2): 'tu_vrata', (0, 4): 'tu_kasa'})
    for mm in (m, l):   # капандурата с часовника (към перона) и табелата (към града)
        mm.box(-1.1, 1.1, top + 0.4, top + 2.6, -2.4, -1.4, 'mazilka', nz='chasovnik', py='lamarina', skip='ny')
        mm.box(-4.0, 4.0, top - 0.2, top + 1.0, 4.65, 4.85, 'metal_tamen', pz='n_lazuren', skip='ny')
    m.box(3.0, 3.7, top + 1.0, top + 3.0, 0.8, 1.5, 'tu_stena', py='beton_tamen', skip='ny')   # комин
    canopy(b, -10.0, 10.0, -6.0, -2.5, 3.6, (-5.5,))
    for mm in (m, l): board2(mm, -4.0, 4.0, 3.85, 4.6, -5.9, 'n_lazuren')
    for mm in (m, l): mm.box(7.0, 10.6, 0, 3.2, -1.6, 3.4, 'kiosk_strana', pz='kiosk', nz='kiosk', skip='nypy'); mm.box(6.9, 10.9, 3.2, 3.4, -1.8, 3.6, 'metal_tamen', py='lamarina')   # будката за билети
    for x in (-7.0, 0.0, 7.0): bench(m, x, -3.3, 0.8)
    for x in (-11.2, 11.2): lamp(m, x, -4.3, 0.8)
    post_sign(m, -9.0, -3.0, 0.8, 'n_peron1')
    return b.done(dict(rol='малка гара (ниво 2): тухлена сграда, часовник, перон с навес, будка за билети', zamenya=['station/small', 'station/lv4'], ime='Гара „Лазурен дол“',
                       orient='дългата ос — X; входът и табелата — към +Z (градът); перонът, навесът и часовникът — към −Z; station.js: +90° → +Z към града (+X)'))

# ================================================================== 3. средна гара (ниво 3): 2 етажа с часовникова кула, 2 перона, надлез
def gara_sredna():
    b = Mod('gara_sredna', 23); m, l = b.m, b.l
    for mm in (m, l): peron(mm, -25.0, 25.0, -3.2, 1.0, 0.8, '-z'); track(mm, -25.0, 25.0, -7.6, -3.2); peron(mm, -22.0, 22.0, -11.0, -7.6, 0.8, 'both')
    top = bldg(b, -16.0, 16.0, 1.0, 9.0, 2, 'fz', fh=4.2, rh=3.4, sf={(0, 4): 'fz_vrata'}, sb={(0, 4): 'fz_vrata', (0, 2): 'fz_kasa', (0, 6): 'fz_kasa'})
    for x0, x1 in ((-24.0, -16.0), (16.0, 24.0)): bldg(b, x0, x1, 2.0, 8.0, 1, 'fz', fh=4.6, roof='flat', sx=True)
    tower(b, -2.6, 2.6, 3.4, 6.6, top - 0.5, 14.6, 2.8, 3.6)
    for mm in (m, l): mm.box(-7.0, 7.0, top - 0.3, top + 1.2, 9.15, 9.35, 'metal_tamen', pz='n_srebarni', skip='ny')
    canopy(b, -22.0, 17.0, -3.0, 1.0, 3.9, (-2.6,)); canopy(b, -19.0, 15.0, -10.7, -7.9, 3.9, (-9.3,))
    for mm in (m, l): board2(mm, -6.0, 6.0, 4.15, 4.95, -2.9, 'n_srebarni')
    for mm in (m, l):   # надлезът: две стълбищни кули + мост над коловоза
        mm.box(18.0, 21.0, 0.8, 7.8, -2.7, 0.6, 'stalbi', py='lamarina', skip='ny'); mm.box(18.0, 21.0, 0.8, 7.8, -10.9, -7.7, 'stalbi', py='lamarina', skip='ny')
        mm.box(18.4, 20.6, 5.6, 7.7, -7.7, -2.7, 'metal_tamen', px='most_strana', nx='most_strana', py='lamarina', skip='pznz')
    for x in (-14.0, -4.0, 8.0): bench(m, x, -0.6, 0.8)
    for x in (-12.0, 4.0): bench(m, x, -9.3, 0.8)
    for x in (-24.2,): lamp(m, x, -1.0, 0.8)
    for x in (-21.2, 18.0): lamp(m, x, -9.3, 0.8)
    post_sign(m, -20.0, -2.6, 0.8, 'n_peron1'); post_sign(m, -17.0, -8.3, 0.8, 'n_peron2'); post_sign(m, -17.0, -10.3, 0.8, 'n_peron3')
    return b.done(dict(rol='средна гара (ниво 3): 2 етажа, часовникова кула, 2 перона, надлез', zamenya=['station/big'], ime='Гара „Сребърни извори“',
                       orient='дългата ос — X; входът и табелата — към +Z (градът); пероните (1 до сградата + островен), коловозът и надлезът — към −Z; station.js: +90° → +Z към града (+X)'))

# ================================================================== 4. голяма гара (ниво 4): 3 етажа + ъглови павилиони, часовникова кула към пероните, подлези
def gara_golyama():
    b = Mod('gara_golyama', 24); m, l = b.m, b.l
    for mm in (m, l): peron(mm, -30.0, 30.0, -3.5, 1.5, 0.8, '-z'); track(mm, -30.0, 30.0, -8.0, -3.5); peron(mm, -27.0, 27.0, -12.0, -8.0, 0.8, 'both')
    top = bldg(b, -18.0, 18.0, 1.5, 13.0, 3, 'fz', fh=4.2, rh=4.0, bay=3.6, sf={(0, 4): 'fz_vrata', (0, 5): 'fz_vrata'}, sb={(0, 4): 'fz_vrata', (0, 5): 'fz_vrata', (0, 2): 'fz_kasa', (0, 7): 'fz_kasa'})
    for x0, x1 in ((-26.0, -18.0), (18.0, 26.0)): bldg(b, x0, x1, 0.8, 13.8, 4, 'tu', fh=4.0, rh=4.2, roofc='lamarina_zel', bay=4.0)
    tower(b, -3.2, 3.2, 1.0, 4.5, 0.0, 22.0, 3.4, 5.0, wall='kula_jaluzi')
    for mm in (m, l): mm.box(-11.0, 11.0, top - 0.3, top + 1.6, 13.25, 13.45, 'metal_tamen', pz='n_kamenna', skip='ny')
    canopy(b, -28.0, -3.6, -3.3, 1.0, 4.0, (-2.9,)); canopy(b, 3.6, 24.0, -3.3, 1.0, 4.0, (-2.9,)); canopy(b, -24.0, 24.0, -11.6, -8.4, 4.0, (-10.0,))
    for mm in (m, l): board2(mm, -8.0, 8.0, 4.25, 5.15, -11.5, 'n_kamenna')
    for x0, z0, z1 in ((24.8, -11.0, -9.0), (25.2, -2.6, -0.6)):   # подлезите
        for mm in (m, l): mm.box(x0, x0 + 2.4, 0.8, 1.9, z0, z1, 'metal_svetal', py='podlez', skip='ny')
        post_sign(m, x0 - 0.5, (z0 + z1) / 2, 0.8, 'n_podlez', 1.6, 0.6, 2.4)
    for x in (-20.0, -10.0, 10.0, 20.0): bench(m, x, -0.8, 0.8)
    for x in (-16.0, 0.0, 16.0): bench(m, x, -10.0, 0.8)
    for x in (-29.2,): lamp(m, x, -1.0, 0.8, 5.0)
    for x in (-26.2,): lamp(m, x, -10.0, 0.8, 5.0)
    post_sign(m, -26.0, -2.9, 0.8, 'n_peron1'); post_sign(m, -22.0, -8.6, 0.8, 'n_peron2'); post_sign(m, -22.0, -11.4, 0.8, 'n_peron3')
    return b.done(dict(rol='голяма гара (ниво 4): 3 етажа, ъглови павилиони, часовникова кула към пероните, подлези', zamenya=['station/lv3'], ime='Гара „Каменна река“',
                       orient='дългата ос — X; входът и табелата — към +Z (градът); пероните, кулата с часовника и подлезите — към −Z; station.js: +90° → +Z към града (+X)'))

# ================================================================== 5. централна гара (ниво 5): фасада с арки и портал, часовникова кула, стъклено хале над пероните
def vault(mm, x0, x1, zc, R, ys, rise, nA, nX, cell, chelo=None):
    """Полуцилиндричен свод (хале) по X над z ∈ [zc − R, zc + R], от ys до ys + rise; челата — стъклени ветрила."""
    for i in range(nA):
        t0, t1 = math.pi * i / nA, math.pi * (i + 1) / nA; tm = (t0 + t1) / 2
        p = lambda x, t: (x, ys + rise * math.sin(t), zc - R * math.cos(t))
        for j in range(nX):
            a, c = x0 + (x1 - x0) * j / nX, x0 + (x1 - x0) * (j + 1) / nX
            mm.quad([p(a, t0), p(c, t0), p(c, t1), p(a, t1)], cell, (0, math.sin(tm) * R / rise, -math.cos(tm)))
    if chelo:
        for x, sg in ((x0, -1), (x1, 1)): mm.planar([(x, ys + rise * math.sin(math.pi * k / nA), zc - R * math.cos(math.pi * k / nA)) for k in range(nA + 1)], chelo, (sg, 0, 0))
def gara_centralna():
    b = Mod('gara_centralna', 25); m, l = b.m, b.l
    HX, ZC, R, YS, RISE = 58.0, -7.0, 13.0, 9.0, 9.0
    for mm in (m, l):   # пероните и коловозите под халето (излизат 4 м навън)
        peron(mm, -62.0, 62.0, -18.0, -15.0, 0.8, 'both'); peron(mm, -62.0, 62.0, -10.5, -7.5, 0.8, 'both'); peron(mm, -62.0, 62.0, -2.5, 6.0, 0.8, '-z', 8.0)
        for z0, z1 in ((-20.0, -18.0), (-15.0, -10.5), (-7.5, -2.5)): track(mm, -62.0, 62.0, z0, z1, 6.0)
    vault(m, -HX, HX, ZC, R, YS, RISE, 8, 10, 'hale_staklo', 'hale_chelo'); vault(l, -HX, HX, ZC, R, YS, RISE, 4, 2, 'hale_staklo', 'hale_chelo')
    for mm in (m, l): mm.girder('x', -HX, HX, ZC - R - 0.3, ZC - R + 0.3, YS - 1.2, YS, 'zelen_metal', 'zelen_metal', seg=12.0)
    for mm in (m, l):
        for x in (-HX, HX): mm.box(x - 0.3, x + 0.3, YS - 1.2, YS, ZC - R, ZC + R, 'zelen_metal', skip='ny')
    for k in range(13): x = -HX + 2 * HX * k / 12; m.box(x - 0.25, x + 0.25, 0, YS - 1.2, ZC - R - 0.25, ZC - R + 0.25, 'zelen_metal', skip='nypy')
    # крилата (3 етажа) и крайните павилиони (4 етажа, зелени покриви)
    for x0, x1 in ((-50.0, -14.0), (14.0, 50.0)):
        n = round((x1 - x0) / 3.6); sf = {(0, k): 'fz_kasa' for k in (2, n - 3)}
        bldg(b, x0, x1, 6.0, 18.0, 3, 'fz', fh=4.4, rh=4.0, bay=3.6, sf=sf, sx=False)
    for x0, x1 in ((-57.0, -50.0), (50.0, 57.0)): bldg(b, x0, x1, 5.0, 19.0, 4, 'fz', fh=4.2, rh=5.0, roofc='lamarina_zel', bay=3.5)
    # централният блок: портал с часовника + 2 високи арки, атика с табелата, плосък покрив + стъклен фенер
    BX0, BX1, BZ0, BZ1, BH = -14.0, 14.0, 6.0, 20.0, 20.0
    for mm, t in ((m, 3.5), (l, 1e9)):
        ptile(mm, [(BX0, 0, BZ1), (BX1, 0, BZ1), (BX1, BH, BZ1), (BX0, BH, BZ1)], 'fz_stena', (0, 0, 1), t, 4.0 if t < 1e8 else t)
        ptile(mm, [(BX1, 0, BZ0), (BX0, 0, BZ0), (BX0, BH, BZ0), (BX1, BH, BZ0)], 'fz_stena', (0, 0, -1), t, 4.0 if t < 1e8 else t)
        for x, sg in ((BX0, -1), (BX1, 1)): ptile(mm, [(x, 13.2, BZ0), (x, 13.2, BZ1), (x, BH, BZ1), (x, BH, BZ0)] if sg > 0 else [(x, 13.2, BZ1), (x, 13.2, BZ0), (x, BH, BZ0), (x, BH, BZ1)], 'fz_stena', (sg, 0, 0), t, 4.0 if t < 1e8 else t)
        for x, sg in ((BX0, -1), (BX1, 1)): ptile(mm, [(x, 0, 18.0), (x, 0, BZ1), (x, 13.2, BZ1), (x, 13.2, 18.0)] if sg > 0 else [(x, 0, BZ1), (x, 0, 18.0), (x, 13.2, 18.0), (x, 13.2, BZ1)], 'fz_stena', (sg, 0, 0), t, 4.0 if t < 1e8 else t)
        wrect(mm, -6.0, 6.0, 0.0, 13.0, BZ1 + 0.05, 'fz_portal', 1)   # 12 × 13 м = 192 × 208 px → еднакъв мащаб (часовникът в тимпана — кръгъл)
        for x in (-12.0, 7.0): wrect(mm, x, x + 5.0, 0.0, 11.0, BZ1 + 0.05, 'fz_arka', 1)
        mm.box(-12.0, 12.0, 14.6, 18.2, BZ1 + 0.05, BZ1 + 0.3, 'metal_tamen', pz='n_zvezdograd', skip='ny')
        mm.box(BX0 - 0.4, BX1 + 0.4, BH, BH + 0.8, BZ0 - 0.4, BZ1 + 0.4, 'kornizh', py='pokriv_ploski', skip='ny')
        mm.box(-6.0, 6.0, BH + 0.8, BH + 3.0, 9.0, 17.0, 'hale_staklo', py='hale_staklo', skip='ny')
    for x in (-13.0, -6.5, 6.5, 13.0): m.box(x - 0.6, x + 0.6, 0, 13.0, BZ1, BZ1 + 0.6, 'kornizh', skip='ny')   # пиластрите (между арките — не пред часовника на портала)
    tower(b, 32.0, 38.0, 11.0, 17.0, 13.7, 30.0, 6.0, 7.0)   # часовниковата кула (до 44 м — Юниън Стейшън: maxH 44)
    for mm in (m, l): mm.planar([(-60.0, 0.03, 20.0), (60.0, 0.03, 20.0), (60.0, 0.03, 22.0), (-60.0, 0.03, 22.0)], 'trotoar', (0, 1, 0))
    for x in (-40.0, -25.0, 25.0, 40.0): lamp(m, x, 21.2, 0.0, 5.0)
    for x in (-40.0, -15.0, 15.0, 40.0):
        for z in (-16.5, -9.0): bench(m, x, z, 0.8)
    return b.done(dict(rol='централна гара (ниво 5): фасада с арки и портал, часовникова кула, стъклено хале над 3 перона', zamenya=['station/lv2'], ime='Централна гара „Звездоград“',
                       orient='дългата ос — X; порталът, табелата и площадът — към +Z (градът); халето с пероните — към −Z; station.js: +90° → +Z към града (+X)'))

# ================================================================== 6. прелезът: стълб с андреевски кръст, 2 червени лампи (svetlina_L/R), звънец, кутия, бариера (bariera_ramo)
def prelez():
    b = Mod('prelez', 30, center='none'); m, l = b.m, b.l
    m.cyl(0, 0, 0, 3.9, 0.09, 8, 'stalb_cb'); l.box(-0.09, 0.09, 0, 3.9, -0.09, 0.09, 'stalb_cb', skip='nypy')
    for mm in (m, l): mm.box(-0.3, 0.3, 0, 0.15, -0.3, 0.3, 'beton', skip='ny')
    for sg in (-1, 1): m.beam((-0.44, 3.15 - sg * 0.44, 0.13), (0.44, 3.15 + sg * 0.44, 0.13), 0.2, 0.04, 'kryst'); l.beam((-0.44, 3.15 - sg * 0.44, 0.13), (0.44, 3.15 + sg * 0.44, 0.13), 0.2, 0.04, 'kryst', ends=False)
    for mm in (m, l): mm.box(-0.5, 0.5, 2.2, 2.7, 0.02, 0.1, 'metal_tamen')   # черният щит
    for x in (-0.27, 0.27): m.box(x - 0.17, x + 0.17, 2.6, 2.63, 0.1, 0.32, 'metal_tamen')   # козирките над лампите
    m.cyl(0, 0, 3.9, 4.02, 0.16, 8, 'metal_svetal'); m.cone(0, 0, 4.02, 4.2, 0.16, 8, 'metal_svetal'); l.box(-0.15, 0.15, 3.9, 4.15, -0.15, 0.15, 'metal_svetal', skip='ny')   # звънецът
    for mm in (m, l): mm.box(0.2, 0.7, 0, 0.9, -0.75, -0.25, 'kutia', skip='ny', py='metal_svetal')   # кутията на механизма
    for nm, x in (('svetlina_L', -0.27), ('svetlina_R', 0.27)):
        P = b.part(nm, (x, 2.45, 0.1))
        for mm, n in ((P.m, 10), (P.l, 6)):
            mm.planar([(x + 0.14 * math.cos(2 * math.pi * k / n), 2.45 + 0.14 * math.sin(2 * math.pi * k / n), 0.13) for k in range(n)], 'svet_cherv', (0, 0, 1))
            mm.box(x - 0.15, x + 0.15, 2.3, 2.6, 0.1, 0.125, 'metal_tamen', skip='pz')
    R = b.part('bariera_ramo', (0.45, 1.0, -0.5))
    for mm in (R.m, R.l): mm.girder('x', 0.45 - 4.0, 0.35, -0.54, -0.46, 0.94, 1.06, 'cherveno_bqlo', 'cherveno_bqlo', seg=2.0, py='cherveno_bqlo', ny='cherveno_bqlo')
    for mm in (R.m, R.l): mm.box(0.35, 0.95, 0.88, 1.12, -0.6, -0.4, 'metal_tamen')   # противотежестта
    R.m.box(0.4, 0.5, 0.9, 1.1, -0.72, -0.28, 'metal_svetal')   # оста
    return b.done(dict(rol='ЖП прелез: стълб с андреевски кръст, 2 червени лампи, звънец, кутия, бариера', zamenya=['railx.js crossingPost (процедурен)'], ime='прелез',
                       orient='като crossingPost() в railx.js: основата на стълба в (0,0,0), кръстът и лампите — към +Z; рамото — по −X (спуснато при rotation 0), дължина 4 м (scale.x = дължина/4)',
                       podvizhni='bariera_ramo: pivot (0,45; 1,0; −0,5), вдигнато rotation.z = −π/2 + 0,05; svetlina_L/R — свой материал за мигане'))

MODELI = {f.__name__: f for f in (gara_spirka, gara_malka, gara_sredna, gara_golyama, gara_centralna, prelez)}

def tris(objs): return sum(len(p.vertices) - 2 for o in objs if o.type == 'MESH' for p in o.data.polygons)
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

CUR = None
jobs = arg('--jobs', 'all'); JOBS = list(MODELI) if jobs == 'all' else jobs.split(',')
info = []
for j in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new('nash_gari')
    meta = MODELI[j](); s = CUR; name = meta['name']; tr = []
    for lod, suf in ((0, ''), (1, '_lod1')):
        objs = s.build(lod, mat); tr.append(tris(objs)); export(objs, os.path.join(OUT, name + suf + '.glb')); clear()
    meta.update(tris=tr[0], lod1=tr[1]); info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'gari.json')), 'w'), ensure_ascii=False, indent=1)
