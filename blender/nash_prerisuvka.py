# НАШЕ ПРЕРИСУВАНЕ на свален модел на кола (изрично разрешено изключение от 3D_STANDART т.1, 2.12.2026 — виж docs/STANDART_KOLI.md):
# формата (извитите повърхности) идва от CC-BY основа; мрежата, материалите, фаровете, решетката, номерата и колелата са НАШИ, без марки.
#   blender -b --python nash_prerisuvka.py -- <atlas.json> <изходна папка> <ключ[,ключ]>     (ключ от OSNOVI)
import bpy, bmesh, sys, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True); SZ = A['size']; SZY = A.get('sy', SZ); RR = A['rects']
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def uvc(c, u, v):
    x, y, w, h = RR[c]; return ((x + w * u) / SZ, 1 - (y + h * (1 - v)) / SZY)

# основите: файл, дължина в метри, кои обекти са колела/марка (махат се), класове на материалите, светлините, решетка, номера, стил
OSNOVI = {
  'sedan80': dict(f='assets/heavy/cars/car-corolla.glb', L=4.2, style='80', rim='disk',
                  wheels=['Object_11', 'Object_12', 'Object_14', 'Object_15', 'Object_17', 'Object_18'], drop=[], grille_quad=True,
                  repl={'lamp_head_L': ('lamp_head_L', 'far5'), 'lamp_head_R': ('lamp_head_R', 'far5'), 'lamp_ind_L': ('migach_FL', 'migach'), 'lamp_ind_R': ('migach_FR', 'migach'),
                        'lamp_tail_L': ('lamp_tail_L', 'stop5'), 'lamp_tail_R': ('lamp_tail_R', 'stop5'), 'Object_7': (None, 'cherno'), 'Object_9': (None, 'migach')},
                  glass=['glass'], dark=['black'], dark_up_paint=True, bumpers=True,   # black — рамките, броните, подкалниците; gray — купето
                  osnova='"low-poly Toyota Corolla E80 Sedan" by DU1701 (CC-BY 4.0) — https://sketchfab.com/3d-models/6254cf268d9b46f79dd2a6511e153891'),
  'sedanmod': dict(f='assets/heavy/cars/car-polo.glb', L=4.39, style='mod', rim='spici', lift='auto', b_frac=0.56, nomer_R_up=0.07,
                   wheels=['Object_12', 'Object_13'], drop=['Object_2'], grille_quad=False,
                   repl={'lamp_head_L': ('lamp_head_L', 'far5'), 'lamp_head_R': ('lamp_head_R', 'far5'), 'lamp_tail_L': ('lamp_tail_L', 'stop5'), 'lamp_tail_R': ('lamp_tail_R', 'stop5'),
                         'Object_3': (None, 'resh_suv'), 'Object_4': (None, 'resh_suv'), 'Object_5': (None, 'stop5'), 'Object_7': (None, 'cherno')},
                   glass=['Plane0191Mtl', 'Plane0151Mtl'], glass_front_only=('Plane0151Mtl',), dark=['SmoothBlockModel1Mtl', 'Union1Mtl'], bumpers=False,   # Plane0151 — предното и задното стъкло
                   osnova='"2017 Volkswagen Polo Sedan [Low-Poly]" by R1peer (CC-BY 4.0) — https://sketchfab.com/3d-models/7be5690be54f4ea7a5c9b1bda3d395be'),
  # ХЕЧБЕЦИ (пилот 3.12.2026): петте врати — 2+2 странични + задна врата (hatch=True: фугите на задната врата вместо капака на багажника)
  #   glass_obj — стъклата са отделен обект; основата на модерния е с един материал (снимка) → всичко друго е боя, тъмните части са наши (решетка в бронята)
  'hechbek_mod': dict(f='assets/heavy/cars/car-p206.glb', L=3.84, style='mod', rim='spici', lift='auto', b_frac=0.55, hatch=True, vrati2=True,
                      nomer_R_up=0.17, laisna_dz=0.17, emb_R_dz=0.26, tg_x=0.45, tg_dolu=0.5, tg_v=0.12, zad_staklo_dolu=0.08, spojler=(0.07, 0.03), zad_ton=0.03,   # задницата като при основата: V задна врата, номерът във V-вдлъбнатина
                      lenta_R=(0.3, 0.06, 0.06), refl_R=(0.6, 0.2, 0.1, 0.03), auspuh=(-0.45, 0.12, 0.028), rebro=(-0.07, -0.03), strana_laisna=(0.2, 0.045),
                      simetrija=True, gladko=75, far_obem=True, koleso_kalnik=0.015, dzhanta_navan=0.02, vrati_gladko=True,
                      nov_kapak=dict(yf=-1.84, xb=0.6, rub=[(-1.84, 0.27), (-1.72, 0.45), (-1.2, 0.6)], rebra=[((0.3, -1.82), (0.17, -0.85))]), resh_ramka=0.012, mlg=(0.67, 0.2, 0.12, 0.08), kapak_rab=True,   # 4-ти кръг: гладка предница, фарове с обем, рамка на решетката, мъгливи
                      far_novo=([(0.3, -1.9, 0.43), (0.55, -1.86, 0.43), (0.73, -1.65, 0.47)], [(0.3, -1.88, 0.55), (0.5, -1.75, 0.62), (0.64, -1.2, 0.72)]),   # фарът — по-голям, изтеглен нагоре по калника към стъклото
                      stop_novo=([(0.47, 1.9, 0.55), (0.7, 1.84, 0.55), (0.78, 1.6, 0.6)], [(0.47, 1.86, 0.86), (0.68, 1.8, 0.88), (0.76, 1.58, 0.8)]),   # стопът — висок, обвива ъгъла
                      wheels=['FL_Material001_0', 'FR_Material001_0', 'RL_Material001_0', 'RR_Material001_0'], drop=['lamp_head_L.', 'lamp_head_R.'],
                      repl={'lamp_head_L': ('lamp_head_L', 'far5'), 'lamp_head_R': ('lamp_head_R', 'far5'), 'lamp_tail_L': ('lamp_tail_L', 'stop5_s'), 'lamp_tail_R': ('lamp_tail_R', 'stop5_s')},
                      glass=[], glass_obj=['Windows'], dark=[], side_dark_glass=False, bumpers=False, grille_quad=True, grille_cell='resh_pita', grille_box=(0.55, 0.12, 0.36), grille_snap=True,
                      variants={'cherven': dict(ime='Рина 3', rgb=(0.6, 0.04, 0.05), finish='metalik', rim='spici', emb='romb', cmap={}, far_x=None, stop_x=None)},
                      osnova='"2003 Peugeot 206" by ImperialBlue3D (CC-BY 4.0) — https://sketchfab.com/3d-models/289b123c3be8432aa1dabc97dfafc026'),
  'hechbek_star': dict(f='assets/heavy/cars/cv-golf2.glb', L=3.99, style='mod', star=True, rim='kapak', lift='auto', b_frac=None, hatch=True,
                       vrati2=True, simetrija=True, jedin_auspuh=(0.13, 1.45), far_kvadrat=(0.56, 0.44, 0.25, 0.16), resh_lameli=3, resh_kant=True, migach_branik=(0.6, 0.27, 0.12, 0.04), branik_F=(0.2, 0.35, 0.02),
                       kapak_rebra=(0.3, -0.3), rebro=(-0.06, -0.06), strana_laisna=(0.22, 0.035),
                       nomer_F_z=0.22, nomer_R_up=0.36, laisna_dz=-0.065, emb_R_dz=0.16, tg_dolu=0.46,   # номерът — на тъмния панел между стоповете (като в основата), лайсната — под него
                       wheels=[], wheel_mats=['tire', 'hoodcap'], drop=[], drop_mats=['interior', 'seats'],
                       repl={'lamp_head_L': ('lamp_head_L', 'cherno'), 'lamp_head_R': ('lamp_head_R', 'cherno'), 'lamp_tail_L': ('lamp_tail_L', 'stop5'), 'lamp_tail_R': ('lamp_tail_R', 'stop5')},
                       glass=['window'], dark=['plastic', 'lights', 'mirror', 'metal'], side_dark_glass=False, bumpers=False, arch_paint=False, grille_quad=True, grille_cell='resh_hatch', grille_box=(0.415, 0.36, 0.52), koleso_hz=(1.2, 1.3, 1.4),
                       variants={'sin': dict(ime='Балкан 2', rgb=(0.1, 0.22, 0.45), finish='lak', rim='kapak', emb='krag', cmap={}, far_x='krag1', stop_x=None)},
                       osnova='"Volkswagen Golf II" by ARDmation (CC-BY 4.0) — https://sketchfab.com/3d-models/740500f10bc94e7a91c2290e445fcb39'),
}
# ВАРИАНТИ на модерния седан (един образец — 5 различни модела в трафика): фарове/стопове, решетка, джанти, боя, емблема (измислени марки)
VARIANTS = {
  'v1': dict(ime='Велес Аура', rgb=(0.92, 0.92, 0.9), finish='lak', rim='spici', emb='krag', cmap={}, far_x=None, stop_x=None),
  'v2': dict(ime='Орбис Стрела', rgb=(0.05, 0.14, 0.36), finish='metalik', rim='mnogo', emb='romb', cmap={'resh_suv': 'resh_pita'}, far_x='led', stop_x='bar', drl=True),
  'v3': dict(ime='Сокол Класик', rgb=(0.34, 0.02, 0.03), finish='lak', rim='kapak', emb='dve', cmap={'far5': 'halogen', 'stop5': 'stop', 'resh_suv': 'resh_sedan'}, far_x='dvoini', stop_x='krag', fog=True),
  'v4': dict(ime='Кария Т4', rgb=(0.2, 0.21, 0.22), finish='mat', rim='disk', emb='triag', cmap={'far5': 'far', 'resh_suv': 'resetka'}, far_x='proektor', stop_x='linii'),
  'v5': dict(ime='Нова Е', rgb=(0.95, 0.94, 0.9), finish='perla', rim='Y', emb='shtit', cmap={'resh_suv': 'resh_hatch'}, far_x='L', stop_x='L', krav2=True),
}
COLORS = {'bql': (0.92, 0.92, 0.9), 'sin': (0.08, 0.2, 0.5), 'cherven': (0.62, 0.06, 0.05), 'zelen': (0.1, 0.32, 0.2), 'srebro': (0.75, 0.77, 0.8)}

