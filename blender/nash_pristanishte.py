# НАШИТЕ ПРИСТАНИЩНИ СЪОРЪЖЕНИЯ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от
# assets/heavy/port (sf-stscrane, sf-gantry, sf-straddle, sf-grain, sf-lighthouse, sf-warehouse). 6 модела.
# По образеца на nash_obshtestveni.py: параметри + сийд, един атлас (nash_atlas_pristanishte.py) → един материал „nash_pristanishte“
# (нощем — нощната карта RGBA, alpha = група за гасене). Детайлите са в текстурата (ферми, логото „ЕВКСИН“, прозорци, врати),
# геометрията — кутии/греди/цилиндри (гледа се отвисоко: LOD0 ~500–3 000 △; LOD1 ~150–900 △).
# ПОДВИЖНИТЕ ЧАСТИ — отделни обекти със собствен pivot (еднакви имена в LOD0 и LOD1 файла; в LOD1 — по-прости):
#   kran_sts:     strela (външната стрела над водата; върти се около локалната ос X — вдигане), kolichka (количката с кабината и спредера; движи се по Z)
#   kran_kozlov:  portal (целият козлов кран; движи се по X по релсите), kolichka (дете на portal; движи се по Z над редовете)
#   stradal_kar:  kolela (празен възел) → kolelo_0…7 (всяко се върти около локалната си ос Z), platforma (спредерът; движи се по Y) → kontejner
#   far:          far_svetlina (лещата; върти се около Y, свети силно)
# avia_* — мигащи червени светлини (върховете на крановете, кулата на силозите); някои са деца на подвижните части.
# Координати като в three (Y нагоре, морето/кеят/лицето към +Z); износ export_yup → в Blender лицето е към −Y. Основата — в (0,0,0).
# STS: (0,0,0) = средата между четирите крака, стрелата — към +Z. Фарът: (0,0,0) = оста на кулата. Останалите — центърът на габарита.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_pristanishte -- blender -b --factory-startup --python nash_pristanishte.py -- \
#       --atlas out/pristanishte/atlas_pristanishte.json --out out/pristanishte/raw [--jobs all|име,име…] [--json pristanishte.json]
#   (целият ред: ./nash_pristanishte.sh — атлас → Blender → meshopt → webp → assets/nashi/pristanishte)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/pristanishte/atlas_pristanishte.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/pristanishte/raw')); os.makedirs(OUT, exist_ok=True)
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

