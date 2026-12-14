# uni_geo10b.py — паркове (12.12.2026, част 10: sentral_park, arka_vashington), върху uni_geo5.py:
#   площ с дупки и плочки по света, алеи-ленти, скали от шист, импостори на дървета от библиотеката, лампи със светло петно, пейки, лодки, басейни, ангел (глава от Ева + воксел).
import json
from uni_geo5 import *
from uni_geo4 import _klip
from mathutils import geometry as MG
PI = math.pi
class RT:
    """Обвивка над B: завърта на произволен ъгъл a около Y (като rotation.y в three: +X → (cos a, 0, −sin a)) и мести с (dx, dz)."""
    def __init__(s, base, a=0.0, dx=0.0, dz=0.0): s.base, s.c, s.s, s.dx, s.dz = base, math.cos(a), math.sin(a), dx, dz
    def face(s, pts, uvs): s.base.face([(s.dx + p[0] * s.c + p[2] * s.s, p[1], s.dz - p[0] * s.s + p[2] * s.c) for p in pts], uvs)
    def __call__(s, u, v): return (s.dx + u * s.c + v * s.s, s.dz - u * s.s + v * s.c)
    q = B.q; t = B.t
def ploshta(pts): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, list(pts[1:]) + [pts[0]])) / 2      # < 0 ⇔ лицето гледа нагоре
def nagore(pts): return list(pts) if ploshta(pts) < 0 else list(pts)[::-1]
def _plochki(q, tr, cell, tile, Y):
    for i in range(math.floor(min(p[0] for p in tr) / tile), math.ceil(max(p[0] for p in tr) / tile)):
        s = _klip(_klip(tr, 0, i * tile, 1), 0, (i + 1) * tile, -1)
        if len(s) < 3: continue
        for j in range(math.floor(min(p[1] for p in s) / tile), math.ceil(max(p[1] for p in s) / tile)):
            r = _klip(_klip(s, 1, j * tile, 1), 1, (j + 1) * tile, -1); r = [p for k, p in enumerate(r) if math.dist(p, r[k - 1]) > 1e-3]
            if len(r) > 2 and abs(ploshta(r)) > 1e-4: q.face([(x, Y(x, z), z) for x, z in r], [uvp(cell, x / tile - i, 1 - z / tile + j) for x, z in r])
def plosht(q, konturi, y, cell, tile, yf=None):
    """Хоризонтална площ: konturi[0] — външният контур (x, z), останалите — дупки (езеро, площад); плочки tile м, UV по света; yf(x, z) — височина вместо y."""
    P = [tuple(p) for K in konturi for p in K]; T = MG.tessellate_polygon([[Vector((x, z, 0.0)) for x, z in K] for K in konturi]); Y = yf or (lambda x, z: y)
    for t in T:
        tr = nagore([P[i] for i in t])
        if abs(ploshta(tr)) > 1e-5: _plochki(q, tr, cell, tile, Y)
def vytre(p, K):
    """Точката p вътре в многоъгълника K?"""
    c = False; x, z = p
    for (x0, z0), (x1, z1) in zip(K, list(K[1:]) + [K[0]]):
        if (z0 > z) != (z1 > z) and x < x0 + (x1 - x0) * (z - z0) / (z1 - z0): c = not c
    return c
def gladko(pts, k=5, zatv=False):
    """Гладка крива (Catmull-Rom) през точките (x, z)."""
    P = [Vector(p) for p in pts]; n = len(P); o = []
    for i in range(n if zatv else n - 1):
        a, b, c, d = P[(i - 1) % n if zatv else max(0, i - 1)], P[i], P[(i + 1) % n], P[(i + 2) % n if zatv else min(n - 1, i + 2)]
        for j in range(k): t = j / k; v = .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); o.append((v.x, v.y))
    return o if zatv else o + [tuple(P[-1])]
def otstap(pts, d, zatv=False):
    """Успоредна линия на разстояние d (вляво от посоката на движение, гледано отгоре с Z надолу)."""
    n = len(pts); o = []
    for i in range(n):
        a, b = pts[(i - 1) % n if zatv else max(0, i - 1)], pts[(i + 1) % n if zatv else min(n - 1, i + 1)]; tx, tz = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, tz) or 1; o.append((pts[i][0] + tz / L * d, pts[i][1] - tx / L * d))
    return o
def dylzhina(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
def po_pateka(pts, s):
    """Точка и посока (ъгъл в three) на разстояние s по пътеката."""
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if s <= L or b is pts[-1]: t = min(1, s / L) if L else 0; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), math.atan2(-(b[1] - a[1]), b[0] - a[0])
        s -= L
