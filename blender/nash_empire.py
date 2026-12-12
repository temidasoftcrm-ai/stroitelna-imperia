# НАШИЯТ ЕМПАЙЪР СТЕЙТ (11.12.2026) — вместо Meshy модела (160 000 △). Истински пропорции: основа 129 × 62 м, 102 етажа, покрив 320 м (86-и ет.),
# мачта до 381 м, антена до 443 м. Дългата страна по X (както assets/heavy/lm/empire3.glb), главният вход откъм +X (авенюто), странични входове ±Z.
# Метри, Y нагоре, основата на y = 0, центърът в (0, 0). Един материал + атлас (nash_atlas_empire.py). Без надписи.
#   blender -b --factory-startup --python nash_empire.py -- [--out out/empire] [--render]
# Изход: empire_nash.glb (LOD0), empire_nash_lod1.glb — без вградени картини; pack в nash_empire.sh.
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ulica_geo as G
from ulica_geo import T
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(HERE, ARGV[ARGV.index('--out') + 1] if '--out' in ARGV else 'out/empire'); os.makedirs(OUT, exist_ok=True)
AT = os.path.join(HERE, 'out', 'atlas_empire'); A = json.load(open(AT + '.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A); random.seed(34)
BAY, Y6 = 5.6, 22.0; FH = (320.0 - Y6) / 80
Y = lambda f: Y6 + (f - 6) * FH                    # височината на пода на етаж f (6 … 86)

def uvp(c, u, v): U0, U1, V0, V1 = G.uvr(c); return U0 + (U1 - U0) * u, V0 + (V1 - V0) * v
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def face(s, pts, uvs):
        f = s.bm.faces.new([s.bm.verts.new(T(p)) for p in pts])
        for l, uv in zip(f.loops, uvs): l[s.uv].uv = uv
    def q(s, p, c, u0=0, u1=1, v0=0, v1=1): s.face(p, [uvp(c, u0, v0), uvp(c, u1, v0), uvp(c, u1, v1), uvp(c, u0, v1)])
    def obj(s, name):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(MAT); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
# страните на правоъгълник r = (x0, x1, z0, z1), гледани отвън отляво надясно
def strana(r, sd):
    x0, x1, z0, z1 = r
    return {'+z': ((x0, z1), (1, 0), (0, 1), x1 - x0), '+x': ((x1, z1), (0, -1), (1, 0), z1 - z0), '-z': ((x1, z0), (-1, 0), (0, -1), x1 - x0), '-x': ((x0, z0), (0, 1), (-1, 0), z1 - z0)}[sd]
def P(r, sd, a, y, off=0.0): o, d, n, L = strana(r, sd); return (o[0] + d[0] * a + n[0] * off, y, o[1] + d[1] * a + n[1] * off)
ALL = ('+z', '+x', '-z', '-x')
def stena(b, r, sd, y0, y1, cell, bays=8, floors=24, fh=FH, off=0.0, sluch=True, nb=None):
    """Фасада: цели оси, клетката (bays × floors) се повтаря от случайно място → прозорците не се повтарят видимо."""
    L = strana(r, sd)[3]; nb = nb or max(1, round(L / BAY)); bw = L / nb; nf = (y1 - y0) / fh
    b0 = random.randrange(bays) if sluch else 0; f0 = random.randrange(floors) if sluch and floors > 12 else 0; i = 0
    while i < nb - 1e-6:
        ci = (b0 + i) % bays; k = min(nb - i, bays - ci); f = 0.0
        while f < nf - 1e-4:
            cf = (f0 + f) % floors; m = min(nf - f, floors - cf)
            b.q([P(r, sd, i * bw, y0 + f * fh, off), P(r, sd, (i + k) * bw, y0 + f * fh, off), P(r, sd, (i + k) * bw, y0 + (f + m) * fh, off), P(r, sd, i * bw, y0 + (f + m) * fh, off)], cell, ci / bays, (ci + k) / bays, cf / floors, (cf + m) / floors); f += m
        i += k
def prosto(b, r, y0, y1, cell, sides=ALL, off=0.0):
    for sd in sides: L = strana(r, sd)[3]; b.q([P(r, sd, -off, y0, off), P(r, sd, L + off, y0, off), P(r, sd, L + off, y1, off), P(r, sd, -off, y1, off)], cell)
def pokriv(b, r, y, cell='terasa', tile=12.0):
    x0, x1, z0, z1 = r; nx, nz = (1, 1) if not tile else (max(1, round((x1 - x0) / tile)), max(1, round((z1 - z0) / tile)))
    for i in range(nx):
        for j in range(nz): xa, xb, za, zb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; b.q([(xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za)], cell)
def bord(b, r, y, h, cell='kamak', t=0.5, off=0.0):
    x0, x1, z0, z1 = r; r = (x0 - off, x1 + off, z0 - off, z1 + off)
    for sd in ALL:
        L = strana(r, sd)[3]
        b.q([P(r, sd, 0, y), P(r, sd, L, y), P(r, sd, L, y + h), P(r, sd, 0, y + h)], cell); b.q([P(r, sd, L - t, y, -t), P(r, sd, t, y, -t), P(r, sd, t, y + h, -t), P(r, sd, L - t, y + h, -t)], cell)
        b.q([P(r, sd, 0, y + h), P(r, sd, L, y + h), P(r, sd, L - t, y + h, -t), P(r, sd, t, y + h, -t)], cell)
        if off: b.q([P(r, sd, off, y, -off), P(r, sd, L - off, y, -off), P(r, sd, L, y), P(r, sd, 0, y)], cell)
def pilastri(b, r, sd, y0, y1, cell='pil', w=1.5, dep=0.42, nb=None):
    L = strana(r, sd)[3]; nb = nb or max(1, round(L / BAY)); bw = L / nb; sg = max(1, round((y1 - y0) / 33)) if cell == 'pil' else 1
    for k in range(nb + 1):
        a0, a1 = k * bw - w / 2, k * bw + w / 2
        if k == 0: a0 = -dep
        if k == nb: a1 = L + dep
        a0_, a1_ = max(a0, 0) if k == 0 else a0, a1
        for j in range(sg):
            ya, yb = y0 + (y1 - y0) * j / sg, y0 + (y1 - y0) * (j + 1) / sg
            b.q([P(r, sd, a0, ya, dep), P(r, sd, a1, ya, dep), P(r, sd, a1, yb, dep), P(r, sd, a0, yb, dep)], cell)
            if k < nb: b.q([P(r, sd, a1, ya, dep), P(r, sd, a1, ya), P(r, sd, a1, yb), P(r, sd, a1, yb, dep)], cell, 0, 0.2)
            if k > 0: b.q([P(r, sd, a0, ya), P(r, sd, a0, ya, dep), P(r, sd, a0, yb, dep), P(r, sd, a0, yb)], cell, 0, 0.2)
        b.q([P(r, sd, a0, y1, dep), P(r, sd, a1, y1, dep), P(r, sd, a1, y1), P(r, sd, a0, y1)], 'kamak')
def telo(b, l, r, y0, y1, cell='fas', bays=8, floors=24, pil='pil', vrah='vrah', sides=ALL, y_l=None, roof='terasa', nopil=()):
    """Обем: фасади, пиластри, увенчание, покрив с борд."""
    for sd in sides:
        stena(b, r, sd, y0, y1, cell, bays, floors)
        stena(l, r, sd, y0, y1, cell, bays, floors)
        if sd not in nopil:
            pilastri(b, r, sd, y0, y1 + 1.0, pil); stena(b, r, sd, y1 - 4.0, y1, vrah, 8, 1, 4.0, off=0.14)
    pokriv(b, r, y1, roof); pokriv(l, r, y1, roof, None); bord(b, r, y1, 1.1)
def kutia(b, r, y0, y1, cell, topc='kamak', sides=ALL): prosto(b, r, y0, y1, cell, sides); pokriv(b, r, y1, topc, None)
R_ = lambda hx, hz, cx=0.0, cz=0.0: (cx - hx, cx + hx, cz - hz, cz + hz)
def konus(b, r0, y0, r1, y1, n, cell, rot=0.0, reps=1, c=(0, 0)):
    for k in range(n):
        a0, a1 = rot - 2 * math.pi * k / n, rot - 2 * math.pi * (k + 1) / n; u0, u1 = (k * reps / n) % 1, (k * reps / n) % 1 + reps / n; u1 = min(u1, 1)
        p = [(c[0] + r0 * math.cos(a0), y0, c[1] + r0 * math.sin(a0)), (c[0] + r0 * math.cos(a1), y0, c[1] + r0 * math.sin(a1))]
        if r1 < 1e-3: b.face(p + [(c[0], y1, c[1])], [uvp(cell, u0, 0), uvp(cell, u1, 0), uvp(cell, (u0 + u1) / 2, 1)])
        else: b.q(p + [(c[0] + r1 * math.cos(a1), y1, c[1] + r1 * math.sin(a1)), (c[0] + r1 * math.cos(a0), y1, c[1] + r1 * math.sin(a0))], cell, u0, u1)
def prast(b, r, y0, y1, ri, n, cell='prasten'):     # пръстен/плоча около оста: долна, външна и горна страна
    konus(b, ri, y0, r, y0 + 0.02, n, 'stoman'); konus(b, r, y0 + 0.02, r, y1, n, cell); konus(b, r, y1, ri, y1 + 0.02, n, 'stoman')

def stroi():
    b, l = B(), B()
    # ---------------- основата: 5 етажа върху целия парцел
    r = R_(64.4, 30.8)
    for sd in ALL:
        stena(b, r, sd, 0, Y6, 'baza', 8, 1, Y6); stena(l, r, sd, 0, Y6, 'baza', 8, 1, Y6); pilastri(b, r, sd, 6.9, Y6 - 1.4, 'pil', 1.5, 0.3)
    pokriv(b, r, Y6); pokriv(l, r, Y6, 'terasa', None); bord(b, r, Y6 - 0.5, 1.8, off=0.35)
    # портали: главният откъм +X, страничните ±Z (и −X)
    for sd, W, dep in (('+x', 16.8, 1.5), ('-x', 16.8, 0.9), ('+z', 16.8, 0.9), ('-z', 16.8, 0.9)):
        L = strana(r, sd)[3]; a0, a1, H = L / 2 - W / 2, L / 2 + W / 2, (25.5 if sd == '+x' else 22.0)
        b.q([P(r, sd, a0, 0, dep), P(r, sd, a1, 0, dep), P(r, sd, a1, H, dep), P(r, sd, a0, H, dep)], 'portal')
        b.q([P(r, sd, a1, 0, dep), P(r, sd, a1, 0), P(r, sd, a1, H), P(r, sd, a1, H, dep)], 'kamak'); b.q([P(r, sd, a0, 0), P(r, sd, a0, 0, dep), P(r, sd, a0, H, dep), P(r, sd, a0, H)], 'kamak')
        b.q([P(r, sd, a0, H, dep), P(r, sd, a1, H, dep), P(r, sd, a1, H, -0.6), P(r, sd, a0, H, -0.6)], 'kamak'); b.q([P(r, sd, a1, Y6 - 1, -0.6), P(r, sd, a0, Y6 - 1, -0.6), P(r, sd, a0, H, -0.6), P(r, sd, a1, H, -0.6)], 'kamak')
        # метална козирка над вратите
        c0, c1 = L / 2 - 5.2, L / 2 + 5.2; y0, y1, o1 = 4.7, 5.5, dep + 2.6
        b.q([P(r, sd, c0, y0, o1), P(r, sd, c1, y0, o1), P(r, sd, c1, y1, o1), P(r, sd, c0, y1, o1)], 'prasten'); b.q([P(r, sd, c0, y1, o1), P(r, sd, c1, y1, o1), P(r, sd, c1, y1, dep), P(r, sd, c0, y1, dep)], 'tamen')
        b.q([P(r, sd, c0, y0, dep), P(r, sd, c1, y0, dep), P(r, sd, c1, y0, o1), P(r, sd, c0, y0, o1)], 'prasten'); b.q([P(r, sd, c1, y0, o1), P(r, sd, c1, y0, dep), P(r, sd, c1, y1, dep), P(r, sd, c1, y1, o1)], 'prasten'); b.q([P(r, sd, c0, y0, dep), P(r, sd, c0, y0, o1), P(r, sd, c0, y1, o1), P(r, sd, c0, y1, dep)], 'prasten')
    # ---------------- отстъпите долу (етажи 6–30)
    telo(b, l, R_(50.4, 22.4), Y6, Y(17)); telo(b, l, R_(42.0, 24.2), Y6, Y(21)); telo(b, l, R_(35.4, 21.0), Y6, Y(30))
    for s in (1, -1): telo(b, l, R_(9.8, 27.4, s * 21.0), Y6, Y(25), sides=ALL)
    telo(b, l, R_(11.2, 25.4), Y6, Y(28), sides=('+z', '-z'))
    # ---------------- кулата: сърцевина + две крила (вдлъбната среда по дългите страни)
    for s in (1, -1):
        r1 = R_(8.4, 19.6, s * 19.6); vt = '-x' if s > 0 else '+x'
        telo(b, l, r1, Y(25), Y(72), nopil=(vt,))
        r2 = R_(7.3, 18.2, s * 18.5); telo(b, l, r2, Y(72), Y(81), 'kor1', 8, 9, 'pil_k', 'vrah_k', nopil=(vt,))
        for z in (-1, 1):     # каменни кулички по ъглите на отстъпите 72 и 81
            for (hx, hz, cx, yy, h, c) in ((8.4, 19.6, 19.6, Y(72), 4.2, 'pil'), (7.3, 18.2, 18.5, Y(81), 3.6, 'pil_k')): kutia(b, R_(0.9, 0.9, s * (cx + hx - 0.6), z * (hz - 0.6)), yy - 0.5, yy + h, c)
    for sd in ('+z', '-z'):   # средата
        rc = R_(11.2, 16.8)
        stena(b, rc, sd, Y(28), Y(72), 'fas'); stena(l, rc, sd, Y(28), Y(72), 'fas'); pilastri(b, rc, sd, Y(28), Y(72), 'pil', 1.3, 0.35)
        stena(b, rc, sd, Y(72), Y(81), 'kor1', 8, 9); stena(l, rc, sd, Y(72), Y(81), 'kor1', 8, 9); pilastri(b, rc, sd, Y(72), Y(81), 'pil_k', 1.3, 0.35)
    rk = R_(22.4, 16.8); ry = Y(81)
    telo(b, l, rk, ry, 320.0, 'kor2', 8, 5, 'pil_k', 'vrah_k')
    # ---------------- 86-и етаж: наблюдателната площадка и металните стъпала
    r = R_(18.0, 13.6)
    for q in (b, l): kutia(q, r, 320, 325.6, 'observ', 'terasa')
    bord(b, r, 325.6, 0.9, 'stoman', 0.3, 0.5)
    for i in range(15):       # предпазната ограда на площадката
        for z in (-1, 1): x = -21.7 + i * 43.4 / 14; konus(b, 0.09, 321.0, 0.05, 323.6, 3, 'stoman', c=(x, z * 16.2))
    for i in range(10):
        for x in (-1, 1): konus(b, 0.09, 321.0, 0.05, 323.6, 3, 'stoman', c=(x * 21.8, -14.6 + i * 29.2 / 9))
    for hx, hz, y0, y1 in ((13.2, 10.8, 325.6, 329.6), (10.2, 9.0, 329.6, 332.8), (8.0, 7.6, 332.8, 335.6)):
        for q in (b, l): kutia(q, R_(hx, hz), y0, y1, 'stoman', 'tamen')
        bord(b, R_(hx, hz), y1 - 0.3, 0.7, 'prasten', 0.3, 0.3)
    # ---------------- мачтата: осмоъгълник + 4 крила по диагоналите
    rot = math.pi / 8
    for k in range(8):
        a0, a1 = rot - 2 * math.pi * k / 8, rot - 2 * math.pi * (k + 1) / 8; r0, r1 = 5.0, 4.3
        b.q([(r0 * math.cos(a0), 335.6, r0 * math.sin(a0)), (r0 * math.cos(a1), 335.6, r0 * math.sin(a1)), (r1 * math.cos(a1), 368, r1 * math.sin(a1)), (r1 * math.cos(a0), 368, r1 * math.sin(a0))], 'machta')
    konus(l, 6.4, 335.6, 4.5, 368, 8, 'machta', rot, 8)
    prof = [(9.6, 335.6), (8.7, 339.0), (7.6, 344.0), (6.8, 350.0), (6.2, 358.0), (5.7, 365.6), (4.9, 368.4)]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; d = (math.cos(a), math.sin(a)); n = (-d[1], d[0]); t = 0.95
        w = lambda R0, y, s: (d[0] * R0 + n[0] * t * s, y, d[1] * R0 + n[1] * t * s)
        for (Ra, ya), (Rb, yb) in zip(prof, prof[1:]):
            va, vb = (ya - 335.6) / 32.8, (yb - 335.6) / 32.8
            b.q([w(Ra, ya, 1), w(Ra, ya, -1), w(Rb, yb, -1), w(Rb, yb, 1)], 'krilo', 0, 0.35, va, vb)          # челото
            b.q([w(3.6, ya, 1), w(Ra, ya, 1), w(Rb, yb, 1), w(3.6, yb, 1)], 'krilo', 0, 0.8, va, vb); b.q([w(Ra, ya, -1), w(3.6, ya, -1), w(3.6, yb, -1), w(Rb, yb, -1)], 'krilo', 0, 0.8, va, vb)
        b.q([w(4.9, 368.4, 1), w(4.9, 368.4, -1), w(3.6, 368.4, -1), w(3.6, 368.4, 1)], 'krilo')
    # 102-ри етаж и куполът
    for r, y0, y1, ri in ((6.0, 367.6, 369.4, 4.3), (5.3, 370.2, 371.6, 4.3), (4.7, 372.4, 373.6, 3.8), (4.0, 374.4, 375.4, 3.2)): prast(b, r, y0, y1, ri, 20)
    konus(b, 4.4, 368, 4.3, 372.4, 16, 'machta', 0, 16); konus(b, 4.1, 372.4, 3.3, 375.6, 16, 'prasten', 0, 4); konus(b, 3.3, 375.4, 2.5, 378.4, 16, 'krilo', 0, 4); konus(b, 2.5, 378.4, 1.5, 381.0, 16, 'krilo', 0, 4)
    konus(l, 5.8, 367.6, 5.0, 372.4, 8, 'prasten', rot); konus(l, 4.4, 372.4, 1.5, 381.0, 8, 'prasten', rot)
    # ---------------- антената (381–443 м)
    y = 381.0
    for r0, r1, h in ((1.45, 1.35, 9), (1.15, 1.05, 11), (0.85, 0.75, 12), (0.6, 0.5, 11), (0.36, 0.28, 10), (0.16, 0.0, 9)): konus(b, r0, y, r1, y + h, 8, 'antena', 0, 2); y += h
    for y0, r in ((381.2, 2.3), (384, 1.95), (387, 1.95), (390, 1.9), (394, 1.6), (398, 1.6), (401, 1.5), (407, 1.2), (413, 1.1), (419, 0.85), (424, 0.75)): prast(b, r, y0, y0 + 0.45, 0.4, 10)
    konus(l, 1.5, 381, 0.7, 413, 4, 'antena'); konus(l, 0.7, 413, 0, 443, 4, 'antena')
    for p in ((0, 443.1, 0), (1.0, 413.6, 0), (-1.5, 401.6, 0)): kutia(b, R_(0.4, 0.4, p[0], p[2]), p[1] - 0.4, p[1] + 0.4, 'avia', 'avia')
    # ---------------- техника по терасите
    for x, z, hx, hz, yy, h in ((46.5, 8, 2.4, 4, Y(17), 3.2), (-46.5, -9, 2.4, 5, Y(17), 3.0), (46.4, -13, 2.2, 3, Y(17), 2.4), (57, -12, 4, 6, Y6, 3.4), (-57.5, 10, 3.5, 7, Y6, 3.6), (-57, -14, 3, 3, Y6, 2.6), (57, 16, 3.2, 3.6, Y6, 2.8), (38.7, 0, 1.8, 5, Y(21), 3), (-38.7, 4, 1.8, 5, Y(21), 3)): kutia(b, R_(hx, hz, x, z), yy, yy + h, 'kamak', 'pokriv')
    return b, l

MAT = bpy.data.materials.new('empire_nash'); MAT.use_nodes = True; nt = MAT.node_tree; nt.nodes.clear()
mo = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], mo.inputs[0]); bs.inputs['Roughness'].default_value = 0.8
tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(AT + '.png'); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
b, l = stroi(); o0, o1 = b.obj('empire_nash'), l.obj('empire_nash_lod1'); bpy.context.view_layer.update()
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
def izn(o, p):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE')
izn(o0, os.path.join(OUT, 'empire_nash.glb')); izn(o1, os.path.join(OUT, 'empire_nash_lod1.glb'))
inf = dict(tri_lod0=tri(o0), tri_lod1=tri(o1), razmer=[round(v, 1) for v in o0.dimensions]); json.dump(inf, open(os.path.join(OUT, 'empire_nash.json'), 'w')); print('OK', inf)

