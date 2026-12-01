# Наш генератор: улични лампи (9 вида) и светофар (+ пешеходен сигнал) за „Строителна империя“ — по ~/Documents/Games/shared/3D_STANDART.md
# (дребен/среден декор: 80–300 △ на брой; в града са стотици → инстанции). Без текстура: два материала — „metal“ и „light“ (абажурът);
# играта им дава свои материали (streetreal.js: студена LED / топла, нощем светят). Осите са като на старите модели (streetreal.js чете същото):
#   лампа lamp_<вид>: стълбът в (0, 0), рамото/абажурът — към +Z в three (тук −Y), височината се нормализира в играта;
#   светофар tlight: Vehicle — стълбът в (0, 0), конзолата към +Z, лещите гледат към +X, мерки ÷ 1,4 (играта мащабира ×1,4);
#   Pedestrian — пешеходният сигнал, лицето към +X, долу в средата (играта го върти и мести).
# blender -b --python nash_ulica.py -- <изход.glb>
import bpy, bmesh, sys, math
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index('--') + 1:][0]
bpy.ops.wm.read_factory_settings(use_empty=True)
MET = bpy.data.materials.new('metal'); LIG = bpy.data.materials.new('light'); YEL = bpy.data.materials.new('tl_yellow'); DRK = bpy.data.materials.new('tl_dark')
for m, c in ((MET, (0.17, 0.18, 0.18, 1)), (LIG, (0.95, 0.92, 0.82, 1)), (YEL, (0.85, 0.65, 0.05, 1)), (DRK, (0.025, 0.027, 0.03, 1))): m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c

def T(x, y, z): return (x, -z, y)   # three (x, y, z) → Blender (x, −z, y)
class B:
    def __init__(s): s.bm = bmesh.new(); s.mi = []
    def add(s, fn, mat):
        old = set(s.bm.faces); fn(s.bm)
        for f in s.bm.faces:
            if f not in old: f.material_index = mat
    def cyl(s, x, y, z, r1, r2, h, seg=8, mat=0, axis='y'):   # по оста Y на three (нагоре), основата в y
        def f(bm):
            g = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
            M = Matrix.Translation(Vector((0, 0, h / 2)))
            if axis == 'z': M = Matrix.Rotation(math.pi / 2, 4, 'X') @ M   # по +Z на three (= −Y тук)
            if axis == 'x': M = Matrix.Rotation(math.pi / 2, 4, 'Y') @ M
            bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(T(x, y, z))) @ M, verts=g['verts'])
        s.add(f, mat)
    def box(s, x0, x1, y0, y1, z0, z1, mat=0):
        def f(bm):
            g = bmesh.ops.create_cube(bm, size=1)
            a, b = Vector(T(x0, y0, z0)), Vector(T(x1, y1, z1)); c = (a + b) / 2; d = Vector([abs(q) for q in (b - a)])
            bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((d.x, d.y, d.z, 1)), verts=g['verts'])
        s.add(f, mat)
    def ball(s, x, y, z, r, mat=1):
        def f(bm):
            g = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=r)
            bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(T(x, y, z))), verts=g['verts'])
        s.add(f, mat)
    def obj(s, name, parent=None):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(DRK if name.endswith('Traffic_Light') else MET); me.materials.append(LIG); me.materials.append(YEL)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if parent: o.parent = parent
        return o

def lantern(b, x, y, z, w=0.32, h=0.42):   # класически фенер: основа, стъкло (light), шапка
    b.box(x - w * 0.45, x + w * 0.45, y - 0.06, y, z - w * 0.45, z + w * 0.45)
    b.cyl(x, y, z, w * 0.42, w * 0.55, h, 6, 1)
    b.cyl(x, y + h, z, w * 0.62, 0.03, 0.18, 6)

def pole(b, H, r0=0.075, r1=0.055, base=True, seg=8):
    if base: b.cyl(0, 0, 0, 0.15, 0.11, 0.55, seg)
    b.cyl(0, 0.5 if base else 0, 0, r0, r1, H - (0.5 if base else 0), seg)

