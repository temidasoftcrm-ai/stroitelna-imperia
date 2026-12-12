# Фигурата на НАШАТА Статуя на свободата v2 (11.12.2026): глава и длани от нашата Ева (MPFB, CC0) в поза, драперия на два пласта, коса на кичури → намалена мрежа с UV + запечени сенки.
#   blender -b --factory-startup -P liberty_statuya.py   → out/liberty_pre/{statuya.json, ao.png, norm.png}
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'liberty_pre'); PI = math.pi; SK = 20.6
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.expanduser('~/3D_biblioteka/nashi/hora/tyalo/eva.glb'))
arm = bpy.data.objects['eva']; arm.animation_data_clear(); up = bpy.context.view_layer.update; col = bpy.context.scene.collection
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
up(); PB = lambda n: arm.pose.bones['mixamorig:' + n]
def rot(n, ax, deg): pb = PB(n); h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(ax)) @ Matrix.Translation(-h) @ pb.matrix; up()
def aim(n, d): pb = PB(n); c = (pb.tail - pb.head).normalized(); q = c.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4(); h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ q @ Matrix.Translation(-h) @ pb.matrix; up()
def orient(n, d, nrm, L):      # пръстите сочат d, дланта гледа nrm (L: −1 дясна, +1 лява)
    d = Vector(d).normalized(); nv = Vector(nrm); nv = (nv - d * nv.dot(d)).normalized(); t = d.cross(nv); d0, n0 = Vector((L, 0, 0)), Vector((0, 0, -1)); t0 = d0.cross(n0)
    Rn, R0 = Matrix((d, nv, t)).transposed(), Matrix((d0, n0, t0)).transposed(); pb = PB(n); h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ ((Rn @ R0.transposed()).to_4x4()) @ pb.bone.matrix_local.to_3x3().to_4x4(); up(); return d, nv
def stisni(s, d, nv, a, palec):      # свиване на пръстите
    ax = d.cross(nv)
    for f, k in (('Index', .92), ('Middle', 1), ('Ring', 1.05), ('Pinky', 1.1)): [rot(f'{s}Hand{f}{i}', ax, a[i - 1] * k) for i in (1, 2, 3)]
    for i in (1, 2, 3): pb = PB(f'{s}HandThumb{i}'); th = (pb.tail - pb.head).normalized(); rot(f'{s}HandThumb{i}', th.cross(nv + d * .25), palec[i - 1])
