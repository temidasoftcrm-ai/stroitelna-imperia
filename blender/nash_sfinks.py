# НАШИЯТ ГОЛЯМ СФИНКС (11.12.2026) вместо assets/heavy/lm/sphinx.glb: 73 м дълъг, 20 м висок, гледа към +Z (изток); тялото — части → воксел; лицето — от нашата Ева (MPFB, CC0), с немес; в ямата, със скалните стени и останки от храма отпред.
#   ./uni.sh sfinks
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('sfinks', seed=2500, grub=.95); b, l = B(), B()
# ---- лицето от Ева
pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser('~/3D_biblioteka/nashi/hora/tyalo/eva.glb')); nov = set(bpy.data.objects) - pr
arm = next(o for o in nov if o.type == 'ARMATURE'); arm.animation_data_clear()
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update(); koja = bpy.data.objects['koja']; dg = bpy.context.evaluated_depsgraph_get(); ev = koja.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
gi = {x.index: x.name for x in koja.vertex_groups}; nm = [gi[max(v.groups, key=lambda q: q.weight).group] if len(v.groups) else '' for v in me.vertices]
bm = bmesh.new(); bm.from_mesh(me); bm.transform(M); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if 'Head' not in nm[v.index]], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); ev.to_mesh_clear()
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
for o in nov: bpy.data.objects.remove(o)
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
SK = 6.6 / (max(zs) - min(zs)); HC = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs))); P0 = (0, 14.2, 11.6)      # брадата долу, центърът на главата
for v in bm.verts: p = (v.co - HC) * SK; p.x *= 1.12; v.co = Vector((p.x + P0[0], p.y - P0[2], p.z + P0[1]))
HX = max(abs(v.co.x) for v in bm.verts); ZF = max(-v.co.y for v in bm.verts); ZB = min(-v.co.y for v in bm.verts); YT = max(v.co.z for v in bm.verts); YC = P0[1] + 3.6; ZC = (ZF + ZB) / 2
mh = bpy.data.meshes.new('gl'); bm.to_mesh(mh); bm.free(); oh = bpy.data.objects.new('gl', mh); bpy.context.scene.collection.objects.link(oh)
def tri_o(o, t):
    d = o.modifiers.new('d', 'DECIMATE'); mh_ = o.data; mh_.calc_loop_triangles(); d.ratio = min(1, t / len(mh_.loop_triangles)); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); m2.calc_loop_triangles()
    V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]; R = [tuple(V[i] for i in f.vertices) for f in m2.loop_triangles]; e.to_mesh_clear(); o.modifiers.clear(); return R
GL = [tri_o(oh, 2600), tri_o(oh, 260)]; bpy.data.objects.remove(oh)
# ---- тялото: части → воксел
s = B()
trba(s, [(0, 6, -36), (0, 8, -31), (0, 8.8, -20), (0, 9.4, -8), (0, 9.8, 1), (0, 9.2, 7)], [2.2, 5.6, 6.2, 6.4, 6.6, 5.2], 14, 'telo', el=.78)
trba(s, [(0, 3.2, -31), (0, 3.6, -18), (0, 3.8, 0), (0, 4, 7)], [3, 4.6, 4.8, 4.2], 12, 'telo', el=.75)
for sx in (-1, 1):
    trba(s, [(sx * 5.2, 5.6, -32), (sx * 5.6, 6, -27), (sx * 5.6, 5.8, -20), (sx * 5.2, 5, -15)], [1.5, 5, 5, 1.8], 12, 'telo', el=1.05)
    trba(s, [(sx * 6.6, 2.2, -22), (sx * 7, 2, -14), (sx * 7, 1.8, -8)], [2.4, 2.1, 1.8], 10, 'telo', el=.85)
    trba(s, [(sx * 5, 8.4, 3), (sx * 5.6, 3.4, 8.5), (sx * 5.7, 2.5, 16), (sx * 5.7, 2.3, 26), (sx * 5.6, 2.0, 31.5), (sx * 5.5, 1.5, 33)], [3.6, 3.0, 2.7, 2.6, 2.4, 1.4], 12, 'telo', el=.92)
    [trba(s, [(sx * 5.6 + o, 1.4, 30.5), (sx * 5.6 + o, 1.2, 33.4)], .55, 6, 'telo') for o in (-1.4, -.45, .45, 1.4)]
