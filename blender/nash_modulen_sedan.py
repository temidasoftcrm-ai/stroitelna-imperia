# (В) TEMIDA Modular Vehicle System — пилот СЕДАН (2.12.2026), по blender/shemi_chatgpt_0212/paket/CLAUDE_BLENDER_PROMPT.md:
# параметри от vehicle_parameters.json, силует от sedan.png (концептуален, без марки); оригинални сечения.
# Master (рамка на заданието: X напред, Y наляво, Z нагоре, начало — земята по средата между осите): колекции 01_Chassis … 05_Panels_Trim + Sockets,
# отделни обекти (Body_Shell, Door_FL…, Glass_*, Hood, Trunk, Fender_*, QuarterPanel_*, Bumper_*, Headlight_*, Wiper_*, Mirror_*…), пивоти по пантите,
# изглаждане като модификатор (master ~15–20k △). Игрова версия (по нашия 3D_STANDART / STANDART_KOLI.md): без модификатора, наш атлас и имена, LOD0 + LOD1.
#   blender -b --python nash_modulen_sedan.py -- <atlas.json> <изходна папка>
import bpy, bmesh, sys, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True); SZ = A['size']; SZY = A.get('sy', SZ); RR = A['rects']
def uvc(c, u, v):
    if c == 'UNIT': return (u, v)
    x, y, w, h = RR[c]; return ((x + w * u) / SZ, 1 - (y + h * (1 - v)) / SZY)
P = dict(L=4.65, W=1.82, H=1.45, WB=2.75, R=0.32, T=1.56, FO=0.9, RO=1.0)
AXF, AXR = P['WB'] / 2, -P['WB'] / 2; R = P['R']; HW = P['W'] / 2

# --- силуетът (от sedan.png, панел 02: 85 px/м, земята на 366 px, средата между осите на 724 px) → станции (x, полуширина, дъно, талия, горе, купе?)
ST0 = [(2.33, .83, .33, .70, .72, 0), (2.20, .89, .30, .80, .84, 0), (1.95, .91, .28, .88, .91, 0), (1.25, .91, .28, .96, .99, 0),
       (0.60, .91, .28, .98, 1.42, 1), (0.15, .91, .28, .98, 1.45, 1), (-0.24, .91, .28, .98, 1.44, 1), (-0.55, .91, .28, .98, 1.36, 1),
       (-1.16, .91, .28, .92, .94, 0), (-2.00, .90, .29, .90, .92, 0), (-2.28, .86, .31, .84, .86, 0), (-2.34, .80, .34, .76, .78, 0)]
def stations():   # гъсто по x (линейно между опорните; купето — не се смесва)
    out = []
    S = sorted(ST0, key=lambda s: s[0])
    for a, b in zip(S, S[1:]):
        n = max(1, int((b[0] - a[0]) / 0.22)) if a[5] == b[5] else 1
        for i in range(n): t = i / n; out.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(5)) + (a[5] if t < 1 else b[5],))
    out.append(S[-1]); return out
def ring(s):   # сечението (дясната половина, y ≥ 0): от долу в средата до горе в средата
    x, hw, y0, bl, tp, cab = s
    lo = [(0, y0), (hw * 0.86, y0), (hw * 0.98, y0 + 0.08), (hw, (y0 + bl) / 2), (hw * 0.99, bl)]
    if cab: up = [(hw * 0.95, bl + 0.04), (hw * 0.82, tp - 0.06), (hw * 0.6, tp - 0.012), (0, tp + 0.012)]
    else: up = [(hw * 0.97, bl + 0.012), (hw * 0.8, tp - 0.01), (hw * 0.45, tp), (0, tp + 0.004)]
    return lo + up

