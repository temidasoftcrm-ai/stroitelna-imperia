# Колаж „старо/ново“ за НАШИТЕ пристанищни съоръжения (nash_pristanishte.py): свалените от assets/heavy/port до нашите,
# ¾ отгоре денем + нощем (нашите); под всяка — △ и KB; последният ред — подвижните части в движение (стрелата вдигната и т.н.). Два режима:
#   blender -b --factory-startup --python nash_pristanishte_kolazh.py -- render <raw папка с нашите GLB> <папка за кадрите> [само,тези]   (през kl_tezhko.sh)
#   python3 nash_pristanishte_kolazh.py sastavi <папка с кадрите> <assets/nashi/pristanishte/pristanishte.json> <изход.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
HEAVY = os.path.join(HERE, '../assets/heavy')
ROWS = [   # (заглавие, свалените (относителни пътища), нашите)
    ('Контейнерен кран STS', ['port/sf-stscrane'], ['kran_sts']),
    ('Козлов кран (двора) · страдъл кар', ['port/sf-gantry', 'port/sf-straddle'], ['kran_kozlov', 'stradal_kar']),
    ('Зърнен терминал', ['port/sf-grain'], ['zarnen_terminal']),
    ('Фар · пристанищен склад', ['port/sf-lighthouse', 'port/sf-warehouse'], ['far', 'sklad_kei']),
]
ANIM = ['kran_sts', 'kran_kozlov', 'stradal_kar', 'far']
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
    TW, TH, LH, HDR = 230, 230, 44, 30
    rows = []
    for t, o, n in ROWS: rows.append((t, o, n, 'den')); rows.append(('   ↳ нощ — нашите', [], n, 'nosht'))
    rows.append(('Подвижните части: STS — стрелата вдигната, количката отзад · козлов — порталът и количката преместени · страдъл — платформата горе · фар — лещата завъртяна', [], list(ANIM), 'anim'))
    ncol = max(len(o) + len(n) for _, o, n, _t in rows) + 1
    ncol = max(ncol, len(ANIM)); W = max(1500, ncol * TW + 40); H = 100 + len(rows) * (HDR + TH + LH + 6)
    im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im)
    tot_o = sum(OLD[k]['kb'] for k in OLD); tot_n = sum(NEW[k]['kb'] + NEW[k]['kb_lod1'] for k in NEW)
    tri_o = sum(OLD[k]['tris'] for k in OLD); tri_n = sum(NEW[k]['tris'] for k in NEW)
    d.text((14, 10), f'Строителна империя — НАШИТЕ пристанищни съоръжения ({len(NEW)}) срещу свалените ({len(OLD)}) от assets/heavy/port', font=F(30), fill=(30, 30, 34))
    d.text((14, 52), f'Свалени: {len(OLD)} GLB, {tot_o / 1024:.1f} MB, {tri_o:,} △, всяка със свои текстури.   Наши: {len(NEW)} × (LOD0+LOD1) = {tot_n / 1024:.2f} MB, {tri_n:,} △ + общ атлас 2048² (webp ден + нощ) → 1 материал.   △ = LOD0 (LOD1 в скоби)'.replace(',', ' '),
           font=F(17, False), fill=(60, 60, 66))
    y = 100
    for title, old, new, tod in rows:
        d.text((14, y + 4), title, font=F(21 if tod == 'den' else 17), fill=(30, 30, 34)); y += HDR; x = 10
        cells = old + ([None] if old else ([None] if tod == 'nosht' else [])) + new
        if tod == 'anim': pass
        elif tod == 'nosht': x += sum(TW for _ in ROWS[[r[0] for r in ROWS].index(next(r[0] for r in ROWS if r[2] == new))][1])
        for nm in cells:
            if nm is None: d.line([(x + 8, y + 10), (x + 8, y + TH + LH - 6)], fill=(180, 60, 50), width=3); x += 20; continue
            isnew = nm in NEW; p = os.path.join(KD, f"{'n_' + nm if isnew else 's_' + key(nm)}_{tod}.png")
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((TW - 6, TH - 6), Image.LANCZOS), (x + 3, y + 3))
            d.rectangle([x + 2, y + 2, x + TW - 3, y + TH - 3], outline=(46, 140, 70) if isnew else (180, 60, 50), width=2)
            if isnew and tod == 'anim': m = NEW[nm]; l1 = ', '.join(c for c in m['chasti'] if not c.startswith('kolelo_')); l2 = m['rol']
            elif isnew: m = NEW[nm]; l1 = f"{m['tris']:,} △ ({m['lod1']}) · {m['kb']:.0f}+{m['kb_lod1']:.0f} KB".replace(',', ' '); l2 = m['rol']
            else: m = OLD[nm]; l1 = f"{m['tris']:,} △ · {m['kb']:,} KB".replace(',', ' '); l2 = 'свалена'
            d.text((x + 4, y + TH + 2), nm, font=F(14), fill=(20, 20, 24)); d.text((x + 4, y + TH + 21), l1, font=F(12, False), fill=(46, 120, 60) if isnew else (150, 50, 40))
            d.text((x + 4, y + TH + 34), l2[:34], font=F(10, False), fill=(90, 90, 96))
            x += TW
        y += TH + LH + 6
    im.save(OUTJ, quality=88); print('колаж', OUTJ, im.size); sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/pristanishte/atlas_pristanishte')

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

