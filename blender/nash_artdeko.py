# НАШИТЕ АРТ ДЕКО сгради за Ню Йорк („Строителна империя“) — по ~/Documents/Games/shared/3D_STANDART.md.
# Обикновени сгради в духа на 20-те/30-те (НЕ забележителности), измислени имена. Гледат се отвисоко → детайлът е в атласа
# (nash_atlas_artdeko.py: пиластри, шеврони, зигзаг, фризове, слънчеви лъчи); геометрията дава силуета: стъпаловидни отстъпи,
# вертикални ребра, ъглови пиластри-кулички, корони (дъги с лъчи / зикурат с медна пирамида / осмоъгълен фенер / ребра), шпилове, портали.
# Един материал (атлас + нощна карта; в играта MeshStandardMaterial + emissiveMap, userData.winK ≈ 1.4).
# Мерки в метри, Y нагоре, лицето (порталът) към +Z, основата в (0,0,0). Изход: <име>.glb (обект LOD0) + <име>_lod1.glb (обект LOD1).
#   blender -b --factory-startup --python nash_artdeko.py -- --atlas out/atlas_artdeko.json --out out/artdeko [--jobs all|avrora,lumen] [--seed 1]
#       [--json artdeko.json] [--render out/artdeko/render --views 34_den,34_nosht]
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo as G
from ulica_geo import T

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV else d
AJ = arg('--atlas', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'atlas_artdeko.json')); OUT = arg('--out', 'out/artdeko')
REND = arg('--render'); VIEWS = arg('--views', '34_den,34_nosht').split(','); SEED = int(arg('--seed', '1'))
A = json.load(open(AJ)); os.makedirs(OUT, exist_ok=True)

# ================================================================== мрежа: един материал, UV в атласа
def uvp(cell, u, v):
    U0, U1, V0, V1 = G.uvr(cell); return (U0 + (U1 - U0) * u, V0 + (V1 - V0) * v)
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def face(s, pts, uvs):
        vs = [s.bm.verts.new(T(p)) for p in pts]; f = s.bm.faces.new(vs)
        for lp, uv in zip(f.loops, uvs): lp[s.uv].uv = uv
    def q(s, pts, cell, u0=0, u1=1, v0=0, v1=1):   # pts: долу-ляво, долу-дясно, горе-дясно, горе-ляво (гледано отвън)
        s.face(pts, [uvp(cell, u0, v0), uvp(cell, u1, v0), uvp(cell, u1, v1), uvp(cell, u0, v1)])
    def obj(s, name):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.001)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(MAT)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# страна на правоъгълник: посока по дължината d и външна нормала n (в равнината x, z на three)
FR = {'+z': ((1, 0), (0, 1)), '+x': ((0, -1), (1, 0)), '-z': ((-1, 0), (0, -1)), '-x': ((0, 1), (-1, 0))}
def P(c, side, a, off, y):
    d, n = FR[side]; return (c[0] + d[0] * a + n[0] * off, y, c[1] + d[1] * a + n[1] * off)
def half(side, hw, hd): return (hw, hd) if side in ('+z', '-z') else (hd, hw)   # (половин дължина, отстояние)

def wall(b, c, side, a0, a1, off, y0, y1, cell, mw=12.0, mh=24.0):
    # стена с повтарящ се модул mw × mh (м); None → разтегнато. Модулът започва от a0 / y0 (пиластър на ъгъла).
    def cuts(L, m):
        if not m: return [(0, L, 0, 1)]
        out = []; s = 0.0
        while s < L - 1e-4:
            k = math.floor(s / m + 1e-6); e = min(L, (k + 1) * m); out.append((s, e, s / m - k, s / m - k + (e - s) / m)); s = e
        return out
    for s0, s1, u0, u1 in cuts(a1 - a0, mw):
        for t0, t1, v0, v1 in cuts(y1 - y0, mh):
            b.q([P(c, side, a0 + s0, off, y0 + t0), P(c, side, a0 + s1, off, y0 + t0), P(c, side, a0 + s1, off, y0 + t1), P(c, side, a0 + s0, off, y0 + t1)], cell, u0, u1, v0, v1)