def alea(q, pts, w, cell, tile, y=.05, yf=None):
    """Алея-лента по пътеката pts (x, z), широка w; u — през ширината, v — по дължината (tile м)."""
    Lp, Rp = otstap(pts, w / 2), otstap(pts, -w / 2); Y = yf or (lambda x, z: y); s = 0.0
    for i in range(len(pts) - 1):
        L = math.dist(pts[i], pts[i + 1]); a = 0.0
        if L < 1e-4: continue
        while a < L - 1e-4:
            v = (s / tile) % 1.0; v = 0.0 if v > .9999 else v; m = min(L - a, (1 - v) * tile); e = lambda K, t: (K[i][0] + (K[i + 1][0] - K[i][0]) * t, K[i][1] + (K[i + 1][1] - K[i][1]) * t)
            p = [e(Lp, a / L), e(Rp, a / L), e(Rp, (a + m) / L), e(Lp, (a + m) / L)]; uv = [(0, v), (1, v), (1, v + m / tile), (0, v + m / tile)]
            if ploshta(p) > 0: p, uv = p[::-1], uv[::-1]
            q.face([(x, Y(x, z), z) for x, z in p], [uvp(cell, *t) for t in uv]); a += m; s += m
def skala(q, x, z, r, h, cell='shist', n=7, y=0.0, kz=1.0, rot=0.0, rnd=random):
    """Скала (шист): неправилен купол с n страни и 4 пояса (вкопан 0,4 м)."""
    P_ = [(1.0, -.4), (1.0, .3), (.78, .72), (.38, 1.0)]; R = [[rnd.uniform(.8, 1.15) for _ in range(n)] for _ in P_]
    V = [[(x + r * f * R[j][k] * math.cos(rot - 2 * PI * k / n), y + h * hf + (rnd.uniform(-.1, .1) * h if j else 0), z + r * kz * f * R[j][k] * math.sin(rot - 2 * PI * k / n)) for k in range(n)] for j, (f, hf) in enumerate(P_)]
    for j in range(len(P_) - 1):
        for k in range(n): m = (k + 1) % n; q.q([V[j][k], V[j][m], V[j + 1][m], V[j + 1][k]], cell, k / n, (k + 1) / n, j / 3, (j + 1) / 3)
    top = (x + rnd.uniform(-.15, .15) * r, y + h * 1.06, z + rnd.uniform(-.15, .15) * r)
    for k in range(n): q.t([V[-1][k], V[-1][(k + 1) % n], top], cell, ((k / n, .9), ((k + 1) / n, .9), ((k + .5) / n, 1)))