def mat_atlas(m):   # като в играта: alpha на нощната карта = група; кадърът „нощ“ — ~20 ч (k = 1 → всичко свети)
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(ATL + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(ATL + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
    bs.inputs['Roughness'].default_value = 0.85; return bs

def pose(sc, nm):   # подвижните части (в Blender: Z нагоре, морето към −Y)
    O = {o.name: o for o in sc.objects}
    for o in O.values(): o.rotation_mode = 'XYZ'   # glTF внася с кватерниони
    if nm == 'kran_sts': O['strela'].rotation_euler.x = math.radians(-78); O['kolichka'].location.y += 40
    if nm == 'kran_kozlov': O['portal'].location.x += 8; O['kolichka'].location.y -= 6
    if nm == 'stradal_kar': O['platforma'].location.z += 0.8; [setattr(O[f'kolelo_{k}'].rotation_euler, 'y', 0.6) for k in range(8)]
    if nm == 'far': O['far_svetlina'].rotation_euler.z = math.radians(50)
def shot(path, isnew, nm, anim=False):
    sc, bg, sun, cam = scene()
    try: bpy.ops.import_scene.gltf(filepath=path)
    except Exception as e: print('Error import', nm, e); return
    if anim: pose(sc, nm); bpy.context.view_layer.update()
    ms = [o for o in sc.objects if o.type == 'MESH']; bss = []
    if isnew:
        seen = set()   # един общ материал за всички части — само веднъж
        for o in ms:
            for m in o.data.materials:
                if m.name not in seen: seen.add(m.name); bss.append(mat_atlas(m))
    else:
        for o in sc.objects:
            if o.type in ('LIGHT', 'CAMERA') and o not in (sun, cam): o.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get(); pts = []; tris = 0
    for o in ms:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); pts += [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    if not isnew: json.dump({'tris': tris}, open(os.path.join(KD, 's_' + key(nm) + '.json'), 'w'))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; L = (mx - mn).length; dv = Vector((0.95, -1.25, 0.85)).normalized()
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    cam.data.ortho_scale = max(max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs)) * 1.08
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale
    for tod in (['anim'] if anim else ['den', 'nosht'] if isnew else ['den']):
        if tod in ('den', 'anim'): bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); [setattr(b.inputs['Emission Strength'], 'default_value', 0.0) for b in bss]
        else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); [setattr(b.inputs['Emission Strength'], 'default_value', 2.2) for b in bss]
        sc.render.filepath = os.path.join(KD, f"{'n_' + nm if isnew else 's_' + key(nm)}_{tod}.png"); bpy.ops.render.render(write_still=True); print('KADAR', nm, tod)

only = ARGV[3].split(',') if len(ARGV) > 3 else None
for _, old, new in ROWS:
    for nm in old:
        if (only is None or nm in only or 'stari' in only) and not os.path.exists(os.path.join(KD, f's_{key(nm)}_den.png')): shot(os.path.join(HEAVY, nm + '.glb'), False, nm)
    for nm in new:
        if (only is None or nm in only) and os.path.exists(os.path.join(RAW, nm + '.glb')): shot(os.path.join(RAW, nm + '.glb'), True, nm)
for nm in ANIM:
    if only is None or nm in only: shot(os.path.join(RAW, nm + '.glb'), True, nm, anim=True)