rot('RightShoulder', (0, 1, 0), 20); aim('RightArm', (-.50, -.02, 1)); orient('RightForeArm', (-.14, -.04, 1), (.35, -1, 0), -1); dR, nR = orient('RightHand', (.30, -.62, .72), (.9, .42, .1), -1); stisni('Right', dR, nR, (82, 96, 62), (22, 30, 26))
aim('LeftArm', (.27, .05, -1)); orient('LeftForeArm', (-.02, -1, .16), (-.7, 0, .7), 1); dL, nL = orient('LeftHand', (-.10, -1, .30), (-.45, .1, .9), 1); stisni('Left', dL, nL, (48, 62, 40), (12, 18, 14))
Z3 = lambda v: (v[0] * SK, v[2] * SK, -v[1] * SK)      # метри на статуята, three
H_ = {n: Z3(PB(n).head) for n in ('RightArm', 'RightForeArm', 'RightHand', 'RightHandMiddle1', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftHandMiddle1', 'Neck', 'Head')}
SHv = lambda v: Vector((v[0], -v[2], v[1]))      # three → Blender
def mk(ime, V, F): me = bpy.data.meshes.new(ime); me.from_pydata([SHv(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(ime, me); col.objects.link(o); return o
dg = bpy.context.evaluated_depsgraph_get(); koja, oci = bpy.data.objects['koja'], bpy.data.objects['oci']
def izvadi(o, test):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world; g = {x.index: x.name for x in o.vertex_groups}; bm = bmesh.new(); bm.from_mesh(me); bm.transform(M)
    nm = [g[max(v.groups, key=lambda q: q.weight).group] if len(v.groups) else '' for v in me.vertices]; bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not test(nm[v.index])], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); ev.to_mesh_clear(); return bm
ruka = lambda n: 'Arm' in n or 'Hand' in n
def gotov(bm, ime, f):
    if f: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    me = bpy.data.meshes.new(ime); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(ime, me); col.objects.link(o); return o
def glava(bm):
    c = Vector((0, -.012, 1.385))
    for v in bm.verts: p = v.co - c; t = min(1, max(0, (p.z + .01) / .07)); v.co = c + Vector((p.x * (1 + .17 * t), p.y * (1 + .13 * t), p.z * (1 + .13 * t))); v.co *= SK
    return bm
def ryce(bm):
    S_ = [(PB(s + 'Arm').head, PB(s + 'ForeArm').head, PB(s + 'Hand').head) for s in ('Right', 'Left')]
    for v in bm.verts:
        p = v.co; best = None
        for A_, E_, W_ in S_:
            for a, c, k in ((A_, E_, 1.32), (E_, W_, 1.28)):
                d = c - a; t = max(0, min(1, (p - a).dot(d) / d.dot(d))); q = a + d * t; e = (p - q).length
                if best is None or e < best[0]: best = (e, q, k, t, W_, c is W_)
        e, q, k, t, W_, fo = best
        if fo and t >= .999: v.co = W_ + (p - W_) * 1.18
        else: v.co = q + (p - q) * k
        v.co *= SK
    return bm
Hd, Oc, Ar = gotov(glava(izvadi(koja, lambda n: not ruka(n))), 'glava', True), gotov(glava(izvadi(oci, lambda n: True)), 'oci', False), gotov(ryce(izvadi(koja, ruka)), 'ryce', True)
V = [v.co for v in Hd.data.vertices if v.co.z > 1.47 * SK]; HX = max(abs(v.x) for v in V); Y0 = min(v.co.z for v in Hd.data.vertices); YT = max(v.z for v in V); ZF, ZB = -min(v.y for v in V), -max(v.y for v in V); ZC = (ZF + ZB) / 2; print('GLAVA', HX, Y0, YT, ZF, ZB, H_)
for o in list(bpy.data.objects):
    if o.name in ('koja', 'kosa', 'migli', 'oci', 'shoes01', 'vezhdi', 'female_casualsuit01', 'Icosphere', 'eva'): bpy.data.objects.remove(o)
# ---------------- драперията
def ip(L, y):
    if y <= L[0][0]: return L[0][1]
    for a, c in zip(L, L[1:]):
        if y <= c[0]: t = (y - a[0]) / (c[0] - a[0]); t = t * t * (3 - 2 * t) * .5 + t * .5; return a[1] + (c[1] - a[1]) * t
    return L[-1][1]
st = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (c - a)))); gs = lambda d, s: math.exp(-(d / s) ** 2)
gyn = lambda u: 1 - abs((u % 1) - .5) ** 1.0 * 2 * abs(((u % 1) - .5) * 2) ** 1.1      # заоблен гръб, остра долина
RX = [(0, 6.0), (1.5, 5.6), (6, 5.15), (11, 5.0), (17, 5.0), (20.4, 4.15), (23.4, 4.55), (25.4, 4.5), (26.6, 3.9), (27.5, 2.7), (28.2, 1.5)]; RZ = [(0, 5.2), (1.5, 4.8), (6, 4.2), (11, 4.0), (17, 3.75), (20.4, 3.0), (23.4, 3.15), (25.4, 2.75), (26.6, 2.2), (27.5, 1.7), (28.2, 1.3)]
def gorno(f):      # горният ръб на наметалото (f в градуси: 0 = нейното ляво, 90 = отпред)
    if f < 35: return 26.6 - 4.6 * f / 35
    if f < 185: return 22.0 - 4.9 * ((f - 35) / 150) ** .9
    return 17.1 + 9.5 * min(1, (f - 185) / 125)
