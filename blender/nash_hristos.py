# НАШИЯТ ХРИСТОС СПАСИТЕЛЯ (11.12.2026) вместо assets/heavy/lm/redeemer.glb: статуя 30 м с разперени ръце (28 м) на пиедестал 8 м с параклис, върху върха Корковадо (тераса на 20 м, скали, гора); гледа към +Z.
#   ./uni.sh hristos
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('hristos', seed=1931, grub=.85); b, l = B(), B(); YP = 20.0; YS = YP + 8.0
# ---- лицето от Ева (главата леко наведена)
pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser('~/3D_biblioteka/nashi/hora/tyalo/eva.glb')); nov = set(bpy.data.objects) - pr
bpy.context.view_layer.update(); koja = bpy.data.objects['koja']; dg = bpy.context.evaluated_depsgraph_get(); ev = koja.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
gi = {x.index: x.name for x in koja.vertex_groups}; nm = [gi[max(v.groups, key=lambda q: q.weight).group] if len(v.groups) else '' for v in me.vertices]
bm = bmesh.new(); bm.from_mesh(me); bm.transform(M); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if 'Head' not in nm[v.index]], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); ev.to_mesh_clear()
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
for o in nov: bpy.data.objects.remove(o)
from mathutils import Matrix
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]; SK = 3.3 / (max(zs) - min(zs)); HC = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs))); P0 = (0, YS + 25.3, .55)
Rt = Matrix.Rotation(math.radians(-12), 3, 'X')
for v in bm.verts: p = Rt @ ((v.co - HC) * SK); p.x *= 1.08; v.co = Vector((p.x + P0[0], p.y - P0[2], p.z + P0[1]))
HX = max(abs(v.co.x) for v in bm.verts); ZF = max(-v.co.y for v in bm.verts); ZB = min(-v.co.y for v in bm.verts); YT = max(v.co.z for v in bm.verts); ZC = (ZF + ZB) / 2; YC = P0[1] + 1.9
mh = bpy.data.meshes.new('gl'); bm.to_mesh(mh); bm.free(); oh = bpy.data.objects.new('gl', mh); bpy.context.scene.collection.objects.link(oh)
def tri_o(o, t):
    d = o.modifiers.new('d', 'DECIMATE'); o.data.calc_loop_triangles(); d.ratio = min(1, t / len(o.data.loop_triangles)); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); m2.calc_loop_triangles()
    V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]; R = [tuple(V[i] for i in f.vertices) for f in m2.loop_triangles]; e.to_mesh_clear(); o.modifiers.clear(); return R
GL = [tri_o(oh, 2200), tri_o(oh, 220)]; bpy.data.objects.remove(oh)
# ---- тялото: части → воксел (у от стъпалата на статуята, после + YS)
s = B(); Y = lambda y: YS + y
prof = [(0, 3.1, 2.0), (4, 3.0, 1.9), (9, 2.85, 1.8), (13, 2.75, 1.75), (17, 3.1, 1.95), (20.5, 3.6, 2.1), (23.2, 3.9, 2.0), (24.4, 3.2, 1.7), (25.0, 1.2, 1.0)]
for (y0, a0, c0), (y1, a1, c1) in zip(prof, prof[1:]): trba(s, [(0, Y(y0), 0), (0, Y(y1), 0)], [a0, a1], 16, 'kamen', el=c0 / a0, up=(0, 0, 1), kap=True)
for k in range(15):
    t = math.pi * (k / 14 - .5) * 1.7; x, z = 2.85 * math.sin(t), 1.85 * math.cos(t); trba(s, [(x * 1.04, Y(.2), z * 1.05), (x * .98, Y(12.4), z * 1.0)], [.38, .24], 5, 'kamen')
    xb, zb = 2.85 * math.sin(t + math.pi), 1.85 * math.cos(t + math.pi); trba(s, [(xb * 1.03, Y(.2), zb * 1.04), (xb * .97, Y(12), zb)], [.34, .2], 5, 'kamen')
trba(s, [(2.85 * math.cos(t), Y(12.9), 1.82 * math.sin(t)) for t in [k * math.pi / 10 for k in range(21)]], .32, 5, 'kamen', kap=False)
for sx in (-1, 1):
    trba(s, [(sx * .9, Y(.5), 1.6), (sx * .9, Y(.4), 2.6)], [.55, .45], 6, 'kamen')
    trba(s, [(sx * 2.2, Y(22.6), 0), (sx * 4.5, Y(22.9), 0), (sx * 7.5, Y(23.2), 0), (sx * 10, Y(23.45), 0), (sx * 12.6, Y(23.7), 0)], [1.5, 1.2, 1.0, .9, .75], 12, 'kamen', el=1.45)
    trba(s, [(sx * 9.6, Y(23.35), 0), (sx * 11.2, Y(23.3), 0), (sx * 12.5, Y(23.25), 0)], [.95, 1.05, 1.0], 10, 'kamen', el=1.35)      # отворът на ръкава
    trba(s, [(sx * 12.7, Y(23.9), .05), (sx * 14.2, Y(23.85), .25)], [.42, .3], 6, 'kamen', el=2.3); trba(s, [(sx * 13.0, Y(24.4), .35), (sx * 13.6, Y(24.9), .6)], .2, 5, 'kamen')
