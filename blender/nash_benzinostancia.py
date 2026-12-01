# НАШАТА бензиностанция за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md): генератор с параметри + сийд
# (вариант 0 — еталонът; 1–4 — варианти). Марка IMPERIA PETROL — измислена. Атлас: nash_atlas_tyrg.py (един материал;
# нощем светят навесът, ръбът му, витрината, надписите, таблото с цените, дисплеите — от нощната карта).
# Мерки в метри, Y нагоре, улицата — към +Z, опорната точка — долу в средата. Обекти LOD0 (~2–4 хил. △) и LOD1 (~150 △).
#   blender -b --python nash_benzinostancia.py -- <atlas.json> <изходна папка> [варианти, напр. 0 или 0,1,2,3,4]
import bpy, sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo as G
from ulica_geo import L, uvr

argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; VAR = [int(v) for v in (argv[2] if len(argv) > 2 else '0').split(',')]
os.makedirs(OUT, exist_ok=True)

def params(seed):   # параметрите на варианта; 0 — еталонът
    r = random.Random(seed * 7919 + 13)
    V = {0: dict(W=28, D=24, islands=3, wash=True, wash_side=1, shop_w=14, can_w=16, can_d=10, totem_side=-1, parking=4, lamps=2, brand='', hw=False),
         1: dict(W=24, D=26, islands=2, wash=False, wash_side=1, shop_w=12, can_w=12, can_d=8, totem_side=1, parking=3, lamps=2, brand='', hw=False),   # малка градска (и магазинът shop-petrol)
         2: dict(W=30, D=24, islands=3, wash=True, wash_side=-1, shop_w=14, can_w=18, can_d=10, totem_side=-1, parking=5, lamps=3, brand='_b', hw=False),   # SOKOL PETROL
         3: dict(W=26, D=22, islands=2, wash=True, wash_side=1, shop_w=10, can_w=14, can_d=8, totem_side=1, parking=3, lamps=2, brand='_b', hw=False),
         4: dict(W=40, D=32, islands=4, wash=True, wash_side=1, shop_w=16, can_w=22, can_d=12, totem_side=1, parking=5, lamps=4, brand='', hw=True)}   # магистрална: + навес и паркинг за камиони
    if seed in V: return V[seed]
    return dict(brand=r.choice(('', '_b')), hw=False, W=r.choice((26, 28, 30)), D=r.choice((22, 24, 26)), islands=r.choice((2, 3, 3)), wash=r.random() < 0.7, wash_side=r.choice((1, -1)),
                shop_w=r.choice((10, 12, 14)), can_w=r.choice((12, 16, 18)), can_d=r.choice((8, 10)), totem_side=r.choice((1, -1)), parking=r.choice((3, 4, 5)), lamps=r.choice((2, 3)))

def box6(b, x0, x1, y0, y1, z0, z1, c, px=None, nx=None, pz=None, nz=None, py=None, ny=None, mat=0, uv_tile=None):
    """кутия с отделни клетки по стени (по подразбиране — c); лицата навън"""
    P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
    def F(q, cl):
        U0, U1, V0, V1 = uvr(cl); b.face(q, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], mat)
    F([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], pz or c)   # +z
    F([P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], nz or c)   # −z
    F([P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], px or c)   # +x
    F([P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], nx or c)   # −x
    F([P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], py or c)   # горе
    F([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], ny or c)   # долу

def quad_up(b, x0, x1, z0, z1, y, cl):   # хоризонтален правоъгълник отгоре
    U0, U1, V0, V1 = uvr(cl); b.face([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])