# --- детайли: какво е всяка стена (част + материал)
FRONT_DOOR, REAR_DOOR = (0.06, 1.20), (-1.05, 0.0)
def part_of(c, n, k, cabA, cabB):
    side = 'L' if c.y > 0 else 'R'
    if c.x > 2.05 and c.z < 0.74 or c.x < -2.17 and c.z < 0.8: return ('Bumper_F' if c.x > 0 else 'Bumper_R', 'paint')
    if k >= 5 and (cabA or cabB):
        if cabA and cabB:
            if k == 5:
                if -0.03 < c.x < 0.09 or c.x < -0.62: return ('Body_Shell', 'paint')   # колоните B и C
                if FRONT_DOOR[0] < c.x < FRONT_DOOR[1]: return ('Glass_F' + side, 'glass')
                if REAR_DOOR[0] < c.x < REAR_DOOR[1]: return ('Glass_R' + side, 'glass')
                return ('Body_Shell', 'paint')
            return ('Body_Shell', 'paint')   # покривът
        if k == 5: return ('Body_Shell', 'paint')   # колоната A / C (страничното парче в прехода)
        return ('Glass_Windshield' if c.x > 0 else 'Glass_Rear', 'glass')
    if k >= 5:   # капаците (горе, не купе)
        if c.x > 1.2: return ('Hood', 'paint')
        if c.x < -1.1: return ('Trunk', 'paint')
        return ('Body_Shell', 'paint')
    if 1 <= k <= 4:   # страната
        if FRONT_DOOR[0] < c.x < FRONT_DOOR[1] and c.z > 0.3: return ('Door_F' + side, 'paint')
        if REAR_DOOR[0] < c.x < REAR_DOOR[1] and c.z > 0.3: return ('Door_R' + side, 'paint')
        if c.x >= FRONT_DOOR[1]: return ('Fender_F' + side, 'paint')
        if c.x <= REAR_DOOR[0]: return ('QuarterPanel_R' + side, 'paint')
    return ('Body_Shell', 'paint')

