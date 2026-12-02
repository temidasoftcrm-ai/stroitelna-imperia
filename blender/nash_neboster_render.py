# Рендер за колажа „старо/ново“ на небостъргачите (nash_neboster.py): ¾ ден + ¾ нощ за всеки GLB, ортогонално, мащаб по височината.
#   blender -b --factory-startup --python nash_neboster_render.py -- <изходна папка> [--atlas <atlas_base без .png>] [--h 400] <a.glb> [b.glb …]
#   --atlas: нашите GLB са без изображения → материалът се прави от атласа (base + нощна карта като emission), както в играта.
#   Без --atlas (свалените): материалите от GLB; нощем — каквато emission имат (в играта нощта им се дорисува от nightfloors.js).
#   --hmax: общата височина за мащаба (м) — всички кадри с един мащаб, за да се сравняват височините.
import bpy, sys, os, math, json
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
OUT = A.pop(0); ATL = None; HMAX = None
while A and A[0].startswith('--'):
    k = A.pop(0); v = A.pop(0)
    if k == '--atlas': ATL = v
    elif k == '--hmax': HMAX = float(v)
os.makedirs(OUT, exist_ok=True)
info = {}

def atlas_mat():
    m = bpy.data.materials.new('neb_atlas'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    tb.interpolation = te.interpolation = 'Closest' if False else 'Linear'
    bs.inputs['Roughness'].default_value = 0.6; bs.inputs['Emission Strength'].default_value = 0.0
    return m

for gp in A:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=gp)
    name = os.path.splitext(os.path.basename(gp))[0]
    obs = [o for o in sc.objects if o.type == 'MESH']
    for o in list(sc.objects):   # LOD1 в нашите — скрит
        if o.name.startswith('LOD1'): o.hide_render = True
    obs = [o for o in obs if not o.hide_render]
    em_nodes = []
    if ATL:
        m = atlas_mat()
        for o in obs: o.data.materials.clear(); o.data.materials.append(m)
        em_nodes = [(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), 2.2)]
    else:
        for m in bpy.data.materials:
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs: em_nodes.append((n, n.inputs['Emission Strength'].default_value))
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3); tri = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        tri += sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
    size = mx - mn; ctr = (mn + mx) / 2
    info[name] = dict(w=round(size.x, 2), d=round(size.y, 2), h=round(size.z, 2), tris=tri, kb=os.path.getsize(gp) // 1024)
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 360, 640
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    H = size.z; R = max(size.x, size.y, H / 2.2)
    az, el = math.radians(35), math.radians(22)   # ¾: отпред-вдясно, леко отгоре (лицето към −Y в Blender)
    dvec = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = Vector((ctr.x, ctr.y, mn.z + H * 0.5)); cam.location = tgt + dvec * (H * 3 + 50)
    cam.rotation_euler = (-dvec).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = (HMAX if HMAX else H) * 1.12 * 640 / 640   # височината на кадъра = HMAX·1,12 (по вертикалата — 640 px)
    cam.data.clip_end = H * 10 + 1000
    if HMAX:   # общ мащаб: основата — долу в кадъра
        cam.location = Vector((ctr.x, ctr.y, mn.z + HMAX * 0.5 * 1.0)) + dvec * (HMAX * 3 + 50) + Vector((0, 0, 0))
    for tod in ('den', 'nosht'):
        if tod == 'den':
            bg.inputs[0].default_value = (0.72, 0.8, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9)
            for n, v in em_nodes: n.inputs['Emission Strength'].default_value = 0.0
        else:
            bg.inputs[0].default_value = (0.03, 0.04, 0.09, 1); bg.inputs[1].default_value = 0.3; sun.data.energy = 0.15; sun.data.color = (0.6, 0.7, 1.0)
            for n, v in em_nodes: n.inputs['Emission Strength'].default_value = v   # свалените — каквото им е в GLB (в играта нощта им е от nightfloors.js)
        sc.render.filepath = os.path.join(OUT, f'{name}_{tod}.png'); bpy.ops.render.render(write_still=True)
    print('REND', name, json.dumps(info[name]))
p = os.path.join(OUT, 'info.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(info); json.dump(old, open(p, 'w'), indent=1)