if '--render' in ARGV:
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(AT + '_nosht.png'); nt.links.new(te.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 0; MAT.use_backface_culling = True
    sc = bpy.context.scene; o1.hide_render = True
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    sl = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(38)); sl.angle = 0.02
    for at in ('shadow_maximum_resolution',):
        if hasattr(sl, at): setattr(sl, at, 0.05)
    gm = bpy.data.materials.new('g'); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.16, 0.16, 0.17, 1)
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -0.05)); bpy.context.object.data.materials.append(gm)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 5000
    V = {'cyala': ((430, 560, 190), (0, 0, 218), 52, 700, 1300), 'cyala2': ((-640, 330, 330), (0, 0, 212), 54, 700, 1300), 'korona': ((120, 190, 395), (0, 0, 352), 40, 900, 1300), 'sreda': ((120, 170, 130), (6, 0, 105), 30, 900, 1300), 'vhod': ((150, 62, 26), (52, 0, 20), 32, 1300, 900), 'ulica': ((128, 92, 2.2), (10, 0, 130), 20, 900, 1300)}
    def snimka(tod, names):
        den = tod == 'den'; bg.inputs[0].default_value = (0.55, 0.70, 0.92, 1) if den else (0.02, 0.03, 0.07, 1); bg.inputs[1].default_value = 0.85 if den else 0.5; sl.energy = 3.2 if den else 0.08; sl.color = (1, 0.95, 0.86) if den else (0.6, 0.7, 1); bs.inputs['Emission Strength'].default_value = 0 if den else 1.3
        for n in names:
            (x, y, z), tg, lens, rw, rh = V[n]; pos, tg = Vector((x, -y, z)), Vector((tg[0], -tg[1], tg[2])); cam.location = pos; cam.rotation_euler = (tg - pos).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.resolution_x, sc.render.resolution_y = rw, rh
            sc.render.filepath = os.path.join(OUT, f'{n}_{tod}.png'); bpy.ops.render.render(write_still=True)
    snimka('den', list(V)); snimka('nosht', ['cyala', 'korona', 'vhod'])
    o0.hide_render = True; o1.hide_render = False; V['lod1'] = V['cyala']; snimka('den', ['lod1'])
    # сегашният модел в играта (Meshy) от същата камера
    o1.hide_render = True; pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '..', 'assets/heavy/lm/empire3.glb'))
    for o in set(bpy.data.objects) - pr:
        if o.parent is None: o.scale *= 443 / 1.9; o.location.z += 0.95087 * 443 / 1.9
        if o.type == 'MESH':
            for m in o.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = 0
    V['staro'] = V['cyala']; V['staro_korona'] = V['korona']; snimka('den', ['staro', 'staro_korona'])