def mk_obj(name, coll, mats):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    for m in mats: me.materials.append(m)
    return o

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
    def mat(n, col, rough=0.5, metal=0.0, alpha=1.0, emit=None):
        m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
        if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.5
        m.diffuse_color = (*col, alpha); return m
    M = dict(paint=mat('Paint_Body', (0.92, 0.92, 0.9), 0.3, 0.1), glass=mat('Glass', (0.08, 0.1, 0.12), 0.05, 0, 0.55), rubber=mat('Rubber', (0.04, 0.04, 0.04), 0.9),
             rim=mat('Rim_Metal', (0.7, 0.72, 0.75), 0.3, 0.8), dark=mat('Trim_Dark', (0.05, 0.05, 0.06), 0.6), head=mat('Lens_Head', (0.95, 0.95, 0.9), 0.1, 0, 1, (1, 1, 0.9)),
             tail=mat('Lens_Tail', (0.7, 0.05, 0.04), 0.2, 0, 1, (1, 0.1, 0.05)), ind=mat('Lens_Indicator', (0.95, 0.5, 0.05), 0.2, 0, 1, (1, 0.6, 0.1)), plate=mat('Plate', (0.95, 0.95, 0.93), 0.6))
    root = bpy.data.objects.new('Vehicle_Root', None); scn.collection.objects.link(root)
    C = {}
    for cn in ('01_Chassis', '02_Body', '03_Doors_Glass', '04_Lights_Wipers', '05_Panels_Trim', 'Sockets'):
        c = bpy.data.collections.new(cn); scn.collection.children.link(c); C[cn] = c
    COLL = {'Body_Shell': '02_Body', 'Bumper_F': '02_Body', 'Bumper_R': '02_Body', 'Hood': '05_Panels_Trim', 'Trunk': '05_Panels_Trim'}
    for s_ in ('L', 'R'):
        for k_ in ('Door_F', 'Door_R', 'Glass_F', 'Glass_R'): COLL[k_ + s_] = '03_Doors_Glass'
        COLL['Fender_F' + s_] = '05_Panels_Trim'; COLL['QuarterPanel_R' + s_] = '05_Panels_Trim'
    COLL['Glass_Windshield'] = COLL['Glass_Rear'] = '03_Doors_Glass'
    # --- купето: обвивка от сеченията, разделена на части
    S = stations(); RG = [ring(s) for s in S]; PN = []; SH = bmesh.new(); PID = SH.faces.layers.int.new('pid'); EX = {}
    def add(pn, mk, pts, extra=None):   # обвивката — една мрежа (номер на частта в слоя pid); салонът/подкалниците — отделни (extra)
        if extra:
            b = EX.setdefault(extra, bmesh.new()); vs = [b.verts.new(p) for p in pts]
            try: b.faces.new(vs).material_index = 1
            except ValueError: pass
            return
        if pn not in PN: PN.append(pn)
        vs = [SH.verts.new(p) for p in pts]
        try: f = SH.faces.new(vs); f.material_index = 0 if mk == 'paint' else 1; f[PID] = PN.index(pn)
        except ValueError: pass
    for (sa, ra), (sb, rb) in zip(zip(S, RG), zip(S[1:], RG[1:])):
        for k in range(len(ra) - 1):
            for sy in (1, -1):
                q = [Vector((sa[0], sy * ra[k][0], ra[k][1])), Vector((sb[0], sy * rb[k][0], rb[k][1])), Vector((sb[0], sy * rb[k + 1][0], rb[k + 1][1])), Vector((sa[0], sy * ra[k + 1][0], ra[k + 1][1]))]
                if sy < 0: q = q[::-1]
                c = sum(q, Vector()) / 4; n = (q[1] - q[0]).cross(q[2] - q[0])
                if abs(c.y) > 0.55 and any(math.hypot(c.x - ax, c.z - R) < R * 1.12 for ax in (AXF, AXR)) and c.z < R * 2.2: continue   # отворите на колелата
                pn, mk = part_of(c, n, k, sa[5], sb[5]); add(pn, mk, q)
    for s_, r_, sg in ((S[-1], RG[-1], 1), (S[0], RG[0], -1)):   # предница/задница (капачета) → брони
        pts = [Vector((s_[0], -p[0], p[1])) for p in reversed(r_)] + [Vector((s_[0], p[0], p[1])) for p in r_[1:]]
        add('Bumper_F' if sg > 0 else 'Bumper_R', 'paint', pts if sg > 0 else pts[::-1])
    for ax in (AXF, AXR):   # подкалниците: вдлъбната тъмна обвивка над колелото
        for sy in (1, -1):
            for i in range(14):
                a0, a1 = math.pi * i / 14, math.pi * (i + 1) / 14; Q = lambda yy, a: Vector((ax + R * 1.12 * math.cos(a), sy * yy, R + R * 1.12 * math.sin(a)))
                q = [Q(HW - 0.04, a0), Q(HW - 0.34, a0), Q(HW - 0.34, a1), Q(HW - 0.04, a1)]; add(None, 'dark', q if sy > 0 else q[::-1], 'Wheel_Arch_Liners')
    for x0, x1, y0, y1, z0, z1 in ((0.95, 1.18, -0.75, 0.75, 0.62, 0.85), (0.3, 0.72, 0.12, 0.62, 0.32, 0.92), (0.3, 0.72, -0.62, -0.12, 0.32, 0.92), (-0.62, -0.2, -0.62, 0.62, 0.32, 0.88), (-1.9, 1.9, -0.8, 0.8, 0.29, 0.3)):   # салонът: табло, седалки, под
        bb = [Vector((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for f_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): add(None, 'dark', [bb[i] for i in f_], 'Interior')
    OBJ = {}
    bmesh.ops.remove_doubles(SH, verts=SH.verts, dist=1e-4); T_ = mk_obj('Shell_tmp', C['02_Body'], [M['paint'], M['dark']]); SH.to_mesh(T_.data); SH.free()
    bpy.context.view_layer.objects.active = T_; md = T_.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='sub')   # изглаждане ВЕДНЪЖ — после разделяне (без процепи)
    bo = bmesh.new(); bo.from_mesh(T_.data); bo.normal_update(); bvt = BVHTree.FromBMesh(bo); fl = []   # стените навън (по лъч): удари ли обвивката по нормалата → гледа навътре
    for f in bo.faces:
        c = f.calc_center_median(); n = f.normal
        if n.length < 0.5: continue
        if bvt.ray_cast(c + n * 0.003, n, 6.0)[0] is not None and bvt.ray_cast(c - n * 0.003, -n, 6.0)[0] is None: fl.append(f)
    bmesh.ops.reverse_faces(bo, faces=fl); bo.to_mesh(T_.data); bo.free()
    for i_, pn in enumerate(PN):
        b = bmesh.new(); b.from_mesh(T_.data); L_ = b.faces.layers.int.get('pid'); bmesh.ops.delete(b, geom=[f for f in b.faces if f[L_] != i_], context='FACES')
        isg = pn.startswith('Glass'); o = mk_obj(pn, C[COLL.get(pn, '02_Body')], [M['glass'] if isg else M['paint'], M['dark']]); b.to_mesh(o.data); b.free(); o.parent = root; OBJ[pn] = o
        for p in o.data.polygons: p.use_smooth = True
    bpy.data.objects.remove(T_, do_unlink=True)
    for en, b in EX.items():
        o = mk_obj(en, C['02_Body'], [M['dark'], M['dark']]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); b.to_mesh(o.data); b.free(); o.parent = root
    # пивоти по пантите (вратите — предният ръб; капакът — при стъклото; багажникът — при задното стъкло)
    def pivot(o, p):
        d = Vector(p) - o.location; o.data.transform(__import__('mathutils').Matrix.Translation(-d)); o.location = Vector(p)
    for s_, sy in (('L', 1), ('R', -1)):
        pivot(OBJ['Door_F' + s_], (FRONT_DOOR[1], sy * HW, 0.62)); pivot(OBJ['Door_R' + s_], (REAR_DOOR[1], sy * HW, 0.62))
        for g_, dn in (('Glass_F', 'Door_F'), ('Glass_R', 'Door_R')):
            if g_ + s_ in OBJ: OBJ[g_ + s_].parent = OBJ[dn + s_]; OBJ[g_ + s_].location -= OBJ[dn + s_].location
    pivot(OBJ['Hood'], (1.25, 0, 0.98)); pivot(OBJ['Trunk'], (-1.16, 0, 0.94))
    # --- 01 шаси и колела
    def box(name, coll, m, x0, x1, y0, y1, z0, z1, parent=None):
        o = mk_obj(name, C[coll], [m]); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(x1 - x0, y1 - y0, z1 - z0), verts=b.verts)
        bmesh.ops.translate(b, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=b.verts); b.to_mesh(o.data); b.free(); o.parent = parent or root; return o
    box('Chassis_Frame', '01_Chassis', M['dark'], -1.9, 1.9, -0.6, 0.6, 0.17, 0.27)
    for ax, an in ((AXF, 'F'), (AXR, 'R')): box('Axle_' + an, '01_Chassis', M['dark'], ax - 0.04, ax + 0.04, -P['T'] / 2, P['T'] / 2, R - 0.04, R + 0.04)
    for ax, an in ((AXF, 'F'), (AXR, 'R')):
        for sy, sn in ((1, 'L'), (-1, 'R')):
            yc = sy * P['T'] / 2; o = mk_obj(f'Wheel_{an}{sn}', C['01_Chassis'], [M['rubber'], M['rim']]); b = bmesh.new(); n = 24; wd = 0.21
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; Pt = lambda yy, rr, a: Vector((rr * math.cos(a), yy, rr * math.sin(a)))
                for q, mi in (([Pt(-wd / 2, R, a0), Pt(wd / 2, R, a0), Pt(wd / 2, R, a1), Pt(-wd / 2, R, a1)], 0), ([Pt(sy * wd / 2, R, a0), Pt(sy * wd / 2, R * 0.66, a0), Pt(sy * wd / 2, R * 0.66, a1), Pt(sy * wd / 2, R, a1)], 0),
                              ([Pt(sy * wd / 2, R * 0.66, a0), Pt(sy * (wd / 2 - 0.02), R * 0.12, a0), Pt(sy * (wd / 2 - 0.02), R * 0.12, a1), Pt(sy * wd / 2, R * 0.66, a1)], 1)):
                    f = b.faces.new([b.verts.new(v) for v in (q if sy > 0 else q[::-1])]); f.material_index = mi
            b.to_mesh(o.data); b.free()
            if an == 'F':
                st = bpy.data.objects.new(f'Steer_F{sn}', None); C['01_Chassis'].objects.link(st); st.parent = root; st.location = (ax, yc, R); o.parent = st
            else: o.parent = root; o.location = (ax, yc, R)
    # --- 04 светлини и чистачки (отделни корпуси/лещи)
    for sy, sn in ((1, 'L'), (-1, 'R')):
        box('Headlight_' + sn, '04_Lights_Wipers', M['head'], 2.24, 2.345, sy * 0.48 if sy > 0 else -0.82, sy * 0.82 if sy > 0 else -0.48, 0.70, 0.80)
        box('Indicator_F' + sn, '04_Lights_Wipers', M['ind'], 2.18, 2.30, sy * 0.82 if sy > 0 else -0.88, sy * 0.88 if sy > 0 else -0.82, 0.70, 0.80)
        box('Taillight_' + sn, '04_Lights_Wipers', M['tail'], -2.365, -2.27, sy * 0.45 if sy > 0 else -0.86, sy * 0.86 if sy > 0 else -0.45, 0.74, 0.83)
        w_ = box('Wiper_' + sn, '04_Lights_Wipers', M['dark'], 1.05, 1.08, sy * 0.05 if sy > 0 else -0.55, sy * 0.55 if sy > 0 else -0.05, 0.99, 1.01)
        box('Mirror_' + sn, '05_Panels_Trim', M['paint'], 0.98, 1.16, sy * 0.9 if sy > 0 else -1.07, sy * 1.07 if sy > 0 else -0.9, 0.98, 1.1)
    box('Grille', '05_Panels_Trim', M['dark'], 2.30, 2.345, -0.45, 0.45, 0.55, 0.68)
    box('Plate_F', '05_Panels_Trim', M['plate'], 2.33, 2.345, -0.26, 0.26, 0.40, 0.51); box('Plate_R', '05_Panels_Trim', M['plate'], -2.355, -2.34, -0.26, 0.26, 0.45, 0.56)
    box('Sill_L', '05_Panels_Trim', M['dark'], -1.0, 1.0, 0.88, 0.92, 0.28, 0.34); box('Sill_R', '05_Panels_Trim', M['dark'], -1.0, 1.0, -0.92, -0.88, 0.28, 0.34)
    # --- монтажни точки
    for n_, p_ in (('Socket_Roof', (0.0, 0, 1.45)), ('Socket_Tow', (-2.36, 0, 0.35)), ('Socket_Plate_F', (2.34, 0, 0.45)), ('Socket_Plate_R', (-2.35, 0, 0.5)), ('Socket_Light_Bar', (0.1, 0, 1.46))):
        e = bpy.data.objects.new(n_, None); C['Sockets'].objects.link(e); e.parent = root; e.location = p_
    # master: изглаждане като модификатор (купето и панелите), без да се прилага
    for o in bpy.data.objects:
        if o.type == 'MESH' and (o.name in COLL or o.name.startswith('Mirror')):
            md = o.modifiers.new('Bevel', 'BEVEL'); md.width = 0.004; md.segments = 1; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(40)
            try: o.data.set_sharp_from_angle(angle=math.radians(50))
            except Exception: pass
    return C, OBJ