dolno = lambda f: 6.4 - 3.3 * math.cos(math.radians(f - 12)) + .5 * math.sin(math.radians(f * 5)) + 1.3 * gs(((f - 150 + 180) % 360) - 180, 26)
def r_(a, y):
    f = math.degrees(a) % 360; x, z = math.cos(a), math.sin(a); G_, D_ = gorno(f), dolno(f); w = st(27.9, 25.5, y); out = 0.0
    u = 19 * a / (2 * PI) + .40 * math.sin(3 * a + 1.1) + .28 * math.sin(2 * a + y * .10) + .10 * math.sin(7 * a + y * .33); ch = gyn(u) * (.82 - .30 * st(0, 14, y)) * (1 - .25 * math.sin(5 * a) ** 2)      # хитонът
    if y > 18: u2 = 30 * a / (2 * PI) + .5 * math.sin(4 * a) + .03 * (y - 20) * math.cos(a) * 3; ch = ch * st(20.5, 18, y) + gyn(u2) * .34 * st(18, 20.5, y)
    if f < 190 or f > 340: t = ((f + 20) % 360) / 200; p = (26.4 - y) / (.42 + 1.05 * t) - 1.4 * math.sin(PI * t) ; hm = gyn(p * .40 + .22 * math.sin(p * .9 + 3 * t) + .12 * math.sin(a * 5)) * (.46 + .42 * t)      # наметалото отпред: ветрило от лявото рамо
    else: t = 0; hm = gyn(13 * a / (2 * PI) + .3 * math.sin(3 * a) + (y - 12) * .018 * (f - 265) / 40) * .85
    if f >= 190: k = st(190, 215, f) * st(340, 318, f); tt = 1.05; p = (26.4 - y) / 1.47; hm = hm * (.35 + .65 * k)
    kr = .35 + .12 * math.sin(a * 11 + y); e = st(D_ - kr, D_ + .12, y) * st(G_ + .5, G_ - .25, y); roll = .95 * gs(y - G_ + .6, .75) * (.93 + .07 * gyn(a * 2.1 + y * .3)) if G_ < 26 else 0
    out = ch * (1 - e) + (.55 + hm) * e + roll; hemb = .22 * gs(y - D_ - .25, .22) + .25 * gs(y - .5, .5)
    gr = sum(.95 * gs((((f - c + 180) % 360) - 180) * .075, 1.45) * gs(y - 23.7, 1.45) for c in (64, 116)); kn = 1.15 * gs((((f - 112 + 180) % 360) - 180) * .085, 2.1) * gs(y - 10.8, 4.0) * 1.0 + .5 * gs((((f - 112 + 180) % 360) - 180) * .085, 1.8) * gs(y - 4.5, 4.5); kol = -.35 * gs(y - 20.3, .5) * (1 - e) + .22 * gs(y - 20.3, .22) * (1 - e) * 2
    R = (out + hemb) * w + gr + kn + kol; return (ip(RX, y) - .35) * x + R * x, (ip(RZ, y) - .35) * z + R * z
NA, NY = 420, 300; V, F = [], []
for j in range(NY + 1): y = 28.2 * j / NY; [V.append((lambda p: (p[0], y, p[1]))(r_(-2 * PI * i / NA, y))) for i in range(NA)]
for j in range(NY): [F.append((j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i)) for i in range(NA)]
F += [tuple(range(NA))[::-1], tuple(NY * NA + i for i in range(NA))]; T_ = [mk('roba', V, F)]
def spl(P, k):      # гладка крива през точките
    P = [Vector(p) for p in P]; o = []; n = len(P) - 1
    for i in range(n):
        a, b_, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
        for j in range(k): t = j / k; o.append(.5 * ((2 * b_) + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def tkan(pts, rad, ng=9, dyl=.35, el=1.0, sw=0.0, upv=(0, 0, 1), n=90, k=14, ost=None):
    """Плат около ос: гънки по дължината, sw — завъртане; ost — сплескване по втората ос."""
    P = spl(pts, k); m = len(P); R = [rad[min(len(rad) - 1, int(i / k))] + (rad[min(len(rad) - 1, int(i / k) + 1)] - rad[min(len(rad) - 1, int(i / k))]) * ((i % k) / k) for i in range(m)]; V, F = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); u = Vector(upv); s = u.cross(d); s = (s if s.length > .1 else Vector((1, 0, 0)).cross(d)).normalized(); t = d.cross(s); q = i / (m - 1)
        for j in range(n): a = 2 * PI * j / n; g = (gyn(ng * j / n + .35 * math.sin(2 * a) + sw * q + .1 * math.sin(9 * q)) - .5) * dyl * (.5 + .5 * math.sin(PI * min(1, q * 1.2 + .15))); V.append(tuple(p + s * (R[i] + g) * math.cos(a) + t * (R[i] + g) * el * math.sin(a)))
    for i in range(m - 1): [F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)) for j in range(n)]
    T_.append(mk('tkan', V, F + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]))
