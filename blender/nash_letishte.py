# НАШИТЕ ЛЕТИЩНИ СГРАДИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — заменят свалените от
# assets/heavy/air (term-s, term-m, term-l, hangar2, tower, atc5). 6 модела. САМОЛЕТИТЕ (a320, cargo, regional, wide, wizz-a320) остават.
# По образеца на nash_pristanishte.py: параметри + сийд, един атлас (nash_atlas_letishte.py) → един материал „nash_letishte“
# (нощем — нощната карта RGBA, alpha = група за гасене). Детайлите са в текстурата (стъклени фасади, лого „ЛАСТОВИЦА“, изходи A1…A6,
# врати, кабината на кулата), геометрията — кутии/вълнообразни плочи/цилиндри (гледа се отвисоко: LOD0 ~500–3 000 △; LOD1 ~150–900 △).
# Летището е измислено: „Ластовица“ (LST), „Ластовица Техник“ (хангарът).
# ОРИЕНТАЦИЯ — както свалените (airport.js ги вписва по своята ос, виж letishte.json → orient):
#   terminal_mal / terminal_sreden: дългата ос X, перонът към +Z (airport.js ги завърта на 90°, защото sz.x > sz.z → перонът към +X);
#   terminal_golyam: дългата ос Z, перонът и ръкавите към −X (airport.js завърта term_l на π → към +X);
#   hangar: вратата към +Z, дълбочината по Z > ширината по X (airport.js: Lh / max(x, z), rotation.y = π/2);
#   kula / kula_atc: симетрични (airport.js мащабира по височината и центрира габарита).
# ПОДВИЖНИ ЧАСТИ: rakav_0…4 (ръкавите на големия терминал) — pivot = оста на ротондата; rotation.y — към самолета, scale.x — удължаване.
# avia_* — мигащи червени светлини (кулите, хангара, прожекторните мачти по пероните).
# Координати като в three (Y нагоре); износ export_yup → в Blender +Z на three е −Y. Основата — в (0,0,0), центърът на габарита — в x = z = 0.
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_letishte -- blender -b --factory-startup --python nash_letishte.py -- \
#       --atlas out/letishte/atlas_letishte.json --out out/letishte/raw [--jobs all|име,име…] [--json letishte.json]
#   (целият ред: ./nash_letishte.sh — атлас → Blender → meshopt → webp → assets/nashi/letishte)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/letishte/atlas_letishte.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/letishte/raw')); os.makedirs(OUT, exist_ok=True)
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


# ================================================================== общи части на летището
def wave(y0, amp, nw, ph=0.0):   # височина на вълнообразния покрив по t ∈ [0, 1]
    return lambda t: y0 + amp * math.sin(2 * math.pi * (nw * t + ph))
def AXM(axis):   # (a — по оста на вълната, y, c — напречно) → three (x, y, z); нормала също
    if axis == 'x': return (lambda a, y, c: (a, y, c)), (lambda na, ny, nc: (na, ny, nc))
    return (lambda a, y, c: (c, y, a)), (lambda na, ny, nc: (nc, ny, na))
def wave_roof(mm, axis, a0, a1, c0, c1, yf, th, n, top, under='streha', edge='parapet', segs=1):
    """Вълнообразен покрив (плоча с дебелина th) над [a0, a1] × [c0, c1]; вълната — по оста axis; горе — top (по парчета, фалцовете не се разтягат)."""
    P, N = AXM(axis); ts = [i / n for i in range(n + 1)]; A = [a0 + (a1 - a0) * t for t in ts]; Y = [yf(t) for t in ts]
    for i in range(n):
        da, dy = A[i + 1] - A[i], Y[i + 1] - Y[i]; nn = (-dy, da) if da > 0 else (dy, -da)
        for j in range(segs):
            e0, e1 = c0 + (c1 - c0) * j / segs, c0 + (c1 - c0) * (j + 1) / segs
            mm.quad([P(A[i], Y[i], e0), P(A[i + 1], Y[i + 1], e0), P(A[i + 1], Y[i + 1], e1), P(A[i], Y[i], e1)], top, N(-dy, da, 0), 0, 1, 0, 1)
        if under: mm.quad([P(A[i], Y[i] - th, e1), P(A[i + 1], Y[i + 1] - th, e1), P(A[i + 1], Y[i + 1] - th, c0), P(A[i], Y[i] - th, c0)], under, N(dy, -da, 0))
        for c, sg in ((c0, -1), (c1, 1)):   # челата (по дължината)
            mm.quad([P(A[i], Y[i] - th, c), P(A[i + 1], Y[i + 1] - th, c), P(A[i + 1], Y[i + 1], c), P(A[i], Y[i], c)], edge, N(0, 0, sg))
    for a, y, sg in ((A[0], Y[0], -1), (A[-1], Y[-1], 1)):
        mm.quad([P(a, y - th, c0), P(a, y - th, c1), P(a, y, c1), P(a, y, c0)], edge, N(sg, 0, 0))
def wave_wall(mm, axis, a0, a1, c, out, yb, yf, ra0, ra1, n, cell):
    """Стената под вълната (равнина c, лице към out = ±1): трапец за всяко парче от yb до покрива (t по [ra0, ra1] на покрива)."""
    P, N = AXM(axis)
    for i in range(n):
        s0, s1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        y0, y1 = yf((s0 - ra0) / (ra1 - ra0)), yf((s1 - ra0) / (ra1 - ra0))
        if min(y0, y1) <= yb + 0.05: continue
        mm.planar([P(s0, yb, c), P(s1, yb, c), P(s1, y1, c), P(s0, y0, c)], cell, N(0, 0, out))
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
def hvac(b, m, x, y, z, w=3.0, d=1.6, h=1.2):
    m.box(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, 'metal_svetal', skip='ny', py='hvac')
