# Колаж „старо/ново“ за НАШИТЕ летищни сгради (nash_letishte.py): свалените от assets/heavy/air до нашите,
# ¾ отгоре денем + нощем (нашите); под всяка — △ и KB; последният ред — ръкавите (rakav_*) завъртени към самолетите. Два режима:
#   blender -b --factory-startup --python nash_letishte_kolazh.py -- render <raw папка с нашите GLB> <папка за кадрите> [само,тези]   (през kl_tezhko.sh)
#   python3 nash_letishte_kolazh.py sastavi <папка с кадрите> <assets/nashi/letishte/letishte.json> <изход.jpg>
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
HEAVY = os.path.join(HERE, '../assets/heavy')
ROWS = [   # (заглавие, клетки): клетка = (име, ден/нощ/anim, изглед) — свалените са с „/“ в името; изглед B — откъм перона на големия терминал
    ('Терминал малък (ниво 1–2)', [('air/term-s', 'den', ''), None, ('terminal_mal', 'den', ''), ('terminal_mal', 'nosht', '')]),
    ('Терминал среден (ниво 3)', [('air/term-m', 'den', ''), None, ('terminal_sreden', 'den', ''), ('terminal_sreden', 'nosht', '')]),
    ('Терминал голям (ниво 4+) — откъм улицата', [('air/term-l', 'den', ''), None, ('terminal_golyam', 'den', ''), ('terminal_golyam', 'nosht', '')]),
    ('Терминал голям — откъм перона: ръкавите rakav_0…4 (вдясно — завъртени и удължени)', [('terminal_golyam', 'den', 'B'), ('terminal_golyam', 'nosht', 'B'), ('terminal_golyam', 'anim', 'B')]),
    ('Хангар', [('air/hangar2', 'den', ''), None, ('hangar', 'den', ''), ('hangar', 'nosht', '')]),
    ('Контролни кули: ниво 1–4 · от ниво 5', [('air/tower', 'den', ''), ('air/atc5', 'den', ''), None, ('kula', 'den', ''), ('kula_atc', 'den', ''), ('kula', 'nosht', ''), ('kula_atc', 'nosht', '')]),
]
def key(nm): return nm.replace('/', '__')
def fname(nm, tod, view): return ('s_' if '/' in nm else 'n_') + key(nm) + '_' + tod + view + '.png'

if len(sys.argv) > 1 and sys.argv[1] == 'sastavi':
    from PIL import Image, ImageDraw, ImageFont
    KD, JS, OUTJ = sys.argv[2:5]; NEW = {m['name']: m for m in json.load(open(JS))}
    OLD = {}
    for _, cells in ROWS:
        for c in cells:
            if c and '/' in c[0]:
                o = c[0]; pth = os.path.join(KD, 's_' + key(o) + '.json')
                OLD[o] = json.load(open(pth)) if os.path.exists(pth) else {'tris': 0}
                OLD[o]['kb'] = round(os.path.getsize(os.path.join(HEAVY, o + '.glb')) / 1024)
    F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed' + ('-Bold' if b else '') + '.ttf', s)
    TW, TH, LH, HDR = 300, 300, 46, 34
    W = 7 * TW + 60; H = 110 + len(ROWS) * (HDR + TH + LH + 8)
    im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im)
    tot_o = sum(OLD[k]['kb'] for k in OLD); tot_n = sum(NEW[k]['kb'] + NEW[k]['kb_lod1'] for k in NEW)
    tri_o = sum(OLD[k]['tris'] for k in OLD); tri_n = sum(NEW[k]['tris'] for k in NEW)
    d.text((14, 10), f'Строителна империя — НАШИТЕ летищни сгради ({len(NEW)}) срещу свалените ({len(OLD)}) от assets/heavy/air · летище „Ластовица“ (LST)', font=F(32), fill=(30, 30, 34))
    d.text((14, 56), f'Свалени: {len(OLD)} GLB, {tot_o / 1024:.1f} MB, {tri_o:,} △, всяка със свои текстури.   Наши: {len(NEW)} × (LOD0+LOD1) = {tot_n / 1024:.2f} MB, {tri_n:,} △ + общ атлас 2048² (webp ден + нощ) → 1 материал.   △ = LOD0 (LOD1 в скоби).   ¾ отгоре; нощ — всичко светнало (k = 1)'.replace(',', ' '),
           font=F(18, False), fill=(60, 60, 66))
    y = 110
    for title, cells in ROWS:
        d.text((14, y + 4), title, font=F(23), fill=(30, 30, 34)); y += HDR; x = 10
        for c in cells:
            if c is None: d.line([(x + 10, y + 10), (x + 10, y + TH + LH - 6)], fill=(180, 60, 50), width=3); x += 24; continue
            nm, tod, view = c; isnew = nm in NEW; pth = os.path.join(KD, fname(nm, tod, view))
            if os.path.exists(pth): im.paste(Image.open(pth).convert('RGB').resize((TW - 6, TH - 6), Image.LANCZOS), (x + 3, y + 3))
            d.rectangle([x + 2, y + 2, x + TW - 3, y + TH - 3], outline=(46, 140, 70) if isnew else (180, 60, 50), width=2)
            if isnew: m = NEW[nm]; l1 = f"{m['tris']:,} △ ({m['lod1']}) · {m['kb']:.0f}+{m['kb_lod1']:.0f} KB".replace(',', ' '); l2 = {'den': 'ден', 'nosht': 'нощ', 'anim': 'ръкавите завъртени'}[tod] + ' · ' + m['rol']
            else: m = OLD[nm]; l1 = f"{m['tris']:,} △ · {m['kb']:,} KB".replace(',', ' '); l2 = 'свалена'
            d.text((x + 4, y + TH + 2), nm, font=F(16), fill=(20, 20, 24)); d.text((x + 4, y + TH + 22), l1, font=F(14, False), fill=(46, 120, 60) if isnew else (150, 50, 40))
            d.text((x + 4, y + TH + 37), l2[:44], font=F(11, False), fill=(90, 90, 96))
            x += TW
        y += TH + LH + 8
    im.save(OUTJ, quality=88); print('колаж', OUTJ, im.size); sys.exit(0)

