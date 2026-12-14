# uni_geo10v.py — част 10 (Кони Айлънд, 12.12.2026), върху uni_geo_ny.py: няколко обекта в един GLB с опорна точка (за анимация в играта),
#   обръч от тръба около ос z, диск с кръгъл UV, решетъчна „завеса“ по пътека с редове по височина, гладка височина по контролни точки.
import math, json, os
import bpy
from mathutils import Matrix
from uni_geo_ny import *
def obruch(q, c, R, z, r, n, cell, s=4):
    """Обръч от тръба (без капаци) около оста z; c = (x, y, z) центърът, z — отместване по оста."""
    K = [[(c[0] + (R + r * math.cos(2 * math.pi * j / s)) * math.cos(2 * math.pi * k / n), c[1] + (R + r * math.cos(2 * math.pi * j / s)) * math.sin(2 * math.pi * k / n), c[2] + z + r * math.sin(2 * math.pi * j / s)) for j in range(s)] for k in range(n)]
    for k in range(n):
        A_, C_ = K[k], K[(k + 1) % n]
        for j in range(s): i = (j + 1) % s; q.q([A_[i], A_[j], C_[j], C_[i]], cell, j / s, (j + 1) / s)
def disk(q, c, R, z, n, cell, obr=False):
    """Плосък диск в равнината xy (лице към +z, obr — към −z), UV — вписаният кръг на клетката."""
    k_ = range(n) if not obr else range(n - 1, -1, -1); a = [2 * math.pi * k / n for k in k_]
    q.face([(c[0] + R * math.cos(t), c[1] + R * math.sin(t), c[2] + z) for t in a], [uvp(cell, .5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in a])
def _poly(q, P_, UV, cell):
    o, u = [], []
    for p, t in zip(P_, UV):
        if not o or math.dist(p, o[-1]) > 1e-4: o.append(p); u.append(t)
    if len(o) > 2 and math.dist(o[0], o[-1]) < 1e-4: o.pop(); u.pop()
    if len(o) > 2: q.face(o, [uvp(cell, *x) for x in u])
def zavesa(q, A_, top, cell, th, u=None, y0=0.0, off=None):
    """Вертикална (или наклонена) решетка по пътека A_ [(x, z)] от y0 до top[i]; редове по th метра (клетката е висока th).
    u[i] — координата u за всяка точка (по подразбиране 0/1 на ръб); off(i, y) → (dx, dz) отместване на точката на височина y."""
    for i in range(len(A_) - 1):
        u0, u1 = (u[i], u[i + 1]) if u else (0, 1); t0, t1 = top[i], top[i + 1]
        if max(t0, t1) <= y0 + .05: continue
        y = y0
        while y < max(t0, t1) - 1e-4:
            yb = y + th; a0, a1 = min(max(t0, y), yb), min(max(t1, y), yb)
            p = lambda j, yy: (lambda o: (A_[j][0] + o[0], yy, A_[j][1] + o[1]))(off(j, yy) if off else (0, 0))
            _poly(q, [p(i, y), p(i + 1, y), p(i + 1, a1), p(i, a0)], [(u0, 0), (u1, 0), (u1, (a1 - y) / th), (u0, (a0 - y) / th)], cell); y = yb
def gladka(T_, s, L):
    """Монотонна кубична (Fritsch–Carlson) височина по затворен контур: T_ = [(s, h)], период L."""
    T_ = [(T_[-1][0] - L, T_[-1][1])] + list(T_) + [(T_[0][0] + L, T_[0][1]), (T_[1][0] + L, T_[1][1])]; s %= L
    d = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(T_, T_[1:])]; m = [0.0] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, len(d))] + [0.0]
    for i in range(len(T_) - 1):
        (sa, ha), (sb, hb) = T_[i], T_[i + 1]
        if sa <= s <= sb: h_ = sb - sa; t = (s - sa) / h_; return (2 * t ** 3 - 3 * t ** 2 + 1) * ha + (t ** 3 - 2 * t ** 2 + t) * h_ * m[i] + (-2 * t ** 3 + 3 * t ** 2) * hb + (t ** 3 - t ** 2) * h_ * m[i + 1]
    return T_[1][1]
class Grp:
    """Няколко обекта като един (за snimki(): .hide_render)."""
    def __init__(s, obs): s.obs = obs
    @property
    def hide_render(s): return s.obs[0].hide_render
    @hide_render.setter
    def hide_render(s, v):
        for o in s.obs: o.hide_render = v
def kraj_mnogo(chasti, gladko=None):
    """chasti = [(суфикс, B за LOD0, B за LOD1, опора (x, y, z) в three или None)] → <име>.glb и <име>_lod1.glb с отделни обекти
    (<име><суфикс>); обект с опора има началото си там (въртене/движение в играта). Връща (Grp LOD0, Grp LOD1)."""
    O = ([], []); E = []
    for suf, b0, b1, op in chasti:
        for k, (bb, s) in enumerate(((b0, ''), (b1, '_lod1'))):
            o = bb.obj(U.IME + suf + s + ('_mesh' if op else ''), gladko)
            if op:      # празен родител в опората, мрежата е дете с нулево отместване → meshopt (квантуване) пипа само детето, опората остава
                t = T(op); o.data.transform(Matrix.Translation(-t)); e = bpy.data.objects.new(U.IME + suf + s, None); bpy.context.scene.collection.objects.link(e); e.location = t; o.parent = e; E.append(e)
            O[k].append(o)
    bpy.context.view_layer.update(); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); inf = dict(ime=U.IME, obekti={})
    for obs, s in ((O[0], ''), (O[1], '_lod1')):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs + [o.parent for o in obs if o.parent]]; bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.export_scene.gltf(filepath=os.path.join(U.OUT, U.IME + s + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE')
        inf['tri' + (s or '_lod0')] = sum(tri(o) for o in obs)
    for o in O[0]: e = o.parent or o; inf['obekti'][e.name] = dict(tri=tri(o), opora_three=[round(e.location.x, 2), round(e.location.z, 2), round(-e.location.y, 2)], mrezha=o.name)
    mn = [min((o.matrix_world @ v.co)[i] for o in O[0] for v in o.data.vertices) for i in range(3)]; mx = [max((o.matrix_world @ v.co)[i] for o in O[0] for v in o.data.vertices) for i in range(3)]
    inf['razmer'] = [round(mx[0] - mn[0], 1), round(mx[1] - mn[1], 1), round(mx[2] - mn[2], 1)]; inf['dolu_y'] = round(mn[2], 2)
    json.dump(inf, open(os.path.join(U.OUT, U.IME + '.json'), 'w'), ensure_ascii=False, indent=1); print('OK', inf); return Grp(O[0]), Grp(O[1])