def walls4(b, c, hw, hd, y0, y1, cell, mw=12.0, mh=24.0, front=None):
    for sd in FR:
        L, off = half(sd, hw, hd); wall(b, c, sd, -L, L, off, y0, y1, (front if (front and sd == '+z') else cell), mw, mh)
def top(b, c, hw, hd, y, cell, tile=None):
    x0, x1, z0, z1 = c[0] - hw, c[0] + hw, c[1] - hd, c[1] + hd
    if not tile: b.q([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], cell); return
    nx, nz = max(1, round(2 * hw / tile)), max(1, round(2 * hd / tile))
    for i in range(nx):
        for j in range(nz):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx; za, zb = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            b.q([(xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za)], cell)
def box(b, c, hw, hd, y0, y1, cell, topc=None, skip=(), mw=None, mh=None, front=None):
    for sd in FR:
        if sd in skip: continue
        L, off = half(sd, hw, hd); wall(b, c, sd, -L, L, off, y0, y1, front if (front and sd == '+z') else cell, mw, mh)
    if topc is not False: top(b, c, hw, hd, y1, topc or cell)
def parapet(b, c, hw, hd, y, h, cell, t=0.45):   # бордът на отстъпа: външна стена (продължение на фасадата), вътрешна, горен ръб
    for sd in FR:
        L, off = half(sd, hw, hd); wall(b, c, sd, -L, L, off, y, y + h, cell, None, None)
        # вътрешната страна гледа навътре: обратен ред
        p = [P(c, sd, L - t, off - t, y), P(c, sd, -L + t, off - t, y), P(c, sd, -L + t, off - t, y + h), P(c, sd, L - t, off - t, y + h)]; b.q(p, cell)
        b.q([P(c, sd, -L, off, y + h), P(c, sd, L, off, y + h), P(c, sd, L - t, off - t, y + h), P(c, sd, -L + t, off - t, y + h)], cell)
def fins(b, c, hw, hd, y0, y1, cell, step, w=0.9, dep=0.55, sides=('+z', '+x', '-z', '-x'), mid=None):
    # вертикални ребра по фасадата (на границите на осите), излизат dep м
    for sd in sides:
        L, off = half(sd, hw, hd); n = int(round(2 * L / step)); y0_ = y0
        for k in range(1, n):
            a = -L + k * step
            pa, pb = a - w / 2, a + w / 2; y0 = y0_
            if mid and sd == '+z' and abs(a) < mid[0]: y0 = mid[1]   # над портала ребрата започват по-високо
            b.q([P(c, sd, pa, off + dep, y0), P(c, sd, pb, off + dep, y0), P(c, sd, pb, off + dep, y1), P(c, sd, pa, off + dep, y1)], cell)
            b.q([P(c, sd, pb, off + dep, y0), P(c, sd, pb, off, y0), P(c, sd, pb, off, y1), P(c, sd, pb, off + dep, y1)], cell, 0, 0.25)
            b.q([P(c, sd, pa, off, y0), P(c, sd, pa, off + dep, y0), P(c, sd, pa, off + dep, y1), P(c, sd, pa, off, y1)], cell, 0, 0.25)
            b.q([P(c, sd, pa, off + dep, y1), P(c, sd, pb, off + dep, y1), P(c, sd, pb, off, y1), P(c, sd, pa, off, y1)], cell, 0, 0.25, 0.9, 1)
def pinnacles(b, c, hw, hd, y0, y1, cell, s=1.2, out=0.35):   # ъгловите пиластри-кулички (осветени отдолу нощем)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(b, (c[0] + sx * (hw - s + out), c[1] + sz * (hd - s + out)), s, s, y0, y1, cell, mw=None, mh=None)
def band(b, c, hw, hd, y0, y1, cell, out=0.35, topc=None):   # фриз/корниз около сградата (излиза out м)
    walls4(b, c, hw + out, hd + out, y0, y1, cell, 12.0, None)
    for sd in FR:   # горен и долен ръб на издадената част
        L, off = half(sd, hw + out, hd + out); Li, oi = half(sd, hw, hd)
        b.q([P(c, sd, -L, off, y1), P(c, sd, L, off, y1), P(c, sd, Li, oi, y1), P(c, sd, -Li, oi, y1)], topc or cell, 0, 1, 0.9, 1)
        b.q([P(c, sd, -Li, oi, y0), P(c, sd, Li, oi, y0), P(c, sd, L, off, y0), P(c, sd, -L, off, y0)], topc or cell, 0, 1, 0, 0.1)
