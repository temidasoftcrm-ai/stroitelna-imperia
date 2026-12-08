# nash_savremenni_tr.py — НАШИТЕ съвременни коли (koli_nashi/savremenni, одобрени 8.12 v3: „Лира 19“, „Орбита 22“, „Кремен 22“)
# → лек модел за ТРАФИКА (~8 хил. △, ~15 рисувания на кола вместо 24 материала / ~60 части на LOD1).
#   blender -b --factory-startup --python nash_savremenni_tr.py -- <вход_lod1.glb> <изход.glb> [преглед.png]
# Само през kl_tezhko.sh (виж nash_savremenni_tr.sh). Входът е КОПИЕ на _lod1.glb (оригиналите в savremenni/ не се пипат).
# Изход (предницата +z, земя y = 0, метри — както входа):
#   kola_boya   — боята (материал 'boya'; цветът — от варианта в играта, koliboya.js)
#   kola_det    — всичко останало (черни части, решетка, хром, салон, фуги, корпуси на фаровете): ЕДИН материал 'det' с цветовете във върховете
#   kola_steklo — стъклата ('steklo_t' → тонираното стъкло на седаните в играта)
#   lamp_head_L/R, lamp_tail_L/R — светещите части (играта ги пали нощем / при спиране), migach_FL/FR — мигачите (отпред + в огледалата)
#   nomer_F/R  — табелите ('nomer'; играта слага номер по сийда), wheel_FL/FR/RL/RR — колелата (началото в главината, въртят се)
import bpy, bmesh, sys, math

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
PNG = argv[2] if len(argv) > 2 else None

# колко да остане от всяка част (decimate collapse); малките (< 150 △) — без промяна
KEEP = {'karoseria': 0.45, 'reshetka': 0.3, 'staklo': 0.35, 'salon': 0.2, 'salon_detajli': 0.3, 'drazhki': 0.3, 'ogledala': 0.5,
        'lampa_stop_staklo': 0.5, 'lampa_far': 0.6, 'fugi': 0.6, 'chistachki': 0.4}
# частите с няколко материала се делят по материал; тъмните (долу, калници, рамки) — по-силно
MAT_K = {'black': 0.55, 'gloss_black': 0.6, 'interior': 0.7, 'interior_dark': 0.7, 'lamp_house': 0.8, 'tail_house': 0.8}
DROP_MATS = {'lens'}   # прозрачното капаче на фара — в трафика не се вижда (а е отделно рисуване)
HEAD_MATS, TAIL_MATS, MIG_MATS, PLATE_MATS = {'light_front'}, {'light_rear', 'lens_red'}, {'light_amber'}, {'plate', 'plate_blue'}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in objs: o.data = o.data.copy()   # без споделени мрежи
# родителите → прилагане на трансформациите (колелата пазят началото си в главината)
for o in bpy.context.scene.objects:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in objs:
    if o.name.startswith('wheel_'): continue
    o.data.transform(o.matrix_world); o.matrix_world.identity()
for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']: bpy.data.objects.remove(o)

def lin_col(mat):
    try:
        n = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = n.inputs['Base Color'].default_value
        return (c[0], c[1], c[2], 1.0)
    except Exception:
        c = mat.diffuse_color; return (c[0], c[1], c[2], 1.0)

def decimate(o, r):
    if r >= 0.999 or len(o.data.polygons) < 150: return
    m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = r; m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

src_tri = sum(tris(o) for o in objs)
# 1) намаляване по части и по материали
split = []
for o in objs:
    if o.name.startswith('wheel_') or len(o.data.materials) < 2: split.append(o); continue
    base = o.name.split('.')[0]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    n0 = set(bpy.data.objects.keys())
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
    for q in [o] + [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - n0]: q['base'] = base; split.append(q)
objs = [o for o in split if len(o.data.polygons)]
for o in objs:
    if o.name.startswith('wheel_'): continue
    base = o.get('base', o.name.split('.')[0]); mn = next((m.name.split('.')[0] for m in o.data.materials if m and len(o.data.polygons) and o.data.materials[o.data.polygons[0].material_index] == m), '')
    decimate(o, KEEP.get(base, 1.0) * MAT_K.get(mn, 1.0))