A, E_, W_ = (Vector(H_['Right' + n]) for n in ('Arm', 'ForeArm', 'Hand')); mid = A.lerp(E_, .8)
tkan([A + Vector((1.3, -1.7, 0)), A + Vector((0, -.2, 0)), A.lerp(E_, .45), mid, A.lerp(E_, .97)], [2.1, 2.0, 1.75, 1.6, 1.45], 8, .42, sw=.7)      # десният ръкав
tkan([mid + Vector((.2, -.5, -.1)), A.lerp(E_, .45) + Vector((.1, -2.1, -.1)), Vector((-4.4, 23.0, 0)), Vector((-3.9, 20.6, .1))], [.95, 1.25, 1.35, .7], 6, .5, 1.15, upv=(0, 0, 1))      # платът, паднал под мишницата
A2, E2, W2 = (Vector(H_['Left' + n]) for n in ('Arm', 'ForeArm', 'Hand'))
tkan([A2 + Vector((-1.6, .1, 0)), A2 + Vector((.1, -.4, 0)), A2.lerp(E2, .5), E2 + Vector((0, .1, 0)), E2.lerp(W2, .45), E2.lerp(W2, .8)], [1.7, 2.05, 1.95, 1.95, 1.6, 1.3], 8, .45, sw=1.1)      # левият ръкав
q = E2.lerp(W2, .25); tkan([q + Vector((0, .3, 0)), q + Vector((.15, -4.2, -.2)), q + Vector((.05, -8.5, -.6)), q + Vector((-.3, -12.6, -.9))], [1.25, 1.5, 1.4, .85], 7, .75, 1.55, upv=(1, 0, 0))      # падащият край на наметалото
q = E2.lerp(W2, .72); tkan([q + Vector((-.1, .1, 0)), q + Vector((-.1, -3.2, .0)), q + Vector((-.3, -7.0, -.5))], [.8, .95, .45], 5, .5, 1.3, upv=(1, 0, 0))
def elips(c, r, n=24, m=14, f=None):
    V, F = [], []
    for j in range(m + 1):
        for i in range(n): b_, a = PI * j / m, 2 * PI * i / n; V.append((c[0] + r[0] * max(.02, math.sin(b_)) * math.cos(-a), c[1] - r[1] * math.cos(b_), c[2] + r[2] * max(.02, math.sin(b_)) * math.sin(-a)))
    for j in range(m): [F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)) for i in range(n)]
    return mk('el', V, F + [tuple(range(n))[::-1], tuple(m * n + i for i in range(n))])
for x, z in ((2.1, 4.9), (-2.3, 5.1)):      # стъпалата: ходило, пръсти, сандал
    T_.append(elips((x, .75, z), (.98, .75, 2.0))); T_.append(elips((x, .16, z + .25), (1.12, .24, 2.3))); [T_.append(elips((x + (i - 2) * .40, .52 - .04 * abs(i - 2), z + 1.75 - .17 * abs(i - (1 if x > 0 else 3))), (.23, .27, .5), 10, 8)) for i in range(5)]
# ---------------- косата: път в средата, вълнисти кичури назад към кока
KO = []; CY = YT - 2.25
def tuba(P, R, n=10, k=8):
    P = spl(P, k); m = len(P); V, F = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); s = Vector((0, 1, .2)).cross(d).normalized(); t = d.cross(s); r = R * (.45 + .55 * math.sin(PI * min(1, .12 + i / (m - 1) * .95)) ** .6); [V.append(tuple(p + s * r * math.cos(2 * PI * j / n) + t * r * math.sin(2 * PI * j / n))) for j in range(n)]
    for i in range(m - 1): [F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)) for j in range(n)]
    KO.append(mk('kichur', V, F + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]))
KO.append(elips((0, CY + .25, ZC - .5), (HX * .99, 2.2, (ZF - ZB) * .47), 40, 24)); bun = Vector((0, CY - .55, ZB - .75)); KO.append(elips(tuple(bun), (1.0, .95, .85), 30, 18))
for s in (-1, 1):
    for i in range(8):
        e = i / 7; a = math.radians(68 - 92 * e); hx, hz = HX * .93, (ZF - ZB) * .47; pt = lambda fi, up_, k=1.0: Vector((s * hx * k * math.cos(up_) * math.sin(fi), CY + .25 + 2.18 * k * math.sin(up_), ZC - .25 + hz * k * math.cos(up_) * math.cos(fi)))
        L = []
        for j in range(8): t = j / 7; fi = math.radians(8 + 10 * e + (150 - 6 * e) * t); el = math.radians((74 - 58 * e) * (1 - .55 * t) - 6 * t + 3 * math.sin(t * 11 + i * 1.7)); L.append(pt(fi, el, 1.0 + .03 * math.sin(t * 13 + i)))
        L.append(bun + Vector((s * .45, .5 - e * .9, .25))); tuba(L, .30)
    for i in range(3): tuba([bun + Vector((s * .1, .7 - i * .5, .1)), bun + Vector((s * .75, .35 - i * .35, -.35)), bun + Vector((s * .25, -.1 - i * .25, -.85)), bun + Vector((-s * .25, -.3, -.7))], .26)
