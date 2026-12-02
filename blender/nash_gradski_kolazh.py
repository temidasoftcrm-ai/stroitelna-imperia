# Колаж „старо/ново“ за НАШИТЕ градски сгради (nash_gradski.py) — по ролите: свалените от assets/heavy/blocks2 до нашите кандидати,
# ¾ отгоре денем + няколко нощни; под всяка — △ и KB. Два режима:
#   blender -b --factory-startup --python nash_gradski_kolazh.py -- render <raw папка с нашите GLB> <папка за кадрите>   (през kl_tezhko.sh)
#   python3 nash_gradski_kolazh.py sastavi <папка с кадрите> <assets/nashi/gradski/gradski.json> <изход.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
STARI = os.path.join(HERE, '../assets/heavy/blocks2')
ROWS = [
    ('Градски къщи 3–4 ет.', ['pp-townhouse', 'pp-brown', 'pp-green'], ['gradska_kashta_eu_01', 'gradska_kashta_eu_02', 'gradska_kashta_us_01', 'gradska_kashta_us_02']),
    ('Brownstone / walk-up (външни стълби)', ['brooklyn', 'pp-sfhouse', 'pp-apart'], ['brownstone_01', 'brownstone_02', 'walkup_us_01']),
    ('Тухлени жилищни 4–6 ет.', ['townhouse', 'pp-burhouse', 'lenox', 'midwest', 'n1st'], ['zhilishtna_eu_01', 'zhilishtna_eu_02', 'zhilishtna_us_01']),
    ('Ъглови с магазин на партера', ['pp-redcorner', 'brickshop'], ['aglova_eu_01', 'aglova_us_01']),
    ('Банка / обществена (колони)', ['oldbank', 'pp-bigbld', 'washst', 'montgomery'], ['banka_01', 'obshtestvena_01']),
    ('Средноетажни 8–12 и високи 15–20 ет.', ['hirise', 'nyhirise'], ['sredna_01', 'sredna_02', 'visoka_01', 'visoka_02']),
    ('Офиси 5–8 ет.', ['office1', 'office3', 'office4'], ['ofis_01', 'ofis_02']),
]
NOSHT = ['gradska_kashta_eu_01', 'brownstone_01', 'walkup_us_01', 'aglova_us_01', 'banka_01', 'sredna_01', 'visoka_02', 'ofis_01']

if sys.argv[1:2] == ['sastavi'] or (len(sys.argv) > 1 and sys.argv[1] == 'sastavi'):
    from PIL import Image, ImageDraw, ImageFont
    KD, JS, OUTJ = sys.argv[2:5]; NEW = {m['name']: m for m in json.load(open(JS))}
    OLD = json.load(open(os.path.join(HERE, 'out/gradski/stari/info.json')))
    F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed' + ('-Bold' if b else '') + '.ttf', s)
    TW, TH, LH, HDR = 250, 250, 44, 30
    rows = ROWS + [('Нощ — нашите (нощната карта)', [], NOSHT)]
    ncol = max(len(o) + len(n) for _, o, n in rows) + 1
    W = ncol * TW + 20; H = 90 + len(rows) * (HDR + TH + LH + 10)
    im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im)
    tot_o = sum(OLD[k]['kb'] for k in OLD); tot_n = sum(NEW[k]['kb'] + NEW[k]['kb_lod1'] for k in NEW)
    d.text((14, 10), 'Строителна империя — НАШИТЕ градски сгради (20) срещу свалените от blocks2 (22)', font=F(30), fill=(30, 30, 34))
    d.text((14, 50), f'Свалени: {len(OLD)} GLB, {tot_o / 1024:.1f} MB, всяка със свои текстури.   Наши: 20 × (LOD0+LOD1) = {tot_n / 1024:.2f} MB + общ атлас 2048² (webp ден+нощ) → 1 материал.   △ = LOD0 (LOD1 в скоби)',
           font=F(17, False), fill=(60, 60, 66))
    y = 90
    for title, old, new in rows:
        d.text((14, y + 4), title, font=F(21), fill=(30, 30, 34)); y += HDR; x = 10
        night = title.startswith('Нощ')
        for k, nm in enumerate(old + ([None] if old else []) + new):
            if nm is None: d.line([(x + 8, y + 10), (x + 8, y + TH + LH - 6)], fill=(180, 60, 50), width=3); x += 20; continue
            isnew = nm in NEW; p = os.path.join(KD, f"{'n' if isnew else 's'}_{nm}_{'nosht' if night else 'den'}.png")
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((TW - 6, TH - 6), Image.LANCZOS), (x + 3, y + 3))
            d.rectangle([x + 2, y + 2, x + TW - 3, y + TH - 3], outline=(46, 140, 70) if isnew else (180, 60, 50), width=2)
            if isnew: m = NEW[nm]; l1 = f"{m['tris']:,} △ ({m['lod1']}) · {m['kb']:.0f} KB".replace(',', ' '); l2 = f"НАША · {m['region']} · {m['floors']} ет."
            else: m = OLD[nm]; l1 = f"{m['tris']:,} △ · {m['kb']:,} KB".replace(',', ' '); l2 = 'свалена'
            d.text((x + 4, y + TH + 2), nm, font=F(15), fill=(20, 20, 24)); d.text((x + 4, y + TH + 21), l1 + '  ' + l2, font=F(12, False), fill=(46, 120, 60) if isnew else (150, 50, 40))
            x += TW
        y += TH + LH + 10
    im.save(OUTJ, quality=88); print('колаж', OUTJ, im.size); sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector, Matrix
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/gradski/atlas_gradski')

def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x = sc.render.resolution_y = 420
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(30))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    return sc, next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), sun, cam

def mat_atlas(m):
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; return bs

def shot(path, isnew, nm):
    sc, bg, sun, cam = scene(); bpy.ops.import_scene.gltf(filepath=path)
    ms = [o for o in sc.objects if o.type == 'MESH']; bss = []
    if isnew:
        for o in ms:
            for m in o.data.materials: bss.append(mat_atlas(m))
    else:
        for o in sc.objects:
            if o.type in ('LIGHT', 'CAMERA') and o not in (sun, cam): o.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in ms:
        me = o.evaluated_get(dg).to_mesh(); pts += [o.matrix_world @ v.co for v in me.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; L = (mx - mn).length; dv = Vector((0.95, -1.25, 0.85)).normalized()
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    cam.data.ortho_scale = max(max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs)) * 1.08
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale
    tods = ['den'] + (['nosht'] if (isnew and nm in NOSHT) else [])
    for tod in tods:
        if tod == 'den': bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); [setattr(b.inputs['Emission Strength'], 'default_value', 0.0) for b in bss]
        else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); [setattr(b.inputs['Emission Strength'], 'default_value', 2.2) for b in bss]
        sc.render.filepath = os.path.join(KD, f"{'n' if isnew else 's'}_{nm}_{tod}.png"); bpy.ops.render.render(write_still=True); print('KADAR', nm, tod)

only = ARGV[3].split(',') if len(ARGV) > 3 else None
for _, old, new in ROWS:
    for nm in old:
        if (only is None or nm in only) and not os.path.exists(os.path.join(KD, f's_{nm}_den.png')): shot(os.path.join(STARI, nm + '.glb'), False, nm)
    for nm in new:
        if only is None or nm in only: shot(os.path.join(RAW, nm + '.glb'), True, nm)
