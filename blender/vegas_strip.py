# СГЛОБКА „VEGAS STRIP“ (13.12.2026): подредба на нашите курорти от Вегас по реалния ред на булеварда — от юг (знакът, Golden Lotus) на север (Skyneedle).
#   Само json с позиции + снимки отгоре/нощ, НЕ нов голям glb. Булевардът е по оста Z (северът е −Z), x = 0 е средата му; западната страна — x < 0, лицето (+Z на модела)
#   е обърнато към +X (rotY = +90°), източната — x > 0, rotY = −90°. Разстоянията са реалните (приблизително), раздалечени, ако парцелите се застъпват.
#   blender -b --factory-startup --python vegas_strip.py   → out/vegas_strip/vegas_strip.json + снимки
import bpy, json, os, math, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'vegas_strip'); os.makedirs(OUT, exist_ok=True)
# (име, страна, разстояние от знака на юг в м по булеварда, отместване навътре в м)
RED = [('welcome_znak', 'sred', 0, 0), ('mandalay_bay', 'W', 900, 0), ('luxor', 'W', 1500, 0), ('excalibur', 'W', 2100, 0), ('nyny', 'W', 2550, 0), ('aria', 'W', 3150, 200), ('cosmopolitan', 'W', 3450, 0),
       ('bellagio', 'W', 3850, 0), ('caesars', 'W', 4400, 0), ('mirage', 'W', 4850, 0), ('treasure_island', 'W', 5250, 0), ('circus_circus', 'W', 6700, 0),
       ('mgm', 'E', 2550, 0), ('paris', 'E', 3850, 0), ('flamingo', 'E', 4300, 0), ('linq', 'E', 4650, 0), ('venetian', 'E', 5200, 0), ('sphere', 'E', 5050, 520), ('wynn', 'E', 5750, 0), ('stratosphere', 'E', 7600, 0)]
def info(n):
    j = json.load(open(os.path.join(HERE, 'out', n, n + '.json'))); return j['razmer']      # [x, дълбочина, височина]
poz = []; kraj = {'W': -1e9, 'E': -1e9}
for n, s, d, vn in RED:
    w, dl, h = info(n)
    if s in kraj and vn == 0: d = max(d, kraj[s] + w / 2 + 20); kraj[s] = d + w / 2
    # предният ръб на парцела (булевардът на модела) е на около +dl/2 от началото (моделите са центрирани приблизително) — слагаме го на x = 0
    zf = dl / 2 if n not in ('welcome_znak',) else 0
    x = {'W': -(zf + vn), 'E': zf + vn, 'sred': 0}[s]; rot = {'W': 90, 'E': -90, 'sred': 180}[s]
    poz.append(dict(ime=n, glb=f'{n}_nash_web.glb', strana=s, poziciya_three=[round(x, 1), 0, round(-d, 1)], rotY_grad=rot, shirina_m=w, dalbochina_m=dl, visochina_m=h))
json.dump(dict(opisanie='Vegas Strip — нашите курорти по реда на булеварда (юг → север = +Z → −Z), Y нагоре, метри; rotY в градуси около Y (three.js).', sgradi=poz),
          open(os.path.join(OUT, 'vegas_strip.json'), 'w'), ensure_ascii=False, indent=1)
print('OK json', len(poz))
if '--render' not in sys.argv: raise SystemExit
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MATS = []
for p in poz:
    n = p['ime']; pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'out', n, n + '.glb')); nov = set(bpy.data.objects) - pr
    m = bpy.data.materials.new('m_' + n); m.use_nodes = True; nt = m.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = .6
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'out', f'atlas_{n}.png')); nt.links.new(t.outputs[0], bs.inputs['Base Color'])
    if n == 'paris': nt.links.new(t.outputs[1], bs.inputs['Alpha'])
    e = nt.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(os.path.join(HERE, 'out', f'atlas_{n}_nosht.png')); nt.links.new(e.outputs[0], bs.inputs['Emission Color']); MATS.append(bs)
    E = bpy.data.objects.new('E_' + n, None); sc.collection.objects.link(E); x, _, z = p['poziciya_three']; E.location = (x, -z, 0); E.rotation_euler = (0, 0, math.radians(p['rotY_grad']))
    for o in nov:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
        if o.parent is None: o.parent = E
        if o.name.endswith('_lod1') or '_lod1' in o.name: o.hide_render = True
for e_ in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e_; break
    except TypeError: pass
sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
sl = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(38))
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); gb.inputs['Base Color'].default_value = (.5, .42, .32, 1); gb.inputs['Roughness'].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, -.1)); bpy.context.object.data.materials.append(gm)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 30000
from mathutils import Vector
def snimka(ime, den, poz_, cel, lens=None, orto=None, rw=2400, rh=900):
    bg.inputs[0].default_value = (.55, .7, .92, 1) if den else (.02, .03, .07, 1); bg.inputs[1].default_value = .85 if den else .5; sl.energy = 3 if den else .08
    for bs in MATS: bs.inputs['Emission Strength'].default_value = 0 if den else 1.1
    gb.inputs['Base Color'].default_value = (.5, .42, .32, 1) if den else (.05, .05, .06, 1)
    P_, C_ = Vector((poz_[0], -poz_[2], poz_[1])), Vector((cel[0], -cel[2], cel[1])); cam.location = P_; cam.rotation_euler = (C_ - P_).to_track_quat('-Z', 'Y').to_euler()
    if orto: cd.type = 'ORTHO'; cd.ortho_scale = orto; cam.rotation_euler = (0, 0, math.pi / 2)      # гледа право надолу, северът е вдясно
    else: cd.type = 'PERSP'; cd.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(OUT, ime + '.png'); bpy.ops.render.render(write_still=True)
L = max(-p['poziciya_three'][2] for p in poz)
# отгоре: камерата над средата, „нагоре“ в кадъра е северът — завъртаме така, че булевардът да е хоризонтален
cam.rotation_mode = 'XYZ'
for den, ime in ((True, 'otgore_den'), (False, 'otgore_nosht')):
    snimka(ime, den, (0, 3000, -L / 2), (0, 0, -L / 2 + .01), orto=L * 1.08, rw=2400, rh=700); 
for den, ime in ((True, 'jug_den'), (False, 'jug_nosht')): snimka(ime, den, (420, 420, 900), (-80, 40, -3200), lens=28, rw=2000, rh=1100)
for den, ime in ((False, 'sever_nosht'),): snimka(ime, den, (-500, 500, -L - 900), (100, 40, -L / 2), lens=30, rw=2000, rh=1100)
print('OK снимки')
