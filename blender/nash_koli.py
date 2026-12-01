# Наш генератор: коли и камиони за трафика на „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — вместо тежките
# от Sketchfab (15–68 хил. △) — по 300–900 △. Тяло + купе от напречни сечения по дължината (z, предницата към +z, колелата на y = 0),
# два материала: 'boya' (боята — цветът по модела, без текстура) и 'detajli' (атлас: стъкло, решетка/фарове, стопове/номер, гуми).
# Колелата — отделни обекти wheel_* (играта ги върти — wheelspin.js); светлините нощем — играта (addCarLights).
#   1) python3 nash_koli.py atlas <atlas.png> <atlas.json>   2) blender -b --python nash_koli.py -- <atlas.json> <изходна папка>
import sys, json, os, math
if len(sys.argv) > 1 and sys.argv[1] == 'atlas':
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 1024; img = Image.new('RGB', (S, S), (30, 30, 32)); d = ImageDraw.Draw(img); R = {}
    FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    # стъкло (тъмно, с отблясък)
    x, y, w, h = 0, 0, 256, 256
    for yy in range(h): t = yy / h; d.line([(x, y + yy), (x + w, y + yy)], fill=(int(70 - 40 * t), int(86 - 46 * t), int(104 - 50 * t)))
    d.polygon([(x + 30, y + h), (x + 90, y + h), (x + 200, y), (x + 140, y)], fill=(96, 112, 130)); R['staklo'] = [x, y, w, h]
    # предница: решетка + фарове (512 × 256 → ширина × височина на предницата)
    x, y, w, h = 256, 0, 512, 256; d.rectangle([x, y, x + w, y + h], fill=(48, 50, 54))
    d.rounded_rectangle([x + 150, y + 90, x + 362, y + 170], 14, fill=(22, 22, 24)); [d.line([(x + 160, y + yy), (x + 352, y + yy)], fill=(70, 70, 74), width=3) for yy in range(100, 165, 12)]
    for xx in (40, 372): d.rounded_rectangle([x + xx, y + 70, x + xx + 100, y + 120], 10, fill=(236, 236, 228)); d.ellipse([x + xx + 12, y + 78, x + xx + 46, y + 112], fill=(255, 255, 248))
    d.rectangle([x + 196, y + 196, x + 316, y + 226], fill=(245, 245, 245)); d.rectangle([x + 196, y + 196, x + 206, y + 226], fill=(20, 60, 170)); R['prednica'] = [x, y, w, h]
    # задница: стопове + номер
    x, y, w, h = 256, 256, 512, 256; d.rectangle([x, y, x + w, y + h], fill=(48, 50, 54))
    for xx in (30, 382): d.rounded_rectangle([x + xx, y + 60, x + xx + 100, y + 120], 8, fill=(170, 20, 18)); d.rectangle([x + xx + 10, y + 70, x + xx + 40, y + 110], fill=(230, 140, 30))
    d.rectangle([x + 186, y + 150, x + 326, y + 186], fill=(245, 245, 245)); d.rectangle([x + 186, y + 150, x + 196, y + 186], fill=(20, 60, 170)); d.text((x + 262, y + 168), 'PB 2027 KA', font=ImageFont.truetype(FB, 20), fill=(10, 10, 10), anchor='mm'); R['zadnica'] = [x, y, w, h]
    # гума (страната на колелото): джанта
    x, y, w, h = 768, 0, 256, 256; d.rectangle([x, y, x + w, y + h], fill=(18, 18, 18)); d.ellipse([x + 40, y + 40, x + 216, y + 216], fill=(150, 152, 156)); d.ellipse([x + 104, y + 104, x + 152, y + 152], fill=(60, 60, 62))
    for k in range(5): a = k * 2 * math.pi / 5; d.line([(x + 128, y + 128), (x + 128 + 80 * math.cos(a), y + 128 + 80 * math.sin(a))], fill=(110, 110, 114), width=14)
    R['guma'] = [x, y, w, h]; x, y, w, h = 768, 256, 64, 64; d.rectangle([x, y, x + w, y + h], fill=(16, 16, 16)); R['protektor'] = [x, y, w, h]
    x, y, w, h = 0, 256, 128, 128; d.rectangle([x, y, x + w, y + h], fill=(34, 34, 36)); R['cherno'] = [x, y, w, h]
    # предница на камион/автобус (широка, висока)
    x, y, w, h = 0, 512, 512, 384; d.rectangle([x, y, x + w, y + h], fill=(52, 54, 58)); d.rectangle([x + 140, y + 200, x + 372, y + 300], fill=(26, 26, 28))
    [d.line([(x + 150, y + yy), (x + 362, y + yy)], fill=(74, 74, 78), width=4) for yy in range(212, 295, 14)]
    for xx in (30, 392): d.rectangle([x + xx, y + 300, x + xx + 90, y + 340], fill=(240, 240, 232))
    d.rectangle([x + 196, y + 340, x + 316, y + 370], fill=(245, 245, 245)); R['prednica_kamion'] = [x, y, w, h]
    img.save(sys.argv[2]); json.dump({'size': S, 'rects': R}, open(sys.argv[3], 'w')); print('атлас OK'); sys.exit(0)