trba(s, [(0, 7.6, 3), (0, 11.2, 8.4), (0, 14.4, 10.6), (0, 16.4, 11.2)], [5.6, 4.6, 2.9, 2.4], 12, 'telo')
trba(s, [(6.4, 3, -34), (8, 2.2, -30), (8.8, 1.6, -22), (8.6, 1.6, -16), (8, 2.2, -13)], [.9, .9, .8, .8, 1.1], 6, 'telo')
# немесът: шапка над черепа и две крила до гърдите
trba(s, [(0, YC + .2, ZB - .7), (0, YC + .4, ZB + .4), (0, YC + .5, ZC - .6), (0, YC + .6, ZC + .2)], [.8, HX * 1.02, HX * 1.1, HX * .95], 14, 'telo', el=1.1)
YB = P0[1] + 4.9; trba(s, [(HX * .99 * math.cos(t), YB, ZC + (ZF - ZC - .45) * math.sin(t)) for t in [k * math.pi / 12 for k in range(13)]], .26, 6, 'telo')
def W_(y): k = min(1, max(0, (YB - .3 - y) / 3.2)); return HX * (1.04 + .62 * k * k * (3 - 2 * k))
for y in [YB - .1 - .32 * i for i in range(22)]:
    w = W_(y); dz = (ZC - ZB + .5) * (1.04 + .25 * min(1, (YB - y) / 4)); t1 = math.radians(100 + 22 * min(1, max(0, (YB - 3.5 - y) / 3)))
    trba(s, [(w * math.sin(t), y, ZC + .5 - dz * math.cos(t)) for t in [-t1 + 2 * t1 * k / 16 for k in range(17)]], .42, 5, 'telo')
trba(s, [(0, YC - .5, ZB - .2), (0, YC - 4.5, ZB - .6)], [HX * .9, HX * .5], 8, 'telo', el=.5, up=(0, 0, 1))
T0, T1 = voksel(s, .32, [9000, 1300], 2)
def slagay(q, T, glava):
    for t in T:
        a, c_, e = (Vector(p) for p in t); n = (c_ - a).cross(e - a)
        if n.length < 1e-9: continue
        n.normalize(); cy = (a.y + c_.y + e.y) / 3; cz = (a.z + c_.z + e.z) / 3; cx = (a.x + c_.x + e.x) / 3; nem = cy > YC - 7.5 and abs(cz - ZC) < 6 and not glava and not (abs(cx) < HX * .95 and cy < P0[1] + .3 and cz > ZC - .5)
        if glava: ce, uv = 'lice', [((p.x + 4) / 8, (p.y - P0[1] + .5) / 8) for p in (a, c_, e)]
        elif nem: ce, uv = 'nemes', [((p.x + p.z * .3 + 6) / 12, (p.y - YC + 8) / 10) for p in (a, c_, e)]
        elif n.y > .72: ce, uv = 'grb', [((p.x + 20) / 40, (p.z + 40) / 80) for p in (a, c_, e)]
        elif abs(n.x) > abs(n.z): ce, uv = 'telo', [((p.z + 40) / 80, p.y / 21) for p in (a, c_, e)]
        else: ce, uv = 'telo', [((p.x + 20) / 80 + .25, p.y / 21) for p in (a, c_, e)]
        q.face([tuple(p) for p in (a, c_, e)], [uvp(ce, min(1, max(0, u)), min(1, max(0, v))) for u, v in uv])
slagay(b, T0, False); slagay(b, GL[0], True); slagay(l, T1, False); slagay(l, GL[1], True)
# ---- ямата и скалните стени, отпред — храмът
for q in (b, l):
    d = q is b; r = R_(100, 82, 0, 2); pokriv(q, (-50, 50, -48, 40), 0, 'pod', 16 if d else None)
    for w in ((-100, -50, -80, 40), (50, 100, -80, 40), (-50, 50, -80, -48), (-100, -22, 40, 84), (22, 100, 40, 84)): kutia(q, w, -.5, 9 + (w[2] < -60) * 1.5, 'skala', 'pyasak')
    kutia(q, (-22, 22, 40, 84), -.5, 0, 'pod', 'pod')
    if d:
        for x0 in (-20, 8): kutia(q, (x0, x0 + 12, 52, 72), 0, 5.5, 'blok', 'blok'); [kutia(q, (x0 + 1 + 3.4 * k, x0 + 2.6 + 3.4 * k, 49, 50.6), 0, 6.5, 'blok', 'blok') for k in range(3)]
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((95, 60, 120), (0, 6, -2), 34, 1000, 1000), 'lice': ((9, 17, 34), (0, 16.4, 11), 30, 1000, 1000), 'otstrani': ((70, 18, 8), (0, 8, -2), 30, 1000, 1000), 'otpred': ((0, 10, 70), (0, 10, 0), 34, 1000, 1000), 'otzad': ((-60, 40, -90), (0, 6, -10), 32, 1000, 1000)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('sphinx', 73, 0, ['cyala']), sila=1.4, az=-40)
