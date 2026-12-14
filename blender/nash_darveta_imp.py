# Импостори на дървета от БИБЛИОТЕКАТА (12.12.2026, Строителна империя, част 10): ~/3D_biblioteka/nashi/priroda/darveta/<дърво>_lod1.glb → изглед отстрани + отгоре (RGBA, прозрачен фон).
#   Дърветата НЕ са нови — рендерират се готовите (Клетва от пепел, 02.12) с техните кора/листа; в сглобките (sentral_park, arka_vashington) всяко дърво = 2 кръстосани + 1 хоризонтално квадче (6 △).
#   ~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh blender darveta_imp -- blender -b --factory-startup --python nash_darveta_imp.py   → out/darveta_imp/{<дърво>_bok.png, <дърво>_gore.png, darveta_imp.json}
import bpy, math, os, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.expanduser('~/3D_biblioteka/nashi/priroda/darveta'); OUT = os.path.join(HERE, 'out', 'darveta_imp'); os.makedirs(OUT, exist_ok=True)
DARVETA = ['dab_1', 'dab_5', 'buk_0', 'varba_0', 'breza_2', 'dab_3']
BW, BH, GS = 256, 320, 192
J = {}
for ime in DARVETA:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(LIB, f'darvo_{ime}_lod1.glb')); o = next(x for x in bpy.data.objects if x.type == 'MESH'); vid = ime.split('_')[0]
    for m in o.data.materials:
        nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tx = nt.nodes.new('ShaderNodeTexImage'); lista = 'lista' in m.name
        tx.image = bpy.data.images.load(os.path.join(LIB, f'{vid}_{"lista" if lista else "kora"}_c.webp')); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(tx.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.92, .98, .88, 1) if lista else (1, 1, 1, 1); nt.links.new(mx.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9
        if lista:
            nt.links.new(tx.outputs[1], bs.inputs['Alpha'])
            try: m.surface_render_method = 'DITHERED'
            except Exception: pass
    bpy.context.view_layer.update(); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y0, y1 = min(v.y for v in bb), max(v.y for v in bb); zt = max(v.z for v in bb); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .7, .8, 1); bg.inputs[1].default_value = .9
    sl = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so); so.rotation_euler = (math.radians(42), 0, math.radians(-30)); sl.energy = 3.2; sl.angle = .1
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 400
    # отстрани (гледано от −Y на Blender = +Z в three): кадърът от земята (корените се режат) до върха
    fh = max(zt * 1.03, max(x1 - x0, y1 - y0) * 1.04 * BH / BW); fw = fh * BW / BH
    cd.ortho_scale = fh; cam.location = (cx, cy - 120, fh / 2); cam.rotation_euler = (math.radians(90), 0, 0); sc.render.resolution_x, sc.render.resolution_y = BW, BH
    sc.render.filepath = os.path.join(OUT, f'{ime}_bok.png'); bpy.ops.render.render(write_still=True)
    # отгоре
    gs = max(x1 - x0, y1 - y0) * 1.04; cd.ortho_scale = gs; cam.location = (cx, cy, zt + 60); cam.rotation_euler = (0, 0, 0); sc.render.resolution_x = sc.render.resolution_y = GS
    sc.render.filepath = os.path.join(OUT, f'{ime}_gore.png'); bpy.ops.render.render(write_still=True)
    J[ime] = dict(bok=[round(fw, 3), round(fh, 3)], gore=round(gs, 3), h=round(zt, 2), shir=round(max(x1 - x0, y1 - y0), 2))
json.dump(J, open(os.path.join(OUT, 'darveta_imp.json'), 'w'), indent=1); print('OK импостори', J)
