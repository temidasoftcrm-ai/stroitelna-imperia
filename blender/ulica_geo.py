# ulica_geo.py — общите части на генераторите за улицата (nash_lampi.py, nash_svetofari.py, nash_znaci.py): мрежа с UV в атласа
# (nash_atlas_ulica.py), координати като в three (Y нагоре), материали 'atlas' (0) и 'light' (1).
import bpy, bmesh, math
from mathutils import Vector
SZ = 2048; R = {}; MAT = None; LIG = None
def setup(A):
    global SZ, R, MAT, LIG
    SZ = A['size']; R.clear(); R.update(A['rects'])
    MAT = bpy.data.materials.get('atlas') or bpy.data.materials.new('atlas'); LIG = bpy.data.materials.get('light') or bpy.data.materials.new('light')
def uvr(cell, u0=0, u1=1, v0=0, v1=1):   # част от клетката → координати в атласа (v нагоре)
    x, y, w, h = R[cell]; e = 0.5
    U0, U1 = (x + e + (w - 2 * e) * u0) / SZ, (x + e + (w - 2 * e) * u1) / SZ
    V0, V1 = 1 - (y + h - e - (h - 2 * e) * v0) / SZ, 1 - (y + h - e - (h - 2 * e) * v1) / SZ
    return U0, U1, V0, V1
def T(p): return Vector((p[0], -p[2], p[1]))   # three → Blender

class L:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def face(s, pts, uvs, mat=0):
        vs = [s.bm.verts.new(T(p)) for p in pts]; f = s.bm.faces.new(vs); f.material_index = mat
        for lp, uv in zip(f.loops, uvs): lp[s.uv].uv = uv
    def ring(s, c, r, n, ax):   # точки на окръжност около ос ax ('y' | 'z' | 'x') с център c
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n; ca, sa = math.cos(a) * r, math.sin(a) * r
            out.append((c[0] + ca, c[1], c[2] + sa) if ax == 'y' else (c[0] + ca, c[1] + sa, c[2]) if ax == 'z' else (c[0], c[1] + ca, c[2] + sa))
        return out
    def tube(s, path, radii, n, cell, mat=0, cap=True, cells=None):
        # тръба по път от точки (three); radii — радиус във всяка точка; cells — клетка за всеки сегмент (по подразбиране cell)
        rings = []
        for i, p in enumerate(path):
            a = Vector(path[max(0, i - 1)]); b = Vector(path[min(len(path) - 1, i + 1)]); d = (b - a).normalized()
            up = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 0, 1)); u = d.cross(up).normalized(); w = d.cross(u).normalized()
            rings.append([tuple(Vector(p) + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * radii[i]) for k in range(n)])
        L_ = [0]; [L_.append(L_[-1] + (Vector(path[i]) - Vector(path[i - 1])).length) for i in range(1, len(path))]
        for i in range(len(path) - 1):
            c = (cells[i] if cells else cell)
            for k in range(n):
                k2 = (k + 1) % n; U0, U1, V0, V1 = uvr(c, k / n, (k + 1) / n, 0, 1)
                s.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], mat)
        if cap:
            U0, U1, V0, V1 = uvr(cells[-1] if cells else cell, 0.4, 0.6, 0.4, 0.6); cu = [((U0 + U1) / 2, (V0 + V1) / 2)] * n
            s.face(list(reversed(rings[-1])), cu, mat); s.face(rings[0], cu, mat)
    def cyl(s, x, y, z, r0, r1, h, n, cell, mat=0, ax='y', cells=None, segs=1):
        if ax == 'y': path = [(x, y + h * t / segs, z) for t in range(segs + 1)]
        elif ax == 'z': path = [(x, y, z + h * t / segs) for t in range(segs + 1)]
        else: path = [(x + h * t / segs, y, z) for t in range(segs + 1)]
        s.tube(path, [r0 + (r1 - r0) * t / segs for t in range(segs + 1)], n, cell, mat, True, cells)
    def box(s, x0, x1, y0, y1, z0, z1, cell, mat=0, front=None):
        P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
        U0, U1, V0, V1 = uvr(cell); uv = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]
        fu = uvr(front) if front else None; fuv = [(fu[0], fu[2]), (fu[1], fu[2]), (fu[1], fu[3]), (fu[0], fu[3])] if fu else uv
        s.face([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], fuv, mat)   # +z (към платното)
        s.face([P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], fuv if front else uv, mat)   # −z
        s.face([P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], uv, mat); s.face([P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], uv, mat)
        s.face([P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], uv, mat); s.face([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], uv, mat)
    def ball(s, x, y, z, r, n=8, m=5, cell='steklo', mat=1):
        prev = None
        for j in range(m + 1):
            ph = math.pi * j / m; ring = [(x + r * math.sin(ph) * math.cos(2 * math.pi * k / n), y - r * math.cos(ph), z + r * math.sin(ph) * math.sin(2 * math.pi * k / n)) for k in range(n)]
            if prev:
                for k in range(n):
                    k2 = (k + 1) % n; U0, U1, V0, V1 = uvr(cell, k / n, (k + 1) / n, (j - 1) / m, j / m)
                    s.face([prev[k], ring[k], ring[k2], prev[k2]], [(U0, V0), (U0, V1), (U1, V1), (U1, V0)], mat)
            prev = ring
    def obj(s, name):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=0.0005)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(MAT); me.materials.append(LIG)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

