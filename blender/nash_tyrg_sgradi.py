# НАШИТЕ търговски сгради за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md): генератор с вид + параметри + сийд.
# Видове: magazin (квартален магазин), ofis (офис сграда, 4–6 етажа). Атлас: nash_atlas_tyrg2.py (един материал; нощем — нощната карта).
# Мерки в метри, Y нагоре, улицата — към +Z, опорната точка — долу в средата. Обекти LOD0 и LOD1.
#   blender -b --python nash_tyrg_sgradi.py -- <atlas.json> <изходна папка> <вид:сийд[,вид:сийд…]>   напр. magazin:0,ofis:0
import bpy, sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo as G
from ulica_geo import L, uvr

argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; JOBS = [(j.split(':')[0], int(j.split(':')[1])) for j in (argv[2] if len(argv) > 2 else 'magazin:0,ofis:0').split(',')]
os.makedirs(OUT, exist_ok=True)

def F(b, q, cl, u0=0, u1=1, v0=0, v1=1, mat=0):
    U0, U1, V0, V1 = uvr(cl, u0, u1, v0, v1); b.face(q, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], mat)
def box6(b, x0, x1, y0, y1, z0, z1, c, px=None, nx=None, pz=None, nz=None, py=None, ny=None, bottom=True):
    P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
    F(b, [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], pz or c); F(b, [P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], nz or c)
    F(b, [P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], px or c); F(b, [P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], nx or c)
    F(b, [P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], py or c)
    if bottom: F(b, [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], ny or c)
def quad_up(b, x0, x1, z0, z1, y, cl):
    F(b, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], cl)
def wall(b, side, a0, a1, y0, y1, hw, hd, cl, off=0.0, u0=0, u1=1):   # стена (правоъгълник) по страна: +z, -z, +x, -x; a — по дължината
    if side == '+z': z = hd + off; F(b, [(a0, y0, z), (a1, y0, z), (a1, y1, z), (a0, y1, z)], cl, u0, u1)
    elif side == '-z': z = -hd - off; F(b, [(-a0, y0, z), (-a1, y0, z), (-a1, y1, z), (-a0, y1, z)], cl, u0, u1)
    elif side == '+x': x = hw + off; F(b, [(x, y0, -a0), (x, y0, -a1), (x, y1, -a1), (x, y1, -a0)], cl, u0, u1)
    else: x = -hw - off; F(b, [(x, y0, a0), (x, y0, a1), (x, y1, a1), (x, y1, a0)], cl, u0, u1)

def export(name, b, c, meta):
    lod0 = b.obj('LOD0'); lod1 = c.obj('LOD1')
    dg = bpy.context.evaluated_depsgraph_get(); TT = lambda o: sum(len(q.vertices) - 2 for q in o.evaluated_get(dg).data.polygons)
    meta.update(name=name, tris=TT(lod0), lod1=TT(lod1))
    for o in (lod0, lod1): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'np_{name}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    return meta

MAG = {   # кварталните магазини: 0 — еталонът „ЗОРА“; 1 — с жилищен етаж; 2 — ъглов вход + реклама; 3 — аптека; 4 — денонощен
    0: dict(W=10, D=8, H=4.0, st='mag_stena', nad='mag_nadpis', vit='mag_vitrina', fl=1, corner=False, ad=None, tenta=True, kryst=False, stand=True),
    1: dict(W=10, D=9, H=4.0, st='mag_stena3', nad='nad_lipa', vit='mag_vitrina', fl=2, corner=False, ad=None, tenta=True, kryst=False, stand=True),
    2: dict(W=12, D=8, H=4.2, st='mag_stena2', nad='nad_roza', vit='mag_vitrina', fl=1, corner=True, ad='reklama1', tenta=False, kryst=False, stand=False),
    3: dict(W=9, D=8, H=4.0, st='mag_stena4', nad='nad_apteka', vit='apt_vitrina', fl=2, corner=False, ad=None, tenta=False, kryst=True, stand=False),
    4: dict(W=10, D=8, H=4.0, st='mag_stena5', nad='nad_24', vit='nonstop_vitrina', fl=1, corner=False, ad='reklama2', tenta=False, kryst=False, stand=False)}
