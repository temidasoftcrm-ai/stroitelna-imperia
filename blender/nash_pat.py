# Наш генератор: пътни парчета за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — формите са в pat_shapes.py,
# рисунката отгоре — в атласа nash_atlas_pat.py (UV — проекция отгоре в клетката на парчето). Плочка 1 × 1, в играта × TILE (8 м).
# Градски: права, пешеходна, завой, Т, кръстовище, Y, кръгово, преход 2→4 — тротоарите са вдигнати (0,02), бордюрът — стена.
# Магистрала (по z): платно + мантинели (стълбчета + греда) в крайните 5 % по x (railCut в highways.js ги маха); рампа; мост (плоча + парапет);
# колона (0,14 × 0,5, като bridge-pillar-wide). Всяко парче — отделен GLB np_pat_<име>.glb (играта ги инстанцира).
#   blender -b --python nash_pat.py -- <atlas_pat.json> <изходна папка>
import bpy, sys, json, math, os
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo; import pat_shapes as PS
H = 0.02
def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); ulica_geo.setup(A); from ulica_geo import L, uvr
    pc = PS.PIECES.get(name); b = L(); SZ = A['size']; R = A['rects']
    def puv(cell, x, z): ox, oy, w, h = R[cell]; return ((ox + (x + 0.5) * w) / SZ, 1 - (oy + (z + 0.5) * h) / SZ)
    def top(poly, y, cell): b.face([(x, y, z) for x, z in poly], [puv(cell, x, z) for x, z in poly])
    if pc:
        top([(-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5)], 0.0, name)   # платното (отгоре: −z горе в картината)
        for w in pc['walks']:
            top(w, H, name)
            U0, U1, V0, V1 = uvr('bordyur')
            for k in range(len(w)):
                (x0, z0), (x1, z1) = w[k], w[(k + 1) % len(w)]
                if abs(x0) >= 0.499 and abs(x1) >= 0.499 and abs(x0 - x1) < 1e-6: continue   # по ръба на плочката — без стена
                if abs(z0) >= 0.499 and abs(z1) >= 0.499 and abs(z0 - z1) < 1e-6: continue
                b.face([(x1, 0, z1), (x0, 0, z0), (x0, H, z0), (x1, H, z1)], [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])
    if name in ('magistrala', 'rampa'):
        for sx in (-1, 1):   # мантинелата: греда + стълбчета (всичко в |x| > 0,46)
            x0, x1 = (0.47, 0.49) if sx > 0 else (-0.49, -0.47)
            b.box(min(x0, x1), max(x0, x1), 0.045, 0.075, -0.5, 0.5, 'mantinela')
            for zz in (-0.375, -0.125, 0.125, 0.375): b.box(sx * 0.488 - 0.006, sx * 0.488 + 0.006, 0, 0.07, zz - 0.006, zz + 0.006, 'beton')
    if name == 'most':
        b.box(-0.5, 0.5, -0.09, 0.0, -0.5, 0.5, 'beton')   # плочата
        for sx in (-1, 1):
            xa, xb = (0.44, 0.5) if sx > 0 else (-0.5, -0.44); b.box(xa, xb, 0, 0.06, -0.5, 0.5, 'beton')   # бордът
            b.box(min(xa, xb) + 0.02, max(xa, xb) - 0.02, 0.06, 0.12, -0.5, 0.5, 'mantinela')   # перилото
    if name == 'kolona':
        b.box(-0.06, 0.06, 0, 0.44, -0.06, 0.06, 'beton'); b.box(-0.07, 0.07, 0.44, 0.5, -0.09, 0.09, 'beton')   # стълб + шапка
    o = b.obj('np_pat_' + name)
    o.data.materials[0].name = 'nash_pat'
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'np_pat_' + name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    return tris
info = {n: build(n) for n in list(PS.PIECES) + ['kolona']}
json.dump(info, open(os.path.join(OUT, 'pat.json'), 'w'), ensure_ascii=False, indent=0); print('OK', info)
