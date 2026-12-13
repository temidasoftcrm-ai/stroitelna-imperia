# Колаж за НАШИТЕ градски сгради, група gradski2 (nash_gradski2.py): трите един до друг + всяка отблизо, с човек 1,8 м за мащаб,
# денем и нощем (нощната карта: прозорците по групи при k = 0,65 — както в играта около 23 ч; витрините, табелата и звездата — винаги).
#   blender -b --factory-startup --python nash_gradski2_kolazh.py -- render <raw папка с GLB> <папка за кадрите>   (през kl_tezhko.sh)
#   python3 nash_gradski2_kolazh.py sastavi <папка с кадрите> <gradski2.json> <изход_ден.jpg> <изход_нощ.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
IMENA = ['kafene_aglovo_eu', 'kafene_nisko', 'stalinska_kula']
K_NOSHT = 0.65   # каква част от групите свети (alpha ≥ 1 − k)

if len(sys.argv) > 1 and sys.argv[1] == 'sastavi':
    from PIL import Image, ImageDraw, ImageFont
    KD, JS, OD, ON = sys.argv[2:6]; INFO = {m['name']: m for m in json.load(open(JS))}
    F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed' + ('-Bold' if b else '') + '.ttf', s)
    for tod, outp in (('den', OD), ('nosht', ON)):
        T = 760; W, H = 2 * T + 30, 2 * T + 150
        bgc, fg = ((246, 245, 242), (30, 30, 34)) if tod == 'den' else ((22, 24, 30), (230, 232, 238))
        im = Image.new('RGB', (W, H), bgc); d = ImageDraw.Draw(im)
        d.text((14, 10), 'Строителна империя — НАШИ сгради, група gradski2 (' + ('денем' if tod == 'den' else f'нощем, k = {K_NOSHT}') + ')', font=F(30), fill=fg)
        d.text((14, 50), 'Червената фигура = човек 1,8 м. △ = LOD0 / LOD1. Един атлас 2048² (ден + нощна карта RGBA) → 1 материал.', font=F(18, False), fill=fg)
        pan = [('zaedno', 'Трите заедно (мащаб)')] + [(n, n) for n in IMENA]
        for i, (key, title) in enumerate(pan):
            x, y = 10 + (i % 2) * (T + 10), 90 + (i // 2) * (T + 30)
            p = os.path.join(KD, f'{key}_{tod}.png')
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((T, T), Image.LANCZOS), (x, y))
            d.rectangle([x, y, x + T - 1, y + T - 1], outline=(46, 140, 70), width=2)
            if key in INFO:
                m = INFO[key]; title = f"{key} — {m['tris0']} / {m['tris1']} △ · {m['w']} × {m['d']} × {m['h']} м"
            d.text((x + 4, y + T + 4), title, font=F(18), fill=fg)
        im.save(outp, quality=88); print('колаж', outp, im.size)
    sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/gradski2/atlas_gradski2')

def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x = sc.render.resolution_y = 900
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    return sc, next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), sun, cam

MAT = {}
def mat_atlas():   # атласът + нощната карта; светенето = rgb × [alpha ≥ 1 − k] × сила
    if 'm' in MAT: return MAT['m']
    m = bpy.data.materials.new('atlas'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); im = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); im.alpha_mode = 'CHANNEL_PACKED'; te.image = im
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 1 - K_NOSHT - 0.01; nt.links.new(te.outputs['Alpha'], gt.inputs[0])
    mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1.0
    nt.links.new(te.outputs['Color'], mu.inputs[6]); nt.links.new(gt.outputs[0], mu.inputs[7]); nt.links.new(mu.outputs[2], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; MAT['m'] = (m, bs); return MAT['m']

def human(sc, x, y):   # човек 1,8 м (червен, за мащаб): крака, тяло, глава
    mt = bpy.data.materials.get('chovek') or bpy.data.materials.new('chovek'); mt.use_nodes = True
    b = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (0.85, 0.05, 0.04, 1); b.inputs['Emission Color'].default_value = (0.9, 0.1, 0.05, 1); b.inputs['Emission Strength'].default_value = 0.4
    for (sx, sy, sz, z) in ((0.36, 0.22, 0.85, 0.425), (0.46, 0.26, 0.66, 1.18)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(mt)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x, y, 1.65), segments=12, ring_count=8); bpy.context.object.data.materials.append(mt)

def ground(sc, cx, cy, s):
    mt = bpy.data.materials.new('tlo'); mt.use_nodes = True; b = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (0.42, 0.42, 0.40, 1)
    bpy.ops.mesh.primitive_plane_add(size=s, location=(cx, cy, -0.01)); bpy.context.object.data.materials.append(mt)

def load(nm, x):
    before = set(bpy.context.scene.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, nm + '.glb'))
    new = [o for o in bpy.context.scene.objects if o not in before]
    m, bs = mat_atlas()
    for o in new:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
        if o.parent is None: o.location.x += x
    return new

def frame(cam, objs, dv=(0.95, -1.25, 0.8), marg=1.08):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        if o.type != 'MESH': continue
        me = o.evaluated_get(dg).to_mesh(); pts += [o.matrix_world @ v.co for v in me.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; L = (mx - mn).length; dv = Vector(dv).normalized()
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    cam.data.ortho_scale = max(max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs)) * marg
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale

def shoot(sc, bg, sun, key):
    _, bs = mat_atlas()
    for tod in ('den', 'nosht'):
        if tod == 'den': bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); bs.inputs['Emission Strength'].default_value = 0.0
        else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.2; sun.data.color = (0.6, 0.7, 1.0); bs.inputs['Emission Strength'].default_value = 2.2
        sc.render.filepath = os.path.join(KD, f'{key}_{tod}.png'); bpy.ops.render.render(write_still=True); print('KADAR', key, tod)

# трите заедно: кафенетата пред кулата, хора до всяко
sc, bg, sun, cam = scene(); MAT.clear()
objs = load('kafene_aglovo_eu', -36) + load('kafene_nisko', -18) + load('stalinska_kula', 14); human(sc, -36 + 2, -9.5); human(sc, -18 + 1, -7.5); human(sc, 14 + 3, -19)
ground(sc, -8, 0, 120); frame(cam, objs, dv=(0.35, -1.25, 0.55), marg=1.06); shoot(sc, bg, sun, 'zaedno')
for nm, hx, hy, dv in (('kafene_aglovo_eu', 1.0, 8.0, (0.95, -1.25, 0.8)), ('kafene_nisko', 1.5, 6.4, (0.95, -1.25, 0.8)), ('stalinska_kula', 3.0, 19.0, (0.75, -1.25, 0.6))):
    sc, bg, sun, cam = scene(); MAT.clear(); objs = load(nm, 0); human(sc, hx, -hy); ground(sc, 0, 0, 200)
    frame(cam, objs, dv=dv); shoot(sc, bg, sun, nm)
