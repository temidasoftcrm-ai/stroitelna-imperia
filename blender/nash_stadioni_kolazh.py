# Колаж „свалени / наши“ за НАШИТЕ стадиони (nash_stadioni.py): свалените от assets/heavy/stadium и stadium2 до нашите,
# ¾ отгоре денем + нощем (нашите — осветено игрище, прожектори, LED лента); под всеки — △ и KB. Два режима:
#   blender -b --factory-startup --python nash_stadioni_kolazh.py -- render <raw папка с нашите GLB> <папка за кадрите> [само,тези]   (през kl_tezhko.sh)
#   python3 nash_stadioni_kolazh.py sastavi <папка с кадрите> <assets/nashi/stadioni/stadioni.json> <изход.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
HEAVY = os.path.join(HERE, '../assets/heavy')
ROWS = [   # (заглавие, свалените (относителни пътища), нашите)
    ('Малък градски стадион — нов размер (няма свален родов)', [], ['stadion_malak']),
    ('Среден — заменя stadium/stadium („Екана“, родовият национален стадион)', ['stadium/stadium'], ['stadion_sreden']),
    ('Голям — заменя stadium2/sf-alwakrah (общият стадион на световното)', ['stadium2/sf-alwakrah'], ['stadion_golyam']),
    ('Забележителности — НЕ се заменят (решение на потребителя)', ['stadium/campnou', 'stadium/olympia', 'stadium2/sf-bernabeu', 'stadium2/sf-stadefrance'], []),
    ('', ['stadium2/sf-maracana', 'stadium2/sf-bombonera', 'stadium2/sf-azteca'], []),
]
def key(nm): return nm.replace('/', '__')

if len(sys.argv) > 1 and sys.argv[1] == 'sastavi':
    from PIL import Image, ImageDraw, ImageFont
    KD, JS, OUTJ = sys.argv[2:5]; NEW = {m['name']: m for m in json.load(open(JS))}
    OLD = {}
    for _, old, _n in ROWS:
        for o in old:
            p = os.path.join(KD, 's_' + key(o) + '.json')
            OLD[o] = json.load(open(p)) if os.path.exists(p) else {'tris': 0}
            OLD[o]['kb'] = round(os.path.getsize(os.path.join(HEAVY, o + '.glb')) / 1024)
    F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed' + ('-Bold' if b else '') + '.ttf', s)
    TW, TH, LH, HDR = 300, 300, 48, 32
    W = 5 * TW + 60; H = 110 + len(ROWS) * (HDR + TH + LH + 6)
    im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im)
    tot_o = sum(OLD[k]['kb'] for k in OLD); tot_n = sum(NEW[k]['kb'] + NEW[k]['kb_lod1'] for k in NEW)
    tri_o = sum(OLD[k]['tris'] for k in OLD); tri_n = sum(NEW[k]['tris'] for k in NEW)
    d.text((14, 10), f'Строителна империя — НАШИТЕ стадиони ({len(NEW)}) срещу свалените ({len(OLD)}) от stadium / stadium2', font=F(30), fill=(30, 30, 34))
    d.text((14, 52), f'Свалени: {len(OLD)} GLB, {tot_o / 1024:.1f} MB, {tri_o:,} △, всеки със свои текстури.   Наши: {len(NEW)} × (LOD0+LOD1) = {tot_n:.0f} KB, {tri_n:,} △ + общ атлас 2048² (webp).'.replace(',', ' '),
           font=F(17, False), fill=(60, 60, 66))
    d.text((14, 76), 'Зелена рамка — наш (ден, после нощ: осветено игрище, прожектори, LED, входове); червена — свален. Родовите се заменят; забележителностите — не.', font=F(15, False), fill=(90, 90, 96))
    y = 110
    for title, old, new in ROWS:
        if title: d.text((14, y + 4), title, font=F(21), fill=(30, 30, 34))
        y += HDR; x = 10
        cells = [(o, 'den') for o in old] + ([None] if old and new else []) + [(n, t) for n in new for t in ('den', 'nosht')]
        for c in cells:
            if c is None: d.line([(x + 8, y + 10), (x + 8, y + TH + LH - 6)], fill=(180, 60, 50), width=3); x += 20; continue
            nm, tod = c; isnew = nm in NEW; p = os.path.join(KD, f"{'n_' + nm if isnew else 's_' + key(nm)}_{tod}.png")
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((TW - 6, TH - 6), Image.LANCZOS), (x + 3, y + 3))
            d.rectangle([x + 2, y + 2, x + TW - 3, y + TH - 3], outline=(46, 140, 70) if isnew else (180, 60, 50), width=2)
            if isnew: m = NEW[nm]; l1 = f"{m['tris']:,} △ (LOD1 {m['lod1']}) · {m['kb']:.0f}+{m['kb_lod1']:.0f} KB".replace(',', ' '); l2 = f"{m['mesta']:,} места · {m['w']:.0f}×{m['d']:.0f}×{m['h']:.0f} м".replace(',', ' ') + (' · нощ' if tod == 'nosht' else '')
            else: m = OLD[nm]; l1 = f"{m['tris']:,} △ · {m['kb']:,} KB".replace(',', ' '); l2 = 'свален'
            d.text((x + 4, y + TH + 2), nm, font=F(15), fill=(20, 20, 24)); d.text((x + 4, y + TH + 21), l1, font=F(13, False), fill=(46, 120, 60) if isnew else (150, 50, 40))
            d.text((x + 4, y + TH + 35), l2[:48], font=F(11, False), fill=(90, 90, 96))
            x += TW
        y += TH + LH + 6
    im.save(OUTJ, quality=88); print('колаж', OUTJ, im.size); sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/stadioni/atlas_stadioni')

