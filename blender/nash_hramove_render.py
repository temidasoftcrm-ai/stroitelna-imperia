# Рендер за колажа „свалени / наши“ храмове (nash_hramove.py): ¾ ден + ¾ нощ за всеки GLB, ортогонално, отвисоко (~30°).
#   blender -b --factory-startup --python nash_hramove_render.py -- <изходна папка> [--atlas <atlas_base без .png>] <a.glb> [b.glb …]
#   --atlas: нашите GLB са без изображения → материалът се прави от атласа (base + нощна карта като emission), както в играта.
#   Без --atlas (свалените): материалите от GLB; нощем — както в churches.js: emissive = собствената текстура × 0,4 (меко осветени).
#   Свалените са с meshopt — подават се разкомпресирани копия (gltf-transform), иначе Blender не ги чете.
import bpy, sys, os, math, json
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
OUT = A.pop(0); ATL = None
while A and A[0].startswith('--'):
    k = A.pop(0); v = A.pop(0)
    if k == '--atlas': ATL = v
os.makedirs(OUT, exist_ok=True)
info = {}

def atlas_mat():
    m = bpy.data.materials.new('hr_atlas'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; bs.inputs['Emission Strength'].default_value = 0.0
    return m

for gp in A:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=gp)
    name = os.path.splitext(os.path.basename(gp))[0]
    obs = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith('LOD1')]
    em = []
    if ATL:
        m = atlas_mat()
        for o in obs: o.data.materials.clear(); o.data.materials.append(m)
        em = [(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), 1.3)]
    else:
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not bs: continue
            lk = bs.inputs['Base Color'].links
            if lk: nt.links.new(lk[0].from_socket, bs.inputs['Emission Color'])
            else: bs.inputs['Emission Color'].default_value = bs.inputs['Base Color'].default_value
            em.append((bs, 0.4))
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3); tri = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        me = o.evaluated_get(dg).data; tri += sum(len(p.vertices) - 2 for p in me.polygons)
    size = mx - mn; ctr = (mn + mx) / 2
    info[name] = dict(w=round(size.x, 2), d=round(size.y, 2), h=round(size.z, 2), tris=tri)
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 420, 420
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    az, el = math.radians(35), math.radians(32)   # ¾: отпред-вдясно, отвисоко (входът — към −Y в Blender)
    dvec = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    R = max(size.x, size.y, size.z); cam.location = ctr + dvec * (R * 4 + 50)
    cam.rotation_euler = (-dvec).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = R * 1.25; cam.data.clip_end = R * 10 + 500
    for tod in ('den', 'nosht'):
        if tod == 'den':
            bg.inputs[0].default_value = (0.72, 0.8, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9)
            for n, v in em: n.inputs['Emission Strength'].default_value = 0.0
        else:
            bg.inputs[0].default_value = (0.03, 0.04, 0.09, 1); bg.inputs[1].default_value = 0.3; sun.data.energy = 0.12; sun.data.color = (0.6, 0.7, 1.0)
            for n, v in em: n.inputs['Emission Strength'].default_value = v
        sc.render.filepath = os.path.join(OUT, f'{name}_{tod}.png'); bpy.ops.render.render(write_still=True)
    print('REND', name, json.dumps(info[name]))
p = os.path.join(OUT, 'info.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(info); json.dump(old, open(p, 'w'), indent=1)