# ================================================================== 1. контейнерен кран STS (червено + бяло), стрелата към +Z
def kran_sts():
    b = Mod('kran_sts', 1, center='none'); m, l = b.m, b.l; C, W, Wr = 'kr_cherv', 'kr_bql', 'kr_bql_r'
    S = b.part('strela', (0, 31.5, 10.0)); K = b.part('kolichka', (0, 33.0, 24.0))
    for sx in (-9, 9):
        for mm in (m, l): mm.box(sx - 1.0, sx + 1.0, 0.9, 2.1, -9.8, 9.8, C, skip='ny', pz='zhalto_cherno', nz='zhalto_cherno')   # греди на ходовите тележки
        for sz in (-8.2, -6.4, 6.4, 8.2): m.box(sx - 0.7, sx + 0.7, 0, 0.9, sz - 0.8, sz + 0.8, 'metal_tamen', skip='ny')   # колелата (тележки)
        m.box(sx - 0.6, sx + 0.6, 11.0, 12.4, -8, 8, C, skip='pznz')   # долна връзка между краката
        for mm in (m, l): mm.box(sx - 0.9, sx + 0.9, 24.0, 26.5, -8.9, 8.9, C, skip='ny')   # горна странична греда
        for sz in (-8, 8):
            for k in range(3): m.box(sx - 0.8, sx + 0.8, 2.1 + k * 7.3, 2.1 + (k + 1) * 7.3, sz - 0.8, sz + 0.8, C, skip=('ny' if k == 0 else '') + 'py')   # кракът (3 парчета — без разтягане)
            l.box(sx - 0.8, sx + 0.8, 2.1, 24.0, sz - 0.8, sz + 0.8, C, skip='nypy')
            m.box(sx - 0.45, sx + 0.45, 23.2, 24.0, sz - 0.45, sz + 0.45, 'metal_tamen', ny='prozh', skip='py')   # прожектор под гредата
    for sz, face in ((8, 'pz'), (-8, 'nz')):   # порталните греди (по X) с логото към морето и към сушата
        for mm in (m, l): mm.box(-9.9, 9.9, 24.0, 26.5, sz - 0.9, sz + 0.9, C, skip='', **{face: 'logo_cherv'})
    for mm in (m, l): mm.box(-9.9, 9.9, 29.0, 30.0, -8.6, -7.4, C, skip=''); mm.box(-9.9, 9.9, 29.0, 30.0, 7.4, 8.6, C)   # напречните греди под стрелата
    for sx in (-1, 1):   # A-рамката (горните крака) и задните опънати греди
        for sz in (-1, 1):
            for mm in (m, l): mm.beam((sx * 8.6, 26.5, sz * 7.8), (sx * 3.4, 46.0, 3.4), 1.1, 1.1, C)
        for mm in (m, l): mm.beam((sx * 3.2, 46.0, 3.0), (sx * 2.9, 33.0, -23.0), 0.6, 0.6, W)
    for mm in (m, l): mm.box(-4.4, 4.4, 45.4, 47.4, 2.2, 4.6, C)
    for sx in (-1, 1): b.avia_light(sx * 3.9, 47.4, 3.4)
    for sx in (-1, 1):   # задната част на стрелата (неподвижна): две ферми
        m.girder('z', -24.0, 10.0, min(sx * 2.4, sx * 3.4), max(sx * 2.4, sx * 3.4), 30.0, 33.0, W, Wr, seg=11.5)
    l.girder('z', -24.0, 10.0, -3.4, 3.4, 30.0, 33.0, W, Wr, seg=34)
    for z in (-22, -8, 4): m.box(-2.4, 2.4, 30.0, 30.6, z - 0.3, z + 0.3, W, skip='pznz')
    for mm in (m, l): mm.box(-4.2, 4.2, 33.0, 37.6, -23.6, -12.6, 'masinno', skip='ny', py='lamarina', pz='kr_bql')   # машинното отделение
    for sx, face in ((4.2, 'px'), (-4.2, 'nx')): m.box(min(sx, sx + (0.06 if sx > 0 else -0.06)), max(sx, sx + (0.06 if sx > 0 else -0.06)), 35.6, 37.2, -22.4, -13.8, 'logo_bql', skip='')
    b.avia_light(-3.6, 37.6, -23.0)
    for z in (-16, -4): m.box(-0.5, 0.5, 29.3, 30.0, z - 0.5, z + 0.5, 'metal_tamen', ny='prozh')
    # ---- strela: външната стрела (z 10 → 46) + предните опънати греди; върти се около X през шарнира (y 31,5, z 10)
    for sx in (-1, 1): S.m.girder('z', 10.0, 46.0, min(sx * 2.4, sx * 3.4), max(sx * 2.4, sx * 3.4), 30.0, 33.0, W, Wr, seg=12)
    S.l.girder('z', 10.0, 46.0, -3.4, 3.4, 30.0, 33.0, W, Wr, seg=36)
    for mm in (S.m, S.l): mm.box(-3.4, 3.4, 30.0, 33.0, 45.6, 46.2, W, pz='zhalto_cherno')
    for z in (18, 30, 40): S.m.box(-2.4, 2.4, 30.0, 30.6, z - 0.3, z + 0.3, W, skip='pznz')
    for sx in (-1, 1):
        S.m.beam((sx * 3.2, 45.6, 4.0), (sx * 2.9, 33.0, 30.0), 0.6, 0.6, W); S.l.beam((sx * 3.2, 45.6, 4.0), (sx * 2.9, 33.0, 30.0), 0.6, 0.6, W, ends=False)
    for z in (22, 36): S.m.box(-0.5, 0.5, 29.3, 30.0, z - 0.5, z + 0.5, 'metal_tamen', ny='prozh')
    b.avia_light(0, 33.0, 45.9, parent='strela', r=0.3)
    # ---- kolichka: рамката по фермите, кабината (стъкло отпред и отдолу), въжетата, спредерът; движи се по Z
    for mm in (K.m, K.l): mm.box(-3.7, 3.7, 33.0, 34.6, 21.6, 26.4, W, py='metal_tamen', ny='metal_tamen')
    K.m.box(0.4, 2.2, 29.4, 32.6, 25.0, 27.4, W, skip='', pz='kabina_bql', ny='kabina_bql', px='kabina_bql', nx='kabina_bql'); K.m.box(1.0, 1.6, 32.6, 33.0, 25.8, 26.6, 'metal_tamen', skip='nypy')
    K.l.box(0.4, 2.2, 29.4, 32.6, 25.0, 27.4, 'kabina_bql', skip='nzpy')
    for sx in (-1.0, 1.0):
        for sz in (-0.7, 0.7): K.m.box(sx - 0.07, sx + 0.07, 19.4, 33.0, 24.0 + sz - 0.07, 24.0 + sz + 0.07, 'kabeli', skip='nypy')
    K.l.box(-1.0, 1.0, 19.4, 33.0, 23.95, 24.05, 'kabeli', skip='nypynx px')
    for mm in (K.m, K.l): mm.box(-6.1, 6.1, 18.0, 18.7, 22.8, 25.2, 'kr_zhalt', ny='metal_tamen')
    K.m.box(-1.3, 1.3, 18.7, 19.5, 23.4, 24.6, 'kr_zhalt', skip='ny'); K.m.box(-0.5, 0.5, 32.4, 33.0, 22.0, 23.0, 'metal_tamen', ny='prozh', skip='py')
    return b.done(dict(rol='контейнерен кран STS (стрела над водата)', zamenya=['port/sf-stscrane'], boya='червено/бяло', dvizhenie='strela: rotation.x (0 = хоризонтална, до ~−80° вдигната; pivot = шарнирът); kolichka: position.z от ~−18 (паркирана отзад) до ~+20 (върхът); предните опънати греди са част от стрелата'))

