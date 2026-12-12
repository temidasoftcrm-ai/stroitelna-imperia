# uni_geo.py — общи инструменти (Blender) за „Нови сгради — уникални“: мрежа с UV в атласа, стени, обеми, пръстени, износ, снимки.
# Координати като в three (Y нагоре, метри), основата на y = 0. Гледано отвън: долу-ляво, долу-дясно, горе-дясно, горе-ляво.
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ulica_geo as G
from ulica_geo import T
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MAT = None; IME = None; bs = None
def nachalo(ime, alfa=False, dvustr=False, seed=7, grub=0.8, metal=0.0):
    global MAT, IME, bs, AT, OUT
    IME = ime; AT = os.path.join(HERE, 'out', 'atlas_' + ime); OUT = os.path.join(HERE, 'out', ime); os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(json.load(open(AT + '.json'))); random.seed(seed)
    MAT = bpy.data.materials.new(ime); MAT.use_nodes = True; nt = MAT.node_tree; nt.nodes.clear(); mo = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], mo.inputs[0]); bs.inputs['Roughness'].default_value = grub; bs.inputs['Metallic'].default_value = metal
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(AT + '.png'); nt.links.new(tb.outputs[0], bs.inputs['Base Color'])
    if alfa:
        mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'GREATER_THAN'; mt.inputs[1].default_value = 0.4; nt.links.new(tb.outputs[1], mt.inputs[0]); nt.links.new(mt.outputs[0], bs.inputs['Alpha'])
    MAT.use_backface_culling = not dvustr; MAT['alfa'] = alfa
def uvp(c, u, v): U0, U1, V0, V1 = G.uvr(c); return U0 + (U1 - U0) * u, V0 + (V1 - V0) * v
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def face(s, pts, uvs):
        f = s.bm.faces.new([s.bm.verts.new(T(p)) for p in pts])
        for l, uv in zip(f.loops, uvs): l[s.uv].uv = uv
    def q(s, p, c, u0=0, u1=1, v0=0, v1=1): s.face(p, [uvp(c, u0, v0), uvp(c, u1, v0), uvp(c, u1, v1), uvp(c, u0, v1)])
    def t(s, p, c, uv=((0, 0), (1, 0), (0.5, 1))): s.face(p, [uvp(c, *x) for x in uv])
    def obj(s, name, gladko=None):
        me = bpy.data.meshes.new(name); 
        if gladko: bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.002)
        s.bm.to_mesh(me); s.bm.free(); me.materials.append(MAT); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if gladko:
            for p in me.polygons: p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(gladko))
        return o
ALL = ('+z', '+x', '-z', '-x'); R_ = lambda hx, hz, cx=0.0, cz=0.0: (cx - hx, cx + hx, cz - hz, cz + hz)
def strana(r, sd):
    x0, x1, z0, z1 = r
    return {'+z': ((x0, z1), (1, 0), (0, 1), x1 - x0), '+x': ((x1, z1), (0, -1), (1, 0), z1 - z0), '-z': ((x1, z0), (-1, 0), (0, -1), x1 - x0), '-x': ((x0, z0), (0, 1), (-1, 0), z1 - z0)}[sd]
def P(r, sd, a, y, off=0.0): o, d, n, L = strana(r, sd); return (o[0] + d[0] * a + n[0] * off, y, o[1] + d[1] * a + n[1] * off)
def stena(b, r, sd, y0, y1, cell, bays, floors, bay, fh, off=0.0, sluch=True, a0=0.0, a1=None, b0=None):
    """Фасада от цели оси; клетката (bays × floors) се повтаря от случайно място. a0…a1 — част от страната."""
    L = (strana(r, sd)[3] if a1 is None else a1) - a0; nb = max(1, round(L / bay)); bw = L / nb; nf = (y1 - y0) / fh
    b0 = (random.randrange(bays) if sluch else 0) if b0 is None else b0; f0 = random.randrange(floors) if sluch and floors > 12 else 0; i = 0
    while i < nb - 1e-6:
        ci = (b0 + i) % bays; k = min(nb - i, bays - ci); f = 0.0
        while f < nf - 1e-4:
            cf = (f0 + f) % floors; m = min(nf - f, floors - cf); p = lambda i_, f_: P(r, sd, a0 + i_ * bw, y0 + f_ * fh, off)
            b.q([p(i, f), p(i + k, f), p(i + k, f + m), p(i, f + m)], cell, ci / bays, (ci + k) / bays, cf / floors, (cf + m) / floors); f += m
        i += k