# ================================================================== режим render (Blender)
import bpy
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; RAW, KD = ARGV[1], ARGV[2]; os.makedirs(KD, exist_ok=True)
ATL = os.path.join(HERE, 'out/letishte/atlas_letishte')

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

def pose(sc, nm):   # ръкавите: завъртане около вертикалната ос (в Blender Z) и удължаване по своята ос
    for o in sc.objects:
        o.rotation_mode = 'XYZ'   # glTF внася с кватерниони
        if o.name.startswith('rakav_'): k = int(o.name.split('_')[1]); o.rotation_euler.z += math.radians(-25 if k % 2 else 30); o.scale.x *= 1.3
def shot(path, isnew, nm, anim=False, view=''):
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
    c = (mn + mx) / 2; L = (mx - mn).length; dv = Vector((-0.95 if view == 'B' else 0.95, -1.25, 0.85)).normalized()   # B — откъм перона на големия терминал (−X в three)
    cam.location = c + dv * L * 2; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = L * 0.01; cam.data.clip_end = L * 6
    bpy.context.view_layer.update(); inv = cam.matrix_world.inverted()
    cs = [inv @ Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    cam.data.ortho_scale = max(max(p.x for p in cs) - min(p.x for p in cs), max(p.y for p in cs) - min(p.y for p in cs)) * 1.08
    cam.data.shift_x = ((max(p.x for p in cs) + min(p.x for p in cs)) / 2) / cam.data.ortho_scale; cam.data.shift_y = ((max(p.y for p in cs) + min(p.y for p in cs)) / 2) / cam.data.ortho_scale
    for tod in (['anim'] if anim else ['den', 'nosht'] if isnew else ['den']):
        if tod in ('den', 'anim'): bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); [setattr(b.inputs['Emission Strength'], 'default_value', 0.0) for b in bss]
        else: bg.inputs[0].default_value = (0.04, 0.06, 0.12, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); [setattr(b.inputs['Emission Strength'], 'default_value', 2.2) for b in bss]
        sc.render.filepath = os.path.join(KD, fname(nm, tod, view)); bpy.ops.render.render(write_still=True); print('KADAR', nm, tod, view)

only = ARGV[3].split(',') if len(ARGV) > 3 else None
done = set()
for _, cells in ROWS:
    for c in cells:
        if not c: continue
        nm, tod, view = c; isnew = '/' not in nm; k = (nm, tod == 'anim', view)
        if k in done or (only is not None and nm not in only and not (not isnew and 'stari' in only)): continue
        done.add(k)
        if not isnew:
            if not os.path.exists(os.path.join(KD, fname(nm, 'den', ''))): shot(os.path.join(HEAVY, nm + '.glb'), False, nm)
        elif os.path.exists(os.path.join(RAW, nm + '.glb')): shot(os.path.join(RAW, nm + '.glb'), True, nm, anim=(tod == 'anim'), view=view)
