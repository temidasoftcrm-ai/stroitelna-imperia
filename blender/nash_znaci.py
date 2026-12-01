# Наш генератор: пътни знаци (Европа — Виенска конвенция; САЩ — MUTCD) и табели за магистрали за „Строителна империя“,
# по ~/Documents/Games/shared/3D_STANDART.md, атлас nash_atlas_ulica.py. Плочата е изрязана по формата на знака (кръг, триъгълник,
# осмоъгълник, ромб, правоъгълник) — без прозрачност; гърбът — сив метал. Лицето към +Z (three), основата в (0, 0).
# Порталът над магистралата: лицата на табелите — материали Mat_1/Mat_2/Mat_3 (hwsigns.js рисува текста там) + атлас за конструкцията.
#   blender -b --python nash_znaci.py -- <atlas.json> <изход.glb> <znaci.json>
import bpy, sys, json, math, os
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT, OUTJ = argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo; ulica_geo.setup(A); from ulica_geo import L, uvr, R
def shape_pts(sh, w, h):   # контурът (в единици на плочата) и съответните u, v (0…1)
    if sh == 'krug': return [(0.5 + 0.5 * math.cos(2 * math.pi * k / 18), 0.5 + 0.5 * math.sin(2 * math.pi * k / 18)) for k in range(18)]
    if sh == 'tri': return [(0.5, 0.95), (0.04, 0.12), (0.96, 0.12)]
    if sh == 'tri_d': return [(0.04, 0.88), (0.5, 0.05), (0.96, 0.88)]
    if sh == 'okt': return [(0.5 + 0.48 * math.cos(math.pi / 8 + k * math.pi / 4), 0.5 + 0.48 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    if sh == 'romb': return [(0.5, 0.99), (0.01, 0.5), (0.5, 0.01), (0.99, 0.5)]
    return [(0.01, 0.01), (0.99, 0.01), (0.99, 0.99), (0.01, 0.99)]
def plate(b, cell, sh, w, h, cx, cy, z=0.06, back='gryb_znak'):
    P = shape_pts(sh, w, h); U0, U1, V0, V1 = uvr(cell)
    pts = [(cx + (u - 0.5) * w, cy + (v - 0.5) * h, z) for u, v in P]; uv = [(U0 + (U1 - U0) * u, V0 + (V1 - V0) * v) for u, v in P]
    b.face(pts, uv)   # лицето (+z): контурът е обратно на часовника, гледано отпред
    B0, B1, BV0, BV1 = uvr(back); b.face(list(reversed([(x, y, z - 0.012) for x, y, _ in pts])), list(reversed([(B0 + (B1 - B0) * u, BV0 + (BV1 - BV0) * v) for u, v in P])))
    for k in range(len(pts)):   # ръбът
        a, c = pts[k], pts[(k + 1) % len(pts)]; b.face([(a[0], a[1], z - 0.012), (c[0], c[1], z - 0.012), (c[0], c[1], z), (a[0], a[1], z)], [(B0, BV0), (B1, BV0), (B1, BV1), (B0, BV1)])
def stalbche(b, H, r=0.035, cell='boya_pocink'): b.cyl(0, 0, 0, r, r, H, 6, cell); b.cyl(0, H, 0, r * 1.1, 0.005, 0.05, 6, cell)
ZN = []
def add(name, fn, **meta):
    b = L(); fn(b); o = b.obj(name); ZN.append(dict(name=name, tris=sum(len(p.vertices) - 2 for p in o.data.polygons), **meta))
EU = {'stop': 'okt', 'yield': 'tri_d', 'prio': 'romb', 'noentry': 'krug', 'speedend': 'krug', 'roundabout': 'krug', 'peshehodna': 'kv', 'parking': 'kv', 'zavoi_l': 'tri', 'zavoi_d': 'tri', 'remont': 'tri', 'deca': 'tri', 'dvupos': 'tri', 'nalqvo': 'krug', 'nadqsno': 'krug', 'bezparking': 'krug', 'bezspirane': 'krug', 'ednopos': 'kv', 'spirka': 'kv', 'zadyn': 'kv'}
for sp in (20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 130): EU[f'speed{sp}'] = 'krug'
for k, sh in EU.items():
    S = 0.75 if sh in ('tri', 'tri_d') else 0.65
    add('znak_eu_' + k, lambda b, k=k, sh=sh, S=S: (stalbche(b, 2.6), plate(b, 'eu_' + k, sh, S, S, 0, 2.2, 0.05)), std='eu', kind=k)
US = {'stop': ('okt', 0.75, 0.75), 'yield': ('tri_d', 0.9, 0.9), 'noentry': ('kv', 0.75, 0.75), 'peshehodna': ('romb', 0.75, 0.75), 'zavoi_l': ('romb', 0.75, 0.75), 'zavoi_d': ('romb', 0.75, 0.75), 'remont': ('romb', 0.9, 0.9), 'roundabout': ('romb', 0.75, 0.75), 'ednopos': ('kv', 0.9, 0.36), 'bezparking': ('kv', 0.45, 0.6), 'parking': ('kv', 0.45, 0.6), 'deca': ('romb', 0.75, 0.75), 'speedend': ('kv', 0.6, 0.8)}
for sp in (25, 30, 35, 45, 55, 65): US[f'speed{sp}'] = ('kv', 0.6, 0.8)
for k, (sh, w, h) in US.items():
    add('znak_us_' + k, lambda b, k=k, sh=sh, w=w, h=h: (stalbche(b, 2.7, 0.03, 'boya_siv'), plate(b, 'us_' + k, sh, w, h, 0, 2.25, 0.04)), std='us', kind=k)
# ---- магистрала: щитове на стълб (E/A/I/US), километрична табелка, странична указателна табела (2 стълба), портал (Mat_1/2/3)
SH = [k for k in R if k.startswith('shtit_')]
for k in SH:
    w, h = (0.9, 0.55) if not (k.startswith('shtit_I') or k.startswith('shtit_US')) else (0.75, 0.75)
    add('hw_' + k, lambda b, k=k, w=w, h=h: (stalbche(b, 2.6, 0.04), plate(b, k, 'kv', w, h, 0, 2.3, 0.05)), std='hw', kind=k)
for k in ('km', 'mile'):
    add('hw_tabelka_' + k, lambda b, k=k: (stalbche(b, 1.4, 0.03, 'boya_bql'), plate(b, 'tabelka_' + k, 'kv', 0.35, 0.52, 0, 1.15, 0.035)), std='hw', kind='tabelka_' + k)
def stranichna(b, col, W=4.5, Hh=2.4):   # указателна табела отстрани: 2 стълба, панел (лицето — Mat_1 на отделен обект)
    for x in (-W * 0.3, W * 0.3): b.cyl(x, 0, -0.05, 0.08, 0.07, 2.2 + Hh, 8, 'boya_pocink'); b.cyl(x, 0, -0.05, 0.16, 0.16, 0.3, 8, 'beton_osnova')
    plate(b, 'tabela_' + col, 'kv', W, Hh, 0, 2.2 + Hh / 2, 0.08)
for col in ('zelen', 'sin', 'zhalt', 'bql'): add('hw_stranichna_' + col, lambda b, col=col: stranichna(b, col), std='hw', kind='stranichna_' + col)
# порталът: решетъчна греда над платното (~16 м), две колони, 3 табели (лицата — Mat_1/2/3; текстът е на платно в играта)
def portal():
    b = L(); SP = 16.0
    for x in (-SP / 2, SP / 2):
        b.cyl(x, 0, 0, 0.35, 0.3, 0.5, 8, 'beton_osnova')
        for dz in (-0.4, 0.4): b.tube([(x, 0.5, dz), (x, 7.6, dz)], [0.1, 0.09], 6, 'boya_pocink')
        for yy in range(1, 7): b.tube([(x, yy, -0.4), (x, yy + 0.6, 0.4)], [0.03] * 2, 4, 'boya_pocink', cap=False)
    for (y, dz) in ((6.6, -0.4), (6.6, 0.4), (7.6, -0.4), (7.6, 0.4)): b.tube([(-SP / 2, y, dz), (SP / 2, y, dz)], [0.07] * 2, 6, 'boya_pocink')
    for k in range(16): x = -SP / 2 + k; b.tube([(x, 6.6, 0.4), (x + 1, 7.6, 0.4)], [0.025] * 2, 4, 'boya_pocink', cap=False); b.tube([(x, 6.6, -0.4), (x + 1, 7.6, -0.4)], [0.025] * 2, 4, 'boya_pocink', cap=False)
    b.box(-SP / 2 + 0.5, SP / 2 - 0.5, 7.6, 7.75, -0.7, 0.7, 'reshetka')   # пътечката за поддръжка
    o = b.obj('hw_portal')
    import bmesh
    m1, m2, m3 = [bpy.data.materials.new(f'Mat_{i}') for i in (1, 2, 3)]
    me = o.data; me.materials.append(m1); me.materials.append(m2); me.materials.append(m3)
    bm = bmesh.new(); bm.from_mesh(me)
    from mathutils import Vector
    def panel(x0, x1, y0, y1, mi):   # лице към −Y в Blender = +Z в three; гърбът — атласът (Mat 0)
        z = 0.55
        vs = [bm.verts.new(Vector(p)) for p in ((x0, -z, y0), (x1, -z, y0), (x1, -z, y1), (x0, -z, y1))]
        f = bm.faces.new(vs); f.material_index = mi
        vs2 = [bm.verts.new(Vector(p)) for p in ((x1, -z + 0.05, y0), (x0, -z + 0.05, y0), (x0, -z + 0.05, y1), (x1, -z + 0.05, y1))]
        f2 = bm.faces.new(vs2); f2.material_index = 0
    panel(-7.3, -0.6, 4.9, 7.7, 2); panel(-0.2, 3.6, 5.5, 7.7, 3); panel(4.0, 7.3, 5.9, 7.7, 4)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    ZN.append(dict(name='hw_portal', tris=sum(len(p.vertices) - 2 for p in me.polygons), std='hw', kind='portal'))
portal()
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
json.dump(ZN, open(OUTJ, 'w'), ensure_ascii=False, indent=0)
print('OK', len(ZN), 'обекта;', '△:', min(z['tris'] for z in ZN), '–', max(z['tris'] for z in ZN))
