# Колаж „свалени/наши“ за НАШИЯ офис на фирмата по нива (nash_ofis.py): горе — свалените assets/heavy/office/office-l* в реда на нивата
# (OFFICE2: ниво 4 → office-l5, ниво 5 → office-l4), долу — нашите ofis_l1…l10 денем и нощем (¾ отгоре); под всеки — △ и KB.
# Най-отдолу — редицата на нашите в ЕДИН мащаб (истинските височини 2,9…92 м), ден и нощ (осветеният връх).
#   blender -b --factory-startup --python nash_ofis_kolazh.py -- render <raw папка с нашите GLB> <папка за кадрите>   (през kl_tezhko.sh)
#   python3 nash_ofis_kolazh.py sastavi <папка с кадрите> <assets/nashi/ofis/ofis.json> <изход.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
HEAVY = next((p for p in (os.path.join(HERE, '../assets/heavy/office'), os.path.join(HERE, '../assets/_svaleni/office')) if os.path.exists(os.path.join(p, 'office-l1.glb'))), os.path.join(HERE, '../assets/_svaleni/office'))   # свалените са преместени в assets/_svaleni/office
FILE_OF_LV = {1: 1, 2: 2, 3: 3, 4: 5, 5: 4, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10}
H_LV = [2.9, 7.5, 11, 15, 20, 27, 37, 50, 68, 92]   # OFFICE2 (свалените); нашите 6–10 са за hq-levels3: 60/90/130/170/220 м

if len(sys.argv) > 1 and sys.argv[1] == 'sastavi':
    from PIL import Image, ImageDraw, ImageFont
    KD, JS, OUTJ = sys.argv[2:5]; NEW = {m['lv']: m for m in json.load(open(JS))}
    F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed' + ('-Bold' if b else '') + '.ttf', s)
    TW, TH, LH, HDR = 250, 250, 50, 34
    W = 10 * TW + 30; LINE = Image.open(os.path.join(KD, 'redica_den.png')); lw = W - 20; lh = int(LINE.size[1] * lw / LINE.size[0])
    KU = [Image.open(os.path.join(KD, f'kuli_{t}.png')).convert('RGB') for t in ('den', 'nosht')]; kw = (W - 30) // 2; kh_ = int(KU[0].size[1] * kw / KU[0].size[0])
    H = 110 + 3 * (HDR + TH + LH + 6) + 2 * (HDR + lh + 6) + HDR + kh_ + 16
    im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im)
    OLD = {lv: json.load(open(os.path.join(KD, f's_{lv}.json'))) for lv in range(1, 11)}
    for lv in OLD: OLD[lv]['kb'] = round(os.path.getsize(os.path.join(HEAVY, f'office-l{FILE_OF_LV[lv]}.glb')) / 1024)
    tot_o = sum(OLD[k]['kb'] for k in OLD); tot_n = sum(NEW[k]['kb'] + NEW[k]['kb_lod1'] for k in NEW); tri_o = sum(OLD[k]['tris'] for k in OLD); tri_n = sum(NEW[k]['tris'] for k in NEW)
    d.text((14, 10), 'Строителна империя — НАШИЯТ офис на фирмата по нива 1–10 (ofis_l1…l10) срещу свалените office-l* (Sketchfab, CC BY)', font=F(30), fill=(30, 30, 34))
    d.text((14, 54), f'Свалени: 10 GLB, {tot_o / 1024:.1f} MB, {tri_o:,} △, всеки със свои текстури.   Наши: 10 × (LOD0+LOD1) = {tot_n:.0f} KB, {tri_n:,} △ + общ атлас 2048² (webp ден + нощ) → 1 материал.   △ = LOD0 (LOD1 в скоби); 1–5: височината по OFFICE2 (k = 1); 6–10: тънки кули за hq-levels3 (60/90/130/170/220 м)'.replace(',', ' '), font=F(17, False), fill=(60, 60, 66))
    y = 110
    for title, kind in (('Свалени (в реда на нивата; ниво 4 = office-l5, ниво 5 = office-l4)', 's'), ('Наши — ден', 'den'), ('Наши — нощ (~20 ч, всичко свети; табела, лого, лоби, фенер/корона и ъглите — винаги)', 'nosht')):
        d.text((14, y + 6), title, font=F(21), fill=(30, 30, 34)); y += HDR; x = 15
        for lv in range(1, 11):
            p = os.path.join(KD, f's_{lv}_den.png' if kind == 's' else f'n_{lv}_{kind}.png')
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((TW - 6, TH - 6), Image.LANCZOS), (x + 3, y + 3))
            new = kind != 's'; d.rectangle([x + 2, y + 2, x + TW - 3, y + TH - 3], outline=(46, 140, 70) if new else (180, 60, 50), width=2)
            if new: m = NEW[lv]; l1 = f"ofis_l{lv} · {m['h']:g} м · {m['floors']} ет."; l2 = f"{m['tris']:,} △ ({m['lod1']}) · {m['kb']:.0f}+{m['kb_lod1']:.0f} KB · {m['w']:g}×{m['d']:g} м".replace(',', ' ')
            else: m = OLD[lv]; l1 = f"ниво {lv}: office-l{FILE_OF_LV[lv]} → {H_LV[lv - 1]:g} м"; l2 = f"{m['tris']:,} △ · {m['kb']:,} KB · {m['w']:.0f}×{m['d']:.0f}×{m['h']:.0f} м (файл)".replace(',', ' ')
            d.text((x + 4, y + TH + 2), l1, font=F(15), fill=(20, 20, 24)); d.text((x + 4, y + TH + 24), l2, font=F(12, False), fill=(46, 120, 60) if new else (150, 50, 40))
            x += TW
        y += TH + LH + 6
    for title, f in (('Наши в един мащаб (истинските височини) — ден', 'redica_den.png'), ('— нощ', 'redica_nosht.png')):
        d.text((14, y + 6), title, font=F(21), fill=(30, 30, 34)); y += HDR
        im.paste(Image.open(os.path.join(KD, f)).convert('RGB').resize((lw, lh), Image.LANCZOS), (10, y)); y += lh + 6
    d.text((14, y + 6), 'Кулите 6–10 отблизо (един мащаб): ден | нощ', font=F(21), fill=(30, 30, 34)); y += HDR
    for i, k_ in enumerate(KU): im.paste(k_.resize((kw, kh_), Image.LANCZOS), (10 + i * (kw + 10), y))
    im.save(OUTJ, quality=88); print('колаж', OUTJ, im.size); sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/ofis/atlas_ofis')