def tris(objs, evaluated=True):
    dg = bpy.context.evaluated_depsgraph_get(); return sum(sum(len(p.vertices) - 2 for p in (o.evaluated_get(dg).data.polygons if evaluated else o.data.polygons)) for o in objs if o.type == 'MESH')

def render_stages(C):   # рендер на всеки етап (натрупващо) + сглобен — Workbench, 3/4 отпред-дясно
    scn = bpy.context.scene; scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'; scn.render.resolution_x, scn.render.resolution_y = 1200, 800
    scn.display.shading.light = 'STUDIO'; scn.render.film_transparent = False
    cam = bpy.data.objects.new('Cam34', bpy.data.cameras.new('Cam34')); scn.collection.objects.link(cam); scn.camera = cam
    cam.location = (6.2, -5.0, 2.4); d = Vector((0, 0, 0.65)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
    gr = bpy.data.objects.new('Ground', bpy.data.meshes.new('Ground')); scn.collection.objects.link(gr); b = bmesh.new(); bmesh.ops.create_grid(b, x_segments=1, y_segments=1, size=20); b.to_mesh(gr.data); b.free()
    order = ['01_Chassis', '02_Body', '03_Doors_Glass', '04_Lights_Wipers', '05_Panels_Trim']
    out = []
    for i in range(len(order) + 1):
        for j, cn in enumerate(order): C[cn].hide_render = (j > i) if i < len(order) else False
        if i < len(order):   # етапът — само неговата колекция на фокус (предишните — бледи не можем в Workbench; показваме натрупано)
            pass
        fn = os.path.join(OUT, f'etap_{i + 1}.png' if i < len(order) else 'etap_6_sglobeno.png'); scn.render.filepath = fn; bpy.ops.render.render(write_still=True); out.append(fn)
    cam.location = (0.2, -9.0, 1.0); d = Vector((0.2, 0, 0.7)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); scn.render.filepath = os.path.join(OUT, 'profil.png'); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(gr, do_unlink=True); bpy.data.objects.remove(cam, do_unlink=True)
    return out

def game_export(C, OBJ, lod):   # игрова версия: копия без модификатора, нашите имена/материали/атлас, предницата към +z (glTF) = −Y в Blender
    bpy.ops.object.select_all(action='DESELECT')
    paint = bpy.data.materials.new('boya'); paint.use_nodes = True; next(x for x in paint.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.92, 0.92, 0.9, 1)
    det = bpy.data.materials.new('detajli'); gl = bpy.data.materials.new('steklo'); sj = bpy.data.materials.new('sjanka'); nm = bpy.data.materials.new('nomer'); mats = [paint, det, gl, sj, nm]
    REN = {'Headlight_L': 'lamp_head_L', 'Headlight_R': 'lamp_head_R', 'Taillight_L': 'lamp_tail_L', 'Taillight_R': 'lamp_tail_R', 'Indicator_FL': 'migach_FL', 'Indicator_FR': 'migach_FR', 'Plate_F': 'nomer_F', 'Plate_R': 'nomer_R',
           'Wheel_FL': 'wheel_FL', 'Wheel_FR': 'wheel_FR', 'Wheel_RL': 'wheel_RL', 'Wheel_RR': 'wheel_RR'}
    CELL = {'Paint_Body': (0, 'kar_gore'), 'Glass': (2, 'staklo_t'), 'Rubber': (1, 'protektor'), 'Rim_Metal': (1, 'dzh_metal'), 'Trim_Dark': (1, 'cherno'), 'Lens_Head': (1, 'far5'), 'Lens_Tail': (1, 'stop5'), 'Lens_Indicator': (1, 'migach'), 'Plate': (4, 'UNIT')}
    outs = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name in ('Ground',) or o.users_collection[0].name == 'Sockets': continue
        if o.name.startswith('Chassis') or o.name.startswith('Axle'): continue   # шасито не се вижда отгоре
        me = o.data.copy(); me.transform(o.matrix_world); n2 = REN.get(o.name, 'kola_' + o.name)
        oo = bpy.data.objects.new(n2, me); bpy.context.scene.collection.objects.link(oo)
        b = bmesh.new(); b.from_mesh(me); uvl = b.loops.layers.uv.verify(); srcm = [m.name for m in o.data.materials]
        for f in b.faces:
            mn_ = srcm[f.material_index] if f.material_index < len(srcm) else 'Paint_Body'; mi, cell = CELL.get(mn_, (0, 'kar_gore'))
            f.material_index = mi
            if cell == 'UNIT':
                ys = [v.co.y for v in f.verts]; zs = [v.co.z for v in f.verts]
                for lp in f.loops: lp[uvl].uv = ((lp.vert.co.y - min(ys)) / max(1e-6, max(ys) - min(ys)) if o.name == 'Plate_R' else (max(ys) - lp.vert.co.y) / max(1e-6, max(ys) - min(ys)), (lp.vert.co.z - min(zs)) / max(1e-6, max(zs) - min(zs)))
            else:
                for lp in f.loops: lp[uvl].uv = uvc(cell, 0.5, 0.5)
        b.to_mesh(me); b.free(); me.materials.clear()
        for m in mats: me.materials.append(m)
        if lod and not n2.startswith('wheel'):
            dc = oo.modifiers.new('dc', 'DECIMATE'); dc.ratio = 0.45
        outs.append(oo)
    sh = bpy.data.objects.new('kola_sjanka', bpy.data.meshes.new('kola_sjanka')); bpy.context.scene.collection.objects.link(sh); b = bmesh.new(); uvl = b.loops.layers.uv.verify()
    f = b.faces.new([b.verts.new(v) for v in ((-2.3, -1.0, 0.012), (2.3, -1.0, 0.012), (2.3, 1.0, 0.012), (-2.3, 1.0, 0.012))]); f.material_index = 3
    for lp, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uvc('sjanka', u, v)
    b.to_mesh(sh.data); b.free()
    for m in mats: sh.data.materials.append(m)
    outs.append(sh)
    for oo in outs: oo.rotation_euler = (0, 0, -math.pi / 2); oo.select_set(True)   # X напред → −Y (= +z в glTF)
    t = tris(outs); fn = os.path.join(OUT, 'np_mod_sedan_bql' + ('_lod1' if lod else '') + '.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    for oo in outs: bpy.data.objects.remove(oo, do_unlink=True)
    return t

C, OBJ = build()
master_t = tris([o for o in bpy.data.objects if o.type == 'MESH'])
imgs = render_stages(C)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'sedan_master.blend'))
g0 = game_export(C, OBJ, False); g1 = game_export(C, OBJ, True)
info = dict(master_tris=master_t, lod0=g0, lod1=g1, parts=sorted(o.name for o in bpy.data.objects if o.type in ('MESH', 'EMPTY')), renders=imgs)
json.dump(info, open(os.path.join(OUT, 'modulen.json'), 'w'), ensure_ascii=False, indent=0); print('OK', {k: v for k, v in info.items() if k != 'parts'}, len(info['parts']), 'части')
