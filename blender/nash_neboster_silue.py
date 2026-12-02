# Колаж „силует“ на НАШИТЕ небостъргачи (nash_neboster.py): група от 12-те кули — ден / залез / нощ (перспектива) + отблизо върховете нощем.
# Материалът — като в играта: атлас (base) + нощна карта (emission; алфа = група на прозореца → при залез светят само част) + ORM маска (стъклото гладко/метално → отразява небето).
#   blender -b --factory-startup --python nash_neboster_silue.py -- <папка с GLB> <atlas_base без .png> <изходна папка>
import bpy, sys, os, math
from mathutils import Vector
GD, ATL, OUT = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

m = bpy.data.materials.new('neb'); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
def tex(path, nc=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    t.image.alpha_mode = 'CHANNEL_PACKED'; return t
tb, tn, to = tex(ATL + '.png'), tex(ATL + '_nosht.png'), tex(ATL + '_orm.png', True)
nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(to.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
# група: свети, ако алфа > 1 − k (k — каква част от прозорците още свети; корони/лоби/надписи са с алфа 1 → винаги)
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; nt.links.new(tn.outputs[1], gt.inputs[0]); gt.inputs[1].default_value = 0.15
mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; nt.links.new(tn.outputs[0], mx.inputs[1]); nt.links.new(gt.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], bs.inputs['Emission Color'])

LAY = [('neb_korona', -110, -90), ('neb_stapala', -20, -110), ('neb_usukana', 70, -95), ('neb_dvoini', 160, -80),
       ('neb_srebro', -150, -10), ('neb_violet', -60, 0), ('neb_toplo', 30, -5), ('neb_sin', 120, 5),
       ('neb_zlato', -110, 80), ('neb_shpil', -20, 85), ('neb_jilishte', 70, 80), ('neb_rebra', 160, 85)]
TOPS = {}
for name, x, y in LAY:
    before = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GD, name + '.glb'))
    new = [o for o in sc.objects if o not in before]; root = [o for o in new if o.parent is None]
    for o in root: o.location.x += x; o.location.y += y
    for o in new:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
    bpy.context.view_layer.update()
    zmax = max((o.matrix_world @ Vector(c)).z for o in new if o.type == 'MESH' and o.name.startswith('LOD0') for c in o.bound_box)
    TOPS[name] = (x, y, zmax)
g = bpy.data.meshes.new('ground'); g.from_pydata([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], [], [(0, 1, 2, 3)])
go = bpy.data.objects.new('ground', g); sc.collection.objects.link(go); gm = bpy.data.materials.new('gr'); gm.use_nodes = True
gb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); gb.inputs['Base Color'].default_value = (0.09, 0.09, 0.1, 1); gb.inputs['Roughness'].default_value = 0.9; g.materials.append(gm)

for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except TypeError: pass
try: sc.view_settings.view_transform = 'AgX'
except Exception: pass
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = next(n for n in wn.nodes if n.type == 'BACKGROUND')
# небето: градиент по височината (хоризонт → зенит) — отразява се в стъклата
tc = wn.nodes.new('ShaderNodeTexCoord'); sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tc.outputs['Generated'], sepw.inputs[0])
ramp = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(sepw.outputs[2], ramp.inputs[0]); wn.links.new(ramp.outputs[0], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 5000
def look(pos, tgt):
    cam.location = Vector(pos); cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
TOD = {   # (зенит, хоризонт, сила на небето, слънце: енергия, цвят, височина°, азимут°, emission, k — част от светнатите прозорци)
    'den':   ((0.25, 0.45, 0.85), (0.75, 0.84, 0.95), 1.0, 4.0, (1, 0.97, 0.92), 48, 35, 0.0, 1.0),
    'zalez': ((0.16, 0.18, 0.4), (1.0, 0.55, 0.28), 0.8, 2.2, (1, 0.55, 0.3), 6, 250, 1.2, 0.45),
    'nosht': ((0.01, 0.015, 0.04), (0.05, 0.06, 0.12), 0.5, 0.08, (0.6, 0.7, 1.0), 40, 30, 2.4, 0.85)}
def set_tod(k):
    zen, hor, st, e, sc_, el, az, em, kk = TOD[k]
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*hor, 1); ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (*zen, 1)
    bg.inputs[1].default_value = st; sun.data.energy = e; sun.data.color = sc_; sun.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    bs.inputs['Emission Strength'].default_value = em; gt.inputs[1].default_value = 1 - kk
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; cam.data.lens = 28
for k in TOD:
    set_tod(k); look((330, -470, 150), (15, 0, 150)); sc.render.filepath = os.path.join(OUT, f'silue_{k}.png'); bpy.ops.render.render(write_still=True)
# отблизо върховете нощем
set_tod('nosht'); sc.render.resolution_x, sc.render.resolution_y = 520, 520; cam.data.lens = 50
for name in ('neb_stapala', 'neb_korona', 'neb_violet', 'neb_shpil', 'neb_sin', 'neb_zlato', 'neb_toplo', 'neb_dvoini'):
    x, y, z = TOPS[name]; t = (x, y, z - 45); look((x + 95, y - 150, z + 60), t)
    sc.render.filepath = os.path.join(OUT, f'vrah_{name}.png'); bpy.ops.render.render(write_still=True)
print('SILUE OK')