# ================================================================== 2. козлов кран (RMG) за контейнерния двор: син, жълта количка
def kran_kozlov():
    b = Mod('kran_kozlov', 2); m, l = b.m, b.l; Bc, Br = 'kr_sin', 'kr_sin_r'
    for zr in (-11, 11):   # релсовите пътища (неподвижни) по X
        for mm in (m, l): mm.box(-22, 22, 0, 0.3, zr - 0.8, zr + 0.8, 'beton_tamen', skip='nypy'); mm.strip_x(-22, 22, 0.3, zr - 0.8, zr + 0.8, 'relsa')
    P = b.part('portal', (0, 0, 0)); K = b.part('kolichka', (0, 19.2, 0), parent='portal')
    pm, pl = P.m, P.l
    for mm in (pm, pl): mm.planar([(-7, 0.06, 10.2), (7, 0.06, 10.2), (7, 0.06, -10.2), (-7, 0.06, -10.2)], 'pod_svet', (0, 1, 0))   # светлото петно под крана (нощем)
    for zr in (-11, 11):
        for mm in (pm, pl): mm.box(-6.2, 6.2, 0.3, 1.8, zr - 0.75, zr + 0.75, Bc, skip='ny', px='zhalto_cherno', nx='zhalto_cherno')   # ходовите греди
        for sx in (-1, 1):
            for mm in (pm, pl): mm.beam((sx * 5.0, 1.8, zr), (sx * 2.0, 17.0, zr), 0.9, 0.9, Bc)   # краката
        pm.box(-2.6, 2.6, 16.2, 17.2, zr - 0.6, zr + 0.6, Bc); pl.box(-2.6, 2.6, 16.2, 17.2, zr - 0.6, zr + 0.6, Bc, skip='ny')
        pm.box(-0.4, 0.4, 15.6, 16.2, zr - 0.4 - (1.4 if zr > 0 else -1.4), zr + 0.4 - (1.4 if zr > 0 else -1.4), 'metal_tamen', ny='prozh', skip='py')
    for sx in (-1, 1):   # главните ферми по Z (с конзоли извън релсите)
        pm.girder('z', -16, 16, min(sx * 1.4, sx * 2.4), max(sx * 1.4, sx * 2.4), 17.0, 19.2, Bc, Br, seg=8)
    pl.girder('z', -16, 16, -2.4, 2.4, 17.0, 19.2, Bc, Br, seg=32)
    for sx, f in ((2.4, 'px'), (-2.4, 'nx')): pm.box(min(sx, sx * 1.025), max(sx, sx * 1.025), 17.3, 18.9, -6, 6, 'logo_sin', skip='')
    for z in (-8, 0, 8): pm.box(-0.5, 0.5, 16.4, 17.0, z - 0.5, z + 0.5, 'metal_tamen', ny='prozh', skip='py')
    for mm in (pm, pl): mm.box(2.6, 5.6, 12.6, 15.8, 9.4, 12.6, 'masinno', skip='ny', py='lamarina')   # електрическото помещение
    pm.box(2.4, 2.6, 15.8, 17.0, 10.6, 11.4, 'metal_tamen', skip='nypy')
    b.avia_light(2.0, 19.2, 15.6, parent='portal', r=0.3); b.avia_light(-2.0, 19.2, -15.6, parent='portal', r=0.3)
    # ---- kolichka (дете на portal): рамка, кабината отстрани, въжета, спредер
    for mm in (K.m, K.l): mm.box(-2.9, 2.9, 19.2, 20.8, -2.2, 2.2, 'kr_zhalt', py='metal_tamen')
    for mm in (K.m, K.l): mm.box(2.7, 4.7, 15.6, 18.4, -1.0, 1.0, 'kr_zhalt', pz='kabina_zhalt', ny='kabina_zhalt', px='kabina_zhalt', nz='kabina_zhalt')
    K.m.box(2.5, 2.9, 18.4, 19.6, -0.3, 0.3, 'metal_tamen', skip='nypy')
    for sx in (-1.0, 1.0):
        for sz in (-0.8, 0.8): K.m.box(sx - 0.07, sx + 0.07, 9.6, 19.2, sz - 0.07, sz + 0.07, 'kabeli', skip='nypy')
    K.l.box(-1.0, 1.0, 9.6, 19.2, -0.05, 0.05, 'kabeli', skip='nypy')
    for mm in (K.m, K.l): mm.box(-6.1, 6.1, 9.0, 9.6, -1.2, 1.2, 'kr_zhalt', ny='metal_tamen')
    K.m.box(-1.2, 1.2, 9.6, 10.4, -0.6, 0.6, 'kr_zhalt', skip='ny'); K.m.box(-0.5, 0.5, 18.6, 19.2, -0.5, 0.5, 'metal_tamen', ny='prozh', skip='py')
    return b.done(dict(rol='козлов кран (RMG) за контейнерния двор', zamenya=['port/sf-gantry'], boya='синьо/жълто', dvizhenie='portal: position.x по релсите (±15 м); kolichka: position.z над редовете (±9 м); релсите по X, отворът — по Z (22 м между релсите)'))