trba(s, [(0, Y(24), 0), (0, Y(25.2), .1), (0, Y(25.9), .25)], [1.0, .85, .7], 8, 'kamen')
trba(s, [(0, YC + .1, ZB - .2), (0, YC + .3, ZB + .5), (0, YC + .4, ZC - .1), (0, YC + .2, ZC + .5)], [.4, HX * 1.06, HX * 1.12, HX * .9], 12, 'kamen', el=1.12)
for sx in (-1, 1): trba(s, [(sx * HX * .95, YC - .2, ZC - .2), (sx * HX * 1.1, YC - 1.6, ZC - .4), (sx * HX * 1.05, Y(24.4), ZC - .6)], [.55, .6, .5], 6, 'kamen', el=1.5)
trba(s, [(0, YC - .5, ZB + .1), (0, Y(24.6), ZB - .1)], [HX * .9, HX * .9], 8, 'kamen', el=.6)
trba(s, [(0, P0[1] + .55, ZF - .55), (0, P0[1] - .1, ZF - .35)], [HX * .62, .35], 8, 'kamen', el=.8)
T0, T1 = voksel(s, .14, [9500, 1300], 2)
def slagay(q, T, glava):
    for t in T:
        a, c_, e = (Vector(p) for p in t); n = (c_ - a).cross(e - a)
        if n.length < 1e-9: continue
        n.normalize()
        if glava: ce, uv = 'lice', [((p.x + 2) / 4, (p.y - YS - 23) / 5) for p in (a, c_, e)]
        elif abs(n.y) > .7: ce, uv = 'kamen', [((p.x + 15) / 30, (p.z + 15) / 30) for p in (a, c_, e)]
        elif abs(n.x) > abs(n.z): ce, uv = 'kamen', [((p.z + 4) / 30, (p.y - YS) / 30) for p in (a, c_, e)]
        else: ce, uv = 'kamen', [((p.x + 15) / 30, (p.y - YS) / 30) for p in (a, c_, e)]
        q.face([tuple(p) for p in (a, c_, e)], [uvp(ce, min(1, max(0, u)), min(1, max(0, v))) for u, v in uv])
slagay(b, T0, False); slagay(b, GL[0], True); slagay(l, T1, False); slagay(l, GL[1], True)
# ---- пиедесталът с параклиса, терасата, върхът
for q in (b, l):
    d = q is b
    kutia(q, R_(4.8, 4.8), YP, YP + 5, 'pied', 'pied', sides=('+x', '-z', '-x')); prosto(q, R_(4.8, 4.8), YP, YP + 5, 'pied_v', sides=('+z',)); kutia(q, R_(5.2, 5.2), YP + 5, YP + 5.6, 'pied', 'pied'); kutia(q, R_(4.1, 4.1), YP + 5.6, YS - .4, 'pied', 'pied'); kutia(q, R_(4.4, 4.4), YS - .4, YS, 'pied', 'pied')
    vyrt(q, (0, 0), [(62, 0), (55, 3), (46, 7.5), (38, 12), (31, 16), (26.5, 19.2), (25.5, YP - .3)], 18 if d else 9, 'skala', 4 if d else 2)
    vyrt(q, (0, 0), [(62, -.01), (95, -.02)], 18 if d else 9, 'gora', 4)
    pol(q, krag(25.5, 18 if d else 9, rot=.17), YP - .3, 'ploch', 8 if d else None, (0, 0)); pol(q, krag(15, 12 if d else 6), YP, 'ploch', 8 if d else None, (0, 0)); vyrt(q, (0, 0), [(15, YP - .3), (15, YP)], 12 if d else 6, 'stypki')
    if d: vyrt(q, (0, 0), [(25.4, YP - .3), (25.4, YP + 1.1), (25.0, YP + 1.1), (25.0, YP - .3)], 18, 'parapet', 6)
if True:
    for _ in range(90):
        a_ = random.uniform(0, 2 * math.pi); r = random.uniform(40, 92); h = random.uniform(8, 13); yy = max(0, 20 * (62 - r) / 36) if r < 62 else 0; dyrvo(b, r * math.cos(a_), r * math.sin(a_), h, yy * .55)
    for k in range(8): a_ = k * math.pi / 4 + .2; konus(b, .25, YP - .3, .25, YP + 2.2, 4, 'lampa', 0, 1, (24 * math.cos(a_), 24 * math.sin(a_)))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((95, 70, 150), (0, 34, 0), 34, 1000, 1300), 'statuya': ((14, 40, 48), (0, 44, 0), 34, 1000, 1300), 'lice': ((3, 53.5, 13), (0, 53.2, 0), 30, 1000, 1000), 'otstrani': ((52, 36, 0), (0, 44, 0), 34, 1000, 1300), 'otdolu': ((6, 21.5, 22), (0, 42, 0), 26, 1000, 1300)}
    snimki(o0, o1, V, ['cyala', 'statuya'], ('redeemer', 29.5, 20, ['statuya']), sila=1.3, az=-30)