def prosto(b, r, y0, y1, cell, sides=ALL, off=0.0):
    for sd in sides: L = strana(r, sd)[3]; b.q([P(r, sd, -off, y0, off), P(r, sd, L + off, y0, off), P(r, sd, L + off, y1, off), P(r, sd, -off, y1, off)], cell)
def pokriv(b, r, y, cell, tile=None, dolu=False):
    x0, x1, z0, z1 = r; nx, nz = (1, 1) if not tile else (max(1, round((x1 - x0) / tile)), max(1, round((z1 - z0) / tile)))
    for i in range(nx):
        for j in range(nz):
            xa, xb, za, zb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; q = [(xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za)]; b.q(q[::-1] if dolu else q, cell)
def kutia(b, r, y0, y1, cell, topc, sides=ALL, dolu=None):
    prosto(b, r, y0, y1, cell, sides); pokriv(b, r, y1, topc)
    if dolu: pokriv(b, r, y0, dolu, dolu=True)
def bord(b, r, y, h, cell, t=0.5, off=0.0):
    x0, x1, z0, z1 = r; r = (x0 - off, x1 + off, z0 - off, z1 + off)
    for sd in ALL:
        L = strana(r, sd)[3]; b.q([P(r, sd, 0, y), P(r, sd, L, y), P(r, sd, L, y + h), P(r, sd, 0, y + h)], cell); b.q([P(r, sd, L - t, y, -t), P(r, sd, t, y, -t), P(r, sd, t, y + h, -t), P(r, sd, L - t, y + h, -t)], cell)
        b.q([P(r, sd, 0, y + h), P(r, sd, L, y + h), P(r, sd, L - t, y + h, -t), P(r, sd, t, y + h, -t)], cell)
        if off: b.q([P(r, sd, off, y, -off), P(r, sd, L - off, y, -off), P(r, sd, L, y), P(r, sd, 0, y)], cell)
def rebro(b, r, sd, a0, a1, y0, y1, dep, cell, topc=None, lice=None):
    """Изпъкнал пиластър/ребро върху страна sd между a0 и a1."""
    b.q([P(r, sd, a0, y0, dep), P(r, sd, a1, y0, dep), P(r, sd, a1, y1, dep), P(r, sd, a0, y1, dep)], lice or cell)
    b.q([P(r, sd, a1, y0, dep), P(r, sd, a1, y0), P(r, sd, a1, y1), P(r, sd, a1, y1, dep)], cell, 0, 0.25); b.q([P(r, sd, a0, y0), P(r, sd, a0, y0, dep), P(r, sd, a0, y1, dep), P(r, sd, a0, y1)], cell, 0, 0.25)
    b.q([P(r, sd, a0, y1, dep), P(r, sd, a1, y1, dep), P(r, sd, a1, y1), P(r, sd, a0, y1)], topc or cell, 0, 0.5, 0.9, 1)
def konus(b, r0, y0, r1, y1, n, cell, rot=0.0, reps=1, c=(0, 0), v=(0, 1), kx=1.0, kz=1.0):
    for k in range(n):
        a0, a1 = rot - 2 * math.pi * k / n, rot - 2 * math.pi * (k + 1) / n; u0 = (k * reps / n) % 1; u1 = min(1, u0 + reps / n); e = lambda r, a, y: (c[0] + r * kx * math.cos(a), y, c[1] + r * kz * math.sin(a))
        if r1 < 1e-3: b.t([e(r0, a0, y0), e(r0, a1, y0), (c[0], y1, c[1])], cell, ((u0, v[0]), (u1, v[0]), ((u0 + u1) / 2, v[1])))
        elif r0 < 1e-3: b.t([(c[0], y0, c[1]), e(r1, a1, y1), e(r1, a0, y1)], cell, (((u0 + u1) / 2, v[0]), (u1, v[1]), (u0, v[1])))
        else: b.q([e(r0, a0, y0), e(r0, a1, y0), e(r1, a1, y1), e(r1, a0, y1)], cell, u0, u1, v[0], v[1])