# ================================================================== 3. страдъл кар (жълт): дълга ос X, кабината към +X
def stradal_kar():
    b = Mod('stradal_kar', 3); m, l = b.m, b.l; Y = 'kr_zhalt'
    KL = b.part('kolela', (0, 0, 0), empty=True)
    for zs in (-2.1, 2.1):
        for mm in (m, l): mm.box(-4.7, 4.7, 1.25, 1.95, zs - 0.4, zs + 0.4, Y, px='zhalto_cherno', nx='zhalto_cherno')   # долните греди над колелата
        for x in (-4.2, 4.2):
            m.box(x - 0.35, x + 0.35, 1.95, 11.0, zs - 0.35, zs + 0.35, Y, skip='nypy'); l.box(x - 0.35, x + 0.35, 1.95, 11.0, zs - 0.35, zs + 0.35, Y, skip='nypy')
        m.beam((-4.0, 2.4, zs), (3.9, 10.4, zs), 0.3, 0.3, Y)   # диагонал
        for mm in (m, l): mm.box(-4.7, 4.7, 11.0, 11.8, zs - 0.45, zs + 0.45, Y, **({'pz': 'logo_zhalt'} if zs > 0 else {'nz': 'logo_zhalt'}))   # горните греди с логото
        m.box(4.7, 4.85, 11.1, 11.7, zs - 0.3, zs + 0.3, 'metal_tamen', px='prozh', skip='nx')   # фаровете
        for k, x in enumerate((-3.9, -2.7, 2.7, 3.9)):
            W_ = b.part(f'kolelo_{len([p for p in b.parts if p.startswith("kolelo")])}', (x, 0.62, zs), parent='kolela')
            W_.m.wheel(x, 0.62, zs, 0.62, 0.45, 8, 'protektor', 'gumi'); W_.l.wheel(x, 0.62, zs, 0.62, 0.45, 5, 'protektor', 'gumi')
            m.box(x - 0.2, x + 0.2, 0.62, 1.25, zs - 0.12, zs + 0.12, 'metal_tamen', skip='nypy')   # вилката
    for x in (-4.2, 4.2):
        for mm in (m, l): mm.box(x - 0.4, x + 0.4, 11.0, 11.8, -1.65, 1.65, Y, skip='pznz')
    for mm in (m, l): mm.box(-3.6, 0.6, 11.8, 13.2, -1.5, 1.5, 'masinno', skip='ny', py='lamarina')   # двигателят отгоре
    for mm in (m, l): mm.box(4.7, 6.1, 9.4, 11.9, 0.6, 2.5, Y, skip='', px='kabina_zhalt', pz='kabina_zhalt', ny='kabina_zhalt')   # кабината (отпред, високо)
    m.box(1.6, 2.0, 11.8, 12.4, -0.2, 0.2, 'svet_zhalt', skip='ny')   # жълтата сигнална лампа
    # ---- platforma: спредерът с въжетата; kontejner (20') — дете
    PL = b.part('platforma', (0, 4.0, 0)); KO = b.part('kontejner', (0, 1.4, 0), parent='platforma')
    for mm in (PL.m, PL.l): mm.box(-3.1, 3.1, 4.0, 4.55, -1.3, 1.3, Y, ny='metal_tamen')
    for sx in (-2.6, 2.6):
        for sz in (-0.9, 0.9): PL.m.box(sx - 0.06, sx + 0.06, 4.55, 11.0, sz - 0.06, sz + 0.06, 'kabeli', skip='nypy')
    PL.l.box(-2.6, 2.6, 4.55, 11.0, -0.04, 0.04, 'kabeli', skip='nypy')
    for mm in (KO.m, KO.l): mm.box(-3.03, 3.03, 1.41, 4.0, -1.22, 1.22, 'kont_sin', px='metal_tamen', nx='metal_tamen', py='kont_sin')
    return b.done(dict(rol='страдъл кар (носи контейнер)', zamenya=['port/sf-straddle'], boya='жълто', dvizhenie='дългата ос — X, кабината към +X; kolelo_N: rotation.z (ос по Z през оста на колелото); platforma: position.y (4,0 = контейнерът е на 1,4 м; до ~+0,8 нагоре); kontejner — дете на platforma (скриваем)'))