def mast(b, m, l, x, z, H, face):   # прожекторна мачта на перона: стълб + глава от 4 прожектора към face ('px','nx','pz','nz'); avia отгоре
    for mm in (m, l): mm.box(x - 0.25, x + 0.25, 0, H, z - 0.25, z + 0.25, 'metal_svetal', skip='nypy')
    m.box(x - 0.6, x + 0.6, 0, 0.6, z - 0.6, z + 0.6, 'beton', skip='ny')
    hw = 1.6; hx, hz = (0.35, hw) if face in ('px', 'nx') else (hw, 0.35)
    for mm in (m, l): mm.box(x - hx, x + hx, H - 1.2, H + 0.4, z - hz, z + hz, 'metal_tamen', **{face: 'prozh'})
    b.avia_light(x, H + 0.4, z, r=0.25)
def sign(m, x0, x1, y0, y1, c, out, cell, axis='x', th=0.2, back='metal_tamen'):   # табела (дъска): лицето към ±c
    if axis == 'x': z0, z1 = (c, c + th) if out > 0 else (c - th, c); m.box(x0, x1, y0, y1, z0, z1, back, **{('pz' if out > 0 else 'nz'): cell})
    else: X0, X1 = (c, c + th) if out > 0 else (c - th, c); m.box(X0, X1, y0, y1, x0, x1, back, **{('px' if out > 0 else 'nx'): cell})

# ================================================================== 1. малък терминал (ниво 1–2): наклонен покрив, стъклена фасада към перона (+Z), вход откъм улицата (−Z)
def terminal_mal():
    b = Mod('terminal_mal', 11); m, l = b.m, b.l
    X0, X1, Z0, Z1 = -26.0, 26.0, -6.0, 6.0
    rz0, rz1, ry0, ry1 = -8.0, 10.5, 8.6, 11.0   # покривът: от улицата (ниско) към перона (високо), стреха 4,5 м над перона
    ry = lambda z: ry0 + (ry1 - ry0) * (z - rz0) / (rz1 - rz0)
    # улица: партер — стъкло с 3 входа, етаж — бели панели, ивица под покрива
    fas_ax(b, m, l, 'x', X0, X1, Z0, -1, 0, 1, 4.0, 'st', special={(0, 3): 'st_vhod', (0, 7): 'st_vhod', (0, 11): 'st_vhod'})
    fas_ax(b, m, l, 'x', X0, X1, Z0, -1, 4.0, 1, 4.0, 'pn')
    for mm in (m, l): wrect(mm, X0, X1, 8.0, ry(Z0), Z0, 'pn_stena', -1)
    # перон: партер — стъкло с изходите A1/A2, етаж — висока зала за чакане (до покрива)
    fas_ax(b, m, l, 'x', X0, X1, Z1, 1, 0, 1, 4.0, 'st', special={(0, 4): 'st_izhod', (0, 10): 'st_izhod'})
    for i in range(15): wrect(m, X0 + i * (X1 - X0) / 15, X0 + (i + 1) * (X1 - X0) / 15, 4.0, ry(Z1), Z1, 'st_visoko', 1)
    wrect(l, X0, X1, 4.0, ry(Z1), Z1, 'st_lod', 1)
    for x, sg in ((X0, -1), (X1, 1)):   # челата: 2 етажа панели + триъгълникът под наклона
        fas_ax(b, m, l, 'z', Z0, Z1, x, sg, 0, 2, 4.0, 'pn')
        for mm in (m, l): mm.planar([(x, 8.0, Z0), (x, 8.0, Z1), (x, ry(Z1), Z1), (x, ry(Z0), Z0)], 'pn_stena', (sg, 0, 0))
    # покривът (плоча 0,5 м): горе — бяла мембрана, отдолу — дървена стреха с лампи
    for mm, sg in ((m, 4), (l, 1)):
        for i in range(sg):
            a, c = X0 - 1.5 + i * (X1 - X0 + 3) / sg, X0 - 1.5 + (i + 1) * (X1 - X0 + 3) / sg
            mm.quad([(a, ry0, rz0), (c, ry0, rz0), (c, ry1, rz1), (a, ry1, rz1)], 'pokriv_bql', (0, 1, -0.13))
        mm.quad([(X0 - 1.5, ry1 - 0.5, rz1), (X1 + 1.5, ry1 - 0.5, rz1), (X1 + 1.5, ry0 - 0.5, rz0), (X0 - 1.5, ry0 - 0.5, rz0)], 'streha', (0, -1, 0.13))
        mm.quad([(X0 - 1.5, ry1 - 0.5, rz1), (X1 + 1.5, ry1 - 0.5, rz1), (X1 + 1.5, ry1, rz1), (X0 - 1.5, ry1, rz1)], 'parapet', (0, 0, 1))
        mm.quad([(X1 + 1.5, ry0 - 0.5, rz0), (X0 - 1.5, ry0 - 0.5, rz0), (X0 - 1.5, ry0, rz0), (X1 + 1.5, ry0, rz0)], 'parapet', (0, 0, -1))
        for x, sg_ in ((X0 - 1.5, -1), (X1 + 1.5, 1)): mm.planar([(x, ry0 - 0.5, rz0), (x, ry1 - 0.5, rz1), (x, ry1, rz1), (x, ry0, rz0)], 'parapet', (sg_, 0, 0))
    for x in (-18.0, -6.0, 6.0, 18.0): m.box(x - 0.2, x + 0.2, 0, ry(9.6) - 0.5, 9.4, 9.8, 'kolona', skip='nypy')   # колоните под стрехата
    for x, z in ((-12, -2.5), (0, 1.0), (12, -2.5)): hvac(b, m, x, ry(z) - 0.1, z)
    # табели: името — на покрива откъм улицата, английското — под стрехата към перона; изходите A1/A2
    sign(m, -10, 10, ry(Z0) - 0.2, ry(Z0) + 2.4, Z0 - 0.6, -1, 'logo_ime'); sign(l, -10, 10, ry(Z0) - 0.2, ry(Z0) + 2.4, Z0 - 0.6, -1, 'logo_ime')
    sign(m, -8, 8, 8.2, 9.8, Z1 + 3.4, 1, 'logo_ime_en'); sign(l, -8, 8, 8.2, 9.8, Z1 + 3.4, 1, 'logo_ime_en')
    for i, gx in ((1, X0 + 4.5 * 3.4667), (2, X0 + 10.5 * 3.4667)): m.box(gx - 1.2, gx + 1.2, 3.0, 3.8, Z1 + 0.06, Z1 + 0.16, 'metal_tamen', pz=f'n_gate{i}')
    # козирката откъм улицата (слизане от колите): плоча на колони, табелите „Заминаващи/Пристигащи“, настилката под нея (свети нощем)
    for mm in (m, l): mm.box(-22, 22, 4.6, 5.6, -10.5, Z0, 'pn_stena', py='pokriv_ploski', ny='streha', nz='parapet')
    for mm in (m, l): mm.box(-21.6, -0.4, 4.7, 5.5, -10.56, -10.5, 'metal_tamen', nz='n_zamin', skip='pz'); mm.box(0.4, 21.6, 4.7, 5.5, -10.56, -10.5, 'metal_tamen', nz='n_prist', skip='pz')
    for x in (-20, -10, 0, 10, 20): m.box(x - 0.18, x + 0.18, 0, 4.6, -10.1, -9.7, 'kolona', skip='nypy')
    for mm in (m, l): mm.planar([(-22, 0.03, -10.5), (22, 0.03, -10.5), (22, 0.03, Z0), (-22, 0.03, Z0)], 'trotoar', (0, 1, 0))
    # прожекторни мачти в двата края към перона; багажното крило на изток
    mast(b, m, l, -30.0, 9.6, 16.0, 'pz'); mast(b, m, l, 30.0, 9.6, 16.0, 'pz')
    for mm in (m, l): mm.box(X1, X1 + 6.0, 0, 4.4, -4.5, 4.5, 'pn_t0', skip='nynx', py='pokriv_ploski', pz='pn_stena', nz='pn_stena')
    return b.done(dict(rol='малък терминал (ниво 1–2): наклонен покрив, стъкло към перона', zamenya=['air/term-s'], ime='Летище „Ластовица“ (LST)',
                       orient='дългата ос — X, перонът (стъклото, изходите A1/A2) — към +Z, улицата (входовете, козирката) — към −Z; airport.js го завърта на 90° (sz.x > sz.z) → перонът към +X',
                       rakavi='няма (както term-s); ръкавите са процедурните кутии на airport.js'))

