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
    cfg = OSNOVI[key]; VAR = VARIANTS.get(color)
    if VAR: cfg = dict(cfg, **{k_: v_ for k_, v_ in VAR.items() if k_ in ('rim',)}); cfg['var'] = VAR
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, cfg['f']))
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
    bmesh.ops.delete(bm0, geom=[v for v in bm0.verts if not v.link_faces], context='VERTS'); bm0.to_mesh(N.data); bm0.free()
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
        bk = [f for f in bm.faces if KL is not None and f[KL] == 1 and f.calc_center_median().z > zw0 - 0.02 and abs(f.calc_center_median().x) < Wb / 2 - 0.16]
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
    uv = bm.loops.layers.uv.verify(); gcell = 'staklo_t' if cfg['style'] == 'mod' else 'staklo'
    for f in bm.faces:
        c = f.calc_center_median(); cl = f[KL] if KL is not None else 0   # класът — от материала на основата (границите остават точно по оригинала)
        if cl == 1 and cfg.get('dark_up_paint') and f.normal.z > 0.55 and c.z > 0.55: cl = 0   # Corolla: капакът/покривът/багажникът са в „черния“ материал на основата → боя
        if cl == 0 and cfg['bumpers'] and c.z < 0.3 * H and abs(c.y) > L / 2 - 0.2: cl = 1   # 80-те: отделни тъмни брони
        if cl == 1 and cfg['style'] == 'mod' and abs(c.x) > Wb / 2 - 0.35 and any(math.hypot(c.y - wc.y, c.z - wc.z) < wr * 1.7 for wc, wr, ww in WH): cl = 0   # модерният: облицовката около колелата — в боята (без „вежди“)
        if VAR and VAR.get('krav2') and cl == 0 and f.normal.z > 0.5 and c.z > H - 0.22: cl = 3   # двуцветен: черен покрив
        if cl == 3: f.material_index = 1; cell = 'cherno'
        elif cl == 2: f.material_index = 5 if cfg['style'] == 'mod' else 2; cell = 'staklo_g'
        elif cl == 1: f.material_index = 1; cell = 'branik' if cfg['style'] == '80' else 'cherno'
        else: f.material_index = 0; cell = 'kar_gore'
        for lp in f.loops: lp[uv].uv = uvc('vetrobran', 0.5, 0.45) if cell == 'staklo_g' else uvc(cell, 0.5, 0.5) if cell != 'kar_gore' else uvc(cell, 0.3 + 0.3 * ((lp.vert.co.y / L) % 1), 0.45)   # стъклото: по-светло горе
        f.smooth = True
    bm.to_mesh(me); bm.free(); N.name = 'kola_sedan'
    for ca in list(me.color_attributes): me.color_attributes.remove(ca)   # цветовете по върховете на основата (сивото) — махнати
    try: me.set_sharp_from_angle(angle=math.radians(40 if cfg['style'] == '80' else 60))
    except Exception: pass
    bmS = bmesh.new(); bmS.from_mesh(me)   # границите боя/стъкло/тъмно — остри (иначе сенките се размиват през тях)
    for e_ in bmS.edges:
        if len(e_.link_faces) == 2 and e_.link_faces[0].material_index != e_.link_faces[1].material_index: e_.smooth = False
    bmS.to_mesh(me); bmS.free()
    wn = N.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 50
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
        elif kind == 'proektor': disc(inner + (outer - inner) * 0.35, zm, dz * 0.34, 'kant'); disc(inner + (outer - inner) * 0.35, zm, dz * 0.22, 'cherno'); disc(inner + (outer - inner) * 0.35, zm, dz * 0.1, 'leshta')
        elif kind == 'L': strip(inner + sg * 0.0 + (outer - inner) * 0.1, z1 - dz * 0.15, inner + (outer - inner) * 0.1, z0 + dz * 0.2, dx * 0.07, lc); strip(inner + (outer - inner) * 0.1, z0 + dz * 0.2, outer - (outer - inner) * 0.1, z0 + dz * 0.2, dz * 0.12, lc)
        elif kind == 'bar': strip(inner, zm + dz * 0.15, outer, zm + dz * 0.15, dz * 0.12, 'stop5_s')
        elif kind == 'krag':
            for fr in (0.3, 0.7): disc(inner + (outer - inner) * fr, zm, min(dz, dx * 0.4) * 0.3, 'stop5_s')
        elif kind == 'linii':
            for fz in (0.3, 0.5, 0.7): strip(inner, z0 + dz * fz, outer, z0 + dz * fz, dz * 0.06, 'stop5_s')
    if not lod:
        for pn, cell, fs in RP:
            if pn: part(pn, lambda b_, fs=fs, cell=cell, pn=pn: (shape(b_, fs, cell, 1, 0.002), lamp_x(b_, fs, pn), shape(b_, fs, 'leshta_cherv' if 'tail' in pn else 'leshta', 2, 0.01)))   # рефлекторът + лещата (стъкло, 8 мм пред него)
            else: shape(D, fs, cell)
            if pn and pn.startswith('lamp_head') and not any(q[0] and q[0].startswith('migach') for q in RP):   # мигачът — външната третина на фара (играта я пали)
                part('migach_F' + pn[-1], lambda b_, fs=fs: shape(b_, fs, 'migach', 1, 0.004, lambda c_, x0, x1: (c_.x > x0 + (x1 - x0) * 0.67) if x1 > 0 else (c_.x < x0 + (x1 - x0) * 0.33)))
        hl = [v for n_, v in LP.items() if 'head' in n_]
        if hl and cfg.get('grille_quad'):   # решетката — между фаровете (НАША клетка, без емблема)
            xg = min(min(abs(a.x), abs(b.x)) for a, b in hl) - 0.02; z0 = min(a.z for a, b in hl); z1 = max(b.z for a, b in hl); yg = surf_y(0, (z0 + z1) / 2, True) - 0.008
            quad(D, [(-xg, yg, z0), (xg, yg, z0), (xg, yg, z1), (-xg, yg, z1)], 1, 'resh_hatch' if cfg['style'] == '80' else 'resh_suv', (0, -1, 0))
        zp = 0.22 if cfg['style'] == '80' else 0.3   # номерата — отделни части (играта слага различни)
        zpR = zp + cfg.get('nomer_R_up', 0.0)   # задният номер — по-високо (на капака на багажника, между стоповете)
        for nm_, front in (('nomer_F', True), ('nomer_R', False)):
            z_ = zp if front else zpR; y = surf_y(0, z_ + 0.055, front) + (-0.012 if front else 0.012)
            U = [(0, 0), (1, 0), (1, 1), (0, 1)] if front else [(1, 0), (0, 0), (0, 1), (1, 1)]
            part(nm_, lambda b_, y=y, front=front, U=U, z_=z_: quad(b_, [(-0.26, y, z_), (0.26, y, z_), (0.26, y, z_ + 0.11), (-0.26, y, z_ + 0.11)], 4, None, (0, -1 if front else 1, 0), U))
    if not lod:
        for front in (True, False):   # гнездото на номера — тъмна вдлъбнатина зад табелата
            z_ = zp if front else zpR; y = surf_y(0, z_ + 0.055, front) + (-0.004 if front else 0.004)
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
            zE = zpR + 0.23; emb(0, surf_y(0, zE, False) + 0.006, zE, False, 0.03)   # отзад — над лайсната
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
        yBs = {}
        for sx in (1, -1):   # вратите: предната по дъгата на предния калник, колоната B (по черната греда), задната по дъгата на задния калник, прагът
            ends = {}
            gA = [v.y for v in gs if v.x * sx > 0 and v.z < zbelt + 0.06]; yA = (min(gA) + 0.02) if gA else wcF.y + 0.6   # основата на A-колоната (предният долен ъгъл на страничното стъкло)
            ends = {}   # предната врата — огледално на задната: горе вертикално (от рамката на стъклото), после по дъгата на предния калник до прага
            for wc_, yE_, back in ((wcR, yE, True), (wcF, min(yA, wcF.y + Rs * 0.9), False)):
                zI = wc_.z + math.sqrt(max(0.0, Rs * Rs - (yE_ - wc_.y) ** 2)); a0_ = math.atan2(zI - wc_.z, yE_ - wc_.y)
                as_ = math.asin(max(-1.0, min(1.0, (zSill - wc_.z) / Rs))); a1_ = (math.pi - as_) if back else as_
                yzs = [(yE_, zbelt + 0.012 - (zbelt + 0.012 - zI) * i / 40) for i in range(41)] + [(wc_.y + Rs * math.cos(a0_ + (a1_ - a0_) * i / 40), wc_.z + Rs * math.sin(a0_ + (a1_ - a0_) * i / 40)) for i in range(1, 41)]   # гъсто — иначе ивицата потъва под ръба на рамото
                pts = [h for h in (side_hit(y_, z_, sx) for y_, z_ in yzs) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
                ends[back] = wc_.y + Rs * math.cos(a1_)
            ySill1 = ends[True]; ySill0 = ends[False]
            yBs[sx] = yB_ = (ySill0 + cfg['b_frac'] * (ySill1 - ySill0)) if cfg.get('b_frac') else b_y(sx)   # колоната B: по пропорцията на вратите (по прага)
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
                gf = [f for f in fs_ if f.material_index == 5 and abs(f.normal.x) > 0.5]
                if len(gf) == 1 and (len(fs_) == 1 or any(f.material_index != 5 for f in fs_)):
                    f = gf[0]; nn = f.normal; p0, p1 = me_.vertices[ek[0]].co.copy(), me_.vertices[ek[1]].co.copy()
                    t = (p1 - p0)
                    if t.length < 1e-4: continue
                    a = t.normalized().cross(nn).normalized() * 0.012
                    quad(D, [p0 - a + nn * 0.003, p1 - a + nn * 0.003, p1 + a + nn * 0.003, p0 + a + nn * 0.003], 1, 'cherno', tuple(nn))
            for sx in (1, -1):   # колоната B: черна лакирана ивица 9 см — в процепа между предното и задното странично стъкло (или по фугата на вратите)
                yBc = yBs[sx]   # там, където е фугата B
                ztop = max((v.z for v in gs if v.x * sx > 0 and abs(v.y - yBc) < 0.2), default=zbelt + 0.4)
                for k in range(6):
                    z0_, z1_ = zbelt + (ztop - zbelt) * k / 6, zbelt + (ztop - zbelt) * (k + 1) / 6; row = []
                    for zz_ in (z0_, z1_):
                        for dy_ in (-0.045, 0.045):
                            h = side_hit(yBc + dy_, zz_, sx); row.append((h[0] + h[1] * 0.005) if h[0] is not None else None)
                    if None not in row: quad(D, [row[0], row[1], row[3], row[2]], 1, 'cherno', (sx, 0, 0))
        gwf = [v.co.y for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y < -0.3 for v in [N.data.vertices[i] for i in f.vertices]]; yb0 = min(gwf) if gwf else -L / 2 + 1.2
        for xx in (0.55, -0.55):   # капакът и багажникът: надлъжните фуги отгоре
            for y0_, y1_ in ((-L / 2 + 0.25, yb0 - 0.05), (yR - 0.05, L / 2 - 0.12)):
                pts = [h for h in (top_hit(xx, y0_ + (y1_ - y0_) * i / 30) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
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
            zT = zpR + 0.15; yT = surf_y(0, zT + 0.015, False)   # лайсната на багажника над номера (хром) + бутон
            quad(D, [(-0.25, yT + 0.004, zT), (0.25, yT + 0.004, zT), (0.25, yT + 0.004, zT + 0.03), (-0.25, yT + 0.004, zT + 0.03)], 1, 'cherno', (0, 1, 0))
            quad(D, [(-0.23, yT + 0.014, zT + 0.006), (0.23, yT + 0.014, zT + 0.006), (0.23, yT + 0.014, zT + 0.024), (-0.23, yT + 0.014, zT + 0.024)], 1, 'hrom', (0, 1, 0))
            quad(D, [(-0.03, yT + 0.016, zT - 0.02), (0.03, yT + 0.016, zT - 0.02), (0.03, yT + 0.016, zT + 0.0), (-0.03, yT + 0.016, zT + 0.0)], 1, 'cherno', (0, 1, 0))
        if cfg['style'] == 'mod':   # капакът отзад (пред чистачките) и багажникът отпред (под задното стъкло) — напречни фуги между надлъжните
            gwr = [v.co.y for f in N.data.polygons if f.material_index in (2, 5) and f.normal.y > 0.3 for v in [N.data.vertices[i] for i in f.vertices]]
            for yy in (yb0 - 0.05, (max(gwr) + 0.04) if gwr else None):
                if yy is None: continue
                pts = [h for h in (top_hit(-0.55 + 1.1 * i / 30, yy) for i in range(31)) if h[0] is not None]
                if len(pts) > 1: seam([(h[0], h[1]) for h in pts])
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
        ys = yb0 + 1.6; bx(-0.7, 0.7, ys - 0.02, ys + 0.44, zs - 0.1, zs, 'salon'); bx(-0.65, 0.65, ys, ys + 0.42, zs, zs + 0.1, 'sedalka'); bx(-0.65, 0.65, ys + 0.36, ys + 0.46, zs + 0.1, zs + 0.5, 'sedalka', 0.1)   # задната седалка
        for xc_ in (0.4, -0.4): bx(xc_ - 0.1, xc_ + 0.1, ys + 0.47, ys + 0.53, zs + 0.52, zs + 0.64, 'sedalka')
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
                xs_ = [h[0].x for h in (bvh.ray_cast(Vector((sx * 3, c.y + dy_, c.z + r * hz_)), Vector((-sx, 0, 0)), 6) for dy_ in (-0.2, -0.1, 0, 0.1, 0.2) for hz_ in (1.0, 1.1, 1.2)) if h[0] is not None and abs(h[0].x) > 0.5]
                if xs_: xc_ = min(abs(v) for v in xs_) - 0.006 - wd_ / 2   # лицето на гумата почти наравно с калника (6 мм навътре)
            objs.append(wheel(nm_, sx * xc_, -c.y, r, wd_, cfg['rim'], mats, 6 if lod else 16))   # общ обект за двете колела → по ширината на купето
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

def wheel(name, x, z, r, wd, rim, mats, n=20):   # колелото: тъмносива гума със заоблено рамо, сребриста джанта ~41 см, 5 двойни спици, тъмна главина, спирачен диск (координати: x — средата на гумата, z — по дължината)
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
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

info = {}
for key in argv[2].split(','):
    for color in (argv[3].split(',') if len(argv) > 3 else ('bql', 'sin') if key == 'sedan80' else ('bql',)):   # сравнението — бяла; argv[3] — варианти (v1..v5)
        info[f'{key}_{color}'] = dict(lod0=build(key, color), lod1=build(key, color, True), osnova=OSNOVI[key]['osnova'])
json.dump(info, open(os.path.join(OUT, 'pre.json'), 'w'), ensure_ascii=False, indent=0); print('OK', info)
