# НАШИТЕ СЪВРЕМЕННИ КЪЩИ за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md): параметричен генератор с тип + сийд.
# Нов модул (не копие): идеята за параметри+сийд е от Клетва (nasha_kashta.py), но стилът е съвременен източноевропейски —
# мазилка, цокъл, керемиден (четирискатен/двускатен) или плосък покрив, PVC прозорци (бели/графит, щори), балкон със стъклен/метален парапет,
# гараж със секционна врата, комин, улуци и водосточни тръби, двор с трева, пътека, павета и ограда (по желание).
# Детайлите са в атласа (nash_atlas_kashti.py, 1024²) — геометрията е проста (градска сграда, гледа се отвисоко: 500–3 000 △ LOD0, 150–800 △ LOD1).
# Един материал „nash_kashti“ (атлас + нощна карта): прозорците са отделни клетки в атласа; нощем светят пикселите от нощната карта.
# Мерки в метри; координатите се пишат като в three (Y нагоре, входът към +Z); износ export_yup → в Blender входът е към −Y.
# Опорната точка — долу в средата на парцела (основата), (0,0,0).
#
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh 3 drugi_imperia_kashti -- blender -b --factory-startup --python nashi_kashti.py -- \
#       --atlas out/kashti/atlas_kashti.json --out out/kashti --jobs edin_etazh:1,dva_etazha:2,dva_tavan_garaj:3 [--bez-dvor] [--ograda 0|1] [--render out/kashti/render]
#   2.12 — 30 къщи в три стила (kashta_<стил>_<NN>; iztochnoevr 01–03 = пилотните):
#       … --jobs iztochnoevr:1-10,amerikanski:1-10,sredizemnomorski:1-10 --json kashti.json [--render out/kashti/render30 --views 34_den,34_nosht]
# Типове: edin_etazh (едноетажна с веранда), dva_etazha (двуетажна с балкон), dva_tavan_garaj (двуетажна + таванско помещение с покривни прозорци + гараж).
# Сийдът дава: размери, цвят на мазилката/цокъла/покрива/улуците, вид покрив (и наклон), рамките на прозорците (бели/графит), кои прозорци светят нощем,
#   разположението на прозорците, страната на гаража/алеята, балкона (вид парапет), облицовката (дърво/камък), козирката, комина, оградата, храстите.
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV and ARGV.index(k) + 1 < len(ARGV) else d
HERE = os.path.dirname(os.path.abspath(__file__))
AJ = arg('--atlas', os.path.join(HERE, 'out/kashti/atlas_kashti.json')); A = json.load(open(AJ))
OUT = arg('--out', os.path.join(HERE, 'out/kashti')); os.makedirs(OUT, exist_ok=True)
STILOVE = ('iztochnoevr', 'amerikanski', 'sredizemnomorski')
JOBS = []   # 'tip:сийд' (пилотът: edin_etazh:1) или 'стил:NN' / 'стил:1-10' (2.12: kashta_<стил>_<NN>)
for j in arg('--jobs', 'edin_etazh:1,dva_etazha:2,dva_tavan_garaj:3').split(','):
    k, n = j.split(':'); a_, b_ = (n.split('-') + [n])[:2]
    JOBS += [(k, x) for x in range(int(a_), int(b_) + 1)] if k in STILOVE else [(k, int(n))]
VIEWS = arg('--views', '34_den,profil_den,gore_den,34_nosht,profil_nosht,gore_nosht').split(',')
DVOR = '--bez-dvor' not in ARGV; OGR = arg('--ograda'); REND = arg('--render')
SZ = A['size']; R = A['rects']

# ================================================================== мрежа с UV в атласа
def uvr(cell, u0=0, u1=1, v0=0, v1=1):   # част от клетката → UV (v нагоре)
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
    def face(s, pts, uvs, out):   # out — посоката навън (three): лицето се обръща само, ако трябва → нормалите винаги навън
        if newell(pts).dot(Vector(out)) < 0: pts, uvs = pts[::-1], uvs[::-1]
        f = s.bm.faces.new([s.bm.verts.new(T(p)) for p in pts])
        for lp, uv in zip(f.loops, uvs): lp[s.uv].uv = uv
    def quad(s, pts, cell, out, u0=0, u1=1, v0=0, v1=1):   # pts: долу-ляво, долу-дясно, горе-дясно, горе-ляво (гледано отвън)
        U0, U1, V0, V1 = uvr(cell, u0, u1, v0, v1); s.face(pts, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], out)
    def tri(s, pts, cell, out, uvf):   # uvf — дробни (u, v) в клетката за всяка точка
        x, y, w, h = R[cell]; s.face(pts, [((x + 0.5 + (w - 1) * u) / SZ, 1 - (y + h - 0.5 - (h - 1) * v) / SZ) for u, v in uvf], out)
    def box(s, x0, x1, y0, y1, z0, z1, cell, ref=None, skip='', **ov):
        # кутия; ov: pz/nz/px/nx/py/ny = друга клетка за страната; skip — кои страни да няма ('ny' по подразбиране не се пропуска)
        # ref (м) — колко метра покрива клетката (малките части взимат част от нея → еднаква плътност на текселите)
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
    def cyl(s, x, z, y0, y1, r, n, cell):   # отвесна тръба (без капаци)
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p0, p1 = (x + r * math.cos(a0), z + r * math.sin(a0)), (x + r * math.cos(a1), z + r * math.sin(a1))
            s.quad([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], cell, (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)), k / n, (k + 1) / n)
    def obj(s, name, mat):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# ================================================================== стена: точка по страна на обем (гледано отвън: a расте надясно)
class Vol:
    def __init__(s, x0, x1, z0, z1, y0, y1): s.x0, s.x1, s.z0, s.z1, s.y0, s.y1 = x0, x1, z0, z1, y0, y1
    def L(s, side): return (s.x1 - s.x0) if side in ('+z', '-z') else (s.z1 - s.z0)
    def P(s, side, a, y, off=0.0):   # a — от левия край на стената (гледано отвън)
        if side == '+z': return (s.x0 + a, y, s.z1 + off)
        if side == '-z': return (s.x1 - a, y, s.z0 - off)
        if side == '+x': return (s.x1 + off, y, s.z1 - a)
        return (s.x0 - off, y, s.z0 + a)
    def N(s, side): return {'+z': (0, 0, 1), '-z': (0, 0, -1), '+x': (1, 0, 0), '-x': (-1, 0, 0)}[side]
    def rect(s, m, side, a0, a1, y0, y1, cell, off, u=(0, 1), v=(0, 1)):
        m.quad([s.P(side, a0, y0, off), s.P(side, a1, y0, off), s.P(side, a1, y1, off), s.P(side, a0, y1, off)], cell, s.N(side), u[0], u[1], v[0], v[1])
    def slab(s, m, side, a0, a1, y0, y1, d0, d1, cell, **ov):   # кутия, долепена до стената: d0..d1 навън
        ps = [s.P(side, a, 0, d) for a in (a0, a1) for d in (d0, d1)]; xs = [p[0] for p in ps]; zs = [p[2] for p in ps]
        m.box(min(xs), max(xs), y0, y1, min(zs), max(zs), cell, **ov)

FLOOR0 = 0.45; FH = 3.0   # подът на партера (цокълът) и височината на етажа

def okno(m, l, v, side, a, y0, kind, fr, rng, lod=False):
    # отвор на стената: kind = okno | shirok | bvrata | malko | vrata; fr — рамката b/g; a — центърът по стената
    W_, H_, cells = {'okno': (1.2, 1.4, [f'okno_{fr}{k}' for k in range(6)]), 'shirok': (2.1, 1.4, [f'shirok_{fr}{k}' for k in range(4)]),
                     'bvrata': (0.9, 2.25, [f'bvrata_{fr}{k}' for k in range(3)]), 'malko': (0.6, 0.6, [f'malko_{fr}{k}' for k in range(2)])}.get(kind, (1.0, 2.2, None))
    c = rng.choice(cells) if cells else kind
    v.rect(m, side, a - W_ / 2, a + W_ / 2, y0, y0 + H_, c, 0.03)
    if lod: v.rect(l, side, a - W_ / 2, a + W_ / 2, y0, y0 + H_, c, 0.02)
    if kind in ('okno', 'shirok', 'malko'):   # подпрозоречната плоча (ламарина) — сянка отвисоко
        v.slab(m, side, a - W_ / 2 - 0.06, a + W_ / 2 + 0.06, y0 - 0.05, y0 + 0.01, 0.0, 0.14, 'lam_2', skip='ny')
    return W_