# ================================================================== 2. среден терминал (ниво 3): зала с вълнообразен покрив + две крила; перонът към +Z
def terminal_sreden():
    b = Mod('terminal_sreden', 12); m, l = b.m, b.l
    HX0, HX1, HZ0, HZ1 = -21.0, 21.0, -8.0, 9.0
    RA0, RA1 = -23.0, 23.0; yf = wave(13.4, 1.8, 1.5, 0.25)   # 1,5 вълни по X (в краищата — високо)
    for mm, n, sg in ((m, 18, 3), (l, 6, 1)): wave_roof(mm, 'x', RA0, RA1, -11.0, 11.0, yf, 0.7, n, 'pokriv_val', segs=sg)
    # залата: 2 етажа стъкло (улица — с 3 входа), отгоре — висока стъклена стена (диагрид) до покрива
    fas_ax(b, m, l, 'x', HX0, HX1, HZ0, -1, 0, 2, 4.0, 'st', special={(0, 2): 'st_vhod', (0, 6): 'st_vhod', (0, 9): 'st_vhod'})
    fas_ax(b, m, l, 'x', HX0, HX1, HZ1, 1, 0, 2, 4.0, 'st', special={(1, 3): 'st_izhod', (1, 8): 'st_izhod'})
    for z, sg in ((HZ0, -1), (HZ1, 1)): wave_wall(m, 'x', HX0, HX1, z, sg, 8.0, lambda t: yf(t) - 0.7, RA0, RA1, 12, 'st_visoko'); wave_wall(l, 'x', HX0, HX1, z, sg, 8.0, lambda t: yf(t) - 0.7, RA0, RA1, 4, 'st_lod')
    for x, sg in ((HX0, -1), (HX1, 1)):   # челата над крилата
        y_ = yf((x - RA0) / (RA1 - RA0)) - 0.7
        for mm in (m, l): mm.planar([(x, 9.0, HZ0), (x, 9.0, HZ1), (x, y_, HZ1), (x, y_, HZ0)], 'st_visoko', (sg, 0, 0))
    # крилата (2 етажа, плосък покрив): улица — панели, перон — стъкло с изходите A1…A4
    for wx0, wx1, gates in ((-49.0, HX0, (1, 2)), (HX1, 49.0, (3, 4))):
        WZ0, WZ1 = -6.0, 7.0
        fas_ax(b, m, l, 'x', wx0, wx1, WZ0, -1, 0, 2, 4.0, 'pn')
        fas_ax(b, m, l, 'x', wx0, wx1, WZ1, 1, 0, 2, 4.0, 'st', special={(0, 2): 'st_izhod', (0, 5): 'st_izhod'})
        for mm in (m, l):
            mm.box(wx0, wx1, 8.0, 9.0, WZ0, WZ1, 'parapet', skip='ny', py='pokriv_ploski', **({'nx': 'pn_stena'} if wx0 < 0 else {'px': 'pn_stena'}))
        xe, sg = (wx0, -1) if wx0 < 0 else (wx1, 1)
        fas_ax(b, m, l, 'z', WZ0, WZ1, xe, sg, 0, 2, 4.0, 'pn')
        bw = (wx1 - wx0) / round((wx1 - wx0) / 3.5)
        for k, gi in zip((2, 5), gates): gx = wx0 + (k + 0.5) * bw; m.box(gx - 1.2, gx + 1.2, 3.0, 3.8, WZ1 + 0.06, WZ1 + 0.16, 'metal_tamen', pz=f'n_gate{gi}')
        for k in range(3): hvac(b, m, wx0 + (wx1 - wx0) * (k + 0.5) / 3, 9.0, -1.0 + (k % 2) * 3)
        l.box(wx0 + 4, wx1 - 4, 9.0, 10.2, -2, 2, 'metal_svetal', skip='ny', py='hvac')
    # табели: името — пред залата откъм улицата (над козирката), английското — към перона; козирката с „Заминаващи/Пристигащи“
    sign(m, -12, 12, 8.6, 11.4, HZ0 - 0.3, -1, 'logo_ime'); sign(l, -12, 12, 8.6, 11.4, HZ0 - 0.3, -1, 'logo_ime')
    sign(m, -10, 10, 8.8, 10.8, HZ1 + 0.3, 1, 'logo_ime_en'); sign(l, -10, 10, 8.8, 10.8, HZ1 + 0.3, 1, 'logo_ime_en')
    for mm in (m, l): mm.box(-46, 46, 4.8, 6.0, -13.0, -6.0, 'pn_stena', py='pokriv_ploski', ny='streha', nz='parapet', px='parapet', nx='parapet')
    for mm in (m, l): mm.box(-44, -2, 4.9, 5.9, -13.06, -13.0, 'metal_tamen', nz='n_zamin', skip='pz'); mm.box(2, 44, 4.9, 5.9, -13.06, -13.0, 'metal_tamen', nz='n_prist', skip='pz')
    for x in range(-44, 45, 11): m.box(x - 0.2, x + 0.2, 0, 4.8, -12.6, -12.2, 'kolona', skip='nypy')
    for mm in (m, l): mm.planar([(-46, 0.03, -13.0), (46, 0.03, -13.0), (46, 0.03, -6.0), (-46, 0.03, -6.0)], 'trotoar', (0, 1, 0))
    for x in (-46.0, -16.0, 16.0, 46.0): mast(b, m, l, x, 12.6, 18.0, 'pz')
    return b.done(dict(rol='среден терминал (ниво 3): зала с вълнообразен покрив + 2 крила', zamenya=['air/term-m'], ime='Летище „Ластовица“ (LST)',
                       orient='дългата ос — X, перонът (стъклото, изходите A1…A4) — към +Z, улицата — към −Z; airport.js го завърта на 90° (sz.x > sz.z) → перонът към +X',
                       rakavi='няма (както term-m); ръкавите са процедурните кутии на airport.js'))