# ================================================================== 4. зърнен терминал: силози, елеваторна кула, галерия, товарач към кея (+Z)
def zarnen_terminal():
    b = Mod('zarnen_terminal', 4); m, l = b.m, b.l
    for mm in (m, l): mm.box(-27.0, 16.6, 0, 2.0, -8.8, 8.8, 'beton', skip='ny', py='beton_tamen')
    xs = [-22.4 + i * 8.6 for i in range(5)]
    for x in xs:
        for z in (-4.3, 4.3):
            m.cyl(x, z, 2.0, 32.0, 4.3, 12, 'silo'); m.cone(x, z, 32.0, 33.2, 4.3, 12, 'silo_vrah')
            l.cyl(x, z, 2.0, 32.0, 4.3, 6, 'silo', top='silo_vrah')
    m.girder('x', -27.0, 16.6, -2.2, 2.2, 33.0, 36.6, 'lamarina', 'galeria0', seg=14.5, nz='galeria1', py='lamarina')   # галерията отгоре
    l.box(-27.0, 16.6, 33.0, 36.6, -2.2, 2.2, 'lamarina', skip='ny', pz='galeria0', nz='galeria1')
    # елеваторната кула: 11 етажа × 4 м (прозорци по групи), отгоре — надстройка
    X0, X1, Z0, Z1, y0, nf, fh = 16.6, 26.6, -5.0, 5.0, 0.0, 11, 4.0
    b.fas(m, l, X0, X1, Z1, y0, nf, fh, 1); b.fas(m, l, X0, X1, Z0, y0, nf, fh, -1); b.fasx(m, l, Z0, Z1, X1, y0, nf, fh, 1)
    for mm in (m, l): wrectx(mm, Z0, Z1, 36.6, 44.0, X0, 'ku_stena', -1)   # към силозите (над галерията)
    for mm in (m, l): mm.planar([(X0, 44, Z1), (X1, 44, Z1), (X1, 44, Z0), (X0, 44, Z0)], 'beton_tamen', (0, 1, 0))
    for mm in (m, l): mm.box(18.6, 24.6, 44.0, 47.0, -3.0, 3.0, 'ku_stena', skip='ny', py='lamarina')
    for mm in (m, l): mm.box(17.2, 26.0, 38.2, 39.6, Z1, Z1 + 0.1, 'n_zarno', skip='ny')   # табелата към кея
    for x, z in ((X0 + 0.5, Z1 - 0.5), (X1 - 0.5, Z1 - 0.5), (X1 - 0.5, Z0 + 0.5)): m.box(x - 0.4, x + 0.4, 44.0, 44.8, z - 0.4, z + 0.4, 'metal_tamen', pz='prozh', px='prozh', skip='ny')
    b.avia_light(18.9, 47.0, -2.7); b.avia_light(24.3, 47.0, 2.7)
    # наклонената галерия към кея и товарачът (кула + стрела с улей)
    for mm in (m, l): mm.beam((21.6, 40.0, Z1), (21.6, 21.0, 25.0), 3.0, 2.6, 'galeria0')
    for mm in (m, l): mm.box(19.8, 23.4, 0.0, 21.0, 23.2, 26.8, 'kr_bql', skip='ny', py='metal_tamen')
    m.girder('z', 26.8, 39.0, 20.8, 22.4, 17.2, 18.8, 'kr_bql', 'kr_bql_r', seg=6); l.box(20.8, 22.4, 17.2, 18.8, 26.8, 39.0, 'kr_bql_r', skip='')
    for mm in (m, l): mm.box(21.2, 22.0, 10.5, 17.2, 37.6, 38.6, 'metal_tamen', skip='py')
    b.avia_light(21.6, 21.0, 25.0, r=0.3)
    # приемната (камиони) от −X
    for mm in (m, l): mm.box(-35.0, -27.0, 0, 7.0, -6.0, 6.0, 'sk_t0', skip='ny', nx='sk_vrata2', py='lamarina_ruzh')
    return b.done(dict(rol='зърнен терминал (силози + елеваторна кула + товарач)', zamenya=['port/sf-grain'], boya='бетон/ламарина',
                       dvizhenie='няма подвижни части; товарачът е към +Z (кея). Нощем: силозите — прожекторен градиент отдолу, кулата — прозорци по групи'))