def layout(L_, n_min=1, gap=2.6, edge=0.9):   # центровете на отворите по стена с дължина L_
    n = max(n_min, int((L_ - 2 * edge) // gap) + 1); return [edge + (L_ - 2 * edge) * (i + 0.5) / n for i in range(n)] if n > 0 else []

# ================================================================== покриви
def roof_hip(m, l, v, ye, pitch, o, cell, gut, gable=False, soffit='strehi', ridge_x=True):
    # четирискатен (или двускатен при gable=True) покрив върху обема v; o — стряхата; gut — клетката на улуците
    X0, X1, Z0, Z1 = v.x0 - o, v.x1 + o, v.z0 - o, v.z1 + o
    sw = lambda p: p if ridge_x else (p[2], p[1], p[0])   # въртим, ако билото е по Z
    if not ridge_x: X0, X1, Z0, Z1 = Z0, Z1, X0, X1
    hd = (Z1 - Z0) / 2; zc = (Z0 + Z1) / 2; t = math.tan(math.radians(pitch)); yr = ye + hd * t
    xa, xb = (X0 + hd, X1 - hd) if not gable else (X0, X1)
    if xa > xb: xa = xb = (X0 + X1) / 2
    th = 0.22   # дебелината на покрива (челото)
    sp = (X1 - X0)
    for mm in ((m, l) if l else (m,)):
        for sgn in (1, -1):   # предният и задният скат
            ze = zc + sgn * hd; pts = [sw((X0, ye, ze)), sw((X1, ye, ze)), sw((xb, yr, zc)), sw((xa, yr, zc))]
            out = sw((0, math.cos(math.radians(pitch)), sgn * math.sin(math.radians(pitch))))
            uvf = [(0, 0), (1, 0), ((xb - X0) / sp, 1), ((xa - X0) / sp, 1)]
            if abs(xa - xb) < 1e-6: mm.tri([pts[0], pts[1], pts[2]], cell, out, uvf[:3])
            else: mm.tri(pts, cell, out, uvf)
        if not gable:
            for sgn in (1, -1):   # страничните триъгълници
                xe = X0 if sgn < 0 else X1; xr = xa if sgn < 0 else xb
                mm.tri([sw((xe, ye, Z0)), sw((xe, ye, Z1)), sw((xr, yr, zc))], cell, sw((sgn * math.cos(math.radians(pitch)), math.sin(math.radians(pitch)), 0)), [(0, 0), (1, 0), (0.5, 1)])
    if gable:   # фронтоните (мазилка) в равнината на стените + челата на ската
        return dict(yr=yr, zc=zc, hd=hd, X0=X0, X1=X1, ridge_x=ridge_x, sw=sw)
    # стряхата отдолу и челото
    m.quad([sw((X0, ye, Z1)), sw((X1, ye, Z1)), sw((X1, ye, Z0)), sw((X0, ye, Z0))], soffit, (0, -1, 0))
    for (a, b, out) in (((X0, Z1), (X1, Z1), (0, 0, 1)), ((X1, Z0), (X0, Z0), (0, 0, -1)), ((X1, Z1), (X1, Z0), (1, 0, 0)), ((X0, Z0), (X0, Z1), (-1, 0, 0))):
        m.quad([sw((a[0], ye - th, a[1])), sw((b[0], ye - th, b[1])), sw((b[0], ye, b[1])), sw((a[0], ye, a[1]))], gut, sw(out))
    # улуците (кутии под ръба) — по четирите страни
    g = 0.12
    for (x0, x1, z0, z1) in ((X0, X1, Z1, Z1 + g), (X0, X1, Z0 - g, Z0), (X1, X1 + g, Z0 - g, Z1 + g), (X0 - g, X0, Z0 - g, Z1 + g)):
        a, b = sw((x0, 0, z0)), sw((x1, 0, z1)); m.box(min(a[0], b[0]), max(a[0], b[0]), ye - th - 0.04, ye - 0.06, min(a[2], b[2]), max(a[2], b[2]), gut, skip='')
    return dict(yr=yr, zc=zc, hd=hd, X0=X0, X1=X1, ridge_x=ridge_x, sw=sw)

def roof_gable(m, l, v, ye, pitch, o, cell, gut, wall, rng, attic=None, fr='b', soffit='strehi'):
    # двускатен: билото по X, фронтоните на ±X (мазилка); attic — прозорци на фронтоните + покривни прозорци
    R_ = roof_hip(m, l, v, ye, pitch, o, cell, gut, gable=True, ridge_x=True)
    yr, zc, hd = R_['yr'], R_['zc'], R_['hd']; X0, X1 = R_['X0'], R_['X1']; Z0, Z1 = zc - hd, zc + hd
    t = math.tan(math.radians(pitch)); th = 0.2
    for mm in ((m, l) if l else (m,)):
        for sgn, xw in ((1, v.x1), (-1, v.x0)):   # фронтонът (триъгълникът на стената)
            yu = max(ye, ye + o * t - th); yt = yr - th; fh = (yt - ye) / 4.0   # петоъгълник до долната страна на ската
            mm.tri([(xw, ye, v.z0), (xw, ye, v.z1), (xw, yu, v.z1), (xw, yt, zc), (xw, yu, v.z0)], wall, (sgn, 0, 0), [(0, 0), (1, 0), (1, (yu - ye) / 4.0), (0.5, min(1, fh)), (0, (yu - ye) / 4.0)])
    for sgn in (1, -1):   # отдолу на ската (стряхата) + челата по фронтоните
        ze = zc + sgn * hd
        m.quad([(X0, ye - th, ze), (X1, ye - th, ze), (X1, yr - th, zc), (X0, yr - th, zc)], soffit, (0, -1, -sgn * 0.3))
        for xe, sx in ((X0, -1), (X1, 1)):
            m.quad([(xe, ye - th, ze), (xe, yr - th, zc), (xe, yr, zc), (xe, ye, ze)], gut, (sx, 0, 0))
        m.quad([(X0, ye - th, ze), (X1, ye - th, ze), (X1, ye, ze), (X0, ye, ze)], gut, (0, 0, sgn))
        z0_, z1_ = (Z1, Z1 + 0.12) if sgn > 0 else (Z0 - 0.12, Z0)
        m.box(X0, X1, ye - th - 0.04, ye - 0.06, z0_, z1_, gut)   # улукът
        zw = v.z1 if sgn > 0 else v.z0; m.quad([(X0, ye - th, ze), (X1, ye - th, ze), (X1, ye - th, zw), (X0, ye - th, zw)], soffit, (0, -1, 0))   # затворена стряха
    if attic:   # таванът: прозорци на фронтоните + покривни прозорци (светят нощем)
        for side in ('+x', '-x'):
            a = (v.z1 - v.z0) / 2; okno(m, l, v, side, a, ye + 0.3, 'okno', fr, rng, lod=True)
        for sgn in (1, -1):
            for xc in attic:
                d0, d1 = 1.2, 2.4   # по ската от стряхата нагоре (м по хоризонтала)
                pts = []
                for (xx, dd) in ((xc - 0.4, d0), (xc + 0.4, d0), (xc + 0.4, d1), (xc - 0.4, d1)):
                    zz = zc + sgn * (hd - dd); yy = ye + dd * t + 0.04; pts.append((xx, yy, zz))
                if sgn < 0: pts = [pts[1], pts[0], pts[3], pts[2]]
                vel = rng.choice(['velux_0', 'velux_1', 'velux_2'])
                for mm in ((m, l) if l else (m,)): mm.quad(pts, vel, (0, math.cos(math.radians(pitch)), sgn * math.sin(math.radians(pitch))))
    return R_

def roof_flat(m, l, v, gut, wall, par=0.5):   # плосък покрив с атика (борд) и ламаринена шапка
    y = v.y1; t = 0.25
    for mm in ((m, l) if l else (m,)):
        mm.quad([(v.x0 + t, y + 0.05, v.z1 - t), (v.x1 - t, y + 0.05, v.z1 - t), (v.x1 - t, y + 0.05, v.z0 + t), (v.x0 + t, y + 0.05, v.z0 + t)], 'plosak', (0, 1, 0))
    for (x0, x1, z0, z1) in ((v.x0, v.x1, v.z1 - t, v.z1), (v.x0, v.x1, v.z0, v.z0 + t), (v.x0, v.x0 + t, v.z0 + t, v.z1 - t), (v.x1 - t, v.x1, v.z0 + t, v.z1 - t)):
        m.box(x0, x1, y, y + par, z0, z1, wall, py=gut, skip='ny')
        if l: l.box(x0, x1, y, y + par, z0, z1, wall, py=gut, skip='ny')

def komin(m, l, x, z, y0, y1, cell):
    m.box(x - 0.3, x + 0.3, y0, y1, z - 0.3, z + 0.3, cell, ref=1.0, skip='ny'); m.box(x - 0.38, x + 0.38, y1, y1 + 0.1, z - 0.38, z + 0.38, 'lam_1', skip='')
    if l: l.box(x - 0.3, x + 0.3, y0, y1 + 0.1, z - 0.3, z + 0.3, cell, ref=1.0, skip='ny')

# ================================================================== къщата
def kashta(tip, seed):
    rng = random.Random(seed * 7919 + {'edin_etazh': 1, 'dva_etazha': 2, 'dva_tavan_garaj': 3, 'selo': 4}[tip]); selo = tip == 'selo'   # selo — стара селска къща (2.12)
    m, l = M(), M()
    maz = rng.choice([0, 0, 1, 1, 2, 3, 4, 5]); wall = f'maz_{maz}'; cok = f'cokal_{rng.randrange(3)}'
    ker = f'ker_{rng.choice([0, 0, 1, 2, 2, 3])}'; gut = f'lam_{rng.choice([0, 1, 1, 2])}'; fr = rng.choice(['b', 'b', 'g'])
    vr = f'vrata_{rng.randrange(3)}'; obl = rng.choice([None, 'obl_drvo', 'obl_kamak'])
    if selo: wall = f'maz_{rng.choice([0, 0, 2, 3, 1])}'; ker = rng.choice(['ker_0', 'ker_3', 'ker_1']); obl = None; vr = 'vrata_0'; fr = 'b'
    floors = 1 if tip in ('edin_etazh', 'selo') else 2; garaj = tip == 'dva_tavan_garaj' or (tip == 'dva_etazha' and rng.random() < 0.3)
    if selo: W, D, LW, LD = rng.uniform(8.0, 9.2), rng.uniform(6.6, 7.4), 13.0, 13.0
    elif tip == 'edin_etazh': W, D, LW, LD = rng.uniform(9.0, 10.5), rng.uniform(7.6, 8.6), 13.0, 13.0
    elif tip == 'dva_etazha': W, D, LW, LD = rng.uniform(8.4, 9.8), rng.uniform(7.8, 8.8), 13.0, 13.5
    else: W, D, LW, LD = rng.uniform(8.0, 8.8), rng.uniform(8.2, 9.0), 14.0, 14.0
    W, D = round(W * 5) / 5, round(D * 5) / 5
    GW = 3.6 if garaj else 0.0; gside = rng.choice([-1, 1])   # гаражът — отляво/отдясно (гледано отпред: −1 = −X)
    if garaj and tip == 'dva_etazha': W = min(W, LW - GW - 1.4)
    tot = W + GW; hx0 = -tot / 2 + (GW if gside < 0 else 0); hz0 = -LD / 2 + 1.6
    ye = FLOOR0 + floors * FH + (0.25 if tip != 'dva_tavan_garaj' else 0.45)
    flat = tip == 'dva_etazha' and rng.random() < 0.35
    v = Vol(hx0, hx0 + W, hz0, hz0 + D, 0.0, ye + (0.0 if not flat else 0.1))
    # --- стените (без дъно и без таван — покривът ги затваря) + цокълът + поясът между етажите
    m.box(v.x0, v.x1, 0, v.y1, v.z0, v.z1, wall, skip='nypy'); l.box(v.x0, v.x1, 0, v.y1, v.z0, v.z1, wall, skip='nypy')
    m.box(v.x0 - 0.04, v.x1 + 0.04, 0, FLOOR0, v.z0 - 0.04, v.z1 + 0.04, cok, ref=3.0, skip='ny')
    if floors == 2 and rng.random() < 0.6: m.box(v.x0 - 0.05, v.x1 + 0.05, FLOOR0 + FH - 0.12, FLOOR0 + FH + 0.08, v.z0 - 0.05, v.z1 + 0.05, 'lam_2' if not flat else 'maz_6', ref=2.0, skip='ny')
    if obl:   # облицовка: част от фасадата отпред (дърво или камък) — до половината ширина, на целия партер/двата етажа
        a0 = 0.0 if rng.random() < 0.5 else W * 0.55; a1 = a0 + W * 0.45; yt = FLOOR0 + FH * (floors if flat else 1)
        v.slab(m, '+z', a0, a1, FLOOR0, yt, 0.0, 0.05, obl, ref=3.0, skip='nypy' if yt < v.y1 - 0.1 else 'ny')
    # --- входът: врата, козирка/веранда, стъпала, лампа, номер
    door_a = (W * rng.uniform(0.18, 0.3)) if (garaj and gside < 0) or (not garaj and rng.random() < 0.5) else W * rng.uniform(0.7, 0.82)
    if garaj and gside > 0: door_a = W * rng.uniform(0.7, 0.8)
    if garaj and gside < 0: door_a = W * rng.uniform(0.2, 0.3)
    v.rect(m, '+z', door_a - 0.5, door_a + 0.5, FLOOR0, FLOOR0 + 2.2, vr, 0.03); v.rect(l, '+z', door_a - 0.5, door_a + 0.5, FLOOR0, FLOOR0 + 2.2, vr, 0.02)
    v.slab(m, '+z', door_a - 0.62, door_a + 0.62, FLOOR0 + 2.2, FLOOR0 + 2.28, 0.0, 0.06, 'lam_2', skip='ny')   # горната рамка
    if tip != 'edin_etazh': v.slab(m, '+z', door_a - 0.8, door_a + 0.8, 0.0, FLOOR0 - 0.15, 0.0, 1.1, 'beton', ref=2.0, skip='ny'); v.slab(m, '+z', door_a - 0.8, door_a + 0.8, 0.0, FLOOR0, 0.0, 0.6, 'beton', ref=2.0, skip='ny')   # стъпалата (при верандата — плочата ѝ)
    v.rect(m, '+z', door_a + 0.7, door_a + 0.82, FLOOR0 + 1.8, FLOOR0 + 2.0, 'lampa', 0.05)
    v.rect(m, '+z', door_a - 0.9, door_a - 0.66, FLOOR0 + 1.7, FLOOR0 + 1.88, f'nomer_{seed % 3}', 0.04)
    veranda = tip == 'edin_etazh'
    if veranda:   # покрита тераса пред входа: плоча, два стълба, плосък навес (ламарина отгоре)
        va0 = max(0.3, door_a - rng.uniform(1.6, 2.4)); va1 = min(W - 0.3, va0 + rng.uniform(3.6, 4.6)); dep = rng.uniform(1.8, 2.3)
        v.slab(m, '+z', va0, va1, 0.0, FLOOR0, 0.0, dep, 'plochki', ref=2.0, skip='ny', pz=cok, px=cok, nx=cok, nz=cok)
        v.slab(m, '+z', va0 - 0.1, va1 + 0.1, FLOOR0 + 2.6, FLOOR0 + 2.78, 0.0, dep + 0.15, 'strehi', py=gut, ny='strehi_drvo', ref=None)
        v.slab(l, '+z', va0, va1, FLOOR0 + 2.6, FLOOR0 + 2.78, 0.0, dep + 0.15, 'strehi', py=gut, skip='ny')
        for aa in (va0 + 0.15, va1 - 0.15):
            p = v.P('+z', aa, 0, dep - 0.15); m.box(p[0] - 0.09, p[0] + 0.09, FLOOR0, FLOOR0 + 2.6, p[2] - 0.09, p[2] + 0.09, 'lam_1', skip='nypy')
    else:   # козирка над входа
        v.slab(m, '+z', door_a - 0.9, door_a + 0.9, FLOOR0 + 2.45, FLOOR0 + 2.57, 0.0, 1.1, 'strehi', py=gut, ref=None)
    # --- прозорците по етажи и страни
    lodw = lambda kind: kind in ('okno', 'shirok', 'bvrata')
    bal = None
    if floors == 2:
        bal_w = rng.uniform(2.6, 3.6); bal_a = W * rng.choice([0.5, 0.35, 0.65]) if not garaj else (W - bal_w / 2 - 0.5 if gside < 0 else bal_w / 2 + 0.5)
        if tip == 'dva_etazha' or rng.random() < 0.7: bal = (bal_a - bal_w / 2, bal_a + bal_w / 2, rng.choice(['par_staklo', 'par_metal']))
    for f in range(floors):
        fy = FLOOR0 + f * FH
        for side in ('+z', '-z', '+x', '-x'):
            Ls = v.L(side)
            if garaj and f == 0 and ((side == '-x' and gside < 0) or (side == '+x' and gside > 0)): continue   # стената към гаража
            pos = layout(Ls, gap=2.7 if side in ('+z', '-z') else 3.0)
            for i, a in enumerate(pos):
                if side == '+z' and f == 0 and abs(a - door_a) < 1.6: continue   # до вратата
                if side == '+z' and f == 1 and bal and bal[0] - 0.2 < a < bal[1] + 0.2: continue
                if side in ('+x', '-x'): kind = 'malko' if (i == 0 and len(pos) > 1 and rng.random() < 0.6) else 'okno'
                elif side == '-z' and f == 0 and i == len(pos) // 2: kind = 'shirok' if Ls > 7 else 'bvrata'
                elif side == '+z' and f == 0 and i == (0 if door_a > W / 2 else len(pos) - 1) and Ls > 8.5: kind = 'shirok'
                else: kind = 'okno'
                y0 = fy if kind == 'bvrata' else fy + (1.5 if kind == 'malko' else 0.9)
                okno(m, l, v, side, a, y0, kind, fr, rng, lod=lodw(kind))
        if f == 1 and bal:   # балконът: врата + прозорец, плоча, парапет
            ba0, ba1, par = bal
            okno(m, l, v, '+z', ba0 + 0.7, fy, 'bvrata', fr, rng, lod=True)
            if ba1 - ba0 > 2.4: okno(m, l, v, '+z', ba1 - 0.85, fy + 0.9, 'okno', fr, rng, lod=True)
            dep = 1.3
            v.slab(m, '+z', ba0, ba1, fy - 0.18, fy + 0.02, 0.0, dep, 'beton', ref=3.0, py='plochki'); v.slab(l, '+z', ba0, ba1, fy - 0.18, fy + 1.0, 0.0, dep, par, skip='ny')
            v.slab(m, '+z', ba0, ba1, fy + 0.02, fy + 1.0, dep - 0.04, dep, par, skip='ny', py='lam_1')
            v.slab(m, '+z', ba0, ba0 + 0.04, fy + 0.02, fy + 1.0, 0.0, dep - 0.04, par, skip='ny', py='lam_1'); v.slab(m, '+z', ba1 - 0.04, ba1, fy + 0.02, fy + 1.0, 0.0, dep - 0.04, par, skip='ny', py='lam_1')
    # --- покривът, комина, водосточните тръби
    pitch = rng.uniform(24, 32); o = rng.uniform(0.45, 0.65)
    if flat:
        roof_flat(m, l, v, 'lam_1', wall); top = v.y1 + 0.5
        for (x, z) in ((v.x0 - 0.08, v.z0 - 0.08), (v.x1 + 0.08, v.z0 - 0.08)): m.cyl(x, z, 0.0, v.y1 + 0.3, 0.06, 6, 'lam_1')
        kx, kz = v.x0 + W * rng.uniform(0.25, 0.75), v.z0 + D * 0.3; komin(m, l, kx, kz, v.y1, v.y1 + 1.4, wall)
    else:
        if tip == 'dva_tavan_garaj':
            pitch = rng.uniform(38, 43)
            R_ = roof_gable(m, l, v, ye, pitch, o, ker, gut, wall, rng, attic=[v.x0 + W * 0.3, v.x0 + W * 0.7], fr=fr)
        elif selo: pitch = rng.uniform(34, 40); R_ = roof_gable(m, l, v, ye, pitch, o, ker, gut, wall, rng, fr=fr)
        elif rng.random() < 0.6: R_ = roof_hip(m, l, v, ye, pitch, o, ker, gut, ridge_x=W >= D)
        else: R_ = roof_gable(m, l, v, ye, pitch, o, ker, gut, wall, rng, fr=fr)
        top = R_['yr']
        kx = v.x0 + W * rng.choice([0.3, 0.7]); kz = (v.z0 + v.z1) / 2 - rng.uniform(0.6, 1.4)   # на задния скат, до билото
        komin(m, l, kx, kz, ye, top + 0.7, 'komin' if rng.random() < 0.5 else wall)
        for (x, z, dx, dz) in ((v.x0, v.z1, -1, 1), (v.x1, v.z1, 1, 1), (v.x0, v.z0, -1, -1), (v.x1, v.z0, 1, -1)):   # водосточните тръби по ъглите на стените + коляно към улука
            if garaj and f'{dx}' == f'{gside}' and dz > 0: continue   # там е гаражът
            x, z = x + dx * 0.09, z + dz * 0.09; m.cyl(x, z, 0.0, ye - 0.45, 0.06, 6, gut)
            zz0, zz1 = sorted((z, v.z0 - o + 0.06 if dz < 0 else v.z1 + o - 0.06)); m.box(x - 0.05, x + 0.05, ye - 0.45, ye - 0.33, zz0, zz1, gut, skip='')
    # --- гаражът: обем с плосък покрив и секционна врата
    if garaj:
        gx0 = v.x0 - GW if gside < 0 else v.x1; gv = Vol(gx0, gx0 + GW, v.z0 + D - 6.4, v.z0 + D + 0.4, 0.0, 3.0)
        m.box(gv.x0, gv.x1, 0, gv.y1, gv.z0, gv.z1, wall, skip='nypy' + ('px' if gside < 0 else 'nx')); l.box(gv.x0, gv.x1, 0, gv.y1, gv.z0, gv.z1, wall, skip='nypy')
        m.box(gv.x0 - 0.03, gv.x1 + 0.03, 0, 0.3, gv.z0 - 0.03, gv.z1 + 0.03, cok, ref=3.0, skip='ny' + ('px' if gside < 0 else 'nx'))
        gd = f'garaj_{rng.randrange(3)}'; gv.rect(m, '+z', 0.45, GW - 0.45, 0.0, 2.3, gd, 0.03); gv.rect(l, '+z', 0.45, GW - 0.45, 0.0, 2.3, gd, 0.02)
        gv.slab(m, '+z', 0.35, GW - 0.35, 2.3, 2.4, 0.0, 0.05, 'lam_1', skip='ny')
        roof_flat(m, l, gv, 'lam_1', wall, par=0.35)
        okno(m, l, gv, '+x' if gside > 0 else '-x', 2.0, 1.6, 'malko', fr, rng)
    # --- дворът: трева, пътека, алея, ограда, храсти
    ogr = (rng.random() < 0.75) if OGR is None else OGR == '1'
    if selo and OGR is None: ogr = True
    if DVOR:
        for mm in (m, l): mm.quad([(-LW / 2, 0.02, LD / 2), (LW / 2, 0.02, LD / 2), (LW / 2, 0.02, -LD / 2), (-LW / 2, 0.02, -LD / 2)], 'trava', (0, 1, 0))
        dx = v.x0 + door_a; front = v.z1 + (2.3 if veranda else 1.1)
        m.quad([(dx - 0.6, 0.04, LD / 2), (dx + 0.6, 0.04, LD / 2), (dx + 0.6, 0.04, front), (dx - 0.6, 0.04, front)], 'plochki', (0, 1, 0))   # пътеката
        if garaj: ax0, ax1, az = gv.x0 + 0.2, gv.x1 - 0.2, gv.z1   # алеята пред гаража
        else: ax0, ax1, az = (LW / 2 - 3.4, LW / 2 - 0.5, v.z1 - 1.0) if door_a < W / 2 else (-LW / 2 + 0.5, -LW / 2 + 3.4, v.z1 - 1.0)   # място за кола до къщата
        if not garaj and (ax0 < v.x1 + 0.1 and ax1 > v.x0 - 0.1): az = v.z1 + 0.1   # не се побира отстрани — пред къщата
        for mm in (m, l): mm.quad([(ax0, 0.035, LD / 2), (ax1, 0.035, LD / 2), (ax1, 0.035, az), (ax0, 0.035, az)], 'paveta', (0, 1, 0))
        if ogr:
            oc = f'ograda_{rng.randrange(2)}'; H_o = rng.choice([1.2, 1.4]); col = rng.choice(['obl_kamak', wall, 'cokal_2'])
            if selo: oc, col, H_o = 'tuhla_ograda', 'komin', 1.6   # тухлена ограда
            e = LW / 2 - 0.1; f_ = LD / 2 - 0.1
            gaps = sorted([(dx - 0.6, dx + 0.6), (ax0, ax1)])
            segs = []; x = -e
            for g0, g1 in gaps:
                if g0 > x + 0.3: segs.append(('z', x, g0, f_))
                x = max(x, g1)
            if e > x + 0.3: segs.append(('z', x, e, f_))
            segs += [('x', -f_, f_, -e), ('x', -f_, f_, e), ('z', -e, e, -f_)]
            for (ax, a0, a1, c) in segs:
                if ax == 'z':
                    m.box(a0, a1, 0, 0.3, c - 0.1, c + 0.1, 'beton', ref=2.0, skip='ny'); m.box(a0, a1, 0.3, H_o, c - 0.025, c + 0.025, oc, ref=None, skip='ny', py='lam_1')
                    l.box(a0, a1, 0, H_o, c - 0.08, c + 0.08, oc, skip='ny')
                    ps = [a0, a1] + [a0 + (a1 - a0) * k / max(1, round((a1 - a0) / 3.2)) for k in range(1, max(1, round((a1 - a0) / 3.2)))]
                    for p in ps: m.box(p - 0.14, p + 0.14, 0, H_o + 0.15, c - 0.14, c + 0.14, col, ref=1.0, skip='ny', py='lam_1')
                else:
                    m.box(c - 0.1, c + 0.1, 0, 0.3, a0, a1, 'beton', ref=2.0, skip='ny'); m.box(c - 0.025, c + 0.025, 0.3, H_o, a0, a1, oc, ref=None, skip='ny', py='lam_1')
                    l.box(c - 0.08, c + 0.08, 0, H_o, a0, a1, oc, skip='ny')
                    n_ = max(1, round((a1 - a0) / 3.2))
                    for k in range(1, n_): p = a0 + (a1 - a0) * k / n_; m.box(c - 0.14, c + 0.14, 0, H_o + 0.15, p - 0.14, p + 0.14, col, ref=1.0, skip='ny', py='lam_1')
        for k in range(rng.randint(2, 4)):   # храсти/туи покрай оградата
            x = rng.uniform(-LW / 2 + 0.8, LW / 2 - 0.8); z = rng.choice([-LD / 2 + 0.7, rng.uniform(-LD / 2 + 1, LD / 2 - 1)])
            if v.x0 - 0.8 < x < v.x1 + 0.8 and v.z0 - 0.8 < z < v.z1 + 0.8: x = -LW / 2 + 0.7 if x < 0 else LW / 2 - 0.7
            if garaj and gv.x0 - 0.8 < x < gv.x1 + 0.8 and z > gv.z0 - 0.8: continue
            s_ = rng.uniform(0.5, 0.8); hh = rng.uniform(0.9, 2.2)
            m.box(x - s_, x + s_, 0.02, hh, z - s_, z + s_, 'hrast', ref=1.6, skip='ny')
    mat = bpy.data.materials.get('nash_kashti') or bpy.data.materials.new('nash_kashti')
    o0 = m.obj('LOD0', mat); o1 = l.obj('LOD1', mat)
    meta = dict(name=f'kashta_{tip}_s{seed}', tip=tip, seed=seed, lot=[LW, LD], w=round(tot, 2), d=round(D + (0.4 if garaj else 0), 2), h=round(top + (0.8 if not flat else 1.5), 2),
                kashta_x=[round(min(v.x0, gv.x0 if garaj else 9e9), 2), round(max(v.x1, gv.x1 if garaj else -9e9), 2)], kashta_z=[round(v.z0, 2), round(v.z1, 2)],
                vrata=[round(v.x0 + door_a, 2), round(v.z1, 2)], floors=floors, pokriv='plosak' if flat else ('dvuskaten+tavan' if tip == 'dva_tavan_garaj' else 'dvuskaten' if selo else 'keremiden'),
                fasada=wall, keremidi=None if flat else ker, ramki='bqli' if fr == 'b' else 'grafit', garaj=garaj and ('lqvo' if gside < 0 else 'dyasno'), balkon=bool(bal), veranda=veranda, ograda=bool(DVOR and ogr), oblicovka=obl)
    return o0, o1, meta

# ================================================================== 2.12: общи части за стиловете „американски“ и „средиземноморски“
def roof_g2(m, l, x0, x1, z0, z1, ye, pitch, o, cell, gut, wall, ridge_x=True, soffit='strehi', th=0.2, gutters=True, wref=3.0):
    # двускатен покрив в локални координати (u — по билото, w — напречно); фронтоните (петоъгълници) с клетката wall
    P = (lambda u, y, w: (u, y, w)) if ridge_x else (lambda u, y, w: (w, y, u))
    u0w, u1w, w0w, w1w = (x0, x1, z0, z1) if ridge_x else (z0, z1, x0, x1)
    U0, U1 = u0w - o, u1w + o; hw = (w1w - w0w) / 2 + o; wc = (w0w + w1w) / 2
    t = math.tan(math.radians(pitch)); ca, sa = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); yr = ye + hw * t
    yu = max(ye, ye + o * t - th); yt = yr - th
    for mm in ((m, l) if l else (m,)):
        for sg in (1, -1):
            we = wc + sg * hw; mm.quad([P(U0, ye, we), P(U1, ye, we), P(U1, yr, wc), P(U0, yr, wc)], cell, P(0, ca, sg * sa))
        for su, uw in ((-1, u0w), (1, u1w)):
            f1, f2 = min(1, (yu - ye) / wref), min(1, (yt - ye) / wref)
            mm.tri([P(uw, ye, w0w), P(uw, ye, w1w), P(uw, yu, w1w), P(uw, yt, wc), P(uw, yu, w0w)], wall, P(su, 0, 0), [(0, 0), (1, 0), (1, f1), (0.5, f2), (0, f1)])
    for sg in (1, -1):
        we = wc + sg * hw; ww = w1w if sg > 0 else w0w
        m.quad([P(U0, ye - th, we), P(U1, ye - th, we), P(U1, yr - th, wc), P(U0, yr - th, wc)], soffit, P(0, -1, -sg * 0.3))
        for ue, su in ((U0, -1), (U1, 1)): m.quad([P(ue, ye - th, we), P(ue, yr - th, wc), P(ue, yr, wc), P(ue, ye, we)], gut, P(su, 0, 0))
        m.quad([P(U0, ye - th, we), P(U1, ye - th, we), P(U1, ye, we), P(U0, ye, we)], gut, P(0, 0, sg))
        m.quad([P(U0, ye - th, we), P(U1, ye - th, we), P(U1, ye - th, ww), P(U0, ye - th, ww)], soffit, (0, -1, 0))
        if gutters:
            a, b = P(U0, 0, we), P(U1, 0, we + sg * 0.12)
            m.box(min(a[0], b[0]), max(a[0], b[0]), ye - th - 0.04, ye - 0.06, min(a[2], b[2]), max(a[2], b[2]), gut)
    return yr

def shed(m, l, x0, x1, zw, zf, yh, yl, cell, soffit, edge, th=0.15):   # едноскатен навес (веранда): от стената zw към zf
    sg = 1 if zf > zw else -1
    for mm in ((m, l) if l else (m,)): mm.quad([(x0, yl, zf), (x1, yl, zf), (x1, yh, zw), (x0, yh, zw)], cell, (0, 1, 0.3 * sg))
    m.quad([(x0, yl - th, zf), (x1, yl - th, zf), (x1, yh - th, zw), (x0, yh - th, zw)], soffit, (0, -1, 0))
    m.quad([(x0, yl - th, zf), (x1, yl - th, zf), (x1, yl, zf), (x0, yl, zf)], edge, (0, 0, sg))
    for xe, sx in ((x0, -1), (x1, 1)): m.quad([(xe, yl - th, zf), (xe, yh - th, zw), (xe, yh, zw), (xe, yl, zf)], edge, (sx, 0, 0))

def cone(m, x, z, y0, y1, r, n, cell, down=False):   # конус (кипарис); down — с върха надолу
    yb, ya = (y1, y0) if down else (y0, y1)
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2
        b0, b1 = (x + r * math.cos(a0), yb, z + r * math.sin(a0)), (x + r * math.cos(a1), yb, z + r * math.sin(a1))
        m.tri([b0, b1, (x, ya, z)], cell, (math.cos(am), -0.4 if down else 0.4, math.sin(am)), [(k / n, 0), ((k + 1) / n, 0), ((k + 0.5) / n, 1)])

def otvor(m, l, v, side, a, y0, W_, H_, cell, sill='lam_2', lod=True):   # отвор (прозорец/врата) като квадрат с клетка + подпрозоречна плоча
    v.rect(m, side, a - W_ / 2, a + W_ / 2, y0, y0 + H_, cell, 0.03)
    if lod and l: v.rect(l, side, a - W_ / 2, a + W_ / 2, y0, y0 + H_, cell, 0.02)
    if sill: v.slab(m, side, a - W_ / 2 + 0.05, a + W_ / 2 - 0.05, y0 - 0.06, y0 + 0.01, 0.0, 0.12, sill, skip='ny')

def ograda(m, l, LW, LD, gaps, H, cell, post=None, base=None, th=0.05, sides='fsb', cap='lam_1', ref=None, pstep=3.2, pw=0.12):
    e = LW / 2 - 0.15; f_ = LD / 2 - 0.15; segs = []
    if 'f' in sides:
        x = -e
        for g0, g1 in sorted(gaps):
            if g0 > x + 0.3: segs.append(('z', x, g0, f_))
            x = max(x, g1)
        if e > x + 0.3: segs.append(('z', x, e, f_))
    if 's' in sides: segs += [('x', -f_, f_, -e), ('x', -f_, f_, e)]
    if 'b' in sides: segs.append(('z', -e, e, -f_))
    for ax, a0, a1, c in segs:
        def B(mm, p0, p1, c0, c1, y0, y1, cl, **k):
            if ax == 'z': mm.box(p0, p1, y0, y1, c0, c1, cl, **k)
            else: mm.box(c0, c1, y0, y1, p0, p1, cl, **k)
        yb = 0.02
        if base: B(m, a0, a1, c - th - 0.06, c + th + 0.06, 0, 0.3, base, ref=2.0, skip='ny'); yb = 0.3
        B(m, a0, a1, c - th, c + th, yb, H, cell, ref=ref, skip='ny', py=cap)
        B(l, a0, a1, c - max(th, 0.06), c + max(th, 0.06), 0, H, cell, ref=ref, skip='ny', py=cap)
        if post:
            n_ = max(1, round((a1 - a0) / pstep))
            for k in range(n_ + 1): p = a0 + (a1 - a0) * k / n_; B(m, p - pw, p + pw, c - pw, c + pw, 0, H + 0.12, post, ref=1.0, skip='ny', py=cap)
    return segs

def trava(m, l, LW, LD):
    for mm in (m, l): mm.quad([(-LW / 2, 0.02, LD / 2), (LW / 2, 0.02, LD / 2), (LW / 2, 0.02, -LD / 2), (-LW / 2, 0.02, -LD / 2)], 'trava', (0, 1, 0))
def petno(mm, x0, x1, z0, z1, y, cell):   # равна площ на земята (пътека, алея, тераса)
    mm.quad([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], cell, (0, 1, 0))

def meta_of(name, stil, tip, seed, LW, LD, xs, zs, top, door, floors, **kw):
    d = dict(name=name, stil=stil, tip=tip, seed=seed, lot=[LW, LD], w=round(xs[1] - xs[0], 2), d=round(zs[1] - zs[0], 2), h=round(top, 2),
             kashta_x=[round(xs[0], 2), round(xs[1], 2)], kashta_z=[round(zs[0], 2), round(zs[1], 2)], vrata=[round(door[0], 2), round(door[1], 2)], floors=floors)
    d.update(kw); return d

# ================================================================== американски (предградие): ranch / dvuetazhna / kolonialna
def kashta_am(seed):
    rng = random.Random(seed * 7919 + 11); m, l = M(), M()
    tip = ['ranch', 'dvuetazhna', 'kolonialna'][(seed - 1) % 3]
    sid = f'siding_{rng.randrange(6)}'; sh = f'shindi_{rng.randrange(3)}'; shc = rng.randrange(4); W_T = 'lam_2'; vr = f'vrata_am_{rng.randrange(3)}'
    LW, LD = 16.0, 16.0; F0 = 0.5
    if tip == 'ranch':
        floors = 1; g2 = rng.random() < 0.55; GW = 6.0 if g2 else 3.6; W = rng.uniform(8.4, 9.0) if g2 else rng.uniform(9.6, 11.0); D = rng.uniform(8.0, 9.0)
    elif tip == 'dvuetazhna':
        floors = 2; g2 = rng.random() < 0.7; GW = 6.0 if g2 else 3.6; W = rng.uniform(8.0, 9.0); D = rng.uniform(8.0, 9.0)
    else:
        floors = 2; g2 = False; GW = 3.6 if rng.random() < 0.6 else 0.0; W = rng.uniform(10.0, 11.0); D = rng.uniform(7.8, 8.6)
    W, D = round(W * 5) / 5, round(D * 5) / 5; gside = rng.choice([-1, 1]); tot = W + GW
    hx0 = -tot / 2 + (GW if gside < 0 else 0); hz0 = -LD / 2 + 2.6
    ye = F0 + floors * FH + 0.1; v = Vol(hx0, hx0 + W, hz0, hz0 + D, 0.0, ye)
    for f in range(floors):   # обшивката — по етажи (еднаква гъстота на дъските)
        y0, y1 = (0.0 if f == 0 else F0 + f * FH), (F0 + (f + 1) * FH if f < floors - 1 else ye)
        m.box(v.x0, v.x1, y0, y1, v.z0, v.z1, sid, ref=3.2, skip='nypy')
    l.box(v.x0, v.x1, 0, ye, v.z0, v.z1, sid, skip='nypy')
    m.box(v.x0 - 0.04, v.x1 + 0.04, 0, F0, v.z0 - 0.04, v.z1 + 0.04, 'cokal_0', ref=3.0, skip='ny')
    for (x, z) in ((v.x0, v.z0), (v.x1, v.z0), (v.x0, v.z1), (v.x1, v.z1)): m.box(x - 0.08, x + 0.08, F0, ye, z - 0.08, z + 0.08, W_T, skip='nypy')   # ъгловите бели летви
    # --- входът и верандата
    door_a = W / 2 if tip == 'kolonialna' else (W * rng.uniform(0.3, 0.42) if gside > 0 else W * rng.uniform(0.58, 0.7))
    otvor(m, l, v, '+z', door_a, F0, 1.7, 2.25, vr, sill=None)
    pz = v.z1
    if tip == 'kolonialna':   # портик с два стълба и триъгълен фронтон
        pw, pd = 2.8, 1.7; px0, px1 = v.x0 + door_a - pw / 2, v.x0 + door_a + pw / 2
        m.box(px0, px1, 0, F0, v.z1, v.z1 + pd, 'beton', ref=2.0, skip='ny'); m.box(px0 + 0.3, px1 - 0.3, 0, F0 - 0.17, v.z1 + pd, v.z1 + pd + 0.5, 'beton', ref=2.0, skip='ny')
        for x in (px0 + 0.2, px1 - 0.2): m.box(x - 0.13, x + 0.13, F0, F0 + 2.9, v.z1 + pd - 0.4, v.z1 + pd - 0.14, 'kolona_bela', skip='nypy')
        m.box(px0, px1, F0 + 2.9, F0 + 3.15, v.z1, v.z1 + pd, W_T, skip='')
        roof_g2(m, l, px0, px1, v.z1, v.z1 + pd + 0.05, F0 + 3.15, 30, 0.12, sh, W_T, W_T, ridge_x=False, soffit=W_T, th=0.12, gutters=False)
        pz = v.z1 + pd + 0.5
    else:   # веранда по част от фасадата: дек, бели колони, парапет, едноскатен навес от шинди
        va0 = max(0.25, door_a - rng.uniform(2.0, 3.0)); va1 = min(W - 0.25, door_a + rng.uniform(2.0, 3.0)) if tip == 'ranch' else min(W - 0.25, va0 + rng.uniform(4.5, W))
        if tip == 'dvuetazhna' and rng.random() < 0.5: va0, va1 = 0.25, W - 0.25   # по цялата фасада
        pd = rng.uniform(2.0, 2.4); x0, x1 = v.x0 + va0, v.x0 + va1
        m.box(x0, x1, 0, F0 - 0.05, v.z1, v.z1 + pd, 'cokal_0', ref=3.0, skip='ny', py='pod_drvo'); l.box(x0, x1, 0, F0 - 0.05, v.z1, v.z1 + pd, 'pod_drvo', skip='ny')
        m.box(v.x0 + door_a - 0.8, v.x0 + door_a + 0.8, 0, F0 - 0.22, v.z1 + pd, v.z1 + pd + 0.5, 'pod_drvo', skip='ny')   # стъпалата
        yh = F0 + 2.75 if floors == 2 else ye; yl = F0 + 2.45
        shed(m, l, x0 - 0.1, x1 + 0.1, v.z1, v.z1 + pd + 0.2, yh, yl, sh, W_T, W_T)
        cols = [x0 + 0.15] + [x0 + (x1 - x0) * k / max(1, round((x1 - x0) / 2.4)) for k in range(1, max(1, round((x1 - x0) / 2.4)))] + [x1 - 0.15]
        for x in cols: m.box(x - 0.1, x + 0.1, F0 - 0.05, yl - 0.15, v.z1 + pd - 0.25, v.z1 + pd - 0.05, 'kolona_bela', skip='nypy')
        for a, b in zip(cols[:-1], cols[1:]):   # парапетът между колоните (без отвора срещу стъпалата)
            if a - 0.1 < v.x0 + door_a < b + 0.1: continue
            m.box(a + 0.1, b - 0.1, F0, F0 + 0.9, v.z1 + pd - 0.17, v.z1 + pd - 0.13, 'par_bel', skip='ny', py=W_T)
        pz = v.z1 + pd + 0.5
    # --- прозорците: отпред с капаци, отстрани/отзад — без
    def am_okno(side, a, fy, front):
        if front: otvor(m, l, v, side, a, fy + 0.85, 1.75, 1.5, f'okno_am_{shc}{rng.randrange(3)}')
        else: otvor(m, l, v, side, a, fy + 0.9, 1.2, 1.4, f'okno_b{rng.randrange(6)}')
    for f in range(floors):
        fy = F0 + f * FH
        if tip == 'kolonialna': fpos = [W * k for k in ((0.17, 0.34, 0.66, 0.83) if f == 0 else (0.17, 0.34, 0.5, 0.66, 0.83))]
        else: fpos = [a for a in layout(W, gap=2.5) if f == 1 or abs(a - door_a) > 1.9]
        for a in fpos:
            if f == 0 and abs(a - door_a) < 1.7: continue
            am_okno('+z', a, fy, True)
        for side in ('-z', '+x', '-x'):
            if f == 0 and ((side == '-x' and gside < 0) or (side == '+x' and gside > 0)) and GW: continue
            pos = layout(v.L(side), gap=3.0)
            for i, a in enumerate(pos):
                if side == '-z' and f == 0 and i == len(pos) // 2: otvor(m, l, v, side, a, fy, 2.0, 2.2, f'bvrata_b{rng.randrange(3)}', sill=None); continue   # плъзгащата се врата към двора
                if tip == 'kolonialna' and side != '-z' and len(pos) > 2 and i == 1: continue
                am_okno(side, a, fy, False)
    # --- покривът (нисък наклон), комин
    if tip == 'ranch':
        pitch = rng.uniform(18, 24); o = 0.55
        if rng.random() < 0.5: R_ = roof_hip(m, l, v, ye, pitch, o, sh, W_T, ridge_x=True, soffit=W_T); top = R_['yr']
        else: top = roof_g2(m, l, v.x0, v.x1, v.z0, v.z1, ye, pitch, o, sh, W_T, sid, soffit=W_T)
    elif tip == 'dvuetazhna':
        pitch = rng.uniform(24, 30); o = 0.5; top = roof_g2(m, l, v.x0, v.x1, v.z0, v.z1, ye, pitch, o, sh, W_T, sid, soffit=W_T)
        if rng.random() < 0.6:   # фронтон (cross gable) над част от фасадата
            gw = rng.uniform(3.2, 4.2); ga = W * (0.72 if gside < 0 else 0.28); gx0 = v.x0 + ga - gw / 2
            m.box(gx0, gx0 + gw, F0 + FH, ye, v.z1, v.z1 + 0.35, sid, ref=3.2, skip='nypy')
            roof_g2(m, l, gx0, gx0 + gw, v.z1 - 2.6, v.z1 + 0.35, ye, pitch + 6, 0.35, sh, W_T, sid, ridge_x=False, soffit=W_T, gutters=False)
    else:
        pitch = rng.uniform(28, 34); o = 0.45
        if rng.random() < 0.5: R_ = roof_hip(m, l, v, ye, pitch, o, sh, W_T, ridge_x=True, soffit=W_T); top = R_['yr']
        else: top = roof_g2(m, l, v.x0, v.x1, v.z0, v.z1, ye, pitch, o, sh, W_T, sid, soffit=W_T)
    if tip == 'kolonialna' or rng.random() < 0.4:   # външният тухлен комин до страничната стена
        cs = -gside if GW else rng.choice([-1, 1]); cx = (v.x0 - 0.45) if cs < 0 else (v.x1 + 0.45); cz = (v.z0 + v.z1) / 2
        m.box(cx - 0.45, cx + 0.45, 0, top + 0.5, cz - 0.6, cz + 0.6, 'komin', ref=1.2, skip='ny'); l.box(cx - 0.45, cx + 0.45, 0, top + 0.5, cz - 0.6, cz + 0.6, 'komin', ref=1.2, skip='ny')
        m.box(cx - 0.52, cx + 0.52, top + 0.5, top + 0.6, cz - 0.67, cz + 0.67, 'lam_1', skip='')
    else: komin(m, l, v.x0 + W * rng.choice([0.3, 0.7]), (v.z0 + v.z1) / 2 - 0.8, ye, top + 0.6, 'komin')
    for (x, z) in ((v.x0 - 0.09, v.z1 + 0.09), (v.x1 + 0.09, v.z1 + 0.09), (v.x0 - 0.09, v.z0 - 0.09), (v.x1 + 0.09, v.z0 - 0.09)): m.cyl(x, z, 0.0, ye - 0.3, 0.05, 6, W_T)
    # --- задният двор: дървен дек с бял парапет + климатик отстрани
    dw = min(W - 1.0, rng.uniform(3.6, 5.0)); dx0 = v.x0 + (W - dw) / 2 + rng.uniform(-0.8, 0.8); dd = rng.uniform(2.4, 3.2)
    m.box(dx0, dx0 + dw, 0, F0 - 0.05, v.z0 - dd, v.z0, 'cokal_0', ref=3.0, skip='ny', py='pod_drvo'); l.box(dx0, dx0 + dw, 0, F0 - 0.05, v.z0 - dd, v.z0, 'pod_drvo', skip='ny')
    m.box(dx0, dx0 + dw, F0 - 0.05, F0 + 0.85, v.z0 - dd, v.z0 - dd + 0.04, 'par_bel', skip='ny', py=W_T)
    for xe in (dx0, dx0 + dw - 0.04): m.box(xe, xe + 0.04, F0 - 0.05, F0 + 0.85, v.z0 - dd, v.z0, 'par_bel', skip='ny', py=W_T)
    ks = -1 if gside > 0 else 1; kx = v.x0 - 0.45 if ks < 0 else v.x1 + 0.45
    m.box(kx - 0.35, kx + 0.35, 0.02, 0.85, v.z0 + 1.0, v.z0 + 1.7, 'metal', skip='ny', py='tamen')
    # --- гаражът: за 1 или 2 коли, с фронтон към улицата, излиза малко пред къщата
    gv = None
    if GW:
        gx0 = v.x0 - GW if gside < 0 else v.x1; gz1 = v.z1 + rng.choice([0.0, 0.6, 1.2]); gv = Vol(gx0, gx0 + GW, gz1 - 6.6, gz1, 0.0, 3.0)
        m.box(gv.x0, gv.x1, 0, 3.0, gv.z0, gv.z1, sid, ref=3.2, skip='nypy' + ('px' if gside < 0 else 'nx')); l.box(gv.x0, gv.x1, 0, 3.0, gv.z0, gv.z1, sid, skip='nypy')
        gd = 'garaj2_' + str(rng.randrange(2)) if g2 else 'garaj_0'; gv.rect(m, '+z', 0.45, GW - 0.45, 0.0, 2.3, gd, 0.03); gv.rect(l, '+z', 0.45, GW - 0.45, 0.0, 2.3, gd, 0.02)
        gv.slab(m, '+z', 0.35, GW - 0.35, 2.3, 2.42, 0.0, 0.06, W_T, skip='ny')
        for x in (gv.x0, gv.x1): m.box(x - 0.07, x + 0.07, 0.0, 3.0, gv.z1 - 0.07, gv.z1 + 0.07, W_T, skip='nypy')
        roof_g2(m, l, gv.x0, gv.x1, gv.z0, gv.z1, 3.0, rng.uniform(20, 26), 0.35, sh, W_T, sid, ridge_x=False, soffit=W_T)
    og = None
    # --- дворът: тревата, бетонната алея, пътеката, пощенската кутия, оградата (ниска бяла летвена/жив плет/без), храсти пред къщата
    if DVOR:
        trava(m, l, LW, LD)
        if gv: ax0, ax1, az = gv.x0 + 0.3, gv.x1 - 0.3, gv.z1
        else: ax0, ax1, az = ((v.x1 + 0.5, min(LW / 2 - 0.3, v.x1 + 3.4)) if gside > 0 else (max(-LW / 2 + 0.3, v.x0 - 3.4), v.x0 - 0.5)) + (v.z1 - 2.0,)
        for mm in (m, l): petno(mm, ax0, ax1, az, LD / 2, 0.04, 'aleya')
        dx = v.x0 + door_a
        if rng.random() < 0.5: petno(m, dx - 0.6, dx + 0.6, pz, LD / 2, 0.035, 'aleya')   # пътеката право към тротоара
        else:   # пътеката към алеята
            petno(m, dx - 0.6, dx + 0.6, pz, pz + 1.2, 0.035, 'aleya'); xa, xb = sorted((dx, ax0 if ax0 > dx else ax1)); petno(m, xa - 0.6, xb + 0.6, pz, pz + 1.2, 0.035, 'aleya')
        mx = ax0 - 0.6 if ax0 > -LW / 2 + 1 else ax1 + 0.6; m.box(mx - 0.05, mx + 0.05, 0, 1.0, LD / 2 - 0.55, LD / 2 - 0.45, W_T, skip='ny'); m.box(mx - 0.13, mx + 0.13, 1.0, 1.25, LD / 2 - 0.75, LD / 2 - 0.25, 'tamen', skip='ny')   # пощенската кутия
        og = rng.choice(['nyama', 'nyama', 'picket', 'picket', 'plet']) if OGR is None else ('picket' if OGR == '1' else 'nyama')
        if og == 'picket': ograda(m, l, LW, LD, [(ax0, ax1), (dx - 0.7, dx + 0.7)], 0.95, 'ograda_bela', post='lam_2', th=0.03, sides=rng.choice(['f', 'fs']), cap='lam_2', pstep=2.4, pw=0.06)
        elif og == 'plet':
            for x in (-LW / 2 + 0.5, LW / 2 - 0.5):
                if not (ax0 - 0.5 < x < ax1 + 0.5): m.box(x - 0.4, x + 0.4, 0.02, 1.1, -LD / 2 + 0.5, LD / 2 - 1.0, 'hrast', ref=2.0, skip='ny')
        for k in range(rng.randint(2, 4)):   # ниски храсти пред къщата (foundation planting)
            a = rng.uniform(0.6, W - 0.6)
            if abs(a - door_a) < 1.8 and tip != 'kolonialna': continue
            if abs(a - door_a) < 1.6: continue
            x = v.x0 + a; z = v.z1 + 0.5
            if tip != 'kolonialna': z = v.z1 + pd + 0.5 if (v.x0 + va0 - 0.3 < x < v.x0 + va1 + 0.3) else v.z1 + 0.5
            m.box(x - 0.5, x + 0.5, 0.02, 0.8, z - 0.35, z + 0.35, 'hrast', ref=1.6, skip='ny')
        if rng.random() < 0.7:   # дърво в предния двор (кълбо от кутии)
            tx = -LW / 2 + 2.2 if gside > 0 else LW / 2 - 2.2; tz = LD / 2 - 2.3
            m.cyl(tx, tz, 0.0, 2.2, 0.15, 6, 'cokal_1'); m.box(tx - 1.4, tx + 1.4, 2.0, 4.6, tz - 1.4, tz + 1.4, 'hrast', ref=2.0); m.box(tx - 1.0, tx + 1.0, 4.4, 5.4, tz - 1.0, tz + 1.0, 'hrast', ref=2.0)
            l.box(tx - 1.4, tx + 1.4, 2.0, 5.4, tz - 1.4, tz + 1.4, 'hrast', skip='ny')
    mat = bpy.data.materials.get('nash_kashti') or bpy.data.materials.new('nash_kashti')
    o0 = m.obj('LOD0', mat); o1 = l.obj('LOD1', mat)
    xs = (min(v.x0, gv.x0 if gv else 9e9), max(v.x1, gv.x1 if gv else -9e9)); zs = (v.z0, max(v.z1, gv.z1 if gv else -9e9))
    return o0, o1, meta_of(f'kashta_amerikanski_{seed:02d}', 'amerikanski', tip, seed, LW, LD, xs, zs, top + 0.9, (v.x0 + door_a, v.z1), floors,
                           fasada=sid, pokriv=sh, kapaci=['cherni', 'zeleni', 'sini', 'bordo'][shc], garaj=(2 if g2 else 1) if GW else 0, ograda=og if DVOR else None)

# ================================================================== средиземноморски: kub / vila / terasa / lodzhia
def kashta_med(seed):
    rng = random.Random(seed * 7919 + 23); m, l = M(), M()
    tip = ['kub', 'vila', 'terasa', 'lodzhia'][(seed - 1) % 4]
    mi = rng.choice([0, 0, 1, 2, 3, 4]); wall = f'mzm_{mi}'; arka = f'arka_{mi}'; cap = 'mzm_0' if mi else 'mzm_4'
    shc = rng.randrange(3); kan = f'kanal_{rng.randrange(2)}'; vr = f'vrata_med_{rng.randrange(2)}'
    LW, LD = 14.0, 14.0; F0 = 0.3
    floors = 1 if tip == 'vila' else 2
    W = rng.uniform(10.0, 11.0) if tip == 'vila' else rng.uniform(8.6, 10.0); D = rng.uniform(8.0, 9.0)
    garaj = rng.random() < 0.35 and W < 10.0; GW = 3.6 if garaj else 0.0; gside = rng.choice([-1, 1])
    W, D = round(W * 5) / 5, round(D * 5) / 5; tot = W + GW
    hx0 = -tot / 2 + (GW if gside < 0 else 0); hz0 = -LD / 2 + 1.8
    H1 = F0 + FH + 0.2   # горният ръб на партера (при плосък покрив — без атиката)
    flat = tip in ('kub', 'terasa')
    ye = F0 + floors * FH + 0.2
    v = Vol(hx0, hx0 + W, hz0, hz0 + D, 0.0, ye)
    up = None
    if tip == 'terasa':   # горният етаж е отстъпен назад и встрани → тераса върху партера
        uw = round(W * rng.uniform(0.55, 0.68) * 5) / 5; ud = D - rng.uniform(2.2, 3.0); ux0 = v.x0 if rng.random() < 0.5 else v.x1 - uw
        v = Vol(hx0, hx0 + W, hz0, hz0 + D, 0.0, H1); up = Vol(ux0, ux0 + uw, v.z0, v.z0 + ud, H1, H1 + FH)
    m.box(v.x0, v.x1, 0, v.y1, v.z0, v.z1, wall, ref=4.0, skip='nypy'); l.box(v.x0, v.x1, 0, v.y1, v.z0, v.z1, wall, skip='nypy')
    m.box(v.x0 - 0.03, v.x1 + 0.03, 0, F0 + 0.15, v.z0 - 0.03, v.z1 + 0.03, 'kamak_med', ref=3.0, skip='ny')
    if up: m.box(up.x0, up.x1, up.y0, up.y1, up.z0, up.z1, wall, ref=4.0, skip='nypy'); l.box(up.x0, up.x1, up.y0, up.y1, up.z0, up.z1, wall, skip='nypy')
    # --- входът: сводеста врата; при „вила“ — портик с арки
    door_a = W * (rng.uniform(0.35, 0.5) if gside > 0 else rng.uniform(0.5, 0.65))
    otvor(m, l, v, '+z', door_a, F0, 1.2, 2.4, vr, sill=None)
    pz = v.z1 + 0.6
    if tip == 'vila' or rng.random() < 0.4:   # портик/лоджия на партера: обем с арки, плосък покрив
        n_a = rng.choice([2, 3]); pw = n_a * 1.6; pd = 2.0; px0 = v.x0 + max(0.3, min(W - pw - 0.3, door_a - pw / 2))
        pv = Vol(px0, px0 + pw, v.z1, v.z1 + pd, 0.0, F0 + 3.0)
        for mm in (m, l): mm.box(pv.x0, pv.x1, F0 + 2.75, pv.y1, pv.z0, pv.z1, wall, ref=3.0, skip='nz', py=cap)
        for k in range(n_a): pv.rect(m, '+z', k * 1.6, (k + 1) * 1.6, 0.0, F0 + 2.75, arka, 0.0)
        for k in range(n_a): pv.rect(l, '+z', k * 1.6, (k + 1) * 1.6, 0.0, F0 + 2.75, arka, 0.0)
        for sd in ('+x', '-x'): pv.rect(m, sd, 0.0, pd, 0.0, F0 + 2.75, arka, 0.0)
        m.quad([(pv.x0, F0, pv.z1), (pv.x1, F0, pv.z1), (pv.x1, F0, pv.z0), (pv.x0, F0, pv.z0)], 'teracota_pod', (0, 1, 0))
        m.box(pv.x0, pv.x1, 0, F0, pv.z0, pv.z1, 'kamak_med', ref=2.0, skip='nypy')
        pz = pv.z1 + 0.3
    # --- прозорците с дървени капаци; лоджия с арки горе; френски балкони
    def med_okno(vv, side, a, fy, big=True):
        if big: otvor(m, l, vv, side, a, fy + 0.8, 1.7, 1.6, f'okno_med_{shc}{rng.randrange(3)}', sill='mzm_0')
        else: otvor(m, l, vv, side, a, fy + 1.4, 0.6, 0.6, f'malko_b{rng.randrange(2)}', sill=None, lod=False)
    lodzh = None
    if tip == 'lodzhia':
        n_l = 3 if W > 9.2 else 2; lw = n_l * 1.7; la = W * rng.choice([0.5, 0.4, 0.6]); lodzh = (la - lw / 2, la + lw / 2)
        for k in range(n_l): v.rect(m, '+z', lodzh[0] + k * 1.7, lodzh[0] + (k + 1) * 1.7, F0 + FH, F0 + FH + 2.7, arka, 0.03); v.rect(l, '+z', lodzh[0] + k * 1.7, lodzh[0] + (k + 1) * 1.7, F0 + FH, F0 + FH + 2.7, arka, 0.02)
        v.slab(m, '+z', lodzh[0], lodzh[1], F0 + FH - 0.1, F0 + FH + 0.95, 0.0, 0.25, wall, ref=3.0, py=cap)   # плътен парапет
    for f in range(floors):
        fy = F0 + f * FH
        vols = [(v, ('+z', '-z', '+x', '-x'))] if not (up and f == 1) else [(up, ('+z', '-z', '+x', '-x'))]
        for vv, sides in vols:
            for side in sides:
                if f == 0 and garaj and ((side == '-x' and gside < 0) or (side == '+x' and gside > 0)): continue
                pos = layout(vv.L(side), gap=2.8 if side in ('+z', '-z') else 3.2)
                for i, a in enumerate(pos):
                    if side == '+z' and f == 0 and abs(a - door_a) < 1.6: continue
                    if side == '+z' and lodzh and f == 1 and lodzh[0] - 0.9 < a < lodzh[1] + 0.9: continue
                    if side in ('+x', '-x') and i == 0 and len(pos) > 1 and rng.random() < 0.5: med_okno(vv, side, a, fy, False); continue
                    if side == '-z' and f == 0 and i == len(pos) // 2: otvor(m, l, vv, side, a, fy, 1.8, 2.3, arka, sill=None); continue   # арка към задния двор
                    med_okno(vv, side, a, fy)
                    if f == 1 and side == '+z' and rng.random() < 0.4:   # френски балкон (ковано желязо)
                        vv.slab(m, side, a - 0.9, a + 0.9, fy + 0.0, fy + 0.12, 0.0, 0.45, 'mzm_0', skip=''); vv.slab(m, side, a - 0.9, a + 0.9, fy + 0.12, fy + 1.0, 0.42, 0.45, 'par_metal', skip='ny', py='lam_1')
    # --- покривите
    top = ye
    if tip == 'kub' or tip == 'terasa':
        roof_flat(m, l, v, cap, wall, par=0.6 if tip == 'kub' else 1.0); top = v.y1 + 1.0
        if tip == 'terasa':   # терасата върху партера: теракотен под + стълбове на пергола
            petno(m, v.x0 + 0.25, v.x1 - 0.25, v.z0 + 0.25, v.z1 - 0.25, v.y1 + 0.06, 'teracota_pod')
            if rng.random() < 0.6: roof_hip(m, l, up, up.y1, rng.uniform(16, 20), 0.35, kan, 'lam_0', ridge_x=up.L('+z') >= up.L('+x'), soffit=wall); top = up.y1 + 2.0
            else: roof_flat(m, l, up, cap, wall, par=0.5); top = up.y1 + 0.5
            top = max(top, up.y1 + 0.5)
        else:   # покривна тераса на „куба“: теракотен под, пергола, стълбищна кула
            petno(m, v.x0 + 0.25, v.x1 - 0.25, v.z0 + 0.25, v.z1 - 0.25, v.y1 + 0.06, 'teracota_pod')
            kx0 = v.x0 + 0.25 if rng.random() < 0.5 else v.x1 - 2.65; kv = Vol(kx0, kx0 + 2.4, v.z0 + 0.25, v.z0 + 2.85, v.y1, v.y1 + 2.5)
            m.box(kv.x0, kv.x1, kv.y0, kv.y1, kv.z0, kv.z1, wall, ref=3.0, skip='ny', py='plosak'); l.box(kv.x0, kv.x1, kv.y0, kv.y1, kv.z0, kv.z1, wall, skip='ny', py='plosak')
            kv.rect(m, '+z', 0.7, 1.7, kv.y0, kv.y0 + 2.2, vr, 0.03); top = kv.y1
            px0, px1 = (kv.x1 + 0.6, v.x1 - 0.5) if kx0 < v.x0 + 1 else (v.x0 + 0.5, kv.x0 - 0.6); pz0, pz1 = v.z1 - 4.0, v.z1 - 0.6; yp = v.y1 + 2.4
            if px1 - px0 > 2.0:
                for (x, z) in ((px0, pz0), (px1, pz0), (px0, pz1), (px1, pz1)): m.box(x - 0.08, x + 0.08, v.y1 + 0.06, yp, z - 0.08, z + 0.08, 'strehi_drvo', skip='ny')
                for z in (pz0, pz1): m.box(px0 - 0.2, px1 + 0.2, yp, yp + 0.18, z - 0.06, z + 0.06, 'strehi_drvo')
                n_ = int((px1 - px0) / 0.5)
                for k in range(n_ + 1): x = px0 + (px1 - px0) * k / n_; m.box(x - 0.03, x + 0.03, yp + 0.18, yp + 0.3, pz0 - 0.3, pz1 + 0.3, 'strehi_drvo')
                for k in range(2): m.box(px0 + 0.2 + k * 1.2, px0 + 0.9 + k * 1.2, v.y1 + 0.06, v.y1 + 0.5, pz1 - 1.6, pz1 - 1.0, 'saksia', skip='ny', py='hrast')   # саксии
    else:
        pitch = rng.uniform(17, 22); R_ = roof_hip(m, l, v, ye, pitch, 0.4, kan, 'lam_0', ridge_x=W >= D, soffit=wall); top = R_['yr']
        komin(m, l, v.x0 + W * rng.choice([0.3, 0.7]), (v.z0 + v.z1) / 2 - 0.7, ye, top + 0.7, wall)
    # --- задна тераса с пергола (при керемидения покрив; при „куба“ перголата е на покрива)
    if tip in ('vila', 'lodzhia', 'terasa'):
        tw = min(W - 1.0, rng.uniform(4.0, 5.5)); tx0 = v.x0 + (W - tw) / 2; td = rng.uniform(2.6, 3.2); tz0 = v.z0 - td; yp = F0 + 2.6
        m.box(tx0, tx0 + tw, 0, F0, tz0, v.z0, 'kamak_med', ref=2.0, skip='ny', py='teracota_pod'); l.box(tx0, tx0 + tw, 0, F0, tz0, v.z0, 'teracota_pod', skip='ny')
        for x in (tx0 + 0.1, tx0 + tw - 0.1): m.box(x - 0.1, x + 0.1, F0, yp, tz0 + 0.05, tz0 + 0.25, wall, ref=3.0, skip='nypy')
        m.box(tx0, tx0 + tw, yp, yp + 0.2, tz0 + 0.05, tz0 + 0.25, 'strehi_drvo')
        n_ = int(tw / 0.6)
        for k in range(n_ + 1): x = tx0 + tw * k / n_; m.box(x - 0.04, x + 0.04, yp + 0.2, yp + 0.32, tz0 - 0.2, v.z0, 'strehi_drvo', skip='nz')
    # --- гаражът (дървена врата, плосък покрив)
    gv = None
    if garaj:
        gx0 = v.x0 - GW if gside < 0 else v.x1; gv = Vol(gx0, gx0 + GW, v.z1 - 6.2, v.z1 + 0.3, 0.0, 3.0)
        m.box(gv.x0, gv.x1, 0, 3.0, gv.z0, gv.z1, wall, ref=4.0, skip='nypy' + ('px' if gside < 0 else 'nx')); l.box(gv.x0, gv.x1, 0, 3.0, gv.z0, gv.z1, wall, skip='nypy')
        gv.rect(m, '+z', 0.45, GW - 0.45, 0.0, 2.3, 'garaj_2', 0.03); gv.rect(l, '+z', 0.45, GW - 0.45, 0.0, 2.3, 'garaj_2', 0.02)
        roof_flat(m, l, gv, cap, wall, par=0.4)
    # --- дворът: каменна ограда с бяла шапка, колони при входа, кипариси, саксии
    og = None
    if DVOR:
        trava(m, l, LW, LD); dx = v.x0 + door_a
        if gv: ax0, ax1, az = gv.x0 + 0.3, gv.x1 - 0.3, gv.z1
        else: ax0, ax1, az = ((v.x1 + 0.4, min(LW / 2 - 0.3, v.x1 + 3.2)) if gside > 0 else (max(-LW / 2 + 0.3, v.x0 - 3.2), v.x0 - 0.4)) + (v.z1 - 3.0,)
        if ax1 - ax0 < 2.3: ax0, ax1, az = (LW / 2 - 3.2, LW / 2 - 0.4, v.z1 + 0.2) if gside > 0 else (-LW / 2 + 0.4, -LW / 2 + 3.2, v.z1 + 0.2)
        for mm in (m, l): petno(mm, ax0, ax1, az, LD / 2, 0.04, 'paveta')
        petno(m, dx - 0.7, dx + 0.7, v.z1, LD / 2, 0.035, 'teracota_pod')
        og = rng.choice(['visoka', 'niska', 'visoka']) if OGR is None else ('visoka' if OGR == '1' else 'nyama')
        if og != 'nyama':
            H_o = rng.uniform(1.5, 1.8) if og == 'visoka' else 0.9
            ograda(m, l, LW, LD, [(ax0, ax1), (dx - 0.8, dx + 0.8)], H_o, 'kamak_med', post=None, th=0.15, sides='fsb', cap='mzm_0', ref=3.0)
            for x in (dx - 0.95, dx + 0.95, ax0 - 0.15, ax1 + 0.15): m.box(x - 0.2, x + 0.2, 0, H_o + 0.35, LD / 2 - 0.35, LD / 2 + 0.05, wall, ref=2.0, skip='ny', py='mzm_0')   # колоните на портите
        for k in range(rng.randint(1, 3)):   # кипариси покрай страничната/задната ограда
            x = rng.choice([-LW / 2 + 0.8, LW / 2 - 0.8]); z = rng.uniform(-LD / 2 + 1.0, v.z1 - 0.5)
            if ax0 - 0.8 < x < ax1 + 0.8: x = -x
            hh = rng.uniform(4.5, 6.5); cone(m, x, z, 0.2, 1.3, 0.55, 6, 'kiparis', down=True); cone(m, x, z, 1.3, hh, 0.55, 6, 'kiparis')
            l.box(x - 0.45, x + 0.45, 0.2, hh * 0.8, z - 0.45, z + 0.45, 'kiparis', skip='ny')
        for k in range(rng.randint(2, 4)):   # саксии до входа
            x = dx + rng.choice([-1, 1]) * rng.uniform(1.0, 2.0); z = v.z1 + rng.uniform(0.4, 1.0)
            if lodzh is None and tip == 'vila': z = pz + 0.3
            m.box(x - 0.25, x + 0.25, 0.02, 0.55, z - 0.25, z + 0.25, 'saksia', skip='ny', py='hrast'); m.box(x - 0.2, x + 0.2, 0.55, 0.95, z - 0.2, z + 0.2, 'hrast', ref=1.0, skip='ny')
    mat = bpy.data.materials.get('nash_kashti') or bpy.data.materials.new('nash_kashti')
    o0 = m.obj('LOD0', mat); o1 = l.obj('LOD1', mat)
    xs = (min(v.x0, gv.x0 if gv else 9e9), max(v.x1, gv.x1 if gv else -9e9)); zs = (v.z0, max(v.z1, gv.z1 if gv else -9e9))
    return o0, o1, meta_of(f'kashta_sredizemnomorski_{seed:02d}', 'sredizemnomorski', tip, seed, LW, LD, xs, zs, top + 0.7, (v.x0 + door_a, v.z1), floors,
                           fasada=wall, pokriv='plosak' if flat else kan, kapaci=['sini', 'zeleni', 'kafyavi'][shc], garaj=1 if garaj else 0, ograda=og)

# източноевропейските 01–10: (тип, сийд) — 01–03 са пилотните (същата геометрия)
IZT = {1: ('edin_etazh', 1), 2: ('dva_etazha', 2), 3: ('dva_tavan_garaj', 3), 4: ('edin_etazh', 4), 5: ('selo', 5), 6: ('dva_etazha', 6), 7: ('dva_tavan_garaj', 7), 8: ('dva_etazha', 4), 9: ('selo', 9), 10: ('edin_etazh', 10)}
def kashta_stil(stil, nn):
    if stil == 'amerikanski': return kashta_am(nn)
    if stil == 'sredizemnomorski': return kashta_med(nn)
    tip, sd = IZT[nn]; o0, o1, meta = kashta(tip, sd); meta.update(name=f'kashta_iztochnoevr_{nn:02d}', stil='iztochnoevr'); return o0, o1, meta

# ================================================================== материал (за прегледа в Blender) и износ
def setup_mat(night=False):
    mat = bpy.data.materials['nash_kashti']; mat.use_nodes = True; nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    base = os.path.splitext(AJ)[0]
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(base + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(base + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; bs.inputs['Emission Strength'].default_value = 0.0
    return bs

def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def export(o, path):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')

def render(o0, name, rdir, meta):
    os.makedirs(rdir, exist_ok=True); sc = bpy.context.scene; bs = setup_mat()
    ok = False
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; ok = True; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 640, 480; sc.render.film_transparent = False
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    Lm = max(meta['lot']) * 1.0
    views = {'34': ((Lm * 1.1, -Lm * 1.3, Lm * 1.0), Lm * 1.45), 'profil': ((Lm * 2.0, 0, meta['h'] * 0.45), Lm * 1.05), 'gore': ((0, 0, 40), Lm * 1.4)}
    for tod in ('den', 'nosht'):
        if tod == 'den': bg.inputs[0].default_value = (0.75, 0.82, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); bs.inputs['Emission Strength'].default_value = 0.0
        else: bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); bs.inputs['Emission Strength'].default_value = 2.5
        for vn, (pos, scale) in views.items():
            if f'{vn}_{tod}' not in VIEWS: continue
            cam.location = pos; tgt = Vector((0, 0, meta['h'] * (0.3 if vn != 'gore' else 0)))
            d = tgt - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if vn != 'gore' else (0, 0, 0)
            cam.data.ortho_scale = scale
            sc.render.filepath = os.path.join(rdir, f'{name}_{vn}_{tod}.png'); bpy.ops.render.render(write_still=True)
    print('render', name, 'engine', sc.render.engine)

info = []
for tip, seed in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o0, o1, meta = (kashta_stil(tip, seed) if tip in STILOVE else kashta(tip, seed)); name = meta['name']
    meta.update(tris=tris(o0), lod1=tris(o1))
    export(o0, os.path.join(OUT, name + '.glb')); export(o1, os.path.join(OUT, name + '_lod1.glb'))
    if REND:
        o1.hide_render = True; render(o0, name, REND, meta)
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'kashti.json')), 'w'), ensure_ascii=False, indent=1)
