# uni_geo6.py — Вегас, част 2 (13.12.2026), върху uni_geo10v.py (→ uni_geo_ny → uni_geo5): Y-кули на стъпала, пирамида, стъпаловидна кула (зикурат),
#   обелиск, площад с булевард, снимки със скрити денем обекти (лъч, неон), обща подредба на изгледите. Заключените файлове НЕ се пипат.
import math, random, os, json
import bpy
from mathutils import Vector
from uni_geo10v import *
PI = math.pi
def krilo(q, c, a, steps, hw, cell='fas', HF=12.0, W=24, krona=4.0, krov='pokriv', y0=0.0):
    """Крило на кула по оста с ъгъл a (0 = +X): steps = [(от, до, височина)] от центъра c навън, полуширина hw."""
    for x0, x1, H in steps: C = sam_orient(rot_rect(c, a, x0, x1, hw)); blok(q, C, H, HF, W, krona, krov, cell, y0)
def kula_y(q, c, rot, steps, hw, **k):
    """„Y“ кула: три крила през 120°, rot — посоката на първото крило. steps — общи или списък от три (за всяко крило)."""
    for i in range(3): krilo(q, c, rot + i * 2 * PI / 3, steps[i] if isinstance(steps[0], list) else steps, hw, **k)
def kvadrat(c, hx, hz, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot); return sam_orient([(c[0] + x * ca - z * sa, c[1] + x * sa + z * ca) for x, z in ((-hx, hz), (hx, hz), (hx, -hz), (-hx, -hz))])
def piramida(q, c, s, H, cell, HF, W=None, rot=0.0, y0=0.0, vryh=None):
    """Пирамида с основа 2s × 2s и височина H; клетката е висока HF м (етажите следват наклона). vryh — височина, до която стига (по-ниска → пресечена)."""
    top = vryh or H; ys = [y0 + HF * i for i in range(int(math.ceil(top / HF - 1e-3)))] + [y0 + top]; K = lambda y: kvadrat(c, max(s * (1 - (y - y0) / H), 1e-3), max(s * (1 - (y - y0) / H), 1e-3), rot)
    loft(q, K, ys, cell, HF, W=W)
def zikurat(q, c, stapala, cell='fas', HF=12.0, W=24, krona=2.0, krov='pokriv', rot=0.0):
    """Стъпаловидна кула: stapala = [(полуширина x, полуширина z, до височина)] отдолу нагоре."""
    y = 0.0
    for hx, hz, H in stapala: blok(q, kvadrat(c, hx, hz, rot), H, HF, W, krona, krov, cell, y); y = H
def obelisk(q, c, w, H, cell, vr, rot=PI / 4): konus(q, w, 0, w * .62, H * .9, 4, cell, rot, 1, c); konus(q, w * .62, H * .9, 0, H, 4, vr, rot, 1, c)
def teren(q, d, r, zb, tile=30):
    """Площад r = (x0, x1, z0, z1) + булевардът (асфалт) от zb до z1 (лицето е към +Z)."""
    prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', tile if d else None); pokriv(q, (r[0], r[1], zb, r[3]), .05, 'asf', tile if d else None)
def palmi(q, x0, x1, z, krok=14, prazno=(), h=(9, 12)):
    for x in range(int(x0), int(x1) + 1, krok):
        if not any(a < x < b for a, b in prazno): palma(q, x, z, random.uniform(*h))
def snimki2(o0, o1, V, nosht=(), samo_nosht=(), zemya=(0.16, 0.16, 0.17), sila=1.3, az=38, nebe=0.85):
    """Като uni_geo.snimki(), но обектите samo_nosht (имена) се виждат само нощем (лъч, нощни ефекти)."""
    S = [bpy.data.objects[n] for n in samo_nosht]; [setattr(o, 'hide_render', True) for o in S]
    MAT, bs_, AT, OUT = U.MAT, U.bs, U.AT, U.OUT; nt = MAT.node_tree; te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(AT + '_nosht.png'); nt.links.new(te.outputs[0], bs_.inputs['Emission Color']); bs_.inputs['Emission Strength'].default_value = 0
    sc = bpy.context.scene; o1.hide_render = True; sc.view_settings.view_transform = 'Standard'
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); sl = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sl); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(az)); sl.angle = 0.02
    gm = bpy.data.materials.new('g'); gm.use_nodes = True; gb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); gb.inputs['Roughness'].default_value = 1; gb.inputs['Specular IOR Level'].default_value = 0; gb.inputs['Base Color'].default_value = (*zemya, 1); bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -0.06)); bpy.context.object.data.materials.append(gm)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 8000; cd.clip_start = 0.3
    def s(tod, names, pre=''):
        den = tod == 'den'; bg.inputs[0].default_value = (0.55, 0.70, 0.92, 1) if den else (0.02, 0.03, 0.07, 1); bg.inputs[1].default_value = nebe if den else 0.5; sl.energy = 3.0 if den else 0.08; sl.color = (1, 0.95, 0.86) if den else (0.6, 0.7, 1); bs_.inputs['Emission Strength'].default_value = 0 if den else sila
        for o in S: o.hide_render = den or o0.hide_render
        for n in names:
            (x, y, z), tg, lens, rw, rh = V[n]; pos, tg = Vector((x, -z, y)), Vector((tg[0], -tg[2], tg[1])); cam.location = pos; cam.rotation_euler = (tg - pos).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(OUT, f'{pre}{n}_{tod}.png'); bpy.ops.render.render(write_still=True)
    s('den', list(V)); s('nosht', nosht); o0.hide_render = True; o1.hide_render = False; s('den', [list(V)[0]], 'lod1_'); o1.hide_render = True