def scene(rx=420, ry=420):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(30))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    return sc, next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), sun, cam

def mat_atlas(m):   # като в играта: alpha на нощната карта = група; кадърът „нощ“ — ~20 ч (k = 1 → всичко свети)
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.7; return bs

def frame(cam, pts, dv, pad=1.08):
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; L = (mx - mn).length; dv = dv.normalized()
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    sx, sy = max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs); r = bpy.context.scene.render
    asp = r.resolution_x / r.resolution_y; cam.data.ortho_scale = max(sx, sy * asp) * pad
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale

def light(sc, bg, sun, bss, tod):
    if tod == 'den': bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); [setattr(b.inputs['Emission Strength'], 'default_value', 0.0) for b in bss]
    else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); [setattr(b.inputs['Emission Strength'], 'default_value', 2.2) for b in bss]

def mesh_pts(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []; tris = 0
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); pts += [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    return pts, tris

def shot(path, isnew, lv):
    sc, bg, sun, cam = scene()
    bpy.ops.import_scene.gltf(filepath=path)
    ms = [o for o in sc.objects if o.type == 'MESH']; bss = []
    if isnew:
        for m in {m for o in ms for m in o.data.materials}: bss.append(mat_atlas(m))
    for o in sc.objects:
        if o.type in ('LIGHT', 'CAMERA') and o not in (sun, cam): o.hide_render = True
    pts, tris = mesh_pts(ms)
    if not isnew:
        mn = [min(getattr(p, a) for p in pts) for a in 'xyz']; mx = [max(getattr(p, a) for p in pts) for a in 'xyz']
        json.dump({'tris': tris, 'w': mx[0] - mn[0], 'd': mx[1] - mn[1], 'h': mx[2] - mn[2]}, open(os.path.join(KD, f's_{lv}.json'), 'w'))
    frame(cam, pts, Vector((0.95, -1.25, 0.85)))
    for tod in (['den', 'nosht'] if isnew else ['den']):
        light(sc, bg, sun, bss, tod); sc.render.filepath = os.path.join(KD, f"{'n' if isnew else 's'}_{lv}_{tod}.png"); bpy.ops.render.render(write_still=True); print('KADAR', lv, tod)

def redica(lvs=range(1, 11), nm='redica', rx=2400, ry=900, dv=(0.25, -1.0, 0.32), gap=6.0):   # нашите в един мащаб, един до друг
    sc, bg, sun, cam = scene(rx, ry); x = 0.0; ms = []
    for lv in lvs:
        before = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, f'ofis_l{lv}.glb')); new = [o for o in sc.objects if o not in before]
        roots = [o for o in new if o.parent is None]; pts, _ = mesh_pts([o for o in new if o.type == 'MESH'])
        w = max(p.x for p in pts) - min(p.x for p in pts)
        for o in roots: o.location.x += x + w / 2
        x += w + gap; ms += [o for o in new if o.type == 'MESH']
    bss = [mat_atlas(m) for m in {m for o in ms for m in o.data.materials}]
    pl = bpy.data.objects.new('pod', bpy.data.meshes.new('pod')); sc.collection.objects.link(pl)
    pl.data.from_pydata([(-10, -40, 0), (x + 4, -40, 0), (x + 4, 40, 0), (-10, 40, 0)], [], [(0, 1, 2, 3)]); pm = bpy.data.materials.new('pod'); pm.diffuse_color = (0.5, 0.5, 0.5, 1); pl.data.materials.append(pm)
    pm.use_nodes = True; next(n for n in pm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.42, 0.42, 0.4, 1)
    bpy.context.view_layer.update(); pts, _ = mesh_pts(ms); frame(cam, pts, Vector(dv), pad=1.04)
    for tod in ('den', 'nosht'):
        light(sc, bg, sun, bss, tod); sc.render.filepath = os.path.join(KD, f'{nm}_{tod}.png'); bpy.ops.render.render(write_still=True); print('KADAR', nm, tod)

for lv in range(1, 11):
    if not os.path.exists(os.path.join(KD, f's_{lv}_den.png')): shot(os.path.join(HEAVY, f'office-l{FILE_OF_LV[lv]}.glb'), False, lv)
    shot(os.path.join(RAW, f'ofis_l{lv}.glb'), True, lv)
redica()
redica(range(6, 11), 'kuli', 1500, 1500, (0.55, -1.0, 0.18), 14.0)   # 6–10 — кулите отблизо
