# v2 (13.12, корекция от Дъската 202532_q: „тераси, прозорци — да има вид“): калканите на единичните секции и кулите — пълна фасада
# (прозорци + колона истински тераси), на дългите блокове — колона прозорци в средата; отзад — истински тераси вместо нарисувани.
# Наш генератор: панелни блокове (Източна Европа, соцпанел) за „Строителна империя“ — по ~/Documents/Games/shared/3D_STANDART.md.
# Един атлас (nash_atlas_imperia.py) → един материал „nash_panel“ за всички блокове. Детайлите са в текстурата: всяка клетка = един панел 3 × 2,8 м.
# Видове (параметри + сийд): shkaf (4 ет.), dalag (8 ет., много входове), kula (16 ет.), epk (ЕПК с балконски ленти — истински плочи отпред),
# usvoeni (усвоени/остъклени балкони, чинии, климатици, пране). Вариации по сийд: етажи, входове, цвят на панела, износване, графити ниско.
# Ос: Blender Z нагоре, лицето (входовете) към -Y → в GLB (Y нагоре) лицето е към +Z; опорната точка — долу в средата.
#
# blender -b --python nash_panelki.py -- <atlas.json> <изходна папка>
import bpy, bmesh, json, sys, os, random, math

argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True)
SZ = A['size']; R = A['rects']; BW, FH = 3.0, 2.8   # панел: ширина, етаж
COLORS = ['bql', 'bej', 'siv', 'ohra']

def uv_rect(name, v0=0.0, v1=1.0):   # клетката → (u0, vtop, u1, vbottom); v0/v1 — част от клетката (0 = долу)
    x, y, w, h = R[name]; e = 1.0
    u0, u1 = (x + e) / SZ, (x + w - e) / SZ
    yb = y + h - e - (h - 2 * e) * v0; yt = y + h - e - (h - 2 * e) * v1
    return u0, 1 - yb / SZ, u1, 1 - yt / SZ

class M:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def quad(s, o, r, L, z0, z1, cellname, v0=0.0, v1=1.0, up=(0, 0, 1)):
        # o — долният ляв ъгъл (гледано отвън), r — посоката надясно (единичен), L — дължина, z0/z1 — височини по `up`
        u0, vb, u1, vt = uv_rect(cellname, v0, v1)
        P = lambda a, b: (o[0] + r[0] * a + up[0] * b, o[1] + r[1] * a + up[1] * b, o[2] + r[2] * a + up[2] * b)
        vs = [s.bm.verts.new(P(0, z0)), s.bm.verts.new(P(L, z0)), s.bm.verts.new(P(L, z1)), s.bm.verts.new(P(0, z1))]
        f = s.bm.faces.new(vs); f.smooth = False
        for lp, uv in zip(f.loops, [(u0, vb), (u1, vb), (u1, vt), (u0, vt)]): lp[s.uv].uv = uv
    def box(s, x0, x1, y0, y1, z0, z1, cell, front=None):
        # front: функция(i) → (клетка, v0, v1) за лицето към -Y (иначе `cell`)
        w = x1 - x0; d = y1 - y0
        nb = max(1, round(w / BW))
        for i in range(nb):
            c, a, b = front(i) if front else (cell, 0, 1)
            s.quad((x0 + i * w / nb, y0, 0), (1, 0, 0), w / nb, z0, z1, c, a, b)
        s.quad((x1, y1, 0), (-1, 0, 0), w, z0, z1, cell); s.quad((x1, y0, 0), (0, 1, 0), d, z0, z1, cell); s.quad((x0, y1, 0), (0, -1, 0), d, z0, z1, cell)
        s.quad((x0, y0, z1), (1, 0, 0), w, 0, d, cell, up=(0, 1, 0))   # горе
        s.quad((x0, y1, z0), (1, 0, 0), w, 0, d, cell, up=(0, -1, 0))  # долу

