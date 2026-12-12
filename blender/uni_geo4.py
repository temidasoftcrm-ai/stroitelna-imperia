# uni_geo4.py — тръби по пътека, плочки върху многоъгълник, дръвче, кон, тяло от раздели с воксел (11.12.2026, върху uni_geo3.py).
from uni_geo3 import *
def trba(q, pts, rad, n, cell, reps=1, kap=True, el=1.0, up=(0, 1, 0), rot=0.0, v=(0, 1), kapc=None):
    """Тръба по точки pts с радиуси rad (число или списък); el — сплескване по втората ос."""
    P_ = [Vector(p) for p in pts]; m = len(P_); rad = rad if isinstance(rad, (list, tuple)) else [rad] * m; K = []; S = [0.0]; [S.append(S[-1] + (b - a).length) for a, b in zip(P_, P_[1:])]
    for i in range(m):
        d = (P_[min(i + 1, m - 1)] - P_[max(i - 1, 0)]).normalized(); u = Vector(up); u = Vector((1, 0, 0)) if abs(d.dot(u)) > .97 else u; s = u.cross(d).normalized(); t = d.cross(s).normalized()
        K.append([tuple(P_[i] + s * rad[i] * math.cos(rot + 2 * math.pi * k / n) + t * rad[i] * el * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)])
    for i in range(m - 1):
        v0, v1 = (v[0] + (v[1] - v[0]) * S[j] / S[-1] for j in (i, i + 1))
        for k in range(n): j = (k + 1) % n; u0 = (k * reps / n) % 1; u0 = 0 if u0 > .9999 else u0; q.q([K[i][k], K[i][j], K[i + 1][j], K[i + 1][k]], cell, u0, min(1, u0 + reps / n), v0, v1)
    if kap:
        for R_k, c, s in ((K[0], P_[0], -1), (K[-1], P_[-1], 1)):
            for k in range(n): a, b = R_k[k], R_k[(k + 1) % n]; q.t([a, b, tuple(c)] if s > 0 else [b, a, tuple(c)], kapc or cell)
def _klip(p, ax, g, s):
    o = []
    for a, b in zip(p, p[1:] + p[:1]):
        da, db = s * (a[ax] - g), s * (b[ax] - g)
        if da >= 0: o.append(a)
        if da * db < 0: t = da / (da - db); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return o
def pol(q, pts, y, cell, tile=None, c=None):
    """Площ по звездообразен контур (x, z), гледан отвън отляво надясно; tile — големина на плочката."""
    cx, cz = c or (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
        tr = [tuple(a), tuple(b), (cx, cz)]
        if not tile: q.t([(x, y, z) for x, z in tr], cell); continue
        for i in range(math.floor(min(p[0] for p in tr) / tile), math.ceil(max(p[0] for p in tr) / tile)):
            s = _klip(_klip(tr, 0, i * tile, 1), 0, (i + 1) * tile, -1)
            if len(s) < 3: continue
            for j in range(math.floor(min(p[1] for p in s) / tile), math.ceil(max(p[1] for p in s) / tile)):
                r = _klip(_klip(s, 1, j * tile, 1), 1, (j + 1) * tile, -1); r = [p for k, p in enumerate(r) if math.dist(p, r[k - 1]) > 1e-3]
                if len(r) > 2: q.face([(x, y, z) for x, z in r], [uvp(cell, x / tile - i, 1 - z / tile + j) for x, z in r])
krag = lambda R, n, c=(0, 0), kz=1.0, rot=0.0: [(c[0] + R * math.cos(rot - 2 * math.pi * k / n), c[1] + R * kz * math.sin(rot - 2 * math.pi * k / n)) for k in range(n)]
def dyrvo(q, x, z, h, y=0.0, cell='dyrvo', stv='stvol', n=7): konus(q, h * .045, y, h * .035, y + h * .35, 5, stv, 0, 1, (x, z)); konus(q, h * .12, y + h * .28, h * .33, y + h * .6, n, cell, x, 2, (x, z)); kupol(q, (x, z), h * .33, y + h * .6, h * .4, n, cell, 2, SFERA[::2], rot=x)
def kon3(q, c, y, h, cell, n=7, faza=0, det=True):
    """Кон в ход, с лице към +Z; h — височина до главата."""
    p = lambda x, yy, z: (c[0] + x * h, y + yy * h, c[1] + z * h); trba(q, [p(0, .52, -.40), p(0, .54, -.33), p(0, .53, -.15), p(0, .52, .05), p(0, .55, .22), p(0, .58, .30)], [.06 * h, .145 * h, .15 * h, .145 * h, .15 * h, .07 * h], n, cell)
    trba(q, [p(0, .54, .20), p(0, .72, .33), p(0, .88, .38)], [.12 * h, .085 * h, .065 * h], n, cell); trba(q, [p(0, .93, .33), p(0, .90, .42), p(0, .78, .54)], [.05 * h, .07 * h, .04 * h], n, cell)
    if not det: [trba(q, [p(x, 0, z), p(x, .5, z)], .05 * h, 3, cell) for x in (-.07, .07) for z in (-.3, .2)]; return
    trba(q, [p(0, .60, -.38), p(0, .52, -.50), p(0, .28, -.54)], [.03 * h, .05 * h, .015 * h], 5, cell); q.q([p(.012, .60, .16), p(.012, .72, .24), p(.012, 1.0, .30), p(.012, .94, .36)], cell); q.q([p(-.012, .94, .36), p(-.012, 1.0, .30), p(-.012, .72, .24), p(-.012, .60, .16)], cell)
    [konus(q, .022 * h, y + .95 * h, 0, y + 1.03 * h, 4, cell, 0, 1, (c[0] + s * .035 * h, c[1] + .345 * h)) for s in (-1, 1)]
    for k, (x, z, zad) in enumerate(((-.075, .22, 0), (.075, .22, 0), (-.08, -.30, 1), (.08, -.30, 1))):
        if (k + faza) % 4 == 0: L = [p(x, .48, z), p(x, .40, z + .18), p(x, .22, z + .14)]
        elif zad: L = [p(x, .50, z), p(x, .26, z - .07), p(x, .0, z + .02)]
        else: L = [p(x, .48, z), p(x, .25, z + .02), p(x, .0, z - .01)]
        trba(q, L, [.07 * h, .038 * h, .032 * h], 5, cell)
def voksel(s, razmer, tri, glad=2):
    """Помощна мрежа s (затворени части) → обединено тяло; връща триъгълници [(p, p, p)] в координатите на three."""
    o = s.obj('vox'); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = razmer; g = o.modifiers.new('s', 'SMOOTH'); g.iterations = glad; g.factor = .5
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.data = me; R = []; me.calc_loop_triangles(); T0 = len(me.loop_triangles)
    for t in tri:
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, t / T0); bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); m2.calc_loop_triangles(); V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]; R.append([tuple(V[i] for i in f.vertices) for f in m2.loop_triangles]); ev.to_mesh_clear(); o.modifiers.clear()
    bpy.data.objects.remove(o); return R
