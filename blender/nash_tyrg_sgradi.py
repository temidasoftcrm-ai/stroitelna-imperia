# НАШИТЕ търговски сгради за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md): генератор с вид + параметри + сийд.
# Видове: magazin (квартален магазин), super (супермаркет), ofis (офис сграда 0–12, 4–6 етажа; атлас nash_atlas_ofis.py), tc (търговски център 0–2; атлас nash_atlas_ofis.py). Атлас: nash_atlas_tyrg2.py (един материал; нощем — нощната карта).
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

# Офисите: еталонът 0 + 12 варианта (4 облика × 4/5/6 етажа). Облици: osi — оси с колони (еталонът), lenta — хоризонтални ленти,
# stena — стъклена окачена фасада с ребра и корона, kamyk — мазилка/тухла с прозорци, остъклено фоайе и корниз.
# mods — модулите (тъмен, светнал, светнал…), kol — цветът на колоните/поясите, top — отстъпен последен етаж, kula — стълбищна кула отстрани.
OF = {
    0: dict(fl=4, W=18, D=14, st='osi', kol='of_kolona', mods=['of_proz_a', 'of_proz_b', 'of_proz_c', 'of_proz_a'], lod='of_lod', nad='of_nadpis', ent='c'),
    1: dict(fl=4, W=15, D=11, st='lenta', kol='of_kolona4', mods=['of_lenta1_a', 'of_lenta1_b', 'of_lenta1_a'], lod='of_lod_l1', nad='of_nad_1', ent='c', top=True),
    2: dict(fl=4, W=13, D=11, st='stena', kol='of_kolona2', mods=['of_stena1_a', 'of_stena1_b', 'of_stena1_a'], lod='of_lod_s1', nad='of_nad_2', ent='l', kruna=True),
    3: dict(fl=4, W=15, D=10, st='kamyk', kol='of_kolona', mods=['of_kamyk_a', 'of_kamyk_b', 'of_kamyk_b'], lod='of_lod_k', nad='of_nad_4', ent='c'),
    4: dict(fl=4, W=16, D=11, st='osi', kol='of_kolona2', mods=['of_proz_a', 'of_proz_c', 'of_proz_c', 'of_proz_a'], lod='of_lod', nad='of_nad_3', ent='l', solar=True),
    5: dict(fl=5, W=13, D=11, st='stena', kol='of_kolona2', mods=['of_stena2_a', 'of_stena2_b', 'of_stena2_b'], lod='of_lod_s2', nad='of_nad_7', ent='c', kruna=True, kula=True),
    6: dict(fl=5, W=15, D=10, st='lenta', kol='of_kolona', mods=['of_lenta2_a', 'of_lenta2_b', 'of_lenta2_a'], lod='of_lod_l2', nad='of_nad_9', ent='l', solar=True),
    7: dict(fl=5, W=13, D=10, st='kamyk', kol='of_kolona4', mods=['of_tuhla_a', 'of_tuhla_b', 'of_tuhla_b'], lod='of_lod_t', nad='of_nad_8', ent='c'),
    8: dict(fl=5, W=14, D=11, st='osi', kol='of_kolona3', mods=['of_proz_a', 'of_proz_b', 'of_proz_b', 'of_proz_a'], lod='of_lod', nad='of_nad_6', ent='c', top=True),
    9: dict(fl=6, W=14, D=11, st='stena', kol='of_kolona2', mods=['of_stena1_a', 'of_stena1_b', 'of_stena1_b'], lod='of_lod_s1', nad='of_nad_5', ent='c', kruna=True, kula=True),
    10: dict(fl=6, W=13, D=10, st='lenta', kol='of_kolona2', mods=['of_lenta3_a', 'of_lenta3_b', 'of_lenta3_b'], lod='of_lod_l3', nad='of_nad_10', ent='l', top=True),
    11: dict(fl=6, W=15, D=11, st='kamyk', kol='of_kolona', mods=['of_kamyk_a', 'of_kamyk_b', 'of_kamyk_a'], lod='of_lod_k', nad='of_nad_11', ent='c', solar=True),
    12: dict(fl=6, W=12, D=11, st='osi', kol='of_kolona', mods=['of_proz_a', 'of_proz_c', 'of_proz_b', 'of_proz_a'], lod='of_lod', nad='of_nad_12', ent='l', kula=True),
}
def ofis(seed):   # офис сграда: фасада по облик, вход с козирка и надпис, надпис на покрива, покрив с техника, паркинг и храсти отпред
    p = OF[seed]; fl, W, D, st = p['fl'], p['W'], p['D'], p['st']; fh = 3.4; H = fl * fh; hw, hd = W / 2, D / 2; LW, LD = W + 1.0, D + 4.0; zp0, zp1 = -hd - 0.8, hd + 3.2   # площадката: отзад 0,8 м, отпред 3,2 м (градските парцели в Пловдив са ~13–15 м)
    KOL = p['kol']; rs = random.Random(seed * 13 + 1); MODS = p['mods']
    b = L(); quad_up(b, -LW / 2, LW / 2, zp0, zp1, 0.05, 'beton'); box6(b, -LW / 2, LW / 2, 0, 0.05, zp0, zp1, 'beton', bottom=False)
    n_front = max(2, round(W / 3)); bw_front = W / n_front; ie = (n_front // 2 - 1) if p['ent'] == 'c' else 1   # входът — 2 оси отпред
    def facade(fs, hw_, hd_, y0f):   # етажите fs, правоъгълник hw_ × hd_; партерът отпред — входът (и фоайето при „камък“)
        for sd, length in (('+z', 2 * hw_), ('-z', 2 * hw_), ('+x', 2 * hd_), ('-x', 2 * hd_)):
            n = max(2, round(length / 3)); bw = length / n
            for f in fs:
                y0, y1 = y0f + f * fh, y0f + (f + 1) * fh; i = 0
                while i < n:
                    a0 = -length / 2 + i * bw
                    if sd == '+z' and f == 0 and y0f == 0 and i == ie: wall(b, sd, a0, a0 + 2 * bw, max(y0, 0.05), y1, hw_, hd_, 'of_vhod', 0.01); i += 2; continue
                    cl = 'of_foaie' if (st == 'kamyk' and f == 0 and y0f == 0 and sd == '+z') else 'of_slyap' if (sd == '-z' and i == 0 and st != 'stena') else MODS[rs.randint(0, len(MODS) - 1)]
                    wall(b, sd, a0, a0 + bw, max(y0, 0.05), y1, hw_, hd_, cl, 0.01); i += 1
            if st == 'osi' or st == 'stena':   # вертикалните ребра: широки колони („оси“) или тънки алуминиеви ребра („стена“)
                t, dp = (0.09, 0.25) if st == 'osi' else (0.04, 0.18); y0, y1 = y0f + fs[0] * fh + 0.05, y0f + (fs[-1] + 1) * fh
                for i in range(n + 1):
                    a = -length / 2 + i * bw; c = KOL if st == 'osi' else 'metal'
                    if sd == '+z': box6(b, a - t, a + t, y0, y1, hd_, hd_ + dp, c, bottom=False)
                    elif sd == '-z': box6(b, -a - t, -a + t, y0, y1, -hd_ - dp, -hd_, c, bottom=False)
                    elif sd == '+x': box6(b, hw_, hw_ + dp, y0, y1, -a - t, -a + t, c, bottom=False)
                    else: box6(b, -hw_ - dp, -hw_, y0, y1, a - t, a + t, c, bottom=False)
    def ring(hw_, hd_, y0, y1, o, c):   # пояс/корниз/борд около правоъгълника (4 кутии)
        box6(b, -hw_ - o, hw_ + o, y0, y1, hd_, hd_ + o, c, bottom=False); box6(b, -hw_ - o, hw_ + o, y0, y1, -hd_ - o, -hd_, c, bottom=False)
        box6(b, hw_, hw_ + o, y0, y1, -hd_, hd_, c, bottom=False); box6(b, -hw_ - o, -hw_, y0, y1, -hd_, hd_, c, bottom=False)
    TOP = p.get('top') and fl >= 4; sb = 1.6; nf = fl - 1 if TOP else fl; Hm = nf * fh   # отстъпеният етаж — с тераса около него
    facade(list(range(nf)), hw, hd, 0)
    if TOP: facade([0], hw - sb, hd - sb, Hm); quad_up(b, -hw + sb, hw - sb, -hd + sb, hd - sb, H, 'pokriv'); ring(hw - sb, hd - sb, H, H + 0.5, 0.2, KOL)
    quad_up(b, -hw, hw, -hd, hd, Hm, 'pokriv')
    if st in ('osi', 'lenta'):   # етажните пояси
        for f in range(1, nf): ring(hw, hd, f * fh - 0.12, f * fh + 0.12, 0.3 if st == 'osi' else 0.12, KOL)
    if st == 'lenta':   # ъгловите пиластри
        for sx in (-1, 1):
            for sz in (-1, 1): box6(b, min(sx * hw, sx * (hw + 0.35)), max(sx * hw, sx * (hw + 0.35)), 0.05, Hm, min(sz * hd, sz * (hd + 0.35)), max(sz * hd, sz * (hd + 0.35)), KOL, bottom=False)
    if st == 'kamyk': ring(hw, hd, fh - 0.15, fh + 0.2, 0.2, KOL); ring(hw, hd, Hm - 0.1, Hm + 0.6, 0.45, KOL)   # поясът над партера и корнизът
    else: ring(hw, hd, Hm, Hm + (1.1 if TOP else 0.9), 0.3 if st != 'stena' else 0.15, KOL if st != 'stena' else 'metal')   # бордът (при терасата — парапетът)
    yr = H if TOP else Hm; hr, dr_ = (hw - sb, hd - sb) if TOP else (hw, hd)
    sw = min(12.0, 2 * hr - 2); box6(b, -sw / 2, sw / 2, yr + (0.5 if TOP else 0.9), yr + (1.6 if TOP else 2.0), dr_ - 0.2, dr_, 'tamen', pz=p['nad'], bottom=False)   # надписът на покрива
    box6(b, -hr + 1.2, -hr + 4.6, yr, yr + 3.0, -dr_ + 1.2, -dr_ + 4.4, 'of_slyap', py='pokriv', bottom=False)   # стълбището/асансьорът
    for k in range(3):   # климатиците — между стълбището и ръба
        x = -hr + 5.0 + k * 2.0
        if x + 1.5 < hr - 0.4: box6(b, x, x + 1.5, yr, yr + 1.0, -dr_ + 1.4, -dr_ + 2.8, 'klima', bottom=False)
    if p.get('solar'):
        for k in range(max(0, min(3, int((2 * hr - 6.0) / 3.0)))): F(b, [(-hr + 5.5 + k * 3.0, yr + 0.4, -0.5), (-hr + 8.0 + k * 3.0, yr + 0.4, -0.5), (-hr + 8.0 + k * 3.0, yr + 1.2, -2.2), (-hr + 5.5 + k * 3.0, yr + 1.2, -2.2)], 'solar')
    if p.get('kruna'):   # короната: рамка над покрива на стъклената сграда
        yk = yr + 3.2
        for sx in (-1, 1):
            for sz in (-1, 1): box6(b, sx * hr - 0.2, sx * hr + 0.2, yr, yk, sz * dr_ - 0.2, sz * dr_ + 0.2, 'metal', bottom=False)
        ring(hr - 0.2, dr_ - 0.2, yk - 0.4, yk, 0.4, 'metal')
    if p.get('kula'):   # стълбищната кула отстрани (+x): глуха или стъклена, малко над покрива
        x0 = hw - 1.9; zc_ = -hd + 3.0; th = H + 1.4; c = MODS[0] if st == 'stena' else 'of_slyap'
        for f in range(fl): box6(b, x0, x0 + 2.6, max(0.05, f * fh), (f + 1) * fh, zc_ - 2.0, zc_ + 2.0, c, bottom=False)   # по етажи — модулът не се разтяга
        box6(b, x0, x0 + 2.6, H, th, zc_ - 2.0, zc_ + 2.0, 'of_slyap', py='pokriv', bottom=False)
        if st != 'stena':
            for f in range(fl): box6(b, x0 + 2.6 + 0.01, x0 + 2.63, f * fh + 0.9, f * fh + 2.6, zc_ - 0.6, zc_ + 0.6, MODS[1], bottom=False)   # тесните прозорци на стълбището
    a0 = -W / 2 + ie * bw_front; cx = a0 + bw_front; cz0 = hd + 0.3   # козирката, колонките и надписът над входа
    box6(b, cx - bw_front - 0.4, cx + bw_front + 0.4, 3.25, 3.5, cz0, cz0 + 2.4, KOL if st != 'stena' else 'metal', bottom=False)
    for x in (cx - bw_front, cx + bw_front): b.cyl(x, 0.05, cz0 + 2.1, 0.12, 0.12, 3.2, 8, 'metal')
    box6(b, cx - min(bw_front, 3.4), cx + min(bw_front, 3.4), 3.5, 4.1, cz0 + 2.15, cz0 + 2.4, 'tamen', pz=p['nad'], bottom=False)
    quad_up(b, cx - bw_front - 0.4, cx + bw_front + 0.4, hd, zp1, 0.06, 'plochki')   # пътечката към входа
    xs = [x for x in (-hw + 0.2, -hw + 1.9, -hw + 3.6, hw - 1.6, hw - 3.3, hw - 5.0) if not (cx - bw_front - 1.0 < x + 0.8 < cx + bw_front + 1.0 or cx - bw_front - 1.0 < x < cx + bw_front + 1.0)]
    for x in xs[:5]: box6(b, x, x + 1.4, 0.05, 0.85, hd + 0.5, hd + 1.5, 'hrast', bottom=False)   # храстите пред сградата (встрани от входа)
    bx = cx + bw_front + 0.8 if cx + bw_front + 2.4 < hw else cx - bw_front - 2.2; box6(b, bx, bx + 1.4, 0.05, 0.6, hd + 2.0, hd + 2.4, 'velo', bottom=False)   # стойката за колела
    c = L(); quad_up(c, -LW / 2, LW / 2, zp0, zp1, 0.05, 'beton')
    for sd, length in (('+z', W), ('-z', W), ('+x', D), ('-x', D)): wall(c, sd, -length / 2, length / 2, 0.05, H, hw, hd, p['lod'], 0.0)
    quad_up(c, -hw, hw, -hd, hd, H, 'pokriv'); box6(c, -sw / 2, sw / 2, H + 0.9, H + 2.0, hd - 0.2 - (sb if TOP else 0), hd - (sb if TOP else 0), 'tamen', pz=p['nad'], bottom=False)
    return export(f'ofis_{seed}', b, c, dict(kind='ofis', w=LW, d=LD, h=round(yr + (3.2 if p.get('kruna') else 3.0), 2), floors=fl, st=st))

# Търговските центрове: облицовка, партер с витрини, стъклен атриум с големия надпис, наематели по фасадата, кино на покрива, паркинг
TC = {0: dict(W=30, D=20, fl=2, pan='tc_panel1', nad='tc_nad_0', lod='tc_lod', an=['tc_an_1', 'tc_an_2'], kino=False, ax=0.0),
      1: dict(W=32, D=20, fl=3, pan='tc_panel3', nad='tc_nad_1', lod='tc_lod3', an=['tc_an_3', 'tc_an_5'], kino=True, ax=-6.0),
      2: dict(W=26, D=18, fl=2, pan='tc_panel2', nad='tc_nad_2', lod='tc_lod2', an=['tc_an_4', 'tc_an_1'], kino=True, ax=5.0)}
def tc(seed):
    p = TC[seed]; W, D, fl = p['W'], p['D'], p['fl']; fh = 5.0; H = fl * fh; hw, hd = W / 2, D / 2; LW, LD = W + 2, D + 10; zb = -LD / 2 + 1 + hd   # сградата — отзад, отпред 9 м: площад и един ред паркинг
    b = L(); quad_up(b, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'asfalt'); box6(b, -LW / 2, LW / 2, 0, 0.05, -LD / 2, LD / 2, 'beton', bottom=False)
    zf = zb + hd; AX, AW = p['ax'], 11.0   # атриумът: център и широчина
    def seg(sd, length, y0, y1, cl, skip=None, step=8.0):   # стена от сегменти (по ~8 м), с отвор skip=(a0, a1)
        n = max(1, round(length / step)); sl = length / n
        for i in range(n):
            a0, a1 = -length / 2 + i * sl, -length / 2 + (i + 1) * sl
            if skip and a1 > skip[0] and a0 < skip[1]:
                parts = [(a0, min(a1, skip[0])), (max(a0, skip[1]), a1)]
                for q0, q1 in parts:
                    if q1 - q0 > 0.05: wf(sd, q0, q1, y0, y1, cl, (q1 - q0) / sl)
                continue
            wf(sd, a0, a1, y0, y1, cl, 1.0)
    def wf(sd, a0, a1, y0, y1, cl, uw):   # стена със сградата изместена на zb
        if sd == '+z': F(b, [(a0, y0, zf), (a1, y0, zf), (a1, y1, zf), (a0, y1, zf)], cl, 0, uw)
        elif sd == '-z': F(b, [(-a0, y0, zb - hd), (-a1, y0, zb - hd), (-a1, y1, zb - hd), (-a0, y1, zb - hd)], cl, 0, uw)
        elif sd == '+x': F(b, [(hw, y0, zb - a0), (hw, y0, zb - a1), (hw, y1, zb - a1), (hw, y1, zb - a0)], cl, 0, uw)
        else: F(b, [(-hw, y0, zb + a0), (-hw, y0, zb + a1), (-hw, y1, zb + a1), (-hw, y1, zb + a0)], cl, 0, uw)
    sk = (AX - AW / 2, AX + AW / 2)
    seg('+z', W, 0.05, fh, 'tc_vitrina', sk); seg('+z', W, fh, H, p['pan'], sk)
    for sd, length in (('-z', W), ('+x', D), ('-x', D)): seg(sd, length, 0.05, H, p['pan'])
    quad_up(b, -hw, hw, zb - hd, zb + hd, H, 'pokriv')
    box6(b, -hw - 0.3, hw + 0.3, H, H + 1.0, zf, zf + 0.3, p['pan'], bottom=False); box6(b, -hw - 0.3, hw + 0.3, H, H + 1.0, zb - hd - 0.3, zb - hd, p['pan'], bottom=False)   # бордът
    box6(b, hw, hw + 0.3, H, H + 1.0, zb - hd, zf, p['pan'], bottom=False); box6(b, -hw - 0.3, -hw, H, H + 1.0, zb - hd, zf, p['pan'], bottom=False)
    box6(b, -hw - 0.2, hw + 0.2, fh - 0.2, fh + 0.3, zf, zf + 0.6, 'tamen', bottom=False)   # поясът над витрините
    HA = H + 3.0; box6(b, AX - AW / 2, AX + AW / 2, 0.05, HA, zf - 0.5, zf + 3.0, 'tc_atrium', py='pokriv', bottom=False)   # атриумът
    box6(b, AX - 7.0, AX + 7.0, HA - 2.6, HA - 0.2, zf + 3.0, zf + 3.35, 'tamen', pz=p['nad'], bottom=False)   # големият надпис
    box6(b, AX - AW / 2 - 1.0, AX + AW / 2 + 1.0, 4.2, 4.5, zf + 3.0, zf + 6.5, 'metal', bottom=False)   # козирката на входа
    for x in (AX - AW / 2 - 0.6, AX + AW / 2 + 0.6): b.cyl(x, 0.05, zf + 6.1, 0.15, 0.15, 4.2, 8, 'metal')
    for k, an in enumerate(p['an']):   # наемателите по горния етаж (двете страни на атриума)
        side = -1 if k == 0 else 1; xa = (AX - AW / 2 - hw) / 2 if side < 0 else (AX + AW / 2 + hw) / 2; aw = min(4.0, ((AX - AW / 2 + hw) if side < 0 else (hw - AX - AW / 2)) / 2 - 0.8)
        if aw >= 2.2: box6(b, xa - aw, xa + aw, fh + 1.2, fh + 1.2 + aw * 0.6, zf, zf + 0.25, 'tamen', pz=an, bottom=False)   # таблото — по мястото между атриума и ъгъла
    if p['kino']:   # киното — по-висок обем отзад на покрива
        kx = -AX * 0.5 - 2; box6(b, kx - 6, kx + 6, H, H + 5.0, zb - hd + 1, zb - hd + 10, p['pan'], py='pokriv', bottom=False)
        box6(b, kx - 4.5, kx + 4.5, H + 2.4, H + 4.4, zb - hd + 10, zb - hd + 10.25, 'tamen', pz='tc_kino', bottom=False)
    for k in range(4): box6(b, hw - 4 - k * 2.6, hw - 2 - k * 2.6, H, H + 1.1, zb - 3, zb - 1.2, 'klima', bottom=False)
    for k in range(3): F(b, [(-hw + 3, H + 0.3, zb - 4 + k * 3), (-hw + 11, H + 0.3, zb - 4 + k * 3), (-hw + 11, H + 0.9, zb - 5.6 + k * 3), (-hw + 3, H + 0.9, zb - 5.6 + k * 3)], 'solar')   # капандурите
    quad_up(b, AX - AW / 2 - 1.5, AX + AW / 2 + 1.5, zf, LD / 2, 0.06, 'plochki')   # площадът пред входа
    for x in range(int(-LW / 2 + 1), int(LW / 2), 3):   # паркингът: един ред места
        if AX - AW / 2 - 2.0 < x < AX + AW / 2 + 2.0: continue
        quad_up(b, x - 0.06, x + 0.06, zf + 3.2, zf + 8.0, 0.06, 'liniq')
    for x in (-LW / 2 + 1.0, AX - AW / 2 - 2.6, AX + AW / 2 + 2.6, LW / 2 - 1.0):   # лампите на паркинга
        if -LW / 2 + 0.5 <= x <= LW / 2 - 0.5: b.cyl(x, 0.05, zf + 2.4, 0.1, 0.08, 7.0, 6, 'metal'); box6(b, x - 0.5, x + 0.5, 7.0, 7.25, zf + 2.1, zf + 2.7, 'metal', ny='lampa', bottom=True)
    for k in range(3): box6(b, -LW / 2 + 0.2, -LW / 2 + 1.0, 0.05, 1.0, zf + 1.0 + k * 2.6, zf + 2.2 + k * 2.6, 'hrast', bottom=False)
    c = L(); quad_up(c, -LW / 2, LW / 2, -LD / 2, LD / 2, 0.05, 'asfalt')
    box6(c, -hw, hw, 0.05, H + 1.0, zb - hd, zf, p['pan'], pz=p['lod'], py='pokriv', bottom=False); box6(c, AX - AW / 2, AX + AW / 2, 0.05, HA, zf, zf + 3.0, 'tc_atrium', py='pokriv', bottom=False)
    box6(c, AX - 7.0, AX + 7.0, HA - 2.6, HA - 0.2, zf + 3.0, zf + 3.35, 'tamen', pz=p['nad'], bottom=False)
    return export(f'tc_{seed}', b, c, dict(kind='tc', w=LW, d=LD, h=round(max(HA, H + (5.0 if p['kino'] else 1.1)), 2), floors=fl))

info = []
for kind, seed in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A)
    info.append(magazin(seed) if kind == 'magazin' else supermarket(seed) if kind == 'super' else tc(seed) if kind == 'tc' else ofis(seed))
json.dump(info, open(os.path.join(OUT, os.environ.get('NP_JSON', 'tyrg2.json')), 'w'), ensure_ascii=False, indent=0); print('OK', info)
