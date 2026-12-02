# Колаж за одобрение на НАШИТЕ АРТ ДЕКО сгради (nash_artdeko.py) — два режима в един файл:
#  1) Blender (рендери):  blender -b --factory-startup --python nash_artdeko_kolazh.py -- --stari <папка със свалените .glb> --nashi out/artdeko --atlas out/atlas_artdeko.json --rd out/artdeko/kolazh
#     → ¾ ден/нощ на свалените; силует на Ню Йорк (нашите кули + улични) ден / залез / нощ; короните отблизо (ден, нощ)
#  2) python3 (сглобяване): python3 nash_artdeko_kolazh.py --sglobi --rd out/artdeko/kolazh --nashi out/artdeko --stari <папка> --assets ../assets/nashi/artdeko --heavy ../assets/heavy --out out/kolazh_artdeko.jpg
import sys, os, json, math
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV else d
STARI = ['nydeco', 'decomall', 'brickgoth', 'tenement-1', 'tenement-2', 'tenement-3']
KULI = ['avrora', 'merkur', 'orfey', 'halkion']

if '--sglobi' not in ARGV:
    import bpy
    from mathutils import Vector
    RD = arg('--rd'); os.makedirs(RD, exist_ok=True); NASHI = arg('--nashi'); SD = arg('--stari'); AJ = arg('--atlas')
    def reset():
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
            try: sc.render.engine = eng; break
            except TypeError: pass
        try: sc.view_settings.view_transform = 'Standard'
        except Exception: pass
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
        return sc, next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), sun, cam
    EM = []   # (възел BSDF, сила нощем) — за нашия материал; свалените — както са си
    def nash_mat():
        m = bpy.data.materials.new('nash_artdeko_prev'); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0], out.inputs[0]); base = os.path.splitext(AJ)[0]
        tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(base + '.png', check_existing=True); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
        te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(base + '_nosht.png', check_existing=True); nt.links.new(te.outputs[0], bs.inputs['Emission Color'])
        bs.inputs['Roughness'].default_value = 0.8; m.use_backface_culling = True; EM.append(bs); return m
    def imp(path, mat=None):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
        if mat:
            for o in new:
                if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(mat)
        return new
    def bbox(objs):
        pts = [o.matrix_world @ Vector(v) for o in objs if o.type == 'MESH' for v in o.bound_box]
        return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    def light(bg, sun, tod):
        if tod == 'den': bg.inputs[0].default_value = (0.75, 0.82, 0.92, 1); bg.inputs[1].default_value = 0.9; sun.data.energy = 3.5; sun.data.color = (1, 0.97, 0.9); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); em = 0.0
        elif tod == 'zalez': bg.inputs[0].default_value = (0.95, 0.55, 0.38, 1); bg.inputs[1].default_value = 0.55; sun.data.energy = 2.2; sun.data.color = (1.0, 0.62, 0.38); sun.rotation_euler = (math.radians(80), 0, math.radians(-60)); em = 0.9
        else: bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1); bg.inputs[1].default_value = 0.35; sun.data.energy = 0.25; sun.data.color = (0.6, 0.7, 1.0); em = 2.0
        for bs in EM: bs.inputs['Emission Strength'].default_value = em
    def ortho34(sc, cam, lo, hi, out, res=(480, 640), focus=None):
        sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO'
        if focus: lo, hi = focus
        H = hi.z - lo.z; Wm = max(hi.x - lo.x, hi.y - lo.y); tgt = (lo + hi) / 2; D = max(H, Wm) * 3 + 50
        pos = tgt + Vector((0.55, -0.75, 0.45)).normalized() * D; cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(H * 1.12, Wm * 2.0) * (res[0] / res[1] if res[0] > res[1] else 1); cam.data.clip_end = D * 3
        sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    SAMO = arg('--samo', '')   # silueta → само силуетът
    # ---- 1) свалените: ¾ ден / нощ
    for nm in (STARI if not SAMO else []):
        p = os.path.join(SD, nm + '.glb')
        if not os.path.exists(p): continue
        sc, bg, sun, cam = reset(); objs = imp(p); lo, hi = bbox(objs)
        for tod in ('den', 'nosht'): light(bg, sun, tod); ortho34(sc, cam, lo, hi, os.path.join(RD, f'staro_{nm}_{tod}.png'))
    # ---- 2) короните отблизо (ден, нощ): горната ~22 % от кулата
    for k in (KULI if not SAMO else []):
        sc, bg, sun, cam = reset(); EM.clear(); m = nash_mat(); objs = imp(os.path.join(NASHI, f'artdeko_kula_{k}.glb'), m); lo, hi = bbox(objs)
        H = hi.z - lo.z; flo = Vector((lo.x * 0.6, lo.y * 0.6, hi.z - H * 0.24)); fhi = Vector((hi.x * 0.6, hi.y * 0.6, hi.z))
        for tod in ('den', 'nosht'): light(bg, sun, tod); ortho34(sc, cam, lo, hi, os.path.join(RD, f'kruna_{k}_{tod}.png'), (480, 640), (flo, fhi))
    # ---- 3) силуетът на Ню Йорк: 4-те кули + уличните наоколо (перспектива, ниско), ден / залез / нощ
    sc, bg, sun, cam = reset(); EM.clear(); m = nash_mat()
    src = {}
    for f in sorted(os.listdir(NASHI)):
        if f.startswith('artdeko_') and f.endswith('.glb') and not f.endswith('_lod1.glb'):
            objs = imp(os.path.join(NASHI, f), m); src[f[8:-4]] = objs
            for o in objs: o.hide_render = True
    def place(key, x, y, rot=0.0):
        for o in src[key]:
            c = o.copy(); sc.collection.objects.link(c); c.hide_render = False; c.location = Vector((x, y, 0)) + o.location; c.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, o.rotation_euler.z + rot)
    import random; R = random.Random(4)
    towers = [('kula_avrora', 0, 60), ('kula_merkur', -150, 120), ('kula_orfey', 140, 150), ('kula_halkion', -60, -30), ('kula_merkur', 240, 20), ('kula_halkion', 70, -90)]
    for k, x, y in towers: place(k, x, y, R.choice([0, math.pi / 2, math.pi, -math.pi / 2]) * 0)
    streets = ['ulichna_lumen', 'ulichna_kalvert', 'ulichna_vesta', 'ulichna_sorel']
    for gx in range(-6, 7):
        for gy in range(-3, 5):
            x, y = gx * 46, gy * 52
            if any(abs(x - tx) < 40 and abs(y - ty) < 40 for _, tx, ty in towers): continue
            place(R.choice(streets), x + R.uniform(-3, 3), y, 0.0)
    gm = bpy.data.materials.new('zemq'); gm.use_nodes = True; nb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); nb.inputs['Base Color'].default_value = (0.16, 0.16, 0.17, 1)
    bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, -0.05)); bpy.context.object.data.materials.append(gm)
    cam.data.type = 'PERSP'; cam.data.lens = 47; cam.data.clip_end = 5000; sc.render.resolution_x, sc.render.resolution_y = 1920, 720
    cam.location = Vector((420, -1050, 150)); cam.rotation_euler = (Vector((30, 60, 165)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for tod in ('den', 'zalez', 'nosht'): light(bg, sun, tod); sc.render.filepath = os.path.join(RD, f'silueta_{tod}.png'); bpy.ops.render.render(write_still=True)
    print('RENDER OK')
else:
    from PIL import Image, ImageDraw, ImageFont
    RD = arg('--rd'); NASHI = arg('--nashi'); SD = arg('--stari'); AS = arg('--assets'); HV = arg('--heavy'); OUT = arg('--out')
    FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); FN = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17); FH = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    import struct
    def glb_tris(p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); t = 0
        for m in j['meshes']:
            for pr in m['primitives']: t += j['accessors'][pr['indices']]['count'] // 3 if 'indices' in pr else j['accessors'][pr['attributes']['POSITION']]['count'] // 3
        return t
    info = json.load(open(os.path.join(AS, 'artdeko.json')))
    old = {nm: (glb_tris(os.path.join(SD, nm + '.glb')), os.path.getsize(os.path.join(HV, ('sky/' if not nm.startswith('ten') else 'ny/') + nm + '.glb'))) for nm in STARI}
    W = 1920; TW, TH = 240, 320; LAB = 56
    secs = []
    def item_row(items):   # items: (img_den, img_nosht, ред1, ред2)
        rows = []
        for i in range(0, len(items), 4):
            R_ = Image.new('RGB', (W, TH + LAB), (30, 32, 36)); d = ImageDraw.Draw(R_)
            for j, (a, b_, t1, t2) in enumerate(items[i:i + 4]):
                x = j * 480
                for k, p in enumerate((a, b_)):
                    if os.path.exists(p): R_.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (x + k * TW, 0))
                d.text((x + 8, TH + 6), t1, font=FN, fill=(240, 236, 220)); d.text((x + 8, TH + 30), t2, font=FN, fill=(200, 200, 190))
            rows.append(R_)
        return rows
    def head(t):
        R_ = Image.new('RGB', (W, 52), (18, 20, 24)); ImageDraw.Draw(R_).text((16, 26), t, font=FH, fill=(255, 214, 120), anchor='lm'); return R_
    secs.append(head('СВАЛЕНИ (ще бъдат заменени) — ¾ ден | нощ'))
    secs += item_row([(os.path.join(RD, f'staro_{nm}_den.png'), os.path.join(RD, f'staro_{nm}_nosht.png'), f'{nm}.glb', f'{old[nm][0]:,} △ · {old[nm][1] // 1024:,} KB'.replace(',', ' ')) for nm in STARI])
    secs.append(head('НАШИ АРТ ДЕКО (nash_artdeko.py) — ¾ ден | нощ'))
    its = []
    for m in info:
        kb = os.path.getsize(os.path.join(AS, m['name'] + '.glb')) // 1024; kb1 = os.path.getsize(os.path.join(AS, m['name'] + '_lod1.glb')) // 1024
        its.append((os.path.join(NASHI, 'render', m['name'] + '_34_den.png'), os.path.join(NASHI, 'render', m['name'] + '_34_nosht.png'),
                    f"{m['name'][8:]} · {m['h']:g} м · {m['floors']} ет.", f"{m['tris']} △ ({kb} KB) · LOD1 {m['lod1']} △ ({kb1} KB) → {os.path.basename(m['zamenq'])}"))
    secs += item_row(its)
    for tod, t in (('den', 'СИЛУЕТ — ДЕН'), ('zalez', 'СИЛУЕТ — ЗАЛЕЗ'), ('nosht', 'СИЛУЕТ — НОЩ (корони осветени отдолу, неон, червени avia_*)')):
        secs.append(head(t)); p = os.path.join(RD, f'silueta_{tod}.png')
        if os.path.exists(p): secs.append(Image.open(p).convert('RGB').resize((W, 720), Image.LANCZOS))
    secs.append(head('КОРОНИТЕ ОТБЛИЗО — ден | нощ'))
    secs += item_row([(os.path.join(RD, f'kruna_{k}_den.png'), os.path.join(RD, f'kruna_{k}_nosht.png'), k, '') for k in KULI])
    # таблица старо/ново
    ot = sum(v[0] for v in old.values()); ob = sum(v[1] for v in old.values())
    nt = sum(m['tris'] for m in info); nb = sum(os.path.getsize(os.path.join(AS, m['name'] + '.glb')) + os.path.getsize(os.path.join(AS, m['name'] + '_lod1.glb')) for m in info)
    ab = sum(os.path.getsize(os.path.join(AS, f)) for f in ('atlas_artdeko.webp', 'atlas_artdeko_nosht.webp', 'atlas_artdeko_maska.webp'))
    T_ = Image.new('RGB', (W, 130), (18, 20, 24)); d = ImageDraw.Draw(T_)
    d.text((16, 20), f'СВАЛЕНИ ({len(old)} бр.): {ot:,} △ общо, {ob / 1048576:.1f} MB (всеки със свои текстури и материали)'.replace(',', ' '), font=FB, fill=(240, 160, 140))
    d.text((16, 56), f'НАШИ ({len(info)} бр.): {nt:,} △ общо (LOD0), {nb / 1048576:.2f} MB GLB (LOD0+LOD1) + общ атлас {ab / 1048576:.2f} MB (ден+нощ+маска) → 1 материал'.replace(',', ' '), font=FB, fill=(150, 230, 160))
    d.text((16, 92), 'имената и надписите са измислени · Y нагоре, лицето към +Z · 1 ед. = 1 м', font=FN, fill=(190, 190, 190)); secs.append(T_)
    H = sum(s.size[1] for s in secs); K = Image.new('RGB', (W, H), (30, 32, 36)); y = 0
    for s in secs: K.paste(s, (0, y)); y += s.size[1]
    K.save(OUT, quality=86); print(OUT, K.size)