# ---------------- съединяване
def sab(L, ime): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = ime; return o
def vox(o, r, gl):
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = r; g = o.modifiers.new('s', 'SMOOTH'); g.iterations = gl; g.factor = .5; bpy.context.view_layer.objects.active = o; [bpy.ops.object.modifier_apply(modifier=x) for x in ('r', 's')]; return o
hi = [vox(sab(T_, 'plat'), .085, 2), vox(sab(KO, 'kosa'), .055, 1), sab([Hd, Oc], 'glava'), Ar]
tri = lambda o: (o.data.calc_loop_triangles(), len(o.data.loop_triangles))[1]
def dec(o, n, ime):
    c = o.copy(); c.data = o.data.copy(); c.name = ime; col.objects.link(c)
    m = c.modifiers.new('t', 'TRIANGULATE'); d = c.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n / tri(o)); bpy.context.view_layer.objects.active = c; [bpy.ops.object.modifier_apply(modifier=x) for x in ('t', 'd')]; return c
lo = [dec(h, n, f'lo{i}') for i, (h, n) in enumerate(zip(hi, (6400, 1300, 2300, 1300)))]
for i, o in enumerate(lo): o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new(f'p{i}'))
low = sab(lo, 'low'); HI = sab(hi, 'HI'); HI.data.materials.clear(); [p.__setattr__('use_smooth', True) for o in (low, HI) for p in o.data.polygons]
low.data.set_sharp_from_angle(angle=math.radians(75)); [low.data.uv_layers.remove(u) for u in list(low.data.uv_layers)]; low.data.uv_layers.new(name='UVMap')
bpy.context.view_layer.objects.active = low; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.002, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
uv = low.data.uv_layers[0].data; KK = (1.0, 1.25, 2.3, 1.35); MI = [int(m.name[1]) for m in low.data.materials]
for p in low.data.polygons:
    i = MI[p.material_index]
    for li in p.loop_indices: uv[li].uv = uv[li].uv * KK[i] + Vector((3 * i, 0))
low.data.materials.clear()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=.004, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
# ---------------- запичане от детайлния модел
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 7.0
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); pl = bpy.context.object
mt = bpy.data.materials.new('b'); mt.use_nodes = True; low.data.materials.append(mt); tx = mt.node_tree.nodes.new('ShaderNodeTexImage'); mt.node_tree.nodes.active = tx
for tip, ime in (('AO', 'ao'), ('NORMAL', 'norm')):
    im = bpy.data.images.new(ime, 1280, 1280, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; tx.image = im; bpy.ops.object.select_all(action='DESELECT'); HI.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
    k = dict(type=tip, use_selected_to_active=True, cage_extrusion=.22, max_ray_distance=.6, margin=8)
    if tip == 'NORMAL': k['normal_space'] = 'OBJECT'
    bpy.ops.object.bake(**k); im.filepath_raw = os.path.join(OUT, ime + '.png'); im.file_format = 'PNG'; im.save()
def vadi(o): me = o.data; me.calc_loop_triangles(); u = me.uv_layers[0].data; R = lambda v: [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]; return [[[R(me.vertices[i].co) for i in t.vertices], [[round(u[l].uv.x, 5), round(u[l].uv.y, 5)] for l in t.loops]] for t in me.loop_triangles]
l1 = dec(low, 1500, 'l1'); json.dump(dict(lod0=vadi(low), lod1=vadi(l1), H={k: list(v) for k, v in H_.items()}, glava=[HX, Y0, YT, ZF, ZB], d=[dR.x, dR.z, -dR.y], n=[nR.x, nR.z, -nR.y], dl=[dL.x, dL.z, -dL.y]), open(os.path.join(OUT, 'statuya.json'), 'w')); print('OK статуя', tri(HI), tri(low), tri(l1))
# ---------------- бърз преглед
low.hide_render = True; l1.hide_render = True; pl.hide_render = True; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True; sc.render.resolution_x, sc.render.resolution_y = 600, 800; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); col.objects.link(cam); sc.camera = cam; cd.clip_end = 500
for t, po, tg, le, lw in (('a', (12, 24, 80), (0, 20, 0), 56, 0), ('b', (70, 24, 34), (0, 20, 0), 56, 0), ('c', (-30, 26, -72), (0, 20, 0), 56, 0), ('d', (4, 32, 17), (0, 31, 0), 50, 0), ('e', (-2, 40, 18), (-5.5, 38, 1), 60, 0), ('f', (12, 24, 20), (4, 21, 5), 50, 0), ('g', (12, 24, 80), (0, 20, 0), 56, 1), ('h', (4, 32, 17), (0, 31, 0), 50, 1)):
    HI.hide_render = bool(lw); low.hide_render = not lw; cam.location = SHv(po); cam.rotation_euler = (SHv(tg) - SHv(po)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = le; sc.render.filepath = os.path.join(OUT, f'p_{t}.png'); bpy.ops.render.render(write_still=True)