def magazin(seed):   # кварталният магазин: витрина, врата, тента/кръст, надпис, бордюр, щанд, фризер, климатици; по избор — жилищен етаж, ъглов вход, реклама
    p = MAG[seed]; W, D, H = p['W'], p['D'], p['H']; st = p['st']; hw, hd = W / 2, D / 2; Ht = H + (3.0 if p['fl'] == 2 else 0)
    b = L(); box6(b, -hw - 0.3, hw + 0.3, 0, 0.12, -hd - 0.3, hd + 1.6, 'beton', bottom=False)   # тротоарът/платформата
    box6(b, -hw, hw, 0.12, Ht, -hd, hd, st, py='pokriv', bottom=False)
    if p['corner']: vx0, vx1, dx0, dx1 = -hw + 0.6, hw - 0.4, None, None
    else: vx0, vx1, dx0, dx1 = -hw + 0.6, hw - 4.4, hw - 3.8, hw - 2.4
    F(b, [(vx0, 0.55, hd + 0.01), (vx1, 0.55, hd + 0.01), (vx1, 3.0, hd + 0.01), (vx0, 3.0, hd + 0.01)], p['vit'])   # витрината
    fr = [(vx0, vx1, 0.5, 0.55), (vx0, vx1, 3.0, 3.06)]; posts = [(vx0, 0.5, 3.06), (vx1, 0.5, 3.06)]
    if dx0 is not None:
        F(b, [(dx0, 0.12, hd + 0.01), (dx1, 0.12, hd + 0.01), (dx1, 2.6, hd + 0.01), (dx0, 2.6, hd + 0.01)], 'mag_vrata'); fr.append((dx0, dx1, 2.6, 2.66)); posts += [(dx0, 0.12, 2.66), (dx1, 0.12, 2.66)]
        box6(b, dx0 - 0.2, dx1 + 0.2, 0.12, 0.27, hd, hd + 0.5, 'beton', bottom=False)   # стъпалото
    else:   # ъгловият вход: вратата отстрани (+x), до ъгъла, и още витрина отстрани
        x = hw + 0.01; F(b, [(x, 0.12, hd - 0.6), (x, 0.12, hd - 2.0), (x, 2.6, hd - 2.0), (x, 2.6, hd - 0.6)], 'mag_vrata'); F(b, [(x, 0.55, hd - 2.4), (x, 0.55, -hd + 0.8), (x, 3.0, -hd + 0.8), (x, 3.0, hd - 2.4)], p['vit'])
        box6(b, hw, hw + 0.5, 0.12, 0.27, hd - 2.2, hd - 0.4, 'beton', bottom=False); box6(b, hw, hw + 0.07, 2.6, 2.66, hd - 2.05, hd - 0.55, 'tamen', bottom=False)
    for (a, c_, y0, y1) in fr: box6(b, a - 0.05, c_ + 0.05, y0, y1, hd, hd + 0.07, 'tamen', bottom=False)   # рамките
    for (a, y0, y1) in posts: box6(b, a - 0.05, a + 0.05, y0, y1, hd, hd + 0.07, 'tamen', bottom=False)
    box6(b, -hw, hw, 3.12, 3.78, hd, hd + 0.14, 'tamen', pz=p['nad'], bottom=False)   # надписът
    if p['corner']: box6(b, hw, hw + 0.14, 3.12, 3.78, -hd + 0.5, hd, 'tamen', px=p['nad'], bottom=False)
    if p['tenta']:
        tz = hd + 1.5; F(b, [(vx0 - 0.2, 3.05, hd), (vx1 + 0.2, 3.05, hd), (vx1 + 0.2, 2.45, tz), (vx0 - 0.2, 2.45, tz)], 'mag_tenta'); F(b, [(vx1 + 0.2, 3.05, hd), (vx0 - 0.2, 3.05, hd), (vx0 - 0.2, 2.45, tz), (vx1 + 0.2, 2.45, tz)], 'mag_tenta')
        F(b, [(vx0 - 0.2, 2.2, tz), (vx1 + 0.2, 2.2, tz), (vx1 + 0.2, 2.45, tz), (vx0 - 0.2, 2.45, tz)], 'mag_tenta_f'); F(b, [(vx1 + 0.2, 2.2, tz), (vx0 - 0.2, 2.2, tz), (vx0 - 0.2, 2.45, tz), (vx1 + 0.2, 2.45, tz)], 'mag_tenta_f')
        for x in (vx0 - 0.15, vx1 + 0.15): box6(b, x - 0.02, x + 0.02, 2.45, 3.05, hd, tz, 'metal', bottom=False)
    if p['kryst']: box6(b, hw - 0.9, hw - 0.1, 3.9, 4.7, hd, hd + 0.9, 'tamen', px='apt_kryst', nx='apt_kryst', pz='apt_kryst', bottom=False)   # зеленият кръст (аптеката), напречно на фасадата
    if p['fl'] == 2:   # жилищният етаж: прозорци с щори (нощем — част светят), балкон отпред
        for sd, length in (('+z', W), ('-z', W), ('+x', D), ('-x', D)):
            n = max(1, int(length // 2.6))
            for i in range(n):
                a0 = -length / 2 + (i + 0.5) * length / n - 0.65; wall(b, sd, a0, a0 + 1.3, H + 0.7, H + 2.2, hw, hd, 'jil_proz' if (i + len(sd) + seed) % 3 else 'jil_proz_t', 0.01)
        box6(b, -2.0, 2.0, H + 0.6, H + 0.75, hd, hd + 1.0, 'beton', bottom=True); F(b, [(-2.0, H + 0.75, hd + 1.0), (2.0, H + 0.75, hd + 1.0), (2.0, H + 1.75, hd + 1.0), (-2.0, H + 1.75, hd + 1.0)], 'parapet'); F(b, [(2.0, H + 0.75, hd + 1.0), (-2.0, H + 0.75, hd + 1.0), (-2.0, H + 1.75, hd + 1.0), (2.0, H + 1.75, hd + 1.0)], 'parapet')
        box6(b, -hw - 0.05, hw + 0.05, H - 0.05, H + 0.15, -hd - 0.05, hd + 0.05, 'beton', bottom=False)   # поясът между етажите
    for (x0, x1, z0, z1) in ((-hw, hw, hd - 0.2, hd), (-hw, hw, -hd, -hd + 0.2), (-hw, -hw + 0.2, -hd, hd), (hw - 0.2, hw, -hd, hd)): box6(b, x0, x1, Ht, Ht + 0.4, z0, z1, st, py='metal', bottom=False)   # бордът на покрива
    box6(b, -1.5, -0.3, Ht, Ht + 0.7, -1.0, 0.2, 'klima', bottom=False); box6(b, hw if not p['corner'] else -hw - 0.35, (hw + 0.35) if not p['corner'] else -hw, 2.2, 2.8, -1.5, -0.6, 'klima', bottom=False)   # климатиците
    if p['ad']:   # рекламата на покрива: два стълба и табло
        for x in (-1.6, 1.6): box6(b, x - 0.06, x + 0.06, Ht, Ht + 2.0, -0.06, 0.06, 'metal', bottom=False)
        box6(b, -2.2, 2.2, Ht + 1.4, Ht + 3.6, -0.1, 0.1, 'tamen', pz=p['ad'], nz=p['ad'], bottom=True)
    for (x, z) in ((-hw + 0.1, -hd - 0.1), (hw - 0.1, -hd - 0.1)): b.cyl(x, 0.12, z, 0.06, 0.06, Ht, 6, 'tryba')
    if p['stand']: box6(b, hw - 2.1, hw - 0.5, 0.12, 0.95, hd + 0.2, hd + 0.9, 'tamen', py='shtand', bottom=False)   # щандът с плодове
    if seed in (0, 4): box6(b, vx0, vx0 + 0.9, 0.12, 0.95, hd + 0.25, hd + 0.9, 'frizer', bottom=False)   # фризерът
    c = L(); box6(c, -hw, hw, 0, Ht + 0.4, -hd, hd, st, pz=p['vit'], py='pokriv', bottom=False)
    return export(f'magazin_{seed}', b, c, dict(kind='magazin', w=W, d=D, h=Ht + 0.7 + (3.6 if p['ad'] else 0)))

SUP = {0: dict(W=30, D=22, H=6.0, nad='sup_jito'), 1: dict(W=26, D=20, H=5.5, nad='sup_nova'), 2: dict(W=34, D=24, H=6.5, nad='sup_365')}
def supermarket(seed):   # супермаркет: кутия с облицовка, стъклен вход с козирка, голям надпис, паркинг отпред, колички, рампа отзад, табло
    p = SUP[seed]; W, D, H = p['W'], p['D'], p['H']; hw, hd = W / 2, D / 2; LW, LD = W + 6, D + 18; zb = -LD / 2 + 1.5 + hd   # сградата — назад в парцела
    b = L(); quad_up(b, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'asfalt'); box6(b, -LW / 2, LW / 2, 0, 0.05, -LD / 2, LD / 2, 'asfalt', bottom=False)
    box6(b, -hw, hw, 0.05, H, zb - hd, zb + hd, 'sup_stena', py='pokriv', bottom=False)
    ew = min(12, W * 0.45); F(b, [(-ew / 2, 0.05, zb + hd + 0.01), (ew / 2, 0.05, zb + hd + 0.01), (ew / 2, 3.6, zb + hd + 0.01), (-ew / 2, 3.6, zb + hd + 0.01)], 'sup_vhod')   # входът
    box6(b, -ew / 2 - 1, ew / 2 + 1, 3.7, 3.95, zb + hd, zb + hd + 3.0, 'sup_stena', py='metal', bottom=True)   # козирката
    for x in (-ew / 2 - 0.6, ew / 2 + 0.6): b.cyl(x, 0.05, zb + hd + 2.7, 0.12, 0.12, 3.7, 8, 'metal')
    box6(b, -7, 7, H - 0.2, H + 2.6, zb + hd, zb + hd + 0.25, 'tamen', pz=p['nad'], bottom=True)   # големият надпис
    for (x0, x1, z0, z1) in ((-hw, hw, zb + hd - 0.25, zb + hd), (-hw, hw, zb - hd, zb - hd + 0.25), (-hw, -hw + 0.25, zb - hd, zb + hd), (hw - 0.25, hw, zb - hd, zb + hd)): box6(b, x0, x1, H, H + 0.6, z0, z1, 'sup_stena', py='metal', bottom=False)
    for k in range(4): box6(b, -hw + 3 + k * 5, -hw + 4.6 + k * 5, H, H + 1.2, zb - 3, zb - 1.6, 'klima', bottom=False)
    for k in range(2): F(b, [(hw - 3 - k * 4.5, 0.05, zb - hd - 0.01), (hw - 6.5 - k * 4.5, 0.05, zb - hd - 0.01), (hw - 6.5 - k * 4.5, 3.6, zb - hd - 0.01), (hw - 3 - k * 4.5, 3.6, zb - hd - 0.01)], 'rampa')   # рампата отзад
    box6(b, hw - 12, hw - 2.5, 0.05, 1.2, zb - hd - 2.5, zb - hd, 'beton', bottom=False)
    z0p = zb + hd + 3.5   # паркингът отпред: два реда места
    for k in range(int(LW // 2.6) + 1):
        x = -LW / 2 + 1 + k * 2.6
        if x > LW / 2 - 1: break
        if abs(x) < 3.5: continue
        quad_up(b, x - 0.06, x + 0.06, z0p, z0p + 5.0, 0.06, 'liniq'); quad_up(b, x - 0.06, x + 0.06, LD / 2 - 5.5, LD / 2 - 0.5, 0.06, 'liniq')
    box6(b, ew / 2 + 3, ew / 2 + 6.5, 0.05, 2.3, zb + hd + 0.5, zb + hd + 2.3, 'kolichki', py='metal', bottom=False)   # навесът за количките
    for x in (-LW / 2 + 1.2,): box6(b, x - 0.1, x + 0.1, 0.05, 4.0, LD / 2 - 1.2, LD / 2 - 1.0, 'metal', bottom=False); box6(b, x - 1.2, x + 1.2, 4.0, 6.0, LD / 2 - 1.2, LD / 2 - 1.0, 'tamen', pz=p['nad'], nz=p['nad'], bottom=True)   # табелата при входа на паркинга
    for k in range(4): box6(b, -LW / 2 + 0.5, -LW / 2 + 1.5, 0.05, 0.9, zb + hd + 4 + k * 2.4, zb + hd + 5.4 + k * 2.4, 'hrast', bottom=False)
    c = L(); quad_up(c, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'asfalt'); box6(c, -hw, hw, 0.05, H + 0.6, zb - hd, zb + hd, 'sup_stena', pz='sup_vhod', py='pokriv', bottom=False)
    box6(c, -7, 7, H - 0.2, H + 2.6, zb + hd, zb + hd + 0.25, 'tamen', pz=p['nad'], bottom=False)
    return export(f'super_{seed}', b, c, dict(kind='super', w=LW, d=LD, h=H + 2.6))

def ofis(seed, floors=None):   # офис сграда: стъклени оси с колони, етажни пояси, вход с козирка, надпис на покрива, паркинг и храсти отпред
    r = random.Random(seed * 211 + 3); fl = floors or (4 if seed == 0 else r.choice((4, 5, 6))); W, D = (18, 14) if seed == 0 else (r.choice((16, 18, 22)), r.choice((12, 14, 16)))
    fh = 3.4; H = fl * fh; hw, hd = W / 2, D / 2; LW, LD = W + 4, D + 10; zc = -(LD - D) / 2 + 2   # сградата — назад в парцела
    b = L(); quad_up(b, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'beton'); box6(b, -LW / 2, LW / 2, 0, 0.05, -LD / 2, LD / 2, 'beton', bottom=False)
    rs = random.Random(seed * 13 + 1); PR = ['of_proz_a', 'of_proz_b', 'of_proz_c', 'of_proz_a']
    def side(sd, length, offs):   # фасадата на една страна: оси по ~3 м × етажи; отпред на партера — входът
        n = max(2, round(length / 3)); bw = length / n
        for f in range(fl):
            i = 0
            while i < n:
                a0 = -length / 2 + i * bw
                if sd == '+z' and f == 0 and n >= 4 and i == n // 2 - 1:   # входът — 2 оси
                    wall(b, sd, a0, a0 + 2 * bw, 0.05, fh, hw, hd, 'of_vhod', 0.01); i += 2; continue
                cl = 'of_slyap' if (sd == '-z' and i == 0) else PR[rs.randint(0, 3)]
                wall(b, sd, a0, a0 + bw, 0.05 + f * fh, (f + 1) * fh, hw, hd, cl, 0.01); i += 1
        return n, bw
    for sd, length in (('+z', W), ('-z', W), ('+x', D), ('-x', D)):
        n, bw = side(sd, length, 0)
        for i in range(n + 1):   # вертикалните колони (ребра) между осите
            a = -length / 2 + i * bw
            if sd in ('+z', '-z'): z0 = (hd if sd == '+z' else -hd - 0.25); box6(b, a - 0.09 if sd == '+z' else -a - 0.09, a + 0.09 if sd == '+z' else -a + 0.09, 0.05, H, z0, z0 + 0.25, 'of_kolona', bottom=False)
            else: x0 = (hw if sd == '+x' else -hw - 0.25); box6(b, x0, x0 + 0.25, 0.05, H, (-a if sd == '+x' else a) - 0.09, (-a if sd == '+x' else a) + 0.09, 'of_kolona', bottom=False)
    for f in range(1, fl + 1):   # етажните пояси
        y = f * fh; box6(b, -hw - 0.3, hw + 0.3, y - 0.12, y + 0.12, hd, hd + 0.3, 'of_kolona', bottom=False); box6(b, -hw - 0.3, hw + 0.3, y - 0.12, y + 0.12, -hd - 0.3, -hd, 'of_kolona', bottom=False)
        box6(b, hw, hw + 0.3, y - 0.12, y + 0.12, -hd, hd, 'of_kolona', bottom=False); box6(b, -hw - 0.3, -hw, y - 0.12, y + 0.12, -hd, hd, 'of_kolona', bottom=False)
    quad_up(b, -hw, hw, -hd, hd, H, 'pokriv')
    for (x0, x1, z0, z1) in ((-hw - 0.3, hw + 0.3, hd, hd + 0.3), (-hw - 0.3, hw + 0.3, -hd - 0.3, -hd), (-hw - 0.3, -hw, -hd, hd), (hw, hw + 0.3, -hd, hd)): box6(b, x0, x1, H, H + 0.9, z0, z1, 'of_kolona', bottom=False)   # бордът
    box6(b, -6.0, 6.0, H + 0.9, H + 2.0, hd - 0.2, hd, 'tamen', pz='of_nadpis', bottom=False)   # надписът на покрива
    box6(b, -hw + 1.5, -hw + 5.5, H, H + 3.0, -hd + 1.5, -hd + 5.0, 'of_slyap', py='pokriv', bottom=False)   # стълбището/асансьорът
    for k in range(3): box6(b, 1.0 + k * 2.2, 2.6 + k * 2.2, H, H + 1.0, -2.0, -0.6, 'klima', bottom=False)
    cz0 = hd + 0.3; box6(b, -3.6, 3.6, 3.25, 3.5, cz0, cz0 + 3.2, 'of_kolona', bottom=False)   # козирката на входа
    for x in (-3.2, 3.2): b.cyl(x, 0.05, cz0 + 2.9, 0.12, 0.12, 3.2, 8, 'metal')
    for k in range(6):   # паркингът отпред вдясно (бели линии) и храстите вляво
        x = hw - 1.5 - k * 2.6
        if x < 4.5: break
        quad_up(b, x - 0.06, x + 0.06, LD / 2 - 5.2 - zc * 0, LD / 2 - 0.4, 0.06, 'liniq')
    for k in range(3): box6(b, -LW / 2 + 0.6 + k * 1.9, -LW / 2 + 2.2 + k * 1.9, 0.05, 0.85, LD / 2 - 1.4, LD / 2 - 0.4, 'hrast', bottom=False)
    box6(b, -5.2, -3.8, 0.05, 0.6, hd + 0.6, hd + 1.0, 'velo', bottom=False)   # стойката за колела
    # сградата — назад в парцела: всичко досега (освен плочата) е с център (0, 0) → изместване на сградата по z
    c = L(); quad_up(c, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'beton')
    for sd, length in (('+z', W), ('-z', W), ('+x', D), ('-x', D)): wall(c, sd, -length / 2, length / 2, 0.05, H, hw, hd, 'of_lod', 0.0)
    quad_up(c, -hw, hw, -hd, hd, H, 'pokriv')
    return export(f'ofis_{seed}', b, c, dict(kind='ofis', w=LW, d=LD, h=H + 2.0, floors=fl))

info = []
for kind, seed in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A)
    info.append(magazin(seed) if kind == 'magazin' else supermarket(seed) if kind == 'super' else ofis(seed))
json.dump(info, open(os.path.join(OUT, 'tyrg2.json'), 'w'), ensure_ascii=False, indent=0); print('OK', info)