# колелата — НАШИ, леки (~420 △): гума със заоблено рамо, тъмен диск, сребриста джанта с 5 спици и главина;
# размерът — по колелото на модела (r — от височината, ширината — по x), външната страна — навън (L: +x, R: −x)
C_TYRE, C_DISC, C_RIM = (0.022, 0.022, 0.024, 1), (0.05, 0.052, 0.058, 1), (0.62, 0.63, 0.65, 1)
def make_wheel(o):
    import mathutils
    vs = [v.co for v in o.data.vertices]; xs = [v.x for v in vs]; zs = [v.z for v in vs]
    r = (max(zs) - min(zs)) / 2; h = (max(xs) - min(xs)) / 2; cx = (max(xs) + min(xs)) / 2; s = 1 if o.matrix_world.translation.x > 0 else -1
    bm = bmesh.new(); lay = bm.loops.layers.float_color.new('Col'); N = 20
    def ring(x, rr, n=N): return [bm.verts.new((cx + x, rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n))) for i in range(n)]
    def face(vv, col):
        try: f = bm.faces.new(vv)
        except ValueError: return
        for l in f.loops: l[lay] = col
    prof = [(-1, .64), (-1, .86), (-.82, .97), (-.5, 1.0), (.5, 1.0), (.82, .97), (1, .86), (1, .64)]
    R = [ring(px * h, pr * r) for px, pr in prof]
    for a, b in zip(R, R[1:]):
        for i in range(N): j = (i + 1) % N; face([a[i], a[j], b[j], b[i]] if s > 0 else [a[i], b[i], b[j], a[j]], C_TYRE)
    # тъмният диск (вдлъбнат) и сребърният ръб на джантата — от външната страна
    d = ring(s * 0.45 * h, .64 * r); face(d if s > 0 else d[::-1], C_DISC)
    lo, li = ring(s * 0.92 * h, .64 * r), ring(s * 0.8 * h, .55 * r)
    for i in range(N): j = (i + 1) % N; face([lo[i], lo[j], li[j], li[i]] if s < 0 else [lo[i], li[i], li[j], lo[j]], C_RIM)
    hub = ring(s * 0.85 * h, .16 * r, 10); face(hub if s > 0 else hub[::-1], C_RIM)
    for k in range(5):   # спиците — плоски кутии
        a = 2 * math.pi * k / 5; ca, sa = math.cos(a), math.sin(a); w = .07 * r
        pts = []
        for x in (s * 0.55 * h, s * 0.82 * h):
            for rr, ww in ((.14 * r, w), (.58 * r, w * 1.4)):
                for e in (-1, 1): pts.append(bm.verts.new((cx + x, rr * ca - e * ww * sa, rr * sa + e * ww * ca)))
        q = pts  # 0..3 вътре, 4..7 навън: (r0,-),(r0,+),(r1,-),(r1,+)
        for f4 in ((4, 5, 7, 6), (0, 2, 3, 1), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            vv = [q[i] for i in f4]; face(vv if s > 0 else vv[::-1], C_RIM)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(o.name); bm.to_mesh(me); bm.free(); o.data = me
    me.materials.clear()
for o in objs:
    if o.name.startswith('wheel_'): make_wheel(o)

# 2) класът на всяка стена → нови обекти
def mat_name(o, p):
    m = o.data.materials[p.material_index] if o.data.materials else None
    return (m.name.split('.')[0] if m else ''), m

def bucket(nm):
    if nm in DROP_MATS: return None
    if nm == 'paint': return 'boya'
    if nm == 'glass': return 'steklo'
    if nm in HEAD_MATS: return 'head'
    if nm in TAIL_MATS: return 'tail'
    if nm in MIG_MATS: return 'mig'
    if nm in PLATE_MATS: return 'nomer'
    return 'det'

MAT = {}
def out_mat(name):
    if name in MAT: return MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if name in ('det',):
        ca = m.node_tree.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
        m.node_tree.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    elif name == 'boya': b.inputs['Base Color'].default_value = (0.5, 0.03, 0.03, 1)
    elif name == 'steklo_t': b.inputs['Base Color'].default_value = (0.025, 0.035, 0.04, 1)
    MAT[name] = m; return m

TAIL_COL = {'light_rear': (0.6, 0.012, 0.012, 1), 'lens_red': (0.5, 0.012, 0.012, 1)}
parts = {}   # (bucket, side) → bmesh
for o in objs:
    is_w = o.name.startswith('wheel_')
    me = o.data; bm0 = bmesh.new(); bm0.from_mesh(me); bm0.faces.ensure_lookup_table()
    for f in bm0.faces:
        nm, m = mat_name(o, me.polygons[f.index])
        if is_w: wcol = f.loops[0][bm0.loops.layers.float_color['Col']]
        b = 'wheel' if is_w else bucket(nm)
        if b is None: continue
        c = f.calc_center_median()
        side = o.name if is_w else ''
        if b in ('head', 'tail', 'mig'): side = 'L' if c.x > 0 else 'R'
        if b == 'nomer': side = 'F' if c.y < 0 else 'R'   # Blender: предницата е към −Y
        key = (b, side)
        if key not in parts: parts[key] = (bmesh.new(), {})
        bm, vmap = parts[key]
        vs = []
        for v in f.verts:
            nv = vmap.get((o.name, v.index))
            if nv is None: nv = bm.verts.new(v.co); vmap[(o.name, v.index)] = nv
            vs.append(nv)
        try: nf = bm.faces.new(vs)
        except ValueError: continue
        nf.smooth = f.smooth
        col = tuple(wcol) if is_w else TAIL_COL.get(nm) if b == 'tail' else (lin_col(m) if m else (0.05, 0.05, 0.05, 1))
        nf.material_index = 0
        parts[key][1].setdefault('__cols', {})[nf] = col
    bm0.free()
wheel_mw = {o.name: o.matrix_world.copy() for o in objs if o.name.startswith('wheel_')}
for o in objs: bpy.data.objects.remove(o)

NAMES = {'boya': 'kola_boya', 'det': 'kola_det', 'steklo': 'kola_steklo'}
MATS = {'boya': 'boya', 'det': 'det', 'steklo': 'steklo_t', 'head': 'det', 'tail': 'det', 'mig': 'det', 'nomer': 'nomer', 'wheel': 'det'}
made = []
for (b, side), (bm, vm) in parts.items():
    cols = vm.get('__cols', {})
    lay = bm.loops.layers.float_color.new('Col')
    for f, c in cols.items():
        if not f.is_valid: continue
        for l in f.loops: l[lay] = c
    if b == 'wheel': nm = side.split('.')[0]
    elif b == 'head': nm = 'lamp_head_' + side
    elif b == 'tail': nm = 'lamp_tail_' + side
    elif b == 'mig': nm = 'migach_F' + side
    elif b == 'nomer': nm = 'nomer_' + side
    else: nm = NAMES[b]
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
    if b != 'det' and b != 'wheel' and b not in ('head', 'tail', 'mig'):
        me.color_attributes.remove(me.color_attributes['Col'])   # боята, стъклото, номерът — без цветове във върховете
    me.materials.append(out_mat(MATS[b]))
    ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
    if b == 'wheel':   # обратно в координатите на колелото
        ob.matrix_world = wheel_mw[side]   # върховете вече са в координатите на колелото
    me.validate(); me.update()
    if b in ('boya', 'det', 'steklo', 'wheel'):
        for p in me.polygons: p.use_smooth = True
        try: me.set_sharp_from_angle(angle=math.radians(50))
        except Exception: pass
    made.append(ob)

tot = sum(tris(o) for o in made)
print('OK', DST, 'src', src_tri, '→', tot, 'tri;', len(made), 'части:', ' '.join(f'{o.name}:{tris(o)}' for o in sorted(made, key=lambda o: o.name)))

# 3) износ
op = bpy.ops.export_scene.gltf; P = set(op.get_rna_type().properties.keys())
kw = dict(filepath=DST, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', export_extras=False)
if 'export_vertex_color' in P: kw['export_vertex_color'] = 'MATERIAL'
if 'export_all_vertex_colors' in P: kw['export_all_vertex_colors'] = False
if 'export_texcoords' in P: kw['export_texcoords'] = False
if 'export_tangents' in P: kw['export_tangents'] = False
if 'export_draco_mesh_compression_enable' in P: kw['export_draco_mesh_compression_enable'] = False
op(**{k: v for k, v in kw.items() if k in P})

# 4) преглед (Workbench, цветовете от върховете + боята) — 3/4 отпред и отзад
if PNG:
    sc = bpy.context.scene
    try: sc.render.engine = 'BLENDER_WORKBENCH'
    except TypeError as e: print('engine', e)
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    sc.render.resolution_x, sc.render.resolution_y = 1200, 600; sc.render.film_transparent = False
    for o in made:
        for m in o.data.materials:
            if m.name == 'det': m.diffuse_color = (0.08, 0.08, 0.09, 1)
            elif m.name == 'boya': m.diffuse_color = (0.55, 0.05, 0.05, 1)
            elif m.name == 'steklo_t': m.diffuse_color = (0.1, 0.14, 0.17, 1)
            elif m.name == 'nomer': m.diffuse_color = (0.9, 0.9, 0.9, 1)
    sh.color_type = 'MATERIAL'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 6.2
    import mathutils
    def shot(path, az):
        d = mathutils.Vector((math.sin(az), -math.cos(az), 0.45)).normalized()
        cam.location = d * 12 + mathutils.Vector((0, 0, 0.7)); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    shot(PNG.replace('.png', '_a.png'), math.radians(-35))
    shot(PNG.replace('.png', '_b.png'), math.radians(180 + 35))
    print('PNG', PNG)