def blok(kind, seed, ent_fix=None, lod1=False):
    # lod1=True: само основната кутия с фасадите и покрива (без тераси, входове, машинни, атика) — за отдалеч
    rs = random.Random(seed * 7919 + sum(map(ord, kind)) * 31)
    col = rs.choice(COLORS); P = lambda n: f'p_{col}_{n}'
    if kind == 'shkaf': F, ent, bpe, db = 4, rs.choice([1, 2]), 4, 4
    elif kind == 'dalag': F, ent, bpe, db = rs.choice([8, 8, 9]), rs.randint(3, 6), 4, 4
    elif kind == 'kula': F, ent, bpe, db = rs.choice([15, 16, 16]), 1, 6, 6
    elif kind == 'epk': F, ent, bpe, db = rs.choice([6, 8, 9]), rs.randint(2, 4), 4, 4
    else: F, ent, bpe, db = rs.choice([6, 8, 10]), rs.randint(2, 4), 4, 4   # usvoeni
    if ent_fix: ent = ent_fix
    nbx = ent * bpe; W, D, H = nbx * BW, db * BW, F * FH
    x0, y0 = -W / 2, -D / 2
    wear = rs.uniform(0.1, 0.45); usv_p = 0.55 if kind == 'usvoeni' else 0.3 if kind != 'epk' else 0.05
    # входовете: отпред (леко издадени) или отстрани (на калкана) — по сийд; многовходовите — комбинация (крайните може да са отстрани)
    side_mode = rs.random() < 0.4 and kind != 'kula'
    where = ['front'] * ent
    if side_mode:
        if ent == 1: where[0] = rs.choice(['left', 'right'])
        else:
            where[0] = 'left'
            if rs.random() < 0.5: where[-1] = 'right'
    # колоните отпред: стълбището (средата на секцията), от двете страни — колони тераси/прозорци
    colk = []
    for e in range(ent):
        for b in range(bpe):
            mid = bpe // 2
            colk.append('vhod' if b == mid else ('bal' if (b % 2 == 1) != (kind == 'kula' and b % 3 == 0) else 'win'))
    # всяка колона тераси — свой характер: парапет (цвят/решетка), колко са усвоени, сенници
    PAR = ['parapet_beton', 'parapet_beton', 'parapet_zel', 'parapet_zhalt', 'parapet_kaf', 'parapet_resh']
    colstyle = {i: dict(par=rs.choice(PAR), usv=min(0.9, usv_p * rs.uniform(0.5, 1.6)), sen=rs.random() < 0.25) for i, k in enumerate(colk) if k == 'bal'}
    full_side = ent == 1 or kind == 'kula'   # v2: единичната секция (12 × 12) и кулата се виждат отвсякъде
    side_bal = (1,) if db <= 4 else (1, db - 2); mid_cols = (db // 2 - 1, db // 2) if db % 2 == 0 else (db // 2,)
    colstyle_s = {(sd, i): dict(par=rs.choice(PAR), usv=min(0.9, usv_p * rs.uniform(0.5, 1.6)), sen=rs.random() < 0.2) for sd in (0, 1) for i in side_bal}
    back_bal = {i: dict(par=rs.choice(PAR), usv=min(0.9, usv_p * rs.uniform(0.6, 1.8)), sen=False) for i in range(nbx) if i % 4 == 1}
    s = M()
    def win_cell(floor, back=False):
        r = rs.random()
        if floor == 0 and rs.random() < (0.35 if not back else 0.2): return P('graf')
        if kind in ('usvoeni', 'dalag') and r < 0.06: return 'win_klima'
        if r < wear: return P('win2')
        return P('win3') if rs.random() < 0.25 else P('win')
    balc = []   # (i, етаж, вид, стил) — истинските тераси отпред
    for f in range(F):
        z0, z1 = f * FH, (f + 1) * FH
        for i, k in enumerate(colk):   # отпред (-Y)
            if kind == 'epk' and f > 0 and k != 'vhod': c = f'epk_lenta_{seed % 2}'
            elif k == 'vhod': c = (P('vhod') if where[i // bpe] == 'front' else P('win')) if f == 0 else (P('win3') if rs.random() < 0.5 else P('gol'))
            elif k == 'bal':
                if f == 0: c = P('win')
                else:
                    stl = colstyle[i]; r = rs.random()
                    if r < stl['usv']: kindb = 'usv'; c = P('win3')
                    else:
                        kindb = 'open'; q = rs.random(); c = 'bal_prane' if q < 0.12 else 'bal_chinia' if q < 0.2 else P('win3')
                    balc.append(('F', i, f, kindb, stl))
            else: c = win_cell(f)
            s.quad((x0 + i * BW, y0, 0), (1, 0, 0), BW, z0, z1, c)
        for i in range(nbx):   # отзад (+Y): кухни/спални + нарисувани балкони
            if i in back_bal and f > 0 and rs.random() < 0.85:   # v2: истинска тераса отзад
                c = P('win3'); balc.append(('B', i, f, 'usv' if rs.random() < back_bal[i]['usv'] else 'open', back_bal[i]))
            else: c = win_cell(f, True)
            s.quad((-x0 - i * BW, -y0, 0), (-1, 0, 0), BW, z0, z1, c)
        for side in (0, 1):   # v2 калканите: квадратна секция/кула — фасада (прозорци + колона тераси); дълъг блок — колона прозорци в средата
            for i in range(db):
                c = P('gol2') if rs.random() < wear else P('gol')
                if full_side:
                    if i in side_bal and f > 0: c = P('win3'); balc.append((('R', 'L')[side], i, f, 'usv' if rs.random() < colstyle_s[(side, i)]['usv'] else 'open', colstyle_s[(side, i)]))
                    else: c = win_cell(f, True)
                elif i in mid_cols and f > 0: c = P('win3') if rs.random() < 0.7 else P('win')
                sd_ = 'right' if side == 0 else 'left'
                if f == 0 and i == db // 2 - (1 if side == 1 else 0) and sd_ in where: c = P('vhod')
                if side == 0: s.quad((-x0, y0 + i * BW, 0), (0, 1, 0), BW, z0, z1, c)
                else: s.quad((x0, -y0 - i * BW, 0), (0, -1, 0), BW, z0, z1, c)
    s.quad((x0, y0, H + (0 if lod1 else 0.15)), (1, 0, 0), W, 0, D, 'pokriv_bitum' if rs.random() < 0.6 else 'pokriv_chakal', up=(0, 1, 0))
    if lod1: return s, None
    # атиката (бордът на покрива)
    AT = 0.7; vv = AT / FH
    for i in range(nbx): s.quad((x0 + i * BW, y0, 0), (1, 0, 0), BW, H, H + AT, 'atika', 0, vv); s.quad((-x0 - i * BW, -y0, 0), (-1, 0, 0), BW, H, H + AT, 'atika', 0, vv)
    for i in range(db): s.quad((-x0, y0 + i * BW, 0), (0, 1, 0), BW, H, H + AT, 'atika', 0, vv); s.quad((x0, -y0 - i * BW, 0), (0, -1, 0), BW, H, H + AT, 'atika', 0, vv)
    if F >= 8:   # машинното на асансьора над всеки вход
        for e in range(ent):
            cx = x0 + (e * bpe + bpe // 2 + 0.5) * BW; s.box(cx - 1.6, cx + 1.6, -1.5, 1.5, H, H + 2.6, 'mashinno')
    # ---- истинските тераси: издадени 1,1 м, във вертикални колони
    BD, PH = 1.1, 1.05   # дълбочина, височина на парапета
    def face(fc, i):   # v2: стената на колона i — (точката в началото на колоната, посока по стената r, навън n); лицето = r × нагоре
        if fc == 'F': return (x0 + i * BW, y0), (1, 0), (0, -1)
        if fc == 'B': return (-x0 - i * BW, -y0), (-1, 0), (0, 1)
        if fc == 'R': return (-x0, y0 + i * BW), (0, 1), (1, 0)
        return (x0, -y0 - i * BW), (0, -1), (-1, 0)   # 'L'
    for (fc, i, f, kb, stl) in balc:
        (ox, oy), (rx, ry), (nx, ny) = face(fc, i); L = BW - 0.24; z = f * FH
        pa = (ox + rx * 0.12, oy + ry * 0.12); po = (pa[0] + nx * BD, pa[1] + ny * BD); pe = (po[0] + rx * L, po[1] + ry * L)
        R3, N3, NN = (rx, ry, 0), (nx, ny, 0), (-nx, -ny, 0)
        if kb == 'usv':   # усвоена: остъклена кутия на цял етаж
            u = 'bal_usv_%d' % rs.randint(0, 3)
            s.quad((po[0], po[1], 0), R3, L, z, z + FH, u)
            s.quad((pe[0], pe[1], 0), NN, BD, z, z + FH, u); s.quad((pa[0], pa[1], 0), N3, BD, z, z + FH, u)
            s.quad((po[0], po[1], z + FH), R3, L, 0, BD, 'beton', 0, 0.4, up=NN)
            s.quad((pa[0], pa[1], z), R3, L, 0, BD, 'beton', 0, 0.4, up=N3)
        else:   # открита: плоча + парапет (отвън и отвътре), страничните парапети
            pc = stl['par']
            s.quad((po[0], po[1], 0), R3, L, z, z + PH, pc); s.quad((pe[0] - nx * 0.08, pe[1] - ny * 0.08, 0), (-rx, -ry, 0), L, z, z + PH, pc)
            s.quad((pe[0], pe[1], 0), NN, BD, z, z + PH, pc); s.quad((pa[0], pa[1], 0), N3, BD, z, z + PH, pc)
            s.quad((po[0], po[1], z + 0.02), R3, L, 0, BD, 'beton', 0, 0.4, up=NN)
            s.quad((pa[0], pa[1], z - 0.16), R3, L, 0, BD, 'beton', 0, 0.4, up=N3)
            s.quad((po[0], po[1], z + PH), R3, L, 0, 0.08, 'beton', 0, 0.05, up=NN)
            if stl['sen'] and rs.random() < 0.7:
                s.quad((po[0] + nx * 0.2, po[1] + ny * 0.2, z + 2.2), R3, L, 0, 1.0, 'sennik_%d' % (i % 2), up=(-nx * 0.92, -ny * 0.92, 0.39))
    # ---- входовете: леко издаден портал (1,2 м) с козирка, стъпала, двукрила врата (клетката „vhod“: лампа, номер)
    def portal(cx, face):   # face: 'front' (−Y), 'left' (−X), 'right' (+X); cx — по дължината на фасадата
        PW, PD, PHh = 3.0, 1.2, 2.9
        if face == 'front': o, r, n = (cx - PW / 2, y0, 0), (1, 0, 0), (0, -1, 0)
        elif face == 'left': o, r, n = (x0, cx + PW / 2, 0), (0, -1, 0), (-1, 0, 0)
        else: o, r, n = (-x0, cx - PW / 2, 0), (0, 1, 0), (1, 0, 0)
        def Q(a0, L, z0, z1, d0, cellname, v0=0.0, v1=1.0, rr=None, up=(0, 0, 1)):   # квадрат на разстояние d0 навън
            rr = rr or r; s.quad((o[0] + n[0] * d0 + r[0] * a0, o[1] + n[1] * d0 + r[1] * a0, o[2]), rr, L, z0, z1, cellname, v0, v1, up)
        Q(0, PW, 0, PHh, PD, P('vhod'), 0, PHh / FH)                                   # лицето: вратата
        rn = (-n[0], -n[1], 0)   # страните на портала: от лицето към стената
        s.quad((o[0] + n[0] * PD + r[0] * PW, o[1] + n[1] * PD + r[1] * PW, 0), rn, PD, 0, PHh, 'cokal')
        s.quad((o[0], o[1], 0), (n[0], n[1], 0), PD, 0, PHh, 'cokal')
        # козирката: плоча 0,15 м, излиза още 0,8 м
        ext = PD + 0.8; zc = PHh
        s.quad((o[0] + r[0] * -0.3, o[1] + r[1] * -0.3, zc + 0.15), r, PW + 0.6, 0, ext, 'beton', 0, 0.4, up=(n[0], n[1], 0))
        s.quad((o[0] + n[0] * ext + r[0] * -0.3, o[1] + n[1] * ext + r[1] * -0.3, 0), r, PW + 0.6, zc, zc + 0.15, 'beton', 0, 0.06)
        # две стъпала
        for k, (d, hgt) in enumerate(((PD + 0.35, 0.3), (PD + 0.7, 0.15))):
            s.quad((o[0] + n[0] * d + r[0] * 0.2, o[1] + n[1] * d + r[1] * 0.2, 0), r, PW - 0.4, 0, hgt, 'beton', 0, 0.1)
            s.quad((o[0] + n[0] * (d - 0.35) + r[0] * 0.2, o[1] + n[1] * (d - 0.35) + r[1] * 0.2, hgt), r, PW - 0.4, 0, 0.35, 'beton', 0, 0.1, up=(n[0], n[1], 0))
    for e in range(ent):
        if where[e] == 'front': portal(x0 + (e * bpe + bpe // 2 + 0.5) * BW, 'front')
    for sd_ in ('left', 'right'):
        if sd_ in where: portal(0.0, sd_)
    if kind == 'epk':   # ЕПК: истинските балконски плочи (0,9 м) — лентите отстрани на стълбището
        for f in range(1, F):
            z = f * FH
            for e in range(ent):
                a = x0 + e * bpe * BW; m = a + (bpe // 2) * BW
                for (p0, p1) in ((a + 0.15, m - 0.15), (m + BW + 0.15, a + bpe * BW - 0.15)):
                    if p1 - p0 < 1: continue
                    s.box(p0, p1, y0 - 0.9, y0, z, z + 1.05, 'beton', front=lambda i: (f'epk_lenta_{seed % 2}', 0.0, 1.05 / FH))
    return s, dict(kind=kind, seed=seed, floors=F, entrances=ent, where=where, color=col, h=H + AT)

mat = bpy.data.materials.new('nash_panel'); mat.use_nodes = True
bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new('nash_panel'); mat.use_nodes = True
spisak = []
PLAN = [('shkaf', s) for s in (1, 2, 3, 4)] + [('dalag', s) for s in (1, 2, 3, 4)] + [('kula', s) for s in (1, 2, 3)] + [('epk', s) for s in (1, 2, 3, 4)] + [('usvoeni', s) for s in (1, 2, 3, 4)]
# + единични секции 12 × 12 м (един вход) — побират се на парцелите на играта
PLAN += [('dalag', s, 1) for s in (5, 6, 7)] + [('epk', s, 1) for s in (5, 6, 7)] + [('usvoeni', s, 1) for s in (5, 6, 7)]
for kind, seed, *ex in PLAN:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    obs = []
    for lv in (0, 1):
        sm, info0 = blok(kind, seed, ex[0] if ex else None, lod1=bool(lv))
        if lv == 0: info = info0
        me = bpy.data.meshes.new(f'{kind}_{seed}_LOD{lv}'); sm.bm.to_mesh(me); sm.bm.free(); me.materials.append(mat)
        ob = bpy.data.objects.new(f'LOD{lv}', me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
        info['tris%d' % lv] = sum(len(p.vertices) - 2 for p in me.polygons)
    xs = [v.co.x for v in obs[0].data.vertices]; ys = [v.co.y for v in obs[0].data.vertices]
    info['w'] = round(max(xs) - min(xs), 2); info['d'] = round(max(ys) - min(ys), 2); info['tris'] = info['tris0']
    name = f'panelka_{kind}_s{seed}'; info['name'] = name
    for ob in obs: ob.select_set(True)
    fn = os.path.join(OUT, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=True, export_materials='EXPORT')
    info['kb'] = round(os.path.getsize(fn) / 1024); spisak.append(info); print('OK', name, info['tris0'], '/', info['tris1'], '△', info['w'], 'x', info['d'], 'x', round(info['h'], 1), info['where'])
json.dump(spisak, open(os.path.join(OUT, 'panelki.json'), 'w'), ensure_ascii=False, indent=1)