LAMPS = {}
def arm():      b = B(); H = 4.6; pole(b, H); b.cyl(0, H - 0.25, 0, 0.035, 0.035, 0.85, 6, axis='z'); b.box(-0.02, 0.02, H - 0.6, H - 0.25, 0, 0.05); lantern(b, 0, H - 0.75, 0.85); return b
def post():     b = B(); H = 3.9; pole(b, H); lantern(b, 0, H, 0); return b
def double():   b = B(); H = 4.1; pole(b, H); b.cyl(-0.6, H, 0, 0.03, 0.03, 1.2, 6, axis='x'); [lantern(b, sx * 0.55, H - 0.45, 0) for sx in (-1, 1)]; return b
def disc2():    b = B(); H = 4.5; pole(b, H); b.cyl(-0.65, H, 0, 0.03, 0.03, 1.3, 6, axis='x'); [(b.cyl(sx * 0.62, H - 0.08, 0, 0.3, 0.3, 0.08, 10, 1), b.cyl(sx * 0.62, H, 0, 0.32, 0.12, 0.08, 10)) for sx in (-1, 1)]; return b
def triple():   b = B(); H = 4.3; pole(b, H); [b.ball(math.sin(a) * 0.42, H + 0.12, math.cos(a) * 0.42, 0.17) for a in (0, 2.09, 4.19)]; b.cyl(0, H - 0.05, 0, 0.42, 0.05, 0.1, 6); return b
def globe():    b = B(); H = 4.1; pole(b, H, base=True); b.ball(0, H + 0.22, 0, 0.24); return b
def cobra():    b = B(); H = 9.0; pole(b, H, 0.11, 0.06, base=False, seg=8); b.cyl(0, H - 0.1, 0, 0.05, 0.04, 1.7, 6, axis='z'); b.box(-0.17, 0.17, H - 0.22, H - 0.04, 1.5, 2.25); b.box(-0.13, 0.13, H - 0.24, H - 0.22, 1.55, 2.2, 1); return b
def cobra2():   b = B(); H = 9.0; pole(b, H, 0.11, 0.06, base=False, seg=8); b.cyl(0, H - 0.1, -1.7, 0.05, 0.04, 3.4, 6, axis='z'); [(b.box(-0.17, 0.17, H - 0.22, H - 0.04, sz * 1.5, sz * 2.25) if sz > 0 else b.box(-0.17, 0.17, H - 0.22, H - 0.04, -2.25, -1.5), b.box(-0.13, 0.13, H - 0.24, H - 0.22, min(sz * 1.55, sz * 2.2), max(sz * 1.55, sz * 2.2), 1)) for sz in (1, -1)]; return b
def ornate():   b = B(); H = 5.6; b.cyl(0, 0, 0, 0.26, 0.2, 0.35, 8); b.cyl(0, 0.35, 0, 0.17, 0.1, 0.9, 8); b.cyl(0, 1.25, 0, 0.09, 0.06, H - 1.25, 8); b.cyl(0, 2.3, 0, 0.12, 0.12, 0.1, 8); b.cyl(-0.45, H - 0.35, 0, 0.03, 0.03, 0.9, 6, axis='x'); lantern(b, 0, H, 0, 0.42, 0.55); return b
for k, fn in dict(arm=arm, post=post, double=double, disc2=disc2, triple=triple, globe=globe, cobra=cobra, cobra2=cobra2, ornate=ornate).items():
    LAMPS[k] = fn().obj('lamp_' + k)
# светофарът (мерки ÷ 1,4; лещите на стария модел: x 0,29, y 3,225, z 3,2 / 2,5 / 1,8)
b = B(); b.cyl(0, 0, 0, 0.1, 0.08, 0.35, 8); b.cyl(0, 0.35, 0, 0.065, 0.055, 3.55, 8)
b.cyl(0, 3.62, 0, 0.045, 0.035, 3.85, 6, axis='z'); b.box(-0.02, 0.02, 3.3, 3.62, 0, 0.6)              # конзолата + подпората
for z in (3.2, 2.5, 1.8):   # три кутии (по една на леща) с тъмна плоча отзад и козирка отгоре
    b.box(0.04, 0.27, 2.98, 3.47, z - 0.27, z + 0.27); b.box(-0.02, 0.04, 2.9, 3.55, z - 0.33, z + 0.33); b.box(0.27, 0.42, 3.4, 3.44, z - 0.25, z + 0.25)
b.box(0.0, 0.04, 3.47, 3.62, 1.7, 3.3)                                                                   # окачването на конзолата
veh = b.obj('Vehicle_Traffic_Light')
b = B(); b.cyl(0, 0, 0, 0.06, 0.05, 2.0, 6); b.box(-0.12, 0.12, 1.9, 2.82, -0.17, 0.17); b.box(0.12, 0.22, 2.38, 2.42, -0.16, 0.16); b.box(0.12, 0.22, 1.96, 2.0, -0.16, 0.16)   # пешеходният: лицето към +X
ped = b.obj('Pedestrian_Traffic_Light')
for o in bpy.context.scene.objects:
    if o.type == 'MESH': print('OK', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), '△')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT')