# ================================================================== 3. голям терминал (ниво 4+): дълга ос Z, вълнообразни покриви, 5 ръкава rakav_0…4 към −X (както term-l)
RK_Z = (-44.0, -22.0, 0.0, 22.0, 44.0)
def rakav(b, k, z, x_face):
    """Ръкав: ротондата (неподвижна, до сградата) + подвижната част rakav_k (тунел, глава, колона с колела); pivot — оста на ротондата."""
    m, l = b.m, b.l; xr = x_face - 2.4; yb, yt = 4.2, 7.0
    for mm in (m, l): mm.box(xr, x_face, yb, yt, z - 1.3, z + 1.3, 'rk_strana', nx='rk_strana', ny='rk_pod', py='metal_svetal', skip='px')   # неподвижната връзка
    m.cyl(xr, z, 3.6, 7.6, 1.7, 8, 'rk_rotonda', top='metal_svetal'); l.cyl(xr, z, 3.6, 7.6, 1.7, 4, 'rk_rotonda', top='metal_svetal')
    m.box(xr - 0.4, xr + 0.4, 0, 3.6, z - 0.4, z + 0.4, 'metal_tamen', skip='nypy'); l.box(xr - 0.4, xr + 0.4, 0, 3.6, z - 0.4, z + 0.4, 'metal_tamen', skip='nypy')
    R = b.part(f'rakav_{k}', (xr, 0.0, z)); xe = xr - 11.0
    for mm in (R.m, R.l):
        mm.box(xe + 1.4, xr - 1.2, yb, yt, z - 1.4, z + 1.4, 'rk_strana', ny='rk_pod', py='metal_svetal', skip='px')   # тунелът
        mm.box(xe, xe + 1.4, yb - 0.3, yt + 0.3, z - 1.7, z + 1.7, 'metal_svetal', nx='rk_glava', ny='rk_pod')   # главата (маншонът — към самолета)
    R.m.box(xe + 2.6, xe + 3.8, yb - 0.2, yb, z - 1.6, z + 1.6, 'metal_tamen')   # напречната греда на колоната
    for sz in (-1, 1):
        R.m.box(xe + 3.0, xe + 3.4, 0.9, yb - 0.2, z + sz * 1.3 - 0.2, z + sz * 1.3 + 0.2, 'metal_tamen', skip='nypy')
        R.m.box(xe + 2.9, xe + 3.5, 0.45, 0.9, z + sz * 1.3 - 0.25, z + sz * 1.3 + 0.25, 'metal_tamen', skip='nypy'); R.m.wheel(xe + 3.2, 0.45, z + sz * 1.3, 0.45, 0.35, 6, 'gumi', 'gumi')
    R.l.box(xe + 2.9, xe + 3.5, 0, yb, z - 1.5, z + 1.5, 'metal_tamen', skip='nypy')
    m.box(x_face - 0.1, x_face - 0.04, 7.3, 8.3, z - 1.4, z + 1.4, 'metal_tamen', nx=f'n_gate{k + 1}')   # изходът A1…A5 над вратата