# ================================================================== 5. фар: кула на ивици, фенер с отделна леща far_svetlina; къщата на пазача
def far():
    b = Mod('far', 5, center='none'); m, l = b.m, b.l
    for mm, n in ((m, 10), (l, 6)): mm.cyl(0, 0, 0, 1.5, 6.0, n, 'kamak', top='beton')
    m.frustum(0, 0, 1.5, 19.0, 3.0, 2.0, 12, 'far_kula'); l.frustum(0, 0, 1.5, 19.0, 3.0, 2.0, 6, 'far_kula')
    for mm, n in ((m, 12), (l, 6)): mm.cyl(0, 0, 19.0, 19.6, 3.3, n, 'beton_tamen', top='metal_tamen')
    m.cyl(0, 0, 19.6, 20.6, 3.1, 12, 'ograda')   # парапетът на галерията
    for mm, n in ((m, 12), (l, 6)): mm.cyl(0, 0, 19.6, 21.0, 1.9, n, 'kr_cherv', top='metal_tamen')
    for k in range(6):   # фенерът: тънки стойки (лещата се вижда между тях) + покривът
        a = 2 * math.pi * k / 6; x, z = 1.7 * math.cos(a), 1.7 * math.sin(a); m.box(x - 0.08, x + 0.08, 21.0, 23.6, z - 0.08, z + 0.08, 'metal_tamen', skip='nypy')
    l.cyl(0, 0, 21.0, 23.6, 1.7, 6, 'fener')
    for mm, n in ((m, 12), (l, 6)): mm.cyl(0, 0, 23.6, 23.9, 2.0, n, 'kupol_cherv'); mm.cone(0, 0, 23.9, 25.4, 2.0, n, 'kupol_cherv')
    m.box(-0.25, 0.25, 25.4, 25.9, -0.25, 0.25, 'metal_tamen', skip='ny'); m.box(-0.05, 0.05, 25.9, 27.2, -0.05, 0.05, 'metal_tamen', skip='ny')
    # far_svetlina: лещата (барабан) + два „бичи очи“ панела (лъчите); върти се около Y
    F = b.part('far_svetlina', (0, 22.3, 0))
    F.m.cyl(0, 0, 21.3, 23.3, 1.0, 8, 'far_leshta', top='far_leshta'); F.l.cyl(0, 0, 21.3, 23.3, 1.0, 5, 'far_leshta', top='far_leshta')
    for sz in (-1, 1):
        for mm in (F.m, F.l): mm.box(-0.6, 0.6, 21.5, 23.1, min(sz * 1.0, sz * 1.25), max(sz * 1.0, sz * 1.25), 'far_leshta', skip='')
    # къщата на пазача (към +X), врата към +Z
    for mm in (m, l): mm.box(3.5, 14.0, 0, 0.6, -4.2, 4.2, 'beton', skip='ny', py='beton_tamen')
    hx0, hx1, hz0, hz1, hh = 5.0, 13.0, -3.0, 3.0, 4.6
    for i, c in enumerate(('ka_m0', 'ka_vrata', 'ka_m1')): wrect(m, hx0 + i * 8 / 3, hx0 + (i + 1) * 8 / 3, 0.6, hh, hz1, c, 1)
    for i, c in enumerate(('ka_t0', 'ka_m1', 'ka_t0')): wrect(m, hx0 + i * 8 / 3, hx0 + (i + 1) * 8 / 3, 0.6, hh, hz0, c, -1)
    for mm in (m,): wrectx(mm, hz0, hz1, 0.6, hh, hx1, 'ka_m0', 1); wrectx(mm, hz0, hz1, 0.6, hh, hx0, 'ka_t0', -1)
    l.box(hx0, hx1, 0.6, hh, hz0, hz1, 'ka_m0', skip='nypy', pz='ka_vrata', nz='ka_t0')
    for mm in (m, l):   # двускатен покрив (билото по X)
        mm.planar([(hx0 - 0.3, hh, hz1 + 0.4), (hx1 + 0.3, hh, hz1 + 0.4), (hx1 + 0.3, hh + 2.0, 0), (hx0 - 0.3, hh + 2.0, 0)], 'keremidi', (0, 0.9, 0.45))
        mm.planar([(hx1 + 0.3, hh, hz0 - 0.4), (hx0 - 0.3, hh, hz0 - 0.4), (hx0 - 0.3, hh + 2.0, 0), (hx1 + 0.3, hh + 2.0, 0)], 'keremidi', (0, 0.9, -0.45))
        for x, sg in ((hx0, -1), (hx1, 1)): mm.planar([(x, hh, hz0), (x, hh, hz1), (x, hh + 2.0, 0)], 'ka_t0' if sg < 0 else 'ka_m0', (sg, 0, 0))
    m.box(11.0, 11.8, hh + 0.8, hh + 2.8, -1.2, -0.4, 'kamak', skip='ny')   # комин
    return b.done(dict(rol='фар (кула + фенер, къща на пазача)', zamenya=['port/sf-lighthouse'], boya='бяло/червено',
                       dvizhenie='far_svetlina: rotation.y (лещата с два панела — лъчите са по ±Z); фенерът (центърът) е на y 22,3 ≈ 0,82 от височината; (0,0,0) = оста на кулата'))