def greda(b, p, q, w, cell, w2=None, h=None, u=(0, 1), v=(0, 1), kapaci=False):
    """Греда с правоъгълно сечение между две точки (w ширина, h височина)."""
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); s = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.95 else Vector((1, 0, 0))).normalized(); t = s.cross(d).normalized(); h0 = (h or w) / 2; w2 = w2 or w; k = w2 / w
    A = [p + s * x * w / 2 + t * y * h0 for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; C = [q + s * x * w2 / 2 + t * y * h0 * k for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    for i in range(4): j = (i + 1) % 4; b.q([tuple(A[j]), tuple(A[i]), tuple(C[i]), tuple(C[j])], cell, u[0], u[1], v[0], v[1])
    if kapaci: b.q([tuple(x) for x in A], cell, *u); b.q([tuple(x) for x in C[::-1]], cell, *u)
def kraj(b, l, gladko=None, gl1=None):
    o0, o1 = b.obj(IME, gladko), l.obj(IME + '_lod1', gl1 or gladko); bpy.context.view_layer.update(); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    for o, s in ((o0, ''), (o1, '_lod1')):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, IME + s + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE')
    d = o0.dimensions; inf = dict(ime=IME, tri_lod0=tri(o0), tri_lod1=tri(o1), razmer=[round(d[0], 1), round(d[1], 1), round(d[2], 1)]); json.dump(inf, open(os.path.join(OUT, IME + '.json'), 'w')); print('OK', inf); return o0, o1
def snimki(o0, o1, V, nosht=(), staro=None, zemya=(0.16, 0.16, 0.17), sila=1.3, az=38, nebe=0.85):
    """V: име → (позиция, цел, обектив, ширина, височина) в three. staro = (файл в assets/heavy/lm, мащаб, dy, [изгледи])."""
    nt = MAT.node_tree; te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(AT + '_nosht.png'); nt.links.new(te.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 0
    sc = bpy.context.scene; o1.hide_render = True; sc.view_settings.view_transform = 'Standard'
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); sl = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(az)); sl.angle = 0.02
    gm = bpy.data.materials.new('g'); gm.use_nodes = True; gb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); gb.inputs['Roughness'].default_value = 1; gb.inputs['Specular IOR Level'].default_value = 0; gb.inputs['Base Color'].default_value = (*zemya, 1); bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -0.06)); bpy.context.object.data.materials.append(gm)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 6000; cd.clip_start = 0.5
    def s(tod, names, pre=''):
        den = tod == 'den'; bg.inputs[0].default_value = (0.55, 0.70, 0.92, 1) if den else (0.02, 0.03, 0.07, 1); bg.inputs[1].default_value = nebe if den else 0.5; sl.energy = 3.0 if den else 0.08; sl.color = (1, 0.95, 0.86) if den else (0.6, 0.7, 1); bs.inputs['Emission Strength'].default_value = 0 if den else sila
        for n in names:
            (x, y, z), tg, lens, rw, rh = V[n]; pos, tg = Vector((x, -z, y)), Vector((tg[0], -tg[2], tg[1])); cam.location = pos; cam.rotation_euler = (tg - pos).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(OUT, f'{pre}{n}_{tod}.png'); bpy.ops.render.render(write_still=True)
    s('den', list(V)); s('nosht', nosht); o0.hide_render = True; o1.hide_render = False; s('den', [list(V)[0]], 'lod1_'); o1.hide_render = True
    if staro:
        pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '..', 'assets/heavy/lm', staro[0] + '.glb'))
        for o in set(bpy.data.objects) - pr:
            if o.parent is None: o.scale *= staro[1]; o.location *= staro[1]; o.location.z += staro[2]
            if o.type == 'MESH':
                for m in o.data.materials:
                    for n in m.node_tree.nodes:
                        if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = 0
        s('den', staro[3], 'staro_')