def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x = sc.render.resolution_y = 520
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(30))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    return sc, next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), sun, cam

def mat_atlas(m):   # като в играта: alpha на нощната карта = група; кадърът „нощ“ — вечерта на мача (k = 1 → всичко свети)
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; return bs

def shot(path, isnew, nm):
    sc, bg, sun, cam = scene()
    try: bpy.ops.import_scene.gltf(filepath=path)
    except Exception as e: print('Error import', nm, e); return
    ms = [o for o in sc.objects if o.type == 'MESH']; bss = []
    if isnew:
        for m in {m for o in ms for m in o.data.materials}: bss.append(mat_atlas(m))   # LOD0 и прожекторите делят материала
    else:
        for o in sc.objects:
            if o.type in ('LIGHT', 'CAMERA') and o not in (sun, cam): o.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get(); pts = []; tris = 0
    for o in ms:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
        mw = o.matrix_world; vs = me.vertices; step = max(1, len(vs) // 20000)
        pts += [mw @ vs[i].co for i in range(0, len(vs), step)]; oe.to_mesh_clear()
    if not isnew: json.dump({'tris': tris}, open(os.path.join(KD, 's_' + key(nm) + '.json'), 'w'))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; L = (mx - mn).length; dv = Vector((0.95, -1.25, 0.85)).normalized()
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    cam.data.ortho_scale = max(max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs)) * 1.04
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale
    for tod in (['den', 'nosht'] if isnew else ['den']):
        if tod == 'den': bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); [setattr(b.inputs['Emission Strength'], 'default_value', 0.0) for b in bss]
        else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); [setattr(b.inputs['Emission Strength'], 'default_value', 1.3) for b in bss]
        sc.render.filepath = os.path.join(KD, f"{'n_' + nm if isnew else 's_' + key(nm)}_{tod}.png"); bpy.ops.render.render(write_still=True); print('KADAR', nm, tod)

only = ARGV[3].split(',') if len(ARGV) > 3 else None
for _, old, new in ROWS:
    for nm in old:
        if (only is None or nm in only or 'stari' in only) and not os.path.exists(os.path.join(KD, f's_{key(nm)}_den.png')): shot(os.path.join(HEAVY, nm + '.glb'), False, nm)
    for nm in new:
        if (only is None or nm in only) and os.path.exists(os.path.join(RAW, nm + '.glb')): shot(os.path.join(RAW, nm + '.glb'), True, nm)