# ================================================================== 6. пристанищен склад: дълга хала, 6 плъзгащи се врати към кея (+Z), рампа, козирка
def sklad_kei():
    b = Mod('sklad_kei', 6); m, l = b.m, b.l
    X0, X1, Z0, Z1, H, RH = -24.0, 24.0, -10.0, 10.0, 9.0, 12.4
    for i in range(6): wrect(m, X0 + i * 8, X0 + (i + 1) * 8, 0, H, Z1, f'sk_vrata{i + 1}', 1)
    for k in range(2): wrect(l, X0 + k * 24, X0 + (k + 1) * 24, 0, H, Z1, 'sk_lod', 1)
    for i in range(6): wrect(m, X0 + i * 8, X0 + (i + 1) * 8, 0, H, Z0, f'sk_m{b.rng.randrange(6)}' if b.rng.random() < 0.7 else 'sk_t0', -1)
    for k in range(2): wrect(l, X0 + k * 24, X0 + (k + 1) * 24, 0, H, Z0, 'sk_lod_m', -1)
    for x, sg in ((X0, -1), (X1, 1)):
        for mm in (m,):
            for i in range(2): wrectx(mm, Z0 + i * 10, Z0 + (i + 1) * 10, 0, H, x, 'sk_m3' if (i + (sg > 0)) % 2 else 'sk_t0', sg)
        wrectx(l, Z0, Z1, 0, H, x, 'sk_lod_m', sg)
        for mm in (m, l): mm.planar([(x, H, Z0), (x, H, Z1), (x, RH, 0)], 'lamarina_sin', (sg, 0, 0))   # калканът
        for mm in (m, l): mm.box(min(x, x + sg * 0.1), max(x, x + sg * 0.1), 9.3, 10.9, -4.5, 4.5, 'n_sklad', skip='')   # табелата на калкана
    n = 4; L = (X1 - X0 + 0.8) / n
    for i in range(n):   # покривът (на 4 парчета — вълните не се разтягат), над стрехата 0,4 м
        a, c = X0 - 0.4 + i * L, X0 - 0.4 + (i + 1) * L
        m.planar([(a, H, Z1 + 0.5), (c, H, Z1 + 0.5), (c, RH, 0), (a, RH, 0)], 'lamarina_ruzh', (0, 0.95, 0.35)); m.planar([(c, H, Z0 - 0.5), (a, H, Z0 - 0.5), (a, RH, 0), (c, RH, 0)], 'lamarina_ruzh', (0, 0.95, -0.35))
    l.planar([(X0 - 0.4, H, Z1 + 0.5), (X1 + 0.4, H, Z1 + 0.5), (X1 + 0.4, RH, 0), (X0 - 0.4, RH, 0)], 'lamarina_ruzh', (0, 0.95, 0.35)); l.planar([(X1 + 0.4, H, Z0 - 0.5), (X0 - 0.4, H, Z0 - 0.5), (X0 - 0.4, RH, 0), (X1 + 0.4, RH, 0)], 'lamarina_ruzh', (0, 0.95, -0.35))
    k_ = (RH - H) / 10.5   # светлините на покрива (малко над него)
    for zc in (4.5, -4.5):
        for x in (-16, 0, 16):
            yb = H + (RH - H) * (1 - abs(zc) / 10.5) + 0.06; d = 1.0 if zc > 0 else -1.0
            m.planar([(x - 3, yb - k_ * 1.5, zc + d * 1.5), (x + 3, yb - k_ * 1.5, zc + d * 1.5), (x + 3, yb + k_ * 1.5, zc - d * 1.5), (x - 3, yb + k_ * 1.5, zc - d * 1.5)], 'svetlinik', (0, 0.95, 0.35 * d))
    for x in (-8, 8): m.box(x - 0.6, x + 0.6, RH - 0.2, RH + 0.9, -0.6, 0.6, 'metal_svetal', skip='ny')   # вентилатори
    for mm in (m, l): mm.box(X0, X1, 0, 1.1, Z1, Z1 + 3.0, 'beton', skip='nynz', pz='kei')   # рампата
    m.box(-4.5, 4.5, 6.4, 7.6, Z1 + 3.4, Z1 + 3.5, 'n_sklad', skip='nzny')   # табелата на козирката
    for mm in (m, l): mm.box(X0 - 0.5, X1 + 0.5, 6.4, 6.8, Z1, Z1 + 3.4, 'lamarina_sin', ny='svet_bql', pz='lamarina_sin')   # козирката (отдолу свети)
    for x in (X0 + 0.3, X1 - 0.3): m.box(x - 0.15, x + 0.15, 1.1, 6.4, Z1 + 3.0, Z1 + 3.3, 'metal_tamen', skip='nypy')
    return b.done(dict(rol='пристанищен склад (6 врати към кея)', zamenya=['port/sf-warehouse'], boya='синьо-сива ламарина/бетон/ръжда', dvizhenie='няма; вратите и рампата — към +Z'))

MODELI = {f.__name__: f for f in (kran_sts, kran_kozlov, stradal_kar, zarnen_terminal, far, sklad_kei)}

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
    mat = bpy.data.materials.new('nash_pristanishte')
    meta = MODELI[j](); s = CUR; name = meta['name']; tr = []
    for lod, suf in ((0, ''), (1, '_lod1')):
        objs = s.build(lod, mat); tr.append(tris(objs)); export(objs, os.path.join(OUT, name + suf + '.glb')); clear()
    meta.update(tris=tr[0], lod1=tr[1]); info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'pristanishte.json')), 'w'), ensure_ascii=False, indent=1)