def build(key, color, lod=False):
    cfg = OSNOVI[key]; VAR = cfg.get('variants', {}).get(color) or VARIANTS.get(color)
    if VAR: cfg = dict(cfg, **{k_: v_ for k_, v_ in VAR.items() if k_ in ('rim',)}); cfg['var'] = VAR
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, cfg['f']))
    src = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if cfg.get('wheel_mats') or cfg.get('drop_mats'):   # (хечбек стар) колелата са в общия обект → отделят се по материала; салонът/седалките — махат се
        wm_, dm_ = set(cfg.get('wheel_mats', ())), set(cfg.get('drop_mats', ()))
        for o in list(src):
            mn_ = [s_.material.name if s_.material else '' for s_ in o.material_slots]
            if not any(m in wm_ or m in dm_ for m in mn_): continue
            bm_ = bmesh.new(); bm_.from_mesh(o.data)
            if any(m in wm_ for m in mn_):
                bw_ = bm_.copy(); bmesh.ops.delete(bw_, geom=[f for f in bw_.faces if f.material_index >= len(mn_) or mn_[f.material_index] not in wm_], context='FACES')
                mw_ = bpy.data.meshes.new('whl_' + o.name); bw_.to_mesh(mw_); bw_.free(); ow_ = bpy.data.objects.new('whl_' + o.name, mw_)
                bpy.context.collection.objects.link(ow_); ow_.matrix_world = o.matrix_world.copy(); cfg = dict(cfg, wheels=list(cfg['wheels']) + [ow_.name])
            bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.material_index < len(mn_) and (mn_[f.material_index] in wm_ or mn_[f.material_index] in dm_)], context='FACES')
            bm_.to_mesh(o.data); bm_.free(); o.data.update()
        src = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    wl = [o for o in src if o.name in cfg['wheels']]; lamps = {o.name: o for o in src if o.name.startswith('lamp_') and '.' not in o.name}
    REPL = {o.name: o for o in src if o.name in cfg['repl']}
    body = [o for o in src if o not in wl and o.name not in REPL and not any(o.name.startswith(d) for d in cfg['drop'])]
    # колелата: центрове и радиуси (по рамката) — после се заменят с нашите
    def bb(o):
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]; return Vector([min(c[i] for c in cs) for i in range(3)]), Vector([max(c[i] for c in cs) for i in range(3)])
    WH = []   # колелата — по четвъртини (общите обекти съдържат по 2 или 4 колела)
    allv = [o.matrix_world @ v.co for o in body for v in o.data.vertices]; cx_ = (min(v.x for v in allv) + max(v.x for v in allv)) / 2; cy_ = (min(v.y for v in allv) + max(v.y for v in allv)) / 2
    grp = {}
    for o in wl:
        for v in o.data.vertices: w_ = o.matrix_world @ v.co; grp.setdefault((w_.x > cx_, w_.y > cy_), []).append(w_)
    for g_ in grp.values():
        if len(g_) < 20: continue
        mn_ = Vector([min(v[i] for v in g_) for i in range(3)]); mx_ = Vector([max(v[i] for v in g_) for i in range(3)])
        WH.append(((mn_ + mx_) / 2, (mx_.z - mn_.z) / 2, mx_.x - mn_.x))
    # 1) източникът: копие на купето (един обект), мащаб до истинската дължина, класът на всяка стена — по материала
    for o in body:   # класът на всяка стена — като атрибут (материалите са по обекта и се губят при сливането)
        at = o.data.attributes.get('kls') or o.data.attributes.new('kls', 'INT', 'FACE')
        for p_ in o.data.polygons:
            ms = o.material_slots[p_.material_index].material if p_.material_index < len(o.material_slots) else None; mname = ms.name if ms else ''
            kl_ = 2 if mname in cfg['glass'] else 1 if mname in cfg['dark'] else 0
            if any(o.name.startswith(g_) for g_ in cfg.get('glass_obj', ())): kl_ = 2   # (хечбек модерен) стъклата — отделен обект
            if mname in cfg.get('glass_front_only', ()) and abs((o.matrix_world.to_3x3() @ p_.normal).normalized().x) > 0.5: kl_ = 1   # отстрани — рамка (тъмно), напред/назад — стъкло
            at.data[p_.index].value = kl_
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in body: o.select_set(True)
    bpy.context.view_layer.objects.active = body[0]; bpy.ops.object.duplicate(); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join(); S = bpy.context.active_object; S.name = 'src_body'   # (името — не на първата част: при Polo тя е корпусът на фара) # родителите (празни с мащаб) — откачени, иначе координатите не са световни
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm0 = bmesh.new(); bm0.from_mesh(S.data); bmesh.ops.remove_doubles(bm0, verts=bm0.verts, dist=0.001)   # чистене ПРЕДИ мащаба: висящи върхове (имаше един на ~20 дължини встрани)
    bmesh.ops.delete(bm0, geom=[v for v in bm0.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm0, faces=bm0.faces); bm0.to_mesh(S.data); bm0.free(); S.data.update()
    co = [v.co for v in S.data.vertices]; mn = Vector([min(c[i] for c in co) for i in range(3)]); mx = Vector([max(c[i] for c in co) for i in range(3)]); k = cfg['L'] / (mx.y - mn.y)
    S.scale = (k, k, k); S.location = (-(mn.x + mx.x) / 2 * k, -(mn.y + mx.y) / 2 * k, -mn.z * k); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    WH = [(Vector((c.x * k - (mn.x + mx.x) / 2 * k, c.y * k - (mn.y + mx.y) / 2 * k, c.z * k - mn.z * k)), r * k, w * k) for c, r, w in WH]
    if cfg.get('lift') == 'auto': cfg = dict(cfg, lift=round(sum(r - c.z for c, r, w in WH) / len(WH), 3))   # височината — от основата: колелото на земята, центърът му — там, където е в основата (дъгите съвпадат)
    WH = [(Vector((c.x, c.y, r - cfg.get('lift', 0.0))), r, w) for c, r, w in WH]   # центърът на НАШЕТО колело в рамката на купето (купето се вдига накрая с lift)
    print('LIFT', cfg.get('lift'))   # купето се вдига накрая с lift → дъгите се режат около мястото, където колелото ще бъде спрямо купето (концентрично)
    LP = {}
    for n_, o in lamps.items():
        a, b = bb(o); LP[n_] = (Vector(((a.x - (mn.x + mx.x) / 2) * k, (a.y - (mn.y + mx.y) / 2) * k, (a.z - mn.z) * k)), Vector(((b.x - (mn.x + mx.x) / 2) * k, (b.y - (mn.y + mx.y) / 2) * k, (b.z - mn.z) * k)))
    if os.environ.get('PRE_DBG'): print('PREDBG body', [round(v,2) for v in mn], [round(v,2) for v in mx], 'k', round(k,2)); [print('PREDBG', n_, [round(v,2) for v in a_], [round(v,2) for v in b_]) for n_, (a_, b_) in LP.items()]
    RP = []   # (име на частта, клетка, [(върхове на стена)]) — в мерките на новата кола
    for n_, o in REPL.items():
        pn, cell = cfg['repl'][n_]; M_ = o.matrix_world
        if VAR: cell = VAR['cmap'].get(cell, cell)
        fs = [[Vector(((M_ @ o.data.vertices[i].co).x - (mn.x + mx.x) / 2, (M_ @ o.data.vertices[i].co).y - (mn.y + mx.y) / 2, (M_ @ o.data.vertices[i].co).z - mn.z)) * k for i in p_.vertices] for p_ in o.data.polygons]
        RP.append((pn, cell, fs))
    for o in src: bpy.data.objects.remove(o, do_unlink=True)
    cls = []   # 0 боя, 1 тъмно (брони/подкалници/рамки), 2 стъкло
    for p in S.data.polygons:
        mname = S.data.materials[p.material_index].name if S.data.materials else ''
        c = 2 if mname in cfg['glass'] else 1 if mname in cfg['dark'] else 0
        if cfg['bumpers'] and c == 0 and p.center.z < 0.3 * (mx.z - mn.z) * k and abs(p.center.y) > cfg['L'] / 2 - 0.2: c = 1   # 80-те: отделни тъмни брони
        if c == 0:   # подкалниците (около колелата, отвътре) — тъмни
            for wc, wr, ww in WH:
                if abs(p.center.y - wc.y) < 1.3 * wr and p.center.z < wc.z + 1.12 * wr and abs(p.normal.x) < 0.6: c = 1; break
        cls.append(c)
    bvh = BVHTree.FromObject(S, bpy.context.evaluated_depsgraph_get())
    L = cfg['L']; H = max(v.co.z for v in S.data.vertices); W = max(abs(v.co.x) for v in S.data.vertices) * 2
    # 2) новата мрежа (без воксели — те изядоха ~30 GB): формата на основата, изчистена — слепени върхове, без висящи парчета;
    #    модерният — едно гладко подразделяне (обли повърхности), 80-те — ръбовете остават; LOD1 — намалена
    N = S.copy(); N.data = S.data.copy(); bpy.context.collection.objects.link(N); bpy.context.view_layer.objects.active = N
    bm0 = bmesh.new(); bm0.from_mesh(N.data); bmesh.ops.remove_doubles(bm0, verts=bm0.verts, dist=0.004)
    bmesh.ops.delete(bm0, geom=[v for v in bm0.verts if not v.link_faces], context='VERTS')
    if cfg.get('simetrija'):   # (хечбек) основата не е съвсем симетрична → лявата половина = огледало на дясната (+x)
        bmesh.ops.symmetrize(bm0, input=bm0.verts[:] + bm0.edges[:] + bm0.faces[:], direction='X', dist=0.002)
        if cfg.get('jedin_auspuh'):   # огледалото удвоява ауспуха → махаме копието (най-ниските стени отзад вляво)
            za_, ya_ = cfg['jedin_auspuh']; bmesh.ops.delete(bm0, geom=[f for f in bm0.faces if all(v.co.x < -0.05 and v.co.z < za_ and v.co.y > ya_ for v in f.verts)], context='FACES')
    if cfg.get('pred_gladko') and not lod:   # (модерен хечбек) капакът и бронята — гладки: едно подразделяне на боята отпред + изглаждане на вътрешните върхове (без воксели)
        KL0 = bm0.faces.layers.int.get('kls'); ylim = cfg['pred_gladko']
        reg = [f for f in bm0.faces if f.calc_center_median().y < ylim and (KL0 is None or f[KL0] == 0)]
        bmesh.ops.subdivide_edges(bm0, edges=list(set(e for f in reg for e in f.edges)), cuts=1, use_grid_fill=True, smooth=0.0)
        for _ in range(3):
            vs_ = [v for v in bm0.verts if v.co.y < ylim - 0.05 and v.link_faces and all((KL0 is None or f[KL0] == 0) and f.calc_center_median().y < ylim for f in v.link_faces) and all(e.is_manifold for e in v.link_edges)]
            bmesh.ops.smooth_vert(bm0, verts=vs_, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.triangulate(bm0, faces=[f for f in bm0.faces if len(f.verts) > 4])
    bm0.to_mesh(N.data); bm0.free()
    t0 = sum(len(p.vertices) - 2 for p in N.data.polygons)
    if lod:
        dc = N.modifiers.new('dc', 'DECIMATE'); dc.ratio = min(1.0, 1300 / max(1, t0)); bpy.ops.object.modifier_apply(modifier='dc')
    else:
        if False and cfg['style'] == 'mod' and t0 < 4000:   # (без подразделяне — то чупеше границите боя/стъкло)
            sb = N.modifiers.new('sb', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1; sb.uv_smooth = 'NONE'; bpy.ops.object.modifier_apply(modifier='sb')
        t1 = sum(len(p.vertices) - 2 for p in N.data.polygons)
        if t1 > 11000: dc = N.modifiers.new('dc', 'DECIMATE'); dc.ratio = 11000 / t1; bpy.ops.object.modifier_apply(modifier='dc')
    # 3) класовете → нашите материали и клетки на атласа (по най-близката стена на основата)
    me = N.data; ONAMES = [m.name if m else '' for m in me.materials]; me.materials.clear()
    if os.environ.get('PRE_DBG'): from collections import Counter; print('PREDBG', key, lod, ONAMES, Counter(p_.material_index for p_ in me.polygons))
    paint = bpy.data.materials.new('boya'); paint.use_nodes = True; bsdf = next(n for n in paint.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Base Color'].default_value = (*(VAR['rgb'] if VAR else COLORS[color]), 1)
    if VAR: paint['finish'] = VAR['finish']   # видът на боята → extras → koliboya.js (металик/перла/мат)
    det = bpy.data.materials.new('detajli'); gl = bpy.data.materials.new('steklo'); sj = bpy.data.materials.new('sjanka'); nm = bpy.data.materials.new('nomer')
    glt = bpy.data.materials.new('steklo_t')   # модерният: тонирано купе-стъкло (в играта — физичен материал с френел, тъмно сиво-синьо, ~60 %)
    mats = [paint, det, gl, sj, nm, glt]
    for m in mats: me.materials.append(m)
    bm = bmesh.new(); bm.from_mesh(me); KL = bm.faces.layers.int.get('kls')
    Wb = max(abs(v.co.x) for v in bm.verts) * 2; dl = []   # подкалниците, които висят в колелото — махат се (стените в кръга на колелото, отстрани)
    for f in bm.faces:
        c = f.calc_center_median()
        for wc, wr, ww in WH:
            dd = math.hypot(c.y - wc.y, c.z - wc.z); kd = f[KL] if KL is not None else 0
            tw = Vector((0, wc.y - c.y, wc.z - c.z)); fw = f.normal.dot(tw.normalized()) if tw.length > 1e-6 else 0
            if dd < wr * 1.25 and fw > 0.35 and abs(c.x) > Wb / 2 - 0.45: dl.append(f); break
            pass   # (наклонените стени на калника вече не се махат: „веждата“ беше гумата, а махането отваряше дупки)
            if (dd < wr * 1.12 or (abs(c.y - wc.y) < wr * 1.12 and c.z < wc.z + 0.02)) and abs(c.x) > Wb / 2 - 0.45: dl.append(f); break   # кръгът на колелото + полите под оста + тъмните клапи на основата в дъгата
    bmesh.ops.delete(bm, geom=dl, context='FACES')
    bm.normal_update(); bvt = BVHTree.FromBMesh(bm); fl, inn = [], []   # посоката на стените — по лъч: удари ли купето по нормалата, стената гледа навътре
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal
        if n.length < 0.5: continue
        h1 = bvt.ray_cast(c + n * 0.004, n, 6.0)[0] is not None; h2 = bvt.ray_cast(c - n * 0.004, -n, 6.0)[0] is not None
        if h1 and h2 and (KL is None or f[KL] != 2): inn.append(f)   # затворена от двете страни → вътрешност на основата (воланът, салонът)
        elif h1 and not h2: fl.append(f)
    bmesh.ops.reverse_faces(bm, faces=fl); bmesh.ops.delete(bm, geom=inn, context='FACES')
    if cfg['style'] == 'mod':   # страничните прозорци на основата са в тъмния материал → стават стъкло (тонирано, салонът се вижда слабо)
        bm.normal_update(); zw0 = min((f.calc_center_median().z for f in bm.faces if KL is not None and f[KL] == 2), default=0.75)
        for f in bm.faces:   # дръжките/чертичките на основата по вратите (тъмни) → боя; нашите дръжки са отделно
            c_ = f.calc_center_median()
            if KL is not None and f[KL] == 1 and abs(c_.x) > Wb / 2 - 0.2 and 0.4 < c_.z < zw0 - 0.01 and abs(c_.y) < 1.7: f[KL] = 0
        bk = [f for f in bm.faces if KL is not None and f[KL] == 1 and f.calc_center_median().z > zw0 - 0.02 and abs(f.calc_center_median().x) < Wb / 2 - 0.16] if cfg.get('side_dark_glass', True) else []
        for f in bk: f[KL] = 2   # това са страничните стъкла на основата (в тъмния ѝ материал) → нашето тонирано стъкло
        if cfg.get('b_frac'):   # колоната B се мести (пропорциите на вратите) → старата колона между страничните стъкла става стъкло
            yF0 = min(wc.y for wc, wr, ww in WH); yR0 = max(wc.y for wc, wr, ww in WH)
            for sgn in (1, -1):
                gfs = [f for f in bm.faces if f[KL] == 2 and f.normal.x * sgn > 0.4]
                gv = sorted(set(round(v.co.y, 3) for f in gfs for v in f.verts if v.co.z > zw0 + 0.1))
                gp = max(((b_ - a_, a_, b_) for a_, b_ in zip(gv, gv[1:]) if yF0 < a_ < yR0), default=None)
                if not gp or gp[0] < 0.03: continue
                zt_ = max((v.co.z for f in gfs for v in f.verts if gp[1] - 0.2 < v.co.y < gp[2] + 0.2), default=zw0 + 0.4)
                for f in bm.faces:
                    c_ = f.calc_center_median()
                    if f[KL] in (0, 1) and c_.x * sgn > 0 and abs(f.normal.x) > 0.4 and gp[1] - 0.01 < c_.y < gp[2] + 0.01 and zw0 - 0.01 < c_.z < zt_ - 0.005: f[KL] = 2
    BGAP = {}   # (vrati2) колоната B — в рамката на стъклата: процепът между страничните стъкла (боя над пояса) → тъмна рамка
    if cfg.get('vrati2') and KL is not None:
        bm.normal_update(); zw0_ = min((f.calc_center_median().z for f in bm.faces if f[KL] == 2), default=0.75)
        yF0 = min(wc.y for wc, wr, ww in WH); yR0 = max(wc.y for wc, wr, ww in WH)
        for sgn in (1, -1):
            gfs = [f for f in bm.faces if f[KL] == 2 and f.normal.x * sgn > 0.4]
            gv = sorted(set(round(v.co.y, 3) for f in gfs for v in f.verts if v.co.z > zw0_ + 0.1))
            gp = max(((b_ - a_, a_, b_) for a_, b_ in zip(gv, gv[1:]) if yF0 < a_ < yR0), default=None)
            if not gp or gp[0] < 0.03 or cfg.get('b_frac'): continue
            zt_ = max((v.co.z for f in gfs for v in f.verts if gp[1] - 0.2 < v.co.y < gp[2] + 0.2), default=zw0_ + 0.4); BGAP[sgn] = (gp[1], gp[2])
            for f in bm.faces:
                c_ = f.calc_center_median()
                if f[KL] == 0 and c_.x * sgn > 0 and abs(f.normal.x) > 0.4 and gp[1] - 0.005 < c_.y < gp[2] + 0.005 and zw0_ - 0.005 < c_.z < zt_ + 0.01: f[KL] = 1
    if False and cfg.get('zad_staklo_dolu') and KL is not None:   # (изключено 3.12: даваше назъбен ръб — сега е гладка ивица стъкло, виж задната врата) (хечбек) по-голямо стъкло на задната врата — надолу с толкова (стените с гръб назад под него)
        bm.normal_update(); gr_ = [f for f in bm.faces if f[KL] == 2 and f.normal.y > 0.3]
        if gr_:
            zg0_ = min(v.co.z for f in gr_ for v in f.verts); xg_ = max(abs(v.co.x) for f in gr_ for v in f.verts if v.co.z < zg0_ + 0.08)
            for f in bm.faces:
                c_ = f.calc_center_median()
                if f[KL] == 0 and f.normal.y > 0.3 and zg0_ - cfg['zad_staklo_dolu'] < c_.z < zg0_ + 0.02 and abs(c_.x) < xg_ - 0.01: f[KL] = 2
    uv = bm.loops.layers.uv.verify(); gcell = 'staklo_t' if cfg['style'] == 'mod' else 'staklo'
    GLM = 5 if cfg['style'] == 'mod' and not cfg.get('star') else 2   # стъклото: модерните — тонирано steklo_t; старите (и star) — steklo
    for f in bm.faces:
        c = f.calc_center_median(); cl = f[KL] if KL is not None else 0   # класът — от материала на основата (границите остават точно по оригинала)
        if cl == 1 and cfg.get('dark_up_paint') and f.normal.z > 0.55 and c.z > 0.55: cl = 0   # Corolla: капакът/покривът/багажникът са в „черния“ материал на основата → боя
        if cl == 0 and cfg['bumpers'] and c.z < 0.3 * H and abs(c.y) > L / 2 - 0.2: cl = 1   # 80-те: отделни тъмни брони
        if cl == 1 and cfg['style'] == 'mod' and cfg.get('arch_paint', True) and abs(c.x) > Wb / 2 - 0.35 and any(math.hypot(c.y - wc.y, c.z - wc.z) < wr * 1.7 for wc, wr, ww in WH): cl = 0   # модерният: облицовката около колелата — в боята (без „вежди“)
        if VAR and VAR.get('krav2') and cl == 0 and f.normal.z > 0.5 and c.z > H - 0.22: cl = 3   # двуцветен: черен покрив
        if cl == 3: f.material_index = 1; cell = 'cherno'
        elif cl == 2: f.material_index = GLM; cell = 'staklo_g'
        elif cl == 1: f.material_index = 1; cell = 'branik' if cfg['style'] == '80' else 'cherno'
        else: f.material_index = 0; cell = 'kar_gore'
        for lp in f.loops: lp[uv].uv = uvc('vetrobran', 0.5, 0.45) if cell == 'staklo_g' else uvc(cell, 0.5, 0.5) if cell != 'kar_gore' else uvc(cell, 0.3 + 0.3 * ((lp.vert.co.y / L) % 1), 0.45)   # стъклото: по-светло горе
        f.smooth = True
    bm.to_mesh(me); bm.free(); N.name = 'kola_sedan'
    for ca in list(me.color_attributes): me.color_attributes.remove(ca)   # цветовете по върховете на основата (сивото) — махнати
    try: me.set_sharp_from_angle(angle=math.radians(cfg.get('gladko') or (40 if cfg['style'] == '80' or cfg.get('star') else 60)))
    except Exception: pass
    bmS = bmesh.new(); bmS.from_mesh(me)   # границите боя/стъкло/тъмно — остри (иначе сенките се размиват през тях)
    for e_ in bmS.edges:
        if len(e_.link_faces) == 2 and e_.link_faces[0].material_index != e_.link_faces[1].material_index: e_.smooth = False
    bmS.to_mesh(me); bmS.free()
    if not cfg.get('gladko'): wn = N.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 50   # (gladko: без него — при грубата мрежа големите стени ставаха плоски фасети)
    objs = [N]; bpy.data.objects.remove(S, do_unlink=True)
    # 4) нашите детайли: фарове, стопове, мигачи, решетка, номера (квадчета по местата на светлините на основата, малко пред повърхността)
    D = bmesh.new(); uvD = D.loops.layers.uv.verify()
    def quad(bmx, pts, mat, cell, want, uvx=None):
        vs = [bmx.verts.new(Vector(p)) for p in pts]
        n = (vs[1].co - vs[0].co).cross(vs[2].co - vs[0].co)
        if n.dot(Vector(want)) < 0: vs = vs[::-1]
        f_ = bmx.faces.new(vs); f_.material_index = mat; uvl = bmx.loops.layers.uv.verify()
        U = uvx or [uvc(cell, 0, 0), uvc(cell, 1, 0), uvc(cell, 1, 1), uvc(cell, 0, 1)]
        if n.dot(Vector(want)) < 0: U = U[::-1]
        for lp, u in zip(f_.loops, U): lp[uvl].uv = u
    def surf_y(x, z, front):   # повърхността отпред/отзад при (x, z)
        o = Vector((x, -L if front else L, z)); hit = bvh_n.ray_cast(o, Vector((0, 1 if front else -1, 0)), 3 * L)
        return hit[0].y if hit[0] is not None else (-L / 2 if front else L / 2)
    bvh_n = BVHTree.FromObject(N, bpy.context.evaluated_depsgraph_get())
    parts = []
    def strip(b_, x0, x1, z0, z1, front, mat, cell, off, n=4):   # лента по повърхността: n отрязъка по x, всеки на своята дълбочина
        ys = [surf_y(x0 + (x1 - x0) * i / n, (z0 + z1) / 2, front) + (-off if front else off) for i in range(n + 1)]
        for i in range(n):
            xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            U = [uvc(cell, i / n, 0), uvc(cell, (i + 1) / n, 0), uvc(cell, (i + 1) / n, 1), uvc(cell, i / n, 1)]
            quad(b_, [(xa, ys[i], z0), (xb, ys[i + 1], z0), (xb, ys[i + 1], z1), (xa, ys[i], z1)], mat, cell, (0, -1 if front else 1, 0), U if front else U)
    def part(name, fn):
        b_ = bmesh.new(); fn(b_); m_ = bpy.data.meshes.new(name); b_.to_mesh(m_); b_.free()
        for m in mats: m_.materials.append(m)
        o_ = bpy.data.objects.new(name, m_); bpy.context.collection.objects.link(o_); parts.append(o_)
    def shape(b_, fs, cell, mat=1, push=0.002, sel=None):   # формата на основата с нашата клетка: плоска проекция по рамката (лице — x/z, страна — y/z)
        allv = [v for f_ in fs for v in f_]; x0, x1 = min(v.x for v in allv), max(v.x for v in allv); y0, y1 = min(v.y for v in allv), max(v.y for v in allv); z0, z1 = min(v.z for v in allv), max(v.z for v in allv)
        uvl = b_.loops.layers.uv.verify()
        for f_ in fs:
            c_ = sum(f_, Vector()) / len(f_)
            if sel and not sel(c_, x0, x1): continue
            n_ = (f_[1] - f_[0]).cross(f_[2] - f_[0]); n_ = n_.normalized() if n_.length > 1e-9 else Vector((0, 0, 1))
            vs = [b_.verts.new(v + n_ * push) for v in f_]
            try: ff = b_.faces.new(vs)
            except ValueError: continue
            ff.material_index = mat
            for lp, v in zip(ff.loops, f_):
                u = (v.x - x0) / max(1e-6, x1 - x0) if x1 - x0 > 0.6 * (y1 - y0) else (v.y - y0) / max(1e-6, y1 - y0)
                if VAR and cell.startswith('res'): u = 0.05 + 0.3 * min(1, max(0, u))   # решетката — без петното за лого в средата на клетката (емблемата е наша)
                lp[uvl].uv = uvc(cell, min(1, max(0, u)), min(1, max(0, (v.z - z0) / max(1e-6, z1 - z0))))
    def lamp_x(b_, fs, pn):   # вътрешността на фара/стопа по варианта: LED лента, двойни кръгли, проектор, L-светлина, линии
        if not VAR or not pn.startswith('lamp_'): return
        kind = VAR.get('far_x') if 'head' in pn else VAR.get('stop_x')
        if not kind: return
        front = 'head' in pn; allv = [v for f_ in fs for v in f_]; x0, x1 = min(v.x for v in allv), max(v.x for v in allv); z0, z1 = min(v.z for v in allv), max(v.z for v in allv)
        inner = (x1 if x1 < 0 else x0); outer = (x0 if x1 < 0 else x1); sg = 1 if x1 > 0 else -1
        vl_ = []; pl_ = []
        for f_ in fs: pl_.append(list(range(len(vl_), len(vl_) + len(f_)))); vl_ += list(f_)
        lbvh = BVHTree.FromPolygons(vl_, pl_)
        def yat(x, z):   # y на лампата при (x, z): лъч отпред/отзад към формата на лампата, 1,3 см пред нея (пред лещата)
            h = lbvh.ray_cast(Vector((x, -6 if front else 6, z)), Vector((0, 1 if front else -1, 0)), 12)
            if h[0] is None: v = min(allv, key=lambda v_: (v_.x - x) ** 2 + (v_.z - z) ** 2); yy = v.y
            else: yy = h[0].y
            return yy + (-0.013 if front else 0.013)
        def disc(xc, zc, r, cell, n=10):
            ring = [(xc + r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            vs = [b_.verts.new(Vector((x, yat(x, z), z))) for x, z in ring]; f_ = b_.faces.new(vs if front else vs[::-1]); f_.material_index = 1
            uvl = b_.loops.layers.uv.verify()
            for lp in f_.loops: lp[uvl].uv = uvc(cell, 0.5, 0.5)
        def strip(xa, za, xb, zb, w, cell):   # тънка лента от (xa, za) до (xb, zb), ширина w
            n = 8; t = Vector((xb - xa, 0, zb - za)); L_ = t.length
            if L_ < 1e-4: return
            nn = Vector((-t.z, 0, t.x)) / L_ * (w / 2)
            for i in range(n):
                p0 = Vector((xa, 0, za)) + t * (i / n); p1 = Vector((xa, 0, za)) + t * ((i + 1) / n)
                Q = [p0 - nn, p1 - nn, p1 + nn, p0 + nn]; Q = [Vector((q.x, yat(q.x, q.z), q.z)) for q in Q]
                quad(b_, Q, 1, cell, (0, -1 if front else 1, 0))
        zm = (z0 + z1) / 2; dz = z1 - z0; dx = abs(x1 - x0); lc = 'leshta' if front else 'stop5_s'
        if kind == 'led': strip(inner, z1 - dz * 0.22, outer, z1 - dz * 0.12, dz * 0.1, 'leshta')
        elif kind == 'dvoini':
            for fr in (0.32, 0.68): disc(inner + (outer - inner) * fr, zm, min(dz, dx * 0.4) * 0.36, 'kant'); disc(inner + (outer - inner) * fr, zm, min(dz, dx * 0.4) * 0.2, 'halogen' if front else 'leshta_cherv')
        elif kind == 'krag1':   # (стар хечбек) един голям кръгъл фар в правоъгълната рамка
            rk = min(dz, dx) * 0.42; disc((x0 + x1) / 2, zm, rk, 'kant', 14); disc((x0 + x1) / 2, zm, rk * 0.86, 'halogen', 14); disc((x0 + x1) / 2, zm, rk * 0.2, 'leshta', 8)
        elif kind == 'proektor': disc(inner + (outer - inner) * 0.35, zm, dz * 0.34, 'kant'); disc(inner + (outer - inner) * 0.35, zm, dz * 0.22, 'cherno'); disc(inner + (outer - inner) * 0.35, zm, dz * 0.1, 'leshta')
        elif kind == 'L': strip(inner + sg * 0.0 + (outer - inner) * 0.1, z1 - dz * 0.15, inner + (outer - inner) * 0.1, z0 + dz * 0.2, dx * 0.07, lc); strip(inner + (outer - inner) * 0.1, z0 + dz * 0.2, outer - (outer - inner) * 0.1, z0 + dz * 0.2, dz * 0.12, lc)
        elif kind == 'bar': strip(inner, zm + dz * 0.15, outer, zm + dz * 0.15, dz * 0.12, 'stop5_s')
        elif kind == 'krag':
            for fr in (0.3, 0.7): disc(inner + (outer - inner) * fr, zm, min(dz, dx * 0.4) * 0.3, 'stop5_s')
        elif kind == 'linii':
            for fz in (0.3, 0.5, 0.7): strip(inner, z0 + dz * fz, outer, z0 + dz * fz, dz * 0.06, 'stop5_s')
    class GridL(list): rows = None
    def snap_grid(lo, hi, nu=3, nv=3, off=0.004, ray=None, smooth=None):   # (хечбек) лампа по НАША форма: две ломени (долна/горна), прилепени към купето → стени [4 точки]
        def at(p):
            if isinstance(ray, Vector):   # лъч от една посока (напр. отпред-отгоре) през точката → непрекъсната кожа и по лицето, и по калника
                h = bvh_n.ray_cast(p - ray * 3, ray, 6)
                if h[0] is not None: return h[0] + h[1] * off
            elif ray is not None:   # лъч по оста (отпред/отзад) — за плоските лица
                h = bvh_n.ray_cast(Vector((p.x, -ray * 3 * L, p.z)), Vector((0, ray, 0)), 6 * L)
                if h[0] is not None: return h[0] + h[1] * off
            h = bvh_n.find_nearest(p); return (h[0] + h[1] * off) if h[0] is not None else p
        rows = []
        for j in range(nv + 1):
            t = j / nv; row = []
            for k in range(len(lo) - 1):
                for i in range(nu if k < len(lo) - 2 else nu + 1):
                    a_ = lo[k].lerp(lo[k + 1], i / nu); b_ = hi[k].lerp(hi[k + 1], i / nu); row.append(at(a_.lerp(b_, t)))
            rows.append(row)
        for _ in range(smooth if smooth is not None else 3 if isinstance(ray, Vector) else 0):   # (smooth — и при лъч по оста)   # изглаждане (ръбът на капака дава скокове) — после пак навън от купето
            rows = [[(rows[j][i] * 2 + rows[max(0, j - 1)][i] + rows[min(nv, j + 1)][i] + rows[j][max(0, i - 1)] + rows[j][min(len(rows[0]) - 1, i + 1)]) / 6 for i in range(len(rows[0]))] for j in range(nv + 1)]
        if isinstance(ray, Vector) or smooth:
            for j in range(nv + 1):
                for i in range(len(rows[0])):
                    h = bvh_n.find_nearest(rows[j][i])
                    if h[0] is not None and (rows[j][i] - h[0]).dot(h[1]) < off: rows[j][i] = h[0] + h[1] * off   # не потъва
        out_ = GridL([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]] for j in range(nv) for i in range(len(rows[0]) - 1)); out_.rows = rows; return out_
    def lamp3d(b_, fs, pn):   # (модерен хечбек) фар С ОБЕМ: тъмен корпус, два рефлектора-купи (къса/дълга), проектор с леща, дневна лента, изпъкнала леща със стени
        R_ = fs.rows; nv_ = len(R_) - 1; nu_ = len(R_[0]) - 1
        def P(u, v):   # точка по решетката (u, v в 0..1) + нормалата на купето там
            x_ = u * nu_; y_ = v * nv_; i = min(nu_ - 1, int(x_)); j = min(nv_ - 1, int(y_)); a_, b2 = x_ - i, y_ - j
            p_ = (R_[j][i] * (1 - a_) + R_[j][i + 1] * a_) * (1 - b2) + (R_[j + 1][i] * (1 - a_) + R_[j + 1][i + 1] * a_) * b2
            h = bvh_n.find_nearest(p_); return p_, (h[1] if h[0] is not None else Vector((0, -1, 0)))
        uvL_ = b_.loops.layers.uv.verify()
        def F4(pts, cell, mat=1, want=None):
            vs = [b_.verts.new(p_) for p_ in pts]; f_ = b_.faces.new(vs); f_.material_index = mat
            if want is not None and f_.normal.dot(want) < 0: f_.normal_flip()
            for lp in f_.loops: lp[uvL_].uv = uvc(cell, 0.5, 0.5)
        def lens(u0, u1, cell, mat, h=0.018, wall='cherno', LU=8, LV=4):   # изпъкнала леща над (u0..u1) × (0..1) + стени по ръба (обемът)
            dome = lambda u, v: 0.008 + h * math.sin(math.pi * u) * math.sin(math.pi * v) ** 0.6
            G_ = [[(lambda pn_: pn_[0] + pn_[1] * dome(i / LU, j / LV))(P(u0 + (u1 - u0) * i / LU, j / LV)) for i in range(LU + 1)] for j in range(LV + 1)]
            for j in range(LV):
                for i in range(LU): F4([G_[j][i], G_[j][i + 1], G_[j + 1][i + 1], G_[j + 1][i]], cell, mat, P(u0 + (u1 - u0) * (i + 0.5) / LU, (j + 0.5) / LV)[1])
            bd = [(i, 0) for i in range(LU)] + [(LU, j) for j in range(LV)] + [(i, LV) for i in range(LU, 0, -1)] + [(0, j) for j in range(LV, 0, -1)]
            for (i0, j0), (i1, j1) in zip(bd, bd[1:] + bd[:1]):
                pa, na = P(u0 + (u1 - u0) * i0 / LU, j0 / LV); pb, nb = P(u0 + (u1 - u0) * i1 / LU, j1 / LV); F4([pa + na * 0.001, pb + nb * 0.001, pb + nb * 0.009, pa + na * 0.009], wall, 1)
        if pn == 'migach':   # мигачът: оранжев сегмент по външния край на фара (в корпуса), със собствена изпъкнала леща
            lens(0.8, 1.0, 'migach', 1, 0.01, 'cherno', 3, 4); return
        shape(b_, fs, 'cherno', 1, 0.001)   # корпусът (тъмен)
        if 'tail' in pn:   # стопът: три секции с обем — заден ход (бял), стоп (червен), мигач (оранжев); хромиран кант, тъмни прегради
            for u0, u1, cl_ in ((0.0, 0.22, 'leshta'), (0.22, 0.75, 'stop5_s'), (0.75, 1.0, 'migach')): lens(u0 + 0.008, u1 - 0.008, cl_, 1, 0.012, 'cherno', 4, 3)
            bd = [(i / 12, 0) for i in range(12)] + [(1, j / 4) for j in range(4)] + [(1 - i / 12, 1) for i in range(12)] + [(0, 1 - j / 4) for j in range(4)]   # хромираният кант по ръба
            for (u0, v0), (u1, v1) in zip(bd, bd[1:] + bd[:1]):
                pa, na = P(u0, v0); pb, nb = P(u1, v1); F4([pa + na * 0.002, pb + nb * 0.002, pb + nb * 0.011, pa + na * 0.011], 'hrom', 1)
            return
        hh_ = min((R_[-1][k] - R_[0][k]).length for k in range(nu_ + 1)); rr_ = max(0.022, min(0.05, hh_ * 0.34))
        for uc, cell_c in ((0.25, 'leshta'), (0.5, 'halogen')):   # купите: стена (хром) от корпуса до 2,2 см навън, дъно — хром, в средата — леща/крушка
            c_, n_ = P(uc, 0.45); t1 = n_.cross(Vector((0, 0, 1))); t1 = t1.normalized() if t1.length > 1e-6 else Vector((1, 0, 0)); t2 = n_.cross(t1).normalized()
            ring = lambda r, d: [c_ + n_ * d + (t1 * math.cos(2 * math.pi * k / 12) + t2 * math.sin(2 * math.pi * k / 12)) * r for k in range(12)]
            A_, B_ = ring(rr_, 0.004), ring(rr_ * 0.92, 0.018)
            for k in range(12): F4([A_[k], A_[(k + 1) % 12], B_[(k + 1) % 12], B_[k]], 'kant', 1, (B_[k] + B_[(k + 1) % 12]) / 2 - c_ - n_ * 0.018)
            F4(ring(rr_ * 0.92, 0.006), 'kant', 1, n_); F4(ring(rr_ * 0.55, 0.012), cell_c, 1, n_); F4(ring(rr_ * 0.2, 0.014), 'cherno', 1, n_)
        for k in range(8):   # дневната лента по горния ръб
            (p0, n0), (p1, n1), (p2, n2), (p3, n3) = P(0.78 * k / 8, 0.8), P(0.78 * (k + 1) / 8, 0.8), P(0.78 * (k + 1) / 8, 0.9), P(0.78 * k / 8, 0.9)
            F4([p0 + n0 * 0.01, p1 + n1 * 0.01, p2 + n2 * 0.01, p3 + n3 * 0.01], 'leshta', 1, n0)
        lens(0.0, 0.8, 'leshta', 2, 0.018, 'cherno', 8, 4)   # прозрачната леща над купите (мигачът — отделно, u 0,8–1)
    if not lod and (cfg.get('far_novo') or cfg.get('stop_novo') or cfg.get('far_kvadrat')):   # (хечбек) фаровете/стоповете — по наша форма вместо тази на основата
        RP2 = []
        for pn, cell, fs in RP:
            sg = 1 if sum(v.x for f_ in fs for v in f_) > 0 else -1; M = lambda pts, sg=sg: [Vector((p_[0] * sg, p_[1], p_[2])) for p_ in pts]
            if pn and pn.startswith('lamp_head') and cfg.get('far_novo'):   # фарът — наша форма (капка): долна и горна ломена, лъчи отпред-отгоре
                lo, hi = cfg['far_novo']; fs = snap_grid(M(lo), M(hi), 5, 4, 0.006, Vector((0, 0.9, -0.44)).normalized())
            elif pn and pn.startswith('lamp_head') and cfg.get('far_kvadrat'):
                xc, zc, w_, h_ = cfg['far_kvadrat']; fs = snap_grid(M([(xc - w_ / 2, 0, zc - h_ / 2), (xc + w_ / 2, 0, zc - h_ / 2)]), M([(xc - w_ / 2, 0, zc + h_ / 2), (xc + w_ / 2, 0, zc + h_ / 2)]), 4, 3, 0.004, 1)
            elif pn and pn.startswith('lamp_tail') and cfg.get('stop_novo'):
                lo, hi = cfg['stop_novo']; fs = snap_grid(M(lo), M(hi), 4, 3, 0.01, Vector((-0.55 * sg, -0.83, -0.1)).normalized(), 8)   # лъчи отзад-отстрани → непрекъсната кожа през ъгъла
            if sg < 0 and pn and ((pn.startswith('lamp_head') and (cfg.get('far_novo') or cfg.get('far_kvadrat'))) or (pn.startswith('lamp_tail') and cfg.get('stop_novo'))):
                rw_ = getattr(fs, 'rows', None); fs = GridL(f_[::-1] for f_ in fs); fs.rows = rw_   # огледалото обръща посоката на стените
            RP2.append((pn, cell, fs))
        RP[:] = RP2
    if not lod:
        for pn, cell, fs in RP:
            if pn and pn.startswith('lamp_tail') and cfg.get('far_obem') and getattr(fs, 'rows', None):
                part(pn, lambda b_, fs=fs, pn=pn: lamp3d(b_, fs, pn)); continue
            if pn and pn.startswith('lamp_head') and cfg.get('far_obem') and getattr(fs, 'rows', None):
                part(pn, lambda b_, fs=fs, pn=pn: lamp3d(b_, fs, pn))
                part('migach_F' + pn[-1], lambda b_, fs=fs: lamp3d(b_, fs, 'migach'))   # мигачът — оранжев сегмент по външния ръб в корпуса на фара, с изпъкнала леща (играта го пали)
            elif pn: part(pn, lambda b_, fs=fs, cell=cell, pn=pn: (shape(b_, fs, cell, 1, 0.002), lamp_x(b_, fs, pn), shape(b_, fs, 'leshta_cherv' if 'tail' in pn else 'leshta', 2, 0.01)))   # рефлекторът + лещата (стъкло, 8 мм пред него)
            else: shape(D, fs, cell)
            if pn and pn.startswith('lamp_head') and not cfg.get('migach_branik') and not cfg.get('far_obem') and not any(q[0] and q[0].startswith('migach') for q in RP):   # мигачът — външната третина на фара (играта я пали)
                part('migach_F' + pn[-1], lambda b_, fs=fs: shape(b_, fs, 'migach', 1, 0.004, lambda c_, x0, x1: (c_.x > x0 + (x1 - x0) * 0.67) if x1 > 0 else (c_.x < x0 + (x1 - x0) * 0.33)))
        hl = [v for n_, v in LP.items() if 'head' in n_]
        if hl and cfg.get('grille_quad'):   # решетката — между фаровете (НАША клетка, без емблема)
            xg = min(min(abs(a.x), abs(b.x)) for a, b in hl) - 0.02; z0 = min(a.z for a, b in hl); z1 = max(b.z for a, b in hl); yg = surf_y(0, (z0 + z1) / 2, True) - 0.008
            if cfg.get('grille_box'): xg, z0, z1 = cfg['grille_box']; yg = min(surf_y(xx_, zz_, True) for xx_ in (-xg, 0, xg) for zz_ in (z0, z1)) - 0.006   # (хечбек) решетката — в зададената кутия (x, z на новата кола)
            gc_ = cfg.get('grille_cell') or ('resh_hatch' if cfg['style'] == '80' else 'resh_suv')
            if VAR: gc_ = VAR['cmap'].get(gc_, gc_)
            if cfg.get('grille_cell'):   # (хечбек) като част на основата → и емблемата я намира; u — без петното за лого
                gfs_ = snap_grid([Vector((-xg, 0, z0)), Vector((xg, 0, z0))], [Vector((-xg, 0, z1)), Vector((xg, 0, z1))], 10, 3, 0.006, 1, 3) if cfg.get('grille_snap') else [[Vector((-xg, yg, z0)), Vector((xg, yg, z0)), Vector((xg, yg, z1)), Vector((-xg, yg, z1))]]
                RP.append((None, gc_, gfs_)); shape(D, RP[-1][2], gc_, 1, 0.0)
                if cfg.get('resh_ramka'):   # рамка (изпъкнала, 2,2 см) и хоризонтална греда — релеф
                    w_, d_ = 0.022, cfg['resh_ramka']
                    for lo_, hi_ in ((((-xg - w_, z1), (xg + w_, z1)), ((-xg - w_, z1 + w_), (xg + w_, z1 + w_))), (((-xg - w_, z0 - w_), (xg + w_, z0 - w_)), ((-xg - w_, z0), (xg + w_, z0))),
                                     (((-xg - w_, z0), (-xg, z0)), ((-xg - w_, z1), (-xg, z1))), (((xg, z0), (xg + w_, z0)), ((xg, z1), (xg + w_, z1))), (((-xg, (z0 + z1) / 2 - 0.012), (xg, (z0 + z1) / 2 - 0.012)), ((-xg, (z0 + z1) / 2 + 0.012), (xg, (z0 + z1) / 2 + 0.012)))):
                        gg_ = snap_grid([Vector((lo_[0][0], 0, lo_[0][1])), Vector((lo_[1][0], 0, lo_[1][1]))], [Vector((hi_[0][0], 0, hi_[0][1])), Vector((hi_[1][0], 0, hi_[1][1]))], 10, 1, d_ + 0.004, 1, 4)
                        for f_ in gg_: quad(D, f_, 1, 'branik', (0, -1, 0))
                        for rw_ in gg_.rows:   # стените на рамката до бронята (обем, без процепи)
                            for p0_, p1_ in zip(rw_, rw_[1:]): quad(D, [p0_, p1_, p1_ + Vector((0, d_, 0)), p0_ + Vector((0, d_, 0))], 1, 'cherno', (0, 0, 1 if rw_ is gg_.rows[-1] else -1))
                for sx_ in ((1, -1) if cfg.get('mlg') else ()):   # мъгливите фарове — в отвори на бронята (тъмен отвор, хромиран пръстен, леща)
                    xm_, zm_, wm_, hm_ = cfg['mlg']; xc_ = sx_ * xm_
                    for f_ in snap_grid([Vector((xc_ - wm_ / 2, 0, zm_ - hm_ / 2)), Vector((xc_ + wm_ / 2, 0, zm_ - hm_ / 2))], [Vector((xc_ - wm_ / 2, 0, zm_ + hm_ / 2)), Vector((xc_ + wm_ / 2, 0, zm_ + hm_ / 2))], 3, 2, 0.004, 1, 1): quad(D, f_, 1, 'cherno', (0, -1, 0))
                    hc_ = bvh_n.ray_cast(Vector((xc_, -L, zm_)), Vector((0, 1, 0)), 3 * L)
                    if hc_[0] is not None:
                        for rr2, dd2, cl2 in ((min(wm_, hm_) * 0.42, 0.007, 'hrom'), (min(wm_, hm_) * 0.33, 0.009, 'halogen')):
                            ring = [D.verts.new(Vector((xc_ + rr2 * math.cos(2 * math.pi * k / 14), hc_[0].y - dd2, zm_ + rr2 * math.sin(2 * math.pi * k / 14)))) for k in range(14)]
                            f_ = D.faces.new(ring)
                            if f_.normal.y > 0: f_.normal_flip()
                            f_.material_index = 1
                            for lp in f_.loops: lp[uvD].uv = uvc(cl2, 0.5, 0.5)
            else: quad(D, [(-xg, yg, z0), (xg, yg, z0), (xg, yg, z1), (-xg, yg, z1)], 1, gc_, (0, -1, 0))
            for k_ in range(cfg.get('resh_lameli', 0)):   # (стар хечбек) плътни хоризонтални ламели
                zc_ = z0 + (z1 - z0) * (k_ + 1) / (cfg['resh_lameli'] + 1); quad(D, [(-xg + 0.01, yg - 0.007, zc_ - 0.012), (xg - 0.01, yg - 0.007, zc_ - 0.012), (xg - 0.01, yg - 0.007, zc_ + 0.012), (-xg + 0.01, yg - 0.007, zc_ + 0.012)], 1, 'branik', (0, -1, 0))
            if cfg.get('resh_kant'):   # хромиран кант около решетката
                for a_, b_ in (((-xg, z1 - 0.012), (xg, z1 + 0.004)), ((-xg, z0 - 0.004), (xg, z0 + 0.012)), ((-xg - 0.004, z0), (-xg + 0.012, z1)), ((xg - 0.012, z0), (xg + 0.004, z1))):
                    quad(D, [(a_[0], yg - 0.009, a_[1]), (b_[0], yg - 0.009, a_[1]), (b_[0], yg - 0.009, b_[1]), (a_[0], yg - 0.009, b_[1])], 1, 'hrom', (0, -1, 0))
        zp = 0.22 if cfg['style'] == '80' else 0.3   # номерата — отделни части (играта слага различни)
        zp = cfg.get('nomer_F_z', zp)   # (хечбек стар) предният номер — на бронята
        zpR = zp + cfg.get('nomer_R_up', 0.0)   # задният номер — по-високо (на капака на багажника, между стоповете)
        for nm_, front in (('nomer_F', True), ('nomer_R', False)):
            z_ = zp if front else zpR; y = surf_y(0, z_ + 0.055, front) + (-0.012 if front else 0.012)
            if cfg.get('hatch'): y = (min if front else max)(surf_y(xx_, zz_, front) for xx_ in (-0.25, 0, 0.25) for zz_ in (z_ + 0.005, z_ + 0.055, z_ + 0.105)) + (-0.012 if front else 0.012)   # (хечбек) пред най-издадената точка на табелата (бронята на стария стърчи)
            if front and cfg.get('branik_F'): y -= cfg['branik_F'][2]   # пред нашата масивна броня
            U = [(0, 0), (1, 0), (1, 1), (0, 1)] if front else [(1, 0), (0, 0), (0, 1), (1, 1)]
            part(nm_, lambda b_, y=y, front=front, U=U, z_=z_: quad(b_, [(-0.26, y, z_), (0.26, y, z_), (0.26, y, z_ + 0.11), (-0.26, y, z_ + 0.11)], 4, None, (0, -1 if front else 1, 0), U))
    if not lod:
        for front in (True, False):   # гнездото на номера — тъмна вдлъбнатина зад табелата
            z_ = zp if front else zpR; y = surf_y(0, z_ + 0.055, front) + (-0.004 if front else 0.004)
            if cfg.get('hatch'): y = (min if front else max)(surf_y(xx_, zz_, front) for xx_ in (-0.25, 0, 0.25) for zz_ in (z_ + 0.005, z_ + 0.055, z_ + 0.105)) + (-0.004 if front else 0.004)   # (хечбек) пред най-издадената точка на табелата (бронята на стария стърчи)
            if front and cfg.get('branik_F'): y -= cfg['branik_F'][2]
            if not front and cfg.get('tg_v'): continue   # (модерен хечбек) отзад — V-вдлъбнатина в задната врата (по-долу)
            quad(D, [(-0.29, y, z_ - 0.025), (0.29, y, z_ - 0.025), (0.29, y, z_ + 0.135), (-0.29, y, z_ + 0.135)], 1, 'cherno', (0, -1 if front else 1, 0))
        if VAR:   # емблемите (измислени марки), дневна лента, халогени, задна LED лента
            gr = [v for pn_, c_, fs_ in RP if c_.startswith('res') for f_ in fs_ for v in f_]
            hl = [v for pn_, c_, fs_ in RP if pn_ and pn_.startswith('lamp_head') for f_ in fs_ for v in f_]
            tl = [v for pn_, c_, fs_ in RP if pn_ and pn_.startswith('lamp_tail') for f_ in fs_ for v in f_]
            def emb(xc, y, zc, front, sz):
                kind = VAR['emb']; sgn = -1 if front else 1
                shp = {'krag': [(math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)) for i in range(12)], 'romb': [(0, 1), (0.75, 0), (0, -1), (-0.75, 0)],
                       'triag': [(0, 1), (0.95, -0.7), (-0.95, -0.7)], 'shtit': [(-0.8, 0.9), (0.8, 0.9), (0.8, 0.1), (0, -1), (-0.8, 0.1)], 'dve': None}[kind]
                polys = [shp] if shp else [[(-1, 0.5), (1, 0.5), (1, 0.15), (-1, 0.15)], [(-1, -0.15), (1, -0.15), (1, -0.5), (-1, -0.5)]]
                for pl in polys:
                    for sc_, cell_, dy_ in ((1.0, 'hrom', 0.0), (0.6, 'tablo', 0.002)):
                        if not shp and sc_ < 1: continue
                        vs = [D.verts.new(Vector((xc + px * sz * sc_, y + sgn * dy_, zc + pz * sz * sc_))) for px, pz in pl]
                        f_ = D.faces.new(vs if not front else vs[::-1]); f_.material_index = 1
                        n_ = f_.normal
                        if n_.y * sgn < 0: f_.normal_flip()
                        for lp in f_.loops: lp[D.loops.layers.uv.verify()].uv = uvc(cell_, 0.5, 0.5)
            if gr:
                gz1 = max(v.z for v in gr); gz0 = min(v.z for v in gr); gy = min(v.y for v in gr if v.z > gz1 - 0.06)
                emb(0, gy - 0.012, gz1 - 0.035, True, 0.035)
                if VAR.get('drl') and hl:   # дневна LED лента през решетката (между фаровете)
                    xi = min(abs(v.x) for v in hl); zl = gz1 + 0.006
                    quad(D, [(-xi, gy - 0.008, zl), (xi, gy - 0.008, zl), (xi, gy - 0.008, zl + 0.012), (-xi, gy - 0.008, zl + 0.012)], 1, 'leshta', (0, -1, 0))
                if VAR.get('fog'):   # халогени в долната броня
                    for sx in (1, -1):
                        xc = sx * (Wb / 2 - 0.22); zc = zp + 0.03; y = surf_y(xc, zc, True) - 0.006; r_ = 0.04
                        ring = [D.verts.new(Vector((xc + r_ * math.cos(2 * math.pi * i / 10), y, zc + r_ * math.sin(2 * math.pi * i / 10)))) for i in range(10)]
                        f_ = D.faces.new(ring)
                        if f_.normal.y > 0: f_.normal_flip()
                        f_.material_index = 1
                        for lp in f_.loops: lp[D.loops.layers.uv.verify()].uv = uvc('halogen', 0.5, 0.5)
            zE = zpR + cfg.get('emb_R_dz', 0.23); emb(0, surf_y(0, zE, False) + 0.006, zE, False, 0.03)   # отзад — над лайсната
            if VAR.get('stop_x') == 'bar' and tl:   # LED лента през капака на багажника (между стоповете)
                xi = min(abs(v.x) for v in tl); zb_ = (min(v.z for v in tl) + max(v.z for v in tl)) / 2 + 0.02
                pts_ = [(-xi + 2 * xi * i / 12) for i in range(13)]
                for xa, xb in zip(pts_, pts_[1:]):
                    ya, yb = surf_y(xa, zb_, False) + 0.005, surf_y(xb, zb_, False) + 0.005
                    quad(D, [(xa, ya, zb_), (xb, yb, zb_), (xb, yb, zb_ + 0.014), (xa, ya, zb_ + 0.014)], 1, 'stop5_s', (0, 1, 0))
        for wc, wr, ww in WH:   # контактните сенки под колелата
            for sx in ((1,) if wc.x > 0.05 else (-1,) if wc.x < -0.05 else (1, -1)):
                xc = sx * (abs(wc.x) if abs(wc.x) > 0.05 else Wb / 2 - 0.13); quad(D, [(xc - 0.2, wc.y - wr * 0.9, 0.009), (xc + 0.2, wc.y - wr * 0.9, 0.009), (xc + 0.2, wc.y + wr * 0.9, 0.009), (xc - 0.2, wc.y + wr * 0.9, 0.009)], 3, 'sjanka', (0, 0, 1))
        def side_hit(y, z, sx):   # повърхността отстрани при (y, z)
            h = bvh_n.ray_cast(Vector((sx * 3, y, z)), Vector((-sx, 0, 0)), 6); return h
        def top_hit(x, y):
            h = bvh_n.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)), 6); return h
        def seam(pts):   # фугата: тънка тъмна ивица (6 мм), 1,5 мм над повърхността
            for (p0, n0), (p1, n1) in zip(pts, pts[1:]):
                t = (p1 - p0)
                if t.length < 1e-4: continue
                t = t.normalized(); a0 = t.cross(n0).normalized() * 0.003; a1 = t.cross(n1).normalized() * 0.003
                quad(D, [p0 - a0 + n0 * 0.006, p1 - a1 + n1 * 0.006, p1 + a1 + n1 * 0.006, p0 + a0 + n0 * 0.006], 1, 'cherno', tuple(n0))
        gs = [v.co for f in N.data.polygons if f.material_index in (2, 5) and abs(f.normal.x) > 0.5 for v in [N.data.vertices[i] for i in f.vertices]]
        zbelt = min((v.z for v in gs), default=0.95) - 0.01; yF = min(wc.y for wc, wr, ww in WH); yR = max(wc.y for wc, wr, ww in WH); rr_ = WH[0][1]
        def b_y(sx):   # колоната B: средата на процепа между предното и задното странично стъкло
            ys_ = sorted(set(round(v.y, 3) for v in gs if v.x * sx > 0 and v.z > zbelt + 0.08))
            gp = max(((b_ - a_, (a_ + b_) / 2) for a_, b_ in zip(ys_, ys_[1:]) if yF < a_ < yR), default=(0, (yF + yR) / 2 + 0.06))
            return gp[1] if gp[0] > 0.03 else (yF + yR) / 2 + 0.06
        wcR = max((wc for wc, wr, ww in WH), key=lambda v: v.y); wcF = min((wc for wc, wr, ww in WH), key=lambda v: v.y); Rs = rr_ * 1.25; yE = wcR.y - 0.12; yEf = wcF.y + 0.12
        mid_ = [v.co.z for v in N.data.vertices if abs(v.co.y - (yF + yR) / 2) < 0.4 and abs(v.co.x) > Wb / 2 - 0.15]
        zSill = (min(mid_) if mid_ else 0.15) + 0.07   # фугата над прага — 7 см над долния ръб на страната
        yBs = {}; SILL = {}; PIL = {}; ZG_ = {}; yB0_ = {}
        def glass_edge(sx, z, y0, dr):   # от y0 (между стъклата) в посока dr: къде свършва стъклото (ръбът му) на височина z — по лъчи отстрани
            st, y_, seen = 0.006, y0, False
            for _ in range(260):
                h = side_hit(y_, z, sx); isg = h[0] is not None and N.data.polygons[h[2]].material_index in (2, 5)
                if isg: seen = True
                elif seen: return y_ - dr * st / 2
                y_ += dr * st
            return None
        def to_glass(sx, z, y0, dr):   # от боята в посока dr: докъде (до първото стъкло); None — ако няма стъкло до 30 см
            for i in range(1, 60):
                h = side_hit(y0 + dr * 0.005 * i, z, sx)
                if h[0] is not None and N.data.polygons[h[2]].material_index in (2, 5): return y0 + dr * 0.005 * (i - 0.5)
            return None
        def stolb(sx):   # колоната B на основата: процепът (боя) между предното и задното странично стъкло, ред по ред от пояса до горе
            yc = (yF + yR) / 2; rows = []
            zt = max((v.z for v in gs if v.x * sx > 0), default=zbelt + 0.4); ZG_[sx] = zt
            for k in range(8):
                z_ = zbelt + 0.03 + (zt - 0.04 - zbelt - 0.03) * k / 7; best = None
                for y0 in [yc + 0.01 * i * sg_ for i in range(45) for sg_ in (1, -1)]:
                    h = side_hit(y0, z_, sx)
                    if h[0] is None or N.data.polygons[h[2]].material_index in (2, 5): continue
                    ya_ = to_glass(sx, z_, y0, -1); yb_ = to_glass(sx, z_, y0, 1)
                    if ya_ is not None and yb_ is not None and 0.01 < yb_ - ya_ < 0.3: best = (z_, ya_, yb_); break
                if best: rows.append(best)
            return rows if len(rows) >= 4 else []
        for sx in (1, -1):   # вратите: предната по дъгата на предния калник, колоната B (по черната греда), задната по дъгата на задния калник, прагът
            ends = {}
            gA = [v.y for v in gs if v.x * sx > 0 and v.z < zbelt + 0.06]; yA = (min(gA) + 0.02) if gA else wcF.y + 0.6   # основата на A-колоната (предният долен ъгъл на страничното стъкло)
            if cfg.get('vrati2') and sx not in BGAP:   # (при процеп в основата — колоната B е вече тъмната рамка)
                PIL[sx] = stolb(sx)
                if PIL[sx]: yB0_[sx] = (PIL[sx][0][1] + PIL[sx][0][2]) / 2
            ends = {}   # предната врата — огледално на задната: горе вертикално (от рамката на стъклото), после по дъгата на предния калник до прага
            for wc_, yE_, back in ((wcR, yE, True), (wcF, min(yA, wcF.y + Rs * 0.9), False)):
                up_ = []
                if back and cfg.get('vrati2'):   # (6а) задната врата: горе по задния ръб на страничното стъкло (рамката към колоната C), после по дъгата на задния калник
                    gR = [v for v in gs if v.x * sx > 0 and v.y > (wcF.y + wcR.y) / 2 - 0.3]
                    if gR:   # от горния заден ъгъл на стъклото (+3 см) наклонено към колоната C до пояса, после надолу по дъгата
                        ztg = max(v.z for v in gR) - 0.02; ygt = max((v.y for v in gR if v.z > ztg - 0.06), default=yE_) + 0.03
                        up_ = [(ygt + (yE_ - ygt) * i / 15, ztg + (zbelt + 0.012 - ztg) * i / 15) for i in range(15)]
                if not back and cfg.get('vrati2'): yE_ = min(yA, wcF.y + Rs * 0.55)   # (6а) предната врата — по-дълго по дъгата на предния калник
                if not back and cfg.get('vrati2'):   # (6а) предната врата: горе по колоната A (предния ръб на стъклото), после наклонено до дъгата на калника (75°) и по нея до прага
                    aA = []
                    for i in range(12):
                        z_ = zbelt + 0.02 + (ZG_.get(sx, zbelt + 0.4) - 0.03 - zbelt - 0.02) * (1 - i / 11); y_ = glass_edge(sx, z_, yB0_.get(sx, (wcF.y + wcR.y) / 2), -1)
                        if y_ is not None: aA.append((y_ - 0.02, z_))
                    a0f = math.radians(75); as_ = math.asin(max(-1.0, min(1.0, (zSill - wc_.z) / Rs)))
                    yA0 = aA[-1][0] if aA else yE_
                    yzs = aA + [(yA0 + (wc_.y + Rs * math.cos(a0f) - yA0) * i / 15, zbelt + 0.012 + (wc_.z + Rs * math.sin(a0f) - zbelt - 0.012) * i / 15) for i in range(16)] + [(wc_.y + Rs * math.cos(a0f + (as_ - a0f) * i / 30), wc_.z + Rs * math.sin(a0f + (as_ - a0f) * i / 30)) for i in range(1, 31)]
                    if cfg.get('vrati_gladko'):   # една плавна линия: и по прага (10 см), после Чайкин — без пречупвания (заоблени ъгли)
                        ye_ = wc_.y + Rs * math.cos(as_); yzs = yzs + [(ye_ + 0.1 * i / 5, zSill) for i in range(1, 6)]
                        for _ in range(2):
                            yzs = [yzs[0]] + [q_ for a_, b_ in zip(yzs, yzs[1:]) for q_ in ((a_[0] * 0.75 + b_[0] * 0.25, a_[1] * 0.75 + b_[1] * 0.25), (a_[0] * 0.25 + b_[0] * 0.75, a_[1] * 0.25 + b_[1] * 0.75))] + [yzs[-1]]
                    pts = [h for h in (side_hit(y_, z_, sx) for y_, z_ in yzs) if h[0] is not None]
                    if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
                    ends[back] = wc_.y + Rs * math.cos(as_); continue
                zI = wc_.z + math.sqrt(max(0.0, Rs * Rs - (yE_ - wc_.y) ** 2)); a0_ = math.atan2(zI - wc_.z, yE_ - wc_.y)
                as_ = math.asin(max(-1.0, min(1.0, (zSill - wc_.z) / Rs))); a1_ = (math.pi - as_) if back else as_
                yzs = up_ + [(yE_, zbelt + 0.012 - (zbelt + 0.012 - zI) * i / 40) for i in range(41)] + [(wc_.y + Rs * math.cos(a0_ + (a1_ - a0_) * i / 40), wc_.z + Rs * math.sin(a0_ + (a1_ - a0_) * i / 40)) for i in range(1, 41)]   # гъсто — иначе ивицата потъва под ръба на рамото
                pts = [h for h in (side_hit(y_, z_, sx) for y_, z_ in yzs) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
                ends[back] = wc_.y + Rs * math.cos(a1_)
            ySill1 = ends[True]; ySill0 = ends[False]; SILL[sx] = (ySill0, ySill1)
            yBs[sx] = yB_ = (ySill0 + cfg['b_frac'] * (ySill1 - ySill0)) if cfg.get('b_frac') else b_y(sx)   # колоната B: по пропорцията на вратите (по прага)
            if cfg.get('vrati2') and PIL.get(sx): yBs[sx] = yB_ = yB0_[sx]   # (6а) фугата B — под истинската колона B на основата
            pts = [h for h in (side_hit(yB_, zSill + (zbelt + 0.012 - zSill) * i / 20, sx) for i in range(21)) if h[0] is not None]
            if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
            print('VRATI', sx, 'predna', round(yB_ - ySill0, 3), 'zadna', round(ySill1 - yB_, 3), 'dial', round((yB_ - ySill0) / (ySill1 - ySill0), 3))
            pts = [h for h in (side_hit(ySill0 + (ySill1 - ySill0) * i / 40, zSill, sx) for i in range(41)) if h[0] is not None]   # долната фуга (точно над прага)
            if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
        if cfg['style'] == 'mod':
            # рамките: тънка черна ивица (2,4 см) по ръба на страничните стъкла — там, където стъклото граничи с боята
            me_ = N.data; ef = {}
            for f in me_.polygons:
                for ek in f.edge_keys: ef.setdefault(ek, []).append(f)
            for ek, fs_ in ef.items():
                gf = [f for f in fs_ if f.material_index == GLM and abs(f.normal.x) > 0.5]
                if len(gf) == 1 and (len(fs_) == 1 or any(f.material_index != GLM for f in fs_)):
                    f = gf[0]; nn = f.normal; p0, p1 = me_.vertices[ek[0]].co.copy(), me_.vertices[ek[1]].co.copy()
                    t = (p1 - p0)
                    if t.length < 1e-4: continue
                    a = t.normalized().cross(nn).normalized() * 0.012
                    quad(D, [p0 - a + nn * 0.003, p1 - a + nn * 0.003, p1 + a + nn * 0.003, p0 + a + nn * 0.003], 1, 'cherno', tuple(nn))
            for sx in (1, -1):   # колоната B: черна лакирана ивица 9 см — в процепа между предното и задното странично стъкло (или по фугата на вратите)
                yBc = yBs[sx]   # там, където е фугата B
                if cfg.get('vrati2') and sx in BGAP: continue   # (6а) колоната B вече е тъмната рамка между стъклата (процепът на основата)
                if cfg.get('vrati2'):   # (6а) колоната B — по процепа на основата (наклонена), тъмна рамка в равнината на стъклата; без отделна лента
                    rows_ = PIL.get(sx) or []
                    for (za, ya0, yb0_), (zb, ya1, yb1) in zip(rows_, rows_[1:]):
                        C_ = [side_hit(y_, z_, sx) for y_, z_ in ((ya0 - 0.012, za), (yb0_ + 0.012, za), (yb1 + 0.012, zb), (ya1 - 0.012, zb))]
                        if all(c_[0] is not None for c_ in C_): quad(D, [c_[0] + c_[1] * 0.004 for c_ in C_], 1, 'cherno', (sx, 0, 0))
                    continue
                ztop = max((v.z for v in gs if v.x * sx > 0 and abs(v.y - yBc) < 0.2), default=zbelt + 0.4)
                for k in range(6):
                    z0_, z1_ = zbelt + (ztop - zbelt) * k / 6, zbelt + (ztop - zbelt) * (k + 1) / 6; row = []
                    for zz_ in (z0_, z1_):
                        for dy_ in ((-0.045, 0.045) if not cfg.get('vrati2') else (-0.028 + 0.008 * (zz_ - zbelt) / max(0.01, ztop - zbelt), 0.028 - 0.008 * (zz_ - zbelt) / max(0.01, ztop - zbelt))):   # (6а) тясна рамка (5,6→4 см), не лента
                            h = side_hit(yBc + dy_, zz_, sx); row.append((h[0] + h[1] * 0.005) if h[0] is not None else None)
                    if None not in row: quad(D, [row[0], row[1], row[3], row[2]], 1, 'cherno', (sx, 0, 0))
        gwf = [v.co.y for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y < -0.3 for v in [N.data.vertices[i] for i in f.vertices]]; yb0 = min(gwf) if gwf else -L / 2 + 1.2
        if cfg.get('kapak_rab') and not cfg.get('nov_kapak'):   # ясен преден ръб на капака (напречна фуга между надлъжните)
            pts = [h for h in (top_hit(-0.55 + 1.1 * i / 30, -L / 2 + 0.25) for i in range(31)) if h[0] is not None]
            if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
        for xx in (0.55, -0.55):   # капакът и багажникът: надлъжните фуги отгоре
            for y0_, y1_ in (() if cfg.get('nov_kapak') else ((-L / 2 + 0.25, yb0 - 0.05),) if cfg.get('hatch') else ((-L / 2 + 0.25, yb0 - 0.05), (yR - 0.05, L / 2 - 0.12))):   # хечбекът — без капак на багажник
                pts = [h for h in (top_hit(xx, y0_ + (y1_ - y0_) * i / 30) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
        if cfg.get('hatch'):   # ЗАДНАТА ВРАТА (хечбек): горе — по покрива над задното стъкло; отстрани — до колоната C, после до стоповете; долу — над бронята
            def rear_hit(x, z):
                return bvh_n.ray_cast(Vector((x, L, z)), Vector((0, -1, 0)), 3 * L)
            grv = [N.data.vertices[i].co for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y > 0.3 for i in f.vertices]
            if grv:
                zg1 = max(v.z for v in grv); zg0 = min(v.z for v in grv); xg1 = max(abs(v.x) for v in grv)
                tlx = [min(abs(a.x), abs(b.x)) for n_, (a, b) in LP.items() if 'tail' in n_]
                xlow = cfg.get('tg_x') or (min(tlx) - 0.02 if tlx and min(tlx) > 0.3 else xg1 + 0.03)
                zTb = cfg.get('tg_dolu') or (zpR - 0.05)
                xT_ = max(abs(v.x) for v in grv if v.z > zg1 - 0.06) + 0.04; xB_ = max(abs(v.x) for v in grv if v.z < zg0 + 0.06) + 0.04
                dS_ = cfg.get('zad_staklo_dolu', 0.0); zgE = zg0 - dS_; xBE = xB_ - (0.03 if dS_ else 0.0)   # по-голямото стъкло — надолу с dS_ (наша ивица стъкло)
                def xw(z):   # половината ширина на задната врата при височина z: права линия по стъклото (без зъби), после плавно към стоповете
                    if z >= zg0: return xB_ + (xT_ - xB_) * (z - zg0) / max(0.01, zg1 - zg0)
                    if z >= zgE: return xB_ + (xBE - xB_) * (zg0 - z) / max(0.01, zg0 - zgE)
                    if z >= zgE - 0.07: return xlow + (xBE - xlow) * (z - (zgE - 0.07)) / 0.07
                    return xlow
                if dS_ and not lod:   # стъклото надолу: тъмен фон + тонирано стъкло (гладка ивица по повърхността, симетрична)
                    for off_, mat_, cell_ in ((0.003, 1, 'cherno'), (0.006, GLM, 'vetrobran')):
                        for f_ in snap_grid([Vector((-xBE + 0.04, 0, zgE)), Vector((xBE - 0.04, 0, zgE))], [Vector((-xB_ + 0.04, 0, zg0 + 0.015)), Vector((xB_ - 0.04, 0, zg0 + 0.015))], 10, 2, off_, -1, 2): quad(D, f_, mat_, cell_, (0, 1, 0))
                yTop = min(v.y for v in grv if v.z > zg1 - 0.05) - 0.04
                pts = [h for h in (top_hit(-xw(zg1 - 0.02) + 2 * xw(zg1 - 0.02) * i / 30, yTop) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])   # горе (пантите — по покрива)
                zt_top = min((h[0].z for h in pts), default=zg1)
                for sx in (1, -1):
                    zz = [zt_top - (zt_top - zTb) * i / 50 for i in range(51)]
                    pts = [h for h in (rear_hit(sx * xw(z_), z_) for z_ in zz) if h[0] is not None]
                    if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
                tv_ = cfg.get('tg_v', 0.0)   # (модерен) долният ръб — стреловидно (V) надолу към средата
                pts = [h for h in (rear_hit(-xlow + 2 * xlow * i / 30, zTb - tv_ * (1 - abs(-1 + 2 * i / 30))) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])   # долу (над бронята)
                print('ZADNA_VRATA', 'gore', round(zt_top, 3), 'dolu', round(zTb, 3), 'x', round(xlow, 3), round(xg1, 3))
        if cfg['style'] == 'mod':   # дръжките на вратите (хром, с тъмна вдлъбнатина), лайсната на багажника, капачката на резервоара
            def on_side(y0, y1, z0, z1, sx, h_, cell, mat=1):   # кутийка, прилепена отстрани: (y0..y1, z0..z1), издадена h_
                C = [side_hit(y_, z_, sx) for y_, z_ in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
                if any(c_[0] is None for c_ in C): return
                B_ = [c_[0] + c_[1] * 0.004 for c_ in C]; F_ = [c_[0] + c_[1] * (0.004 + h_) for c_ in C]; nn = sum((c_[1] for c_ in C), Vector()).normalized()
                quad(D, F_, mat, cell, tuple(nn))
                for a_, b_, w_ in ((0, 1, (0, 0, -1)), (1, 2, (0, 1, 0)), (2, 3, (0, 0, 1)), (3, 0, (0, -1, 0))): quad(D, [B_[a_], B_[b_], F_[b_], F_[a_]], mat, cell, w_)
            zH = zbelt - 0.1
            for sx in (1, -1):
                for yh in (yBs[sx] - 0.2, yE - 0.2):
                    on_side(yh - 0.09, yh + 0.09, zH - 0.022, zH + 0.022, sx, 0.0, 'cherno')   # вдлъбнатината (тъмно, плътно до боята)
                    on_side(yh - 0.07, yh + 0.07, zH - 0.011, zH + 0.011, sx, 0.011, 'hrom')   # дръжката (~70 %)
            on_side(wcR.y + 0.22, wcR.y + 0.34, zbelt - 0.17, zbelt - 0.05, -1, 0.0, 'kar_gore', 0)   # капачката на резервоара (отзад вдясно)
            cc_ = [side_hit(wcR.y + 0.28 + 0.065 * math.cos(2 * math.pi * i / 16), zbelt - 0.11 + 0.065 * math.sin(2 * math.pi * i / 16), -1) for i in range(17)]
            if all(c_[0] is not None for c_ in cc_): seam([(c_[0], c_[1]) for c_ in cc_])
            zT = zpR + cfg.get('laisna_dz', 0.15); yT = surf_y(0, zT + 0.015, False)   # лайсната на багажника над номера (хром) + бутон
            if cfg.get('hatch'): yT = max(surf_y(xx_, zz_, False) for xx_ in (-0.25, 0, 0.25) for zz_ in (zT - 0.02, zT + 0.03))   # (задната врата е наклонена) — пред най-издадената точка
            quad(D, [(-0.25, yT + 0.004, zT), (0.25, yT + 0.004, zT), (0.25, yT + 0.004, zT + 0.03), (-0.25, yT + 0.004, zT + 0.03)], 1, 'cherno', (0, 1, 0))
            quad(D, [(-0.23, yT + 0.014, zT + 0.006), (0.23, yT + 0.014, zT + 0.006), (0.23, yT + 0.014, zT + 0.024), (-0.23, yT + 0.014, zT + 0.024)], 1, 'hrom', (0, 1, 0))
            quad(D, [(-0.03, yT + 0.016, zT - 0.02), (0.03, yT + 0.016, zT - 0.02), (0.03, yT + 0.016, zT + 0.0), (-0.03, yT + 0.016, zT + 0.0)], 1, 'cherno', (0, 1, 0))
        if cfg['style'] == 'mod':   # капакът отзад (пред чистачките) и багажникът отпред (под задното стъкло) — напречни фуги между надлъжните
            gwr = [v.co.y for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y > 0.3 for v in [N.data.vertices[i] for i in f.vertices]]
            for yy in (yb0 - 0.05, (max(gwr) + 0.04) if gwr and not cfg.get('hatch') else None):
                if yy is None: continue
                pts = [h for h in (top_hit(-0.55 + 1.1 * i / 30, yy) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
    if not lod and cfg.get('hatch'):   # (хечбек, пилот 2) ребро и лайсна по страната, ребра на капака, масивна броня, мигачи в бронята, задница като при основата
        def seamc(pts, half, off, cell, mat=1, sh=None):   # ивица по повърхността: ширина 2·half, off над нея; sh — изместване (сянката под реброто)
            for (p0, n0), (p1, n1) in zip(pts, pts[1:]):
                t = (p1 - p0)
                if t.length < 1e-4: continue
                t = t.normalized(); a0 = t.cross(n0).normalized() * half; a1 = t.cross(n1).normalized() * half; d_ = sh or Vector()
                quad(D, [p0 - a0 + n0 * off + d_, p1 - a1 + n1 * off + d_, p1 + a1 + n1 * off + d_, p0 + a0 + n0 * off + d_], mat, cell, tuple(n0), [uvc(cell, 0.5, 0.5)] * 4)
        def rh(x, z): return bvh_n.ray_cast(Vector((x, L, z)), Vector((0, -1, 0)), 3 * L)
        def box_strip(hits0, hits1, dd, cell):   # лента-кутийка: долни/горни точки по повърхността → лице на dd + горна/долна стена
            for (a0, na), (a1, nb), (b0, nc), (b1, nd_) in zip(hits0, hits0[1:], hits1, hits1[1:]):
                F_ = [a0 + na * dd, a1 + nb * dd, b1 + nd_ * dd, b0 + nc * dd]; nn = (na + nb).normalized()
                quad(D, F_, 1, cell, tuple(nn)); quad(D, [a0 + na * 0.002, a1 + nb * 0.002, a1 + nb * dd, a0 + na * dd], 1, cell, (0, 0, -1)); quad(D, [b0 + nc * 0.002, b1 + nd_ * 0.002, b1 + nd_ * dd, b0 + nc * dd], 1, cell, (0, 0, 1))
        for sx in (1, -1):
            y0_, y1_ = SILL.get(sx, (yF, yR))
            if cfg.get('rebro'):   # (6а) характерната линия: изпъкнало ребро в боята + сянка под него, леко нагоре назад
                dzf, dzr = cfg['rebro']; ys_ = [y0_ - 0.15 + (y1_ - y0_ + 0.3) * i / 40 for i in range(41)]
                pts = [h for h in (side_hit(y_, zbelt + dzf + (dzr - dzf) * (y_ - y0_) / max(0.1, y1_ - y0_), sx) for y_ in ys_) if h[0] is not None]
                if len(pts) > 1: seamc([(h[0], h[1]) for h in pts], 0.007, 0.004, 'kar_gore', 0)   # (без тъмна сянка — тя даваше двойна линия)
            if cfg.get('strana_laisna'):   # (6а) черната защитна лайсна по вратите
                dz_, hh_ = cfg['strana_laisna']; ya_, yb_ = max(y0_ + 0.03, wcF.y + Rs + 0.03), min(y1_ - 0.03, wcR.y - Rs - 0.03); ys_ = [ya_ + (yb_ - ya_) * i / 30 for i in range(31)]   # между дъгите на калниците
                h0 = [side_hit(y_, zSill + dz_, sx) for y_ in ys_]; h1 = [side_hit(y_, zSill + dz_ + hh_, sx) for y_ in ys_]
                ok_ = [i for i in range(31) if h0[i][0] is not None and h1[i][0] is not None]
                if len(ok_) > 1: box_strip([(h0[i][0], h0[i][1]) for i in ok_], [(h1[i][0], h1[i][1]) for i in ok_], 0.008, 'cherno')
        for xx in cfg.get('kapak_rebra', ()):   # леки ребра на капака
            pts = [h for h in (top_hit(xx, -L / 2 + 0.3 + (yb0 - 0.12 + L / 2 - 0.3) * i / 30) for i in range(31)) if h[0] is not None]
            if len(pts) > 1: seamc([(h[0], h[1]) for h in pts], 0.006, 0.003, 'kar_gore', 0); seamc([(h[0], h[1]) for h in pts], 0.002, 0.0025, 'branik', 1, Vector((0.009 * (1 if xx > 0 else -1), 0, 0)))
        if cfg.get('branik_F'):   # масивна предна броня (тъмна) с гумени накрайници, които обвиват ъглите
            z0_, z1_, dd = cfg['branik_F']; xb = Wb / 2 - 0.06; xs_ = [-xb + 2 * xb * i / 24 for i in range(25)]
            fh = lambda x, z: bvh_n.ray_cast(Vector((x, -L, z)), Vector((0, 1, 0)), 3 * L)
            h0 = [fh(x_, z0_) for x_ in xs_]; h1 = [fh(x_, z1_) for x_ in xs_]
            ok_ = [i for i in range(25) if h0[i][0] is not None and h1[i][0] is not None and max(h0[i][0].y, h1[i][0].y) < -L / 2 + 0.3]   # само по лицето (не през калника до колелото)
            for grp_, cell_ in (([i for i in ok_ if 2 <= i <= 22], 'branik'), ([i for i in ok_ if i <= 2], 'cherno'), ([i for i in ok_ if i >= 22], 'cherno')):
                if len(grp_) > 1: box_strip([(h0[i][0], h0[i][1]) for i in grp_], [(h1[i][0], h1[i][1]) for i in grp_], dd, cell_)
            for sx in (1, -1):   # накрайниците — и по страната
                ys_ = [-L / 2 + 0.04 + 0.26 * i / 8 for i in range(9)]; a_ = [side_hit(y_, z0_, sx) for y_ in ys_]; b_ = [side_hit(y_, z1_, sx) for y_ in ys_]
                ok_ = [i for i in range(9) if a_[i][0] is not None and b_[i][0] is not None]
                if len(ok_) > 1: box_strip([(a_[i][0], a_[i][1]) for i in ok_], [(b_[i][0], b_[i][1]) for i in ok_], dd * 0.8, 'cherno')
        if cfg.get('migach_branik'):   # мигачите — в бронята (части migach_F*, играта ги пали)
            xm, zm, wm, hm = cfg['migach_branik']; dd = (cfg['branik_F'][2] if cfg.get('branik_F') else 0) + 0.004
            for sx, nm_ in ((1, 'migach_FL'), (-1, 'migach_FR')):
                yy_ = min(surf_y(sx * (xm + d_), zm + e_, True) for d_ in (-wm / 2, wm / 2) for e_ in (-hm / 2, hm / 2)) - dd
                part(nm_, lambda b_, sx=sx, yy_=yy_: quad(b_, [(sx * xm - wm / 2, yy_, zm - hm / 2), (sx * xm + wm / 2, yy_, zm - hm / 2), (sx * xm + wm / 2, yy_, zm + hm / 2), (sx * xm - wm / 2, yy_, zm + hm / 2)], 1, 'migach', (0, -1, 0)))
        if cfg.get('tg_v'):   # номерът във V-вдлъбнатина в задната врата
            zc_ = zpR; fs_ = snap_grid([Vector((-0.3, 0, zc_ - 0.01)), Vector((0, 0, zc_ - 0.07)), Vector((0.3, 0, zc_ - 0.01))], [Vector((-0.33, 0, zc_ + 0.14)), Vector((0, 0, zc_ + 0.14)), Vector((0.33, 0, zc_ + 0.14))], 6, 3, 0.005, -1, 3)   # изгладено
            for f_ in fs_: quad(D, f_, 1, 'cherno', (0, 1, 0))
        if cfg.get('lenta_R'):   # черната защитна лента през задната броня — също стреловидна
            zl_, hl2_, vl_ = cfg['lenta_R']; xb = Wb / 2 - 0.05; xs_ = [-xb + 2 * xb * i / 30 for i in range(31)]
            zz_ = [zl_ - vl_ * (1 - abs(x_) / xb) for x_ in xs_]; h0 = [rh(x_, z_) for x_, z_ in zip(xs_, zz_)]; h1 = [rh(x_, z_ + hl2_) for x_, z_ in zip(xs_, zz_)]
            ok_ = [i for i in range(31) if h0[i][0] is not None and h1[i][0] is not None]
            if len(ok_) > 1: box_strip([(h0[i][0], h0[i][1]) for i in ok_], [(h1[i][0], h1[i][1]) for i in ok_], 0.007, 'cherno')
        for sx in ((1, -1) if cfg.get('refl_R') else ()):   # отражателите долу в бронята (червени, не светят)
            xr, zr, wr2, hr = cfg['refl_R']; hs_ = [rh(sx * xr + d_, zr + e_) for d_, e_ in ((-wr2 / 2, -hr / 2), (wr2 / 2, -hr / 2), (wr2 / 2, hr / 2), (-wr2 / 2, hr / 2))]
            if all(h[0] is not None for h in hs_): quad(D, [h[0] + h[1] * 0.004 for h in hs_], 1, 'leshta_cherv', (0, 1, 0))
        if cfg.get('auspuh'):   # ауспухът — тръбичка под бронята
            xa, za, ra = cfg['auspuh']; ya = surf_y(xa, za + ra + 0.03, False) - 0.06
            for i in range(10):
                a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
                P2 = lambda a, y: (xa + ra * math.cos(a), y, za + ra * math.sin(a))
                quad(D, [P2(a0, ya), P2(a1, ya), P2(a1, ya + 0.1), P2(a0, ya + 0.1)], 1, 'kant', (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)))
            ring = [D.verts.new(Vector((xa + ra * 0.8 * math.cos(2 * math.pi * i / 10), ya + 0.098, za + ra * 0.8 * math.sin(2 * math.pi * i / 10)))) for i in range(10)]
            f_ = D.faces.new(ring)
            if f_.normal.y < 0: f_.normal_flip()
            f_.material_index = 1
            for lp in f_.loops: lp[uvD].uv = uvc('cherno', 0.5, 0.5)
        if cfg.get('zad_ton'):   # тъмен фон 3 см зад стъклото на задната врата (тонирано — салонът и рафтът не се виждат като кутии)
            for f in N.data.polygons:
                if f.material_index in (2, 5) and f.normal.y > 0.3:
                    vs_ = [N.data.vertices[i].co - f.normal * cfg['zad_ton'] for i in f.vertices]
                    if len(vs_) >= 3:
                        fv = D.faces.new([D.verts.new(v) for v in vs_]); fv.material_index = 1
                        if fv.normal.dot(f.normal) < 0: fv.normal_flip()
                        for lp in fv.loops: lp[uvD].uv = uvc('cherno', 0.5, 0.5)
        if cfg.get('nov_kapak'):   # НАШ КАПАК: гладка повърхност по силуета на основата (височинно поле отгоре, симетрично, изгладено, „обвито“ над основата), с две V-ребра от вътрешните горни ъгли на фаровете към стъклото
            KC = cfg['nov_kapak']; yf_, xb_ = KC['yf'], KC['xb']; yk_ = yb0 - 0.04; ed_ = KC['rub']   # ед: [(y, x)] — ръбът до фаровете/калниците (отпред назад)
            def xe(y):
                if y <= ed_[0][0]: return ed_[0][1]
                for (ya, xa), (yb2, xb2) in zip(ed_, ed_[1:]):
                    if y <= yb2: return xa + (xb2 - xa) * (y - ya) / max(1e-6, yb2 - ya)
                return ed_[-1][1] + (xb_ - ed_[-1][1]) * (y - ed_[-1][0]) / max(1e-6, yk_ - ed_[-1][0])
            NX, NY = 16, 20; ys_ = [yf_ + (yk_ - yf_) * j / NY for j in range(NY + 1)]
            XY = [[(xe(y_) * (2 * i / NX - 1), y_) for i in range(NX + 1)] for y_ in ys_]
            ZB = [[(lambda h: h[0].z if h[0] is not None else 0.6)(top_hit(x_, y_)) for x_, y_ in row] for row in XY]
            ZB = [[max(r_[i], r_[NX - i]) for i in range(NX + 1)] for r_ in ZB]   # симетрично (по-високата половина)
            Z = [r_[:] for r_ in ZB]
            for it in range(30):
                Z2 = [r_[:] for r_ in Z]
                for j in range(1, NY):
                    for i in range(1, NX): Z2[j][i] = (Z[j - 1][i] + Z[j + 1][i] + Z[j][i - 1] + Z[j][i + 1]) / 4
                Z = [[max(Z2[j][i], ZB[j][i] + 0.002) for i in range(NX + 1)] for j in range(NY + 1)]   # не под основата
            for (xa, ya), (xb2, yb2) in KC['rebra']:   # V-ребрата (огледални)
                for sgx in (1, -1):
                    A_ = Vector((sgx * xa, ya)); B_ = Vector((sgx * xb2, yb2)); AB = B_ - A_
                    for j in range(NY + 1):
                        for i in range(NX + 1):
                            P_ = Vector(XY[j][i]); t_ = max(0, min(1, (P_ - A_).dot(AB) / AB.length_squared)); d_ = (P_ - (A_ + AB * t_)).length
                            Z[j][i] += 0.013 * max(0.0, 1 - d_ / 0.035)
            V_ = [[Vector((XY[j][i][0], XY[j][i][1], Z[j][i] + 0.004)) for i in range(NX + 1)] for j in range(NY + 1)]
            n0_ = len(D.faces)
            for j in range(NY):
                for i in range(NX): quad(D, [V_[j][i], V_[j][i + 1], V_[j + 1][i + 1], V_[j + 1][i]], 0, 'kar_gore', (0, 0, 1), [uvc('kar_gore', 0.5, 0.5)] * 4)
            D.faces.ensure_lookup_table()
            for k_ in range(n0_, len(D.faces)): D.faces[k_].smooth = True   # гладко осветяване на капака
            bmesh.ops.remove_doubles(D, verts=list(set(v for k_ in range(n0_, len(D.faces)) for v in D.faces[k_].verts)), dist=0.0005)   # една свързана повърхност (общи нормали)
            bdr = [V_[0][i] for i in range(NX + 1)] + [V_[j][NX] for j in range(1, NY + 1)] + [V_[NY][i] for i in range(NX - 1, -1, -1)] + [V_[j][0] for j in range(NY - 1, 0, -1)]
            for p0_, p1_ in zip(bdr, bdr[1:] + bdr[:1]):   # пола надолу (дебелината на капака) — без процеп към основата
                quad(D, [p0_, p1_, p1_ - Vector((0, 0, 0.03)), p0_ - Vector((0, 0, 0.03))], 0, 'kar_gore', ((p0_ + p1_) / 2 - Vector((0, (yf_ + yk_) / 2, 0))).to_tuple(), [uvc('kar_gore', 0.5, 0.5)] * 4)
            cx_ = Vector((0, (yf_ + yk_) / 2, 0)); fg_ = []   # фугата около капака — на основата, на 6 мм навън
            for p_ in bdr + bdr[:1]:
                o_ = Vector((p_.x, p_.y - cx_.y, 0)); o_ = o_.normalized() if o_.length > 1e-6 else Vector((0, -1, 0)); h = top_hit(p_.x + o_.x * 0.008, p_.y + o_.y * 0.008)
                if h[0] is not None and h[0].z < p_.z + 0.01: fg_.append((h[0], h[1]))
            if len(fg_) > 1: seam(fg_)
        if cfg.get('spojler'):   # спойлерът над стъклото на задната врата (в боята)
            sd, sh_ = cfg['spojler']; grv2 = [N.data.vertices[i].co for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y > 0.3 for i in f.vertices]
            if grv2:
                zt2 = max(v.z for v in grv2); xs2 = max(abs(v.x) for v in grv2 if v.z > zt2 - 0.08) + 0.03; yt2 = max(v.y for v in grv2 if v.z > zt2 - 0.03)
                for sx_ in range(12):
                    xa_, xb_ = -xs2 + 2 * xs2 * sx_ / 12, -xs2 + 2 * xs2 * (sx_ + 1) / 12
                    ha_, hb_ = top_hit(xa_, yt2 - 0.02), top_hit(xb_, yt2 - 0.02)
                    za_ = (ha_[0].z if ha_[0] is not None else zt2) + 0.004; zb_ = (hb_[0].z if hb_[0] is not None else zt2) + 0.004
                    y0s, y1s = yt2 - 0.06, yt2 + sd
                    quad(D, [(xa_, y0s, za_ + sh_), (xb_, y0s, zb_ + sh_), (xb_, y1s, zb_ + sh_ * 0.5), (xa_, y1s, za_ + sh_ * 0.5)], 0, 'kar_gore', (0, 0, 1), [uvc('kar_gore', 0.5, 0.5)] * 4)
                    quad(D, [(xa_, y1s, za_ - 0.01), (xb_, y1s, zb_ - 0.01), (xb_, y1s, zb_ + sh_ * 0.5), (xa_, y1s, za_ + sh_ * 0.5)], 1, 'cherno', (0, 1, 0))
                    quad(D, [(xa_, y0s, za_), (xb_, y0s, zb_), (xb_, y1s, zb_ - 0.01), (xa_, y1s, za_ - 0.01)], 1, 'cherno', (0, 0, -1))
    hl_, wl_ = L / 2 - 0.02, W / 2 + 0.1   # меката сянка
    quad(D, [(-wl_, -hl_, 0.012), (wl_, -hl_, 0.012), (wl_, hl_, 0.012), (-wl_, hl_, 0.012)], 3, 'sjanka', (0, 0, 1))
    SAL = None
    if not lod:   # нашият прост салон — отделен обект „salon“ (в играта: без приемане на сенки — иначе е черна дупка зад страничните стъкла)
        D_keep = D; D = bmesh.new()
        gw = [v.co for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y < -0.3 for v in [N.data.vertices[i] for i in f.vertices]]   # предното стъкло → основата му
        yb0 = min(v.y for v in gw) if gw else -L / 2 + 1.2; zb0 = min(v.z for v in gw if v.y < yb0 + 0.1) if gw else 0.85; zs = 0.34
        def bx(x0, x1, y0, y1, z0, z1, cell='cherno', tilt=0.0):   # кутия; tilt — горната страна назад (облегалка)
            P_ = lambda i, j, k: (( x0, x1)[i], (y0, y1)[j] + (tilt if k else 0), (z0, z1)[k])
            for q_, w_ in (([P_(0, 0, 1), P_(1, 0, 1), P_(1, 1, 1), P_(0, 1, 1)], (0, 0, 1)), ([P_(0, 0, 0), P_(1, 0, 0), P_(1, 0, 1), P_(0, 0, 1)], (0, -1, 0)), ([P_(0, 1, 0), P_(1, 1, 0), P_(1, 1, 1), P_(0, 1, 1)], (0, 1, 0)),
                           ([P_(0, 0, 0), P_(0, 1, 0), P_(0, 1, 1), P_(0, 0, 1)], (-1, 0, 0)), ([P_(1, 0, 0), P_(1, 1, 0), P_(1, 1, 1), P_(1, 0, 1)], (1, 0, 0))): quad(D, q_, 1, cell, w_)
        gsd = [v.co for f in N.data.polygons if f.material_index in (2, 5) and abs(f.normal.x) > 0.5 for v in [N.data.vertices[i] for i in f.vertices]]
        if gsd:
            ya, yz = min(v.y for v in gsd), max(v.y for v in gsd); za, zz = min(v.z for v in gsd), max(v.z for v in gsd); xi_ = max(abs(v.x) for v in gsd) - 0.07
            yF_ = min(wc.y for wc, wr, ww in WH); yR_ = max(wc.y for wc, wr, ww in WH); ya, yz = max(ya, yF_ + 0.3), min(yz, yR_ - 0.2); zz = min(zz, za + 0.42)
            zz = za + 0.16   # корите — до малко над ръба на стъклото (по-горе ъглите им стърчат през колоните)
            gt_ = [v for v in gsd if za + 0.1 < v.z < za + 0.25] or gsd; yat, yzt = max(ya, min(v.y for v in gt_) + 0.06), min(yz, max(v.y for v in gt_) - 0.06)   # горе — по формата на прозореца (не стърчи пред колоната)
            for sx_ in (1, -1): quad(D, [(sx_ * (xi_ - 0.06), ya + 0.08, za - 0.15), (sx_ * (xi_ - 0.06), yz - 0.08, za - 0.15), (sx_ * (xi_ - 0.06), yzt, zz - 0.03), (sx_ * (xi_ - 0.06), yat, zz - 0.03)], 1, 'sedalka', (-sx_, 0, 0))   # корите на вратите (между осите, под ръба на стъклото)
        yd0 = yb0 + 0.32; bx(-Wb / 2 + 0.4, Wb / 2 - 0.4, yb0 + 0.06, yd0 + 0.28, zb0 - 0.3, zb0 - 0.07)   # таблото — от основата на предното стъкло
        yfl0, yfl1 = yd0, yb0 + 2.15; xfl = (xi_ if gsd else Wb / 2 - 0.12) - 0.12   # подът — вътре в купето (не стърчи под прага)
        bx(-xfl, xfl, yfl0, yfl1, zs - 0.16, zs - 0.1, 'salon')   # подът (тъмен)
        bx(-0.1, 0.1, yd0, yb0 + 1.6, zs - 0.1, zs + 0.06, 'salon')   # тунелът
        bx(-0.12, 0.12, yd0 + 0.1, yd0 + 0.55, zs + 0.06, zb0 - 0.3, 'salon')   # конзолата под таблото
        xw = 0.37; yw = yd0 + 0.36; zw = zb0 - 0.2   # воланът (ринг от 10 части) пред лявата седалка
        for k in range(10):
            a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10; R1, R2 = 0.19, 0.155
            Q_ = lambda rr, a: (xw + rr * math.cos(a), yw - 0.05 * math.sin(a), zw + rr * math.sin(a))
            quad(D, [Q_(R1, a0), Q_(R1, a1), Q_(R2, a1), Q_(R2, a0)], 1, 'cherno', (0, -1, 0.3))
        for xc_ in (0.37, -0.37):   # предните седалки: седалка, облегалка (наклонена), подглавник
            ys = yb0 + 0.85; bx(xc_ - 0.2, xc_ + 0.2, ys + 0.05, ys + 0.42, zs - 0.1, zs, 'salon'); bx(xc_ - 0.24, xc_ + 0.24, ys, ys + 0.46, zs, zs + 0.12, 'sedalka'); bx(xc_ - 0.24, xc_ + 0.24, ys + 0.4, ys + 0.5, zs + 0.12, zs + 0.6, 'sedalka', 0.08); bx(xc_ - 0.11, xc_ + 0.11, ys + 0.5, ys + 0.57, zs + 0.62, zs + 0.76, 'sedalka')
        ys = yb0 + 1.6; xr_ = 0.7
        if cfg.get('hatch'):   # (хечбек — късо купе) задната седалка е над задната ос → не по-широка от вътрешния ръб на задните колела (иначе стърчи в калника)
            for wc_, wr_, ww_ in WH:
                if wc_.y > 0 and ys - 0.02 < wc_.y + wr_ and ys + 0.56 > wc_.y - wr_ * 1.1: xr_ = min(xr_, (abs(wc_.x) if abs(wc_.x) > 0.05 else W / 2 - 0.13) - min(ww_, 0.24) / 2 - 0.03)
        bx(-xr_, xr_, ys - 0.02, ys + 0.44, zs - 0.1, zs, 'salon'); bx(-xr_ + 0.05, xr_ - 0.05, ys, ys + 0.42, zs, zs + 0.1, 'sedalka'); bx(-xr_ + 0.05, xr_ - 0.05, ys + 0.36, ys + 0.46, zs + 0.1, zs + 0.5, 'sedalka', 0.1)   # задната седалка
        for xc_ in (min(0.4, xr_ - 0.15), -min(0.4, xr_ - 0.15)): bx(xc_ - 0.1, xc_ + 0.1, ys + 0.47, ys + 0.53, zs + 0.52, zs + 0.64, 'sedalka')
        SAL = D; D = D_keep
    if not lod:   # ръбът на калника: лента в боята по дъгата (1,16–1,32 r) по ОРИГИНАЛНАТА страна (преди изрязването) + обратна стена навътре — чиста дъга
        for wc, wr, ww in WH:
            for sx in ((1,) if wc.x > 0.05 else (-1,) if wc.x < -0.05 else (1, -1)):
                rows = []; xs_ = []
                for i in range(37):
                    a_ = math.radians(-4 + 188 * i / 36); row = []
                    for rr_ in (1.07, 1.17, 1.28, 1.42, 1.58):
                        yy, zz = wc.y + wr * rr_ * math.cos(a_), wc.z + wr * rr_ * math.sin(a_); h = bvh.ray_cast(Vector((sx * 3, yy, zz)), Vector((-sx, 0, 0)), 6)
                        x_ = h[0].x if (h[0] is not None and abs(h[0].x) > Wb / 2 - 0.3) else None; row.append([x_, yy, zz]); xs_.append(x_)
                    rows.append(row)
                ok = [x for x in xs_ if x is not None]; xd = (sum(ok) / len(ok)) if ok else sx * (Wb / 2 - 0.02)
                hitr = [any(p_[0] is not None for p_ in row) for row in rows]; i0_ = hitr.index(True) if any(hitr) else 0; i1_ = len(rows) - 1 - hitr[::-1].index(True) if any(hitr) else -1
                rows = rows[i0_:i1_ + 1]   # краищата без купе (под прага след вдигането) — без ръб
                for row in rows:   # липсващите точки (няма купе над колелото след вдигането) — от най-близката удряща точка навън по радиуса
                    hx = [p_[0] for p_ in row]
                    for j_ in range(len(row)):
                        if hx[j_] is None:
                            cand = [hx[k] for k in range(j_ + 1, len(row)) if hx[k] is not None] or [hx[k] for k in range(j_ - 1, -1, -1) if hx[k] is not None]
                            row[j_][0] = cand[0] if cand else None
                for i_ in range(len(rows)):   # цял ред без удар — от съседния ред по дъгата
                    if rows[i_][0][0] is None:
                        nb = [rows[k] for k in sorted(range(len(rows)), key=lambda k: abs(k - i_)) if rows[k][0][0] is not None]
                        for j_ in range(len(rows[i_])): rows[i_][j_][0] = nb[0][j_][0] if nb else xd
                for row in rows:
                    for p_ in row: p_[0] = p_[0] + sx * 0.003
                    row[0][0] = row[1][0] = max(row[0][0], row[1][0]) if sx > 0 else min(row[0][0], row[1][0])   # ръбът — на една дълбочина (без зъби)
                    for j_ in range(2, len(row)): row[j_][0] = row[j_ - 1][0] + sx * max(-0.012, min(0.03, (row[j_][0] - row[j_ - 1][0]) * sx))   # без стъпала навън и без хлътване (дупки в основата)
                for r0, r1 in zip(rows, rows[1:]):
                    quad(D, [Vector(r0[0]), Vector(r1[0]), Vector(r1[1]), Vector(r0[1])], 0, 'kar_gore', (sx, 0, 0), [uvc('kar_gore', 0.5, 0.5)] * 4)   # лицето на ръба
                    for j_ in range(1, len(r0) - 1): quad(D, [Vector(r0[j_]), Vector(r1[j_]), Vector(r1[j_ + 1]), Vector(r0[j_ + 1])], 0, 'kar_gore', (sx, 0, 0), [uvc('kar_gore', 0.5, 0.5)] * 4)   # и до страната (покрива оригиналната дъга и „веждата“)   # и до страната (покрива оригиналната дъга)
                    quad(D, [Vector(r0[0]), Vector(r1[0]), Vector((r1[0][0] - sx * 0.025, r1[0][1], r1[0][2])), Vector((r0[0][0] - sx * 0.025, r0[0][1], r0[0][2]))], 0, 'kar_gore',
                         (0, wc.y - (r0[0][1] + r1[0][1]) / 2, wc.z - (r0[0][2] + r1[0][2]) / 2), [uvc('kar_gore', 0.5, 0.5)] * 4)   # обратната стена (дебелина на калника)
    if not lod:   # подкалниците: тъмна вдлъбната обвивка (половин цилиндър) над всяко колело
        for wc, wr, ww in WH:
            for sx in ((1,) if wc.x > 0.05 else (-1,) if wc.x < -0.05 else (1, -1)):
                xo_ = [abs(h[0].x) for h in (bvh.ray_cast(Vector((sx * 3, wc.y + dy_, wc.z + wr * hz_)), Vector((-sx, 0, 0)), 6) for dy_ in (-0.25, 0, 0.25) for hz_ in (1.15, 1.35, 1.55)) if h[0] is not None and abs(h[0].x) > 0.5]; xo_ = min(xo_) - 0.012 if xo_ else Wb / 2 - 0.05
                xa_, xb_ = sorted((sx * xo_, sx * (xo_ - 0.33))); R_ = wr * 1.07; n_ = 24   # вътре в дъгата (не стърчи)
                for i in range(n_):
                    a0, a1 = math.pi * i / n_, math.pi * (i + 1) / n_
                    P_ = lambda x_, a_: (x_, wc.y + R_ * math.cos(a_), wc.z + R_ * math.sin(a_))
                    quad(D, [P_(xa_, a0), P_(xb_, a0), P_(xb_, a1), P_(xa_, a1)], 1, 'cherno', (0, -math.cos((a0 + a1) / 2), -math.sin((a0 + a1) / 2)))
    md = bpy.data.meshes.new('kola_sedan_dop'); D.to_mesh(md); D.free()
    for m in mats: md.materials.append(m)
    od = bpy.data.objects.new('kola_sedan_dop', md); bpy.context.collection.objects.link(od); objs += [od] + parts
    if SAL is not None:
        ms = bpy.data.meshes.new('salon'); SAL.to_mesh(ms); SAL.free()
        for m in mats: ms.materials.append(m)
        osl = bpy.data.objects.new('salon', ms); bpy.context.collection.objects.link(osl); objs += [osl]
    # 5) колелата — НАШИТЕ (по местата и размера на основата)
    import importlib.util
    for c, r, w in WH:
        for sx in ((1,) if c.x > 0.05 else (-1,) if c.x < -0.05 else (1, -1)):
            nm_ = 'wheel_' + ('F' if c.y < 0 else 'R') + ('R' if sx > 0 else 'L')
            if bpy.data.objects.get(nm_): continue
            wd_ = min(w, 0.24) if abs(c.x) > 0.05 else min(w / 2, 0.24); xc_ = abs(c.x) if abs(c.x) > 0.05 else W / 2 - wd_ / 2 - 0.01
            if cfg['style'] == 'mod':   # гумата — 1,5 см навътре от страната над дъгата (иначе горното рамо стърчи навън като „вежда“)
                xs_ = [h[0].x for h in (bvh.ray_cast(Vector((sx * 3, c.y + dy_, c.z + r * hz_)), Vector((-sx, 0, 0)), 6) for dy_ in (-0.2, -0.1, 0, 0.1, 0.2) for hz_ in cfg.get('koleso_hz', (1.0, 1.1, 1.2))) if h[0] is not None and abs(h[0].x) > 0.5]
                if xs_: xc_ = min(abs(v) for v in xs_) - 0.006 - wd_ / 2   # лицето на гумата почти наравно с калника (6 мм навътре)
                if cfg.get('koleso_kalnik'):   # (модерен хечбек) гумата навън: външната ѝ страна ~1,5 см под ръба на калника (по най-външната точка над дъгата)
                    xk_ = [abs(h[0].x) for h in (bvh.ray_cast(Vector((sx * 3, c.y + dy_, c.z + r * hz_)), Vector((-sx, 0, 0)), 6) for dy_ in (-0.15, 0, 0.15) for hz_ in (1.15, 1.3, 1.45)) if h[0] is not None and abs(h[0].x) > 0.5]
                    if xk_: xc_ = max(xk_) - cfg['koleso_kalnik'] - wd_ / 2
                print('KOLELO', nm_, 'x', round(xc_ + wd_ / 2, 3), 'r', round(r, 3))
            objs.append(wheel(nm_, sx * xc_, -c.y, r, wd_, cfg['rim'], mats, 6 if lod else 16, cfg.get('dzhanta_navan', 0.0)))   # общ обект за двете колела → по ширината на купето
    dg = bpy.context.evaluated_depsgraph_get(); TT = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
    tris = sum(TT(o) for o in objs)
    for o in list(bpy.data.objects):
        if o.name == 'kola_sedan' and o is not N: o.name = 'old_kola'
    N.name = 'kola_sedan'; N.data.name = 'kola_sedan'; assert N.name == 'kola_sedan'
    dz = cfg.get('lift', 0.0)
    if dz:   # купето по-високо спрямо колелата (процеп над гумата); колелата и сенките остават на земята
        for o in objs:
            if o.name.startswith('wheel_'): continue
            for v in o.data.vertices: v.co.z += dz
        for f in od.data.polygons:
            if f.material_index == 3:
                for i in f.vertices: od.data.vertices[i].co.z -= dz
    for o in bpy.context.scene.objects: o.select_set(o in objs)
    fn = os.path.join(OUT, f'np_pre_{key}_{color}' + ('_lod1' if lod else '') + '.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE', export_extras=True)
    return tris

def wheel(name, x, z, r, wd, rim, mats, n=20, ro=0.0):   # ro — джантата навън (не вдлъбната), м   # колелото: тъмносива гума със заоблено рамо, сребриста джанта ~41 см, 5 двойни спици, тъмна главина, спирачен диск (координати: x — средата на гумата, z — по дължината)
    b = bmesh.new(); uvl = b.loops.layers.uv.verify(); so = 1 if x > 0 else -1; R1 = 0.64 * r   # джантата — 64 % (16" при 205/55 R16)
    X = lambda d: x + so * d   # d — навън от средата на гумата
    P = lambda d, rr, a: Vector((X(d), -(z + rr * math.sin(a)), r + rr * math.cos(a)))
    def F(vs, mat, cell, U=None, want=None):   # посоката: навън от оста (протектор) или към външната страна (джанта)
        U = U or [uvc(cell, 0.5, 0.5)] * 4
        n_ = (vs[1] - vs[0]).cross(vs[2] - vs[0]); c = sum(vs, Vector()) / len(vs)
        w = want if want is not None else Vector((so * 0.6, c.y - (-z), c.z - r))
        if n_.dot(w) < 0: vs = vs[::-1]; U = U[::-1]
        f_ = b.faces.new([b.verts.new(v) for v in vs]); f_.material_index = mat
        for lp, u in zip(f_.loops, U): lp[uvl].uv = u
    h_ = wd / 2
    prof = [(-h_, R1 * 1.02, 'salon'), (-h_, r * 0.9, 'salon'), (-h_ + 0.022, r * 0.985, 'branik'), (-h_ + 0.05, r, 'branik'), (h_ - 0.05, r, 'branik'), (h_ - 0.022, r * 0.985, 'salon'), (h_, r * 0.9, 'salon'), (h_, R1 * 1.02, None)]   # рамо — протектор — рамо — борд
    OUT = Vector((so, 0, 0))
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for (d0, r0, cl_), (d1, r1, _) in zip(prof, prof[1:]):
            F([P(d0, r0, a0), P(d1, r1, a0), P(d1, r1, a1), P(d0, r0, a1)], 1, cl_ or 'salon', want=(OUT if abs(d0 - d1) < 1e-6 and d0 > 0 else None))
        F([P(h_, R1 * 1.02, a0), P(h_, R1 * 1.02, a1), P(h_ - 0.012, R1 * 0.93, a1), P(h_ - 0.012, R1 * 0.93, a0)], 1, 'kant', want=OUT)   # ръбът на джантата (светъл метал)
        F([P(h_ - 0.012, R1 * 0.93, a0), P(h_ - 0.012, R1 * 0.93, a1), P(h_ - 0.07, R1 * 0.93, a1), P(h_ - 0.07, R1 * 0.93, a0)], 1, 'disk_s', want=Vector((0, -math.sin((a0 + a1) / 2), -math.cos((a0 + a1) / 2))))   # барабанът (вътре)
        F([P(h_ - 0.07, R1 * 0.93, a0), P(h_ - 0.07, R1 * 0.93, a1), P(h_ - 0.07, R1 * 0.2, a1), P(h_ - 0.07, R1 * 0.2, a0)], 1, 'disk_s', want=OUT)   # спирачният диск между спиците
    def spoke(a, r0, r1, wi, wo, d0=0.03, d1=0.014):   # спица (светъл алуминий) с ребра към диска
        q = [P(h_ - d0, R1 * r0, a - wi), P(h_ - d0, R1 * r0, a + wi), P(h_ - d1, R1 * r1, a + wo), P(h_ - d1, R1 * r1, a - wo)]
        F(q, 1, 'kant', want=OUT)
        for (pa, pb) in ((q[0], q[3]), (q[1], q[2])):
            F([pa, pb, pb - OUT * 0.045, pa - OUT * 0.045], 1, 'dzh_metal', want=(pb - pa).cross(OUT) * (1 if pa is q[0] else -1))
    def flat(rr0, rr1, d, cell, a0=0.0, a1=2 * math.pi, m=24):   # плосък пръстен/диск (лице навън)
        for k in range(m):
            b0, b1 = a0 + (a1 - a0) * k / m, a0 + (a1 - a0) * (k + 1) / m
            F([P(h_ - d, R1 * rr1, b0), P(h_ - d, R1 * rr1, b1), P(h_ - d, R1 * rr0, b1), P(h_ - d, R1 * rr0, b0)], 1, cell, want=OUT)
    def dot(rc, a, rr, d, cell, m=8):   # кръгче (отвор) върху диска
        cy_, cz_ = rc * math.sin(a), rc * math.cos(a)
        ring = [Vector((X(h_ - d), -(z + R1 * (cy_ + rr * math.sin(2 * math.pi * i / m))), r + R1 * (cz_ + rr * math.cos(2 * math.pi * i / m)))) for i in range(m)]
        n_ = (ring[1] - ring[0]).cross(ring[2] - ring[0]); vs = ring if n_.x * so > 0 else ring[::-1]; f_ = b.faces.new([b.verts.new(v) for v in vs]); f_.material_index = 1
        for lp in f_.loops: lp[uvl].uv = uvc(cell, 0.5, 0.5)
    if rim == 'mnogo':   # 10 тънки спици
        for k in range(10): spoke(2 * math.pi * k / 10, 0.3, 0.94, 0.06, 0.03)
    elif rim == 'Y':   # 5 Y-спици: ствол + две разклонения
        for k in range(5):
            a = 2 * math.pi * k / 5; spoke(a, 0.3, 0.6, 0.09, 0.07)
            for off in (-0.14, 0.14): spoke(a + off, 0.6, 0.94, 0.05, 0.04, 0.02, 0.014)
    elif rim == 'disk':   # аеро диск с 6 отвора
        flat(0.3, 0.93, 0.018, 'kant', m=20)
        for k in range(6): dot(0.62, 2 * math.pi * k / 6 + 0.26, 0.15, 0.016, 'tablo')
    elif rim == 'kapak':   # тас: сив диск, светъл пръстен, 8 тъмни прореза
        flat(0.3, 0.93, 0.02, 'dzh_metal', m=20); flat(0.78, 0.9, 0.018, 'kant', m=20)
        for k in range(8):
            a = 2 * math.pi * k / 8
            F([P(h_ - 0.016, R1 * 0.45, a - 0.07), P(h_ - 0.016, R1 * 0.45, a + 0.07), P(h_ - 0.016, R1 * 0.72, a + 0.09), P(h_ - 0.016, R1 * 0.72, a - 0.09)], 1, 'tablo', want=OUT)
    else:   # 5 двойни спици (образецът)
        for k in range(5):
            for off in (-0.16, 0.16): spoke(2 * math.pi * k / 5 + off, 0.3, 0.94, 0.085, 0.045)
    hub = [P(h_ - 0.028, R1 * 0.3, 2 * math.pi * k / 10) for k in range(10)]   # главината (метал) и тъмен център
    cap = [P(h_ - 0.02, R1 * 0.13, 2 * math.pi * k / 8) for k in range(8)]
    for ring, cell in ((hub, 'kant'), (cap, 'tablo')):
        n_ = (ring[1] - ring[0]).cross(ring[2] - ring[0]); vs = ring if n_.x * so > 0 else ring[::-1]; f_ = b.faces.new([b.verts.new(v) for v in vs]); f_.material_index = 1
        for lp in f_.loops: lp[uvl].uv = uvc(cell, 0.5, 0.5)
    if ro:   # джантата (всичко вътре от ръба ѝ) — навън с ro
        for v in b.verts:
            if math.hypot(v.co.y + z, v.co.z - r) < R1 * 0.95: v.co.x += so * ro
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

info = {}
for key in argv[2].split(','):
    for color in (argv[3].split(',') if len(argv) > 3 else ('bql', 'sin') if key == 'sedan80' else ('bql',)):   # сравнението — бяла; argv[3] — варианти (v1..v5)
        info[f'{key}_{color}'] = dict(lod0=build(key, color), lod1=build(key, color, True), osnova=OSNOVI[key]['osnova'])
json.dump(info, open(os.path.join(OUT, 'pre.json'), 'w'), ensure_ascii=False, indent=0); print('OK', info)