import bpy, bmesh
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True); SZ = A['size']; RR = A['rects']
def uvr(c, u0=0, u1=1, v0=0, v1=1):
    x, y, w, h = RR[c]; return ((x + w * u0) / SZ, (x + w * u1) / SZ, 1 - (y + h * (1 - v0)) / SZ, 1 - (y + h * (1 - v1)) / SZ)
T = lambda p: Vector((p[0], -p[2], p[1]))
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def f(s, pts, mat, uvs=None):
        vs = [s.bm.verts.new(T(p)) for p in pts]; fc = s.bm.faces.new(vs); fc.material_index = mat
        if uvs:
            for lp, u in zip(fc.loops, uvs): lp[s.uv].uv = u
    def obj(s, name, mats):
        me = bpy.data.meshes.new(name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cap_uv(cell, pts, xr, yr):   # плоска проекция x/y в клетката
    U0, U1, V0, V1 = uvr(cell); return [(U0 + (U1 - U0) * (p[0] - xr[0]) / (xr[1] - xr[0]), V0 + (V1 - V0) * (p[1] - yr[0]) / (yr[1] - yr[0])) for p in pts]
def loft(b, secs, mside, mtop, front=None, back=None, side_cell=None):
    # secs: [(z, hw, y0, y1)] от задницата към предницата; странични стени, горе (капак), отпред/отзад капачета
    for (za, wa, a0, a1), (zb, wb, b0, b1) in zip(secs, secs[1:]):
        for sx in (-1, 1):
            pts = [(sx * wa, a0, za), (sx * wb, b0, zb), (sx * wb, b1, zb), (sx * wa, a1, za)]
            if sx > 0: pts = list(reversed(pts))   # навън: +x страната — обратен ред
            b.f(pts, mside, cap_uv(side_cell, [(p[2], p[1]) for p in pts], (secs[0][0], secs[-1][0]), (0, max(s[3] for s in secs))) if side_cell else None)
        b.f([(-wb, b1, zb), (wb, b1, zb), (wa, a1, za), (-wa, a1, za)], mtop)   # нагоре
    for (z, w, y0, y1), cell, sgn in ((secs[-1][0:4], front, 1), (secs[0][0:4], back, -1)):
        pts = [(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)]
        if sgn < 0: pts = list(reversed(pts))
        b.f(pts, 1 if cell else mside, cap_uv(cell, [(p[0] * sgn, p[1]) for p in pts], (-w, w), (y0, y1)) if cell else None)
def wheel(name, x, z, r, wdt, mats):
    b = B(); n = 12; ring = lambda xx: [(xx, r + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    o, i = ring(x + wdt / 2 * (1 if x > 0 else -1)), ring(x - wdt / 2 * (1 if x > 0 else -1))
    U0, U1, V0, V1 = uvr('guma'); cu = [(U0 + (U1 - U0) * (0.5 + 0.5 * math.sin(2 * math.pi * k / n)), V0 + (V1 - V0) * (0.5 + 0.5 * math.cos(2 * math.pi * k / n))) for k in range(n)]
    b.f(o if x > 0 else list(reversed(o)), 1, cu if x > 0 else list(reversed(cu)))
    P0, P1, Q0, Q1 = uvr('protektor')
    for k in range(n): k2 = (k + 1) % n; q = [o[k], o[k2], i[k2], i[k]]; b.f(q if x > 0 else list(reversed(q)), 1, [(P0, Q0), (P1, Q0), (P1, Q1), (P0, Q1)])
    return b.obj(name, mats)
SPEC = {   # L, W, колела (r, ос отпред/отзад от центъра), тяло [(z, hw, y0, y1)], купе [(z, hw, y1, yroof)] (стъкло, покривът — боя)
    'sedan':    dict(L=4.5, W=1.76, r=0.31, ax=(1.36, -1.3), body=[(-2.25, 0.8, 0.32, 0.86), (-2.0, 0.86, 0.26, 0.92), (1.6, 0.88, 0.26, 0.86), (2.25, 0.78, 0.36, 0.7)], cab=[(-1.25, 0.8, 0.9, 0.95), (-0.8, 0.74, 0.92, 1.42), (0.35, 0.74, 0.92, 1.42), (0.95, 0.82, 0.88, 0.9)]),
    'hatch':    dict(L=4.0, W=1.72, r=0.3, ax=(1.25, -1.2), body=[(-2.0, 0.82, 0.32, 0.9), (1.4, 0.86, 0.26, 0.88), (2.0, 0.76, 0.36, 0.72)], cab=[(-1.98, 0.76, 0.92, 1.3), (-1.6, 0.74, 0.92, 1.44), (0.3, 0.74, 0.92, 1.44), (0.9, 0.82, 0.88, 0.9)]),
    'kombi':    dict(L=4.6, W=1.78, r=0.31, ax=(1.4, -1.35), body=[(-2.3, 0.84, 0.32, 0.9), (1.7, 0.88, 0.26, 0.88), (2.3, 0.78, 0.36, 0.7)], cab=[(-2.25, 0.78, 0.92, 1.38), (-1.95, 0.76, 0.92, 1.46), (0.4, 0.76, 0.92, 1.46), (1.0, 0.84, 0.88, 0.9)]),
    'suv':      dict(L=4.35, W=1.82, r=0.36, ax=(1.3, -1.3), body=[(-2.17, 0.86, 0.42, 1.06), (1.6, 0.9, 0.36, 1.04), (2.17, 0.84, 0.46, 0.9)], cab=[(-2.1, 0.8, 1.08, 1.6), (0.35, 0.8, 1.08, 1.66), (1.0, 0.86, 1.04, 1.06)]),
    'pikap':    dict(L=5.3, W=1.9, r=0.4, ax=(1.65, -1.6), body=[(-2.65, 0.92, 0.5, 1.12), (2.0, 0.94, 0.44, 1.12), (2.65, 0.88, 0.52, 0.98)], cab=[(-0.55, 0.86, 1.14, 1.82), (0.6, 0.86, 1.14, 1.86), (1.25, 0.92, 1.1, 1.12)]),
    'bus':      dict(L=5.6, W=2.0, r=0.36, ax=(1.75, -1.7), body=[(-2.8, 0.98, 0.38, 2.45), (1.9, 0.98, 0.38, 2.5), (2.6, 0.94, 0.42, 1.25), (2.8, 0.9, 0.46, 1.05)], cab=[(1.9, 0.96, 1.3, 2.4), (2.55, 0.92, 1.26, 1.3)]),
    'kamion':   dict(L=7.6, W=2.3, r=0.48, ax=(2.6, -2.2), body=[(-3.8, 1.14, 0.7, 3.3), (1.4, 1.14, 0.7, 3.3), (1.5, 1.1, 0.6, 2.6), (3.8, 1.1, 0.6, 2.7)], cab=[(2.8, 1.06, 1.6, 2.6), (3.75, 1.04, 1.5, 2.55)], front='prednica_kamion'),
    'avtobus':  dict(L=12.0, W=2.55, r=0.5, ax=(3.7, -2.6), body=[(-6.0, 1.26, 0.4, 3.2), (5.9, 1.26, 0.4, 3.2), (6.0, 1.22, 0.45, 3.15)], cab=[(-5.6, 1.27, 1.45, 2.65), (5.6, 1.27, 1.45, 2.65)], front='prednica_kamion', glassband=True),
}
COLORS = {'bql': (0.92, 0.92, 0.9), 'cheren': (0.06, 0.06, 0.07), 'siv': (0.55, 0.57, 0.6), 'cherven': (0.62, 0.06, 0.05), 'sin': (0.08, 0.2, 0.5), 'zelen': (0.1, 0.32, 0.2), 'srebro': (0.75, 0.77, 0.8), 'zhalt': (0.9, 0.7, 0.1)}
def build(kind, color):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sp = SPEC[kind]; paint = bpy.data.materials.new('boya'); paint.use_nodes = True; paint.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*COLORS[color], 1)
    paint.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.35; det = bpy.data.materials.new('detajli'); mats = [paint, det]
    b = B(); front = sp.get('front', 'prednica')
    loft(b, sp['body'], 0, 0, front, 'zadnica')
    # купето: стъкло отстрани и отпред/отзад, покривът — боя
    cab = sp['cab']; U0, U1, V0, V1 = uvr('staklo')
    for (za, wa, a0, a1), (zb, wb, b0, b1) in zip(cab, cab[1:]):
        for sx in (-1, 1):
            pts = [(sx * wa, a0, za), (sx * wb, b0, zb), (sx * wb, b1, zb), (sx * wa, a1, za)]
            if sx > 0: pts = list(reversed(pts))
            U0, U1, V0, V1 = uvr('staklo'); b.f(pts, 1, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])
        steep = abs(b1 - a1) > 0.12 * max(0.3, abs(zb - za))   # стръмното (предно/задно стъкло) — стъкло, покривът — боя
        b.f([(-wb, b1, zb), (wb, b1, zb), (wa, a1, za), (-wa, a1, za)], 1 if steep else 0, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)] if steep else None)
    U0, U1, V0, V1 = uvr('staklo')
    (z0, w0, y00, y01), (z1, w1, y10, y11) = cab[0], cab[-1]
    b.f(list(reversed([(-w0, y00, z0), (w0, y00, z0), (w0, y01, z0), (-w0, y01, z0)])), 1, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])
    b.f([(-w1, y10, z1), (w1, y10, z1), (w1, y11, z1), (-w1, y11, z1)], 1, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])
    o = b.obj('kola_' + kind, mats)
    r = sp['r']; wd = 0.24 if sp['L'] < 6 else 0.34; xw = sp['W'] / 2 - wd / 2 + 0.02
    ws = [wheel(f'wheel_{a}{s}', sx * xw, z, r, wd, mats) for a, z in (('F', sp['ax'][0]), ('R', sp['ax'][1])) for s, sx in (('L', -1), ('R', 1))]
    if sp['L'] > 8: ws += [wheel(f'wheel_M{s}', sx * xw, sp['ax'][1] - 1.35, r, wd, mats) for s, sx in (('L', -1), ('R', 1))]
    tris = sum(sum(len(p.vertices) - 2 for p in x.data.polygons) for x in [o] + ws)
    for x in [o] + ws: x.select_set(True)
    fn = os.path.join(OUT, f'np_kola_{kind}_{color}.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    return tris
PLAN = [('sedan', 'bql'), ('sedan', 'sin'), ('sedan', 'srebro'), ('hatch', 'cherven'), ('hatch', 'siv'), ('kombi', 'zelen'), ('kombi', 'cheren'), ('suv', 'srebro'), ('suv', 'cherven'), ('pikap', 'bql'),
        ('bus', 'bql'), ('bus', 'siv'), ('kamion', 'bql'), ('avtobus', 'bql'), ('avtobus', 'zhalt')]
info = {f'{k}_{c}': build(k, c) for k, c in PLAN}
json.dump(info, open(os.path.join(OUT, 'koli.json'), 'w'), indent=0); print('OK', info)