def build(seed):
    bpy.ops.wm.read_factory_settings(use_empty=True); G.setup(A)
    p = params(seed); W, D = p['W'], p['D']; hw, hd = W / 2, D / 2; BX = p['brand']; Bc = lambda c: c + BX   # клетките на марката
    b = L()
    # --- настилката: бетонни плочи 4 × 4 м (повтаря клетката), бордюр по края (входът/изходът към улицата — отворени)
    nx_, nz_ = int(W // 4), int(D // 4); sx_, sz_ = W / nx_, D / nz_
    for i in range(nx_):
        for j in range(nz_): quad_up(b, -hw + i * sx_, -hw + (i + 1) * sx_, -hd + j * sz_, -hd + (j + 1) * sz_, 0.05, 'beton')
    box6(b, -hw, hw, 0, 0.05, -hd, hd, 'beton', py='beton')   # страните на плочата
    for (x0, x1, z0, z1) in ((-hw - 0.2, -hw, -hd - 0.2, hd), (hw, hw + 0.2, -hd - 0.2, hd), (-hw, hw, -hd - 0.2, -hd), (-hw, -hw + 5, hd, hd + 0.2), (-2.5, 2.5, hd, hd + 0.2), (hw - 5, hw, hd, hd + 0.2)):
        box6(b, x0, x1, 0, 0.16, z0, z1, 'bordyur')
    # --- навесът: колони, плоча с осветени панели отдолу, ръбът — марката (нощем свети)
    cw, cd = p['can_w'] / 2, p['can_d'] / 2; cz = 3.0; y0, y1 = 4.8, 5.6
    box6(b, -cw, cw, y0, y1, cz - cd, cz + cd, 'krovlq', px=Bc('fascia_k'), nx=Bc('fascia_k'), pz=Bc('fascia'), nz=Bc('fascia'), ny='navec_dolu')
    for x in (-cw + 2, cw - 2):
        for z in (cz - cd + 2, cz + cd - 2): box6(b, x - 0.22, x + 0.22, 0.05, y0, z - 0.22, z + 0.22, Bc('kolona'))
    # --- островите с колонките (дисплей към колите от двете страни), маркучи, пистолети, предпазни стълбчета
    n = p['islands']; xs = [(-cw + 2.5) + k * ((2 * cw - 5) / max(1, n - 1)) for k in range(n)] if n > 1 else [0]
    for x in xs:
        box6(b, x - 0.55, x + 0.55, 0.05, 0.22, cz - 3.2, cz + 3.2, 'ostrov')
        for z in (cz - 1.6, cz + 1.6):
            box6(b, x - 0.32, x + 0.32, 0.22, 2.05, z - 0.28, z + 0.28, 'kolonka_bok', px=Bc('kolonka'), nx=Bc('kolonka'))
            for sx in (1, -1):
                box6(b, x + sx * 0.32, x + sx * 0.38, 0.9, 1.25, z - 0.2, z + 0.2, 'metal')   # гнездата на пистолетите
                for dz in (-0.12, 0.0, 0.12): box6(b, x + sx * 0.38, x + sx * 0.44, 1.0, 1.12, z + dz - 0.03, z + dz + 0.03, 'pistolet')
                G.L.tube(b, [(x + sx * 0.3, 1.9, z + 0.18), (x + sx * 0.55, 1.2, z + 0.24), (x + sx * 0.45, 0.6, z + 0.2), (x + sx * 0.4, 1.05, z + 0.12)], [0.025] * 4, 5, 'markuch', 0, False)   # маркучът
        for z in (cz - 3.0, cz + 3.0): b.cyl(x, 0.22, z, 0.08, 0.08, 0.9, 8, 'stulbche')
    # --- магазинът: стени, витрина с вход отпред, надпис отгоре, покрив с климатици, малка козирка над входа
    swh = p['shop_w'] / 2; sz0, sz1 = -hd + 1.0, -hd + 8.0; sh = 4.2; sxc = -p['wash_side'] * (hw - swh - 1.5) * 0.35
    box6(b, sxc - swh, sxc + swh, 0.05, sh - 0.8, sz0, sz1, 'stena_tyrg', pz='vitrina', py='pokriv')
    box6(b, sxc - swh, sxc + swh, sh - 0.8, sh, sz0, sz1 + 0.1, 'stena_tyrg', pz=Bc('nadpis'), py='pokriv')
    box6(b, sxc - 2.2, sxc + 2.2, 2.9, 3.05, sz1, sz1 + 1.4, 'tamen', py='krovlq')   # козирката над входа
    for k in range(2): box6(b, sxc - swh + 2 + k * 3, sxc - swh + 3.2 + k * 3, sh, sh + 0.8, sz0 + 1.5, sz0 + 2.7, 'klima')
    box6(b, sxc + swh - 0.4, sxc + swh + 1.2, 0.05, 1.7, sz1 - 2.0, sz1 - 0.6, 'gaz_kletka')   # пропан-бутан
    for dx in (-3.6, 3.6): b.cyl(sxc + dx, 0.05, sz1 + 1.0, 0.25, 0.25, 0.9, 10, 'kosh')   # кошчета до входа
    # --- миялната клетка: три стени, покрив, двете четки, надпис
    if p['wash']:
        ws = p['wash_side']; wx0, wx1 = sorted((ws * (hw - 0.6), ws * (hw - 5.6))); wz0, wz1 = -hd + 1.0, -hd + 9.0; wh = 4.0
        box6(b, wx0, wx0 + 0.25, 0.05, wh, wz0, wz1, 'mivka_stena'); box6(b, wx1 - 0.25, wx1, 0.05, wh, wz0, wz1, 'mivka_stena'); box6(b, wx0, wx1, 0.05, wh, wz0, wz0 + 0.25, 'mivka_stena')
        box6(b, wx0 - 0.1, wx1 + 0.1, wh, wh + 0.5, wz0, wz1 + 0.1, 'mivka_stena', pz='mivka_nadpis', py='pokriv')
        for dx in (1.3, -1.3): b.cyl((wx0 + wx1) / 2 + dx, 0.05, (wz0 + wz1) / 2, 0.38, 0.38, 2.8, 12, 'chetka')
        box6(b, (wx0 + wx1) / 2 - 2.0, (wx0 + wx1) / 2 + 2.0, 3.0, 3.2, (wz0 + wz1) / 2 - 0.15, (wz0 + wz1) / 2 + 0.15, 'metal')   # гредата с четките
    # --- таблото с цените (нощем свети), паркоместа, въздух/вода, лампи
    ts = p['totem_side']; tx, tz = ts * (hw - 1.5), hd - 1.5
    box6(b, tx - 0.15, tx + 0.15, 0.05, 2.2, tz - 0.15, tz + 0.15, 'metal')
    box6(b, tx - 0.85, tx + 0.85, 2.2, 7.0, tz - 0.25, tz + 0.25, Bc('kolona'), pz=Bc('totem'), nz=Bc('totem'))
    px0 = -ts * (hw - 0.5); pw = 2.5; pdir = 1 if px0 < 0 else -1
    for k in range(p['parking'] + 1):   # белите линии на паркоместата (до магазина)
        z = sz1 + 0.5 + k * pw
        if z > hd - 2: break
        quad_up(b, min(px0, px0 + pdir * 5), max(px0, px0 + pdir * 5), z - 0.06, z + 0.06, 0.06, 'liniq')
    box6(b, cw + 0.8, cw + 1.2, 0.05, 1.25, cz - cd - 0.5, cz - cd - 0.2, 'vazduh')   # въздух/вода
    for k in range(p['lamps']):   # лампите по края на площадката
        lx = (-hw + 1) + k * ((W - 2) / max(1, p['lamps'] - 1)); lz = hd - 0.6
        if abs(lx - tx) < 2.5: lx += 3 * (-ts)
        b.cyl(lx, 0.05, lz, 0.07, 0.06, 6.0, 6, 'metal'); box6(b, lx - 0.12, lx + 0.12, 5.85, 6.0, lz - 0.6, lz + 0.05, 'tamen', ny='lampa')
    if p['hw']:
        tx0 = -hw + 2.0; tz0, tz1 = -hd + 10.5, -hd + 10.5 + 9.0   # навесът за камиони — по-висок (6,8 м), над един дълъг остров
        box6(b, tx0, tx0 + 7.0, 6.8, 7.5, tz0, tz1, 'krovlq', px=Bc('fascia_k'), nx=Bc('fascia_k'), pz=Bc('fascia_k'), nz=Bc('fascia_k'), ny='navec_dolu')
        for x in (tx0 + 0.5, tx0 + 6.5):
            for z in (tz0 + 0.5, tz1 - 0.5): box6(b, x - 0.2, x + 0.2, 0.05, 6.8, z - 0.2, z + 0.2, Bc('kolona'))
        box6(b, tx0 + 3.0, tx0 + 4.0, 0.05, 0.22, tz0 + 0.8, tz1 - 0.8, 'ostrov'); box6(b, tx0 + 3.15, tx0 + 3.85, 0.22, 2.2, (tz0 + tz1) / 2 - 0.3, (tz0 + tz1) / 2 + 0.3, Bc('kolonka_bok'), px=Bc('kolonka'), nx=Bc('kolonka'))
        box6(b, tx0 + 2.9, tx0 + 4.1, 7.5, 8.3, (tz0 + tz1) / 2 - 0.05, (tz0 + tz1) / 2 + 0.05, 'kamioni')   # табелата „TIR“
        for k in range(3):   # паркоместата за камиони — между навеса за камиони и улицата (жълти линии)
            z = tz1 + 1.0 + k * 4.6
            if z > hd - 1.0: break
            quad_up(b, -hw + 0.8, -hw + 10.5, z - 0.07, z + 0.07, 0.06, 'liniq_j')
    lod0 = b.obj('LOD0')
    # --- LOD1: плочата, навесът, магазинът, мивката, таблото — кутии
    c = L(); quad_up(c, -hw, hw, -hd, hd, 0.05, 'beton')
    box6(c, -cw, cw, y0, y1, cz - cd, cz + cd, 'krovlq', px=Bc('fascia_k'), nx=Bc('fascia_k'), pz=Bc('fascia'), nz=Bc('fascia'), ny='navec_dolu')
    box6(c, sxc - swh, sxc + swh, 0.05, sh, sz0, sz1, 'stena_tyrg', pz='vitrina', py='pokriv')
    if p['wash']: box6(c, wx0, wx1, 0.05, wh + 0.5, wz0, wz1, 'mivka_stena', pz='mivka_nadpis', py='pokriv')
    box6(c, tx - 0.85, tx + 0.85, 0.05, 7.0, tz - 0.25, tz + 0.25, Bc('kolona'), pz=Bc('totem'), nz=Bc('totem'))
    for x in xs: box6(c, x - 0.35, x + 0.35, 0.05, 2.0, cz - 2.0, cz + 2.0, 'kolonka_bok', px=Bc('kolonka'), nx=Bc('kolonka'))
    lod1 = c.obj('LOD1')
    dg = bpy.context.evaluated_depsgraph_get(); TT = lambda o: sum(len(q.vertices) - 2 for q in o.evaluated_get(dg).data.polygons)
    t0, t1 = TT(lod0), TT(lod1)
    for o in (lod0, lod1): o.select_set(True)
    fn = os.path.join(OUT, f'np_benz_{seed}.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    return dict(name=f'benz_{seed}', w=W, d=D, h=7.0, tris=t0, lod1=t1, **{k: v for k, v in p.items() if k in ('islands', 'wash')})

info = [build(v) for v in VAR]
json.dump(info, open(os.path.join(OUT, 'benz.json'), 'w'), ensure_ascii=False, indent=0); print('OK', info)
