# uni_geo_chi.py — Чикаго (13.12.2026), върху uni_geo_ny.py: глава от нашата Ева за статуи (без запичане, като Христос) и слагане на триъгълници с проекционно UV.
from uni_geo_ny import *
from mathutils import Matrix
def glava_eva(vis, poz, naklon=0.0, shir=1.0, tri=(2000, 200)):
    """Главата на Ева (hora/tyalo/eva.glb, MPFB, CC0): висока vis м, долният ѝ център в poz (x, y, z в three), наведена с naklon°.
    Връща (списъци триъгълници в three за всяко tri, рамки (HX, YT, ZF, ZB))."""
    pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.expanduser('~/3D_biblioteka/nashi/hora/tyalo/eva.glb')); nov = set(bpy.data.objects) - pr
    bpy.context.view_layer.update(); koja = bpy.data.objects['koja']; dg = bpy.context.evaluated_depsgraph_get(); ev = koja.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    gi = {x.index: x.name for x in koja.vertex_groups}; nm = [gi[max(v.groups, key=lambda q: q.weight).group] if len(v.groups) else '' for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(M); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if 'Head' not in nm[v.index]], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); ev.to_mesh_clear()
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    for o in nov: bpy.data.objects.remove(o)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]; SK = vis / (max(zs) - min(zs)); HC = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)))
    Rt = Matrix.Rotation(math.radians(-naklon), 3, 'X')
    for v in bm.verts: p = Rt @ ((v.co - HC) * SK); p.x *= shir; v.co = Vector((p.x + poz[0], p.y - poz[2], p.z + poz[1]))
    ram = (max(abs(v.co.x - poz[0]) for v in bm.verts), max(v.co.z for v in bm.verts), max(-v.co.y for v in bm.verts), min(-v.co.y for v in bm.verts))
    mh = bpy.data.meshes.new('gl'); bm.to_mesh(mh); bm.free(); oh = bpy.data.objects.new('gl', mh); bpy.context.scene.collection.objects.link(oh); R = []
    for t in tri:
        d = oh.modifiers.new('d', 'DECIMATE'); oh.data.calc_loop_triangles(); d.ratio = min(1, t / len(oh.data.loop_triangles)); bpy.context.view_layer.update(); e = oh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); m2.calc_loop_triangles()
        V = [(v.co.x, v.co.z, -v.co.y) for v in m2.vertices]; R.append([tuple(V[i] for i in f.vertices) for f in m2.loop_triangles]); e.to_mesh_clear(); oh.modifiers.clear()
    bpy.data.objects.remove(oh); return R, ram
def slagay(q, T, cell, c=(0, 0, 0), W=10.0):
    """Триъгълници (three) в мрежата q с проекционно UV в клетката cell (W м на клетка), по най-близката ос на нормалата."""
    for t in T:
        a, b_, e = (Vector(p) for p in t); n = (b_ - a).cross(e - a)
        if n.length < 1e-9: continue
        n.normalize(); P_ = [p - Vector(c) for p in (a, b_, e)]
        if abs(n.y) > .7: uv = [(p.x / W + .5, p.z / W + .5) for p in P_]
        elif abs(n.x) > abs(n.z): uv = [(p.z / W + .5, p.y / W) for p in P_]
        else: uv = [(p.x / W + .5, p.y / W) for p in P_]
        q.face([tuple(p) for p in (a, b_, e)], [uvp(cell, min(1, max(0, u)), min(1, max(0, v))) for u, v in uv])
def disk(q, c, r, n, cell, nrm='+z', rot=0.0):
    """Плосък кръг (циферблат) с UV през цялата клетка; nrm — накъде гледа (+z/−z/+x/−x)."""
    for k in range(n):
        a0, a1 = rot + 2 * math.pi * k / n, rot + 2 * math.pi * (k + 1) / n; f = lambda a: (math.cos(a), math.sin(a))
        def p(u, v):
            if nrm == '+z': return (c[0] + u, c[1] + v, c[2])
            if nrm == '-z': return (c[0] - u, c[1] + v, c[2])
            if nrm == '+x': return (c[0], c[1] + v, c[2] - u)
            return (c[0], c[1] + v, c[2] + u)
        (x0, y0), (x1, y1) = f(a0), f(a1)
        q.face([p(0, 0), p(r * x0, r * y0), p(r * x1, r * y1)], [uvp(cell, .5, .5), uvp(cell, .5 + .5 * x0, .5 + .5 * y0), uvp(cell, .5 + .5 * x1, .5 + .5 * y1)])