# ---------------- дървета: импостори от библиотеката (uni_atlas10b.impostor)
IMP = {}
def imp_zaredi(ime): IMP.update(json.load(open(os.path.join(U.HERE, 'out', f'atlas_{ime}_imp.json'))))
def darvo(q, x, z, vid, h, rot=0.0, y=0.0, lod=0):
    """Дърво vid (напр. 'dab_1') високо h: 2 кръстосани вертикални квадчета + 1 хоризонтално на 0,6 h (LOD1: 1 + 1). Материалът е двустранен."""
    xa, xb, ya, yb, ga, gb, gc, gd, H = IMP[vid]; k = h / H
    for a in ((rot, rot + PI / 2) if lod == 0 else (rot + PI / 4,)):
        ca, sa = math.cos(a), math.sin(a); P_ = lambda u, yy: (x + u * k * ca, y + yy * k, z - u * k * sa)
        q.q([P_(xa, ya), P_(xb, ya), P_(xb, yb), P_(xa, yb)], 'imp_' + vid)
    ca, sa = math.cos(rot), math.sin(rot); G = lambda bx, by: (x + k * (bx * ca - by * sa), y + .6 * h, z + k * (-bx * sa - by * ca))
    p = [G(ga, gc), G(gb, gc), G(gb, gd), G(ga, gd)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if ploshta([(a[0], a[2]) for a in p]) > 0: p, uv = p[::-1], uv[::-1]
    q.face(p, [uvp('imp_' + vid + '_g', *t) for t in uv])
# ---------------- улично обзавеждане
def lampa(q, x, z, h=4.0, y=0.0, lod=0):
    """Паркова лампа (чугунен стълб, фенер с топло стъкло) — 'stvol' + 'fener'."""
    if lod: konus(q, .1, y, .06, y + h, 3, 'stvol', 0, 1, (x, z)); konus(q, .22, y + h, .22, y + h + .55, 3, 'fener', 0, 1, (x, z)); return
    konus(q, .2, y, .12, y + .6, 4, 'stvol', PI / 4, 1, (x, z)); konus(q, .09, y + .6, .06, y + h, 4, 'stvol', PI / 4, 1, (x, z))
    konus(q, .12, y + h, .26, y + h + .55, 5, 'fener', 0, 1, (x, z)); konus(q, .3, y + h + .55, 0, y + h + .9, 5, 'stvol', 0, 1, (x, z))
def petno(q, x, z, a, s, y, cell='luch'):
    """Светло петно s×s под лампа (денем — като алеята)."""
    ca, sa = math.cos(a), math.sin(a); p = [(x + u * ca + v * sa, z - u * sa + v * ca) for u, v in ((-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2))]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if ploshta(p) > 0: p, uv = p[::-1], uv[::-1]
    q.face([(px, y, pz) for px, pz in p], [uvp(cell, *t) for t in uv])
def pejka(q, x, z, a, y=0.0, lod=0, cell='pejka'):
    """Паркова пейка 1,8 м с облегалка; лицето към местна +Z (a — ъгъл като в three)."""
    r = RT(q, a, x, z); greda(r, (-.9, y + .44, .02), (.9, y + .44, .02), .46, cell, h=.07)
    if lod: return
    greda(r, (-.9, y + .78, -.22), (.9, y + .78, -.22), .05, cell, h=.36)
    for s in (-.78, .78): greda(r, (s, y, .02), (s, y + .41, .02), .06, 'stvol', h=.42)
def lodka(q, x, z, a, y=-.45, cell='lodka', vytr='lodka_v', grebec=True, lod=0, faza=0.0):
    """Гребна лодка 4,2 × 1,45 м (носът към местна +X), гребец с весла."""
    r = RT(q, a, x, z); K = sam_orient([(-2.0, 0), (-1.75, .62), (0, .72), (1.4, .56), (2.2, 0), (1.4, -.56), (0, -.72), (-1.75, -.62)]); Kd = [(u * .82, v * .72) for u, v in K]
    lent(r, Kd, K, y - .12, y + .32, cell, .44); plocha(r, [(u * .93, v * .93) for u, v in K], y + .1, vytr)
    if lod: return
    for u in (-.9, .25): greda(r, (u, y + .2, -.66), (u, y + .2, .66), .26, vytr, h=.05)
    if grebec:
        figura(r, (-.1, 0), y + .12, 1.25, 'chovek', 5, -PI / 2, sed=True)
        for s in (-1, 1): greda(r, (.05, y + .62, s * .3), (-.7 + .4 * math.sin(faza), y + .1, s * 1.9), .06, 'stvol', h=.04); greda(r, (-.7 + .4 * math.sin(faza), y + .1, s * 1.9), (-.95 + .4 * math.sin(faza), y - .05, s * 2.25), .18, 'stvol', h=.02)
def bazen(q, c, R, h, t, kam, voda, n, yv=None, vytr=None):
    """Кръгъл басейн: ръб висок h и дебел t, вода на yv."""
    konus(q, R, 0, R, h, n, kam, 0, max(1, n // 8), c); konus(q, R, h, R - t, h, n, kam, 0, max(1, n // 8), c, (.9, 1)); konus(q, R - t, h, R - t, 0, n, vytr or kam, 0, max(1, n // 8), c)
    yv = h * .7 if yv is None else yv; konus(q, R - t, yv, 0, yv, n, voda, 0, 1, c)
# ---------------- ангел: глава от нашата Ева + тяло от части → воксел
def angel_tela(H=2.5, tri=(1700, 230), gl_tri=(600, 70)):
    """Ангел (крила, лице към +Z, стъпил на y = 0, висок H до темето): връща ([△ LOD0], [△ LOD1]) като в voksel."""
    k = H / 2.5; s = B(); p = lambda x, y, z: (x * k, y * k, z * k)
    trba(s, [p(0, 0, .02), p(0, .5, .0), p(0, .95, -.02), p(0, 1.42, .0)], [.36 * k, .3 * k, .25 * k, .2 * k], 12, 'bronz', el=.78)      # хитонът
    trba(s, [p(.04, .05, .16), p(.1, .5, .14), p(.12, .95, .06)], [.09 * k, .1 * k, .1 * k], 6, 'bronz')      # пристъпващият крак под плата
    trba(s, [p(0, 1.38, 0), p(0, 1.66, .01), p(0, 1.9, 0), p(0, 2.02, .01)], [.2 * k, .22 * k, .14 * k, .07 * k], 10, 'bronz', el=.72)      # торсът, шията
    trba(s, [p(-.16, -.02, -.12), p(-.05, .35, -.28), p(.0, .9, -.2)], [.12 * k, .14 * k, .1 * k], 7, 'bronz', el=.6)      # плат, развян назад
    trba(s, [p(.2, 1.86, 0), p(.3, 1.66, .22), p(.32, 1.62, .5), p(.34, 1.6, .62)], [.07 * k, .06 * k, .05 * k, .04 * k], 7, 'bronz')      # дясната ръка благославя напред
    trba(s, [p(.34, 1.6, .6), p(.37, 1.58, .74)], [.05 * k, .02 * k], 6, 'bronz', el=.35)
    trba(s, [p(-.2, 1.86, 0), p(-.28, 1.56, .1), p(-.12, 1.62, .2)], [.07 * k, .06 * k, .05 * k], 7, 'bronz')      # лявата държи лилията
    trba(s, [p(-.12, 1.3, .23), p(-.08, 1.8, .26), p(-.05, 2.15, .3)], .016 * k, 4, 'bronz'); trba(s, [p(-.05, 2.12, .3), p(-.05, 2.24, .32)], [.03 * k, .07 * k], 6, 'bronz')
    for sx in (-1, 1):      # крилата: два плоски пласта, разперени назад и нагоре
        trba(s, [p(sx * .1, 1.84, -.14), p(sx * .45, 2.12, -.3), p(sx * .74, 2.55, -.36), p(sx * .84, 2.95, -.32), p(sx * .8, 3.12, -.28)], [.09 * k, .2 * k, .2 * k, .12 * k, .03 * k], 8, 'bronz', el=.22, up=(0, 0, 1))
        trba(s, [p(sx * .12, 1.7, -.16), p(sx * .5, 1.78, -.32), p(sx * .78, 2.1, -.38), p(sx * .86, 2.38, -.36)], [.08 * k, .17 * k, .12 * k, .03 * k], 8, 'bronz', el=.22, up=(0, 0, 1))
        trba(s, [p(sx * .3, 1.62, -.26), p(sx * .5, 1.3, -.34), p(sx * .56, 1.0, -.36)], [.12 * k, .1 * k, .02 * k], 6, 'bronz', el=.22, up=(0, 0, 1))
    T0, T1 = voksel(s, .03 * k, list(tri), 2)
    pr_ = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser('~/3D_biblioteka/nashi/hora/tyalo/eva.glb')); nov = set(bpy.data.objects) - pr_
    bpy.context.view_layer.update(); koja = next(o for o in nov if o.name.startswith('koja')); dg = bpy.context.evaluated_depsgraph_get(); ev = koja.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    gi = {x.index: x.name for x in koja.vertex_groups}; nm = [gi[max(v.groups, key=lambda w: w.weight).group] if len(v.groups) else '' for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(M); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if 'Head' not in nm[v.index]], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); ev.to_mesh_clear()
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    for o in nov: bpy.data.objects.remove(o)
    zs = [v.co.z for v in bm.verts]; xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; SK = .3 * k / (max(zs) - min(zs)); HC = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)))
    for v in bm.verts: q_ = (v.co - HC) * SK; v.co = Vector((q_.x, q_.y - .02 * k, q_.z + 2.0 * k))
    mh = bpy.data.meshes.new('gl'); bm.to_mesh(mh); bm.free(); oh = bpy.data.objects.new('gl', mh); bpy.context.scene.collection.objects.link(oh); R = []
    for t in gl_tri:
        d = oh.modifiers.new('d', 'DECIMATE'); oh.data.calc_loop_triangles(); d.ratio = min(1, t / len(oh.data.loop_triangles)); bpy.context.view_layer.update(); e = oh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); m2.calc_loop_triangles()
        V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]; R.append([tuple(V[i] for i in f.vertices) for f in m2.loop_triangles]); e.to_mesh_clear(); oh.modifiers.clear()
    bpy.data.objects.remove(oh); return T0 + R[0], T1 + R[1]
def slozhi(q, T, c, y, cell, a=0.0, sk=1.0):
    """Слага готови △ (от voksel / angel_tela) в c (x, z) на височина y, завъртяни на a; UV — проекция отпред в клетката."""
    ca, sa = math.cos(a), math.sin(a)
    for t in T:
        P_ = [(c[0] + sk * (x * ca + z * sa), y + sk * yy, c[1] + sk * (-x * sa + z * ca)) for x, yy, z in t]
        q.face(P_, [uvp(cell, min(1, max(0, .5 + (x + z * .4) / 2.4)), min(1, max(0, yy / 3.3))) for x, yy, z in t])