def terminal_golyam():
    b = Mod('terminal_golyam', 13); m, l = b.m, b.l
    XA, XL, XLc = -5.0, 14.0, 8.0   # фасадата към перона (−X), към улицата: залата, крилата
    # главната зала (z ±24): голяма вълна по Z; две крила (z ±24…±56) — по-ниски вълни
    yfH = wave(17.0, 2.6, 1.0, 0.75)
    for mm, n, sg in ((m, 16, 2), (l, 6, 1)): wave_roof(mm, 'z', -26.0, 26.0, XA - 2.0, XL + 3.0, yfH, 0.8, n, 'pokriv_val', segs=sg)
    for z0, z1 in ((-56.0, -24.0), (24.0, 56.0)):
        yfW = wave(10.6, 0.9, 2.0, 0.0); ra0, ra1 = (z0 - 1.0, z1) if z0 < 0 else (z0, z1 + 1.0)   # покривът на крилото стига до залата и излиза 1 м навън
        for mm, n, sg in ((m, 12, 2), (l, 4, 1)): wave_roof(mm, 'z', ra0, ra1, XA - 1.5, XLc + 1.0, yfW, 0.6, n, 'pokriv_val', segs=sg)
        # крило: 2 етажа × 4,5 м; перон — стъкло (горе — изходите към ръкавите), улица — панели
        rz = [i for i, z in enumerate(RK_Z) if z0 < z < z1]
        bw = (z1 - z0) / round((z1 - z0) / 3.5)
        spec = {(1, int((RK_Z[i] - z0) / bw)): 'st_izhod' for i in rz}
        fas_ax(b, m, l, 'z', z0, z1, XA, -1, 0, 2, 4.5, 'st', special=spec)
        fas_ax(b, m, l, 'z', z0, z1, XLc, 1, 0, 2, 4.5, 'pn')
        for x, sg in ((XA, -1), (XLc, 1)):
            wave_wall(m, 'z', z0, z1, x, sg, 9.0, lambda t: yfW(t) - 0.6, ra0, ra1, 8, 'pn_stena' if sg > 0 else 'st_visoko'); wave_wall(l, 'z', z0, z1, x, sg, 9.0, lambda t: yfW(t) - 0.6, ra0, ra1, 4, 'pn_stena' if sg > 0 else 'st_lod')
        ze = z0 if z0 < 0 else z1; sg = -1 if z0 < 0 else 1
        fas_ax(b, m, l, 'x', XA, XLc, ze, sg, 0, 2, 4.5, 'pn')
        y_ = yfW(0.0 if z0 < 0 else 1.0) - 0.6
        for mm in (m, l): mm.planar([(XA, 9.0, ze), (XLc, 9.0, ze), (XLc, y_, ze), (XA, y_, ze)], 'pn_stena', (0, 0, sg))
        for k in range(3): zz = (z0 + z1) / 2 + (k - 1) * 9.0; hvac(b, m, 2.0 + (k % 2) * 2.5, yfW((zz - ra0) / (ra1 - ra0)) - 0.15, zz)
    # залата: 2 етажа стъкло (улица — 4 входа), горе — висока стъклена стена с диагрид до вълната; перонът — изход A3 горе
    bwH = 48.0 / round(48.0 / 3.5)
    fas_ax(b, m, l, 'z', -24.0, 24.0, XA, -1, 0, 2, 4.5, 'st', special={(1, int(24.0 / bwH)): 'st_izhod'})
    fas_ax(b, m, l, 'z', -24.0, 24.0, XL, 1, 0, 2, 4.5, 'st', special={(0, 2): 'st_vhod', (0, 5): 'st_vhod', (0, 8): 'st_vhod', (0, 11): 'st_vhod'})
    for x, sg in ((XA, -1), (XL, 1)): wave_wall(m, 'z', -24.0, 24.0, x, sg, 9.0, lambda t: yfH(t) - 0.8, -26.0, 26.0, 12, 'st_visoko'); wave_wall(l, 'z', -24.0, 24.0, x, sg, 9.0, lambda t: yfH(t) - 0.8, -26.0, 26.0, 4, 'st_lod')
    for z, sg in ((-24.0, -1), (24.0, 1)):   # челата на залата над крилата + частта към улицата (крилата са по-тесни)
        y_ = yfH((z + 26.0) / 52.0) - 0.8
        for mm in (m, l): mm.planar([(XA, 11.0, z), (XL, 11.0, z), (XL, y_, z), (XA, y_, z)], 'st_visoko', (0, 0, sg))
        fas_ax(b, m, l, 'x', XLc, XL, z, sg, 0, 2, 4.5, 'st')
        for mm in (m, l): mm.planar([(XLc, 9.0, z), (XL, 9.0, z), (XL, 11.0, z), (XLc, 11.0, z)], 'pn_stena', (0, 0, sg))
    # табели: името — пред залата към улицата, английското — към перона над вълната
    sign(m, -10, 10, 9.6, 12.4, XL + 0.3, 1, 'logo_ime', axis='z'); sign(l, -10, 10, 9.6, 12.4, XL + 0.3, 1, 'logo_ime', axis='z')
    sign(m, -8, 8, 9.6, 11.6, XA - 0.3, -1, 'logo_ime_en', axis='z'); sign(l, -8, 8, 9.6, 11.6, XA - 0.3, -1, 'logo_ime_en', axis='z')
    # козирките за колите пред крилата (улица) + настилката под тях (свети нощем)
    for z0, z1 in ((-54.0, -24.0), (24.0, 54.0)):
        for mm in (m, l): mm.box(XLc, XL + 2.0, 4.8, 6.0, z0, z1, 'pn_stena', py='pokriv_ploski', ny='streha', px='parapet')
        for mm in (m, l): mm.box(XL + 2.0, XL + 2.06, 4.9, 5.9, z0 + 1, z1 - 1, 'metal_tamen', px='n_zamin' if z0 < 0 else 'n_prist', skip='nx')
        for z in (z0 + 2, (z0 + z1) / 2, z1 - 2): m.box(XL + 1.4, XL + 1.8, 0, 4.8, z - 0.2, z + 0.2, 'kolona', skip='nypy')
        for mm in (m, l): mm.planar([(XLc, 0.03, z0), (XL + 2.0, 0.03, z0), (XL + 2.0, 0.03, z1), (XLc, 0.03, z1)], 'trotoar', (0, 1, 0))
    for mm in (m, l): mm.planar([(XL, 0.03, -24.0), (XL + 3.0, 0.03, -24.0), (XL + 3.0, 0.03, 24.0), (XL, 0.03, 24.0)], 'trotoar', (0, 1, 0))   # под стрехата на залата
    for k, z in enumerate(RK_Z): rakav(b, k, z, XA)
    for z in (-33.0, -11.0, 11.0, 33.0): mast(b, m, l, XA - 11.5, z, 20.0, 'nx')
    return b.done(dict(rol='голям терминал (ниво 4+): вълнообразни покриви, 5 ръкава', zamenya=['air/term-l'], ime='Летище „Ластовица“ (LST)',
                       orient='дългата ос — Z, перонът и ръкавите — към −X, улицата — към +X (както term-l: airport.js го завърта на π → ръкавите към +X)',
                       rakavi='rakav_0…4 при z = −44, −22, 0, 22, 44 (преди центрирането); pivot = оста на ротондата; rotation.y — завъртане към самолета, scale.x — удължаване (тунелът е по −X)'))