def arch(b, c, side, a_c, off, W, y0, cell, back, dep=0.4, n=8):
    # плоча с дъга отгоре (слънчеви лъчи): W × W (правоъгълник W/2 + полукръг с радиус W/2), лицето — клетката cell (UV по положение)
    R = W / 2; prof = [(-R, 0.0), (R, 0.0)] + [(R * math.cos(math.pi * k / n), R + R * math.sin(math.pi * k / n)) for k in range(n + 1)]
    fr = [P(c, side, a_c + a, off + dep / 2, y0 + y) for a, y in prof]; bk = [P(c, side, a_c + a, off - dep / 2, y0 + y) for a, y in prof]
    b.face(fr, [uvp(cell, (a + R) / W, y / W) for a, y in prof])
    b.face(list(reversed(bk)), [uvp(cell, 1 - (a + R) / W, y / W) for a, y in reversed(prof)] if back == cell else [uvp(back, (a + R) / W, y / W) for a, y in reversed(prof)])
    for i in range(1, len(prof)):   # ръбът (без дъното): ребрата p_i → p_i+1 по реда на лицето
        p0, p1 = i, (i + 1) % len(prof)
        b.q([fr[p0], bk[p0], bk[p1], fr[p1]], 'gl_stoman')
def pyramid(b, c, hw, hd, y0, h, cell):
    ap = (c[0], y0 + h, c[1])
    for sd in FR:
        L, off = half(sd, hw, hd); b.face([P(c, sd, -L, off, y0), P(c, sd, L, off, y0), ap], [uvp(cell, 0, 0), uvp(cell, 1, 0), uvp(cell, 0.5, 1)])
def prism(b, c, r, y0, y1, n, cell, rot=None, mh=None, mw=None):   # правилна призма (осмоъгълник), стените с клетката
    rot = math.pi / n if rot is None else rot; pts = [(c[0] + r * math.cos(rot - 2 * math.pi * k / n), c[1] + r * math.sin(rot - 2 * math.pi * k / n)) for k in range(n)]
    # обхождане по часовника отгоре (−ъгъл) → нормалите навън (както при правоъгълника)
    for k in range(n):
        x0, z0 = pts[k]; x1, z1 = pts[(k + 1) % n]
        b.q([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], cell)
    return pts
def cone(b, c, r0, y0, r1, y1, n, cell, rot=None, v=(0, 1)):   # пресечен конус (r1=0 → връх)
    rot = math.pi / n if rot is None else rot
    for k in range(n):
        a0, a1 = rot - 2 * math.pi * k / n, rot - 2 * math.pi * (k + 1) / n
        p = [(c[0] + r0 * math.cos(a0), y0, c[1] + r0 * math.sin(a0)), (c[0] + r0 * math.cos(a1), y0, c[1] + r0 * math.sin(a1))]
        if r1 <= 1e-4: b.face(p + [(c[0], y1, c[1])], [uvp(cell, k / n, v[0]), uvp(cell, (k + 1) / n, v[0]), uvp(cell, (k + 0.5) / n, v[1])])
        else: b.q(p + [(c[0] + r1 * math.cos(a1), y1, c[1] + r1 * math.sin(a1)), (c[0] + r1 * math.cos(a0), y1, c[1] + r1 * math.sin(a0))], cell, k / n, (k + 1) / n, v[0], v[1])