# ================================================================== 4. хангар: дъговиден покрив (ос Z), голяма плъзгаща се врата към +Z, отворът в средата (16,2 × 10,2 м — като в airport.js)
def hangar():
    b = Mod('hangar', 14); m, l = b.m, b.l
    W2, D2, YS, RISE = 18.0, 20.0, 6.0, 12.0   # ширина 36 (X), дълбочина 40 (Z), стените до 6 м, дъгата +12 м
    arch = lambda n: [(-W2 * math.cos(math.pi * i / n), YS + RISE * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for mm, n, zs in ((m, 12, 4), (l, 6, 1)):
        A = arch(n)
        for i in range(n):
            (x0, y0), (x1, y1) = A[i], A[i + 1]
            for j in range(zs):
                za, zb = -D2 + 2 * D2 * j / zs, -D2 + 2 * D2 * (j + 1) / zs
                mm.quad([(x0, y0, za), (x0, y0, zb), (x1, y1, zb), (x1, y1, za)], 'an_pokriv', (-(y1 - y0), x1 - x0, 0), 0, 1, i / n, (i + 1) / n)   # u — по Z (фалцовете вървят по дъгата), v — по дъгата (ивиците поликарбонат — успоредни на билото)
    A = arch(12)
    for zr in (-10.0, 0.0, 10.0):   # ребрата на дъгата (само LOD0)
        for i in range(12):
            (x0, y0), (x1, y1) = A[i], A[i + 1]; nx0, ny0 = x0 / W2 * 0.18, (y0 - YS) / RISE * 0.18; nx1, ny1 = x1 / W2 * 0.18, (y1 - YS) / RISE * 0.18
            m.beam((x0 + nx0, y0 + ny0, zr), (x1 + nx1, y1 + ny1, zr), 0.5, 0.3, 'metal_svetal', ends=False)
    for mm, zs in ((m, 5), (l, 1)):   # страничните стени (ламарина, лента прозорци горе)
        for x, sg in ((-W2, -1), (W2, 1)):
            for j in range(zs): wrectx(mm, -D2 + 2 * D2 * j / zs, -D2 + 2 * D2 * (j + 1) / zs, 0, YS, x, 'an_stena', sg)
    def gable(mm, z, sg, n, hole):   # челото: ивици под дъгата (от земята или от горния ръб на вратата)
        A = arch(n); xs = sorted(set([p[0] for p in A] + ([-15.0, 15.0] if hole else [])))
        ya = lambda x: YS + RISE * math.sqrt(max(0.0, 1 - (x / W2) ** 2))
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]; xm = (x0 + x1) / 2; yb = 13.0 if (hole and abs(xm) < 15.0) else 0.0
            pts = [(x0, yb, z), (x1, yb, z), (x1, ya(x1), z), (x0, ya(x0), z)]
            uv = lambda p: ((p[0] + W2) / (2 * W2), p[1] / (YS + RISE))
            U0, U1, V0, V1 = uvr('an_frontal')
            mm.face(pts, [(U0 + (U1 - U0) * uv(p)[0], V0 + (V1 - V0) * uv(p)[1]) for p in pts], (0, 0, sg))
    gable(m, D2 - 0.2, 1, 12, True); gable(l, D2 - 0.2, 1, 6, True); gable(m, -D2 + 0.2, -1, 12, False); gable(l, -D2 + 0.2, -1, 6, False)
    for mm in (m, l):   # вратата: крила отляво/отдясно + горната греда (UV — части от клетката „an_vrata“); отворът — вдлъбнат (вътре)
        z = D2 - 0.15; DW, DH, OW = 15.0, 13.0, 8.1
        mm.quad([(-DW, 0, z), (-OW, 0, z), (-OW, DH, z), (-DW, DH, z)], 'an_vrata', (0, 0, 1), 0, (DW - OW) / (2 * DW), 0, 1)
        mm.quad([(OW, 0, z), (DW, 0, z), (DW, DH, z), (OW, DH, z)], 'an_vrata', (0, 0, 1), (DW + OW) / (2 * DW), 1, 0, 1)
        mm.quad([(-OW, 10.2, z), (OW, 10.2, z), (OW, DH, z), (-OW, DH, z)], 'an_vrata', (0, 0, 1), (DW - OW) / (2 * DW), (DW + OW) / (2 * DW), 10.2 / DH, 1)
        mm.quad([(-OW, 0, D2 - 1.2), (OW, 0, D2 - 1.2), (OW, 10.2, D2 - 1.2), (-OW, 10.2, D2 - 1.2)], 'an_otvor', (0, 0, 1))
    for sx in (-1, 1): m.quad([(sx * 8.1, 0, D2 - 1.2), (sx * 8.1, 0, D2 - 0.15), (sx * 8.1, 10.2, D2 - 0.15), (sx * 8.1, 10.2, D2 - 1.2)], 'metal_tamen', (-sx, 0, 0))
    m.quad([(-8.1, 10.2, D2 - 1.2), (8.1, 10.2, D2 - 1.2), (8.1, 10.2, D2 - 0.15), (-8.1, 10.2, D2 - 0.15)], 'metal_tamen', (0, -1, 0))
    m.planar([(-8.1, 0.02, D2 - 1.2), (8.1, 0.02, D2 - 1.2), (8.1, 0.02, D2 - 0.15), (-8.1, 0.02, D2 - 0.15)], 'beton', (0, 1, 0))
    for mm in (m, l): mm.box(-15.3, 15.3, 0, 0.3, D2 - 0.4, D2 - 0.1, 'zhalto_cherno', skip='ny')   # релсата на крилата
    sign(m, -8.0, 8.0, 13.4, 16.2, D2 - 0.2, 1, 'n_angar'); sign(l, -8.0, 8.0, 13.4, 16.2, D2 - 0.2, 1, 'n_angar')
    sign(m, -2.0, 2.0, 13.6, 17.6, -D2 + 0.2, -1, 'logo_kv')
    for sx in (-1, 1): m.box(sx * 12.0 - 0.9, sx * 12.0 + 0.9, 13.6, 14.4, D2 - 0.6, D2 - 0.2, 'metal_tamen', pz='prozh', skip='nz')   # прожекторите над вратата (към перона)
    b.avia_light(0, YS + RISE, D2 - 0.6, r=0.3); b.avia_light(0, YS + RISE, -D2 + 0.6, r=0.3)
    return b.done(dict(rol='хангар: дъговиден покрив, голяма плъзгаща се врата', zamenya=['air/hangar2'], ime='„Ластовица Техник“ — хангар 2',
                       orient='вратата — към +Z, дълбочината (40 м) по Z е по-голяма от ширината (36 м) по X — както hangar2: airport.js взема Lh/max(x, z) и го завърта на π/2 (вратата към +X); центърът на габарита — в (0, 0, 0)',
                       vrata='отворът в средата 16,2 × 10,2 м (точно колкото ролетната врата и светлината от airport.js при Lh = 40), вдлъбнат 1,05 м; крилата — до 30 × 13 м'))

# ================================================================== 5. контролна кула (ниво 1–4, ~32 м): стъбло, техн. етаж, стъклена кабина (зелено-бяло нощем), avia
def kula_obshto(b, m, l, y0, ys, r0, r1, yt, rt, yc, rc0, rc1, top, n, wrap_st=1.0):
    for mm, nn in ((m, n), (l, max(4, n // 2))): mm.frustum(0, 0, y0, ys, r0, r1, nn, 'kl_stablo', wrap=wrap_st)
    for mm, nn in ((m, n), (l, max(4, n // 2))):
        mm.frustum(0, 0, ys, ys + 0.6, r1, rt, nn, 'kl_tehnika'); mm.cyl(0, 0, ys + 0.6, yt, rt, nn, 'kl_tehnika')
        mm.cyl(0, 0, yt, yt + 0.4, rc1 + 0.8, nn, 'beton_tamen', top='kl_pokriv')   # балконът
        mm.frustum(0, 0, yt + 0.4, yc, rc0, rc1, nn, 'kl_kabina', wrap=nn / 3)   # кабината (по-широка горе)
        mm.cyl(0, 0, yc, yc + 0.6, rc1 + 0.6, nn, 'metal_svetal', top='kl_pokriv')   # покривът
    for mm, nn in ((m, n),): mm.cyl(0, 0, yt + 0.4, yt + 1.4, rc1 + 0.7, nn, 'ograda')
    m.planar([(rt * math.cos(2 * math.pi * k / n), ys + 0.6, rt * math.sin(2 * math.pi * k / n)) for k in range(n)][::-1], 'beton_tamen', (0, -1, 0))
def kula():
    b = Mod('kula', 15); m, l = b.m, b.l
    for mm in (m, l): mm.box(-5.0, 5.0, 0, 4.4, -5.0, 5.0, 'pn_t0', skip='ny', py='pokriv_ploski', pz='st_vhod')   # долната сграда (вход)
    m.box(-4.0, 4.0, 4.4, 5.0, -4.0, 4.0, 'parapet', skip='ny', py='pokriv_ploski')
    kula_obshto(b, m, l, 4.4, 23.6, 2.5, 2.3, 26.0, 3.6, 29.6, 3.5, 4.2, 30.2, 8)
    for mm in (m,): mm.cyl(0, 0, 30.2, 31.0, 1.0, 8, 'radom', top='radom')
    m.box(-0.08, 0.08, 31.0, 34.0, -0.08, 0.08, 'metal_svetal', skip='ny')   # антената (зеленият маяк на airport.js е над нея)
    for sg in (-1, 1): sign(m, -1.3, 1.3, 17.0, 19.6, sg * 2.42, sg, 'logo_kv')
    b.avia_light(0, 34.0, 0, r=0.25)
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; b.avia_light(4.4 * math.cos(a), 30.2, 4.4 * math.sin(a), r=0.22)
    return b.done(dict(rol='контролна кула (ниво 1–4)', zamenya=['air/tower'], ime='Кула „Ластовица“',
                       orient='симетрична; входът на долната сграда — към +Z; airport.js я мащабира по височина (27 + 2n м) и центрира габарита',
                       kabina='стъклената кабина — y 26,4–29,6 (≈ 0,87 от височината 34 м; спрайтът на airport.js е на 0,9H); нощем — зелено-бяло, винаги'))

# ================================================================== 6. голяма контролна кула (от ниво 5, ~60 м): двуетажна основа + стъбло + кабина; плосък връх за радара на airport.js
def kula_atc():
    b = Mod('kula_atc', 16); m, l = b.m, b.l
    BX, BZ = 15.0, 11.0
    fas_ax(b, m, l, 'x', -BX, BX, BZ, 1, 0, 2, 4.2, 'st', special={(0, 4): 'st_vhod'})
    fas_ax(b, m, l, 'x', -BX, BX, -BZ, -1, 0, 2, 4.2, 'pn')
    for x, sg in ((-BX, -1), (BX, 1)): fas_ax(b, m, l, 'z', -BZ, BZ, x, sg, 0, 2, 4.2, 'pn')
    for mm in (m, l): mm.box(-BX, BX, 8.4, 9.2, -BZ, BZ, 'parapet', skip='ny', py='pokriv_ploski')
    for x, z in ((-9, -6), (9, -6), (-9, 5)): hvac(b, m, x, 9.2, z)
    sign(m, -9, 9, 9.2, 11.2, BZ - 0.4, 1, 'n_kula'); sign(l, -9, 9, 9.2, 11.2, BZ - 0.4, 1, 'n_kula')
    kula_obshto(b, m, l, 9.2, 43.0, 3.4, 3.2, 46.2, 5.4, 51.4, 5.0, 5.9, 52.0, 10)
    for mm, nn in ((m, 10), (l, 5)):   # горната техническа надстройка и плочата за радара (airport.js слага радар и маяк на y = H + 0,6)
        mm.cyl(0, 0, 52.0, 57.6, 2.4, nn, 'kl_tehnika'); mm.cyl(0, 0, 57.6, 58.2, 3.0, nn, 'metal_svetal', top='kl_pokriv')
    for sg in (-1, 1): sign(m, -1.8, 1.8, 34.0, 37.6, sg * 3.32, sg, 'logo_kv')
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; b.avia_light(6.0 * math.cos(a), 52.0, 6.0 * math.sin(a), r=0.25)
    for k in range(2): b.avia_light((-1) ** k * 2.6, 58.2, 0, r=0.25)
    return b.done(dict(rol='голяма контролна кула (от ниво 5)', zamenya=['air/atc5'], ime='Кула „Ластовица“ — ръководство на полетите',
                       orient='основата 30 × 22 м, входът към +Z; airport.js я мащабира до H = 60 м и центрира габарита; върхът е плосък (радарът и червеният маяк са от airport.js)',
                       kabina='стъклената кабина — y 46,6–51,4 (≈ 0,8 от височината; спрайтът на airport.js е на 0,8H); нощем — зелено-бяло, винаги'))

MODELI = {f.__name__: f for f in (terminal_mal, terminal_sreden, terminal_golyam, hangar, kula, kula_atc)}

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
    mat = bpy.data.materials.new('nash_letishte')
    meta = MODELI[j](); s = CUR; name = meta['name']; tr = []
    for lod, suf in ((0, ''), (1, '_lod1')):
        objs = s.build(lod, mat); tr.append(tris(objs)); export(objs, os.path.join(OUT, name + suf + '.glb')); clear()
    meta.update(tris=tr[0], lod1=tr[1]); info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'letishte.json')), 'w'), ensure_ascii=False, indent=1)