def disc(b, c, r, y, n, cell, rot=None):
    rot = math.pi / n if rot is None else rot; ang = [rot - 2 * math.pi * k / n for k in range(n)]   # по часовника отгоре → нормала нагоре
    b.face([(c[0] + r * math.cos(a), y, c[1] + r * math.sin(a)) for a in ang], [uvp(cell, 0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in ang])
def spire(b, c, y0, h, r=1.2, n=6):   # шпил: барабан + игла (светещ връх нощем — горе в клетката)
    cone(b, c, r * 1.6, y0, r * 1.2, y0 + h * 0.12, n, 'shpil', v=(0, 0.2)); top_ = y0 + h * 0.12
    cone(b, c, r * 1.2, top_, r * 0.55, top_ + h * 0.3, n, 'shpil', v=(0.2, 0.55)); cone(b, c, r * 0.55, top_ + h * 0.3, 0, y0 + h, n, 'shpil', v=(0.55, 1))

def portal(b, st, c, hd, W=12.0, H=12.0, name=None, dep=1.2):   # високият портал отпред (+z): кутия с портала, табелата с името, стъпаловидно увенчание
    z = c[1] + hd; pc = (c[0], z + dep / 2)
    box(b, pc, W / 2, dep / 2, 0.0, H, f'gl_{st}', topc=f'gl_{st}', skip=('-z',), front=f'portal_{st}')
    if name: box(b, (c[0], z + dep / 2), W * 0.42, dep / 2 - 0.05, H, H + 1.6, 'tamen', topc=f'gl_{st}', skip=('-z',), front=f'ime_{name}')
    box(b, (c[0], z + dep / 2 - 0.2), W * 0.22, dep / 2 - 0.25, H + (1.6 if name else 0), H + (3.0 if name else 1.4), f'kr_{st}', skip=('-z',))

AV = []   # позиции (three) на авиационните светлини → отделни обекти avia_<n> (играта ги кара да мигат)
def avia(p): AV.append(p)
def neon(b, c, hw, hd, y, cell, h=0.3, out=0.06):   # неонова лента по горния ръб на борда (нощем свети, маска B)
    for sd in FR:
        L, off = half(sd, hw + out, hd + out); wall(b, c, sd, -L, L, off, y, y + h, cell, 4.0, None)
def antenna(b, c, y, h, r=0.45):   # мачта с червени светлини (по средата и на върха)
    cone(b, c, r, y, r * 0.35, y + h * 0.6, 4, 'shpil', rot=math.pi / 4, v=(0.2, 0.6)); cone(b, c, r * 0.35, y + h * 0.6, 0.05, y + h, 4, 'shpil', rot=math.pi / 4, v=(0.6, 0.95))
    avia((c[0], y + h + 0.3, c[1])); avia((c[0] + r * 0.6, y + h * 0.55, c[1]))
    return y + h
# ================================================================== тяло: отстъпи (tiers), партер, фриз, ребра, кулички
def body(b, l1, st, tiers, base_h=9.0, fin_step=6.0, pin=True, name=None, frieze='friz_shev', portal_w=12.0, neon_c=None, avia_tiers=False):
    # tiers: [(w, d, y_top)], всяка следваща — по-малка; връща (hw, hd, y) на последната
    c = (0.0, 0.0); y = 0.0
    for i, (w, d, yt) in enumerate(tiers):
        hw, hd = w / 2, d / 2
        if i == 0:
            walls4(b, c, hw, hd, 0.0, base_h, f'baza_{st}', 12.0, None)
            walls4(b, c, hw, hd, base_h, yt, f'fas_{st}_a', 12.0, 24.0)
            band(b, c, hw, hd, base_h - 0.2, base_h + 1.0, frieze, 0.35, f'gl_{st}')
            portal(b, st, c, hd, portal_w, base_h + 3.0, name)
            # LOD1: без партера/фриза — фасадата отдолу догоре (модул 36 × 72 м), партерът — отделна лента
            walls4(l1, c, hw, hd, 0.0, base_h, f'baza_{st}', 12.0, None); walls4(l1, c, hw, hd, base_h, yt, f'lod_{st}', 36.0, 72.0)
        else:
            walls4(b, c, hw, hd, y, yt, f'fas_{st}_b' if i % 2 else f'fas_{st}_a', 12.0, 24.0); walls4(l1, c, hw, hd, y, yt, f'lod_{st}', 36.0, 72.0)
        if fin_step: fins(b, c, hw, hd, (base_h + 1.0) if i == 0 else y, yt + 0.6, f'pil_{st}', fin_step, mid=(portal_w / 2 + 0.5, base_h + 6.2) if i == 0 else None)
        last = i == len(tiers) - 1
        nxt = tiers[i + 1] if not last else None
        top(b, c, hw, hd, yt, 'terasa' if not last else 'pokriv', tile=None); top(l1, c, hw, hd, yt, 'terasa' if not last else 'pokriv')
        parapet(b, c, hw, hd, yt, 1.2, f'gl_{st}')
        if neon_c: neon(b, c, hw, hd, yt + 0.85, neon_c)
        if avia_tiers and i >= len(tiers) - 2: [avia((sx * (hw + 0.2), yt + 1.6, sz * (hd + 0.2))) for sx in (-1, 1) for sz in (-1, 1)]
        if pin and (not last or pin == 'all'): pinnacles(b, c, hw, hd, yt - 6.0, yt + 3.5, f'kr_{st}')
        y = yt
    return hw, hd, y

# ================================================================== короните
def crown_luchi(b, l1, c, hw, y, metal='st', steps=3, sp=16.0):   # стъпаловидни дъги със слънчеви лъчи + шпил
    # всяко стъпало: кутия до пети на дъгите + 4 дъги (широки колкото кутията → срещат се в ъглите); следващото — върху кутията
    cell = f'luchi_{metal}'; W = 2 * hw; yk = y; core = 'gl_stoman' if metal == 'st' else 'med'
    for k in range(steps):
        Wa = W * (1 - 0.24 * k); ha = Wa / 2
        box(b, c, ha, ha, yk, yk + ha, core, topc=core, mw=None, mh=None)
        for sd in FR: arch(b, c, sd, 0.0, ha, Wa, yk, cell, cell, dep=0.5)
        if k == 0: box(l1, c, ha, ha, yk, yk + Wa, cell, topc=core, mw=None, mh=None)
        ytop = yk + Wa; yk += ha
    spire(b, c, ytop - 1.0, sp + 1.0, r=0.9); cone(l1, c, 1.2, y + W, 0, ytop + sp, 4, 'shpil', rot=math.pi / 4)
    return ytop + sp
def crown_zikurat(b, l1, st, c, hw, y, steps=3, dh=5.0, pyr=10.0, fin=4.0):
    w = hw
    for k in range(steps):
        w -= 1.5; box(b, c, w, w, y, y + dh, f'kr_{st}', topc='terasa', mw=12.0, mh=None); y += dh
    box(l1, c, hw - 1.5, hw - 1.5, y - steps * dh, y, f'kr_{st}', topc='terasa', mw=None, mh=None)
    pyramid(b, c, w, w, y, pyr, 'med'); pyramid(l1, c, w, w, y, pyr, 'med')
    spire(b, c, y + pyr - 1.0, fin + 1.0, r=0.4, n=4)
    return y + pyr + fin
def crown_fenjer(b, l1, st, c, r, y, sp=12.0):   # осмоъгълен фенер в две нива + медно куполче + шпил
    prism(b, c, r, y, y + 12.0, 8, f'kr_{st}'); disc(b, c, r, y + 12.0, 8, 'terasa')
    prism(b, c, r * 0.72, y + 12.0, y + 20.0, 8, 'luchi_med'); cone(b, c, r * 0.8, y + 20.0, r * 0.7, y + 20.6, 8, 'med', v=(0, 0.1))
    cone(b, c, r * 0.7, y + 20.6, r * 0.42, y + 25.0, 8, 'med', v=(0.1, 0.7)); cone(b, c, r * 0.42, y + 25.0, 0, y + 28.0, 8, 'med', v=(0.7, 1))
    for k in range(8):   # осемте ребра-кулички около фенера
        a = math.pi / 8 - 2 * math.pi * k / 8; p = (c[0] + (r + 0.4) * math.cos(a), c[1] + (r + 0.4) * math.sin(a))
        box(b, p, 0.6, 0.6, y, y + 15.0, f'kr_{st}', mw=None, mh=None)
    spire(b, c, y + 27.0, sp, r=0.5)
    prism(l1, c, r, y, y + 20.0, 8, f'kr_{st}'); cone(l1, c, r * 0.8, y + 20.0, 0, y + 28.0, 8, 'med'); cone(l1, c, 0.6, y + 27.0, 0, y + 27.0 + sp, 4, 'shpil')
    return y + 27.0 + sp
def crown_rebra(b, l1, st, c, hw, hd, y, fh=10.0, step=3.0, mast=8.0):   # ребра над борда, осветени отдолу; в средата — стъпаловидна надстройка с дъга
    for sd in FR:
        L, off = half(sd, hw, hd); n = int(round(2 * L / step))
        for k in range(1, n):
            a = -L + k * step; hgt = fh * (0.55 + 0.45 * math.cos((a / L) * math.pi / 2))   # по-високи в средата → корона
            box(b, P(c, sd, a, off - 0.3, 0)[0::2], 0.45 if sd in ('+z', '-z') else 0.3, 0.3 if sd in ('+z', '-z') else 0.45, y, y + hgt, f'kr_{st}', mw=None, mh=None)
    box(b, c, hw * 0.55, hd * 0.55, y, y + fh * 0.8, f'kr_{st}', topc='pokriv', mw=12.0, mh=None)
    arch(b, c, '+z', 0.0, hd * 0.55, hw * 1.0, y + fh * 0.8 - hw * 0.3, 'luchi_med', 'luchi_med', dep=0.5)
    arch(b, c, '-z', 0.0, hd * 0.55, hw * 1.0, y + fh * 0.8 - hw * 0.3, 'luchi_med', 'luchi_med', dep=0.5)
    ytop = y + fh * 0.8 - hw * 0.3 + hw
    cone(b, c, 0.25, ytop, 0.1, ytop + mast, 4, 'shpil')
    box(l1, c, hw, hd, y, y + fh * 0.8, f'kr_{st}', topc='pokriv', mw=None, mh=None)
    return max(ytop + mast, y + fh)

# ================================================================== 8-те сгради (измислени имена)
def b_avrora():   # 322 м, варовик, 4 отстъпа, стъпаловидни стоманени дъги с лъчи + шпил
    b, l1 = B(), B(); st = 'kamak'
    hw, hd, y = body(b, l1, st, [(48, 42, 21), (39, 33, 132), (33, 27, 208), (24, 21, 256), (18, 15, 284)], name='avrora', neon_c='neon_zl', avia_tiers=True)
    h = crown_luchi(b, l1, (0, 0), 7.5, y, 'st', 3, 16.0); avia((0, h + 0.3, 0))
    return b, l1, dict(rol='kula', st=st, w=0, d=0, h=h, floors=2 + round((284 - 9) / 4), zamenq='sky/nydeco.glb')
def b_merkur():   # ~260 м, кафява тухла, зикурат с медна пирамида
    b, l1 = B(), B(); st = 'tuhla_k'
    hw, hd, y = body(b, l1, st, [(45, 39, 25), (36, 30, 100), (30, 27, 168), (24, 24, 212), (18, 18, 232)], name='merkur', frieze='friz_shev', neon_c='neon_zl', avia_tiers=True)
    h = crown_zikurat(b, l1, st, (0, 0), hw, y, 3, 5.0, 11.0, 0.0); h = antenna(b, (0, 0), h - 1.0, 16.0); cone(l1, (0, 0), 0.4, h - 16.0, 0, h, 4, 'shpil')
    return b, l1, dict(rol='kula', st=st, w=0, d=0, h=h, floors=2 + round((232 - 9) / 4), zamenq='sky/decomall.glb')
def b_orfey():   # ~215 м, светъл пясъчник, осмоъгълен фенер с медно куполче
    b, l1 = B(), B(); st = 'krem'
    hw, hd, y = body(b, l1, st, [(36, 36, 96), (30, 30, 150), (21, 21, 176)], name='orfey', frieze='friz_med', neon_c='neon_sin', avia_tiers=True)
    h = crown_fenjer(b, l1, st, (0, 0), 8.0, y, 12.0); avia((0, h + 0.3, 0))
    return b, l1, dict(rol='kula', st=st, w=36 + 2.4, d=36 + 2.4, h=h, floors=2 + round((176 - 9) / 4), zamenq='sky/nydeco.glb')
def b_halkion():   # ~165 м, червена тухла, ребра-корона, осветени отдолу
    b, l1 = B(), B(); st = 'tuhla_c'
    hw, hd, y = body(b, l1, st, [(39, 36, 17), (30, 27, 112), (27, 24, 140), (21, 18, 152)], name='halkion', frieze='friz_zig', neon_c='neon_roz', avia_tiers=True)
    h = crown_rebra(b, l1, st, (0, 0), hw, hd, y + 1.2, 10.0, 3.0, 8.0); avia((0, h + 0.3, 0))
    return b, l1, dict(rol='kula', st=st, w=0, d=0, h=h, floors=2 + round((152 - 9) / 4), zamenq='sky/brickgoth.glb')
def b_lumen():   # 20 ет. (~89 м), варовик; горе — отстъп + павилион с медна дъга
    b, l1 = B(), B(); st = 'kamak'
    hw, hd, y = body(b, l1, st, [(30, 24, 81), (24, 18, 89)], fin_step=6.0, name='lumen', pin=True, neon_c='neon_zl')
    box(b, (0, 0), 6.0, 4.5, y, y + 5.0, f'kr_{st}', topc='terasa', mw=12.0, mh=None); arch(b, (0, 0), '+z', 0.0, 4.5, 9.0, y + 5.0 - 4.0, 'luchi_med', 'luchi_med')
    box(l1, (0, 0), 6.0, 4.5, y, y + 5.0, f'kr_{st}', topc='terasa')
    return b, l1, dict(rol='ulichna', st=st, w=30 + 2.4, d=24 + 2.4, h=y + 10.0, floors=20, zamenq='ny/tenement-2.glb')
def b_kalvert():   # 14 ет. (~57 м), кафява тухла, стъпаловиден гребен в средата отпред, ъглови кулички
    b, l1 = B(), B(); st = 'tuhla_k'
    hw, hd, y = body(b, l1, st, [(27, 21, 57)], fin_step=6.0, name='kalvert', pin='all')
    for k, (w, h) in enumerate(((5.0, 4.0), (3.4, 7.0), (1.8, 9.5))):
        box(b, (0, hd - 1.2), w, 1.2, y, y + h, f'kr_{st}', topc=f'gl_{st}', mw=None, mh=None)
    box(l1, (0, hd - 1.2), 5.0, 1.2, y, y + 7.0, f'kr_{st}', topc=f'gl_{st}')
    return b, l1, dict(rol='ulichna', st=st, w=27 + 2.4, d=21 + 2.4, h=y + 9.5, floors=14, zamenq='ny/tenement-1.glb')
def b_vesta():   # 10 ет. (~41 м), червена тухла, зигзаг-фриз под корниза, малък гребен
    b, l1 = B(), B(); st = 'tuhla_c'
    hw, hd, y = body(b, l1, st, [(24, 18, 41)], fin_step=0, name='vesta', frieze='friz_zig', pin=False)
    band(b, (0, 0), hw, hd, y - 2.4, y - 1.2, 'friz_zig', 0.3, f'gl_{st}')
    box(b, (0, hd - 1.0), 4.5, 1.0, y, y + 3.5, f'kr_{st}', topc=f'gl_{st}', mw=None, mh=None); box(b, (0, hd - 1.0), 2.4, 1.0, y + 3.5, y + 5.5, f'kr_{st}', topc=f'gl_{st}', mw=None, mh=None)
    box(l1, (0, hd - 1.0), 4.5, 1.0, y, y + 3.5, f'kr_{st}', topc=f'gl_{st}')
    return b, l1, dict(rol='ulichna', st=st, w=24 + 2.4, d=18 + 2.4, h=y + 5.5, floors=10, zamenq='ny/tenement-1.glb')
def b_sorel():   # 8 ет. (~33 м), светъл пясъчник, медна шатра в средата, дъга над портала
    b, l1 = B(), B(); st = 'krem'
    hw, hd, y = body(b, l1, st, [(21, 18, 33)], fin_step=3.0, name='sorel', frieze='friz_med', pin='all', neon_c='neon_sin')
    box(b, (0, 0), 4.5, 4.5, y, y + 3.0, f'kr_{st}', topc=False, mw=None, mh=None); pyramid(b, (0, 0), 4.5, 4.5, y + 3.0, 5.0, 'med')
    box(l1, (0, 0), 4.5, 4.5, y, y + 3.0, f'kr_{st}', topc=False); pyramid(l1, (0, 0), 4.5, 4.5, y + 3.0, 5.0, 'med')
    return b, l1, dict(rol='ulichna', st=st, w=21 + 2.4, d=18 + 2.4, h=y + 8.0, floors=8, zamenq='ny/tenement-3.glb')
JOBS = {'avrora': b_avrora, 'merkur': b_merkur, 'orfey': b_orfey, 'halkion': b_halkion, 'lumen': b_lumen, 'kalvert': b_kalvert, 'vesta': b_vesta, 'sorel': b_sorel}

# ================================================================== материал (за прегледа), износ, рендер
def make_mat():
    global MAT
    MAT = bpy.data.materials.new('nash_artdeko'); MAT.use_nodes = True; nt = MAT.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    base = os.path.splitext(AJ)[0]
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(base + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(base + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; bs.inputs['Emission Strength'].default_value = 0.0
    MAT.use_backface_culling = True   # прегледът реже задните лица като в играта → обърнатите нормали се виждат като дупки
    return bs
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def flipped(o):   # дял на лицата с нормала към центъра (грубо: по хоризонтала спрямо оста на сградата) — за проверка
    bad = 0; tot = 0
    for p in o.data.polygons:
        c = p.center; n = p.normal
        if abs(n.z) > 0.7: bad += (n.z < 0 and c.z > 0.5); tot += 1; continue
        r = Vector((c.x, c.y, 0)); tot += 1
        if r.length > 1.0 and Vector((n.x, n.y, 0)).dot(r) < -0.2 * r.length: bad += 1
    return round(100.0 * bad / max(1, tot), 1)
def avia_objs():   # малки кубчета 0,7 м с клетката 'avia' (червено, нощем свети) — отделни обекти avia_<n>
    out = []
    for k, p in enumerate(AV):
        b = B(); box(b, (p[0], p[2]), 0.35, 0.35, p[1] - 0.35, p[1] + 0.35, 'avia', mw=None, mh=None); o = b.obj(f'avia_{k}')
        out.append(o)
    return out
def export(o, path, extra=()):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); [e.select_set(True) for e in extra]; bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
def render(o0, name, rdir, meta, bs):
    os.makedirs(rdir, exist_ok=True); sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 480, 640; sc.render.film_transparent = False
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    H = meta['h']; Wm = max(meta['w'], meta['d'])
    for tod in ('den', 'nosht'):
        if f'34_{tod}' not in VIEWS: continue
        if tod == 'den': bg.inputs[0].default_value = (0.75, 0.82, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); bs.inputs['Emission Strength'].default_value = 0.0
        else: bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); bs.inputs['Emission Strength'].default_value = 2.0
        D = max(H, Wm) * 2.0; tgt = Vector((0, 0, H * 0.5)); pos = tgt + Vector((D * 0.55, -D * 0.75, D * 0.45))
        cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = max(H * 1.12, Wm * 2.6)
        sc.render.filepath = os.path.join(rdir, f'{name}_34_{tod}.png'); bpy.ops.render.render(write_still=True)

info = []
sel = list(JOBS) if arg('--jobs', 'all') == 'all' else arg('--jobs').split(',')
for key in sel:
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A); random.seed(SEED); bs = make_mat()
    AV.clear(); b, l1, meta = JOBS[key](); name = f'artdeko_{meta["rol"]}_{key}'
    o0 = b.obj('LOD0'); o1 = l1.obj('LOD1'); av = avia_objs()
    bb = [o0.matrix_world @ Vector(v) for v in o0.bound_box]; ext = lambda i: max(v[i] for v in bb) - min(v[i] for v in bb)   # реалният обем (Blender: x, −z three, y нагоре)
    meta = dict(name=name, rol=meta['rol'], w=round(ext(0), 1), d=round(ext(1), 1), h=round(ext(2), 1), floors=meta['floors'], tris=tris(o0), lod1=tris(o1),
                stil=meta['st'], zamenq=meta['zamenq'], obratni_pct=flipped(o0))
    meta['avia'] = len(av); meta['avia_tris'] = sum(tris(a) for a in av)
    export(o0, os.path.join(OUT, name + '.glb'), av); export(o1, os.path.join(OUT, name + '_lod1.glb'), av)
    if REND: o1.hide_render = True; render(o0, name, REND, meta, bs)
    info.append(meta); print('OK', json.dumps(meta, ensure_ascii=False))
json.dump(info, open(os.path.join(OUT, arg('--json', 'artdeko.json')), 'w'), ensure_ascii=False, indent=1)
